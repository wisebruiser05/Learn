# Part 12: Inference: model se jawab

## 63. Logits se shabd tak

### Kahani
Riya ko mele tak jaana hai. Har chauraahe par kai raaste hain. Aman bolta hai "hamesha sabse chaudi sadak lo". Do chauraahe baad chaudi sadak ek band gali mein khatam. Meena do raaste **saath-saath** yaad rakhti hai aur aakhir mein behtar chunti hai. Dadi sikka uchhaal kar chalti hain, par chaudi sadak ko zyada mauka deti hain. Teeno pahunchte hain, par alag raaste se. Model bhi har token par ek chauraahe par khada hota hai.

### Matlab kya hai
- **Training** = weights badalna (Chapter 54). **Inference** = weights jame hue, sirf jawab nikaalna. App mein tum din-raat inference hi chalate ho.
- **Logits** = vocabulary ke har token ka kachcha number. **Softmax** unhe chance banata hai.
- **Temperature** = softmax se pehle logits ko isse bhaag do.
- **Greedy** = har baar sabse bada chance.
- **Beam search** = ek ki jagah sabse achhe `B` raaste saath mein aage badhao, aakhir mein sabse achha poora vaakya chuno. Anuvaad mein kaam aata hai, khuli baatcheet mein aksar pheeka aur dohrane wala text deta hai.
- **Sampling** = chance ke hisaab se chitthi nikaalo.
- **Seed** = chitthi nikaalne ki shuruaat ka number. Same seed, same chitthiyan.
- **Logprob** = chance ka log. 0 = pakka, bahut minus = shak. Chhote chance guna karne se number 0 ho jaata hai, isliye log **jodte** hain.

### Code
Temperature ka ganit:

```python
import numpy as np

tokens = ["hai", "tha", "nahi", "kela"]
logits = np.array([4.0, 3.0, 2.0, -2.0])

def chance(logits, temp):
    if temp == 0:                        # 0 se bhaag nahi, seedha greedy
        return np.eye(len(logits))[logits.argmax()]
    z = logits / temp
    e = np.exp(z - z.max())
    return e / e.sum()

for t in (0, 0.5, 1.0, 2.0):
    p = chance(logits, t)
    print(f"temp {t:<4}", " ".join(f"{w} {x:.3f}" for w, x in zip(tokens, p)),
          f"| hai/tha = {p[0] / p[1]:.1f}" if t else "")
```

Greedy, beam aur sampling, ek chhote se raaste par:

```python
import math
import random

# har shabd ke baad kya aa sakta hai, kitne chance se
RAASTA = {
    "<shuru>": {"mela": 0.6, "nadi": 0.4},
    "mela": {"band": 0.4, "khula": 0.35, "door": 0.25},
    "nadi": {"gehri": 0.95, "sookhi": 0.05},
}
def lp(raasta):                          # poore raaste ka log chance
    return sum(math.log(RAASTA[a][b]) for a, b in zip(raasta, raasta[1:]))

def greedy():
    r = ["<shuru>"]
    while r[-1] in RAASTA:
        opt = RAASTA[r[-1]]
        r.append(max(opt, key=opt.get))
    return r

def beam(B):
    beams = [["<shuru>"]]
    while any(r[-1] in RAASTA for r in beams):
        naye = [r + [w] for r in beams for w in RAASTA.get(r[-1], {})]
        beams = sorted(naye, key=lp, reverse=True)[:B]
    return beams[0]

def sample(seed):
    rnd, r = random.Random(seed), ["<shuru>"]
    while r[-1] in RAASTA:
        opt = RAASTA[r[-1]]
        r.append(rnd.choices(list(opt), opt.values())[0])
    return r

for naam, r in [("greedy", greedy()), ("beam 2", beam(2))]:
    print(f"{naam}: {' '.join(r[1:]):<11} kul chance {math.exp(lp(r)):.2f}")
print("sampling:", [" ".join(sample(s)[1:]) for s in range(4)])
print("same seed:", sample(3) == sample(3))
```

Logprob ka asli kaam: Chapter 60 ke mini GPT se poochho ki kaunsa text use **ajeeb** laga:

```ml
import torch
from mini_data import decode, encode, sikhao

model = sikhao(400)

def logprobs(text):
    ids = torch.tensor([encode("\n" + text)])
    with torch.no_grad():
        lp = torch.log_softmax(model(ids[:, :-1]), dim=-1)
    return lp.gather(2, ids[:, 1:, None])[0, :, 0]   # sahi token ka

for t in ["aman ko aam pasand hai.", "aman ko aam pasnd hai.",
          "ko aam aman hai pasand."]:
    lp = logprobs(t)
    i = lp.argmin().item()
    print(f"{t:<24} average {lp.mean():6.2f}, perplexity "
          f"{torch.exp(-lp.mean()):6.1f}, sabse ajeeb: {t[:i + 1]!r}")
```

### Line by line
- Temperature 0.5 par "hai" aur "tha" ka farak badha, 2.0 par ghata. Ratio `e` ki power (logit ka farak / temperature) hai. Kram kabhi nahi badalta, sirf doori.
- Greedy ne "mela" chuna kyunki 0.6 > 0.4. Par uske aage ka koi raasta 0.4 se achha nahi tha, to kul 0.24. Beam ne "nadi gehri" bacha kar rakha: 0.38. Har kadam par sabse achha = aakhir mein sabse achha, yeh zaroori nahi.
- `pasnd` par model ne theek usi jagah shak dikhaya jahan spelling tooti. Sahi vaakya mein sabse kam chance "aam" ke pehle akshar ka tha: wahan paanch mein se koi bhi cheez aa sakti thi. Yeh galti nahi, asli khula sawaal hai. Logprob padhte waqt dono mein farak karo.

Kaam par logprobs: label chunne mein yakeen naapna, kam yakeen wale jawab insaan ko dena, aur do jawab mein se zyada sambhav chunna. Par yaad rakho, yeh **text kitna sambhav hai** batata hai, sach hai ya nahi yeh nahi.

**Temperature 0 par bhi jawab alag kyun aa sakta hai?**

```python
print((0.1 + 0.2) + 0.3 == 0.1 + (0.2 + 0.3))
print((0.1 + 0.2) + 0.3, 0.1 + (0.2 + 0.3))
```

Decimal jodne ka **kram** badla to aakhri ank badal gaya. Server tumhari request ko doosron ki requests ke saath ek batch mein chalata hai. Batch ka size badla to GPU ke andar jodne ka kram badalta hai, logit zara sa hilta hai, aur jahan do token barabari par the wahan doosra jeet jaata hai. Ek prayog mein ek hi prompt 1,000 baar temperature 0 par chalaya gaya: 80 alag jawab aaye. Batch se azaad hisaab (batch-invariant kernels) lagaya to saare 1,000 jawab same, par raftaar kam. vLLM ke docs bhi saaf likhte hain ki default mein same jawab ka vaada nahi hai.

### Galti mat karna
Test mein `assert jawab == "..."` likh kar temperature 0 ya seed par bharosa mat karo. Aaj paas, kal server ka batch ya model version badla aur test laal. Jawab ka **matlab** jaancho: JSON khulta hai, sahi number hai, zaroori shabd hai. Hubahu same jawab chahiye (jaise replay ya audit) to pehla jawab **save** karke rakho.

### Yaad rakho
Logits, temperature se bhaag, softmax, phir chunna. Temperature 0 = greedy, pakka same ka vaada nahi.

### Practice
Q63.1 Logits `[2, 1]` hain. Temperature 1 aur 0.1 par pehle ka chance nikaalo.
Q63.2 `beam(1)` kis tareeke ke barabar hai? Code se dikhao.
Q63.3 100 token ka vaakya, har token ka chance 0.01. Seedha guna karo aur log jodo. Kya dikha?
Q63.4 Classifier ke teen label ke logprob mile: `{"khush": -0.05, "naraaz": -3.2, "pata nahi": -4.6}`. Chance nikaalo aur `faisla(lp, had)` likho jo kam yakeen par "insaan" de.
Q63.5 Boss: "Temperature 0 hai, phir bhi kal aur aaj ka jawab alag kyun?" Do line mein samjhao.

## 64. Top-k, Top-p, Min-p

