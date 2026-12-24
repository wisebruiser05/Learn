# Part 4: PostgreSQL ka Dum

## 18. Index: kitaab ke peeche ki suchi

### Kahani
500 page ki kitaab mein "hathi" dhoondho. Ek-ek page palto? Ya peeche ki **suchi** dekho: "hathi: page 212". Index wahi suchi hai.

### Matlab kya hai
- **B-tree** (default) = kram wali suchi. `=`, `<`, `BETWEEN`, `ORDER BY`, `LIKE 'abc%'`.
- **Kai column**: `(sheher, umar)` = pehle sheher, uske andar umar. **Baayein se** kaam aati hai.
- **Partial**: `WHERE haal='naya'` = sirf zaroori rows. **Expression**: `(lower(email))`.
- **GIN** = ek cheez mein kai cheezein (JSON, text search, array).
- `PRIMARY KEY` aur `UNIQUE` ka index khud banta hai.

### Code
```sql
CREATE TABLE log (id int PRIMARY KEY, user_id int, haal text, rs int);
INSERT INTO log
  SELECT n, n % 5000, CASE WHEN n % 1000 = 0 THEN 'fail' ELSE 'ok' END, n % 97
  FROM generate_series(1, 200000) n;
VACUUM ANALYZE log;

EXPLAIN (COSTS OFF) SELECT * FROM log WHERE user_id = 42;
CREATE INDEX log_user ON log (user_id, rs);
EXPLAIN (COSTS OFF) SELECT * FROM log WHERE user_id = 42;
EXPLAIN (COSTS OFF) SELECT rs FROM log WHERE user_id = 42 ORDER BY rs;

CREATE INDEX log_fail ON log (id) WHERE haal = 'fail';
SELECT indexrelid::regclass AS index,
       pg_size_pretty(pg_relation_size(indexrelid)) AS size
FROM pg_index WHERE indrelid = 'log'::regclass ORDER BY 1;
```

### Line by line
- `VACUUM ANALYZE` = safai karo aur munshi ko naye data ki khabar do.
- Pehle `Seq Scan` = har page palta. Baad mein index.
- Teesra: `Index Only Scan` = jawab suchi mein hi mil gaya, kitaab kholi hi nahi. Kram bhi pehle se tha.
- Partial index kitna chhota!

### Galti mat karna
Har column par index mat lagao. Har INSERT ko **saari suchiyan** bhi badalni padti hain. Aur `WHERE lower(email) = ...` mein `email` ka index kaam nahi aata, `lower(email)` ka banao. Chalti app mein `CREATE INDEX CONCURRENTLY`, warna likhna ruk jayega.

### Yaad rakho
Dhoondhte, jodte, sort karte column par index. Baaki par nahi.

### Practice
Q18.1 `(a, b)` index: `WHERE a=1`, `WHERE b=1`, `WHERE a=1 AND b=2`, `ORDER BY a, b`: kaunse mein kaam?
Q18.2 `lower(email)` wala index banao aur EXPLAIN se saabit karo.
Q18.3 `(user_id) INCLUDE (haal)` kya deta hai?
Q18.4 Boolean column par index kab bekaar, kab kaam ka?
Q18.5 Jo index kabhi use nahi hua, kaise dhoondhoge?

## 19. EXPLAIN: munshi ka plan

### Kahani
Munshi se poocho "kaam **kaise** karoge?" Woh plan dikhata hai. Plan padhna aa gaya to dheemi query ka raaz khul gaya.

### Matlab kya hai
- `EXPLAIN` = sirf plan. **`EXPLAIN ANALYZE`** = sach mein chala kar, asli ginti ke saath.
- **Andar se bahar** padho.
- Scan: `Seq` (sab), `Index`, `Bitmap` (beech ka).
- Join: `Nested Loop` (kam rows), `Hash Join` (zyada rows), `Merge Join` (dono kram mein).
- Andaaza (`rows=`) aur asli (`actual rows=`) mein bahut farak = `ANALYZE` chalao.

