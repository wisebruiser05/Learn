# Part 3: SQL

## SQL kahan chalayenge

Company mein data database mein rehta hai, aur analyst ka sabse zyada samay SQL mein jaata hai. Yahan hum **DuckDB** use karte hain: ek chhota database jo Python ke andar chalta hai, server nahi chahiye. Iska SQL PostgreSQL ke kaafi paas hai. Jo cheez sirf DuckDB mein hai, wahan **(DuckDB)** likha hai, aur PostgreSQL ya MySQL ka roop saath diya hai.

```python lib=sqlkit.py
"""Riya Mart ki table par SQL chalao (DuckDB, bina server ke)."""
import duckdb
from riyamart import saaf

db = duckdb.connect()
for _naam, _t in saaf().items():
    db.register(f"_{_naam}", _t)
    db.execute(f"CREATE TABLE {_naam} AS SELECT * FROM _{_naam}")
db.execute("""
CREATE VIEW bikri AS                -- sirf pahunche hue order ki lines
SELECT o.order_id, o.grahak_id, o.tareekh, i.saaman_id, i.kitne,
       i.kitne * i.daam * (1 - o.chhoot / 100.0) AS rakam
FROM orders o JOIN items i ON i.order_id = o.order_id
WHERE o.haal = 'pahuncha'""")


def q(sql, n=12):
    """Query chalao, table chhapo (pehli n row)."""
    t = db.sql(sql).df()
    for c in t.select_dtypes("datetime"):
        if (t[c].dropna() == t[c].dropna().dt.normalize()).all():
            t[c] = t[c].dt.strftime("%Y-%m-%d")
    for c in t.select_dtypes("float"):            # 251.0 ko 251 dikhao
        if (t[c].dropna() % 1 == 0).all():
            t[c] = t[c].astype("Int64")
    t = t.astype(object).where(t.notna(), "NULL")
    print(t.head(n).to_string(index=False))
    if len(t) > n:
        print(f"... kul {len(t)} rows")
```

Paanch cheezein milengi: table `grahak`, `saaman`, `orders`, `items`, aur ek **view** `bikri`. View = save ki hui query, table jaisi dikhti hai. `bikri` mein sirf pahunche hue order ki lines hain, isliye har query mein `haal = 'pahuncha'` bhoolne ka darr nahi. Company mein bhi aisi ek "sahi bikri" wali view banwao.

SQL bilkul naya hai to Databases book ke Chapter 1 se 11 pehle padho. Yahan hum analyst ke sawaal par tez chalenge.

## 9. SELECT se GROUP BY: school ki assembly

### Kahani
Assembly mein principal bolti hain: "sirf class 5 ke bachche, section ke hisaab se line banao, har line mein gino, jis line mein 30 se zyada hain woh aage aaye, lambi line pehle". Ek hi saans mein paanch hukum. SQL query bhi aisa hi ek hukum hai, aur bachche usi kram mein chalte hain jis kram mein kaam ho sakta hai, jis kram mein bola gaya us mein nahi.

### Matlab kya hai

| Clause | Kaam | Asli kram |
|---|---|---|
| `FROM` / `JOIN` | kaunsi table | 1 |
| **WHERE** | rows chhaano | 2 |
| **GROUP BY** | dher banao | 3 |
| **HAVING** | dher chhaano | 4 |
| `SELECT` | column aur hisaab | 5 |
| **ORDER BY** | kram | 6 |
| **LIMIT** | pehli kuch | 7 |

- **Order of execution** (asli kram) yaad ho to aadhe error samajh aa jaate hain. `WHERE` dher banne se pehle chalta hai, isliye usme `sum()` nahi aa sakta. Uske liye `HAVING`.
- **CASE WHEN ... THEN ... ELSE ... END** = SQL ka if. Analyst ka sabse kaam ka auzaar: shart wali ginti isi se banti hai.
- **NULL** = pata nahi. Zero nahi, khaali text bhi nahi. `= NULL` kabhi sach nahi hota, `IS NULL` likho.
- `count(*)` = rows. `count(x)` = jin rows mein x NULL nahi. `count(DISTINCT x)` = alag-alag x.

### Code
Pehli query: shart, kram, had:

```ml
from sqlkit import q

q("""
SELECT order_id, tareekh, payment, chhoot
FROM orders
WHERE haal = 'wapas' AND chhoot >= 10
  AND tareekh >= DATE '2026-01-01'
ORDER BY tareekh DESC, order_id
LIMIT 3
""")
```

Asli sawaal: "2026 mein kis payment par sabse zyada order bigadte hain?" Bigda = cancel ya wapas:

```ml
from sqlkit import q

q("""
SELECT payment,
       count(*)                  AS orders,
       count(DISTINCT grahak_id) AS grahak,
       sum(CASE WHEN haal = 'pahuncha' THEN 0 ELSE 1 END) AS bigde,
       round(100.0 * avg(CASE WHEN haal = 'pahuncha' THEN 0 ELSE 1 END),
             1)                  AS bigde_pct
FROM orders
WHERE tareekh >= DATE '2026-01-01'
GROUP BY payment
HAVING count(*) >= 400
ORDER BY bigde_pct DESC
""")
```

Mahine ki bikri, analyst ki roz ki query. `GROUP BY 1` = SELECT ka pehla column:

```ml
from sqlkit import q

q("""
SELECT date_trunc('month', tareekh) AS mahina,
       count(DISTINCT order_id)     AS orders,
       round(sum(rakam))            AS bikri,
       round(sum(rakam) / count(DISTINCT order_id)) AS aov
FROM bikri
WHERE tareekh >= DATE '2026-09-01' AND tareekh < DATE '2027-01-01'
GROUP BY 1
ORDER BY 1
""")
```

NULL ke teen jaal, chhoti table par:

```ml
from sqlkit import q

q("""
SELECT count(*) AS rows, count(marks) AS bhare,
       avg(marks) AS average, sum(marks) / count(*) AS khaali_ko_zero
FROM (VALUES ('Riya', 10), ('Aman', NULL), ('Zoya', 20)) t(naam, marks)
""")
q("""
SELECT count(*) FILTER (WHERE marks <> 10)          AS das_nahi,
       count(*) FILTER (WHERE marks <> 10 OR marks IS NULL) AS sahi,
       count(*) FILTER (WHERE 5 NOT IN (1, marks))   AS not_in
FROM (VALUES (10), (NULL), (20)) t(marks)
""")
```

Aur `WHERE` mein `sum` likha to:

