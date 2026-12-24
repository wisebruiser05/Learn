### Q12.1
```sql
CREATE TABLE kitaab (
  id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  naam text NOT NULL, isbn text NOT NULL UNIQUE CHECK (length(isbn) = 13),
  pages int CHECK (pages > 0), aayi date NOT NULL DEFAULT current_date);
INSERT INTO kitaab (naam, isbn, pages) VALUES ('Godan', '9788170280000', 300)
RETURNING id, naam;
```
### Q12.2
```sql
SELECT 10.0::float / 3 AS float, 10.0::numeric / 3 AS num,
  0.1::float + 0.2::float = 0.3::float AS f, 0.1 + 0.2 = 0.3 AS n;
```
### Q12.3
```sql
CREATE TABLE t (z timestamptz, bina timestamp);
SET timezone = 'Asia/Kolkata';
INSERT INTO t VALUES ('2027-01-01 10:00', '2027-01-01 10:00');
SET timezone = 'Asia/Tokyo';
SELECT * FROM t;
```
`timestamptz` ne asli pal yaad rakha. Bina wale ko pata hi nahi kis desh ka 10 baje.
### Q12.4
int: chhota, padhne mein aasaan, kram mein. uuid: kahin bhi (phone par bhi) bana lo bina takraav, URL se ginti ka andaaza nahi lagta. `uuidv7` waqt ke kram mein hai, isliye index ke liye bhi achha.
### Q12.5
```sql fail
CREATE TABLE event (shuru date, khatam date, CHECK (khatam > shuru));
INSERT INTO event VALUES ('2027-01-05', '2027-01-01');
```
### Q13.1
```sql
CREATE TABLE lekhak (id int PRIMARY KEY, naam text NOT NULL);
CREATE TABLE kitaab (id int PRIMARY KEY, naam text NOT NULL);
CREATE TABLE kitaab_lekhak (
  kitaab_id int REFERENCES kitaab, lekhak_id int REFERENCES lekhak,
  PRIMARY KEY (kitaab_id, lekhak_id));
CREATE TABLE udhaar (
  id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  kitaab_id int NOT NULL REFERENCES kitaab, kaun text NOT NULL,
  liya date NOT NULL DEFAULT current_date, lautaya date,
  CHECK (lautaya >= liya));
```
### Q13.2
```sql
CREATE TABLE teacher (id int PRIMARY KEY, naam text);
CREATE TABLE class (naam text, teacher_id int
  REFERENCES teacher ON DELETE SET NULL);
INSERT INTO teacher VALUES (1, 'Meera');
INSERT INTO class VALUES ('5A', 1);
DELETE FROM teacher;
SELECT * FROM class;
```
Teacher gaye, class to rahegi.
### Q13.3
user-post: ek-kai. user-like-post: kai-kai (`likes(user_id, post_id)`). user-follow-user: kai-kai, khud se (`follow(kaun, kisko)`).
### Q13.4
```sql fail
CREATE TABLE users (id int PRIMARY KEY);
CREATE TABLE follow (
  kaun int REFERENCES users, kisko int REFERENCES users,
  PRIMARY KEY (kaun, kisko), CHECK (kaun <> kisko));
INSERT INTO users VALUES (1);
INSERT INTO follow VALUES (1, 1);
```
### Q13.5
`marks(bachcha_id, vishay_id, number, PRIMARY KEY (bachcha_id, vishay_id))`. Number na bachche ka hai na vishay ka, **dono ke rishte** ka hai.
### Q14.1
2NF. `vishay_naam` sirf `vishay_id` par nirbhar hai, poori key par nahi. `vishay(id, naam)` alag.
### Q14.2
3NF. `pin_code(pin PRIMARY KEY, sheher)` alag, `bachche(id, naam, pin REFERENCES pin_code)`.
### Q14.3
Bikte waqt ka daam nahi hai. Kal `saaman.rs` badla to purane bill badal jayenge!
```sql
\i dukaan.sql
ALTER TABLE order_items ADD COLUMN bika_rs numeric(8,2);
UPDATE order_items i SET bika_rs = s.rs FROM saaman s WHERE s.id = i.saaman_id;
ALTER TABLE order_items ALTER COLUMN bika_rs SET NOT NULL;
UPDATE saaman SET rs = 99 WHERE naam = 'pen';
SELECT kitne * bika_rs AS purana_bill_sahi FROM order_items
WHERE order_id = 101 AND saaman_id = 1;
```
### Q14.4
Post par `like_count` column (har baar karodon ginna mehnga), report ki roz ki jod table. Dono mein trigger ya job se milaan rakho.
### Q15.1
```sql
CREATE TABLE stock (naam text PRIMARY KEY, kitne int CHECK (kitne >= 0));
CREATE TABLE orders (id int PRIMARY KEY);
CREATE TABLE items (order_id int REFERENCES orders, naam text, kitne int);
INSERT INTO stock VALUES ('pen', 10);
BEGIN;
INSERT INTO orders VALUES (1);
INSERT INTO items VALUES (1, 'pen', 3);
UPDATE stock SET kitne = kitne - 3 WHERE naam = 'pen';
COMMIT;
SELECT * FROM stock;
```
### Q15.2
```sql fail
CREATE TABLE t (id int PRIMARY KEY);
BEGIN;
INSERT INTO t VALUES (1);
SAVEPOINT s;
INSERT INTO t VALUES (1);
ROLLBACK TO s;
INSERT INTO t VALUES (2);
COMMIT;
SELECT count(*) FROM t;
```
### Q15.3
A: kate aur jude, dono ya koi nahi. C: khaata minus mein nahi ja sakta. I: doosra beech ka adhoora paisa nahi dekhta. D: "ho gaya" bola to bijli jaane par bhi hua.
### Q15.4
```sql
\i dukaan.sql
BEGIN;
DELETE FROM order_items WHERE order_id = 101;
SELECT count(*) AS bache FROM order_items;
ROLLBACK;
```
Ginti theek lagi to `COMMIT`, warna `ROLLBACK`.
### Q15.5
COMMIT se pehle badlav **WAL** (write-ahead log) naam ki diary mein disk par pakka likha jaata hai. Dobara chalu hone par diary padh kar sab poora karta hai.
### Q16.1
```sql
CREATE TABLE k (rs int); INSERT INTO k VALUES (100);
-- A:
SELECT rs FROM k;
-- B:
SELECT rs FROM k;
UPDATE k SET rs = 100 - 30;
-- A:
UPDATE k SET rs = 100 - 10;
SELECT rs AS galat FROM k;
UPDATE k SET rs = 100;
UPDATE k SET rs = rs - 30;
UPDATE k SET rs = rs - 10;
SELECT rs AS sahi FROM k;
```
90 aaya, B ke 30 gayab. `rs = rs - 10` database ke andar hisaab karta hai.
### Q16.2
```sql
CREATE TABLE lekh (id int, text text, version int);
INSERT INTO lekh VALUES (1, 'purana', 1);
UPDATE lekh SET text = 'Riya ka', version = 2 WHERE id = 1 AND version = 1;
UPDATE lekh SET text = 'Om ka', version = 2 WHERE id = 1 AND version = 1;
```
Doosra `UPDATE 0`: Om ko bolo "kisi ne badal diya, dobara kholo".
### Q16.3
```sql
CREATE TABLE kaam (id int PRIMARY KEY, haal text DEFAULT 'naya');
INSERT INTO kaam VALUES (1), (2), (3);
-- A:
BEGIN;
UPDATE kaam SET haal = 'chalu' WHERE id = (
  SELECT id FROM kaam WHERE haal = 'naya'
  ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED) RETURNING id;
-- B:
UPDATE kaam SET haal = 'chalu' WHERE id = (
  SELECT id FROM kaam WHERE haal = 'naya'
  ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED) RETURNING id;
-- A:
COMMIT;
```
### Q16.4
```sql fail
CREATE TABLE duty (naam text, par boolean);
INSERT INTO duty VALUES ('Meera', true), ('Ali', true);
-- A:
BEGIN ISOLATION LEVEL SERIALIZABLE;
SELECT count(*) FROM duty WHERE par;
-- B:
BEGIN ISOLATION LEVEL SERIALIZABLE;
SELECT count(*) FROM duty WHERE par;
UPDATE duty SET par = false WHERE naam = 'Ali';
COMMIT;
-- A:
UPDATE duty SET par = false WHERE naam = 'Meera';
COMMIT;
```
A ko error: "phir se koshish karo". Dobara chalaya to count 1 dikhega aur app mana karegi. Chhote level par dono chhutti le lete!
### Q16.5
A ne row 1 pakdi, B ne row 2. A ko 2 chahiye, B ko 1. Bachav: sab hamesha chhoti id se taala lein; transaction chhoti rakho aur deadlock error par retry.
### Q17.1
```sql
\i dukaan.sql
CREATE VIEW kharcha AS
  SELECT g.naam, coalesce(sum(i.kitne * s.rs), 0) AS kul FROM grahak g
  LEFT JOIN orders o ON o.grahak_id = g.id
  LEFT JOIN order_items i ON i.order_id = o.id
  LEFT JOIN saaman s ON s.id = i.saaman_id GROUP BY g.id;
SELECT * FROM kharcha WHERE kul = 0;
```
### Q17.2
```sql
\i dukaan.sql
CREATE MATERIALIZED VIEW m AS
  SELECT type, count(*) AS n FROM saaman GROUP BY type;
CREATE UNIQUE INDEX ON m (type);
REFRESH MATERIALIZED VIEW CONCURRENTLY m;
```
UNIQUE index zaroori hai, taaki purani-nayi rows mila sake. Padhne wale rukte nahi.
### Q17.3
```sql
\i dukaan.sql
ALTER TABLE grahak ADD COLUMN point int NOT NULL DEFAULT 0;
SELECT naam, point FROM grahak LIMIT 1;
```
Default ke saath seedha. Hisaab se bharna ho to: khaali column → thoda-thoda UPDATE → `SET NOT NULL`.
### Q17.4
Kisi ke computer par purana chal chuka, naye par naya chalega: do alag naksha. Sudhaar hamesha **naya** migration.
### R3.1
text, text, int, text. Jisse jod-ghata nahi karte, woh text.
### R3.2
Beech ki table, dono ke id, dono milakar primary key.
### R3.3
Column sirf key par nirbhar ho. Galat: `order(id, grahak_id, grahak_phone)`.
### R3.4
Beech mein error aaya tha, transaction pehle hi mar chuki thi.
### R3.5
Job queue: kai worker, har ek ko alag kaam, bina intezaar.
### R3.6
View har baar taaza chalti hai. Materialized ka jawab disk par, tez par REFRESH tak purana.
### P3
```sql
CREATE EXTENSION btree_gist;
CREATE TABLE film (id int PRIMARY KEY, naam text NOT NULL);
CREATE TABLE show (
  id int PRIMARY KEY, film_id int NOT NULL REFERENCES film,
  hall int NOT NULL, kab tstzrange NOT NULL,
  EXCLUDE USING gist (hall WITH =, kab WITH &&));
CREATE TABLE seat (hall int, naam text, PRIMARY KEY (hall, naam));
CREATE TABLE booking (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  show_id int NOT NULL REFERENCES show, seat text NOT NULL,
  kaun text NOT NULL,
  haal text NOT NULL DEFAULT 'pakki' CHECK (haal IN ('pakki', 'radd')));
CREATE UNIQUE INDEX ek_seat_ek_booking ON booking (show_id, seat)
  WHERE haal = 'pakki';
CREATE TABLE payment (booking_id bigint PRIMARY KEY REFERENCES booking,
                      rs int NOT NULL CHECK (rs > 0));
INSERT INTO film VALUES (1, 'Space Laddoo');
INSERT INTO show VALUES (1, 1, 1, '[2027-01-01 10:00, 2027-01-01 13:00)');
INSERT INTO seat SELECT 1, 'A' || n FROM generate_series(1, 5) n;
```
- `UNIQUE INDEX ... WHERE haal = 'pakki'` = sirf zinda booking ginti hai, radd wali nahi. **Asli rok yahi hai.**
- `EXCLUDE ... &&` = same hall aur waqt ek doosre par chadhe to mana.

