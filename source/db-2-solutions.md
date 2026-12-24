### Q7.1
```sql
\i dukaan.sql
SELECT i.order_id, s.naam, i.kitne
FROM order_items i JOIN saaman s ON s.id = i.saaman_id
ORDER BY i.order_id, s.naam LIMIT 5;
```
### Q7.2
```sql
\i dukaan.sql
INSERT INTO saaman VALUES (7, 'patang', 'khel', 25);
SELECT s.naam FROM saaman s
LEFT JOIN order_items i ON i.saaman_id = s.id
WHERE i.order_id IS NULL;
```
### Q7.3
```sql
\i dukaan.sql
SELECT g.naam, o.id, o.kab FROM orders o
JOIN grahak g ON g.id = o.grahak_id
WHERE g.sheher = 'Pune' ORDER BY o.id;
```
### Q7.4
```sql
\i dukaan.sql
SELECT g.naam, count(o.id) AS february
FROM grahak g LEFT JOIN orders o
  ON o.grahak_id = g.id AND o.kab >= '2027-02-01' AND o.kab < '2027-03-01'
GROUP BY g.id ORDER BY february DESC, g.naam;
```
Shart `ON` mein, tabhi 0 wale bache.
### Q7.5
```sql
\i dukaan.sql
SELECT count(*) FROM grahak CROSS JOIN saaman;
```
Har ek ke saath har ek: 30. Kaam: saare size x saare rang, ya har din x har dukaan ki khaali jadwal.
### Q8.1
```sql
\i dukaan.sql
SELECT g.naam, coalesce(sum(i.kitne * s.rs), 0) AS kul
FROM grahak g
LEFT JOIN orders o ON o.grahak_id = g.id
LEFT JOIN order_items i ON i.order_id = o.id
LEFT JOIN saaman s ON s.id = i.saaman_id
GROUP BY g.id ORDER BY kul DESC;
```
### Q8.2
```sql
\i dukaan.sql
SELECT s.type, sum(i.kitne * s.rs) AS kamaai
FROM order_items i JOIN saaman s ON s.id = i.saaman_id
GROUP BY s.type ORDER BY kamaai DESC;
```
### Q8.3
```sql
\i dukaan.sql
SELECT DISTINCT s.naam FROM grahak g
JOIN orders o ON o.grahak_id = g.id
JOIN order_items i ON i.order_id = o.id
JOIN saaman s ON s.id = i.saaman_id
WHERE g.naam = 'Riya' ORDER BY s.naam;
```
### Q8.4
```sql
CREATE TABLE karmchari (id int PRIMARY KEY, naam text, boss_id int);
INSERT INTO karmchari VALUES (1, 'Meera', NULL), (2, 'Om', 1), (3, 'Ali', 2);
SELECT k.naam, coalesce(b.naam, 'khud boss') AS boss
FROM karmchari k LEFT JOIN karmchari b ON b.id = k.boss_id ORDER BY k.id;
```
### Q8.5
```sql
\i dukaan.sql
CREATE TABLE payments (order_id int, rs int);
INSERT INTO payments VALUES (101, 50), (101, 80);
SELECT sum(i.kitne * s.rs) AS bill, sum(p.rs) AS mila
FROM order_items i JOIN saaman s ON s.id = i.saaman_id
JOIN payments p ON p.order_id = i.order_id WHERE i.order_id = 101;
```
Asli bill 130, mila 130. 2 items x 2 payments = 4 rows, isliye dono dugne. Har jod pehle alag CTE mein.
### Q9.1
```sql
\i dukaan.sql
SELECT g.naam FROM grahak g
JOIN orders o ON o.grahak_id = g.id
JOIN order_items i ON i.order_id = o.id
WHERE i.saaman_id = (SELECT id FROM saaman ORDER BY rs DESC LIMIT 1);
```
### Q9.2
```sql
\i dukaan.sql
SELECT naam, type, rs FROM saaman s
WHERE rs > (SELECT avg(rs) FROM saaman x WHERE x.type = s.type) ORDER BY id;
```
### Q9.3
```sql
\i dukaan.sql
SELECT naam FROM saaman WHERE id IN (
  SELECT saaman_id FROM order_items WHERE order_id = 101
  INTERSECT
  SELECT saaman_id FROM order_items WHERE order_id = 104);
```
`INTERSECT` = dono mein. `EXCEPT` = pehle mein, doosre mein nahi.
### Q9.4
```sql
\i dukaan.sql
INSERT INTO saaman VALUES (7, 'patang', 'khel', 25);
SELECT naam FROM saaman s WHERE NOT EXISTS (
  SELECT 1 FROM order_items i WHERE i.saaman_id = s.id);
```
### Q9.5
```sql
\i dukaan.sql
SELECT t.type, x.naam, x.rs
FROM (SELECT DISTINCT type FROM saaman) t
CROSS JOIN LATERAL (
  SELECT naam, rs FROM saaman s WHERE s.type = t.type
  ORDER BY rs DESC LIMIT 2) x
ORDER BY t.type, x.rs DESC;
```
### Q10.1
```sql
\i dukaan.sql
WITH bill AS (
  SELECT order_id, sum(kitne * rs) AS rs
  FROM order_items JOIN saaman ON id = saaman_id GROUP BY order_id)
SELECT * FROM bill WHERE rs > (SELECT avg(rs) FROM bill);
```
CTE ek baar likha, do baar use hua.
### Q10.2
```sql
WITH RECURSIVE g(n) AS (
  SELECT 1 UNION ALL SELECT n + 1 FROM g WHERE n < 10)
SELECT string_agg(n || ':' || n * n, ' ' ORDER BY n) AS square FROM g;
```
### Q10.3
```sql
CREATE TABLE folder (id int, naam text, papa int);
INSERT INTO folder VALUES (1,'ghar',NULL), (2,'photo',1), (3,'goa',2);
WITH RECURSIVE upar AS (
  SELECT * FROM folder WHERE id = 3
  UNION ALL
  SELECT f.* FROM folder f JOIN upar u ON f.id = u.papa)
SELECT naam FROM upar;
```
### Q10.4
```sql
\i dukaan.sql
SELECT d::date AS din, count(o.id) AS orders
FROM generate_series(date '2027-01-04', '2027-01-10', '1 day') d
LEFT JOIN orders o ON o.kab = d::date
GROUP BY d ORDER BY d;
```
Khaali din bhi dikhe, graph ke liye zaroori.
### Q10.5
```sql
\i dukaan.sql
CREATE TABLE hataye (order_id int, saaman_id int, kitne int);
WITH gaye AS (DELETE FROM order_items WHERE order_id = 105 RETURNING *)
INSERT INTO hataye SELECT * FROM gaye RETURNING *;
```
### Q11.1
```sql
\i dukaan.sql
WITH r AS (
  SELECT *, rank() OVER (PARTITION BY type ORDER BY rs DESC) AS n FROM saaman)
SELECT type, naam, rs FROM r WHERE n = 1 ORDER BY type;
```
### Q11.2
```sql
\i dukaan.sql
SELECT DISTINCT ON (grahak_id) grahak_id, id, kab
FROM orders ORDER BY grahak_id, kab;
```
`DISTINCT ON` PostgreSQL ka shortcut. `row_number() = 1` har database mein chalega.
### Q11.3
```sql
\i dukaan.sql
SELECT s.naam, sum(i.kitne * s.rs) AS rs,
  round(100 * sum(i.kitne * s.rs) / sum(sum(i.kitne * s.rs)) OVER (), 1) AS pct
FROM order_items i JOIN saaman s ON s.id = i.saaman_id
GROUP BY s.id ORDER BY rs DESC;
```
`sum(sum(..)) OVER ()` = dheron ke jod ka jod.
### Q11.4
```sql
SELECT m, row_number() OVER w, rank() OVER w, dense_rank() OVER w
FROM (VALUES (90), (90), (80)) t(m) WINDOW w AS (ORDER BY m DESC);
```
### Q11.5
```sql
WITH aaya(d) AS (VALUES (1), (2), (3), (7), (8)),
g AS (SELECT d, d - row_number() OVER (ORDER BY d) AS dher FROM aaya)
SELECT min(d) AS se, max(d) AS tak, count(*) AS lambai
FROM g GROUP BY dher ORDER BY se;
```
Jaadu: lagataar dinon mein `d - number` same rehta hai. Gap aaya to badal gaya.
### Q11.6
```sql
CREATE TABLE bikri (din date, rs int);
INSERT INTO bikri VALUES ('2027-01-01', 100), ('2027-01-02', 150),
  ('2027-01-03', 90), ('2027-01-04', 200);
SELECT din, rs FROM (
  SELECT *, lag(rs) OVER (ORDER BY din) AS kal FROM bikri) t
WHERE rs < kal;
```
### R2.1
INNER: dono mein mile. LEFT: baayan poora. FULL: dono poore. CROSS: har ek har ek ke saath.
### R2.2
Jiska kuch nahi, uski bhi ek NULL wali row hai, `count(*)` use 1 ginta hai.
### R2.3
`NOT EXISTS`. `NOT IN` ki list mein ek NULL aaya to poora jawab khaali.
### R2.4
Chhota, ek baar: subquery. Kai kadam, dobara use, ya pedh: CTE.
### R2.5
```sql
\i dukaan.sql
SELECT DISTINCT ON (sheher) sheher, naam, umar FROM grahak
WHERE sheher IS NOT NULL ORDER BY sheher, umar DESC;
```
### R2.6
Window WHERE ke baad banti hai. CTE ya subquery mein rakho.
### P2
```sql
CREATE TABLE bachche (id int PRIMARY KEY, naam text NOT NULL);
CREATE TABLE quiz (id int PRIMARY KEY, vishay text NOT NULL);
CREATE TABLE koshish (
  bachcha_id int NOT NULL REFERENCES bachche(id),
  quiz_id int NOT NULL REFERENCES quiz(id), din date NOT NULL,
  score int NOT NULL CHECK (score BETWEEN 0 AND 100));
INSERT INTO bachche VALUES (1,'Riya'), (2,'Om'), (3,'Zoya'), (4,'Ali');
INSERT INTO quiz VALUES (1,'Maths'), (2,'Hindi');
INSERT INTO koshish VALUES
  (1,1,'2027-01-01',60), (1,1,'2027-01-02',95), (1,2,'2027-01-03',90),
  (2,1,'2027-01-01',80), (2,2,'2027-01-05',90),
  (3,1,'2027-01-08',70), (3,2,'2027-01-09',100), (3,1,'2027-01-09',50);

WITH achha AS (
  SELECT bachcha_id, quiz_id, max(score) AS score
  FROM koshish GROUP BY bachcha_id, quiz_id
), jod AS (
  SELECT bachcha_id, sum(score) AS kul, count(*) AS quiz
  FROM achha GROUP BY bachcha_id
), din AS (
  SELECT DISTINCT bachcha_id, din FROM koshish
), dher AS (
  SELECT bachcha_id, din - row_number()
    OVER (PARTITION BY bachcha_id ORDER BY din)::int AS g FROM din
), lambi AS (
  SELECT bachcha_id, count(*) AS n FROM dher GROUP BY bachcha_id, g
), streak AS (
  SELECT bachcha_id, max(n) AS streak FROM lambi GROUP BY bachcha_id
)
SELECT rank() OVER (ORDER BY coalesce(kul, 0) DESC) AS number, naam,
  coalesce(kul, 0) AS kul, coalesce(quiz, 0) AS quiz,
  coalesce(streak, 0) AS streak
FROM bachche b
LEFT JOIN jod ON jod.bachcha_id = b.id
LEFT JOIN streak s ON s.bachcha_id = b.id
ORDER BY number, naam;
```
`DISTINCT` zaroori tha: Zoya ne ek din mein do quiz diye, din do baar na gine.

Extra:
```sql
SELECT b.naam, q.vishay, k.score, k.score - lag(k.score) OVER (
    PARTITION BY k.bachcha_id, k.quiz_id ORDER BY k.din) AS behtar
FROM koshish k JOIN bachche b ON b.id = k.bachcha_id
JOIN quiz q ON q.id = k.quiz_id ORDER BY b.naam, q.vishay, k.din;
```