### Kahani
School ki cricket team chunni hai. Teen captain, teen niyam. Pehla: "sabse achhe 3 aaj khelenge" (**top-k**). Doosra: "upar se chunte jao jab tak team ki 90% taakat na aa jaye" (**top-p**). Teesra: "jo sabse achhe khiladi ka 10% bhi nahi, woh bahar" (**min-p**). Jis din ek hi star ho aur baaki kamzor, teeno ki team alag banti hai.

### Matlab kya hai
Vocabulary mein lakhon token hain. Har kachre token ka chance chhota hai, par sab mila kar bada. Isliye chitthi nikaalne se pehle **chhaante** hain.

| Chhanni | Niyam | Kamzori |
|---|---|---|
| **Top-k** | sirf upar ke k | k tay hai: jahan model pakka hai wahan bhi k, jahan 50 theek hain wahan bhi k |
| **Top-p** (nucleus) | upar se jodo jab tak jod p na ho | temperature zyada ho to lambi poonchh bhi andar aa jaati hai |
| **Min-p** | chance >= min_p x sabse bada chance | naya hai, har API mein nahi milta |

- **Repetition penalty** = jo token aa chuka, uska logit ghatao (plus ho to bhaag, minus ho to guna). Chapter 10 ki frequency aur presence penalty **ghatati** hain, yeh **guna-bhaag** karti hai.
- **Logit bias** = kisi khaas token ke logit mein haath se number jodna. -100 = lagbhag band, chhota plus = halka dhakka.

### Code
Teeno chhanniyan, ek hi tareeke se: logits aaye, kuch `-inf` ho gaye, logits gaye. Isse inhe kisi bhi kram mein jod sakte ho:

```python lib=chhanni.py
import numpy as np

def softmax(z):
    e = np.exp(z - z.max())
    return e / e.sum()

def temperature(z, t):
    return z / t

def top_k(z, k):
    had = np.sort(z)[-k]
    return np.where(z >= had, z, -np.inf)

def top_p(z, p):
    order = np.argsort(-z)
    chance = softmax(z)[order]
    pehle = np.cumsum(chance) - chance        # mujhse pehle kitna jud gaya
    out = np.full_like(z, -np.inf)
    rakho = order[pehle < p]                  # pehla hamesha bachega
    out[rakho] = z[rakho]
    return out

def min_p(z, m):
    chance = softmax(z)
    return np.where(chance >= m * chance.max(), z, -np.inf)

def repetition(z, aa_chuke, r):
    z = z.copy()
    for i in set(aa_chuke):
        z[i] = z[i] / r if z[i] > 0 else z[i] * r
    return z

def bias(z, kiska):                           # {token: kitna jodna}
    z = z.copy()
    for i, b in kiska.items():
        z[i] += b
    return z
```

```python
import numpy as np
from chhanni import *

pakka = np.log([0.92, 0.03, 0.02, 0.015, 0.01, 0.005])
khula = np.log([0.20, 0.18, 0.17, 0.16, 0.15, 0.14])
kitne = lambda z: int(np.isfinite(z).sum())

for naam, z in [("model pakka hai", pakka), ("model khula hai", khula)]:
    print(f"{naam}: top_k=3 -> {kitne(top_k(z, 3))} bache, "
          f"top_p=0.9 -> {kitne(top_p(z, 0.9))}, "
          f"min_p=0.1 -> {kitne(min_p(z, 0.1))}")

z = np.array([3.0, 2.0, 1.0, 0.0])
a = top_p(temperature(z, 2.0), 0.9)           # pehle temperature
b = temperature(top_p(z, 0.9), 2.0)           # baad mein temperature
print("temperature pehle:", softmax(a).round(2))
print("temperature baad :", softmax(b).round(2))
print("repetition 1.3   :", repetition(z - 1.5, [0, 3], 1.3).round(2))
print("token 0 band     :", softmax(bias(z, {0: -100})).round(2))
```

Khud ka code asli library se milao:

```ml pytest
import numpy as np
import torch
from transformers.generation.logits_process import (
    MinPLogitsWarper, RepetitionPenaltyLogitsProcessor, TopKLogitsWarper,
    TopPLogitsWarper)
import chhanni as c

def same(hamara, unka, z, ids=((0, 2),)):
    out = unka(torch.tensor(ids), torch.tensor(z)[None])[0].numpy()
    return np.allclose(hamara, out)

def test_library_jaisa():
    rng = np.random.default_rng(0)
    for _ in range(200):
        z = rng.normal(0, 3, 40)
        assert same(c.top_k(z, 5), TopKLogitsWarper(5), z)
        assert same(c.top_p(z, 0.8), TopPLogitsWarper(0.8), z)
        assert same(c.min_p(z, 0.1), MinPLogitsWarper(0.1), z)
        assert same(c.repetition(z, [0, 2], 1.2),
                    RepetitionPenaltyLogitsProcessor(1.2), z)
```

Ab asli sawaal: kaunsi setting achhi? Andaza mat lagao, naapo. Mini GPT se kahaniyan likhwao, aur dekho kitni **sahi dhaanche** ki hain aur kitni **alag**:

```ml
import re
import numpy as np
import torch
from chhanni import *
from mini_data import decode, encode, sikhao

model = sikhao(600)
N = r"(riya|aman|dadi|billi|meena)"
J = r"(bazaar|school|mela|nadi|chhat)"
K = r"(aam|roti|doodh|kela|laddu)"
DHAANCHA = re.compile(
    rf"{N} {J} gayi\. wahan {N} mili\. {N} ne {N} ko {K} diya\."
    rf"|{N} ko {K} pasand hai\. {N} ko nahi\. {N} {J} gayi\."
    rf"|{J} par {N} so rahi thi\. {N} ne {N} ka {K} khaya\.")

def likhwao(chhanniyan, kitne=1500):
    rng = np.random.default_rng(0)
    ids = encode("\n")
    for _ in range(kitne):
        with torch.no_grad():
            z = model(torch.tensor([ids[-64:]]))[0, -1].double().numpy()
        for f in chhanniyan:
            z = f(z)
        ids.append(int(rng.choice(len(z), p=softmax(z))))
    return decode(ids).split("\n")[1:-1]

garam = lambda z: temperature(z, 1.3)
RECIPE = {
    "greedy": [lambda z: top_k(z, 1)],
    "sirf temp 1.3": [garam],
    "temp 1.3 + top_k 3": [garam, lambda z: top_k(z, 3)],
    "temp 1.3 + top_p 0.9": [garam, lambda z: top_p(z, 0.9)],
    "temp 1.3 + min_p 0.2": [garam, lambda z: min_p(z, 0.2)],
}
for naam, r in RECIPE.items():
    out = likhwao(r)
    sahi = sum(bool(DHAANCHA.fullmatch(l)) for l in out)
    print(f"{naam:<21} sahi {sahi:>2}/{len(out)}, "
          f"alag {len(set(out))}/{len(out)}")
```

### Line by line
- "Pakka" haalat mein top-k ne zabardasti 3 rakhe, jabki top-p aur min-p ne 1. "Khula" haalat mein top-k ne achhe option kaat diye.
- Kram badla to nateeja badla. Pehle temperature lagaya to kam chance wale bhi chhanni paar kar gaye. `transformers` library temperature pehle lagati hai. `llama.cpp` ka default use sabse baad mein lagata hai. Isliye ek hi number do jagah alag asar dete hain. Model ek server se doosre par le jao to settings dobara jaancho.
- 200 random logits par hamari chhanniyan library jaisi nikli. Khud ka code likho to aise hi milaan karo.
- Aakhri table dekho: greedy ki har kahani sahi dhaanche ki hai, par wahi kahaniyan baar-baar. Sirf garam temperature mein sab alag, par zyada tar tooti hui. Chhanni lagate hi alag bhi rahi aur zyada sahi bhi. Is chhote model par min-p sabse achha raha. Tumhare model par kaun jeetega, yeh aise hi naap kar pata chalega.

Shuru karne ke liye recipe (phir apne test par badlo):

| Kaam | Setting |
|---|---|
| data nikaalna, label, tool chunna | temperature 0 ya bahut kam |
| sawaal-jawab, summary | model ke default |
| kahani, naam, ideas | temperature 0.8 se 1.2, saath mein top-p 0.9-0.95 ya min-p 0.05-0.1 |
| code | kam temperature, repetition penalty **mat** lagao |

Open model ke saath aksar `generation_config.json` file aati hai jisme banane wale ki salah wali setting hoti hai. vLLM use apne aap padhta hai. Shuruaat wahin se karo.

