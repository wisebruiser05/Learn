# Part 8: System design aur final

## 39. System design ke tukde: ek chai ki tapri se sau

### Kahani
Ramu ki tapri chal nikli. Pehle bada bhagona liya. Phir usse bada bhagona milta hi nahi tha, to **doosri tapri** kholi. Ab grahak kahan jaye, yeh batane wala chahiye. Udhaar ki diary dono jagah alag ho gayi, jhagda hua, to diary ek jagah rakhi. Phir diary wale munshi par line lag gayi, to uski copy banayi. Har ilaaj ne nayi dikkat di. System design bas yahi hai: agli dikkat kaunsi hogi, yeh pehle dekh lena.

### Matlab kya hai
| Tukda | Kya hai | Kab | Nayi dikkat |
|---|---|---|---|
| **Scale up** | bada server | sabse pehle, sabse aasaan | ek had, aur ek hi server |
| **Scale out** | zyada server | had aa gayi, ya ek girne ka dar | app **stateless** honi chahiye |
| **Load balancer** | request baantne wala | 2+ server | khud bhi na gire |
| **CDN** | duniya bhar mein copy | static, public | purani copy |
| **Cache** | tez copy | padhna bahut | Chapter 26 ki bimariyan |
| **Read replica** | database ki padhne wali copy | padhna > likhna | thodi purani |
| **Sharding** | data kai database mein baanto | likhna/size ek mein na samaye | shard ke paar join nahi |
| **Queue** | baad mein karo | bhaari kaam, bheed | dohraav, der |

- **Stateless** = server apne andar kuch yaad na rakhe. Session Redis mein, file S3 mein, data database mein. Tab koi bhi server koi bhi request le sakta hai, aur koi bhi mar sakta hai.
- **Consistency** = likhne ke baad har koi naya hi dekhe. **Strong** = turant. **Eventual** = thodi der mein.
- **CAP** = network do tukdon mein toot jaye (**P**) to ek chuno: sahi jawab (**C**, warna error) ya har haal mein jawab (**A**, chahe purana). Network theek ho to dono milte hain. Tab asli chunaav der aur sahi hone ke beech hai.
- **SPOF** (single point of failure) = woh ek cheez jiske girne se sab band.

### Code
**Kis server ko bhejein?** 3 server, unme se ek dheema:

```python file=baanto.py
import heapq, random

def chalao(chuno, rps=60, second=60, dheema=4, seed=2):
    rng = random.Random(seed)
    kaam = [0.04, 0.04, 0.04 * dheema]          # teesra dheema hai
    khaali, andar = [0.0] * 3, [[], [], []]
    t, der, i = 0.0, [], 0
    while t < second:
        t += rng.expovariate(rps)
        for h in andar:
            while h and h[0] <= t:
                heapq.heappop(h)
        s = chuno(i, [len(h) for h in andar], rng)
        i += 1
        ant = max(t, khaali[s]) + kaam[s]
        khaali[s] = ant
        heapq.heappush(andar[s], ant)
        der.append(ant - t)
    der.sort()
    return der[int(.5 * len(der))] * 1000, der[int(.95 * len(der))] * 1000

def bari_bari(i, line, rng):
    return i % 3

def sabse_khaali(i, line, rng):
    return line.index(min(line))

def do_mein_se(i, line, rng):
    a, b = rng.sample(range(3), 2)
    return a if line[a] <= line[b] else b
```

```python
from baanto import bari_bari, chalao, do_mein_se, sabse_khaali

for f in (bari_bari, sabse_khaali, do_mein_se):
    p50, p95 = chalao(f, rps=40)
    print(f"{f.__name__:<13} p50 {p50:>5.0f} ms   p95 {p95:>6.0f} ms")
```

**Sharding.** Kaunsa user kis database mein? `hash % n` seedha hai, par ek naya shard joda to? **Consistent hashing** mein sab ek gol chakkar par baithte hain:

```python file=chakkar.py
import bisect, hashlib

def h(x):
    return int.from_bytes(hashlib.sha256(x.encode()).digest()[:8])

class Chakkar:
    def __init__(self, shards, copy=100):
        self.gol = sorted((h(f"{s}#{i}"), s)
                          for s in shards for i in range(copy))
        self.jagah = [k for k, _ in self.gol]

    def kahan(self, chaabi):
        i = bisect.bisect(self.jagah, h(chaabi)) % len(self.gol)
        return self.gol[i][1]
```

```python
from collections import Counter
from chakkar import Chakkar, h

users = [f"user:{i}" for i in range(10_000)]
hile = sum(h(u) % 4 != h(u) % 5 for u in users)
print(f"hash % n   : 4 se 5 shard, {hile / 100:.0f}% log hile")

a, b = Chakkar(["d1", "d2", "d3", "d4"]), \
    Chakkar(["d1", "d2", "d3", "d4", "d5"])
print(f"gol chakkar: "
      f"{sum(a.kahan(u) != b.kahan(u) for u in users) / 100:.0f}% log hile")
print("baantwara  :", dict(sorted(Counter(map(b.kahan, users)).items())))
```

**Read replica ka dhokha**, aur ilaaj:

```python
class DB:
    def __init__(self):
        self.primary, self.replica, self.line = {}, {}, []

    def likho(self, k, v):
        self.primary[k] = v
        self.line.append((k, v))            # replica ko baad mein

    def copy_pahunchi(self):
        for k, v in self.line:
            self.replica[k] = v
        self.line.clear()

class App:
    """Jisne abhi likha, use kuch der primary se hi padhao."""
    def __init__(self, db, pakka=5):
        self.db, self.pakka, self.likha_kab, self.abhi = db, pakka, {}, 0

    def naam_badlo(self, user, naam):
        self.db.likho(user, naam)
        self.likha_kab[user] = self.abhi

    def padho(self, dekhne_wala, user):
        taaza = self.abhi - self.likha_kab.get(dekhne_wala, -99) \
            < self.pakka
        jagah = self.db.primary if taaza else self.db.replica
        return jagah.get(user, "(purana)")

app = App(DB())
app.naam_badlo("riya", "Riya Sharma")
print("replica se seedha:", app.db.replica.get("riya", "(purana)"))
print("riya khud ko dekhe:", app.padho("riya", "riya"))
print("aman riya ko dekhe:", app.padho("aman", "riya"))
app.db.copy_pahunchi()
print("thodi der baad aman:", app.padho("aman", "riya"))
```

**CAP** ko haath se chhuo. 3 copy hain. Likhne ke liye `W`, padhne ke liye `R` copy ka haan chahiye:

```python
class Teen:
    def __init__(self, W, R):
        self.W, self.R = W, R
        self.copy = [(0, "purana")] * 3          # (version, value)

    def likho(self, v, dikhte):
        if len(dikhte) < self.W:
            return "ERROR"
        naya = max(self.copy[i][0] for i in dikhte) + 1
        for i in dikhte:
            self.copy[i] = (naya, v)
        return "ok"

    def padho(self, dikhte):
        if len(dikhte) < self.R:
            return "ERROR"
        return max(self.copy[i] for i in dikhte)[1]

for naam, W, R in (("sahi pehle (CP)", 2, 2), ("jawab pehle (AP)", 1, 1)):
    t = Teen(W, R)
    # network toota: ek taraf {0}, doosri taraf {1, 2}
    print(f"{naam}: badi taraf likho {t.likho('naya', [1, 2])},"
          f" akela padhe -> {t.padho([0])},"
          f" akela likhe -> {t.likho('kuch aur', [0])}")
```

### Line by line
- Bari-bari (**round robin**) ne dheeme server ko bhi teesra hissa diya. Uski line kabhi khatam hi nahi hui: p95 57 second, jabki p50 bilkul theek dikhta hai. Sabse khaali (**least connections**) ne use kam bheja. "Do mein se kam wala" (**power of two choices**) thoda peeche raha par bachav wahi, aur sab server ka haal pata rakhne ki zaroorat nahi: isliye bade system ise pasand karte hain.
- `hash % n` mein ek shard jodne par 80% data hilana pada. Chakkar mein lagbhag 20%, yaani sirf naye ka hissa. `copy=100` (**virtual nodes**) se baantwara lagbhag barabar.
- Riya ko apna naam turant dikha, Aman ko thodi der purana. Isko **read your own writes** kehte hain. Aman ko farak nahi padta, Riya ko padta: "maine badla tha na!"
- CP: network toota to akele hisse ne ERROR diya, galat jawab nahi. AP: akele ne purana diya, aur likh bhi liya. Ab do sach hain, jodne ka niyam baad mein chahiye. `R + W > 3` ho to padhne wala hamesha naye se takrata hai.
- Bank balance: C. Like ki ginti, "online hai": A. Ek hi app mein dono ho sakte hain.

**Kis kram mein badhao?** Har kadam tabhi jab number kahe:

```text
1. ek server + managed database, backup      (yahan tak bahut apps kaafi)
2. dheemi query, index                        (Databases book)
3. static CDN par, bada server
4. app stateless, 2+ copy, load balancer
5. Redis cache, bhaari kaam queue mein
6. read replica
7. purana data alag, partition
8. sharding                                   (aakhri, wapas aana mushkil)
```

**Andaaza lagane ke number**, yaad rakhne layak: 1 din = 86,400 second, lagbhag 1 lakh. 10 lakh request/din = 12 per second average. Peak = 3 se 10 guna. Memory se padhna nanosecond mein, ek hi data center mein aana-jaana 1 ms se kam, doosre mahadweep tak 100 ms se zyada.

### Galti mat karna
- Pehle din sharding. Zyada tar company ka poora data ek achhe PostgreSQL mein aa jata hai.
- Shard ki chaabi mahine se banana: is mahine ka shard garam, baaki khaali. `user_id` jaisi barabar bantne wali chaabi lo.
- "Stateless" bol kar upload ki file server ki disk par rakhna.
- Load balancer lagaya par dono server ek hi machine ya ek hi data center mein.
- Read replica se stock ya balance padh kar faisla lena.

### Yaad rakho
Pehle naapo, phir sabse chhota agla kadam. Har tukda ek dikkat hatata hai aur ek laata hai.

### Practice
Q39.1 App server par yeh cheezein hain: login session, user ki photo, cron job, menu ka cache. Stateless banane ke liye har ek kahan jayegi?
Q39.2 `Chakkar` mein `copy=1` aur `copy=100` ka baantwara milao. Sabse bhare aur sabse khaali shard mein kitna farak?
Q39.3 C ya A chuno: (a) ticket ki aakhri seat, (b) post par likes, (c) wallet, (d) tokri, (e) "last seen".
Q39.4 `R + W > N` ko code se jaancho: N=5 mein kaunse (W, R) jodon mein padhne wala hamesha naya paata hai?
Q39.5 Ek diagram ka SPOF dhoondo: 2 load balancer, 4 app, 1 Redis (session), 1 primary + 1 replica database. Kya girne par kya hoga?

## 40. Monolith, modular monolith, microservices: ek rasoi ya dus

### Kahani
Joint family mein ek badi rasoi. Sab saath, masaala ek. Par paanch bahuein ek saath kaam karein to kohni lagti hai. Do ilaaj: ya to rasoi mein **patti laga do** "yeh hissa mithai ka, bina pooche mat chhuo", ya **har ek ki alag rasoi**. Alag rasoi mein kohni nahi lagti, par ab namak maangne ke liye darwaza khatkhatana padta hai, aur kabhi darwaza khulta hi nahi.

### Matlab kya hai
- **Monolith** = poori app ek program, ek deploy.
- **Modular monolith** = ek hi program, par andar saaf deewarein: `orders` sirf `payments` ke khule darwaze se baat kare, uski table ko na chhue.
- **Microservices** = alag-alag program, apna-apna database, network se baat.

| | Monolith | Modular monolith | Microservices |
|---|---|---|---|
| Shuru | tez | thoda soch kar | dheema |
| Deploy | sab saath | sab saath | alag-alag |
| Ek kaam do jagah ka | ek transaction | ek transaction | **saga** |
| Debug | ek log | ek log | trace chahiye |
| Kis team ke liye | 1-10 log | 5-50 | kai teams, alag raftaar |

- **API gateway** = saari service ke aage ek darwaza: login ki jaanch, had, raasta.
- **Service discovery** = "payment kahan hai abhi?" Kubernetes mein DNS naam se (Chapter 29).
- **Circuit breaker** = samne wala baar-baar fail ho to thodi der phone karna band.
- **Saga** = kai service ka kaam kadam-kadam, beech mein fail ho to pichhle kadam **ulte** karo.
- **Contract** = API ka vaada. **Versioning** = vaada bina tode badalna.

### Code
**Deewar** jo sirf kaagaz par na ho. Modular monolith mein yeh test CI mein chalta hai:

```python file=deewar.py
import ast, pathlib, sys

IJAZAT = {"orders": {"payments"}, "payments": set(), "menu": set()}

def tod(root="dukaan"):
    for f in sorted(pathlib.Path(root).rglob("*.py")):
        mera = f.relative_to(root).parts[0]
        for n in ast.walk(ast.parse(f.read_text())):
            names = [n.module] if isinstance(n, ast.ImportFrom) else \
                [a.name for a in n.names] if isinstance(n, ast.Import) \
                else []
            for m in names:
                p = (m or "").split(".")
                if p[0] != root or len(p) < 2 or p[1] == mera:
                    continue
                if p[1] not in IJAZAT[mera]:
                    yield f"{f}: {mera} ko {p[1]} ki ijazat nahi"
                elif p[2:] and p[2] != "api":
                    yield f"{f}: {p[1]} ke andar mat ghuso ({m})"

galti = list(tod())
print("\n".join(galti) or "deewarein theek")
sys.exit(bool(galti))
```

```python file=dukaan/orders/kaam.py
from dukaan.payments.api import paisa_lo
```

```python file=dukaan/payments/tables.py
from dukaan.orders import kaam
```

```python file=dukaan/orders/report.py
from dukaan.payments.tables import kaam
```

```vsh fail
python deewar.py
```

**Circuit breaker.** Teen haal: **closed** (sab theek), **open** (phone band), **half-open** (ek baar aazmao):

```python file=breaker.py
import time

class Khula(Exception):
    """Phone kiya hi nahi."""

class Breaker:
    def __init__(self, had=3, ruko=10, ghadi=time.monotonic):
        self.had, self.ruko, self.ghadi = had, ruko, ghadi
        self.fail, self.khula_kab = 0, None

    @property
    def haal(self):
        if self.khula_kab is None:
            return "closed"
        return ("half-open" if self.ghadi() - self.khula_kab >= self.ruko
                else "open")

    def bulao(self, kaam):
        if self.haal == "open":
            raise Khula
        try:
            r = kaam()
        except Exception:
            self.fail += 1
            if self.fail >= self.had or self.khula_kab is not None:
                self.khula_kab = self.ghadi()
            raise
        self.fail, self.khula_kab = 0, None
        return r
```

```python
from breaker import Breaker, Khula

t, phone = [0], []
theek_kab = 20                           # payment itne second baad theek
def payment():
    phone.append(t[0])
    if t[0] < theek_kab:
        raise TimeoutError
    return "paisa mila"

b = Breaker(ghadi=lambda: t[0])
for sec in range(0, 27, 2):
    t[0] = sec
    pehle = b.haal
    try:
        jawab = b.bulao(payment)
    except Khula:
        jawab = "turant: 'thodi der baad', phone nahi kiya"
    except TimeoutError:
        jawab = "timeout"
    print(f"{sec:>2}s {pehle:<9} {jawab}")
print("payment ko phone gaya:", len(phone), "baar, 14 mein se")
```

**Saga.** Order = stock roko, paisa lo, delivery book karo. Teen alag service, ek transaction nahi:

```python file=saga.py
class Saga:
    """(naam, karo, ulta). Fail par kiye hue kadam ulte kram mein."""
    def __init__(self, diary):
        self.diary = diary               # asli: database ki table

    def chalao(self, oid, kadam):
        ho_gaye = []
        for naam, karo, ulta in kadam:
            try:
                karo()
            except Exception as e:
                self.diary.append((oid, naam, f"fail: {e}"))
                for n, u in reversed(ho_gaye):
                    u()
                    self.diary.append((oid, n, "ulta kiya"))
                return "cancel"
            self.diary.append((oid, naam, "ok"))
            ho_gaye.append((naam, ulta))
        return "pakka"
```

```python
from saga import Saga

stock, paisa = {"dosa": 5}, {"riya": 200}

def kadam(delivery_hai):
    def stock_roko(): stock["dosa"] -= 1
    def stock_chhodo(): stock["dosa"] += 1
    def paisa_lo(): paisa["riya"] -= 80
    def paisa_wapas(): paisa["riya"] += 80
    def delivery():
        if not delivery_hai:
            raise RuntimeError("koi rider nahi")
    return [("stock", stock_roko, stock_chhodo),
            ("paisa", paisa_lo, paisa_wapas),
            ("delivery", delivery, lambda: None)]

diary = []
s = Saga(diary)
print(s.chalao("A1", kadam(True)), stock, paisa)
print(s.chalao("A2", kadam(False)), stock, paisa)
print(*diary[3:], sep="\n")
```

**API gateway**, chhota sa. Login ek jagah jaancha, raasta naam se:

