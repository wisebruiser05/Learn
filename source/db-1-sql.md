# Is book ko kaise padhein

- **Pehle kya aana chahiye?** SQL ke liye kuch nahi. Part 6 aur 7 mein thoda Python (hamari Python book).
- Har chapter: kahani, matlab, code, asli output, phir practice.
- Output sach mein **PostgreSQL 19** aur **MongoDB 8** par chala kar nikala gaya hai. Part 7 mein **Redis 8** bhi hai.
- Pehle khud koshish, phir hint, phir solutions PDF.
- `sql` wale code `psql` mein likho, MongoDB wale `mongosh` mein.

**Setup (ek baar):**

1. PostgreSQL: `postgresql.org/download` (Mac: `brew install postgresql@19`). Phir terminal mein `createdb dukaan` aur `psql dukaan`.
2. MongoDB: `mongodb.com/try/download/community` aur saath mein `mongosh`.
3. Redis sirf Part 7 mein chahiye: `redis.io/docs` se. Tab tak chhod do.
4. Install nahi karna? PostgreSQL aur MongoDB ka cloud free tier hota hai. Shart unki site par dekh lo.

**Dukaan ka data:** kaafi chapters isi file se shuru hote hain. Isse `dukaan.sql` naam se bacha lo. `\i dukaan.sql` = "yeh file chala do".

```sql lib=dukaan.sql
CREATE TABLE grahak (
  id int PRIMARY KEY, naam text NOT NULL, sheher text, umar int);
INSERT INTO grahak VALUES
  (1, 'Riya', 'Pune', 10), (2, 'Aman', 'Delhi', 12),
  (3, 'Zoya', 'Pune', 11), (4, 'Kabir', NULL, 14),
  (5, 'Meera', 'Goa', 35);

CREATE TABLE saaman (
  id int PRIMARY KEY, naam text NOT NULL, type text NOT NULL,
  rs numeric(8,2) NOT NULL);
INSERT INTO saaman VALUES
  (1, 'pen', 'school', 10), (2, 'copy', 'school', 40),
  (3, 'bag', 'school', 500), (4, 'chai', 'khana', 15),
  (5, 'samosa', 'khana', 20), (6, 'gend', 'khel', 60);

CREATE TABLE orders (
  id int PRIMARY KEY, grahak_id int NOT NULL REFERENCES grahak(id),
  kab date NOT NULL);
INSERT INTO orders VALUES
  (101, 1, '2027-01-05'), (102, 2, '2027-01-05'), (103, 1, '2027-01-09'),
  (104, 3, '2027-02-02'), (105, 5, '2027-02-14');

CREATE TABLE order_items (
  order_id int REFERENCES orders(id), saaman_id int REFERENCES saaman(id),
  kitne int NOT NULL CHECK (kitne > 0), PRIMARY KEY (order_id, saaman_id));
INSERT INTO order_items VALUES
  (101, 1, 5), (101, 2, 2), (102, 3, 1), (103, 4, 2), (103, 5, 4),
  (104, 2, 3), (104, 6, 1), (105, 5, 10);
```

Abhi samajh na aaye to ghabrao mat. Chapter 13 tak har line samajh aa jayegi.

## Study Plan: tick lagate jao

{{TICKS}}

# Part 1: SQL ki shuruaat

## 1. Database kya hai

### Kahani
Dukaan ka hisaab copy mein likha. Copy kho gayi, do log ek saath likhne lage, "pichhle mahine kitne pen bike?" ka jawab dhoondhne mein ghanta laga. **Database** = ek samajhdar munshi. Tum poochho, woh turant bataye, aur kabhi kuch khoye nahi.

### Matlab kya hai
- **Database** = data ka ghar. **Table** = ek register. **Row** = ek line. **Column** = ek khaana.
- **SQL** = munshi se baat karne ki bhasha. "Kya chahiye" bolo, "kaise" woh khud sochega.
- **PostgreSQL** = ek mashhoor, free munshi. MySQL, SQLite bhi SQL samajhte hain.
- Har hukum `;` par khatam. Bade-chhote akshar se farak nahi: `SELECT` = `select`.

### Code
```sql
CREATE TABLE saaman (
  id    int PRIMARY KEY,
  naam  text NOT NULL,
  rs    numeric(8,2)
);

INSERT INTO saaman (id, naam, rs) VALUES
  (1, 'pen', 10),
  (2, 'copy', 40.5);

SELECT * FROM saaman;
```