### Galti mat karna
Har API yeh button nahi deti. Claude ke docs (December 2026) ke hisaab se naye API version mein `temperature`, `top_p`, `top_k` hata diye gaye hain: bheja to 400 error. Kai reasoning model bhi inhe nahi maante. Wahan gehraai ka button alag hota hai (**effort**, Chapter 69). Apne code mein model ke hisaab se chhaanto:

```python
MANA = {"soch-1": {"temperature", "top_p", "top_k"}}     # nakli model

def params(model, **chahiye):
    mana = MANA.get(model, set()) & set(chahiye)
    if mana:
        print(f"{model}: hataya {sorted(mana)}")       # chup mat raho
    return {k: v for k, v in chahiye.items() if k not in mana}

print(params("soch-1", temperature=0.2, max_tokens=500))
print(params("aam-1", temperature=0.2, max_tokens=500))
```

Doosri galti: temperature, top-p, top-k aur penalty sab ek saath badalna. Phir pata hi nahi chalega kisne bigaada.

### Yaad rakho
Top-k = ginti, top-p = jod, min-p = sabse bade ka hissa. Kram bhi setting hai.

### Practice
Q64.1 Chance `[0.5, 0.3, 0.15, 0.05]`. top_k=2, top_p=0.8, min_p=0.2: har ek mein kaun bachega? Pehle socho.
Q64.2 `chhanni.py` se `chuno(z, rng, t, k, p, m)` banao: sab optional, HF jaisa kram, aur `t=0` par greedy.
Q64.3 JSON maangte waqt repetition penalty 1.5 kya bigaadegi?
Q64.4 Logit bias se model ko sirf "haan" ya "na" bolne par majboor karo. Baaki tokens ka kya karoge?
Q64.5 Upar ke RECIPE mein min_p 0.02, 0.1, 0.5 aazmao. Sahi aur alag ke beech kya khincha-taani dikhi?

## 65. Prefill, decode aur KV cache

### Kahani
Aman ko class mein kahani aage badhani hai, ek-ek shabd karke. Buddhu tareeka: har naya shabd likhne se pehle poori kahani shuru se padho. 500ve shabd par 499 shabd dobara! Samajhdaar tareeka: padhte waqt har shabd ka chhota **note** bana lo. Naya shabd aaye to sirf notes dekho aur ek naya note jodo. Copy ke panne zyada lagenge, par haath tez chalega.

### Matlab kya hai
- **Prefill** = prompt ke saare tokens ek saath padhna. Saare ek batch mein chalte hain, isliye GPU ka hisaab wala hissa poora kaam mein.
- **Decode** = jawab ek-ek token likhna. Har token ke liye poore weights memory se padhne padte hain, isliye yahan aksar memory ki raftaar (**bandwidth**) rokti hai.
- **KV cache** = purane tokens ke K aur V (Chapter 58) sambhal kar rakhna. Causal mask ki wajah se purane token ka K-V kabhi badalta nahi, isliye yeh chalta hai.

| Naap | Matlab | Kis se judta hai |
|---|---|---|
| **TTFT** (Time To First Token) | pehla token kab dikha | line mein intezaar + prefill, yaani prompt ki lambai |
| **TPOT** (Time Per Output Token), ya **ITL** (Inter-Token Latency) | uske baad har token mein kitna waqt | decode |
| **Latency** | ek user ka poora intezaar | TTFT + baaki tokens x TPOT |
| **Throughput** | server kul kitne **tokens per second** deta hai | sab users mila kar |

ITL har do token ke beech ka asli gap hai, TPOT unka average. Kai log dono ko ek hi maante hain.

### Code
Mini GPT ke seekhe hue weights lo, par attention khud chalao, cache ke saath. Jawab bilkul wahi aana chahiye:

```ml
import torch
from torch.nn import functional as F
from mini_data import decode, encode, sikhao

model = sikhao(300)
kaam = {"token": 0}

def chalao(ids, cache, jagah):               # sirf NAYE tokens aate hain
    kaam["token"] += len(ids)
    x = model.tok(torch.tensor([ids]))
    x = x + model.pos(torch.arange(jagah, jagah + len(ids)))
    for n, b in enumerate(model.blocks):
        B, T, D = x.shape
        q, k, v = (b.qkv(b.n1(x)).view(B, T, 3, b.H, D // b.H)
                   .permute(2, 0, 3, 1, 4))
        if n in cache:                       # purane notes + naya note
            k = torch.cat([cache[n][0], k], dim=2)
            v = torch.cat([cache[n][1], v], dim=2)
        cache[n] = (k, v)
        mask = torch.ones(T, k.shape[2], dtype=torch.bool).tril(jagah)
        y = F.scaled_dot_product_attention(q, k, v, attn_mask=mask)
        x = x + b.out(y.transpose(1, 2).reshape(B, T, D))
        x = x + b.ff(b.n2(x))
    return model.head(model.norm(x))[0, -1].argmax().item()

@torch.no_grad()
def greedy(prompt, naye, use_cache):
    ids, kaam["token"] = encode(prompt), 0
    n0, cache = len(ids), {}
    ids.append(chalao(ids, cache, 0))                       # prefill
    while len(ids) < n0 + naye:                             # decode
        if use_cache:
            ids.append(chalao(ids[-1:], cache, len(ids) - 1))
        else:
            ids.append(chalao(ids, {}, 0))
    return decode(ids), kaam["token"], cache

a, ka, _ = greedy("\ndadi ko aam ", 40, False)
b, kb, cache = greedy("\ndadi ko aam ", 40, True)
print(repr(b))
print("jawab same:", a == b)
print(f"bina cache {ka} token ka hisaab, cache ke saath {kb}")
print("ek layer ka K:", tuple(cache[0][0].shape), "(1, heads, tokens, d)")
```

Cache muft nahi hai, memory leta hai. Formula, aur asli library se milaan:

```ml
import torch
from transformers import DynamicCache, LlamaConfig, LlamaForCausalLM

def kv_bytes(layers, kv_heads, head_dim, tokens, num_bytes=2):
    return 2 * layers * kv_heads * head_dim * tokens * num_bytes  # 2 = K, V

cfg = LlamaConfig(vocab_size=100, hidden_size=64, intermediate_size=128,
                  num_hidden_layers=3, num_attention_heads=8,
                  num_key_value_heads=2)                     # GQA
m, cache = LlamaForCausalLM(cfg).eval(), DynamicCache()
with torch.no_grad():
    m(torch.randint(0, 100, (1, 10)), cache=cache)
asli = sum((l.keys.numel() + l.values.numel()) * 4 for l in cache.layers)
print("library:", asli, "bytes | formula:", kv_bytes(3, 2, 8, 10, 4))

# 32 layer, head_dim 128, 16-bit: 8B ke aas-paas wale model jaisa naap
for naam, kv in [("har head ka apna", 32), ("GQA, 8 group", 8)]:
    ek = kv_bytes(32, kv, 128, 1)
    print(f"{naam:<17} {ek / 1024:.0f} KB har token, 8,192 token par "
          f"{kv_bytes(32, kv, 128, 8192) / 2**30:.1f} GB har user")
```

Server ke log se naap nikaalna:

```python
def naapo(bheja, token_time):
    ttft = token_time[0] - bheja
    gap = [b - a for a, b in zip(token_time, token_time[1:])]
    return ttft, sum(gap) / len(gap), max(gap), token_time[-1] - bheja

# (kab bheja, har token kab aaya), second mein
LOG = {
    "chhota prompt": (0.0, [0.2, 0.25, 0.30, 0.35, 0.40, 0.45]),
    "lamba prompt": (0.0, [1.9, 1.95, 2.00, 2.05, 2.10, 2.15]),
    "beech mein atka": (0.0, [0.2, 0.25, 0.30, 1.10, 1.15, 1.20]),
}
for naam, (b, t) in LOG.items():
    ttft, tpot, itl, kul = naapo(b, t)
    print(f"{naam:<16} TTFT {ttft:.2f}  TPOT {tpot:.2f}  "
          f"sabse bada gap {itl:.2f}  kul {kul:.2f}")
kul_token = sum(len(t) for _, t in LOG.values())
print(f"throughput {kul_token / 2.15:.1f} token/second (teeno saath chale)")
```

