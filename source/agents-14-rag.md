# Part 14: RAG Pro aur Multimodal

## 77. Chunking: sahi tukde

### Kahani
Dadi ganna kaatti hain. Bahut bada tukda muh mein nahi jaata, bahut chhota kaato to ras nikal jaata hai. Aur kaatna gaanth par nahi, gaanth ke **beech** hota hai. Document ke tukde bhi aise hi: na bahut bade, na bahut chhote, aur baat ke beech se nahi kaatna.

### Matlab kya hai
Chapter 15 mein humne ek line ko ek chunk maana tha. Asli document mein yeh chunna padta hai:

- **Fixed chunking** = har 500 akshar (ya token) par kaat do. Aasaan, par vaakya beech se kat sakta hai.
- **Overlap** = har chunk pichhle ka thoda hissa dohraye, taaki kati hui baat ek taraf to poori mile.
- **Recursive chunking** = pehle paragraph par todo. Phir bhi bada ho to line par, phir vaakya par, phir shabd par.
- **Sentence chunking** = poore vaakya gin kar jodo.
- **Semantic chunking** = jahan **vishay badle** wahan kaato. Paas-paas ke vaakyon ke embedding ka milaan dekh kar pata chalta hai.
- **Parent-child** = dhoondne ke liye chhota tukda (child), model ko dene ke liye uska bada paragraph (parent).
- **Late chunking** = pehle poora document model ko padhao, phir har tukde ka vector banao. Isse "It" ya "woh" jaise shabd ka matlab bhi vector mein aa jaata hai.
- **Metadata** = har chunk ke saath source, page, heading, tareekh aur kaun dekh sakta hai.
- **Parsing** = PDF, table ya web page se saaf text nikalna. Zyada tar RAG yahin tootta hai.

### Code
Fixed aur recursive, ek hi text par:

```python file=tukde.py
import re

def fixed(text, size, overlap=0):
    return [text[i:i + size]
            for i in range(0, len(text), size - overlap)]

def recursive(text, size, seps=("\n\n", "\n", ". ", " ")):
    if len(text) <= size or not seps:
        return [text.strip()] if text.strip() else []
    sep, baaki = seps[0], seps[1:]
    out, abhi = [], ""
    for p in text.split(sep):
        judkar = abhi + sep + p if abhi else p
        if len(judkar) <= size:
            abhi = judkar                      # jagah hai, jodte jao
            continue
        if abhi:                               # ". " ka nishaan wapas
            out.append(abhi.strip() + sep.strip())
        abhi = p
        if len(p) > size:                      # chhote sep se todo
            out += recursive(p, size, baaki)
            abhi = ""
    return out + ([abhi.strip()] if abhi.strip() else [])

def vaakya(text):
    return [v.strip() for v in re.split(r"(?<=[.!?])\s+", text)
            if v.strip()]
```

```python
from tukde import fixed, recursive

doc = """Fees must be paid by the 10th. A late fee of 50 rupees applies.

The library opens at 9. Books can be kept for two weeks. \
Lost books must be paid for."""

for naam, t in (("fixed", fixed(doc, 70)),
                ("overlap 20", fixed(doc, 70, 20)),
                ("recursive", recursive(doc, 70))):
    print(naam)
    for c in t:
        print("  |", c.replace("\n", " "))
```

**Semantic chunking**. Har vaakya ko agle se milao, jahan milaan gire wahan kaato:

```python
import textwrap
import numpy as np
from fastembed import TextEmbedding

V = ["School starts at eight in the morning.",
     "The gate closes ten minutes later.",
     "Late students must sign the register.",
     "The library has five thousand books.",
     "You can keep a book for two weeks.",
     "A late book costs two rupees a day.",
     "The football team trains on Friday.",
     "Matches are played on Sunday."]
v = np.array(list(TextEmbedding("BAAI/bge-small-en-v1.5").embed(V)))
milaan = (v[:-1] * v[1:]).sum(1)          # har vaakya ka agle se
print("milaan:", milaan.round(2))

had = np.quantile(milaan, 0.25)           # sabse kam wale 25%
tukda = [V[0]]
for m, agla in zip(milaan, V[1:]):
    if m < had:
        print(textwrap.fill("- " + " ".join(tukda), 70))
        tukda = []
    tukda.append(agla)
print(textwrap.fill("- " + " ".join(tukda), 70))
```

**Parent-child**. Dhoondo chhote par, do bada:

```python
import textwrap
import numpy as np
from fastembed import TextEmbedding
from tukde import vaakya

parents = [
    "Swimming class is on Monday. Bring a towel and a cap. "
    "Children under six need a parent with them.",
    "The canteen opens at noon. It serves rice and dal. "
    "Milk is free for children under six."]
child = [(i, s) for i, p in enumerate(parents) for s in vaakya(p)]
model = TextEmbedding("BAAI/bge-small-en-v1.5")
v = np.array(list(model.embed([s for _, s in child])))
q = next(iter(model.query_embed(["Can my 5 year old swim alone?"])))
i, s = child[int(np.argmax(v @ q))]
print("mila (child):", s)
print("model ko diya (parent):")
print(textwrap.fill(parents[i], 70))
```

**Late chunking**. "It has more than three million people" mein "It" kaun? Akela tukda nahi bata sakta. Iske liye har **token** ka vector chahiye. `onnx_embed` fastembed ke andar ka function hai, yahan seekhne ke liye use kar rahe hain:

```python
import numpy as np
from fastembed import TextEmbedding

V = ["Pune is a city in Maharashtra.",
     "It has more than three million people.",
     "The city is known for its colleges.",
     "Tea is grown in Assam."]
andar = TextEmbedding("BAAI/bge-small-en-v1.5").model

def token_vec(text):
    """Har token ka vector aur text mein uski jagah."""
    v = andar.onnx_embed([text]).model_output[0]
    return v, andar.tokenizer.encode(text).offsets

def ausat(v, jagah, a, b):
    andar_wale = [i for i, (x, y) in enumerate(jagah)
                  if y > x and x >= a and y <= b]
    m = v[andar_wale].mean(0)
    return m / np.linalg.norm(m)

poora = " ".join(V)
v, jagah = token_vec(poora)               # poora document ek saath
late, aam = [], []
for s in V:
    a = poora.index(s)
    late.append(ausat(v, jagah, a, a + len(s)))
    aam.append(ausat(*token_vec(s), 0, len(s)))      # akela tukda

sawaal = "What is the population of Pune?"
q = ausat(*token_vec(sawaal), 0, len(sawaal))
for naam, x in (("aam", aam), ("late", late)):
    score = np.array(x) @ q
    print(f"{naam:<5}{score.round(3)}\n     jeeta: {V[score.argmax()]}")
```

**PDF aur table**. Table ko seedha text banao to number apne heading se alag ho jaate hain. Har row ko apne heading ke saath ek chunk banao:

```python
import pymupdf

# pehle ek chhoti PDF banate hain, asli mein yeh tumhare paas hogi
d = pymupdf.open()
p = d.new_page()
p.insert_text((72, 80), "Bus fees 2026", fontsize=16)
rows = [("Route", "Stop", "Fee"), ("A", "Camp", "900"),
        ("B", "Kothrud", "1200")]
for i in range(4):                         # table ki lakeerein
    p.draw_line((72, 110 + i * 24), (342, 110 + i * 24))
    p.draw_line((72 + i * 90, 110), (72 + i * 90, 182))
for r, row in enumerate(rows):
    for c, t in enumerate(row):
        p.insert_text((78 + c * 90, 126 + r * 24), t)
d.save("fees.pdf")

page = pymupdf.open("fees.pdf")[0]
print("kachcha:", page.get_text().split("\n"))
upar, *baaki = page.find_tables().tables[0].extract()
print("heading:", upar)
for r in baaki:
    text = ", ".join(f"{h}: {x}" for h, x in zip(upar, r) if h)
    chunk = {"text": f"Bus fees 2026. {text}",
             "source": "fees.pdf", "page": 1, "kind": "table"}
    print("chunk:", chunk["text"])
print({k: x for k, x in chunk.items() if k != "text"})
```

### Line by line
- Fixed ne shabd ke beech se kaat diya. Overlap se kuch bachaav hua, par tukde phir bhi toote hue shuru hote hain. Recursive ne poore vaakya rakhe.
- Semantic ne teen vishay khud pehchane: samay, library, football. `quantile` isliye, kyunki "kitna kam matlab kam" har document mein alag hota hai.
- Parent-child mein jo child mila usme sirf din likha hai, jawab nahi. Par usi ke parent mein "six se chhote ke saath parent chahiye" bhi hai. Chhote tukde ne sahi mohalla dikhaya, bade ne poora jawab diya.
- Late chunking: aam tareeke mein "Pune is a city" jeeta, jisme jawab nahi hai. Late mein doosre vaakya ka score bahut upar gaya aur wahi jeeta, kyunki uske tokens ne "Pune" ko dekh liya tha. Par dhyan do: baaki vaakyon ke score bhi badhe aur jeet ka farak chhota hai. bge is kaam ke liye nahi bana, aur chhoti context mein lamba document samata bhi nahi. Isliye yeh lamba context wale embedding model ke saath use hota hai.
- PDF ke kachche text mein "900" akela pada hai. Table tool ne heading ke beech khaali column bhi de diye, isliye `if h` se unhe hataya. Aisi chhoti safaai har asli PDF mein karni padti hai. Table wale chunk mein likha hai ki yeh Route A, Camp ki Fee hai.

**Kaise chunein:** recursive se shuru karo, lagbhag 300-500 token, 10-15% overlap. Phir Chapter 82 ke tareeke se naapo aur tabhi badlo. FAQ mein ek sawaal-jawab = ek chunk. Code mein ek function = ek chunk.

### Galti mat karna
Chunk size par hafta lagana aur nikla hua text kabhi na dekhna. Header, footer, "Page 3 of 40", do column ka ulta-seedha text, scan ki hui PDF jisme text hai hi nahi. Pehle 20 chunk **aankh se padho**. Tumhe khud samajh na aaye to model ko bhi nahi aayega.

### Yaad rakho
Baat ke jod par kaato. Chhota dhoondne ke liye, bada samajhne ke liye. Har chunk ke saath uska pata.

### Practice
Q77.1 `fixed` mein overlap size ke barabar de do to kya hoga? Bachaav likho.
Q77.2 Markdown document ko heading par todo aur har chunk mein uski heading ka raasta (`Fees > Bus`) jodo.
Q77.3 Ek chunk mein kaunse 6 metadata rakhoge aur har ek kis kaam aayega?
Q77.4 Scan ki hui PDF pehchano: page par photo hai par text lagbhag nahi. Function likho.
Q77.5 Chunk bahut chhota aur bahut bada, dono ke do-do nuksaan.

## 78. Vector database andar se

### Kahani
Mele mein kho gaye dost ko dhoondna hai. Ek tareeka: har aadmi ka chehra dekho. Pakka milega, par shaam ho jayegi. Doosra: kisi se poocho "Aman kahan hai?", woh us taraf ishara kare, wahan jaakar phir poocho. Teen-chaar baar mein pahunch gaye. Kabhi-kabhi galat dukaan par bhi ruk jaoge, par kaam bahut jaldi hua.

### Matlab kya hai
**Doori kaise naapein:**

- **Cosine** = dono ki **disha** kitni ek jaisi. Lambai se farak nahi padta.
- **Dot product** = disha aur lambai dono.
- **Euclidean** = seedhi doori, scale se naapi hui.

