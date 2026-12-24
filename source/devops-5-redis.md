# Part 5: Redis, Cache, Queue

## 24. Cache kahan-kahan: chashma kahan rakha hai

### Kahani
Dadi ka chashma chahiye. Pehle dekho unki naak par. Nahi? Mez par. Nahi? Almaari mein. Phir bhi nahi to dukaan se naya banwao, teen din lagenge. Har baar seedha dukaan koi nahi jata. App bhi jawab aise hi dhoondti hai: sabse paas wali jagah pehle. Raaste ki har aisi jagah ek **cache** hai. Aur dikkat bhi wahi: naya number aa gaya, par mez par purana chashma pada hai.

### Matlab kya hai
**Cache** = jawab ki copy, paas rakhi hui, taaki dobara mehnat na ho. **Hit** = copy mil gayi. **Miss** = nahi mili, asli jagah jao. **Origin** = asli jagah, yaani tumhara server.

| Cache | Kiske paas | Kya rakhe | Kaun saaf kare |
|---|---|---|---|
| **Browser** | ek user | CSS, JS, photo | sirf umar khatam hone par |
| **CDN** | duniya bhar ke shehar | public page, photo | umar, ya **purge** ka hukum |
| **Proxy** (Nginx, Chapter 23) | tumhara server | public jawab | umar, ya file hatao |
| **App** (memory) | ek process | desh ki list, settings | restart ya umar |
| **Redis** | sab servers ka saanjha | user, menu, ginti | umar ya `DEL` |
| **Database** | database khud | garam pages memory mein | khud sambhalta hai |

- **CDN** (Content Delivery Network) = kai shehron mein rakhe server. Mumbai wale ko Mumbai se photo.
- **Cache-Control** = jawab ke saath chipki parchi: "ise kaun, kitni der rakhe".
- **ETag** = jawab ki ungli ka nishaan. Jawab badla to nishaan badla.
- **Invalidation** = purani copy ko hatana ya bekaar batana. Cache ka sabse mushkil hissa.

`Cache-Control` ke shabd:

| Shabd | Matlab |
|---|---|
| `max-age=60` | 60 second tak taaza maano |
| `s-maxage=300` | saanjhe cache (CDN) ke liye alag umar |
| `private` | sirf browser rakhe, CDN nahi |
| `no-cache` | rakho, par har baar poochh kar do |
| `no-store` | kahin mat rakho |
| `stale-while-revalidate=30` | purana de do, peeche se naya mangwao |
| `immutable` | umar ke andar kabhi badlega nahi, poochho bhi mat |

### Code
Ek app jo teen tarah ka jawab deti hai:

```python file=dukaan.py
import hashlib, json
from fastapi import FastAPI, Request, Response

app = FastAPI()
menu = {"dosa": 80, "chai": 20}
kaam = {"menu": 0}

@app.get("/menu")
def menu_do(request: Request):
    kaam["menu"] += 1
    body = json.dumps(menu, sort_keys=True).encode()
    etag = '"' + hashlib.sha256(body).hexdigest()[:12] + '"'
    h = {"ETag": etag,
         "Cache-Control": "public, max-age=0, s-maxage=60"}
    if request.headers.get("if-none-match") == etag:
        return Response(status_code=304, headers=h)
    return Response(body, media_type="application/json", headers=h)

@app.get("/mera-khaata")
def khaata(request: Request):
    return Response(f"khaata: {request.headers['x-user']}",
                    headers={"Cache-Control": "private, no-store"})

@app.get("/static/app.3f9a1c.js")
def js():
    return Response("console.log(1)", headers={
        "Cache-Control": "public, max-age=31536000, immutable"})
```

Browser ne menu maanga, phir nishaan dikha kar dobara poochha:

```python
from fastapi.testclient import TestClient
from dukaan import app, menu

c = TestClient(app)
a = c.get("/menu")
print(a.status_code, len(a.content), "bytes", a.headers["etag"])

purana = {"If-None-Match": a.headers["etag"]}
b = c.get("/menu", headers=purana)
print(b.status_code, len(b.content), "bytes")

menu["dosa"] = 90
d = c.get("/menu", headers=purana)
print(d.status_code, len(d.content), "bytes", d.headers["etag"])
```

Ab ek chhota CDN khud banate hain. Ghadi nakli hai, taaki intezaar na karna pade:

```python file=cdn.py
import re

class ChhotaCDN:
    """Sirf GET. Asli CDN isse bahut zyada karta hai."""
    def __init__(self, client):
        self.client, self.dabba, self.abhi = client, {}, 0

    def umar(self, headers) -> int:
        cc = headers.get("cache-control", "")
        if "private" in cc or "no-store" in cc or "set-cookie" in headers:
            return 0
        m = (re.search(r"s-maxage=(\d+)", cc)
             or re.search(r"max-age=(\d+)", cc))
        return int(m[1]) if m else 0

    def get(self, path, headers=None):
        if path in self.dabba:
            jawab, khatam = self.dabba[path]
            if self.abhi < khatam:
                return "HIT ", jawab
        r = self.client.get(path, headers=headers)
        if (umar := self.umar(r.headers)) and r.status_code == 200:
            self.dabba[path] = (r.text, self.abhi + umar)
        return "MISS", r.text

    def purge(self, path):
        self.dabba.pop(path, None)
```

```python
from fastapi.testclient import TestClient
from cdn import ChhotaCDN
from dukaan import app, kaam, menu

cdn = ChhotaCDN(TestClient(app))
for t in (0, 10, 59, 61):
    cdn.abhi = t
    print(f"second {t:>2}:", *cdn.get("/menu"))
print("server ne menu banaya:", kaam["menu"], "baar")

menu["dosa"] = 90
print("daam badla :", *cdn.get("/menu"))
cdn.purge("/menu")
print("purge ke baad:", *cdn.get("/menu"))

for kaun in ("riya", "aman"):
    print(*cdn.get("/mera-khaata", headers={"x-user": kaun}))
```

Agar `/mera-khaata` par `private` likhna bhool jaate?

```python
from fastapi import FastAPI, Request, Response
from fastapi.testclient import TestClient
from cdn import ChhotaCDN

app = FastAPI()

@app.get("/mera-khaata")
def khaata(request: Request):                       # galat header
    return Response(f"khaata: {request.headers['x-user']}",
                    headers={"Cache-Control": "public, max-age=60"})

cdn = ChhotaCDN(TestClient(app))
for kaun in ("riya", "aman"):
    print(kaun, "ko mila ->",
          *cdn.get("/mera-khaata", headers={"x-user": kaun}))
```

### Line by line
- Pehli baar 200 aur poora jawab. Doosri baar `If-None-Match` mein nishaan bheja, menu wahi tha, to **304** aur 0 bytes. Internet bacha, par server ne kaam phir bhi kiya: nishaan banane ke liye menu to banana pada.
- Daam badla to nishaan badla, naya jawab aaya.
- `max-age=0, s-maxage=60`: browser har baar poochhe, par CDN 60 second tak khud jawab de. Yeh jodi kaam ki hai, kyunki CDN ko tum **purge** kar sakte ho, kisi ke browser ko nahi.
- 4 requests mein server ne sirf 2 baar menu banaya.
- `daam badla` par bhi 80 dikha. Umar abhi baaki thi. `purge` ke baad hi 90 aaya. Yahi **stale data** hai.
- `/mera-khaata` dono baar MISS, har ek ko apna khaata.
- Aakhri block sabse zaroori hai: Aman ko **Riya ka khaata** mil gaya. Ek galat header se. Asli duniya mein aise hi logon ke private page doosron ko dikhe hain.

**Naam mein nishaan.** `app.3f9a1c.js` mein `3f9a1c` file ke content ka hash hai. Content badla to naam badla, naam badla to cache apne aap naya. Isliye uski umar ek saal rakh sakte ho. Vite, Next.js yeh khud karte hain. HTML page ka naam nahi badal sakta, isliye uski umar chhoti ya `no-cache`.

**Invalidation ke chaar raaste:**

| Raasta | Kab |
|---|---|
| **TTL** (umar) | thoda purana chalega. Sabse saaf, yahin se shuru karo |
| **Likhte waqt hatao** | daam badla, usi pal cache ki chaabi hatao |
| **Naya naam** | static files, version wali chaabi `menu:v7` |
| **Purge** | CDN par, breaking news badli |

**Kya kabhi saanjhe cache mein nahi:** login ke baad ka page, khaata, tokri, OTP, token, `Set-Cookie` wala jawab, payment ka haal. Aur stock ka aakhri number: dikhane ke liye cache chalega, bechne ka faisla database se.

