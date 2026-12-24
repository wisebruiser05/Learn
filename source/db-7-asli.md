# Part 7: Asli Project ka Database

## 35. Redis: tez register

### Kahani
Chai wale Aman ke paas do cheezein hain. Peeche almari mein **mota bahi-khaata**, jisme har hisaab pakka hai par kholne mein waqt lagta hai. Aur counter par ek **chhoti slate**: "table 4: do chai", "aaj 57 cup". Slate turant padhi jaati hai, par jagah kam hai aur geela kapda lagte hi saaf. PostgreSQL = bahi-khaata. **Redis** = slate.

### Matlab kya hai
- **Redis** = data ko **RAM** (computer ki tez yaad) mein rakhne wala server. Har cheez ek **key** (naam) ke neeche. Table aur JOIN nahi hote.
- **TTL** (time to live) = kitni der baad key khud mit jaye.
- Redis har hukum ek-ek karke chalata hai. Isliye do log ek saath `INCR` karein to bhi ginti sahi.

| Type | Kya hai | Kahan |
|---|---|---|
| **string** | ek key, ek value (text ya number) | cache, ginti, OTP |
| **hash** | ek key ke andar kai khaane | user ka session, cart |
| **list** | line, dono taraf se jodo-nikaalo | chhoti queue, "aakhri 10" |
| **set** | bina kram, har cheez ek hi baar | "aaj kaun aaya", tags |
| **sorted set** | har cheez ke saath number, us kram mein | leaderboard, trending |
| **stream** | aage badhta register, kai worker padhein | ghatnaon ki pakki line |

- **Persistence** = RAM ki cheez disk par bhi rakhna. **RDB** = thodi-thodi der mein poori photo. **AOF** = har likhne wala hukum file mein.
- **Eviction** = RAM bhar gayi to kisko nikaalein, iska niyam.
- **Valkey** = Redis se nikla hua khula (BSD licence) bhai. Is chapter ke hukum wahan bhi yahi hain, par dono ke naye features alag ho rahe hain.

Install: Mac par `brew install redis`, baaki ke liye `redis.io/docs`. Phir `redis-server` chalao aur doosri khidki mein `redis-cli`.

### Code
String, ginti aur TTL:

```redis
SET otp:riya 4821 EX 1
GET otp:riya
INCR chai:aaj
INCRBY chai:aaj 5
# ruko 1.2
GET otp:riya
TTL chai:aaj
SET taala riya NX
SET taala om NX
```

Hash, list, set:

```redis
HSET cart:riya pen 2 copy 1
HINCRBY cart:riya pen 3
HGETALL cart:riya
LPUSH haal:om dekha:bag dekha:pen dekha:copy
LTRIM haal:om 0 1
LRANGE haal:om 0 -1
SADD aaye:somvar riya om zoya
SADD aaye:mangal om zoya kabir
SADD aaye:mangal om
SINTER aaye:somvar aaye:mangal
SCARD aaye:mangal
```

Sorted set aur stream:

```redis
ZADD cricket 45 riya 72 om 60 zoya
ZINCRBY cricket 30 riya
ZRANGE cricket 0 1 REV WITHSCORES
ZREVRANK cricket zoya
XADD orders 1-0 kya chai kitne 2
XADD orders 2-0 kya samosa kitne 4
XGROUP CREATE orders rasoi 0
XREADGROUP GROUP rasoi aman COUNT 1 STREAMS orders >
XPENDING orders rasoi
XACK orders rasoi 1-0
XPENDING orders rasoi
```

Ab sabse zaroori sawaal: **bijli gayi to?** Do server chalate hain, ek bina AOF, ek AOF ke saath. Dono mein likh kar process ko zabardasti maar dete hain (`kill -9`):

```text file=a.conf
port 16391
dir kachcha
daemonize yes
pidfile /tmp/dukaan-a.pid
```

```text file=b.conf
port 16392
dir pakka
daemonize yes
pidfile /tmp/dukaan-b.pid
appendonly yes
```

```vsh
mkdir -p kachcha pakka
redis-server a.conf > log.txt; redis-server b.conf >> log.txt
sleep 0.5
redis-cli -p 16391 SET hisaab 500
redis-cli -p 16392 SET hisaab 500
sleep 1.2
kill -9 $(cat /tmp/dukaan-a.pid) $(cat /tmp/dukaan-b.pid); sleep 0.3
redis-server a.conf >> log.txt; redis-server b.conf >> log.txt
sleep 0.5
redis-cli -p 16391 EXISTS hisaab
redis-cli -p 16392 GET hisaab
redis-cli -p 16391 SHUTDOWN NOSAVE; redis-cli -p 16392 SHUTDOWN NOSAVE
```

RAM bhar jaye to? Do niyam aazmate hain. Is block se pehle `REDIS_URL` environment mein rakha hai:

```python
import os, redis

r = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)

def bharo(niyam):
    r.flushdb()
    had = r.info("memory")["used_memory"] + 1_500_000
    r.config_set("maxmemory-policy", niyam)
    r.config_set("maxmemory", had)
    pehle = r.info("stats")["evicted_keys"]
    r.set("garam", "sab yahi maangte hain")
    for _ in range(3000):
        r.get("garam")
    try:
        for n in range(3000):
            r.set(f"cheez:{n}", "x" * 1000)
        haal = "saari 3000 likhi gayin"
    except redis.exceptions.OutOfMemoryError:
        haal = "likhna ruk gaya: OutOfMemoryError"
    nikaali = r.info("stats")["evicted_keys"] - pehle
    print(f"{niyam}: {haal} | purani nikaali: {nikaali > 0}"
          f" | garam bachi: {r.exists('garam') == 1}")

bharo("noeviction")
bharo("allkeys-lfu")
r.config_set("maxmemory", 0)
```

### Line by line
- Har line ek type. `EX 1` = 1 second ka TTL. 1.2 second baad `(nil)` = key hai hi nahi.
- `TTL` ne `-1` diya: key hai par **kabhi nahi mitegi**. `-2` matlab key hi nahi.
- `SET ... NX` = "sirf tab jab pehle se na ho". Riya ko `OK`, Om ko `(nil)`. Taala (lock) isi se banega, Chapter 36 mein.
- `LTRIM 0 1` = sirf naye do rakho. "Aakhri 10 dekhi cheezein" isi tarah.
- `SADD aaye:mangal om` ne `0` diya: om pehle se tha. `SINTER` = dono din kaun aaya.
- `ZREVRANK` 0 se ginta hai: `2` = teesra number.
- Stream mein `aman` ko order 1 mila. `XPENDING` ne bataya ki 1 kaam liya gaya par poora nahi hua. `XACK` ke baad 0. Worker beech mein mar jaye to kaam pending mein bacha rehta hai, list mein kho jata.
- `kill -9` ke baad: bina AOF wale ke paas `hisaab` hai hi nahi (`0`), AOF wale ne `500` lautaya. AOF aam taur par disk par har second pakka likhta hai (`appendfsync everysec`), yaani bijli jaane par lagbhag 1 second ka data phir bhi ja sakta hai.
- `noeviction` (default) mein RAM bhari to likhna **error**. `allkeys-lfu` ne kam use hui keys nikaal kar jagah banayi, aur jo baar-baar maangi gayi woh bachi. `allkeys-lru` = jo sabse der se use nahi hui use nikaalo.

### Galti mat karna
- `KEYS *` production mein mat chalao. Redis ek waqt mein ek hukum chalata hai, lakhon keys par sab ruk jayenge. `SCAN` lo (thoda-thoda).
- Cache wali key bina TTL ke mat rakho, aur cache wale server par `maxmemory` aur eviction ka niyam zaroor. Queue ya session wale Redis par eviction **nahi**, warna kisi ka kaam chupke se gayab. Isliye dono ko **alag** Redis do.
- Ek key mein 50 MB mat bharo. Use laane aur mitane mein baaki sab line mein khade.
- Redis ko internet par bina password khula mat chhodo. Andar ke network mein rakho, ACL user aur TLS lagao.

### Yaad rakho
Slate tez hai, bahi-khaata pakka. Jo kho jaye to rona aaye, uska asli ghar PostgreSQL.

### Practice
Q35.1 In paanch ke liye type chuno: OTP, cart, "aaj kitne alag log aaye", trending videos, email bhejne ki line.
Q35.2 OTP banao: 2 galat koshish ke baad mit jaye. Key aur hukum likho aur chalao.
Q35.3 Har khaane ka apna TTL: hash mein `HEXPIRE` se ek khaana 1 second mein mitao, baaki rahe.
Q35.4 1000 `SET` ek-ek karke aur pipeline se. Dono mein network ke kitne chakkar? Code likho aur pipeline chalao.
Q35.5 RDB aur AOF: session, cache aur queue ke liye kya on karoge?

## 36. Cache ke nuskhe

### Kahani
Halwai Riya har grahak ke liye taazi jalebi nahi talti. Subah 50 bana kar **thaal** mein rakhti hai. Do mushkil hain. Baasi jalebi kab phenke? Aur thaal khaali hote hi 100 grahak ek saath chillayein to kadhai ek hi hai, 100 nahi.

### Matlab kya hai
- **Cache-aside** = pehle cache dekho. Nahi mila (**miss**) to database se lao, cache mein rakho. Sabse aam tareeka.
- **Write-through** = likhte waqt database **aur** cache dono mein daalo. Padhna hamesha tez, par jo koi nahi padhta woh bhi cache mein.
- **Invalidation** = data badla to cache ki purani copy hatana.
- **Stampede** = mashhoor key mit gayi aur hazaar request ek saath database par toot padi. Bachav: ek hi banda banaye, baaki rukein.
- **Jitter** = TTL mein thoda random jodna, taaki 1000 keys ek hi second mein na mitein.
- **Hot key** = ek hi key par itni bheed ki Redis ka woh server thak jaye. Bachav: app ki apni memory mein 1-2 second ka chhota cache.
- **Lock** (taala) = ek kaam ek waqt mein ek hi server kare.
- **Rate limit** = "ek minute mein 5 baar se zyada nahi".
- **Hit rate** = 100 mein se kitni baar cache mein mil gaya.