```python file=gateway.py
from fastapi import FastAPI, HTTPException, Request
from fastapi.testclient import TestClient

menu, orders = FastAPI(), FastAPI()

@menu.get("/v1/menu")
def m1(): return {"dosa": 80}

@menu.get("/v2/menu")
def m2(): return {"items": [{"naam": "dosa", "rs": 80}]}

@orders.get("/v1/orders")
def o(request: Request): return {"kiske": request.headers["x-user"]}

PATA = {"menu": TestClient(menu), "orders": TestClient(orders)}
KHULA, TOKEN = {"menu"}, {"tok-riya": "riya"}          # asli: JWT
gateway = FastAPI()

@gateway.get("/{version}/{service}")
def aage(version: str, service: str, request: Request):
    if service not in PATA:
        raise HTTPException(404)
    # bahar se aaya x-user kabhi aage nahi: khud lagao
    user = TOKEN.get(request.headers.get("authorization", "")[7:])
    if user is None and service not in KHULA:
        raise HTTPException(401)
    r = PATA[service].get(f"/{version}/{service}",
                          headers={"x-user": user or ""})
    return r.json()
```

```python
from fastapi.testclient import TestClient
from gateway import gateway

c = TestClient(gateway)
for url, h in (("/v1/menu", {}), ("/v2/menu", {}),
               ("/v1/orders", {"x-user": "boss"}),
               ("/v1/orders", {"authorization": "Bearer tok-riya",
                               "x-user": "boss"})):
    r = c.get(url, headers=h)
    print(url, r.status_code, r.json())
```

### Line by line
- `orders` ka `payments.api` se lena theek, `payments.tables` se nahi. Aur `payments` ka `orders` ko bulana mana, warna gol chakkar ban jata hai. Baad mein `payments` ko alag service banana ho to bas `api` ko network par le jao.
- Breaker: 3 timeout ke baad khula. Beech mein users ko **turant** jawab mila, 30 second ki latak nahi. 10 second baad ek phone aazmaya (**half-open**), theek nahi tha to phir khula. Ant mein closed. Payment service ko saans lene ka mauka mila.
- Saga: A2 mein rider nahi mila, paisa wapas, stock wapas, ulte kram mein. "Ulta" hamesha poora wapas nahi hota: SMS wapas nahi le sakte, "maaf kijiye" wala doosra bhejte hain (**compensation**).
- Beech ke pal mein paisa kata hua dikhta hai par order pakka nahi. Isliye UI mein "process ho raha hai" dikhao. Diary database mein rakho, taaki app beech mein mare to aage se chale. Bade kaam mein Temporal ya AWS Step Functions jaise tool.
- Gateway: `x-user: boss` bahar se bheja, gateway ne maana hi nahi. Service ko gateway ke alawa koi seedha na bula sake, yeh network se pakka karo.
- `/v1` aur `/v2` saath chal rahe hain.

**Versioning ka niyam:** naya khaana jodna theek. Naam badalna, hatana, matlab badalna = naya version. Purana kab band hoga, tareekh batao, aur **naapo** kaun abhi bhi use kar raha hai. Do service ke beech ka vaada CI mein jaancho (**contract test**).

**Kab todna hai?** Yeh teen mein se kam se kam ek: (1) do teams ek doosre ka deploy rokti hain, (2) ek hissa ko bilkul alag taakat chahiye (video, ML), (3) ek hissa girne se baaki na gire. "Code ganda hai" kaaran nahi: ganda code + network = aur ganda. Todna ho to ek-ek tukda nikaalo, purana chalta rahe (**strangler fig**).

**Paanch aur naam jo design ki baat mein aate hain.**

**Event sourcing** = haal nahi, **har ghatna** likho. Bank passbook yahi hai: balance likha nahi jata, jod kar nikalta hai. **CQRS** = likhne ka raasta alag, padhne ka alag. Passbook likhne ke liye, "sabka balance" ki taiyaar table padhne ke liye:

```python
ghatna = []                                # sirf judti hai, mitti nahi

def likho(khata, kism, rs):                # LIKHNE ka raasta
    if kism == "nikala" and haal(khata) < rs:
        raise ValueError("itna paisa nahi")
    ghatna.append((khata, kism, rs))

def haal(khata, kab_tak=None):
    return sum(rs if kism == "dala" else -rs
               for k, kism, rs in ghatna[:kab_tak] if k == khata)

def table_banao():                         # PADHNE ka raasta
    return {k: haal(k) for k, _, _ in ghatna}

likho("riya", "dala", 500)
likho("aman", "dala", 100)
likho("riya", "nikala", 200)
print("abhi:", table_banao())
print("do ghatna pehle riya ke paas:", haal("riya", kab_tak=1))
try:
    likho("aman", "nikala", 999)
except ValueError as e:
    print("mana:", e, "| ghatna abhi bhi", len(ghatna))
```

Faayda: poora itihaas, "kal kya haal tha" ka jawab. Daam: purani ghatna ka roop badalna mushkil, aur padhne wali table thodi peeche rehti hai. Paisa, stock, audit mein socho. Aam CRUD app mein mat lagao.

**Bulkhead** = jahaaz ke alag-alag kamre. Ek mein paani bhara to baaki sookhe. Har bahar ki service ko apni alag had do:

```python
import asyncio

async def dukaan(alag):
    ek = asyncio.Semaphore(5)              # saanjha pool
    sms, pay = (asyncio.Semaphore(5), asyncio.Semaphore(5)) if alag \
        else (ek, ek)
    async def kaam(pool, der):
        async with pool:
            await asyncio.sleep(der)
    bhaari = [asyncio.create_task(kaam(sms, 0.5)) for _ in range(20)]
    await asyncio.sleep(0)                 # atke SMS pehle ghuse
    try:
        await asyncio.wait_for(kaam(pay, 0.01), 0.2)
        return "payment hua"
    except TimeoutError:
        return "payment bhi atka"
    finally:
        [t.cancel() for t in bhaari]

print("ek pool   :", asyncio.run(dukaan(False)))
print("alag kamre:", asyncio.run(dukaan(True)))
```

- **Orchestration** = ek manager sabko bolta hai (upar ka `Saga`). **Choreography** = koi manager nahi, har service event sun kar apna kaam karti hai. Kam judaav, par "order kahan atka?" dhoondna mushkil. 3 se zyada kadam ho to manager rakho.
- **Anti-corruption layer** = purane ajeeb system aur nayi app ke beech dubhashiya. Purane ka `CUST_NM_1` yahin `naam` ban jaye, andar na ghuse.
- **Leader election** = 5 copy chal rahi hain, par raat ka bill sirf **ek** banaye. Sab ek taala lene ki koshish karte hain, jise mila woh leader, aur woh taale ki umar badhata rehta hai. Mara to umar khatam, doosra leader. Taale ki had Chapter 25 mein padhi: kaam phir bhi idempotent rakho. Kubernetes mein iske liye `Lease` hota hai.

### Galti mat karna
- Do service, ek hi database table. Yeh microservice nahi, do program ek kohni par hain. Isko "distributed monolith" kehte hain: dono ki buraai.
- Ek request ke liye 6 service line se bulana. Har ek 99.9% to kul 99.4%, aur der sabki jod kar.
- Retry har parat mein: 3 x 3 x 3 = 27 phone, girte hue ko aur maaro. Ek hi jagah retry, backoff ke saath.
- Network call bina timeout ke. Hamesha timeout, phir retry, phir breaker.
- 4 log ki team, 12 microservice.

### Yaad rakho
Pehle ek ghar, andar saaf deewarein. Tab todo jab team ya bojh majboor kare.

### Practice
Q40.1 Batao kya loge: (a) 3 log, naya startup, (b) 60 log, 7 teams, ek deploy ki line, (c) app theek hai par video banane wala hissa server kha jata hai.
Q40.2 `Breaker` mein fallback jodo: `bulao(kaam, warna=...)`. Open ya fail dono mein `warna` ka jawab aaye.
Q40.3 `Saga` mein agar `paisa_wapas` khud fail ho jaye? `ulta` ko 3 baar aazmane wala banao, phir bhi na ho to "insaan dekhe" likho.
Q40.4 `/v1/menu` ko band karna hai. Kram se kadam likho.
Q40.5 5 service line se, har ek 99.95%. Kul kitna? Ek ko queue ke peeche daal do to kya badlega?

## 41. Doosre zaroori tech: mistri ka jhola

### Kahani
Mistri ke jhole mein 30 auzaar hain, roz 5 use hote hain. Achha mistri woh nahi jo har kaam mein sab nikaale. Achha woh hai jo dekhte hi bole "yahan pechkas nahi, plaas lagega". Is chapter mein har auzaar ka ek line ka jawab: **kab**.

