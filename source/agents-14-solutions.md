### Q77.1
`size - overlap` zero ho jaata hai, aur `range` ka kadam zero ho to Python error deta hai. Overlap size se bada ho to list khaali, aur koi error bhi nahi!

```python
def fixed(text, size, overlap=0):
    if not 0 <= overlap < size:
        raise ValueError("overlap 0 se bada aur size se chhota rakho")
    return [text[i:i + size]
            for i in range(0, len(text), size - overlap)]

print(fixed("abcdefgh", 4, 1))
for o in (4, 5):
    try:
        fixed("abcdefgh", 4, o)
    except ValueError as e:
        print(o, "->", e)
```
### Q77.2
```python
def heading_se(md):
    raasta, abhi, out = [], [], []
    def rakho():
        if text := " ".join(abhi).strip():
            out.append({"raasta": " > ".join(raasta), "text": text})
        abhi.clear()
    for line in md.splitlines():
        if line.startswith("#"):
            rakho()
            level = len(line) - len(line.lstrip("#"))
            raasta[level - 1:] = [line.lstrip("# ")]
        else:
            abhi.append(line)
    rakho()
    return out

md = """# Fees
Pay by the 10th.
## Bus
Route A is 900 rupees.
# Library
Open at 9."""
for c in heading_se(md):
    print(c)
```
Embed karte waqt `raasta` ko text ke aage jodo. Code block ke andar `#` wali line ka bachaav asli kaam mein alag se karna.
### Q77.3
1. `doc` aur `source`: jawab mein link dikhane ke liye.
2. `page` ya `heading`: user seedha wahan pahunche.
3. `updated_at`: naya aur purana mein naya chuno.
4. `dal`: kaun dekh sakta hai.
5. `hash`: badla ya nahi, dobara embed karna hai kya.
6. `embed_model`: kis model ka vector hai, taaki do model kabhi na milein.
### Q77.4
```python
import io
import pymupdf
from PIL import Image

def scan_hai(page, kam=20):
    return len(page.get_text().strip()) < kam and bool(page.get_images())

b = io.BytesIO()
Image.new("RGB", (200, 200), "gray").save(b, "PNG")
d = pymupdf.open()
d.new_page().insert_text((72, 72), "Yeh asli text wala page hai.")
d.new_page().insert_image((72, 72, 300, 300), stream=b.getvalue())
for i, page in enumerate(d, 1):
    print(f"page {i}:", "scan, OCR chahiye" if scan_hai(page) else "text")
```
### Q77.5
Bahut chhota: baat adhoori rehti hai, aur "it", "woh" ka matlab kho jaata hai. Bahut bada: ek vector mein kai vishay mil kar dhundhle ho jaate hain, aur prompt mein bekaar text ka paisa lagta hai.
### Q78.1
```python
n, dim = 1_000_000, 1536
for naam, byte in (("float32", 4), ("int8", 1), ("1 bit", 1 / 8)):
    print(f"{naam:<8} {n * dim * byte / 1e9:.2f} GB")
```
Index ki jagah alag se lagegi. 1 bit wale se 100 nikaal kar asli vector se dobara kram lagate hain.
### Q78.2
```python
import numpy as np

rng = np.random.default_rng(0)
X = rng.normal(size=(200, 16))
q = rng.normal(size=16)
X /= np.linalg.norm(X, axis=1, keepdims=True)
q /= np.linalg.norm(q)
dot = np.argsort(-(X @ q))
euc = np.argsort(np.linalg.norm(X - q, axis=1))
cos = np.argsort(-(X @ q) / np.linalg.norm(X, axis=1)
                 / np.linalg.norm(q))
print("teeno ka kram ek:", (dot == euc).all() and (dot == cos).all())
```
Kyunki lambai 1 ho to `doori² = 2 - 2 * dot`. Dot bada, doori chhoti.
### Q78.3
```python
import numpy as np

rng = np.random.default_rng(0)
N, DIM, K = 5000, 32, 10
ck = rng.normal(size=(60, DIM))
banao = lambda n: ck[rng.integers(0, 60, n)] + rng.normal(
    size=(n, DIM)) * 1.2
X, Q = banao(N), banao(50)
X /= np.linalg.norm(X, axis=1, keepdims=True)
Q /= np.linalg.norm(Q, axis=1, keepdims=True)
sach = np.argsort(-(Q @ X.T), axis=1)[:, :K]

for mohalle in (10, 50, 200):
    C = X[rng.choice(N, mohalle, replace=False)]
    for _ in range(8):
        ghar = (X @ C.T).argmax(1)
        C = np.array([X[ghar == j].mean(0) if (ghar == j).any() else C[j]
                      for j in range(mohalle)])
        C /= np.linalg.norm(C, axis=1, keepdims=True)
    r, dekhe = [], 0
    for q, s in zip(Q, sach):
        idx = np.flatnonzero(np.isin(ghar, np.argsort(-(C @ q))[:5]))
        dekhe += len(idx) / N / 50
        r.append(len(set(idx[np.argsort(-(X[idx] @ q))[:K]]) & set(s)) / K)
    print(f"{mohalle:>3} mohalle, 5 dekhe: data ka {dekhe:.0%}, "
          f"recall {np.mean(r):.0%}")
```
Kam mohalle: aadha data dekhna pada, recall achha. Zyada mohalle: bahut kam data dekha, recall gira. Tab `probes` bhi badhana padta hai.
### Q78.4
- Department ke document kam hain (kuch hazaar): pehle filter, phir un par exact search. 100% sahi.
- Filter zyada tar ko pass karta hai: vector index, saath mein filter aur iterative scan.
- Kuch hi bade department hain: har ek ka alag (partial) index ya partition.