### Code
```redis start
```

Pehle ek chhota auzaar, jo aage ke blocks bhi lenge:

```python file=dukaan_cache.py
import json, os, random
import psycopg, redis

r = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
db = psycopg.connect(os.environ["DATABASE_URL"], autocommit=True)
ginti = {"db": 0}                      # database kitni baar chala

def db_se(id: int) -> dict | None:
    ginti["db"] += 1
    row = db.execute("SELECT id, naam, rs FROM cheez WHERE id = %s",
                     (id,)).fetchone()
    return row and {"id": row[0], "naam": row[1], "rs": row[2]}

def lao(id: int, ttl: int = 300) -> dict | None:
    key = f"cheez:v1:{id}"
    if (mila := r.get(key)) is not None:
        return json.loads(mila)
    data = db_se(id)
    # "nahi hai" bhi yaad rakho, par thodi der: warna galat id
    # baar-baar bhej kar koi database thaka dega
    der = ttl + random.randint(0, ttl // 10) if data else 30
    r.set(key, json.dumps(data), ex=der)
    return data

def daam_badlo(id: int, rs: int) -> None:
    db.execute("UPDATE cheez SET rs = %s WHERE id = %s", (rs, id))
    r.delete(f"cheez:v1:{id}")         # pehle database, phir mitao
```

```python
from dukaan_cache import db, r, lao, daam_badlo, ginti

db.execute("CREATE TABLE cheez (id int PRIMARY KEY, naam text, rs int)")
db.execute("INSERT INTO cheez VALUES (1, 'jalebi', 20), (2, 'laddoo', 15)")

print(lao(1), "| db:", ginti["db"])
print(lao(1), "| db:", ginti["db"])
db.execute("UPDATE cheez SET rs = 25 WHERE id = 1")   # cache ko nahi bataya!
print("purana:", lao(1)["rs"])
daam_badlo(1, 30)
print("sahi:", lao(1)["rs"], "| db:", ginti["db"])
print([lao(99) for _ in range(5)], "| db:", ginti["db"])
print("TTL 300 se 330 ke beech:", 290 < r.ttl("cheez:v1:1") <= 330)
```

**Stampede**: thaal khaali, 20 grahak ek saath. Pehle bina taale, phir taale ke saath:

```python
import os, time
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
import redis

r = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
bana, gin = 0, Lock()

def mehnga():                           # 0.2 second ki dheemi query maan lo
    global bana
    with gin:
        bana += 1
    time.sleep(0.2)
    return "top 10 mithai"

def seedha(_):
    if (x := r.get("top")) is None:
        x = mehnga()
        r.set("top", x, ex=60)
    return x

def taale_se(_):
    for _ in range(100):
        if (x := r.get("top")) is not None:
            return x
        if r.set("top:taala", "1", nx=True, ex=5):   # sirf ek jeetega
            x = mehnga()
            r.set("top", x, ex=60)
            r.delete("top:taala")
            return x
        time.sleep(0.02)
    raise TimeoutError("cache nahi bana")

for kaam in (seedha, taale_se):
    r.delete("top")
    bana = 0
    with ThreadPoolExecutor(20) as p:
        jawab = set(p.map(kaam, range(20)))
    print(f"{kaam.__name__}: 20 grahak, query {bana} baar, jawab {jawab}")
```

**Lock** theek se: taala lagane wala hi khole. Kaam lamba chala aur taala khud khatam ho gaya to doosre ka taala mat kholna!

```python
import os, uuid, redis

r = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)

KHOLO = r.register_script("""
if redis.call('GET', KEYS[1]) == ARGV[1] then
  return redis.call('DEL', KEYS[1])
end
return 0""")                            # jaanch aur mitana ek saath

def taala(naam, ms):
    nishaan = str(uuid.uuid4())
    return nishaan if r.set(naam, nishaan, nx=True, px=ms) else None

a = taala("report", 5000)
print("A ko mila:", a is not None, "| B ko mila:", taala("report", 5000))
r.delete("report")                      # maan lo A ka waqt khatam hua
b = taala("report", 5000)
print("A ne B ka taala khola?", KHOLO(keys=["report"], args=[a]))
print("B ne apna khola?", KHOLO(keys=["report"], args=[b]))
```

**Rate limit** aur **leaderboard**:

```python
import os, redis

r = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)

def chalega(kaun: str, abhi: int, had: int = 3, khidki: int = 60) -> bool:
    key = f"had:{kaun}:{abhi // khidki}"    # har minute ki nayi key
    with r.pipeline(transaction=True) as p:
        n, _ = p.incr(key).expire(key, khidki * 2).execute()
    return n <= had

print([chalega("riya", t) for t in (0, 10, 20, 30, 61)])
print("om alag hai:", chalega("om", 30))

for naam, run in [("riya", 40), ("om", 55), ("zoya", 48), ("riya", 30)]:
    r.zincrby("cricket:hafta1", run, naam)
top = r.zrange("cricket:hafta1", 0, 2, desc=True, withscores=True)
for n, (naam, run) in enumerate(top, 1):
    print(n, naam, int(run))
print("om ka number:", r.zrevrank("cricket:hafta1", "om") + 1)
```

### Line by line
- Pehli baar `db: 1`, doosri baar bhi `db: 1`: jawab cache se aaya.
- Seedhe UPDATE ke baad cache ne `20` hi diya. **Cache ko khud pata nahi chalta.** `daam_badlo` ne key mitayi to `30` aaya.
- Id 99 hai hi nahi. Paanch baar maanga, database ek hi baar chala, kyunki `null` bhi yaad rakha.
- `v1` key mein kyun? Kal JSON ki shakl badli to `v2` kar do. Purana code purani key padhega, naya nayi.
- Stampede: seedha wale ne 20 baar query chalayi, taale wale ne 1 baar. Baaki 19 ne ruk kar taiyaar jawab liya.
- Lock: A ka nishaan galat tha, isliye `0`. "Dekho aur mitao" Lua script mein ek saath hota hai, beech mein koi nahi ghus sakta.
- `abhi // khidki`: 0, 10, 20 second chale, 30 par mana, 61 par nayi khidki. Yeh **fixed window** hai. Kami: 59 aur 61 second par mila kar dugni request nikal sakti hai. **Sliding window** (sorted set mein har request ka waqt) ya token bucket isse theek karta hai.
- `zincrby` do baar mila to riya 70 par pahunchi.

Write-through ka code bas itna alag hai: `daam_badlo` mein `r.delete` ki jagah `r.set` nayi value ke saath. Par do log ek saath likhein to database mein ek ki value aur cache mein doosre ki reh sakti hai. Isliye aam taur par **mitana** behtar.

### Galti mat karna
- "Pehle cache mitao, phir database badlo" mat karo. Beech mein koi purana padh kar wapas cache mein rakh dega. Pehle database, COMMIT, phir mitao. Tab bhi chhota sa mauka bachta hai, isliye TTL hamesha.
- Redis band ho gaya to app band nahi honi chahiye. Chhota timeout rakho aur seedha database se do. Par sochna: kya database itni bheed akele jhelega?
- Redis ka lock paise ke liye kaafi nahi hai. Process so gaya, taala khatam, doosra ghus gaya. Asli guard database mein rakho: UNIQUE, CHECK, `FOR UPDATE`.
- User ka apna data cache kiya to key mein user id. Warna Riya ka bill Om ko dikhega.
- Cache pehle din se mat lagao. Pehle query theek karo (Chapter 38). Cache dheemi query ko chhupata hai, theek nahi karta.

### Yaad rakho
Padho: cache, phir database. Likho: database, phir cache mitao. TTL hamesha.

### Practice
Q36.1 `lao()` mein Redis band hone par bhi jawab aaye. Kaise? Code likho aur galat port se jaancho.
Q36.2 Sliding window rate limit sorted set se: 60 second mein 3.
Q36.3 "Top 10 mithai" 5 minute tak purani chalegi, "bank balance" ek pal bhi nahi. Dono ka cache plan likho.
Q36.4 Hot key ke liye app ki memory mein 2 second ka chhota cache likho. Ghadi bahar se lo.
Q36.5 Hit rate 30% hai. Teen wajah aur kaise pata karoge?

## 37. Connection pool aur ORM

### Kahani
Bank mein 8 clerk hain. 500 log ek saath andar ghus jayein to kisi ka kaam jaldi nahi hota, bas dhakka-mukki. Darwaze par guard khada karo: 8 andar, baaki **line** mein. Sabka kaam jaldi hota hai. Pool wahi guard hai. Aur **ORM** woh munshi hai jo tumhari baat ko bank ke form mein bhar deta hai.

### Matlab kya hai
- **Connection pool** = pehle se khule, dobara use hone wale connections (Chapter 33).
- **Pool size** = ek saath kitne. PostgreSQL mein har connection ka apna process hai, isliye ginti ki keemat hai.
- **PgBouncer** = app aur database ke beech ka alag guard. 50 app server ke hazaar connection leta hai, database par sirf 20 kholta hai.
- **ORM** (Object Relational Mapper) = Python class ↔ table. **SQLAlchemy** Python ka sabse jaana-maana ORM.
- **Engine** = pool ka maalik, poori app mein ek. **Session** = ek kaam (ek request) ki diary, jo ant mein `COMMIT` hoti hai.
- **N+1** = 1 query se list, phir har row ke liye 1 aur. 100 order = 101 query.
- **Lazy loading** = rishte wala data tabhi lao jab chhua jaye. N+1 ki jad yahi hai.

