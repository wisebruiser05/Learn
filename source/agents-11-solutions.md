### Q56.1
```python
from chhota_bpe import BPE
b = BPE().train("aaabdaaabac", 3)
print([b.vocab[i].decode() for i in range(256, 259)])
print([b.vocab[i].decode() for i in b.encode("aaabdaaabac")])
```
Pehle `aa` sabse zyada (4 baar gini gayi). Uske baad kaunsi jodi jeeti, yeh barabari mein pehle dikhi jodi par tika hai. Tumne haath se `ab` pehle joda ho to bhi galat nahi. Bas kram pakka rakhna: encode mein wahi kram chahiye.
### Q56.2
```python
from chhota_bpe import BPE
text = "billi doodh peeti hai. billi soti hai. kutta doodh peeta hai. " * 5
for k in (5, 20, 60):
    b = BPE().train(text, k)
    ids = b.encode("billi doodh peeti hai")
    print(f"{k} maange, {len(b.merges)} merge hue, {len(ids)} token:",
          [b.vocab[i].decode() for i in ids][:4])
```
Zyada merge = kam tokens. Par bahut zyada merge mein tokenizer poora vaakya hi rat leta hai, jo naye text par kaam nahi aata.
### Q56.3
```python
import json
from chhota_bpe import BPE

def save(b, file):
    with open(file, "w") as f:
        json.dump([list(j) for j in b.merges], f)   # sirf kram kaafi hai

def load(file):
    b = BPE()
    for x, y in json.load(open(file)):
        naya = len(b.vocab)
        b.merges[(x, y)] = naya
        b.vocab[naya] = b.vocab[x] + b.vocab[y]
    return b

a = BPE().train("aam kela aam kela aam seb " * 4, 15)
save(a, "tok.json")
b = load("tok.json")
print(a.encode("aam seb नया") == b.encode("aam seb नया"), len(b.merges))
```
Vocabulary save karne ki zaroorat nahi: merges ke kram se dobara ban jaati hai.
### Q56.4
```python
import codecs

def dikhao(byte_tukde):
    d = codecs.getincrementaldecoder("utf-8")()
    for b in byte_tukde:
        t = d.decode(b)                  # adhoora ho to "" deta hai
        if t:
            yield t

tukde = [bytes([b]) for b in "नदी ok".encode()]
print(len(tukde), "tukde aaye")
print(list(dikhao(tukde)))
```
Aadhe akshar ko decoder apne paas rakhta hai. Asli libraries mein bhi streaming ke liye aisa hi decoder hota hai.
### Q56.5
(1) Embedding table aur LM head bade ho jaate hain: zyada memory aur hisaab. (2) Kai tokens training mein bahut kam dikhenge, isliye unke vector kachche reh jayenge. Bahut chhoti vocabulary ka nuksaan ulta hai: text ke zyada tokens.
### Q57.1
```python
n = 50_000 * 768
print(f"{n:,} parameters, {n * 2 / 1e6:.1f} MB")
```
16-bit = 2 bytes har number.
### Q57.2
```ml fail
import torch
from torch import nn
jagah = nn.Embedding(4, 8)
jagah(torch.arange(5))
```
Jagah 0 se 3 tak ki hi rows hain. Jagah 4 maangi to error. Yahi GPT-2 jaise model ki pakki had hai.
### Q57.3
```ml
import torch

def rope(x, pos):
    d = x.shape[-1]
    kon = pos * 10000 ** (-torch.arange(0, d, 2) / d)
    a, b, out = x[0::2], x[1::2], torch.empty(d)
    out[0::2] = a * kon.cos() - b * kon.sin()
    out[1::2] = a * kon.sin() + b * kon.cos()
    return out

torch.manual_seed(1)
q, k = torch.randn(8), torch.randn(8)
for p in (7, 300):
    print(p, round((rope(q, p) @ rope(k, p)).item(), 3))
print("bina ghumaye", round((q @ k).item(), 3))
```
Teeno same. Doori 0 hai, dono sui barabar ghumi, isliye beech ka kon nahi badla.
### Q57.4
"Riya ne Aman ko pen diya": shabd wahi, dene wala badal gaya. Kram kam zaroori: "is review mein `refund` shabd hai ya nahi" jaisa ginti wala kaam. Chapter 51 ka spam model bhi sirf ginti par chala.
### Q57.5
```ml
import torch

def rope(x):                              # x: (T, d)
    T, d = x.shape
    kon = torch.arange(T)[:, None] * 10000 ** (-torch.arange(0, d, 2) / d)
    a, b = x[:, 0::2], x[:, 1::2]
    return torch.stack([a * kon.cos() - b * kon.sin(),
                        a * kon.sin() + b * kon.cos()], -1).flatten(1)

torch.manual_seed(0)
x = torch.randn(1, 8).repeat(5, 1)        # ek hi token 5 jagah
s = rope(x) @ rope(x).T
print(s.numpy().round(2))
```
Har tirchhi line par number same hai: score sirf doori par tika hai.
### Q58.1
Q = Riya ki parchi. K = kitaabon ke label. `Q @ K` = label kitna mila. `sqrt(d)` = numbers ko kaabu mein rakhna. softmax = dhyan ka baantna, jod 1. V = kitaab ka maal. Nateeja = sab kitaabon ka milaan ke hisaab se nichod.
### Q58.2
```ml pytest
import torch
from torch.nn import functional as F

def attention(x):
    return F.scaled_dot_product_attention(x, x, x, is_causal=True)

def test_aage_nahi_dekhta():
    torch.manual_seed(0)
    a = torch.randn(6, 8)
    b = a.clone()
    b[-1] = torch.randn(8)               # sirf aakhri badla
    assert torch.allclose(attention(a)[:-1], attention(b)[:-1])
    assert not torch.allclose(attention(a)[-1], attention(b)[-1])
```
Doosra assert bhi zaroori hai: woh pakdta hai ki test khud kuch jaanch raha hai.
### Q58.3
BERT text samajhta hai, likhta nahi. "Bank ke kinaare nadi thi" mein "bank" ka matlab aage ke shabd se pata chalta hai, isliye dono taraf dekhna faayda hai. Uski training mein kuch shabd chhupa kar poochhte hain, isliye aage dekhna cheating nahi.
### Q58.4
```ml
import torch
torch.manual_seed(0)
q, k, v = torch.randn(3, 8), torch.randn(5, 8), torch.randn(5, 8)
w = torch.softmax(q @ k.T / 8 ** 0.5, dim=-1)
print("w", tuple(w.shape), "output", tuple((w @ v).shape))
```
Har query ke liye ek row, har key ke liye ek column. Yahan causal mask nahi lagta, kyunki doosra text poora maujood hai.
### Q58.5
8 / 32 = ek chauthai.
### Q59.1
Attention tokens ko aapas mein milata hai: "kis se kya lena hai". Feed-forward har token par alag se kaam karta hai: "jo mila uska kya banana hai".
### Q59.2
```python
def gino(V, T, D, L):
    att = 4 * D * D + 4 * D
    mlp = 8 * D * D + 5 * D
    kul = V * D + T * D + L * (att + mlp + 4 * D) + 2 * D
    return kul, L * mlp / kul

kul, hissa = gino(50257, 1024, 1024, 24)
print(f"{kul:,} parameters, feed-forward {hissa:.0%}")
```
Yeh GPT-2 medium ka naap hai. Model bada hua to embedding ka hissa ghata aur feed-forward ka badha.
### Q59.3
Chatbot: decoder-only. Spam: encoder-only (chhota aur tez). Hindi se English: encoder-decoder, ya bada decoder-only bhi chalta hai. Search embeddings: aksar encoder-only.
### Q59.4
```python
print(f"{50257 * 768:,}")
```
Poore model ka lagbhag 31% aur. Isliye chhote model mein tying se achhi bachat hoti hai.
### Q59.5
```ml
import torch
from torch import nn

def grad(residual, layers):
    torch.manual_seed(0)
    net = [nn.Linear(32, 32) for _ in range(layers)]
    h = torch.randn(8, 32)
    for f in net:
        h = h + torch.tanh(f(h)) / 10 if residual else torch.tanh(f(h))
    h.sum().backward()
    return net[0].weight.grad.abs().mean().item()

for n in (5, 20, 50):
    print(f"{n:>2} layers: bina {grad(False, n):.0e}, "
          f"residual {grad(True, n):.0e}")
```
Bina residual gradient har layer par ghatta gaya (**vanishing gradient**). Residual ke saath zyada nahi badla.
### Q60.1
```ml
import torch
from mini_data import akshar, galti, train, val
from mini_gpt import MiniGPT

torch.manual_seed(0)
m = MiniGPT(len(akshar), D=32, L=1)
opt = torch.optim.AdamW(m.parameters(), lr=3e-3)
for _ in range(600):
    loss = galti(m, train)
    opt.zero_grad(); loss.backward(); opt.step()
with torch.no_grad():
    v = sum(galti(m, val).item() for _ in range(10)) / 10
print("parameters", sum(p.numel() for p in m.parameters()),
      "| val loss", round(v, 2))
```
Parameters bahut kam, par utne hi kadam mein loss bade model se zyada raha. Yahi scaling ka chhota namoona hai.
### Q60.2
`iya mela` aur uske aage ka ek akshar. Har jagah ek sawaal hai: `r` ke baad? `ri` ke baad? 9 akshar ke input se 9 sawaal.
### Q60.3
```ml fail
import torch
from mini_data import akshar, encode
from mini_gpt import MiniGPT

model = MiniGPT(len(akshar))
x = torch.tensor([encode("riya ")])
for _ in range(100):
    logits = model(x)[0, -1]             # x[:, -model.T:] hata diya
    x = torch.cat([x, logits.argmax()[None, None]], dim=1)
```
Position table mein 64 hi jagah hain. 65ve token par error. `x[:, -model.T:]` purana text bhool jaata hai, isliye chalta rehta hai.
### Q60.4
```ml
import torch
from mini_data import akshar, encode, sikhao

m = sikhao(400)
with torch.no_grad():
    p = torch.softmax(m(torch.tensor([encode("\ndadi ko ")]))[0, -1], -1)
for c, i in zip(*p.topk(5)):
    print(repr(akshar[i]), f"{c.item():.0%}")
```
Paancho cheezon ke pehle akshar: kela, roti, laddu, aam, doodh. Data mein paancho lagbhag barabar thi, isliye achhi tarah seekha model inhe 20-20% ke paas dega. Hamara abhi thoda idhar-udhar hai.
### Q60.5
(1) Zyada data aur zyada training, thoda bada model. (2) Kam temperature. (3) Bahar se jaanch: `a == b` wali kahani phenko aur dobara likhwao. Teesra sabse bharosemand hai, aur asli products mein bhi yahi karte hain.
### Q61.1
```python
import re
def tukde(t, n=3):
    w = re.findall(r"\w+", t.lower())
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}
def milta(a, b):
    return len(tukde(a) & tukde(b)) / len(tukde(a) | tukde(b))

a = "Dukaan subah 9 baje khulti hai aur raat 8 baje band hoti hai"
b = "Dukaan subah 9 baje khulti hai aur raat 8 baje band hoti thi"
c = "Dukaan subah 7 baje khulti hai aur raat 8 baje band hoti hai"
print(round(milta(a, b), 2), round(milta(a, c), 2))
```
`c` mein samay alag hai, yaani asli farak. Had 0.6 par `b` hatega aur `c` bachega, kyunki beech ka ek shabd badalne se teen tukde tootte hain. Phir bhi koi had perfect nahi: apne data ke 100 jode aankh se dekh kar had chuno.
### Q61.2
```python
N = 3e9
D = 20 * N
print(f"{D / 1e9:.0f} arab token, {6 * N * D:.2e} FLOPs")
```
### Q61.3
Contamination ka shak: benchmark ke sawaal training mein the. Jaanch: sawaal ke n-gram training data mein dhoondo (data mile to), sawaalon ke number aur naam badal kar dobara poochho, aur model ko aadha sawaal do, woh baaki khud poora kar de to usne rata hai. Bharosa apne naye test set par rakho.
### Q61.4
Ek example:

- **Naam:** mini-gpt-kahani, 1 lakh ke aas-paas parameters, character-level.
- **Kaam:** seekhne ke liye. Product ke liye nahi.
- **Data:** program se bani 1,500 Hinglish kahaniyan. Koi niji data nahi.
- **Jaanch:** val loss lagbhag 0.24; kabhi-kabhi insaan khud se mil leta hai.
- **Kamzori:** sirf 5 naam, 5 jagah, 5 cheezein jaanta hai. 64 akshar se zyada yaad nahi.
- **Licence aur tareekh:** jo tum chuno, jis din banaya.
### Q61.5
"Shuru se banane mein bahut data, compute aur khaas team lagti hai, aur nateeja maujooda model se kharab aa sakta hai. Pehle prompt aur RAG se kaam karke number dikhate hain. Kami bachi to open weights model ko apne data par fine-tune karenge."
### Q62.1
Memory: 16 x 1 + 4 = 20 arab. Ek token: 2 x 1 + 4 = 6 arab.
### Q62.2
```ml
import torch
from torch import nn

torch.manual_seed(3)
D, E = 16, 8
router = nn.Linear(D, E, bias=False)
for k in (1, 2, 8):
    x = torch.randn(200, D)
    top, kaun = router(x).topk(k, dim=-1)
    w = torch.softmax(top, dim=-1)
    print(f"k={k}: ek token par {k}/{E} expert, "
          f"sabse bade ka wazan {w[:, 0].mean().item():.2f}")
```
k=8 mein hisaab ki bachat zero hai: har token sab expert ke paas gaya. MoE ka matlab hi khatam. k=1 sabse sasta, par ek hi expert ki baat par sab tika hai.
### Q62.3
```python
import numpy as np

def asantulan(ginti):
    hissa = np.array(ginti) / sum(ginti)
    barabar = 1 / len(ginti)
    return float(((hissa - barabar) ** 2).sum())

print(asantulan([50] * 8))
print(round(asantulan([400, 0, 0, 0, 0, 0, 0, 0]), 3))
print(round(asantulan([40, 68, 49, 64, 51, 50, 31, 47]), 3))
```
Training mein aisa hi ek number chhote wazan ke saath loss mein jodte hain. Tab ginti ki jagah router ke chance lete hain, kyunki ginti se gradient nahi nikalta.
### Q62.4
```python
print((448 // 14) ** 2, (896 // 14) ** 2)
```
Lambai aur chaudai dono dugni, isliye token chaar guna. Photo bhejne se pehle utni hi badi rakho jitni kaam ke liye chahiye.
### Q62.5
Jawab tumhare model par tika hai. Dhyan rakho: licence model page ke naam se nahi, usi version ki `LICENSE` file se padhi ho. "Business allowed" ke saath "par..." wali shartein bhi likhi ho.
### R11.1
Text -> tokenizer (BPE) -> token number -> embedding table ki row -> jagah ki jaankari (ya attention mein RoPE) -> L baar block: norm, attention, jodo, norm, feed-forward, jodo -> aakhri norm -> LM head -> logits -> softmax -> agla token -> decode.
### R11.2
```python
from collections import Counter

def ginti(text):
    b = text.encode()
    (x, y), n = Counter(zip(b, b[1:])).most_common(1)[0]
    return bytes([x, y]), n

print(ginti("mama ka makaan"))
```
### R11.3
Model aage ka jawab dekh raha hai, jaise exam mein uttar saamne ho. Likhte waqt aage kuch hota hi nahi, isliye asli kaam mein fail hoga.
### R11.4
```python
V, D, L = 32_000, 512, 8
print(f"{12 * L * D * D + V * D:,}")
```
Lagbhag 4.2 crore. `12` aaya: attention ke 4 aur feed-forward ke 8 matrix-hisse.
### R11.5
Encoder-only: BERT, spam pakadna. Decoder-only: GPT, chat. Encoder-decoder: T5, anuvaad.
### R11.6
RoPE: sinusoidal/learned position. RMSNorm: LayerNorm. SwiGLU: ReLU/GELU wala feed-forward. GQA: poora multi-head (har head ke apne K-V).
### R11.7
Base model text ko aage badhata hai, ho sakta hai aur sawaal likh de. Instruct model jawab deta hai, kyunki use baatcheet ke examples par aur training mili hai.
### R11.8
47 arab x 4 bit = 23.5 GB sirf weights. Upar se KV cache aur baaki jagah bhi chahiye. 24 GB mein nahi aayega, ya bas naam ka aayega. MoE hone se raftaar ko faayda hai, memory ko nahi.
### P11
```python file=kaarkhana.py
import json
import re
from collections import Counter
from chhota_bpe import jodo

ANT = "<ant>"
SHABD = re.compile(r" ?\S+|\s+")            # space shabd ke saath

class Tokenizer:
    def __init__(self, merges=()):
        self.merges, self.vocab = {}, {i: bytes([i]) for i in range(256)}
        for j in merges:
            self._naya(tuple(j))

    def _naya(self, jodi):
        n = len(self.vocab)
        self.merges[jodi] = n
        self.vocab[n] = self.vocab[jodi[0]] + self.vocab[jodi[1]]
        return n

    @property
    def ant(self):
        return len(self.vocab)              # sabse aakhri number

    def train(self, text, kitne):
        shabd = Counter(SHABD.findall(text))
        tod = {w: list(w.encode()) for w in shabd}
        for _ in range(kitne):
            g = Counter()
            for w, ids in tod.items():
                for j in zip(ids, ids[1:]):
                    g[j] += shabd[w]
            if not g or max(g.values()) < 2:
                break
            jodi = max(g, key=lambda j: (g[j], j))   # barabari mein pakka
            n = self._naya(jodi)
            tod = {w: jodo(ids, jodi, n) for w, ids in tod.items()}
        return self

    def _shabd(self, w):
        ids = list(w.encode())
        while len(ids) > 1:
            j = min(zip(ids, ids[1:]),
                    key=lambda j: self.merges.get(j, 1e9))
            if j not in self.merges:
                break
            ids = jodo(ids, j, self.merges[j])
        return ids

    def encode(self, text, special=False):
        out = []
        for i, hissa in enumerate(text.split(ANT) if special else [text]):
            if i:
                out.append(self.ant)
            for w in SHABD.findall(hissa):
                out += self._shabd(w)
        return out

    def decode(self, ids):
        b = b"".join(ANT.encode() if i == self.ant else self.vocab[i]
                     for i in ids)
        return b.decode("utf-8", "replace")

    def save(self, file):
        with open(file, "w") as f:
            json.dump([list(j) for j in self.merges], f)

    @classmethod
    def load(cls, file):
        with open(file) as f:
            return cls(json.load(f))
```