### Line by line
- Dono raaste ka jawab akshar-akshar same, par bina cache ke kai guna zyada tokens ka hisaab hua. Prompt aur jawab jitna lamba, farak utna bada.
- `tril(jagah)`: naya token saare purane notes dekh sakta hai, aage wale nahi.
- Hamara formula library ke asli cache se bilkul mila.
- GQA ne memory chaar guna ghatayi. 24 GB GPU mein weights ke baad bachi jagah hi tay karti hai ki kitne users saath aa sakte hain.
- "Lamba prompt" ka TPOT theek hai, sirf TTFT kharab: prompt chhota karo ya caching lagao (Chapter 69). "Beech mein atka" ka average theek-thaak lagta hai, par ek gap bahut bada: average ke saath sabse bada ya p95 bhi dekho.

**Decode ki upari had** jaldi se nikaalo: `tokens/second (ek user) <= memory bandwidth / weights ka size`. 100 GB/s wali machine par 5 GB ka model: 20 token/s se upar mushkil. Isiliye chhota ya kam bit wala model tez likhta hai (Chapter 67).

### Galti mat karna
Sirf throughput ka number dekh kar server mat chuno. "10,000 token/second" ek saath 200 users ka jod ho sakta hai, jisme har user ko dheere-dheere jawab mil raha ho. Chat ke liye TTFT aur TPOT ki had likho ("95% users ko pehla token 1 second mein"), phir us had ke **andar** throughput naapo. Ise **goodput** bhi kehte hain.

### Yaad rakho
Prefill = padhna, TTFT. Decode = likhna, TPOT. KV cache = jagah do, raftaar lo.

### Practice
Q65.1 TTFT 0.8 s, TPOT 0.03 s, jawab 200 token. Kul latency?
Q65.2 40 layer, 8 KV head, head_dim 128, 16-bit. 32,000 token ka cache kitne GB?
Q65.3 Prompt P aur N naye token. Bina cache aur cache ke saath kitne token ka hisaab? Formula likho aur upar ke output se milao.
Q65.4 GPU mein cache ke liye 10 GB bachi hai, har token 128 KB, har user 4,000 token. Kitne users?
Q65.5 Chatbot ka TTFT achanak 4 guna ho gaya, TPOT wahi hai. Teen shak likho.

## 66. Server ki tezi

### Kahani
Dosa wale ke tawe par 4 dosa aate hain. Buddhu tareeka: 4 daalo, **sab** utarne tak naya mat daalo. Masala dosa der leta hai, baaki teen jagah khaali. Hoshiyar tareeka: jaise hi ek utra, uski jagah agla daal do. Wahi tawa, wahi gas, zyada dosa. LLM server mein ise **continuous batching** kehte hain.

### Matlab kya hai
- **Static batching** = poora batch khatam hone par hi naye log. **Continuous batching** = har token ke kadam par khaali jagah bharo.
- **Paged attention** = KV cache ko chhote barabar **page** mein baantna, jaise copy ke panne. Har user ko pehle se poori lambai ki jagah nahi deni padti. (vLLM isi se mashhoor hua.)
- **Prefix caching** = do requests ki **shuruaat** same hai (wahi system prompt) to uska KV dobara mat banao.
- **Speculative decoding** = chhota model 4 token ka tukka lagaye, bada model ek hi baar mein sab jaanche. Sahi tukke muft mein mile.
- **Parallelism** = bada kaam kai GPU mein:

| Tareeka | Kya baanta | Kab |
|---|---|---|
| **Data parallel** | har GPU par poora model, alag users | model ek GPU mein aa jaata hai, users zyada |
| **Tensor parallel** | har matrix ke tukde | model ek GPU mein nahi aata, GPU aapas mein tez jude hain |
| **Pipeline parallel** | GPU 1 par pehli layers, GPU 2 par baaki | model kai machine par failana ho |

- **Autoscaling** = bheed ke hisaab se server ghatana-badhana.

### Code
Tawa, dono tareeke se:

```python
from collections import deque

def static(kaam, B):
    kadam = khaali = 0
    for i in range(0, len(kaam), B):
        g = kaam[i:i + B]
        kadam += max(g)
        khaali += sum(max(g) - x for x in g) + max(g) * (B - len(g))
    return kadam, khaali

def continuous(kaam, B):
    line, tawa, kadam, khaali = deque(kaam), [], 0, 0
    while line or tawa:
        while line and len(tawa) < B:
            tawa.append(line.popleft())
        kadam += 1
        khaali += B - len(tawa)
        tawa = [x - 1 for x in tawa if x > 1]
    return kadam, khaali

jawab = [5, 60, 8, 12, 50, 6, 10, 7, 9, 40, 5, 8]     # har user ke token
for f in (static, continuous):
    k, kh = f(jawab, 4)
    print(f"{f.__name__:<11} {k:>3} kadam, {sum(jawab) / k:.1f} "
          f"token/kadam, khaali jagah {kh / (4 * k):.0%}")
```

Page aur prefix caching saath mein. Har page ka naam uske **aur usse pehle ke saare** tokens se banta hai:

```python
P = 4                                       # ek page = 4 token

class Server:
    def __init__(self):
        self.pages = set()

    def aao(self, tokens):
        mila, toota = 0, False
        for i in range(0, len(tokens) - len(tokens) % P, P):
            naam = hash(tuple(tokens[:i + P]))    # shuru se yahan tak
            if naam in self.pages and not toota:
                mila += P
            else:
                toota = True
                self.pages.add(naam)
        return mila

niyam = "tum dukaan ke madadgar ho hamesha pyaar se bolo".split()   # 9
s = Server()
for q in ["refund kab milega bhai", "order kahan hai mera", None]:
    t = niyam + q.split() if q else ["aaj"] + niyam + ["hello", "ji"]
    print(f"{len(t)} token, cache se {s.aao(t)}:", " ".join(t)[:40])

users, lamba, had = [900, 120, 300, 2500], 256, 4096
print("pehle se poori jagah:", len(users) * had, "token")
print("page ke saath       :",
      sum(-(-u // lamba) * lamba for u in users), "token")
```

Speculative decoding sach mein, do mini GPT ke saath. Chhota tukka lagata hai, bada jaanchta hai:

```ml
import torch
from torch.nn import functional as F
from mini_data import akshar, decode, encode, galti, sikhao, train
from mini_gpt import MiniGPT

bada = sikhao(400)
torch.manual_seed(1)
chhota = MiniGPT(len(akshar), D=24, L=1)
opt = torch.optim.AdamW(chhota.parameters(), lr=5e-3)
for _ in range(400):
    loss = galti(chhota, train)
    opt.zero_grad(); loss.backward(); opt.step()

bulaya = {"bada": 0}
@torch.no_grad()
def agla(model, ids, n=1):                  # aakhri n jagah ke jawab
    if model is bada:
        bulaya["bada"] += 1
    return model(torch.tensor([ids]))[0, -n:].argmax(-1).tolist()

def seedha(ids, kitne):
    for _ in range(kitne):
        ids = ids + agla(bada, ids)
    return ids

def tukka(ids, kitne, k):
    ant, maane, kul = len(ids) + kitne, 0, 0
    while len(ids) < ant:
        t = ids
        for _ in range(min(k, ant - len(ids) - 1)):
            t = t + agla(chhota, t)
        naye = t[len(ids):]
        sach = agla(bada, t, len(naye) + 1)       # ek baar mein sab
        ok = 0
        while ok < len(naye) and naye[ok] == sach[ok]:
            ok += 1
        ids = ids + naye[:ok] + [sach[ok]]        # galat ki jagah sahi
        maane, kul = maane + ok, kul + len(naye)
    return ids, maane / kul

p = encode("\nmeena ko ")
a = seedha(p, 50)
print(f"seedha : bada model {bulaya['bada']} baar chala")
for k in (2, 4, 8):
    bulaya["bada"] = 0
    b, hissa = tukka(p, 50, k)
    print(f"tukka {k}: bada model {bulaya['bada']:>2} baar, "
          f"{hissa:.0%} tukke sahi, jawab same: {a == b}")
```

Tensor parallel ka asli idea, aur kitne server chahiye:

```python
import math
import numpy as np

rng = np.random.default_rng(0)
W, x = rng.normal(size=(8, 6)), rng.normal(size=8)
gpu1, gpu2 = W[:, :3], W[:, 3:]               # columns baant do
print("do GPU = ek GPU:", np.allclose(
    np.concatenate([x @ gpu1, x @ gpu2]), x @ W))

def server_chahiye(req_per_sec, sec_per_req, saath_mein, bhara=0.7):
    chal_rahe = req_per_sec * sec_per_req     # Little's law
    return chal_rahe, math.ceil(chal_rahe / (saath_mein * bhara))

for waqt, rps in [("subah", 2), ("dopahar", 15), ("IPL final", 60)]:
    n, s = server_chahiye(rps, 8, 32)
    print(f"{waqt:<9} {n:>3} request ek saath -> {s:>2} server")
```