```ml fail
from sqlkit import q

q("SELECT payment FROM orders WHERE count(*) > 400 GROUP BY payment")
```

### Line by line
- `100.0 *` mein `.0` jaan-boojh kar hai. PostgreSQL mein `7 / 2` = 3 aata hai (poora number / poora number). DuckDB mein 3.5. Percent hamesha 0 aa raha ho to wajah yahi hai. `100.0 *` har jagah sahi chalta hai.
- UPI 11.2%, COD 9.2%. Do point ka farak hai. "UPI kharab hai" mat likho: yeh kismat bhi ho sakti hai, jaanch Chapter 23 mein.
- `avg(CASE ... 0 ELSE 1)` seedha rate deta hai, kyunki 0 aur 1 ka average hi hissa hota hai. Yeh pattern ratt lo.
- `aov` October mein 757 aur November mein 551. `sum(rakam) / count(DISTINCT order_id)` likha, `avg(rakam)` nahi. `avg(rakam)` ek **line** ka average deta, order ka nahi.
- `tareekh < DATE '2027-01-01'` likha, `<= '2026-12-31'` nahi. Column mein samay bhi ho to 31 December dopahar ka order `<=` se chhoot jaata hai.
- NULL wali table: average 15 hai (sirf bhare hue), khaali ko 0 maano to 10. Dono sahi ho sakte hain, tum tay karo aur likho.
- `marks <> 10` ne sirf 1 diya: NULL wali row na barabar maani gayi, na alag. `NOT IN` mein bhi NULL aate hi woh row gayab. Subquery ke saath `NOT IN` se bacho, `NOT EXISTS` lo.

`FILTER (WHERE ...)` PostgreSQL aur DuckDB mein hai. MySQL mein `sum(CASE WHEN ... THEN 1 ELSE 0 END)` likho, jo har jagah chalta hai.

### Galti mat karna
- Live database par `SELECT *` bina `LIMIT` ke mat chalao. BigQuery jaisi jagah par `LIMIT` se kharch kam nahi hota: jitne column padhe utna paisa. Column naam se maango.
- `HAVING` mein woh shart mat likho jo `WHERE` mein aa sakti hai. Pehle chhaano, phir dher banao: tez bhi, saaf bhi.
- GROUP BY mein na hone wala column SELECT mein daala to PostgreSQL error dega. Purane MySQL ne chup-chaap koi bhi ek value de di thi. Error achha hai.

**Interview mein:** "WHERE aur HAVING ka farak" aur "asli kram bolo" lagbhag pakke sawaal hain.

### Yaad rakho
FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT. Rate = 0 aur 1 ka average.

### Practice
Q9.1 2025 aur 2026 ke orders saal ke hisaab se: ginti, alag grahak, cancel %.
Q9.2 `chhoot` ke har slab par pahunche hue order ka AOV nikaalo (`bikri` view aur `orders` table).
Q9.3 Hafte ke kis din sabse zyada order aate hain? DuckDB mein `dayname(tareekh)`. Ginti ke saath hissa % bhi do.
Q9.4 Kaunse grahak ke 40 se zyada order hain? Unke cancel bhi dikhao, order ki ginti se sort karke.
Q9.5 Yeh query galat kyun hai, sudharo: `SELECT payment, count(*) AS n FROM orders WHERE n > 500 GROUP BY payment`.

## 10. JOIN aur CTE: do class ki list milao

### Kahani
PT teacher ke paas cricket team ki list hai, music teacher ke paas gaane walon ki. "Dono mein kaun hai?" ek list se milao. "Cricket mein kaun hai jo gaata nahi?" yeh doosra sawaal hai. Aur agar music teacher ne Riya ka naam do baar likh diya ho, to milane par Riya do baar aayegi, aur Riya ko do jersey mil jaayegi. Join ki zyadatar galti yahi do jersey wali hai.

### Matlab kya hai
- **INNER JOIN** = dono mein jo mile.
- **LEFT JOIN** = baayein ke sab, daayein ka mila to bharo, nahi to NULL.
- **Anti join** = baayein ke woh jo daayein mein **nahi** hain. `LEFT JOIN ... WHERE daayein.id IS NULL` ya `NOT EXISTS`.
- **Row explosion** (fan-out) = daayein ek key kai baar ho to baayein ki row dohra jaati hai, aur `sum` badh jaata hai.
- **Subquery** = query ke andar query.
- **CTE** (`WITH naam AS (...)`) = query ke tukde ko naam dena. Upar se neeche padhi jaati hai, isliye review aasaan.
- **UNION ALL** = do query ke nateeje neeche-neeche. **UNION** dohri rows hata bhi deta hai (dheema, aur kabhi-kabhi galat).

### Code
Shehar ki bikri. `bikri` mein shehar nahi hai, `grahak` mein hai:

```ml
from sqlkit import q

q("""
SELECT g.shehar, count(DISTINCT b.order_id) AS orders,
       round(sum(b.rakam)) AS bikri
FROM bikri b
JOIN grahak g ON g.grahak_id = b.grahak_id
GROUP BY g.shehar
ORDER BY bikri DESC
""")
```

Anti join: kaun juda par kabhi order nahi kiya? Marketing ki list yahi hai:

```ml
from sqlkit import q

q("""
SELECT g.zariya, count(*) AS sab,
       count(*) FILTER (WHERE o.grahak_id IS NULL) AS kabhi_nahi
FROM grahak g
LEFT JOIN (SELECT DISTINCT grahak_id FROM orders) o
       ON o.grahak_id = g.grahak_id
GROUP BY g.zariya
ORDER BY sab DESC
""")
q("""
SELECT count(*) AS kabhi_nahi
FROM grahak g
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.grahak_id = g.grahak_id)
""")
```

LEFT JOIN ka sabse aam jaal: shart kahan likhi, `ON` mein ya `WHERE` mein?

```ml
from sqlkit import q

for jagah in ("ON o.grahak_id = g.grahak_id AND o.haal = 'wapas'",
              "ON o.grahak_id = g.grahak_id WHERE o.haal = 'wapas'"):
    q(f"""SELECT count(DISTINCT g.grahak_id) AS grahak,
                 count(o.order_id) AS wapas
          FROM grahak g LEFT JOIN orders o {jagah}""")
```

Row explosion, aur uska ilaaj. Har order par Rs 30 delivery fee maan lo:

```ml
from sqlkit import q

q("""
WITH fee AS (SELECT order_id, 30 AS fee FROM orders),
lines AS (SELECT order_id, count(*) AS line FROM items GROUP BY 1)
SELECT (SELECT sum(fee) FROM fee)                          AS sahi,
       (SELECT sum(fee) FROM fee JOIN items USING (order_id)) AS galat,
       (SELECT sum(fee) FROM fee JOIN lines USING (order_id)) AS theek
""")
```

CTE se kadam-kadam: 2026 ke kaunse mahine saal ke average se upar the?

```ml
from sqlkit import q

q("""
WITH mahina AS (                          -- 1. ek row = ek mahina
    SELECT date_trunc('month', tareekh) AS m, sum(rakam) AS bikri
    FROM bikri
    WHERE tareekh >= DATE '2026-01-01'
    GROUP BY 1
),
ausat AS (                                -- 2. ek hi row
    SELECT avg(bikri) AS a FROM mahina
)
SELECT m, round(bikri) AS bikri, round(bikri / a, 2) AS ausat_ka
FROM mahina CROSS JOIN ausat              -- 3. milao aur chhaano
WHERE bikri > a
ORDER BY bikri DESC
""")
q("""
SELECT 'cancel' AS kya, count(*) AS n FROM orders WHERE haal = 'cancel'
UNION ALL
SELECT 'wapas', count(*) FROM orders WHERE haal = 'wapas'
""")
```

### Line by line
- `kabhi_nahi` ka jod 61 hai, aur `NOT EXISTS` ne bhi 61 diya. Do raaste, ek jawab: bharosa. Yeh Chapter 3 wale 61 hi hain.
- `(SELECT DISTINCT grahak_id FROM orders)` isliye likha ki har grahak ki ek hi row aaye. Seedha `orders` jodte to 40 order wala grahak `sab` mein 40 baar ginta.
- Shart `ON` mein: 600 grahak bache, wapas 208. Shart `WHERE` mein: sirf 158 grahak. `WHERE` NULL wali row ko hata deta hai, aur LEFT JOIN chupke se INNER ban jaata hai.
- Fee: sahi 144000, galat 332940. Do guna se zyada, aur koi error nahi aaya. `theek` mein `items` ko pehle order ke **grain** par laaye, phir joda.
- May se October tak sab mahine saal ke average se upar the, September bas thoda sa.
- `USING (order_id)` = dono table mein column ka naam same ho to chhota roop.

**Join se pehle ki 20 second ki jaanch**, har baar:

```text
1. Daayein wali table mein key dohri hai?
   SELECT key, count(*) FROM t GROUP BY key HAVING count(*) > 1
2. Join se pehle kitni row, baad mein kitni?
3. Kitni row ko jodi nahi mili (NULL)?
4. Kul bikri join se pehle = join ke baad?
```

### Galti mat karna
- `SELECT DISTINCT` se explosion mat chhupao. Rows theek dikhengi par `sum` pehle hi bigad chuka hoga. Kaaran dhoondo.
- `UNION` se do din ki bikri jodi aur dono din Rs 500 the: ek row gayab. Data jodna ho to `UNION ALL`.
- 8 level ki subquery mat likho. Ek CTE = ek kaam, naam aisa jo batae row kya hai (`grahak_mahina`, `t2` nahi).

**Interview mein:** "Do table mein 5 aur 3 row hain, inner join ka max aur min kitna?" Max 15 (sab key same), min 0. LEFT JOIN ka max bhi 15, min 5.

### Yaad rakho
Join se pehle key gino, baad mein rows gino. LEFT JOIN ki shart ON mein.

### Practice
Q10.1 Har category ki 2026 ki bikri aur munafa. `bikri` view, `saaman` se `laagat` lo.
Q10.2 Kaunse product ek bhi baar December 2026 mein Indore mein nahi bike? Anti join se.
Q10.3 `grahak` mein galti se id 5 do baar aa gayi maan lo (`UNION ALL` se). Shehar wali bikri kitni badh jaati hai? Dikhao aur jaanch wali query bhi likho.
Q10.4 Har shehar ke liye: sab grahak, kam se kam 1 pahunche order wale, aur kisi ne wapas kiya ho aise grahak. Ek hi query mein.
Q10.5 5 row aur 3 row wali table ke LEFT JOIN se 7 rows aayi. Kaise ho sakta hai? Chhoti table banakar dikhao.

## 11. Window functions: race ki line

### Kahani
Race khatam hui. `GROUP BY` waala teacher sirf bolta hai "class 5 ka best time 12 second". Bachche gayab, ek number bacha. `Window` wali teacher har bachche ko uski jagah khada rakhti hai aur uske haath mein parchi deti hai: "tum teesre ho, aage wale se 0.4 second peeche, ab tak ki team ka jod itna". Row zinda rehti hai, aur aas-paas ki khabar mil jaati hai.

### Matlab kya hai
`function() OVER (PARTITION BY dher ORDER BY kram ROWS ...)`. **PARTITION BY** = kis dher ke andar, **ORDER BY** = kis kram mein, **frame** (`ROWS BETWEEN`) = kitni row dekho.

| Function | Deta kya hai |
|---|---|
| **row_number()** | 1, 2, 3, 4 (barabar walon mein bhi alag) |
| **rank()** | 1, 2, 2, 4 |
| **dense_rank()** | 1, 2, 2, 3 |
| **lag(x)** / **lead(x)** | pichhli / agli row ka x |
| `sum(x) OVER (ORDER BY ...)` | **running total**, ab tak ka jod |
| `avg(x) OVER (... ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)` | **moving average** |
| `x / sum(x) OVER ()` | **percent of total** |
| **ntile(4)** | 4 barabar dher |
| **QUALIFY** | window ke nateeje par shart |

### Code
Barabar marks par teen tareeke:

```ml
from sqlkit import q

q("""
SELECT naam, marks,
       row_number() OVER (ORDER BY marks DESC, naam) AS row_number,
       rank()       OVER (ORDER BY marks DESC) AS rank,
       dense_rank() OVER (ORDER BY marks DESC) AS dense_rank
FROM (VALUES ('Riya', 95), ('Aman', 90), ('Zoya', 90), ('Dev', 80))
     t(naam, marks)
ORDER BY marks DESC, naam
""")
```

Ek hi query mein growth, running total, moving average, hissa:

```ml
from sqlkit import q

q("""
WITH m AS (
    SELECT date_trunc('month', tareekh) AS mahina, sum(rakam) AS bikri
    FROM bikri WHERE tareekh >= DATE '2026-01-01' GROUP BY 1
)
SELECT mahina, round(bikri) AS bikri,
       round(100 * (bikri / lag(bikri) OVER (ORDER BY mahina) - 1), 1)
           AS mom_pct,
       round(sum(bikri) OVER (ORDER BY mahina)) AS ab_tak,
       round(avg(bikri) OVER (ORDER BY mahina
             ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)) AS teen_mahine,
       round(100 * bikri / sum(bikri) OVER (), 1) AS hissa_pct
FROM m ORDER BY mahina
""")
```

Ek grahak ke do order ke beech kitne din? `date_diff` **(DuckDB)**, PostgreSQL mein DATE column par `tareekh - lag(tareekh)`:

```ml
from sqlkit import q

q("""
SELECT order_id, tareekh,
       row_number() OVER w AS kaunsa,
       date_diff('day', lag(tareekh) OVER w, tareekh) AS gap_din
FROM orders
WHERE grahak_id = 5
WINDOW w AS (PARTITION BY grahak_id ORDER BY tareekh, order_id)
ORDER BY kaunsa LIMIT 4
""")
```

Har category ka number 1. `QUALIFY` DuckDB, BigQuery aur Snowflake mein hai:

```ml
from sqlkit import q

q("""
SELECT s.category, s.saaman, round(sum(b.rakam)) AS bikri
FROM bikri b JOIN saaman s USING (saaman_id)
GROUP BY 1, 2
QUALIFY row_number() OVER (PARTITION BY s.category
                           ORDER BY sum(b.rakam) DESC, s.saaman) = 1
ORDER BY bikri DESC
""")
q("""                                     -- har database mein chalega
WITH t AS (
    SELECT s.category, s.saaman, sum(b.rakam) AS bikri,
           row_number() OVER (PARTITION BY s.category
               ORDER BY sum(b.rakam) DESC, s.saaman) AS r
    FROM bikri b JOIN saaman s ON s.saaman_id = b.saaman_id
    GROUP BY s.category, s.saaman
)
SELECT category, saaman, round(bikri) AS bikri
FROM t WHERE r = 1 ORDER BY bikri DESC LIMIT 2
""")
```

"Kitne grahak se aadhi bikri aati hai?" `ntile` se 10 dher:

```ml
from sqlkit import q

q("""
WITH g AS (SELECT grahak_id, sum(rakam) AS kul FROM bikri GROUP BY 1),
d AS (SELECT *, ntile(10) OVER (ORDER BY kul DESC, grahak_id) AS dher
      FROM g)
SELECT dher, count(*) AS grahak, round(sum(kul)) AS bikri,
       round(100 * sum(kul) / sum(sum(kul)) OVER (), 1) AS hissa,
       round(100 * sum(sum(kul)) OVER (ORDER BY dher)
             / sum(sum(kul)) OVER (), 1) AS ab_tak
FROM d GROUP BY dher ORDER BY dher LIMIT 4
""")
```

Frame ka chhupa default, barabar tareekh par:

```ml
from sqlkit import q

q("""
SELECT din, rs,
       sum(rs) OVER (ORDER BY din) AS bina_frame,
       sum(rs) OVER (ORDER BY din, rs ROWS UNBOUNDED PRECEDING)
           AS rows_frame
FROM (VALUES (1, 10), (2, 20), (2, 30), (3, 40)) t(din, rs)
ORDER BY din, rs
""")
```

### Line by line
- Aman aur Zoya dono 90. `rank` ne agla 4 diya, `dense_rank` ne 3. "Top 3 marks wale" maange to `dense_rank`, "theek 3 log chahiye" to `row_number`.
- `teen_mahine` January mein sirf ek mahine ka average hai, February mein do ka. Chart par pehle do point mat dikhao.
- December ka `mom_pct` -42.2 hai, par `ab_tak` phir bhi badhta hai. Running total hamesha badhega, isliye boss ko sirf wahi mat dikhao.
- Upar ke 10% grahak (54) se 33.2% bikri aati hai, 30% grahak se 66.1%. Yeh dekh kar tay hota hai ki kiska phone pehle uthe.
- `sum(sum(kul)) OVER ()`: andar wala `sum` dher ka, bahar wala window ka. Window hamesha GROUP BY ke **baad** chalta hai.
- `bina_frame` mein din 2 ki dono row par 60 hai. Default frame `RANGE` hai, jo barabar walon ko ek saath leta hai. `ROWS` likho to 30, phir 60.
- `ORDER BY ... , s.saaman` jaisa **tie-breaker** hamesha do, warna do barabar walon mein se kaun aayega yeh kismat hai, aur report har din badlegi.

### Galti mat karna
- `WHERE rank = 1` nahi chalta, kyunki window `SELECT` ke samay banta hai aur `WHERE` pehle chal chuka hota hai. CTE ya `QUALIFY`.
- `lag` pichhli **row** deta hai, pichhla **mahina** nahi. August mein koi bikri nahi to September ki tulna July se ho jaayegi. Ilaaj: pehle sab mahino ki calendar table se LEFT JOIN, ya Chapter 12 wala self join.
- `PARTITION BY` bhoola to grahak 5 ka pehla order grahak 4 ke aakhri se ginega.

**Interview mein:** "Doosri sabse badi salary" ka sawaal ab bhi poocha jaata hai. `dense_rank() = 2` do, aur bolo ki barabar salary par `row_number` galat hoga.

### Yaad rakho
GROUP BY dher bachata hai, window row. Shart `QUALIFY` ya CTE mein, tie-breaker hamesha.

### Practice
Q11.1 Har shehar ke top 2 product 2026 mein, bikri aur rank ke saath.
Q11.2 Har grahak ka pehla aur doosra order ke beech ke din nikaalo, phir unka median (`median()`).
Q11.3 2026 ke har din ki bikri par 7 din ka moving average. Sirf 25 se 31 October dikhao. Calendar ke khaali din par kya hota hai?
Q11.4 Har grahak ke kharch ka uske shehar ke kul mein kitna % hissa hai? Top 3 dikhao.
Q11.5 `rank`, `dense_rank`, `row_number`: "har class ke top 3 marks wale sab bachche inaam payenge" mein kaunsa, aur kyun?

## 12. Analyst ke pakke pattern: Dadi ke 7 masale

### Kahani
Dadi ke paas 200 recipe hain par masale 7. Unhe kisi bhi sabzi mein daal do. SQL ke sawaal bhi sainkdon hain, par pattern 7 hi hain. Interview mein bhi yahi ghoomte hain. Inhe rattna nahi, ek baar haath se banana hai.