Ijaazat wala filter kabhi app ke bharose mat chhodo, query mein hi ho.
### Q78.5
"3 lakh chunks pgvector ke liye aam baat hai. Humare paas backup, login aur JOIN pehle se hain. Pehle pgvector lagate hain, 100 sawaal par recall aur p95 latency naapte hain. Agar p95 had se upar gaya ya data kai guna badha, tab wahi test alag database par karke number ke saath faisla karenge." Bina naape na haan, na na.
### Q79.1
```python
import re
from khoj_kit import BM25

docs = ["bus bus bus bus", "bus fee", "bus fee and a very long story "
        "about how the school grew over many many years"]
for k1, b in ((1.5, 0.75), (0, 0.75), (1.5, 0)):
    s = BM25(docs, k1, b).score("bus")
    print(f"k1={k1}, b={b}: {s.round(2)}")
```
`k1=0`: shabd kitni baar aaya, farak nahi. Bas hai ya nahi. `b=0`: lamba document hone ki saza nahi, isliye doosra aur teesra barabar.
### Q79.2
```python
from collections import Counter

def rrf_vajan(lists, vajan, k=60):
    jod = Counter()
    for lst, w in zip(lists, vajan):
        for rank, i in enumerate(lst, 1):
            jod[i] += w / (k + rank)
    return [i for i, _ in jod.most_common()]

bm, vec = ["A", "B", "C"], ["D", "B", "E"]
print("barabar  :", rrf_vajan([bm, vec], [1, 1]))
print("BM25 dugna:", rrf_vajan([bm, vec], [2, 1]))
```
### Q79.3
- A: 1/61 + 1/62 = 0.03252
- C: 1/63 + 1/61 = 0.03227
- B: 1/62 = 0.01613
- D: 1/63 = 0.01587

Kram: A, C, B, D. Jo dono list mein hai woh upar.
### Q79.4
```python
import re

CODE = re.compile(r"\b(?=[\w-]*\d)[A-Z]{1,5}-?\d{2,}\b")

def raasta(q):
    return "bm25" if CODE.search(q) else "hybrid"

for q in ("E-4042", "RX210 kharab hai", "3 din se paisa nahi aaya"):
    print(f"{q:<26} {raasta(q)}")
```
Dhyan: "sirf BM25" thoda sakht hai. Behtar yeh ki code mile to BM25 ka vajan badhao, vector band mat karo.
### Q79.5
Golden set par rerank ke saath aur bina, dono ka hit@3 aur jawab ka score nikalo. Faayda chhota ho to mat lagao. Bada ho to: kam candidates (30 ki jagah 15), chhota reranker, ya sirf tab lagao jab pehle do ke score paas-paas hon. Chat mein 400 ms chal sakta hai, search box mein shayad nahi. Users par A/B karke pakka karo.
### Q80.1
```python
import re

ISHARE = {"it", "that", "this", "they", "uska", "uski", "woh", "iska"}

def chahiye(q, history):
    if not history:
        return False
    w = re.findall(r"\w+", q.lower())
    return len(w) <= 3 or bool(ISHARE & set(w)) or w[0] in {"and", "aur"}

h = ["Blue bag 900 ka hai"]
for q in ("uska rate?", "What is the refund policy for shoes?",
          "and is there any guarantee on this one"):
    print(chahiye(q, h), "|", q)
print(chahiye("uska rate?", []), "| pehla hi sawaal")
```
### Q80.2
1. Sawaal mein code ya naam ho (`E-4042`). Nakli jawab mein model galat code bana dega aur search bhatak jayegi.
2. Company ki apni khaas baat ("Project Neel ka status"). Model ko kuch pata nahi, uska andaza kisi aur duniya ka hoga.

