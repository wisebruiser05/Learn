### Q5.1
```python
from collections import Counter, defaultdict

kitaab = "billi doodh peeti hai . billi so rahi hai . "
kitaab += "billi machhli khaati hai . billi machhli khaati hai ."

agla = defaultdict(Counter)
shabd = kitaab.split()
for a, b in zip(shabd, shabd[1:]):
    agla[a][b] += 1

text = ["billi"]
for _ in range(3):
    text.append(agla[text[-1]].most_common(1)[0][0])
print(" ".join(text))
```
`machhli` do baar aayi, isliye ab wahi jeet gayi. Training data badla, jawab badla.
### Q5.2
Model sirf ek pichhla shabd dekhta hai. `doodh` ke baad `peeti` do baar aur `peeta` ek baar aaya tha. Usne `kutta` dekha hi nahi.
### Q5.3
```python
from collections import Counter, defaultdict

kitaab = """billi doodh peeti hai . billi so rahi hai .
kutta doodh peeta hai . billi doodh peeti hai ."""
s = kitaab.split()

agla = defaultdict(Counter)
for a, b, c in zip(s, s[1:], s[2:]):
    agla[(a, b)][c] += 1

text = ["kutta", "doodh"]
for _ in range(2):
    text.append(agla[tuple(text[-2:])].most_common(1)[0][0])
print(" ".join(text))
```
Zyada peeche dekha to jawab sahi aaya.
### Q5.4
"Paani" par. Garam paani tha, isliye paani ko chhoda.
### Q6.1
```python
import tiktoken
t = tiktoken.get_encoding("o200k_base")
for w in ["Riya", "strawberry", "123456789"]:
    print(w, [t.decode([n]) for n in t.encode(w)])
```
### Q6.2
Model akshar nahi, token dekhta hai. Use `straw` ya `berry` jaisa tukda ek number ke roop mein dikhta hai. Andar kitne `r` hain, yeh seedha nahi dikhta. Isliye ginti ke liye agent ko code chalane wala tool dete hain.
### Q6.3
```python
import tiktoken
t = tiktoken.get_encoding("o200k_base")

def ginti(text):
    n = len(t.encode(text))
    return n, round(len(text) / n, 1)

print(ginti("The cat is sleeping on the mat"))
print(ginti("Billi chatai par so rahi hai"))
```
### Q6.4
```python
import tiktoken
t = tiktoken.get_encoding("o200k_base")
print("English ", len(t.encode("I want to drink cold water")))
print("Hinglish", len(t.encode("Mujhe thanda paani peena hai")))
```
Hinglish ke tokens zyada hain, kyunki tokenizer ne English zyada dekhi hai.
### Q7.1
Saare messages bach gaye. Niyam ke 3 shabd hatao to 17 bachte hain. Peeche se jodo: 4 + 3 + 4 + 2 + 4 = 17, bilkul fit! `had=19` karoge to "Mera naam Riya hai" hat jayega.
### Q7.2
Model har request ke baad sab bhool jaata hai. Naam tabhi pata hoga jab tumhara program use kahin save kare aur agli request mein dobara bheje.
### Q7.3
```python
def ginti(m):
    return len(m["content"].split())

def mez_saaf(messages, had, jawab_ke_liye=5):
    niyam, baatein = messages[0], messages[1:]
    bacha = had - ginti(niyam) - jawab_ke_liye
    rakho = []
    for m in reversed(baatein):
        if ginti(m) > bacha:
            break
        rakho.insert(0, m)
        bacha -= ginti(m)
    return [niyam] + rakho

chat = [{"role": "system", "content": "Tum madadgar ho"},
        {"role": "user", "content": "ek do teen chaar"},
        {"role": "user", "content": "paanch chhe saat"}]
print(len(mez_saaf(chat, 12)), "messages bache")
```
### Q7.4
1. Har sawaal par 100 page ke tokens ka paisa lagega, aur jawab der se aayega.
2. Zaroori line itne text mein chhup sakti hai. Sirf sahi page bhejna behtar hai (RAG).
### Q8.1
`(5000 * 500 + 1000 * 2500) / 10,00,000` = `(25,00,000 + 25,00,000) / 10,00,000` = **5 rupaye** (nakli rate se).
### Q8.2
```python
ek = (2000 * 100 + 500 * 400) / 1_000_000
print("Ek sawaal:", ek)
print("Kitne sawaal:", round(100 / ek))
```
### Q8.3
```python
RATE = {"chhota": (100, 400), "bada": (500, 2500), "naya": (50, 900)}

def sasta(inp, out):
    return min(RATE, key=lambda m: inp * RATE[m][0] + out * RATE[m][1])

print(sasta(1000, 1000))
print(sasta(100_000, 100))
```
Jawab kaam par nirbhar hai! Zyada input ho to `naya` sasta pada.
### Q8.4
1. Purani history kaato ya chhoti karo.
2. Aasaan kaam chhote model ko do.
3. Tool ke lambe jawab ko chhota karke bhejo. (Prompt caching aur chakkar ki had bhi achhe jawab hain.)
### Q8.5
Table mein yeh khaane rakho: company, model, input rate, output rate, kis tareekh ko dekha. **Tareekh zaroori hai**, kyunki rate badalte hain. Dhyan do ki dono rate same unit (10 lakh tokens) aur same currency mein hon.
### Q9.1
```python
import numpy as np
score = np.array([3.0, 2.2, 1.5, -1.0])
for t in (0.1, 5.0):
    x = np.exp(score / t)
    print(t, (x / x.sum()).round(2))
```
0.1 par ek hi jeet raha hai. 5.0 par sab paas-paas aa gaye, yaani bahut masti.
### Q9.2
Kam, 0 ke paas. Hisaab mein nayapan nahi, har baar wahi sahi jawab chahiye.
### Q9.3
```python
import numpy as np
score = np.array([3.0, 2.2, 1.5, -1.0])
p = np.exp(score); p /= p.sum()
order = np.argsort(p)[::-1]
rakho = order[: np.searchsorted(np.cumsum(p[order]), 0.5) + 1]
print("chance:", p.round(2))
print("bache:", rakho)
```
Paratha akela hi 0.5 se upar hai, isliye sirf wahi bacha.
### Q9.4
```python
import numpy as np

def top_k(p, k):
    rakho = np.argsort(p)[::-1][:k]
    naya = np.zeros_like(p)
    naya[rakho] = p[rakho]
    return naya / naya.sum()

print(top_k(np.array([0.5, 0.3, 0.15, 0.05]), 2))
```
### Q9.5
0 se bhaag hoga. Isliye 0 ko alag sambhalo: seedha sabse bada chuno.
```python
import numpy as np

def chance(score, t):
    if t == 0:
        p = np.zeros_like(score)
        p[score.argmax()] = 1
        return p
    x = np.exp(score / t)
    return x / x.sum()

print(chance(np.array([3.0, 2.2, 1.5]), 0))
```
### Q10.1
Frequency: jitni baar aaya utna zyada kaato. Presence: aaya ya nahi, bas ek baar kaato.
### Q10.2
`length`. Teen token hote hi had aa gayi, chahe baat poori hui ho ya nahi.
### Q10.3
Code mein `(`, `=`, `return` aur variable ke naam baar-baar aane hi chahiye. Penalty unhe rokegi aur code toot jayega.
### Q10.4
```python
def jawab_poora(kaaran):
    if kaaran == "length":
        raise ValueError("Jawab kat gaya, max_tokens badhao")
    return True

print(jawab_poora("stop"))
try:
    jawab_poora("length")
except ValueError as e:
    print(e)
```
### Q11.1
13 arab * 4 bit / 8 = **6.5 GB**, aur chalne ke liye thodi extra.
### Q11.2
Open weight model apne server par, taaki data bahar na jaye. Doosra rasta: closed API jiske saath likhit data samjhauta aur zaroori kanooni manzoori ho. Dono mein pehle naam jaisi jaankari chhupao.
### Q11.3
Model ke page par **License** dhoondo. Dekho: business use allowed hai? Kitne users tak? Naam likhna zaroori hai? Model ke jawab se doosra model train kar sakte ho? Shak ho to vakeel ya company se poochho.
### Q11.4
```python
def chalega(arab, bits, ram):
    return arab * bits / 8 * 1.2 <= ram

print(chalega(8, 4, 8), chalega(70, 4, 16))
```
### Q12.1
Chatbot mein, kyunki insaan intezaar kar raha hai. Raat ki report koi baith kar nahi dekh raha, wahan poora jawab aasaan hai.
### Q12.2
```python
def nakli_stream():
    yield from ["Ek ", "tha ", "raja. ", "Uski ", "rani."]

mila = []
for t in nakli_stream():
    mila.append(t)
    if len(mila) == 3:
        break
print("".join(mila), "|", len(mila), "tukde")
```
### Q12.3
```python
def vaakya(stream):
    jama = ""
    for t in stream:
        jama += t
        while "." in jama:
            pehla, jama = jama.split(".", 1)
            yield pehla.strip() + "."
    if jama.strip():
        yield jama.strip()

for v in vaakya(["Ek ", "tha raj", "a. Uski ek ", "rani. Phir"]):
    print(v)
```
### Q12.4
User ko batao ki jawab adhoora hai aur dobara try ka button do. Aadhe jawab ko poora samajh kar history mein mat rakho, aur us par koi tool mat chalao.
### Q13.1
(a) RAG, kyunki list badalti hai. (b) Pehle prompt mein examples. Kaafi na ho aur bahut examples hon to fine-tuning. (c) Reasoning model, ya usse bhi behtar shatranj ka asli program ek tool ki tarah.
### Q13.2
```python
def model_chuno(kaam):
    if kaam in {"plan", "ganit", "debug"}:
        return "reasoning"
    if kaam in {"haan-na", "label"}:
        return "chhota"
    return "standard"

print([model_chuno(k) for k in ("label", "plan", "kahani")])
```
### Q13.3
```python
import json

lines = ['{"a": 1}', '{"a": 2', '{"a": 3}']
for i, line in enumerate(lines, 1):
    try:
        json.loads(line)
    except json.JSONDecodeError as e:
        print(f"Line {i} kharab: {e.msg}")
```
### Q13.4
Woh zyada tokens aur zyada time leta hai. "Namaste" ka jawab dene ke liye kachcha page bharna bekaar hai.
### Q14.1
```python
import numpy as np
from fastembed import TextEmbedding

model = TextEmbedding("BAAI/bge-small-en-v1.5")
texts = ["How do I reset my password?", "The recipe needs two eggs",
         "Our shop opens at nine", "We shut the store at 8 pm",
         "Dogs love long walks", "Pay using card or cash"]
v = np.array(list(model.embed(texts)))
q = np.array(list(model.embed(["What time do you close?"])))[0]
for i in np.argsort(v @ q)[::-1][:2]:
    print(texts[i])
```
### Q14.2
```python
import numpy as np

def similarity(a, b):
    a, b = np.array(a), np.array(b)
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))

print(similarity([1, 0], [5, 0]))
print(similarity([1, 0], [0, 3]))
```
Lambai se bhaag dene par sirf disha bachti hai.
### Q14.3
```python
import numpy as np
from fastembed import TextEmbedding

texts = ["My car will not start", "I like green apples"]
q = "vehicle engine problem"
print("Shabd search:", [t for t in texts
                        if any(w in t for w in q.split())])
m = TextEmbedding("BAAI/bge-small-en-v1.5")
v = np.array(list(m.embed(texts + [q])))
print("Vector search:", texts[int(np.argmax(v[:2] @ v[2]))])
```
### Q14.4
Embedding matlab pakadta hai, exact number nahi. 48213 aur 48231 ke vectors bahut paas honge. Aise kaam ke liye normal search ya SQL. Dono ko milane ko **hybrid search** kehte hain.
### Q15.1
Bas `prompt_banao("Is delivery free?")` bulao. Upar "Shipping is free..." wala chunk aana chahiye, jabki sawaal mein "shipping" shabd tha hi nahi.
```python
import numpy as np
from fastembed import TextEmbedding

chunks = ["Refunds are given within 7 days of buying.",
          "Shipping is free for orders above 500 rupees.",
          "Support is open Monday to Friday, 9 to 6."]
m = TextEmbedding("BAAI/bge-small-en-v1.5")
v = np.array(list(m.embed(chunks)))
q = np.array(list(m.query_embed(["Is delivery free?"])))[0]
print(chunks[int(np.argmax(v @ q))])
```
### Q15.2
```python
def chunk_karo(text, size, overlap):
    s = text.split()
    kadam = size - overlap
    return [" ".join(s[i:i + size])
            for i in range(0, max(len(s) - overlap, 1), kadam)]

for c in chunk_karo("ek do teen chaar paanch chhe saat aath", 4, 1):
    print(c)
```
### Q15.3
Ek baat do chunks ki seema par kat sakti hai: "Refund milega" ek mein, "sirf 7 din tak" doosre mein. Overlap se poori baat kam se kam ek chunk mein aa jaati hai.
### Q15.4
```python
import numpy as np

chunks = ["a", "b", "c"]
score = np.array([0.82, 0.41, 0.65])      # maan lo yeh mile

def dhoondo(score, k=2, kam_se_kam=0.6):
    order = np.argsort(score)[::-1][:k]
    return [chunks[i] for i in order if score[i] >= kam_se_kam]

print(dhoondo(score))
```
0.6 koi jaadu ka number nahi hai. Har model ke liye apne data par test karke chuno.
### Q15.5
RAG. Menu roz badalta hai. RAG mein sirf file badalni hai, fine-tuning mein roz training karni padegi.
### R2.1
Temperature: agla token chunne mein masti. Stop: yeh text aate hi ruko. Max tokens: zyada se zyada lambai.
### R2.2
Model ko kuch yaad nahi rehta, isliye har chakkar mein poori purani baatcheet dobara bhejte hain.
### R2.3
Faayda: bill aur time kam, mez khaali. Nuksaan: purani zaroori baat (jaise naam) bhool jayega. Ilaaj: zaroori baat alag se save karo.
### R2.4
```python
import numpy as np

a, b, c = np.array([1, 0]), np.array([0.9, 0.1]), np.array([0, 1])
cos = lambda x, y: x @ y / (np.linalg.norm(x) * np.linalg.norm(y))
print(f"b: {cos(a, b):.2f}, c: {cos(a, c):.2f}")
```
`b` paas hai.
### R2.5
Hallucination. Ilaaj: RAG se sahi jaankari do aur source maango; "nahi pata" bolne ki ijaazat do; zaroori jawab ko code ya insaan se check karao.
### R2.6
Jawab adhoora hai, use mat karo. `max_tokens` badhao, ya chhota jawab maango, ya kaam ko tukdon mein baanto.
### P2
```python
from pathlib import Path
import numpy as np
import tiktoken
from fastembed import TextEmbedding

Path("notes.txt").write_text("""\
Photosynthesis lets plants make food from sunlight.

The Moon goes around the Earth in about 27 days.

Water boils at 100 degrees Celsius at sea level.
""")

class Notes:
    def __init__(self, file):
        text = Path(file).read_text()
        self.chunks = [c.strip() for c in text.split("\n\n")]
        self.model = TextEmbedding("BAAI/bge-small-en-v1.5")
        save = Path(file + ".npy")            # extra challenge
        if save.exists():
            self.vec = np.load(save)
        else:
            self.vec = np.array(list(self.model.embed(self.chunks)))
            np.save(save, self.vec)

    def dhoondo(self, sawaal, kam_se_kam=0.65):
        q = np.array(list(self.model.query_embed([sawaal])))[0]
        score = self.vec @ q
        i = int(score.argmax())
        return i if score[i] >= kam_se_kam else None

    def prompt(self, sawaal, i):
        return ("Sirf context se jawab do aur source number likho.\n"
                f"Context:\n[{i}] {self.chunks[i]}\n"
                f"Sawaal: {sawaal}")

tok = tiktoken.get_encoding("o200k_base")
RATE_IN = 100                                 # nakli: per 10 lakh tokens
notes = Notes("notes.txt")

for s in ["How do plants make food?", "Who won the match?"]:
    print("Sawaal:", s)
    i = notes.dhoondo(s)
    if i is None:
        print("Mila: kuch nahi. Model ko bulaya hi nahi.")
        continue
    p = notes.prompt(s, i)
    n = len(tok.encode(p))
    print(f"Mila: [{i}] {notes.chunks[i]}")
    print(f"Prompt tokens: {n} | Andaza kharcha: "
          f"{n * RATE_IN / 1_000_000:.4f}")
```
Notes badlo to purani `.npy` file hatana mat bhoolna, nahi to purane vectors chalenge.