### Line by line
- Wahi 12 jawab, wahi 4 jagah. Continuous batching mein kam kadam aur bahut kam khaali jagah. Yeh setting nahi, server badalne se milta hai: vLLM, SGLang jaise server ise khud karte hain.
- Doosri request ko niyam ke pehle 8 token cache se mile. Teesri mein sab wahi tha, bas shuru mein "aaj" jud gaya, aur cache se **zero** mila. Prefix matlab bilkul shuru se same.
- Speculative decoding ka jawab hubahu wahi raha, kyunki har tukka bade model ne jaancha. `k` badhane par sahi tukkon ka hissa girta hai: galat tukka lagte hi uske baad wale bekaar.
- **Little's law**: ek saath chal rahi requests = aane ki raftaar x har ek ka waqt.
- 70% hi bharte hain, taaki achanak bheed par line na lage.

Autoscaling mein pech: LLM server ko uthne mein kai minute lag sakte hain (GPU milna, kai GB weights load hona). Isliye CPU % par nahi, **line ki lambai** ya chalti requests par scale karo, kam se kam ek server hamesha garam rakho, aur bheed ke waqt pata ho to pehle se badhao.

### Galti mat karna
Load test ek hi prompt baar-baar bhej kar mat karo. Prefix cache use har baar muft kar dega aur number jhoothe achhe aayenge. Asli jaise alag-alag prompt, alag lambai, aur asli jaisi bheed bhejo. Aur prefix cache ek hi company ke andar baanto: alag grahakon mein cache baantne par raftaar ke farak se pata chal sakta hai ki doosre ne kya poochha tha.

### Yaad rakho
Khaali jagah turant bharo, same shuruaat dobara mat padho, aasaan token ka tukka lagao.

### Practice
Q66.1 Tawe ka size 8 karke dono batching chalao. Kiska faayda zyada badha?
Q66.2 System prompt mein `Aaj ki tareekh: ...` sabse upar likhi hai. Prefix cache par asar aur ilaaj?
Q66.3 Model 60 GB ka hai, tumhare paas 24 GB wale 4 GPU ek machine mein hain. Kaunsa parallelism? Aur agar model 10 GB ka ho?
Q66.4 `server_chahiye` se nikaalo: 40 request/second, har ek 5 second, ek server 50 sambhalta hai.
Q66.5 Speculative decoding kab bekaar ya ulta nuksaan karega? Do haalat.

## 67. Quantization aur GPU memory

### Kahani
Kirana wale chacha pehle paise tak hisaab likhte the: 12 rupaye 37 paise. Copy jaldi bhar jaati thi. Phir unhone sirf poore rupaye likhna shuru kiya. Har line mein thodi galti, par mahine ka hisaab lagbhag wahi, aur copy aadhi. Par ek din **sone ki dukaan** ka hisaab bhi usi copy mein likha: ek hi badi cheez ke chakkar mein baaki sab gol ho gaya. Quantization mein bhi yahi do baatein hain: gol karna, aur bade number se bachna.

### Matlab kya hai
- **Quantization** = weights ko kam bits mein rakhna. Memory kam, aur decode tez, kyunki memory se kam padhna padta hai.

| Type | Bits | Yaad rakho |
|---|---|---|
| **FP32** | 32 | poora, training ka purana default |
| **FP16** | 16 | bada number 65,504 tak hi |
| **BF16** | 16 | FP32 jitni range, baareeki kam. Training ka aam roop |
| **INT8** | 8 | sirf 256 alag number |
| **INT4** | 4 | sirf 16 alag number |

- INT8 aur INT4 mein asli number = `chhota poora number x scale`. **Scale** alag se rakhte hain.
- **GPTQ** = ek-ek layer ko gol karta hai aur us galti ko bache hue weights mein theek karta jaata hai. **AWQ** = kuch asli text chala kar dekhta hai kaunse weights ka asar zyada hai, unhe bachata hai. **GGUF** = tareeka nahi, llama.cpp ki **file ka format**. Uske andar `Q4_K_M`, `Q8_0` jaise quantization hote hain.

| Machine | Kis kaam ki |
|---|---|
| **CPU** | har jagah hai, chhote model, dheere |
| **GPU** | hazaaron chhote hisaab saath, tez memory. LLM ka aam ghar |
| **TPU** | Google ki chip, matrix ke hisaab ke liye bani |
| **NPU** | phone aur laptop mein chhoti chip, kam bijli mein chhote model |

**VRAM** = GPU ki apni memory. LLM mein aksar yahi pehle khatam hoti hai, raftaar baad mein.

### Code
Quantization apne haath se, aur "sone ki dukaan" wali dikkat:

```ml
import torch

def quantize(w, bits, group=None):
    """group: kitne weights ek scale baantein. None = sab ek hi."""
    had = 2 ** (bits - 1) - 1                       # INT8: 127, INT4: 7
    g = w.reshape(-1, group or w.numel())
    scale = g.abs().amax(dim=1, keepdim=True) / had
    chhota = (g / scale).round().clamp(-had, had)   # yahi store hota hai
    return (chhota * scale).reshape(w.shape), chhota.to(torch.int8)

w = torch.tensor([0.12, -0.50, 0.33, 0.90])
wapas, chhota = quantize(w, 4)
print("INT4 mein:", chhota.flatten().tolist(), "-> wapas",
      wapas.numpy().round(2))

torch.manual_seed(0)
W = torch.randn(64, 64) * 0.1
W[0, 0] = 8.0                                       # sone ki dukaan
galti = lambda a: ((a - W)[W < 1].abs().mean() / 0.1).item()
for bits in (8, 4):
    print(f"INT{bits}: ek scale {galti(quantize(W, bits)[0]):.2f}, "
          f"har 32 ka apna scale {galti(quantize(W, bits, 32)[0]):.2f}")
print("FP16 ki had:", torch.finfo(torch.float16).max,
      "| BF16 ki had:", f"{torch.finfo(torch.bfloat16).max:.1e}")
```

Quality kitni giri? Mini GPT ko alag bits par rakh kar **naapo**:

```ml
import copy
import torch
from mini_data import galti, sikhao, val

def quantize(w, bits, group):
    had = 2 ** (bits - 1) - 1
    g = w.reshape(-1, group)
    s = g.abs().amax(1, keepdim=True).clamp(min=1e-8) / had
    return ((g / s).round().clamp(-had, had) * s).reshape(w.shape)

model = sikhao(500)
params = sum(p.numel() for p in model.parameters())

def jaancho(m):
    torch.manual_seed(5)
    with torch.no_grad():
        return sum(galti(m, val).item() for _ in range(20)) / 20

print(f"FP32: {params * 4 / 1024:>4.0f} KB, loss {jaancho(model):.3f}")
for bits in (8, 4, 3, 2):
    m = copy.deepcopy(model)
    with torch.no_grad():
        for p in m.parameters():
            if p.dim() == 2 and p.shape[1] % 8 == 0:    # matrix hi
                p.copy_(quantize(p, bits, 8))
    kb = params * (bits + 16 / 8) / 8 / 1024      # har 8 par ek 16-bit scale
    print(f"INT{bits}: {kb:>4.0f} KB, loss {jaancho(m):.3f}")
```

GPU kharidne ya kiraye par lene se pehle ka hisaab:

```python
def vram(param_arab, bits, kv_kb_token, tokens, users, upar=1.1):
    weights = param_arab * 1e9 * bits / 8 / 2**30
    cache = kv_kb_token * 1024 * tokens * users / 2**30
    return weights, cache, (weights + cache) * upar

print("8 arab parameters, KV 128 KB har token")
for bits, tokens, users in [(16, 4000, 1), (4, 4000, 1), (4, 4000, 20),
                            (4, 32000, 20)]:
    w, c, kul = vram(8, bits, 128, tokens, users)
    gpu = next((g for g in (8, 16, 24, 48, 80) if g >= kul), "ek mein nahi")
    print(f"{bits:>2}-bit, {tokens:>6,} token x {users:>2} user: weights "
          f"{w:4.1f} + cache {c:4.1f} = {kul:4.1f} GB -> GPU {gpu}")
```