### Line by line
- `CREATE TABLE` = naya register. Har column ka naam aur **type**.
- `PRIMARY KEY` = har row ka roll number. Do row ka same nahi ho sakta.
- `NOT NULL` = khaali nahi chhod sakte.
- `numeric(8,2)` = kul 8 digit, 2 point ke baad. Paise ke liye yahi.
- Text **single quote** mein: `'pen'`. `*` = sab columns.

### Galti mat karna
`"pen"` double quote ka matlab column ka naam hai, text nahi! Aur `;` bhoole to `psql` chup baitha rahega, aage ka intezaar karta.

### Yaad rakho
Table = register, row = line, column = khaana.

### Practice
Q1.1 `dost` table banao: id, naam, umar. 3 dost daalo aur sab dikhao.
Q1.2 Same id wali do row daal kar dekho. Kya hua?
Q1.3 Excel aur database mein 3 farak likho.
Q1.4 Row, column, table: school ke attendance register se samjhao.

## 2. SELECT aur WHERE

### Kahani
Munshi se bolo: "Register se **naam aur daam** dikhao, **sirf** woh jo 50 se saste hain." Pehla hissa SELECT, doosra WHERE.

### Matlab kya hai
- `SELECT column FROM table WHERE shart`.
- Milana: `=`, `<>` (barabar nahi), `<`, `>=`, `BETWEEN`, `IN (...)`.
- Jodna: `AND`, `OR`, `NOT`.
- `AS` = output mein naya naam.

### Code
```sql
\i dukaan.sql
SELECT naam, rs FROM saaman WHERE rs < 50;

SELECT naam, rs * 1.18 AS tax_ke_saath
FROM saaman
WHERE type = 'school' AND rs BETWEEN 20 AND 600;

SELECT naam FROM grahak WHERE sheher IN ('Pune', 'Goa') AND umar <> 11;
```

### Line by line
- `BETWEEN 20 AND 600` mein **dono kinare** shaamil.
- `rs * 1.18` har row par hisaab. Table nahi badli, sirf jawab.

### Galti mat karna
`AND` pehle judta hai, `OR` baad mein (jaise guna pehle, jod baad mein). `type='khana' OR type='khel' AND rs<20` ka matlab woh nahi jo tum soch rahe ho. **Bracket lagao.**

### Yaad rakho
SELECT = kaunse khaane, WHERE = kaunsi lines.

### Practice
Q2.1 Khana type ki cheezein jo 18 se mehngi hain.
Q2.2 Delhi ya Goa ke grahak, umar ke saath.
Q2.3 Har cheez ka naam aur 10% chhoot wala daam, column ka naam `sasta`.
Q2.4 "khana ya khel, aur 18 se sasta": bracket ke saath aur bina, dono chalao.
Q2.5 Jo Pune ke nahi hain. Kabir kyun nahi dikha?

## 3. Kram, had aur dhoondh

### Kahani
Race ke baad: pehle **kram** se khade karo, phir **pehle teen** ko medal. `ORDER BY` + `LIMIT`.

### Matlab kya hai
- `ORDER BY rs DESC` = bade se chhota. `ASC` = chhote se bada (default).
- `LIMIT 3` = sirf 3. `OFFSET 3` = pehle 3 chhodo.
- `DISTINCT` = dobara mat dikhao.
- `LIKE 'c%'` = c se shuru. `%` = kuch bhi, `_` = theek ek akshar. `ILIKE` = bade-chhote ka farak nahi (PostgreSQL ka).

### Code
```sql
\i dukaan.sql
SELECT naam, rs FROM saaman ORDER BY rs DESC LIMIT 3;
SELECT DISTINCT type FROM saaman ORDER BY type;
SELECT naam FROM saaman WHERE naam ILIKE '%A%' ORDER BY type, naam;
```

### Line by line
- `ORDER BY type, naam` = pehle type se, same type ho to naam se.
- `'%A%'` = kahin bhi "a" ho.

### Galti mat karna
Bina `ORDER BY` ke kram ka **koi bharosa nahi**, chahe aaj sahi dikhe. Aur `LIMIT` ke saath `ORDER BY` hamesha.

