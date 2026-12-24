### Q1.1
```sql
CREATE TABLE dost (id int PRIMARY KEY, naam text NOT NULL, umar int);
INSERT INTO dost VALUES (1, 'Om', 10), (2, 'Tara', 9), (3, 'Ali', 11);
SELECT * FROM dost;
```
### Q1.2
```sql fail
CREATE TABLE dost (id int PRIMARY KEY, naam text);
INSERT INTO dost VALUES (1, 'Om');
INSERT INTO dost VALUES (1, 'Tara');
```
Roll number do ka ek nahi ho sakta.
### Q1.3
1. Kai log ek saath likh sakte hain bina gadbad. 2. Niyam: galat type, khaali, dobara id daalne hi nahi deta. 3. Karodon rows mein bhi turant dhoondhta hai, aur program usse seedhe baat kar sakte hain.
### Q1.4
Poora register = table. Ek bachche ki line = row. "Roll no", "Naam", "Aaj aaya?" = columns.
### Q2.1
```sql
\i dukaan.sql
SELECT naam, rs FROM saaman WHERE type = 'khana' AND rs > 18;
```
### Q2.2
```sql
\i dukaan.sql
SELECT naam, umar FROM grahak WHERE sheher IN ('Delhi', 'Goa');
```
### Q2.3
```sql
\i dukaan.sql
SELECT naam, rs * 0.9 AS sasta FROM saaman ORDER BY id;
```
### Q2.4
```sql
\i dukaan.sql
SELECT naam FROM saaman WHERE (type = 'khana' OR type = 'khel') AND rs < 18;
SELECT naam FROM saaman WHERE type = 'khana' OR type = 'khel' AND rs < 18;
```
Doosre mein `AND` pehle juda: "saara khana, ya sasta khel".
### Q2.5
```sql
\i dukaan.sql
SELECT naam FROM grahak WHERE sheher <> 'Pune';
SELECT naam FROM grahak WHERE sheher IS DISTINCT FROM 'Pune';
```
Kabir ka sheher NULL = "pata nahi". Pata nahi <> Pune? Pata nahi! WHERE sirf pakka sach rakhta hai.
### Q3.1
```sql
\i dukaan.sql
SELECT naam, rs FROM saaman ORDER BY rs LIMIT 2;
```
### Q3.2
```sql
\i dukaan.sql
SELECT naam, rs FROM saaman ORDER BY rs DESC LIMIT 1 OFFSET 1;
```
### Q3.3
```sql
\i dukaan.sql
SELECT naam FROM saaman WHERE naam LIKE '___' ORDER BY naam;
```
`length(naam) = 3` bhi sahi.
### Q3.4
```sql
\i dukaan.sql
SELECT naam, umar FROM grahak ORDER BY umar DESC, naam;
```
### Q3.5
```sql
\i dukaan.sql
SELECT DISTINCT sheher FROM grahak ORDER BY sheher;
```
Haan, NULL bhi ek baar dikhta hai (kram mein sabse aakhir).
### Q4.1
```sql
\i dukaan.sql
UPDATE saaman SET rs = rs * 1.1 WHERE naam = 'gend' RETURNING naam, rs;
```
### Q4.2
```sql
\i dukaan.sql
INSERT INTO grahak VALUES (6, 'Tara', 'Agra', 9);
UPDATE grahak SET sheher = 'Jaipur' WHERE id = 6 RETURNING *;
```
### Q4.3
```sql
\i dukaan.sql
INSERT INTO saaman VALUES (4, 'chai', 'khana', 18)
ON CONFLICT (id) DO UPDATE SET rs = excluded.rs RETURNING naam, rs;
```
### Q4.4
`DELETE` = chuni hui (ya saari) lines kaato, table rahegi. `TRUNCATE` = saari lines ek jhatke mein, bahut tez. `DROP` = register hi phaad do.
### Q4.5
```sql fail
\i dukaan.sql
DELETE FROM grahak WHERE id = 1;
```
Riya ke orders hain. Grahak gaya to order kiska? Yeh **foreign key** ka pehra hai (Chapter 13).
### Q5.1
```sql
\i dukaan.sql
SELECT coalesce(sheher, 'pata nahi') AS sheher, count(*) FROM grahak
GROUP BY sheher ORDER BY count(*) DESC, sheher;
```
### Q5.2
```sql
\i dukaan.sql
SELECT type, min(rs), max(rs) FROM saaman GROUP BY type ORDER BY type;
```
### Q5.3
```sql
\i dukaan.sql
SELECT type, avg(rs)::numeric(8,2) AS ausat FROM saaman
GROUP BY type HAVING avg(rs) < 50;
```
`::numeric(8,2)` = is type mein badal do.
### Q5.4
```sql
\i dukaan.sql
SELECT to_char(kab, 'YYYY-MM') AS mahina, count(*) FROM orders
GROUP BY mahina ORDER BY mahina;
```
### Q5.5
```sql
\i dukaan.sql
SELECT count(*), count(sheher) AS pata_hai,
       count(DISTINCT sheher) AS alag FROM grahak;
```
Sab rows, jinme sheher khaali nahi, kitne alag sheher.
### Q5.6
```sql
\i dukaan.sql
SELECT type, string_agg(naam, ', ' ORDER BY naam) AS sab FROM saaman
GROUP BY type ORDER BY type;
```
### Q6.1
```sql
\i dukaan.sql
SELECT naam FROM grahak WHERE sheher IS NULL;
```
### Q6.2
```sql
\i dukaan.sql
SELECT CASE WHEN rs < 30 THEN 'sasta' WHEN rs < 100 THEN 'theek'
            ELSE 'mehnga' END AS label, count(*)
FROM saaman GROUP BY label ORDER BY count(*) DESC;
```
### Q6.3
```sql
SELECT avg(x), avg(coalesce(x, 0)) AS zero_maan_kar
FROM (VALUES (10), (NULL), (20)) AS t(x);
```
NULL ko ginta hi nahi: 30/2 = 15.
### Q6.4
```sql
\i dukaan.sql
SELECT naam || ' (' || sheher || ')' AS seedha,
       naam || coalesce(' (' || sheher || ')', '') AS theek
FROM grahak WHERE id IN (1, 4);
```
Ek bhi NULL juda to poora NULL.
### Q6.5
```sql
SELECT date '2027-01-26' - date '2016-08-15' AS din;
```
Apni taareekh aur `current_date` daalo.
### R1.1
FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY. Isliye SELECT mein banaya naam WHERE mein nahi chalta.
### R1.2
WHERE dher banne se pehle rows chhaantta hai, HAVING baad mein dher.
### R1.3
NULL se `=` ka jawab hamesha NULL. `IS NULL` likho.
### R1.4
```sql
\i dukaan.sql
SELECT naam, rs FROM saaman ORDER BY rs DESC, naam LIMIT 3;
```
### R1.5
Ho to badlo, na ho to daalo. Jab ek hi data dobara aa sakta ho: sync, "last seen", settings.
### R1.6
```sql
\i dukaan.sql
SELECT sum(rs) FROM saaman WHERE type = 'school' AND rs < 100;
```
### P1
```sql
CREATE TABLE tiffin (
  id int PRIMARY KEY, naam text NOT NULL, din date NOT NULL,
  khana text NOT NULL, rs int, diya boolean NOT NULL);
INSERT INTO tiffin VALUES
  (1, 'Riya', '2027-01-04', 'dal', 60, true),
  (2, 'Riya', '2027-01-05', 'rajma', 60, true),
  (3, 'Riya', '2027-01-06', 'dal', NULL, true),
  (4, 'Riya', '2027-01-11', 'dal', 60, true),
  (5, 'Om', '2027-01-04', 'paneer', 70, true),
  (6, 'Om', '2027-01-05', 'paneer', 70, true),
  (7, 'Om', '2027-01-11', 'paneer', 70, false),
  (8, 'Zoya', '2027-01-04', 'dal', 0, true),
  (9, 'Zoya', '2027-01-06', 'rajma', NULL, false);

SELECT naam, count(*) AS tiffin, sum(coalesce(rs, 60)) AS kul,
  coalesce(sum(coalesce(rs, 60)) FILTER (WHERE NOT diya), 0) AS baaki,
  CASE WHEN bool_and(diya) THEN 'saaf' ELSE 'baaki' END AS haal
FROM tiffin GROUP BY naam ORDER BY naam;
```
(Zoya ka pehla tiffin muft tha.) `bool_and` = sab sach hain?
```sql
SELECT khana, count(*) FROM tiffin
GROUP BY khana ORDER BY count(*) DESC, khana LIMIT 1;

SELECT to_char(din, 'FMDay') AS din, count(*), sum(coalesce(rs, 60)) AS kul
FROM tiffin GROUP BY to_char(din, 'FMDay') ORDER BY kul DESC;
```