**Pool kitna bada?** Ek seedha hisaab:

```text
ek saath chahiye = har second kitni query-transaction x har ek kitni der
200 transaction/second x 0.02 second = 4 connection
Thoda extra rakho: 8 ya 10. Phir naapo.

Kul = (app ke process) x (pool_size + max_overflow)
4 server x 4 worker x (5 + 10) = 240    <- PostgreSQL ka default max 100!
```

### Code
Pool bhar jaye to kya hota hai:

```python
import os
from sqlalchemy import create_engine, text
from sqlalchemy.exc import TimeoutError as PoolBhara

url = os.environ["DATABASE_URL"].replace(
    "postgresql://", "postgresql+psycopg://")
engine = create_engine(url, pool_size=2, max_overflow=0, pool_timeout=0.5,
                       pool_pre_ping=True)

a, b = engine.connect(), engine.connect()      # dono andar
try:
    engine.connect()                           # teesra line mein
except PoolBhara:
    print("0.5 second ruka, phir mana")
a.close()                                      # wapas diya
with engine.connect() as c:
    print("ab mila:", c.execute(text("SELECT 'namaste'")).scalar())
b.close()
print("andar kitne:", engine.pool.checkedout())
```

Ab tables ko class banate hain:

```python file=models.py
import os
from decimal import Decimal
from sqlalchemy import ForeignKey, Numeric, create_engine
from sqlalchemy.orm import (DeclarativeBase, Mapped, mapped_column,
                            relationship)

class Base(DeclarativeBase):
    pass

class Grahak(Base):
    __tablename__ = "grahak"
    id: Mapped[int] = mapped_column(primary_key=True)
    naam: Mapped[str]
    orders: Mapped[list["Order"]] = relationship(back_populates="grahak")

class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    grahak_id: Mapped[int] = mapped_column(ForeignKey("grahak.id"),
                                           index=True)
    rs: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    grahak: Mapped[Grahak] = relationship(back_populates="orders")

engine = create_engine(os.environ["DATABASE_URL"].replace(
    "postgresql://", "postgresql+psycopg://"))
```

N+1 ko aankhon se dekho. Har query par ek ghanti lagayi hai:

```python
from sqlalchemy import event, select
from sqlalchemy.exc import InvalidRequestError
from sqlalchemy.orm import Session, joinedload, raiseload, selectinload
from models import Base, Grahak, Order, engine

Base.metadata.create_all(engine)      # asli project mein: migration
with Session(engine) as s, s.begin():
    s.add_all(Grahak(naam=f"g{n}", orders=[Order(rs=10 * n), Order(rs=5)])
              for n in range(1, 21))

gine = []
event.listen(engine, "before_cursor_execute",
             lambda conn, cur, sql, *_: gine.append(sql))

def chalao(naam, query):
    gine.clear()
    with Session(engine) as s:
        kul = sum(o.rs for g in s.scalars(query) for o in g.orders)
    print(f"{naam}: {len(gine)} query, kul {kul}")

chalao("bina soche", select(Grahak))
chalao("selectinload", select(Grahak).options(selectinload(Grahak.orders)))
try:
    chalao("raiseload", select(Grahak).options(raiseload(Grahak.orders)))
except InvalidRequestError as e:
    print("raiseload:", str(e).split(";")[0][:60])

with Session(engine) as s:             # ulta rishta: ek JOIN kaafi
    gine.clear()
    q = select(Order).options(joinedload(Order.grahak)).limit(3)
    print([o.grahak.naam for o in s.scalars(q.order_by(Order.id))],
          len(gine), "query")
```

Report ho to ORM mat ghaseeto, SQL likho. Aur paise ka kaam ek transaction mein:

```python
from sqlalchemy import select, text
from sqlalchemy.orm import Session
from models import Order, engine

REPORT = text("""
    SELECT g.naam, sum(o.rs) AS kul FROM grahak g
    JOIN orders o ON o.grahak_id = g.id
    GROUP BY g.id HAVING sum(o.rs) >= :kam
    ORDER BY kul DESC LIMIT 2""")
with Session(engine) as s:
    for r in s.execute(REPORT, {"kam": 100}):
        print(r.naam, r.kul)

def chhoot(order_id: int, rs: int) -> str:
    try:
        with Session(engine) as s, s.begin():       # COMMIT ya ROLLBACK
            o = s.scalars(select(Order).where(Order.id == order_id)
                          .with_for_update()).one()  # row par taala
            o.rs -= rs
            s.flush()                               # UPDATE abhi gaya
            if o.rs < 0:
                raise ValueError("daam 0 se neeche")
        return "pakka"
    except ValueError as e:
        return f"wapas: {e}"

print(chhoot(1, 4), "|", chhoot(1, 100))
with Session(engine) as s:
    print("order 1:", s.get_one(Order, 1).rs)
```

Pool ka ek chhupa khatra: connection **jhootha bartan** hai. Pichhle user ki setting usi par reh jaati hai.

```python
import os
from psycopg_pool import ConnectionPool

with ConnectionPool(os.environ["DATABASE_URL"], min_size=1, max_size=1,
                    open=True) as pool:
    with pool.connection() as c:                # Riya ki request
        c.execute("SELECT set_config('app.kaun', 'riya', false)")
    with pool.connection() as c:                # Om ki request
        print("false:", c.execute(
            "SELECT current_setting('app.kaun', true)").fetchone())
        c.execute("RESET app.kaun")
    with pool.connection() as c:
        c.execute("SELECT set_config('app.kaun', 'riya', true)")
    with pool.connection() as c:
        print("true:", c.execute(
            "SELECT current_setting('app.kaun', true)").fetchone())
```

PgBouncer ki config aisi dikhti hai. Yahan chalayi nahi gayi, isliye output nahi hai:

```ini norun
[databases]
dukaan = host=10.0.0.5 port=5432 dbname=dukaan

[pgbouncer]
listen_addr = 0.0.0.0
listen_port = 6432
auth_type = scram-sha-256
auth_file = /etc/pgbouncer/userlist.txt
pool_mode = transaction      ; COMMIT hote hi connection doosre ko
default_pool_size = 20       ; database par kitne
max_client_conn = 1000       ; app ki taraf se kitne
```

### Line by line
- `max_overflow=0`: 2 se zyada kabhi nahi. Teesre ko `pool_timeout` ke baad error. Yeh achhi baat hai: poori app atakne se behtar ek saaf error.
- `pool_pre_ping=True` = dene se pehle dekho ki connection zinda hai. Database restart hua to purane connection par pehli request nahi giregi.
- "bina soche": 1 query grahak ki, phir 20 aur. Kul 21. `selectinload` ne 2 mein kaam kiya: doosri query ne `WHERE grahak_id IN (...)` se sab orders ek saath laaye.
- `raiseload` = "bhoole se bhi alag query mat chalana, error do". Test mein laga do to N+1 usi din pakda jayega.
- Kai wali taraf (`orders`) ke liye `selectinload`, ek wali taraf (`grahak`) ke liye `joinedload`.
- `chhoot(1, 100)`: UPDATE ja chuka tha, par `ValueError` par `s.begin()` ne ROLLBACK kiya. Order 1 par sirf pehli chhoot lagi.
- `set_config(..., false)` = session bhar ke liye: Om ki request ko `riya` mila! `true` = sirf is transaction tak, baad mein khaali. RLS (Chapter 40) mein yeh farak ek data leak hai.

**ORM ya raw SQL?**

| Kaam | Kya lo |
|---|---|
| ek row lao, badlo, jodo | ORM |
| list + uske rishte | ORM, `selectinload` ke saath |
| report, window function, CTE | raw SQL (`text`) |
| lakhon rows daalna | `COPY` ya bulk insert |
| lakhon rows badalna | ek `UPDATE ... WHERE`, loop nahi |

### Galti mat karna
- Transaction khula rakh kar bahar ki API mat bulao. Payment company 5 second soyi to connection aur taala dono 5 second band. Aisa connection `idle in transaction` dikhta hai. Server par `idle_in_transaction_session_timeout` lagao.
- PgBouncer ke `transaction` mode mein session wali cheezein toot jaati hain: `SET`, `LISTEN`, session advisory lock. Aur Alembic jaisa migration tool seedha database se jodo.
- Serverless (Lambda) mein har instance ka apna pool hota hai. 500 instance = 500 connection. Wahan bahar ka pooler zaroori.
- ORM ki query kabhi dekhi hi nahi? Development mein `create_engine(..., echo=True)` se har SQL chhapta hai.

### Yaad rakho
Chhota pool, chhoti transaction. ORM likho, par SQL dekho.

### Practice
Q37.1 6 server, har ek par 3 worker, `pool_size=5`, `max_overflow=5`. Sabse zyada kitne connection? PostgreSQL ka max 100 hai. Kya karoge?
Q37.2 Ek test likho jo fail ho agar function 3 se zyada query chalaye.
Q37.3 20 orders ka daam 10% badhao: ORM loop se aur ek UPDATE se. Queries gino.
Q37.4 `version_id_col` se optimistic lock: do session ek hi order badlein. Doosre ko kya mila?
Q37.5 App har shaam 7 baje "pool timeout" deti hai. Kya-kya dekhoge, kis kram mein?

## 38. Dheemi query ka ilaaj

### Kahani
Doctor Zoya marij ko dekhte hi dawai nahi likhti. Pehle poochhti hai "**sabse zyada** takleef kahan?", phir thermometer, phir dawai, phir **dobara naapti** hai. Bina naape dawai dena = bina naape index lagana.

