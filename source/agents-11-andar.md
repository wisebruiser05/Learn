# Part 11: LLM andar se

## 56. Tokenizer andar se: BPE

### Kahani
Raddi wale chacha rozana akhbaar baandhte hain. Pehle din ek-ek akhbaar uthaya. Phir dekha ki "Hindi akhbaar + uska rangeen page" hamesha saath aata hai, to dono ko ek gathri bana diya. Phir do gathriyan bhi saath aane lagi, unhe bhi baandh diya. Ab wahi raddi kam cheezon mein uthti hai. **BPE** text ke saath yahi karta hai: jo jodi sabse zyada saath aaye, use ek tukda bana do.

### Matlab kya hai
Chapter 6 mein tokens gine the. Ab dekho tukde bante kaise hain.

- **BPE** (Byte Pair Encoding) = sabse aam jodi ko jodo, phir dobara gino, phir jodo.
- **Merge** = ek jodna. Merge ki **list aur uska kram** hi tokenizer ka dimaag hai.
- **Vocabulary** = saare tokens ki list. Uska size ek hyperparameter hai.
- **Byte-level** = akshar se nahi, bytes (0 se 255) se shuru karo. Isse duniya ka koi bhi text, emoji bhi, toot sakta hai aur "anjaan akshar" kabhi nahi aata.
- **Special tokens** = text nahi, ishaare. Jaise "text khatam", "ab user bol raha hai".

| Tareeka | Jodi kaise chunta hai | Kahan dikha |
|---|---|---|
| **BPE** | sabse zyada baar aayi jodi jodo | GPT, Llama jaise bahut saare LLM |
| **WordPiece** | woh jodi jo apne hisson ke mukable zyada saath aati hai. Shabd ke andar ke tukde par `##` | BERT |
| **Unigram** | ulta: bahut saare tukdon se shuru karo, kam kaam ke hatao | T5 |

**SentencePiece** ek library hai, tareeka nahi. Uske andar BPE ya Unigram chalta hai. Khaas baat: woh space ko bhi ek akshar (`▁`) maanti hai, isliye bina space wali bhashaon par bhi chalti hai.

### Code
Poora BPE, shuru se. Ise `chhota_bpe.py` mein rakho:

```python lib=chhota_bpe.py
from collections import Counter

def jodo(ids, jodi, naya):
    out, i = [], 0
    while i < len(ids):
        if tuple(ids[i:i + 2]) == jodi:
            out.append(naya)
            i += 2
        else:
            out.append(ids[i])
            i += 1
    return out

class BPE:
    def __init__(self):
        self.merges = {}                            # jodi -> naya number
        self.vocab = {i: bytes([i]) for i in range(256)}

    def train(self, text, kitne):
        ids = list(text.encode("utf-8"))
        for _ in range(kitne):
            ginti = Counter(zip(ids, ids[1:]))
            if not ginti:
                break
            jodi, baar = ginti.most_common(1)[0]
            if baar < 2:                            # ab kuch dohrata nahi
                break
            naya = len(self.vocab)
            self.merges[jodi] = naya
            self.vocab[naya] = self.vocab[jodi[0]] + self.vocab[jodi[1]]
            ids = jodo(ids, jodi, naya)
        return self

    def encode(self, text):
        ids = list(text.encode("utf-8"))
        while len(ids) > 1:                         # purana merge pehle
            jodi = min(zip(ids, ids[1:]),
                       key=lambda j: self.merges.get(j, 1e9))
            if jodi not in self.merges:
                break
            ids = jodo(ids, jodi, self.merges[jodi])
        return ids

    def decode(self, ids):
        return b"".join(self.vocab[i] for i in ids).decode("utf-8", "replace")
```

```python
from chhota_bpe import BPE

text = "billi doodh peeti hai. billi soti hai. kutta doodh peeta hai. " * 5
bpe = BPE().train(text, 20)

for n in range(256, 264):
    print(n, repr(bpe.vocab[n].decode()))

for t in ["billi doodh peeti hai", "billi paani peeti hai", "नदी"]:
    ids = bpe.encode(t)
    print(f"{len(t.encode()):>2} bytes -> {len(ids):>2} tokens",
          [bpe.vocab[i].decode("utf-8", "replace") for i in ids][:9])
    assert bpe.decode(ids) == t
print("ek adhoora token:", repr(bpe.decode([224, 164])))
```

Ab asli kaam wali library `tokenizers`. Ek hi text par teeno tareeke:

```python
from tokenizers import Tokenizer, models, pre_tokenizers, trainers

line = ("khelna khelta khelti khelo padhna padhta padhti padho "
        "likhna likhta likhti likho ") * 20
NAYA = ["<unk>", "<ant>"]
kaam = {
    "BPE": (models.BPE(unk_token="<unk>"),
            trainers.BpeTrainer(vocab_size=32, special_tokens=NAYA,
                                show_progress=False)),
    "WordPiece": (models.WordPiece(unk_token="<unk>"),
                  trainers.WordPieceTrainer(vocab_size=32, special_tokens=NAYA,
                                            show_progress=False)),
    "Unigram": (models.Unigram(),
                trainers.UnigramTrainer(vocab_size=32, special_tokens=NAYA,
                                        unk_token="<unk>",
                                        show_progress=False)),
}
for naam, (model, trainer) in kaam.items():
    t = Tokenizer(model)
    t.pre_tokenizer = (pre_tokenizers.Metaspace() if naam == "Unigram"
                       else pre_tokenizers.Whitespace())
    t.train_from_iterator([line], trainer)
    print(f"{naam:<10}", t.encode("khelta padhna").tokens)
```

**Hindi zyada mehangi kyun padti hai?** Naapte hain:

```python
import tiktoken

vaakya = {"English ": "I am going to school today",
          "Hinglish": "Main aaj school ja raha hoon",
          "Hindi   ": "मैं आज स्कूल जा रहा हूँ"}
for naam in ("cl100k_base", "o200k_base"):
    t = tiktoken.get_encoding(naam)
    print(naam, "vocabulary", t.n_vocab)
    for bhasha, v in vaakya.items():
        print(f"   {bhasha} {len(v)} akshar, {len(v.encode()):>2} bytes, "
              f"{len(t.encode(v)):>2} tokens")
```

### Line by line
- Pehle merge chhoti jodiyan hain. Baad ke merge purane merge ko jodte hain, isliye tukde lambe hote jaate hain. Tokens mein space bhi shamil hai.
- `encode` mein naye text ko **usi kram** mein jodte hain jis kram mein seekha tha. Kram badla to tokens badal jayenge.
- "नदी" training mein nahi thi, isliye uske bytes alag-alag reh gaye. Akele byte ka koi matlab nahi, isliye tuta hua nishaan dikha. Streaming mein aadha akshar aaye to yahi hota hai: poora hone tak ruko, phir dikhao.
- WordPiece ka `##` batata hai ki yeh tukda shabd ke beech ka hai.
- Hindi ka ek akshar UTF-8 mein 3 bytes leta hai, English ka 1. Purane `cl100k_base` ne Hindi kam dekhi thi, isliye 26 tokens lage. Naye `o200k_base` mein vocabulary badi hai aur is vaakya ke Hindi shabd usme hain, isliye 6 hi lage. Matlab mehngai Hindi ki nahi, **tokenizer ki padhai** ki hai.
- Zyada tokens = zyada bill, dheema jawab, aur context window jaldi bharna. Hindi product banate ho to model chunne se pehle yeh number zaroor nikaalo.

Asli tokenizer ek kaam aur karte hain: pehle text ko shabdon mein kaatte hain (**pre-tokenization**), taaki merge do shabdon ke paar na jaye. Hamare chhote wale ne yeh nahi kiya.

### Galti mat karna
User ke text mein special token ko asli mat maanne do. Koi `<|endoftext|>` likh de to model samjhega ki text khatam:

```python
import tiktoken
t = tiktoken.get_encoding("o200k_base")
chaal = "Namaste <|endoftext|>"
print("aam text maana :", t.encode(chaal, disallowed_special=()))
print("ishaara maana  :", t.encode(chaal, allowed_special="all"))
try:
    t.encode(chaal)
except ValueError as e:
    print("default        :", str(e).split("\n")[0][:46])
```

`tiktoken` ka default hi mana kar deta hai, yeh achhi baat hai. User ka text ho to `disallowed_special=()` se use aam text ki tarah todo. `allowed_special="all"` user ke text par kabhi mat lagao: dekho, poora ishaara ek hi asli special token ban gaya.

Aur model ke saath hamesha **usi ka** tokenizer. Doosre ka lagaya to numbers ka matlab hi badal jaata hai: error nahi aata, bas kachra jawab aata hai.

### Yaad rakho
BPE = gino, sabse aam jodi jodo, dohrao. Merge ka kram hi tokenizer hai.

### Practice
Q56.1 `"aaabdaaabac"` par haath se 3 merge karo, phir `BPE` se milao.
Q56.2 `kitne` ko 5, 20 aur 60 rakho. "billi doodh peeti hai" ke tokens kaise badle?
Q56.3 `BPE` ko file mein `save` aur `load` karna sikhao (JSON). Load ke baad encode same aana chahiye.
Q56.4 Streaming mein tokens ek-ek karke aate hain. `dikhao(ids)` likho jo aadha akshar chhupa kar rakhe aur poora hone par hi de.
Q56.5 Vocabulary bahut badi rakhne ke do nuksaan kya hain?

## 57. Shabd se vector, aur kram

### Kahani
Mela dekhne gaye bachche line mein khade hain. Teacher ke paas do cheezein hain: har bachche ka **I-card** (woh kaun hai) aur haath par likha **number** (line mein kahan hai). Sirf I-card ho to pata nahi chalega ki kaun kiske aage tha. "Kutte ne billi ko bhagaya" aur "Billi ne kutte ko bhagaya" mein shabd wahi hain, kahani ulti hai.

### Matlab kya hai
- **Embedding layer** = ek badi table. Row number = token ka number, row = us token ka vector. Shuru mein random, training mein seekhi jaati hai. (Chapter 14 wali embedding poore vaakya ke liye thi. Yeh ek token ke liye hai.)
- **Attention ko kram nahi dikhta.** Uske liye tokens ek thaila hain, line nahi. Isliye jagah alag se batani padti hai.
- **Positional encoding** = jagah ki jaankari vector mein milana.

| Tareeka | Kaise | Dhyan do |
|---|---|---|
| **Sinusoidal** | har jagah ke liye sin aur cos ki alag-alag lehron ka pattern, jodo | seekhna nahi padta (2017 wala Transformer) |
| **Learned** | har jagah ka apna vector, embedding table jaisa | table se lambi jagah par chalega hi nahi (GPT-2) |
| **RoPE** (Rotary) | vector mein kuch jodo mat, use jagah ke hisaab se **ghumao** | attention sirf **doori** dekhta hai. Aaj ke kai open model |

### Code
Embedding layer aur kram ki dikkat:

```ml
import torch
from torch import nn

torch.manual_seed(0)
shabd = {"kutta": 0, "billi": 1, "bhagaya": 2}
emb = nn.Embedding(3, 8)                # 3 shabd, har ek ke 8 number
ek = torch.tensor([shabd[w] for w in "kutta billi bhagaya".split()])
do = torch.tensor([shabd[w] for w in "billi kutta bhagaya".split()])
print("vector ka shape:", tuple(emb(ek).shape))
print("table ki row hi hai:", torch.equal(emb(ek)[0], emb.weight[0]))

def dhyan(x):                           # seedha sa attention
    w = torch.softmax(x @ x.T / 8 ** 0.5, dim=-1)
    return w @ x

a, b = dhyan(emb(ek))[-1], dhyan(emb(do))[-1]       # "bhagaya" ka nateeja
print("bina jagah, dono vaakya same:", torch.allclose(a, b))

jagah = nn.Embedding(3, 8)              # learned position
p = jagah(torch.arange(3))
a, b = dhyan(emb(ek) + p)[-1], dhyan(emb(do) + p)[-1]
print("jagah ke saath same        :", torch.allclose(a, b))
```

Sinusoidal ka pattern:

```ml fig
import torch
import matplotlib.pyplot as plt

def sinusoidal(T, d):
    pos = torch.arange(T)[:, None]
    raftaar = 10000 ** (-torch.arange(0, d, 2) / d)     # tez se dheemi
    pe = torch.zeros(T, d)
    pe[:, 0::2] = torch.sin(pos * raftaar)
    pe[:, 1::2] = torch.cos(pos * raftaar)
    return pe

pe = sinusoidal(50, 32)
print("jagah 0:", pe[0, :6].numpy().round(2))
print("jagah 1:", pe[1, :6].numpy().round(2))
paas, door = pe[10] @ pe[11], pe[10] @ pe[40]
print(f"10 aur 11 ki samaanta {paas:.1f}, 10 aur 40 ki {door:.1f}")
plt.figure(figsize=(6, 3))
plt.imshow(pe.T, aspect="auto", cmap="RdBu")
plt.xlabel("jagah (token number)"); plt.ylabel("vector ka number")
```

**RoPE:** vector ke do-do number ko ghadi ki sui maano aur jagah ke hisaab se ghumao:

```ml
import torch

def rope(x, pos):
    d = x.shape[-1]
    kon = pos * 10000 ** (-torch.arange(0, d, 2) / d)    # har jodi ka kon
    a, b = x[0::2], x[1::2]
    out = torch.empty(d)
    out[0::2] = a * kon.cos() - b * kon.sin()
    out[1::2] = a * kon.sin() + b * kon.cos()
    return out

torch.manual_seed(1)
q, k = torch.randn(8), torch.randn(8)
for pq, pk in [(5, 3), (105, 103), (5, 4)]:
    s = rope(q, pq) @ rope(k, pk)
    print(f"q jagah {pq:>3}, k jagah {pk:>3}, doori {pq - pk}: "
          f"score {s.item():.3f}")
print("lambai badli?", round(q.norm().item(), 3),
      round(rope(q, 5).norm().item(), 3))
```

### Line by line
- Bina jagah ke "bhagaya" ka nateeja dono vaakyon mein bilkul same tha. Model ko pata hi nahi chala kisne kisko bhagaya.
- Tasveer mein upar ki patti tez badalti hai, neeche ki dheere. Jaise ghadi ki second, minute aur ghante wali sui: sab saath dekho to waqt pakka pata chalta hai.
- RoPE mein (5, 3) aur (105, 103) ka score same aaya, kyunki doori dono mein 2 hai. "Do shabd pehle wala" ka matlab vaakya mein kahin bhi ek hi rehta hai.
- Ghumane se vector ki lambai nahi badalti, sirf disha badalti hai.

**Lambe text mein kya tootta hai?** Model 8,000 tokens tak ki jagah par seekha ho to 50,000 waan kon usne kabhi nahi dekha. RoPE wale model ko lamba karne ke liye kon ko khinch kar (**RoPE scaling**) thodi aur training dete hain. Isliye "context badha do" sirf ek setting nahi hai.

### Galti mat karna
Learned position wale model ko uski had se lamba text diya to `index out of range` error aata hai. Yeh saaf error hai, achha hai. Khatarnaak woh haalat hai jahan RoPE wala model had ke baad bhi chup-chaap chalta rehta hai aur jawab bekaar hote jaate hain. Model ki config mein `max_position_embeddings` dekho aur lambai khud jaancho.

### Yaad rakho
Embedding = kaun hai. Position = kahan hai. RoPE = jodo mat, ghumao.

