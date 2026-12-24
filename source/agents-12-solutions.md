### Q63.1
```python
import math
for t in (1, 0.1):
    a, b = math.exp(2 / t), math.exp(1 / t)
    print(t, f"{a / (a + b):.4f}")
```
Farak sirf 1 tha. Temperature 0.1 ne use 10 bana diya, isliye pehla lagbhag pakka.
### Q63.2
```python
import math
RAASTA = {"<shuru>": {"mela": 0.6, "nadi": 0.4},
          "mela": {"band": 0.4, "khula": 0.35, "door": 0.25},
          "nadi": {"gehri": 0.95, "sookhi": 0.05}}
lp = lambda r: sum(math.log(RAASTA[a][b]) for a, b in zip(r, r[1:]))

def beam(B):
    beams = [["<shuru>"]]
    while any(r[-1] in RAASTA for r in beams):
        naye = [r + [w] for r in beams for w in RAASTA.get(r[-1], {})]
        beams = sorted(naye, key=lp, reverse=True)[:B]
    return beams[0][1:]

print("beam 1:", beam(1), "| beam 2:", beam(2))
```
Ek hi raasta yaad rakhna = greedy.
### Q63.3
```python
import math
guna = 1.0
for _ in range(200):
    guna *= 0.01
print("200 token guna:", guna)
print("100 token guna:", 0.01 ** 100)
print("200 token log :", round(200 * math.log(0.01), 1))
```
100 token par bahut chhota number bacha, 200 par computer ne 0 bol diya. 0 ho gaya to do lambe vaakyon ki tulna hi nahi ho sakti. Log ka jod aaram se chalta hai.
### Q63.4
```python
import math

def faisla(lp, had=0.8):
    p = {k: math.exp(v) for k, v in lp.items()}
    kul = sum(p.values())
    label = max(p, key=p.get)
    yakeen = p[label] / kul
    return (label if yakeen >= had else "insaan"), round(yakeen, 2)

print(faisla({"khush": -0.05, "naraaz": -3.2, "pata nahi": -4.6}))
print(faisla({"khush": -0.8, "naraaz": -0.7, "pata nahi": -3.0}))
```
Had andaze se mat rakho: apne label lage data par dekho ki 0.8 bolne par sach mein kitne sahi nikle.
### Q63.5
"Server hamari request ko doosron ke saath batch mein chalata hai, aur batch badalne se hisaab ka aakhri ank hil jaata hai. Do token barabari par hon to jawab doosri taraf mud jaata hai, isliye hum hubahu text nahi, matlab jaanchte hain." Aur yeh bhi dekho ki company ne model ka version to nahi badla.
### Q64.1
top_k=2: 0.5 aur 0.3. top_p=0.8: 0.5 aur 0.3 (jod 0.8 poora). min_p=0.2: had 0.2 x 0.5 = 0.1, isliye 0.5, 0.3 aur 0.15.
### Q64.2
```python
import numpy as np
from chhanni import *

def chuno(z, rng, t=1.0, k=None, p=None, m=None):
    if t == 0:
        return int(np.argmax(z))
    z = temperature(np.asarray(z, float), t)
    if k:
        z = top_k(z, min(k, len(z)))
    if p is not None and p < 1:
        z = top_p(z, p)
    if m:
        z = min_p(z, m)
    return int(rng.choice(len(z), p=softmax(z)))

z, rng = [3.0, 2.5, 1.0, -2.0], np.random.default_rng(0)
print("t=0      ", [chuno(z, rng, t=0) for _ in range(8)])
print("t=1, p=.8", [chuno(z, rng, p=0.8) for _ in range(8)])
print("t=3      ", [chuno(z, rng, t=3.0) for _ in range(8)])
```
`t=0` alag sambhala, warna zero se bhaag hota.
### Q64.3
JSON mein `"`, `{`, `,` aur keys baar-baar aani hi hain. Penalty unhe dabayegi: model quote chhod dega ya key ka naam badal dega. JSON ke liye penalty 1.0 (band) rakho aur structured output use karo (Chapter 94).
### Q64.4
```python
import numpy as np
from chhanni import bias, softmax

tok = ["haan", "na", "shayad", "kela"]
z = np.array([1.0, 0.5, 3.0, 2.0])
print(dict(zip(tok, softmax(z).round(2).tolist())))
sirf = bias(z, {0: 100, 1: 100})
print(dict(zip(tok, softmax(sirf).round(2).tolist())))
```
Dono par +100 lagaya, baaki apne aap 0 ho gaye. "haan" aur "na" ke beech ka farak wahi raha. Dhyan do: model "shayad" bolna chahta tha. Majboor karne se jawab mila, sach nahi. Asli tokenizer mein "haan", " haan" aur "Haan" alag token hote hain, sab dekho.
### Q64.5
```ml
import re
import numpy as np
import torch
from chhanni import min_p, softmax, temperature
from mini_data import decode, encode, sikhao, text

model = sikhao(600)
shabd = set(re.findall(r"\w+", text))

def likhwao(m, kitne=1200):
    rng, ids = np.random.default_rng(0), encode("\n")
    for _ in range(kitne):
        with torch.no_grad():
            z = model(torch.tensor([ids[-64:]]))[0, -1].double().numpy()
        z = min_p(temperature(z, 1.3), m)
        ids.append(int(rng.choice(len(z), p=softmax(z))))
    w = re.findall(r"\w+", decode(ids))[:-1]
    l = decode(ids).split("\n")[1:-1]
    return sum(x in shabd for x in w) / len(w), len(set(l)) / len(l)

for m in (0.02, 0.1, 0.5, 0.95):
    sahi, alag = likhwao(m)
    print(f"min_p {m:<4}: asli shabd {sahi:.0%}, alag kahani {alag:.0%}")
```
Yahan jaanch thodi alag rakhi: kitne shabd asli hain. Min-p badhao to shabd sahi hote jaate hain, par bahut badha do to greedy jaisa ho jaata hai aur kahaniyan dohrane lagti hain. Beech ka raasta apne kaam se chuno.
### Q65.1
0.8 + 199 x 0.03 = 6.77 second. Pehla token TTFT mein aa gaya, isliye 199. Streaming ho to user ko 0.8 second mein hi likha dikhne lagega.
### Q65.2
```python
b = 2 * 40 * 8 * 128 * 2
print(b / 1024, "KB har token,", round(b * 32_000 / 2**30, 2), "GB")
```
### Q65.3
```python
P, N = len("\ndadi ko aam "), 40
bina = sum(P + i for i in range(N))
saath = P + (N - 1)
print(P, bina, saath)
```
Upar bhi 1300 aur 52 aaya tha. Bina cache: N x P + N(N-1)/2, yaani jawab lamba hone par square ki tarah badhta hai. Cache ke saath seedhi line.
### Q65.4
```python
print(int(10 * 2**30 // (128 * 1024 * 4000)))
```
Prompt aur jawab dono 4,000 mein gine hain.
### Q65.5
TPOT theek hai, to decode theek. Shak prefill aur line par: (1) prompt lamba ho gaya (kisi ne bada document jod diya). (2) Prefix cache toot gaya, jaise system prompt mein waqt likh diya. (3) Bheed badhi aur requests line mein khadi hain. Log mein prompt token, cache hit aur line ka waqt alag-alag dekho.
### Q66.1
```python
from collections import deque

def static(kaam, B):
    return sum(max(kaam[i:i + B]) for i in range(0, len(kaam), B))

def continuous(kaam, B):
    line, tawa, kadam = deque(kaam), [], 0
    while line or tawa:
        while line and len(tawa) < B:
            tawa.append(line.popleft())
        kadam += 1
        tawa = [x - 1 for x in tawa if x > 1]
    return kadam

jawab = [5, 60, 8, 12, 50, 6, 10, 7, 9, 40, 5, 8]
for B in (4, 8):
    print(B, "static", static(jawab, B), "continuous", continuous(jawab, B))
```
Static ne yahan zyada paaya, kyunki lambe jawab ek hi batch mein aa gaye: qismat. Continuous ki had ab sabse lamba jawab (60) hai, usse neeche koi nahi ja sakta. Yaani itne kam users par bada tawa khaali hi rahega.
### Q66.2
Tareekh roz (ya waqt har second) badlegi, aur uske baad ka poora prefix naya. Tareekh ko sabse neeche, user ke sawaal ke saath bhejo. Waqt chahiye hi to din tak rakho, second tak nahi.
### Q66.3
60 GB ek 24 GB mein nahi aata: tensor parallel, 4 GPU ek hi machine mein hain. 15 GB har GPU par, bachi jagah cache ke liye. 10 GB wala model: data parallel, har GPU par poori copy, 4 guna users.
### Q66.4
```python
import math
n = 40 * 5
print(n, "ek saath,", math.ceil(n / (50 * 0.7)), "server")
```
### Q66.5
(1) Chhota model bade se bahut alag bolta ho (mushkil ya anokha text): tukke galat, uska kharcha bekaar. (2) Server pehle hi bheed se bhara ho: tab GPU khaali nahi hai aur galat tukkon ka hisaab doosre users ka waqt khaata hai. Zyada temperature par bhi tukke kam lagte hain.
### Q67.1
FP16: 64 GB. INT8: 32 GB. INT4: 16 GB. Sirf weights, KV cache alag.
### Q67.2
```python
w = [0.1, 0.2, 5.0]
scale = max(w) / 7
chhota = [round(x / scale) for x in w]
print(chhota, [round(c * scale, 2) for c in chhota])
```
Dono chhote number 0 ho gaye. Unka farak hi mit gaya.
### Q67.3
```python
def users_kitne(gpu_gb, param_arab, bits, kv_kb, tokens, upar=1.1):
    weights = param_arab * 1e9 * bits / 8 / 2**30
    bacha = gpu_gb / upar - weights
    return max(0, int(bacha // (kv_kb * 1024 * tokens / 2**30)))

print(users_kitne(24, 8, 16, 128, 4000))
print(users_kitne(24, 8, 4, 128, 4000))
print(users_kitne(8, 8, 16, 128, 4000), "<- model hi nahi aata")
```
`max(0, ...)` na ho to "minus 14 users" jaisa bekaar jawab aata.
### Q67.4
Laptop: `Q4_K_M.gguf` (Ollama ya llama.cpp). GPU server: AWQ, ya jagah ho to BF16. Fine-tuning: BF16 `safetensors`, kyunki gol kiye hue weights se seekhna shuru karna sahi neev nahi. (QLoRA alag tareeka hai, Chapter 73.)
### Q67.5
Faayda: cache aadha, to zyada users ya lamba context. Khatra: purani baat thodi dhundhli, lambe context mein galti zyada dikh sakti hai. Ollama mein yeh `OLLAMA_KV_CACHE_TYPE` se hota hai; docs `q8_0` par bahut kam aur `q4_0` par zyada nuksaan batate hain. Lambe document wale test par naapo.
### Q68.1
Self host. 200 request roz bahut kam hai, isliye ek GPU kaafi. 24 GB mein 8B model BF16 ya usse bada model 4-bit. Pehle Ollama se test, phir vLLM. Server hospital ke andar ke network mein, key ke saath, logs mein mareez ka naam nahi. Aur doctor ki jaanch ke bina koi jawab mareez tak na jaye.
### Q68.2
```python
def poochho(sawaal, jagahein, raaz=False):
    galtiyan = []
    for naam, bulao in jagahein:
        if raaz and naam == "cloud":
            galtiyan.append("cloud: raaz hai, nahi bheja")
            continue
        try:
            return naam, bulao(sawaal)
        except (ConnectionError, TimeoutError) as e:
            galtiyan.append(f"{naam}: {e}")
    raise RuntimeError("; ".join(galtiyan))

def ghar(s):
    raise ConnectionError("GPU band")
raste = [("ghar", ghar), ("cloud", lambda s: "jawab: " + s)]
print(poochho("mausam?", raste))
try:
    poochho("Riya ki report", raste, raaz=True)
except RuntimeError as e:
    print("ruka:", e)
```
Mareez ka data, customer ka phone/address, company ke raaz, passwords: yeh fallback mein bhi cloud par nahi jaane chahiye. Fallback aksar chup-chaap niyam tod deta hai, isliye `raaz` ka sawaal code mein ho.
### Q68.3
```python
def api(req_din, inp=1500, out=300, api_in=25, api_out=100):
    return req_din * 30 * (inp * api_in + out * api_out) / 1e6

apna = 80 * 24 * 30 + 40_000
ek = api(1)
print(f"Rs {ek:.3f} mahina har roz ki request par, "
      f"barabar {apna / ek:,.0f} request/din par")
```
Yeh nakli daam ka jawab hai. Aur yeh bhi poochho ki us bojh par ek GPU chalega ya do.
### Q68.4
Context ki had. Ollama ka default chhota ho to shuru ka hissa kat jaata hai. Token gino, `OLLAMA_CONTEXT_LENGTH` ya `num_ctx` badhao, memory dekho. Phir bhi lamba ho to RAG.
### Q68.5
Aksar paancho jawab same ya lagbhag same milenge, kyunki tum akele user ho aur batch nahi badalta. Alag aaye to Chapter 63 ka kaaran yaad karo. Apna jo dikha wahi likho: model ka naam, version aur sawaal ke saath.
### Q69.1
Tools, company ke niyam, 50 page ki policy, purani chat, aaj ka mausam, user ka sawaal. Pehle teen kabhi-kabhi hi badalte hain, chat sirf aage badhti hai, aakhri do har baar naye.
### Q69.2
```python
for n in (1, 2, 10):
    saath = 1.25 + 0.1 * (n - 1)
    print(f"n={n:<2} bina {n:.2f}, saath {saath:.2f}, "
          f"bachat {1 - saath / n:.0%}")
```
Ek hi request ho to 25% nuksaan. Yeh sirf thehre hue hisse ka hisaab hai, sawaal aur jawab ka daam alag.
### Q69.3
```python
def prefix_same(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i, a[max(0, i - 12):i + 6], b[max(0, i - 12):i + 6]
    return min(len(a), len(b)), "", ""

def prompt(user):
    return f"Tum madadgar ho. User: {user}. Niyam: 1) pyaar se bolo..."

i, x, y = prefix_same(prompt("Riya"), prompt("Aman"))
print(i, repr(x), repr(y))
```
Farak 24ve akshar par hi aa gaya, yaani saare niyam cache ke bahar. User ka naam niyam ke baad rakho.
### Q69.4
2 lakh product aur raat ke evals batch mein. Live chat aur OTP bot turant jawab maangte hain, isliye nahi.
### Q69.5
Apne golden set par: (1) sahi jawab ka percent, (2) ek sahi jawab ka kharcha (sochne ke token mila kar), (3) p95 latency. `high` tabhi lo jab sahi ka percent itna badhe ki baaki do ka nuksaan vasool ho. Sirf mushkil sawaalon par `high` bhejna aksar sabse achha hai.
### R12.1
Logits aate hain, har token ka ek number. Penalty/bias, phir temperature se bhaag. Chhanni (top-k, top-p, min-p) kuch ko `-inf` karti hai. Softmax bache hue ko chance banata hai aur chitthi se ek token niklata hai. (Kram server ke hisaab se badal sakta hai.)
### R12.2
```python
import numpy as np

def entropy(p):
    p = np.asarray(p)
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())

z = np.array([4.0, 3.0, 2.0, -2.0])
for t in (0.2, 1, 5, 100):
    e = np.exp((z - z.max()) / t)
    print(t, round(entropy(e / e.sum()), 2))
```
4 option ki sabse badi entropy 2 bits hai: sab barabar.
### R12.3
TTFT. Prompt chhota karo, prefix/prompt caching lagao, aur line lambi ho to server badhao. TPOT theek hai, isliye quantization pehla ilaaj nahi.
### R12.4
```python
w = 13e9 * 4 / 8 / 2**30
c = 160 * 1024 * 8000 * 10 / 2**30
print(round(w, 1), round(c, 1), round((w + c) * 1.1, 1), "GB")
```
Haan, chalega, par jagah thodi hi bachi hai. Dhyan do: cache weights ka dugna hai. 13va user aate hi bhar jayega. Tab context ghatao, cache INT8 karo, ya bada GPU lo.
### R12.5
Continuous batching: khaali padi jagah. Prefix caching: wahi shuruaat dobara padhna. Speculative decoding: aasaan token ke liye bhi bade model ko ek-ek baar bulana.
### R12.6
GPTQ aur AWQ quantization ke tareeke hain. GGUF file ka format hai.
### R12.7
Har user ka naam alag, isliye 6,000 token ka prefix har user ke liye naya: bill poora, TTFT lamba. Naam ko system prompt ke baad, user ke message mein bhejo. Phir sab users ek hi cache baantenge.
### R12.8
Zaroori nahi ki bug ho: batch aur decimal ka asar aisa kar sakta hai. Kai run chala kar average aur phailaav likho. Naye prompt ka faayda us phailaav se bada ho tabhi "behtar" bolo.
### P12
```python file=planner.py
import math
from dataclasses import dataclass

GB = 2**30

@dataclass
class Model:
    param_arab: float
    layers: int
    kv_heads: int
    head_dim: int

@dataclass
class GPU:
    memory_gb: float
    bandwidth: float            # GB/s
    ghanta: float               # Rs

def weights_gb(m, bits):
    return m.param_arab * 1e9 * bits / 8 / GB

def kv_kb(m):                   # 16-bit K aur V, ek token
    return 2 * m.layers * m.kv_heads * m.head_dim * 2 / 1024

def users(m, g, bits, tokens, upar=1.1):
    bacha = g.memory_gb / upar - weights_gb(m, bits)
    return max(0, int(bacha // (kv_kb(m) * tokens * 1024 / GB)))

def raftaar(m, g, bits):        # ek user ki upari had, token/s
    return g.bandwidth / weights_gb(m, bits)

def servers(rps, out, m, g, bits, tokens, asli=0.5, bhara=0.7):
    n = users(m, g, bits, tokens)
    if n == 0:
        return None
    sec = out / (raftaar(m, g, bits) * asli)      # had ka aadha maano
    return max(1, math.ceil(rps * sec / (n * bhara)))

def mahina(rps, inp, out, din_in, din_out, g, kitne):
    req = rps * 86400 * 30
    return (req * (inp * din_in + out * din_out) / 1e6,
            kitne * g.ghanta * 24 * 30)
```

