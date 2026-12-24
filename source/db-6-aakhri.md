# Part 6: Asli Duniya

## 33. App se Database: Python

### Kahani
Ab tak tum khud munshi se baat kar rahe the. Ab **app** karegi. Har baar naya phone lagana dheema hai, isliye 10 phone **pehle se lage** rakho: **connection pool**.

### Matlab kya hai
- `psycopg` = PostgreSQL ke liye, `pymongo` = MongoDB ke liye.
- `with pool.connection() as c:` = ek transaction. Theek nikla to COMMIT, error par ROLLBACK.
- `%s` = parameter. Kabhi f-string nahi.
- **ORM** (SQLAlchemy) = Python class se query. Achha, par SQL aana phir bhi zaroori.
- `pip install "psycopg[binary,pool]" pymongo`

### Code
```python
import os
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

pool = ConnectionPool(os.environ["DATABASE_URL"], min_size=1, max_size=5,
                      kwargs={"row_factory": dict_row}, open=True)

with pool.connection() as c:
    c.execute("CREATE TABLE khaata (naam text PRIMARY KEY, "
              "rs int CHECK (rs >= 0))")
    with c.cursor() as cur:
        cur.executemany("INSERT INTO khaata VALUES (%s, %s)",
                        [("Riya", 150), ("Om", 0)])

def bhejo(se, ko, rs):
    try:
        with pool.connection() as c:
            c.execute("UPDATE khaata SET rs = rs + %s "
                      "WHERE naam = %s", (rs, ko))
            c.execute("UPDATE khaata SET rs = rs - %s "
                      "WHERE naam = %s", (rs, se))
        return "gaya"
    except Exception as e:
        return type(e).__name__

print(bhejo("Riya", "Om", 100), bhejo("Riya", "Om", 100))
with pool.connection() as c:
    print(c.execute("SELECT * FROM khaata ORDER BY naam").fetchall())
pool.close()
```

MongoDB:

```python
import os
from pymongo import MongoClient, ReturnDocument

db = MongoClient(os.environ["MONGO_URL"]).get_default_database()
db.ginti.create_index("naam", unique=True)
for _ in range(3):
    d = db.ginti.find_one_and_update(
        {"naam": "chai"}, {"$inc": {"n": 1}},
        upsert=True, return_document=ReturnDocument.AFTER)
print(d["naam"], d["n"])
```

### Line by line
- `dict_row` = row ko dictionary banao, `r["rs"]` likh sako.
- Doosra `bhejo` CHECK se ruka, Om ka +100 bhi wapas.
- `DATABASE_URL` environment se: `postgresql://user:password@host:5432/dukaan`.

### Galti mat karna
`MongoClient()` ya pool har request mein mat banao, **poori app mein ek**. Aur connection wapas dena bhoole to pool khaali, app atak jayegi. `with` hamesha.

### Yaad rakho
Ek pool, `with`, parameters.

### Practice
Q33.1 Hazaar rows sabse tez kaise daaloge? `executemany` aur `COPY`.
Q33.2 `c.execute(...)` se ek hi row lo, na mile to None sambhalo.
Q33.3 Serialization error par 3 baar retry karne wala function.
Q33.4 Bahut badi table ko thoda-thoda padho (server-side cursor).
Q33.5 Pool ka size 100 kyun nahi?

## 34. Kaunsa Database?

### Kahani
Scooter, truck, naav. Sabse achha kaunsa? **Kahan jaana hai?**

### Matlab kya hai

| Zaroorat | Pehla socho |
|---|---|
| paisa, rishte, reports | PostgreSQL |
| har document alag shakl, saath padhna | MongoDB |
| cache, session, ginti, had | Redis / Valkey |
| phone app, chhota tool | SQLite |
| bhaari analytics | ClickHouse, DuckDB, BigQuery |
| bada search | OpenSearch / Elasticsearch |

**Samajh na aaye to PostgreSQL.** JSONB, search, vector, queue sab ek mein.

**MySQL mein kya alag?**