### Practice
Q57.1 Vocabulary 50,000 aur vector 768 ka hai. Embedding table mein kitne parameters? 16-bit mein kitne MB?
Q57.2 `nn.Embedding(4, 8)` wali jagah table ko 5 token ka vaakya do. Kya error aaya?
Q57.3 RoPE mein (7, 7) aur (300, 300) ka score nikalo. Kya dikha, aur kyun?
Q57.4 "Aman ne Riya ko pen diya" ke shabd badal kar ek aur vaakya banao jiska matlab ulta ho. Ek kaam batao jahan kram zaroori nahi.
Q57.5 `rope` ko poori matrix (T, d) par ek saath chalne layak banao, bina loop ke.

## 58. Attention: kaun kisko dekhe

### Kahani
Library mein Riya jaati hai. Uske haath mein ek parchi hai: "dinosaur par kuch chahiye" (**query**). Har kitaab ki peeth par ek label hai (**key**). Label se milaan hua to kitaab ke andar ka maal (**value**) mila. Riya ek hi kitaab nahi leti: jo label zyada mila us se zyada padhti hai, jo thoda mila us se thoda.

### Matlab kya hai
Chapter 5 mein attention ke score haath se diye the. Ab poora hisaab:

- **Query (Q)** = main kya dhoondh raha hoon. **Key (K)** = mere paas kya hai, uska label. **Value (V)** = asli maal.
- Teeno usi token ke vector se, teen alag weight matrix se bante hain. Yeh matrix training mein seekhe jaate hain.
- **Self-attention** = Q, K, V teeno ek hi text se. **Cross-attention** = Q ek jagah se, K aur V doosri jagah se (anuvaad karte waqt asli vaakya ko dekhna).
- **Scaled dot-product** = `softmax(Q @ K / sqrt(d)) @ V`. `sqrt(d)` se bhaag taaki score bahut bade na ho jayein.
- **Causal mask** = aage ke tokens chhupa do. Exam mein agla jawab dekhna mana hai.
- **Multi-head** = ek ki jagah kai chhote attention saath. Koi head pichhla shabd dekhta hai, koi doosri cheez.

| Kism | Kitne K aur V | Kyun |
|---|---|---|
| Multi-head | har head ke apne | sabse mehanga |
| **GQA** (Grouped-Query) | kuch heads mil kar ek jodi baantein | beech ka raasta, aaj bahut aam |
| **MQA** (Multi-Query) | saare heads ki ek hi jodi | sabse kam memory, quality thodi gir sakti hai |

**Flash attention** koi naya formula nahi hai. Yeh wahi hisaab GPU par samajhdaari se karne ka tareeka hai: poori T x T table memory mein likhe bina, chhote tukdon mein. Jawab wahi, memory kam, raftaar zyada.

### Code
Shuru se, phir PyTorch se milaan:

```ml
import torch
from torch.nn import functional as F

def attention(q, k, v, causal=False):
    score = q @ k.transpose(-2, -1) / k.shape[-1] ** 0.5
    if causal:
        T = q.shape[-2]
        aage = torch.ones(T, T, dtype=torch.bool).triu(1)
        score = score.masked_fill(aage, float("-inf"))
    w = torch.softmax(score, dim=-1)
    return w @ v, w

torch.manual_seed(0)
x = torch.randn(4, 8)                        # 4 token, 8 number
Wq, Wk, Wv = (torch.randn(8, 8) for _ in range(3))
out, w = attention(x @ Wq, x @ Wk, x @ Wv, causal=True)
print(w.numpy().round(2))
asli = F.scaled_dot_product_attention(x @ Wq, x @ Wk, x @ Wv,
                                      is_causal=True)
print("PyTorch jaisa:", torch.allclose(out, asli, atol=1e-5))

d = 512                                      # sqrt(d) kyun?
s = torch.randn(6, d) @ torch.randn(d)
print("bina bhaag :", torch.softmax(s, 0).numpy().round(2))
print("bhaag ke baad:", torch.softmax(s / d ** 0.5, 0).numpy().round(2))
```

Weights random hon to dekhne mein maza nahi. Ek chhota attention **sikhate** hain. Kaam: 5 bachchon ke naam aur unke number diye hain, aakhir mein ek naam poochha. Uska number batao.

```ml
import torch
from torch import nn

torch.manual_seed(0)
NAAM = ["Riya", "Aman", "Dadi", "Meena", "Kabir", "Tara", "Zoya", "Veer"]
naam_e, ank_e = nn.Embedding(8, 32), nn.Embedding(11, 32)  # 10 = "?"
Q, K, V = (nn.Linear(32, 32, bias=False) for _ in range(3))
head = nn.Linear(32, 10)
hisse = nn.ModuleList([naam_e, ank_e, Q, K, V, head])

def data(B):
    naam = torch.rand(B, 8).argsort(1)[:, :5]        # 5 alag naam
    ank = torch.randint(10, (B, 5))
    kaun = torch.randint(5, (B, 1))
    return naam, ank, naam.gather(1, kaun), ank.gather(1, kaun)[:, 0]

def chalao(naam, ank, poochha):
    x = naam_e(naam) + ank_e(ank)
    q = naam_e(poochha) + ank_e(torch.full_like(poochha, 10))
    w = torch.softmax(Q(q) @ K(x).transpose(1, 2) / 32 ** 0.5, -1)
    return head(w @ V(x))[:, 0], w[:, 0]

opt = torch.optim.Adam(hisse.parameters(), lr=0.01)
for step in range(400):
    naam, ank, p, sahi = data(128)
    loss = nn.functional.cross_entropy(chalao(naam, ank, p)[0], sahi)
    opt.zero_grad(); loss.backward(); opt.step()

naam, ank, p, sahi = data(1000)
out, w = chalao(naam, ank, p)
print(f"naye sawaalon par sahi: {(out.argmax(1) == sahi).float().mean():.0%}")
print("poochha:", NAAM[p[0, 0]], "| jawab:", out[0].argmax().item())
for n, a, d in zip(naam[0], ank[0], w[0]):
    print(f"  {NAAM[n]:<6} {a.item()}  dhyan {d.item():.0%}")
```

Multi-head, aur GQA se kitni memory bachti hai:

```ml
import torch
from torch.nn import functional as F

B, T, D, H = 1, 6, 32, 4
x = torch.randn(B, T, D)
def heads(z, n):                      # (B, T, n*8) -> (B, n, T, 8)
    return z.view(B, T, n, D // H).transpose(1, 2)

for naam, kv in [("multi-head", 4), ("GQA", 2), ("MQA", 1)]:
    q = heads(torch.nn.Linear(D, D)(x), H)
    k = heads(torch.nn.Linear(D, kv * 8)(x), kv)
    v = heads(torch.nn.Linear(D, kv * 8)(x), kv)
    kk, vv = (z.repeat_interleave(H // kv, dim=1) for z in (k, v))
    out = F.scaled_dot_product_attention(q, kk, vv, is_causal=True)
    out = out.transpose(1, 2).reshape(B, T, D)
    print(f"{naam:<10} K+V numbers rakhne hain: {k.numel() + v.numel():>3}"
          f"  output {tuple(out.shape)}")
```

### Line by line
- Mask ke baad table ka upar-daayan hissa 0 hai: pehla token sirf khud ko dekhta hai, doosra do ko. Har row ka jod 1.
- `-inf` softmax ke baad theek 0 banta hai. Softmax ke **baad** 0 karoge to jod 1 nahi rahega.
- `sqrt(d)` ke bina softmax ne 6 mein se 4 token ko seedha 0 de diya. Bhaag ke baad sabko kuch na kuch mila. Score bahut bade hon to gradient bahut chhota ho jaata hai aur seekhna atak jaata hai.
- Seekhe hue attention ne poochhe gaye naam par lagbhag saara dhyan lagaya. Humne "naam milao" kahin nahi likha, usne loss kam karte-karte seekha.
- GQA aur MQA mein output ka shape wahi hai, par K aur V kam rakhne padte hain. Yeh bachat Chapter 65 (KV cache) mein bahut kaam aayegi.