### Matlab kya hai
- **pg_stat_statements** = har tarah ki query kitni baar chali aur kul kitna waqt khaya. Pehla sawaal yahi.
- **Composite index** = kai column ki suchi. Pehle `=` wale column, phir range ya sort wala.
- **Covering index** (`INCLUDE`) = jo column dikhana hai woh bhi suchi mein. Table kholni hi nahi padti.
- **Partial index** = sirf kaam ki rows ki suchi.
- **Keyset pagination** = "page 5000 do" nahi, "is row ke **baad** wali 10 do".
- **Bloat** = UPDATE/DELETE ke baad bachi mari hui rows ki khaali jagah. PostgreSQL purani row turant nahi mitata.
- **VACUUM** = us jagah ko dobara use karne layak banao. **autovacuum** khud karta hai.

**Kram:** sabse mehngi query dhoondo → `EXPLAIN (ANALYZE, BUFFERS)` → ek cheez badlo → phir naapo.

Sabse mehngi query aise milti hai. Extension ko server ki config mein pehle se load karna padta hai aur restart lagta hai. Is book ke test server mein woh load nahi hai, isliye yahan output nahi:

```sql norun
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements'
CREATE EXTENSION pg_stat_statements;

SELECT left(query, 50) AS query, calls,
       round(total_exec_time) AS kul_ms, round(mean_exec_time) AS ausat_ms,
       rows
FROM pg_stat_statements ORDER BY total_exec_time DESC LIMIT 10;
```

`kul_ms` se sort karo, `ausat_ms` se nahi. 2 ms wali query din mein 1 crore baar chali to wahi asli chor hai.

### Code
Ek lakh orders ki dukaan:

```sql
CREATE TABLE orders (
  id int PRIMARY KEY, grahak_id int NOT NULL, haal text NOT NULL,
  rs int NOT NULL, kab date NOT NULL);
INSERT INTO orders
  SELECT n, n % 2000,
         CASE WHEN n % 500 = 0 THEN 'naya' ELSE 'pahuncha' END, n % 900,
         '2027-01-01'::date + n / 1000             -- 1000 order roz
  FROM generate_series(1, 100000) n;
VACUUM ANALYZE orders;
SET max_parallel_workers_per_gather = 0;      -- plan chhota dikhe

EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF, BUFFERS OFF)
SELECT id, rs FROM orders WHERE grahak_id = 42
ORDER BY kab DESC LIMIT 5;

CREATE INDEX o_grahak ON orders (grahak_id, kab DESC) INCLUDE (id, rs);

EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF, BUFFERS OFF)
SELECT id, rs FROM orders WHERE grahak_id = 42
ORDER BY kab DESC LIMIT 5;
```

Index hai, phir bhi nahi chala? Aksar column par hisaab ki wajah se:

```sql
CREATE INDEX o_kab ON orders (kab);
SET max_parallel_workers_per_gather = 0;
EXPLAIN (COSTS OFF)
SELECT count(*) FROM orders WHERE extract(month FROM kab) = 2;
EXPLAIN (COSTS OFF)
SELECT count(*) FROM orders
WHERE kab >= '2027-02-01' AND kab < '2027-03-01';

CREATE INDEX o_naya ON orders (kab) WHERE haal = 'naya';
EXPLAIN (COSTS OFF)
SELECT id FROM orders WHERE haal = 'naya' ORDER BY kab LIMIT 20;
SELECT indexrelid::regclass AS index,
       pg_size_pretty(pg_relation_size(indexrelid)) AS size
FROM pg_index WHERE indrelid = 'orders'::regclass ORDER BY 1;
```

**Pagination**: `OFFSET` kitni rows padh kar phenkta hai?

```sql
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF, BUFFERS OFF)
SELECT id FROM orders ORDER BY id LIMIT 10 OFFSET 90000;

EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF, BUFFERS OFF)
SELECT id FROM orders WHERE id > 90000 ORDER BY id LIMIT 10;
```

**Bloat** dekho. `pgstattuple` extension asli ginti deta hai:

```sql
CREATE EXTENSION pgstattuple;
CREATE TABLE stock (id int PRIMARY KEY, kitne int)
  WITH (autovacuum_enabled = off);            -- sirf dikhane ke liye!
INSERT INTO stock SELECT n, 0 FROM generate_series(1, 20000) n;
UPDATE stock SET kitne = 1;
UPDATE stock SET kitne = 2;
SELECT tuple_count AS zinda, dead_tuple_count AS mari,
       pg_size_pretty(table_len) AS size FROM pgstattuple('stock');
VACUUM stock;
SELECT tuple_count AS zinda, dead_tuple_count AS mari,
       pg_size_pretty(table_len) AS size FROM pgstattuple('stock');
UPDATE stock SET kitne = 3;
SELECT pg_size_pretty(table_len) AS update_ke_baad FROM pgstattuple('stock');
REPACK stock;
SELECT table_len < 2000000 AS file_chhoti_hui FROM pgstattuple('stock');
```

Kaunsi table mein gadbad hai, server khud ginta rehta hai:

```sql
SELECT relname, seq_scan > 0 AS poori_padhi_gayi, idx_scan > 0 AS index_chala
FROM pg_stat_user_tables ORDER BY relname;
SELECT indexrelname, idx_scan FROM pg_stat_user_indexes
WHERE idx_scan = 0 ORDER BY 1;
```

### Line by line
- `Rows Removed by Filter: 99950` = 50 kaam ki rows ke liye baaki 99950 padh kar phenki. Yeh line dekho to index socho.
- Index ke baad sirf 5 rows padhi, sort bhi gayab: suchi mein kram pehle se `kab DESC` tha. `Heap Fetches: 0` = table kholi hi nahi, `INCLUDE` ka kamaal.
- `extract(month FROM kab)`: suchi `kab` ki hai, mahine ki nahi, isliye Seq Scan. Column akela chhodo, hisaab doosri taraf karo: Index Cond aa gaya.
- `o_naya` 16 kB ka hai, `o_grahak` 3104 kB ka. "Sirf naye orders" roz dekhte ho to chhoti suchi lo.
- `OFFSET 90000`: 90010 rows padhi, 10 di. Keyset: 10 padhi, 10 di. Page jitna aage, OFFSET utna dheema. Keyset hamesha same.
- Bloat: do UPDATE ke baad 20000 mari rows. `VACUUM` ne unhe hataya par file 2128 kB hi rahi: jagah **andar** khaali hui, disk ko wapas nahi mili. Agla UPDATE usi khaali jagah mein aaya, file nahi badhi. Yahi chahiye.
- `REPACK` ne table nayi likhi, aur file sach mein chhoti ho gayi. Kitni chhoti, yeh har baar thoda alag ho sakta hai: usi waqt koi aur kaam purani rows dekh raha ho to woh bhi saath aa jaati hain. Yeh PostgreSQL 19 ka naya hukum hai, purane version mein `VACUUM FULL`.
- `poori_padhi_gayi` badi table par `t` aur bahut baar ho to index ki kami hai. `idx_scan = 0` = suchi jo ab tak kisi asli query mein kaam nahi aayi. `o_kab` aur `o_naya` isliye 0 hain ki humne sirf `EXPLAIN` kiya, query chalayi nahi.

### Galti mat karna
- `EXPLAIN` 100 rows wali laptop table par dekh kar khush mat ho. Asli jitna (nakli) data bharo.
- Har query ke liye naya index mat banao. `(a)` aur `(a, b)` dono hain to aksar `(a)` faltu hai.
- `idx_scan = 0` dekh kar turant DROP mat karo. Ginti kab se shuru hui? Replica par use ho raha hai? UNIQUE ya primary key ka to nahi?
- `VACUUM FULL` aur `REPACK` (bina `CONCURRENTLY`) table par poora taala lagate hain: padhna bhi band. PostgreSQL 19 mein `REPACK (CONCURRENTLY)` hai jo chalti app mein ho sakta hai. Purane version mein `pg_repack` naam ka alag auzaar.
- Lambi khuli transaction VACUUM ko rok deti hai: jab tak koi purani photo dekh raha hai, mari rows hat nahi sakti.

### Yaad rakho
Naapo, plan padho, ek cheez badlo, phir naapo.

### Practice
Q38.1 `WHERE type = 'khana' AND rs > 50 ORDER BY rs`: kaunsa index, kis kram mein? EXPLAIN se dikhao.
Q38.2 `kab DESC, id DESC` par keyset pagination likho. `kab` barabar ho sakta hai. Do page nikaalo.
Q38.3 `WHERE naam ILIKE '%mosa%'` ko index do aur dikhao.
Q38.4 `sheher` aur `pin` hamesha saath chalte hain, isliye andaaza galat aata hai. `CREATE STATISTICS` se pehle aur baad ka andaaza dikhao.
Q38.5 Query subah tez thi, dopahar mein dheemi. Code nahi badla. 5 wajah.

## 39. Bina band kiye migration

### Kahani
Purana pul kamzor hai, par us par roz gaadiyan chalti hain. Pul ek raat mein todoge to sheher ruk jayega. Samajhdaar engineer pehle **bagal mein naya pul** banata hai, thode din dono khule rehte hain, sab naye par aa jayein tab purana todta hai. Table badalna bhi aisa hi hai.

