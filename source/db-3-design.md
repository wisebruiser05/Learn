# Part 3: Achha Design

## 12. Types aur Constraints: pehredaar

### Kahani
School ke gate par guard: "Bina ID andar nahi. Umar 3 se kam nahi." Galat cheez **andar aane hi mat do**. Constraints = table ke guard.

### Matlab kya hai

| Kaam | Type |
|---|---|
| ginti | `int`, bada ho to `bigint` |
| paisa | `numeric(12,2)` ya paise `bigint` mein |
| text | `text` |
| haan/na | `boolean` |
| waqt | **`timestamptz`** (time zone ke saath), sirf din: `date` |
| bikhri id | `uuid` (`uuidv7()`) |
| tay list | `enum` ya `CHECK` |

- `GENERATED ALWAYS AS IDENTITY` = id munshi khud dega.
- Guard: `NOT NULL`, `UNIQUE`, `CHECK (...)`, `DEFAULT`, `PRIMARY KEY`, `REFERENCES`.

### Code
```sql
CREATE TABLE bachche (
  id     bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  naam   text NOT NULL CHECK (length(naam) >= 2),
  email  text NOT NULL UNIQUE,
  umar   int CHECK (umar BETWEEN 3 AND 20),
  fees   numeric(10,2) NOT NULL DEFAULT 0,
  haal   text NOT NULL DEFAULT 'naya' CHECK (haal IN ('naya', 'pakka')),
  email_chhota text GENERATED ALWAYS AS (lower(email)) STORED
);
INSERT INTO bachche (naam, email, umar) VALUES ('Riya', 'Riya@X.in', 10)
RETURNING id, haal, fees, email_chhota;
```

Guard ne roka:

```sql fail
CREATE TABLE b (naam text NOT NULL, umar int CHECK (umar >= 3));
INSERT INTO b VALUES ('Om', 1);
INSERT INTO b VALUES (NULL, 5);
```

### Line by line
- id nahi diya, khud 1 aaya.
- `email_chhota` = hisaab wala column, khud bharta hai.

### Galti mat karna
Paisa `float` mein mat rakho, 0.1 + 0.2 wali gadbad yahan bhi. Phone number `int` nahi `text` hai: aage ka 0 udd jayega.

### Yaad rakho
Galat data rokna, baad mein dhoondhne se sau guna sasta.

### Practice
Q12.1 `kitaab` table: naam, ISBN (theek 13 akshar, ek hi baar), pages > 0, kab aayi (default aaj).
Q12.2 `10.0/3` float aur numeric mein dekho. `0.1::float + 0.2::float = 0.3`?
Q12.3 `timestamptz` aur `timestamp`: do time zone badal kar dekho.
Q12.4 int id ya uuid? Dono ke 2 fayde.
Q12.5 CHECK jisme do column hon: `khatam > shuru`.

## 13. Rishte: Foreign Keys

### Kahani
- **Ek-ek**: bachcha ↔ uska ID card.
- **Ek-kai**: ek maa, kai bachche.
- **Kai-kai**: bachche ↔ clubs. Ek bachcha kai club mein, ek club mein kai bachche. Beech mein **teesra register** chahiye.

### Matlab kya hai
- **Foreign key** (`REFERENCES`) = "yeh number doosri table mein hona hi chahiye".
- Papa hata to bachche ka kya? `ON DELETE RESTRICT` (roko), `CASCADE` (saath hatao), `SET NULL`.
- Ek-kai: "kai" wali table mein papa ka id. Kai-kai: beech ki table, dono id milakar primary key.

### Code
```sql
CREATE TABLE bachche (id int PRIMARY KEY, naam text NOT NULL);
CREATE TABLE id_card (
  bachcha_id int PRIMARY KEY REFERENCES bachche ON DELETE CASCADE,
  number text NOT NULL UNIQUE);
CREATE TABLE club (id int PRIMARY KEY, naam text NOT NULL UNIQUE);
CREATE TABLE sadasya (
  bachcha_id int REFERENCES bachche ON DELETE CASCADE,
  club_id    int REFERENCES club ON DELETE RESTRICT,
  kab date NOT NULL DEFAULT '2027-01-01',
  PRIMARY KEY (bachcha_id, club_id));

INSERT INTO bachche VALUES (1, 'Riya'), (2, 'Om');
INSERT INTO id_card VALUES (1, 'A-1');
INSERT INTO club VALUES (1, 'Chess'), (2, 'Naach');
INSERT INTO sadasya VALUES (1, 1), (1, 2), (2, 1);

SELECT c.naam, string_agg(b.naam, ', ' ORDER BY b.naam) AS kaun
FROM club c JOIN sadasya s ON s.club_id = c.id
JOIN bachche b ON b.id = s.bachcha_id GROUP BY c.id ORDER BY c.id;

DELETE FROM bachche WHERE id = 1;
SELECT count(*) AS card FROM id_card;
SELECT * FROM sadasya;
```