```python
from planner import *

m = Model(8, layers=32, kv_heads=8, head_dim=128)
g = GPU(memory_gb=24, bandwidth=500, ghanta=80)        # nakli GPU
INP, OUT, RPS = 3000, 500, 2                           # average bheed
print(f"model {m.param_arab}B, {m.layers} layers, "
      f"KV {kv_kb(m):.0f} KB/token")
print("bits  weights  users  token/s (had)  server")
plan = {}
for bits in (16, 8, 4):
    s = servers(RPS, OUT, m, g, bits, INP + OUT)
    plan[bits] = s
    print(f"{bits:>4} {weights_gb(m, bits):>5.1f} GB "
          f"{users(m, g, bits, INP + OUT):>6} {raftaar(m, g, bits):>10.0f}"
          f" {s if s else 'nahi aayega':>10}")
bits = min((b for b in plan if plan[b]), key=lambda b: (plan[b], -b))
api, apna = mahina(RPS, INP, OUT, 25, 100, g, plan[bits])
print(f"API Rs {api:,.0f}/mahina, apna ({bits}-bit) Rs {apna:,.0f}")
print("sujhaav:", "API" if api < apna else
      f"apna server, {bits}-bit, x{plan[bits]}",
      "(pehle quality test karo)")
bada = Model(70, 80, 8, 128)
print("70B 16-bit is GPU par:",
      servers(RPS, OUT, bada, g, 16, 3500) or "nahi aayega")
```

