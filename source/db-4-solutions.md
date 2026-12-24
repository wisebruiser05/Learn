### Q18.1
`a=1`: haan. `b=1`: nahi (ya bahut kam faayda). Dono: haan, sabse achha. `ORDER BY a, b`: haan, kram pehle se. Phone book socho: surname se dhoondh sakte ho, sirf pehle naam se nahi.
### Q18.2
```sql
CREATE TABLE u (id int, email text);
INSERT INTO u SELECT n, 'User' || n || '@x.in' FROM generate_series(1, 20000) n;
CREATE INDEX u_email ON u (lower(email));
ANALYZE u;
EXPLAIN (COSTS OFF) SELECT * FROM u WHERE lower(email) = 'user7@x.in';
```
### Q18.3
`haal` suchi ke saath chipak jaata hai (dhoondhne ke liye nahi, dikhane ke liye). `SELECT haal WHERE user_id=..` ko table kholni hi nahi padti: index only scan.
### Q18.4
Aadhe true aadhe false: bekaar, waise bhi aadhi table padhni hai. 1% hi true: partial index `WHERE flag` badhiya.
### Q18.5
```sql
CREATE TABLE t (id int PRIMARY KEY, a int);
CREATE INDEX bekaar ON t (a);
SELECT indexrelname, idx_scan FROM pg_stat_user_indexes
WHERE idx_scan = 0 ORDER BY 1;
```
Hatane se pehle: UNIQUE wale niyam bhi hain, aur replica par alag ginti hoti hai.
### Q19.1
5 row ek hi page mein hain. Suchi khol kar phir page kholna = do kaam. Seedha padhna sasta.
### Q19.2
50000 rows ginna aur phenkna padta hai. Keyset: "pichhli aakhri id ke baad wali do".
```sql
CREATE TABLE p (id int PRIMARY KEY);
INSERT INTO p SELECT generate_series(1, 60000);
ANALYZE p;
EXPLAIN (COSTS OFF) SELECT * FROM p WHERE id > 50000 ORDER BY id LIMIT 10;
SELECT min(id) FROM (SELECT * FROM p WHERE id > 50000 ORDER BY id LIMIT 10) t;
```
Kami: "page 57 par jao" nahi hota, sirf agla-pichhla.
### Q19.3
`WHERE kab >= '2027-01-01' AND kab < '2028-01-01'`. Column akela rahe, hisaab doosri taraf.
### Q19.4
100 post laaye (1 query), phir har post ke user ke liye alag query (100). Ek JOIN ya `WHERE id = ANY(...)` se ek-do query.
### Q19.5
`pg_stat_statements` extension: har query kitni baar, kul kitna waqt. `ORDER BY total_exec_time DESC`. Ek baar ki dheemi se zyada, **hazaar baar** chalne wali thodi dheemi khatarnaak.
### Q20.1
```sql
CREATE TABLE phone (id int, extra jsonb);
INSERT INTO phone VALUES (1, '{"rang":"laal","ram":8}'), (2, '{"ram":12}');
UPDATE phone SET extra = extra - 'rang' WHERE id = 1 RETURNING extra;
SELECT id FROM phone WHERE (extra->>'ram')::int > 10;
```
### Q20.2
```sql
CREATE TABLE phone (id int, extra jsonb);
INSERT INTO phone VALUES (1, '{"tags":["5g","naya"]}'), (2, '{"tags":["5g"]}');
SELECT tag, count(*) FROM phone, jsonb_array_elements_text(extra->'tags') tag
GROUP BY tag ORDER BY 2 DESC;
```
### Q20.3
```sql
\i dukaan.sql
SELECT jsonb_build_object('naam', g.naam, 'orders', coalesce(
    jsonb_agg(o.id ORDER BY o.id) FILTER (WHERE o.id IS NOT NULL), '[]')) AS j
FROM grahak g LEFT JOIN orders o ON o.grahak_id = g.id
WHERE g.id IN (1, 4) GROUP BY g.id ORDER BY g.id;
```
### Q20.4
`json` = text jaisa ka taisa (space, dobara key bhi). `jsonb` = khol kar rakha, dhoondhna tez, index lagta hai. Hamesha `jsonb`.
### Q20.5
```sql fail
CREATE TABLE p (extra jsonb CHECK (extra ? 'rang'));
INSERT INTO p VALUES ('{"rang": "laal"}');
INSERT INTO p VALUES ('{"ram": 8}');
```
### Q21.1
```sql
SELECT t FROM (VALUES ('Cooking rice'), ('Sleep well'), ('Shoes')) v(t)
WHERE to_tsvector('english', t) @@
      websearch_to_tsquery('english', '"rice" or sleep');
```
### Q21.2
```sql
SELECT ts_headline('english', 'Best shoes for runners',
  websearch_to_tsquery('english', 'shoe'), 'StartSel=[, StopSel=]');
```
### Q21.3
```sql
CREATE EXTENSION pg_trgm;
CREATE TABLE n (naam text);
INSERT INTO n SELECT md5(x::text) FROM generate_series(1, 50000) x;
CREATE INDEX ON n USING gin (naam gin_trgm_ops);
ANALYZE n;
EXPLAIN (COSTS OFF) SELECT * FROM n WHERE naam LIKE '%abcde%';
```
### Q21.4
1. `naam ILIKE 'sam%'` trigram index ke saath, spelling galti bhi. 2. `to_tsquery('simple', 'sam:*')` = shabd ki shuruaat. Dono par `LIMIT 10`.
### Q22.1
```sql
CREATE FUNCTION kaun(umar int) RETURNS text LANGUAGE sql IMMUTABLE AS $$
  SELECT CASE WHEN umar < 13 THEN 'bachcha' WHEN umar < 20 THEN 'teen'
              ELSE 'bada' END $$;
SELECT kaun(5), kaun(15), kaun(40);
```
### Q22.2
```sql
CREATE FUNCTION chhuo() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN NEW.badla := now(); RETURN NEW; END $$;
CREATE TABLE a (x int, badla timestamptz);
CREATE TRIGGER t BEFORE INSERT OR UPDATE ON a
FOR EACH ROW EXECUTE FUNCTION chhuo();
INSERT INTO a (x) VALUES (1);
SELECT x, badla IS NOT NULL AS bhara FROM a;
```
### Q22.3
```sql
CREATE TABLE post (id int PRIMARY KEY, likes int NOT NULL DEFAULT 0);
CREATE TABLE pasand (post_id int, kaun text, PRIMARY KEY (post_id, kaun));
CREATE FUNCTION gino() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP = 'INSERT' THEN
    UPDATE post SET likes = likes + 1 WHERE id = NEW.post_id;
  ELSE
    UPDATE post SET likes = likes - 1 WHERE id = OLD.post_id;
  END IF;
  RETURN NULL;
END $$;
CREATE TRIGGER t AFTER INSERT OR DELETE ON pasand
FOR EACH ROW EXECUTE FUNCTION gino();
INSERT INTO post VALUES (1);
INSERT INTO pasand VALUES (1, 'riya'), (1, 'om');
DELETE FROM pasand WHERE kaun = 'om';
SELECT * FROM post;
```
### Q22.4
```sql
\i dukaan.sql
CREATE FUNCTION sasti(had numeric) RETURNS TABLE (naam text, rs numeric)
LANGUAGE sql STABLE AS $$
  SELECT s.naam, s.rs FROM saaman s WHERE s.rs < had ORDER BY s.rs $$;
SELECT * FROM sasti(20);
```
### Q22.5
Ek connection `LISTEN naya_order` kare, doosra `NOTIFY`: turant khabar, bina baar-baar poochhe. Cache saaf karna, live dashboard. Sunne wala band ho to khabar **kho jaati** hai, pakka kaam queue table mein.
### Q23.1
```sql fail
\i dukaan.sql
CREATE ROLE dukaan_report;
GRANT USAGE ON SCHEMA public TO dukaan_report;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO dukaan_report;
SET ROLE dukaan_report;
SELECT count(*) FROM saaman;
UPDATE saaman SET rs = 0;
```
Aage banne wali tables ke liye `ALTER DEFAULT PRIVILEGES`.
### Q23.2
```sql fail
CREATE TABLE staff (naam text, salary int);
CREATE ROLE dukaan_hr;
GRANT SELECT (naam) ON staff TO dukaan_hr;
SET ROLE dukaan_hr;
SELECT naam FROM staff;
SELECT salary FROM staff;
```
### Q23.3
Allow-list: `{"naam": "naam", "daam": "rs"}` se chuno, list mein nahi to mana. psycopg mein `sql.Identifier`.
### Q23.4
Ek app, 100 school, sab ka data ek table mein `school_id` ke saath. RLS: query mein `WHERE school_id` bhoole tab bhi doosre school ka data nahi dikhega.
### Q23.5
Kabhi seedha nahi. App mein **argon2** ya bcrypt se hash (har ek ka alag salt), sirf hash rakho. Milane ke liye verify function.
### Q24.1
Example: roz raat poora + WAL lagataar, doosre region ke storage mein, 30 din. Mahine ki pehli taareekh ko Meera restore karke ginti milaye. RPO (kitna data kho sakte ho) aur RTO (kitni der band) pehle tay.
### Q24.2
PITR: purana base backup naye server par, `recovery_target_time = '... 03:04'`, WAL chalao, wahan se table nikaal kar laao. Sirf `pg_dump` ho to raat tak ka hi milega.
### Q24.3
Replication lag. Abhi likhne wale user ko kuch second primary se padhao, ya jahan pakka chahiye wahan primary.
### Q24.4
Table sau GB ke aas-paas, aur query/hatana aksar taareekh se. Chhoti table mein bas jhanjhat, index kaafi.
### Q24.5
Har connection = ek process, kai MB. 1000 connection se server haanfta hai. Pool 20-50 ko baant kar 1000 ka kaam karta hai.
### Q25.1
```sql
CREATE EXTENSION vector;
CREATE TABLE k (naam text, m vector(2));
INSERT INTO k VALUES ('A','[1,0]'), ('B','[0.9,0.2]'), ('C','[0,1]');
SELECT a.naam, b.naam AS jaisi FROM k a CROSS JOIN LATERAL (
  SELECT naam FROM k WHERE naam <> a.naam ORDER BY m <=> a.m LIMIT 1) b
ORDER BY a.naam;
```
### Q25.2
`WHERE matlab <=> $1 < 0.4`. LIMIT hamesha kuch na kuch laata hai, chahe bekaar ho. Bekaar text LLM ko diya to galat jawab. Had apne data par naap kar.
### Q25.3
```sql
WITH shabd(id, r) AS (VALUES (1, 1), (2, 2)),
     vec(id, r) AS (VALUES (2, 1), (3, 2))
SELECT id,
  round(coalesce(1.0/(60+s.r), 0) + coalesce(1.0/(60+v.r), 0), 4) AS rrf
FROM shabd s FULL JOIN vec v USING (id) ORDER BY rrf DESC;
```
Dono list mein aaya 2, isliye sabse upar.
### Q25.4
Bina index: 100% sahi, par sab se milata hai. HNSW: lagbhag sahi, tez, RAM zyada. `ef_search` bada = zyada sahi, thoda dheema.
### Q25.5
Pehle pgvector: data, filter, transaction, backup ek jagah. Karodon vector aur bahut zyada search load par alag database naap kar socho.
### R4.1
Suchi pehle sheher se bani hai. Umar har sheher ke andar bikhri hui.
### R4.2
Pehla sirf plan, doosra sach mein chalata hai, isliye DELETE bhi sach.
### R4.3
`->` JSON deta hai (aage khod sakte ho), `->>` text.
### R4.4
Parameters. User ka text kabhi query ke text mein mat jodo.
### R4.5
Galti bhi turant copy hoti hai.
### R4.6
Matlab zyada paas.
### P4
```sql
CREATE EXTENSION vector;
CREATE EXTENSION pg_trgm;
CREATE TABLE recipe (
  id int PRIMARY KEY, naam text NOT NULL, steps text NOT NULL,
  extra jsonb NOT NULL, matlab vector(3) NOT NULL,
  khoj tsvector GENERATED ALWAYS AS (
    to_tsvector('english', naam || ' ' || steps)) STORED);
CREATE INDEX ON recipe USING gin (khoj);
CREATE INDEX ON recipe USING gin (extra);
CREATE INDEX ON recipe USING gin (naam gin_trgm_ops);
CREATE INDEX ON recipe USING hnsw (matlab vector_cosine_ops);
INSERT INTO recipe VALUES
  (1, 'Aam lassi', 'Blend mango and curd. A cool drink.',
   '{"veg": true, "minute": 5}', '[0, 0.7, 0.9]'),
  (2, 'Kulfi', 'Freeze sweet milk.',
   '{"veg": true, "minute": 20}', '[0, 0.8, 1]'),
  (3, 'Nimbu soda', 'Drink it cool with lemon.',
   '{"veg": true, "minute": 3}', '[0.5, 0.1, 0.5]'),
  (4, 'Chicken curry', 'Cook with chilli.',
   '{"veg": false, "minute": 50}', '[1, 0, 0]'),
  (5, 'Garam halwa', 'Fry suji in ghee.',
   '{"veg": true, "minute": 25}', '[0, 1, 0]'),
  (6, 'Mirchi pakoda', 'Fry chilli.',
   '{"veg": true, "minute": 15}', '[1, 0, 0.1]');

CREATE FUNCTION khoj(shabd text, vec vector, veg_only boolean, max_minute int)
RETURNS TABLE (naam text, wajah text) LANGUAGE sql STABLE AS $$
  WITH theek AS (
    SELECT * FROM recipe r
    WHERE (NOT veg_only OR r.extra @> '{"veg": true}')
      AND (r.extra->>'minute')::int <= max_minute
  ), t AS (
    SELECT id, rank() OVER (ORDER BY ts_rank(khoj, q) DESC) AS r
    FROM theek, websearch_to_tsquery('english', shabd) q WHERE khoj @@ q
  ), v AS (
    SELECT id, rank() OVER (ORDER BY matlab <=> vec) AS r
    FROM theek WHERE matlab <=> vec < 0.1
  )
  SELECT r.naam, CASE WHEN t.id IS NULL THEN 'matlab'
                      WHEN v.id IS NULL THEN 'shabd' ELSE 'dono' END
  FROM t FULL JOIN v USING (id) JOIN recipe r USING (id)
  ORDER BY coalesce(1.0/(60 + t.r), 0) + coalesce(1.0/(60 + v.r), 0) DESC,
           r.naam
$$;
SELECT * FROM khoj('cool drink', '[0, 0.6, 0.9]', true, 30);

SELECT naam AS kya_matlab_tha FROM recipe
ORDER BY similarity(naam, 'kulfee') DESC LIMIT 1;

SET enable_seqscan = off;
EXPLAIN (COSTS OFF) SELECT naam FROM recipe
WHERE khoj @@ websearch_to_tsquery('english', 'cool');
EXPLAIN (COSTS OFF) SELECT naam FROM recipe
ORDER BY matlab <=> '[0, 0.6, 0.9]' LIMIT 3;
```
6 rows par munshi waise Seq Scan hi karega, isliye `enable_seqscan = off` sirf **dikhane** ke liye. Asli app mein kabhi mat lagao.