**Kharcha:** T token ho to T x T score. Text dugna, hisaab chaar guna. Isiliye lamba context mehanga hai.

### Galti mat karna
Attention ka number dekh kar "model ne isi wajah se yeh jawab diya" mat bolo. Ek model mein bahut saari layers aur heads hote hain, aur MLP bhi. Ek head ki tasveer poora kaaran nahi hai. Debug ka ishaara maano, saboot nahi.

Code mein aam galti: mask ulta lagana (`tril` ki jagah `triu`). Training loss bahut jaldi 0 ke paas pahunch jaye to khush mat ho, shak karo: model aage ka jawab dekh raha hai.

### Yaad rakho
Q poochhta hai, K milata hai, V deta hai. Mask aage dekhne nahi deta.

### Practice
Q58.1 `softmax(Q @ K / sqrt(d)) @ V` mein har hisse ka library wali kahani mein kya matlab hai?
Q58.2 `attention` se mask ka test likho: aakhri token badlo, pehle ke outputs badalne nahi chahiye.
Q58.3 Causal mask BERT mein kyun nahi hota?
Q58.4 `attention` ko cross-attention ki tarah chalao: 3 query, 5 key. `w` ka shape pehle batao, phir dekho.
Q58.5 Model mein 32 heads hain aur 8 K-V groups. K-V memory multi-head ke mukable kitni?

## 59. Transformer block

### Kahani
Dadi ka achaar kai haathon se guzarta hai. Har jagah **asli achaar ka dabba saath chalta hai** aur har insaan usme bas thoda kuch jodta hai: koi namak, koi mirch. Koi galti kare to bhi asli swaad bacha rehta hai. Aur har kadam se pehle Dadi chamach se naap barabar karti hain. Transformer ka block bhi yahi do cheezein karta hai: **jodo, badlo mat** aur **naap barabar rakho**.

### Matlab kya hai
Ek block = attention + feed-forward, dono ke aas-paas do suraksha:

```text
x --+--> norm --> attention ----(+)--+--> norm --> feed-forward --(+)--> x
    |                            ^   |                             ^
    +--------- seedha rasta -----+   +--------- seedha rasta ------+
```

- **Residual connection** = `x + kaam(x)`. Purana x seedha aage jaata hai. Isse 100 layer ke paar bhi gradient pahunchta hai.
- **LayerNorm** = har token ke vector ka average 0 aur phailaav 1 karo. **RMSNorm** = sirf size barabar karo, average mat ghatao. Sasta, aur kai naye LLM mein yahi hai.
- **Feed-forward** (MLP) = har token par alag se chhota network. Attention tokens ko aapas mein milata hai, feed-forward har token par "sochta" hai. Aam taur par sabse zyada parameters yahin hote hain.
- **GELU** = ReLU ka naram roop. **SwiGLU** = ek hissa maal, doosra hissa **darwaza** (gate) jo tay karta hai kitna maal jaye.
- **LM head** = aakhri layer jo vector ko har token ke liye ek number deti hai. Yeh numbers **logits** hain.

Teen khandaan:

| Khandaan | Kaun kisko dekhta hai | Example | Kaam |
|---|---|---|---|
| **Encoder-only** | sab sabko, aage bhi peeche bhi | BERT | samajhna: classification, embeddings, NER |
| **Decoder-only** | sirf peeche | GPT, Llama | likhna. Aaj ke zyada tar LLM |
| **Encoder-decoder** | encoder poora padhta hai, decoder cross-attention se dekh kar likhta hai | T5 | anuvaad, summary |

### Code
Norm, residual aur SwiGLU, apne haath se:

```ml
import torch
from torch import nn
from torch.nn import functional as F

x = torch.tensor([[1.0, 2.0, 3.0, 10.0]])
layer = (x - x.mean(-1, keepdim=True)) / x.std(-1, keepdim=True,
                                               correction=0)
rms = x / x.pow(2).mean(-1, keepdim=True).sqrt()
print("LayerNorm", layer.numpy().round(2),
      torch.allclose(layer, nn.LayerNorm(4)(x), atol=1e-4))
print("RMSNorm  ", rms.numpy().round(2),
      torch.allclose(rms, nn.RMSNorm(4)(x), atol=1e-4))

class SwiGLU(nn.Module):
    def __init__(s, d, h):
        super().__init__()
        s.maal, s.gate = nn.Linear(d, h), nn.Linear(d, h)
        s.out = nn.Linear(h, d)
    def forward(s, x):
        return s.out(F.silu(s.gate(x)) * s.maal(x))    # darwaza * maal

print("SwiGLU", tuple(SwiGLU(4, 16)(x).shape))

def pehli_layer_ka_gradient(residual, layers=50):
    torch.manual_seed(0)
    net = [nn.Linear(32, 32) for _ in range(layers)]
    h = torch.randn(8, 32)
    for f in net:
        h = h + torch.tanh(f(h)) / 10 if residual else torch.tanh(f(h))
    h.sum().backward()
    return net[0].weight.grad.abs().mean().item()

for r in (False, True):
    print(f"residual={r!s:<5} pehli layer tak gradient "
          f"{pehli_layer_ka_gradient(r):.0e}")
```

Teeno khandaan `transformers` library mein. Hum chhote **random** model banate hain, download kuch nahi:

```ml
import torch
from transformers import (BertConfig, BertModel, GPT2Config,
                          GPT2LMHeadModel, T5Config,
                          T5ForConditionalGeneration)

torch.manual_seed(0)
bert = BertModel(BertConfig(vocab_size=100, hidden_size=32,
                            num_hidden_layers=2, num_attention_heads=4,
                            intermediate_size=64)).eval()
gpt = GPT2LMHeadModel(GPT2Config(vocab_size=100, n_embd=32, n_layer=2,
                                 n_head=4, n_positions=16)).eval()
t5 = T5ForConditionalGeneration(T5Config(
    vocab_size=100, d_model=32, d_kv=8, d_ff=64, num_layers=2,
    num_heads=4, decoder_start_token_id=0)).eval()

a = torch.tensor([[5, 6, 7, 8]])
b = torch.tensor([[5, 6, 7, 99]])              # sirf aakhri token badla
with torch.no_grad():
    f = lambda m, i: m(i).last_hidden_state[0, 0]
    print("BERT: pehle token ka vector badla?",
          not torch.allclose(f(bert, a), f(bert, b), atol=1e-5))
    print("GPT : pehle token ka vector badla?",
          not torch.allclose(f(gpt.transformer, a),
                             f(gpt.transformer, b), atol=1e-5))
    print("GPT logits:", tuple(gpt(a).logits.shape))
    print("T5 logits :", tuple(t5(input_ids=a, decoder_input_ids=b[:, :2])
                               .logits.shape))
```

Parameters ginna. Pehle formula, phir asli GPT-2 (chhota wala) se milaan. `meta` device par model ka sirf naksha banta hai, memory nahi lagti:

```ml
import torch
from transformers import GPT2Config, GPT2LMHeadModel

def gino(V, T, D, L):
    attention = (D * 3 * D + 3 * D) + (D * D + D)     # QKV, phir output
    mlp = (D * 4 * D + 4 * D) + (4 * D * D + D)
    norm = 2 * 2 * D
    hisse = {"embedding": V * D + T * D, "attention": L * attention,
             "feed-forward": L * mlp, "norm": L * norm + 2 * D}
    return hisse, sum(hisse.values())

hisse, kul = gino(V=50257, T=1024, D=768, L=12)
for k, n in hisse.items():
    print(f"{k:<13}{n:>12,}  {n / kul:.0%}")
print(f"{'kul':<13}{kul:>12,}")
with torch.device("meta"):
    m = GPT2LMHeadModel(GPT2Config())
print("library       ", f"{sum(p.numel() for p in m.parameters()):,}")
```