### Line by line
- INT4 mein har weight -7 se 7 ka ek ank ban gaya. Wapas aane par number paas ka aaya, theek wahi nahi.
- Ek hi bada weight (8.0) tha to INT4 mein ek scale par lagbhag sab chhote weights 0 ban gaye. Har 32 ka alag scale rakha to nuksaan sirf usi group tak raha. Isiliye asli tareeke **group** ya **channel** ke hisaab se scale rakhte hain.
- Mini GPT mein INT8 par loss lagbhag wahi, INT4 par thoda bada, uske neeche jaldi bigda. Kitna bigdega, yeh har model aur har kaam ka alag hai.
- Memory ka hisaab: ek user par weights bhaari, 20 users aur lambe text par **KV cache** weights se bada ho gaya. Log aksar isi ko bhool jaate hain.
- `upar=1.1` ek andaza hai, server ke apne kaam ke liye. Asli number chala kar dekho.

Kaise chunein: pehle BF16 mein apna test chalao. Phir INT8, phir INT4. Jis par tumhara **apna** number girna shuru ho, usse ek upar wala lo. Ek salah aur: aksar bada model INT4 mein, chhote model FP16 se behtar nikalta hai, jab dono barabar memory lete hon. Par ise bhi naap kar hi maano.

### Galti mat karna
"Do line ki chat theek lagi, INT4 chalega" kaafi jaanch nahi. Nuksaan pehle wahan dikhta hai jahan tum nahi dekhte: lamba hisaab, code, **Hindi ya doosri kam dikhi bhasha**, aur lamba context. Apna golden set (Chapter 97) dono par chalao. Aur training/fine-tuning wali file aur quantized file dono sambhal kar rakho: quantized se wapas poora model nahi banta.

### Yaad rakho
Weights = parameters x bits / 8. Upar KV cache jodo. Kam bits tab tak, jab tak apna test na gire.

### Practice
Q67.1 32 arab parameters: FP16, INT8, INT4 mein kitne GB? (10 ki power se)
Q67.2 `[0.1, 0.2, 5.0]` ko INT4 mein ek scale se quantize karo. Chhote number kya bane?
Q67.3 `vram` ko ulta karo: `users_kitne(gpu_gb, ...)` jo bataye kitne user aayenge, aur 0 bhi sahi de.
Q67.4 Ek model page par `Q4_K_M.gguf`, `AWQ` aur `safetensors` BF16 teeno hain. Laptop, GPU server aur fine-tuning ke liye kaunsa?
Q67.5 KV cache ko bhi INT8 kar dein to kya faayda aur kya khatra?

## 68. Apne computer par model

### Kahani
Gaon mein bijli do tareeke se aati hai. **Bijli company ki line:** switch dabao, unit ka paisa do. **Apna generator:** khareedo, diesel daalo, kharab ho to khud theek karo, par line jaaye to bhi pankha chalta hai. Shaadi roz ho to generator sasta, mahine mein ek bulb jalana ho to line. Cloud API aur apna model bilkul aise hi hain.

### Matlab kya hai
- **Cloud API** = company ka server, har token ka paisa. **Self host** = model apni machine ya apne kiraye ke GPU par. **On-device** = user ke phone ya browser mein hi.
- **Hugging Face Hub** = models ka bada godaam, GitHub jaisa. Har model ka page, model card, licence aur files.

| Tool | Kya hai | Kab |
|---|---|---|
| **Ollama** | ek command mein model | laptop par seekhna, chhoti team ka andar ka tool |
| **llama.cpp** | C++ ka halka engine, GGUF files | CPU, Mac, chhoti machine. Ollama jaise kai tool iske khandaan se nikle |
| **LM Studio** | click wali app, chat screen ke saath | jise terminal nahi chahiye |
| **vLLM** | GPU server, continuous batching, paged attention | production, bahut users |
| **SGLang** | GPU server, prefix caching par zor | production, lambe same prompt, agents |
| **TGI** | Hugging Face ka purana server | naya project mat shuru karo: ab sirf maintenance mode mein hai, woh khud vLLM ya SGLang ki salah dete hain |

- **OpenAI-compatible API** = `/v1/chat/completions` ka dhaancha lagbhag sabne apna liya hai. Isliye code wahi rehta hai, sirf `base_url` badalta hai.

### Code
Yeh commands tumhari machine par chalengi. Yahan output nahi dikhaya, kyunki model kai GB ke hote hain:

```sh norun
# Ollama: server localhost:11434 par
ollama pull <model>
ollama run <model>

# llama.cpp: port khud likho
llama-server -m model.gguf -c 8192 --port 8080
# ya seedha Hub se:
llama-server -hf <user>/<model>-GGUF:Q4_K_M --port 8080

# vLLM: GPU wali machine par
vllm serve <user>/<model> --port 8000 --api-key "$MERI_KEY"

# SGLang
python -m sglang.launch_server --model-path <user>/<model> --port 30000
```

LM Studio ka local server `http://localhost:1234/v1` par milta hai.

Hub par ek model mein kya hota hai? Ek chhota random model banate hain aur files dekhte hain:

```ml
import json
import os
import torch
from transformers import AutoModelForCausalLM, LlamaConfig, LlamaForCausalLM
from transformers.utils import logging
logging.disable_progress_bar()

torch.manual_seed(0)
m = LlamaForCausalLM(LlamaConfig(
    vocab_size=100, hidden_size=32, intermediate_size=64,
    num_hidden_layers=2, num_attention_heads=4, num_key_value_heads=2,
    max_position_embeddings=128)).eval()
m.save_pretrained("mera-model")
for f in sorted(os.listdir("mera-model")):
    print(f"{f:<24}{os.path.getsize('mera-model/' + f):>8,} bytes")
c = json.load(open("mera-model/config.json"))
for k in ("model_type", "num_hidden_layers", "num_key_value_heads",
          "max_position_embeddings"):
    print("  ", k, "=", c[k])

m2 = AutoModelForCausalLM.from_pretrained("mera-model").eval()
x = torch.tensor([[1, 2, 3]])
print("wapas khula, same:", torch.equal(m(x).logits, m2(x).logits))
```

Ab ek **nakli** OpenAI-compatible server. Asli Ollama ya vLLM ki jagah yeh jawab dega, par dhaancha wahi hai:

```python app
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

app = FastAPI()

class Msg(BaseModel):
    role: str
    content: str

class Chat(BaseModel):
    model: str
    messages: list[Msg]
    temperature: float = 1.0
    max_tokens: int = 256

@app.post("/v1/chat/completions")
def chat(c: Chat, authorization: str = Header("")):
    if authorization != "Bearer ghar-ki-key":
        raise HTTPException(401, "key galat")
    jawab = f"Namaste! Tumne kaha: {c.messages[-1].content}"
    n_in = sum(len(m.content.split()) for m in c.messages)   # andaza
    return {"model": c.model, "choices": [{
                "index": 0, "finish_reason": "stop",
                "message": {"role": "assistant", "content": jawab}}],
            "usage": {"prompt_tokens": n_in,
                      "completion_tokens": len(jawab.split())}}
```

```try
POST /v1/chat/completions {"model": "x", "messages": [{"role": "user", "content": "hi"}]}
```

Client ek hi, jagah do. Yahan asli HTTP ki jagah FastAPI ka test client laga hai:

```python
from fastapi.testclient import TestClient
from main import app

JAGAH = {"ghar": {"base_url": "/v1", "model": "chhota-open",
                  "key": "ghar-ki-key"},
         "cloud": {"base_url": "https://api.example.com/v1",
                   "model": "bada-band", "key": "cloud-ki-key"}}

def poochho(sawaal, jagah, http):
    j = JAGAH[jagah]
    r = http.post(f"{j['base_url']}/chat/completions",
                  headers={"Authorization": f"Bearer {j['key']}"},
                  json={"model": j["model"], "messages": [
                      {"role": "user", "content": sawaal}]})
    r.raise_for_status()
    d = r.json()
    if d["choices"][0]["finish_reason"] != "stop":
        raise ValueError("jawab adhoora hai")
    return d["choices"][0]["message"]["content"], d["usage"]

print(poochho("paani kab aayega", "ghar", TestClient(app)))
```

Paisa: kab apna generator sasta? Daam **nakli** hain:

```python
def tulna(req_din, inp, out, api_in, api_out, gpu_ghanta, insaan_mahina):
    tok_in, tok_out = req_din * 30 * inp / 1e6, req_din * 30 * out / 1e6
    api = tok_in * api_in + tok_out * api_out
    apna = gpu_ghanta * 24 * 30 + insaan_mahina
    return api, apna

for r in (1_000, 50_000, 500_000):
    api, apna = tulna(r, 1500, 300, 25, 100, 80, 40_000)
    print(f"{r:>7,} request/din: API Rs {api:>9,.0f}, apna Rs {apna:,.0f}"
          f" -> {'API' if api < apna else 'apna'}")
```

### Line by line
- `config.json` model ka naksha hai, `model.safetensors` weights, `generation_config.json` salah wali sampling setting. Asli model mein tokenizer ki file, README (model card) aur LICENSE bhi hogi. Yeh config padh kar tum Chapter 65 aur 67 ka hisaab khud laga sakte ho.
- Bina key ke 401 mila. Client ka code jagah badalne par nahi badla, sirf settings.
- Kam requests par API sasta, bahut zyada par apna. Par apne wale ka hisaab maanta hai ki **ek** GPU itna bojh utha lega. Yeh Chapter 65 aur 66 se jaancho. Raat ko khaali khada GPU bhi paisa leta hai.

Aur sirf paisa nahi: data bahar nahi ja sakta, net nahi hai, ya apna fine-tuned model hai to self host. Sabse taakatwar model chahiye, team chhoti hai, ya bheed upar-neeche hoti hai to API. **On-device** mein data phone se nikalta hi nahi aur bina net chalta hai, par model bahut chhota, battery aur garmi ki dikkat, aur har purane phone par test karna padta hai.

**Open model ka ek mashhoor naam: DeepSeek.** Yeh China ki company hai jo apne kai model ke weights khule chhodti hai. Do alag cheezein hain, inhe mat milao: (1) weights download karke **apne** computer par, data ghar mein; (2) unki **API**, jisme data unke server par jata hai. Office ka data ho to pehle (2) ki ijaazat poochho. Yahi sawaal har company ki API par poochho.

**Browser ke andar model: Transformers.js.** Chhota model user ke browser mein hi chalta hai (ONNX Runtime par, WebGPU ho to tez). Server ka kharcha zero, data phone se bahar nahi. Pehli baar model download hone mein samay lagta hai, isliye chhote kaam: bhaav pehchanna, embedding, awaaz se text.

### Galti mat karna
- "OpenAI-compatible" ka matlab "bilkul same" nahi. Ollama ke docs mein `tool_choice` aur `logit_bias` jaise kuch field support nahi hain. Jo field tum use karte ho, usi server par test karo.
- **Context chup-chaap kat sakta hai.** Ollama docs mein default 4,096 token likha hai, chahe model lakhon ka ho. Lamba document diya aur jawab bekaar? Pehle yeh dekho. `OLLAMA_CONTEXT_LENGTH` se badlo, memory ka dhyan rakh kar.
- Server ko `0.0.0.0` par bina key ke internet par mat kholo. Koi bhi tumhara GPU chala lega. Aage nginx ya gateway, key aur HTTPS lagao.
- Hub se anjaan model mein `trust_remote_code=True` mat lagao. Yeh doosre ka code tumhari machine par chalata hai. `safetensors` lo, aur version (commit) pakka karo.

### Yaad rakho
Laptop: Ollama. Production GPU: vLLM ya SGLang. Code ek, `base_url` alag.

### Practice
Q68.1 Hospital, 200 request roz, data bahar nahi ja sakta, ek 24 GB GPU hai. Kya sujhaoge?
Q68.2 `poochho` mein fallback jodo: "ghar" fail ho to "cloud" par jao. Kaunsa data cloud par **nahi** jaana chahiye?
Q68.3 `tulna` se nikaalo ki kitni request/din par dono barabar hote hain.
Q68.4 Ollama par lambe document ka jawab document ke aakhri hisse se hi aa raha hai. Kya jaanchoge?
Q68.5 Agar machine par Ollama hai: ek chhota model chalao aur wahi sawaal temperature 0 par 5 baar poochho. Kya dikha?

## 69. Prompt caching aur Batch API

### Kahani
Gulab jamun wala subah ek hi baar badi kadhai mein **chashni** banata hai. Din bhar jo bhi aaye, jamun usi mein. Har grahak ke liye nayi chashni banata to shaam tak do hi grahak nipat-te. Par ek shart: chashni **pehle** se tayyar aur sabke liye same ho. Aur shaadi ka order, jo kal chahiye, raat ko sasti gas par banta hai. Pehla hai **prompt caching**, doosra **batch**.

### Matlab kya hai
- **Prompt caching** = Chapter 66 ka prefix caching, par API company ke server par, aur bill mein chhoot ke saath. Har baar wahi lamba niyam, tools aur document bhejte ho to uska hisaab dobara nahi hota.
- **Cache prefix order** = jo kabhi nahi badalta woh **sabse pehle**, jo har baar badle woh **sabse baad mein**. Ek akshar bhi badla to uske baad ka sab naya.

```text
tools -> system niyam -> bada document -> purani baatein -> naya sawaal
[------------- kabhi na badle -----------]                 [badalta hai]
```

- **Batch API** = "jaldi nahi hai" wale kaam. Requests ki ek file do, jawab baad mein lo. OpenAI aur Claude dono ke docs (December 2026) mein 50% chhoot aur 24 ghante ki had likhi hai.
- **Effort / thinking budget** = model kitna soche. Zyada sochna = zyada output token = zyada bill aur intezaar. Pehle token ki ginti (budget) dete the, ab kai API mein `low`, `medium`, `high` jaise darje hain.

| | Claude API docs | OpenAI API docs |
|---|---|---|
| Chaalu kaise | `cache_control` lagao | apne aap |
| Kam se kam lambai | model par tika hai, docs dekho | 1,024 token (naye model) |
| Cache likhna | aam daam ka 1.25 guna (5 minute wala) | naye model par 1.25 guna |
| Cache padhna | zyada tar 0.1 guna | naye zyada tar par 0.1 guna |

Yeh number badalte hain. Lagane se pehle docs kholo.

### Code
Ek **nakli** provider jo upar wale niyam maanta hai. Dekho sirf **kram** se bill kitna badalta hai:

```python
class NakliAPI:
    IN, OUT = 100, 500                    # nakli: Rs per 10 lakh token
    LIKHO, PADHO, KAM_SE_KAM, TTL = 1.25, 0.1, 1000, 300

    def __init__(self):
        self.cache, self.bill = {}, 0.0

    def bulao(self, hisse, out, waqt):
        """hisse: [(text, token, yahan_tak_cache)], shuru se kram mein."""
        prefix, jod, mila, naya = "", 0, 0, []
        for text, n, nishaan in hisse:
            prefix, jod = prefix + "|" + text, jod + n
            if nishaan and jod >= self.KAM_SE_KAM:
                if self.cache.get(prefix, -1) >= waqt:
                    mila = jod
                else:
                    naya.append(jod)
                self.cache[prefix] = waqt + self.TTL      # taaza karo
        likha = max(naya, default=mila) - mila if naya else 0
        aam = jod - mila - likha
        self.bill += (aam * self.IN + likha * self.IN * self.LIKHO
                      + mila * self.IN * self.PADHO
                      + out * self.OUT) / 1e6
        return {"padha": mila, "likha": likha, "aam": aam}

def din(banao, sawaal=100, gap=20):
    api = NakliAPI()
    u = [api.bulao(banao(i), 200, i * gap) for i in range(sawaal)]
    return api.bill, u[1]

NIYAM, DOC = ("niyam", 800), ("dukaan ki kitaab", 8000)
bina = lambda i: [(*NIYAM, 0), (*DOC, 0), (f"sawaal {i}", 50, 0)]
sahi = lambda i: [(*NIYAM, 0), (*DOC, 1), (f"sawaal {i}", 50, 0)]
galat = lambda i: [(f"waqt 10:{i}", 10, 0), (*NIYAM, 0), (*DOC, 1),
                   (f"sawaal {i}", 50, 0)]
for naam, f in [("bina cache", bina), ("sahi kram", sahi),
                ("upar waqt likha", galat)]:
    b, u = din(f)
    print(f"{naam:<16} Rs {b:5.1f}  doosri request: {u}")
b, _ = din(sahi, gap=400)
print(f"{'har 400 s par ek':<16} Rs {b:5.1f}  (cache 300 s mein thanda)")
```