**Write-behind (write-back)** = pehle cache mein likho, user ko "ho gaya" bolo, database mein thodi der baad ek saath. Likhna bahut tez, par cache gira to aakhri kuch second ka data **gaya**. Like ki ginti ke liye theek, paise ke liye kabhi nahi.

### Galti mat karna
- `no-cache` ka matlab "mat rakho" nahi hai. Woh "rakho par poochh kar do" hai. Bilkul na rakhna ho to `no-store`.
- `Cache-Control` likha hi nahi to cache apna andaaza lagata hai. Har jawab par saaf likho.
- Ek hi URL se Hindi aur English dono dete ho? `Vary: Accept-Language` batao, warna CDN pehle wali bhasha sabko dega. `Vary: Cookie` se ulta, har user ki alag copy banegi aur hit lagbhag zero.
- Error ka jawab lambi umar ke saath mat bhejo. Server theek ho jayega, CDN ghante bhar 500 dikhata rahega.
- Dheemi query ko cache se mat chhupao. Pehle index dekho (Databases book). Cache khaali hote hi wahi query wapas aayegi.

### Yaad rakho
Jitna paas, utna tez, utna mushkil saaf karna. Private cheez par `private` ya `no-store`, bina bhoole.

### Practice
Q24.1 In sab ka `Cache-Control` likho: (a) logo jiska naam `logo.8c1d.png` hai, (b) news ka home page, (c) bank statement, (d) `index.html`.
Q24.2 `ChhotaCDN` mein `stale-while-revalidate` jodo: umar khatam ho par is extra waqt ke andar ho to purana turant do aur naya bhi mangwa lo.
Q24.3 `ChhotaCDN` mein `Vary` samjho: `Accept-Language` alag ho to alag copy rakho.
Q24.4 User bolta hai "maine naam badla par purana dikh raha hai", refresh karne par bhi. Kaunse cache kis kram mein jaanchoge, aur kaise?
Q24.5 Hit ratio 90% se 99% hua. Server par kitna bojh ghata? Ganit dikhao.

## 25. Redis asli kaam mein: thele wale ki tray

### Kahani
Chaat wale bhaiya ka godown door hai, par saamne ki tray mein pyaaz, sev, chutney taiyaar rakhe hain. Jo roz chahiye woh haath ke paas. Shaam ko bacha pyaaz phenk dete hain, kal taaza. Tray chhoti hai, isliye poora godown usme nahi aata. Tray **Redis** hai, godown **database**, aur "shaam ko phenko" **TTL**.

### Matlab kya hai
**Redis** = memory mein chalne wala data server. Ek chaabi, uske saamne ek value. Commands ek-ek karke chalate hain, isliye ek command ke beech koi doosra nahi ghusta (**atomic**). FastAPI book Chapter 21 aur Spring book Chapter 28 mein iska chhota roop dekha tha. Yahan sab auzaar ek saath.

| Type | Socho aise | Asli kaam |
|---|---|---|
| **String** | ek parchi | cache, ginti, taala |
| **Hash** | form ke khaane | session, user |
| **List** | line | seedhi queue, aakhri 10 cheezein |
| **Set** | bina dohraav ki thaili | aaj kaun-kaun aaya |
| **Sorted set** | number wali list | leaderboard, sliding window |
| **Stream** | register jisme sirf neeche likhte hain | events, pakki queue |

- **TTL** = chaabi ki umar, `EX 60`. Khatam to khud gayab.
- **Cache-aside** = pehle Redis dekho, nahi mila to database, phir Redis mein rakh do. Sabse aam tareeka.
- **Token bucket** = balti mein token, har request ek leti hai, balti dheere-dheere bharti hai. Achanak thodi bheed theek, lagataar bheed nahi.
- **Distributed lock** = kai servers ke beech ek taala.
- **Pub/sub** = radio: jo abhi sun raha hai use sunai diya. **Stream** = register: baad mein aane wala bhi padh lega.

### Code
Types par ek nazar:

```redis
SET menu:dosa 80 EX 60
TTL menu:dosa
INCR views:home
HSET user:7 naam riya shehar Jaipur
HGETALL user:7
SADD aaj:aaye riya aman riya
SCARD aaj:aaye
ZADD score 90 riya 75 aman 99 dadi
ZRANGE score 0 1 REV WITHSCORES
```

**Cache-aside.** Teen raaste: padho, likho, aur Redis gir jaye to:

```python file=cache.py
import json, os
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True,
                   socket_timeout=0.5, socket_connect_timeout=0.5)

db = {7: {"naam": "Riya", "shehar": "Jaipur"}}      # nakli database
db_gaye = 0

def db_se(uid):
    global db_gaye
    db_gaye += 1
    return db[uid]

def user_lao(uid: int, client=r) -> dict:
    chaabi = f"dukaan:v1:user:{uid}"
    try:
        if (mila := client.get(chaabi)) is not None:
            return json.loads(mila)
    except redis.RedisError:
        return db_se(uid)              # cache gaya, dukaan chalti rahe
    user = db_se(uid)
    try:
        client.set(chaabi, json.dumps(user), ex=300)
    except redis.RedisError:
        pass
    return user

def user_badlo(uid: int, **naya):
    db[uid] = db[uid] | naya                 # pehle database
    r.delete(f"dukaan:v1:user:{uid}")        # phir copy hatao
```

```python
import redis
from redis.backoff import NoBackoff
from redis.retry import Retry
import cache

for _ in range(3):
    cache.user_lao(7)
print("3 baar maanga, database gaye:", cache.db_gaye)
cache.user_badlo(7, shehar="Kota")
print(cache.user_lao(7), "| database gaye:", cache.db_gaye)

band = redis.Redis(port=1, retry=Retry(NoBackoff(), 0))   # koi nahi yahan
print("Redis band:", cache.user_lao(7, client=band)["naam"])
```

**Session.** Login ki parchi. Har baar aane par umar badhe, logout par turant khatam:

```python file=session.py
import os, secrets
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
UMAR = 1800

def login(uid: int, role: str) -> str:
    sid = secrets.token_urlsafe(32)
    with r.pipeline() as p:                     # dono saath
        p.hset(f"sess:{sid}", mapping={"uid": uid, "role": role})
        p.expire(f"sess:{sid}", UMAR)
        p.sadd(f"user_sess:{uid}", sid)         # "sab jagah se logout"
        p.expire(f"user_sess:{uid}", 7 * 86400)
        p.execute()
    return sid

def kaun(sid: str) -> dict | None:
    data = r.hgetall(f"sess:{sid}")
    if data:
        r.expire(f"sess:{sid}", UMAR)
    return data or None

def sab_logout(uid: int) -> int:
    sids = r.smembers(f"user_sess:{uid}")
    return r.delete(f"user_sess:{uid}", *[f"sess:{s}" for s in sids]) - 1
```

```python
from session import kaun, login, sab_logout

phone, laptop = login(7, "admin"), login(7, "admin")
print(kaun(phone), "| nakli sid:", kaun("kuch-bhi"))
print("band hue:", sab_logout(7), "| phone ab:", kaun(phone))
```

**Token bucket.** "Dekho, ghatao, likho" teen kadam hain. Beech mein doosra server aa sakta hai. Isliye **Lua script**: Redis use ek saanjhe kadam ki tarah chalata hai:

```python file=had.py
import os
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)

BALTI = r.register_script("""
local badi, raftaar = tonumber(ARGV[1]), tonumber(ARGV[2])
local t = redis.call('TIME')
local abhi = tonumber(t[1]) + tonumber(t[2]) / 1000000
local b = redis.call('HMGET', KEYS[1], 'token', 'kab')
local token = tonumber(b[1]) or badi
local kab = tonumber(b[2]) or abhi
token = math.min(badi, token + math.max(0, abhi - kab) * raftaar)
local ok = token >= 1
if ok then token = token - 1 end
redis.call('HSET', KEYS[1], 'token', token, 'kab', abhi)
redis.call('EXPIRE', KEYS[1], math.ceil(badi / raftaar) + 1)
local ruko = 0
if not ok then ruko = math.ceil((1 - token) / raftaar) end
return {ok and 1 or 0, math.floor(token), ruko}
""")

def jaane_do(kaun: str, badi=5, raftaar=1.0):
    ok, bache, ruko = BALTI(keys=[f"had:{kaun}"], args=[badi, raftaar])
    return bool(ok), bache, ruko
```