```sql fail
INSERT INTO sadasya VALUES (99, 1);
```

### Line by line
- `id_card` mein `bachcha_id` hi primary key: ek bachche ka ek hi card.
- Riya gayi to uska card aur club ki lines bhi (CASCADE).
- 99 number ka bachcha hai hi nahi, roka.

### Galti mat karna
Clubs ko ek column mein `'Chess,Naach'` mat likho. Dhoondhna, ginna, sudhaarna sab dard. Aur foreign key par **index khud nahi banta**: PostgreSQL mein khud banao (Chapter 18).

### Yaad rakho
Kai-kai = beech ki table.

### Practice
Q13.1 Library: `kitaab`, `lekhak` (kai-kai), `udhaar` (kaun, kaunsi, kab). Tables banao.
Q13.2 `ON DELETE SET NULL` ka example.
Q13.3 Instagram: user, post, like, follow. Kaunse rishte?
Q13.4 Do dost table: follow jisme khud ko follow na kar sake.
Q13.5 Kai-kai table mein extra column (marks) ka example.

## 14. Normal Forms: ek baat ek jagah

### Kahani
Riya ka phone number 50 jagah likha. Number badla, 49 jagah sudhaara. Ab kaunsa sahi? **Ek baat ek hi jagah likho.** Bas yahi normalization hai.

### Matlab kya hai
- **1NF**: ek khaane mein ek hi cheez. List nahi.
- **2NF**: jab key do column ki ho, har column **poori** key par nirbhar ho, aadhi par nahi.
- **3NF**: column key par nirbhar ho, kisi **doosre column** par nahi.
- Yaad: "**The key, the whole key, and nothing but the key**."
- **Denormalize** = jaan-boojh kar dobara likhna, tezi ke liye. Pehle naapo.

### Code
```sql
CREATE TABLE ganda (order_id int, grahak text, phone text, cheezein text);
INSERT INTO ganda VALUES
  (1, 'Riya', '99', 'pen,copy'), (2, 'Riya', '99', 'bag');

CREATE TABLE grahak (
  id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  naam text NOT NULL, phone text UNIQUE NOT NULL);
CREATE TABLE orders (id int PRIMARY KEY, grahak_id int REFERENCES grahak);
CREATE TABLE items (order_id int REFERENCES orders, naam text,
                    PRIMARY KEY (order_id, naam));

INSERT INTO grahak (naam, phone) SELECT DISTINCT grahak, phone FROM ganda;
INSERT INTO orders
  SELECT order_id, g.id FROM ganda JOIN grahak g USING (phone);
INSERT INTO items
  SELECT order_id, string_to_table(cheezein, ',') FROM ganda;

UPDATE grahak SET phone = '77' WHERE naam = 'Riya';
SELECT o.id, g.phone, i.naam FROM orders o
JOIN grahak g ON g.id = o.grahak_id JOIN items i ON i.order_id = o.id
ORDER BY o.id, i.naam;
```

### Line by line
- `cheezein` list thi (1NF toota). `string_to_table` ne tod kar rows banayi.
- `phone` grahak ki baat hai, order ki nahi (3NF).
- Phone **ek jagah** badla, sab orders mein sahi.

### Galti mat karna
Order mein **us din ka daam** alag likhna galti nahi, zaroori hai! Kal pen ka daam badla to purana bill nahi badalna chahiye. Woh alag baat hai: "bikte waqt ka daam".

### Yaad rakho
Ek baat, ek jagah. Itihaas alag baat hai.

### Practice
Q14.1 Yeh kaunsa form todta hai: `marks(bachcha_id, vishay_id, vishay_naam, number)`?
Q14.2 `bachche(id, naam, pin, sheher)`: pin se sheher pata chalta hai. Theek karo.
Q14.3 `dukaan.sql` ke `order_items` mein kya kami hai (itihaas)? Theek karo.
Q14.4 Kab denormalize karoge? 2 example.

## 15. Transactions: sab ya kuch nahi

### Kahani
Riya ne Om ko 100 rupaye bheje. Riya se kate, tabhi bijli gayi. Om ko mile nahi. Paisa hawa! **Transaction** = dono kaam ek saath, ya **ek bhi nahi**.

