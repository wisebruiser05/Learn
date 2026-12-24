# Part 3: Production API

## 16. Settings aur lifespan

### Kahani
Dhaba subah khulta hai: gas jalao, doodh mangao, phir board lagao "khula hai". Raat ko ulta: board hatao, gas band, tala. Aur masaale ki matra dhabe ki deewar par likhi hai, cook ke dimaag mein nahi. Nayi jagah dhaba khola to bas deewar ka kaagaz badla. App mein kaagaz = **settings**, kholna-band karna = **lifespan**.

### Matlab kya hai
- **Settings** = jo cheez computer badalne par badle: database ka pata, chaabi, debug. Code mein nahi, **environment** mein.
- **pydantic-settings** = environment ko padh kar, type jaanch kar, ek object deta hai.
- **.env** = apne computer ki settings file. Git mein kabhi nahi.
- **Fail fast** = setting galat ho to app shuru hi na ho. Raat ko 2 baje tootne se behtar.
- **Lifespan** = app khulte waqt ek baar, aur band hote waqt ek baar chalne wala code.
- **App factory** = function jo settings lekar nayi app banata hai: `create_app(settings)`.

### Code
```text file=.env
DUKAAN_NAAM=Riya Store
DUKAAN_JWT_SECRET=sirf-apne-computer-ke-liye-lamba-secret-32
DUKAAN_ORIGINS=["http://localhost:3000"]
```

```python file=settings.py
from functools import lru_cache
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="DUKAAN_", env_file=".env", extra="ignore")

    naam: str = "Dukaan"
    debug: bool = False
    pool_size: int = Field(default=5, ge=1, le=50)
    origins: list[str] = []
    jwt_secret: SecretStr = Field(min_length=32)   # default nahi: zaroori

@lru_cache
def get_settings() -> Settings:
    return Settings()
```

```python
import os
from pydantic import ValidationError
from settings import Settings

s = Settings()
print(s.naam, s.pool_size, s.origins, s.jwt_secret)
os.environ["DUKAAN_NAAM"] = "Aman Store"
print(Settings().naam)

os.environ["DUKAAN_POOL_SIZE"] = "bahut"
os.environ["DUKAAN_JWT_SECRET"] = "chhota"
try:
    Settings()
except ValidationError as e:
    for x in e.errors(include_input=False):
        print(x["loc"][0], "->", x["msg"])
```

Ab lifespan. `yield` se pehle khulna, baad mein band hona:

```python file=dukaan.py
from contextlib import asynccontextmanager
from typing import Annotated
from fastapi import Depends, FastAPI, Request
from settings import Settings, get_settings

class NakliPool:
    """Database pool jaisi mehngi cheez, jo ek hi baar banti hai."""
    def __init__(self, size: int):
        self.size, self.kaam = size, 0
        print(f"[pool khula: {size}]")

    def band(self):
        print(f"[pool band, {self.kaam} kaam kiye]")

def get_pool(request: Request) -> NakliPool:
    return request.app.state.pool

Pool = Annotated[NakliPool, Depends(get_pool)]

def create_app(settings: Settings) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.pool = NakliPool(settings.pool_size)
        try:
            yield
        finally:
            app.state.pool.band()

    app = FastAPI(title=settings.naam, lifespan=lifespan,
                  docs_url="/docs" if settings.debug else None)

    @app.get("/")
    def home(pool: Pool):
        pool.kaam += 1
        return {"dukaan": settings.naam, "kaam": pool.kaam}

    return app
```

```python app
from dukaan import create_app
from settings import get_settings

app = create_app(get_settings())
```

```try
GET /
GET /
GET /docs
```

Naye FastAPI mein ek chhota raasta bhi hai: **lifespan dependency**. Jo cheez chahiye, use `Depends` se hi maango. Ek baar banegi, sab requests baantengi:

```python
from typing import Annotated
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

async def pool():
    print("[khula]")
    yield {"kaam": 0}
    print("[band]")

Pool = Annotated[dict, Depends(pool, scope="lifespan")]
app = FastAPI()

@app.get("/")
def home(p: Pool):
    p["kaam"] += 1
    return p

with TestClient(app) as c:
    print(c.get("/").json(), c.get("/").json())
```

### Line by line
- `env_prefix="DUKAAN_"`: `naam` ki value `DUKAAN_NAAM` se aayi. `origins` ki list JSON jaisi likhi.
- Asli environment ne `.env` ko hara diya (`Aman Store`). Server par `.env` ki zaroorat hi nahi.
- `SecretStr` print mein `**********` dikhta hai. Asli value sirf `.get_secret_value()` se.
- Error mein `include_input=False` diya, taaki galat secret log mein na chala jaye.
- Pool ek hi baar khula, dono requests ne wahi use kiya, ant mein band hua.
- `docs_url=None` isliye `/docs` par 404. Andar ki API ho to production mein docs band rakhna ek aam faisla hai. Yeh suraksha nahi hai, sirf kam dikhava.
- `create_app(...)` se test alag settings wali alag app bana sakta hai. Chhoti app mein seedha `app = FastAPI()` bhi bilkul theek hai, FastAPI ke docs wahi batate hain.

### Galti mat karna
- Purani tutorials mein `@app.on_event("startup")` milega. Woh **deprecated** hai. Lifespan likho.
- `TestClient(app)` bina `with` ke lifespan **nahi** chalata. Pool nahi milega aur test ajeeb tarah tootega.
- File ke upar hi (import par) database se mat judo. Import karte hi test bhi internet dhoondega.
- `--workers 4` matlab lifespan 4 baar, 4 pool. "Sirf ek baar" wala kaam (migration, roz ka email) yahan mat rakho.

### Yaad rakho
Settings environment se, galat ho to turant toot jao. Mehngi cheez lifespan mein ek baar.

### Practice
Q16.1 `Settings` banao jisme `port` 1024 se 65535 ke beech ho, default 8000. Galat port par kya hota hai, dikhao.
Q16.2 Test mein `create_app(Settings(naam="Test", ...))` se app banao aur jaancho ki naam sahi aaya. `.env` na padha jaye.
Q16.3 `database: DbSettings` jaisa andar wala model banao jo `DB__HOST` aur `DB__PORT` se bhare.
Q16.4 Batao kahan rakhoge: JWT secret, page ka default size, database ka pata, GST ki dar.
Q16.5 Lifespan mein `try / finally` kyun lagaya?

## 17. PostgreSQL + SQLAlchemy 2

### Kahani
Bank mein har grahak ke liye naya counter nahi banate. 5 counter hain, khaali hua to agla aata hai. Yeh **pool** hai. Aur har baar poora khaata khulne se band hone tak ek hi clerk sambhalta hai, beech mein nahi badalta. Yeh **session** hai.

### Matlab kya hai
- **PostgreSQL** = asli server wala database. Kai log ek saath likh sakte hain. SQL ki poori kahani Databases book mein.
- **ORM** = table ko Python class, row ko object ki tarah use karna. **SQLAlchemy** Python ka sabse mashhoor ORM hai.
- **Engine** = database ka darwaza, jisme connections ka **pool** hota hai. App mein ek hi.
- **Session** = ek request ka kaam. Badlaav yaad rakhta hai, ant mein ek saath **commit**.
- **Model** = table wali class. `Mapped[int]` batata hai column ka type.
- **Relationship** = `user.orders` likhte hi uske orders.
- **N+1** = 1 query list ki, phir har row ke liye 1 aur. 100 rows = 101 queries. Sabse aam dheemi galti.

### Code
Install: `pip install sqlalchemy "psycopg[binary]"`. Database ka pata environment ke `DATABASE_URL` mein:

```python file=db.py
import os
from collections.abc import Iterator
from typing import Annotated
from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

engine = create_engine(
    os.environ["DATABASE_URL"],
    pool_size=5,            # itne connection khule rakho
    max_overflow=5,         # bheed mein itne aur
    pool_timeout=10,        # line mein itne second, phir error
    pool_pre_ping=True,     # purana connection zinda hai? pehle poochho
)
SessionLocal = sessionmaker(engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

def get_db() -> Iterator[Session]:
    with SessionLocal() as db, db.begin():   # sab theek: commit
        yield db                             # error: rollback

Db = Annotated[Session, Depends(get_db, scope="function")]
```

```python file=models.py
from decimal import Decimal
from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db import Base

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    naam: Mapped[str] = mapped_column(String(50), unique=True)
    shehar: Mapped[str | None]                      # khaali chalega
    orders: Mapped[list["Order"]] = relationship(
        back_populates="user", cascade="all, delete-orphan")

class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (CheckConstraint("rupaye > 0", name="rupaye_plus"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True)
    cheez: Mapped[str] = mapped_column(String(100))
    rupaye: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    user: Mapped[User] = relationship(back_populates="orders")
```

```python
from sqlalchemy import func, select
from db import Base, SessionLocal, engine
from models import Order, User

Base.metadata.create_all(engine)      # sirf seekhne ke liye, Chapter 18

with SessionLocal() as db, db.begin():
    db.add_all([
        User(naam="riya", shehar="Jaipur", orders=[
            Order(cheez="dosa", rupaye=80),
            Order(cheez="chai", rupaye=20)]),
        User(naam="aman", orders=[Order(cheez="thali", rupaye=150)]),
        User(naam="dadi"),
    ])

with SessionLocal() as db:
    q = select(User).where(User.shehar == "Jaipur")
    riya = db.scalars(q).one()
    print(riya.naam, [o.cheez for o in riya.orders])

    q = (select(User.naam, func.coalesce(func.sum(Order.rupaye), 0))
         .outerjoin(User.orders).group_by(User.naam).order_by(User.naam))
    for naam, kul in db.execute(q):
        print(naam, kul)
```

Ab N+1 ko pakadte hain. Har query par ek ghanti lagayi:

```python
from sqlalchemy import event, select
from sqlalchemy.orm import raiseload, selectinload
from db import SessionLocal, engine
from models import User

ginti = 0

@event.listens_for(engine, "before_cursor_execute")
def ghanti(*args):
    global ginti
    ginti += 1

def orders_dikhao(*options):
    global ginti
    ginti = 0
    with SessionLocal() as db:
        users = db.scalars(select(User).options(*options)).all()
        kul = sum(len(u.orders) for u in users)
    return f"{len(users)} users, {kul} orders, {ginti} queries"

print("seedha      :", orders_dikhao())
print("selectinload:", orders_dikhao(selectinload(User.orders)))
try:
    orders_dikhao(raiseload(User.orders))
except Exception as e:
    print("raiseload   :", type(e).__name__)
```

Aur API mein:

```python app
from decimal import Decimal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload
from db import Db
from models import Order, User

app = FastAPI()

class UserIn(BaseModel):
    naam: str = Field(min_length=2, max_length=50)

class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    cheez: str
    rupaye: Decimal

class UserOut(UserIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    orders: list[OrderOut]

@app.post("/users", status_code=201)
def banao(data: UserIn, db: Db) -> UserOut:
    user = User(naam=data.naam, orders=[])
    db.add(user)
    try:
        db.flush()                      # INSERT abhi, id mil gaya
    except IntegrityError:
        raise HTTPException(409, "Naam pehle se hai") from None
    return UserOut.model_validate(user)

@app.get("/users")
def sab(db: Db, baad: int = 0, kitne: int = 2) -> list[UserOut]:
    q = (select(User).options(selectinload(User.orders))
         .where(User.id > baad).order_by(User.id)
         .limit(min(kitne, 50)))
    return [UserOut.model_validate(u) for u in db.scalars(q)]

@app.delete("/users/{id}", status_code=204)
def hatao(id: int, db: Db):
    user = db.get(User, id)
    if user is None:
        raise HTTPException(404, "User nahi mila")
    db.delete(user)
```

```try
POST /users {"naam": "om"}
POST /users {"naam": "riya"}
GET /users?kitne=1
GET /users?baad=1&kitne=1
DELETE /users/1
GET /users?kitne=1
```

### Line by line
- `db.begin()` ke andar sab theek raha to commit, error aayi to rollback. `HTTPException` bhi error hai, isliye 409 par kuch aadha save nahi hua.
- `scope="function"`: commit jawab bhejne se **pehle**. Nahi to user ko 201 mil jata aur commit baad mein fail hota.
- `flush()` SQL bhejta hai par commit nahi karta. `unique=True` ka niyam database ne khud lagaya. Pehle `SELECT` karke dekhna kaafi nahi: do log ek hi pal mein aa sakte hain.
- `select(User)` SQLAlchemy 2 ka tareeka hai. `db.query(User)` purana hai, naye code mein mat likho.
- 3 users par 4 queries: yahi **N+1** hai. `selectinload` ne 2 mein kar diya, chahe users 3 hon ya 300.
- `raiseload` galti se hui har chhupi query par error deta hai. Test mein bahut kaam ka.
- `baad` id se page kiya (**keyset pagination**). `OFFSET 100000` mein database ko itni rows gin kar chhodni padti hain.
- `cascade` aur `ondelete="CASCADE"` se riya ke orders bhi gaye. PostgreSQL foreign key par khud index nahi banata, isliye `index=True` likha.

**Async kab?** `create_async_engine` aur `AsyncSession` bhi hote hain (`pip install "sqlalchemy[asyncio]"`). Hazaaron lambe intezaar ek saath hon tab faayda hai. Warna `def` + normal session seedha aur saaf hai. Sabse bura milan: `async def` ke andar normal session. Har query poore server ko rok degi.

### Galti mat karna
- **Pool ka ganit:** 4 servers x 4 workers x (5 + 5) = 160 connections. PostgreSQL ki aam had 100 hai. Pool chhota rakho, ya beech mein PgBouncer jaisa pooler lagao.
- Session ko global mat banao aur do threads mein mat baanto. Ek request, ek session.
- Session khula rakh kar bahar ki API ka intezaar mat karo. Utni der connection phansa rahega.
- URL `postgresql://` ho to SQLAlchemy 2.1 `psycopg` leta hai, 2.0 `psycopg2` dhoondta tha. Pakka karna ho to `postgresql+psycopg://` likho.
- `create_all` purani table ko **badalta nahi**, sirf nayi banata hai. Isliye agla chapter.

### Yaad rakho
Ek engine, har request ka ek session, commit jawab se pehle. List dikhani ho to `selectinload`.

### Practice
Q17.1 `PATCH /orders/{id}` ka function likho jo sirf bheje hue khaane badle. `exclude_unset` use karo.
Q17.2 `rupaye = -5` wala order database mein daalne ki koshish karo. Kaun rokta hai?
Q17.3 Har user ka naam aur orders ki ginti **ek** query mein lao, jinke 0 hain woh bhi.
Q17.4 Do users ke beech paise bhejne ka `bhejo(db, se, ko, kitne)` likho. Do log ek saath bhejein to bhi balance minus na ho.
Q17.5 3 servers, har ek par 2 workers, `pool_size=10`, `max_overflow=10`. Database ki had 100. Kya hoga? Kya karoge?

## 18. Alembic: database ka itihaas

### Kahani
Ghar mein naya kamra banana hai aur log andar rah bhi rahe hain. Ghar gira kar naya nahi banate. Mistri diary rakhta hai: "5 tareekh: khidki lagayi, 9 tareekh: darwaza". Doosre ghar mein bhi wahi diary padh kar wahi kaam ho jata hai. Database ki aisi diary **migration** hai.

### Matlab kya hai
- **Migration** = database ke dhaanche mein ek badlaav, file mein likha hua. Code ke saath git mein.
- **Alembic** = SQLAlchemy ki migration diary chalane wala auzaar.
- **Revision** = diary ka ek panna. Har panne ko pata hai uske pehle kaunsa tha.
- **autogenerate** = models aur asli database ka fark dekh kar panna khud likhna.
- **upgrade / downgrade** = aage badho / ek kadam peeche.
- **Expand, contract** = pehle naya jodo (dono chalein), baad mein purana hatao. App band kiye bina.

### Code
```python file=models.py
from sqlalchemy import String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    naam: Mapped[str] = mapped_column(String(50), unique=True)
```

```vsh
alembic init migrations > /dev/null
ls migrations
```

`env.py` mein do cheezein batani hoti hain: hamare models kahan hain, aur database ka pata kahan se aaye. Chhota roop:

```python file=migrations/env.py
import os
from alembic import context
from sqlalchemy import create_engine
from models import Base

engine = create_engine(os.environ["DATABASE_URL"])   # pata file mein nahi

with engine.connect() as connection:
    context.configure(connection=connection,
                      target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
```

Pehla panna. `--rev-id` yahan sirf isliye ki naam har baar same rahe, warna Alembic khud banata hai:

```vsh
alembic revision --autogenerate -m "users" --rev-id 0001 2> /dev/null
sed -n '/^def upgrade/,$p' migrations/versions/0001_users.py
alembic upgrade head 2> /dev/null
alembic current 2> /dev/null
```

Ab model mein `phone` jodna hai aur table mein pehle se log hain:

```sql
INSERT INTO users (naam) VALUES ('riya'), ('aman');
```

```python file=models.py
from sqlalchemy import String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    naam: Mapped[str] = mapped_column(String(50), unique=True)
    phone: Mapped[str] = mapped_column(String(15))      # NOT NULL
```

```vsh
alembic revision --autogenerate -m "phone" --rev-id 0002 2> /dev/null
grep "op\." migrations/versions/0002_phone.py
alembic upgrade head 2>&1 | grep "^psycopg" || true
```

Toota, kyunki purani rows mein phone kya rakhe? Panne ko haath se theek karo, teen kadam mein:

```python file=migrations/versions/0002_phone.py
"""phone jodo"""
import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"

def upgrade() -> None:
    op.execute("SET lock_timeout = '3s'")
    op.add_column("users", sa.Column("phone", sa.String(15)))  # khaali ok
    op.execute("UPDATE users SET phone = '' WHERE phone IS NULL")
    op.alter_column("users", "phone", nullable=False)          # ab pakka

def downgrade() -> None:
    op.drop_column("users", "phone")
```

```vsh
alembic upgrade head 2> /dev/null
alembic history 2> /dev/null
alembic check 2> /dev/null
alembic downgrade -1 2> /dev/null
alembic current 2> /dev/null
alembic upgrade head 2> /dev/null
alembic current 2> /dev/null
```

### Line by line
- `alembic init` ne folder banaya. `versions/` mein panne jaate hain, sab git mein.
- Autogenerate ne `create_table` khud likha. Database mein `alembic_version` naam ki chhoti table bani, jisme likha hai kaunse panne tak pahunche.
- `NOT NULL` column seedha jodne par PostgreSQL ne mana kiya. Poora panna ek transaction mein tha, isliye aadha kuch nahi hua.
- Theek kiya: khaali-chalega column, purani rows bharo, phir `NOT NULL`.
- `lock_timeout`: table ka taala 3 second mein na mile to chhod do. Nahi to migration line mein khadi rahegi aur uske peeche poori app.
- `alembic check` batata hai ki models aur database barabar hain ya nahi. CI mein lagao.

**Safe migration, app chalte hue.** Deploy ke waqt kuch der purana aur naya code **dono** chalte hain. `naam` ko `poora_naam` karna ho to:

| Deploy | Kadam |
|---|---|
| 1 | naya column `poora_naam` jodo (khaali chalega) |
| 2 | code dono mein likhe, purani rows thode-thode karke bharo |
| 3 | code sirf naya padhe |
| 4 | kuch din baad purana column hatao |

Seedha `rename` karoge to purana code usi pal toot jayega. Badi table par index aise banao, taaki likhna na ruke:

```python norun
def upgrade() -> None:
    with op.get_context().autocommit_block():
        op.create_index("ix_users_phone", "users", ["phone"],
                        postgresql_concurrently=True)
```

### Galti mat karna
- Autogenerate par aankh band karke bharosa mat karo. Column ka naam badla to woh "purana hatao, naya jodo" likhta hai: **data gaya**. Har panna padho.
- Jo panna production par chal chuka, use mat badlo. Naya panna likho.
- Migration ko app ke lifespan mein mat chalao. 4 workers ek saath chalayenge. Deploy ka alag kadam rakho, app se pehle.
- `UniqueConstraint` ka naam panne mein nahi dikha, PostgreSQL ne khud rakha. Baad mein hatana mushkil hota hai. `MetaData(naming_convention=...)` se naam pakke karo (Project 3 mein dekho).
- `downgrade` column hata deta hai, data wapas nahi laata. Asli bachaav backup hai.
- `models` ko `env.py` mein import karna bhoole to autogenerate samjhega sab tables hatani hain.

### Yaad rakho
Har badlaav ek panna, git mein. Pehle jodo, phir bharo, phir hatao.

### Practice
Q18.1 `autogenerate` ne `drop_column("naam")` aur `add_column("poora_naam")` likha. Sahi kya hota, agar app thodi der band ho sakti hai?
Q18.2 Do doston ne ek hi panne ke baad apna-apna panna banaya. `alembic upgrade head` par kya hoga aur kya karoge?
Q18.3 `users` mein `bana_kab` column ka `upgrade` likho: aware samay, default abhi, purani rows ke liye bhi theek.
Q18.4 Badi table (5 crore rows) mein ek hi `UPDATE` se column bharna kyun bura hai?
Q18.5 Deploy ka sahi kram lagao: naya code chalao, migration chalao, tests chalao, backup dekho.

## 19. JWT login aur roles

### Kahani
Mele ke gate par band mila jisme chhapa hai: "Riya, bachcha, sirf aaj". Jhoole wala gate par phone karke nahi poochhta, band par lagi **mohar** dekhta hai. Mohar nakli nahi ban sakti. Yeh **JWT** hai. Band din dhalte bekaar ho jata hai, par gate par rakhi parchi se naya mil jata hai. Woh parchi **refresh token** hai.

### Matlab kya hai
- **JWT** = teen hisson ka token: header, data (**claims**), aur sign. Sign secret se banta hai.
- JWT **chhupa hua nahi** hai. Koi bhi andar padh sakta hai, bas badal nahi sakta.
- **OAuth2 password flow** = naam aur password **form** mein `/login` par bhejo, badle mein bearer token lo. FastAPI ka `OAuth2PasswordRequestForm` wahi form hai. Apni hi app ke login ke liye theek hai. "Google se login" alag flow hai.
- **Access token** = chhoti umar (5-15 minute), har request mein.
- **Refresh token** = lambi umar (din), sirf naya access token lene ke liye. Database mein uska hash.
- **Rotation** = har refresh par purana refresh token bekaar, naya do. Purana dobara dikhe to samjho chori hua.
- **Role** = tum kaun ho: `admin`, `grahak`. **Scope** = yeh token kya-kya kar sakta hai: `orders:read`.
- **401** = pehchaan nahi. **403** = pehchaan hai, ijazat nahi.

| Claim | Matlab |
|---|---|
| `sub` | kiska token (user id, text mein) |
| `exp`, `iat` | kab khatam, kab bana |
| `iss`, `aud` | kisne banaya, kiske liye |
| `jti` | token ka apna number |

### Code
Password ke liye aaj FastAPI ke docs `pwdlib` ke saath **Argon2** batate hain. Asli project mein yahi likho:

```python norun
from pwdlib import PasswordHash          # pip install "pwdlib[argon2]"

password_hash = PasswordHash.recommended()
h = password_hash.hash("aam12345")
ok, naya_hash = password_hash.verify_and_update("aam12345", h)
# naya_hash mila to use database mein rakh do: niyam mazboot hue hain
```

Is kitaab ke computer par Argon2 wala package nahi hai. Isliye chalne wale code mein Chapter 12 ka `scrypt` hai, jo Python ke saath aata hai. Baaki sab wahi rahega.

```python file=suraksha.py
import hashlib, hmac, secrets
from datetime import UTC, datetime, timedelta
import jwt                               # pip install pyjwt

SECRET = "yeh-sirf-kitaab-ka-secret-hai-asli-env-se"   # asli: Settings
KAUN, KISKE_LIYE = "dukaan-auth", "dukaan-api"

def hash_banao(password: str) -> str:
    salt = secrets.token_bytes(16)
    h = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=5)
    return salt.hex() + "$" + h.hex()

def hash_jaancho(password: str, rakha: str) -> bool:
    salt, asli = rakha.split("$")
    h = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt),
                       n=2**14, r=8, p=5)
    return hmac.compare_digest(h.hex(), asli)

NAKLI_HASH = hash_banao(secrets.token_hex(8))   # user na mile tab bhi kaam

def access_banao(user_id: int, role: str,
                 umar=timedelta(minutes=10)) -> str:
    abhi = datetime.now(UTC)
    return jwt.encode(
        {"sub": str(user_id), "role": role, "iat": abhi,
         "exp": abhi + umar, "iss": KAUN, "aud": KISKE_LIYE},
        SECRET, algorithm="HS256")

def access_padho(token: str) -> dict:
    return jwt.decode(
        token, SECRET, algorithms=["HS256"], issuer=KAUN,
        audience=KISKE_LIYE,
        options={"require": ["exp", "sub", "iss", "aud"]})

def refresh_banao() -> tuple[str, str]:
    token = secrets.token_urlsafe(32)
    return token, refresh_hash(token)

def refresh_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
```

JWT ke andar jhaanko, phir tod kar dekho:

```python
import base64, json
from datetime import timedelta
import jwt
from suraksha import access_banao, access_padho

token = access_banao(7, "grahak")
beech = token.split(".")[1]
data = json.loads(base64.urlsafe_b64decode(beech + "=" * (-len(beech) % 4)))
print("bina secret ke padha:", data["sub"], data["role"], data["iss"])

data["role"] = "admin"
naya = base64.urlsafe_b64encode(json.dumps(data).encode()).decode()
a, _, c = token.split(".")
nakli = f"{a}.{naya.rstrip('=')}.{c}"
purana = access_banao(7, "grahak", umar=timedelta(seconds=-1))
bina_sign = jwt.encode({"sub": "7"}, None, algorithm="none")

for naam, t in [("role badla", nakli), ("purana", purana),
                ("bina sign", bina_sign), ("kachra", "abc")]:
    try:
        access_padho(t)
    except jwt.InvalidTokenError as e:
        print(f"{naam:<11} {type(e).__name__}")
```

Ab API. Data yahan memory mein hai taaki dhyan login par rahe. Project 3 mein yahi PostgreSQL mein hai:

```python app
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated
import jwt
from fastapi import Body, Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordBearer
from fastapi.security import OAuth2PasswordRequestForm
from suraksha import (NAKLI_HASH, access_banao, access_padho, hash_banao,
                      hash_jaancho, refresh_banao, refresh_hash)

app = FastAPI()
users = {
    1: {"naam": "riya", "role": "admin", "hash": hash_banao("aam12345")},
    2: {"naam": "aman", "role": "grahak", "hash": hash_banao("kela6789")},
}
refresh = {}   # hash -> {user_id, parivar, khatam, use_hua}
oauth2 = OAuth2PasswordBearer(tokenUrl="login")

def mana(msg="Token galat ya purana hai"):
    return HTTPException(401, msg, headers={"WWW-Authenticate": "Bearer"})

def kaun_hai(token: Annotated[str, Depends(oauth2)]) -> dict:
    try:
        claims = access_padho(token)
        user_id = int(claims["sub"])
    except (jwt.InvalidTokenError, ValueError):
        raise mana() from None
    if user_id not in users:
        raise mana()
    return {"id": user_id, **users[user_id]}

User = Annotated[dict, Depends(kaun_hai)]

def role_chahiye(*roles: str):
    def jaancho(user: User) -> dict:
        if user["role"] not in roles:
            raise HTTPException(403, "Ijazat nahi")
        return user
    return Depends(jaancho)

def jodi_do(user_id: int, parivar: str) -> dict:
    token, h = refresh_banao()
    refresh[h] = {"user_id": user_id, "parivar": parivar, "use_hua": False,
                  "khatam": datetime.now(UTC) + timedelta(days=14)}
    return {"access_token": access_banao(user_id, users[user_id]["role"]),
            "refresh_token": token, "token_type": "bearer"}

@app.post("/login")
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()]):
    mila = next((i for i, u in users.items()
                 if u["naam"] == form.username), None)
    rakha = users[mila]["hash"] if mila else NAKLI_HASH
    if not hash_jaancho(form.password, rakha) or mila is None:
        raise mana("Naam ya password galat")
    return jodi_do(mila, parivar=secrets.token_hex(8))

@app.post("/refresh")
def naya_do(refresh_token: Annotated[str, Body(embed=True)]):
    r = refresh.get(refresh_hash(refresh_token))
    if r is None or r["khatam"] < datetime.now(UTC):
        raise mana()
    if r["use_hua"]:                       # purana dobara? chori!
        parivar_band(r["parivar"])
        raise mana("Dobara login karo")
    r["use_hua"] = True
    return jodi_do(r["user_id"], r["parivar"])

def parivar_band(parivar: str) -> None:
    for h in [h for h, r in refresh.items() if r["parivar"] == parivar]:
        del refresh[h]

@app.post("/logout", status_code=204)
def logout(refresh_token: Annotated[str, Body(embed=True)]):
    if r := refresh.get(refresh_hash(refresh_token)):
        parivar_band(r["parivar"])

@app.get("/main")
def main(user: User):
    return {"naam": user["naam"], "role": user["role"]}

@app.get("/kamai", dependencies=[role_chahiye("admin")])
def kamai():
    return {"rupaye": 5000}
```