```python
import time
from had import jaane_do

for i in range(7):
    ok, bache, ruko = jaane_do("riya")
    print(i + 1, "200" if ok else "429", f"bache={bache} ruko={ruko}s")
print("aman:", jaane_do("aman")[0])
time.sleep(1.2)
print("1.2 second baad riya:", jaane_do("riya")[0], jaane_do("riya")[0])
```

Redis 8.8 se ek nayi command **`INCREX`** bhi hai: ginti badhao, had batao, umar lagao, sab ek saath. Seedhi "minute mein 3" wali had ke liye Lua ki zaroorat nahi:

```redis
INCREX had:otp:riya UBOUND 3 EX 60 ENX
INCREX had:otp:riya UBOUND 3 EX 60 ENX
INCREX had:otp:riya UBOUND 3 EX 60 ENX
INCREX had:otp:riya UBOUND 3 EX 60 ENX
```

**Distributed lock**, aur uski had:

```python file=taala.py
import os, secrets
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
KHOLO = r.register_script("""
if redis.call('GET', KEYS[1]) == ARGV[1]
then return redis.call('DEL', KEYS[1]) end
return 0""")

def pakdo(naam: str, ms: int):
    mera = secrets.token_hex(8)
    if not r.set(f"lock:{naam}", mera, nx=True, px=ms):
        return None
    return mera, r.incr(f"lock_no:{naam}")     # (chaabi, fencing number)

def chhodo(naam: str, mera: str) -> bool:
    return bool(KHOLO(keys=[f"lock:{naam}"], args=[mera]))
```

```python
import time
from taala import chhodo, pakdo

class Store:                      # asli duniya: database ki row
    dekha, value = 0, None
    def likho(self, value, number):
        if number < self.dekha:
            return f"mana: number {number} purana hai"
        self.dekha, self.value = number, value
        return "likha"

store = Store()
a, a_no = pakdo("report", ms=200)
print("doosre ko:", pakdo("report", ms=200))
time.sleep(0.3)                          # A atak gaya, taala khud khula
b, b_no = pakdo("report", ms=5000)
print("B:", store.likho("B ki report", b_no))
print("A jaga aur likhne chala:", store.likho("A ki report", a_no))
print("A ne taala kholna chaha:", chhodo("report", a))
print("B ne khola:", chhodo("report", b), "| store:", store.value)
```

Taala kholne wali Lua ka naya chhota roop Redis 8.4 se hai: `DELEX chaabi IFEQ mera`. Purane server par Lua hi chalega.

**Pub/sub banaam stream:**

```python
import os
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)

print("koi nahi sun raha:", r.publish("khabar", "chhole khatam"), "log")
radio = r.pubsub(ignore_subscribe_messages=True)
radio.subscribe("khabar")
radio.get_message(timeout=1)
r.publish("khabar", "naye chhole aaye")
print("radio:", radio.get_message(timeout=1)["data"])

for s in ("chhole khatam", "naye chhole aaye"):
    r.xadd("register", {"baat": s}, maxlen=1000, approximate=True)
print("register:", [f["baat"] for _, f in r.xrange("register")])
```

### Line by line
- `aaj:aaye` mein riya do baar daali, ginti 2 hi. `ZRANGE ... REV` ne upar ke do diye.
- Chaabi `dukaan:v1:user:7`: app, version, cheez, id. Deploy mein JSON ki shakal badle to `v2` karo, purani copies tang nahi karengi.
- `user_badlo` pehle database, phir **delete**. Delete kyun, naya likh kyun nahi dete? Do log ek saath badlein to purana likhne wala baad mein likh sakta hai. Delete mein aisi galti ka mauka kam hai. Poora ilaaj Chapter 26 mein.
- Redis band tha, phir bhi `Riya` mila. `socket_timeout` na dete to har request latak jaati.
- `sab_logout` JWT mein nahi hota. Session ka yahi bada faayda hai.
- Balti: 5 chale, do ko 429, saath mein "itni der ruko". Yeh `Retry-After` header mein bhejo. Aman ki balti alag hai. 1.2 second mein ek token bana, isliye ek `True`, ek `False`.
- Ghadi Redis ki li (`TIME`), app servers ki nahi. Unki ghadiyan aage-peeche hoti hain.
- `INCREX` do number deta hai: nayi ginti, aur kitna sach mein badha. Chauthi baar badha `0`, yaani rok do. `ENX` ka matlab: umar sirf pehli baar lagao, warna har galat try par minute aage khisakta rahega.
- Lock: `NX` "nahi hai to rakho", `PX` umar. A atka, taala khul gaya, B ghus gaya. A jaga to use pata hi nahi ki taala gaya. **Fencing number** ne bachaya: store ne purana number mana kiya. A doosre ka taala bhi nahi khol paya, kyunki value uski nahi thi.
- `publish` ne `0 log` bataya: sandesh hawa mein gaya. Register mein dono hain.

**Lock ki had, saaf shabdon mein.** Redis ki replication der se hoti hai (Chapter 27). Master ne taala diya aur mar gaya, replica ko pata nahi tha: do logon ke paas taala. **Redlock** kai alag Redis se bahumat leta hai. Par uske docs bhi kehte hain: kaam lamba khinche to fencing lagao. Niyam: taala **mehnat bachane** ke liye theek hai (report do baar na bane). **Paise ki sachai** ke liye database ka `UNIQUE` ya `SELECT ... FOR UPDATE`.

**Do aur kaam ke dabbe.** **Geo** = "mere paas kaun hai", **bitmap** = lakhon haan/nahi bahut kam jagah mein:

```redis
GEOADD dukaan 75.787 26.912 riya 75.80 26.92 aman 77.209 28.613 dilli
GEOSEARCH dukaan FROMLONLAT 75.79 26.91 BYRADIUS 5 km ASC WITHDIST
SETBIT aaye:som 7 1
SETBIT aaye:som 9 1
SETBIT aaye:mangal 7 1
BITCOUNT aaye:som
BITOP AND dono aaye:som aaye:mangal
BITCOUNT dono
```

Dhyan do: Geo mein pehle **longitude**, phir latitude. Google Maps ulta dikhata hai. Bitmap mein user 7 = bit 7. Ek crore user ki aaj ki haazri lagbhag 1.2 MB. Dono din kaun aaya? `AND`.

### Galti mat karna
- `SETNX` phir alag se `EXPIRE` mat likho. Beech mein crash hua to taala hamesha ke liye band. Ek hi `SET ... NX PX`.
- Bina TTL wali cache chaabi. Memory chupchaap bharti hai, ek raat phat jaati hai.
- `KEYS *` production mein nahi, poora Redis ruk jata hai. `SCAN`.
- 50 chaabi ke liye 50 baar aana-jaana. `MGET` ya `pipeline` lo.
- Pub/sub se order ya payment mat bhejo. Sunne wala restart ho raha tha to gaya.
- Rate limit IP par lagaya aur app proxy ke peeche hai? Sab ka IP proxy ka dikhega, poora hostel ek saath block.

### Yaad rakho
Har chaabi ki umar, har "dekho phir badlo" ek hi kadam mein. Taala mehnat bachata hai, sachai database rakhta hai.

### Practice
Q25.1 Har kaam ke liye Redis ka type chuno: OTP, "aakhri 10 dekhe hue product", like karne walon ki list bina dohraav, cricket leaderboard, order events.
Q25.2 OTP banao: `otp_bhejo(phone)` aur `otp_jaancho(phone, code)`. 5 minute umar, 3 galat koshish par band, sahi hone par ek hi baar chale.
Q25.3 Sliding window rate limiter sorted set se likho: "pichhle 1 second mein 3".
Q25.4 `chhodo` mein Lua ki jagah `if r.get(...) == mera: r.delete(...)` likha. Kis pal tootega?
Q25.5 `user_lao` mein `KeyError` aaye (user hai hi nahi) to abhi kya hota hai? Kya khatra hai?

## 26. Cache ki bimariyan: tiffin wale ki chhutti

### Kahani
Office ke 200 log ek hi tiffin wale se khate hain. Ek din usne chhutti li. Saare 200 log ek saath neeche ki chhoti dhaba par toot pade. Dhaba bhi baith gaya. Dhaba roz theek chalta tha, kyunki asal bojh tiffin wala utha raha tha. Cache waisa hi hai: jab tak hai, database aaram se. Jis pal hata, asli bojh dikhta hai.

### Matlab kya hai
| Bimari | Kya hota hai | Ilaaj |
|---|---|---|
| **Stampede** | ek garam chaabi mari, sainkdon ek saath database gaye | ek banaye baaki rukein, ya pehle se taaza karo |
| **Penetration** | jo cheez hai hi nahi, baar-baar maangi | "nahi hai" bhi cache karo, **Bloom filter** |
| **Avalanche** | hazaaron chaabi ek hi pal mein mari, ya Redis gira | umar mein thoda **jitter**, had, breaker |
| **Hot key** | ek chaabi par itni bheed ki ek Redis kam pade | app ki memory mein chhoti copy, chaabi ki kai copy |
| **Stale data** | copy purani reh gayi | likhte waqt hatao, TTL, version |

