### Q33.1
```python
import os, psycopg

with psycopg.connect(os.environ["DATABASE_URL"]) as c:
    c.execute("CREATE TABLE t (n int, s text)")
    with c.cursor().copy("COPY t FROM STDIN") as copy:
        for n in range(1000):
            copy.write_row((n, f"row {n}"))
    print(c.execute("SELECT count(*) FROM t").fetchone()[0])
```
Kuch sau tak `executemany`. Hazaaron se `COPY` kaafi tez.
### Q33.2
```python
import os, psycopg

with psycopg.connect(os.environ["DATABASE_URL"]) as c:
    r = c.execute("SELECT 1 WHERE false").fetchone()
    print("nahi mila" if r is None else r[0])
```
### Q33.3
```python
import psycopg

def retry(kaam, n=3):
    for i in range(1, n + 1):
        try:
            return kaam(i)
        except (psycopg.errors.SerializationFailure,
                psycopg.errors.DeadlockDetected):
            if i == n:
                raise

def nakli(i):
    if i < 3:
        raise psycopg.errors.SerializationFailure
    return f"koshish {i} mein hua"

print(retry(nakli))
```
**Poori** transaction dobara chalao, sirf aakhri query nahi. Beech mein thoda ruko bhi.
### Q33.4
```python
import os, psycopg

with psycopg.connect(os.environ["DATABASE_URL"]) as c:
    with c.cursor(name="bada") as cur:
        cur.itersize = 1000
        cur.execute("SELECT generate_series(1, 5000)")
        print(sum(r[0] for r in cur))
```
Naam wala cursor = server par rukta hai, 1000-1000 aata hai. RAM bachti hai.
### Q33.5
Har connection server ki RAM leta hai aur CPU 8 hi hain. 10 app server x 100 = 1000 connection, sab dheeme. Chhota pool, thoda intezaar aksar **tez** hota hai.
### Q34.1
Bank: PostgreSQL (transaction). Chat: PostgreSQL ya MongoDB (chat_id par). Live score: Redis + peeche PostgreSQL. ERP: PostgreSQL (rishte, reports). Sensor: partition wala PostgreSQL/TimescaleDB, bahut bada to ClickHouse.
### Q34.2
1. Redis mein dekho. 2. Mila to wahi do. 3. Nahi mila to database se laao. 4. Redis mein TTL ke saath rakho. 5. Data badla to key **mita** do.
### Q34.3
TTL chhota rakho, likhte hi key mitao, aur paise jaisi cheez cache se mat dikhao. Hazaar log ek saath khaali cache par aayein to ek hi laaye, baaki rukein.
### Q34.4
`{ _id: 101, grahak: { id: 1, naam: "Riya" }, kab: ISODate(...), items: [{ saaman_id: 1, naam: "pen", rs: 10, kitne: 5 }], kul: 50 }`. Ek order = ek document, bill turant.
### Q34.5
`RETURNING`, `ON CONFLICT`, `FULL JOIN`, JSONB operators aur GIN index. (Aur `text` par index ki lambai, `boolean` = `tinyint`.)
### R6.1
Connection banana mehnga hai, aur server par ginti ki had hai.
### R6.2
Injection. User ka text query ban jaata hai.
### R6.3
Shakl pehle tay / document apni; JOIN se jodna / saath mein rakhna; aam taur par ek badi machine + replica / sharding andar hi. Transaction ab dono mein hai.
### R6.4
PostgreSQL: rishte, guard, JSONB, search, vector sab hai, aur badalna sabse kam padega.
### R6.5
1. `EXPLAIN ANALYZE`. 2. Seq Scan jahan kam rows chahiye? Index. 3. Andaaza galat? `ANALYZE`. 4. N+1 ya bekaar columns? Query theek. 5. Phir naapo. Tab bhi nahi to cache ya replica.
### R6.6
Restore karke dekho.
### P6
```python file=yaaddasht.py
import re
import psycopg
from psycopg_pool import ConnectionPool

SCHEMA = """
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE baat (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id text NOT NULL, kaun text NOT NULL CHECK (kaun IN ('user', 'agent')),
  text text NOT NULL, kab timestamptz NOT NULL DEFAULT now());
CREATE INDEX ON baat (user_id, id DESC);
CREATE TABLE yaad (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id text NOT NULL, fact text NOT NULL, matlab vector(4) NOT NULL,
  vazan int NOT NULL DEFAULT 1, kab_tak timestamptz,
  UNIQUE (user_id, fact));
CREATE INDEX ON yaad USING hnsw (matlab vector_cosine_ops);
CREATE INDEX ON yaad (kab_tak) WHERE kab_tak IS NOT NULL;

ALTER TABLE baat ENABLE ROW LEVEL SECURITY;
ALTER TABLE yaad ENABLE ROW LEVEL SECURITY;
CREATE POLICY apni ON baat USING (user_id = current_setting('app.kaun', true));
CREATE POLICY apni ON yaad USING (user_id = current_setting('app.kaun', true));
CREATE ROLE agent_app LOGIN;
GRANT SELECT, INSERT, UPDATE, DELETE ON baat, yaad TO agent_app;
"""

VISHAY = ["khana samosa chai pasand", "chess khel cricket",
          "school exam teacher", "sheher ghar pune"]

def embed(text):
    """NAKLI embedding: har vishay ke kitne shabd. Asli mein model lagao."""
    w = set(re.findall(r"\w+", text.lower()))
    return str([len(w & set(v.split())) + 0.01 for v in VISHAY])

class Yaaddasht:
    def __init__(self, url):
        self.pool = ConnectionPool(url, min_size=1, max_size=5, open=True)

    def _q(self, user, sql, *args):
        with self.pool.connection() as c:
            # sirf isi transaction ke liye: pool ka agla user na bane
            c.execute("SELECT set_config('app.kaun', %s, true)", (user,))
            cur = c.execute(sql, args)
            return cur.fetchall() if cur.description else cur.rowcount

    def kaho(self, user, kaun, text):
        self._q(user, "INSERT INTO baat (user_id, kaun, text) "
                      "VALUES (%s, %s, %s)", user, kaun, text)

    def aakhri(self, user, n):
        r = self._q(user, "SELECT text FROM baat ORDER BY id DESC LIMIT %s", n)
        return [x[0] for x in reversed(r)]

    def yaad_rakho(self, user, fact, din=None):
        r = self._q(user, """
            INSERT INTO yaad (user_id, fact, matlab, kab_tak)
            VALUES (%s, %s, %s, now() + %s * interval '1 day')
            ON CONFLICT (user_id, fact) DO UPDATE SET vazan = yaad.vazan + 1
            RETURNING vazan""", user, fact, embed(fact), din)
        return "naya" if r[0][0] == 1 else "pehle se tha, vazan badha"

    def dhoondo(self, user, sawaal, n=3, had=0.5):
        r = self._q(user, """
            WITH paas AS (
              SELECT fact, vazan, matlab <=> %s::vector AS doori FROM yaad
              WHERE kab_tak IS NULL OR kab_tak > now()
              ORDER BY doori LIMIT 20)
            SELECT fact FROM paas WHERE doori < %s
            ORDER BY doori - 0.02 * ln(vazan) LIMIT %s""",
            embed(sawaal), had, n)
        return [x[0] for x in r]

    def bhoolo(self, user):
        return self._q(user, "DELETE FROM yaad WHERE kab_tak <= now()")
```
```python
import os, psycopg
from yaaddasht import SCHEMA, Yaaddasht

URL = os.environ["DATABASE_URL"]
with psycopg.connect(URL) as c:                 # maalik: sirf schema banaye
    c.execute(SCHEMA)
y = Yaaddasht(URL.replace("riya@", "agent_app@"))    # app: chhoti chaabi

print("Yaad 1:", y.yaad_rakho("riya", "Riya ko samosa pasand hai"))
print("Yaad 2:", y.yaad_rakho("riya", "Kal school mein exam hai", din=0))
print("Yaad phir:", y.yaad_rakho("riya", "Riya ko samosa pasand hai"))
print("Riya: khana kya pasand? ->", y.dhoondo("riya", "khana kya pasand?"))
print("Om:   khana kya pasand? ->", y.dhoondo("om", "khana kya pasand?"))
for kaun, t in [("user", "Hello"), ("agent", "Namaste Riya"),
                ("user", "Khana batao")]:
    y.kaho("riya", kaun, t)
print("Aakhri 2 baatein:", y.aakhri("riya", 2))
print("Bhoole:", y.bhoolo("riya"))
try:
    y._q("om", "INSERT INTO baat (user_id, kaun, text) "
               "VALUES ('riya', 'user', 'nakli')")
except psycopg.errors.InsufficientPrivilege as e:
    print("RLS:", str(e).split("\n")[0])
y.pool.close()
```
- `dhoondo` mein `WHERE user_id` likha hi nahi, phir bhi Om ko kuch nahi mila: RLS.
- `set_config(..., true)` = sirf is transaction tak. `false` hota to pool ka agla user galat naam pehen leta!

**Extra (MongoDB):** `baat` alag collection, index `{ user_id: 1, _id: -1 }`. `yaad` par unique `{ user_id: 1, fact: 1 }`, aur `kab_tak` par **TTL index** (`expireAfterSeconds: 0`): bhoolna khud hoga. Vector search MongoDB ke Vector Search feature se. RLS nahi hai, isliye har query mein `user_id` app ki zimmedari.