```python
import os
from concurrent.futures import ThreadPoolExecutor
import psycopg

URL = os.environ["DATABASE_URL"]

def book(n):
    seat = f"A{n % 5 + 1}"
    try:
        with psycopg.connect(URL) as c:          # = ek transaction
            b = c.execute("INSERT INTO booking (show_id, seat, kaun) "
                          "VALUES (1, %s, %s) RETURNING id",
                          (seat, f"log{n}")).fetchone()[0]
            c.execute("INSERT INTO payment VALUES (%s, 200)", (b,))
        return True
    except psycopg.errors.UniqueViolation:
        return False

with ThreadPoolExecutor(20) as pool:
    r = list(pool.map(book, range(20)))
print(f"Koshish: {len(r)}, mili: {sum(r)}, mana: {r.count(False)}")
with psycopg.connect(URL) as c:
    for seat, n in c.execute("SELECT seat, count(*) FROM booking "
                             "WHERE haal = 'pakki' GROUP BY seat ORDER BY 1"):
        print(f"Seat {seat}: {n} booking")
```
Raddi seat dobara, aur hall ka takraav:
```sql fail
UPDATE booking SET haal = 'radd' WHERE seat = 'A1';
INSERT INTO booking (show_id, seat, kaun) VALUES (1, 'A1', 'Tara');
INSERT INTO show VALUES (2, 1, 1, '[2027-01-01 12:00, 2027-01-01 15:00)');
```
Extra: `haal = 'roki'` aur `roki_tak timestamptz` jodo, index mein dono haal gino, aur booking se theek pehle usi transaction mein `UPDATE ... SET haal='radd' WHERE haal='roki' AND roki_tak < now()`.