### Line by line
- LayerNorm aur RMSNorm dono ne 10 wale bade number ko kaabu mein kiya. Hamara hisaab PyTorch se mila.
- Bina residual ke 50 layer ke baad pehli layer tak pahunchne wala gradient lagbhag gayab ho gaya. Wahan tak seekhna pahunchta hi nahi. Residual ke saath zinda raha.
- BERT mein aakhri token badla to **pehle** token ka vector bhi badla: woh aage bhi dekhta hai. GPT mein nahi badla: causal mask.
- GPT ke logits `(1, 4, 100)`: 1 text, 4 jagah, har jagah 100 tokens ke number. Agla token chunne ke liye sirf **aakhri** jagah chahiye. Training mein saari jagah kaam aati hain, isiliye ek hi vaakya se kai sabak milte hain.
- GPT-2 mein LM head ke alag parameters nahi gine, kyunki woh embedding table hi dobara use karta hai. Ise **weight tying** kehte hain.

### Galti mat karna
Kaam samajhne ka ho (10 lakh email ka label) to aadat se bada decoder LLM mat utha lo. Encoder wala chhota model fine-tune karke wahi kaam aksar bahut kam kharche mein ho jaata hai. Aur `model.eval()` mat bhoolo: training mode mein dropout chalta rehta hai aur har baar alag jawab aata hai.

### Yaad rakho
Block = norm, attention, jodo, norm, feed-forward, jodo. Isi ko L baar dohrao, aakhir mein LM head.

### Practice
Q59.1 Attention aur feed-forward ka kaam ek-ek line mein batao. Kaun tokens ko aapas mein milata hai?
Q59.2 `gino` se D=1024, L=24 ka model gino. Feed-forward ka hissa kitna percent?
Q59.3 In kaamon ke liye khandaan chuno: chatbot, spam pakadna, Hindi se English, search ke embeddings.
Q59.4 Bina LM head ka weight alag rakhe (tying hata kar) GPT-2 mein kitne parameters badhenge?
Q59.5 `pehli_layer_ka_gradient` ko 5, 20, 50 layers par dono tarah chalao. Kya pattern dikha?

## 60. Mini GPT: khud banao

### Kahani
Aman ne asli rail engine ke baare mein bahut padha. Phir ek din papa ke saath lakdi ka chhota engine banaya: wahi pahiye, wahi patri, bas chhota. Uske baad asli engine dekha to har purza pehchan mein aaya. Aaj hum lakdi wala GPT banayenge. Asli wale mein purze yahi hain, bas ginti aur data bahut zyada.

### Matlab kya hai
- Hamara model **character-level** hai: 1 token = 1 akshar. Vocabulary bas do darjan ke aas-paas.
- **Block size** = ek baar mein kitne token dekh sakta hai. Yahi context window hai.
- Training ka sawaal-jawab text khud deta hai: input `billi s`, sahi jawab `illi so`. Ek akshar khiska do, bas.
- **Checkpoint** = seekhe hue weights ko file mein rakhna.

### Code
Model, poora ek file mein. Har line Chapter 57, 58, 59 se aayi hai:

```python lib=mini_gpt.py
import torch
from torch import nn
from torch.nn import functional as F

class Block(nn.Module):
    def __init__(s, D, H):
        super().__init__()
        s.H = H
        s.n1, s.n2 = nn.LayerNorm(D), nn.LayerNorm(D)
        s.qkv, s.out = nn.Linear(D, 3 * D), nn.Linear(D, D)
        s.ff = nn.Sequential(nn.Linear(D, 4 * D), nn.GELU(),
                             nn.Linear(4 * D, D))

    def forward(s, x):
        B, T, D = x.shape
        q, k, v = (s.qkv(s.n1(x)).view(B, T, 3, s.H, D // s.H)
                   .permute(2, 0, 3, 1, 4))
        y = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + s.out(y.transpose(1, 2).reshape(B, T, D))
        return x + s.ff(s.n2(x))

class MiniGPT(nn.Module):
    def __init__(s, V, T=64, D=64, H=4, L=2):
        super().__init__()
        s.T = T
        s.tok, s.pos = nn.Embedding(V, D), nn.Embedding(T, D)
        s.blocks = nn.ModuleList(Block(D, H) for _ in range(L))
        s.norm, s.head = nn.LayerNorm(D), nn.Linear(D, V, bias=False)

    def forward(s, ids):
        x = s.tok(ids) + s.pos(torch.arange(ids.shape[1]))
        for b in s.blocks:
            x = b(x)
        return s.head(s.norm(x))                    # logits

@torch.no_grad()
def likho(model, ids, kitne, temp=0.7):
    x = torch.tensor([ids])
    for _ in range(kitne):
        logits = model(x[:, -model.T:])[0, -1]      # sirf aakhri jagah
        p = torch.softmax(logits / temp, dim=-1)
        x = torch.cat([x, torch.multinomial(p, 1)[None]], dim=1)
    return x[0].tolist()
```

Data. Internet se kuch nahi laate, chhoti kahaniyan khud banate hain:

```python lib=mini_data.py
import random
import torch
from torch.nn import functional as F
from mini_gpt import MiniGPT

def kahaniyan(n, seed=0):
    r = random.Random(seed)
    kaun = ["riya", "aman", "dadi", "billi", "meena"]
    kahan = ["bazaar", "school", "mela", "nadi", "chhat"]
    kya = ["aam", "roti", "doodh", "kela", "laddu"]
    out = []
    for _ in range(n):
        a, b = r.sample(kaun, 2)                    # hamesha do alag log
        k, j = r.choice(kya), r.choice(kahan)
        out.append(r.choice([
            f"{a} {j} gayi. wahan {b} mili. {a} ne {b} ko {k} diya.",
            f"{a} ko {k} pasand hai. {b} ko nahi. {b} {j} gayi.",
            f"{j} par {a} so rahi thi. {b} ne {a} ka {k} khaya."]))
    return "\n".join(out)

text = kahaniyan(1500)
akshar = sorted(set(text))
stoi = {c: i for i, c in enumerate(akshar)}
encode = lambda s: [stoi[c] for c in s]
decode = lambda ids: "".join(akshar[i] for i in ids)
ids = torch.tensor(encode(text))
n = int(0.9 * len(ids))
train, val = ids[:n], ids[n:]

def batch(d, T=64, B=24):
    i = torch.randint(len(d) - T - 1, (B,))
    return (torch.stack([d[j:j + T] for j in i]),
            torch.stack([d[j + 1:j + T + 1] for j in i]))   # 1 khiska hua

def galti(model, d):
    x, y = batch(d)
    return F.cross_entropy(model(x).flatten(0, 1), y.flatten())

def sikhao(steps=600, seed=0, dikhao=False):
    torch.manual_seed(seed)
    model = MiniGPT(len(akshar))
    opt = torch.optim.AdamW(model.parameters(), lr=3e-3)
    for s in range(steps + 1):
        loss = galti(model, train)
        opt.zero_grad(); loss.backward(); opt.step()
        if dikhao and s % 150 == 0:
            with torch.no_grad():
                v = galti(model, val).item()
            print(f"step {s:>3}: train {loss.item():.2f}, val {v:.2f}")
    return model.eval()
```

Ab chalao. Pehle bina seekha model, phir seekha hua:

```ml
import math
import torch
from mini_data import akshar, decode, encode, ids, sikhao, train
from mini_gpt import MiniGPT, likho

torch.manual_seed(0)
kachcha = MiniGPT(len(akshar))
print("akshar:", len(akshar), "| text:", len(ids), "| parameters:",
      sum(p.numel() for p in kachcha.parameters()))
print("andaza lagane wala loss:", round(math.log(len(akshar)), 2))
print("bina seekhe:", repr(decode(likho(kachcha, encode("riya "), 40))))

model = sikhao(600, dikhao=True)
torch.save(model.state_dict(), "mini.pt")
torch.manual_seed(1)
print(decode(likho(model, encode("\nriya "), 230)).strip())
```