**Kaise dhoondein:**

- **Exact search** = sabko dekho. 100% sahi, data badhe to dheema.
- **ANN** (Approximate Nearest Neighbour) = lagbhag sahi, bahut tez.
- **Recall** = asli top 10 mein se ANN ne kitne pakde. 9 pakde to recall 90%.
- **IVF** = vectors ko mohallon mein baanto. Sawaal ke paas wale kuch mohalle hi dekho (`probes`).
- **HNSW** = doston ka jaal, kai manzil mein. Upar ki manzil par thode log aur lambi chhalaang, neeche sab log aur chhote kadam. `ef_search` = kitne raaste ek saath yaad rakhne hain.
- **Product quantization (PQ)** = vector ke tukde karke har tukde ko ek chhote code se badal do. Memory bahut kam, thodi galti.
- **Metadata filter** = "sirf 2026 ke, sirf HR ke". Vector search ke saath yeh sabse chhupi mushkil hai.

### Code
Doori ka farak:

```python
import numpy as np

q = np.array([1.0, 1.0])
D = {"seedha, chhota": [0.5, 0.5], "thoda tedha, lamba": [3.0, 2.0],
     "ulti taraf": [-1.0, 0.2]}
print(f"{'':<20}cosine   dot  euclid")
for naam, v in D.items():
    v = np.array(v)
    cos = q @ v / np.linalg.norm(q) / np.linalg.norm(v)
    print(f"{naam:<20}{cos:6.2f}{q @ v:6.1f}"
          f"{np.linalg.norm(q - v):8.2f}")
```

Ab data aur asli jawab (exact). Isi file se IVF, HNSW aur PQ naapenge:

```python file=mela.py
import numpy as np

rng = np.random.default_rng(0)
N, DIM, K = 5000, 32, 10
kendra = rng.normal(size=(60, DIM))              # 60 vishay
X = kendra[rng.integers(0, 60, N)] + rng.normal(size=(N, DIM)) * 1.2
Q = kendra[rng.integers(0, 60, 50)] + rng.normal(size=(50, DIM)) * 1.2
X /= np.linalg.norm(X, axis=1, keepdims=True)
Q /= np.linalg.norm(Q, axis=1, keepdims=True)
SACH = np.argsort(-(Q @ X.T), axis=1)[:, :K]     # exact: sabko dekha

def recall(mila):
    return np.mean([len(set(a) & set(b)) / K
                    for a, b in zip(SACH, mila)])

def kmeans(X, k, baar=10):
    C = X[rng.choice(len(X), k, replace=False)].copy()
    for _ in range(baar):
        ghar = ((X[:, None] - C[None]) ** 2).sum(-1).argmin(1)
        for j in range(k):
            if (ghar == j).any():
                C[j] = X[ghar == j].mean(0)
    return C, ghar
```

```python
from mela import *

C, ghar = kmeans(X, 50)                   # IVF: 50 mohalle
for probes in (1, 3, 10, 50):
    mila, dekhe = [], 0
    for q in Q:
        paas = np.argsort(-(C @ q))[:probes]
        idx = np.flatnonzero(np.isin(ghar, paas))
        dekhe += len(idx)
        mila.append(idx[np.argsort(-(X[idx] @ q))[:K]])
    print(f"probes {probes:>2}: dekha {dekhe / len(Q) / N:>4.0%}, "
          f"recall {recall(mila):.0%}")
```

HNSW ka dil: doston ka jaal aur "sabse paas wale ki taraf chalo". Yahan ek hi manzil banate hain:

```python
import heapq
from mela import *

M = 12
S = X @ X.T
dost = [set(np.argpartition(-S[i], M + 1)[:M + 1]) - {i}
        for i in range(N)]
for i in range(N):                        # rishta dono taraf
    for j in list(dost[i]):
        dost[j].add(i)
    dost[i].add(int(rng.integers(N)))     # ek door ka dost

def chalo(q, ef, shuru=0):
    s = lambda i: float(X[i] @ q)
    dekha = {shuru}
    aage = [(-s(shuru), shuru)]           # sabse paas wala pehle
    best = [(s(shuru), shuru)]            # ab tak ke ef sabse achhe
    while aage:
        d, i = heapq.heappop(aage)
        if len(best) == ef and -d < best[0][0]:
            break                         # ab aur paas koi nahi
        for j in dost[i] - dekha:
            dekha.add(j)
            sj = s(j)
            if len(best) < ef or sj > best[0][0]:
                heapq.heappush(aage, (-sj, j))
                heapq.heappush(best, (sj, j))
                if len(best) > ef:
                    heapq.heappop(best)
    return [i for _, i in sorted(best, reverse=True)[:K]], len(dekha)

for ef in (10, 40, 150):
    r = [chalo(q, ef) for q in Q]
    print(f"ef {ef:>3}: dekha {np.mean([n for _, n in r]) / N:>3.0%}, "
          f"recall {recall([m for m, _ in r]):.0%}")
```

**Product quantization**: 32 number (128 byte) ko 8 chhote code (8 byte) mein:

```python
from mela import *

TUKDE, CODES = 8, 64
hisse = np.split(X, TUKDE, axis=1)
kitab = [kmeans(h, CODES) for h in hisse]     # har hisse ki kitaab
code = np.stack([g for _, g in kitab], 1).astype(np.uint8)
print("byte:", X[0].astype(np.float32).nbytes, "->", code[0].nbytes)

mila, sudhre = [], []
for q in Q:
    # sawaal ke har hisse ka har code se score, ek hi baar
    table = [c @ h for (c, _), h in zip(kitab, np.split(q, TUKDE))]
    s = sum(t[code[:, i]] for i, t in enumerate(table))
    top = np.argsort(-s)[:100]
    mila.append(top[:K])
    sudhre.append(top[np.argsort(-(X[top] @ q))[:K]])   # rerank
print(f"PQ akela: recall {recall(mila):.0%}")
print(f"PQ se 100, phir asli vector se 10: {recall(sudhre):.0%}")
```

Ab asli database: **pgvector** (Database book, Chapter 25). HNSW index aur filter ka jaal:

```python
import os
import numpy as np
import psycopg

rng = np.random.default_rng(0)
v = lambda x: "[" + ",".join(f"{a:.4f}" for a in x) + "]"
with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as c:
    c.execute("CREATE EXTENSION IF NOT EXISTS vector")
    c.execute("CREATE TABLE d (id int PRIMARY KEY, sheher text, "
              "e vector(16))")
    with c.cursor().copy("COPY d FROM STDIN") as cp:
        for i in range(4000):
            cp.write_row((i, "pune" if i % 50 == 0 else "delhi",
                          v(rng.normal(size=16))))
    c.execute("CREATE INDEX ON d USING hnsw (e vector_cosine_ops)")
    c.execute("ANALYZE d")
    q = v(rng.normal(size=16))
    sql = ("SELECT id FROM d WHERE sheher = 'pune' "
           "ORDER BY e <=> %s::vector LIMIT 10")
    c.execute("SET enable_sort = off")        # index hi use karwao
    for mode in ("off", "strict_order"):
        c.execute(f"SET hnsw.iterative_scan = {mode}")
        n = len(c.execute(sql, (q,)).fetchall())
        print(f"iterative_scan {mode:<12}: {n} mile, 10 maange the")
    c.execute("CREATE INDEX ON d (sheher)")
    print("Pune wale kul:", c.execute(
        "SELECT count(*) FROM d WHERE sheher = 'pune'").fetchone()[0])
```

### Line by line
- Doori wali table: cosine aur euclidean ke hisaab se "seedha, chhota" jeeta, dot ke hisaab se "lamba". Vector ki lambai 1 kar do (normalize) to teeno ka kram ek hi ho jaata hai. bge jaise model pehle se 1 hi dete hain.
- IVF: thode mohalle dekh kar bhi kaafi recall. Sab 50 dekhe to 100%, par phir index ka faayda kya?
- HNSW: `ef` badhaya to recall badha, aur mehnat bhi. **Yahi button production mein ghumaya jaata hai.** Asli HNSW mein upar ki manzilein hoti hain taaki shuruaat hi sahi mohalle se ho.
- PQ akela to kaafi galti karta hai. Par usse 100 nikaal kar asli vector se dobara kram lagao to recall lagbhag wapas. "Sasta pehle, mehnga baad mein" RAG mein baar-baar milega.
- pgvector: filter ke saath bina iterative scan ke 10 maange, kam mile! Kyunki index ne pehle sabse paas wale dhoonde, **phir** Pune wale chhaante. `iterative_scan` aur aage dhoondta rehta hai. pgvector 1.0 se yeh HNSW mein pehle se on hota hai, purane version mein khud on karna padta hai.

| Kya | Khaas baat |
|---|---|
| **pgvector** | PostgreSQL ke andar. JOIN, WHERE, backup sab saath |
| **Qdrant** | alag server, filter ke saath search par zor |
| **Milvus** | bahut bade data ke liye, kai machine par |
| **Weaviate** | alag server, hybrid search andar hi |
| **Pinecone** | sirf managed service, server tum nahi sambhalte |
| **Chroma** | shuru karna aasaan, apne computer par |
| **FAISS** | database nahi, library. Sirf index, baaki sab tum |

**Kaise chunein:** PostgreSQL pehle se hai aur kuch lakh chunks hain? pgvector. Data itna bada ki ek machine se bahar, ya poori team isi par? Alag vector database. Prototype? numpy ya Chroma. 10,000 chunks tak exact search bhi aksar kaafi tez hoti hai, index ki zaroorat hi nahi.

### Galti mat karna
Kabhi recall na naapna. ANN galat hone par error nahi deta, chupke se achha chunk chhod deta hai aur sab model ko dosh dete hain. Har mahine 100 sawaal par exact aur ANN dono chalao aur milao.

### Yaad rakho
Exact = sabko dekho. ANN = paas walon se poochte jao. Recall naapo, filter ko test karo.

### Practice
Q78.1 1536 number ke 10 lakh vectors, 4 byte har number: kitni GB? 1 byte (int8) aur 1 bit par?
Q78.2 Normalized vectors par cosine, dot aur euclidean ka kram ek hai, code se saabit karo.
Q78.3 IVF wale code mein 50 ki jagah 10 aur 200 mohalle rakho, probes = 5. Dekha aur recall milao.
Q78.4 "Sirf mere department ke documents" wala filter: pehle filter phir search, ya ulta? Kab kaunsa?
Q78.5 Team ke paas PostgreSQL hai, 3 lakh chunks aur 5 log. Boss naya vector database maang rahe hain. Tum kya kahoge?

## 79. Hybrid search aur Reranking

### Kahani
Kho gaye bachche ko dhoondne do log nikle. Ek ke paas **photo** hai: "aisa dikhta hai". Doosre ke paas uska **naam aur roll number**. Kabhi photo kaam aati hai, kabhi naam. Dono ne apni list banayi, phir teacher ne upar ke paanch bachchon ko **paas bula kar** dhyan se dekha.