Asli Claude API mein (key chahiye, isliye output nahi):

```python norun
import anthropic

client = anthropic.Anthropic()
r = client.messages.create(
    model="<docs se model ka naam>",
    max_tokens=4000,
    output_config={"effort": "medium"},
    system=[
        {"type": "text", "text": NIYAM},
        {"type": "text", "text": DUKAAN_KI_KITAAB,
         "cache_control": {"type": "ephemeral"}},    # yahan tak cache
    ],
    messages=[{"role": "user", "content": sawaal}],
)
u = r.usage
print(u.cache_creation_input_tokens, u.cache_read_input_tokens,
      u.input_tokens)
```

**Batch:** file banao, aur jawab wapas jodo. Jawab **kisi bhi kram** mein aa sakte hain, isliye `custom_id`:

```python
import json
import random

reviews = {"r1": "bahut achha", "r2": "toota hua mila", "r3": "theek hai"}
lines = [json.dumps({
    "custom_id": k, "method": "POST", "url": "/v1/chat/completions",
    "body": {"model": "<model>", "max_tokens": 5, "messages": [
        {"role": "user", "content": f"khush ya naraaz: {t}"}]}})
    for k, t in reviews.items()]
print(lines[0][:74])

# nakli jawab: kram bigda hua, ek fail
aaye = [{"custom_id": "r3", "text": "khush"},
        {"custom_id": "r1", "text": "khush"},
        {"custom_id": "r2", "error": "expired"}]
random.Random(1).shuffle(aaye)
mila = {a["custom_id"]: a["text"] for a in aaye if "text" in a}
dobara = [k for k in reviews if k not in mila]
for k in reviews:
    print(k, "->", mila.get(k, "nahi mila"))
print("dobara bhejo:", dobara)
```

**Calculator:** caching, batch aur effort saath mein:

```python
def kharcha(req, fix, badle, dikhe, soche, cache=0.0, batch=False,
            r_in=100, r_out=500):
    """cache: kitni requests ko prefix taiyaar mila (0 se 1)."""
    inp = fix * (cache * 0.1 + (1 - cache) * 1.25 if cache else 1) + badle
    ek = (inp * r_in + (dikhe + soche) * r_out) / 1e6
    return req * ek * (0.5 if batch else 1)

aam = dict(req=10_000, fix=8000, badle=100, dikhe=300)
for naam, k in [("seedha, zyada soch", dict(soche=2000)),
                ("+ kam effort", dict(soche=400)),
                ("+ caching (95% hit)", dict(soche=400, cache=0.95)),
                ("raat ko batch", dict(soche=400, batch=True))]:
    print(f"{naam:<21} Rs {kharcha(**aam, **k):>7,.0f}")
```

### Line by line
- Sahi kram mein doosri request ne 8,800 token cache se padhe, sirf 50 aam daam par. Upar ek chhoti si "waqt" ki line ne **sab** bigaad diya: har baar naya likhna pada, aur likhna aam daam se mehanga hai. Isliye bina cache se bhi zyada bill aaya!
- Requests ke beech gap cache ki umar se lamba ho to bhi faayda nahi. Kam chalne wale bot mein caching ulti pad sakti hai.
- Pehli request hamesha mehngi hai. Vasool kab hoti hai? Do request ka hisaab, sirf thehre hue hisse par: `1.25 + 0.1 = 1.35`, bina cache `2.0`. Yaani doosri hi request par faayda.
- Batch mein ek request fail hui. `custom_id` se pata chala kaunsi, sirf wahi dobara bhejo.
- Calculator ke soch wale token andaze hain. Asli response ke `usage` mein output token dekho: zyada tar API mein sochne ke token bhi output mein gine jaate hain, bhale dikhein nahi.

**Kaunsa kahan:** chatbot = caching. Raat ki report, 1 lakh review ke label, evals = batch. Mushkil sawaal = effort upar, aasaan = neeche. Batch ke andar caching bhi chal sakti hai, par docs kehte hain ki hit ka vaada nahi.

### Galti mat karna
Cache **chup-chaap** tootta hai, error nahi aata. Aam kaaran: system prompt mein tareekh ya user ka naam, tools ki list ka kram har baar alag (set ya dict se bana), JSON ki keys ka kram, beech mein effort ya tools badalna. Ilaaj: `cache_read` token ka hissa dashboard par rakho aur gire to alarm bajao. Ek test bhi likho ki do alag users ke prompt ka prefix byte-byte same hai.

### Yaad rakho
Thehra hua upar, badalta hua neeche. Jaldi nahi to batch. Soch utni jitni zaroorat.

### Practice
Q69.1 In hisson ko sahi kram do: aaj ka mausam, tools, user ka sawaal, company ke niyam, 50 page ki policy, purani chat.
Q69.2 Likhna 1.25, padhna 0.1. `n` request par caching aur bina caching ka kharcha likho aur n = 1, 2, 10 par chalao.
Q69.3 `prefix_same(a, b)` test likho jo do prompt ka pehla alag akshar kahan hai yeh bataye.
Q69.4 In mein se batch mein kya jayega: live chat, 2 lakh product ke description, roz raat ke evals, OTP wala bot.
Q69.5 Effort `low` se `high` karne ka faisla kaise loge? Teen number jo naapoge.

## Revision Test 12

R12.1 Logits aane se token chunne tak: temperature, chhanni, softmax, sampling ka safar 4 line mein.
R12.2 `entropy(p)` likho aur dikhao ki temperature badhne par woh badhti hai.
R12.3 User bolta hai "jawab shuru hone mein der lagti hai, phir tez aata hai". Kaunsa number, kaunsa ilaaj?
R12.4 13 arab parameters, 4-bit weights, KV 160 KB har token, 8,000 token, 10 user. 24 GB GPU chalega?
R12.5 Continuous batching, prefix caching, speculative decoding: teeno kis bekaar kaam ko bachate hain?
R12.6 GPTQ, AWQ, GGUF: kaun tareeka hai, kaun file format?
R12.7 System prompt 6,000 token ka hai aur usme sabse upar user ka naam hai. Bill aur TTFT dono par asar batao, aur theek karo.
R12.8 Temperature 0, seed same, phir bhi eval ke do run mein 1% farak. Bug hai? Kya karoge?

## Project 12: Inference Planner

**Goal:** Boss poochhta hai: "Is model ko khud chalayein ya API lein? Kaunsa GPU? Kitne users?" Ek planner banao jo model ke `config.json` jaise numbers se jawab de, hisaab ke saath.

**Kaise dikhega:**

```text
model 8B, 32 layers, KV 128 KB/token
bits  weights  users  token/s (had)  server
  16  14.9 GB     16         34          6
   8   7.5 GB     33         67          2
   4   3.7 GB     42        134          1
API Rs 648,000/mahina, apna (4-bit) Rs 57,600
sujhaav: apna server, 4-bit, x1 (pehle quality test karo)
```

(GPU aur saare daam yahan nakli hain: 24 GB, 500 GB/s. Tumhare config par number alag aayenge.)

**Niyam:**

- Input: layers, KV heads, head_dim, parameters, GPU ki memory aur bandwidth, context, bheed (request/second), token in aur out.
- Memory: weights + KV cache + 10% upar. Jo na aaye uske liye saaf "nahi aayega", minus number nahi.
- Ek user ki raftaar ki upari had: bandwidth / weights. Saaf likho ki yeh **had** hai, vaada nahi.
- Server ki ginti Little's law se, 70% bharaav par.
- API aur apne server ka mahine ka kharcha. Daam bahar se do, code mein mat chhupao.
- Har formula ka kam se kam ek test, jiska jawab tumne haath se nikaala ho.

**Steps:**

1. `Model` aur `GPU` dataclass banao.
2. `weights_gb`, `kv_gb`, `users`, `raftaar` alag chhote functions.
3. 16, 8 aur 4 bit ki table.
4. Kharche ki tulna aur ek line ka sujhaav, kaaran ke saath.
5. Tests: model bahut bada, zero bheed, aur ek haath se nikaala hua case.

**Extra challenge:** Ek **sampler playground** jodo: FastAPI par `/likho` jo mini GPT se text likhe aur `temperature`, `top_k`, `top_p`, `min_p` le. Teen settings ka jawab saath-saath dikhao.