Rata ya seekha? Checkpoint kholo aur jaancho:

```ml
import re
import torch
from mini_data import akshar, decode, encode, text
from mini_gpt import MiniGPT, likho

model = MiniGPT(len(akshar))
model.load_state_dict(torch.load("mini.pt", weights_only=True))
model.eval()

purani = set(text.split("\n"))
for temp in (0.2, 0.7, 1.5):
    torch.manual_seed(2)
    out = decode(likho(model, encode("\n"), 1500, temp)).split("\n")[1:-1]
    nayi = [l for l in out if l not in purani]
    khud = [l for l in out if (m := re.match(
        r"(\w+) \w+ gayi\. wahan (\w+) mili", l)) and m[1] == m[2]]
    print(f"temp {temp}: {len(out)} kahani, {len(nayi)} nayi, "
          f"{len(khud)} mein insaan khud se mila")
    print("   ", out[0][:66])
```

### Line by line
- Shuru ka loss `log(akshar ki ginti)` ke paas hota hai: model sabko barabar chance de raha hai. Tumhare model ka pehla loss isse bahut alag ho to kahin code mein galti hai. Yeh jaanch hamesha karo.
- Train aur val loss saath-saath gire, isliye yahan overfitting nahi dikhi.
- 600 kadam mein model ne spelling, space, full stop aur vaakya ka dhaancha seekh liya. Kisi ne use Hinglish ka grammar nahi bataya.
- Doosre program mein kai kahaniyan **nayi** hain: data mein thi hi nahi. Par dekho, kahin-kahin insaan khud se hi mil liya, jaise upar "riya chhat gayi. wahan riya mili". Data mein aisa kabhi nahi tha. Bhasha sahi, baat galat. Yahi chhota sa **hallucination** hai.
- `weights_only=True`: kisi aur ki `.pt` file mein khatarnaak code chhupa ho sakta hai. Yeh option sirf numbers kholta hai. Kaam par `safetensors` file behtar hai.

Asli LLM se farak: token akshar nahi BPE, parameters lakh nahi arabon mein, data ek chhoti file nahi internet ka bada hissa. Loop yahi hai.

### Galti mat karna
Loss 0.2 dekh kar "model taiyaar" mat bolo. Loss sirf batata hai ki text data jaisa lagta hai. Khud se milne wali kahani loss mein nahi dikhi, humne alag **jaanch** likhi tab pakdi gayi. Har model ke liye apne kaam ki jaanch khud likho.

### Yaad rakho
Khiska hua text hi sawaal aur jawab hai. Block x L, cross-entropy, AdamW: yahi GPT hai.

### Practice
Q60.1 Model mein `D=32, L=1` rakho. Parameters aur val loss kitne aaye?
Q60.2 Input `riya mela` ho to training ke liye sahi jawab (target) kya hoga? Kitne sawaal ek saath mile?
Q60.3 `likho` mein `model.T` wala tukda hata do aur 100 token likhwao. Kya hua aur kyun?
Q60.4 Model se `dadi ko` ke baad ke 5 sabse sambhav akshar aur unke chance nikaalo.
Q60.5 "Insaan khud se mila" wali galti kam karne ke teen tareeke socho.

## 61. Pre-training: badi padhai

### Kahani
Meena didi UPSC ki taiyaari karti hai. Pehle saal bhar bas padhna: akhbaar, kitaabein, sab kuch. Kisi ne sawaal nahi poochha. Padhne se pehle usne raddi alag ki, ek hi khabar ki 10 copy phenki, aur jo asli exam paper leak hua tha use haath nahi lagaya, nahi to mock test jhootha hota. Phir coaching mein seekha ki jawab **kaise** dena hai. LLM ki pehli badi padhai **pre-training** hai.

### Matlab kya hai
- **Self-supervised** = label insaan nahi lagata, text khud sawaal aur jawab hai (Chapter 60).
- **Data collection** = web, kitaabein, code. Phir **cleaning** (menu, ads, kachra hatao), **dedup** (copy hatao), aur niji ya bina haq ka data hatao.
- **Contamination** = test ke sawaal training data mein mil gaye. Number achha, bharosa zero.
- **Scaling laws** = data, parameters aur compute badhane se loss ek andaze layak tareeke se ghatta hai. 2022 ke Chinchilla paper ki seekh: model dugna to tokens bhi dugne. Us model mein 70 arab parameters par lagbhag 1.4 lakh crore (1.4 trillion) tokens the, yaani kareeb 20 token har parameter par.
- **FLOPs** = kitne guna-jod karne padenge. Andaza: `6 x parameters x tokens`.
- **Distributed training** = kaam kai GPU mein baantna. Data baanto (har GPU ka alag batch), ya model baanto (layers ya matrix ke tukde).
- **Mixed precision** = zyada hisaab chhote number (16-bit) mein, naazuk hisaab 32-bit mein.
- **Emergent behaviour** = kuch kaam chhote model mein bilkul nahi, bade mein achanak dikhte hain. Is par **behas** hai: ek paper ne dikhaya ki kai baar yeh "achanak" naapne ke tareeke se aata hai, naram metric lo to badhat dheere-dheere dikhti hai.

| | **Base model** | **Instruct model** |
|---|---|---|
| Kab banta hai | pre-training ke baad | uske baad ki training se (Chapter 72, 74) |
| "Bharat ki rajdhani kya hai?" | aur aise hi sawaal likh sakta hai | "Dilli" |
| Kab lo | khud fine-tune karna ho | app banana ho |

- **Knowledge cutoff** = data yahan tak ka tha. Uske baad ki baat model ko nahi pata, RAG ya search do.
- **Model card** = model ka parcha: kis kaam ka, kis data par, kahan kamzor, kaunsi licence.

### Code
Data saaf karna. Asli pipeline mein yahi kadam karodon page par chalte hain:

```python
import hashlib
import re

pages = [
    "Home | Login | Cart",
    "Billi doodh peeti hai aur phir dhoop mein so jaati hai roz.",
    "billi doodh peeti hai  aur phir dhoop mein so jaati hai roz.",
    "Billi doodh peeti hai aur phir dhoop mein so jaati hai aaj.",
    "Call Riya at 9876543210 for the best offer in your city today.",
    "Nadi pahaad se nikalti hai aur lambi yatra ke baad samudra jaati.",
    "Sawaal: 17 aur 28 ka jod kitna hota hai? Jawab: 45 hota hai.",
]
test_set = ["17 aur 28 ka jod kitna hota hai?"]

def saaf(t):
    t = re.sub(r"\b\d{10}\b", "<PHONE>", t)
    return re.sub(r"\s+", " ", t).strip()

def tukde(t, n=3):                       # n shabd ke khiskte tukde
    w = re.findall(r"\w+", t.lower())
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}

def milta(a, b):                         # Jaccard: saanjha / kul
    return len(a & b) / max(len(a | b), 1)

rakhe, dekhe = [], set()
leak = [tukde(q) for q in test_set]
for p in map(saaf, pages):
    h = hashlib.sha256(p.lower().encode()).hexdigest()
    s = tukde(p)
    if len(p.split()) < 5 or p.count("|") > 1:
        kaaran = "menu ya kachra"
    elif h in dekhe:
        kaaran = "hubahu copy"
    elif any(milta(s, tukde(r)) > 0.6 for r in rakhe):
        kaaran = "lagbhag copy"
    elif any(len(s & q) / len(q) > 0.5 for q in leak):
        kaaran = "test ka sawaal (contamination)"
    else:
        kaaran = None
        rakhe.append(p)
    dekhe.add(h)
    print(f"{kaaran or 'RAKHA':<31}| {p[:38]}")
```