```python pytest
import pytest
from fastapi.testclient import TestClient
from main import app

c = TestClient(app)

def login(naam, password):
    r = c.post("/login", data={"username": naam, "password": password})
    assert r.status_code == 200
    return r.json()

def bearer(jodi):
    return {"Authorization": "Bearer " + jodi["access_token"]}

@pytest.mark.parametrize("naam, pw", [("riya", "galat"), ("koi", "x")])
def test_galat_login_ek_jaisa(naam, pw):
    r = c.post("/login", data={"username": naam, "password": pw})
    assert (r.status_code, r.json()["detail"]) == (
        401, "Naam ya password galat")

def test_roles():
    assert c.get("/kamai").status_code == 401
    aman = bearer(login("aman", "kela6789"))
    assert c.get("/main", headers=aman).json()["role"] == "grahak"
    assert c.get("/kamai", headers=aman).status_code == 403
    riya = bearer(login("riya", "aam12345"))
    assert c.get("/kamai", headers=riya).status_code == 200

def test_rotation_aur_chori():
    pehla = login("riya", "aam12345")["refresh_token"]
    r = c.post("/refresh", json={"refresh_token": pehla})
    doosra = r.json()["refresh_token"]
    assert doosra != pehla
    # chor ne purana chalaya: poora parivar band
    for t in [pehla, doosra]:
        r = c.post("/refresh", json={"refresh_token": t})
        assert r.status_code == 401

def test_logout():
    t = login("aman", "kela6789")["refresh_token"]
    assert c.post("/logout", json={"refresh_token": t}).status_code == 204
    r = c.post("/refresh", json={"refresh_token": t})
    assert r.status_code == 401
```

### Line by line
- Token ka beech wala hissa bina secret ke khul gaya. Isliye usme password, phone, Aadhaar mat rakho.
- Role badal kar `admin` kiya to sign nahi mila. `none` wala purana hamla bhi ruka, kyunki `algorithms=["HS256"]` humne khud likha. Yeh list token se kabhi mat lo.
- User na mile tab bhi `NAKLI_HASH` par poora hisaab hota hai. Nahi to jawab jaldi aata aur chor jaan jata ki yeh naam hai hi nahi.
- `role_chahiye("admin")` ek dependency banane wali machine hai. `User` pehle, role baad mein: isliye 401 pehle, 403 baad mein.
- Role hum har baar `users` se le rahe hain, token se nahi. Isliye admin hataya to asar turant hota hai. Sirf token par chaloge to 10 minute tak purana role chalega.
- `parivar` = ek login se bane saare refresh token. Purana dobara aaya to poora parivar band, chor aur asli dono bahar. Asli dobara login kar lega.

**Scopes** tab lo jab ek hi user alag tokens ko alag taakat de, jaise "yeh app sirf orders padh sakti hai". Ek hi app ke admin aur grahak ke liye role kaafi hai. Scope ka chhota namoona:

```python
from typing import Annotated
from fastapi import FastAPI, Header, HTTPException, Security
from fastapi.security import SecurityScopes
from fastapi.testclient import TestClient

TOKEN_KE_SCOPES = {"report-app": {"orders:read"}}   # asli: JWT ke andar

def scope_jaancho(chahiye: SecurityScopes,
                  x_token: Annotated[str, Header()]) -> str:
    if not set(chahiye.scopes) <= TOKEN_KE_SCOPES.get(x_token, set()):
        raise HTTPException(403, f"Chahiye: {chahiye.scope_str}")
    return x_token

app = FastAPI()

@app.get("/orders")
def dekho(t: Annotated[str, Security(scope_jaancho,
                                     scopes=["orders:read"])]):
    return "orders dikhaye"

@app.delete("/orders")
def hatao(t: Annotated[str, Security(scope_jaancho,
                                     scopes=["orders:write"])]):
    return "sab hata diye"

c = TestClient(app, headers={"X-Token": "report-app"})
print(c.get("/orders").json(), "|", c.delete("/orders").json())
```

Report wali app padh sakti hai, mita nahi sakti.

### Galti mat karna
- **Logout aur JWT:** access token wapas nahi liya ja sakta, bas khatam hone ka intezaar. Isliye umar chhoti. Turant rokna zaroori ho (bank) to `jti` ki kaali list Redis mein, umar jitni TTL ke saath.
- Browser mein refresh token `localStorage` mein mat rakho, koi bhi ghusa hua script padh lega. `HttpOnly`, `Secure`, `SameSite` cookie mein rakho, aur cookie wale raaston ko CSRF se bachao.
- Secret kam se kam 32 byte ka, environment se. Chhota doge to PyJWT warning deta hai.
- Ijazat sirf role se nahi: "yeh order **isi** user ka hai?" har query mein jaancho. Id badal kar doosre ka data dekh lena sabse aam chhed hai.
- Login par rate limit lagao (agla chapter). Aur agar team chhoti hai to bana-banaya login (Keycloak, Auth0, Cognito jaisa) bhi socho.

### Yaad rakho
JWT par mohar hoti hai, parda nahi. Access chhota, refresh lamba aur ek hi baar.

### Practice
Q19.1 JWT mein `{"sub": "7", "phone": "98..."}` rakhna kyun galat hai, jab sign laga hua hai?
Q19.2 `jti` wali kaali list banao: `band_karo(jti, exp)` aur `band_hai(jti)`. Purani entry apne aap hat jaye.
Q19.3 `mera_order(id, user)` helper likho: grahak ko sirf apna, admin ko sab, warna 404.
Q19.4 Password badla. Kaunse tokens band karoge aur kaise?
Q19.5 HS256 aur RS256 mein kya fark hai? Kab doosra?

## 20. Middleware, CORS, rate limit

### Kahani
Metro station par har yatri ek hi raaste se jaata hai: bag ki jaanch, token, phir platform. Lautte waqt bhi wahi gate. Har dukaan ko apna guard nahi rakhna padta. API mein yeh saanjha gate **middleware** hai.

### Matlab kya hai
- **Middleware** = har request ke aage aur har response ke peeche chalne wala code.
- **Request id** = har request ka parchi number. User shikayat kare to isi number se saare logs mil jaate hain.
- **CORS** = **browser** ka niyam: ek website ki script doosri website ka jawab tabhi padhe jab woh ijazat de.
- **Origin** = `https` + naam + port. `http://localhost:3000` aur `http://localhost:8000` alag origin hain.
- **Preflight** = asli request se pehle browser ka `OPTIONS` sawaal: "bhejun kya?"
- **Rate limit** = ek banda ek minute mein itni hi requests. Zyada par `429`.
- **Security headers** = browser ko kuch chaukas nirdesh.

### Code
```redis start
```

```python file=limit.py
import os
from typing import Annotated
import redis
from fastapi import Depends, HTTPException, Request

r = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True,
                         socket_timeout=1)

def rate_limit(naam: str, kitni: int, second: int):
    def jaancho(request: Request) -> None:
        kaun = request.client.host if request.client else "?"
        key = f"limit:{naam}:{kaun}"
        with r.pipeline() as p:              # teeno ek saath
            p.incr(key)
            p.expire(key, second, nx=True)   # ghadi sirf pehli baar
            p.ttl(key)
            ginti, _, bacha = p.execute()
        if ginti > kitni:
            raise HTTPException(429, "Thoda ruko",
                                headers={"Retry-After": str(bacha)})
    return Depends(jaancho)
```

```python app
import logging, re, sys, time, uuid
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from limit import rate_limit

log = logging.getLogger("api")
app = FastAPI()

def galti(request: Request, status: int, code: str, msg: str,
          headers=None, **extra):
    body = {"error": {"code": code, "msg": msg,
                      "request_id": request.state.request_id, **extra}}
    return JSONResponse(body, status, headers=headers)

@app.exception_handler(StarletteHTTPException)
def http_galti(request: Request, e: StarletteHTTPException):
    return galti(request, e.status_code, f"http_{e.status_code}",
                 str(e.detail), e.headers)

@app.exception_handler(RequestValidationError)
def data_galti(request: Request, e: RequestValidationError):
    khaane = [{"kahan": ".".join(map(str, x["loc"])), "msg": x["msg"]}
              for x in e.errors()]
    return galti(request, 422, "data_galat", "Data theek karo",
                 khaane=khaane)

@app.exception_handler(Exception)
def anjaan_galti(request: Request, e: Exception):
    log.error("anjaan galti id=%s", request.state.request_id, exc_info=e)
    return galti(request, 500, "server_galti", "Hamari taraf se gadbad")

@app.middleware("http")
async def gate(request: Request, call_next):
    rid = request.headers.get("X-Request-ID", "")
    if not re.fullmatch(r"[\w-]{1,64}", rid):    # bahar ka text mat maano
        rid = uuid.uuid4().hex
    request.state.request_id = rid
    shuru = time.perf_counter()
    response = await call_next(request)
    ms = (time.perf_counter() - shuru) * 1000
    response.headers["X-Request-ID"] = rid
    response.headers["Server-Timing"] = f"app;dur={ms:.1f}"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response

app.add_middleware(                    # aakhri joda = sabse bahar
    CORSMiddleware,
    allow_origins=["https://dukaan.example"],
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
    allow_credentials=True,
    expose_headers=["X-Request-ID"],
)

@app.get("/aam/{n}")
def aam(n: int):
    if n == 0:
        raise HTTPException(404, "Aam khatam")
    return {"har_ek": 100 / (n - 13)}

@app.post("/login", dependencies=[rate_limit("login", 3, 60)])
def login():
    return {"msg": "koshish gini gayi"}
```

Ek hi shakal ki galtiyan, chahe kahin se aayein:

```try
GET /aam/0 | X-Request-ID: riya-1
GET /aam/kela | X-Request-ID: riya-2
GET /aam/13 | X-Request-ID: riya-3
GET /raasta-hi-nahi | X-Request-ID: riya-4
```

Ab headers, CORS aur limit:

```python
from fastapi.testclient import TestClient
from main import app

c = TestClient(app)
r = c.get("/aam/3", headers={"Origin": "https://dukaan.example"})
print("sahi origin :", r.headers.get("access-control-allow-origin"))
print("nosniff     :", r.headers["x-content-type-options"])
print("id ki lambai:", len(r.headers["x-request-id"]))

r = c.get("/aam/3", headers={"Origin": "https://chor.example"})
print("chor origin :", r.headers.get("access-control-allow-origin"),
      "| status", r.status_code)

r = c.options("/login", headers={
    "Origin": "https://dukaan.example",
    "Access-Control-Request-Method": "POST"})
print("preflight   :", r.status_code)

print("login       :", [c.post("/login").status_code for _ in range(5)])
r = c.post("/login")
print("ruko        :", 0 < int(r.headers["retry-after"]) <= 60, r.json()
      ["error"]["code"])
```

### Line by line
- `call_next(request)` andar jaata hai. Uske upar ka code aane waqt, neeche ka jaate waqt chalta hai.
- 404, 422, 429, 500, sab ek hi shakal mein. Frontend ko sirf `error.code` dekhna hai.
- `/aam/13` par zero se bhaag hua. User ko sirf "hamari taraf se gadbad" aur id mili. Poora traceback sirf log mein, usi id ke saath.
- Chor origin ko bhi server ne `200` diya! CORS server ko nahi bachata. Browser jawab ko us script se **chhupa** leta hai. `curl` par CORS ka koi asar nahi.
- `incr` aur `expire` ek saath bheje. `nx=True` se ghadi pehli request par hi lagti hai, warna har request use aage khiska deti.
- Redis mein ginti isliye ki 4 workers ho ya 4 servers, ginti ek hi rahe. Memory mein ginte to har worker ki apni hoti.
- Yeh **fixed window** hai: 60 second ki khidki. Khidki badalte waqt thodi der dugni requests nikal sakti hain. Aksar chalega. Kasna ho to sliding window ya token bucket. Bana-banaya: `slowapi`.

### Galti mat karna
- `allow_origins=["*"]` aur login wali cookie saath mat socho. Origins ki list settings se lo.
- CORS ko suraksha mat samjho. Asli taala login aur ijazat hai.
- Proxy ke peeche `request.client.host` proxy ka pata hoga, aur poori duniya ek hi banda lagegi. Server ko batao kis proxy par bharosa hai (`--proxy-headers`, `--forwarded-allow-ips`). `X-Forwarded-For` ko khud padh kar bharosa mat karo, koi bhi likh sakta hai.
- Login ke limit mein sirf IP mat gino. Ek school ka ek hi IP hota hai. IP **aur** username dono par rakho.
- Redis band ho gaya to? Upar ka code 500 dega. Pehle se tay karo: login par band rakhna theek, menu dekhne par khula chhodna theek.
- Middleware mein bhaari ya rukne wala kaam mat karo, har request par lagega.

### Yaad rakho
Saanjha kaam gate par: id, time, headers. Galti ki ek shakal. CORS browser ke liye hai, chor ke liye nahi.

### Practice
Q20.1 Postman se request chal rahi hai par website se "CORS error" aata hai. Kyun? Kya karoge?
Q20.2 Do middleware `A` aur `B` jodo jo `andar`/`bahar` print karein. Kaunsa bahar wala hai, dikhao.
Q20.3 Aisa rate limit banao jo user id par chale: normal user 2, premium 5 per minute.
Q20.4 500 ke jawab mein `str(e)` bhejna kyun khatarnak hai? Do udaharan do.
Q20.5 Redis band ho to request ko jaane dene wala (fail open) limiter likho, par log zaroor ho.

## 21. File upload, WebSocket, streaming

### Kahani
Teen tarah se baat hoti hai. **Parcel:** ek baar mein poora dabba (upload). **Phone:** dono taraf se kabhi bhi bolo (WebSocket). **Radio:** ek bolta hai, baaki sunte rehte hain (streaming, SSE). Har kaam ka apna tareeka.

### Matlab kya hai
- **UploadFile** = aayi hui file. Badi ho to memory nahi, disk par rehti hai.
- **Magic bytes** = file ke pehle kuch bytes jo asli type batate hain. Naam jhooth bol sakta hai.
- **WebSocket** = khula connection, dono taraf baat. Chat, game.
- **SSE** (Server-Sent Events) = server se browser ki taraf ek dhaara. LLM ka tukda-tukda jawab isi se.
- **Background task** = jawab ke baad, usi process mein. **Queue** = kaam ki parchi alag jagah, alag worker uthaye.

| Chahiye | Lo |
|---|---|
| ek taraf se dhaara, live number, LLM jawab | SSE |
| dono taraf turant baat | WebSocket |
| kabhi-kabhi naya data | thodi der mein GET (polling) |

### Code
Upload ki poori jaanch: size, asli type, apna naam.

```python app
import secrets
from pathlib import Path
from typing import Annotated
from fastapi import FastAPI, HTTPException, UploadFile

DABBA = Path("uploads")
DABBA.mkdir(exist_ok=True)
ASLI = {b"\x89PNG\r\n\x1a\n": ".png", b"\xff\xd8\xff": ".jpg"}
HAD = 50_000

app = FastAPI(max_body_size=10_000)          # aam raaste: 10 KB

@app.post("/photo", status_code=201, max_body_size=HAD + 1_000)
def photo(file: UploadFile):
    shuru = file.file.read(16)
    suffix = next((s for m, s in ASLI.items() if shuru.startswith(m)), None)
    if suffix is None:
        raise HTTPException(415, "Sirf PNG ya JPG")
    naam = secrets.token_hex(16) + suffix     # user ka naam kabhi nahi
    kul = len(shuru)
    with open(DABBA / naam, "xb") as f:
        f.write(shuru)
        while tukda := file.file.read(8192):
            kul += len(tukda)
            f.write(tukda)
    return {"id": naam, "bytes": kul}
```

```python
from pathlib import Path
from fastapi.testclient import TestClient
from main import app

c = TestClient(app)
png = b"\x89PNG\r\n\x1a\n" + b"0" * 2000

def bhejo(naam, data):
    r = c.post("/photo", files={"file": (naam, data, "image/png")})
    return r.status_code, list(r.json()) if r.is_success else r.text

print("sahi   ", bhejo("../../chori.png", png))
print("nakli  ", bhejo("photo.png", b"#!/bin/sh rm -rf"))
print("bada   ", bhejo("badi.png", png + b"0" * 60_000))
files = list(Path("uploads").iterdir())
print(len(files), "file bachi, naam mein chori:", "chori" in str(files))
```

WebSocket ka kamra. Ek bole, sab sunein:

```python file=kamra.py
from collections import defaultdict
from typing import Annotated
from fastapi import (FastAPI, Query, WebSocket, WebSocketDisconnect,
                     WebSocketException)

app = FastAPI()
kamre: dict[str, set[WebSocket]] = defaultdict(set)
TOKENS = {"t-riya": "Riya", "t-aman": "Aman"}       # nakli login

async def sabko(kamra: str, msg: dict) -> None:
    for ws in list(kamre[kamra]):
        try:
            await ws.send_json(msg)
        except (WebSocketDisconnect, RuntimeError):
            kamre[kamra].discard(ws)

@app.websocket("/kamra/{kamra}")
async def baat(ws: WebSocket, kamra: str,
               token: Annotated[str, Query()] = ""):
    naam = TOKENS.get(token)
    if naam is None:
        raise WebSocketException(1008, "login karo")
    await ws.accept()
    kamre[kamra].add(ws)
    try:
        await sabko(kamra, {"aaya": naam})
        while True:
            text = await ws.receive_text()
            await sabko(kamra, {"kaun": naam, "text": text[:500]})
    except WebSocketDisconnect:
        pass
    finally:
        kamre[kamra].discard(ws)
        await sabko(kamra, {"gaya": naam})
```

```python
from fastapi.testclient import TestClient
from fastapi import WebSocketDisconnect
from kamra import app

KAMRA = "/kamra/cricket?token="
with TestClient(app) as c:            # with zaroori: dono ek hi loop mein
    with c.websocket_connect(KAMRA + "t-riya") as riya:
        print("riya:", riya.receive_json())
        with c.websocket_connect(KAMRA + "t-aman") as aman:
            print("riya:", riya.receive_json())
            aman.receive_json()
            aman.send_text("Chauka!")
            print("riya:", riya.receive_json())
        print("riya:", riya.receive_json())

    try:
        with c.websocket_connect(KAMRA + "nakli"):
            pass
    except WebSocketDisconnect as e:
        print("nakli token:", e.code, e.reason)
```

SSE: LLM jaisa tukda-tukda jawab. Model yahan **nakli** hai:

```python file=dhaara.py
import asyncio
from collections.abc import AsyncIterable
from fastapi import FastAPI
from fastapi.sse import EventSourceResponse, ServerSentEvent

app = FastAPI()

async def nakli_model(sawaal: str):
    for t in ["Aam ", "phalon ", "ka ", "raja ", "hai."]:
        await asyncio.sleep(0.01)
        yield t

@app.get("/poochho", response_class=EventSourceResponse)
async def poochho(sawaal: str) -> AsyncIterable[ServerSentEvent]:
    kitne = 0
    try:
        async for t in nakli_model(sawaal):
            kitne += 1
            yield ServerSentEvent(data={"t": t}, event="text")
        yield ServerSentEvent(data={"tukde": kitne}, event="done")
    except Exception:
        yield ServerSentEvent(data={"msg": "model ruk gaya"},
                              event="error")
```