Aur HyDE ek extra LLM call hai, yaani der.
### Q80.3
```python
import asyncio

saath, sabse_zyada = 0, 0

async def khojo(q):
    global saath, sabse_zyada
    saath += 1
    sabse_zyada = max(sabse_zyada, saath)
    await asyncio.sleep(0.2)              # asli mein database
    saath -= 1
    return f"mila: {q}"

async def main():
    roop = ["refund", "money back", "return cash", "wapas paisa"]
    r = await asyncio.gather(*map(khojo, roop))
    print(r)
    print("ek waqt par saath chale:", sabse_zyada)

asyncio.run(main())
```
### Q80.4
```python
from datetime import date
from typing import Literal
from pydantic import BaseModel, ValidationError

class Filter(BaseModel, extra="forbid"):
    sawaal: str
    se_tareekh: date | None = None
    vishay: Literal["leave", "fees", "travel"] | None = None

f = Filter.model_validate_json(
    '{"sawaal": "what changed", "se_tareekh": "2025-06-30",'
    ' "vishay": "leave"}')
print(f)
docs = [("Leave 2024", date(2024, 4, 1), "leave"),
        ("Leave 2025 update", date(2025, 8, 12), "leave"),
        ("Fees 2025", date(2025, 9, 1), "fees")]
print([n for n, d, v in docs if d > f.se_tareekh and v == f.vishay])
try:
    Filter.model_validate_json('{"sawaal": "x", "se_tareekh": "kal"}')
except ValidationError as e:
    print("ROKA:", e.errors()[0]["type"])
```
### Q80.5
(a) "Train ticket cancel karne aur refund ke niyam kya hain, kitne din pehle ke hisaab se?" (b) "Hawa ke dabaav ka paani ke ubalne ke temperature par kya asar hota hai?" Dono mein pehle niyam mila, phir apna number us par lagaya.
### Q81.1
```python
import networkx as nx

G = nx.MultiDiGraph()
for a, r, b in [("Kabir", "works_at", "Neel Motors"),
                ("Tara", "works_at", "Neel Motors"),
                ("Dev", "works_at", "City Hospital"),
                ("Kabir", "plays", "cricket"), ("Tara", "plays", "chess"),
                ("Dev", "plays", "cricket")]:
    G.add_edge(a, b, rishta=r)

for log, _, d in G.in_edges("cricket", data=True):
    if d["rishta"] == "plays":
        for _, jagah, e in G.out_edges(log, data=True):
            if e["rishta"] == "works_at":
                print(log, "->", jagah)
```
`naksha.py` mein yahi kaam `peeche("cricket", "plays")` aur `aage(log, "works_at")` se hota hai.
### Q81.2
```python
import re

def ek_naam(n):
    n = re.sub(r"\b(ji|sir|mr|mrs|dr)\b\.?", "", n.lower())
    return re.sub(r"[^a-z ]", "", n).strip().title()

print({x: ek_naam(x) for x in ("Suresh ji", "suresh", "Mr. Suresh",
                               "S. Kumar")})
```
Khatra: do alag "Suresh" ek ho jayenge aur ek ka phone doosre ko mil sakta hai. Isliye sirf naam par nahi, saath mein company, phone ya sheher bhi milao. Shak ho to alag rakho.
### Q81.3
```python
import re

def router(q):
    w = set(re.findall(r"\w+", q.lower()))
    if w & {"kitne", "kitni", "total", "average", "sabse"}:
        return "sql"
    if w & {"kiska", "kiski", "rishta", "saath"}:
        return "graph"
    return "rag"

for q in ("Pichhle mahine kitne order aaye?",
          "Riya ka Suresh se kya rishta hai?",
          "Refund ka niyam kya hai?", "Kitne din mein refund aata hai?"):
    print(f"{router(q):<6}{q}")
```
Aakhri wala galat gaya! Uska jawab document mein hai. Shabd wale niyam jaldi tootte hain. Isliye golden set par naapo, phir example wale embedding router ya chhote model par jao.
### Q81.4
```python
import sqlite3

c = sqlite3.connect(":memory:")

def chalao(sql, had=200):
    ginti = 0
    def roko():                           # har 1000 kadam par
        nonlocal ginti
        ginti += 1
        return ginti > had                # True = band karo
    c.set_progress_handler(roko, 1000)
    try:
        return c.execute(sql).fetchmany(50)
    except sqlite3.OperationalError as e:
        return f"ROKA: {e}"

print(chalao("SELECT 1 + 1"))
print(chalao("""WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL
SELECT x + 1 FROM n) SELECT count(*) FROM n"""))
```
PostgreSQL mein: `SET statement_timeout = '2s'`.
### Q81.5
(a) Long context. Ek baar ka kaam, chhota document, RAG banana bekaar mehnat. (b) RAG, saath mein SQL ginti ke liye. Itna data mez par aayega hi nahi. (c) Dono chal sakte hain: kitaab ek hi hai to prompt caching ke saath poori kitaab, ya RAG. Dono ka kharcha aur sahi jawab 30 sawaal par naap kar chuno.
### Q82.1
Sahi mein se sirf `1` mila, teesre number par. Hit@3 = 1. Recall@3 = 1/2 = 0.5. Precision@3 = 1/3 = 0.33. MRR = 1/3 = 0.33.
### Q82.2
```python
from khoj_kit import Vec

DOCS = ["The bus leaves at 7:15.", "Lunch is served at one.",
        "The library opens at nine."]
vec = Vec(DOCS)

GOLDEN = [("When does the bus leave?", 0), ("lunch time?", 1),
          ("When does the library open?", 2),
          ("Who won the world cup?", None), ("How do I fix my bike?", None),
          ("What is the hostel fee?", None)]

for had in (0.3, 0.6, 0.8):
    mana, sahi = 0, 0
    for q, chahiye in GOLDEN:
        s = vec.score(q)
        mila = int(s.argmax()) if s.max() >= had else None
        mana += chahiye is None and mila is None
        sahi += chahiye is not None and mila == chahiye
    print(f"had {had}: sahi jawab {sahi}/3, sahi mana {mana}/3")
```
Had kam: har cheez ka jawab, bekaar bhi. Had zyada: sahi sawaal bhi mana. Beech ki jagah golden set se hi milti hai.
### Q82.3
1. Riya ke dal ki list (login system) se `hr` hatao. Har query us waqt ki list padhe, purana token nahi.
2. Session aur token turant band, taaki purani ijaazat na chale.
3. Jawab ka cache: cache ki chaabi mein dal bhi ho, aur Riya ke purane jawab hatao.
4. Agent ki lambi memory (Part 6) mein HR ki baatein padi hain to hatao.
5. Test: Riya ban kar salary ka sawaal poocho, kuch na mile.
### Q82.4
1. Naya column `e_v2` (ya nayi table) banao, purana chalta rahe.
2. Naye documents dono model se embed hon.
3. Purane sab chunks background mein dheere-dheere `e_v2` mein bharo.
4. Naya index banao, golden set par dono naapo.
5. 5% users ko `e_v2` par bhejo, phir sab. Sawaal bhi naye model se embed hona chahiye.
6. Ek hafta theek chale to purana column hatao.
### Q82.5
```python pytest
PURANA = 0.90          # pichhli baar ka score, file se aata hai

def hit3():            # asli mein golden set par search chalti hai
    mile = [[1, 2, 3], [4, 5, 6], [7, 8, 9], [2, 3, 1]]
    sahi = [1, 6, 7, 1]
    return sum(s in m[:3] for m, s in zip(mile, sahi)) / len(sahi)

def test_rag_nahi_bigda():
    assert hit3() >= PURANA - 0.03

def test_golden_set_chhota_nahi():
    assert len([1, 6, 7, 1]) >= 4          # asli mein 50
```
PURANA score git mein rakho. Koi use kam kare to PR mein dikhega.
### Q83.1
```python
import math
t = lambda w, h: math.ceil(w / 28) * math.ceil(h / 28)
s = 1000 / 1754
print("poora :", 100 * t(1240, 1754))
print("chhota:", 100 * t(round(1240 * s), 1000))
```
Poore size par ek page 2835 token hai. Dhyan: kai model itni badi photo ko khud chhota kar dete hain, isliye asli bill docs aur API ke `usage` se dekho.
### Q83.2
(a) OCR aur code. Sasta aur ek jaisa. (b) VLM, par dawai ka naam aur matra insaan se jaanchwao. (c) VLM. (d) Kuch nahi! Kisi ko chehre se pehchanna privacy aur kanoon ka bada mamla hai, aur kai model yeh karne se mana karte hain.
### Q83.3
`m.text_vec(["peela"])` chalega, kyunki `EmbeddingBag` ek shabd par bhi kaam karta hai. Humne teen alag seed par chalaya: teeno baar "peela plus" upar aaya, jabki model ne akela "peela" kabhi nahi dekha tha. Par wahi kaam "gol" ke saath karo to kabhi gol upar aata hai, kabhi nahi. Rang pakadna is model ke liye aasaan tha, shakal mushkil.
### Q83.4
```python
KHARCHA = {"ocr": 0.05, "vlm": 1.0}        # nakli rupaye per page

def padho(page, ocr, vlm, had=0.9):
    text, bharosa = ocr(page)
    if bharosa >= had:
        return text, KHARCHA["ocr"]
    return vlm(page), KHARCHA["ocr"] + KHARCHA["vlm"]

ocr = lambda p: (p["chhapa"], p["saaf"])
vlm = lambda p: p["asli"]
pages = [dict(chhapa="Total 180", asli="Total 180", saaf=0.98),
         dict(chhapa="T0ta1 l8O", asli="Total 180", saaf=0.41)]
kul = 0
for p in pages:
    text, k = padho(p, ocr, vlm)
    kul += k
    print(text, f"{k:.2f}")
print(f"kul {kul:.2f}, sab VLM se hota to {len(pages) * 1.0:.2f}")
```
Zyada tar page saaf hon tabhi faayda hai. Aadhe se zyada VLM par ja rahe hon to seedha VLM hi socho.
### Q83.5
1. Dhaancha: 15 akshar, pehle do ank state ka code.
2. Aakhri akshar check digit hota hai, use hisaab se milao.
3. Bill par likhe naam aur sheher se milao, aur apni vendor list mein dhoondo.