### Matlab kya hai
- `BEGIN` ... `COMMIT` (pakka) ya `ROLLBACK` (sab wapas).
- **ACID**: **A**tomic (sab ya kuch nahi), **C**onsistent (niyam nahi tootte), **I**solated (dusre ka adhoora kaam nahi dikhta), **D**urable (COMMIT ke baad bijli jaye to bhi rahe).
- `SAVEPOINT` = beech ka nishaan, wahan tak wapas.
- Akela hukum apne aap ek transaction hai.

### Code
```sql
CREATE TABLE khaata (naam text PRIMARY KEY, rs int CHECK (rs >= 0));
INSERT INTO khaata VALUES ('Riya', 150), ('Om', 0);

BEGIN;
UPDATE khaata SET rs = rs - 100 WHERE naam = 'Riya';
UPDATE khaata SET rs = rs + 100 WHERE naam = 'Om';
COMMIT;
SELECT * FROM khaata ORDER BY naam;

BEGIN;
DELETE FROM khaata;
ROLLBACK;
SELECT count(*) AS bach_gaye FROM khaata;
```

Paisa kam ho to:

```sql fail
BEGIN;
UPDATE khaata SET rs = rs + 100 WHERE naam = 'Om';
UPDATE khaata SET rs = rs - 100 WHERE naam = 'Riya';
SELECT 1;
COMMIT;
SELECT * FROM khaata ORDER BY naam;
```

### Line by line
- Doosre UPDATE ko CHECK ne roka. Uske baad ka sab "aborted".
- `COMMIT` likha par munshi ne `ROLLBACK` kiya! Om ka +100 bhi wapas.

### Galti mat karna
Transaction ke beech mein API call ya email mat karo. Lambi transaction = sab line mein khade. Chhoti rakho.

### Yaad rakho
BEGIN, kaam, COMMIT. Gadbad to ROLLBACK.

### Practice
Q15.1 Order banana: order + items + stock ghatao, ek transaction mein.
Q15.2 SAVEPOINT se ek galat insert ke baad bhi baaki kaam pakka karo.
Q15.3 ACID ka har akshar bank ke example se.
Q15.4 `DELETE` ko pehle BEGIN mein chala kar jaanchne ki aadat dikhao.
Q15.5 COMMIT ke turant baad bijli gayi. Data kaise bacha? (WAL)

## 16. Do log ek saath: Isolation aur Locks

### Kahani
Cinema mein ek hi seat bachi. Riya aur Om dono ne ek saath dekha "khaali hai". Dono ne khareeda. Jhagda! **Lock** = "main dekh raha hoon, tum ruko".

### Matlab kya hai
- **READ COMMITTED** (default): har query pakka hua data dekhti hai. Do query ke beech data badal sakta hai.
- **REPEATABLE READ**: poori transaction ek hi photo dekhe.
- **SERIALIZABLE**: jaise sab ek-ek karke chale. Takraaya to error, **phir se koshish** karo.
- `SELECT ... FOR UPDATE` = row par taala. `NOWAIT` = taala ho to turant error. **`SKIP LOCKED`** = taale wali chhodo (kaam ki line ke liye jaadu).
- **Deadlock** = A, B ka intezaar kare aur B, A ka. Database ek ko maar deta hai. Bachav: hamesha **same kram** mein taala.

### Code
`A` aur `B` = do alag khidkiyan (do `psql`).

```sql fail
CREATE TABLE seat (id int PRIMARY KEY, kiski text);
INSERT INTO seat VALUES (1, NULL), (2, NULL);
-- A:
BEGIN;
SELECT * FROM seat WHERE id = 1 FOR UPDATE;
-- B:
SELECT id FROM seat WHERE id = 1 FOR UPDATE NOWAIT;
SELECT id FROM seat ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED;
-- A:
UPDATE seat SET kiski = 'Riya' WHERE id = 1;
COMMIT;
-- B:
UPDATE seat SET kiski = 'Om' WHERE id = 1 AND kiski IS NULL;
```

Photo wali transaction:

```sql
-- A:
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT count(*) FROM seat;
-- B:
INSERT INTO seat VALUES (3, NULL);
-- A:
SELECT count(*) FROM seat;
COMMIT;
SELECT count(*) FROM seat;
```

### Line by line
- B ko error mila kyunki A ne taala lagaya. `SKIP LOCKED` ne seat 2 di.
- `AND kiski IS NULL` se Om ka UPDATE 0 rows. **Bina taale ka saral bachav**, 0 aaye to "seat gayi" bolo.
- A ko apni photo mein 2 hi dikhe, COMMIT ke baad 3.