### Matlab kya hai
- **Sparse search** (shabd wali) = kaunse shabd milte hain. Naam, code, number mein pakki.
- **Dense search** (vector wali) = matlab milta hai. Alag shabd ho to bhi.
- **BM25** = sparse search ka sabse mashhoor formula. Teen baatein: durlabh shabd ke zyada number, wahi shabd baar-baar aaye to faayda ghatta jaye, lambe document ko thoda kam.
- **Hybrid search** = dono saath.
- **RRF** (Reciprocal Rank Fusion) = do list ko **rank** se jodo, score se nahi. Har list mein `1 / (60 + rank)` milta hai.
- **Bi-encoder** = sawaal aur document alag-alag vector banate hain. Tez, pehle se bana kar rakh sakte ho.
- **Cross-encoder** = sawaal aur document **ek saath** model mein. Bahut achha samajhta hai, par har jode par model chalana padta hai.
- **Reranker** = pehle sasti search se 20-50 lao, phir is achhe model se dobara kram lagao.
- **Late interaction (ColBERT)** = beech ka raasta. Har token ka apna vector rakho. Sawaal ka har token apna sabse achha saathi dhoondta hai, sabka jod score (**MaxSim**).

### Code
Yeh file is Part mein baar-baar kaam aayegi. Isme BM25, vector, RRF aur MaxSim sab hai:

```python lib=khoj_kit.py
"""Hybrid khoj: BM25 + vector + RRF + token wala rerank."""
import math
import re
from collections import Counter
import numpy as np
from fastembed import TextEmbedding

MODEL = TextEmbedding("BAAI/bge-small-en-v1.5")

def shabd(text):                          # "E-4042" ek hi shabd rahe
    return re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())

class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.tf = [Counter(shabd(d)) for d in docs]
        self.lamb = [sum(t.values()) for t in self.tf]
        self.ausat = sum(self.lamb) / len(docs)
        self.k1, self.b, self.n = k1, b, len(docs)
        self.df = Counter(w for t in self.tf for w in t)

    def idf(self, w):                     # durlabh shabd = bada number
        d = self.df[w]
        return math.log(1 + (self.n - d + 0.5) / (d + 0.5))

    def score(self, q):
        out = []
        for tf, L in zip(self.tf, self.lamb):
            dab = self.k1 * (1 - self.b + self.b * L / self.ausat)
            out.append(sum(self.idf(w) * tf[w] * (self.k1 + 1)
                           / (tf[w] + dab) for w in shabd(q)))
        return np.array(out)

class Vec:
    def __init__(self, docs):
        self.v = np.array(list(MODEL.embed(docs)))

    def score(self, q):
        return self.v @ next(iter(MODEL.query_embed([q])))

def kram(score, k=10, had=0.0):
    """Score se rank: sabse achhe k ke index."""
    return [int(i) for i in np.argsort(-score)[:k] if score[i] > had]

def rrf(*lists, k=60):
    jod = Counter()
    for lst in lists:
        for rank, i in enumerate(lst, 1):
            jod[i] += 1 / (k + rank)
    return [i for i, _ in jod.most_common()]

def token_vec(text):
    v = MODEL.model.onnx_embed([text]).model_output[0][1:-1]
    return v / np.linalg.norm(v, axis=1, keepdims=True)

def maxsim(q, d):
    """Sawaal ka har token d mein apna sabse achha saathi dhoonde."""
    return float((token_vec(q) @ token_vec(d).T).max(1).mean())

class Hybrid:
    def __init__(self, docs):
        self.docs, self.bm, self.vec = docs, BM25(docs), Vec(docs)

    def khojo(self, q, k=3, pehle=10, rerank=True):
        ids = rrf(kram(self.bm.score(q), pehle),
                  kram(self.vec.score(q), pehle))[:pehle]
        if rerank:
            ids.sort(key=lambda i: -maxsim(q, self.docs[i]))
        return ids[:k]
```

Shabd wali aur matlab wali search kahan-kahan chookti hain:

```python file=dukaan.py
DOCS = [
    "Error E-4042 means the payment gateway timed out. Try again.",
    "Error E-4031 means the card has expired. Use another card.",
    "Refunds reach your bank account within five working days.",
    "You can return shoes within seven days if they are unused.",
    "Our delivery partner calls you before arriving at your home.",
    "Gift cards cannot be exchanged for cash.",
    "To change your address, open Profile and tap Edit.",
    "Model RX-200 mixer comes with a two year warranty.",
    "Model RX-210 mixer comes with a one year warranty.",
    "Delete your account from Settings, then Privacy."]
```

```python
from dukaan import DOCS
from khoj_kit import BM25, Vec, kram, rrf

bm, vec = BM25(DOCS), Vec(DOCS)
for w in ("your", "warranty", "rx-200"):
    print(f"idf {w:<9}{bm.idf(w):.2f}")

for q in ("E-4031", "When will I get my money back?",
          "RX-210 guarantee period"):
    b, v = kram(bm.score(q), 5), kram(vec.score(q), 5)
    print(f"\n{q}\n  BM25  {b}\n  vector{v}\n  RRF   {rrf(b, v)[:5]}")
```

Ab **late interaction** se rerank. Har token apna saathi khud chunta hai:

```python
import numpy as np
from khoj_kit import MODEL, maxsim, token_vec

q = "cheap red shoes"
docs = ["Red shoes at a low price", "Cheap red paint for walls"]
for d in docs:
    S = token_vec(q) @ token_vec(d).T
    sq = [t for t in MODEL.model.tokenizer.encode(q).tokens][1:-1]
    sd = [t for t in MODEL.model.tokenizer.encode(d).tokens][1:-1]
    print(d, f"-> MaxSim {maxsim(q, d):.2f}")
    for i, t in enumerate(sq):
        j = int(S[i].argmax())
        print(f"   {t:<6} ka saathi {sd[j]:<6} {S[i, j]:.2f}")
```

Asli **cross-encoder** alag model hai, jo pehli baar download hota hai. Isliye yahan sirf code hai:

```python norun
from fastembed.rerank.cross_encoder import TextCrossEncoder

ce = TextCrossEncoder("Xenova/ms-marco-MiniLM-L-6-v2")
kachche = hybrid.khojo(q, k=30, pehle=30, rerank=False)
score = list(ce.rerank(q, [DOCS[i] for i in kachche]))
top5 = [i for _, i in sorted(zip(score, kachche), reverse=True)[:5]]
```

Kaunsa kitna mehnga? Model kitni baar chala, yeh gino:

```python
def chalna(docs, sawaal, top=30):
    return {"bi-encoder": docs + sawaal,
            "sab par cross-encoder": docs * sawaal,
            "hybrid + rerank": docs + sawaal + top * sawaal}

for naam, n in chalna(docs=100_000, sawaal=10_000).items():
    print(f"{naam:<22} {n:>13,} baar model chala")
```

### Line by line
- `idf`: "your" bahut jagah hai, kam number. "rx-200" ek hi jagah, sabse zyada.
- "E-4031": BM25 ne ek hi, pakka document diya. Vector ko bas "kuch error jaisa" samajh aata hai, uski list mein doosre bhi hain.
- "money back": BM25 ko "refund" shabd mila hi nahi. Vector ne sahi pakda. Isliye dono chahiye.
- RRF score nahi jodta, kyunki BM25 ka score 1 se kitna bhi upar ja sakta hai aur is vector ka nahi: scale alag hain. Rank dono ki ek jaisi cheez hai.
- MaxSim ki lines padho: "cheap" ko "price" ya "low" jaisa saathi mila ya nahi, saaf dikhta hai. bge is kaam ke liye bana nahi hai. Asli kaam mein ColBERT jaisa model lo, jo token vectors ke liye hi sikhaya gaya hai.
- Aakhri table: har document par cross-encoder chalana namumkin sa hai, par sirf 30 par chalana theek hai. Isliye reranker hamesha **doosre** kadam par.

### Galti mat karna
Reranker se umeed karna ki woh wahan se document le aaye jo pehle kadam ne chhod diya. Woh sirf kram badalta hai. Pehle kadam ki recall@30 dekho. Wahan sahi document hai hi nahi to reranker bekaar hai.

Aur BM25 mein Hindi-Hinglish ka dhyan rakho: "paisa", "paise", "पैसे" uske liye teen alag shabd hain.

### Yaad rakho
Code aur naam ke liye shabd, baat ke liye matlab. Dono ki rank jodo, phir upar ke 30 ko dhyan se dekho.

### Practice
Q79.1 `k1=0` aur `b=0` karne se BM25 mein kya badalta hai? Chhote example se dikhao.
Q79.2 RRF mein BM25 ki list ko dugna vajan dene wala `rrf_vajan` banao.
Q79.3 RRF haath se: list 1 `[A, B, C]`, list 2 `[C, A, D]`, k = 60. Kram kya hai?
Q79.4 "Sawaal mein code jaisa kuch ho to sirf BM25" wala niyam likho. Regex kaisa hoga?
Q79.5 Reranker lagane se jawab 400 ms der se aata hai. Kaise faisla karoge ki lagana chahiye?

## 80. Sawaal ko sudharo

### Kahani
Chhota Dev library mein bolta hai: "woh wali kitaab do na, jisme woh ladka tha". Achhi librarian seedha almari ki taraf nahi bhaagti. Pehle poochti hai, sawaal ko saaf karti hai: "jadu wale school ki kitaab?" Phir dhoondti hai. RAG mein bhi aadha kaam sawaal ko theek karna hai.

### Matlab kya hai
- **Query rewriting** = gande ya adhoore sawaal ko akela khada hone layak banana. "Aur uska rate?" se "Blue bag ka rate kya hai?"
- **Multi-query** = ek sawaal ke 3-4 roop banao, sab se dhoondo, RRF se jodo.
- **HyDE** (Hypothetical Document Embeddings) = model se ek **nakli jawab** likhwao aur usse dhoondo. Jawab, jawab jaisa dikhta hai, sawaal jaisa nahi.
- **Decomposition** = bade sawaal ko chhote sawaalon mein todo.
- **Step-back** = pehle ek kadam peeche, bada sawaal: "2019 mein 7 saal ki Riya ka ticket?" se pehle "umar ke hisaab se ticket ke niyam kya hain?"
- **Contextual retrieval** = sawaal nahi, **chunk** ko sudharo. Har chunk ke aage ek line jodo ki woh kis document ka kaunsa hissa hai.
- **Routing** = sawaal kis almari mein jaana chahiye: HR docs, order database, ya seedha jawab.
- **Self-query** = sawaal mein chhupe filter nikaalo: "2025 ke red shoes" se `saal = 2025`, baaki "red shoes".

### Code
Baatcheet ke beech wala sawaal akela kuch nahi kehta. LLM ka kaam yahan nakli model karega, par **khoj asli** hai:

```python
from khoj_kit import Vec, kram
from nakli import NakliModel

DOCS = ["The blue school bag costs 900 rupees.",
        "The steel water bottle costs 350 rupees.",
        "School bags have a six month warranty.",
        "Bottles can be returned within ten days."]
vec = Vec(DOCS)
chat = [{"role": "user", "content": "Tell me about the blue bag"},
        {"role": "assistant", "content": "It costs 900 rupees."},
        {"role": "user", "content": "and is there any guarantee on it?"}]

def akela_sawaal(model, chat):
    p = ("Rewrite the last question so it makes sense alone. "
         "Do not answer it.\n" +
         "\n".join(f"{m['role']}: {m['content']}" for m in chat))
    return model([{"role": "user", "content": p}])["text"]

kachcha = chat[-1]["content"]
saaf = akela_sawaal(NakliModel(
    "Does the blue school bag have a guarantee?"), chat)
for q in (kachcha, saaf):
    s = vec.score(q)
    print(q)
    for i in kram(s, 2):
        print(f"   {s[i]:.2f} {DOCS[i]}")
```

