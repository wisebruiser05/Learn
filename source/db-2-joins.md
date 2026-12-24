# Part 2: Kai Tables

## 7. JOIN: do register milao

### Kahani
Ek register mein order par likha "grahak number 1". Doosre register mein number 1 = Riya. Dono register **saath rakh kar** padhna = **JOIN**.

### Matlab kya hai
- `JOIN ... ON a.x = b.y` = jahan number mile wahan do lines jodo.
- **INNER JOIN** (sirf `JOIN`) = dono taraf mile tabhi.
- **LEFT JOIN** = baayein wale **sab**, daayein na mile to NULL.
- Chhota naam: `orders o`.

### Code
```sql
\i dukaan.sql
SELECT o.id, g.naam, o.kab
FROM orders o
JOIN grahak g ON g.id = o.grahak_id
ORDER BY o.id;

SELECT g.naam, count(o.id) AS orders
FROM grahak g
LEFT JOIN orders o ON o.grahak_id = g.id
GROUP BY g.id
ORDER BY orders DESC, g.naam;
```

### Line by line
- Kabir ka koi order nahi. JOIN hota to woh gayab, LEFT JOIN ne 0 ke saath dikhaya.
- `count(o.id)` NULL nahi ginta. `count(*)` likhte to Kabir ka 1 aata, galat!

### Galti mat karna
LEFT JOIN ke baad `WHERE o.kab > '2027-02-01'` lagaya to NULL wali rows kat gayi, chupke se INNER JOIN ban gaya. Shart ko **`ON` mein** rakho.

### Yaad rakho
JOIN = dono taraf. LEFT = baayan poora.

### Practice
Q7.1 Har order item: order number, cheez ka naam, kitne.
Q7.2 Kaunsa saaman kabhi nahi bika? (Data mein naya saaman jodo pehle.)
Q7.3 Pune ke grahak ke orders.
Q7.4 February ke orders ki ginti har grahak ke liye, 0 wale bhi.
Q7.5 `ON` bhool kar `CROSS JOIN` karo: 5 grahak x 6 saaman. Kitni rows? Kab kaam aata hai?

## 8. Teen-chaar register aur khud se JOIN

### Kahani
Bill banana hai: order → grahak ka naam, order → items → saaman ka daam. Chaar register ki **chain**. Rassi ki tarah ek-ek gaanth.

### Matlab kya hai
- JOIN ke baad JOIN likhte jao.
- **Self join** = table ka khud se milna (dost-dost, boss-karmchari). Do naam do.
- `FULL JOIN` = dono taraf ke sab.
- `UNION` = do jawab upar-neeche jodo (dobara wale hata kar). `UNION ALL` = sab rakho, tez.

### Code
```sql
\i dukaan.sql
SELECT o.id, g.naam, sum(i.kitne * s.rs) AS bill
FROM orders o
JOIN grahak g      ON g.id = o.grahak_id
JOIN order_items i ON i.order_id = o.id
JOIN saaman s      ON s.id = i.saaman_id
GROUP BY o.id, g.naam
ORDER BY bill DESC;

SELECT a.naam, b.naam AS padosi, a.sheher
FROM grahak a
JOIN grahak b ON a.sheher = b.sheher AND a.id < b.id;

SELECT naam FROM grahak WHERE umar > 30
UNION ALL
SELECT naam FROM saaman WHERE rs > 100;
```

### Line by line
- `i.kitne * s.rs` = har item ka daam, phir order ka jod.
- `a.id < b.id` = Riya-Zoya ek hi baar, Zoya-Riya nahi, Riya-Riya bhi nahi.

### Galti mat karna
Do "kai" wali tables ek saath jodi (order ke items **aur** order ke payments) to rows **guna** ho jaati hain, jod dugna! Pehle alag-alag jod nikaalo, phir join (Chapter 10).

### Yaad rakho
Ek-ek gaanth. Jod dugna lage to join dekho.

### Practice
Q8.1 Har grahak ne kul kitna kharcha kiya? Kabir 0.
Q8.2 Har type ki kul kamaai.
Q8.3 Riya ne kya-kya khareeda (bina dobara)?
Q8.4 `karmchari(id, naam, boss_id)`: har ek ke saath boss ka naam. Sabse bade boss ka bhi dikhe.
Q8.5 Order 101 ko do payment (50, 80) do. `orders + items + payments` join karke jod dekho. Kyun galat?

## 9. Subquery: sawaal ke andar sawaal