Teeno pass ho tab bhi "asli hai" pakka sirf sarkari portal par dekhne se hota hai.
### Q84.1
Har kadam mein dhool ka bada hissa hatana padega, aur model ka har andaza thoda galat hota hai. Isliye gol mota, tedha ya bikhra banega. Zyada kadam = saaf par dheema. Asli tools mein behtar "sampler" hote hain jo kam kadam mein bhi achha karte hain.

Chala kar dekhna ho to `T = 10` aur `beta` ko `torch.linspace(0.02, 0.5, T)` karo, phir radius ka phailav chhapo. Humare yahan phailav 0.14 se 0.18 hua, yaani gol thoda mota bana. Itni aasaan shakal mein farak chhota hai, photo mein bada dikhta hai.
### Q84.2
```python
def galti(a, b):
    a, b = a.split(), b.split()
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1], len(a)

jodi = [("haan", "naa"), ("mera order kal shaam tak aa jayega kya",
                          "mera order kal shaam tak aa jayega kya"),
        ("paise wapas chahiye mujhe", "paise wapas chahiye mujhe")]
g = [galti(a, b) for a, b in jodi]
print(f"har vaakya ka average: {sum(e / n for e, n in g) / 3:.0%}")
print(f"kul galti / kul shabd: "
      f"{sum(e for e, _ in g) / sum(n for _, n in g):.0%}")
```
Aam taur par doosra tareeka. Pehle mein ek chhota "haan" poore score ko hila deta hai. Par "haan/naa" ki galti asli mein badi hai, isliye zaroori shabdon ka alag score bhi rakho.
### Q84.3
```python
import numpy as np

def had_chuno(x, rate=16_000, ms=300):
    shor = x[:rate * ms // 1000]
    return 4 * float(np.sqrt((shor ** 2).mean()))

rng = np.random.default_rng(0)
for naam, s in (("shaant kamra", 0.01), ("pankha chal raha", 0.05)):
    print(f"{naam:<17} had {had_chuno(rng.normal(0, s, 48_000)):.2f}")
```
Khatra: user pehle hi second se bolne lage to had bahut upar chala jayega. Isliye had ko chalte-chalte bhi badalte raho, ya sikhaya hua VAD model lo.
### Q84.4
1. Peeche TV chal raha hai.
2. User beech mein tokta hai (barge-in).
3. User sochne ke liye 2 second rukta hai.
4. Number aur naam: "paanch sau" ya "pachaas sau", phir dohra kar poochna.
5. Hindi-English mila kar bolna, alag lehja.
6. Net kat gaya, ya bilkul chup: bot kya bolega aur kab phone rakhega?
### Q84.5
1. Photo wale insaan se live selfie ya OTP jaisi ijaazat.
2. Mashhoor logon aur bachchon ke chehre par rok.
3. Har video par dikhne wala "AI se bana" label aur andar chhupa watermark.
4. Bolne wale text ki jaanch: paisa maangna, dhamki, chunaav.
5. Log rakho, shikayat ka button, jaldi hatane ka tareeka, aur account band.
### R14.1
- Contextual retrieval: chunk ke aage heading jodo.
- Parent-child ya bada chunk, taaki "It" ka naam bhi usi mein ho.
- Late chunking, lamba context wale embedding model ke saath.
### R14.2
Saanjhe: 4, 2, 1. Recall 3/5 = 60%. HNSW ho to `ef_search`, IVF ho to `probes` badhao. Phir latency dobara naapo.
### R14.3
A: 1/62 + 1/61 = 0.03252. B: 1/61 + 1/63 = 0.03227. C: 1/62 = 0.01613. A jeeta.
### R14.4
Dhoondna theek hai, galti aage hai. Context mein sahi chunk kis number par hai aur kitna bekaar text saath hai, prompt mein "sirf context se" likha hai ya nahi, faithfulness, chunk purana to nahi, aur golden set asli sawaal jaisa hai ya nahi. 20 kharab jawab khud padho.
### R14.5
- HyDE: sawaal badalta hai, nakli jawab ban kar.
- Decomposition: sawaal badalta hai, tukdon mein.
- Contextual retrieval: chunk badalta hai, index banate waqt.
### R14.6
```python
from collections import Counter

def har_doc_se(ids, doc, had=2, k=5):
    gina, out = Counter(), []
    for i in ids:
        if gina[doc[i]] < had:
            gina[doc[i]] += 1
            out.append(i)
    return out[:k]

doc = {1: "fees", 2: "fees", 3: "fees", 4: "bus", 5: "fees", 6: "gate"}
print(har_doc_se([1, 2, 3, 5, 4, 6], doc))
```
Pehle zyada (jaise 20) dhoondo, phir yeh chhanni, tab bhi 5 bachenge.
### R14.7
Pehla sawaal: kya yeh number rakhne ki zaroorat aur ijaazat hai? Nahi to rakho hi mat. Haan to: 12 ank, check digit ka hisaab, naam dusre kaagaz se milao, user ko dikha kar pakka karao, chhupa kar (encrypt) rakho, log mein kabhi nahi.
### R14.8
VAD ki chup wala samay (`chup_ms`) badhao. Nuksaan: har jawab utna hi der se shuru hoga. Beech ka raasta: vaakya poora laga ya nahi yeh bhi dekho, sirf chup nahi.
### P14
```python file=saathi.py
import re
from khoj_kit import BM25, Vec, kram, maxsim, rrf

POLICY = {
    "transport": (["sab"], """# Cycles
Cycles can enter after 7 am from gate 2. Helmets are a must.
# School bus
The bus leaves at 7:15 am. The bus pass costs 900 rupees a month."""),
    "library": (["sab"], """# Borrowing
A student can keep two books for two weeks.
# Late books
The fine is two rupees per day. Lost books must be paid for."""),
    "salary": (["hr"], """# Pay
A teacher starts at 40000 rupees a month. Pay day is the 1st.""")}

def chunks():
    out = []
    for doc, (dal, text) in POLICY.items():
        for n, hissa in enumerate(re.split(r"^# ", text, flags=re.M)[1:]):
            head, body = hissa.split("\n", 1)
            out.append({"id": f"{doc}#{n}", "dal": dal,
                        "text": f"{doc}, {head}. {body.strip()}"})
    return out

class Saathi:
    def __init__(self, dal, had=0.6):
        self.c = [x for x in chunks() if set(x["dal"]) & set(dal)]
        docs = [x["text"] for x in self.c]    # ijaazat pehle lagi
        self.docs, self.had = docs, had
        self.bm, self.vec = BM25(docs), Vec(docs)

    def bm25(self, q):
        return kram(self.bm.score(q), 3)

    def vector(self, q):
        return kram(self.vec.score(q), 3)

    def rerank(self, q):
        ids = rrf(kram(self.bm.score(q)), kram(self.vec.score(q)))
        return sorted(ids, key=lambda i: -maxsim(q, self.docs[i]))[:3]

    def khojo(self, q, tareeka="rerank"):
        if self.vec.score(q).max() < self.had:
            return []
        return [self.c[i] for i in getattr(self, tareeka)(q)]

def nakli_llm(q, mile):
    """Asli LLM ki jagah: sabse milta vaakya, source ke saath."""
    v = [(maxsim(q, s), s, m["id"]) for m in mile for s in
         re.split(r"(?<=\.)\s+", m["text"].split(". ", 1)[1])]
    _, s, src = max(v)
    return f"{s} [{src}]"

def jawab(saathi, q, llm=nakli_llm):
    mile = saathi.khojo(q)
    if not mile:
        return "Mujhe pakka nahi mila.", True
    j = llm(q, mile)
    src = re.findall(r"\[([\w#]+)\]", j)
    ok = bool(src) and set(src) <= {m["id"] for m in mile}
    return (j if ok else "Mujhe pakka nahi mila."), ok
```