```python
from fastapi.testclient import TestClient
from dhaara import app

with TestClient(app).stream("GET", "/poochho?sawaal=aam") as r:
    print(r.headers["content-type"].split(";")[0])
    lines = [x for x in r.iter_lines() if x]
print(*lines[:4], "...", *lines[-2:], sep="\n")
```

### Line by line
- `max_body_size` poori body ginta hai, isliye 60 KB wali file par `413` aaya aur disk par kuch nahi bacha. App ki had chhoti, upload wale raaste ki badi.
- File ka naam `photo.png` tha par andar script thi. Pehle bytes ne pol khol di: `415`.
- `../../chori.png` naam humne use hi nahi kiya. Apna random naam banaya.
- `"xb"` = file pehle se ho to error, kisi ki photo par likhna nahi.
- WebSocket mein token accept se **pehle** jaancha. Browser WebSocket mein apna header nahi bhej sakta, isliye query. URL logs mein jaata hai, to yahan chhoti umar ka ek-baar wala token do, ya cookie.
- Test mein do logon ka WebSocket ho to `with TestClient(app)` likho. Bina `with` ke har connection apne alag event loop mein chalta hai aur test kabhi-kabhi atak jaata hai.
- `finally` mein `discard`: phone kat gaya to bhi kamre se naam hatega.
- SSE mein har event ek `event:` aur ek `data:` line. Browser mein `new EventSource(url)` ise seedha padh leta hai.
- Dhaara shuru hone ke baad status 200 ja chuka hota hai. Isliye beech ki galti ek `error` **event** se batayi.
- User ne tab band kiya to FastAPI generator ko cancel karta hai. Asli model ki API ka connection bhi `async with` mein rakho, taaki woh bhi ruke aur paisa bache.

**Background task ya queue?**

| | BackgroundTasks | Queue + worker (Chapter 22) |
|---|---|---|
| kahan chalta hai | API ke usi process mein | alag program |
| server beech mein band hua | kaam kho sakta hai | parchi bachi rehti hai |
| dobara koshish | khud likho | aam baat |
| kab | chhota, kho jaye to chalega | email, PDF, paisa, video |

### Galti mat karna
- `await file.read()` se badi file ek saath memory mein mat laao. Tukdon mein.
- Uploads ko code wale folder mein ya usi domain se seedha mat parso. Production mein S3 jaisi jagah rakho. Bahut badi file ke liye **presigned URL** do, taaki file tumhari API se guzre hi nahi. (AWS book.)
- `kamre` memory mein hai. 2 workers hue to aadhe log aadhon ko nahi sunenge. Tab messages Redis **pub/sub** se baanto.
- Proxy (nginx) SSE ko rok kar jama kar sakta hai. `X-Accel-Buffering: no` header aur lamba timeout chahiye.
- SSE ke lambe raaste mein database session poore samay mat pakde rakho.

### Yaad rakho
Upload: had, asli type, apna naam. Ek taraf SSE, do taraf WebSocket. Zaroori kaam queue mein.

### Practice
Q21.1 Kya loge: live cricket score, do logon ki chat, LLM ka jawab, roz subah ki report?
Q21.2 Ek CSV upload endpoint banao jo row by row padhe aur sahi/kharab ki ginti de. 1000 se zyada rows mana.
Q21.3 `GET /photo/{id}` banao jo sirf hamare banaye naam maane, warna 404.
Q21.4 WebSocket par ek user 10 second mein 100 message bhej raha hai. `Dheere` class banao jo 5 per second se zyada mana kare. Ghadi bahar se lo.
Q21.5 SSE toota aur browser khud dobara juda. Usne `Last-Event-ID: 3` bheja. Event 4 se aage bhejne wala endpoint banao.

## 22. Redis cache aur queue

### Kahani
Dadi se poocho "aaj ka bhaav?" to woh mandi phone karti hain, 5 minute lagte hain. Phir bhaav fridge par chipka deti hain. Agle ghante sab fridge dekh lete hain. Ghante baad parchi purani, phir phone. Fridge ki parchi = **cache**. Aur "Ramu, bazaar se yeh la dena" wali parchiyon ka dabba = **queue**.

### Matlab kya hai
- **Redis** = bahut tez, memory mein rehne wala store. Cache, ginti, queue, sab.
- **Cache-aside** = pehle cache dekho. Na mile to database se lao, cache mein rakho.
- **TTL** = kitni der baad parchi khud mit jaye.
- **Invalidation** = data badla to purani parchi hatao. Cache ka sabse mushkil hissa.
- **Idempotency key** = client ka diya anokha number. Wahi request dobara aaye to kaam dobara nahi, pehle wala hi jawab.
- **Job queue** = kaam ki parchiyan. API daalti hai, **worker** uthata hai.

### Code
```redis
SET bhaav:pyaaz 40 EX 100
GET bhaav:pyaaz
TTL bhaav:pyaaz
SET order:abc chal-raha NX EX 60
SET order:abc chal-raha NX EX 60
```

Doosri `NX` par `(nil)`: "pehle se hai, main nahi likhunga". Isi se idempotency banegi.

```python file=cache.py
import json, os, random
import redis

r = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True,
                         socket_timeout=1)

def cache_se(key: str, lao, ttl: int = 300):
    try:
        if (mila := r.get(key)) is not None:
            return json.loads(mila)
    except redis.RedisError:
        return lao()                 # cache gaya to bhi app chale
    data = lao()                     # None bhi rakhte hain: "hai hi nahi"
    ttl = int(ttl * random.uniform(0.9, 1.1))
    try:
        r.set(key, json.dumps(data), ex=ttl)
    except redis.RedisError:
        pass
    return data

def hatao(*keys: str) -> None:
    r.delete(*keys)
```

```python
from cache import cache_se, hatao, r

db = {1: {"naam": "dosa", "daam": 80}}      # nakli database
ginti = 0

def db_se(id):
    global ginti
    ginti += 1
    return db.get(id)

def dish(id):
    return cache_se(f"dish:v1:{id}", lambda: db_se(id))

for _ in range(5):
    dish(1), dish(99)
print("10 baar poochha, database", ginti, "baar gaya")

db[1] = {"naam": "dosa", "daam": 90}
print("badla, par cache bola:", dish(1)["daam"])
hatao("dish:v1:1")
print("hataya, ab:", dish(1)["daam"])
print("TTL laga hai:", 270 <= r.ttl("dish:v1:1") <= 330)
```

Ab idempotency: "Pay" button do baar dab gaya, ya network ne retry kiya. Order ek hi bane:

```python app
import hashlib, json
from typing import Annotated
from fastapi import FastAPI, Header, HTTPException, Response
from pydantic import BaseModel
from cache import r

app = FastAPI()
orders: list[dict] = []

class OrderIn(BaseModel):
    dish: str
    kitne: int

@app.post("/orders", status_code=201)
def order(o: OrderIn, response: Response,
          idempotency_key: Annotated[str, Header(max_length=64)],
          x_user: Annotated[str, Header()] = "riya"):   # nakli login
    key = f"idem:{x_user}:{idempotency_key}"            # har user ki apni
    chhaap = hashlib.sha256(o.model_dump_json().encode()).hexdigest()
    if not r.set(key, json.dumps({"chhaap": chhaap}), nx=True, ex=60):
        purana = json.loads(r.get(key) or "{}")
        if purana.get("chhaap") != chhaap:
            raise HTTPException(422, "Yeh key doosre order ki hai")
        if "jawab" not in purana:
            raise HTTPException(409, "Pehla abhi chal raha hai")
        response.headers["Idempotent-Replayed"] = "true"
        return purana["jawab"]
    try:
        orders.append({"id": len(orders) + 1, **o.model_dump()})
        jawab = orders[-1]
    except Exception:
        r.delete(key)                       # kaam nahi hua, phir aane do
        raise
    r.set(key, json.dumps({"chhaap": chhaap, "jawab": jawab}), ex=86400)
    r.lpush("kaam:naye", json.dumps({"kya": "sms", "order": jawab["id"]}))
    return jawab

@app.get("/orders")
def sab():
    return orders
```

```try
POST /orders {"dish": "dosa", "kitne": 2} | Idempotency-Key: k1
POST /orders {"dish": "dosa", "kitne": 2} | Idempotency-Key: k1
POST /orders {"dish": "dosa", "kitne": 9} | Idempotency-Key: k1
GET /orders
```

Order ke saath ek parchi queue mein bhi gayi. Worker alag program hai:

```python file=worker.py
import json, sys
from cache import r

NAYE, CHALTE, MARE = "kaam:naye", "kaam:chalte", "kaam:mare"

def sms(p):
    if p["order"] == 13:
        raise RuntimeError("SMS wala band hai")
    print("SMS gaya: order", p["order"])

KAAM = {"sms": sms}

def ek_kaam(ruko: float = 1) -> bool:
    text = r.blmove(NAYE, CHALTE, ruko, "RIGHT", "LEFT")
    if text is None:
        return False
    p = json.loads(text)
    try:
        KAAM[p["kya"]](p)
    except Exception as e:
        p["koshish"] = p.get("koshish", 0) + 1
        kahan = MARE if p["koshish"] >= 3 else NAYE
        print(f"fail {p['koshish']}: {e} -> {kahan}")
        r.lpush(kahan, json.dumps(p))
    r.lrem(CHALTE, 1, text)           # nipat gaya, ab parchi phaado
    return True

if __name__ == "__main__":
    while ek_kaam(0.1) or "--ek-baar" not in sys.argv:
        pass
```

```redis
LPUSH kaam:naye '{"kya": "sms", "order": 13}'
LLEN kaam:naye
```

```vsh
python worker.py --ek-baar
redis-cli -u $REDIS_URL LLEN kaam:mare
redis-cli -u $REDIS_URL LLEN kaam:chalte
```