### Code
```sql
CREATE TABLE users (id int PRIMARY KEY, naam text);
CREATE TABLE post (id int PRIMARY KEY, user_id int, likes int);
INSERT INTO users SELECT n, 'user' || n FROM generate_series(1, 2000) n;
INSERT INTO post
  SELECT n, n % 2000 + 1, n % 50 FROM generate_series(1, 60000) n;
ANALYZE users, post;

EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF, BUFFERS OFF)
SELECT u.naam, count(*) FROM users u JOIN post p ON p.user_id = u.id
WHERE u.id <= 3 GROUP BY u.id;

CREATE INDEX ON post (user_id);

EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF, BUFFERS OFF)
SELECT u.naam, count(*) FROM users u JOIN post p ON p.user_id = u.id
WHERE u.id <= 3 GROUP BY u.id;
```

### Line by line
- Pehle: 60000 post padhe, sirf 90 kaam ke. Baad mein: index se seedhe 90.
- `loops=3` = yeh kadam 3 baar chala. Asli kaam = rows x loops.

### Galti mat karna
`EXPLAIN ANALYZE DELETE ...` **sach mein delete** karta hai! `BEGIN` ... `ROLLBACK` ke beech chalao. Aur 100 row ki test table par plan alag hoga, asli jaisa data chahiye.

### Yaad rakho
Andaaza nahi, EXPLAIN ANALYZE.

### Practice
Q19.1 5 row ki table par index hote hue bhi Seq Scan kyun?
Q19.2 `OFFSET 50000 LIMIT 10` dheema kyun? Keyset pagination se theek karo.
Q19.3 `WHERE extract(year FROM kab) = 2027` index nahi leta. Badlo.
Q19.4 N+1 kya hai? SQL se kaise theek?
Q19.5 Sabse dheemi queries kaise dhoondhoge? (`pg_stat_statements`)

## 20. JSONB: dheeli-dhaali jeb

### Kahani
Bag mein har cheez ka khaana hai. Par ek **dheeli jeb** bhi chahiye: kabhi ticket, kabhi toffee. `jsonb` column wahi jeb hai.

### Matlab kya hai
- `->` = JSON nikaalo, `->>` = **text** nikaalo.
- `@>` = "yeh andar hai kya?" GIN index se tez.
- `jsonb_set`, `||` = badlo. `jsonb_array_elements` = list ko rows banao.
- `jsonb_build_object`, `jsonb_agg` = rows se JSON banao.

### Code
```sql
CREATE TABLE phone (id int PRIMARY KEY, naam text, extra jsonb NOT NULL);
INSERT INTO phone VALUES
  (1, 'A1', '{"rang": "laal", "ram": 8, "tags": ["5g", "naya"]}'),
  (2, 'B2', '{"rang": "neela", "ram": 12, "sim": {"kitne": 2}}');
CREATE INDEX ON phone USING gin (extra);

SELECT naam, extra->>'rang' AS rang, (extra->>'ram')::int + 1 AS ram1,
       extra->'sim'->>'kitne' AS sim FROM phone;
SELECT naam FROM phone WHERE extra @> '{"tags": ["5g"]}';
UPDATE phone SET extra = extra || '{"ram": 16}' WHERE id = 1
RETURNING extra->'ram' AS ram;

SELECT jsonb_agg(jsonb_build_object('naam', naam, 'rang', extra->'rang')
                 ORDER BY id)
FROM phone;
```

### Line by line
- `(…)::int` zaroori: `->>` hamesha text deta hai.
- Aakhri query seedha API ka jawab bana deti hai.

### Galti mat karna
Sab kuch JSONB mein mat daalo. Jo har row mein hai aur jisse dhoondhte ho, woh **asli column** banao: guard, foreign key, tezi sab milegi.