### Kahani
"**Sabse mehngi cheez** kisne khareedi?" Pehle pata karo sabse mehngi kaunsi, phir kisne. Pehla sawaal doosre ke **pet mein**.

### Matlab kya hai
- Ek value: `WHERE rs > (SELECT avg(rs) FROM saaman)`.
- List: `WHERE id IN (SELECT ...)`.
- **`EXISTS (...)`** = koi ek bhi mila? NULL se surakshit, aksar tez.
- **Correlated** = andar wala bahar ki row dekhta hai.
- `LATERAL` = har row ke liye andar wali query, "har grahak ke aakhri 2 order".

### Code
```sql
\i dukaan.sql
SELECT naam, rs FROM saaman WHERE rs > (SELECT avg(rs) FROM saaman);

SELECT naam FROM grahak g
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.grahak_id = g.id);

SELECT s.type, s.naam, s.rs FROM saaman s
WHERE s.rs = (SELECT max(rs) FROM saaman x WHERE x.type = s.type)
ORDER BY s.type;

SELECT g.naam, aakhri.id, aakhri.kab
FROM grahak g
CROSS JOIN LATERAL (
  SELECT id, kab FROM orders o WHERE o.grahak_id = g.id
  ORDER BY kab DESC LIMIT 1) aakhri
ORDER BY g.naam;
```

### Line by line
- `SELECT 1` = kya dikhana hai farak nahi, bas "hai ya nahi".
- `x.type = s.type`: andar wala bahar ki row ka type dekh raha hai.

### Galti mat karna
`=` ke saath subquery ne 2 row de di to error. Pakka karo ek hi aaye, ya `IN` lo.

### Yaad rakho
"Hai ya nahi" = EXISTS.

### Practice
Q9.1 Sabse mehngi cheez kis grahak ne khareedi?
Q9.2 Jin cheezon ka daam apne type ke ausat se zyada hai.
Q9.3 Jo cheezein order 101 aur 104 dono mein hain.
Q9.4 Q7.2 ko `NOT EXISTS` se.
Q9.5 LATERAL se har type ki 2 sabse mehngi cheezein.

## 10. CTE: kadam-kadam sawaal

### Kahani
Lamba sawaal ek saans mein = koi nahi samjha. "**Pehle** har order ka bill nikaalo. **Phir** har grahak ka. **Phir** sabse bada." Har kadam ka naam = **CTE** (`WITH`).

### Matlab kya hai
- `WITH bill AS (SELECT ...) SELECT ... FROM bill`.
- Kai kadam comma se.
- **`WITH RECURSIVE`** = khud ko bulaye. Pedh (tree), boss ki chain, ginti.

### Code
```sql
\i dukaan.sql
WITH bill AS (
  SELECT order_id, sum(kitne * rs) AS rs
  FROM order_items JOIN saaman ON saaman.id = saaman_id
  GROUP BY order_id
), grahak_ka AS (
  SELECT grahak_id, sum(rs) AS kul, count(*) AS orders
  FROM orders JOIN bill ON bill.order_id = orders.id
  GROUP BY grahak_id
)
SELECT naam, orders, kul FROM grahak_ka JOIN grahak ON id = grahak_id
WHERE kul > 100 ORDER BY kul DESC;

CREATE TABLE folder (id int, naam text, papa int);
INSERT INTO folder VALUES (1,'ghar',NULL), (2,'photo',1),
  (3,'goa',2), (4,'gaane',1);

WITH RECURSIVE pedh AS (
  SELECT id, naam AS raasta, 0 AS gehra FROM folder WHERE papa IS NULL
  UNION ALL
  SELECT f.id, p.raasta || '/' || f.naam, p.gehra + 1
  FROM folder f JOIN pedh p ON f.papa = p.id
)
SELECT raasta, gehra FROM pedh ORDER BY raasta;
```

### Line by line
- Recursive: upar wala hissa = shuruaat (jad). Neeche wala = "jo mila, uske bachche laao". Naya kuch na mile to ruk jao.

### Galti mat karna
Data mein gol chakkar (A ka papa B, B ka papa A) ho to recursive **kabhi nahi rukega**. `CYCLE id SET ghooma USING raste` lagao, ya gehrai ki had rakho.

### Yaad rakho
WITH = kadam ka naam. RECURSIVE = pedh.