### Line by line
- 10 baar poochha, database sirf 2 baar gaya: ek `dosa` ke liye, ek `99` ke liye. "Hai hi nahi" ko bhi yaad rakha, warna koi galat id maang-maang kar database thaka deta.
- Data badla to cache purana bola. `hatao` ke baad sahi. Database **commit hone ke baad** hatao, pehle nahi.
- TTL mein thoda random isliye ki hazaar parchiyan ek hi pal mein na mitein aur sab database par na tootein.
- `dish:v1:` mein `v1`: kal data ki shakal badli to `v2` likh do, purani parchiyan apne aap bekaar.
- `k1` doosri baar aaya to wahi order `1` mila, list mein ek hi hai. Usi key par alag data aaya to `422`.
- `BLMOVE` parchi ko ek hi kadam mein `naye` se `chalte` mein le jaata hai. Worker beech mein mara to parchi `chalte` mein bachi hai, use dhoond kar wapas daal sakte ho.
- Order 13 teen baar fail hua aur `mare` mein gaya. Ise **dead letter queue** kehte hain. Insaan use dekhega.

Kaam do baar bhi chal sakta hai (SMS gaya, parchi phaadne se pehle worker mara). Isliye har job aisa likho ki do baar chalne se nuksaan na ho.

**Asli project mein** apna worker aam taur par nahi likhte. **Celery** sabse purana aur bada hai: retry, schedule, kai queue. **arq** chhota aur async hai, par uske GitHub page ke hisaab se ab sirf maintenance mode mein hai, naye project se pehle sochna. Upar ka code isliye tha ki andar kya hota hai, samajh aaye.

### Galti mat karna
- Idempotency ka asli taala database ka `UNIQUE` niyam hai. Redis band ho ya data mit jaye to bhi do order na banein. Project 3 mein dono dekhoge.
- Har cheez cache mat karo. Pehle naapo. Paisa aur stock ka **faisla** kabhi cache se mat lo, sirf dikhane ke liye.
- User ka apna data cache karte waqt key mein user id bhoole to Riya ko Aman ka data dikhega.
- Production mein `KEYS *` mat chalao, poora Redis ruk jata hai. `SCAN` lo.
- Cache aur queue ek hi Redis mein hon to memory bharne par `maxmemory-policy` tumhari parchiyan bhi mita sakti hai. Alag rakho.
- Order commit hua par `lpush` se pehle server mara, to SMS kabhi nahi jayega. Pakka chahiye to parchi bhi usi database transaction mein ek table mein likho (**outbox**), phir worker wahan se uthaye.

### Yaad rakho
Cache: TTL hamesha, badla to hatao. Do baar aane wali request ka jawab ek hi baar ka kaam.

### Practice
Q22.1 `PUT /dishes/{id}` mein cache hatana aur database badalna: sahi kram kya hai aur kyun?
Q22.2 500 log ek saath poochhein aur cache khaali ho to 500 log database jayenge. `SET NX` wale taale se sirf ek ko jaane do.
Q22.3 `chalte` mein atki parchiyan wapas `naye` mein daalne wala function likho.
Q22.4 Kya cache karoge, kitne TTL ke saath: restaurant ka menu, bank balance, mausam, login user ka naam?
Q22.5 "10 minute baad yaad dilao" wala kaam Redis ke sorted set se banao: `baad_mein(kaam, kab)` aur `jo_ho_gaye(abhi)`.

## 23. Docker, deploy, nazar

### Kahani
Dadi ka achaar sheher bhejna hai. Sirf nuskha bhejoge to wahan ka namak alag, tel alag, swaad alag. Isliye **band martabaan** bhejte hain: jaisa yahan, waisa wahan. **Docker image** wahi martabaan hai. Par bhej kar bhool nahi jaate, phone karke poochhte hain: "theek pahuncha? kharab to nahi hua?" Yeh **nazar** (monitoring) hai.

### Matlab kya hai
- **Image** = app + Python + packages, ek band dabbe mein. **Container** = chalta hua dabba. Poori baat DevOps book mein.
- **Worker** = app ka ek process. Ek process ek waqt mein aam taur par ek CPU core hi use karta hai.
- **Health** (`/health`) = "process zinda hai?" Nahi to dobara shuru karo.
- **Ready** (`/ready`) = "kaam lene ko taiyaar? database juda?" Nahi to traffic mat bhejo.
- **Structured log** = har line JSON (Python book, Chapter 48).
- **Metrics** = ginti aur time ke number: kitni requests, kitni galtiyan, kitni der.
- **CI** = har push par robot tests chalaye. **CD** = paas hone par deploy bhi kare.

### Code
```python file=dukaan/__init__.py
"""Production jaisi chhoti API."""
```

```python file=dukaan/nazar.py
import json, logging, sys, time, uuid
from contextvars import ContextVar
from fastapi import FastAPI, Request, Response
from prometheus_client import Counter, Histogram, generate_latest

rid: ContextVar[str] = ContextVar("rid", default="-")
REQ = Counter("api_requests_total", "Requests", ["path", "status"])
DER = Histogram("api_second", "Kitna time", ["path"])
log = logging.getLogger("api")

class JsonFormatter(logging.Formatter):
    def format(self, r):
        # asli mein time aur level bhi: Python book, Chapter 48
        return json.dumps({"msg": r.getMessage(), "rid": rid.get(),
                           **getattr(r, "data", {})})

def nazar_lagao(app: FastAPI) -> None:
    h = logging.StreamHandler(sys.stdout)
    h.setFormatter(JsonFormatter())
    logging.getLogger("api").handlers = [h]
    logging.getLogger("api").setLevel("INFO")

    @app.middleware("http")
    async def gino(request: Request, call_next):
        rid.set(request.headers.get("X-Request-ID") or uuid.uuid4().hex)
        shuru = time.perf_counter()
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
            return response
        finally:
            route = request.scope.get("route")
            path = getattr(route, "path", "anjaan")     # /dish/{id}
            DER.labels(path).observe(time.perf_counter() - shuru)
            REQ.labels(path, str(status)).inc()
            log.info("request", extra={"data": {
                "path": path, "status": status}})

    @app.get("/metrics", include_in_schema=False)
    def metrics():
        return Response(generate_latest(), media_type="text/plain")
```

```python file=dukaan/main.py
import asyncio, os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Response
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from dukaan.nazar import nazar_lagao

engine = create_engine(os.environ["DATABASE_URL"], pool_size=2,
                       connect_args={"connect_timeout": 2})

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    engine.dispose()
    print("darwaza band, connections band", flush=True)

app = FastAPI(lifespan=lifespan)
nazar_lagao(app)

@app.get("/health")
def health():
    return {"ok": True}                 # database ko mat chhedo

@app.get("/ready")
def ready(response: Response):
    try:
        with engine.connect() as c:
            c.execute(text("SELECT 1"))
    except SQLAlchemyError:
        response.status_code = 503
        return {"database": "band"}
    return {"database": "theek"}

@app.get("/dish/{id}")
async def dish(id: int):
    await asyncio.sleep(0.4 if id == 99 else 0)
    return {"id": id}
```

```python app
from dukaan.main import app
```

```try
GET /health | X-Request-ID: a1
GET /ready | X-Request-ID: a2
GET /dish/7 | X-Request-ID: a3
GET /dish/8 | X-Request-ID: a4
```

Metrics ka panna Prometheus jaisa auzaar har kuch second mein padhta hai:

```python
import re
from fastapi.testclient import TestClient
from dukaan import main

c = TestClient(main.app)
for p in ["/dish/7", "/dish/8", "/dish/abc", "/kuch-nahi"]:
    c.get(p, headers={"X-Request-ID": "b"})
panna = c.get("/metrics", headers={"X-Request-ID": "b"})
for line in panna.text.splitlines():
    if line.startswith("api_requests_total"):
        print(line)
```

Deploy par server ko `SIGTERM` milta hai: "naye mat lo, jo haath mein hai poora karo". Asli server chala kar dekhte hain:

```python
import os, signal, socket, subprocess, sys, threading, time
import httpx2

with socket.socket() as s:
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
p = subprocess.Popen(
    [sys.executable, "-m", "uvicorn", "dukaan.main:app", "--port",
     str(port), "--log-level", "error", "--timeout-graceful-shutdown",
     "10"], stdout=subprocess.PIPE, text=True)
url = f"http://127.0.0.1:{port}"
for _ in range(100):
    try:
        httpx2.get(url + "/health")
        break
    except httpx2.TransportError:
        time.sleep(0.1)

jawab = []
t = threading.Thread(target=lambda: jawab.append(
    httpx2.get(url + "/dish/99").json()))
t.start()
time.sleep(0.15)
p.send_signal(signal.SIGTERM)           # beech mein band karne ko bola
t.join()
out, _ = p.communicate(timeout=15)
print("adhoori request ka jawab:", jawab)
print(out.splitlines()[-1])
```

**Dockerfile.** Yahan Docker band hai, isliye iska output nahi dikha rahe:

```dockerfile file=Dockerfile
FROM python:3.14-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=0
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY . .
RUN uv sync --locked --no-dev --no-editable

FROM python:3.14-slim
RUN useradd --create-home --uid 10001 dukaan
WORKDIR /app
COPY --from=build /app/.venv /app/.venv
COPY alembic.ini ./
COPY migrations ./migrations
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
USER dukaan
EXPOSE 8000
CMD ["uvicorn", "dukaan.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```text file=.dockerignore
.git
.venv
.env
__pycache__
tests
```

```sh norun
docker build -t dukaan:1.0.0 .
docker run --rm --env-file .env dukaan:1.0.0 alembic upgrade head
docker run -d --env-file .env -p 8000:8000 dukaan:1.0.0
```

**CI file.** Har push par asli PostgreSQL aur Redis ke saath tests:

```yaml file=.github/workflows/ci.yml
name: ci
on:
  push:
    branches: [main]
  pull_request:
permissions:
  contents: read
