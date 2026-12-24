### Q39.1
Session: Redis (ya signed cookie). Photo: S3 jaisi object storage. Cron job: app server se nikaalo, Kubernetes CronJob ya ek scheduler, warna do server par do baar chalega. Menu ka cache: Redis mein saanjha, ya app memory mein chhoti TTL ke saath agar thoda alag dikhna chalega.
### Q39.2
```python
import bisect, hashlib
from collections import Counter

h = lambda x: int.from_bytes(hashlib.sha256(x.encode()).digest()[:8])
for copy in (1, 10, 100, 500):
    gol = sorted((h(f"d{s}#{i}"), s) for s in range(5)
                 for i in range(copy))
    jagah = [k for k, _ in gol]
    n = Counter(gol[bisect.bisect(jagah, h(f"user:{u}")) % len(gol)][1]
                for u in range(10_000))
    print(f"copy={copy:<4} sabse bhara {max(n.values())},"
          f" sabse khaali {min(n.get(s, 0) for s in range(5))}")
```
Ek hi nishaan ho to kismat ka khel. Jitne zyada nishaan, utna barabar.
### Q39.3
(a) C: do logon ko ek seat nahi. (b) A. (c) C. (d) A: tokri hamesha khule, baad mein jod lenge, par checkout par stock ki jaanch C se. (e) A.
### Q39.4
```python
from itertools import combinations

N, pakke = 5, []
for W in range(1, N + 1):
    for R in range(1, N + 1):
        if all(set(w) & set(r) for w in combinations(range(N), W)
               for r in combinations(range(N), R)):
            pakke.append((W, R))
print(len(pakke), "jod:", pakke[:6], "...")
print("sab mein R + W > N:", all(w + r > N for w, r in pakke))
print("aur koi chhoota nahi:", len(pakke) == sum(
    w + r > N for w in range(1, 6) for r in range(1, 6)))
```
Hazaaron jod nahi, har sambhav kona aazmaya. (3, 3) aam pasand hai: 2 copy marein tab bhi likhna-padhna chale.
### Q39.5
Load balancer 2 hain: theek, agar ek ke girne par doosra apne aap uthe. App 4: theek. **Redis SPOF**: gira to sab logout. Sentinel/managed Redis, ya session token mein. **Primary database SPOF**: replica hai, par use raja kaun banayega? Automatic failover na ho to 20-30 minute insaan lagega. Aur ek chhupa SPOF: sab ek hi data center mein? DNS ek hi khaate mein?
### Q40.1
(a) Monolith, folder saaf. (b) Modular monolith ko pehle mazboot karo, phir jin 1-2 hisson ki raftaar alag hai unhe service banao. Saato ek saath nahi. (c) Sirf video wala hissa alag worker service, queue ke peeche. Baaki app waisi hi.
### Q40.2
```python
import time

class Breaker:
    def __init__(self, had=3, ruko=10, ghadi=time.monotonic):
        self.had, self.ruko, self.ghadi = had, ruko, ghadi
        self.fail, self.kab = 0, None

    def bulao(self, kaam, warna):
        if self.kab is not None and self.ghadi() - self.kab < self.ruko:
            return warna()
        try:
            r = kaam()
        except Exception:
            self.fail += 1
            if self.fail >= self.had:
                self.kab = self.ghadi()
            return warna()
        self.fail, self.kab = 0, None
        return r

phone = []
def toota():
    phone.append(1)
    raise TimeoutError

b = Breaker()
print([b.bulao(toota, lambda: "purani list") for _ in range(6)])
print("phone gaya:", len(phone))
```
Fallback **chupchaap** mat rakho: metric mein gino (`fallback_total`), warna mahine bhar purani list dikhegi aur kisi ko pata nahi.
### Q40.3
```python
def ulta_karo(kadam, diary, baar=3):
    for naam, ulta in reversed(kadam):
        for n in range(1, baar + 1):
            try:
                ulta()
                diary.append(f"{naam}: ulta kiya ({n} baar mein)")
                break
            except Exception as e:
                aakhri = e
        else:
            diary.append(f"{naam}: INSAAN DEKHE ({aakhri})")

koshish = []
def paisa_wapas():
    koshish.append(1)
    if len(koshish) < 3:
        raise TimeoutError("bank")
def stock():
    raise RuntimeError("godown band")

d = []
ulta_karo([("stock", stock), ("paisa", paisa_wapas)], d)
print(*d, sep="\n")
```
`ulta` dohraaya ja raha hai, isliye woh idempotent hona hi chahiye: `refund(order_id)` do baar chale to bhi ek hi refund.
### Q40.4
1. `/v1` par metric: kaun-kaun client, roz kitni request.
2. `/v2` ki guide aur band hone ki tareekh batao. Jawab mein `Deprecation` aur `Sunset` header.
3. Bade users ko khud message karo, madad karo.
4. Ek din 5 minute ke liye band karke dekho kaun chillata hai (**brownout**), pehle se bata kar.
5. Request lagbhag zero hone par `410 Gone`. Ek mahine baad code hatao.
### Q40.5
```python
print(f"5 line se: {0.9995 ** 5:.3%}, mahine mein"
      f" {30 * 1440 * (1 - 0.9995 ** 5):.0f} minute")
print(f"4 line se: {0.9995 ** 4:.3%}, mahine mein"
      f" {30 * 1440 * (1 - 0.9995 ** 4):.0f} minute")
```
Queue ke peeche wali service gire to kaam der se hoga, par user ka jawab nahi rukega. Badle mein: "ho gaya" nahi, "le liya, bata denge".
### Q41.1
(a) SSE ya thode second ka CDN cache: ek taraf hi jaata hai, WebSocket zaroori nahi. (b) Object storage, browser seedha signed URL se. (c) Elasticsearch/OpenSearch, ya chhoti list ho to PostgreSQL `pg_trgm`. (d) gRPC ya saada HTTP; 6 ke liye mesh nahi. (e) Serverless, ya autoscaling, aur pehle se load test.
### Q41.2
```python
import difflib

index = {"samsung": [0, 2], "phone": [0, 1], "nokia": [1],
         "charger": [2]}

def dhoondo(q):
    mile = []
    for w in q.lower().split():
        if w not in index:
            paas = difflib.get_close_matches(w, index, n=1, cutoff=0.7)
            if not paas:
                continue
            print(f"  '{w}' ko '{paas[0]}' samjha")
            w = paas[0]
        mile.append(set(index[w]))
    return sorted(set.intersection(*mile)) if mile else []

print(dhoondo("samsng phone"))
print(dhoondo("zzz"))
```
User ko bhi dikhao: "samsung ke nateeje. samsng hi chahiye tha?"
### Q41.3
```redis start
```
```python
import os
import redis

class Server:
    def __init__(self, naam):
        self.r = redis.from_url(os.environ["REDIS_URL"],
                                decode_responses=True)
        self.naam, self.kamra = naam, {}        # sirf apne users
        self.kaan = self.r.pubsub(ignore_subscribe_messages=True)
        self.kaan.subscribe("chat")
        self.kaan.get_message(timeout=1)

    def bola(self, kaun, baat):
        self.r.publish("chat", f"{kaun}: {baat}")    # sabko, khud ko bhi

    def suno(self):
        if m := self.kaan.get_message(timeout=1):
            for dabba in self.kamra.values():
                dabba.append(m["data"])

a, b = Server("A"), Server("B")
a.kamra["riya"], b.kamra["aman"] = [], []
a.bola("riya", "chai?")
a.suno(); b.suno()
print("riya (server A):", a.kamra["riya"])
print("aman (server B):", b.kamra["aman"])
```
Pub/sub bhool jata hai: server B us pal band tha to gaya. Isliye message pehle database mein, aur `seq` ke gap se wapas maango (Chapter 42).
### Q41.4
```python
import hashlib

def khula(flag, user, desh, f):
    if not f["on"] or desh not in f["desh"]:
        return False
    h = hashlib.sha256(f"{flag}:{user}".encode()).digest()
    return int.from_bytes(h[:4]) % 100 < f["percent"]

f = {"on": True, "desh": {"IN"}, "percent": 50}
users = [f"u{i}" for i in range(4000)]
for d in ("IN", "US"):
    print(d, sum(khula("upi", u, d, f) for u in users))
```
### Q41.5
"Abhi nahi. GraphQL tab kaam aata hai jab kai alag client (web, app, partner) alag-alag data maangein, ya ek screen 5 source se bane. Hamare paas ek web app aur 12 seedhe endpoint hain. Badle mein milega: naya cache ka tareeka, query ki had, N+1 ka naya raasta, team ki seekh. Abhi asli dikkat `/orders` ka 900 ms hai, pehle woh. Jab mobile app aaye tab dobara dekhenge." Mana nahi kiya, shart batayi.
### Q42.1
```redis start
```
```python
import os
import psycopg
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
db = psycopg.connect(os.environ["DATABASE_URL"], autocommit=True)
db.execute("""CREATE TABLE links (code text PRIMARY KEY, url text,
    khatam timestamptz NOT NULL)""")
db.execute("""INSERT INTO links VALUES
    ('naya', 'https://a.example', now() + interval '10 minutes'),
    ('purana', 'https://b.example', now() - interval '1 minute')""")

def kholo(code):
    if v := r.get(f"l:{code}"):
        return 302, v
    row = db.execute("""SELECT url, extract(epoch FROM khatam - now())::int
        FROM links WHERE code = %s""", (code,)).fetchone()
    if row is None:
        return 404, None
    if row[1] <= 0:
        return 410, None                    # tha, ab nahi
    r.set(f"l:{code}", row[0], ex=min(3600, row[1]))
    return 302, row[0]

print(kholo("naya"), kholo("purana"), kholo("kabhi-nahi"))
print("cache link se zyada nahi jiyega:", 0 < r.ttl("l:naya") <= 600)
```
410 = "tha, ab hamesha ke liye gaya". Purani rows raat ko ek job se mitao, partition ho to aur aasaan.
### Q42.2
```python
photo = 2_000_000 * 2
print(f"upload {photo / 86400:.0f}/s, peak x5 {photo / 86400 * 5:.0f}/s")
print(f"dikhana {photo * 50 / 86400:,.0f}/s")
print(f"roz {photo * 2 / 1e6:.0f} TB, saal {photo * 2 * 365 / 1e9:.1f} PB")
```
Faisla khud nikla: photo object storage mein, dikhana CDN se, upload seedha storage par (app ke andar se nahi), aur chhoti copy (thumbnail) queue se. Asli 2 MB kam log dekhte hain.
### Q42.3
Har user har message ki row nahi: 500 ke group mein 1 message = 499 row. Bas ek number: `padha(chat_id, user_id, seq)`. "Riya ne 41 tak padha" matlab 1 se 41 sab. Message 40 kisne padha? `WHERE seq >= 40`. Number sirf aage badhe: `SET seq = GREATEST(seq, %s)`, kyunki do phone se ulta-seedha aa sakta hai.
### Q42.4
`10,00,000 / 2000 = 500` second, lagbhag 8.3 minute. Bas-bas hoga, par retry aur doosre message ke liye jagah nahi. Isliye: (1) list pehle se bana kar queue mein 500-500 ke tukde, (2) sending 2000/s par token bucket, (3) OTP jaise zaroori message ki **alag** queue, warna sale OTP ko rok degi, (4) `(campaign, user)` unique, dohraav na ho, (5) sab ek saath app kholenge: load test, ya 30 minute mein phaila do.
### Q42.5
1. **Zaroorat**: show dekho, seat chuno, 8 minute roko, paisa, ticket. Nahi: refund.
2. **Andaaza**: roz 10 lakh ticket, par bade release par 1 minute mein lakhon log. Average bekaar, bheed asli.
3. **Data**: `seats(show_id, seat, haal, kiska, roka_tak)`, chaabi `(show_id, seat)`.
4. **Design**: seat map cache se (thoda purana chalega). Rokna database par:

```sql norun
UPDATE seats SET haal = 'roki', kiska = $1,
       roka_tak = now() + interval '8 minutes'
WHERE show_id = $2 AND seat = $3
  AND (haal = 'khaali' OR (haal = 'roki' AND roka_tak < now()));
```

`rowcount` 1 = mili, 0 = koi aur le gaya. Do log ek seat nahi le sakte.

5. **Tootega**: paisa kata par 8 minute nikal gaye: seat dobara dekho, nahi to turant refund. Payment webhook do baar: idempotent.
6. **Badhao**: bheed ke liye **waiting room** (Redis mein line, thode-thode andar), show ke hisaab se shard.
### Q43.1
```text
Search: product search ka p95 4 s se 500 ms se neeche

Kiske liye : mobile app ke grahak, 12% search 3 s se zyada le rahe hain
Kab se     : 3 Dec ke deploy ke baad
Ho gaya jab: prod mein p95 < 500 ms, 3 din tak. Nateeje wahi rahein.
Nahi karna : ranking badalna, naya search server
Kaise dekhein: dashboard "search", trace ka udaharan juda hai
Wapas      : index alag migration mein, flag `naya_search`
```
### Q43.2
Har repo ka jawab alag hoga. FastAPI jaisi repo mein aksar docs aur release notes sabse upar aate hain, isliye sirf code dekho: `git log --since="1 year ago" --format= --name-only -- fastapi/ | sort | uniq -c | sort -rn | head`. "Yeh aisa kyun" ke liye ek ajeeb line chuno, `git log -S`, phir commit se PR number, phir PR ki baatcheet.
### Q43.3
```python
import random

kaam = [(1, 2, 5), (0.5, 1, 4), (2, 3, 6), (1, 2, 5)]

def baar(anjaan):
    rng = random.Random(1)
    d = sorted(sum(rng.triangular(a, c, b) for a, b, c in kaam)
               + (5 if anjaan and rng.random() < 0.3 else 0)
               for _ in range(20_000))
    return d[17_000]

print(f"85%: pehle {baar(False):.1f}, anjaan ke saath {baar(True):.1f} din")
```
Isliye sabse anjaan hissa **sabse pehle** karo. Do din mein pata chal gaya to poora andaaza sudhar jata hai.
### Q43.4
```text
[zaroori] test_bill.py: `== 60` se `> 0` karne par test ab galat bill
bhi pass kar dega. Hisaab badla hai to naya sahi number likhein, warna
code theek karein. Wajah samjha sakte ho?

[zaroori] `fast-json-utils`: yeh package mujhe docs mein nahi mila.
Kaun chalata hai, kyun chahiye? `json` ya `orjson` se kaam ho jaye to
hata dein. Tab tak install mat karna.

[sawaal] Is PR ka bada hissa AI se bana lag raha hai, bilkul theek hai.
Bas `split_bill` ka round-off wala hissa apne shabdon mein samjha do.
```
### Q43.5
```text
Haalat : Har mahine ki 1 tareekh ko bill page 40 second leta tha.
Kaam   : Maine trace dekha, 1,200 chhoti query mili (N+1). Ek JOIN
         banaya, query ginne wala test joda, flag ke peeche daala.
Nateeja: 40 s se 0.6 s. Us mahine support ke call 30 se 2.
Seekh  : Ab har list wale endpoint par query ki ginti ka test hai.
```
Yeh nakli namoona hai. Apni asli kahani likho, chhoti ho to bhi. Interview mein doosra sawaal hamesha andar ka hota hai, jhooth pakda jata hai.
### R8.1
Server apne andar kuch zaroori na rakhe. Session Redis mein, files object storage mein, data database mein.
### R8.2
Network toote to sahi jawab ya har haal mein jawab, ek chuno. Wallet: sahi. Likes: jawab.
### R8.3
`% n` mein ek shard badla to lagbhag sab hilte hain (4 se 5 mein 80%). Consistent hashing mein sirf naye shard ka hissa, lagbhag 20%.
### R8.4
Modular monolith: shuru se, chhoti-beech ki team. Microservices: teams ek doosre ko rokein, ya ek hissa ko alag taakat ya alag girna chahiye.
### R8.5
**Timeout**: hamesha ke liye mat ruko. **Retry**: chhoti gadbad par dobara, backoff ke saath, sirf idempotent kaam. **Breaker**: baar-baar fail to phone band. **Fallback**: kuch to dikhao. Andar se bahar isi kram mein.
### R8.6
Kai service ka kaam kadam-kadam, har ek apna database. Fail par pichhle kadam ke ulte kaam. Transaction mein beech ka haal kisi ko nahi dikhta aur sab ek saath wapas; saga mein beech ka haal dikhta hai aur "wapas" ek naya kaam hai.
### R8.7
Zaroorat, andaaza, API aur data, seedha design, kahan tootega, badhao.
### R8.8
1. Kitna, kab se, kis route aur kis payment tareeke par? (metric)
2. Us waqt deploy, config ya flag badla? Haan to wapas.
3. Ek fail request ka trace aur log. Kahan ruka?
4. Pattern: ek bank, ek pod, ek desh, ek samay?
5. Ticket mein likho kya mila, kitne users, agla kadam. Akele kisi nateeje par na pahunche to sahi bande ko upar wale format mein poochho.
### P8
**1. App.** `VERSION` se do roop, taaki canary ek hi computer par chal sake. Asli mein do alag image hoti hain.
```text file=migrations/001_shuru.sql
CREATE TABLE menu (naam text PRIMARY KEY, rs int NOT NULL CHECK (rs > 0));
CREATE TABLE orders (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  key text NOT NULL UNIQUE,
  dish text NOT NULL REFERENCES menu, qty int NOT NULL, rs int NOT NULL);
CREATE TABLE outbox (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  order_id bigint NOT NULL, gaya boolean NOT NULL DEFAULT false);
CREATE INDEX outbox_baaki ON outbox (id) WHERE NOT gaya;
CREATE TABLE rasoi (order_id bigint PRIMARY KEY);
INSERT INTO menu VALUES ('dosa', 80), ('chai', 20);
```
```text file=migrations/002_note.sql
ALTER TABLE orders ADD COLUMN note text;
```
```python file=app/db.py
import os
import psycopg_pool
import redis
from psycopg.rows import dict_row
from redis.backoff import NoBackoff
from redis.retry import Retry

pool = psycopg_pool.ConnectionPool(
    os.environ["DATABASE_URL"], min_size=1, max_size=5, open=True,
    kwargs={"row_factory": dict_row})
cache = redis.from_url(
    os.environ["REDIS_URL"], decode_responses=True, socket_timeout=0.3,
    socket_connect_timeout=0.3, retry=Retry(NoBackoff(), 0))
```
```python file=app/migrate.py
"""python -m app.migrate [aakhri]   do baar chale to kuch nahi hota"""
import os, pathlib, sys
import psycopg

def chalao(tak="999", folder="migrations"):
    laga = []
    with psycopg.connect(os.environ["DATABASE_URL"]) as db:
        db.execute("SET lock_timeout = '3s'")
        db.execute("SELECT pg_advisory_xact_lock(81)")     # ek hi chale
        db.execute("CREATE TABLE IF NOT EXISTS migrations"
                   " (naam text PRIMARY KEY)")
        ho_gaya = {r[0] for r in db.execute("SELECT naam FROM migrations")}
        for f in sorted(pathlib.Path(folder).glob("*.sql")):
            if f.name in ho_gaya or f.name[:3] > tak:
                continue
            db.execute(f.read_text())
            db.execute("INSERT INTO migrations VALUES (%s)", (f.name,))
            laga.append(f.name)
    return laga

if __name__ == "__main__":
    print("migration:", chalao(*sys.argv[1:]) or "kuch naya nahi")
```
```python file=app/main.py
import json, os, time
from fastapi import FastAPI, Header, HTTPException, Request, Response
from prometheus_client import (CollectorRegistry, Counter, Histogram,
                               generate_latest)
from pydantic import BaseModel, Field
from redis.exceptions import RedisError
from app.db import cache, pool

VERSION = os.environ.get("VERSION", "v1")
R = CollectorRegistry()
KUL = Counter("http_requests_total", "Requests",
              ["route", "status", "version"], registry=R)
DER = Histogram("http_request_duration_seconds", "Der", ["route"],
                registry=R)
app = FastAPI()

@app.middleware("http")
async def naapo(request: Request, call_next):
    shuru, status = time.perf_counter(), 500
    try:
        r = await call_next(request)
        status = r.status_code
        return r
    finally:
        route = getattr(request.scope.get("route"), "path", "anjaan")
        if route not in ("/metrics", "/healthz", "/readyz"):
            KUL.labels(route, status, VERSION).inc()
            DER.labels(route).observe(time.perf_counter() - shuru)

@app.get("/metrics")
def metrics():
    return Response(generate_latest(R), media_type="text/plain")

@app.get("/healthz")
def zinda():
    return {"version": VERSION}

@app.get("/readyz")
def taiyaar():
    with pool.connection(timeout=1) as db:
        db.execute("SELECT 1")
    return {"ok": True}

@app.get("/menu")
def menu():
    try:
        if v := cache.get("menu"):
            return json.loads(v)
    except RedisError:
        pass                              # Redis gira: database se chalo
    with pool.connection() as db:
        m = db.execute("SELECT naam, rs FROM menu ORDER BY naam").fetchall()
    try:
        cache.set("menu", json.dumps(m), ex=60)
    except RedisError:
        pass
    return m

class Order(BaseModel):
    dish: str
    qty: int = Field(gt=0, le=20)
    note: str | None = Field(None, max_length=200)

@app.post("/orders", status_code=201)
def order(o: Order, idempotency_key: str = Header(max_length=64)):
    with pool.connection() as db:         # poora ek transaction
        row = db.execute("""
            INSERT INTO orders (key, dish, qty, rs)
            SELECT %s, naam, %s, rs * %s FROM menu WHERE naam = %s
            ON CONFLICT (key) DO NOTHING RETURNING id, rs""",
            (idempotency_key, o.qty, o.qty, o.dish)).fetchone()
        if row is None:
            p = db.execute("SELECT id, rs, dish, qty FROM orders"
                           " WHERE key = %s", (idempotency_key,)).fetchone()
            if p is None:
                raise HTTPException(404, "yeh dish nahi hai")
            if (p["dish"], p["qty"]) != (o.dish, o.qty):
                raise HTTPException(409, "yeh key doosre order ki hai")
            return {"id": p["id"], "rs": p["rs"]}
        if VERSION != "v1":               # v2 ka naya kaam
            db.execute("UPDATE orders SET note = %s WHERE id = %s",
                       (o.note, row["id"]))
        db.execute("INSERT INTO outbox (order_id) VALUES (%s)",
                   (row["id"],))
    return row
```
```python file=app/worker.py
"""outbox -> Redis Stream -> rasoi. Dohraav aaye to bhi ek hi baar."""
import redis
from app.db import cache, pool

def dakiya():
    with pool.connection() as db:
        rows = db.execute("""SELECT id, order_id FROM outbox WHERE NOT gaya
            ORDER BY id LIMIT 1000 FOR UPDATE SKIP LOCKED""").fetchall()
        for r in rows:
            cache.xadd("orders", {"order_id": r["order_id"]})
        db.execute("UPDATE outbox SET gaya = true WHERE id = ANY(%s)",
                   ([r["id"] for r in rows],))
    return len(rows)

def rasoi():
    try:
        cache.xgroup_create("orders", "rasoi", id="0", mkstream=True)
    except redis.ResponseError:
        pass                                      # pehle se hai
    naye = dohre = 0
    while res := cache.xreadgroup("rasoi", "w1", {"orders": ">"},
                                  count=100):
        for mid, d in res[0][1]:
            with pool.connection() as db:
                c = db.execute("INSERT INTO rasoi VALUES (%s)"
                               " ON CONFLICT DO NOTHING", (d["order_id"],))
            naye += c.rowcount
            dohre += 1 - c.rowcount
            cache.xack("orders", "rasoi", mid)
    return naye, dohre

if __name__ == "__main__":
    print("dakiya ne bheje:", dakiya(), "| rasoi (naye, dohre):", rasoi())
    pool.close()
```
Saada rakha hai: atki hui parchi uthana (`XAUTOCLAIM`) aur DLQ Chapter 28 se jodo.