### Galti mat karna
"Pehle SELECT se padha, app mein ghataya, phir UPDATE se likha" = beech mein koi aur badal gaya to uska kaam mita (**lost update**). `SET rs = rs - 10` ek hi hukum mein karo.

### Yaad rakho
Padho-phir-likho khatarnaak. Taala ya shart lagao.

### Practice
Q16.1 Lost update do khidkiyon se dikhao, phir theek karo.
Q16.2 `version` column se optimistic lock: purana version ho to 0 rows.
Q16.3 Kaam ki line (job queue): do worker, dono ko alag kaam mile.
Q16.4 SERIALIZABLE mein do doctor: kam se kam ek duty par rahe. Dono ek saath chhutti lein to?
Q16.5 Deadlock kaise hota hai, do bachav.

## 17. Views aur Migrations

### Kahani
Lambi query roz likhni padti hai? Uska **shortcut** bana do = **view**. Aur table ka naksha badalna ho to? Diary mein **number daal kar** likho = **migration**.

### Matlab kya hai
- **View** = saved query. Har baar taaza chalti hai.
- **Materialized view** = saved **jawab**. Tez, par purana ho sakta hai. `REFRESH` karo.
- **Migration** = `001_...sql`, `002_...sql`, kram se, git mein. Tools: Alembic, Flyway, Prisma.

### Code
```sql
\i dukaan.sql
CREATE VIEW bill AS
  SELECT o.id, g.naam, sum(i.kitne * s.rs) AS rs
  FROM orders o JOIN grahak g ON g.id = o.grahak_id
  JOIN order_items i ON i.order_id = o.id
  JOIN saaman s ON s.id = i.saaman_id
  GROUP BY o.id, g.naam;
SELECT * FROM bill WHERE rs > 150 ORDER BY id;

CREATE MATERIALIZED VIEW mahina AS
  SELECT to_char(kab, 'YYYY-MM') AS m, count(*) AS n FROM orders GROUP BY m;
INSERT INTO orders VALUES (106, 4, '2027-02-20');
SELECT * FROM mahina ORDER BY m;
REFRESH MATERIALIZED VIEW mahina;
SELECT * FROM mahina ORDER BY m;

ALTER TABLE grahak ADD COLUMN phone text;
ALTER TABLE grahak RENAME COLUMN sheher TO shahar;
```

### Line by line
- Pehli baar February = 2 (purana jawab), REFRESH ke baad 3.
- `ALTER TABLE` = naksha badlo, data rehta hai.

### Galti mat karna
Chalti app mein column ka naam seedha badla to purana code toot jayega. **Teen kadam**: naya column jodo aur dono mein likho → code naya padhe → purana hatao.

### Yaad rakho
View = shortcut. Migration = number wali diary.

### Practice
Q17.1 View: har grahak ka kul kharcha.
Q17.2 Materialized view ko bina rokawat refresh (`CONCURRENTLY`). Kya chahiye?
Q17.3 Bhari table mein `NOT NULL` column jodo. Kaise?
Q17.4 Chala hua migration badalna kyun mana?

## Revision Test 3

R3.1 `text` ya `int`: phone, PIN code, umar, roll number "007"?
R3.2 Kai-kai rishta kaise banta hai?
R3.3 3NF ek line mein, galat example ke saath.
R3.4 `COMMIT` likha par `ROLLBACK` hua. Kyun?
R3.5 `FOR UPDATE SKIP LOCKED` kahan kaam aata hai?
R3.6 View aur materialized view ka farak.

## Project 3: Cinema Booking

**Goal:** Ek hi seat do logon ko **kabhi** na bike, chahe 100 log ek saath aayein.

Tables khud design karo: film, show, seat, booking. Phir `python` se 20 log ek saath same 5 seat par toot padein.

**Kaise dikhega:**

```text
Koshish: 20, mili: 5, mana: 15
Seat A1: 1 booking
Seat A2: 1 booking
Seat A3: 1 booking
Seat A4: 1 booking
Seat A5: 1 booking
```

**Niyam:**

- Rok **database** mein ho, sirf Python ke `if` mein nahi.
- Booking + payment ek transaction.
- Raddi (cancel) seat dobara bik sake.
- Ek show do baar ek hi hall mein ek saath na ho.

**Steps:**

1. Tables aur guard.
2. "Ek show + ek seat = ek zinda booking" ka niyam.
3. Python mein 20 thread, har ek ka apna connection.
4. Ginti karke saabit karo.

**Extra challenge:** Seat 5 minute ke liye "roki" ja sake, waqt gaya to khud khaali.
