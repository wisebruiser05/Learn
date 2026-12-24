### Q24.1
```text
(a) logo.8c1d.png  -> public, max-age=31536000, immutable
(b) news home      -> public, max-age=0, s-maxage=30,
                      stale-while-revalidate=60
(c) bank statement -> private, no-store
(d) index.html     -> no-cache
```
`index.html` ke andar hi naye JS ka naam likha hota hai. Woh purana raha to user ko poori purani app milegi, isliye har baar poochho. ETag se 304 aayega, sasta hai.
### Q24.2
```python
import re

class CDN:
    def __init__(self, server):
        self.server, self.dabba, self.abhi = server, {}, 0

    def bharo(self, path):
        body, cc = self.server(path)
        n = lambda naam: int((re.search(naam + r"=(\d+)", cc) or [0, 0])[1])
        taaza = self.abhi + n("s-maxage")
        self.dabba[path] = (body, taaza,
                            taaza + n("stale-while-revalidate"))
        return body

    def get(self, path):
        if path in self.dabba:
            body, taaza, purana = self.dabba[path]
            if self.abhi < taaza:
                return "HIT", body
            if self.abhi < purana:
                self.bharo(path)          # asli CDN: peeche se, alag
                return "STALE", body
        return "MISS", self.bharo(path)

n = iter(range(1, 9))
cdn = CDN(lambda p: (f"khabar {next(n)}",
                     "s-maxage=10, stale-while-revalidate=20"))
for t in (0, 5, 15, 16, 90):
    cdn.abhi = t
    print(t, *cdn.get("/"))
```
Second 15 par user ko purani khabar turant mili, aur 16 par agle ko nayi. Kisi ko intezaar nahi karna pada, sirf 90 par (bahut der baad) MISS hua.
### Q24.3
```python
class CDN:
    def __init__(self, server):
        self.server, self.dabba = server, {}

    def get(self, path, bhasha):
        chaabi = (path, bhasha)          # Vary: Accept-Language
        if chaabi not in self.dabba:
            self.dabba[chaabi] = self.server(path, bhasha)
            return "MISS", self.dabba[chaabi]
        return "HIT", self.dabba[chaabi]

cdn = CDN(lambda p, b: {"hi": "namaste", "en": "hello"}[b])
for b in ("hi", "en", "hi"):
    print(b, *cdn.get("/", b))
```
Asli browser `hi-IN,hi;q=0.9,en;q=0.8` jaisa lamba header bhejte hain, har ek thoda alag. Isliye CDN par pehle use `hi` ya `en` mein badal lo, warna hazaaron copy banengi. Aksar `/hi/` aur `/en/` alag URL rakhna hi saaf rehta hai.
### Q24.4
1. **Browser**: private window mein kholo. Wahan sahi dikhe to browser ka cache. DevTools > Network mein `Cache-Control` aur "from disk cache" dekho.
2. **CDN**: `curl -I` se `Age` header dekho. Bada number = purani copy. Purge karo.
3. **Redis**: `GET dukaan:v1:user:7` aur `TTL`. Badalne wale code ne chaabi hatayi thi?
4. **App ki memory**: baar-baar refresh par kabhi naya kabhi purana aaye to kisi ek server ke paas purani copy hai.
5. **Database**: `SELECT` karo. Naam badla hi nahi tha? Ya read replica peeche hai?