- **Eviction** = memory bhar gayi, ab kise nikaalein. **LRU** = jo sabse der se use nahi hua. **LFU** = jo sabse kam use hota hai.
- **maxmemory** = Redis ko batayi had.

### Code
```redis start
```

Pehle **stampede** paida karte hain. 30 log, ek chaabi, database ko 50 ms lagte hain:

```python file=bhagdad.py
import json, os, secrets, threading, time
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
ginti, gin_taala = {"db": 0}, threading.Lock()

def dheema_db():
    with gin_taala:
        ginti["db"] += 1
    time.sleep(0.05)
    return {"dosa": 80}

def seedha():
    if (v := r.get("menu")) is None:
        r.set("menu", json.dumps(dheema_db()), ex=60)

def ek_banaye():
    for _ in range(100):
        if (v := r.get("menu")) is not None:
            return json.loads(v)
        mera = secrets.token_hex(4)
        if r.set("menu:lock", mera, nx=True, ex=5):
            try:
                if (v := r.get("menu")) is None:   # dobara dekho
                    v = json.dumps(dheema_db())
                    r.set("menu", v, ex=60)
                return json.loads(v)
            finally:
                if r.get("menu:lock") == mera:     # asli: Lua, Ch 25
                    r.delete("menu:lock")
        time.sleep(0.02)                           # doosra bana raha hai
    return dheema_db()                             # bahut der: khud jao

def bheed(kaam, log=30):
    r.delete("menu", "menu:lock")
    ginti["db"] = 0
    taiyaar = threading.Barrier(log)
    def ek():
        r.ping()
        taiyaar.wait()
        kaam()
    ts = [threading.Thread(target=ek) for _ in range(log)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    return ginti["db"]
```

```python
from bhagdad import bheed, ek_banaye, seedha

print("seedha   : database par 10 se zyada?", bheed(seedha) > 10)
print("ek_banaye: database gaye", bheed(ek_banaye))
```

Doosra ilaaj: umar khatam hone se **pehle** hi kabhi-kabhi koi ek naya bana de. Mashhoor formula (**XFetch**) har request par paasa phenkta hai. Khatam hone ke jitna paas, utna zyada mauka:

```python
import math, random

def pehle_hi(bacha: float, banane_mein: float, rng, beta=1.0) -> bool:
    return -banane_mein * beta * math.log(rng.random()) >= bacha

rng = random.Random(7)
for bacha in (60, 5, 1, 0.2):
    n = sum(pehle_hi(bacha, 0.5, rng) for _ in range(10_000))
    print(f"{bacha:>4} second bache: {n / 100:.1f}% log naya banayenge")
```

**Penetration.** Chor `user/-1`, `user/-2` maangta ja raha hai. Cache mein kabhi nahi milega. Pehla ilaaj "nahi hai" ko yaad rakhna, doosra **Bloom filter**: bits ki ek patti jo pakka bata de ki "yeh to hai hi nahi":

```python
import hashlib

class Bloom:
    def __init__(self, bits=10_000, baar=5):
        self.bits, self.baar, self.patti = bits, baar, 0

    def jagah(self, x):
        h = hashlib.sha256(str(x).encode()).digest()
        return [int.from_bytes(h[i * 4:i * 4 + 4]) % self.bits
                for i in range(self.baar)]

    def jodo(self, x):
        for j in self.jagah(x):
            self.patti |= 1 << j

    def shayad(self, x) -> bool:
        return all(self.patti >> j & 1 for j in self.jagah(x))

b = Bloom()
for uid in range(1000):
    b.jodo(uid)
print("asli 1000 mein se chhoote:",
      sum(not b.shayad(u) for u in range(1000)))
galat = sum(b.shayad(-u) for u in range(1, 10_001))
print(f"nakli 10000 mein se nikal gaye: {galat}")
```

**Avalanche.** Raat 12 baje 1000 chaabi bhari, sab ki umar 300 second:

```python
import random
from collections import Counter

rng = random.Random(1)
ek_jaisi = Counter(300 for _ in range(1000))
hili = Counter(300 + rng.randint(0, 60) for _ in range(1000))
print("ek second mein sabse zyada mari:", max(ek_jaisi.values()),
      "| jitter ke saath:", max(hili.values()))
```

**Stale data ki daud.** Do kaam ek saath, dheere-dheere dekho:

```python
import os
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
db = {"daam": 80, "v": 1}

def galat():
    db.update(daam=80, v=1); r.delete("dosa")
    padha = db["daam"]                 # A ne purana padha, phir atak gaya
    db.update(daam=90, v=2)            # B ne daam badla
    r.delete("dosa")                   # B ne copy hatayi
    r.set("dosa", padha, ex=300)       # A jaga, PURANA rakh diya
    return r.get("dosa")

RAKHO = r.register_script("""
local v = tonumber(redis.call('HGET', KEYS[1], 'v') or 0)
if tonumber(ARGV[2]) <= v then return 0 end
redis.call('HSET', KEYS[1], 'daam', ARGV[1], 'v', ARGV[2])
redis.call('EXPIRE', KEYS[1], 300)
return 1""")

def sahi():
    db.update(daam=80, v=1)
    a = dict(db)                                    # A ne purana padha
    db.update(daam=90, v=2)                         # B ne badla
    RAKHO(keys=["dosa2"], args=[db["daam"], db["v"]])
    RAKHO(keys=["dosa2"], args=[a["daam"], a["v"]]) # A der se aaya
    return r.hget("dosa2", "daam")

print("asli daam 90 | galat cache:", galat(), "| version wala:", sahi())
```

**Hot key** pakadna. Redis 8.6 se `HOTKEYS` command hai:

```python
import os
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
r.execute_command("HOTKEYS", "START", "METRICS", 1, "CPU", "COUNT", 2)
for i in range(3000):
    r.get("ipl:score" if i % 10 else f"user:{i}")
r.execute_command("HOTKEYS", "STOP")
jawab = str(r.execute_command("HOTKEYS", "GET"))
print("ipl:score pakda gaya:", "ipl:score" in jawab)
```

**Eviction.** Redis ko 1 MB zyada do aur bharte jao:

```python
import os
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
r.flushall()
had = r.info("memory")["used_memory"] + 1_000_000
r.config_set("maxmemory", had)

def bharo(niyam):
    r.config_set("maxmemory-policy", niyam)
    r.set("vip", "x", ex=9999)
    try:
        for i in range(3000):
            r.set(f"photo:{i}", "x" * 1000, ex=600)
            if i % 5 == 0:
                r.get("vip")                    # vip baar-baar kaam aata
    except redis.OutOfMemoryError:
        return f"likhna mana, padhna chalta: {r.get('vip')}"
    return (f"sab likha, bache {r.dbsize() < 1500 and 'aadhe se kam'},"
            f" vip bacha: {bool(r.exists('vip'))}")

print("noeviction :", bharo("noeviction"))
r.flushall()
print("allkeys-lru:", bharo("allkeys-lru"))
r.flushall()
print("allkeys-lfu:", bharo("allkeys-lfu"))
r.config_set("maxmemory", 0)
```

**Memory** ka hisaab chaabi-chaabi:

```redis
FLUSHALL
SET a 12345
HSET c naam riya shehar jaipur
OBJECT ENCODING a
OBJECT ENCODING c
MEMORY USAGE a
MEMORY USAGE c
```

