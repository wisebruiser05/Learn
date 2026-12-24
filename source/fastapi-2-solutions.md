### Q16.1
```python
import os
from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    port: int = Field(default=8000, ge=1024, le=65535)

print(Settings().port)
os.environ["PORT"] = "80"
try:
    Settings()
except ValidationError as e:
    print(e.errors()[0]["msg"])
```
App shuru hi nahi hui, aur wajah saaf likhi hai.
### Q16.2
```python file=app_wali.py
from fastapi import FastAPI
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    naam: str = "Dukaan"
    jwt_secret: SecretStr

def create_app(s: Settings) -> FastAPI:
    app = FastAPI(title=s.naam)

    @app.get("/")
    def home():
        return {"dukaan": s.naam}
    return app
```
```python pytest
from fastapi.testclient import TestClient
from app_wali import Settings, create_app

def test_naam():
    s = Settings(_env_file=None, naam="Test", jwt_secret="x" * 32)
    with TestClient(create_app(s)) as c:
        assert c.get("/").json() == {"dukaan": "Test"}
```
`_env_file=None` se `.env` nahi padhi gayi. Khud di hui value environment se bhi badi hoti hai.
### Q16.3
```python
import os
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

class DbSettings(BaseModel):
    host: str
    port: int = 5432

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_nested_delimiter="__")
    db: DbSettings

os.environ["DB__HOST"] = "db.andar"
os.environ["DB__PORT"] = "6000"
print(Settings().db)
```
### Q16.4
- JWT secret: environment, server par secret manager se.
- Page ka default size: code. Har jagah same hai.
- Database ka pata: environment (usme password hota hai).
- GST ki dar: database mein, tareekh ke saath. Woh badalti hai, aur purane bill purani dar par hi rahenge.
### Q16.5
App galti se band ho to bhi pool aur files theek se band hon. Bina `finally` ke `yield` par error aate hi neeche ka safai wala code chhoot jayega.
### Q17.1
```python
from pydantic import BaseModel, Field

class Order:                      # asli mein SQLAlchemy model
    cheez, rupaye = "dosa", 80

class OrderBadlo(BaseModel):
    cheez: str = Field(default="", min_length=1)
    rupaye: int = Field(default=0, gt=0)

def badlo(order, data: OrderBadlo):
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(order, k, v)

o = Order()
badlo(o, OrderBadlo.model_validate({"rupaye": 90}))
print(o.cheez, o.rupaye)
```
`exclude_unset` sirf wahi deta hai jo client ne sach mein bheja. Defaults yahan kabhi use nahi hote. Asli endpoint mein `order` ko `db.get` se laao, "kiska hai" jaancho, commit dependency karegi.
### Q17.2
```python
import os
from sqlalchemy import CheckConstraint, create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import (DeclarativeBase, Mapped, Session,
                            mapped_column)

class Base(DeclarativeBase):
    pass

class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (CheckConstraint("rupaye > 0", name="rupaye_plus"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    rupaye: Mapped[int]

engine = create_engine(os.environ["DATABASE_URL"])
Base.metadata.create_all(engine)
with Session(engine) as db:
    db.add(Order(rupaye=-5))
    try:
        db.commit()
    except IntegrityError as e:
        print(e.orig.diag.constraint_name)
```
Database ne roka. Pydantic pehli deewar hai, database aakhri. Koi script seedha database mein likhe to sirf aakhri deewar bachati hai.
### Q17.3
```python
import os
from sqlalchemy import ForeignKey, create_engine, func, select
from sqlalchemy.orm import (DeclarativeBase, Mapped, Session,
                            mapped_column)

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    naam: Mapped[str]

class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

engine = create_engine(os.environ["DATABASE_URL"])
Base.metadata.create_all(engine)
with Session(engine) as db:
    db.add_all([User(id=1, naam="riya"), User(id=2, naam="dadi")])
    db.flush()
    db.add_all([Order(user_id=1), Order(user_id=1)])
    q = (select(User.naam, func.count(Order.id))
         .outerjoin(Order, Order.user_id == User.id)
         .group_by(User.id).order_by(User.naam))
    print([tuple(r) for r in db.execute(q)])
```
`outerjoin` se dadi bhi aayi. `count(Order.id)` likha, `count(*)` nahi: `count(*)` dadi ko bhi 1 gin deta.
### Q17.4
```python
import os
from concurrent.futures import ThreadPoolExecutor
from sqlalchemy import create_engine, select
from sqlalchemy.orm import (DeclarativeBase, Mapped, Session,
                            mapped_column)

class Base(DeclarativeBase):
    pass

class Khaata(Base):
    __tablename__ = "khaate"
    naam: Mapped[str] = mapped_column(primary_key=True)
    paise: Mapped[int]

engine = create_engine(os.environ["DATABASE_URL"])
Base.metadata.create_all(engine)

def bhejo(db: Session, se: str, ko: str, kitne: int) -> None:
    if kitne <= 0 or se == ko:
        raise ValueError("galat rakam ya khaata")
    q = (select(Khaata).where(Khaata.naam.in_([se, ko]))
         .order_by(Khaata.naam).with_for_update())     # dono par taala
    k = {x.naam: x for x in db.scalars(q)}
    if k[se].paise < kitne:
        raise ValueError("paise kam hain")
    k[se].paise -= kitne
    k[ko].paise += kitne

with Session(engine) as db, db.begin():
    db.add_all([Khaata(naam="riya", paise=100), Khaata(naam="om", paise=0)])

def koshish(_):
    try:
        with Session(engine) as db, db.begin():
            bhejo(db, "riya", "om", 60)
        return "gaya"
    except ValueError as e:
        return str(e)

with ThreadPoolExecutor(2) as pool:
    print(sorted(pool.map(koshish, range(2))))
with Session(engine) as db:
    print([(k.naam, k.paise) for k in db.scalars(
        select(Khaata).order_by(Khaata.naam))])
```
Bina `with_for_update` ke dono 100 dekhte aur dono 60 bhej dete. `order_by` se taale hamesha ek hi kram mein lagte hain, isliye do log ek doosre ka intezaar karte hue atakte nahi (deadlock).
### Q17.5
3 x 2 x (10 + 10) = 120, had 100. Bheed ke waqt naye connection ko database mana karega aur 500 aayenge. Ilaaj: `pool_size=5, max_overflow=5` (60), ya PgBouncer. Admin aur migration ke liye bhi kuch connection bache rehne do.
### Q18.1
`op.alter_column("users", "naam", new_column_name="poora_naam")`. Isse data bacha rehta hai. App band nahi ho sakti to expand/contract ke chaar deploy.
### Q18.2
Diary ke do aakhri panne ho gaye ("multiple heads"), Alembic rukega. `alembic merge heads -m "milao"` se ek jodne wala panna banao. Ya abhi production par nahi gaya to doosre panne ka `down_revision` pehle wale par laga do. Phir dono milakar test karo.
### Q18.3
```python file=naya.py
import sqlalchemy as sa
from alembic import op

def upgrade() -> None:
    op.add_column("users", sa.Column(
        "bana_kab", sa.DateTime(timezone=True),
        server_default=sa.func.now(), nullable=False))
```
```python
import os
import sqlalchemy as sa
from alembic.migration import MigrationContext
from alembic.operations import Operations
import naya

engine = sa.create_engine(os.environ["DATABASE_URL"])
with engine.begin() as c:
    c.execute(sa.text("CREATE TABLE users (id int)"))
    c.execute(sa.text("INSERT INTO users VALUES (1), (2)"))
    with Operations.context(MigrationContext.configure(c)):
        naya.upgrade()
    q = "SELECT count(bana_kab), bool_and(bana_kab = now()) FROM users"
    print(c.execute(sa.text(q)).one())
```
`server_default` ki wajah se purani rows bhi bhar gayi. Dhyan do: unme "abhi" ka samay hai, asli banne ka nahi. Yeh team ko batao.
### Q18.4
Ek hi lamba transaction: 5 crore rows par taala, users ke badlaav ruke, disk par purane roop jama, aur beech mein toota to sab shuru se. Tukdon mein karo: 5-10 hazaar rows, commit, thoda ruko, agla. Aisa bharna aksar migration se alag script mein hota hai.
### Q18.5
Tests, backup dekho, migration, naya code. Migration aisi ho ki purana code uske saath bhi chale. Column hatana ho to ulta: pehle code (jo use nahi karta), phir migration.
### Q19.1
Sign badalne se rokta hai, padhne se nahi. Token kisi log, proxy ya browser mein dikha to phone sabke saamne. Token mein sirf id rakho.
### Q19.2
```python
import time

class NakliRedis:                       # test ke liye chhota roop
    def __init__(self): self.d = {}
    def set(self, k, v, ex): self.d[k] = time.time() + ex
    def exists(self, k): return int(self.d.get(k, 0) > time.time())

r = NakliRedis()   # asli: redis.Redis.from_url(os.environ["REDIS_URL"])

def band_karo(jti: str, exp: float) -> None:
    bacha = int(exp - time.time()) + 1
    if bacha > 0:
        r.set(f"band:{jti}", 1, ex=bacha)

def band_hai(jti: str) -> bool:
    return bool(r.exists(f"band:{jti}"))

band_karo("abc", time.time() + 600)
band_karo("purana", time.time() - 600)
print(band_hai("abc"), band_hai("purana"), len(r.d))
```
TTL token ki bachi umar jitna. Token khatam to entry bhi khatam, list kabhi bhaari nahi hoti.
### Q19.3
```python
from fastapi import HTTPException

orders = {1: {"id": 1, "user_id": 7}, 2: {"id": 2, "user_id": 8}}

def mera_order(id: int, user: dict) -> dict:
    o = orders.get(id)
    if o is None or (o["user_id"] != user["id"]
                     and user["role"] != "admin"):
        raise HTTPException(404, "Order nahi mila")
    return o

aman, admin = {"id": 8, "role": "grahak"}, {"id": 1, "role": "admin"}
print(mera_order(2, aman), mera_order(1, admin))
for id in [1, 99]:
    try:
        mera_order(id, aman)
    except HTTPException as e:
        print(id, e.status_code, e.detail)
```
Doosre ka order aur jo hai hi nahi, dono ka jawab ek jaisa. Asli code mein shart SQL ke `where` mein hi lagao.
### Q19.4
User ke saare refresh token (sab parivar) database se hatao. Access token 10 minute mein khud khatam honge. Turant chahiye to `users` mein `token_version` number rakho, token mein bhi wahi daalo, password badle to 1 badha do. Jis phone se badla, use naya token do.
### Q19.5
**HS256**: ek hi secret banata bhi hai aur jaanchta bhi. Ek hi app ho to theek. **RS256**: private key banati hai, public key sirf jaanchti hai. Kai services token jaanchein to unhe public key do. Unme se koi chori ho to bhi nakli token nahi ban sakta.
### Q20.1
CORS browser ka niyam hai, Postman browser nahi hai. Server par `CORSMiddleware` mein website ka poora origin (scheme aur port ke saath) jodo. Aur dhyan se dekho: kabhi-kabhi asli galti 500 hoti hai aur browser use "CORS error" dikhata hai.
### Q20.2
```python
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()

def banao(naam):
    async def m(request, call_next):
        print(naam, "andar")
        response = await call_next(request)
        print(naam, "bahar")
        return response
    return m

app.middleware("http")(banao("A"))
app.middleware("http")(banao("B"))

@app.get("/")
def home():
    print("  endpoint")
    return {}

TestClient(app).get("/")
```
`B` baad mein juda, isliye sabse bahar.
### Q20.3
```python
from fastapi import HTTPException

HAD = {"normal": 2, "premium": 5}
ginti: dict[tuple, int] = {}         # asli mein Redis: INCR + EXPIRE

def limit(user: dict, abhi: float) -> None:
    key = (user["id"], int(abhi // 60))
    ginti[key] = ginti.get(key, 0) + 1
    if ginti[key] > HAD[user["prakar"]]:
        raise HTTPException(429, "Thoda ruko")

def kitne_paas(user):
    paas = 0
    for _ in range(10):
        try:
            limit(user, abhi=0)
            paas += 1
        except HTTPException:
            pass
    return paas

print(kitne_paas({"id": 1, "prakar": "normal"}),
      kitne_paas({"id": 2, "prakar": "premium"}))
```
FastAPI mein `limit` ek dependency hogi jo `kaun_hai` se user maange. Isliye bina login wale yahan tak aate hi nahi.
### Q20.4
Error ke text mein andar ki baatein hoti hain. Jaise: database ki error mein table, column aur user ka data; file ki error mein server ka folder; bahar ki API ki error mein chaabi wala URL. Chor ko naksha mil jaata hai. User ko id do, baaki log mein.
### Q20.5
```python
import logging, sys
import redis

logging.basicConfig(stream=sys.stdout, format="%(levelname)s %(message)s")
log = logging.getLogger("limit")
r = redis.Redis(host="127.0.0.1", port=1, socket_connect_timeout=0.2)

def jaane_do(kaun: str, kitni: int) -> bool:
    key = f"limit:{kaun}"
    try:
        with r.pipeline() as p:
            p.incr(key)
            p.expire(key, 60, nx=True)
            return p.execute()[0] <= kitni
    except redis.RedisError as e:
        log.warning("limit band hai: %s", type(e).__name__)
        return True

print(jaane_do("riya", 5))
```
Port 1 par koi Redis nahi hai, phir bhi request gayi. Is log par alarm lagao. Login jaise raaste par `return False` wala roop behtar ho sakta hai.
### Q21.1
Live score: SSE. Chat: WebSocket. LLM ka jawab: SSE. Roz ki report: koi connection nahi, schedule wala job aur email.
### Q21.2
```python app
import csv, io
from fastapi import FastAPI, HTTPException, UploadFile

app = FastAPI(max_body_size=1_000_000)

@app.post("/bikri")
def bikri(file: UploadFile):
    sahi = kharab = 0
    text = io.TextIOWrapper(file.file, encoding="utf-8-sig", newline="")
    try:
        for n, row in enumerate(csv.DictReader(text), start=1):
            if n > 1000:
                raise HTTPException(413, "1000 rows tak hi")
            if (row.get("daam") or "").isdecimal():
                sahi += 1
            else:
                kharab += 1
    except UnicodeDecodeError:
        raise HTTPException(415, "UTF-8 CSV bhejo") from None
    finally:
        text.detach()              # file FastAPI khud band karega
    return {"sahi": sahi, "kharab": kharab}
```
```python
from fastapi.testclient import TestClient
from main import app

c = TestClient(app)
for data in [b"naam,daam\npen,10\nbag,abc\n",
             b"naam,daam\n" + b"pen,1\n" * 1001, b"\xff\xfe\x00"]:
    r = c.post("/bikri", files={"file": ("a.csv", data)})
    print(r.status_code, r.json())
```
### Q21.3
```python app
import re
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

DABBA = Path("uploads")
DABBA.mkdir(exist_ok=True)
(DABBA / ("a" * 32 + ".png")).write_bytes(b"photo")
app = FastAPI()

@app.get("/photo/{id}")
def photo(id: str):
    p = DABBA / id
    if not re.fullmatch(r"[0-9a-f]{32}\.(png|jpg)", id) or not p.is_file():
        raise HTTPException(404, "Photo nahi mili")
    return FileResponse(p, headers={"X-Content-Type-Options": "nosniff"})
```
```python pytest
from fastapi.testclient import TestClient
from main import app

c = TestClient(app)

def test_photo():
    r = c.get("/photo/" + "a" * 32 + ".png")
    assert (r.status_code, r.content) == (200, b"photo")
    for naam in ["b" * 32 + ".png", "main.py", "..%2Fmain.py"]:
        assert c.get("/photo/" + naam).status_code == 404
```
Photo sabke liye nahi hai to yahan "kiski hai" bhi jaancho.
### Q21.4
```python
from collections import deque

class Dheere:
    def __init__(self, kitne: int, second: float):
        self.kitne, self.second, self.pal = kitne, second, deque()

    def theek(self, abhi: float) -> bool:
        while self.pal and self.pal[0] <= abhi - self.second:
            self.pal.popleft()
        if len(self.pal) >= self.kitne:
            return False
        self.pal.append(abhi)
        return True

d = Dheere(5, 1.0)
print(sum(d.theek(i / 10) for i in range(100)), "of 100 gaye")
```
Har WebSocket ka apna `Dheere` banao, `theek(time.monotonic())` jhooth ho to message chhodo, baar-baar kare to connection band.
### Q21.5
```python app
from collections.abc import AsyncIterable
from typing import Annotated
from fastapi import FastAPI, Header
from fastapi.sse import EventSourceResponse, ServerSentEvent

app = FastAPI()
KHABAR = ["toss", "chauka", "chhakka", "out", "jeet"]   # asli: database

@app.get("/khabar", response_class=EventSourceResponse)
async def khabar(last_event_id: Annotated[int, Header()] = 0
                 ) -> AsyncIterable[ServerSentEvent]:
    for n, k in enumerate(KHABAR, start=1):
        if n > last_event_id:
            yield ServerSentEvent(data=k, id=str(n))
```
```python
from fastapi.testclient import TestClient
from main import app

r = TestClient(app).get("/khabar", headers={"Last-Event-ID": "3"})
print(r.text.strip())
```
Yeh header browser ka `EventSource` khud bhejta hai. Shart yeh ki purane events kahin rakhe hon.
### Q22.1
Pehle database badlo aur **commit** karo, phir cache hatao. Ulta karoge to beech mein koi purana data padh kar wapas cache mein rakh dega, aur TTL tak galat dikhega. Commit wale tareeke mein bhi ek chhoti khidki bachti hai (koi pehle se purana padh chuka ho), isliye TTL phir bhi zaroori hai.
### Q22.2
```redis start
```
```python
import json, os, time
from concurrent.futures import ThreadPoolExecutor
import redis

r = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
db_baar = []

def dheema_db():
    db_baar.append(1)
    time.sleep(0.1)
    return {"bhaav": 40}

def bhaav():
    for _ in range(100):
        if mila := r.get("bhaav"):
            return json.loads(mila)
        if r.set("bhaav:taala", 1, nx=True, ex=5):
            try:
                data = dheema_db()
                r.set("bhaav", json.dumps(data), ex=300)
                return data
            finally:
                r.delete("bhaav:taala")
        time.sleep(0.02)              # koi aur la raha hai
    return dheema_db()                # bahut der hui, khud jao

with ThreadPoolExecutor(20) as pool:
    jawab = list(pool.map(lambda _: bhaav(), range(20)))
print(len(jawab), "log, database", len(db_baar), "baar")
```
Taale par TTL hai, taaki la raha process mar jaye to taala hamesha na laga rahe. Kaam 5 second se lamba ho sakta ho to taala doosre ka bhi mit sakta hai: tab taale mein apna random number rakho aur wahi ho tabhi hatao.
### Q22.3
```redis start
```
```python
import os
import redis

r = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
r.lpush("kaam:chalte", "p1", "p2")

def wapas_daalo() -> int:
    n = 0
    while r.lmove("kaam:chalte", "kaam:naye", "LEFT", "RIGHT"):
        n += 1
    return n

print(wapas_daalo(), r.lrange("kaam:naye", 0, -1))
```
Worker `RIGHT` se uthata hai. Sabse purani parchi (`p1`) sabse aakhir mein `RIGHT` par rakhi, isliye pehle wahi nikalegi. Yeh sirf tab chalao jab koi worker nahi chal raha, jaise worker shuru hote waqt. Kai worker hon to har worker ki apni `chalte` list rakho, warna chalte hue kaam bhi wapas chale jayenge.
### Q22.4
- Menu: haan, 5-10 minute, badle to hatao.
- Bank balance: faisle ke liye kabhi nahi.
- Mausam: haan, 10-30 minute.
- Login user ka naam: ho sakta hai, 1-5 minute, key mein user id. Par id se ek row laana waise bhi tez hai, pehle naapo.
### Q22.5
```redis start
```
```python
import os
import redis

r = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)

def baad_mein(kaam: str, kab: float) -> None:
    r.zadd("baad", {kaam: kab})

def jo_ho_gaye(abhi: float) -> list[str]:
    taiyaar = r.zrange("baad", "-inf", abhi, byscore=True)
    # zrem 1 de to yeh kaam mera; 0 de to doosra worker le gaya
    return [k for k in taiyaar if r.zrem("baad", k)]

baad_mein("doodh garam", 600)
baad_mein("dawai", 300)
print(jo_ho_gaye(299), jo_ho_gaye(300), jo_ho_gaye(9999))
```
Score = kab karna hai. `zrem` ek hi worker ko 1 deta hai, isliye kaam do log nahi uthate.
### Q23.1
```python app
import os
import redis
from fastapi import FastAPI, Response

r = redis.Redis(host="127.0.0.1", port=1, socket_connect_timeout=0.2)
app = FastAPI()

@app.get("/ready")
def ready(response: Response):
    halat = {"database": "theek"}        # Chapter 23 jaisi jaanch
    try:
        r.ping()
        halat["redis"] = "theek"
    except redis.RedisError:
        halat["redis"] = "band, cache ke bina chal rahe hain"
    if halat["database"] != "theek":
        response.status_code = 503
    return halat
```
```try
GET /ready
```
Sirf cache ho to `200` hi do, app dheemi chalegi par chalegi. Redis ke bina login ya queue hi na chale to `503`. Sab servers ek saath "taiyaar nahi" bol dein to poori app gayab, isliye soch kar.
### Q23.2
Code ki ek line badalne par bhi us kadam se aage sab dobara banega. Matlab har build mein saare packages phir se install, minute lagenge. Jo kam badalta hai woh upar, jo roz badalta hai woh neeche.
### Q23.3
Har naya user = har metric ki nayi ginti. 10 lakh users par Prometheus ki memory bhar jayegi. Metric "kitne" batata hai, "kaun" ke liye log ya trace mein `user_id` rakho.
### Q23.4
RAM: 2000 / 300 = 6, par system ke liye bhi chhodo, to 5. Database: 100 / 10 = 10 workers tak. CPU: 8. Sabse chhoti had RAM ki hai: **4 se 5**. Phir asli bheed jaisa test chala kar naapo.
### Q23.5
1. Purane version par wapas jao. Jasoosi baad mein.
2. Dekho 5xx ruke ya nahi. Nahi ruke to wajah deploy nahi thi.
3. Kaunsa raasta aur kab se: metrics. Ek request id ka poora log.
4. Us deploy mein kya-kya badla: code, migration, setting, package.
5. Pehle test likho jo yeh galti pakde, theek karo, dobara deploy. Team ko chhoti kahani likho, kisi ko daante bina.
### R3.1
pool: lifespan. Request id: middleware. "Sirf admin": dependency. GST ki dar: settings nahi, database (tareekh ke saath). Roz ki report: queue/cron wala alag worker.
### R3.2
N+1. `select(User).options(selectinload(User.orders))`.
### R3.3
1. `phone` khaali-chalega jodo (turant hota hai). 2. Naya code deploy: har nayi row mein phone bhare. 3. Purani rows 5-10 hazaar ke tukdon mein bharo. 4. `CHECK (phone IS NOT NULL) NOT VALID` lagao, phir alag se `VALIDATE`: yeh lamba taala nahi leta. 5. Ab `SET NOT NULL` jaldi hota hai, phir check hatao. Beech-beech mein `lock_timeout`.
### R3.4
Access: 10 minute tak chor woh sab kar sakta hai jo user. Phir khud band. Jaldi rokna ho to `jti` ki kaali list. Refresh: chor naye access leta reh sakta hai, par jaise hi asli user apna purana chalayega, dobara-use pakda jayega aur poora parivar band. Isliye rotation zaroori.
### R3.5
```python
def limiter(kitni: int, second: int):
    ginti: dict[tuple[str, int], int] = {}

    def theek(kaun: str, abhi: float) -> bool:
        khidki = int(abhi // second)
        for k in [k for k in ginti if k[1] < khidki]:
            del ginti[k]                       # purani khidki saaf
        ginti[kaun, khidki] = ginti.get((kaun, khidki), 0) + 1
        return ginti[kaun, khidki] <= kitni
    return theek

theek = limiter(2, 60)
print([theek("riya", t) for t in [0, 1, 2, 59, 60]], theek("om", 2))
```
4 workers par har ek ki apni ginti: asli had 2 ki jagah 8 tak ho jayegi, aur restart par sab bhool jayega. Isliye Redis.
### R3.6
Dono rukne wale hain, `async def` mein poora server jam jayega. Ya to endpoint ko `def` banao, ya `redis.asyncio` aur `await asyncio.sleep(1)` lo.
### R3.7
Client: wahi `Idempotency-Key` ke saath dobara bheje, backoff se. Server: us user aur key ka order pehle se hai to wahi lauta de, nahi to banaye. Taala database ke `UNIQUE` niyam se.
### R3.8
`/health` sirf zinda hona batata hai. Database band, migration chhooti, ya ek hi raaste mein bug ho sakta hai. Dekho: `/ready`, metrics mein kaunsa path 5xx de raha hai, phir us request id ke logs.
### P3
Folder ka naksha:
```text
tiffin/      settings.py db.py models.py suraksha.py redis_kaam.py
             auth.py dishes.py orders.py main.py worker.py
migrations/  env.py versions/
tests/       conftest.py test_api.py
pyproject.toml  Dockerfile  .dockerignore
.github/workflows/ci.yml
```
```python file=tiffin/__init__.py
"""Tiffin Orders API."""
```
```python file=tiffin/settings.py
from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """DATABASE_URL, REDIS_URL aur JWT_SECRET environment se aate hain."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = Field(repr=False)
    redis_url: str = Field(repr=False)
    jwt_secret: SecretStr = Field(min_length=32)
    access_minute: int = Field(default=10, ge=1, le=60)
    refresh_din: int = Field(default=14, ge=1, le=90)
    origins: list[str] = []


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
```
```python file=tiffin/db.py
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import MetaData, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from tiffin.settings import get_settings

# create_engine abhi judta nahi, pehli query par judta hai
engine = create_engine(
    get_settings().database_url, pool_size=5, max_overflow=5, pool_pre_ping=True
)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(column_0_label)s",
            "uq": "uq_%(table_name)s_%(column_0_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s",
            "pk": "pk_%(table_name)s",
        }
    )


def get_db() -> Iterator[Session]:
    with SessionLocal() as db:  # error aayi to close par rollback
        yield db
        db.commit()


Db = Annotated[Session, Depends(get_db, scope="function")]
```
```python file=tiffin/models.py
from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from tiffin.db import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    naam: Mapped[str] = mapped_column(String(50), unique=True)
    password_hash: Mapped[str] = mapped_column(String(300))
    role: Mapped[str] = mapped_column(String(20), server_default="grahak")


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"
    hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    parivar: Mapped[str] = mapped_column(String(32), index=True)
    khatam: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    use_hua: Mapped[bool] = mapped_column(default=False)


class Dish(Base):
    __tablename__ = "dishes"
    __table_args__ = (CheckConstraint("daam > 0", name="daam_plus"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    naam: Mapped[str] = mapped_column(String(80), unique=True)
    daam: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    chalu: Mapped[bool] = mapped_column(default=True)


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (
        UniqueConstraint("user_id", "idem_key", name="uq_orders_user_key"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    idem_key: Mapped[str] = mapped_column(String(64))
    chhaap: Mapped[str] = mapped_column(String(64))
    halat: Mapped[str] = mapped_column(String(20), default="naya")
    kul: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    bana_kab: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    items: Mapped[list["OrderItem"]] = relationship(
        cascade="all, delete-orphan", order_by="OrderItem.dish_id"
    )


class OrderItem(Base):
    __tablename__ = "order_items"
    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"), primary_key=True
    )
    dish_id: Mapped[int] = mapped_column(
        ForeignKey("dishes.id"), primary_key=True
    )
    kitne: Mapped[int]
    daam: Mapped[Decimal] = mapped_column(Numeric(10, 2))  # us waqt ka


class Outbox(Base):
    __tablename__ = "outbox"
    id: Mapped[int] = mapped_column(primary_key=True)
    kya: Mapped[str] = mapped_column(String(40))
    data: Mapped[dict[str, Any]] = mapped_column(JSONB)
    koshish: Mapped[int] = mapped_column(default=0)
    ho_gaya_kab: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
```
```python file=tiffin/suraksha.py
"""Chapter 19 wala. Asli project mein hash ke liye pwdlib[argon2] lo."""

import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta

import jwt

from tiffin.settings import get_settings

ISS, AUD = "tiffin-auth", "tiffin-api"


def _scrypt(password: str, salt: bytes) -> str:
    return hashlib.scrypt(
        password.encode(), salt=salt, n=2**14, r=8, p=5
    ).hex()


def hash_banao(password: str) -> str:
    salt = secrets.token_bytes(16)
    return f"{salt.hex()}${_scrypt(password, salt)}"


def hash_jaancho(password: str, rakha: str) -> bool:
    salt, asli = rakha.split("$")
    return hmac.compare_digest(_scrypt(password, bytes.fromhex(salt)), asli)


NAKLI_HASH = hash_banao(secrets.token_hex(8))


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def access_banao(user_id: int) -> str:
    s, abhi = get_settings(), datetime.now(UTC)
    claims = {
        "sub": str(user_id),
        "iat": abhi,
        "exp": abhi + timedelta(minutes=s.access_minute),
        "iss": ISS,
        "aud": AUD,
    }
    return jwt.encode(
        claims, s.jwt_secret.get_secret_value(), algorithm="HS256"
    )


def access_padho(token: str) -> int:
    claims = jwt.decode(
        token,
        get_settings().jwt_secret.get_secret_value(),
        algorithms=["HS256"],
        issuer=ISS,
        audience=AUD,
        options={"require": ["exp", "sub"]},
    )
    return int(claims["sub"])
```
```python file=tiffin/redis_kaam.py
import json
import logging
from collections.abc import Callable
from typing import Any

import redis
from fastapi import HTTPException

from tiffin.settings import get_settings

log = logging.getLogger(__name__)
r = redis.Redis.from_url(
    get_settings().redis_url, decode_responses=True, socket_timeout=1
)


def limit(key: str, kitni: int, second: int) -> None:
    with r.pipeline() as p:
        p.incr(f"limit:{key}")
        p.expire(f"limit:{key}", second, nx=True)
        ginti = p.execute()[0]
    if ginti > kitni:
        raise HTTPException(429, "Thoda ruko", {"Retry-After": str(second)})


def cache_se(key: str, lao: Callable[[], Any], ttl: int) -> Any:
    try:
        if (mila := r.get(key)) is not None:
            return json.loads(str(mila))
    except redis.RedisError:
        log.warning("cache band hai")
        return lao()
    data = lao()
    r.set(key, json.dumps(data), ex=ttl)
    return data


def cache_hatao(key: str) -> None:
    try:
        r.delete(key)
    except redis.RedisError:
        log.warning("cache nahi hata: %s", key)
```
```python file=tiffin/auth.py
import secrets
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import APIRouter, Body, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from tiffin.db import Db
from tiffin.models import RefreshToken, User
from tiffin.redis_kaam import limit
from tiffin.settings import get_settings
from tiffin.suraksha import (
    NAKLI_HASH,
    access_banao,
    access_padho,
    hash_banao,
    hash_jaancho,
    token_hash,
)

router = APIRouter(prefix="/auth", tags=["Login"])
oauth2 = OAuth2PasswordBearer(tokenUrl="auth/login")
Token = Annotated[str, Body(embed=True, max_length=200)]


class NayaUser(BaseModel):
    naam: str = Field(min_length=2, max_length=50, pattern=r"^[a-z0-9_]+$")
    password: str = Field(min_length=8, max_length=100)


class Jodi(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"  # noqa: S105


def mana(msg: str = "Token galat ya purana hai") -> HTTPException:
    return HTTPException(401, msg, headers={"WWW-Authenticate": "Bearer"})


def kaun_hai(token: Annotated[str, Depends(oauth2)], db: Db) -> User:
    try:
        user = db.get(User, access_padho(token))
    except (jwt.InvalidTokenError, ValueError):
        raise mana() from None
    if user is None:
        raise mana()
    return user


AbhiUser = Annotated[User, Depends(kaun_hai)]


def role_chahiye(role: str) -> Callable[[User], None]:
    def jaancho(user: AbhiUser) -> None:
        if user.role != role:
            raise HTTPException(403, "Ijazat nahi")

    return jaancho


def jodi_do(db: Session, user_id: int, parivar: str) -> Jodi:
    token = secrets.token_urlsafe(32)
    umar = timedelta(days=get_settings().refresh_din)
    db.add(
        RefreshToken(
            hash=token_hash(token),
            user_id=user_id,
            parivar=parivar,
            khatam=datetime.now(UTC) + umar,
        )
    )
    return Jodi(access_token=access_banao(user_id), refresh_token=token)


def parivar_band(db: Session, parivar: str) -> None:
    db.execute(delete(RefreshToken).where(RefreshToken.parivar == parivar))


@router.post("/signup", status_code=201)
def signup(data: NayaUser, db: Db) -> dict[str, str]:
    db.add(User(naam=data.naam, password_hash=hash_banao(data.password)))
    try:
        db.flush()
    except IntegrityError:
        raise HTTPException(409, "Naam pehle se hai") from None
    return {"naam": data.naam}


@router.post("/login")
def login(
    request: Request,
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Db,
) -> Jodi:
    ip = request.client.host if request.client else "?"
    limit(f"login:{ip}:{form.username[:50]}", 5, 60)
    user = db.scalar(select(User).where(User.naam == form.username))
    rakha = user.password_hash if user else NAKLI_HASH
    if not hash_jaancho(form.password, rakha) or user is None:
        raise mana("Naam ya password galat")
    return jodi_do(db, user.id, secrets.token_hex(16))


@router.post("/refresh")
def refresh(refresh_token: Token, db: Db) -> Jodi:
    # taala: ek hi token do jagah se ek saath aaye to line mein lage
    t = db.get(RefreshToken, token_hash(refresh_token), with_for_update=True)
    if t is None or t.khatam < datetime.now(UTC):
        raise mana()
    if t.use_hua:
        parivar_band(db, t.parivar)
        db.commit()  # neeche raise hai: commit na kiya to rollback hoga!
        raise mana("Dobara login karo")
    t.use_hua = True
    return jodi_do(db, t.user_id, t.parivar)


@router.post("/logout", status_code=204)
def logout(refresh_token: Token, db: Db) -> None:
    if t := db.get(RefreshToken, token_hash(refresh_token)):
        parivar_band(db, t.parivar)
```
```python file=tiffin/dishes.py
from decimal import Decimal
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from tiffin.auth import role_chahiye
from tiffin.db import Db
from tiffin.models import Dish
from tiffin.redis_kaam import cache_hatao, cache_se

router = APIRouter(prefix="/dishes", tags=["Menu"])
admin = [Depends(role_chahiye("admin"))]
MENU = "menu:v1"
Daam = Annotated[Decimal, Field(gt=0, max_digits=10, decimal_places=2)]


class DishIn(BaseModel):
    naam: str = Field(min_length=2, max_length=80)
    daam: Daam


class DishBadlo(BaseModel):
    daam: Daam = Decimal(1)  # default kabhi use nahi hota: exclude_unset
    chalu: bool = True


class DishOut(DishIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    chalu: bool


@router.get("", response_model=list[DishOut])
def menu(db: Db) -> Any:
    def lao() -> list[dict[str, Any]]:
        q = select(Dish).where(Dish.chalu).order_by(Dish.naam)
        return [
            DishOut.model_validate(d).model_dump(mode="json")
            for d in db.scalars(q)
        ]

    return cache_se(MENU, lao, ttl=300)


@router.post("", status_code=201, dependencies=admin)
def jodo(data: DishIn, db: Db) -> DishOut:
    dish = Dish(**data.model_dump())
    db.add(dish)
    try:
        db.commit()
    except IntegrityError:
        raise HTTPException(409, "Yeh dish pehle se hai") from None
    cache_hatao(MENU)  # commit ke baad
    return DishOut.model_validate(dish)


@router.patch("/{id}", dependencies=admin)
def badlo(id: int, data: DishBadlo, db: Db) -> DishOut:
    dish = db.get(Dish, id)
    if dish is None:
        raise HTTPException(404, "Dish nahi mili")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(dish, k, v)
    db.commit()
    cache_hatao(MENU)
    return DishOut.model_validate(dish)
```
```python file=tiffin/orders.py
import hashlib
from collections import Counter
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, Query, Response
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Select, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from tiffin.auth import AbhiUser
from tiffin.db import Db
from tiffin.models import Dish, Order, OrderItem, Outbox, User

router = APIRouter(prefix="/orders", tags=["Orders"])
Key = Annotated[
    str, Header(alias="Idempotency-Key", min_length=8, max_length=64)
]


class ItemIn(BaseModel):
    dish_id: int
    kitne: int = Field(ge=1, le=50)


class OrderIn(BaseModel):
    items: list[ItemIn] = Field(min_length=1, max_length=20)


class ItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    dish_id: int
    kitne: int
    daam: Decimal


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    halat: str
    kul: Decimal
    items: list[ItemOut]


def mere(user: User) -> Select[Order]:
    """Har query yahin se shuru: doosre ka order kabhi milega hi nahi."""
    q = select(Order).options(selectinload(Order.items))
    return q if user.role == "admin" else q.where(Order.user_id == user.id)


def pehle_wala(
    db: Session, user_id: int, key: str, chhaap: str
) -> Order | None:
    q = (
        select(Order)
        .options(selectinload(Order.items))
        .where(Order.user_id == user_id, Order.idem_key == key)
    )
    order = db.scalar(q)
    if order is not None and order.chhaap != chhaap:
        raise HTTPException(422, "Yeh key doosre order ki hai")
    return order


def items_banao(db: Session, data: OrderIn) -> list[OrderItem]:
    kitne: Counter[int] = Counter()
    for i in data.items:
        kitne[i.dish_id] += i.kitne
    q = select(Dish).where(Dish.id.in_(kitne))
    dishes = {d.id: d for d in db.scalars(q)}
    if len(dishes) != len(kitne):
        raise HTTPException(404, "Dish nahi mili")
    if not all(d.chalu for d in dishes.values()):
        raise HTTPException(409, "Dish band hai")
    return [
        OrderItem(dish_id=i, kitne=n, daam=dishes[i].daam)
        for i, n in kitne.items()
    ]


@router.post("", status_code=201)
def order_karo(
    data: OrderIn, key: Key, user: AbhiUser, db: Db, response: Response
) -> OrderOut:
    user_id = user.id
    chhaap = hashlib.sha256(data.model_dump_json().encode()).hexdigest()
    order = pehle_wala(db, user_id, key, chhaap)
    if order is None:
        items = items_banao(db, data)
        order = Order(
            user_id=user_id,
            idem_key=key,
            chhaap=chhaap,
            items=items,
            kul=sum((i.daam * i.kitne for i in items), Decimal(0)),
        )
        db.add(order)
        try:
            db.flush()
            db.add(Outbox(kya="order_sms", data={"order_id": order.id}))
            return OrderOut.model_validate(order)
        except IntegrityError:  # theek usi pal doosri request jeet gayi
            db.rollback()
            order = pehle_wala(db, user_id, key, chhaap)
            if order is None:
                raise
    response.status_code = 200
    return OrderOut.model_validate(order)


@router.get("")
def sab(
    user: AbhiUser,
    db: Db,
    pehle: Annotated[int | None, Query(description="is id se purane")] = None,
    kitne: Annotated[int, Query(ge=1, le=50)] = 20,
) -> list[OrderOut]:
    q = mere(user).order_by(Order.id.desc()).limit(kitne)
    if pehle is not None:
        q = q.where(Order.id < pehle)
    return [OrderOut.model_validate(o) for o in db.scalars(q)]


@router.get("/{id}")
def ek(id: int, user: AbhiUser, db: Db) -> OrderOut:
    order = db.scalar(mere(user).where(Order.id == id))
    if order is None:
        raise HTTPException(404, "Order nahi mila")
    return OrderOut.model_validate(order)
```
```python file=tiffin/main.py
import json
import logging
import re
import sys
import time
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException

from tiffin import auth, dishes, orders
from tiffin.db import engine
from tiffin.redis_kaam import r
from tiffin.settings import get_settings

log = logging.getLogger("tiffin")


class JsonFormatter(logging.Formatter):
    def format(self, rec: logging.LogRecord) -> str:
        data = {
            "time": self.formatTime(rec),
            "level": rec.levelname,
            "msg": rec.getMessage(),
            **getattr(rec, "data", {}),
        }
        if rec.exc_info:
            data["error"] = self.formatException(rec.exc_info)
        return json.dumps(data)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    h = logging.StreamHandler(sys.stdout)
    h.setFormatter(JsonFormatter())
    log.handlers = [h]
    log.setLevel(logging.INFO)
    yield
    engine.dispose()
    r.close()


def galti(req: Request, status: int, code: str, msg: Any) -> JSONResponse:
    rid = getattr(req.state, "rid", "-")
    return JSONResponse(
        {"error": {"code": code, "msg": msg, "request_id": rid}}, status
    )


async def http_galti(req: Request, e: Exception) -> JSONResponse:
    assert isinstance(e, HTTPException)  # noqa: S101
    res = galti(req, e.status_code, f"http_{e.status_code}", e.detail)
    res.headers.update(e.headers or {})
    return res


async def data_galti(req: Request, e: Exception) -> JSONResponse:
    assert isinstance(e, RequestValidationError)  # noqa: S101
    # sirf jagah aur wajah. "input" mein password ho sakta hai!
    khaane = [
        {"kahan": ".".join(map(str, x["loc"])), "msg": x["msg"]}
        for x in e.errors()
    ]
    return galti(req, 422, "data_galat", khaane)


async def anjaan_galti(req: Request, e: Exception) -> JSONResponse:
    data = {"rid": req.state.rid}
    log.error("anjaan galti", exc_info=e, extra={"data": data})
    return galti(req, 500, "server_galti", "Hamari taraf se gadbad")


async def gate(
    req: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    rid = req.headers.get("X-Request-ID", "")
    if not re.fullmatch(r"[\w-]{1,64}", rid):
        rid = uuid.uuid4().hex
    req.state.rid = rid
    shuru, status = time.perf_counter(), 500
    try:
        res = await call_next(req)
        status = res.status_code
        res.headers["X-Request-ID"] = rid
        res.headers["X-Content-Type-Options"] = "nosniff"
        return res
    finally:
        ms = round((time.perf_counter() - shuru) * 1000, 1)
        path = getattr(req.scope.get("route"), "path", "anjaan")
        data = {"rid": rid, "path": path, "status": status, "ms": ms}
        log.info(req.method, extra={"data": data})


def health() -> dict[str, bool]:
    return {"ok": True}


def ready(response: Response) -> dict[str, str]:
    try:
        with engine.connect() as c:
            c.execute(text("SELECT 1"))
    except SQLAlchemyError:
        response.status_code = 503
        return {"database": "band"}
    return {"database": "theek"}


def create_app() -> FastAPI:
    app = FastAPI(title="Tiffin", lifespan=lifespan, max_body_size=100_000)
    app.add_exception_handler(HTTPException, http_galti)
    app.add_exception_handler(RequestValidationError, data_galti)
    app.add_exception_handler(Exception, anjaan_galti)
    app.middleware("http")(gate)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=get_settings().origins,
        allow_methods=["GET", "POST", "PATCH"],
        allow_headers=["Authorization", "Content-Type", "Idempotency-Key"],
        expose_headers=["X-Request-ID"],
    )
    for m in (auth, dishes, orders):
        app.include_router(m.router)
    app.get("/health")(health)
    app.get("/ready")(ready)
    return app


app = create_app()
```
```python file=tiffin/worker.py
"""python -m tiffin.worker: outbox ki parchiyan nipatata hai."""

import logging
import time
from collections.abc import Callable
from typing import Any

from sqlalchemy import func, select

from tiffin.db import SessionLocal
from tiffin.models import Outbox

log = logging.getLogger("tiffin.worker")


def order_sms(data: dict[str, Any]) -> None:
    log.info("SMS (nakli) order %s", data["order_id"])


KAAM: dict[str, Callable[[dict[str, Any]], None]] = {"order_sms": order_sms}


def ek_parchi() -> bool:
    with SessionLocal() as db, db.begin():
        q = (
            select(Outbox)
            .where(Outbox.ho_gaya_kab.is_(None), Outbox.koshish < 5)
            .order_by(Outbox.koshish, Outbox.id)
            .limit(1)
            .with_for_update(skip_locked=True)  # doosra worker agli le
        )
        p = db.scalar(q)
        if p is None:
            return False
        p.koshish += 1
        try:
            KAAM[p.kya](p.data)
            p.ho_gaya_kab = func.now()
        except Exception:
            log.exception("parchi %s fail, koshish %s", p.id, p.koshish)
        return True


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    while True:
        if not ek_parchi():
            time.sleep(1)


if __name__ == "__main__":
    main()
```
Ab migration:
```python file=migrations/env.py
from alembic import context

from tiffin import models  # noqa: F401  (tables Base ko pata chalein)
from tiffin.db import Base, engine

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
```
```text file=migrations/script.py.mako
"""${message}"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}


def upgrade() -> None:
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    ${downgrades if downgrades else "pass"}
```
```toml file=pyproject.toml
[project]
name = "tiffin"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "alembic>=1.18", "fastapi[standard]>=0.160", "psycopg[binary]>=3.2",
    "pydantic-settings>=2.0", "pyjwt>=2.10", "redis>=7.0",
    "sqlalchemy>=2.1",
]

[dependency-groups]
dev = ["mypy", "pytest", "ruff"]

[build-system]
requires = ["uv_build>=0.13,<0.15"]
build-backend = "uv_build"

[tool.uv.build-backend]
module-root = ""

[tool.alembic]
script_location = "migrations"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "S"]
per-file-ignores = { "tests/*" = ["S101", "S105", "S106"] }

[tool.mypy]
strict = true
files = ["tiffin"]

[tool.pytest]
testpaths = ["tests"]
pythonpath = ["."]
```
```vsh
export PYTHONPATH=. JWT_SECRET=sirf-kitaab-ke-liye-lamba-secret-1234
export REDIS_URL=redis://abhi-zaroorat-nahi
mkdir -p migrations/versions
alembic revision --autogenerate -m "shuru" --rev-id 0001 2> /dev/null
grep -o "create_table('[a-z_]*'" migrations/versions/0001_shuru.py
alembic upgrade head 2> /dev/null
alembic check 2> /dev/null
```
`script.py.mako` panne ka saancha hai. Alembic yahan `alembic.ini` ke bina `pyproject.toml` se chal raha hai.