**2. Tests.** Alag schema aur alag Redis number, taaki asli data na chhue:
```python file=tests/conftest.py
import os
import psycopg

url = os.environ["DATABASE_URL"]
with psycopg.connect(url, autocommit=True) as db:
    db.execute("DROP SCHEMA IF EXISTS test CASCADE; CREATE SCHEMA test")
os.environ["DATABASE_URL"] = url + ("&" if "?" in url else "?") \
    + "options=-csearch_path%3Dtest"
os.environ["REDIS_URL"] = os.environ["REDIS_URL"][:-1] + "1"
```
```python file=tests/test_app.py
import pytest
from fastapi.testclient import TestClient
from redis.exceptions import ConnectionError
from app import main, migrate, worker
from app.db import cache, pool

@pytest.fixture(scope="session")
def c():
    cache.flushdb()
    assert migrate.chalao() == ["001_shuru.sql", "002_note.sql"]
    return TestClient(main.app)

def lo(c, key, dish="dosa", qty=2):
    return c.post("/orders", json={"dish": dish, "qty": qty},
                  headers={"idempotency-key": key})

def test_migration_dobara_kuch_nahi(c):
    assert migrate.chalao() == []

def test_order_do_baar_ek_hi(c):
    a, b = lo(c, "k1"), lo(c, "k1")
    assert a.json() == b.json() and a.json()["rs"] == 160
    assert lo(c, "k1", qty=3).status_code == 409

@pytest.mark.parametrize("dish, qty, status", [
    ("pizza", 1, 404), ("dosa", 0, 422), ("dosa", 21, 422)])
def test_galat_order(c, dish, qty, status):
    assert lo(c, f"g-{dish}-{qty}", dish, qty).status_code == status

def test_redis_gira_menu_chala(c, monkeypatch):
    def gira(*a, **k):
        raise ConnectionError
    monkeypatch.setattr(main.cache, "get", gira)
    monkeypatch.setattr(main.cache, "set", gira)
    assert len(c.get("/menu").json()) == 2

def test_menu_cache_se(c):
    c.get("/menu")
    assert cache.ttl("menu") > 0

def test_worker_dohraav_jhele(c):
    lo(c, "w1")
    assert worker.dakiya() >= 1 and worker.dakiya() == 0
    worker.rasoi()
    with pool.connection() as db:
        oid = db.execute("SELECT max(id) AS m FROM orders").fetchone()["m"]
    cache.xadd("orders", {"order_id": oid})        # wahi parchi phir
    assert worker.rasoi() == (0, 1)
```
**3. Repo ke niyam.**
```text file=requirements.txt
fastapi
uvicorn
psycopg[binary,pool]
redis
prometheus-client
pytest
httpx
```
Asli repo mein version aur hash ke saath lock karo (Chapter 14).
```text file=.github/CODEOWNERS
*             @dukaan/backend
/migrations/  @dukaan/data
/k8s/         @dukaan/platform
/.github/     @dukaan/platform
```
```text file=.github/pull_request_template.md
Kya aur kyun:
Kaise jaancha:
- [ ] migration sirf jodti hai (expand)
- [ ] wapas kaise lenge:
```
```json file=.github/ruleset.json
{
  "name": "main", "target": "branch", "enforcement": "active",
  "conditions": {
    "ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}
  },
  "rules": [
    {"type": "deletion"},
    {"type": "non_fast_forward"},
    {"type": "pull_request", "parameters": {
      "required_approving_review_count": 1,
      "dismiss_stale_reviews_on_push": true,
      "require_code_owner_review": true,
      "require_last_push_approval": true,
      "required_review_thread_resolution": true
    }},
    {"type": "required_status_checks", "parameters": {
      "strict_required_status_checks_policy": true,
      "required_status_checks": [{"context": "jaanch"}]
    }}
  ]
}
```
**4. Pipeline.**
```yaml file=.github/workflows/pipeline.yml
name: pipeline
on:
  pull_request:
  push:
    branches: [main]
permissions: {}
env:
  IMAGE: ghcr.io/dukaan/api
jobs:
  jaanch:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    permissions:
      contents: read
    services:
      postgres:
        image: postgres:18
        env: {POSTGRES_PASSWORD: sirf-ci}
        ports: ["5432:5432"]
        options: >-
          --health-cmd pg_isready --health-interval 2s --health-retries 15
      redis:
        image: redis:8
        ports: ["6379:6379"]
    env:
      DATABASE_URL: postgresql://postgres:sirf-ci@localhost:5432/postgres
      REDIS_URL: redis://localhost:6379/0
    steps:
      # v7.0.1
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
        with:
          persist-credentials: false
      # v7.1.0
      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0
        with:
          python-version: "3.14"
          cache: pip
      - run: pip install -r requirements.txt pyyaml
      - run: python scripts/jaanch.py
      - run: python -m pytest -q
  image:
    if: ${{ github.event_name == 'push' }}
    needs: jaanch
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      contents: read
      packages: write
      id-token: write
      attestations: write
    outputs:
      digest: ${{ steps.build.outputs.digest }}
    steps:
      # v7.0.1
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
        with:
          persist-credentials: false
      # v4.8.0
      - uses: docker/login-action@8aa5831fb8d48d8f76594c7ddde61ae58019f550
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      # v7.4.0
      - uses: docker/build-push-action@c3c9e263c25d99ce0380d002d59b67737d91b0dc
        id: build
        with:
          push: true
          tags: ${{ env.IMAGE }}:${{ github.sha }}
      # v4.2.2
      - uses: actions/attest@1e69f48acb82d1966a394da916b4c1698aa569d6
        with:
          subject-name: ${{ env.IMAGE }}
          subject-digest: ${{ steps.build.outputs.digest }}
          push-to-registry: true
  deploy:
    needs: image
    runs-on: ubuntu-latest
    timeout-minutes: 20
    environment: production
    concurrency:
      group: production
      cancel-in-progress: false
    permissions:
      contents: read
      id-token: write
    env:
      DIGEST: ${{ needs.image.outputs.digest }}
    steps:
      # v7.0.1
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
        with:
          persist-credentials: false
      - name: Cluster ki thodi der wali chaabi
        run: ./scripts/login.sh
      - name: Database pehle
        run: ./scripts/migrate.sh "$IMAGE@$DIGEST"
      - name: Canary, phir sab
        run: ./scripts/deploy.sh "$IMAGE@$DIGEST"
```
`login.sh` cloud ke hisaab se alag hai: OIDC se chaabi aur kubeconfig (Chapter 15, aur AWS par AWS book Chapter 18). Woh yahan nahi likha, kyunki bina cloud ke jaanch nahi sakta.
```bash file=scripts/migrate.sh
#!/usr/bin/env bash
set -euo pipefail
export IMAGE="$1"
kubectl -n dukaan delete job migrate --ignore-not-found
envsubst '$IMAGE' < k8s/migrate-job.yaml | kubectl apply -f -
kubectl -n dukaan wait --for=condition=complete job/migrate --timeout=180s
```
```bash file=scripts/deploy.sh
#!/usr/bin/env bash
set -euo pipefail
kubectl -n dukaan set image deployment/api api="$1"
if ! kubectl -n dukaan rollout status deployment/api --timeout=300s; then
  kubectl -n dukaan rollout undo deployment/api
  exit 1
fi
```
Yeh `deploy.sh` saada rolling update hai jo readiness dekhta hai. Cluster par number dekh kar 10/50/100 karne ka kaam Argo Rollouts ya Flagger karte hain (Chapter 17); uska dimaag neeche `canary.py` mein sach mein chalta hai.

