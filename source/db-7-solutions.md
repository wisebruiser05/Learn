### Q35.1
OTP: string + TTL. Cart: hash. Alag log: set (`SCARD`), bahut bada ho to HyperLogLog (`PFADD`), jo thode andaaze se kam jagah mein ginta hai. Trending: sorted set. Email line: stream, kyunki worker mare to kaam bacha rahe.
### Q35.2
```redis
HSET otp:riya code 4821 bache 2
EXPIRE otp:riya 300
HINCRBY otp:riya bache -1
HINCRBY otp:riya bache -1
DEL otp:riya
EXISTS otp:riya
```
App mein: code galat ho to `bache` ghatao, 0 aaye to `DEL`. Sahi ho to bhi `DEL`, taaki OTP dobara na chale. Bina is had ke chaar digit ke 10,000 code koi aaram se aazma lega.
### Q35.3
```redis
HSET session:om naam Om kupon HOLI20
HEXPIRE session:om 1 FIELDS 1 kupon
# ruko 1.2
HGETALL session:om
```
`HEXPIRE` Redis 7.4 se hai. Pehle poori key ka hi TTL hota tha.
### Q35.4
```redis start
```
```python
import os, redis

r = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)

# for n in range(1000): r.set(...)   -> 1000 baar jaana-aana
with r.pipeline(transaction=False) as p:
    for n in range(1000):
        p.set(f"k:{n}", n, ex=60)
    jawab = p.execute()                # sab ek saath gaye
print(len(jawab), all(jawab), r.dbsize())
```
Ek-ek karke 1000 chakkar. Har chakkar 1 ms ho to 1 second sirf raaste mein. Pipeline mein lagbhag ek chakkar. Bahut bade kaam ko 1000-1000 ke tukdon mein bhejo, warna jawabon se memory bharti hai.
### Q35.5
Cache: dono band chalega, khoya to phir ban jayega. Session: RDB kaafi, thode log dobara login karenge; bura lage to AOF. Queue: AOF (`everysec`) zaroor, aur eviction band. Paise wala kaam ho to queue ke saath PostgreSQL mein bhi likho.
### Q36.1
```python
import redis

r = redis.Redis(port=1, socket_connect_timeout=0.2, socket_timeout=0.2,
                decode_responses=True)

def db_se(id):
    return f"cheez {id} database se"

def lao(id):
    try:
        if (x := r.get(f"cheez:{id}")) is not None:
            return x
    except redis.exceptions.RedisError as e:
        print("cache band:", type(e).__name__)   # log + alert
        return db_se(id)
    x = db_se(id)
    try:
        r.set(f"cheez:{id}", x, ex=60)
    except redis.exceptions.RedisError:
        pass                                     # rakh na paaye, chalega
    return x

print(lao(1))
```
Timeout chhota hona zaroori hai, warna har request Redis ka intezaar karegi. Badi site par **circuit breaker** bhi: kuch der Redis ko poochho hi mat.
### Q36.2
```redis start
```
```python
import os, redis

r = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
CHALE = r.register_script("""
redis.call('ZREMRANGEBYSCORE', KEYS[1], '-inf', ARGV[1] - ARGV[2])
if redis.call('ZCARD', KEYS[1]) >= tonumber(ARGV[3]) then return 0 end
redis.call('ZADD', KEYS[1], ARGV[1], ARGV[4])
redis.call('EXPIRE', KEYS[1], ARGV[2])
return 1""")

def chalega(kaun, abhi, id):
    return CHALE(keys=[f"slide:{kaun}"], args=[abhi, 60, 3, id]) == 1

waqt = [50, 55, 59, 61, 111, 112, 116]
print([(t, chalega("riya", t, f"r{n}")) for n, t in enumerate(waqt)])
```
Fixed window mein 61 nikal jata, kyunki naya minute shuru. Yahan 61 par mana: pichhle 60 second mein 3 ho chuke the. 111 par 50 wala bahar gaya, isliye ek aur chala.
### Q36.3
Top 10: cache-aside, TTL 300 + jitter, taale se banao, invalidation ki zaroorat nahi. Balance: cache mat karo. `SELECT` primary se, aur kaatna `UPDATE ... WHERE rs >= kitna` se.
### Q36.4
```python
class ChhotaCache:
    def __init__(self, ghadi, umar=2):
        self.ghadi, self.umar, self.d = ghadi, umar, {}

    def lao(self, key, banao):
        abhi = self.ghadi()
        if key in self.d and abhi - self.d[key][0] < self.umar:
            return self.d[key][1]
        self.d[key] = (abhi, banao())
        return self.d[key][1]

t, baar = 0, 0
def redis_se():
    global baar
    baar += 1
    return "cricket score"

c = ChhotaCache(lambda: t)
for t in [0, 0.5, 1.9, 2.1, 3]:
    c.lao("score", redis_se)
print("5 baar maanga, Redis tak:", baar)
```
Asli app mein ghadi `time.monotonic` hogi, aur dict ki had bhi (warna memory badhti jayegi). Keemat: har server 2 second tak purana dikha sakta hai.
### Q36.5
(1) TTL bahut chhota: `expired_keys` dekho. (2) RAM kam, keys nikaali ja rahi: `evicted_keys`. (3) Key mein faltu cheez, jaise poora URL `?utm=...` ke saath, isliye har baar nayi key: `SCAN` se namoona dekho. `INFO stats` mein `keyspace_hits` aur `keyspace_misses` hain.
### Q37.1
6 x 3 x (5 + 5) = 180 connection, 100 se zyada. Pehle hisaab karo ki ek process ko sach mein kitne chahiye. Shayad `pool_size=3, max_overflow=2` kaafi: 90. Phir bhi admin aur migration ke liye jagah chahiye, isliye PgBouncer. `max_connections` badhana aakhri raasta.
### Q37.2
```python file=gino.py
from contextlib import contextmanager
from sqlalchemy import event

@contextmanager
def had(engine, kitni):
    gine = []
    def ek(conn, cur, sql, *_):
        gine.append(sql)
    event.listen(engine, "before_cursor_execute", ek)
    try:
        yield gine
    finally:
        event.remove(engine, "before_cursor_execute", ek)
    assert len(gine) <= kitni, f"{len(gine)} query, had {kitni}"
```
```python pytest
import pytest
from sqlalchemy import create_engine, text
from gino import had

engine = create_engine("sqlite://")

def test_theek():
    with had(engine, 3), engine.connect() as c:
        for _ in range(3):
            c.execute(text("SELECT 1"))

def test_zyada_par_pakda():
    with pytest.raises(AssertionError, match="4 query, had 3"):
        with had(engine, 3), engine.connect() as c:
            for _ in range(4):
                c.execute(text("SELECT 1"))
```
Django mein `assertNumQueries` yahi kaam karta hai.
### Q37.3
```python
import os
from sqlalchemy import create_engine, event, select, update
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase): pass
class Order(Base):
    __tablename__ = "o37"
    id: Mapped[int] = mapped_column(primary_key=True)
    rs: Mapped[int]
    naam: Mapped[str]

engine = create_engine(os.environ["DATABASE_URL"].replace(
    "postgresql://", "postgresql+psycopg://"))
Base.metadata.create_all(engine)
with Session(engine) as s, s.begin():
    s.add_all(Order(rs=100, naam=f"n{n}") for n in range(20))

gine = []
event.listen(engine, "before_cursor_execute",
             lambda c, cur, sql, p, x, many: gine.append(many))
with Session(engine) as s, s.begin():
    for o in s.scalars(select(Order)):
        o.rs = o.rs * 110 // 100
print("loop:", len(gine), "hukum, ek mein kai row:", gine[-1])
gine.clear()
with Session(engine) as s, s.begin():
    s.execute(update(Order).values(rs=Order.rs * 110 // 100))
print("ek UPDATE:", len(gine), "| rs:", s.scalar(select(Order.rs).limit(1)))
```
SQLAlchemy samajhdaar hai: loop ke 20 badlaav ek hi `executemany` mein bheje. Phir bhi 20 rows pehle Python mein laayi gayin. Ek `UPDATE` mein kuch nahi aaya, aur do log saath badlein to bhi hisaab sahi.
### Q37.4
```python
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
from sqlalchemy.orm.exc import StaleDataError

class Base(DeclarativeBase): pass
class Lekh(Base):
    __tablename__ = "lekh37"
    id: Mapped[int] = mapped_column(primary_key=True)
    text: Mapped[str]
    v: Mapped[int] = mapped_column()
    __mapper_args__ = {"version_id_col": v}

engine = create_engine(os.environ["DATABASE_URL"].replace(
    "postgresql://", "postgresql+psycopg://"))
Base.metadata.create_all(engine)
with Session(engine) as s, s.begin():
    s.add(Lekh(id=1, text="pehla"))

a, b = Session(engine), Session(engine)
la, lb = a.get(Lekh, 1), b.get(Lekh, 1)      # dono ne v=1 padha
la.text = "Riya ne badla"
a.commit()
lb.text = "Om ne badla"
try:
    b.commit()
except StaleDataError:
    b.rollback()
    print("Om ko error. Ab dobara padha:", b.get(Lekh, 1).text, "| v:",
          b.get(Lekh, 1).v)
a.close(); b.close()
```
`UPDATE ... WHERE id = 1 AND v = 1` ne 0 row badli, isliye error. User ko naya text dikhao aur poochho, chupke se mat mitao.
### Q37.5
1. `pg_stat_activity`: kitne connection, kya kar rahe, `idle in transaction` kitne? 2. Koi lamba taala? (`pg_blocking_pids`) 3. 7 baje koi cron ya report? 4. Dheemi query badhi? (`pg_stat_statements`) 5. Koi raasta jo transaction mein bahar ki API bulata hai? 6. Code mein `with` ke bina connection? Pool bada karna sabse aakhir mein: aksar bimaari chhupti hai.
### Q38.1
```sql
CREATE TABLE cheez (id int PRIMARY KEY, type text, rs int, naam text);
INSERT INTO cheez SELECT n, (ARRAY['khana','khel','school'])[n % 3 + 1],
  n % 1000, 'c' || n FROM generate_series(1, 30000) n;
CREATE INDEX ON cheez (type, rs);
VACUUM ANALYZE cheez;
EXPLAIN (COSTS OFF) SELECT * FROM cheez
WHERE type = 'khana' AND rs > 50 ORDER BY rs LIMIT 10;
```
Pehle `=` wala (`type`), phir range aur sort wala (`rs`). Ulta `(rs, type)` hota to 50 se upar ki **sab** type ki suchi dekhni padti. Alag Sort kadam bhi nahi aaya.
### Q38.2
```sql
CREATE TABLE lekh (id int PRIMARY KEY, kab date);
INSERT INTO lekh SELECT n, '2027-01-01'::date + n / 4
  FROM generate_series(1, 9) n;
CREATE INDEX ON lekh (kab DESC, id DESC);
SELECT id, kab FROM lekh ORDER BY kab DESC, id DESC LIMIT 3;
SELECT id, kab FROM lekh WHERE (kab, id) < ('2027-01-02', 7)
ORDER BY kab DESC, id DESC LIMIT 3;
```
`(kab, id) < (...)` = pehle `kab` milao, barabar ho to `id`. Sirf `kab <` likhte to usi din ki rows chhoot jaatin. API mein aakhri row ka `kab` aur `id` jod kar **cursor** bhejo.
### Q38.3
```sql
CREATE EXTENSION pg_trgm;
CREATE TABLE khana (id int PRIMARY KEY, naam text);
INSERT INTO khana SELECT n, md5(n::text) FROM generate_series(1, 20000) n;
INSERT INTO khana VALUES (20001, 'Aloo samosa');
CREATE INDEX ON khana USING gin (naam gin_trgm_ops);
VACUUM ANALYZE khana;
EXPLAIN (COSTS OFF) SELECT * FROM khana WHERE naam ILIKE '%mosa%';
SELECT * FROM khana WHERE naam ILIKE '%mosa%';
```
### Q38.4
```sql
CREATE TABLE pata (sheher text, pin int);
INSERT INTO pata SELECT 'sheher' || n % 100, 411000 + n % 100
  FROM generate_series(1, 20000) n;
ANALYZE pata;
CREATE FUNCTION andaaza(q text) RETURNS int LANGUAGE plpgsql AS $$
DECLARE j json;
BEGIN
  EXECUTE 'EXPLAIN (FORMAT JSON) ' || q INTO j;
  RETURN j->0->'Plan'->>'Plan Rows';
END $$;
SELECT andaaza('SELECT * FROM pata WHERE sheher = ''sheher7''
                AND pin = 411007') AS pehle;
CREATE STATISTICS pata_saath (dependencies) ON sheher, pin FROM pata;
ANALYZE pata;
SELECT andaaza('SELECT * FROM pata WHERE sheher = ''sheher7''
                AND pin = 411007') AS baad,
       (SELECT count(*) FROM pata
        WHERE sheher = 'sheher7' AND pin = 411007) AS asli;
```
Pehle database ne socha dono baatein alag hain: 1/100 x 1/100. Galat andaaze se galat JOIN chunta. Ab use pata hai ki dono saath chalte hain.
### Q38.5
(1) Bheed zyada, pool ki line. (2) Koi taala pakde baitha. (3) Subah bada data aaya, `ANALYZE` nahi hua, plan badal gaya. (4) Cache khaali hua. (5) Lambi transaction se bloat, ya koi report/backup disk kha raha hai. Pehle dekho: intezaar kis cheez ka hai (`pg_stat_activity` ka `wait_event`).
### Q39.1
```sql
CREATE TABLE grahak (id int PRIMARY KEY);
CREATE TABLE orders (id int PRIMARY KEY, grahak_id int);
INSERT INTO grahak VALUES (1);
INSERT INTO orders VALUES (1, 1), (2, 1);
SET lock_timeout = '2s';
ALTER TABLE orders ADD CONSTRAINT o_g FOREIGN KEY (grahak_id)
  REFERENCES grahak NOT VALID;
ALTER TABLE orders VALIDATE CONSTRAINT o_g;
SELECT conname, convalidated FROM pg_constraint WHERE conname = 'o_g';
```
Pehla kadam turant, aur nayi rows par niyam lag gaya. Doosra purani rows padhta hai, par likhna nahi rokta. Beech mein anaath rows mili to pehle unhe theek karo. `grahak_id` par index bhi banao (`CONCURRENTLY`).
### Q39.2
1. `id_bada bigint` column + trigger (nayi rows mein bharo). 2. Batch backfill. 3. `CREATE UNIQUE INDEX CONCURRENTLY` us par. 4. `NOT NULL ... NOT VALID`, phir `VALIDATE`. 5. Jin tables ki foreign key isko dekhti hai, wahan bhi yahi. 6. Ek chhoti transaction mein: purani primary key hatao, naam badlo, `ADD PRIMARY KEY USING INDEX`, sequence jodo. 7. Purana column baad mein hatao. Behtar: naye project mein pehle din se `bigint`.
### Q39.3
```python
import os, threading, time
import psycopg
from psycopg import errors

URL = os.environ["DATABASE_URL"]

def koshish(hukum, baar=5, aaram=0.2):
    for n in range(1, baar + 1):
        try:
            with psycopg.connect(URL) as c:          # COMMIT ya ROLLBACK
                c.execute("SET LOCAL lock_timeout = '100ms'")
                c.execute(hukum)
            return f"koshish {n} mein hua"
        except errors.LockNotAvailable:
            time.sleep(aaram * n)                    # har baar zyada ruko
    raise RuntimeError("taala nahi mila, raat mein aao")

report = psycopg.connect(URL)
report.execute("CREATE TABLE t (id int)")
report.commit()
report.execute("SELECT * FROM t")                    # taala pakda
threading.Timer(0.45, report.commit).start()         # thodi der mein chhoda
print("hua:", "hua" in koshish("ALTER TABLE t ADD COLUMN x int"))
```
### Q39.4
```sql
CREATE TABLE t (id int PRIMARY KEY);
INSERT INTO t VALUES (1);
-- A:
BEGIN;
UPDATE t SET id = 1 WHERE id = 1;
SELECT set_config('application_name', 'riya-ki-khidki', false);
-- B:
SELECT a.application_name AS kaun, a.state, l.mode
FROM pg_locks l JOIN pg_stat_activity a USING (pid)
WHERE l.relation = 't'::regclass AND a.pid <> pg_backend_pid();
-- A:
COMMIT;
```
Koi atka hua ho to: `SELECT pid, pg_blocking_pids(pid), query FROM pg_stat_activity WHERE cardinality(pg_blocking_pids(pid)) > 0`. Phir roko: pehle `pg_cancel_backend(pid)`, na maane to `pg_terminate_backend(pid)`. `state = idle in transaction` = kisi ne BEGIN karke chhod diya.
### Q39.5
Deploy 1: `pata` table banao, trigger se `grahak` ke badlaav wahan bhi likho. Backfill. Dono ko milane wali jaanch query. Deploy 2: code `pata` se padhe, likhe dono jagah. Kuch din. Deploy 3: code sirf `pata` mein likhe. Aakhir mein trigger aur purane column hatao. Har kadam ke baad ek kadam peeche jaana mumkin rahe.
### Q40.1
Namoona: RPO 5 minute (din mein 200 order, 5 minute ke order phone karke wapas pooch sakte hain), RTO 1 ghanta. Isliye raat ka dump kaafi nahi: PITR on, 14 din tak. Hafte ka dump alag account mein. Har mahine 1 tareekh ko drill, waqt likho. Zimmedar ka naam likho, "team" nahi.
### Q40.2
```python file=taiyaar.py
import os, psycopg

URL = os.environ["DATABASE_URL"]
KAHAN = "(SELECT nullif(current_setting('app.d', true), '')::int)"

def banao():
    with psycopg.connect(URL) as c:
        c.execute(f"""
          CREATE TABLE IF NOT EXISTS b (id int PRIMARY KEY, d int, rs int);
          DROP ROLE IF EXISTS test40;
          CREATE ROLE test40;
          GRANT SELECT, INSERT, UPDATE, DELETE ON b TO test40;
          ALTER TABLE b ENABLE ROW LEVEL SECURITY;
          CREATE POLICY p ON b USING (d = {KAHAN}) WITH CHECK (d = {KAHAN});
          INSERT INTO b VALUES (1, 1, 10), (2, 2, 20)""")
```
```python pytest
import psycopg, pytest
from taiyaar import URL, banao

@pytest.fixture(scope="module", autouse=True)
def table():
    banao()

@pytest.fixture
def dukaan1():
    with psycopg.connect(URL) as c:
        c.execute("SET LOCAL ROLE test40")
        c.execute("SELECT set_config('app.d', '1', true)")
        yield c
        c.rollback()

def test_sirf_apna_dikhe(dukaan1):
    assert dukaan1.execute("SELECT id FROM b").fetchall() == [(1,)]

def test_doosre_ka_badal_na_sake(dukaan1):
    assert dukaan1.execute("UPDATE b SET rs = 0 WHERE id = 2").rowcount == 0

def test_doosre_ke_naam_se_likh_na_sake(dukaan1):
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        dukaan1.execute("INSERT INTO b VALUES (3, 2, 5)")
```
Yeh teen tests har tenant wali table par lagao. Ek policy bhoolna hi data leak hai.
### Q40.3
```sql
CREATE TABLE purani (id int);
CREATE ROLE readonly40;
GRANT USAGE ON SCHEMA public TO readonly40;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly40;
ALTER DEFAULT PRIVILEGES IN SCHEMA public
  GRANT SELECT ON TABLES TO readonly40;
CREATE TABLE nayi (id int);
SELECT has_table_privilege('readonly40', 'purani', 'SELECT') AS purani,
       has_table_privilege('readonly40', 'nayi', 'SELECT') AS nayi,
       has_table_privilege('readonly40', 'nayi', 'INSERT') AS likhna;
```
Dhyan: `ALTER DEFAULT PRIVILEGES` usi role ki banayi nayi tables par lagta hai jisne ise chalaya. Migration kisi aur role se chalti ho to `FOR ROLE` likho. PostgreSQL mein taiyaar role `pg_read_all_data` bhi hai.
### Q40.4
```sql
CREATE TABLE grahak (id int PRIMARY KEY, naam text, phone text,
                     mitaya timestamptz);
CREATE TABLE bill (id int PRIMARY KEY, grahak_id int REFERENCES grahak,
                   rs int);
INSERT INTO grahak VALUES (1, 'Riya', '9811111111', NULL);
INSERT INTO bill VALUES (1, 1, 500);
BEGIN;
UPDATE grahak SET naam = 'mitaya gaya', phone = NULL, mitaya = now()
WHERE id = 1;
COMMIT;
SELECT b.id, b.rs, g.naam, g.phone FROM bill b
JOIN grahak g ON g.id = b.grahak_id;
```
Naam hataya, bill ka rishta aur jod bacha. Cache, search index, log, audit aur analytics mein bhi hatao. Kaunsa data kitne saal rakhna **zaroori** hai, yeh kanoon wale se poochho, andaza mat lagao.
### Q40.5
Mahine ke hisaab se **partition** (Chapter 24). Purane mahine `COPY` se sasti storage (S3) mein, phir `DROP`. Bekaar badlaav (jaise `last_seen`) audit mein likho hi mat. Kitne saal rakhna hai, pehle tay karo.
### Q41.1
(a) Wide-column ya DynamoDB (key = chat, kram = waqt). (b) OLAP warehouse. (c) Graph, par 2-3 kadam tak PostgreSQL ka recursive CTE bhi. (d) Search engine; chhote data par `pg_trgm`. (e) PostgreSQL, transaction ke saath.
### Q41.2
Sawaal: (1) room ke aakhri message, (2) mere saare room. `pk = ROOM#id, sk = MSG#waqt#id` aur `pk = USER#id, sk = ROOM#id`.
```python
import os, boto3
from boto3.dynamodb.conditions import Key
from moto import mock_aws

os.environ.update(AWS_ACCESS_KEY_ID="nakli", AWS_SECRET_ACCESS_KEY="nakli",
                  AWS_DEFAULT_REGION="ap-south-1")
with mock_aws():                      # nakli AWS
    t = boto3.resource("dynamodb").create_table(
        TableName="chat", BillingMode="PAY_PER_REQUEST",
        KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"},
                   {"AttributeName": "sk", "KeyType": "RANGE"}],
        AttributeDefinitions=[{"AttributeName": n, "AttributeType": "S"}
                              for n in ("pk", "sk")])
    for n, (kaun, text) in enumerate([("riya", "Hi"), ("om", "Khelein?"),
                                      ("riya", "Haan")]):
        t.put_item(Item={"pk": "ROOM#5A", "sk": f"MSG#10:0{n}#{n}",
                         "kaun": kaun, "text": text})
    t.put_item(Item={"pk": "USER#riya", "sk": "ROOM#5A"})
    q = t.query(KeyConditionExpression=Key("pk").eq("ROOM#5A")
                & Key("sk").begins_with("MSG#"),
                ScanIndexForward=False, Limit=2)
    print([f"{i['kaun']}: {i['text']}" for i in reversed(q["Items"])])
```
Ek hi bahut bade room par sab likhein to hot partition: `ROOM#5A#2027-01` jaisa mahine ka tukda jodo.
### Q41.3
```python
import os, boto3
from botocore.exceptions import ClientError
from moto import mock_aws

os.environ.update(AWS_ACCESS_KEY_ID="nakli", AWS_SECRET_ACCESS_KEY="nakli",
                  AWS_DEFAULT_REGION="ap-south-1")
with mock_aws():                      # nakli AWS
    t = boto3.resource("dynamodb").create_table(
        TableName="had", BillingMode="PAY_PER_REQUEST",
        KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "pk", "AttributeType": "S"}])
    haal = []
    for _ in range(7):
        try:
            r = t.update_item(
                Key={"pk": "kupon#HOLI"}, UpdateExpression="ADD n :ek",
                ConditionExpression="attribute_not_exists(n) OR n < :had",
                ExpressionAttributeValues={":ek": 1, ":had": 5},
                ReturnValues="UPDATED_NEW")
            haal.append(int(r["Attributes"]["n"]))
        except ClientError:
            haal.append("khatam")
    print(haal)
```
Jaanch aur badhana ek hi hukum mein, isliye 100 log ek saath aayein to bhi 5 hi.
### Q41.4
```sql
CREATE TABLE dim_cheez (ck int PRIMARY KEY, naam text);
CREATE TABLE fact_bikri (order_id int, ck int, rupaye int);
INSERT INTO dim_cheez VALUES (1, 'pen'), (2, 'bag');
INSERT INTO fact_bikri VALUES (1, 1, 50), (2, 2, 500), (3, 2, 1000);
SELECT naam, sum(rupaye) AS kul,
       round(100.0 * sum(rupaye) / sum(sum(rupaye)) OVER (), 1) AS pratishat
FROM fact_bikri JOIN dim_cheez USING (ck)
GROUP BY naam ORDER BY kul DESC;
```
`sum(sum(...)) OVER ()`: andar wala har dher ka, bahar wala sab dheron ka.
### Q41.5
Like: A. Ginti thodi purani dikhe to kisi ka nuksaan nahi, par page band dikhe to bura. Seat: C. Do logon ko ek seat bechna mehnga hai, "abhi nahi ho raha" bolna sasta.
### R7.1
Sorted set: leaderboard. Stream: kai worker wali line jisme kaam khota nahi. Hash: cart ya session ke khaane.
### R7.2
App ki memory wala cache, Redis (key mitayi?), CDN, browser cache, aur padhne wala replica jo peeche chal raha ho. Yeh bhi dekho ki key database COMMIT ke baad miti ya pehle.
### R7.3
`selectinload`: rishta doosri ek query mein sabke liye laata hai. `raiseload`: laata hi nahi, chhuo to error, taaki N+1 test mein pakda jaye.
### R7.4
1 lakh rows padh kar phenkta hai. `SELECT ... WHERE (kab, id) < (:kab, :id) ORDER BY kab DESC, id DESC LIMIT 20`, aur `(kab DESC, id DESC)` par index.
### R7.5
`lock_timeout` lagao. 1. Column jodo, NULL chalega (ACCESS EXCLUSIVE, par ek pal). 2. Naya code bharne lage. 3. Batch backfill. 4. `NOT NULL ... NOT VALID` (ek pal). 5. `VALIDATE` (halka taala, padhna-likhna chalu).
### R7.6
Kyunki restore karke nahi dekha. File khaali, adhoori, ya chaabi gum ho sakti hai. Aur kitna waqt lagega yeh bhi pata nahi.
### R7.7
`SET` session par lagta hai. Connection pool mein wapas jayega aur agli request (dukaan 2) ko dukaan 1 ka data dikh sakta hai. `SET LOCAL` ya `set_config(..., true)`, transaction ke andar.
### R7.8
`Query`: ek partition key ke andar seedha, sirf woh items padhta hai. `Scan`: poori table padhta hai, filter baad mein, paisa sab padhe hue ka.
### P7
```redis start
```
```python file=seed.py
import os
import psycopg

URL = os.environ["DATABASE_URL"]

SQL = """
CREATE TABLE grahak (
  id int PRIMARY KEY, dukaan_id int NOT NULL, naam text NOT NULL);
INSERT INTO grahak
  SELECT n, n % 20 + 1, 'Grahak ' || n FROM generate_series(1, 2000) n;

CREATE TABLE bills (
  id int GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
  dukaan_id int NOT NULL, grahak_id int NOT NULL REFERENCES grahak,
  rs int NOT NULL, haal text NOT NULL, kab date NOT NULL);
INSERT INTO bills (dukaan_id, grahak_id, rs, haal, kab)
  SELECT g.dukaan_id, g.id, n % 500 + 1,
         CASE WHEN n % 400 = 0 THEN 'baaki' ELSE 'diya' END,
         '2027-01-01'::date + n / 600
  FROM generate_series(1, 60000) n JOIN grahak g ON g.id = n % 2000 + 1
  ORDER BY n;
"""

def seed() -> None:
    with psycopg.connect(URL) as c:
        c.execute(SQL)
    with psycopg.connect(URL, autocommit=True) as c:
        c.execute("VACUUM ANALYZE grahak, bills")
```
```python file=tezi.py
import psycopg

DHEEMI = {
    "dukaan 7 ke naye bill": """SELECT id, rs FROM bills
        WHERE dukaan_id = 7 ORDER BY kab DESC, id DESC LIMIT 20""",
    "sabke baaki paise": """SELECT id, rs FROM bills
        WHERE haal = 'baaki' ORDER BY kab LIMIT 20""",
    "naam se grahak": """SELECT id FROM grahak
        WHERE lower(naam) = 'grahak 777'""",
}
INDEX = [
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS b_list "
    "ON bills (dukaan_id, kab DESC, id DESC)",
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS b_baaki "
    "ON bills (kab) WHERE haal = 'baaki'",
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS g_naam "
    "ON grahak (lower(naam))",
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS b_grahak ON bills (grahak_id)",
]

def naapo(c: psycopg.Connection, sql: str) -> int:
    """Query ne tables aur indexes se kul kitni rows padhi."""
    plan = c.execute("EXPLAIN (ANALYZE, FORMAT JSON) " + sql).fetchone()[0]
    def jodo(p):
        n = sum(jodo(x) for x in p.get("Plans", []))
        if "Scan" in p["Node Type"]:
            n += (p["Actual Rows"] + p.get("Rows Removed by Filter", 0)) \
                * p["Actual Loops"]
        return n
    return round(jodo(plan[0]["Plan"]))

def tez_karo(c: psycopg.Connection) -> None:
    for i in INDEX:
        c.execute(i)
    c.execute("ANALYZE grahak, bills")
```
```python file=migrate.py
import psycopg

def badhao(c):
    c.execute("SET lock_timeout = '2s'")
    c.execute("ALTER TABLE bills ADD COLUMN IF NOT EXISTS paise bigint")
    c.execute("""
      CREATE OR REPLACE FUNCTION paise_milao() RETURNS trigger
      LANGUAGE plpgsql AS $$
      BEGIN
        IF NEW.paise IS NULL
           OR (TG_OP = 'UPDATE' AND NEW.rs IS DISTINCT FROM OLD.rs
               AND NEW.paise IS NOT DISTINCT FROM OLD.paise) THEN
          NEW.paise := NEW.rs * 100;              -- purana code
        ELSE
          NEW.rs := NEW.paise / 100;              -- naya code
        END IF;
        RETURN NEW;
      END $$""")
    c.execute("CREATE OR REPLACE TRIGGER milao BEFORE INSERT OR UPDATE "
              "ON bills FOR EACH ROW EXECUTE FUNCTION paise_milao()")

def bharo(c, tukda=20000) -> int:
    aakhri = kul = 0
    while True:
        m, n = c.execute("""
          WITH t AS (SELECT id FROM bills WHERE id > %s
                     ORDER BY id LIMIT %s),
          u AS (UPDATE bills b SET paise = b.rs * 100 FROM t
                WHERE b.id = t.id AND b.paise IS NULL RETURNING 1)
          SELECT (SELECT max(id) FROM t), (SELECT count(*) FROM u)""",
                         (aakhri, tukda)).fetchone()
        if m is None:
            return kul
        aakhri, kul = m, kul + n

def pakka(c):
    hai = c.execute("SELECT 1 FROM pg_constraint WHERE conname = %s",
                    ("paise_hai",)).fetchone()
    if not hai:
        c.execute("ALTER TABLE bills ADD CONSTRAINT paise_hai "
                  "NOT NULL paise NOT VALID")
    c.execute("ALTER TABLE bills VALIDATE CONSTRAINT paise_hai")

def pehra(c):
    kahan = "(SELECT nullif(current_setting('app.dukaan', true), '')::int)"
    for t in ("bills", "grahak"):
        c.execute(f"ALTER TABLE {t} ENABLE ROW LEVEL SECURITY")
        c.execute(f"DROP POLICY IF EXISTS apni ON {t}")
        c.execute(f"CREATE POLICY apni ON {t} "
                  f"USING (dukaan_id = {kahan}) "
                  f"WITH CHECK (dukaan_id = {kahan})")
    c.execute("DO $$ BEGIN CREATE ROLE dukaan_web7 LOGIN; "
              "EXCEPTION WHEN duplicate_object THEN NULL; END $$")
    c.execute("GRANT SELECT, INSERT, UPDATE ON bills TO dukaan_web7")
    c.execute("GRANT SELECT ON grahak TO dukaan_web7")

def sab(url: str) -> int:
    with psycopg.connect(url, autocommit=True) as c:
        badhao(c)
        n = bharo(c)
        pakka(c)
        pehra(c)
        return n
```
```python file=dukaan.py
import json, random, time
import psycopg, redis
from psycopg.conninfo import make_conninfo
from psycopg_pool import ConnectionPool

class Dukaan:
    """Ek dukaan ki saari baat. Dukaan ka number har transaction mein."""
    def __init__(self, pool: ConnectionPool, r: redis.Redis, id: int):
        self.pool, self.r, self.id, self.mehnga = pool, r, id, 0

    def _q(self, sql: str, args=()):
        with self.pool.connection() as c:
            c.execute("SELECT set_config('app.dukaan', %s, true)",
                      (str(self.id),))
            cur = c.execute(sql, args)
            return cur.fetchall() if cur.description else cur.rowcount

    def panna(self, baad=None, n=20):
        """(rows, agla cursor). Cursor = aakhri row ka (kab, id)."""
        shart, args = ("AND (kab, id) < (%s, %s)", [*baad]) if baad \
            else ("", [])
        rows = self._q(f"""SELECT kab, id, paise FROM bills
            WHERE dukaan_id = %s {shart}
            ORDER BY kab DESC, id DESC LIMIT %s""", [self.id, *args, n])
        return rows, (rows[-1][:2] if len(rows) == n else None)

    def top(self) -> list:
        key = f"top:v1:{self.id}"
        for _ in range(100):
            if (x := self.r.get(key)) is not None:
                return json.loads(x)
            if self.r.set(key + ":taala", "1", nx=True, ex=5):
                try:
                    self.mehnga += 1
                    rows = self._q("""
                      SELECT g.naam, sum(b.paise)::bigint / 100
                      FROM bills b JOIN grahak g ON g.id = b.grahak_id
                      WHERE b.dukaan_id = %s
                      GROUP BY g.id ORDER BY 2 DESC, g.id LIMIT 3""",
                                   (self.id,))
                    self.r.set(key, json.dumps(rows),
                               ex=300 + random.randint(0, 30))
                finally:
                    self.r.delete(key + ":taala")
                return [list(x) for x in rows]
            time.sleep(0.02)
        raise TimeoutError("top nahi bana")

    def naya_bill(self, grahak_id: int, paise: int) -> int:
        id = self._q("""INSERT INTO bills
            (dukaan_id, grahak_id, rs, paise, haal, kab)
            VALUES (%s, %s, 0, %s, 'diya', '2027-05-01') RETURNING id""",
                     (self.id, grahak_id, paise))[0][0]
        self.r.delete(f"top:v1:{self.id}")      # COMMIT ke baad
        return id

def web_pool(url: str) -> ConnectionPool:
    return ConnectionPool(make_conninfo(url, user="dukaan_web7"),
                          min_size=1, max_size=5, open=True)
```
```python
import os
from concurrent.futures import ThreadPoolExecutor
import psycopg, redis
import migrate
from dukaan import Dukaan, web_pool
from seed import URL, seed
from tezi import DHEEMI, naapo, tez_karo

seed()
with psycopg.connect(URL, autocommit=True) as c:
    pehle = {k: naapo(c, q) for k, q in DHEEMI.items()}
    tez_karo(c)
    print("PADHI GAYI ROWS       pehle    baad")
    for k, q in DHEEMI.items():
        print(f"{k:22}{pehle[k]:6} {naapo(c, q):7}")

print("Migration:", migrate.sab(URL), "bhari, dobara:", migrate.sab(URL))

r = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
with web_pool(URL) as pool:
    d = Dukaan(pool, r, 7)
    p1, cursor = d.panna()
    p2, _ = d.panna(cursor)
    print("Do panne:", len(p1) + len(p2), "bill, takraye:",
          len({x[1] for x in p1} & {x[1] for x in p2}))
    with ThreadPoolExecutor(10) as ex:
        jawab = list(ex.map(lambda _: d.top(), range(10)))
    print("Top 3 ke liye 10 log, mehngi query:", d.mehnga)
    print("Sabse upar:", jawab[0][0])
    d.naya_bill(6, 9_999_900)
    print("Naye bill ke baad:", d.top()[0])
    gino = "SELECT count(*) FROM bills"
    with pool.connection() as c:                # dukaan batayi hi nahi
        khaali = c.execute(gino).fetchone()[0]
    print("Dukaan 7 ko dikhe:", d._q(gino)[0][0],
          "| bina dukaan bataye:", khaali)
```
```python pytest
import os
import psycopg, pytest, redis
import migrate
from dukaan import Dukaan, web_pool
from seed import URL

@pytest.fixture(scope="module")
def pool():
    with web_pool(URL) as p:
        yield p

@pytest.fixture
def d1(pool):
    r = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
    return Dukaan(pool, r, 1)

def test_sirf_apni_dukaan(d1):
    assert d1._q("SELECT DISTINCT dukaan_id FROM bills") == [(1,)]
    assert d1._q("SELECT * FROM bills WHERE dukaan_id = 2") == []

def test_doosre_ka_badal_na_sake(d1):
    assert d1._q("UPDATE bills SET paise = 0 WHERE dukaan_id = 2") == 0

def test_doosre_ke_naam_se_likh_na_sake(d1):
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        d1._q("INSERT INTO bills (dukaan_id, grahak_id, rs, haal, kab) "
              "VALUES (2, 1, 5, 'diya', '2027-01-01')")

def test_purana_code_bhi_chale(d1):
    q = "INSERT INTO bills (dukaan_id, grahak_id, rs, haal, kab) " \
        "VALUES (1, 20, 12, 'diya', '2027-01-01') RETURNING paise"
    assert d1._q(q) == [(1200,)]

def test_migration_dobara():
    assert migrate.sab(URL) == 0

def test_saare_panne_milakar_sab(d1):
    ids, cursor = [], None
    while True:
        rows, cursor = d1.panna(cursor, 500)
        ids += [r[1] for r in rows]
        if cursor is None:
            break
    assert len(ids) == len(set(ids)) \
        == d1._q("SELECT count(*) FROM bills")[0][0]
```
- `naapo` seconds nahi, rows ginta hai. Seconds har computer par alag aate hain, rows nahi. Isliye ise test mein bhi daal sakte ho.
- `test_purana_code_bhi_chale` sabse kaam ka hai: purana server sirf `rs` likhta hai, trigger `paise` bharta hai.
- `web_pool` alag role se judta hai, isliye RLS lagta hai. Maalik wale `URL` par RLS nahi lagta, wahan sirf seed aur migration chalti hai.
- Asli server par role ka password hoga aur `sslmode=require`. Yahan test server bina password ka hai.
- `rs` abhi hataya nahi: woh agle deploy ka kaam hai, jab saare server naya code chala rahe hon.