### Matlab kya hai
| Tech | Ek line | Kab | Kab nahi |
|---|---|---|---|
| **Elasticsearch / OpenSearch** | shabd dhoondne ki machine | search box, spelling ki galti, log search | sach ka ghar mat banao, database se bharo |
| **Object storage** (S3 style) | asimit files, chaabi se | photo, video, backup | baar-baar badalne wali chhoti cheez |
| **gRPC** | service ke beech tez, pakke type ka phone | andar ki service, streaming | seedha browser se |
| **GraphQL** | client khud bole kya chahiye | kai tarah ke screen, kai source | seedhi CRUD API |
| **WebSocket** | dono taraf khula raasta | chat, live score, game | bas server se client: SSE kaafi |
| **Serverless** | code do, server unka | kabhi-kabhi, ya achanak bheed | lamba kaam, lagataar bhaari bojh |
| **Edge** | code CDN ke sheher mein | redirect, login jaanch, A/B | database door hai to faayda nahi |
| **Service mesh** | service ke beech ka mTLS, retry, naap, bina code badle | dasiyon service | 5 service |
| **Feature flag tool** | deploy alag, chalu karna alag | dheere-dheere kholna, turant band | hamesha ke liye config |

Kuch naam aur licence, jo badalte rehte hain:

- **Elasticsearch** ka khula hissa teen licence mein se kisi par: AGPLv3, SSPL, ya Elastic License. **OpenSearch** usi se nikla, Apache 2.0, Linux Foundation mein.
- **MinIO** apne S3 jaisa store ke liye mashhoor tha. Uska community repo April 2026 mein **archive** ho gaya. Purani tutorial dekho to yaad rakhna.
- **Service mesh**: Istio aur Linkerd. Istio mein ab **ambient** mode bhi hai, jisme har pod ke saath alag proxy (sidecar) nahi chahiye.
- **OpenFeature** = flag ke liye khula tareeka, taaki tool badle to code na badle.

### Code
**Search kaise hota hai?** Kitaab ke peeche ki index ki tarah: shabd se panna. Isko **inverted index** kehte hain. Chhota sa:

```python file=khoj.py
import math, re
from collections import Counter, defaultdict

def shabd(text):
    return [w.rstrip("s") for w in re.findall(r"[a-z]+", text.lower())]

class Khoj:
    def __init__(self, docs):
        self.docs, self.index = docs, defaultdict(dict)
        for i, d in enumerate(docs):
            for w, n in Counter(shabd(d)).items():
                self.index[w][i] = n              # shabd -> {panna: ginti}
        self.lambai = [len(shabd(d)) for d in docs]
        self.avg = sum(self.lambai) / len(docs)

    def dhoondo(self, q):
        """BM25: kam milne wala shabd bhaari, lamba panna halka."""
        score = Counter()
        for w in shabd(q):
            mila = self.index.get(w, {})
            idf = math.log(1 + (len(self.docs) - len(mila) + 0.5)
                           / (len(mila) + 0.5))
            for i, n in mila.items():
                k = 1.2 * (0.25 + 0.75 * self.lambai[i] / self.avg)
                score[i] += idf * n * 2.2 / (n + k)
        return [(round(s, 2), self.docs[i])
                for i, s in score.most_common(3)]
```

```python
from khoj import Khoj

k = Khoj(["Masala dosa with chutney", "Plain dosa",
          "Chutney sandwich", "Masala tea", "Masala oats bowl"])
print("index ka tukda:", dict(k.index["dosa"]), dict(k.index["masala"]))
for q in ("masala dosas", "chutney", "pizza"):
    print(f"{q}: {k.dhoondo(q)}")
```

**GraphQL**, asli `graphql-core` se. Client ne sirf do khaane maange:

```python
from graphql import build_schema, graphql_sync

schema = build_schema("""
type Dish { naam: String!  rs: Int!  recipe: String }
type Query { menu(sasta: Int): [Dish!]! }
""")
MENU = [{"naam": "dosa", "rs": 80, "recipe": "lambi kahani"},
        {"naam": "chai", "rs": 20, "recipe": "ubaalo"}]
root = {"menu": lambda info, sasta=10**6:
        [d for d in MENU if d["rs"] <= sasta]}

print(graphql_sync(schema, "{ menu(sasta: 50) { naam rs } }", root).data)
r = graphql_sync(schema, "{ menu { naam daam } }", root)
print(r.errors[0].message)
```

**gRPC** mein pehle vaada likhte hain, code usse khud banta hai. **Sirf dikhaya hai:**

```text file=menu.proto
syntax = "proto3";
package dukaan.v1;

service Menu {
  rpc Lao (MenuReq) returns (Dish);
  rpc Dekhte_raho (MenuReq) returns (stream Dish);   // badlaav aate rahein
}
message MenuReq { string naam = 1; }
message Dish    { string naam = 1; int32 rs = 2; }   // number mat badlo
```

**WebSocket**, sach mein. Ek ne bola, sabne suna:

```python app
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI()
kamra: set[WebSocket] = set()

@app.websocket("/chat/{naam}")
async def chat(ws: WebSocket, naam: str):
    await ws.accept()
    kamra.add(ws)
    try:
        while True:
            baat = await ws.receive_text()
            for w in list(kamra):
                await w.send_json({"kaun": naam, "baat": baat[:200]})
    except WebSocketDisconnect:
        pass
    finally:
        kamra.discard(ws)
```

```python
from fastapi.testclient import TestClient
from main import app, kamra

c = TestClient(app)
with c.websocket_connect("/chat/riya") as riya, \
        c.websocket_connect("/chat/aman") as aman:
    riya.send_text("chai?")
    print("riya:", riya.receive_json(), "| aman:", aman.receive_json())
print("sab gaye:", len(kamra))
```

**Feature flag.** 10% ko naya checkout. Wahi user hamesha wahi dekhe:

```python file=flag.py
import hashlib

FLAGS = {"naya-checkout": {"on": True, "percent": 10,
                           "hamesha": {"riya"}}}

def khula(flag, user, flags=FLAGS):
    f = flags.get(flag)
    if not f or not f["on"]:                   # naam galat: band maano
        return False
    if user in f["hamesha"]:
        return True
    h = hashlib.sha256(f"{flag}:{user}".encode()).digest()
    return int.from_bytes(h[:4]) % 100 < f["percent"]
```

```python
from flag import FLAGS, khula

users = [f"u{i}" for i in range(10_000)]
pehle = {u for u in users if khula("naya-checkout", u)}
FLAGS["naya-checkout"]["percent"] = 30
baad = {u for u in users if khula("naya-checkout", u)}
print("10% par:", len(pehle), "| 30% par:", len(baad))
print("pehle wale sab abhi bhi andar:", pehle <= baad)
FLAGS["naya-checkout"]["on"] = False
print("gadbad, band kiya:", khula("naya-checkout", "riya"))
print("naam galat likha:", khula("naya-chekout", "riya"))
```

### Line by line
- `masala dosas` mein "Masala dosa..." upar, kyunki dono shabd mile. `dosas` ka `s` hataya (**stemming**, asli wala zyada samajhdaar). `pizza` par khaali list. Elasticsearch bhi andar se yahi BM25 formula chalata hai, bas crore page par.
- Pehle PostgreSQL ka full text search aazmao (Databases book). Woh kaafi na ho tab alag search server, aur use outbox/queue se bharo. Search ka index khoye to dobara bana sako, isliye sach database mein.
- GraphQL ne `recipe` bheja hi nahi. `daam` naam ka khaana nahi tha, to chalne se pehle error. Khatra: koi andar ke andar ke andar maang kar server gira sakta hai. Gehrai aur kharche ki had lagao. Aur N+1 yahan bhi.
- `.proto` mein `= 1`, `= 2` khaane ka asli naam hai. Purane number kabhi dobara use mat karo.
- WebSocket ka `kamra` ek process ki memory mein hai. Do server hue to Riya aur Aman alag kamre mein. Ilaaj: beech mein Redis pub/sub (Q41.3).
- Flag: percent badhane par purane log bahar nahi hue. `hash` mein flag ka naam bhi daala, warna har feature ke pehle 10% hamesha wahi bechare log hote. Anjaan naam = band.

**Flag ki safai:** har flag par maalik aur hatane ki tareekh. 200 purane flag wala code koi nahi samajh sakta.

**Buildpack, PaaS?** Render, Railway, Fly.io, Cloud Run jaisi jagah par `git push` se app live. Chhoti team ka sabse sasta DevOps engineer. Mahine ka bill aur bandhan (lock-in) dekh kar lo.

### Galti mat karna
- Naya tech isliye lena ki resume mein achha lagega. Har naya auzaar = upgrade, backup, alarm, aur ek banda jo raat 3 baje use jaanta ho.
- Elasticsearch ko akela database bana lena.
- WebSocket lagana jab har 30 second ka `GET` kaafi tha.
- Serverless function se seedhe PostgreSQL par 1000 connection. Beech mein pooler.
- Flag ke dono raaste test na karna.

### Yaad rakho
Auzaar baad mein, dikkat pehle. Har naye auzaar ke saath poochho: raat 3 baje ise kaun uthayega?