### Matlab kya hai

| Pattern | Sawaal |
|---|---|
| **Cohort retention** | jo January mein aaye, unme se kitne mahine baad bhi aa rahe hain? |
| **Funnel** | kis kadam par log chhoot rahe hain? |
| **RFM** | kaun wafadaar, kaun ja raha hai? |
| **MoM / YoY growth** | pichhle mahine se, pichhle saal ke isi mahine se kitna? |
| **Top N per group** | har dher ke pehle N (Chapter 11) |
| **Gaps and islands** | lagataar kitne din, aur beech mein khaali kahan? |
| **Dedupe** | dohri row mein se sahi wali rakho |

- **Cohort** = ek hi samay par shuru karne wala dher.
- **RFM** = Recency (kab aakhri baar), Frequency (kitni baar), Monetary (kitna paisa).
- **MoM** = month over month. **YoY** = year over year.

### Code
**Cohort retention.** Cohort = pehle pahunche order ka mahina. `m1` = ek mahine baad kitne % aaye:

```ml
from sqlkit import q

q("""
WITH pehla AS (
    SELECT grahak_id, min(date_trunc('month', tareekh)) AS cohort
    FROM bikri GROUP BY 1
),
aaye AS (                       -- ek row = grahak x mahina
    SELECT DISTINCT p.cohort, b.grahak_id,
           date_diff('month', p.cohort, b.tareekh) AS n
    FROM bikri b JOIN pehla p USING (grahak_id)
),
g AS (
    SELECT cohort, count(*) FILTER (WHERE n = 0) AS grahak,
           count(*) FILTER (WHERE n = 1) AS n1,
           count(*) FILTER (WHERE n = 3) AS n3,
           count(*) FILTER (WHERE n = 6) AS n6
    FROM aaye GROUP BY 1
)
SELECT cohort, grahak, round(100.0 * n1 / grahak) AS m1,
       round(100.0 * n3 / grahak) AS m3,
       round(100.0 * n6 / grahak) AS m6_kachcha,
       CASE WHEN cohort + INTERVAL 6 MONTH <= DATE '2026-12-01'
            THEN round(100.0 * n6 / grahak) END AS m6_sahi
FROM g WHERE cohort BETWEEN DATE '2026-01-01' AND DATE '2026-08-01'
ORDER BY cohort
""")
```

**Funnel**, aur har kadam pichhle kadam se kitna:

```ml
from sqlkit import q

q("""
WITH g AS (
    SELECT g.grahak_id,
           count(o.order_id) FILTER (WHERE o.haal = 'pahuncha') AS n
    FROM grahak g LEFT JOIN orders o USING (grahak_id) GROUP BY 1
),
f AS (
    SELECT 1 AS k, 'account banaya' AS kadam, count(*) AS log FROM g
    UNION ALL SELECT 2, 'pehla order', count(*) FROM g WHERE n >= 1
    UNION ALL SELECT 3, 'doosra order', count(*) FROM g WHERE n >= 2
    UNION ALL SELECT 4, 'paanchva order', count(*) FROM g WHERE n >= 5
)
SELECT kadam, log,
       round(100.0 * log / lag(log) OVER (ORDER BY k)) AS pichhle_se,
       round(100.0 * log / first_value(log) OVER (ORDER BY k)) AS shuru_se
FROM f ORDER BY k
""")
```

**RFM**: teeno par 1 se 4 number, phir dher ka naam:

```ml
from sqlkit import q

q("""
WITH r AS (
    SELECT grahak_id, count(DISTINCT order_id) AS f, sum(rakam) AS m,
           date_diff('day', max(tareekh), DATE '2026-12-31') AS din
    FROM bikri GROUP BY 1
),
s AS (
    SELECT *, ntile(4) OVER (ORDER BY din DESC, grahak_id) AS rs,
              ntile(4) OVER (ORDER BY f, grahak_id)        AS fs
    FROM r
)
SELECT CASE WHEN rs >= 3 AND fs >= 3 THEN 'wafadaar'
            WHEN rs >= 3              THEN 'naye ya kam aane wale'
            WHEN fs >= 3              THEN 'ja rahe hain'
            ELSE 'soye hue' END AS dher,
       count(*) AS grahak, round(sum(m)) AS bikri,
       round(median(din)) AS aakhri_order_din, round(avg(f), 1) AS orders
FROM s GROUP BY 1 ORDER BY bikri DESC
""")
```

**MoM aur YoY** self join se, taaki khaali mahina ho to bhi galat tulna na ho:

```ml
from sqlkit import q

q("""
WITH m AS (SELECT date_trunc('month', tareekh) AS mahina,
                  sum(rakam) AS bikri FROM bikri GROUP BY 1)
SELECT a.mahina, round(a.bikri) AS bikri,
       round(100 * (a.bikri / p.bikri - 1), 1) AS mom_pct,
       round(100 * (a.bikri / s.bikri - 1), 1) AS yoy_pct
FROM m a
LEFT JOIN m p ON p.mahina = a.mahina - INTERVAL 1 MONTH
LEFT JOIN m s ON s.mahina = a.mahina - INTERVAL 1 YEAR
WHERE a.mahina >= DATE '2026-08-01' ORDER BY 1
""")
```

**Gaps and islands.** Lagataar mahine mein ek hi cheez same rehti hai: mahine ka number minus row number:

```ml
from sqlkit import q

q("""
WITH m AS (SELECT DISTINCT grahak_id, date_trunc('month', tareekh) AS m
           FROM bikri),
t AS (
    SELECT *, date_diff('month', DATE '2025-01-01', m)
              - row_number() OVER (PARTITION BY grahak_id ORDER BY m)
              AS tapu
    FROM m
)
SELECT grahak_id, min(m) AS shuru, max(m) AS ant, count(*) AS lagataar
FROM t GROUP BY grahak_id, tapu
ORDER BY lagataar DESC, grahak_id LIMIT 3
""")
q("""
SELECT tareekh AS aakhri_order,
       lead(tareekh) OVER (ORDER BY tareekh) AS agla_order,
       date_diff('day', tareekh, agla_order) - 1 AS khaali_din
FROM (SELECT DISTINCT tareekh FROM orders)
QUALIFY khaali_din > 0
ORDER BY khaali_din DESC, tareekh LIMIT 3
""")
```

**Dedupe**: ek order do baar aaya, sabse nayi haalat rakho:

```ml
from sqlkit import q

q("""
WITH log AS (
    SELECT * FROM (VALUES (1, 'bana', 10), (1, 'pahuncha', 45),
                          (2, 'bana', 12), (2, 'bana', 12))
                  t(order_id, haal, minute)
)
SELECT order_id, haal, minute FROM log
QUALIFY row_number() OVER (PARTITION BY order_id
                           ORDER BY minute DESC) = 1
ORDER BY order_id
""")
```

### Line by line
- July aur August cohort ka `m6_kachcha` 0% hai. Ghabrao mat: unka chhatha mahina January aur February 2027 hai, jo aaya hi nahi. `m6_sahi` wahan NULL deta hai. Retention ki har galat meeting is ek 0 se shuru hoti hai.
- `m3` January cohort mein 52, March mein 19. Cohort sirf 14 se 45 logon ke hain, isliye chhote farak mat padho: 25 mein ek aadmi hi 4 point hai.
- Funnel: 600 mein 534 ne pehla order paaya (89%), doosra 469 (88% un mein se), paanchva 309 (66%). Sabse bada nuksaan doosre aur paanchve ke beech hai. Par dhyan: jo abhi-abhi jude unhe paanch order ka samay hi nahi mila.
- RFM: 'wafadaar' 191 grahak se 15.6 lakh, yani kul ka kareeb 65%. 'ja rahe hain' ke 75 log average 10.8 order kar chuke hain, ab median 130 din se gayab. Pehla phone inhe karo, soye hue ko nahi.
- YoY December -36%: pichhle saal ke December se bhi kam. MoM akela -42% hota to "Diwali ke baad to girta hi hai" bol kar taal dete.
- `tapu` ka number khud koi matlab nahi rakhta. Bas lagataar mahino mein same rehta hai, isliye uspar GROUP BY kar ke tukde mil jaate hain. Grahak 248 ne 15 mahine lagataar kharida.
- `agla_order` ko usi SELECT mein dobara use karna **(DuckDB)** ki suvidha hai. PostgreSQL mein ek CTE aur lagega. `INTERVAL 1 MONTH` ka PostgreSQL roop: `INTERVAL '1 month'`.

### Galti mat karna
- Cohort ko aaj ke mahine se mat naapo, us grahak ke **pehle** order se naapo.
- RFM ke `ntile` dher sirf aaj ke grahakon ke beech ka number hai. Agle mahine sab grahak kharab hon tab bhi 25% "top" honge. Trend ke liye pakki had lo: "30 din se kam".
- Growth % mein pichhla number bahut chhota ho to 400% badhat ka matlab kuch nahi. Dono asli number bhi dikhao.

**Interview mein:** retention query sabse pasandida take-home hai. CTE ke naam saaf rakho aur bolo: "adhoore cohort ko NULL kiya hai". Yeh ek line tumhe alag karti hai.

### Yaad rakho
Pehle grain banao (grahak x mahina), phir gino. Jo mahina abhi aaya nahi, use 0 mat likho.

### Practice
Q12.1 `zariya` ke hisaab se m1 retention nikaalo (sab cohort mila kar, December 2026 ka cohort hata kar).
Q12.2 Funnel ko shehar ke hisaab se: pehla order se doosra order ka %. Kaunsa shehar sabse kamzor?
Q12.3 "Churned" = 60 din se order nahi (31 December 2026 tak). Kitne grahak churned hain, aur unki pehle ki bikri kitni thi?
Q12.4 Kis grahak ne lagataar sabse zyada **din** order kiya? Gaps and islands ko din par lagao.
Q12.5 Har category ki November 2026 ki YoY growth. Kaunsi category sabse zyada badhi?

## 13. SQL se safai, dialects aur interview: ek khaana, kai boli

### Kahani
Nani Lucknow mein "aloo tamatar" bolti hain, Pune wali mausi "batata". Sabzi ek hi hai. PostgreSQL, MySQL, BigQuery aur Snowflake bhi aise hi hain: kaam 90% same, kuch shabd alag. Naya shabd rattna nahi hai. Bas pata hona chahiye ki **kis cheez** ka naam badalta hai, taaki sahi jagah dhoondho.

### Matlab kya hai
- **Cast** = type badalna. `CAST(x AS INTEGER)`, PostgreSQL aur DuckDB mein `x::int`. Ek kharab value par poori query rukti hai.
- **Safe cast** = na bane to NULL. DuckDB aur Snowflake `TRY_CAST`, BigQuery `SAFE_CAST`. PostgreSQL mein pehle `pg_input_is_valid(x, 'integer')` se poochho, phir cast karo.
- **Data check query** = aisi query jiska sahi jawab hamesha 0 ho. Roz chalao, 0 na aaye to rok do.
- **Dialect** = SQL ki boli.

| Kaam | PostgreSQL | MySQL | BigQuery | Snowflake |
|---|---|---|---|---|
| Mahine ki shuruaat | `date_trunc('month', d)` | `DATE_FORMAT(d, '%Y-%m-01')` | `DATE_TRUNC(d, MONTH)` | `DATE_TRUNC('month', d)` |
| Din ka farak (b - a) | `b - a` | `DATEDIFF(b, a)` | `DATE_DIFF(b, a, DAY)` | `DATEDIFF(day, a, b)` |
| Text se tareekh | `to_date(s, 'DD/MM/YYYY')` | `STR_TO_DATE(s, '%d/%m/%Y')` | `PARSE_DATE('%d/%m/%Y', s)` | `TO_DATE(s, 'DD/MM/YYYY')` |
| `7 / 2` | 3 | 3.5 | 3.5 | 3.5 |
| `QUALIFY` | nahi, CTE | nahi, CTE | haan | haan |
| Naam mein space | `"Order ID"` | backtick | backtick | `"Order ID"` |

Dhyan se dekho: `DATEDIFF` mein MySQL aur BigQuery **baad wali tareekh pehle** lete hain, Snowflake **pehle wali pehle**. Sign ulta aaye to wajah yahi hai.

### Code
Gandi `orders.csv` ko SQL se saaf karo. Pehle sab kuch text ki tarah lo (`all_varchar`), phir har column ka safar. `normalize_names`, `try_strptime` aur `EXCLUDE` **(DuckDB)** hain:

```ml
from riyamart import ganda
from sqlkit import db, q

f = ganda()
db.execute(f"""CREATE TABLE kachcha AS SELECT * FROM read_csv(
    '{f}/orders.csv', all_varchar = true, normalize_names = true)""")
q("SELECT * FROM kachcha LIMIT 3")
q("""
SELECT count(*) AS rows, count(*) - count(DISTINCT order_id) AS dohri,
       count(*) - count(payment)              AS payment_khaali,
       count(DISTINCT payment)                AS payment_naam,
       count(*) FILTER (WHERE tareekh LIKE '%/%') AS slash_tareekh
FROM kachcha
""")

db.execute("""
CREATE TABLE saf AS
WITH t AS (
    SELECT CAST(order_id AS INTEGER)  AS order_id,
           CAST(grahak_id AS INTEGER) AS grahak_id,
           CAST(coalesce(try_strptime(tareekh, '%Y-%m-%d'),
                         try_strptime(tareekh, '%d/%m/%Y')) AS DATE)
                                      AS tareekh,
           haal,
           CASE upper(trim(payment)) WHEN 'UPI'  THEN 'UPI'
                                     WHEN 'COD'  THEN 'COD'
                                     WHEN 'CARD' THEN 'Card'
                                     ELSE 'pata nahi' END AS payment,
           CAST(replace(chhoot, '%', '') AS INTEGER) AS chhoot,
           row_number() OVER (PARTITION BY order_id
                              ORDER BY tareekh, payment) AS rn
    FROM kachcha
)
SELECT * EXCLUDE (rn) FROM t WHERE rn = 1""")
q("SELECT payment, count(*) AS n FROM saf GROUP BY 1 ORDER BY n DESC")
```

Ab **jaanch**: har line ka sahi jawab 0. Aakhri do line ka jawab 0 nahi hoga, woh jaan-boojh kar kachchi table par hai:

```ml
from riyamart import ganda
from sqlkit import db, q

f = ganda()
db.execute(f"""CREATE TABLE kachcha AS SELECT * FROM read_csv(
    '{f}/orders.csv', all_varchar = true, normalize_names = true)""")
q("""
SELECT 'orders: key dohri' AS jaanch,
       count(*) - count(DISTINCT order_id) AS gadbad FROM orders
UNION ALL
SELECT 'orders: grahak nahi mila', count(*) FROM orders o
WHERE NOT EXISTS (SELECT 1 FROM grahak g WHERE g.grahak_id = o.grahak_id)
UNION ALL
SELECT 'orders: chhoot 0-50 se bahar', count(*) FROM orders
WHERE chhoot NOT BETWEEN 0 AND 50
UNION ALL
SELECT 'orders: account se pehle order', count(*)
FROM orders o JOIN grahak g USING (grahak_id)
WHERE o.tareekh < g.kab_juda
UNION ALL
SELECT 'orders: bina item ka order', count(*) FROM orders o
WHERE NOT EXISTS (SELECT 1 FROM items i WHERE i.order_id = o.order_id)
UNION ALL
SELECT 'KACHCHA: key dohri',
       count(*) - count(DISTINCT order_id) FROM kachcha
UNION ALL
SELECT 'KACHCHA: anjaan payment', count(*) FROM kachcha
WHERE payment IS NULL OR payment NOT IN ('UPI', 'COD', 'Card')
""")
```

Tareekh ke jaal:

```ml
from sqlkit import q

q("""
SELECT strptime('05/02/2026', '%d/%m/%Y')        AS india,
       strptime('05/02/2026', '%m/%d/%Y')        AS america,
       try_strptime('31/02/2026', '%d/%m/%Y')    AS galat_din,
       TRY_CAST('12a' AS INTEGER)                AS galat_number
""")
q("""
SELECT DATE '2026-01-31' + INTERVAL 1 MONTH AS mahina_jodo,
       date_diff('month', DATE '2026-01-31', DATE '2026-02-01')
           AS mahine_ka_farak,
       last_day(DATE '2026-02-10') AS mahine_ka_ant
""")
```

Wahi teen kaam **asli PostgreSQL** mein, chala kar:

```sql
CREATE TABLE orders (order_id int, payment text, tareekh text);
INSERT INTO orders VALUES (1, 'upi ', '05/02/2026'),
  (2, 'COD', '2026-02-07'), (2, 'COD', '2026-02-07'), (3, NULL, '2026-03-01');

WITH t AS (
  SELECT order_id, coalesce(upper(trim(payment)), 'pata nahi') AS payment,
         CASE WHEN tareekh LIKE '%/%' THEN to_date(tareekh, 'DD/MM/YYYY')
              ELSE tareekh::date END AS din,
         row_number() OVER (PARTITION BY order_id ORDER BY tareekh) AS rn
  FROM orders
)
SELECT order_id, payment, din, date_trunc('month', din)::date AS mahina,
       din - lag(din) OVER (ORDER BY din) AS gap
FROM t WHERE rn = 1 ORDER BY din;

SELECT 7 / 2 AS poora, 7 / 2.0 AS sahi,
       pg_input_is_valid('12a', 'integer') AS cast_hoga;
```

### Line by line
- 4860 mein 60 row dohri thi, payment ke 6 naam the, 1466 tareekh slash wali thi. Yeh teen ginti safai se **pehle** likho, baad mein bhi.
- `coalesce(pehla, doosra)`: pehla format na chale to doosra. Dono na chalen to NULL, jise agli jaanch pakdegi.
- `CASE ... ELSE 'pata nahi'`: 184 order. Khaali ko UPI mat bana do, sirf isliye ki UPI sabse aam hai. Aur naya payment (Wallet) aaya to woh bhi yahin dikhega.
- `05/02/2026` India mein 5 February, America mein 2 May. Dono chale, koi error nahi. Format khud likho, computer ko andaza mat lagane do.
- 31 January + 1 mahina = 28 February. Aur 31 January se 1 February ka "mahine ka farak" 1 hai, jabki ek hi din guzra. Yeh function **calendar ki had** ginta hai. Snowflake aur BigQuery mein bhi aisa hi hai. Umar ya subscription ke mahine ginne hon to din se sochna.
- PostgreSQL mein `7 / 2` sach mein 3 aaya, `7 / 2.0` 3.5. `cast_hoga` = `f`: `12a` number nahi banega.

**Dheemi query, pehli madad.** Poori kahani Databases book ke Chapter 38 mein:

1. Sirf zaroori column maango, `SELECT *` nahi.
2. Tareekh ki shart lagao, aur column par function mat lagao: `WHERE tareekh >= '2026-02-01' AND tareekh < '2026-03-01'`, na ki `WHERE month(tareekh) = 2`. Doosre roop mein index kaam nahi aata.
3. Pehle chhaano aur dher banao, phir join karo.
4. `EXPLAIN` lagao: kaunsi table poori padhi ja rahi hai?
5. Warehouse (BigQuery, Snowflake) mein table aksar tareekh se bati hoti hai (**partition**). Partition column par shart = kam data padha = kam bill.