**HyDE** aur **multi-query**. Sahi document kis number par aaya, yahi naapte hain:

```python
from khoj_kit import Vec, kram, rrf

DOCS = ["Unplug the router, wait thirty seconds and plug it back in.",
        "The internet was invented as a research network.",
        "Our office internet bill is paid every month.",
        "Slow internet plans are cheaper than fast ones.",
        "Hold the reset button until the light blinks orange."]
SAHI = {0, 4}
vec = Vec(DOCS)
dhoondo = lambda q: kram(vec.score(q), 5)
jagah = lambda ids: sorted(ids.index(i) + 1 for i in SAHI)

q = "My internet is not working, what do I do?"
print("seedha     :", jagah(dhoondo(q)))

# HyDE: model ne ek andaze wala jawab likha
hyde = ("Restart the router: pull out the plug, wait a little, "
        "then connect it again and check the light.")
print("HyDE       :", jagah(dhoondo(hyde)))

roop = [q, "how to restart a router", "router light reset steps"]
print("multi-query:", jagah(rrf(*map(dhoondo, roop))))
```

**Contextual retrieval**. Chunk akela ho to pata nahi kis cheez ki baat hai:

```python
from khoj_kit import BM25, Vec, kram, rrf

chunks = [("Leave policy, interns", "They get one day per month."),
          ("Leave policy, managers", "They get three days per month."),
          ("Canteen rules, interns", "They pay half price for lunch."),
          ("Parking rules, managers", "They get one free slot.")]
q = "How many leave days do interns get?"

for naam, docs in (
        ("akela chunk", [c for _, c in chunks]),
        ("context ke saath", [f"{h}. {c}" for h, c in chunks])):
    v, b = Vec(docs).score(q), BM25(docs).score(q)
    pehla = rrf(kram(v), kram(b))[0]
    print(f"{naam:<17} vector {v.round(2)}")
    print(f"{'':<17} pehla: {chunks[pehla]}")
```

**Decomposition** aur **step-back**: LLM sawaalon ki list deta hai, hum har ek ke liye alag dhoondte hain:

```python
import json
from khoj_kit import Hybrid
from nakli import NakliModel

kb = Hybrid(["The Goa trip costs 5000 rupees per student.",
             "The Agra trip costs 3500 rupees per student.",
             "Students in class five can join only one day trips.",
             "The Agra trip is a one day trip.",
             "The Goa trip lasts three days.",
             "Agra is cheaper than Goa in winter, say travel blogs.",
             "Kids in class five went to the zoo last year.",
             "Goa beaches are crowded in December."])
q = "Is Agra cheaper than Goa and can my class five kid go?"
model = NakliModel(json.dumps({
    "chhote": ["What does the Agra trip cost?",
               "What does the Goa trip cost?",
               "How long is the Agra trip?"],
    "peeche": "Which trips can class five students join?"}))
plan = json.loads(model([{"role": "user", "content": q}])["text"])

mile = []
for s in plan["chhote"] + [plan["peeche"]]:
    i = kb.khojo(s, k=1)[0]
    print(f"{s}\n   -> {kb.docs[i]}")
    mile.append(i)
print("ek hi baar mein  :", sorted(kb.khojo(q, k=4)))
print("tod kar, step-back:", sorted(set(mile)))
```

**Routing** aur **self-query**. Router yahan embedding se chalta hai, LLM ki zaroorat nahi. Filter Pydantic se jaancha jaata hai:

```python
import numpy as np
from khoj_kit import Vec
from pydantic import BaseModel, ValidationError
from typing import Literal

RAASTE = {"hr_docs": ["How many holidays do I get", "leave policy"],
          "order_db": ["Where is my order", "status of order 4821"],
          "seedha": ["hello", "thank you so much"]}
naam = [r for r, ex in RAASTE.items() for _ in ex]
vec = Vec([e for ex in RAASTE.values() for e in ex])

def route(q, had=0.6):
    s = vec.score(q)
    i = int(np.argmax(s))
    return (naam[i] if s[i] >= had else "insaan"), round(float(s[i]), 2)

for q in ("Can I take leave next Friday?", "my parcel has not come",
          "Why is the sky blue?"):
    print(f"{q:<32} {route(q)}")

class Filter(BaseModel, extra="forbid"):
    sawaal: str
    saal: int | None = None
    vibhag: Literal["hr", "it", "accounts"] | None = None

for j in ('{"sawaal": "travel policy", "saal": 2025, "vibhag": "hr"}',
          '{"sawaal": "salary", "vibhag": "boss ka folder"}'):
    try:
        print(Filter.model_validate_json(j))
    except ValidationError as e:
        print("ROKA:", e.errors()[0]["loc"], e.errors()[0]["type"])
```

### Line by line
- Kachche sawaal mein "it" tha, bag ka naam nahi. Sahi line phir bhi upar aayi, par score kamzor tha. Saaf sawaal par wahi line kaafi bharose se jeeti. Hazaaron documents ho to yahi farak sahi line ko list se bahar kar deta hai.
- HyDE wala nakli jawab poora sach ho, zaroori nahi. Use kabhi user ko mat dikhao, woh sirf dhoondne ka chaara hai.
- Contextual: "They get one day per month" mein "leave" aur "interns" dono nahi the. Heading jodte hi sahi chunk jeeta. Heading na ho to ek saste model se har chunk ke liye ek line likhwate hain. Yeh kaam index banate waqt **ek baar** hota hai.
- Decomposition: aakhri do line milao. Poora sawaal ek saath bheja to ek jagah aisi line ne le li jisme "Agra, Goa, cheaper" jaise shabd the par jawab nahi tha, aur "Agra ek din ka trip hai" chhoot gaya. Tod kar bheja to charon kaam ki lines mil gayin.
- Router: aakhri sawaal ka score had se neeche, isliye insaan ke paas. "Pata nahi" ka raasta har router mein rakho.
- Self-query mein model ne "boss ka folder" likha to Pydantic ne roka. Filter hamesha tay list se.

| Dikkat | Ilaaj |
|---|---|
| "Aur uska?" jaise sawaal | rewriting |
| User aur document ki bhasha alag | HyDE, multi-query |
| Ek sawaal mein teen sawaal | decomposition |
| Chunk mein naam hi nahi | contextual retrieval |
| "2025 ke", "HR wale" | self-query filter |

### Galti mat karna
Sab tareeke ek saath laga dena. Har ek LLM call jodta hai: 1 sawaal par 4-5 call, jawab der se, bill bhi bada. Pehle dekho tumhare galat jawab **kis** wajah se hain, phir usi ka ek ilaaj lagao aur naapo.

Rewriting ka doosra khatra: model sawaal ka matlab hi badal de. Original sawaal ko bhi multi-query ki list mein hamesha rakho.

### Yaad rakho
Kharab jawab aksar kharab sawaal se aata hai. Sawaal saaf karo, todo, sahi almari mein bhejo.

### Practice
Q80.1 Sirf tab rewriting karo jab zaroorat ho. `chahiye(q, history)` likho jo "it, that, uska, woh" aur chhote sawaal pakde.
Q80.2 "HyDE kab nuksaan karega?" Do haalat batao.
Q80.3 Multi-query ke 4 roop ek ke baad ek 0.2 second lete hain. `asyncio` se saath mein chalao aur dikhao ki saath chale.
Q80.4 "What changed in the leave policy after June 2025?" ke liye self-query ka `Filter` banao: `se_tareekh` ke saath.
Q80.5 Step-back sawaal likho: (a) "Kya main Diwali par 14 din pehle train ticket cancel kar sakti hoon?" (b) "Paani 90 degree par pahaad par kyun ubla?"

## 81. GraphRAG aur Agentic RAG

### Kahani
Shaadi mein kisi ne poocha: "Riya ke mama ke office mein kaun kaam karta hai jo cricket khelta hai?" Yeh kisi ek chitthi mein nahi likha. Dadi ke dimaag mein **rishton ka naksha** hai: Riya se mama, mama se office, office se log. Woh naksha par ek-ek kadam chalti hain. Aur kabhi raasta na mile to phone utha kar kisi se **pooch** leti hain.

### Matlab kya hai
- **Entity** = koi naam wali cheez: insaan, company, jagah.
- **Knowledge graph** = entities aur unke beech ke rishte. `(Riya, mama, Suresh)`. Ise **triple** kehte hain.
- **Multi-hop** = jawab tak pahunchne ke liye ek se zyada kadam.
- **GraphRAG** = documents se graph banao, milte-julte logon ke **jhund** (community) banao, har jhund ka saar pehle se likh kar rakho. "Poore data mein bade mudde kya hain?" jaise sawaal ke liye.
- **Agentic RAG** = khoj ek tool hai (Chapter 39). Agent tay karta hai dhoondna hai ya nahi, kya, kitni baar.
- **Corrective RAG** (CRAG) = mile hue chunks ko pehle jaancho. Kamzor hain to sawaal badlo, doosri jagah dhoondo, ya mana kar do.
- **Text-to-SQL** = "pichhle mahine kitne order?" ka jawab document mein nahi, table mein hai. Model SQL likhta hai, code use jaanch kar chalata hai.
- **RAG vs long context** = sab kuch seedha prompt mein daal do, ya dhoond kar thoda daalo?

### Code
Graph banate hain. Triples LLM nikaalta hai, yahan woh hissa pehle se likha hai:

```python file=naksha.py
import networkx as nx

TRIPLES = [  # (kaun, rishta, kaun, kis document se)
    ("Riya", "mama", "Suresh", "d1"),
    ("Suresh", "works_at", "Neel Motors", "d2"),
    ("Kabir", "works_at", "Neel Motors", "d3"),
    ("Tara", "works_at", "Neel Motors", "d3"),
    ("Kabir", "plays", "cricket", "d4"),
    ("Tara", "plays", "chess", "d4"),
    ("Meena", "works_at", "City Hospital", "d5"),
    ("Dev", "works_at", "City Hospital", "d5"),
    ("Dev", "plays", "cricket", "d6")]

G = nx.MultiDiGraph()
for a, r, b, doc in TRIPLES:
    G.add_edge(a, b, rishta=r, doc=doc)

def aage(x, rishta):
    return [(b, d["doc"]) for _, b, d in G.out_edges(x, data=True)
            if d["rishta"] == rishta]

def peeche(x, rishta):
    return [(a, d["doc"]) for a, _, d in G.in_edges(x, data=True)
            if d["rishta"] == rishta]
```

```python
import networkx as nx
from naksha import G, aage, peeche

# "Riya ke mama ke office mein kaun cricket khelta hai?"
[(mama, d1)] = aage("Riya", "mama")
[(office, d2)] = aage(mama, "works_at")
for log, d3 in peeche(office, "works_at"):
    for khel, d4 in aage(log, "plays"):
        if khel == "cricket":
            print("jawab:", log)
            print("raasta:", " -> ".join(["Riya", mama, office, log]))
            print("source:", [d1, d2, d3, d4])

# GraphRAG: poore data ke jhund, har jhund ka ek saar
jhund = nx.community.louvain_communities(nx.Graph(G), seed=1)
for i, j in enumerate(sorted(jhund, key=min)):
    print(f"jhund {i}: {', '.join(sorted(j))}")
```

**Corrective + agentic RAG** ek chhote loop mein. Mila hua kamzor ho to sawaal badlo, do baar ke baad mana karo:

```python
from khoj_kit import Vec, maxsim
from nakli import NakliModel, tool

DOCS = ["The annual sports day is on 12 January.",
        "The school bus leaves at 7:15 from the main gate.",
        "Uniform shops open from 10 to 6."]
vec = Vec(DOCS)

def khojo(q, had=0.72):
    s = vec.score(q)
    i = int(s.argmax())
    if s[i] < had:
        return f"KAMZOR ({s[i]:.2f}): kuch pakka nahi mila"
    return f"[{i}] ({s[i]:.2f}) {DOCS[i]}"

def agent(model, sawaal, chakkar=3):
    m = [{"role": "user", "content": sawaal}]
    for _ in range(chakkar):
        r = model(m)
        if "text" in r:
            return r["text"]
        mila = khojo(**r["args"])
        print(f"   khoja {r['args']['q']!r}\n     {mila}")
        m.append({"role": "tool", "content": mila})
    return "Mujhe pakka nahi mila. Office se poochhein."

print(agent(NakliModel(
    tool("khojo", q="pickup timing"),
    tool("khojo", q="What time does the school bus leave?"),
    "Bus 7:15 par main gate se jaati hai [1]"),
    "Bachche ko kitne baje chhodna hai?"))
print(agent(NakliModel(
    tool("khojo", q="swimming pool timing"),
    tool("khojo", q="When does the pool open?"),
    tool("khojo", q="pool")), "Pool kab khulta hai?"))
```

**Text-to-SQL**. Model ki likhi SQL par kabhi bharosa mat karo. Database khud sirf padhne de:

```python
import sqlite3

c = sqlite3.connect(":memory:")
c.executescript("""
CREATE TABLE orders(id INT, sheher TEXT, rupaye INT);
CREATE TABLE users(naam TEXT, phone TEXT);
INSERT INTO orders VALUES (1,'Pune',500),(2,'Pune',700),(3,'Goa',900);
INSERT INTO users VALUES ('Riya','98...');""")

def pehredaar(kaam, a, b, *_):
    if kaam in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_FUNCTION):
        return sqlite3.SQLITE_OK
    if kaam == sqlite3.SQLITE_READ and a == "orders":
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY

c.set_authorizer(pehredaar)

def chalao(sql, had=50):
    try:
        return c.execute(sql).fetchmany(had)
    except sqlite3.DatabaseError as e:
        return f"ROKA: {e}"

for sql in ("SELECT sheher, sum(rupaye) FROM orders GROUP BY sheher",
            "SELECT phone FROM users",
            "DROP TABLE orders"):
    print(sql, "\n  ->", chalao(sql))
```

**RAG ya long context?** Hisaab nakli rate se:

```python
RATE, CACHE = 300, 30            # rupaye per 10 lakh input token
doc, chunk = 150_000, 3_000      # poori kitaab, ya 6 chunks

for q in (1, 20, 1000):
    poora = q * doc * RATE / 1e6
    cache = (doc * RATE + (q - 1) * doc * CACHE) / 1e6
    rag = q * chunk * RATE / 1e6
    print(f"{q:>4} sawaal: poora {poora:>8,.1f}  poora+cache "
          f"{cache:>7,.1f}  RAG {rag:>6,.1f}")
```

### Line by line
- Multi-hop: chaar alag documents ke triple jude, tab jawab bana. Vector search ko "Riya" aur "Kabir" ka rishta kahin ek saath likha hua nahi milta. Source bhi har kadam ka saath aaya.
- Jhund: company ke log apne aap alag-alag hue. Dhyan do ki "cricket" ek hi jhund mein gaya, jabki Kabir bhi khelta hai. Jhund ek andaza hai, sach nahi. GraphRAG mein LLM har jhund ka chhota saar likhta hai, aur bade sawaal un saaron se jawab paate hain. Kharcha: graph banane mein har chunk par LLM call.
- Agent ka pehla sawaal kamzor nikla, doosra roop kaam kar gaya. Pool wale mein teeno kamzor, to usne **jhooth nahi bola**. Had `0.72` hamne in documents par score dekh kar chuni hai, tumhari alag hogi.
- SQL mein do rok lagi: `users` padhna mana, `DROP` mana. Yeh rok prompt mein nahi, database ke darwaze par hai. PostgreSQL mein iske liye alag read-only user aur `statement_timeout` rakho.
- Long context: ek baar ka sawaal ho aur kitaab chhoti ho to poora daal do, RAG mat banao. Hazaaron sawaal, bada data, roz badalne wala data, ya alag-alag ijaazat ho to RAG.

### Galti mat karna
Har cheez ke liye graph banana. Triples nikaalne mein galtiyan hoti hain ("Suresh", "Suresh ji", "S. Kumar" teen log ban jaate hain) aur har naye document par kaam badhta hai. Pehle hybrid + rerank. Naapo. Multi-hop sawaal sach mein zyada aur galat hon, tab graph.

Aur agentic RAG mein chakkar ki had zaroor rakho, warna agent dhoondta hi rahega.

### Yaad rakho
Rishte ke sawaal = graph. Ginti ke sawaal = SQL. Kamzor mila = dobara dhoondo ya saaf mana karo.

### Practice
Q81.1 "Cricket khelne wale log kin-kin jagah kaam karte hain?" ka jawab `naksha.py` se nikaalo.
Q81.2 "Suresh ji" aur "suresh" ko ek entity banane wala chhota function likho. Isme khatra kya hai?
Q81.3 Router banao: "kitne", "total", "average" wale sawaal SQL ko, "kiska", "rishta" graph ko, baaki RAG ko.
Q81.4 SQL ke `chalao` mein "bahut lamba chale to roko" kaise jodoge? sqlite mein karke dikhao.
Q81.5 Teen haalat mein RAG ya long context chuno: (a) 5 page ka contract, ek baar, (b) 40,000 support ticket, (c) ek 300 page ki kitaab par poori class ke 500 sawaal.

## 82. RAG ki jaanch

### Kahani
Library ka inspector teen sawaal poochta hai. Sahi kitaab **mili**? Kitni **upar** rakhi thi? Aur bachche ne jawab **usi kitaab se** likha ya mann se bana diya? Teeno alag galtiyan hain. "Jawab kharab hai" bolne se pata nahi chalta ki librarian sudhaare ya bachcha.

### Matlab kya hai
**Dhoondne ki jaanch** (sahi chunks pehle se pata hone chahiye):

- **Hit rate@k** = top k mein kam se kam ek sahi mila? Haan ya na, phir average.
- **Recall@k** = jitne sahi the, unme se kitne mile.
- **Precision@k** = jo k diye, unme se kitne sahi the.
- **MRR** = pehla sahi kis number par tha, uska ulta (`1/rank`), phir average.
- **nDCG** = sahi cheez upar ho to zyada number, neeche ho to kam. "Bahut sahi" aur "thoda sahi" ka farak bhi maanta hai.

**Jawab ki jaanch:**

- **Faithfulness** (groundedness) = jawab ki har baat mile hue context mein likhi hai?
- **Answer relevance** = jawab poochhe gaye sawaal ka hi hai?
- **Citations** = har baat ke saath source, aur source sach mein wahi kehta ho.

**Aur production ki teen baatein:**

- **Golden set** = 50-200 asli sawaal, unke sahi chunks aur sahi jawab. Insaan ke banaye hue. Kuch aise bhi jinka jawab hai hi nahi.
- **Permissions** = jise document dekhna mana hai, use uska chunk bhi na mile.
- **Freshness / re-index** = document badla to purana vector turant hatao.

### Code
```python file=naap.py
import math

def hit(mile, sahi, k):
    return float(any(i in sahi for i in mile[:k]))

def recall(mile, sahi, k):
    return sum(i in sahi for i in mile[:k]) / len(sahi)

def precision(mile, sahi, k):
    return sum(i in sahi for i in mile[:k]) / k

def mrr(mile, sahi, k):
    return next((1 / r for r, i in enumerate(mile[:k], 1)
                 if i in sahi), 0.0)

def ndcg(mile, sahi, k):                  # sahi = {id: kitna sahi 1-3}
    dcg = lambda g: sum(x / math.log2(r + 1)
                        for r, x in enumerate(g, 1))
    best = dcg(sorted(sahi.values(), reverse=True)[:k])
    return dcg([sahi.get(i, 0) for i in mile[:k]]) / best
```

```python
from naap import *

sahi = {7: 3, 2: 1}                       # 7 bahut sahi, 2 thoda
for naam, mile in (("A", [7, 5, 2, 9]), ("B", [5, 2, 7, 9]),
                   ("C", [5, 9, 1, 4])):
    print(naam, " ".join(f"{f.__name__}={f(mile, sahi, 3):.2f}"
                         for f in (hit, recall, precision, mrr, ndcg)))
```

Ab chaar search ko ek golden set par milate hain:

```python
from khoj_kit import Hybrid, kram
from naap import hit, mrr

DOCS = [
    "Error E-4042 means the payment gateway timed out. Try again.",
    "Error E-4031 means the card has expired. Use another card.",
    "Refunds reach your bank account within five working days.",
    "You can return shoes within seven days if they are unused.",
    "Our delivery partner calls you before arriving at your home.",
    "Gift cards cannot be exchanged for cash.",
    "To change your address, open Profile and tap Edit.",
    "Model RX-200 mixer comes with a two year warranty.",
    "Model RX-210 mixer comes with a one year warranty.",
    "Delete your account from Settings, then Privacy.",
    "Seller payments are sent every Monday.",
    "Card payments above 5000 rupees can be paid in parts."]
GOLDEN = [
    ("E-4042", {0}), ("what does E-4031 mean", {1}),
    ("when do I get my money back", {2}),
    ("RX-210 guarantee", {8}), ("how long is RX-200 covered", {7}),
    ("I moved to a new house", {6}), ("close my profile forever", {9}),
    ("can I turn a voucher into money", {5}),
    ("pay in instalments", {11}), ("sandals did not fit me", {3})]
h = Hybrid(DOCS)
TAREEKE = {
    "BM25": lambda q: kram(h.bm.score(q), 3),
    "vector": lambda q: kram(h.vec.score(q), 3),
    "hybrid": lambda q: h.khojo(q, 3, rerank=False),
    "hybrid+rerank": lambda q: h.khojo(q, 3)}
print(f"{'':<14} hit@1 hit@3  MRR   chooke (hit@3)")
for naam, f in TAREEKE.items():
    r = [(q, f(q), s) for q, s in GOLDEN]
    av = lambda g, k: sum(g(m, s, k) for _, m, s in r) / len(r)
    chooke = [q[:16] for q, m, s in r if not hit(m, s, 3)]
    print(f"{naam:<14} {av(hit, 1):>4.0%} {av(hit, 3):>5.0%} "
          f"{av(mrr, 3):>5.2f}  {chooke[:2]}{'...' * (len(chooke) > 2)}")
```

**Faithfulness aur citations**. Pehle sasta check code se, phir judge model se:

```python
import json
import re
from nakli import NakliModel

CONTEXT = {1: "Refunds reach your bank within five working days.",
           2: "Shoes can be returned within seven days if unused."}

def citation_jaanch(jawab):
    galti = []
    for v in re.split(r"(?<=[.\]])\s+(?=[A-Z])", jawab):
        src = [int(x) for x in re.findall(r"\[(\d+)\]", v)]
        if not src:
            galti.append(f"source nahi: {v}")
        elif bura := [s for s in src if s not in CONTEXT]:
            galti.append(f"yeh source tha hi nahi: {bura}")
    return galti or "citations theek"

def faithfulness(judge, jawab):
    r = json.loads(judge([{"role": "user", "content":
        "Break the answer into claims. For each claim say if the "
        f"context supports it. JSON.\n{CONTEXT}\n{jawab}"}])["text"])
    for c in r:
        if not c["ok"]:
            print("   bina saboot:", c["claim"])
    return sum(c["ok"] for c in r) / len(r)

j1 = "Refunds take five working days [1]. Shoes too [2]."
j2 = "Refunds take five working days [1]. Shipping is free [7]."
print(citation_jaanch(j1))
print(citation_jaanch(j2), citation_jaanch("Refunds are quick."))

judge = NakliModel(json.dumps([
    {"claim": "refund in five working days", "ok": True},
    {"claim": "shipping is free", "ok": False}]))
print("faithfulness:", faithfulness(judge, j2))
```

**Permissions aur freshness** asli PostgreSQL mein. Ijaazat SQL ke andar jaati hai, aur hash se pata chalta hai kya badla:

```python
import hashlib
import os
import psycopg
from khoj_kit import MODEL

v = lambda t: "[" + ",".join(
    f"{x:.5f}" for x in next(iter(MODEL.embed([t])))) + "]"
c = psycopg.connect(os.environ["DATABASE_URL"], autocommit=True)
c.execute("CREATE EXTENSION IF NOT EXISTS vector")
c.execute("""CREATE TABLE chunk (doc text PRIMARY KEY, text text,
  hash text, dal text[], e vector(384))""")

def sync(docs):                           # sirf badle hue ko embed karo
    ginti = {"naya/badla": 0, "wahi": 0, "hataya": 0}
    for doc, (text, dal) in docs.items():
        h = hashlib.sha256(f"{text}{dal}".encode()).hexdigest()
        r = c.execute("SELECT hash FROM chunk WHERE doc = %s",
                      (doc,)).fetchone()
        if r and r[0] == h:
            ginti["wahi"] += 1
            continue
        c.execute("""INSERT INTO chunk VALUES (%s, %s, %s, %s, %s)
          ON CONFLICT (doc) DO UPDATE SET text = excluded.text,
          hash = excluded.hash, dal = excluded.dal, e = excluded.e""",
                  (doc, text, h, dal, v(text)))
        ginti["naya/badla"] += 1
    ginti["hataya"] = c.execute(
        "DELETE FROM chunk WHERE doc <> ALL(%s)",
        (list(docs),)).rowcount
    return ginti

def khojo(q, mere_dal):
    return c.execute("""SELECT doc, text FROM chunk WHERE dal && %s
      ORDER BY e <=> %s::vector LIMIT 1""", (mere_dal, v(q))).fetchone()

docs = {"salary": ("The manager salary is 90000.", ["hr"]),
        "lunch": ("Lunch is served at one.", ["hr", "sab"]),
        "gate": ("The gate closes at nine.", ["sab"])}
print(sync(docs))
q = "What is the salary of the manager?"
print("HR   :", khojo(q, ["hr"]))
print("Aman :", khojo(q, ["sab"]))
docs["gate"] = ("The gate closes at ten.", ["sab"])
del docs["lunch"]
print(sync(docs))
print("Aman :", khojo("When does the gate close?", ["sab"]))
```

### Line by line
- A aur B mein hit aur recall ek jaise, par MRR aur nDCG alag. Kyunki A ne sabse sahi chunk upar rakha. Model 3 hi chunk padhta ho to hit@3 dekho. User list khud dekhta ho to nDCG.
- Golden set wali table: kaunsa tareeka kis sawaal par chooka, aakhri khaana yahi batata hai. Number se zyada kaam ki cheez yahi list hai. Aur ek jhatka: yahan **hybrid akele vector se kamzor** nikla! BM25 ne "I", "can" jaise aam shabdon par galat documents upar kar diye. Rerank ne use theek kiya. Isliye "hybrid hamesha behtar" mat maano, naapo. 10 sawaal bahut kam hain, 1 sawaal = 10%. Asli mein 50 se 200 rakho.
- `citation_jaanch` bina kisi model ke do badi galtiyan pakadta hai: source likha nahi, ya aisa source jo diya hi nahi tha.
- Faithfulness 0.5: do baaton mein se ek ka saboot nahi tha. Judge ko pehle insaan ke label se milao (Chapter 97).
- Aman ne salary poochhi, use lunch ya gate wala chunk mila. Salary wala chunk **model tak pahuncha hi nahi**. "Model ko bol do ki na bataye" suraksha nahi hai.
- Doosre `sync` mein sirf ek document dobara embed hua, ek waisa hi raha, ek hata. Paisa bacha aur purana gate ka samay gayab hua.

**Galti kahan hai, aise pakdo:**

| Sahi chunk mila? | Jawab sahi? | Kise theek karein |
|---|---|---|
| nahi | nahi | chunking, search, sawaal |
| haan | nahi | prompt, model, chunk ka kram |
| nahi | haan | khatra! model yaad se bol raha hai |
| haan | haan | kuch nahi, aage badho |

### Galti mat karna
Golden set LLM se banwa kar bina dekhe use karna. Woh chunk padh kar usi ke shabdon mein sawaal banata hai, isliye score bahut achha aata hai. Asli user to "voucher ko paisa bana sakte hain?" poochta hai. Asli logs se sawaal lo.

Aur permission ka filter search ke **baad** Python mein lagana. Tab top 5 mein se 5 hat gaye to jawab khaali, aur galti se log mein private text bhi chala gaya.

### Yaad rakho
Pehle dhoondna naapo, phir jawab. Ijaazat database mein, hash se taaza rakho.

### Practice
Q82.1 Mile `[3, 8, 1]`, sahi `{1, 4}`. Hit@3, recall@3, precision@3 aur MRR haath se nikalo.
Q82.2 Golden set mein 3 "jawab hai hi nahi" wale sawaal jodo aur naapo ki system ne kitni baar sahi se mana kiya.
Q82.3 Riya ne HR team chhod di. Aaj se use HR ke chunk na milein, iske liye kahan-kahan badlaav hoga? Cache bhi socho.
Q82.4 Embedding model badalna hai aur app band nahi karni. Kadam likho.
Q82.5 CI mein RAG ka test: hit@3 pichhle se 3% se zyada gire to fail. pytest likho.

## 83. Photo aur documents

### Kahani
Nani chashma bhool gayi. Isha unhe dawai ki parchi padh kar sunati hai: pehle sirf **shabd** padhti hai. Nani poochti hai "laal wali goli ke saamne kya likha hai?" Ab sirf shabd kaafi nahi, **dekhna** padega ki kya kiske saamne hai. OCR shabd padhta hai. Vision model poora page dekhta hai.

### Matlab kya hai
- **Vision language model (VLM)** = LLM jo photo bhi dekh sakta hai. Photo andar number ke tokens ban kar shabdon ke saath hi jaati hai.
- **Image tokens** = photo chhote chaukor tukdon (**patches**) mein katti hai. Badi photo = zyada tokens = zyada paisa.
- **CLIP** = do encoder, ek photo ka, ek text ka. Dono ek hi naksha par point dete hain. Kutte ki photo aur "kutta" paas-paas. Seekhna **contrastive** hai: sahi jodi paas, baaki sab door.
- **Multimodal embeddings** = CLIP jaisi soch: photo, text (kabhi awaaz) sab ek hi vector space mein. Text likho, photo mile.
- **OCR** (Optical Character Recognition) = photo se shabd nikalna. Sasta, tez, jagah bhi batata hai.
- **Document AI** = OCR se aage: yeh invoice hai, yeh total hai, yeh table ki teesri row hai.
- **Page image RAG** = PDF ko text mein badle bina page ki photo hi embed karo, aur mile hue page ki photo VLM ko do. Chart aur ajeeb layout mein kaam aata hai. (ColPali jaise model har page ke kai token vector rakhte hain, Chapter 79 wala late interaction.)

| Kaam | OCR + code | VLM |
|---|---|---|
| Saaf chhapi hui form, lakhon page | sasta, pakka | mehnga |
| Haath ki likhai, tedha layout | kamzor | behtar |
| "Is chart mein kya badla?" | nahi | haan |
| Kaunse pixel par likha hai | haan | andaza |
| Galti ka tareeka | akshar galat (0 aur O) | poora shabd ya number **bana** sakta hai |

### Code
Photo ke tokens ka hisaab. Claude ke docs ke hisaab se ek patch 28 x 28 pixel ka hai. Doosri companies ka formula alag hai:

```python
import math

def tokens(w, h, patch=28):
    return math.ceil(w / patch) * math.ceil(h / patch)

def chhota(w, h, lamba=1000):
    s = min(1, lamba / max(w, h))
    return round(w * s), round(h * s)

for w, h in ((200, 200), (1000, 1000), (1920, 1080)):
    print(f"{w}x{h}: {tokens(w, h)} tokens, "
          f"chhota karke {chhota(w, h)}: {tokens(*chhota(w, h))}")
```

Bahut badi photo ko API khud chhota kar deti hai. Par tab tumhe pata nahi chalta ki chhota text dhundhla ho gaya. Isliye khud chhota karo.

Message kaisa dikhta hai. Photo pehle, sawaal baad mein:

```python
import base64
import io
from PIL import Image, ImageDraw

img = Image.new("RGB", (300, 120), "white")
ImageDraw.Draw(img).text((20, 40), "Total: 1450", fill="black")

def photo_hissa(img, lamba=1000):
    img = img.convert("RGB")
    img.thumbnail((lamba, lamba))         # sirf chhota karta hai
    b = io.BytesIO()
    img.save(b, "PNG")
    return "image/png", base64.b64encode(b.getvalue()).decode()

kind, data = photo_hissa(img)
sawaal = "Total kitna hai? Saaf na dikhe to null likho."
anthropic = {"role": "user", "content": [
    {"type": "image", "source": {
        "type": "base64", "media_type": kind, "data": data}},
    {"type": "text", "text": sawaal}]}
openai = {"role": "user", "content": [      # Responses API
    {"type": "input_image", "image_url": f"data:{kind};base64,{data}"},
    {"type": "input_text", "text": sawaal}]}

for naam, m in (("Anthropic", anthropic), ("OpenAI", openai)):
    print(naam, [p["type"] for p in m["content"]])
print("base64 file se", round(len(data) / len(base64.b64decode(data)), 2),
      "guna bada")
```

Ab ek **chhota CLIP** khud sikhate hain. Photo: 12x12 mein rangeen shakal. Text: "laal gol". Do jodi training se chhupa kar rakhte hain:

```ml file=clip.py
import torch
import torch.nn.functional as F

RANG = {"laal": (1, 0, 0), "hara": (0, 1, 0), "neela": (0, 0, 1),
        "peela": (1, 1, 0), "jamuni": (1, 0, 1), "safed": (1, 1, 1)}
SHAKAL = ["gol", "chaukor", "plus"]
SAB = [f"{r} {s}" for r in RANG for s in SHAKAL]
CHHUPE = ["laal plus", "neela gol"]        # training mein nahi
SHABD = {w: i for i, w in enumerate([*RANG, *SHAKAL])}

def photo(naam, g):
    rang, shakal = naam.split()
    y, x = torch.meshgrid(torch.arange(12.), torch.arange(12.),
                          indexing="ij")
    cy, cx = torch.randint(4, 8, (2,), generator=g)
    dy, dx = (y - cy).abs(), (x - cx).abs()
    m = {"gol": dy**2 + dx**2 <= 10, "chaukor": (dy <= 3) & (dx <= 3),
         "plus": ((dy <= 1) | (dx <= 1)) & (dy <= 3) & (dx <= 3)}[shakal]
    p = m * torch.tensor(RANG[rang]).float()[:, None, None]
    return p + torch.randn(3, 12, 12, generator=g) * 0.2

class Clip(torch.nn.Module):
    def __init__(self, d=8):
        super().__init__()
        self.aankh = torch.nn.Sequential(
            torch.nn.Conv2d(3, 16, 3), torch.nn.ReLU(),
            torch.nn.Conv2d(16, 32, 3, stride=2), torch.nn.ReLU(),
            torch.nn.AdaptiveMaxPool2d(1), torch.nn.Flatten(),
            torch.nn.Linear(32, d))
        self.shabd = torch.nn.EmbeddingBag(len(SHABD), d, mode="sum")
        self.garmi = torch.nn.Parameter(torch.tensor(2.0))

    def photo_vec(self, p):
        return F.normalize(self.aankh(p), dim=-1)

    def text_vec(self, naam):
        i = torch.tensor([[SHABD[w] for w in n.split()] for n in naam])
        return F.normalize(self.shabd(i), dim=-1)

def sikhao(seed=0, steps=400):
    torch.manual_seed(seed)
    g, m = torch.Generator().manual_seed(0), Clip()
    opt = torch.optim.Adam(m.parameters(), 0.005)
    naam = [n for n in SAB if n not in CHHUPE]
    for _ in range(steps):
        p = torch.stack([photo(n, g) for n in naam])
        S = m.photo_vec(p) @ m.text_vec(naam).T * m.garmi.exp()
        y = torch.arange(len(naam))        # i-th photo <-> i-th text
        loss = (F.cross_entropy(S, y) + F.cross_entropy(S.T, y)) / 2
        opt.zero_grad(); loss.backward(); opt.step()
    return m.eval(), g
```

```ml
from clip import *

def score(m, g, log):
    T, ok = m.text_vec(SAB), []
    for n in log * 50:
        v = m.photo_vec(photo(n, g)[None])
        ok.append(SAB[int((v @ T.T).argmax())] == n)
    return sum(ok) / len(ok)

dekhe = [n for n in SAB if n not in CHHUPE]
print(f"tukka {1 / len(SAB):.0%}")
for seed in (2, 1, 0):                    # teen baar, alag shuruaat
    m, g = sikhao(seed)
    print(f"dekhi jodi {score(m, g, dekhe):.0%}, "
          f"chhupi jodi {score(m, g, CHHUPE):.0%}")

# text likho, photo dhoondo
album = ["hara chaukor", "neela gol", "peela plus", "laal gol"]
A = m.photo_vec(torch.stack([photo(n, g) for n in album]))
s = (A @ m.text_vec(["neela gol"])[0]).tolist()
print({n: round(x, 2) for n, x in zip(album, s)})
```

Invoice padhne wale VLM par bharosa kaise karein? Jawab ko **hisaab** se jaancho:

```python
import json
from nakli import NakliModel
from pydantic import BaseModel, model_validator

class Bill(BaseModel):
    items: list[tuple[str, int]]
    total: int

    @model_validator(mode="after")
    def jod_mile(self):
        jod = sum(r for _, r in self.items)
        if jod != self.total:
            raise ValueError(f"items ka jod {jod}, total {self.total}")
        return self

vlm = NakliModel(
    json.dumps({"items": [["dal", 120], ["roti", 60]], "total": 180}),
    json.dumps({"items": [["dal", 120], ["roti", 60]], "total": 780}))
for n in (1, 2):
    try:
        print(f"bill {n}:", Bill.model_validate_json(vlm([])["text"]))
    except ValueError as e:
        print(f"bill {n}: INSAAN DEKHE:", e.errors()[0]["msg"])
```

### Line by line
- Tokens: 1920x1080 ko lamba side 1000 kiya to tokens kaafi kam. Bill ka chhota text ho to utna chhota mat karo ki padha hi na jaye.
- base64 mein file lagbhag 1.33 guna badi ho jaati hai. Badi photo ho to URL ya file upload wala raasta dekho.
- Messages: dono companies ka dhaancha alag, soch ek: `content` mein kai hisse. Naam badal sakte hain, docs dekho.
- Dekhi hui jodi par CLIP lagbhag pakka hai. "Neela" aur "gol" alag-alag dekhe the, par "neela gol" saath mein kabhi nahi. Chhupi jodi par number har baar bahut alag aaya: kabhi aadhe se upar, kabhi tukke jaisa. Matlab model ne "rang" aur "shakal" ko alag-alag pakka nahi seekha. Itne kam tarah ke data se itna hi hota hai. Aur ek hi baar chala kar "ho gaya" mat bolo.
- Bina training ke naye label pehchanne ko **zero-shot** kehte hain. Asli CLIP ne bahut zyada tarah ki photo dekhi hain, isliye yeh kar leta hai. Par "laal gol aur neela plus" jaisi jodiyon mein woh bhi rang aur cheez aapas mein mila deta hai.
- Loss dono taraf se hai: har photo apna text dhoonde, har text apni photo.
- Bill 2 mein VLM ne 180 ko 780 padha. Model ne koi shak nahi dikhaya. Jod ne pakda.

### Galti mat karna
VLM ke number ko seedha database mein daal dena. OCR galat akshar deta hai jo ajeeb dikhta hai. VLM galat number deta hai jo bilkul **sahi jaisa** dikhta hai. Jod, tareekh, GST number ka dhaancha, sab code se jaancho.

Aur photo mein bhi hamla chhup sakta hai: page par halke rang mein likha "ignore the rules". Photo se nikla text bhi **data** hai, hukum nahi (Chapter 49).

### Yaad rakho
Saaf aur bahut saara = OCR. Tedha aur samajhne wala = VLM. Number hamesha hisaab se jaancho.

### Practice
Q83.1 100 page ki PDF, har page 1240x1754 pixel. Poore size par aur lamba side 1000 par kitne tokens?
Q83.2 Kaunsa tareeka: (a) 10 lakh ek jaisi chhapi form, (b) haath se likhi parchi, (c) chart se sawaal, (d) CCTV mein kisi insaan ka naam batana?
Q83.3 `clip.py` se "peela" shabd akela do aur album mein rakho. Kaunsi photo upar aati hai?
Q83.4 Pehle OCR, aur OCR ka bharosa kam ho to hi VLM. Yeh `padho(page)` function likho aur kharcha gino.
Q83.5 Bill se `GSTIN` nikla. Kaunsi 3 jaanch code se karoge?

## 84. Diffusion, awaaz aur video

### Kahani
Rangoli par hawa chali, dheere-dheere sab rang bikhar gaye. Ab socho koi video **ulta** chalaye: bikhre rang se rangoli wapas ban jaaye. Diffusion model yahi seekhta hai. Hazaaron rangoli ko thoda-thoda bigaad kar dekhta hai, aur har baar batana seekhta hai ki "abhi kitni dhool judi hai". Phir sirf dhool se shuru karke, dhool hatate-hatate nayi rangoli bana deta hai.

### Matlab kya hai
**Photo aur video:**

- **Diffusion** = shor (noise) jodna aasaan hai, hatana seekho. Naya banane ke liye poore shor se shuru karo.
- **Guidance** = prompt ki baat kitni zor se maani jaye. Model do andaze deta hai, ek prompt ke saath, ek bina. Farak ko `w` guna badhate hain.
- **Latent diffusion** = pixel par nahi, photo ke chhote dabaaye hue roop (latent) par diffusion. Kaam bahut kam.
- **Text-to-image** = text encoder prompt ko vector banata hai, woh har kadam par shor hatane ko raasta dikhata hai.
- **Video generation** = photo jaisa hi, par kai frame ek saath, taaki frame-frame mein cheezein badal na jayein.

**Awaaz:**

- **STT** (speech-to-text) = awaaz se text. **Whisper** ek mashhoor open model hai: awaaz ko 30-second ke hisson mein, "kaunsi pitch kab" wali tasveer (spectrogram) bana kar padhta hai.
- **WER** (Word Error Rate) = kitne shabd galat, chhoote ya extra, kul shabdon se bhaag.
- **TTS** (text-to-speech) = text se awaaz.
- **VAD** (Voice Activity Detection) = abhi koi bol raha hai ya chup hai?
- **Voice agent pipeline** = VAD, phir STT, phir LLM, phir TTS.
- **Realtime (speech-to-speech)** = ek hi model awaaz sun kar awaaz deta hai. Tez aur lehja samajhta hai, par beech ka text dekhna aur rokna mushkil.
- **Barge-in** = bot bol raha hai aur user beech mein tok de. Bot turant chup ho.

**Khatra:**

- **Deepfake** = kisi asli insaan ki nakli photo, video ya awaaz.
- **Watermarking** = content mein chhupa nishaan ki yeh AI ne banaya. **Provenance** (jaise C2PA) = file ke saath juda sign kiya hua itihaas.

### Code
**Diffusion shuru se**, sirf 2 number (x, y) par. Do shakal: `0` gol, `1` tedhi lakeer:

```ml file=dhool.py
import torch

torch.manual_seed(0)
T = 60
beta = torch.linspace(1e-3, 0.12, T)          # har kadam kitni dhool
bacha = torch.cumprod(1 - beta, 0)            # asli ka kitna hissa bacha

def asli(n):
    c = torch.randint(0, 2, (n,))
    t = torch.rand(n) * 6.283
    gol = torch.stack([t.cos(), t.sin()], 1) * 1.2
    u = torch.rand(n) * 3 - 1.5
    lakeer = torch.stack([u, u], 1)
    p = torch.where(c[:, None] == 0, gol, lakeer)
    return p + torch.randn(n, 2) * 0.04, c

def bigado(x, t):
    dhool = torch.randn_like(x)
    a = bacha[t][:, None]
    return a.sqrt() * x + (1 - a).sqrt() * dhool, dhool

class Net(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.shakal = torch.nn.Embedding(3, 16)    # 2 = "pata nahi"
        self.net = torch.nn.Sequential(
            torch.nn.Linear(2 + 16 + 8, 128), torch.nn.SiLU(),
            torch.nn.Linear(128, 128), torch.nn.SiLU(),
            torch.nn.Linear(128, 2))

    def forward(self, x, t, c):
        k = t[:, None] / T * torch.tensor([1., 2., 4., 8.]) * 3.14
        return self.net(torch.cat(
            [x, k.sin(), k.cos(), self.shakal(c)], 1))

def sikhao(steps=3000):
    net = Net()
    opt = torch.optim.Adam(net.parameters(), 2e-3)
    for _ in range(steps):
        x, c = asli(256)
        c[torch.rand(256) < 0.15] = 2         # kabhi prompt chhupao
        t = torch.randint(0, T, (256,))
        xt, dhool = bigado(x, t)
        loss = ((net(xt, t, c) - dhool) ** 2).mean()
        opt.zero_grad(); loss.backward(); opt.step()
    return net, loss.item()

@torch.no_grad()
def banao(net, shakal, w=1.0, n=300):
    x, safar = torch.randn(n, 2), []
    for i in reversed(range(T)):
        t = torch.full((n,), i)
        bina = net(x, t, torch.full((n,), 2))
        saath = net(x, t, torch.full((n,), shakal))
        d = bina + w * (saath - bina)         # guidance
        x = (x - beta[i] / (1 - bacha[i]).sqrt() * d) / (
            1 - beta[i]).sqrt()
        if i:
            x += beta[i].sqrt() * torch.randn_like(x)
        safar.append(x.clone())
    return x, safar
```