### Yaad rakho
Kram chahiye? Bolo. Warna munshi apni marzi se dega.

### Practice
Q3.1 Sabse sasti 2 cheezein.
Q3.2 Doosri sabse mehngi cheez (sirf ek row).
Q3.3 Jin cheezon ke naam mein theek 3 akshar hain.
Q3.4 Grahak umar ke ulte kram mein, umar same ho to naam se.
Q3.5 Kitne alag sheher hain? List do. NULL dikhta hai?

## 4. Badalna: INSERT, UPDATE, DELETE

### Kahani
Register mein nayi line likhna, purani sudhaarna, kaatna. Kaatne se pehle **do baar** dekho kaunsi line hai!

### Matlab kya hai
- `UPDATE table SET col = value WHERE shart`
- `DELETE FROM table WHERE shart`
- `RETURNING *` = jo badla woh dikha bhi do.
- `ON CONFLICT` = pehle se hai to? (**upsert**: ho to badlo, na ho to daalo)

### Code
```sql
\i dukaan.sql
UPDATE saaman SET rs = rs + 5 WHERE type = 'khana' RETURNING naam, rs;

INSERT INTO saaman VALUES (1, 'pen', 'school', 12)
ON CONFLICT (id) DO UPDATE SET rs = excluded.rs
RETURNING *;

DELETE FROM order_items WHERE order_id = 105;
SELECT count(*) FROM order_items;
```

### Line by line
- `rs = rs + 5` = purane daam mein 5 jodo.
- `excluded.rs` = jo naya daalne ki koshish ki thi, uska rs.
- `DELETE 1` = 1 line gayi. Yeh number hamesha dekho.

### Galti mat karna
`WHERE` bhoole = **poori table** badal ya udd gayi! Aadat: pehle wahi WHERE `SELECT` ke saath chalao, ginti dekho, phir badlo. Chapter 15 mein "undo" (transaction) seekhenge.

### Yaad rakho
WHERE ke bina UPDATE/DELETE = musibat.

### Practice
Q4.1 `gend` ka daam 10% badhao aur naya daam dikhao.
Q4.2 Naya grahak jodo, phir uska sheher badlo.
Q4.3 Upsert: `chai` (id 4) ka daam 18 karo. Agar row na ho to ban jaye.
Q4.4 `DELETE`, `TRUNCATE`, `DROP`: farak.
Q4.5 Grahak 1 ko delete karke dekho. Munshi ne kyun roka?

## 5. Ginti aur dher: GROUP BY

### Kahani
Laddoo ke dher: har mithai ka **alag dher**, phir har dher gino. `GROUP BY` dher banata hai, `count`, `sum` dher ka jawab dete hain.

### Matlab kya hai
- `count(*)`, `sum`, `avg`, `min`, `max`.
- `GROUP BY type` = har type ka ek dher, jawab mein **ek row per dher**.
- `WHERE` = dher banne se **pehle** chhaanto. `HAVING` = dher banne ke **baad**.
- Chalne ka kram: FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT.

### Code
```sql
\i dukaan.sql
SELECT count(*), sum(rs), round(avg(rs), 1) AS ausat FROM saaman;

SELECT type, count(*) AS kitne, max(rs) AS mehnga
FROM saaman
GROUP BY type
ORDER BY kitne DESC, type;

SELECT order_id, sum(kitne) AS cheezein
FROM order_items
GROUP BY order_id
HAVING sum(kitne) > 3
ORDER BY order_id;

SELECT type, count(*) FILTER (WHERE rs > 30) AS mehngi FROM saaman
GROUP BY type ORDER BY type;
```

### Line by line
- Pehla: poori table ek hi dher.
- `HAVING sum(kitne) > 3`: 102 ka dher (1 cheez) hat gaya.
- `FILTER` = is ginti mein sirf yeh rows.

### Galti mat karna
Neeche wala galat hai. Ek dher mein kai naam hain, munshi kaunsa dikhaye?

```sql fail
SELECT type, naam, count(*) FROM saaman GROUP BY type;
```

### Yaad rakho
WHERE rows ko chhaantta hai, HAVING dheron ko.