### Galti mat karna
- Safai ko asli table par `UPDATE` se mat karo. Kachchi table jaisi hai waisi rakho, saaf nayi table ya view banao. Galti hui to wapas ja sako.
- `CAST` ne error diya to `TRY_CAST` laga kar aage mat badho. Pehle gino kitne NULL bane aur kyun.
- Kisi aur dialect ka code AI se badalwaya? Tareekh ke farak, division aur NULL ka kram, yeh teen khud jaancho.

### Interview: 20 sawaal
Jawab chhote hain. Bolte waqt ek example jodo.

| # | Sawaal | Jawab |
|---|---|---|
| 1 | WHERE vs HAVING | WHERE row par, dher se pehle. HAVING dher par, baad mein |
| 2 | Query ka asli kram | FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT |
| 3 | count(*) vs count(col) | doosra NULL chhod deta hai |
| 4 | UNION vs UNION ALL | UNION dohri rows hatata hai, isliye dheema |
| 5 | INNER vs LEFT JOIN | dono mein mile vs baayein ke sab |
| 6 | Jo match nahi hue unhe kaise nikaalo | LEFT JOIN + IS NULL, ya NOT EXISTS |
| 7 | NOT IN mein kya khatra | list mein ek NULL ho to kuch nahi milta |
| 8 | rank vs dense_rank vs row_number | 1,2,2,4 / 1,2,2,3 / 1,2,3,4 |
| 9 | Doosri sabse badi salary | dense_rank() = 2 |
| 10 | Dohri rows kaise dhoondo | GROUP BY key HAVING count(*) > 1 |
| 11 | Dohri rows kaise hatao | row_number() per key, rn = 1 |
| 12 | Join ke baad sum badh gaya, kyun | daayein key dohri, pehle grain par lao |
| 13 | CTE vs subquery | kaam same, CTE padhne aur dobara use mein aasaan |
| 14 | Running total | sum() OVER (ORDER BY ...) |
| 15 | MoM growth | lag(), ya pichhle mahine se self join |
| 16 | GROUP BY vs window | dher ek row, window mein sab row |
| 17 | NULL = NULL? | sach nahi, NULL. IS NULL likho |
| 18 | Primary key vs foreign key | apni pehchaan vs doosri table ka ishaara |
| 19 | Index kya hai | suchi: padhna tez, likhna thoda dheema |
| 20 | Query dheemi hai, kya karoge | naapo, EXPLAIN, kam column, tareekh ki shart, index |

Ek hi sawaal par log fail hote hain: 12. Uska code bolo, aur "sum join se pehle aur baad milaunga" jodo.

### Yaad rakho
Kachcha alag, saaf alag, aur 0 wali jaanch hamesha. Boli badalti hai, soch nahi.

### Practice
Q13.1 Gandi `items.csv` ko SQL se saaf karo: `daam` se "Rs " hatao, aur `kitne` 1 se 20 ke bahar ho to alag gino.
Q13.2 Ek jaanch query likho: har order mein `items.daam` aur `saaman.daam` alag to nahi? Kitni line alag hain?
Q13.3 Yeh PostgreSQL query MySQL ke liye badlo: `SELECT date_trunc('month', tareekh) AS m, count(*) FILTER (WHERE haal = 'cancel') FROM orders GROUP BY 1`.
Q13.4 Dikhao ki `NOT IN` mein ek NULL se jawab 0 ho jaata hai, aur `NOT EXISTS` se nahi.
Q13.5 Boss: "dashboard ki query 4 minute leti hai". Tumhare pehle 4 kadam kram se likho.

## Revision Test 3

R3.1 `SELECT payment, count(*) c FROM orders WHERE c > 5 GROUP BY payment`: kya galat hai, kyun?
R3.2 LEFT JOIN ke baad `WHERE b.status = 'x'` likhne se kya hota hai?
R3.3 Query likho: 2026 mein har shehar ka cancel %, sirf woh shehar jahan 400 se zyada order hain.
R3.4 `sum(rakam)` join ke baad 2.3 guna ho gaya. 3 kadam mein kaaran dhoondo.
R3.5 Query likho: har grahak ka sabse bada order (rakam) aur uski tareekh. Top 3 grahak dikhao.
R3.6 Retention table mein sabse naye cohort hamesha 0% kyun dikhte hain? Ilaaj?
R3.7 `lag` se MoM nikaala, par ek mahina data mein hai hi nahi. Kya galat hoga?
R3.8 Snowflake se BigQuery mein `DATEDIFF(day, a, b)` le jaana hai. Kya likhoge?

## Project 3: Malkin ke 8 sawaal

**Goal:** Ek SQL report file jo 8 business sawaalon ka jawab de. Har jawab ke saath ek line ka matlab ho, aur poori report se pehle data ki jaanch chale. Yeh portfolio ka pehla SQL project ban sakta hai.

**Kaise dikhega:**

```text
JAANCH: 5 mein 5 OK
1. 2026 ki bikri, 2025 se kitni badhi?     ... -> ek line matlab
2. Diwali ke baad kaunsi category giri?    ...
3. Top 10% grahak kitna late hain?         ...
4. Instagram wale grahak tikte hain kya?   ...
...
8. Agle mahine kise phone karein?          grahak_id, aakhri order, kul
```

**Niyam:**

- Sab hisaab SQL mein, pandas sirf chhapne ke liye.
- Har query ek CTE se shuru ho jiska naam batae ek row kya hai.
- Kam se kam: 1 anti join, 2 window function, 1 cohort ya retention, 1 YoY.
- Query alag `.sql` file mein, Python unhe padh kar chalaye.
- Har jawab ke neeche tumhari ek line, jo number se mel khati ho.
- 8va sawaal: list mein sirf `grahak_id` ho, naam nahi.

**Steps:**

1. 5 jaanch query (sab ka jawab 0). Ek bhi fail ho to report na bane.
2. 8 sawaal ko pehle hindi mein likho, saath mein grain.
3. `sawaal/1.sql`, `2.sql` banao.
4. Ek chhota runner jo file padhe, chalaye, chhape.
5. Do jawab pandas se milao.
6. Matlab ki line sabse ant mein likho, number dekh kar.

**Extra challenge:** Wahi do query PostgreSQL ke liye likho aur Databases book wale server par chalao. Kaunsi line badalni padi, uski list banao.