### Yaad rakho
Pakka data column mein, badalta data JSONB mein.

### Practice
Q20.1 `extra` se `rang` key hatao, aur `ram` 10 se zyada wale dhoondho.
Q20.2 Tags ko rows mein kholo aur har tag gino.
Q20.3 Grahak ke saath uske orders ki JSON list, ek hi query.
Q20.4 `json` aur `jsonb`: farak.
Q20.5 CHECK se pakka karo ki `extra` mein `rang` hamesha ho.

## 21. Full-text Search

### Kahani
Library mein "running" dhoondha to "run" aur "runs" wali kitaab bhi milni chahiye, aur sabse **matlab ki** pehle. `LIKE '%run%'` yeh nahi kar sakta.

### Matlab kya hai
- `to_tsvector('english', text)` = shabdon ki jad (stem) ki suchi. "the", "is" hata diye.
- `websearch_to_tsquery` = Google jaisi query: `"exact" or -nahi`.
- `@@` = milta hai? `ts_rank` = kitna? GIN index se tez.
- **`pg_trgm`** = spelling galti wali dhoondh (`similarity`). Hinglish naam ke liye badhiya.

### Code
```sql
CREATE EXTENSION pg_trgm;
CREATE TABLE lekh (
  id int PRIMARY KEY, naam text, body text,
  khoj tsvector GENERATED ALWAYS AS (
    setweight(to_tsvector('english', naam), 'A') ||
    setweight(to_tsvector('english', body), 'B')) STORED);
CREATE INDEX ON lekh USING gin (khoj);
INSERT INTO lekh (id, naam, body) VALUES
  (1, 'Running shoes', 'Best shoes for runners.'),
  (2, 'Cooking rice', 'Never run out of rice.'),
  (3, 'Sleep well', 'Rest is good.');

SELECT to_tsvector('english', 'The runners are running');
SELECT naam, round(ts_rank(khoj, q)::numeric, 3) AS rank
FROM lekh, websearch_to_tsquery('english', 'run') q
WHERE khoj @@ q ORDER BY rank DESC;

SELECT n, round(similarity(n, 'samosaa')::numeric, 2) AS s
FROM unnest(ARRAY['samosa', 'dosa', 'chai']) n
WHERE n % 'samosaa' ORDER BY s DESC;
```

### Line by line
- `running` ki jad `run` bani, `runners` ki `runner`.
- Title ka vazan `A` (zyada), body ka `B`. Isliye 1 pehle.
- `%` = kaafi milta-julta. `samosaa` galat likha phir bhi mila.

### Galti mat karna
Hindi ya Hinglish ke liye `'english'` ki jad galat hogi. `'simple'` lo. Bahut bade search (karodon, filters, autocomplete) ke liye Elasticsearch/OpenSearch, par pehle PostgreSQL se shuru karo.

### Yaad rakho
LIKE akshar dhoondhta hai, tsquery shabd, trigram galti.

### Practice
Q21.1 `"rice" or sleep` wali query.
Q21.2 `ts_headline` se mile shabd ko chamkao.
Q21.3 `LIKE '%abc%'` ko tez karne wala index?
Q21.4 Autocomplete: "sam" likhte hi "samosa". Do tareeke.

## 22. Functions aur Triggers

### Kahani
Darwaza khula → ghanti khud baji. **Trigger** = table badli → kaam khud hua. **Function** = database ke andar ka chhota program.

### Matlab kya hai
- SQL function = ek query ko naam. `plpgsql` = if, loop, variable ke saath.
- Trigger: `BEFORE` (badal do/roko) ya `AFTER` (log likho). `NEW` = nayi row, `OLD` = purani.