### Practice
Q10.1 CTE se: ausat bill se bade orders.
Q10.2 Recursive se 1 se 10 tak ginti aur unke square.
Q10.3 `folder` mein 3 (goa) se upar jad tak ka raasta.
Q10.4 January ke saare din, har din ke orders ki ginti (`generate_series`), sirf 4 se 10 January.
Q10.5 Data badalne wala CTE: 105 ke items hatao aur unhe `hataye` table mein daalo, ek hi query.

## 11. Window functions: dher, par rows zinda

### Kahani
GROUP BY = poori class ko ek number bana do. **Window** = har bachcha apni jagah khada rahe, bas uske sar par likh do: "class mein 3rd", "ab tak ka jod 45".

### Matlab kya hai
- `kaam() OVER (PARTITION BY dher ORDER BY kram)`.
- `row_number` = 1,2,3. `rank` = barabar walon ka same, phir gap (1,1,3). `dense_rank` = bina gap (1,1,2).
- `lag`/`lead` = pichhli/agli row. `sum() OVER (ORDER BY ...)` = chalta jod.

### Code
```sql
\i dukaan.sql
SELECT naam, type, rs,
  rank() OVER (PARTITION BY type ORDER BY rs DESC) AS number,
  round(100 * rs / sum(rs) OVER (PARTITION BY type)) AS pratishat
FROM saaman ORDER BY type, number;

CREATE TABLE bikri (din date, rs int);
INSERT INTO bikri VALUES ('2027-01-01', 100), ('2027-01-02', 150),
  ('2027-01-03', 90), ('2027-01-04', 200);

SELECT din, rs, sum(rs) OVER w AS ab_tak, rs - lag(rs) OVER w AS badla,
  round(avg(rs) OVER (w ROWS 1 PRECEDING)) AS do_din_ausat
FROM bikri WINDOW w AS (ORDER BY din);
```

### Line by line
- `PARTITION BY type` = har type ka apna muqabla.
- `lag(rs)` pehle din NULL, kal tha hi nahi.
- `ROWS 1 PRECEDING` = yeh aur pichhli row.
- `WINDOW w AS` = ek hi khidki ko naam, baar-baar mat likho.

### Galti mat karna
`WHERE rank() OVER (...) = 1` nahi chalta, window WHERE ke **baad** banti hai. CTE mein rank nikaalo, bahar chhaanto. Interview ka pakka sawaal!

### Yaad rakho
GROUP BY rows ko jodta hai, OVER rows ko rakhta hai.

### Practice
Q11.1 Har type ki sabse mehngi cheez (rank se).
Q11.2 Har grahak ka pehla order.
Q11.3 Kul bikri mein har cheez ka pratishat.
Q11.4 `row_number`, `rank`, `dense_rank` ek saath 90, 90, 80 par.
Q11.5 Lagataar din (streak): (1, 2, 3, 7, 8) January aaya. Har streak ki lambai.
Q11.6 `bikri` mein pichhle din se bikri kam kab hui?

## Revision Test 2

R2.1 INNER, LEFT, FULL, CROSS: ek-ek line.
R2.2 LEFT JOIN mein `count(*)` kyun galat?
R2.3 `NOT IN` aur `NOT EXISTS`: kaunsa aur kyun?
R2.4 CTE aur subquery: kab kya?
R2.5 Har sheher ka sabse bada (umar mein) grahak.
R2.6 `rank()` ko seedha WHERE mein kyun nahi?

## Project 2: Quiz Leaderboard

**Goal:** Bachche quiz dete hain. Leaderboard, sudhaar aur streak nikaalo, sab SQL se.

`bachche(id, naam)`, `quiz(id, vishay)`, `koshish(bachcha_id, quiz_id, din, score)`. Ek bachcha ek quiz kai baar de sakta hai.

**Kaise dikhega:**

```text
 number | naam | kul | quiz | streak
--------+------+-----+------+--------
      1 | Riya | 185 |    2 |      3
      2 | Om   | 170 |    2 |      1
      2 | Zoya | 170 |    2 |      2
      4 | Ali  |   0 |    0 |      0
```

**Niyam:**

- Har quiz ka sirf **sabse achha** score gino.
- Barabar score = barabar number, agla number chhoote.
- Jisne koi quiz nahi diya woh bhi dikhe.
- `streak` = sabse lambi lagataar dinon ki line.

**Steps:**

1. Har bachche-quiz ka sabse achha score.
2. Uska jod aur rank.
3. Streak alag CTE mein.
4. Sab jodo.

**Extra challenge:** Har koshish ke saath "pichhli baar se kitna behtar" dikhao.