### Line by line
- `seedha` mein dheron log ek saath database gaye. `ek_banaye` mein **1**. Baaki ne 20 ms ruk kar phir dekha. Ant mein `return dheema_db()` isliye ki taale wala mar jaye to log hamesha na latkein.
- XFetch: 60 second bache to koi nahi, 1 second bache to 100 mein 14, 0.2 bache to do tihai. Garam chaabi khatam hone se pehle hi nayi ho jaati hai, bina taale ke. `banane_mein` yahan 0.5 second hai: jo cheez banane mein dheemi, use utna pehle banao.
- Bloom: asli ek bhi nahi chhoota. Yeh **pakka** hai. Nakli mein lagbhag 1% nikal gaye ("shayad hai"), woh database jaakar pata chalega. 10,000 bits yaani lagbhag 1.2 KB mein 1000 log.
- Jitter: ek second mein 1000 ki jagah zyada se zyada 24.
- Stale daud: `galat` mein 300 second tak 80 dikhega jabki asli 90. `delete` ne bachaya nahi, kyunki A uske **baad** likh gaya. Version wale mein der se aaya purana mana ho gaya. Kam mehnat wala raasta: TTL chhoti rakho, itni der ka galat chalta ho to bas.
- `noeviction` mein likhna **error** deta hai, padhna chalta rehta hai. Queue ya session ke liye yahi sahi: chupchaap data gayab hone se error behtar. Sirf cache ho to `allkeys-lru` se shuru karo.
- Par dekho: `lru` ne garam `vip` ko bhi nikaal diya! Redis ka LRU andaaze se chalta hai aur uski ghadi 1 second ke kadam leti hai. Hamari poori bharaai usse tez ho gayi, to use sab ek jaise taaze lage. `lfu` ne **ginti** dekhi aur `vip` bacha liya. Kuch chaabi hamesha garam rehti hon to `allkeys-lfu` aazmao, apne asli bojh par.
- `12345` ko Redis number ki tarah rakhta hai (`int`). Chhota hash `listpack` mein ghana baithta hai. Chaabi khud bhi jagah leti hai, isliye 1 crore chaabi mein naam chhote rakhna farak daalta hai.

**Hot key ka ilaaj.** Ek chaabi ek hi Redis node par rehti hai, isliye node badhane se faayda nahi. (1) App ki memory mein 1-2 second ki copy. 20 servers hon to Redis par 20 request per second, chahe user lakh hon. (2) `score:1` se `score:8` tak copy, padhne wala ek chun le.

**Redis poora gir gaya to?** Yeh sabse badi avalanche hai. Sawaal poochho: kya database bina cache ke zinda rahega? Load test karo (Chapter 38). Nahi rahega to database ke darwaze par had lagao: ek saath 50 query, baaki ko turant 503. Thode logon ko "baad mein aao" poori site band hone se behtar hai.

### Galti mat karna
- Cache aur queue ek hi Redis mein `allkeys-lru` ke saath. Memory bhari to **queue ke order** bhi nikaal phenkega. Do alag Redis rakho.
- "Nahi hai" ki umar lambi mat rakho. User abhi bana, par 10 minute tak "nahi mila". 30-60 second kaafi.
- 5 MB ki value ek chaabi mein. Use bhejte waqt baaki sab rukte hain. Tod do, ya hataate waqt `UNLINK` (peeche se saaf karta hai).
- Cache ko `FLUSHALL` se "theek" karna. Woh khud avalanche hai.
- Cache ka hit ratio kabhi na dekhna. Agle chapter mein naapenge.

### Yaad rakho
Cache tabhi achha hai jab uske bina bhi dukaan khadi rahe. Ek banaye, baaki rukein, umar mein thoda jitter.

### Practice
Q26.1 `lao(chaabi, banao, ttl)` ek hi function likho jisme jitter ho aur `None` ("nahi hai") bhi 30 second cache ho.
Q26.2 Hot key ke liye `HalkiYaad` class banao: 1 second ki copy app ki memory mein, phir Redis. 1000 baar maango aur gino Redis kitni baar gaya.
Q26.3 Batao kaunsi bimari: (a) raat 12 baje har roz site 2 minute dheemi, (b) `product?id=99999999` ki bauchhar, (c) IPL final mein ek hi page par sab atke, (d) daam badla par purana dikh raha hai.
Q26.4 `Bloom` ke bits 10,000 se 5,000 aur 20,000 karke galti ki dar naapo.
Q26.5 Tumhare paas session, cache aur queue teeno hain. Kaunsi eviction policy aur kitne Redis rakhoge?

## 27. Redis production mein: register ki do copy

### Kahani
Kirane wale lala hisaab dimaag mein rakhte the: bahut tez, par ek din behosh hue aur sab udhaar bhool gaye. Bete ne do tareeke lagaye: raat ko poore khaate ki **photo**, aur din mein har udhaar **turant diary** mein. Phir ek bhanja saath baithne laga jo sab sunkar apni copy likhta hai. Lala bimaar to bhanja gaddi par. Redis ko production mein aise hi rakhte hain.

### Matlab kya hai
- **Persistence** = memory ka data disk par bhi. **RDB** = kabhi-kabhi poori photo. **AOF** (Append Only File) = har likhne wali command diary mein.
- **Replication** = ek **primary** par likho, **replica** uski copy rakhte hain. Copy **der se** pahunchti hai (**asynchronous**).
- **Sentinel** = 3 chowkidaar jo primary par nazar rakhte hain. Woh gire to milkar naya chunte hain. Yeh **failover** hai.
- **Cluster** = data kai nodes mein baanto. 16384 **hash slot** hain, har chaabi ka ek slot, har node ke paas kuch slot.
- **ACL** = Redis ke andar users aur unki ijazat.
- **Valkey** = Redis 7.2 se nikla alag project, Linux Foundation mein, BSD licence. Commands zyada tar wahi.

| | RDB | AOF (`everysec`) |
|---|---|---|
| Crash par kitna jayega | pichhli photo ke baad ka sab, kai minute | lagbhag 1 second |
| File | chhoti, backup ke liye achhi | badi |
| Restart | tez | dheema |
| Kab | sirf cache | session, queue. Zaroori data ho to dono |

### Code
Yahan hum sach ke chhote Redis server chalayenge, kai ek saath. Yeh madadgaar file unhe shuru karti hai aur ant mein band. Tumhare computer par `redis-server` ho to yahi chalega:

```python file=ghar.py
import atexit, random, socket, subprocess, tempfile, time
import redis
from redis.backoff import NoBackoff
from redis.retry import Retry

chalte = []

def khaali_port():
    while True:
        p = random.randint(20000, 40000)
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", p)):
                return p

def shuru(*args, conf=(), port=None, folder=None):
    port = port or khaali_port()
    folder = folder or tempfile.mkdtemp()
    p = subprocess.Popen(
        ["redis-server", *conf, "--port", str(port), "--dir", folder,
         "--bind", "127.0.0.1", *args], stdout=subprocess.DEVNULL)
    chalte.append(p)
    r = redis.Redis(port=port, decode_responses=True,
                    retry=Retry(NoBackoff(), 0))
    for _ in range(100):
        try:
            r.ping()
            break
        except redis.ConnectionError:
            time.sleep(0.05)
    r.proc, r.port, r.folder = p, port, folder
    return r

@atexit.register
def sab_band():
    for p in chalte:
        p.kill()
        p.wait()
```

**Bijli gayi (kill -9).** Teen dukaan: koi copy nahi, sirf photo, diary:

```python file=bijli.py
import os, time
from ghar import shuru

tareeke = {
    "kuch nahi": ["--save", "", "--appendonly", "no"],
    "RDB photo": ["--save", "", "--appendonly", "no"],
    "AOF diary": ["--save", "", "--appendonly", "yes"],
}
for naam, conf in tareeke.items():
    r = shuru(*conf)
    r.set("subah", 10)
    if naam.startswith("RDB"):
        r.save()                     # photo abhi li
    r.set("shaam", 20)               # photo ke baad ka udhaar
    time.sleep(1.2)                  # diary har second disk par
    r.proc.kill()
    r.proc.wait()
    n = shuru(*conf, folder=r.folder)
    print(f"{naam}: subah={n.get('subah')} shaam={n.get('shaam')}",
          sorted(os.listdir(r.folder)))
```

```vsh
python bijli.py
```

**Replica aur Sentinel.** Primary ko maar kar dekhte hain:

```python file=failover.py
import pathlib, tempfile, time
import redis
from redis.sentinel import MasterNotFoundError, Sentinel
from ghar import shuru

p = shuru("--save", "")
bhanje = [shuru("--save", "", "--replicaof", "127.0.0.1", str(p.port))
          for _ in range(2)]
while str(p.info("replication")).count("online") < 2:
    time.sleep(0.1)
p.set("udhaar:aman", 50)
print("kitni copy pakki:", p.wait(2, 1000))
print("replica se padha:", bhanje[0].get("udhaar:aman"))
try:
    bhanje[0].set("udhaar:aman", 0)
except redis.ReadOnlyError as e:
    print("replica par likha:", e)

chowkidaar = []
for _ in range(3):
    f = pathlib.Path(tempfile.mkdtemp(), "s.conf")
    f.write_text(f"sentinel monitor dukaan 127.0.0.1 {p.port} 2\n"
                 "sentinel down-after-milliseconds dukaan 1000\n"
                 "sentinel failover-timeout dukaan 5000\n")
    chowkidaar.append(shuru("--sentinel", conf=[str(f)]))

def taiyaar(s):
    try:
        s.execute_command("SENTINEL", "CKQUORUM", "dukaan")
    except redis.ResponseError:
        return False
    return len(s.execute_command("SENTINEL", "REPLICAS", "dukaan")) == 2

while not all(map(taiyaar, chowkidaar)):
    time.sleep(0.2)
s = Sentinel([("127.0.0.1", c.port) for c in chowkidaar])
print("abhi primary wahi hai:", s.discover_master("dukaan")[1] == p.port)

p.proc.kill()
while True:                          # app bhi aise hi dobara poochhti hai
    try:
        if s.discover_master("dukaan")[1] != p.port:
            break
    except MasterNotFoundError:
        pass
    time.sleep(0.2)
naya = s.master_for("dukaan", decode_responses=True)
naya.set("udhaar:riya", 30)
print("naya primary: aman", naya.get("udhaar:aman"),
      "riya", naya.get("udhaar:riya"))
```