```python
from kaarkhana import Tokenizer

TRAIN = {
    "English": """the shop is open today and the price is low
the train is late today and the platform is full
is the shop open and is the price good
the price of the train ticket is low today""",
    "Hinglish": """dukaan aaj khuli hai aur daam kam hai
train aaj der se hai aur platform bhara hai
kya dukaan khuli hai aur kya daam theek hai
train ki ticket ka daam aaj kam hai""",
    "Hindi": """दुकान आज खुली है और दाम कम है
ट्रेन आज देर से है और प्लेटफॉर्म भरा है
क्या दुकान खुली है और क्या दाम ठीक है
ट्रेन की टिकट का दाम आज कम है""",
}
TEST = {"English": "the ticket shop is open and the train is full",
        "Hinglish": "ticket ki dukaan khuli hai aur train bhari hai",
        "Hindi": "टिकट की दुकान खुली है और ट्रेन भरी है"}

def report(tok):
    for b, t in TEST.items():
        n = len(tok.encode(t))
        print(f"   {b:<9} {n:>3} token, {len(t) / n:.1f} akshar/token")

sab = Tokenizer().train("\n".join(TRAIN.values()), 300)
print(f"sikha: {len(sab.merges)} merge, {sab.ant + 1} tokens")
report(sab)
eng = Tokenizer().train(TRAIN["English"], 300)
print(f"sirf English: {len(eng.merges)} merge")
report(eng)

sab.save("tok.json")
print("save -> load -> same:", all(
    Tokenizer.load("tok.json").encode(t) == sab.encode(t)
    for t in TEST.values()))
```

```python pytest
import pytest
from kaarkhana import ANT, Tokenizer

tok = Tokenizer().train("billi doodh peeti hai " * 9, 40)

TEXTS = ["", " ", "billi  hai\n", "नमस्ते", "\U0001F642 ok", "a<ant>b"]

@pytest.mark.parametrize("t", TEXTS)
def test_gol_chakkar(t):
    assert tok.decode(tok.encode(t)) == t
    assert tok.decode(tok.encode(t, special=True)) == t

def test_user_ka_ant_aam_text_hai():
    assert tok.ant not in tok.encode("hai" + ANT)
    assert tok.encode("hai" + ANT, special=True)[-1] == tok.ant
```
Sirf English par sikha hua tokenizer Hindi ke har akshar ko 3 byte-token mein todta hai: wahi baat jo `cl100k_base` mein dikhi thi. Merge 300 maange the, par itne chhote text mein dohrane wali jodiyan pehle hi khatam ho gayi. Test ke shabd zyada tar training mein the, isliye yeh number asli duniya se behtar dikhenge.