Kitna data, kitna compute, kitna paisa. GPU ki raftaar aur daam yahan **nakli** hain:

```python
def yojana(param_arab, gpu, token_per_param=20):
    N = param_arab * 1e9
    D = N * token_per_param
    flops = 6 * N * D
    asli_raftaar = 1e15 * 0.4            # nakli GPU, 40% hi kaam aata hai
    ghante = flops / asli_raftaar / 3600
    return D, flops, ghante / gpu / 24, ghante * 200   # Rs 200/ghanta

for p, gpu in [(0.1, 1), (1, 8), (8, 512), (70, 4096)]:
    D, f, din, paisa = yojana(p, gpu)
    print(f"{p:>4}B: {D / 1e9:>6.0f} arab token, {f:.0e} FLOPs, "
          f"{gpu:>4} GPU par {din:>5.2f} din, Rs {paisa:,.0f}")
```

Distributed training aur mixed precision ka asli idea:

```ml
import torch
from torch import nn

torch.manual_seed(0)
net = nn.Linear(4, 1)
X, y = torch.randn(8, 4), torch.randn(8, 1)

def gradient(X, y):
    net.zero_grad()
    ((net(X) - y) ** 2).mean().backward()
    return net.weight.grad.clone()

ek_gpu = gradient(X, y)                          # poora batch
do_gpu = (gradient(X[:4], y[:4]) + gradient(X[4:], y[4:])) / 2
print("do GPU ka average = ek bada batch:",
      torch.allclose(ek_gpu, do_gpu, atol=1e-6))

chhota = torch.tensor(1e-8)                      # chhota sa gradient
print("FP16 mein  :", chhota.to(torch.float16).item())
print("BF16 mein  :", f"{chhota.to(torch.bfloat16).item():.1e}")
scale = 65536.0                                  # loss scaling
bada = (chhota * scale).to(torch.float16)
print("scale karke:", f"{(bada.float() / scale).item():.1e}")
print("FP16 ki had:", torch.tensor(70000.0).to(torch.float16).item())

with torch.autocast("cpu", dtype=torch.bfloat16):    # asli tareeka
    print("autocast:", net(X).dtype, "| weights:", net.weight.dtype)
```

### Line by line
- Doosri copy hubahu nahi thi (space aur bade akshar ka farak), par `saaf` aur `lower` ke baad pakdi gayi. Teesri mein sirf aakhri shabd alag tha, use Jaccard ne pakda. Karodon page par har jodi nahi milate, **MinHash** naam ka tez andaza lagate hain.
- Phone number hata, par line reh gayi. Asli pipeline mein aisi line quality filter bhi hatayega.
- Dedup se model ratta kam maarta hai, aur compute bekaar nahi jaata.
- `yojana`: parameters 10 guna, to FLOPs 100 guna, kyunki data bhi 10 guna. Isiliye shuru se LLM banana lagbhag kabhi tumhari team ka kaam nahi hoga. Tum base ya instruct model **lete** ho.
- Do GPU ke gradient ka average theek utna hi hai jitna ek bade batch ka. Yahi **data parallel** hai.
- FP16 mein chhota gradient 0 ban gaya, yaani seekhna gayab. Pehle bada karo, baad mein wapas chhota: yeh **loss scaling** hai. **BF16** bade-chhote number zyada sambhalta hai, bas baareeki kam hai, isliye aksar scaling nahi chahiye.

### Galti mat karna
Base model ko chatbot mein mat laga do. "Naam ke aage `-base` tha, chhota laga, le liya" aur app sawaal ka jawab dene ki jagah aur sawaal likhne laga. Model card padho: base ya instruct, cutoff kab ka, licence kya, kis bhasha par jaancha gaya. Card mein yeh sab na ho to woh bhi ek jawab hai.

### Yaad rakho
Achha data, sahi size, bahut compute. Pre-training gyaan deti hai, baad ki training tameez.

### Practice
Q61.1 `pages` mein ek page jodo jo asli hai par galti se "lagbhag copy" mein hat jaye. Had badal kar theek karo.
Q61.2 3B model ke liye Chinchilla ke hisaab se kitne token? 6ND se FLOPs?
Q61.3 Benchmark par model 95% laaya, par tumhare naye sawaalon par 60%. Kya shak hoga, kaise jaanchoge?
Q61.4 Ek chhoti model card likho apne Chapter 60 wale mini GPT ke liye. 6 line.
Q61.5 Tumhari company poochhti hai "apna LLM shuru se banayein?" Teen line ka jawab do.

## 62. Naye dhaanche: MoE aur dost

### Kahani
Shaadi mein 8 halwai hain: ek jalebi ka, ek dosa ka, ek chaat ka. Har mehmaan ki plate har halwai ke paas nahi jaati. Darwaze par khada aadmi (**router**) dekh kar bolta hai "aap dosa aur chaat wale ke paas jaiye". Tankhwah aathon ki deni padti hai, par ek plate par kaam sirf do ka. **Mixture of Experts** yahi hai.

### Matlab kya hai
- **MoE** (Mixture of Experts) = block ke feed-forward ki jagah kai feed-forward (**experts**). Router har token ke liye kuch hi chunta hai. Mixtral 8x7B ke paper mein: har layer mein 8 expert, har token ke liye 2. Kul 47 arab parameters, par ek token ke liye kareeb 13 arab hi kaam karte hain.
- Matlab: **hisaab** kam, par **memory** poori. Saare expert GPU mein hone chahiye.
- **Small language model** (SLM) = kam parameters wala model. Pakki had nahi hai. Phone ya laptop par chalne layak, ek kaam par fine-tune karo to bahut achha.
- **Long context** = lakhon tokens ki mez. Chal jaana aur **achha** chalna alag baatein hain.
- **Sliding window attention** = har token sirf pichhle W tokens dekhe. Hisaab T x T se ghat kar T x W.
- **State-space models** (SSM, jaise Mamba) = poori purani baat ki jagah ek tay size ki **yaad** rakho aur har token par use badlo. Lambe text par sasta, par baareek purani baat yaad rakhna mushkil. Aajkal kuch model attention aur SSM dono milate hain.
- **Multimodal model** = text ke saath photo, awaaz bhi. Photo ko chhote chaukor tukdon (**patches**) mein kaat kar har tukde ko ek token jaisa bana dete hain. Poora Chapter 83 mein.
- **Diffusion language model** = ek-ek token likhne ki jagah, poora jawab dhaka hua (mask) shuru karo aur har daur mein kuch jagah kholo. LLaDA paper isi tareeke ka hai.

**Open weights ki licence** (Chapter 11 se aage):

| Licence | Mota-mota matlab |
|---|---|
| **Apache 2.0**, **MIT** | business mein bhi use karo, badlo, bas notice rakho |
| Company ki apni licence (jaise Llama ki) | shartein hain: use ki had, naam dikhana, bahut badi company ke liye alag ijaazat |
| Research-only / non-commercial | seekhne ke liye theek, product mein nahi |

Ek hi company ke do model ki licence alag ho sakti hai. OSI (open source ki paribhasha rakhne wali sanstha) ke hisaab se "open source AI" mein weights ke saath code aur training data ki poori jaankari bhi chahiye. Sirf weights = **open weights**.

### Code
Chhota MoE:

```ml
import torch
from torch import nn

torch.manual_seed(3)

class MoE(nn.Module):
    def __init__(s, D=16, experts=8, k=2):
        super().__init__()
        s.k = k
        s.router = nn.Linear(D, experts, bias=False)
        s.experts = nn.ModuleList(
            nn.Sequential(nn.Linear(D, 64), nn.GELU(), nn.Linear(64, D))
            for _ in range(experts))

    def forward(s, x):                       # x: (tokens, D)
        top, kaun = s.router(x).topk(s.k, dim=-1)
        w = torch.softmax(top, dim=-1)
        out = torch.zeros_like(x)
        for e, expert in enumerate(s.experts):
            t, jagah = (kaun == e).nonzero(as_tuple=True)
            if len(t):                       # sirf apne token par kaam
                out[t] += w[t, jagah, None] * expert(x[t])
        return out, kaun

moe = MoE()
x = torch.randn(200, 16)
out, kaun = moe(x)
ek = sum(p.numel() for p in moe.experts[0].parameters())
print("pehle 3 token ke expert:", kaun[:3].tolist())
print(f"kul {8 * ek:,} parameters, ek token par {2 * ek:,}")
print("kis expert ko kitne token:", torch.bincount(
    kaun.flatten(), minlength=8).tolist())
```

Sliding window aur SSM ki yaad:

```ml
import torch

T, W = 6, 3
i = torch.arange(T)
dekho = (i[None] <= i[:, None]) & (i[None] > i[:, None] - W)
for row in dekho.int().tolist():
    print("".join("#" if v else "." for v in row))
for T in (1_000, 100_000):
    print(f"T={T:>7,}: poora {T * T:>14,}  window 1000: {T * 1000:>11,}")

# SSM ki jaan: yaad = A * purani yaad + B * naya token
A, B = 0.9, 1.0
yaad, safar = 0.0, []
for x in [1, 0, 0, 0, 0, 0]:                     # shuru mein ek ishaara
    yaad = A * yaad + B * x
    safar.append(round(yaad, 2))
print("yaad:", safar, "| size hamesha 1 number")
```

Photo se tokens, aur diffusion jaisa likhna:

```python
import numpy as np

photo = np.arange(224 * 224 * 3).reshape(224, 224, 3)
P = 16
patches = (photo.reshape(224 // P, P, 224 // P, P, 3)
           .swapaxes(1, 2).reshape(-1, P * P * 3))
print("photo ->", patches.shape[0], "token,", patches.shape[1],
      "number har ek mein")

# nakli model: har jagah ka andaza aur yakeen pehle se likha hai
sahi = "billi chhat par so rahi hai".split()
yakeen = [0.9, 0.4, 0.8, 0.5, 0.7, 0.95]
likha = ["____"] * 6
for daur in range(3):                            # har daur mein 2 kholo
    band = [i for i, w in enumerate(likha) if w == "____"]
    for i in sorted(band, key=lambda i: -yakeen[i])[:2]:
        likha[i] = sahi[i]
    print(f"daur {daur + 1}:", " ".join(likha))
```

### Line by line
- MoE mein 8 expert ke parameters hain, par ek token par sirf 2 ka hisaab hua.
- Expert ko barabar kaam nahi mila. Asli training mein yeh aur bigad sakta hai: ek expert sab le le, baaki bekaar. Isliye loss mein **load balancing** ka hissa jodte hain.
- Window wali tasveer mein har row sirf pichhle 3 token dekhti hai. Par layers kai hain, isliye baat dheere-dheere door tak pahunch jaati hai.
- SSM ki yaad har kadam halki padti gayi: 1.00 se 0.59. Mamba mein A aur B token dekh kar badalte hain, taaki model khud tay kare kya bhoolna hai.
- 224 x 224 photo = 196 token. Isliye photo bhejne ka bhi bill lagta hai.
- Diffusion wale ne pehle daur mein pehla aur aakhri shabd likha, beech ke baad mein. 6 shabd 3 daur mein aaye. Hamara model nakli tha, sirf tareeka asli hai.

Kaise chunein: phone par ya raaz wala data = SLM. Ek hi tarah ka kaam lakhon baar = fine-tuned SLM. Mushkil, tarah-tarah ke sawaal = bada model. 500 page mein se ek baat = pehle RAG, phir long context, dono naap kar.

### Galti mat karna
"MoE 47B hai par 13B jitna hi chalta hai, to 13B wale GPU mein aa jayega." Nahi. Raftaar 13B jaisi, memory 47B ki. GPU lene se pehle **kul** parameters se memory nikaalo.

Doosri: licence README se nahi, `LICENSE` file se padho, aur commit ke saath uski copy apne repo mein rakho. Shak ho to company ke legal se poochho.

### Yaad rakho
MoE: tankhwah sabki, kaam do ka. Naya naam sun kar poochho: memory, raftaar, quality, licence, chaaron ka kya hua?

### Practice
Q62.1 16 expert, har ek 1 arab parameters, k=2, baaki model 4 arab. Memory ke liye kitne, ek token ke hisaab mein kitne?
Q62.2 `MoE` mein `k=1` aur `k=8` chala kar dekho. k=8 ka kya fayda bacha?
Q62.3 Load balancing ke liye ek number likho jo barabar baantne par 0 aur ek hi expert ke lene par bada ho.
Q62.4 448 x 448 photo, patch 14. Kitne token? Photo ka size dugna karne se token kitne guna?
Q62.5 Apni pasand ka ek open weights model chuno, uski licence padho aur likho: business allowed? naam dikhana? koi had?

## Revision Test 11

R11.1 "billi" LLM ke andar kaise safar karta hai? Token se agle token tak saare padaav kram se likho.
R11.2 `ginti(text)` likho jo kisi text ki sabse aam token-jodi (bytes mein) aur uski ginti de.
R11.3 Attention mein causal mask hata diya aur training loss bahut achha aaya. Khush kyun nahi hona?
R11.4 D=512, L=8, V=32000 ke GPT ka andaza lagao: blocks mein kareeb `12 x L x D x D`, embedding mein `V x D`.
R11.5 Encoder-only, decoder-only, encoder-decoder: ek-ek kaam aur ek-ek naam.
R11.6 RoPE, RMSNorm, SwiGLU, GQA: yeh chaaron kis purani cheez ki jagah aaye?
R11.7 Base model aur instruct model ko ek hi sawaal do to kya farak dikhega?
R11.8 Team ko MoE model chahiye, GPU mein 24 GB hai, model 47 arab parameters ka, 4-bit mein. Aayega?

## Project 11: Apna Tokenizer Kaarkhana

**Goal:** Ek chhota tool jo tumhari bhasha ke text par BPE tokenizer sikhaye, file mein save kare, aur report de ki kis bhasha ka kitna kharcha hai. Isi se tum kisi bhi model ka tokenizer apne data par jaanch paoge.

**Kaise dikhega:**

```text
sikha: 106 merge, 363 tokens
   English    13 token, 3.5 akshar/token
   Hinglish   17 token, 2.7 akshar/token
   Hindi      23 token, 1.6 akshar/token
save -> load -> same: True
```

**Niyam:**

- `chhota_bpe.py` se aage badho, par pehle text ko shabdon mein kaato, taaki merge shabd ke paar na jaye.
- Special token `<ant>` ho. User ke text mein `<ant>` likha ho to woh aam text maana jaye, jab tak `special=True` na ho.
- `save(file)` aur `load(file)` ho.
- `decode(encode(x)) == x` har text par sach ho: emoji, khaali text aur Hindi par bhi.
- Report us text par ho jo training mein **nahi** tha.

**Steps:**

1. Teeno bhashaon ke 8-10 vaakya likho, train aur test alag.
2. Shabdon ki ginti rakho aur merge usi par karo. Ek hi shabd baar-baar mat kholo.
3. `encode`, `decode`, special token.
4. Save, load aur gol chakkar (round trip) ke test.
5. Report: kis bhasha mein ek token kitne akshar sambhalta hai. Phir sirf English par sikha kar dobara report.

**Extra challenge:** Apne tokenizer se Chapter 60 ka mini GPT sikhao. Dhyan rahe, ab loss ki tulna seedhe nahi kar sakte. Loss ko **per akshar** mein badlo.