| PostgreSQL | MySQL |
|---|---|
| `"column"` | `` `column` `` |
| `GENERATED ... AS IDENTITY` | `AUTO_INCREMENT` |
| `ON CONFLICT DO UPDATE` | `ON DUPLICATE KEY UPDATE` |
| `RETURNING` | nahi hai, `LAST_INSERT_ID()` |
| `ILIKE` | `LIKE` aksar pehle se chhota-bada nahi dekhta |
| `a \|\| b` | `CONCAT(a, b)` |
| `string_agg` | `GROUP_CONCAT` |
| `FULL JOIN` | nahi hai, do JOIN ka `UNION` |
| `jsonb` + GIN | `JSON` + generated column index |
| default READ COMMITTED | default REPEATABLE READ |

### Code
SQLite Python ke andar hi hai, kuch install nahi:

```python
import sqlite3

c = sqlite3.connect(":memory:")
c.execute("CREATE TABLE t (naam TEXT PRIMARY KEY, n INT) STRICT")
for x in ["chai", "pen", "chai"]:
    c.execute("INSERT INTO t VALUES (?, 1) "
              "ON CONFLICT (naam) DO UPDATE SET n = n + 1", (x,))
print(c.execute("SELECT * FROM t ORDER BY naam").fetchall())
```

### Line by line
- Wahi SQL! `%s` ki jagah `?`.
- `STRICT` = types sach mein maano (SQLite aam taur par dheela hai).

### Galti mat karna
"Bade log MongoDB/Cassandra use karte hain" sun kar mat chuno. 5 database = 5 backup, 5 security, 5 raat ki call. **Ek se shuru.**

### Yaad rakho
Sawaal pehle, database baad mein. Shak ho to PostgreSQL.

### Practice
Q34.1 Chuno aur wajah do: bank, chat app, cricket live score, school ERP, sensor data.
Q34.2 Redis cache ka saral tareeka (cache-aside) kadam mein likho.
Q34.3 Cache purana ho gaya, kaise sambhaloge?
Q34.4 Same dukaan ka data MongoDB mein kaise rakhte? Ek order likho.
Q34.5 PostgreSQL se MySQL jaana ho to kya tootega? 4 cheezein.

## Revision Test 6

R6.1 Pool kyun?
R6.2 f-string se query kyun nahi?
R6.3 SQL aur NoSQL: 3 asli farak.
R6.4 Nayi app, kuch pata nahi. Kaunsa database, kyun?
R6.5 Tumhari query dheemi hai. 5 kadam likho.
R6.6 Backup ke baare mein sabse zaroori ek baat.

## Project 6: Agent Memory Store

**Goal:** AI agent ki **yaaddasht** PostgreSQL mein: baatein, pakki baatein (facts), matlab se dhoondh, bhoolna, aur har user ka data alag.

**Kaise dikhega:**

```text
Yaad 1: naya
Yaad 2: naya
Yaad phir: pehle se tha, vazan badha
Riya: khana kya pasand? -> ['Riya ko samosa pasand hai']
Om:   khana kya pasand? -> []
Aakhri 2 baatein: ['Namaste Riya', 'Khana batao']
Bhoole: 1
```

**Niyam:**

- Tables: `baat` (messages) aur `yaad` (facts + vector + vazan + kab tak).
- Har query mein user, aur **RLS** se database bhi pakka kare. App ka role maalik na ho.
- Same fact dobara aaye to nayi row nahi, vazan badhe.
- Dhoondh: paas + zyada vazan pehle, bahut door wala nahi.
- `bhoolo()` = jinka waqt khatam, unhe hatao.

**Steps:**

1. Schema, index, RLS.
2. Nakli embedding: kuch shabdon ki ginti (asli mein embedding model).
3. `Yaaddasht` class: `kaho`, `aakhri`, `yaad_rakho`, `dhoondo`, `bhoolo`.
4. Do user se jaancho.

**Extra challenge:** Wahi store MongoDB mein socho: kaunsi collection, kaunse index, "bhoolo" kaise khud hoga?