Refresh se nahi gaya, isliye shak browser par kam, 2 aur 3 par zyada.
### Q24.5
Server ko sirf miss dikhti hai. Pehle 100 mein 10, ab 100 mein 1. Bojh **das guna** kam. Isi tarah ulta bhi: 99% se 98% hona chhota lagta hai par server par bojh doguna ho gaya.
### Q25.1
OTP: String + TTL. Aakhri 10 product: List (`LPUSH` + `LTRIM 0 9`). Like karne wale: Set. Leaderboard: Sorted set. Order events: Stream.
### Q25.2
```redis start
```
```python
import hashlib, hmac, os, secrets
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)

def mohar(phone, code):                      # asli: server ka secret env se
    return hmac.new(b"nakli-secret", f"{phone}:{code}".encode(),
                    hashlib.sha256).hexdigest()

def otp_bhejo(phone):
    code = f"{secrets.randbelow(10**6):06}"
    r.set(f"otp:{phone}", mohar(phone, code), ex=300)
    r.delete(f"otp_galti:{phone}")
    return code                              # asli: SMS se jaye

def otp_jaancho(phone, code):
    n = r.incr(f"otp_galti:{phone}")
    r.expire(f"otp_galti:{phone}", 300, nx=True)
    if n > 3:
        r.delete(f"otp:{phone}")
        return "band, naya mangao"
    rakha = r.get(f"otp:{phone}")
    if not rakha or not hmac.compare_digest(rakha, mohar(phone, code)):
        return "galat"
    # delete ne 1 diya to hum pehle hain
    return "sahi" if r.delete(f"otp:{phone}") else "galat"

code = otp_bhejo("98")
print(otp_jaancho("98", "abc"), otp_jaancho("98", code),
      otp_jaancho("98", code))
code = otp_bhejo("99")
print([otp_jaancho("99", "x") for _ in range(3)], otp_jaancho("99", code))
```
Do log ek saath sahi code bhejein to bhi `delete` sirf ek ko `1` dega. OTP bhejne par bhi alag had lagao (din mein 5), warna SMS ka bill aayega.
### Q25.3
```redis start
```
```python
import os, time
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
KHIDKI = r.register_script("""
local t = redis.call('TIME')
local abhi = t[1] * 1000000 + t[2]
redis.call('ZREMRANGEBYSCORE', KEYS[1], 0, abhi - ARGV[2] * 1000000)
if redis.call('ZCARD', KEYS[1]) >= tonumber(ARGV[1]) then return 0 end
redis.call('ZADD', KEYS[1], abhi, abhi)
redis.call('EXPIRE', KEYS[1], ARGV[2])
return 1""")

ok = lambda: KHIDKI(keys=["khidki:riya"], args=[3, 1])
print([ok() for _ in range(5)])
time.sleep(1.1)
print([ok() for _ in range(4)])
```
Fixed window mein minute ki seema par doguna nikal sakta hai, isme nahi. Keemat: har request ki ek entry memory mein. Bade limit par token bucket sasta hai.
### Q25.4
`get` ne mera value dikhaya. Usi pal taale ki umar khatam, B ne taala le liya. Phir mera `delete` chala aur **B ka taala** khul gaya. Ab C bhi andar. "Dekho aur hatao" ek hi kadam mein chahiye: Lua, ya `DELEX ... IFEQ`.
### Q25.5
`db_se` `KeyError` deta hai, function toot jata hai, aur kuch cache nahi hota. Har galat id seedha database tak jayegi. Koi bot lakhon nakli id bheje to cache ka koi faayda nahi. Yahi **penetration** hai (Chapter 26).
### Q26.1
```redis start
```
```python
import json, os, random
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
NAHI = "__nahi__"

def lao(chaabi, banao, ttl=300):
    mila = r.get(chaabi)
    if mila is not None:
        return None if mila == NAHI else json.loads(mila)
    v = banao()
    if v is None:
        r.set(chaabi, NAHI, ex=30)
    else:
        r.set(chaabi, json.dumps(v), ex=ttl + random.randint(0, ttl // 10))
    return v

ginti = []
def db(uid):
    ginti.append(uid)
    return {7: "Riya"}.get(uid)

for uid in (7, 7, 999, 999, 999):
    print(uid, lao(f"u:{uid}", lambda: db(uid)), end=" | ")
print("\ndatabase gaye:", ginti)
print("umar theek:", 300 <= r.ttl("u:7") <= 330, r.ttl("u:999") <= 30)
```
Naya user bane to uski `u:<id>` chaabi bhi hatao, warna 30 second tak "nahi hai" dikhega.
### Q26.2
```redis start
```
```python
import os, time
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)

class HalkiYaad:
    def __init__(self, umar=1.0, ghadi=time.monotonic):
        self.umar, self.ghadi, self.d, self.redis_gaye = umar, ghadi, {}, 0

    def get(self, chaabi):
        v, khatam = self.d.get(chaabi, (None, 0))
        if self.ghadi() < khatam:
            return v
        self.redis_gaye += 1
        v = r.get(chaabi)
        self.d[chaabi] = (v, self.ghadi() + self.umar)
        return v

r.set("ipl:score", "180/4")
t = [100.0]
yaad = HalkiYaad(ghadi=lambda: t[0])
for i in range(1000):
    yaad.get("ipl:score")
    t[0] += 0.005                       # 1000 maang, 5 second mein
print("1000 maang, Redis gaye:", yaad.redis_gaye)
```
Score 1 second purana ho sakta hai, chalega. `d` ko badhne ki had do (`cachetools.TTLCache` jaisa), warna memory bharegi. redis-py mein client-side caching bhi hai, jisme Redis khud batata hai ki chaabi badli.
### Q26.3
(a) avalanche: sab chaabi ek saath 12 baje mari, jitter lagao. (b) penetration: "nahi hai" cache karo, Bloom, rate limit. (c) hot key: app memory mein 1 second ki copy. Agar chaabi abhi khatam hui thi to stampede bhi. (d) stale data: likhne wala raasta chaabi hatana bhoola, ya daud wali galti.
### Q26.4
```python
import hashlib

def dar(bits, baar=5, log=1000, nakli=10_000):
    patti = 0
    def jagah(x):
        h = hashlib.sha256(str(x).encode()).digest()
        return [int.from_bytes(h[i * 4:i * 4 + 4]) % bits
                for i in range(baar)]
    for u in range(log):
        for j in jagah(u):
            patti |= 1 << j
    return sum(all(patti >> j & 1 for j in jagah(-u))
               for u in range(1, nakli + 1)) / nakli

for bits in (5_000, 10_000, 20_000):
    print(f"{bits:>6} bits, {bits // 8} bytes: {dar(bits):.2%} galat")
```
Bits doguna kiye to galti bahut zyada ghati. Bloom filter se cheez hatayi nahi ja sakti, isliye raat ko naya banao.
### Q26.5
Kam se kam **do** Redis. Ek sirf cache: `allkeys-lru`, persistence ki zaroorat nahi. Doosra session aur queue: `noeviction`, AOF, replica, aur memory par alarm. Bade kaam mein teen alag.
### Q27.1
| App | Persistence | Replica | Eviction | Kyun |
|---|---|---|---|---|
| menu cache | nahi | zaroori nahi | `allkeys-lru` | gaya to phir ban jayega |
| session | AOF | haan + Sentinel | `noeviction` | sab ek saath logout ho jayenge |
| queue | AOF | haan + Sentinel | `noeviction` | parchi gayab = order gayab |
### Q27.2
```python file=ek_second.py
import random, subprocess, tempfile, time
import redis
from redis.backoff import NoBackoff
from redis.retry import Retry

folder, port = tempfile.mkdtemp(), random.randint(20000, 40000)
def shuru():
    p = subprocess.Popen(["redis-server", "--port", str(port), "--save", "",
        "--appendonly", "yes", "--bind", "127.0.0.1", "--dir", folder],
        stdout=subprocess.DEVNULL)
    r = redis.Redis(port=port, retry=Retry(NoBackoff(), 0))
    while True:
        try:
            r.ping()
            return p, r
        except redis.ConnectionError:
            time.sleep(0.05)

p, r = shuru()
for i in range(100):
    r.set(f"k{i}", i)
p.kill(); p.wait()
p, r = shuru()
print("bache:", r.dbsize())
p.kill(); p.wait()
```
```vsh
python ek_second.py
```
Is baar process mara, computer nahi. Redis ne diary Linux/Mac ko de di thi, aur OS zinda tha, isliye data bacha. **Guarantee** itni hi hai: machine ki bijli jaye to lagbhag aakhri 1 second ja sakta hai. "Test mein sab bacha" se yeh mat maan lena ki kabhi nahi jayega.
### Q27.3
1. **Hash tag**: `{user}:1`, `{user}:2`. Par saavdhan: sab user ek hi slot, ek hi node par. Hot node. Hash tag chhote group ke liye (ek user ki apni chaabiyan) rakho.
2. Alag-alag `GET`, pipeline mein. Cluster library har node ke liye alag tukda bana kar bhejti hai. redis-py mein `mget_nonatomic` hai.
### Q27.4
```redis
ACL SETUSER hisaab on >nakli-doosra-password ~report:* +@read
ACL DRYRUN hisaab GET report:kal
ACL DRYRUN hisaab GET user:7
ACL DRYRUN hisaab SET report:kal 0
```
### Q27.5
| Number | Kya karo |
|---|---|
| `used_memory` > 90% of `maxmemory` (queue wala) | jagao, likhna rukne wala hai |
| replica ka connection toota | jagao agar 5 minute se zyada |
| `rejected_connections` badh raha | jagao, users atak rahe hain |
| hit ratio achanak 20% gira | ticket, par database ka alarm saath dekho |
| `SLOWLOG` mein nayi commands | ticket, subah dekho |
### Q28.1
(a) Postgres table: nayi cheez mat jodo. (b) Kafka: kai teams, replay. (c) SQS (+ Lambda). (d) RabbitMQ: routing iska asli kaam hai. Kafka mein region ko chaabi bana kar bhi ho sakta hai, agar Kafka pehle se hai.
### Q28.2
```python
import os
import psycopg

db = psycopg.connect(os.environ["DATABASE_URL"], autocommit=True)
db.execute("""
CREATE TABLE wallet (kaun text PRIMARY KEY, rs int NOT NULL);
CREATE TABLE ho_gaya (event_id text PRIMARY KEY);
INSERT INTO wallet VALUES ('riya', 0)""")

def paisa_aaya(event_id, kaun, rs):
    with db.transaction():
        c = db.execute("INSERT INTO ho_gaya VALUES (%s)"
                       " ON CONFLICT DO NOTHING", (event_id,))
        if c.rowcount == 0:
            return "dohra"
        db.execute("UPDATE wallet SET rs = rs + %s WHERE kaun = %s",
                   (rs, kaun))
        return "juda"

print(paisa_aaya("ev-1", "riya", 100), paisa_aaya("ev-1", "riya", 100))
print(db.execute("SELECT rs FROM wallet").fetchone())
```
Do worker ek saath aaye to doosra `INSERT` pehle ke commit ka intezaar karega, phir `dohra` dega.
### Q28.3
```python
class Topic:
    def __init__(self, hisse):
        self.log, self.n = [[] for _ in range(hisse)], 0

    def bhejo(self, chaabi, baat):
        if chaabi is None:
            h = self.n % len(self.log)
            self.n += 1
        else:
            h = sum(chaabi.encode()) % len(self.log)
        self.log[h].append(baat)

t = Topic(3)
for b in ("order", "paisa", "pahuncha", "rating"):
    t.bhejo(None, b)
print(t.log)
```
Bojh barabar banta, par **kram** gaya: "pahuncha" wala worker tez hua to "order" se pehle chal sakta hai. Log ya click ginna ho to theek, order ki kahani ho to nahi.
### Q28.4
```redis start
```
```python
import os
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)

def wapas_daalo(theek, kitne=100):
    n = 0
    for mid, d in r.xrange("email:dlq", count=kitne):
        naya = theek(dict(d))
        if naya is None:
            continue                       # abhi bhi kharab, yahin rahe
        naya.pop("kyun", None)
        with r.pipeline() as p:            # MULTI: dono saath
            p.xadd("email", naya)
            p.xdel("email:dlq", mid)
            p.execute()
        n += 1
    return n

r.xadd("email:dlq", {"id": "X3", "kisko": "", "kyun": "pata khaali"})
r.xadd("email:dlq", {"id": "X9", "kisko": "", "kyun": "pata khaali"})
pate = {"X3": "dadi"}
print("wapas:", wapas_daalo(
    lambda d: d | {"kisko": pate[d["id"]]} if d["id"] in pate else None))
print([d for _, d in r.xrange("email")], "| DLQ:", r.xlen("email:dlq"))
```
Pehle code ki galti theek karo, phir wapas daalo. Warna sab phir DLQ mein aa jayenge.
### Q28.5
```python
import math
aati, ek = 50, 8
print("worker:", math.ceil(aati / ek))
jami = aati * 600
print("10 minute mein jami:", jami)
print("10 worker:", jami / (10 * ek - aati), "second")
```
7 worker mushkil se barabar chalenge, jami hui parchi kabhi khatam nahi karenge. Isliye thode extra rakho. 10 worker bhi 1000 second, lagbhag 17 minute lenge, kyunki nayi parchi bhi aati rehti hai.
### R5.1
Browser (naam badlo ya umar), CDN (purge, umar), Nginx proxy (umar, file hatao), app ki memory (umar, restart), Redis (`DEL`, TTL), database ke pages (khud sambhalta hai).
### R5.2
`private` sirf browser rakhe. `no-cache` rakho par har baar poochh kar do. `no-store` kahin mat rakho. `s-maxage` saanjhe cache (CDN) ki alag umar.
### R5.3
Stampede: ek garam chaabi mari aur sab database gaye; ek banaye, baaki rukein. Penetration: jo hai hi nahi use maanga; "nahi hai" cache karo, Bloom. Avalanche: bahut chaabi ya poora Redis ek saath gaya; jitter, had, replica.
### R5.4
Doosra worker bhi andar aa jayega, dono likhenge. Bachav: taale ki umar kaam se kaafi zyada (ya chalte waqt badhao), fencing number jise store jaanche, aur paise ke liye database ka `UNIQUE`.
### R5.5
RDB: backup aur jaldi restart, par aakhri kai minute jaate hain. AOF: crash par lagbhag 1 second hi jaye. Replica: machine mare to taiyaar copy. Sentinel: kaun primary hai, yeh khud tay ho. Cluster: data ya likhna ek machine se bada ho.
### R5.6
```redis start
```
```python
import json, os
import redis
from redis.backoff import NoBackoff
from redis.retry import Retry

def cache_ya_db(r, db_fn, chaabi, ttl):
    try:
        if (v := r.get(chaabi)) is not None:
            return json.loads(v)
    except redis.RedisError:
        pass
    v = db_fn()                       # iski galti upar jaane do
    try:
        r.set(chaabi, json.dumps(v), ex=ttl)
    except redis.RedisError:
        pass
    return v

theek = redis.from_url(os.environ["REDIS_URL"])
band = redis.Redis(port=1, retry=Retry(NoBackoff(), 0))
for r in (theek, theek, band):
    print(cache_ya_db(r, lambda: print("db", end=" ") or 80, "dosa", 60))
```
### R5.7
Do jagah likhna hai: database aur queue. (1) Order commit, phir gire: order hai, event kabhi nahi gaya. (2) Event pehle, phir database fail: email gaya, order hai hi nahi. Outbox dono ko ek transaction mein bandhta hai, dakiya baad mein bhejta hai. Dohra sakta hai, isliye consumer idempotent.
### R5.8
6 kaam karenge, 2 khaali baithenge. Kram sirf ek partition ke andar, yaani ek chaabi ke liye.
### P5
```redis start
```
```python file=mela.py
import os
import psycopg
import redis
from psycopg_pool import ConnectionPool

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
pool = ConnectionPool(os.environ["DATABASE_URL"], min_size=2, max_size=10,
                      open=True)

with pool.connection() as db:
    db.execute("""
    CREATE TABLE IF NOT EXISTS jhoola (id int PRIMARY KEY,
        bache int NOT NULL CHECK (bache >= 0));
    CREATE TABLE IF NOT EXISTS tickets (id bigserial PRIMARY KEY,
        user_id text NOT NULL, key text NOT NULL,
        UNIQUE (user_id, key));
    CREATE TABLE IF NOT EXISTS outbox (id bigserial PRIMARY KEY,
        data text NOT NULL, bheja timestamptz);
    CREATE TABLE IF NOT EXISTS email_ho_gaya (eid bigint PRIMARY KEY)""")

BALTI = r.register_script("""
local t = redis.call('TIME')
local abhi = t[1] + t[2] / 1000000
local b = redis.call('HMGET', KEYS[1], 'n', 'kab')
local n = math.min(5, (tonumber(b[1]) or 5)
                      + (abhi - (tonumber(b[2]) or abhi)) * 0.1)
local ok = n >= 1 and 1 or 0
redis.call('HSET', KEYS[1], 'n', n - ok, 'kab', abhi)
redis.call('EXPIRE', KEYS[1], 60)
return ok""")

def purana(db, user, key):
    return db.execute("SELECT id FROM tickets WHERE user_id = %s"
                      " AND key = %s", (user, key)).fetchone()

def kharido(user: str, key: str):
    with pool.connection() as db:
        if t := purana(db, user, key):
            return 200, t[0]
    if not BALTI(keys=[f"had:{user}"]):
        return 429, None
    try:
        with pool.connection() as db:              # ek transaction
            c = db.execute("UPDATE jhoola SET bache = bache - 1"
                           " WHERE id = 1 AND bache > 0")
            if c.rowcount == 0:
                return 409, None
            tid = db.execute(
                "INSERT INTO tickets (user_id, key) VALUES (%s, %s)"
                " RETURNING id", (user, key)).fetchone()[0]
            db.execute("INSERT INTO outbox (data) VALUES (%s)",
                       (f"{user}:{tid}",))
    except psycopg.errors.UniqueViolation:         # wahi key, usi pal
        with pool.connection() as db:
            return 200, purana(db, user, key)[0]
    r.delete("bache")                              # commit ke baad
    return 201, tid

def bache() -> int:
    if (v := r.get("bache")) is None:
        with pool.connection() as db:
            v = db.execute("SELECT bache FROM jhoola").fetchone()[0]
        r.set("bache", v, ex=2)
    return int(v)

def dakiya():
    with pool.connection() as db:
        for eid, data in db.execute(
                "SELECT id, data FROM outbox WHERE bheja IS NULL"
                " ORDER BY id LIMIT 100 FOR UPDATE SKIP LOCKED").fetchall():
            r.xadd("email", {"eid": eid, "data": data})
            db.execute("UPDATE outbox SET bheja = now() WHERE id = %s",
                       (eid,))
```
```python file=worker.py
import redis
from mela import pool, r

def shuru():
    try:
        r.xgroup_create("email", "daak", id="0", mkstream=True)
    except redis.ResponseError:
        pass

def chakkar(bhejo):
    ginti = {"bheje": 0, "dlq": 0, "dohre": 0}
    atki = r.xautoclaim("email", "daak", "w1", min_idle_time=0)[1]
    nayi = r.xreadgroup("daak", "w1", {"email": ">"}, count=100)
    for mid, m in atki + (nayi[0][1] if nayi else []):
        n = r.xpending_range("email", "daak", mid, mid, 1)[0]
        try:
            with pool.connection() as db:
                c = db.execute("INSERT INTO email_ho_gaya VALUES (%s)"
                               " ON CONFLICT DO NOTHING", (int(m["eid"]),))
                if c.rowcount:
                    bhejo(m["data"])        # fail: nishaan bhi wapas
                    ginti["bheje"] += 1
                else:
                    ginti["dohre"] += 1
        except ConnectionError as e:
            if n["times_delivered"] < 3:
                continue                    # ack nahi, phir milegi
            r.xadd("email:dlq", m | {"kyun": str(e)})
            ginti["dlq"] += 1
        r.xack("email", "daak", mid)
    return ginti
```
```python
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from mela import bache, dakiya, kharido, pool, r
from worker import chakkar, shuru

with pool.connection() as db:
    db.execute("INSERT INTO jhoola VALUES (1, 20)")
print("shuru mein bache:", bache())

with ThreadPoolExecutor(25) as ex:
    out = list(ex.map(lambda i: kharido(f"u{i}", "k1"), range(100)))
c = Counter(code for code, _ in out)
with pool.connection() as db:
    n = db.execute("SELECT count(*) FROM tickets").fetchone()[0]
print("bike:", c[201], "| khatam:", c[409], "| database mein:", n)

i = next(i for i, (code, _) in enumerate(out) if code == 201)
print("wahi request dobara:", kharido(f"u{i}", "k1") == (200, out[i][1]))
b = Counter(kharido("bot", f"b{k}")[0] for k in range(10))
print("bot 10 baar:", b[409], "aage gaye,", b[429], "ko 429")

shuru(); dakiya()
kharab = out[i][1]
def email(data):
    if data.endswith(f":{kharab}"):
        raise ConnectionError("pata galat")
kul = Counter()
for _ in range(3):
    kul.update(chakkar(email))
r.xadd("email", {"eid": 10**6, "data": "koi:0"})      # ek event do baar
r.xadd("email", {"eid": 10**6, "data": "koi:0"})
print("email:", dict(kul), "| dohra test:", chakkar(email)["dohre"])
print("bache dikhao:", bache())
pool.close()
```
`WHERE bache > 0` wali `UPDATE` hi asli chowkidaar hai: PostgreSQL ek waqt mein ek hi ko us row par likhne deta hai. Same key do baar aayi to `UNIQUE` toota, poora transaction (ghataya hua ticket bhi) wapas gaya, aur pehla ticket lautaya.

Email mein ek samjhauta hai: `bhejo` ke baad commit se pehle app gire to email dobara jayega. Isliye asli email service ko `eid` idempotency key ki tarah bhejo.

**Extra:** Do dakiye `SKIP LOCKED` ki wajah se alag-alag parchi uthate hain. Redis `DECR` se pehle hi rokna ho to: ginti minus hui to turant 409. Database mein fail hua to `INCR` karke wapas. App beech mein gire to dono alag ho jayenge, isliye har minute ek kaam `SET bache_token` ko database ki ginti se milaye. Sach hamesha database ka.