### Practice
Q41.1 Har kaam ke liye tech chuno, ek line kyun: (a) cricket score 1 lakh logon ko, (b) photo upload, (c) product search "samsng", (d) 6 andar ki service ek doosre se, (e) saal mein ek baar 2 ghante ki bheed.
Q41.2 `Khoj` mein spelling ki galti sambhalo: shabd index mein na mile to `difflib.get_close_matches` se paas wala lo.
Q41.3 WebSocket chat ko do server par chalana hai. Redis pub/sub se kaise? Bina framework ke, do "server" class se dikhao.
Q41.4 Flag mein `desh` ka niyam jodo: sirf India ke 50%. Bahar wale ko hamesha band.
Q41.5 Boss: "GraphQL le lein? Sab le rahe hain." Tumhari app: 1 web app, 12 seedhe endpoint. Jawab likho.

## 42. Do design poore karo: naksha pehle, eent baad mein

### Kahani
Mistri se kaho "ghar bana do" aur woh turant eent lagane lage to bhaag jao. Achha mistri pehle poochhega: kitne log rahenge, zameen kitni, paani kahan se, baadh aati hai? Phir naksha. Phir bolega "chhat yahan kamzor hogi, is wajah se yeh kiya". System design ka interview aur asli kaam, dono mein yahi kram hai.

### Matlab kya hai
Har design ke **6 kadam**:

1. **Zaroorat**: kya karna hai, kya **nahi** karna. Do-teen sawaal poochho.
2. **Andaaza** (estimates): kitni request, kitna data, padhna-likhna kitna.
3. **API aur data**: raaste, tables, chaabi.
4. **Seedha design**: sabse chhota jo chale.
5. **Kahan tootega** (**failure modes**): ek-ek dibba gira kar dekho.
6. **Badhao**: sirf jahan andaaza kahe.

Yahan do design hain: **URL shortener** aur **chat + notification**.

### Code
**Design 1: URL shortener.** Lamba link do, `dkn.example/aB3x` milega. Zaroorat: chhota banao, kholne par bhej do, click gino. Nahi: login, edit.

Andaaza, hamesha haath se pehle:

```python
naye_mahine = 10_000_000            # 1 crore naye link
padhna = 100                        # har link 100 baar khula
sec = 30 * 86400
likhna_rps = naye_mahine / sec
print(f"likhna {likhna_rps:.0f}/s, padhna {likhna_rps * padhna:.0f}/s,"
      f" peak (x5) {likhna_rps * padhna * 5:.0f}/s")
rows = naye_mahine * 12 * 5
print(f"5 saal: {rows / 1e7:.0f} crore link,"
      f" {rows * 500 / 1e12:.1f} TB (500 byte har ek)")
for n in (6, 7):
    print(f"{n} akshar: {62 ** n / 1e7:,.0f} crore naam")
garam = naye_mahine * 0.2 * 500 / 1e9
print(f"is mahine ke garam 20%: {garam:.0f} GB cache")
```

7 akshar kaafi. Padhna likhne ka 100 guna, to **cache** chahiye. Ab code, asli PostgreSQL aur Redis ke saath:

```redis start
```

```python file=chhota.py
import os, re, secrets
from urllib.parse import urlsplit
import psycopg
import redis

AKSHAR = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
db = psycopg.connect(os.environ["DATABASE_URL"], autocommit=True)
db.execute("""CREATE TABLE IF NOT EXISTS links (
    code text PRIMARY KEY, url text NOT NULL,
    bana timestamptz NOT NULL DEFAULT now())""")
ginti = {"db": 0}

def naam(n=7):
    return "".join(secrets.choice(AKSHAR) for _ in range(n))

def banao(url: str, naam_do=naam) -> str:
    u = urlsplit(url)
    if u.scheme not in ("http", "https") or not u.hostname \
            or len(url) > 2000:
        raise ValueError("link theek nahi")
    for _ in range(5):                       # takraaye to naya naam
        code = naam_do()
        c = db.execute("INSERT INTO links (code, url) VALUES (%s, %s)"
                       " ON CONFLICT DO NOTHING", (code, url))
        if c.rowcount:
            return code
    raise RuntimeError("naam nahi mila")

def kholo(code: str) -> str | None:
    if not re.fullmatch(r"[0-9A-Za-z]{4,10}", code):
        return None                          # database tak mat jao
    if (v := r.get(f"l:{code}")) is None:
        ginti["db"] += 1
        row = db.execute("SELECT url FROM links WHERE code = %s",
                         (code,)).fetchone()
        v = row[0] if row else ""
        r.set(f"l:{code}", v, ex=3600 if v else 30)
    if v:
        r.xadd("clicks", {"code": code}, maxlen=100_000, approximate=True)
    return v or None
```

```python
from chhota import banao, ginti, kholo, r

code = banao("https://dukaan.example/menu?dish=dosa")
print("lambai:", len(code), "|", kholo(code))
for _ in range(99):
    kholo(code)
print("100 baar khola, database gaye:", ginti["db"])
print("nahi hai:", kholo("abcd123"), kholo("abcd123"),
      "| database gaye:", ginti["db"])

naam = iter([code, code, "naya123"])
print("takraav ke baad:", banao("https://a.example", lambda: next(naam)))
try:
    banao("javascript:alert(1)")
except ValueError as e:
    print("mana:", e)
print("clicks queue mein:", r.xlen("clicks"))
```

```text
           +------+   hit    302
user --->  | CDN/ | ------------------> asli site
           | LB   |
           +--+---+
              v
         app (stateless, 3+) --> Redis --> PostgreSQL (primary)
              |                              |
              v                              +--> replica (padhna)
         clicks stream --> worker --> roz ki ginti ki table
```

**Failure modes:**

| Gira | Kya hoga | Ilaaj |
|---|---|---|
| Redis | sab database par, 100 guna bojh | had lagao, app mein chhoti cache, replica |
| primary database | naye link band, **purane khulte rahein** | cache + replica se padho |
| click worker | link chalte rahein, ginti der se | stream mein jama, maxlen dekho |
| ek link viral | hot key | app memory mein 1 second (Chapter 26) |
| koi gande link banaye | tumhara naam badnaam | rate limit, link ki jaanch, band karne ka button |

**Design 2: chat + notification.** Zaroorat: 1-1 aur group chat (500 tak), offline ho to push notification, kram sahi, khoye nahi. Nahi: video call.

```python
users, msg_din, log_saath = 1_000_000, 40, 0.10
rps = users * msg_din / 86400
print(f"message {rps:.0f}/s, peak (x4) {rps * 4:.0f}/s")
juda = int(users * log_saath)
print(f"khule WebSocket {juda:,}, 50,000 har server: {juda // 50_000 + 1}"
      " server (ek extra)")
print(f"data {users * msg_din * 200 / 1e9:.0f} GB har din (200 byte)")
print("group 500 mein 1 message =", 499, "delivery")
```

Sabse mushkil teen baatein: **kram**, **dohraav**, aur **offline**. Chhota roop:

```python file=chat.py
from collections import defaultdict

class ChatDB:
    """Asli: PRIMARY KEY (chat_id, seq), UNIQUE (chat_id, client_id)."""
    def __init__(self):
        self.log = defaultdict(list)
        self.dekha = {}

    def rakho(self, chat, kaun, client_id, baat):
        if (chat, client_id) in self.dekha:
            return self.dekha[chat, client_id], False
        seq = len(self.log[chat]) + 1            # kram server deta hai
        m = {"seq": seq, "kaun": kaun, "baat": baat}
        self.log[chat].append(m)
        self.dekha[chat, client_id] = m
        return m, True

class Chat:
    def __init__(self):
        self.db, self.members = ChatDB(), {}
        self.online = {}                          # user -> phone ka dabba
        self.push = []

    def bhejo(self, chat, kaun, client_id, baat):
        m, naya = self.db.rakho(chat, kaun, client_id, baat)  # pehle save
        if naya:
            for u in self.members[chat] - {kaun}:
                if u in self.online:
                    self.online[u].append((chat, m))
                else:
                    self.push.append((u, f"{kaun}: {baat[:20]}"))
        return m["seq"]                           # sender ko ek tick

    def judo(self, user, aakhri_seq):
        """Wapas aaya: jo chhoota woh do, phir live."""
        self.online[user] = []
        return {c: [m["baat"] for m in self.db.log[c][seq:]]
                for c, seq in aakhri_seq.items()}
```

```python
from chat import Chat

c = Chat()
c.members["ghar"] = {"riya", "aman", "dadi"}
c.judo("riya", {}); c.judo("aman", {})

print("seq:", c.bhejo("ghar", "riya", "r-1", "khana ban gaya"),
      c.bhejo("ghar", "riya", "r-1", "khana ban gaya"),   # net atka, phir
      c.bhejo("ghar", "aman", "a-1", "aa raha hoon"))
print("aman ko live:", [m["baat"] for _, m in c.online["aman"]])
print("dadi ko push:", [b for u, b in c.push if u == "dadi"])
print("dadi ne phone khola:", c.judo("dadi", {"ghar": 0}))
print("sirf 1 dekha tha:", c.judo("aman", {"ghar": 1}))
```