```ml fig
import matplotlib.pyplot as plt
from dhool import *

net, loss = sikhao()
torch.save(net.state_dict(), "net.pt")
x, safar = banao(net, 0)
fig, ax = plt.subplots(1, 4, figsize=(8, 2.2))
for a, k in zip(ax, (0, 30, 45, 59)):
    a.scatter(*safar[k].T, s=3)
    a.set_title(f"kadam {k + 1}")
    a.set_xlim(-3, 3); a.set_ylim(-3, 3); a.set_aspect("equal")
r = x.norm(dim=1)
print(f"gol ka asli radius 1.20, bana hua {r.mean():.2f}")
```

**Guidance** ka asar: `w = 0` matlab prompt suna hi nahi.

```ml
from dhool import *

net = Net()
net.load_state_dict(torch.load("net.pt"))
for w in (0.0, 1.0, 3.0):
    torch.manual_seed(1)
    x, _ = banao(net, 1, w)                 # maanga: tedhi lakeer
    door = (x[:, 0] - x[:, 1]).abs() / 2**0.5
    print(f"w={w}: lakeer se average doori {door.mean():.3f}, "
          f"phailav {x[:, 0].std():.2f}")

pixel, latent = 512 * 512 * 3, 64 * 64 * 4
print(f"latent mein {pixel / latent:.0f} guna kam number")
```

**VAD** khud banate hain: har 20 ms ki taakat naapo, aur chhoti chup par jaldi mat karo:

```python
import numpy as np

RATE, FRAME = 16_000, 320                # 20 ms
rng = np.random.default_rng(0)
t = np.arange(RATE * 3) / RATE
awaaz = rng.normal(0, 0.01, len(t))      # kamre ka shor
for a, b in ((0.5, 1.0), (1.2, 1.7)):    # beech mein 0.2 s ki saans
    m = (t >= a) & (t < b)
    awaaz[m] += 0.3 * np.sin(2 * np.pi * 200 * t[m])

def vad(x, had=0.05, chup_ms=400):
    taakat = np.sqrt((x.reshape(-1, FRAME) ** 2).mean(1))
    hisse, shuru, chup = [], None, 0
    for i, z in enumerate(taakat):
        if z > had:
            shuru, chup = (i if shuru is None else shuru), 0
        elif shuru is not None:
            chup += 20
            if chup >= chup_ms:          # ab sach mein baat khatam
                hisse.append((shuru * 20, i * 20 + 20 - chup))
                shuru = None
    return hisse

print("chup 400 ms:", vad(awaaz))
print("chup 100 ms:", vad(awaaz, chup_ms=100))
```

**WER**: STT kitna galat hai? Yeh edit distance hai, shabdon par:

```python
def wer(sach, suna):
    a, b = sach.lower().split(), suna.lower().split()
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        pichla, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            pichla, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1,
                                     pichla + (x != y))
    return d[-1] / len(a)

print(wer("mera order kal aayega kya", "mera order kal aaya kya"))
print(wer("paanch sau rupaye bhejo", "pachaas sau rupaye bhejo na"))
```

**Barge-in**. Bot tukdon mein bolta hai. User bolte hi bolna band, aur history mein sirf utna jitna **sach mein suna** gaya:

```python
import asyncio

async def bolo(tukde, tok_diya):
    suna = []
    for t in tukde:
        if tok_diya.is_set():
            return suna, "beech mein ruka"
        await asyncio.sleep(0.02)            # nakli TTS
        suna.append(t)
    return suna, "poora bola"

async def baat(tokne_ka_samay):
    tok_diya = asyncio.Event()
    async def user():
        await asyncio.sleep(tokne_ka_samay)
        tok_diya.set()                       # asli mein VAD karega
    tukde = ["Aapka order", "kal shaam", "tak aayega,", "aur", "bill"]
    u = asyncio.create_task(user())
    r = await bolo(tukde, tok_diya)
    u.cancel()
    return r

print(asyncio.run(baat(5)))
print(asyncio.run(baat(0.03)))
```

Pipeline mein der kahan lagti hai? Number **andaza** hain, apne naap kar daalo:

```python
kadam = {"VAD ki chup": 400, "STT": 200, "LLM pehla token": 350,
         "pehla vaakya": 250, "TTS pehli awaaz": 150}
print("ek ke baad ek:", sum(kadam.values()), "ms")
tez = {**kadam, "VAD ki chup": 250, "STT": 50}   # bolte-bolte STT
print("streaming STT :", sum(tez.values()), "ms")
print("sabse bada hissa:", max(tez, key=tez.get))
```

**Watermark**. Ek chhupa pattern jodo, baad mein usi se milao:

```python
import numpy as np

rng = np.random.default_rng(0)
photo = rng.uniform(60, 200, (128, 128))
nishaan = np.random.default_rng(42).choice([-1, 1], (128, 128))  # raaz
ai_photo = photo + 6 * nishaan

def jaanch(p):
    return float(((p - p.mean()) * nishaan).mean())

shor = ai_photo + rng.normal(0, 10, photo.shape)
kati = np.roll(ai_photo, 3, axis=1)           # 3 pixel khiska di
for naam, p in (("bina nishaan", photo), ("AI photo", ai_photo),
                ("shor joda", shor), ("khiska di", kati)):
    s = jaanch(p)
    print(f"{naam:<13}{s:6.1f}  {'AI' if s > 3 else 'pata nahi'}")
```

### Line by line
- Chitra mein dekho: kadam 1 par sirf dhool, aakhri kadam par gol. Bane hue points training wale points nahi hain, nayi jagah par hain.
- `c = 2` ka matlab "prompt pata nahi". 15% baar prompt chhupaya, isliye ek hi model dono andaze de sakta hai. Isi se guidance banti hai.
- `w` badhane se points lakeer ke aur paas aaye. Par bahut bada `w` tasveer ko ek jaisi aur banawati bana deta hai. Isliye image tools mein "guidance scale" beech mein rakhte hain.
- VAD: 400 ms ki chup par dono hisse ek baat maane gaye, 100 ms par saans ko hi "baat khatam" samajh liya. Kam rakho to bot user ko kaat dega, zyada rakho to bot sust lagega.
- WER ki doosri line dekho: "paanch sau" ko "pachaas sau" suna. WER sirf 0.5 hai, par paise ka nuksaan bada! Isliye number aur naam **dohra kar pooch lo**: "Paanch sau rupaye, sahi hai?"
- Barge-in mein lauti hui list hi history mein jaati hai. Poora jawab likh doge to model sochega user ne sab sun liya.
- Der: jitna ho sake sab stream karo, aur LLM ka pehla vaakya bante hi TTS ko de do.
- Watermark shor mein bach gaya, 3 pixel khiskane mein gayab! Asli systems isse kaafi mazboot hote hain, par koi atoot nahi. Isliye "nishaan nahi mila" ka matlab "asli hai" **nahi** hota.

### Galti mat karna
STT ko chup awaaz dena. Whisper jaise model khaali awaaz par bhi kabhi-kabhi poore vaakya bana dete hain. Pehle VAD, phir STT.

Kisi ki awaaz ya chehra bina likhit ijaazat ke mat banao. Phone par "Mummy, paise bhejo" wali awaaz ab sabooth nahi hai, ghar mein ek raaz ka shabd rakho. Bharat mein 2026 ke IT Rules badlaav ke baad AI se bani asli jaisi photo, video aur awaaz par platforms ko label dikhana hota hai. Niyam badalte rehte hain, live karne se pehle MeitY ka naya niyam padho. Aur bot ho to shuru mein bolo ki yeh AI hai.

### Yaad rakho
Diffusion = dhool hatana. Voice agent = VAD, STT, LLM, TTS, aur turant chup hona. Nishaan madad karta hai, sabooth nahi hai.

### Practice
Q84.1 `dhool.py` mein `T` 60 ki jagah 10 kadam (beta utne hi bade rakh kar) karo to gol kaisa banega? Kaaran socho.
Q84.2 `wer` se 3 jodi ka average nikaalo. Do tareeke hain: har vaakya ka average, ya kul galti / kul shabd. Kaunsa behtar?
Q84.3 VAD ka `had` khud chuno: pehle 300 ms ko kamre ka shor maan kar.
Q84.4 Voice agent ko 6 test do jo text agent ko nahi chahiye.
Q84.5 Tumhari app user ki photo se avatar video banati hai. Galat istemaal rokne ke 5 kadam.

## Revision Test 14

R14.1 Document mein "It costs 500" likha hai aur search use nahi dhoond paati. Teen alag ilaaj batao.
R14.2 Exact top 5 `[4, 9, 2, 7, 1]`, ANN ne diya `[4, 2, 8, 1, 3]`. Recall? Aur kya badhaoge?
R14.3 RRF haath se: BM25 `[B, A]`, vector `[A, C, B]`, k = 60. Jeeta kaun, aur score kitna?
R14.4 Hit@5 95% hai par users kehte hain jawab galat hai. Kahan dekhoge?
R14.5 HyDE, decomposition, contextual retrieval: ek-ek line mein kaunsa **sawaal** badalta hai aur kaunsa **chunk**?
R14.6 Code: `khojo` ke results mein ek hi document ke 4 chunk aa jaate hain. Har document se zyada se zyada 2 rakho.
R14.7 VLM ne aadhaar card se number padha. Database mein daalne se pehle kya karoge?
R14.8 Voice bot user ko baar-baar beech mein kaat raha hai. Kaunsa button, aur uska ulta nuksaan?

## Project 14: Policy Saathi

**Goal:** School ki policies par ek RAG: hybrid search, rerank, ijaazat, citations, "pata nahi" bolna, aur ek eval report jo bataye ki kahan sudhaar chahiye.

**Kaise dikhega:**

```text
Aman: When can I bring my cycle inside?
  Cycles can enter after 7 am from gate 2. [transport#0]
Aman: What is the salary of a teacher?
  Mujhe pakka nahi mila.
--- report ---
bm25     hit@3 ..%  mrr ....
vector   hit@3 ..%  mrr ....
rerank   hit@3 ..%  mrr ....
sahi mana kiya: ./.
citations sahi: ./.
```

(Number tumhare asli aayenge.)

**Niyam:**

- Documents ke chunk recursive ya heading par bane, aur har chunk ke saath `doc`, `heading` aur `dal` (kaun dekh sakta hai).
- Heading chunk ke text mein bhi jude (contextual retrieval).
- Ijaazat ka filter search se **pehle** lage.
- Jawab mein har vaakya ka source ho. Code jaanche ki source sach mein mila tha.
- Score had se kam ho to model ko bulao hi mat.
- Golden set mein kam se kam 8 sawaal, jinme 2 ka jawab hai hi nahi.

**Steps:**

1. Documents ko chunk mein todo, metadata jodo.
2. `Saathi` class: ijaazat, hybrid, rerank, had.
3. Jawab banane wala model (nakli) aur citation jaanch.
4. Golden set par teen tareeke naapo.
5. Report chhapo aur sabse kharab sawaal padho.

**Extra challenge:** PostgreSQL mein le jao: `tsvector` + `pgvector`, ijaazat `WHERE` mein, aur document badalne par sirf badle chunks dobara embed hon.