```vsh
python failover.py
```

**Cluster.** Teen primary, 16384 slot baant liye:

```python file=jhund.py
import subprocess
import redis
from redis.cluster import RedisCluster
from ghar import shuru

nodes = [shuru("--save", "", "--cluster-enabled", "yes",
               "--cluster-bus-port-protected-mode", "no")
         for _ in range(3)]
pata = [f"127.0.0.1:{n.port}" for n in nodes]
out = subprocess.run(["redis-cli", "--cluster", "create", *pata,
                      "--cluster-yes"], capture_output=True, text=True)
print("sab slot bante:", "All 16384 slots covered" in out.stdout)

c = RedisCluster(host="127.0.0.1", port=nodes[0].port,
                 decode_responses=True)
for i in range(300):
    c.set(f"user:{i}", i)
print("teeno node par chaabi:", [n.dbsize() for n in nodes])

for k in ("laddu", "{riya}:tokri", "{riya}:naam"):
    print(f"{k:<13} slot {c.keyslot(k)}")
def galat_node():
    for n in nodes:
        try:
            n.get("laddu")
        except redis.exceptions.MovedError:
            return "MOVED"
print("galat node se poochha:", galat_node())
try:
    c.execute_command("SUNION", "a", "b")
except redis.exceptions.RedisClusterException as e:
    print("do slot ek command:", type(e).__name__)
```

```vsh
python jhund.py
```

**Nazar aur taala.** Ek user jo sirf apni chaabiyon ko chhoo sake:

```redis
ACL SETUSER dukaan on >nakli-lamba-password ~dukaan:* +@read +@write -@dangerous
ACL DRYRUN dukaan GET dukaan:menu
ACL DRYRUN dukaan GET bank:khaata
ACL DRYRUN dukaan FLUSHALL
```

```python
import os
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
r.config_resetstat()
r.config_set("slowlog-log-slower-than", 0)      # seekhne ke liye: sab
r.set("menu", "dosa")
for i in range(20):
    r.get("menu" if i % 5 else "nahi-hai")
s, m = r.info("stats"), r.info("memory")
hit, miss = s["keyspace_hits"], s["keyspace_misses"]
print(f"hit ratio {hit / (hit + miss):.0%}")
print("slowlog mein kuch:", len(r.slowlog_get(5)) > 0)
print("had lagi hai?", m["maxmemory"] != 0, "| niyam:",
      m["maxmemory_policy"])
print("nikaale gaye:", s["evicted_keys"], "| mana connection:",
      s["rejected_connections"])
```

Production ki config ka chhota namoona, **yahan nahi chalaya**:

```text file=redis.conf
bind 10.0.1.5                  # sirf andar ka network
tls-port 6379
port 0                         # bina taale wala port band
aclfile /etc/redis/users.acl
maxmemory 3gb                  # 4 GB ki machine: fork ke liye jagah
maxmemory-policy allkeys-lru
appendonly yes
appendfsync everysec
```

### Line by line
- `kuch nahi`: dono gaye. `RDB`: subah wala bacha, shaam wala gaya. `AOF`: dono bache. Folder mein `dump.rdb` aur `appendonlydir` dikhe.
- `p.wait(2, 1000)`: "2 replica tak pahuncha?" Iska matlab copy pahunchi, par docs saaf kehte hain ki isse Redis pakka-pakka (strong consistency) nahi ban jata.
- Replica par likhna mana. Padhna chalta hai, par thoda purana mil sakta hai.
- Sentinel 3 kyun? Akela chowkidaar khud so gaya to? `2` = kam se kam do maanein ki primary mar gaya. Teeno alag machine par rakho.
- Failover ke beech ke pal mein `MasterNotFoundError` aaya, isliye loop. Asli app ko bhi yahi sambhalna hai: thoda ruko, phir poochho. Aur jo likha replica tak nahi pahuncha tha, woh gaya.
- Cluster: 300 chaabi teeno par lagbhag barabar. Galat node ne jawab nahi, `MOVED` diya: "udhar jao". Cluster samajhne wali client library yeh khud sambhalti hai.
- `{riya}` **hash tag** hai: sirf bracket ke andar ka hissa slot tay karta hai, isliye dono ka slot ek. `SUNION a b` toota kyunki dono alag slot mein hain.
- `cluster-bus-port-protected-mode no`: nodes aapas mein ek alag port par baat karte hain. Yeh naya Redis (8.12) us port par taala na ho to shuru hi nahi hota. Humne `no` sirf isliye likha ki server `127.0.0.1` par band hai. Asli cluster mein `tls-cluster yes`.
- ACL: `dukaan:*` ke bahar aur `FLUSHALL` dono mana. `ACL DRYRUN` bina chalaye batata hai.
- `had lagi hai? False`: Redis ki apni had nahi hoti. Machine ki memory khatam hui to Linux use maar dega. `maxmemory` khud likho.

**Kaunsa kab?**

| Zaroorat | Lo |
|---|---|
| sirf cache, 5 minute band chalega | ek Redis, bina persistence |
| session, queue | primary + replica + Sentinel, AOF |
| data ek machine ki memory se bada, ya likhna bahut | Cluster |
| raat ko chain se sona | managed (AWS ElastiCache, AWS book Chapter 12) |

**Kin number par nazar:** hit ratio, `used_memory` banaam `maxmemory`, `evicted_keys`, `rejected_connections`, replica kitna peeche, `SLOWLOG`, aur command ka p99 time.

**Licence.** Redis 8 se teen licence mein se ek chuno: RSALv2, SSPLv1 ya AGPLv3. Company app mein use karna aam baat hai. Usse managed service bana kar bechna ho to vakeel se poochho. Valkey BSD mein hai. Kai cloud ab Valkey bhi dete hain. Is book ki zyada tar baat dono par ek jaisi hai, par `INCREX`, `HOTKEYS` jaisi nayi commands sirf naye Redis ki hain.

### Galti mat karna
- Redis ka port internet par khula. Aise server minton mein dhoondh liye jaate hain. Andar ka network, password, TLS.
- `KEYS`, `FLUSHALL`, bada `LRANGE 0 -1`: ek command sabko rok deti hai.
- 4 GB machine par `maxmemory 4gb`. RDB aur AOF rewrite ke waqt fork thodi aur memory maangta hai.
- Replica ko backup samajhna. Galti se `FLUSHALL` chala to replica bhi usi pal khaali. Backup = `dump.rdb` ki copy doosri jagah.
- Sirf ek database number (`SELECT 1`) se alag-alag app baantna. Memory aur speed saanjhi hi rehti hai, aur Cluster mein sirf `0` hai.

### Yaad rakho
Photo, diary, bhanja, chowkidaar. Har ek alag bimari ki dawa hai. Pehle poochho: yeh data chala jaye to kya hoga?

### Practice
Q27.1 Teen app: (a) sirf menu cache, (b) login session, (c) kaam ki queue. Persistence, replica, eviction policy chuno, ek line kyun.
Q27.2 `bijli.py` jaisa program: AOF `everysec` ke saath 100 likho aur likhte hi `kill`. Restart par kya **guarantee** hai aur kya nahi? Soch kar likho, phir chala kar dekho.
Q27.3 Cluster mein `MGET user:1 user:2` toota. Do raaste batao.
Q27.4 Ek reporting user banao jo sirf padh sake, sirf `report:*`. `ACL DRYRUN` se saabit karo.
Q27.5 Redis ki alert list banao: 5 number, kab jagana, kab sirf ticket.

## 28. Queue aur events: darzi ki parchiyan