```text
phone ==WebSocket==> chat server 1 --+           +--> PostgreSQL / Cassandra
phone ==WebSocket==> chat server 2 --+-- save ---+    (chat_id, seq)
        ^                            |
        |                            v
        +-- Redis: "aman server 2 par" + pub/sub
                                     |
                              offline? queue --> push worker --> APNs / FCM
```

### Line by line
- Shortener: 100 baar khola, database 1 baar. "Nahi hai" bhi 30 second yaad rakha. Ajeeb code database tak gaya hi nahi.
- Code **random** hai, `1, 2, 3` ka base62 nahi. Warna koi `aaab`, `aaac` karke sabke link padh leta. Takraav `ON CONFLICT` ne pakda.
- 301 ya 302? 301 ko browser yaad rakh leta hai: tez, par click ginti gayi aur link band karna mushkil. Hum **302** lenge.
- Click ki ginti queue mein: ginti fail ho to bhi link khule. User ka raasta hamesha chhota rakho.
- Chat: `r-1` do baar aaya (net atka tha), seq wahi 1, sirf ek message. **client_id** phone banata hai.
- `seq` server deta hai. Phone ki ghadi par kram mat rakho, galat hoti hai.
- Pehle **save, phir bhejo**. Ulta kiya aur server gira to Aman ne padha par itihaas mein hai hi nahi.
- Dadi wapas aayi to "mera aakhri 0 hai" bola aur sab mila. Isliye live wala kho bhi jaye to `seq` ke gap se pata chalega.
- 500 ka group: 1 likhna, 499 bhejna (**fan-out**). Lakh wale channel mein har ek ko bhejna mushkil, wahan log khud aakar padhein (**fan-out on read**).

**Interview mein** 45 minute: 5 zaroorat, 5 andaaza, 10 API aur data, 10 design, 10 kahan tootega, 5 kya chhoda. Zor se socho. "Yahan do raaste hain, main yeh lunga kyunki..." yahi sunna chahte hain. Galat andaaza chalega, andaaza na lagana nahi.

**"Paas ka driver dhoondo" wala sawaal** (Uber, Zomato). Har driver se doori naapna = lakhon hisaab. Ilaaj: naksha ko khaanon mein baanto aur har khaane ko naam do. **Geohash** mein paas ki jagah ka naam **ek jaisa shuru** hota hai, isliye aam index hi kaam aa jata hai. **Quadtree** bheed wale khaane ko aur chaar mein todta hai.

```python
AKSHAR = "0123456789bcdefghjkmnpqrstuvwxyz"

def geohash(lat, lon, lamba=6):
    had = [[-180.0, 180.0], [-90.0, 90.0]]
    bits = 0
    for i in range(lamba * 5):
        h, x = had[i % 2], (lon, lat)[i % 2]     # baari-baari
        beech = sum(h) / 2
        bits = bits * 2 + (x >= beech)
        h[x < beech] = beech
    return "".join(AKSHAR[bits >> 5 * k & 31]
                   for k in reversed(range(lamba)))

for naam, lat, lon in [("Riya ", 26.9124, 75.7873),
                       ("Aman ", 26.9130, 75.7900),
                       ("Dilli", 28.6139, 77.2090)]:
    print(naam, geohash(lat, lon))
```

Ek jaal: do log line ke aar-paar khade hon to paas hokar bhi naam alag. Isliye apna khaana **aur 8 padosi** dekho. Redis ka Geo (Chapter 25) aur PostGIS yeh khud karte hain.

### Galti mat karna
- Bina zaroorat poochhe Kafka, Kubernetes, sharding bana dena. 12 request per second ke liye nahi chahiye.
- Sirf sab theek chalne wala raasta banana. "Yeh gira to?" har dibbe par poochho.
- Exactly-once bolna. "At-least-once + dohraav ki pehchaan" bolo.
- Notification seedha request ke andar bhejna. Google/Apple dheeme hue to chat dheemi.
- Purana data hamesha garam jagah rakhna. 90 din baad sasti jagah.

### Yaad rakho
Zaroorat, andaaza, API, seedha design, kahan tootega, phir badhao. Isi kram mein.

### Practice
Q42.1 Shortener mein "24 ghante baad link band" jodo. Database, cache aur jawab (404 ya 410?) mein kya badlega?
Q42.2 Andaaza lagao: photo app, 20 lakh users, 2 photo/din, 2 MB har photo, har photo 50 baar dekhi. Per second upload, dikhana, aur saal ka data?
Q42.3 Chat mein "blue tick" (padh liya) jodo. Har message ke har user ki row banaoge ya kuch chhota?
Q42.4 Notification system: 10 lakh logon ko "sale shuru" 10 minute mein bhejna hai, provider har second 2000 leta hai. Hoga? Kya karoge?
Q42.5 BookMyShow jaisa seat booking: 6 kadam ka chhota design likho. Sabse zaroori: do log ek seat na lein.

## 43. Naukri ke pehle 90 din: naye school ka pehla mahina

### Kahani
Aman naye school mein aaya. Pehle din usne principal ko nahi bataya ki timetable galat hai. Pehle dekha: ghanti kab bajti hai, paani kahan hai, kaunse sir se darna hai. Doosre hafte ek chhota kaam liya: board saaf karna. Theek se kiya. Teesre mahine mein log use monitor bana rahe the. Nayi naukri bilkul aisi hai.

### Matlab kya hai
| Kab | Nishaana |
|---|---|
| **Pehla din** | app apne laptop par chale, ek chhota PR |
| **Hafta 1-2** | 2-3 chhote ticket, team ke shabd samjho |
| **Mahina 1** | ek feature khud, on-call ko baith kar dekho |
| **Mahina 2** | ek kaam ka maalik, doosron ka PR review |
| **Mahina 3** | bina pooche agla kaam pehchaano, ek cheez behtar karo |

- **Ticket** = kaam ki parchi. **Acceptance criteria** = kab maana jayega ki ho gaya.
- **Estimate** = andaaza, vaada nahi. **Spike** = "2 din sirf samajhne ke liye".
- **Standup** = kal kya, aaj kya, kahan atka. 1 minute.
- **ADR** = faisle ki parchi: kya chuna, kyun, kya chhoda (Chapter 12).

### Code
**Bada codebase kaise padhein?** Shuru se ant tak nahi. Git khud batata hai kahan dhyan do. Ek chhoti nakli repo par:

```bash file=banao.sh
git init -q -b main . && git config user.name Riya
git config user.email riya@example.com && git config commit.gpgsign false
mkdir -p app && echo "# Dukaan" > README.md
echo "def total(x): return sum(x)" > app/bill.py
echo "def pay(x): return x" > app/payment.py
git add README.md app && git commit -qm "chore: shuru"
for i in 1 2 3 4; do
  echo "# fix $i" >> app/payment.py
  git commit -qam "fix(payment): timeout $i"
done
git config user.name Aman
echo "def gst(x): return x * 0.05" >> app/bill.py
git commit -qam "feat(bill): GST, #81"
```

```sh
bash banao.sh
echo "--- sabse zyada kaunsi file badli?"
git log --format= --name-only | sort | uniq -c | sort -rn | awk '{print $1, $2}'
echo "--- kisse poochhun?"
git shortlog -sn HEAD | cat | awk '{print $1, $2}'
echo "--- gst kab aur kyun aaya?"
git log -S "def gst" --format="%an: %s" -- app/bill.py
echo "--- kaunsi file bug ki jad?"
git log --grep="^fix" --format= --name-only | sort | uniq -c \
  | awk '{print $1, $2}'
```

Phir ek hi request ka peechha karo: browser se route, function, database, wapas. Ek poora raasta samajh gaye to 60% app samajh gaye.

**Estimate ka sach.** Ek number mat do, teen do: achha, aam, bura. Kai kaam jude hon to sirf "aam" jodna dhokha hai:

```python
import random

kaam = {"API": (1, 2, 5), "migration": (0.5, 1, 4),
        "UI": (2, 3, 6), "test aur review": (1, 2, 5)}
rng = random.Random(1)
baar = sorted(sum(rng.triangular(a, c, b) for a, b, c in kaam.values())
              for _ in range(20_000))
aam = sum(b for _, b, _ in kaam.values())
print("aam jodkar:", aam, "din")
print(f"itne din mein hone ka mauka: "
      f"{sum(x <= aam for x in baar) / len(baar):.0%}")
print(f"50%: {baar[10_000]:.0f} din, 85%: {baar[17_000]:.0f} din")
```

**Atak gaye?** 30-45 minute khud, phir poochho. Aise:

```text
Bura : "payment nahi chal raha, help"

Achha: Kya chahiye  : /pay ko local mein chalana
       Kya hua      : 500, "connection refused 127.0.0.1:6379"
       Kya aazmaya  : compose up kiya, redis container green hai,
                      REDIS_URL .env mein redis://localhost hai
       Mera shak    : container ke andar localhost alag hai?
       Sawaal       : URL mein service ka naam likhna chahiye kya?
```

**Local setup** ka apna doctor. Naye bande ke pehle do din yahi bachata hai:

```bash file=setup_jaanch.sh
kam=0
dekho() {                       # dekho <naam> <command...>
  naam="$1"; shift
  if "$@" >/dev/null 2>&1; then echo "OK    $naam"
  else echo "NAHI  $naam"; kam=1; fi
}
dekho "git naam set hai"   git config user.name
dekho "python3"            python3 --version
dekho "README"             test -s README.md
dekho ".env (example se copy karo)" test -f .env
exit $kam
```

```sh fail
bash setup_jaanch.sh
```

### Line by line
- `payment.py` 5 baar badli, aur saare `fix` usi mein. Yahi garam jagah hai: yahan pehle test padho, dhyan se badlo.
- `git shortlog` batata hai kisne kitna likha: sawaal kisse. `git log -S` ne pakda ki `gst` kis commit mein aaya, aur `#81` se ticket mil gaya. "Yeh ajeeb line kyun hai" ka jawab yahin hota hai. Hatane se pehle hamesha dekho.
- Estimate: aam jodkar 8 din, par 8 din mein hone ka mauka bahut kam. Bura din achhe din se zyada lamba hota hai. Bolo: "11-13 din, sabse bada shak migration mein hai, do din mein pakka bataunga." Der hone lage to **usi din** batao, aakhri din nahi.
- Achhe sawaal ka aadha faayda yeh hai ki likhte-likhte jawab mil jata hai.
- Setup mein jo atka, use README mein likh do. Naye bande ka pehla sabse kaam ka PR yahi hota hai.

**Ticket lo to 5 sawaal:** Kiske liye? Kab "ho gaya" maana jayega? Kya **nahi** karna? Kaise pata chalega ki chal raha (metric)? Kaise wapas lenge (flag, rollback)?

**AI coding tool surakshit tareeke se:**

- Company ka niyam pehle padho: kaunsa tool, kaunsa code bhej sakte ho. **Secret, customer ka data kabhi nahi.**
- Chhota kaam do, plan maango, phir code. Bada PR AI ne likha ho tab bhi review tumhara.
- **Jo samajh nahi aaya use merge mat karo.** Incident mein "AI ne likha tha" jawab nahi hai.
- Nayi library sujhaaye to jaancho woh sach mein hai, kaun chalata hai. Nakli naam ke package bana kar log phansate hain.
- Test ko badal kar "pass" to nahi kiya? Diff mein tests pehle dekho.
- Agent ko production ki chaabi mat do. Least privilege insaan aur robot dono ke liye (Chapter 37).
- Repo mein niyam ki file rakho (test kaise chale, kya na chhue). Naye bande ke bhi kaam aati hai.

**Interview checklist (DevOps / backend):**

| Poochhenge | Taiyaari |
|---|---|
| "URL type kiya, kya hota hai?" | Chapter 4, zor se bol kar |
| Git mein galti sudharo | Chapter 8 |
| Pipeline banao | Project 3 ka naksha bina dekhe |
| Pod CrashLoop mein hai | Chapter 31 ki table |
| Site dheemi hai, kya karoge? | metric, trace, log; Chapter 33, 38 |
| Ek system design | Chapter 42, 6 kadam |
| "Sabse mushkil bug batao" | ek asli kahani: haalat, kaam, nateeja, seekh |
| Coding | DSA book |

GitHub par 2 achhe project (README, CI hari, live link) 20 adhoore se behtar. Is book ka final project ek ho sakta hai.

### Galti mat karna
- Pehle hafte mein "sab dobara likhna chahiye". Pehle 3 mahine samjho yeh aisa kyun hai.
- Teen din chupchaap atke rehna, ya har 5 minute mein poochhna. 30-45 minute ka niyam.
- PR mein apna kaam + safai + naam badalna sab saath. Alag PR.
- Haan bol dena jab samajh nahi aaya. "Dobara samjha sakte ho?" kamzori nahi.
- Shukravar shaam ko deploy.

### Yaad rakho
Pehle samjho, phir chhota sahi kaam, phir bada. Poochhna seekho, likhna seekho, der ho to jaldi batao.

### Practice
Q43.1 Is ticket ko theek karo: "Search slow hai, fix karo." 5 sawaal ke jawab maan kar poora ticket likho.
Q43.2 Kisi khuli GitHub repo (jaise FastAPI) par upar ki git commands chalao. Sabse zyada badalne wali 3 file aur ek "yeh aisa kyun" ka jawab likho.
Q43.3 Estimate wale code mein ek "anjaan kaam" jodo: 30% mauka ki 5 din aur lagein. 85% wala number kitna badha?
Q43.4 AI ne yeh PR diya: ek test mein `assert total == 60` ko `assert total > 0` kiya, aur `pip install fast-json-utils` joda. Review comment likho.
Q43.5 Apne sabse mushkil bug ki kahani 4 line mein likho: haalat, kaam, nateeja, seekh.

## Revision Test 8

R8.1 Stateless kya hai? Ek app ko stateless banane ke liye teen cheezein kahan le jaoge?
R8.2 CAP ek line mein. Wallet aur likes ke liye kya chunoge?
R8.3 `hash % n` se consistent hashing kyun behtar?
R8.4 Modular monolith aur microservices mein se kab kaun?
R8.5 Timeout, retry, circuit breaker, fallback: har ek ka kaam aur sahi kram.
R8.6 Saga kya hai aur ek transaction se kaise alag?
R8.7 Design ke 6 kadam likho.
R8.8 Ticket mila "payment kabhi-kabhi fail". Pehle ghante mein kya karoge?

## Project 8 (Final): PR se Production tak

**Goal:** Poori book ek repo mein. Ek chhoti order app, jiska code PR se nikal kar jaanch, image, migration, canary, nazar aur rollback tak apne aap jaye. Aur ek gadbad jaan-boojh kar, taaki rollback sach mein chale.

**Kaise dikhega:**

```text
dukaan/
  app/            main.py  db.py  worker.py  migrate.py
  migrations/     001_shuru.sql  002_note.sql
  tests/          test_app.py
  .github/        workflows/pipeline.yml  CODEOWNERS  ruleset.json
                  pull_request_template.md
  Dockerfile  .dockerignore  compose.yaml  README.md
  k8s/            base/  prod/
  nazar/          niyam.yml
  scripts/        jaanch.py  migrate.sh  deploy.sh  canary.py
  docs/           runbook.md  incident-001.md

$ python scripts/jaanch.py          -> repo ki 8 jaanch, sab OK
$ python scripts/canary.py v2       -> error, ROLLBACK, v1 par wapas
$ python -m app.migrate             -> 002 laga
$ python scripts/canary.py v2       -> 10% -> 50% -> 100%, live
```

**Niyam:**

- **Repo:** main par seedha push band, 1 review, CI zaroori. CODEOWNERS mein `migrations/` aur `k8s/` ka maalik.
- **CI:** test asli PostgreSQL aur Redis par, actions SHA se pin, sabse kam permissions, OIDC, image ek baar bane aur **digest** se deploy ho.
- **App:** menu Redis cache se, Redis girne par bhi chale. Order idempotent, outbox usi transaction mein. Worker dohraav jhele.
- **Migration:** alag kadam, deploy se **pehle**, sirf jodne wale (expand). Do baar chale to kuch na bigde.
- **Deploy:** canary 10, 50, 100. Faisla `/metrics` ke number se, insaan ke mood se nahi.
- **Nazar:** RED metrics, burn rate alarm, runbook ka link.
- **Rollback:** ek command, aur woh sach mein chala kar dikhaya gaya ho.
- **Imaandari:** jo tool se jaancha, jo chala, aur jo sirf likha, teeno alag batao.

**Steps:**

1. App aur migrations. Pehle local test hare.
2. Repo ke niyam: ruleset, CODEOWNERS, PR template.
3. Pipeline ki file. `actionlint` se jaancho.
4. Dockerfile aur compose.
5. k8s: base aur prod, Chapter 31 aur Project 6 ke niyam.
6. Alarm ka niyam aur runbook.
7. `canary.py`: do version ek saath, traffic baanto, metrics padho, faisla lo.
8. Rihearsal: migration **bhoolo**, v2 deploy karo, rollback dekho. Phir sahi kram se.
9. Incident ki parchi likho, blameless. Uska ek sudhaar `jaanch.py` mein joh dobara na hone de.
10. README: kaise chalayein, kaise wapas lein, kisse poochhein.

**Extra challenge:** Ise AWS par le jao (AWS book ka final project), ya `contract` migration likho: `note` wale naye tareeke ke baad purana khaana kab aur kaise hatega? Phir 20 minute ka demo doston ko do, jisme tum rollback live dikhao.