jobs:
  jaanch:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    services:
      postgres:
        image: postgres:18
        env:
          POSTGRES_PASSWORD: sirf-ci
        ports: ["5432:5432"]
        options: >-
          --health-cmd pg_isready --health-interval 5s
          --health-timeout 5s --health-retries 10
      redis:
        image: redis:8
        ports: ["6379:6379"]
        options: >-
          --health-cmd "redis-cli ping" --health-interval 5s
          --health-timeout 5s --health-retries 10
    env:
      DATABASE_URL: postgresql://postgres:sirf-ci@localhost:5432/postgres
      REDIS_URL: redis://localhost:6379/0
    steps:
      # v7.0.1
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
      # v10.4.2
      - uses: astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951
        with:
          enable-cache: true
      - run: uv sync --locked
      - run: uv run ruff check
      - run: uv run ruff format --check
      - run: uv run mypy
      - run: uv run alembic upgrade head
      - run: uv run alembic check
      - run: uv run pytest
      - run: docker build -t dukaan:${{ github.sha }} .
```

```vsh
actionlint .github/workflows/ci.yml && echo "ci.yml: koi galti nahi"
```

### Line by line
- `/health` database ko nahi chhedta. Chhedta to database ke 1 minute band hone par saare server bekaar mein dobara shuru hote. Woh kaam `/ready` ka hai.
- Metrics mein `path` raaste ka **naksha** (`/dish/{id}`) hai, asli URL nahi. Asli URL rakhte to 10 lakh dish = 10 lakh alag ginti, aur memory khatam.
- `rid` ek `ContextVar` hai: har request ka apna dabba, chahe kai ek saath chal rahi hon.
- SIGTERM beech mein aaya, phir bhi `/dish/99` ka jawab poora mila. Phir lifespan ne darwaza band kiya.
- Dockerfile mein pehle sirf lock file copy hui. Code badla to packages dobara install nahi honge.
- `USER dukaan`: root nahi. `CMD` list `[...]` mein hai, taaki SIGTERM seedha uvicorn ko mile.
- CI mein action ka naam poore **commit sha** ke saath likha. Tag koi baad mein badal sakta hai, sha nahi. Dependabot jaisa auzaar inhe naya karta rehta hai.
- `actionlint` ne yahan sach mein CI file jaanchi. Docker wali cheezein nahi jaanchi gayi.

**Kitne workers?** Kubernetes ya cloud mein: ek container, ek process, container ki ginti badhao. Akela server (VM) ho to `--workers 4` jaisa, CPU cores ke aas-paas se shuru karo, phir naapo. Har worker ki apni memory aur apna pool hota hai (Chapter 17 ka ganit). FastAPI ka apna command `fastapi run` bhi andar se uvicorn hi chalata hai.

**Kis par alarm lage?** Char cheezein kaafi hain: requests ki ginti, `5xx` ka hissa, dheemi requests (p95: 100 mein se 95 itne se tez), aur bhar jaane wali cheezein (pool, disk, memory, queue ki lambai).

FastAPI mein **OpenTelemetry** ka saath bhi hai: ek request API, database aur doosri service mein kahan-kahan kitni der ruki, uski poori kahani (**trace**).

**Deploy se pehle ki checklist**

- [ ] Secrets environment se, git aur image mein nahi. `debug` band.
- [ ] HTTPS. Proxy ka pata server ko bataya.
- [ ] Migration app se pehle, alag kadam. Backup hai, aur use wapas laga kar dekha hai.
- [ ] `/health`, `/ready`, SIGTERM.
- [ ] Har bahar ki call par timeout. Pool ka ganit kiya.
- [ ] Login par rate limit. Har id par "kiska hai" ki jaanch.
- [ ] Logs JSON, request id, secret nahi. 5xx par alarm.
- [ ] Purane version par wapas jaane ka tareeka pata hai.
- [ ] CI hara hai. Packages ki suraksha jaanch chalti hai.

### Galti mat karna
- `/metrics` duniya ke liye khula mat chhodo. Andar ke network ya alag port par.
- `latest` tag par deploy mat karo. Pata hi nahi chalega kya chal raha hai. Version ya git ka sha likho.
- `.env` image mein chala gaya to secret har us insaan ke paas hai jiske paas image hai.
- Shukravaar shaam ko bada deploy mat karo. Hasi ki baat lagti hai, par sach hai.

### Yaad rakho
Ek hi martabaan har jagah. Zinda alag, taiyaar alag. Jo dikhta nahi, woh theek nahi ho sakta.

### Practice
Q23.1 `/ready` mein Redis ki jaanch bhi jodo. Redis sirf cache ho to kya app ko "taiyaar nahi" bolna chahiye?
Q23.2 Dockerfile mein `COPY . .` ko `uv sync` se upar le jaane par kya bigdega?
Q23.3 Metrics mein `user_id` label lagana kyun galat hai? User ki jaankari kahan rakhoge?
Q23.4 8 core ka VM, har worker 300 MB, RAM 2 GB, PostgreSQL ki had 100, pool 5+5. Kitne workers?
Q23.5 Naye version ke baad 5xx badh gaye. Pehle 5 kadam likho.

## Revision Test 3
R3.1 Batao kahan: pool kholna, request id lagana, "sirf admin", GST ki dar, roz raat ki report. (lifespan, middleware, dependency, settings, queue/cron)
R3.2 `GET /users` 200 users par 201 queries chala raha hai. Naam batao, aur ilaaj ek line mein.
R3.3 `phone` column `NOT NULL` banana hai, table mein 10 lakh rows hain, app band nahi ho sakti. Kadam likho.
R3.4 Access token chori hua. Refresh token chori hua. Dono mein kitna nuksaan aur kaise rukega?
R3.5 `hisaab(ginti, had)` jaisa chhota rate limiter bina Redis ke likho: ek dict, fixed window, ghadi bahar se. Phir batao 4 workers par kya hoga.
R3.6 Galti dhoondo: `async def` endpoint mein `redis.Redis` (sync) aur `time.sleep(1)`.
R3.7 Client ne `POST /orders` par timeout paya. Order bana ya nahi, pata nahi. Client aur server dono kya karein?
R3.8 `/health` 200 de raha hai par users ko 500 mil raha hai. Kaise ho sakta hai? Kahan dekhoge?

## Project 3: Tiffin Orders API

**Goal:** Ek asli jaisi API: kai users, roles, PostgreSQL, migrations, JWT, Redis, queue, tests, Dockerfile aur CI. Ise GitHub par daal kar interview mein dikha sakte ho.

**Endpoints:**

| Method | Path | Kaun | Kaam |
|---|---|---|---|
| `POST` | `/auth/signup` | koi bhi | naya grahak |
| `POST` | `/auth/login`, `/auth/refresh`, `/auth/logout` | koi bhi | tokens |
| `GET` | `/dishes` | koi bhi | menu, cache se |
| `POST` | `/dishes` | admin | nayi dish |
| `PATCH` | `/dishes/{id}` | admin | daam ya `chalu` badlo |
| `POST` | `/orders` | login | order, `Idempotency-Key` ke saath |
| `GET` | `/orders`, `/orders/{id}` | login | sirf apne, admin sab |
| `GET` | `/health`, `/ready` | server | nazar |

**Kaise dikhega:**

```text
201 {"id": 1, "halat": "naya", "kul": "180.00", "items": [...]}
409 {"error": {"code": "http_409", "msg": "Dish band hai", ...}}
pytest: 12 passed
```

**Niyam:**

- `kul` server nikaale, database ke daam se. Client ka bheja daam kabhi mat maano. Order mein us waqt ka daam save ho.
- Paise `Numeric` aur `Decimal`. Float nahi.
- Ek user ki ek `Idempotency-Key` par ek hi order: database ka `UNIQUE` niyam.
- Doosre ka order maange to `404`.
- Refresh token rotate ho, database mein sirf hash. Purana dobara aaye to poora parivar band.
- Login par rate limit Redis mein. Menu cache mein, dish badle to cache hate.
- Order bane to usi transaction mein `outbox` ki parchi bane, worker use bhejta hai.
- Tables sirf Alembic se. Test asli PostgreSQL aur Redis par.

**Steps:**

1. `settings.py`, `db.py`, `models.py`. Phir Alembic ka pehla panna aur `alembic check`.
2. `auth.py`: signup, login, refresh, logout, `role_chahiye`.
3. `dishes.py`: menu, cache, admin ke raaste.
4. `orders.py`: order, idempotency, outbox.
5. `main.py`: `create_app`, middleware, galti ki ek shakal, health aur ready.
6. `worker.py`: outbox ki parchi uthao. Do worker ek hi parchi na uthayein.
7. Tests: roles, doosre ka order, same key do baar, band dish, rotation, cache.
8. `Dockerfile`, `.github/workflows/ci.yml`, `actionlint`.

**Extra challenge:** Order ki halat ka live SSE (`naya`, `pak raha`, `nikla`, `pahuncha`), aur admin ke liye roz ki kamai ki report, India ke din ke hisaab se.

## Aage kya?

Shabaash! Ab tum aisi API bana sakte ho jo sach mein log use karein. Aage:

1. **Databases book**: index, transactions, dheemi query ka ilaaj.
2. **AI Agents book**: isi API par LLM aur agents. **ML book**: apna model banakar isi tarah parosna.
3. **DevOps book**: Docker, Kubernetes, CI/CD poori gehraai mein. Phir **AWS book**.
4. **JavaScript + TypeScript**, phir **React + Next.js**: apni API ke liye website. **Node** mein backend ka doosra roop dekho.
5. **Java** aur **Spring Boot**: badi companies ka backend. **DSA book**: interview ke liye.

Sabse zaroori: apna khud ka ek idea lo, uski API banao aur 5 logon ko use karwao. `fastapi.tiangolo.com` ke docs aasaan bhasha mein hain, unhe padhne ki aadat daalo.