### Matlab kya hai
- **Expand-contract** = pehle badhao (naya jodo), phir ghatao (purana hatao). Beech mein purana aur naya code **dono** chalte hain.
- **ACCESS EXCLUSIVE lock** = `ALTER TABLE` ka taala. Jab tak hai, us table ko koi padh bhi nahi sakta.
- **`lock_timeout`** = taale ke liye itni der hi ruko, phir haar maan lo.
- **Backfill** = purani rows mein naya column bharna. **Batch** mein, yaani thodi-thodi rows aur har baar COMMIT.
- **`NOT VALID`** = niyam abhi se nayi rows par lagao, purani baad mein jaancho (`VALIDATE`).
- **`CREATE INDEX CONCURRENTLY`** = likhna roke bina index banao. Dheema hai, aur transaction ke andar nahi chalta.

| Badlaav | Chalti app mein |
|---|---|
| naya column (NULL ya pakka default) | turant, theek |
| `NOT NULL` seedha lagana | poori table padhega, taale ke saath |
| `int` se `bigint` | poori table dobara likhegi: naya column banao |
| `varchar(50)` se `text` | turant |
| column ka naam badalna | purana code toot jayega: expand-contract |
| foreign key ya CHECK | `NOT VALID`, phir `VALIDATE` |

### Code
Pehle khatra dekho. Ek chhota sa `ALTER` puri site kaise rokta hai?

```python
import os, threading, time
import psycopg
from psycopg import errors

URL = os.environ["DATABASE_URL"]

def naya():
    return psycopg.connect(URL, autocommit=True)

main = naya()
main.execute("CREATE TABLE grahak (id int PRIMARY KEY, naam text)")
main.execute("INSERT INTO grahak VALUES (1, 'Riya')")

def drama(lock_timeout: str) -> None:
    report = naya()                           # 1. koi lambi report
    report.execute("BEGIN")
    report.execute("SELECT count(*) FROM grahak")
    def migration():                          # 2. chhota sa ALTER
        with naya() as c:
            c.execute(f"SET lock_timeout = '{lock_timeout}'")
            try:
                c.execute("ALTER TABLE grahak ADD COLUMN "
                          "IF NOT EXISTS phone text")
                print("  migration: ho gayi")
            except errors.LockNotAvailable:
                print("  migration: taala nahi mila, baad mein aaungi")
    m = threading.Thread(target=migration)
    m.start()
    time.sleep(0.5)
    with naya() as user:                      # 3. aam grahak
        user.execute("SET statement_timeout = '400ms'")
        try:
            user.execute("SELECT naam FROM grahak WHERE id = 1")
            print("  user: page khul gaya")
        except errors.QueryCanceled:
            print("  user: page atak gaya!")
    report.execute("COMMIT")
    m.join()
    report.close()

for t in ("0", "200ms"):
    print(f"lock_timeout = {t}")
    drama(t)
```

Ab sahi tareeka. `phone` ki jagah `mobile` naam chahiye. **Kadam 1, badhao:** naya column, aur ek trigger jo dono ko milaye rakhe:

```sql
CREATE TABLE khate (id int PRIMARY KEY, naam text NOT NULL, phone text);
INSERT INTO khate SELECT n, 'g' || n, '98' || lpad(n::text, 8, '0')
  FROM generate_series(1, 10000) n;

SET lock_timeout = '2s';
ALTER TABLE khate ADD COLUMN mobile text;

CREATE FUNCTION phone_milao() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP = 'INSERT' THEN
    NEW.mobile := coalesce(NEW.mobile, NEW.phone);
    NEW.phone  := coalesce(NEW.phone, NEW.mobile);
  ELSIF NEW.mobile IS DISTINCT FROM OLD.mobile THEN
    NEW.phone := NEW.mobile;                    -- naye code ne badla
  ELSIF NEW.phone IS DISTINCT FROM OLD.phone THEN
    NEW.mobile := NEW.phone;                    -- purane code ne badla
  END IF;
  RETURN NEW;
END $$;
CREATE TRIGGER milao BEFORE INSERT OR UPDATE ON khate
  FOR EACH ROW EXECUTE FUNCTION phone_milao();

INSERT INTO khate (id, naam, phone) VALUES (10001, 'purana code', '111');
INSERT INTO khate (id, naam, mobile) VALUES (10002, 'naya code', '222');
UPDATE khate SET mobile = '333' WHERE id = 10001;
SELECT * FROM khate WHERE id > 10000 ORDER BY id;
SELECT count(*) AS baaki FROM khate WHERE mobile IS NULL;
```

**Kadam 2, backfill:** ek bada UPDATE sab rows par taala lagayega. Isliye tukdon mein:

```python
import os, time
import psycopg

def backfill(c, tukda: int = 3000, aaram: float = 0.05) -> None:
    aakhri, kul = 0, 0
    while True:
        rows = c.execute("""
            WITH t AS (SELECT id FROM khate WHERE id > %s
                       ORDER BY id LIMIT %s),
            u AS (UPDATE khate k SET mobile = phone FROM t
                  WHERE k.id = t.id AND k.mobile IS NULL RETURNING 1)
            SELECT (SELECT max(id) FROM t), (SELECT count(*) FROM u)
            """, (aakhri, tukda)).fetchone()
        if rows[0] is None:
            break
        aakhri, kul = rows[0], kul + rows[1]
        print(f"id {aakhri} tak, {rows[1]} bhari")
        time.sleep(aaram)               # replica aur VACUUM ko saans
    print("kul:", kul)

with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as c:
    backfill(c)
    backfill(c)                         # dobara chalao: kuch nahi bigda
```

**Kadam 3, niyam lagao** aur index banao, bina lambe taale ke:

```sql
ALTER TABLE khate ADD CONSTRAINT mobile_hai NOT NULL mobile NOT VALID;
ALTER TABLE khate VALIDATE CONSTRAINT mobile_hai;
CREATE INDEX CONCURRENTLY khate_mobile ON khate (mobile);
SELECT conname, convalidated FROM pg_constraint
WHERE conrelid = 'khate'::regclass AND conname = 'mobile_hai';
```

`CONCURRENTLY` beech mein fail ho to ek **toota index** chhod jaata hai:

```sql fail
UPDATE khate SET mobile = '222' WHERE id = 5;
CREATE UNIQUE INDEX CONCURRENTLY khate_ek_mobile ON khate (mobile);
SELECT indexrelid::regclass AS index, indisvalid FROM pg_index
WHERE indrelid = 'khate'::regclass ORDER BY 1;
DROP INDEX CONCURRENTLY khate_ek_mobile;
```

**Kadam 4, ghatao:** jab saare server naya code chala rahe hon aur koi `phone` na padhta ho:

```sql
BEGIN;
SET LOCAL lock_timeout = '2s';
DROP TRIGGER milao ON khate;
DROP FUNCTION phone_milao();
ALTER TABLE khate DROP COLUMN phone;
COMMIT;
SELECT * FROM khate WHERE id > 10000 ORDER BY id;
```

### Line by line
- Pehla drama: report ne halka sa padhne wala taala pakda. `ALTER` ko bhaari taala chahiye, woh line mein laga. Aur uske **peeche** har naya user line mein! Report chal sakti thi, user bhi, par beech wale ne sabko roka.
- `lock_timeout = 200ms`: migration ne haar maani, line khuli, page khul gaya. Migration ko 5-10 baar dobara koshish karne do.
- Trigger mein `IS DISTINCT FROM` NULL ko bhi sahi milata hai. Purana code `phone` likhe ya naya `mobile`, dono khaane barabar.
- Backfill har tukde ke baad COMMIT (`autocommit`), isliye taala bas ek pal ka. Doosri baar chalaya to 0 bhari: beech mein ruk jaye to aaram se dobara chalao. Aisi script ko **idempotent** kehte hain.
- `NOT NULL ... NOT VALID` PostgreSQL 18 se hai. Purane version mein: `CHECK (mobile IS NOT NULL) NOT VALID`, phir `VALIDATE`, phir `SET NOT NULL`, phir CHECK hatao.
- `VALIDATE` poori table padhta hai par halke taale ke saath: padhna-likhna chalta rehta hai.
- Do logon ka `222` tha, isliye UNIQUE index fail. `indisvalid = f` wala index har INSERT ko dheema karta hai par kaam kisi ka nahi. Use DROP karo, data theek karo, phir banao.

**Poora kram, deploy ke saath:**

```text
Deploy 1  migration: naya column + trigger   code: purana hi
          backfill
Deploy 2  code: mobile padhe aur likhe
          thode din dekho, wapas jaana ho to jaa sakte ho
Deploy 3  migration: trigger aur phone hatao
```

### Galti mat karna
- Migration aur code ek hi pal mein nahi badalte. Kuch minute dono version chalte hain. Har migration ko **purane code ke saath** test karo.
- Migration tool (Alembic, Flyway) aam taur par sab ek transaction mein chalata hai. `CREATE INDEX CONCURRENTLY` wahan error dega. Alembic mein `autocommit_block()`, Flyway mein us file ke liye transaction band.
- "Rollback migration likh di" kaafi nahi. `DROP COLUMN` ka data wapas nahi aata. Isliye purana column kuch din baad hatao.
- Backfill se pehle chhota sa naap lo: 5 crore rows, 3000 ka tukda, 50 ms aaram = sirf aaram ke 14 minute.

### Yaad rakho
Pehle jodo, phir bharo, phir badlo, aakhir mein hatao. `lock_timeout` hamesha.

### Practice
Q39.1 `orders` mein `REFERENCES grahak` baad mein jodna hai. Chalti app mein do kadam likho aur chalao.
Q39.2 `id int` khatam hone wala hai (2.1 arab). `bigint` tak bina band kiye kaise jaoge? Kadam likho.
Q39.3 `ALTER` ko `lock_timeout` ke saath 5 baar tak dobara koshish karne wala function likho.
Q39.4 Kaunsa taala kisne pakda hai? `pg_blocking_pids` se dikhao.
Q39.5 Ek table ko do mein todna hai: `grahak` se `pata` alag. Deploy ka plan likho.