### Code
```sql
CREATE FUNCTION tax(rs numeric, dar numeric DEFAULT 18) RETURNS numeric
LANGUAGE sql IMMUTABLE AS $$ SELECT round(rs * dar / 100, 2) $$;
SELECT tax(250), tax(250, 5);

CREATE TABLE khaata (naam text PRIMARY KEY, rs int, badla timestamptz);
CREATE TABLE itihaas (naam text, pehle int, baad int);

CREATE FUNCTION khaata_badla() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.rs < 0 THEN
    RAISE EXCEPTION '% ke paas itne paise nahi', NEW.naam;
  END IF;
  NEW.badla := now();
  INSERT INTO itihaas VALUES (NEW.naam, OLD.rs, NEW.rs);
  RETURN NEW;
END $$;
CREATE TRIGGER t BEFORE UPDATE ON khaata
FOR EACH ROW EXECUTE FUNCTION khaata_badla();

INSERT INTO khaata VALUES ('Riya', 100);
UPDATE khaata SET rs = 70;
UPDATE khaata SET rs = 90;
SELECT * FROM itihaas;
```

```sql fail
UPDATE khaata SET rs = -5;
```

### Line by line
- `$$ ... $$` = function ka body, andar quote ki tension nahi.
- `IMMUTABLE` = same input, same jawab. Index mein bhi kaam aa sakta hai.
- `RETURN NEW` bhoole to row badlegi hi nahi!

### Galti mat karna
Triggers **chhupe** hote hain. Naya dost code padh kar hairan: "yeh kisne likha?" Sirf log, `updated_at`, milaan jaise kaam ke liye. Business niyam app mein.

### Yaad rakho
Trigger = khud bajne wali ghanti. Kam rakho.

### Practice
Q22.1 Function: umar se label (bachcha/teen/bada).
Q22.2 `badla` khud bharne wala trigger, kisi bhi table par chale.
Q22.3 Post ka `like_count` trigger se.
Q22.4 Function jo table lautaye: `sasti(max numeric)`.
Q22.5 `LISTEN/NOTIFY` kya hai? Kahan kaam aata hai?

## 23. Roles, Permissions aur Injection

### Kahani
Ghar ki chaabi: papa ke paas sab, mehmaan ke paas sirf drawing room. App ko **poori chaabi mat do**.

### Matlab kya hai
- `CREATE ROLE`, `GRANT SELECT ON ...`, `REVOKE`.
- **Row Level Security (RLS)** = "sirf apni rows dekho", database khud chhaantta hai.
- **SQL injection** = user ka text query ban gaya. Bachav: **parameters** (`%s`, `$1`), text kabhi mat jodo.

### Code
```sql fail
CREATE TABLE notes (id int PRIMARY KEY, kiska text, likha text);
INSERT INTO notes VALUES (1, 'riya', 'mera raaz'), (2, 'om', 'chai lao');
CREATE ROLE dukaan_app;
GRANT SELECT, INSERT ON notes TO dukaan_app;
ALTER TABLE notes ENABLE ROW LEVEL SECURITY;
CREATE POLICY apna ON notes USING (kiska = current_setting('app.kaun'));

SET ROLE dukaan_app;
SET app.kaun = 'om';
SELECT * FROM notes;
DELETE FROM notes;
INSERT INTO notes VALUES (3, 'riya', 'nakli');
RESET ROLE;
```

Injection, Python se:

```python
import os, psycopg

c = psycopg.connect(os.environ["DATABASE_URL"])
naam = "x' OR '1'='1"
bura = f"SELECT count(*) FROM notes WHERE kiska = '{naam}'"
print("jod kar:", c.execute(bura).fetchone())
print("parameter:", c.execute(
    "SELECT count(*) FROM notes WHERE kiska = %s", (naam,)).fetchone())
```

### Line by line
- Om ko sirf apni row. DELETE ki chaabi hi nahi thi. Riya ke naam se likhna policy ne roka.
- Jod kar: `OR '1'='1'` hamesha sach, sab rows khul gayi! Parameter mein woh bas ek ajeeb naam hai.