### Kahani
Darzi ke paas shaadi ke mausam mein 40 log ek saath aaye. Woh sabko khada nahi rakhta. Naap leta hai, **parchi** kaat kar kaante par taang deta hai, "shukravar ko aana". Peeche do karigar kaante se ek-ek parchi uthate hain. Karigar bimaar pada to parchi kaante par wapas. Kapda hi kharab nikla to parchi alag dabbe mein, "malik dekhe". Kaanta = **queue**.

### Matlab kya hai
**Kyun?** (1) User ko turant jawab, bhaari kaam baad mein. (2) Achanak bheed ko jhelna. (3) Email service giri ho to bhi order chale. (4) Ek event, kai sunne wale.

- **Producer** daalta hai, **consumer** (worker) uthata hai, **broker** beech ka kaanta.
- **Ack** = "kaam ho gaya, parchi phaad do".
- **At-most-once** = kho sakta hai, dohrega nahi. **At-least-once** = khoyega nahi, **dohra sakta hai**. Zyada tar queue yahi deti hain.
- **Idempotent consumer** = wahi parchi do baar aaye to asar ek hi baar.
- **Retry with backoff** = fail par dobara, har baar zyada ruk kar.
- **Dead letter queue** (DLQ) = baar-baar fail hui parchi ka alag dabba.
- **Outbox pattern** = order aur "event bhejna hai" dono ek hi database transaction mein.

**Kafka ke shabd:** **topic** = register ka naam. **Partition** = register ke hisse, kram sirf hisse ke **andar** pakka. **Offset** = kaunsi line tak padha. **Consumer group** = ek team, jo hisse aapas mein baant leti hai.

| | **RabbitMQ** | **Kafka** | **SQS** |
|---|---|---|---|
| Soch | dakghar: parchi baanto, phaado | register: likha raha, sab apni jagah se padhein | AWS ka taiyaar kaanta |
| Padhne ke baad | hat jata hai | rehta hai (din/size ki had tak), phir se padh sakte ho | delete karna padta hai |
| Kram | queue mein | partition ke andar | FIFO queue mein |
| Kab | task, routing, priority | bahut events, kai teams, replay | AWS par ho, server nahi sambhalna |

Chhoti app mein **PostgreSQL ki table** ya **Redis Stream** kaafi hai. FastAPI book Chapter 20 mein table wali queue bani thi.

### Code
**Redis Stream par worker.** Pehla worker beech mein mar jata hai:

```redis
XGROUP CREATE orders karigar $ MKSTREAM
XADD orders 1-1 id A1 cheez dosa
XADD orders 2-1 id A2 cheez chai
XREADGROUP GROUP karigar w1 COUNT 1 STREAMS orders >
```

`w1` ne A1 uthaya aur gir gaya, `XACK` nahi kiya. Parchi khoyi nahi, **pending** mein hai:

```redis
XPENDING orders karigar
XAUTOCLAIM orders karigar w2 0 0 COUNT 10 JUSTID
XACK orders karigar 1-1
XPENDING orders karigar
```

Ab poora worker: retry, DLQ, aur dohraav se bachav:

```python file=worker.py
import os
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
KAAM, TEAM, KHARAB, HAD = "email", "daak", "email:dlq", 3

def shuru():
    try:
        r.xgroup_create(KAAM, TEAM, id="0", mkstream=True)
    except redis.ResponseError:
        pass                                  # pehle se hai

def ek_chakkar(naam, karo, atka_ms=0):
    """Pehle doosron ki atki parchi, phir nayi."""
    atki = r.xautoclaim(KAAM, TEAM, naam, min_idle_time=atka_ms)[1]
    nayi = r.xreadgroup(TEAM, naam, {KAAM: ">"}, count=10)
    for mid, data in atki + (nayi[0][1] if nayi else []):
        baar = r.xpending_range(KAAM, TEAM, mid, mid, 1)[0]
        n = baar["times_delivered"]
        try:
            karo(data)
        except Exception as e:
            print(f"  {data['id']} fail, koshish {n}: {e}")
            if n >= HAD:
                r.xadd(KHARAB, data | {"kyun": str(e)})
                r.xack(KAAM, TEAM, mid)
            continue                          # ack nahi: phir milegi
        r.xack(KAAM, TEAM, mid)
```

```python
from worker import KAAM, KHARAB, ek_chakkar, r, shuru

bheje, kharab_din = [], {"X2": 1}       # X2 pehli baar fail, phir theek

def email(data):
    if data["kisko"] == "":
        raise ValueError("pata khaali")
    if kharab_din.get(data["id"], 0) > 0:
        kharab_din[data["id"]] -= 1
        raise TimeoutError("email server so raha")
    if not r.set(f"ho_gaya:{data['id']}", 1, nx=True, ex=86400):
        print(f"  {data['id']} pehle ho chuka, chhoda")
        return
    bheje.append(data["id"])

shuru()
for i, k in [("X1", "riya"), ("X2", "aman"), ("X3", ""), ("X1", "riya")]:
    r.xadd(KAAM, {"id": i, "kisko": k})
for chakkar in range(1, 4):
    print("chakkar", chakkar)
    ek_chakkar("w1", email)
print("bheje:", bheje, "| DLQ:", [d for _, d in r.xrange(KHARAB)])
```

**Backoff with jitter.** Sab ek hi pal mein dobara na aayein:

```python
import random

def ruko(koshish, base=1.0, had=60.0, rng=random):
    return rng.uniform(0, min(had, base * 2 ** (koshish - 1)))

rng = random.Random(3)
for k in range(1, 8):
    print(k, f"had {min(60, 2 ** (k - 1)):>2}s",
          [f"{ruko(k, rng=rng):.1f}" for _ in range(3)])
```

**Outbox.** Order database mein likha, phir queue ko batane se pehle app gir gayi. Order hai, email kabhi nahi. Ulta karo to email gaya, order nahi. Ilaaj: dono **ek transaction** mein:

```python
import os
import psycopg
import redis

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
db = psycopg.connect(os.environ["DATABASE_URL"], autocommit=True)
db.execute("""
CREATE TABLE orders (id int PRIMARY KEY, cheez text NOT NULL);
CREATE TABLE outbox (id bigserial PRIMARY KEY, topic text NOT NULL,
                     data text NOT NULL, bheja timestamptz);
CREATE TABLE sms_ho_gaya (event_id bigint PRIMARY KEY);
""")

def order(oid, cheez):
    with db.transaction():
        db.execute("INSERT INTO orders VALUES (%s, %s)", (oid, cheez))
        db.execute("INSERT INTO outbox (topic, data) VALUES (%s, %s)",
                   ("order_bana", f"{oid}:{cheez}"))

def dakiya(gir_jao=False):
    """Outbox se uthao, queue mein daalo, nishaan lagao."""
    with db.transaction():
        rows = db.execute("""SELECT id, topic, data FROM outbox
            WHERE bheja IS NULL ORDER BY id LIMIT 100
            FOR UPDATE SKIP LOCKED""").fetchall()
        for eid, topic, data in rows:
            r.xadd(topic, {"eid": eid, "data": data})
            if gir_jao:
                raise RuntimeError("dakiya gir gaya")
            db.execute("UPDATE outbox SET bheja = now() WHERE id = %s",
                       (eid,))
    return len(rows)

def sms(eid):
    """Nishaan aur asar ek hi transaction mein."""
    with db.transaction():
        c = db.execute("INSERT INTO sms_ho_gaya VALUES (%s)"
                       " ON CONFLICT DO NOTHING", (eid,))
        return "bheja" if c.rowcount else "dohra, chhoda"

order(1, "dosa")
try:
    order(1, "chai")                       # wahi id: poora wapas
except psycopg.errors.UniqueViolation:
    print("order 1 dobara: mana")
print("outbox:", db.execute("SELECT data FROM outbox").fetchall())
try:
    dakiya(gir_jao=True)
except RuntimeError as e:
    print(e)
print("dobara uthaya:", dakiya(), "| phir:", dakiya())
for _, m in r.xrange("order_bana"):
    print("event", m["eid"], "->", sms(int(m["eid"])))
```

**Chhota Kafka.** Asli Kafka yahan nahi hai. Uski soch 30 line mein:

```python file=chhota_kafka.py
import zlib
from collections import defaultdict

class Topic:
    def __init__(self, hisse):
        self.log = [[] for _ in range(hisse)]     # sirf neeche likho
        self.offset = defaultdict(int)            # (team, hissa) -> kahan

    def bhejo(self, chaabi, baat):
        h = zlib.crc32(chaabi.encode()) % len(self.log)
        self.log[h].append((chaabi, baat))
        return h, len(self.log[h]) - 1            # hissa, offset

    def baanto(self, workers):
        """Har hissa team ke ek hi worker ke paas."""
        kiska = {w: [] for w in workers}
        for h in range(len(self.log)):
            kiska[workers[h % len(workers)]].append(h)
        return kiska

    def padho(self, team, hisse, kitne=10):
        out = []
        for h in hisse:
            o = self.offset[team, h]
            naye = self.log[h][o:o + kitne]
            self.offset[team, h] += len(naye)     # commit
            out += naye
        return out

    def peeche(self, team):                       # consumer lag
        return sum(len(l) - self.offset[team, h]
                   for h, l in enumerate(self.log))
```

```python
from chhota_kafka import Topic

t = Topic(hisse=3)
for i, (kaun, kya) in enumerate([
        ("riya", "order"), ("kabir", "order"), ("riya", "paisa"),
        ("mira", "order"), ("riya", "pahuncha"), ("kabir", "cancel")]):
    print(kaun, kya, "-> hissa %d, offset %d" % t.bhejo(kaun, kya))

kiska = t.baanto(["w1", "w2"])
print("baantwara:", kiska)
print("4 worker  :", t.baanto(["w1", "w2", "w3", "w4"]))
sab = [x for w in kiska for x in t.padho("email", kiska[w])]
print("riya ka kram:", [b for k, b in sab if k == "riya"])
print("peeche: email", t.peeche("email"), "| hisaab", t.peeche("hisaab"))
t.offset["email", 0] = t.offset["email", 1] = t.offset["email", 2] = 0
print("replay:", len(t.padho("email", [0, 1, 2])), "events phir se")
```

### Line by line
- `w1` ke girne par A1 khoya nahi. `XPENDING` ne dikhaya, `XAUTOCLAIM` ne `w2` ko diya. Yeh **at-least-once** hai: agar `w1` email bhej kar `XACK` se pehle marta to email dobara jaata.
- Worker: `X2` doosri koshish mein chala. `X3` ka pata khaali tha, teen baar fail, DLQ mein `kyun` ke saath. `X1` dohraya to chhod diya.
- Dhyan se dekho: `ho_gaya` nishaan **pehle** lagaya, phir bheja. Beech mein gire to email kabhi nahi jayega. Ulta karein to do baar ja sakta hai. Bahar ki service ke saath dono pakka nahi ho sakte. Isliye achhi services **idempotency key** leti hain: wahi id bhejo, woh khud dohraav rok degi.
- Jab asar apne hi database mein ho to pakka raasta hai: `sms()` jaisa, nishaan aur asar ek transaction mein.
- Outbox: dakiya gira, order ka event stream mein **do baar** aaya, par `sms` ne doosra chhod diya. Outbox + idempotent consumer, yahi jodi asli "exactly once jaisa asar" deti hai.
- `FOR UPDATE SKIP LOCKED`: do dakiye ek hi parchi par nahi ladte.
- Kafka: Riya ke teeno event ek hi hisse mein gaye, isliye kram bacha: order, paisa, pahuncha. Chaabi (`user_id`) chunna hi kram chunna hai. 3 hisse aur 4 worker: ek khaali baitha hai. Isliye partition ki ginti worker ki had hai.
- `hisaab` team ne kuch nahi padha, uska **lag** 6. Dono teams ek doosre se azaad hain. Offset peeche kiya to **replay**. RabbitMQ mein phaadi hui parchi wapas nahi aati.

**Kafka ke baare mein do nayi baatein.** Kafka 4 mein ZooKeeper nahi chahiye, woh apna sardaar khud chunta hai (**KRaft**). Aur **share groups** aaye hain: usme ek partition kai worker saath padh sakte hain aur parchi ek-ek ack hoti hai, yaani queue jaisa bartaav.

**SQS** mein utha hua sandesh 30 second (default) ke liye chhup jata hai (**visibility timeout**). Delete nahi kiya to phir dikhega. AWS book Chapter 15 mein poora hai. **RabbitMQ 4** ki quorum queue 20 baar fail hone par sandesh ko hata deti hai, DLQ set ho to wahan bhejti hai.

### Galti mat karna
- "Hamari queue exactly-once hai" maan kar consumer likhna. Consumer ko hamesha dohraav jhelna aana chahiye.
- DLQ banayi par us par alarm nahi. Mahine baad 40,000 order usme pade milte hain.
- Kharab parchi ko bina had ke turant retry. Woh worker ko hamesha ghumati rahegi (**poison message**).
- Event mein poori file ya password mat daalo. Id bhejo, worker khud padh le.
- Event ki shakal achanak badalna. Purane event line mein pade hain. Naye khaane jodo, purane mat hatao.
- Kaam 5 minute ka aur visibility timeout 30 second: teen worker ek hi kaam karenge.

### Yaad rakho
Parchi khoyegi nahi, par dohra sakti hai. Isliye: outbox se bhejo, idempotent banakar uthao, DLQ par nazar rakho.

### Practice
Q28.1 Batao RabbitMQ, Kafka, SQS ya Postgres table: (a) chhoti app, din ke 200 email, (b) 6 teams ko har click chahiye, replay bhi, (c) AWS par photo chhoti karna, koi server nahi sambhalna, (d) alag region ke order alag worker ko.
Q28.2 Payment event do baar aaya. Aisa consumer likho ki Riya ke wallet mein 100 ek hi baar jude (PostgreSQL).
Q28.3 `Topic` mein `bhejo` ko bina chaabi ke bari-bari hisse mein daalne layak banao. Kya khoya?
Q28.4 DLQ se parchi theek karke wapas `email` stream mein daalne wala `wapas_daalo()` likho.
Q28.5 Har second 50 parchi aati hain, ek worker 8 nibata hai. Kitne worker? 10 minute sab band rahe to kitni parchi jamegi, aur 10 worker kitni der mein khatam karenge?

## Revision Test 5

R5.1 User ka request browser se database tak jaata hai. Raaste ke saare cache kram se likho aur har ek ko saaf karne ka tareeka.
R5.2 `private`, `no-cache`, `no-store`, `s-maxage` mein farak ek-ek line mein.
R5.3 Stampede, penetration, avalanche: ek line pehchaan, ek line ilaaj.
R5.4 Redis lock ka taala khul gaya par kaam chal raha hai. Kya bigdega aur kaise bachoge?
R5.5 RDB, AOF, replica, Sentinel, Cluster: kaun kis bimari ki dawa hai?
R5.6 `cache_ya_db(r, db_fn, chaabi, ttl)` likho jo Redis girne par bhi jawab de.
R5.7 Outbox kyun chahiye? Bina uske do tarah ki gadbad batao.
R5.8 Kafka mein 6 partition aur 8 worker ki ek team. Kitne kaam karenge? Kram kahan tak pakka hai?

## Project 5: Mela Ticket Counter

**Goal:** Mele ke jhoole ke sirf 20 ticket. Ek saath sau log toot padenge. Aisa counter banao jo zyada na beche, dohra kaam na kare, aur email baad mein bheje.

**Kaise dikhega:**

```text
100 log, 20 ticket
bike: 20 | khatam: 80 | database mein: 20
wahi request dobara: wahi ticket mila
bot 10 baar: 5 aage gaye, 5 ko 429
email: 19 bheje, 1 DLQ (pata galat tha), dohra event chhoda
bache dikhao: 0
```

**Niyam:**

- Ticket ki asli ginti PostgreSQL mein. Redis bas bheed ko darwaze par rokta hai.
- Har request ke saath `key` (idempotency). Wahi key dobara aaye to wahi jawab.
- Ek user ke liye token bucket: 5 ki balti.
- Ticket aur outbox ki parchi ek hi transaction mein.
- Email worker: dohraav jhele, 3 fail par DLQ.
- "Kitne bache" 2 second ke cache se, ticket bikne par cache hate.

**Steps:**

1. Tables: `jhoola(bache CHECK >= 0)`, `tickets(key UNIQUE)`, `outbox`, `email_ho_gaya`.
2. `kharido(user, key)`: had, transaction, `UPDATE ... WHERE bache > 0`.
3. 100 thread se hamla, ginti jaancho.
4. Same key do baar, aur ek bot.
5. Dakiya: outbox se Redis Stream.
6. Worker: retry, DLQ, dohraav.
7. `bache()` cache-aside se.

**Extra challenge:** Dakiya ko do process mein chalao aur saabit karo ki koi parchi nahi khoyi. Phir `bache` ko Redis `DECR` se pehle hi ghatao, taaki database tak sirf 20 ke aas-paas log pahunchein. Redis aur database ki ginti alag ho jaye to kaise milaoge?