## DevOps Dictionary

| Shabd | Ek line mein |
|---|---|
| ACL | kaun kya kar sakta hai, uski list |
| Ack | "kaam ho gaya", queue ko jawab |
| ADR | faisle ki parchi: kya chuna, kyun |
| Alert | number had paar, kisi ko batao |
| Artifact | build se bani cheez: image, zip |
| At-least-once | khoyega nahi, dohra sakta hai |
| Autoscaling | bojh dekh kar server ghatana-badhana |
| Backoff | har fail par zyada ruk kar dobara |
| Backpressure | "dheere bhejo", bhari line ka jawab |
| Blameless | insaan nahi, system se poochho |
| Blast radius | bigda to kitna nuksaan |
| Blue-green | do poore ghar, ek pal mein badlo |
| Branch | commit par chipki parchi |
| Burn rate | error budget kitni tezi se jal raha |
| Cache | jawab ki paas rakhi copy |
| Canary | pehle thode logon ko naya |
| CAP | network toota: sahi ya jawab, ek chuno |
| Cardinality | labels se kitni alag series bani |
| CD | code apne aap live tak |
| CDN | duniya bhar mein static copy |
| Chaos testing | jaan-boojh kar chhoti gadbad |
| Cherry-pick | ek commit utha kar yahan lagao |
| CI | har push par apne aap jaanch |
| Circuit breaker | baar-baar fail? thodi der phone band |
| Cluster | kai computer ek jaise kaam par |
| CODEOWNERS | kaunsi file kaun review karega |
| Compose | kai container ek file se |
| ConfigMap | Kubernetes mein khuli settings |
| Consumer group | queue padhne wali team |
| Container | app aur uska saamaan ek band dabbe mein |
| Controller | chahat aur sach milane wala loop |
| Counter | sirf badhne wala number |
| CrashLoopBackOff | chalta hai, girta hai, phir se |
| Cron | ghadi se chalne wala kaam |
| CVE | jaani hui suraksha kami ka number |
| DAST | chalti app par bahar se jaanch |
| Dead letter queue | baar-baar fail parchi ka dabba |
| Deployment | itne pod hamesha chalte rakho |
| Digest | image ka hash, kabhi nahi badalta |
| DNS | naam se IP batane wali directory |
| DORA metrics | team ki raftaar aur bharose ke number |
| Drift | file kuch kahe, asli kuch aur |
| Error budget | itna tootna theek hai |
| etcd | Kubernetes ki yaaddasht |
| ETag | jawab ki ungli ka nishaan |
| Eviction | memory bhari, kise nikaalein |
| Expand-contract | pehle jodo, baad mein hatao |
| Failover | primary gira, doosra gaddi par |
| Fan-out | ek message, bahut logon ko |
| Feature flag | deploy ho gaya, chalu baad mein |
| Fencing token | purane taale wale ko rokne ka number |
| Gateway API | Kubernetes ka naya bahar ka darwaza |
| Gauge | upar-neeche hone wala number |
| GitOps | git mein jo likha, cluster wahi bane |
| Grafana | number ka graph dikhane wala |
| Helm | Kubernetes files ka package |
| Histogram | naap baltiyon mein gine hue |
| Hot key | ek chaabi par bahut bheed |
| HPA | pod ki ginti khud badhana |
| IaC | server file mein likhna |
| Idempotent | do baar karo, asar ek hi |
| Image | container ka saancha |
| Incident | users ko dard, turant milkar kaam |
| Ingress | Kubernetes ka purana bahar ka darwaza |
| Kafka | events ka lamba register |
| Kubernetes | containers ka mukhiya |
| Kustomize | ek base, upar chhote badlaav |
| Latency | ek kaam mein kitni der |
| Least privilege | jitna kaam, utni chaabi |
| Little's law | andar log = aane ki dar x rukne ka time |
| Liveness | atak gaya kya? to restart |
| Load balancer | request baantne wala |
| Log | ghatna ki ek line |
| Merge queue | merge se pehle line mein jaanch |
| Microservices | alag program, alag database |
| Migration | database ke dhaanche ka badlaav |
| Monolith | poori app ek program |
| Namespace | cluster ke andar alag mohalla |
| Node | cluster ka ek computer |
| OIDC | bina rakhi chaabi ke cloud mein ghusna |
| On-call | is hafte jagne ki baari |
| OpenTelemetry | naap bhejne ka saanjha tareeka |
| Outbox | event bhi usi transaction mein likho |
| p95 | 100 mein 95 isse jaldi nibte |
| Partition | register ka ek hissa, kram usi ke andar |
| PDB | kam se kam itne pod chalte rahein |
| Pipeline | code se live tak ka raasta |
| Pod | Kubernetes ka sabse chhota tukda |
| Postmortem | gadbad ke baad ki seekh |
| Prometheus | number padhne aur rakhne wala |
| Provenance | image kahan, kaise bani, uska saboot |
| Pull request | "yeh badlaav dekh kar jodo" |
| Purge | CDN ki copy abhi hatao |
| Queue | baad mein karne wale kaam ki line |
| Quorum | itne haan bolein tab maano |
| Rate limit | itne samay mein itni hi request |
| Readiness | grahak bhejun? |
| Rebase | commit utha kar naye sire par |
| Reconcile | chahat aur sach milate raho |
| RED | rate, errors, duration |
| Redis | memory wala tez saanjha store |
| Registry | images ka godown |
| Replica | database ki chalti copy |
| Rollback | pichhle theek version par wapas |
| Rolling update | thode-thode karke badalna |
| RPO | kitna data jaana chalega |
| RTO | kitni der mein wapas |
| Ruleset | GitHub branch ke niyam |
| Runbook | alarm bajega to yeh karo |
| Runner | CI ka kaam karne wala computer |
| Saga | kai service ka kaam, fail par ulta |
| SAST | code ko bina chalaye jaanch |
| SBOM | andar kya-kya laga hai, uski list |
| SCA | doosron ki libraries ki jaanch |
| Secret | password, token, chaabi |
| Sentinel | Redis ka chowkidaar |
| Service mesh | service ke beech ka traffic sambhalne wala |
| Sharding | data kai database mein baantna |
| SLA | grahak se likhit vaada |
| SLI | naap |
| SLO | apna nishaana |
| Smoke test | deploy ke baad chhoti jaanch |
| Span | trace ka ek tukda |
| SPOF | ek gira to sab band |
| Stampede | cache mara, sab database par |
| Stateless | server kuch yaad na rakhe |
| Terraform | cloud ko file se banana |
| Terraform state | file aur asli cheez ka jodna |
| TLS | raaste ka taala, HTTPS ka S |
| Trace | ek request ka poora safar |
| Trunk-based | chhoti branch, roz main mein |
| TTL | copy ki umar |
| USE | utilization, saturation, errors |
| Valkey | Redis se nikla khula project |
| Webhook | "yeh hua" batane wala HTTP call |
| Zero trust | andar wale ko bhi jaancho |

## Aage kya?

Shabaash! Tumne shuru kiya tha 6 line ki `pipeline.sh` se. Ab tum PR se production tak ka poora raasta bana sakte ho, aur toot jaye to shaant dimaag se wapas la sakte ho. Yeh hunar kam logon mein hota hai.

**Is hafte:** final project ko apni GitHub par daalo. CI ka hara nishaan aur README mein rollback ka chhota video. Interview mein yahi kholna.

**Aage kaunsi book?** Jo nahi padhi, apni zaroorat se chuno:

1. **AWS book**: yahi app asli cloud ke hisse mein. IAM, S3, ECS, Lambda, aur bill ko kaabu mein rakhna. Is book ke theek baad yahi.
2. **DSA book**: interview ke coding sawaal. Roz ek, 60 din.
3. **Databases book**: zyada tar "server dheema hai" asal mein ek dheemi query hoti hai.
4. **Python** aur **FastAPI**, ya **Java** aur **Spring Boot**, ya **JavaScript + TypeScript** aur **Node**: jis bhasha mein tumhari team backend likhti hai, use gehra karo. Teeno mein "Asli Project" wala hissa is book se judta hai.
5. **React + Next.js**: users jo dekhte hain, woh hissa.
6. **AI Agents book** aur **ML book**: model ko bhi yahi pipeline, canary, nazar aur rollback chahiye. Wahan tumhara DevOps sabse alag dikhega.

**Aadatein jo book khatam hone ke baad bhi chalein:** mahine mein ek restore drill. Har incident ke baad ek test. Kisi company ka khula postmortem har hafte padho, doosron ki galti se seekhna sabse sasta hai. Aur official docs: `kubernetes.io/docs`, `sre.google/books`, `docs.github.com/actions`, `prometheus.io/docs`.

Chhota badlaav, jaldi jaanch, shaant deploy. Ab banao.