## 40. Backup drill, security, audit

### Kahani
School mein aag ki **drill** hoti hai: ghanti baji, sab maidan mein. Jis school ne kabhi drill nahi ki, use asli aag ke din pata chalta hai ki peeche ka gate band hai. Backup ki bhi drill hoti hai. Aur staff room ki almari? Har teacher ke paas apni chaabi, aur register mein likha jaata hai ki kisne kab kholi.

### Matlab kya hai
- **RPO** = kitna data khone ka gham sah sakte ho (5 minute? 1 din?). **RTO** = kitni der mein wapas khade hona hai.
- **pg_dump** = ek database ki photo. Raat 2 baje li to din bhar ka kaam usme nahi.
- **PITR** (point in time recovery) = poori copy (base backup) + uske baad ki **WAL** (har badlaav ki diary). Diary ko kisi bhi pal tak dobara chalao: "3:04 tak".
- **Restore drill** = backup ko sach mein nayi jagah khol kar jaanchna.
- **Role** = kaun kya kar sakta hai. **Least privilege** = bas utna jitna kaam ke liye chahiye.
- **RLS** (Chapter 23) = har row par pehra. **Tenant** = ek software mein kai dukaanen, har ek ka data alag.
- **Audit table** = kisne, kab, kya badla.
- **PII** = jisse insaan pehchana jaye: naam, phone, email, Aadhaar. India mein DPDP Act 2023, Europe mein GDPR isi ki suraksha ke kanoon hain.

### Code
Asli duniya mein backup aise. Is computer par `pg_dump` program nahi hai, isliye output nahi dikha rahe:

```sh norun
pg_dump -Fc -d "$DATABASE_URL" -f dukaan.dump    # custom format
createdb drill
pg_restore -d drill --exit-on-error dukaan.dump
```

Drill ka asli hissa **jaanch** hai. Wahi kaam `COPY` se chala kar dekhte hain: nikaalo, nayi jagah bharo, milao.

```sql file=naksha.sql
CREATE TABLE grahak (
  id int GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
  naam text NOT NULL);
CREATE TABLE bills (
  id int GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
  grahak_id int NOT NULL REFERENCES grahak, rs int NOT NULL);
```

```python
import os
from pathlib import Path
import psycopg
from psycopg import sql

URL = os.environ["DATABASE_URL"]
TABLES = ["grahak", "bills"]                  # papa pehle
naksha = Path("naksha.sql").read_text()

def pehchaan(c):                              # har table ki ungli ki chhaap
    return {t: c.execute(sql.SQL(
        "SELECT count(*), md5(string_agg(x::text, '|' ORDER BY id)) "
        "FROM {} x").format(sql.Identifier(t))).fetchone() for t in TABLES}

with psycopg.connect(URL, autocommit=True) as c:
    c.execute(naksha)
    c.execute("INSERT INTO grahak (naam) VALUES ('Riya'), ('Om')")
    c.execute("INSERT INTO bills (grahak_id, rs) "
              "SELECT n % 2 + 1, n FROM generate_series(1, 500) n")
    with c.transaction():                     # ek hi photo se sab tables
        c.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
        asli = pehchaan(c)
        for t in TABLES:
            with open(f"{t}.csv", "wb") as f, c.cursor().copy(
                    f"COPY {t} TO STDOUT (FORMAT csv)") as cp:
                f.writelines(cp)
    c.execute("DROP DATABASE IF EXISTS drill40")
    c.execute("CREATE DATABASE drill40")

NAYA = URL.rsplit("/", 1)[0] + "/drill40"
with psycopg.connect(NAYA, autocommit=True) as d:
    d.execute(naksha)
    for t in TABLES:
        with open(f"{t}.csv", "rb") as f, d.cursor().copy(
                f"COPY {t} FROM STDIN (FORMAT csv)") as cp:
            cp.write(f.read())
    naya = pehchaan(d)
    for t in TABLES:
        print(f"{t}: {naya[t][0]} rows, milta hai: {naya[t] == asli[t]}")
    try:
        d.execute("INSERT INTO grahak (naam) VALUES ('Zoya')")
    except psycopg.errors.UniqueViolation as e:
        print("Naya grahak:", str(e).split("\n")[0])
    d.execute("SELECT setval(pg_get_serial_sequence('grahak', 'id'), "
              "(SELECT max(id) FROM grahak))")
    print("ab id:", d.execute("INSERT INTO grahak (naam) VALUES ('Zoya') "
                              "RETURNING id").fetchone()[0])
```

**PITR** ka khaka (yeh bhi sirf dikhane ke liye):

```ini norun
# asli server: postgresql.conf. Diary ka har panna bahar bhejo
archive_mode = on
archive_command = 'test ! -f /backup/wal/%f && cp %p /backup/wal/%f'

# bachane wala server: base backup rakho, yeh likho,
# recovery.signal naam ki khaali file banao, phir start
restore_command = 'cp /backup/wal/%f %p'
recovery_target_time = '2027-03-05 15:04:00+05:30'
```

Ab **roles aur RLS**. Ek software, do dukaanen:

```sql fail
CREATE TABLE bill (id int PRIMARY KEY, dukaan_id int NOT NULL,
                   grahak text NOT NULL, phone text, rs int NOT NULL);
CREATE INDEX ON bill (dukaan_id);
INSERT INTO bill VALUES (1, 1, 'Riya', '9811111111', 50),
  (2, 1, 'Om', '9822222222', 70), (3, 2, 'Zoya', '9833333333', 900);

CREATE ROLE web40;
CREATE ROLE report40;
GRANT SELECT, INSERT, UPDATE ON bill TO web40;
GRANT SELECT (id, dukaan_id, rs) ON bill TO report40;    -- phone nahi

ALTER TABLE bill ENABLE ROW LEVEL SECURITY;
ALTER TABLE bill FORCE ROW LEVEL SECURITY;
CREATE POLICY apni_dukaan ON bill TO web40
  USING (dukaan_id =
         (SELECT nullif(current_setting('app.dukaan', true), '')::int))
  WITH CHECK (dukaan_id =
         (SELECT nullif(current_setting('app.dukaan', true), '')::int));
CREATE POLICY sab_dekho ON bill FOR SELECT TO report40 USING (true);

SET ROLE web40;
SELECT count(*) AS bina_bataye FROM bill;
BEGIN;
SET LOCAL app.dukaan = '1';
SELECT id, grahak, rs FROM bill ORDER BY id;
UPDATE bill SET rs = 0 WHERE id = 3;
INSERT INTO bill VALUES (4, 2, 'chor', NULL, 1);
ROLLBACK;
SET ROLE report40;
SELECT sum(rs) FROM bill;
SELECT phone FROM bill;
RESET ROLE;
```

**View ka chhupa darwaza**: view apne **maalik** ki aankhon se dekhta hai.

```sql
CREATE VIEW bill_kachcha AS SELECT id, dukaan_id, rs FROM bill;
CREATE VIEW bill_pakka WITH (security_invoker = true)
  AS SELECT id, dukaan_id, rs FROM bill;
GRANT SELECT ON bill_kachcha, bill_pakka TO web40;
SET ROLE web40;
SET app.dukaan = '1';
SELECT count(*) AS kachcha FROM bill_kachcha;
SELECT count(*) AS pakka FROM bill_pakka;
RESET ROLE;
```

**Audit**: ek hi trigger, kisi bhi table par. Sirf woh khaane likho jo badle:

```sql fail
CREATE TABLE audit (
  no bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  kab timestamptz NOT NULL DEFAULT now(), kaun text, table_naam text,
  row_id text, kya text, pehle jsonb, baad jsonb);

CREATE FUNCTION audit_likho() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, public AS $$
DECLARE p jsonb := '{}'; b jsonb := '{}'; k text;
BEGIN
  IF TG_OP <> 'INSERT' THEN p := to_jsonb(OLD); END IF;
  IF TG_OP <> 'DELETE' THEN b := to_jsonb(NEW); END IF;
  IF TG_OP = 'UPDATE' THEN
    FOR k IN SELECT jsonb_object_keys(p) LOOP
      IF p->k = b->k THEN p := p - k; b := b - k; END IF;
    END LOOP;
    IF p = '{}' THEN RETURN NULL; END IF;       -- kuch badla hi nahi
  END IF;
  p := p - 'phone'; b := b - 'phone';           -- PII yahan mat bharo
  INSERT INTO audit (kaun, table_naam, row_id, kya, pehle, baad)
  VALUES (current_setting('app.kaun', true), TG_TABLE_NAME,
          coalesce(to_jsonb(NEW), to_jsonb(OLD))->>'id', TG_OP, p, b);
  RETURN NULL;
END $$;
CREATE TRIGGER audit AFTER INSERT OR UPDATE OR DELETE ON bill
  FOR EACH ROW EXECUTE FUNCTION audit_likho();

SET ROLE web40;
SET app.dukaan = '1';
SET app.kaun = 'aman';
UPDATE bill SET rs = 65 WHERE id = 2;
UPDATE bill SET rs = 65 WHERE id = 2;
DELETE FROM audit;
RESET ROLE;
DELETE FROM bill WHERE id = 1;
SELECT no, kaun, row_id, kya, pehle, baad FROM audit ORDER BY no;
```

**PII**: log aur support screen par poora phone kabhi nahi. Dhoondhne ke liye hash, dikhane ke liye parda:

```python
import hashlib, hmac, os

CHAABI = os.environ.get("PII_KEY", "sirf-example-ki-chaabi").encode()

def parda(phone: str) -> str:
    return "X" * (len(phone) - 4) + phone[-4:]

def nishaan(phone: str) -> str:       # same phone = same nishaan
    return hmac.new(CHAABI, phone.encode(), hashlib.sha256).hexdigest()

print(parda("9811111111"))
print(nishaan("9811111111")[:16], nishaan("9811111112")[:16])
print(nishaan("9811111111") == nishaan("9811111111"))
```