### Galti mat karna
App ko superuser (`postgres`) se mat jodo. Superuser aur table ka maalik RLS se **bach** jaate hain. Password code mein nahi, environment mein.

### Yaad rakho
Kam se kam chaabi. Hamesha parameter.

### Practice
Q23.1 Sirf padhne wala role `report` banao, saari tables ke liye.
Q23.2 Sirf kuch columns dikhane ki ijaazat (salary chhupao).
Q23.3 `ORDER BY` ka column user se aaye to parameter nahi chalta. Kya karoge?
Q23.4 RLS kahan kaam aata hai? Multi-tenant samjhao.
Q23.5 Password table mein kaise rakhoge?

## 24. Backup, Replication aur Partition

### Kahani
Homework ki copy kho gayi? Isliye **xerox** (backup). Ek munshi ke paas bheed? **Chela** rakho jo sirf padh kar bataye (replica). Register bahut mota? **Mahine ke hisaab se** alag register (partition).

### Matlab kya hai
- `pg_dump` = ek database ki copy. `pg_basebackup` + WAL = **kisi bhi pal** par wapas (PITR).
- **Replica** = likhna ek (primary) par, padhna kai par. Thodi der peeche ho sakta hai.
- **Partition** = badi table ke tukde, bahar se ek hi dikhti hai.
- `VACUUM` = purani rows ka kachra saaf. `autovacuum` khud karta hai, band mat karo.

### Code
```sh norun
pg_dump -Fc dukaan > dukaan.dump          # copy
createdb naya && pg_restore -d naya dukaan.dump
psql naya -c "SELECT count(*) FROM orders"   # jaancho!
```

```sql
CREATE TABLE log (kab date NOT NULL, kya text) PARTITION BY RANGE (kab);
CREATE TABLE log_jan PARTITION OF log
  FOR VALUES FROM ('2027-01-01') TO ('2027-02-01');
CREATE TABLE log_feb PARTITION OF log
  FOR VALUES FROM ('2027-02-01') TO ('2027-03-01');
INSERT INTO log VALUES ('2027-01-10', 'a'), ('2027-02-05', 'b');

SELECT tableoid::regclass AS kahan, * FROM log ORDER BY kab;
EXPLAIN (COSTS OFF) SELECT * FROM log WHERE kab = '2027-02-05';
DROP TABLE log_jan;
SELECT count(*) FROM log;
```

### Line by line
- EXPLAIN mein sirf `log_feb`: baaki register khole hi nahi.
- Purana mahina hatana = `DROP`, ek pal. Karodon rows ka DELETE ghanton leta.

### Galti mat karna
**Jo backup kabhi wapas laa kar nahi dekha, woh backup nahi.** Har mahine restore ka drill. Backup usi computer par mat rakho. Aur replica backup nahi hai: galti se DELETE kiya to replica par bhi turant!

### Yaad rakho
Backup → restore jaancho. Replica = padhne ke liye.

### Practice
Q24.1 Backup ka plan likho: kitni baar, kahan, kitne din, kaun jaanchega?
Q24.2 Kisi ne 3:05 par table udaa di. 3:04 par kaise wapas jaoge?
Q24.3 Replica se padha, abhi likha hua nahi dikha. Kyun? Kya karoge?
Q24.4 Partition kab? Kab zaroorat nahi?
Q24.5 Connection pool (PgBouncer) kyun chahiye?

## 25. pgvector: matlab se dhoondho

### Kahani
Library mein "udaas din ke liye kitaab" maanga. Kisi title mein yeh shabd nahi. Par librarian **matlab** samajhta hai. Embedding = har text ka matlab numbers mein (AI Agents book). `pgvector` = PostgreSQL mein woh numbers rakho aur **paas wale** dhoondho.