### Practice
Q5.1 Har sheher mein kitne grahak?
Q5.2 Har type ka sabse sasta aur sabse mehnga daam.
Q5.3 Woh types jinka ausat daam 50 se kam hai.
Q5.4 Har mahine kitne order? (`date_trunc` ya `to_char`)
Q5.5 `count(*)`, `count(sheher)`, `count(DISTINCT sheher)`: teeno chalao, farak samjhao.
Q5.6 `string_agg` se har type ke saare naam ek line mein.

## 6. NULL, CASE aur functions

### Kahani
Kabir ka sheher khaali hai. Yeh "Pune nahi" nahi hai, yeh **"pata nahi"** hai. Pata nahi = Pune? Pata nahi! NULL se kuch bhi milao, jawab "pata nahi".

### Matlab kya hai
- NULL ko `IS NULL` / `IS NOT NULL` se pakdo, `= NULL` se kabhi nahi.
- `coalesce(a, b)` = pehla jo khaali na ho.
- `CASE WHEN ... THEN ... ELSE ... END` = SQL ka if-else.
- Text: `upper`, `length`, `||` (jodna). Date: `now()`, `age`, `extract`, `+ interval '7 days'`.

### Code
```sql
\i dukaan.sql
SELECT naam, coalesce(sheher, 'pata nahi') AS sheher,
  CASE WHEN umar < 12 THEN 'chhota'
       WHEN umar < 18 THEN 'bada'
       ELSE 'grown-up' END AS kaun
FROM grahak ORDER BY id;

SELECT NULL = NULL AS barabar, NULL IS NULL AS khaali,
       upper('riya') || '!' AS text;

SELECT id, kab + interval '7 days' AS aayega,
       extract(month FROM kab) AS mahina
FROM orders WHERE id > 103 ORDER BY id;
```

### Line by line
- `NULL = NULL` ka jawab NULL, na sach na jhooth.
- `CASE` upar se neeche, pehla sach jeeta.

### Galti mat karna
`WHERE id NOT IN (1, 2, NULL)` **hamesha khaali** jawab deta hai! Ek NULL ne sab bigaad diya. `NOT EXISTS` lo (Chapter 9).

### Yaad rakho
NULL = pata nahi. `IS NULL` se poochho.

### Practice
Q6.1 Jin grahak ka sheher pata nahi.
Q6.2 Har cheez par "sasta" (< 30), "theek" (< 100), "mehnga" likho, phir har label ki ginti.
Q6.3 `avg` NULL ka kya karta hai? 10, NULL, 20 ka ausat?
Q6.4 Naam aur sheher jodo: "Riya (Pune)". Kabir ke liye kya aaya aur kaise theek karoge?
Q6.5 Tumhari umar dinon mein: `current_date - date '...'`.

## Revision Test 1

R1.1 `SELECT`, `FROM`, `WHERE`, `GROUP BY`, `HAVING`, `ORDER BY`: sach mein kis kram mein chalte hain?
R1.2 WHERE aur HAVING ka farak ek line mein.
R1.3 Yeh kyun galat: `WHERE sheher = NULL`?
R1.4 Sabse mehngi 3 cheezein, daam same ho to naam se.
R1.5 Upsert kya hai, kab chahiye?
R1.6 School type ki cheezon ka kul daam, sirf woh jo 100 se sasti hain.

## Project 1: Tiffin Center ka Hisaab

**Goal:** Ek table se poora mahine ka hisaab nikaalo.

`tiffin(id, naam, din, khana, rs, diya)`: `diya` = paisa mila ya nahi (boolean). 8-10 row khud banao, jisme ek-do `diya` jhooth ho aur ek ka `rs` pata nahi (NULL).

**Kaise dikhega:**

```text
 naam | tiffin | kul | baaki | haal
------+--------+-----+-------+--------
 Om   |      3 | 210 |    70 | baaki
 Riya |      4 | 240 |     0 | saaf
 Zoya |      2 |  60 |    60 | baaki
```

**Niyam:**

- `rs` khaali ho to 60 maano.
- Sab ek hi query se.
- Sabse zyada bikne wala khana alag query se.

**Steps:**

1. Table banao, data daalo.
2. Har naam ka dher: ginti aur jod.
3. Baaki = sirf jinka paisa nahi mila.
4. Baaki 0 ho to "saaf".

**Extra challenge:** Hafte ke kaunse din sabse zyada bikri? Din ka naam bhi dikhao.