```python
from saathi import Saathi, jawab

aman = Saathi(["sab"])
for q in ("When can I bring my cycle inside?",
          "What is the salary of a teacher?"):
    print(f"Aman: {q}\n  {jawab(aman, q)[0]}")
print("HR:", jawab(Saathi(["hr"]), "What is the salary of a teacher?")[0])
print("jhootha source:", jawab(aman, "What does the bus pass cost?",
                               lambda q, m: "Free hai [bus#9]"))

GOLDEN = [("bus pass price", "transport#1"),
          ("When does the bus go?", "transport#1"),
          ("Can I ride my bicycle to school?", "transport#0"),
          ("do I need a helmet", "transport#0"),
          ("How many books can I take home?", "library#0"),
          ("penalty for returning a book late", "library#1"),
          ("I lost a library book", "library#1"),
          ("Who won the cricket world cup?", None),
          ("How do I cook rice?", None)]
hai = [(q, s) for q, s in GOLDEN if s]
print("--- report ---")
for t in ("bm25", "vector", "rerank"):
    rank = []
    for q, s in hai:
        ids = [m["id"] for m in aman.khojo(q, t)]
        rank.append(ids.index(s) + 1 if s in ids else 0)
    print(f"{t:<8} hit@3 {sum(r > 0 for r in rank) / len(hai):>4.0%}  "
          f"mrr {sum(1 / r for r in rank if r) / len(hai):.2f}")
    for (q, _), r in zip(hai, rank):
        if r != 1:
            print("         pehla nahi:", q)
nahi = [q for q, s in GOLDEN if not s]
print("sahi mana kiya:", sum(not aman.khojo(q) for q in nahi), "/",
      len(nahi))
print("citations sahi:", sum(jawab(aman, q)[1] for q, _ in hai), "/",
      len(hai))
```
"pehla nahi" wali list hi agla kaam batati hai. Yahan akela vector sabse aage nikla aur rerank ek sawaal par peeche raha. 6 chunks par aisa ho sakta hai, isliye bade golden set par naap kar hi chuno. "citations sahi" sirf yeh batata hai ki source sach mein mila tha, jawab us source se nikla ya nahi yeh faithfulness judge ka kaam hai (Chapter 82). Aman ko teacher ki salary isliye nahi mili kyunki woh chunk uske index mein tha hi nahi. `jhootha source` wali line dikhati hai ki model galat source bana de to jawab user tak nahi jaata.

Yahan golden set aur `had` dono isi chhote data par chune gaye hain. Asli kaam mein had ek set par chuno, aur aakhri number **alag** set par batao.