### Matlab kya hai
- `CREATE EXTENSION vector`, column `vector(3)` (asli mein 384, 1536...).
- `<=>` = cosine doori (chhota = paas). `<->` = seedhi doori. `<#>` = minus dot product.
- **HNSW** index = lagbhag sahi, bahut tez.
- Asli fayda: vector + `WHERE` + `JOIN` **ek hi jagah**.

### Code
```sql
CREATE EXTENSION vector;
CREATE TABLE kitaab (
  id int PRIMARY KEY, naam text, bhasha text, matlab vector(3));
-- nakli numbers: [khushi, udaasi, vigyan]
INSERT INTO kitaab VALUES
  (1, 'Hasi ke gubbare', 'hi', '[0.9, 0.1, 0.0]'),
  (2, 'Barish mein akela', 'hi', '[0.1, 0.9, 0.1]'),
  (3, 'Taaron ka vigyan', 'hi', '[0.3, 0.0, 0.9]'),
  (4, 'Lonely Cloud', 'en', '[0.0, 1.0, 0.0]');
CREATE INDEX ON kitaab USING hnsw (matlab vector_cosine_ops);

SELECT naam, round((matlab <=> '[0.1, 0.8, 0]')::numeric, 3) AS doori
FROM kitaab ORDER BY matlab <=> '[0.1, 0.8, 0]' LIMIT 2;

SELECT naam FROM kitaab WHERE bhasha = 'hi'
ORDER BY matlab <=> '[0.1, 0.8, 0]' LIMIT 1;
```

### Line by line
- "Udaas" jaise vector ke sabse paas dono udaas kitaabein.
- `ORDER BY ... <=> ... LIMIT`: index isi shakl par kaam karta hai.
- Hindi wali chahiye? Bas `WHERE`.

### Galti mat karna
Sawaal aur data **ek hi embedding model** se banne chahiye. Model badla to sab dobara. Aur sirf vector par mat raho: naam, number, code ke liye text search behtar. Dono milao (**hybrid**).

### Yaad rakho
`ORDER BY <=> LIMIT` = matlab ke sabse paas.

### Practice
Q25.1 Har kitaab ki sabse milti-julti doosri kitaab.
Q25.2 "Kam se kam itna paas" ki had lagao. Kyun zaroori?
Q25.3 Hybrid: text rank aur vector rank ko RRF se milao.
Q25.4 HNSW aur bina index: farak? `hnsw.ef_search` kya karta hai?
Q25.5 pgvector ya alag vector database?

## Revision Test 4

R4.1 `(sheher, umar)` index `WHERE umar = 10` mein kyun nahi?
R4.2 EXPLAIN aur EXPLAIN ANALYZE ka farak aur khatra.
R4.3 `->` aur `->>`?
R4.4 Injection se bachne ka ek hi pakka tareeka?
R4.5 Replica backup kyun nahi?
R4.6 `<=>` chhota matlab?

## Project 4: Recipe Search Engine

**Goal:** Recipes dhoondho: shabd se, spelling galti se, matlab se, aur filter se. Sab ek PostgreSQL mein.

`recipe(id, naam, steps, extra jsonb, matlab vector(3))`. `extra` mein `veg`, `minute`, `tags`. Vector haath se banao: `[teekha, meetha, thanda]`.

**Kaise dikhega:**

```text
 naam       | wajah
------------+---------
 Aam lassi  | dono
 Kulfi      | matlab
 Nimbu soda | shabd
```

(Khoj: "cool drink", matlab `[0, 0.6, 0.9]`)

**Niyam:**

- Ek function `khoj(shabd, vec, veg_only, max_minute)`.
- Shabd rank aur matlab rank **RRF** se jude.
- Har dhoondh ka index.
- EXPLAIN se dikhao index use ho sakta hai.

**Steps:**

1. Table, 6 recipe, indexes.
2. Text query. 3. Vector query.
4. Dono CTE mein, `FULL JOIN`, phir jod.
5. Filter.

**Extra challenge:** Kuch na mile to trigram se "kya aapka matlab ... tha?"