### Line by line
- Drill mein sirf ginti nahi, `md5` bhi milaya: ek bhi row alag hoti to `False` aata. `REPEATABLE READ` se dono tables ek hi pal ki photo hain.
- Drill ne asli gadbad pakdi: data aa gaya par **id ka counter** 1 par hi tha, isliye naya grahak fail. `setval` ne theek kiya. `pg_dump` counter khud le jaata hai, haath ki `COPY` nahi. Drill na karte to yeh asli aafat ke din pata chalta.
- PITR ka `archive_command` sirf samjhane wala hai. Asli mein managed database (jaise RDS) ka PITR on karo, ya WAL archive karne wala jaana-maana tool lo.
- `bina_bataye = 0`: dukaan batayi hi nahi to kuch nahi dikha. Bhool hui to data chhup jaaye, khul na jaaye. `nullif(..., '')` isliye ki pool mein yeh setting khaali text reh jaati hai (Chapter 37).
- Dukaan 1 ne dukaan 2 ka bill badalna chaha: `UPDATE 0`, dikha hi nahi. Uske naam se INSERT: `WITH CHECK` ne roka.
- `report40` ko jod mila par `phone` nahi: ijaazat column tak ki hai.
- `kachcha = 3`: view ne dukaan 2 ka bill bhi gin liya! `security_invoker = true` wale ne 2 dikhaye. RLS wali table par har view aisa hi banao.
- Audit mein doosra UPDATE nahi likha gaya, kyunki daam pehle se 65 tha. `web40` audit mita nahi saka: use us table par koi ijaazat hi nahi. Likha kaise phir? `SECURITY DEFINER` = trigger maalik ki taakat se chalta hai. Aise function mein `search_path` hamesha pakka karo.
- Audit mein `phone` nahi gaya, par DELETE wali row mein naam gaya. Apni table ke PII khaanon ki poori list hatao.
- `nishaan` HMAC hai: chaabi ke bina koi 10 digit ke saare number aazma kar phone nahi nikaal sakta. Seedha SHA-256 hota to minton mein nikal jaata.

### Galti mat karna
- Backup usi account mein mat rakho jisme server hai. Chori hui ek chaabi dono mita degi. Ek copy alag account mein, jahan se delete band ho.
- "Backup job hara hai" ka matlab file bani. File mein kya hai, yeh drill hi batati hai. Mahine mein ek baar apne aap chalao aur kitna waqt laga yeh likho: wahi tumhara asli RTO hai.
- App ko superuser ya table ke maalik se mat jodo. Superuser par RLS lagta hi nahi, `FORCE` ke baad bhi. Migration ka role alag, app ka alag.
- RLS hai isliye app mein `WHERE dukaan_id` hatana mat. Do taale achhe, aur index bhi usi se chalta hai.
- Test data ke liye production ki copy mat lo. Asli logon ke phone laptop par ghoomenge. Nakli data banao ya PII mita kar lo.
- "Mera data hatao" aaye to backup ka bhi socho: PII ko kam jagah rakho, backup ki umar tay karo.

### Yaad rakho
Backup = restore karke dekha hua backup. Chaabi kam, pehra row par, har badlaav likha hua.

### Practice
Q40.1 Tumhari dukaan ke liye RPO aur RTO chuno, wajah do, aur us hisaab se backup plan likho.
Q40.2 Python se test likho: dukaan 1 ka user dukaan 2 ka bill na padh sake, na badal sake.
Q40.3 `readonly` role banao jo aane wali nayi tables bhi padh sake (`ALTER DEFAULT PRIVILEGES`).
Q40.4 Riya bolti hai "mera data mita do", par tax ke liye bill rakhna hai. SQL likho.
Q40.5 Audit table 1 saal mein 50 GB ho gayi. Kya karoge?

## 41. DynamoDB, warehouse, search

### Kahani
Aman ki dukaan ab company hai. Billing counter par har second line lagti hai. Peeche daftar mein malik poochhta hai: "Pichhle 2 saal mein kis sheher mein kya bika?" Aur website par grahak likhta hai "laal joota sasta". Teen sawaal, teen alag kaam. Ek hi munshi se teeno karwaoge to counter ki line ruk jayegi.

### Matlab kya hai

| Kism | Socho | Achha | Kamzor | Naam |
|---|---|---|---|---|
| **key-value** | almari ke number wale khaane | key se turant | aur kisi tarah dhoondhna | DynamoDB, Redis |
| **wide-column** | ek key ke neeche kram mein lakhon rows | bahut zyada likhna, sensor, chat | JOIN, naye sawaal | Cassandra, ScyllaDB |
| **OLAP** | column ke dher | crore rows ka jod, report | ek row badalna | BigQuery, ClickHouse, DuckDB |
| **search** | shabdon ki suchi | relevance, typo, facet | paise ka pakka hisaab | OpenSearch, Elasticsearch |
| **graph** | log aur rishte | "dost ke dost ke dost" | aam jod-ghatana | Neo4j |

- **OLTP** = roz ka chhota kaam (order likho). **OLAP** = bade sawaal (saal ki report).
- **Partition key** = kis machine par data jayega. **Sort key** = us key ke andar ka kram.
- **ETL** = nikaalo, badlo, phir bharo. **ELT** = nikaalo, kachcha bharo, wahin SQL se badlo. Aajkal warehouse mein ELT aam hai.
- **Star schema** = beech mein **fact** table (kya hua, kitna), charon taraf **dimension** tables (kaun, kya, kab, kahan).
- **CAP** = network toot jaye (**P**) to do mein se ek chuno: **C** = sahi jawab ya error, **A** = jawab zaroor, chahe purana.

### Code
DynamoDB mein pehle **sawaal likho**, phir table banao. Hamare sawaal: (1) grahak ka naam, (2) uske orders naye se purane, (3) sab "naya" orders. SQL mein ulta tha: pehle data, sawaal baad mein.

Yeh **nakli AWS** hai: `moto` library DynamoDB ki nakal computer ke andar hi chalati hai. Koi account, koi paisa nahi. Code asli jaisa hi hai.

```python
import os
import boto3
from boto3.dynamodb.conditions import Attr, Key
from botocore.exceptions import ClientError
from moto import mock_aws

os.environ.update(AWS_ACCESS_KEY_ID="nakli", AWS_SECRET_ACCESS_KEY="nakli",
                  AWS_DEFAULT_REGION="ap-south-1")

with mock_aws():
    t = boto3.resource("dynamodb").create_table(
        TableName="dukaan", BillingMode="PAY_PER_REQUEST",
        KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"},
                   {"AttributeName": "sk", "KeyType": "RANGE"}],
        AttributeDefinitions=[{"AttributeName": n, "AttributeType": "S"}
                              for n in ("pk", "sk", "haal")],
        GlobalSecondaryIndexes=[{
            "IndexName": "haal-se", "Projection": {"ProjectionType": "ALL"},
            "KeySchema": [{"AttributeName": "haal", "KeyType": "HASH"},
                          {"AttributeName": "sk", "KeyType": "RANGE"}]}])
    with t.batch_writer() as b:
        for g in range(1, 51):
            b.put_item(Item={"pk": f"G#{g}", "sk": "NAAM", "naam": f"g{g}"})
            for d in range(1, 11):
                item = {"pk": f"G#{g}", "sk": f"O#2027-01-{d:02}",
                        "rs": g * d}
                if g == 7 and d > 8:
                    item["haal"] = "naya"      # sirf nayon par
                b.put_item(Item=item)

    print(t.get_item(Key={"pk": "G#7", "sk": "NAAM"})["Item"]["naam"])
    q = t.query(KeyConditionExpression=Key("pk").eq("G#7")
                & Key("sk").begins_with("O#"),
                ScanIndexForward=False, Limit=2)
    print([(i["sk"], int(i["rs"])) for i in q["Items"]],
          "| padhe:", q["ScannedCount"])
    s = t.scan(FilterExpression=Attr("rs").eq(70))
    print("scan: mile", s["Count"], "| padhe:", s["ScannedCount"])
    n = t.query(IndexName="haal-se",
                KeyConditionExpression=Key("haal").eq("naya"))
    print("naye:", [i["sk"] for i in n["Items"]], "| padhe:",
          n["ScannedCount"])
    try:                                       # do baar order na bane
        t.put_item(Item={"pk": "G#7", "sk": "O#2027-01-01", "rs": 1},
                   ConditionExpression="attribute_not_exists(pk)")
    except ClientError as e:
        print(e.response["Error"]["Code"])
```

**Warehouse**: kachcha data pehle jaisa ka taisa, phir SQL se tara (star). PostgreSQL mein chhota namoona:

```sql
CREATE TABLE kachcha (data jsonb);                 -- E aur L
INSERT INTO kachcha VALUES
 ('{"id":1,"din":"2027-01-30","g":"Riya","s":"Pune","c":"pen","n":5,"rs":10}'),
 ('{"id":2,"din":"2027-01-31","g":"Om","s":"Goa","c":"bag","n":1,"rs":500}'),
 ('{"id":3,"din":"2027-02-01","g":"Zoya","s":"Pune","c":"bag","n":2,"rs":500}'),
 ('{"id":3,"din":"2027-02-01","g":"Zoya","s":"Pune","c":"bag","n":2,"rs":500}');

CREATE TABLE dim_grahak (gk int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                         naam text UNIQUE, sheher text);
CREATE TABLE dim_cheez (ck int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                        naam text UNIQUE);
CREATE TABLE fact_bikri (order_id int PRIMARY KEY, din date,
  gk int REFERENCES dim_grahak, ck int REFERENCES dim_cheez,
  kitne int, rupaye int);

INSERT INTO dim_grahak (naam, sheher)              -- T
  SELECT DISTINCT data->>'g', data->>'s' FROM kachcha
  ON CONFLICT DO NOTHING;
INSERT INTO dim_cheez (naam)
  SELECT DISTINCT data->>'c' FROM kachcha ON CONFLICT DO NOTHING;
INSERT INTO fact_bikri
  SELECT (data->>'id')::int, (data->>'din')::date, gk, ck,
         (data->>'n')::int, (data->>'n')::int * (data->>'rs')::int
  FROM kachcha JOIN dim_grahak g ON g.naam = data->>'g'
  JOIN dim_cheez c ON c.naam = data->>'c'
  ON CONFLICT (order_id) DO NOTHING;

SELECT to_char(din, 'YYYY-MM') AS mahina, coalesce(sheher, 'SAB') AS sheher,
       sum(rupaye) AS rupaye
FROM fact_bikri JOIN dim_grahak USING (gk)
GROUP BY mahina, ROLLUP (sheher) ORDER BY mahina, sum(rupaye), sheher;
```

**CAP** ko khilone se samjho. Do munshi, beech ka phone kat gaya:

```python
class Munshi:
    def __init__(self, soch): self.soch, self.seat, self.phone = soch, 1, True
    def poocho(self):
        if self.phone or self.soch == "A":
            return f"{self.seat} seat (purana ho sakta hai)" \
                if not self.phone else f"{self.seat} seat"
        return "maaf karo, abhi pakka nahi bata sakta"

for soch in ("C", "A"):
    m = Munshi(soch)
    print(soch, "| phone chalu:", m.poocho())
    m.phone = False                    # doosre munshi ne seat bech di,
    print(soch, "| phone kata: ", m.poocho())       # ise khabar nahi
```

### Line by line
- `pk` = kiska, `sk` = kya. Ek hi table mein grahak aur uske orders saath: **single-table design**. `G#7` maango to sab ek jagah.
- `Query` ne 2 rows di aur 2 hi padhi. `Scan` ne 4 dene ke liye **550** padhi, aur paisa padhi hui rows ka lagta hai.
- `haal` sirf naye orders par likha. **GSI** (doosri suchi) mein wahi items aate hain jinke paas woh khaana ho, isliye suchi chhoti rahi. Isse **sparse index** kehte hain. GSI ka jawab thoda purana ho sakta hai.
- `attribute_not_exists` = "sirf tab jab pehle se na ho". Do baar button dabne par doosra order nahi bana.
- DynamoDB mein ek item zyada se zyada 400 KB. Isliye har order alag item, ek hi item ke andar badhti list nahi.
- Star schema: id 3 do baar aaya tha (kachche data mein aisa hota hai), par `ON CONFLICT` ne ek hi rakha: 1000, 2000 nahi. Dobara chalao to bhi hisaab wahi.
- `ROLLUP (sheher)` ne har mahine ka kul bhi de diya, `SAB` naam se.
- Asli kaam mein T wala SQL **dbt** jaise tool se likha aur test hota hai, aur roz ka kram Airflow jaisa scheduler sambhalta hai.
- CAP: `C` wale ne phone katne par jawab dene se mana kiya. `A` wale ne purana jawab diya, aur ho sakta hai woh seat bik chuki ho.

**Kaise chuno**, asli project mein:

1. PostgreSQL se shuru. JSONB, search, queue, vector sab hai.
2. Report ne app dheemi ki? Pehle **replica** par report chalao.
3. Phir bhi dheemi, ya kai jagah ka data milana hai? Warehouse.
4. Search mein typo, facet, crore documents? Search engine, PostgreSQL se bhara hua.
5. Sawaal gine-chune, bheed bahut badi aur AWS par ho? DynamoDB.

### Galti mat karna
- DynamoDB mein pehle table bana kar baad mein sawaal sochna. Naya sawaal = naya index ya data dobara likhna.
- **Hot partition**: `pk = "aaj ki tareekh"` rakha to aaj ka saara bojh ek hi hisse par. Aisi key lo jisme bahut alag values hon.
- `Scan` ko `FilterExpression` ke saath chalana. Filter padhne ke **baad** lagta hai, bill poore padhne ka banta hai.
- Do jagah alag-alag likhna (PostgreSQL aur OpenSearch dono mein app se). Ek safal, ek fail, data alag. Asli ek jagah rakho, doosri use **outbox** ya change data capture se bharo.
- CAP ka matlab "teen mein se do chun lo" nahi hai. Network to tootega hi. Sawaal bas yeh hai ki **us waqt** kya karoge.

### Yaad rakho
Pehle sawaal likho, phir database chuno. Asli sach ek jagah, baaki sab uski copy.

### Practice
Q41.1 Chuno: (a) WhatsApp jaise message, (b) 3 saal ki sales report, (c) "log jinhe tum jaante ho", (d) "iphnoe" likhne par iPhone, (e) wallet ka balance.
Q41.2 Chat app ka DynamoDB naksha: sawaal likho, phir pk aur sk. moto par ek room ke aakhri 2 message laao.
Q41.3 DynamoDB mein ginti badhao par 5 se upar na jaye (`ConditionExpression`).
Q41.4 `fact_bikri` se: har cheez ki kul bikri aur poori bikri mein uska pratishat.
Q41.5 Instagram like ki ginti aur train ki seat: network kata to kaunsa C, kaunsa A? Kyun?

## Revision Test 7

R7.1 Ek line mein: sorted set, stream aur hash, har ek ka ek kaam.
R7.2 Product ka daam badla par website par purana dikh raha hai. Kahan-kahan dekhoge?
R7.3 `selectinload` aur `raiseload` ka farak.
R7.4 `OFFSET 100000` dheema kyun? Ilaaj ka SQL likho.
R7.5 2 crore rows wali table mein `NOT NULL` column chahiye. Poora kram, taale ka naam ke saath.
R7.6 Backup roz ban raha hai. Phir bhi raat ko neend kyun nahi aani chahiye?
R7.7 Yeh code kya galat karta hai: pool ke connection par `SET app.dukaan = '1'` aur phir query?
R7.8 DynamoDB mein `Query` aur `Scan`: farak aur kharcha.

## Project 7: Dukaan jo badhne se na toote

**Goal:** Ek software, 20 dukaanen, 60 hazaar orders. Pehle dheemi aur khatarnaak hai. Tum use tez, surakshit aur badalne layak banao, aur har daava **number se saabit** karo. Poore Part 7 ka nichod.

**Kaise dikhega:**

```text
PADHI GAYI ROWS       pehle    baad
dukaan 7 ke naye bill  60000      20
sabke baaki paise      60000      20
naam se grahak          2000       1
Migration: 60000 bhari, dobara: 0
Do panne: 40 bill, takraye: 0
Top 3 ke liye 10 log, mehngi query: 1
Sabse upar: ['Grahak 486', 14580]
Naye bill ke baad: ['Grahak 6', 100179]
Dukaan 7 ko dikhe: 3001 | bina dukaan bataye: 0
```

**Niyam:**

- Data `generate_series` se, hamesha same (random nahi).
- "Tez hua" ka saboot seconds nahi, **padhi gayi rows** (`EXPLAIN (ANALYZE, FORMAT JSON)`).
- Pagination keyset se. Pehla aur doosra page aapas mein na takrayein.
- Cache: cache-aside, TTL + jitter, key mein dukaan ka number. Bill badla to key mite. Khaali cache par ek saath 10 log aayein to query ek hi baar.
- Migration `rs` (rupaye, int) se `paise` (bigint) tak: expand, batch backfill, `NOT NULL ... NOT VALID`, validate. `lock_timeout` ke saath, dobara chalane layak.
- App ka role maalik nahi. RLS se har dukaan sirf apna data dekhe.
- Aakhri mein tests: dukaan 1 ko dukaan 2 ka kuch na mile, do baar migration se kuch na bigde.

**Steps:**

1. `seed.py`: tables aur nakli data.
2. `naapo(sql)`: plan se padhi gayi rows ginne wala function.
3. Teen dheemi query dhoondo, unke index banao.
4. `migrate.py`: chaar kadam, har ek alag function.
5. RLS aur `web` role. Phir `Dukaan` class jo har transaction mein dukaan bataye.
6. Cache aur taala.
7. Sab ki report chhaapo, phir tests.

**Extra challenge:** `audit` trigger jodo, aur ek drill script jo data nayi database mein bhar kar ginti milaye.

## Aage kya?

Ab tum database ko sirf chalana nahi, **zinda rakhna** jaante ho: naapna, tez karna, chalti app mein badalna, aur bachana.

- **Node.js book** ya **FastAPI book** ya **Spring Boot book**: isi PostgreSQL, MongoDB aur Redis par asli server. **React + Next.js book**: uske aage ki screen.
- **AWS book**: RDS aur DynamoDB, jahan backup aur failover ka bada hissa koi aur sambhalta hai.
- **DevOps book**: Docker, Kubernetes, aur Redis production mein.
- **AI Agents** aur **ML** books: isi data par AI. **DSA book**: index ke andar ka ped (tree) kaise kaam karta hai.
- `postgresql.org/docs` sach mein padhne layak hai. `use-the-index-luke.com` index ka sabse achha guru. MongoDB ke liye `learn.mongodb.com`, Redis ke liye `redis.io/docs`.

Ek kaam aaj hi karo: apne kisi project ke database ka backup lo aur use nayi jagah khol kar dekho. Zyadatar log yeh kabhi nahi karte.