Tests asli PostgreSQL aur asli Redis par:
```redis start
```
```python file=tests/conftest.py
import os

os.environ.setdefault("JWT_SECRET", "sirf-test-ke-liye-lamba-secret-12345")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from tiffin.db import Base, SessionLocal, engine
from tiffin.main import app
from tiffin.models import User
from tiffin.redis_kaam import r
from tiffin.suraksha import hash_banao

HASH = hash_banao("aam12345")          # ek baar: scrypt jaan kar dheema hai


@pytest.fixture(autouse=True)
def saaf():
    naam = ", ".join(t.name for t in Base.metadata.sorted_tables)
    with engine.begin() as c:
        c.execute(text(f"TRUNCATE {naam} RESTART IDENTITY CASCADE"))
    r.flushdb()


@pytest.fixture
def c():
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client


@pytest.fixture
def login(c):
    def karo(naam, role="grahak"):
        with SessionLocal() as db:
            db.add(User(naam=naam, password_hash=HASH, role=role))
            db.commit()
        form = {"username": naam, "password": "aam12345"}
        token = c.post("/auth/login", data=form).json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return karo


@pytest.fixture
def dosa(c, login):
    admin = login("boss", "admin")
    d = {"naam": "Dosa", "daam": "90.00"}
    r_ = c.post("/dishes", json=d, headers=admin)
    assert r_.status_code == 201
    return r_.json()["id"], admin
```
```python file=tests/test_api.py
from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import func, select

from tiffin import worker
from tiffin.db import SessionLocal
from tiffin.models import Order, Outbox, User

FORM = {"username": "riya", "password": "aam12345"}


def order(c, h, dish_id, kitne=2, key="key-12345"):
    return c.post(
        "/orders",
        json={"items": [{"dish_id": dish_id, "kitne": kitne}]},
        headers={**h, "Idempotency-Key": key},
    )


def kitni(model):
    with SessionLocal() as db:
        return db.scalar(select(func.count()).select_from(model))


def test_signup(c):
    data = {"naam": "riya", "password": "aam12345"}
    assert c.post("/auth/signup", json=data).status_code == 201
    assert c.post("/auth/signup", json=data).status_code == 409
    assert c.post("/auth/login", data=FORM).status_code == 200
    with SessionLocal() as db:
        u = db.scalars(select(User)).one()
    assert u.role == "grahak" and "aam12345" not in u.password_hash


def test_galti_ki_shakal_aur_password_nahi(c):
    r = c.post(
        "/auth/signup",
        json={"naam": "riya", "password": "secret"},
        headers={"X-Request-ID": "t1"},
    )
    assert r.status_code == 422
    assert r.json()["error"]["request_id"] == "t1"
    assert "secret" not in r.text


def test_login_rate_limit(c):
    codes = [c.post("/auth/login", data=FORM).status_code for _ in range(6)]
    assert codes == [401] * 5 + [429]


def test_roles(c, login):
    d = {"naam": "Idli", "daam": "40"}
    assert c.post("/dishes", json=d).status_code == 401
    assert c.post("/dishes", json=d, headers=login("om")).status_code == 403


def test_menu_cache_hatta_hai(c, dosa):
    id, admin = dosa
    assert c.get("/dishes").json()[0]["daam"] == "90.00"
    c.patch(f"/dishes/{id}", json={"daam": "95.50"}, headers=admin)
    assert c.get("/dishes").json()[0]["daam"] == "95.50"


def test_order_ka_daam_server_se(c, dosa, login):
    id, admin = dosa
    riya = login("riya")
    r = order(c, riya, id)
    assert r.status_code == 201 and r.json()["kul"] == "180.00"
    c.patch(f"/dishes/{id}", json={"daam": "500"}, headers=admin)
    assert c.get("/orders", headers=riya).json()[0]["kul"] == "180.00"


def test_band_dish(c, dosa, login):
    id, admin = dosa
    c.patch(f"/dishes/{id}", json={"chalu": False}, headers=admin)
    assert order(c, login("riya"), id).status_code == 409
    assert kitni(Order) == kitni(Outbox) == 0


def test_same_key_ek_hi_order(c, dosa, login):
    riya = login("riya")
    with ThreadPoolExecutor(5) as pool:
        rs = list(pool.map(lambda _: order(c, riya, dosa[0]), range(5)))
    assert sorted(r.status_code for r in rs) == [200] * 4 + [201]
    assert len({r.json()["id"] for r in rs}) == 1
    assert kitni(Order) == kitni(Outbox) == 1
    assert order(c, riya, dosa[0], kitne=9).status_code == 422


def test_doosre_ka_order(c, dosa, login):
    id = order(c, login("riya"), dosa[0]).json()["id"]
    aman = login("aman")
    assert c.get(f"/orders/{id}", headers=aman).status_code == 404
    assert c.get("/orders", headers=aman).json() == []
    assert c.get(f"/orders/{id}", headers=dosa[1]).status_code == 200


def test_rotation(c, login):
    login("riya")
    a = c.post("/auth/login", data=FORM).json()["refresh_token"]
    url = "/auth/refresh"
    b = c.post(url, json={"refresh_token": a}).json()["refresh_token"]
    assert c.post(url, json={"refresh_token": a}).status_code == 401
    assert c.post(url, json={"refresh_token": b}).status_code == 401


def test_worker(c, dosa, login, monkeypatch):
    order(c, login("riya"), dosa[0])
    gaye = []
    monkeypatch.setitem(worker.KAAM, "order_sms", gaye.append)
    assert worker.ek_parchi() is True
    assert worker.ek_parchi() is False
    assert gaye == [{"order_id": 1}]


def test_ready(c):
    assert c.get("/ready").json() == {"database": "theek"}
```
```vsh
python -m pytest -q | cut -c 1-12
ruff check tiffin
JWT_SECRET=x mypy
```
Dockerfile, `.dockerignore` aur `ci.yml` Chapter 23 wale hi hain, bas `dukaan` ki jagah `tiffin`, aur `alembic.ini` ki jagah `pyproject.toml` copy karo. Worker usi image se alag command hai: `python -m tiffin.worker`. CI ke `env` mein `JWT_SECRET` bhi jodo.

**Sabse zaroori baatein:**

- `/refresh` mein `raise` se pehle `commit` hai. Nahi to error par rollback hota aur chori pakad kar bhi parivar band nahi hota. Yeh bug asli projects mein milta hai, aur test hi ise pakadta hai.
- Same key wala test 5 threads se ek saath marta hai. Sirf "pehle dekho, phir banao" likha hota to do order bante. `UNIQUE` niyam ne bachaya.
- 422 ke jawab se `input` hata diya, kyunki FastAPI ka apna jawab bheja hua data wapas dikhata hai, password bhi.
- Order aur outbox ki parchi ek hi transaction mein. Ya dono, ya koi nahi.
- Pehla admin kaise bane? API se nahi. Ek baar database mein haath se, ya alag script se: `UPDATE users SET role = 'admin' WHERE naam = 'riya'`.