```python pytest
import pytest
from planner import *

G = GPU(24, 500, 80)

def test_haath_ka_hisaab():
    m = Model(1.073741824, 32, 8, 128)            # theek 2**30 weights
    assert weights_gb(m, 8) == pytest.approx(1.0)
    assert kv_kb(m) == 128
    assert raftaar(m, G, 8) == pytest.approx(500)
    # 11/1.1 - 1 = 9 GB, ek user 8192 token = 1 GB
    assert users(m, GPU(11.01, 1, 1), 8, 8192) == 9

def test_bada_model_nahi_aata():
    assert users(Model(70, 80, 8, 128), G, 16, 4000) == 0
    assert servers(5, 500, Model(70, 80, 8, 128), G, 16, 4000) is None

def test_zero_bheed_par_bhi_ek_server():
    assert servers(0, 500, Model(8, 32, 8, 128), G, 4, 4000) == 1

def test_kam_bits_zyada_users():
    m = Model(8, 32, 8, 128)
    assert users(m, G, 4, 4000) > users(m, G, 16, 4000)
```
`asli=0.5` ek andaza hai: upari had asli server par kabhi poori nahi milti, aur bheed mein har user aur dheema hota hai. GPU kharidne se pehle ek ghante ka kiraya lekar asli load test chalao aur is number ko badlo. Baaki formula wahi rahenge.

Sampler playground ke liye Chapter 60 ki `mini_gpt.py`, `mini_data.py` aur Chapter 64 ka `chuno` jodo. Model ko server shuru hote waqt **ek baar** load karo, har request par nahi.