**5. Image aur compose.**
```dockerfile file=Dockerfile
# syntax=docker/dockerfile:1
FROM python:3.14-slim AS build
RUN python -m venv /venv
COPY requirements.txt .
RUN /venv/bin/pip install --no-cache-dir -r requirements.txt

FROM python:3.14-slim
ENV PATH=/venv/bin:$PATH PYTHONUNBUFFERED=1
RUN groupadd -g 10001 app && useradd -u 10001 -g app -M app
WORKDIR /app
COPY --from=build /venv /venv
COPY migrations/ migrations/
COPY app/ app/
USER 10001
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```
```text file=.dockerignore
.git
.env*
tests
docs
```
```yaml file=compose.yaml
name: dukaan
services:
  db:
    image: postgres:18
    environment: {POSTGRES_PASSWORD: sirf-local}
    healthcheck:
      test: [CMD-SHELL, pg_isready -U postgres]
      interval: 3s
      retries: 10
  cache: {image: redis:8}
  migrate:
    build: .
    command: [python, -m, app.migrate]
    environment: &env
      DATABASE_URL: postgresql://postgres:sirf-local@db:5432/postgres
      REDIS_URL: redis://cache:6379/0
    depends_on:
      db: {condition: service_healthy}
  api:
    build: .
    environment: *env
    ports: ["127.0.0.1:8000:8000"]
    depends_on:
      migrate: {condition: service_completed_successfully}
```
**6. Kubernetes.**
```yaml file=k8s/base/app.yaml
apiVersion: apps/v1
kind: Deployment
metadata: {name: api}
spec:
  strategy:
    rollingUpdate: {maxUnavailable: 0, maxSurge: 1}
  selector: {matchLabels: {app: api}}
  template:
    metadata: {labels: {app: api}}
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        seccompProfile: {type: RuntimeDefault}
      containers:
        - name: api
          image: ghcr.io/dukaan/api
          ports: [{name: http, containerPort: 8000}]
          envFrom: [{secretRef: {name: api-urls}}]
          readinessProbe: {httpGet: {path: /readyz, port: http}}
          livenessProbe:
            httpGet: {path: /healthz, port: http}
            periodSeconds: 20
          resources:
            requests: {cpu: 100m, memory: 128Mi}
            limits: {memory: 256Mi}
          securityContext:
            allowPrivilegeEscalation: false
            capabilities: {drop: [ALL]}
---
apiVersion: v1
kind: Service
metadata: {name: api}
spec:
  selector: {app: api}
  ports: [{port: 80, targetPort: http}]
```
```yaml file=k8s/base/kustomization.yaml
resources: [app.yaml]
```
```yaml file=k8s/prod/badhna.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata: {name: api}
spec:
  scaleTargetRef: {apiVersion: apps/v1, kind: Deployment, name: api}
  minReplicas: 3
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target: {type: Utilization, averageUtilization: 65}
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata: {name: api}
spec:
  maxUnavailable: 1
  selector: {matchLabels: {app: api}}
```
```yaml file=k8s/prod/kustomization.yaml
namespace: dukaan
resources: [../base, badhna.yaml]
```
```yaml file=k8s/migrate-job.yaml
apiVersion: batch/v1
kind: Job
metadata: {name: migrate, namespace: dukaan}
spec:
  backoffLimit: 1
  activeDeadlineSeconds: 150
  template:
    spec:
      restartPolicy: Never
      securityContext: {runAsNonRoot: true, runAsUser: 10001}
      containers:
        - name: migrate
          image: ${IMAGE}
          command: [python, -m, app.migrate]
          envFrom: [{secretRef: {name: api-urls}}]
```
**7. Nazar aur runbook.**
```yaml file=nazar/niyam.yml
groups:
  - name: api
    rules:
      - alert: ApiBudgetTezJalRaha
        expr: |
          sum(rate(http_requests_total{status=~"5.."}[1h]))
            / sum(rate(http_requests_total[1h])) > (14.4 * 0.001)
          and
          sum(rate(http_requests_total{status=~"5.."}[5m]))
            / sum(rate(http_requests_total[5m])) > (14.4 * 0.001)
        labels: {severity: page}
        annotations:
          summary: "API: mahine ka budget do din mein khatam"
          runbook: docs/runbook.md#ApiBudgetTezJalRaha
```
```text file=docs/runbook.md
## ApiBudgetTezJalRaha
1. Kis route par, kis version par? Dashboard "api".
2. Abhi deploy hua? kubectl -n dukaan rollout undo deployment/api
3. /readyz fail? Database dekho. /menu dheema? Redis dekho.
4. 15 minute mein theek nahi: incident kholo.
```
**8. Repo ka chowkidaar.** Aathvi jaanch incident se aayi:
```python file=scripts/jaanch.py
import json, pathlib, re, sys
import yaml

P = pathlib.Path
wf = P(".github/workflows/pipeline.yml").read_text()
flow = yaml.safe_load(wf)
jobs = flow["jobs"]
owners = P(".github/CODEOWNERS").read_text()
rules = {r["type"]: r.get("parameters", {}) for r in
         json.loads(P(".github/ruleset.json").read_text())["rules"]}
alerts = [r for g in yaml.safe_load(P("nazar/niyam.yml").read_text())
          ["groups"] for r in g["rules"] if "alert" in r]
kadam = [s.get("run", "") for s in jobs["deploy"]["steps"]]

def pehle(a, b):
    i = [n for n, k in enumerate(kadam) if a in k]
    j = [n for n, k in enumerate(kadam) if b in k]
    return bool(i and j) and i[0] < j[0]

def runbook_hai(r):
    f, _, naam = r["annotations"].get("runbook", "").partition("#")
    return P(f).is_file() and f"## {naam}" in P(f).read_text()

JAANCH = {
    "actions SHA par pin": all(
        re.search(r"@[0-9a-f]{40}$", u)
        for u in re.findall(r"uses: (\S+)", wf)),
    "permissions band se shuru": flow["permissions"] == {},
    "digest se deploy": "digest" in jobs["image"]["outputs"]
        and "@$DIGEST" in " ".join(kadam),
    "migration sirf jodti hai": not any(
        re.search(r"\b(DROP|RENAME|TRUNCATE)\b", f.read_text(), re.I)
        for f in P("migrations").glob("*.sql")),
    "khatarnak folder ke maalik": all(
        f"/{d}/" in owners for d in ("migrations", "k8s", ".github")),
    "zaroori check sach mein hai": all(
        c["context"] in jobs for c in
        rules["required_status_checks"]["required_status_checks"]),
    "har alarm ka runbook": all(map(runbook_hai, alerts)),
    "migration deploy se pehle": pehle("migrate.sh", "deploy.sh"),
}
for naam, ok in JAANCH.items():
    print("OK  " if ok else "FAIL", naam)
sys.exit(not all(JAANCH.values()))
```
Sab files tools se jaancho:
```vsh
export KUBECONFIG=/dev/null
python scripts/jaanch.py
git init -q && actionlint && echo "pipeline: theek"
yamllint -d relaxed nazar compose.yaml && echo "yaml: theek"
bash -n scripts/migrate.sh && bash -n scripts/deploy.sh && echo "sh: theek"
kubectl kustomize k8s/prod | grep '^kind'
```
Chowkidaar sach mein pakadta hai? Ek kharab migration daal kar dekho:
```vsh
echo "ALTER TABLE orders DROP COLUMN note;" > migrations/003_hatao.sql
python scripts/jaanch.py | grep FAIL
rm migrations/003_hatao.sql
```
**9. Canary.** Dono version chalao, traffic baanto, `/metrics` padho, faisla lo:
```python file=scripts/canary.py
"""python scripts/canary.py v2"""
import os, pathlib, re, socket, subprocess, sys, time
import httpx

LIVE = pathlib.Path("live.txt")
naya, purana = sys.argv[1], LIVE.read_text() if LIVE.exists() else "v1"

def shuru(version):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    p = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port",
         str(port), "--log-level", "critical"],
        env=os.environ | {"VERSION": version, "PYTHONPATH": "."},
        stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}"
    for _ in range(150):
        try:
            if httpx.get(url + "/readyz").status_code == 200:
                break
        except httpx.TransportError:
            pass
        time.sleep(0.05)
    return p, url

def ginti(url):
    kul = fail = 0
    for m in re.finditer(r'^http_requests_total\{.*status="(\d+)".*\} (\S+)',
                         httpx.get(url + "/metrics").text, re.M):
        kul += float(m[2])
        fail += float(m[2]) * (m[1][0] == "5")
    return kul, fail

app = {v: shuru(v) for v in (purana, naya)}
faisla = "live"
try:
    for percent in (10, 50, 100):
        k0, f0 = ginti(app[naya][1])
        toote = 0
        for i in range(200):
            v = naya if i % 100 < percent else purana
            r = httpx.post(app[v][1] + "/orders",
                           json={"dish": "dosa", "qty": 1, "note": "teekha"},
                           headers={"idempotency-key":
                                    f"{os.getpid()}-{percent}-{i}"})
            toote += r.status_code >= 500
        k1, f1 = ginti(app[naya][1])
        kul, dar = k1 - k0, (f1 - f0) / (k1 - k0)
        print(f"{percent:>3}%: {naya} par {kul:.0f} request,"
              f" fail {dar:.0%}, grahak ke {toote} toote")
        if kul < 10 or dar > 0.01:
            faisla = "ROLLBACK"
            break
finally:
    for p, _ in app.values():
        p.terminate()
        p.wait()
if faisla == "live":
    LIVE.write_text(naya)
print(f"{faisla}: ab {LIVE.read_text() if LIVE.exists() else purana} chalu")
sys.exit(faisla != "live")
```
**10. Rihearsal.** Pehle jaan-boojh kar migration bhoolo:
```redis start
```
```vsh fail
python -m app.migrate 001
python scripts/canary.py v2
```
v2 ko `note` khaana chahiye tha jo tha hi nahi. 200 mein se 20 grahak ke order toote, canary na hota to 200. Ab sahi kram:
```vsh
python -m app.migrate
python -m app.migrate
python scripts/canary.py v2
python -m app.worker
python -m app.worker
```
Rollback ka asli imtihaan: naye dhaanche par **purana** code chalna chahiye. Dono version par poore test:
```vsh
for v in v1 v2; do
  echo "$v: $(VERSION=$v python -m pytest -q tests | tail -1 | cut -d' ' -f1-2)"
done
python scripts/canary.py v1
```
**11. Incident ki parchi.**
```text file=docs/incident-001.md
# v2 par order fail (rihearsal), SEV3
Asar     : 200 mein se 20 order fail (nakli grahak).
Kya hua  : v2 `orders.note` mein likhta tha, khaana bana hi nahi tha.
Kyun hone diya:
  - deploy aur migration alag haath se chalte the, kram kahin likha nahi
  - /readyz sirf "database zinda" dekhta tha, dhaancha nahi
Kya achha: canary ne 10% par pakda, wapas apne aap gaya.
Kaam:
  1. jaanch.py: pipeline mein migration deploy se pehle   (ho gaya)
  2. /readyz mein aakhri migration ka naam bhi jaancho    (baaki)
```
```text file=README.md
# Dukaan API
Chalao     : docker compose up --build   (http://127.0.0.1:8000/menu)
Test       : python -m pytest -q         (DATABASE_URL, REDIS_URL chahiye)
Deploy     : PR merge karo, pipeline karegi
Wapas lo   : kubectl -n dukaan rollout undo deployment/api
Gadbad     : docs/runbook.md
Poochho    : @dukaan/backend, database ke liye @dukaan/data
```
**Imaandari ki list:**

- **Sach mein chala:** app, migrations, worker, tests, canary, rollback, `jaanch.py`. Asli PostgreSQL aur Redis par.
- **Tool ne jaancha:** pipeline (`actionlint`), YAML (`yamllint`), shell (`bash -n`), Kubernetes files (`kubectl kustomize`).
- **Sirf likha:** Dockerfile, compose, ruleset ka GitHub par lagna, cluster par deploy, Prometheus ka alarm. Inhe apne khaate mein chala kar hi "ho gaya" bolna.

**Extra:** `contract` tab, jab koi bhi chalta hua version purana khaana na padhta ho, aur rollback ki zaroorat ka samay (jaise do hafte) nikal gaya ho. Alag PR, alag deploy, aur `jaanch.py` ke "sirf jodti hai" niyam mein likhit chhoot, maalik ke naam ke saath.
