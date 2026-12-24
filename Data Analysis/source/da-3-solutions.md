### Q9.1
```ml
from sqlkit import q

q("""
SELECT year(tareekh) AS saal, count(*) AS orders,
       count(DISTINCT grahak_id) AS grahak,
       round(100.0 * avg(CASE WHEN haal = 'cancel' THEN 1 ELSE 0 END), 1)
           AS cancel_pct
FROM orders GROUP BY 1 ORDER BY 1
""")
```
PostgreSQL mein `extract(year FROM tareekh)`. Orders kareeb teen guna hue, cancel % 1.5 point badha.
### Q9.2
```ml
from sqlkit import q

q("""
SELECT o.chhoot, count(DISTINCT b.order_id) AS orders,
       round(sum(b.rakam) / count(DISTINCT b.order_id)) AS aov
FROM bikri b JOIN orders o ON o.order_id = b.order_id
GROUP BY o.chhoot ORDER BY o.chhoot
""")
```
Zyada chhoot par AOV kam hai, kyunki `rakam` chhoot kaat kar hai. Chapter 2 wali `tokri` se milao: saamaan utna hi tha, paisa kam aaya.
### Q9.3
```ml
from sqlkit import q

q("""
SELECT dayname(tareekh) AS din, count(*) AS orders,
       round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS hissa
FROM orders GROUP BY 1 ORDER BY orders DESC
""")
```
Ravivar aur shanivaar aage hain. PostgreSQL mein `to_char(tareekh, 'Day')`.
### Q9.4
```ml
from sqlkit import q

q("""
SELECT grahak_id, count(*) AS orders,
       sum(CASE WHEN haal = 'cancel' THEN 1 ELSE 0 END) AS cancel
FROM orders GROUP BY grahak_id
HAVING count(*) > 40 ORDER BY orders DESC, grahak_id
""")
```
Shart dher par hai, isliye `HAVING`.
### Q9.5
`WHERE` tab chalta hai jab dher bane hi nahi, isliye `n` maujood nahi. Sahi:
```ml
from sqlkit import q

q("""
SELECT payment, count(*) AS n
FROM orders GROUP BY payment HAVING count(*) > 500 ORDER BY n DESC
""")
```
### Q10.1
```ml
from sqlkit import q

q("""
SELECT s.category, round(sum(b.rakam)) AS bikri,
       round(sum(b.rakam - b.kitne * s.laagat)) AS munafa
FROM bikri b JOIN saaman s ON s.saaman_id = b.saaman_id
WHERE b.tareekh >= DATE '2026-01-01'
GROUP BY s.category ORDER BY munafa DESC
""")
```
Drinks munafe mein sabse aage hai, jabki bikri mein Anaaj. Isliye sirf bikri se sort karke "best category" mat bolo.
### Q10.2
```ml
from sqlkit import q

q("""
SELECT s.saaman, s.category FROM saaman s
WHERE NOT EXISTS (
    SELECT 1 FROM bikri b JOIN grahak g USING (grahak_id)
    WHERE b.saaman_id = s.saaman_id AND g.shehar = 'Indore'
      AND b.tareekh >= DATE '2026-12-01')
ORDER BY s.saaman
""")
```
Yahan saari list ek hi `NOT EXISTS` se mili. Indore mein December ke order hi kam the, isliye "nahi bikta" mat likho, "is mahine nahi bika" likho.
### Q10.3
```ml
from sqlkit import q

q("""
WITH g AS (SELECT * FROM grahak
           UNION ALL SELECT * FROM grahak WHERE grahak_id = 5)
SELECT round(sum(b.rakam)) AS galat,
       (SELECT round(sum(rakam)) FROM bikri) AS sahi
FROM bikri b JOIN g ON g.grahak_id = b.grahak_id
""")
```
```ml
from sqlkit import q

q("""
WITH g AS (SELECT * FROM grahak
           UNION ALL SELECT * FROM grahak WHERE grahak_id = 5)
SELECT grahak_id, count(*) AS kitni_baar
FROM g GROUP BY grahak_id HAVING count(*) > 1
""")
```
Ek dohri row ne grahak 5 ki poori bikri do baar jod di. Farak chhota hai, isliye aankh se nahi pakda jaata. Doosri query har join se pehle chalao.
### Q10.4
```ml
from sqlkit import q

q("""
WITH o AS (
    SELECT grahak_id,
           max(CASE WHEN haal = 'pahuncha' THEN 1 ELSE 0 END) AS paaya,
           max(CASE WHEN haal = 'wapas' THEN 1 ELSE 0 END) AS wapas
    FROM orders GROUP BY grahak_id
)
SELECT g.shehar, count(*) AS sab, sum(coalesce(o.paaya, 0)) AS paaya,
       sum(coalesce(o.wapas, 0)) AS wapas_kiya
FROM grahak g LEFT JOIN o ON o.grahak_id = g.grahak_id
GROUP BY g.shehar ORDER BY sab DESC
""")
```
`o` mein pehle ek row = ek grahak banayi, isliye join ke baad kuch nahi phoola.
### Q10.5
```ml
from sqlkit import q

q("""
WITH a AS (SELECT * FROM (VALUES (1), (2), (3), (4), (5)) t(id)),
b AS (SELECT * FROM (VALUES (1), (1), (1)) t(id))
SELECT count(*) AS rows FROM a LEFT JOIN b ON a.id = b.id
""")
```
id 1 teen baar mila (3 row), baaki 4 ko NULL. 3 + 4 = 7.
### Q11.1
```ml
from sqlkit import q

q("""
SELECT g.shehar, s.saaman, round(sum(b.rakam)) AS bikri,
       rank() OVER (PARTITION BY g.shehar
                    ORDER BY sum(b.rakam) DESC) AS r
FROM bikri b JOIN grahak g USING (grahak_id)
             JOIN saaman s USING (saaman_id)
WHERE b.tareekh >= DATE '2026-01-01'
GROUP BY 1, 2 QUALIFY r <= 2 ORDER BY g.shehar, r
""")
```
### Q11.2
```ml
from sqlkit import q

q("""
WITH o AS (
    SELECT DISTINCT grahak_id, order_id, tareekh FROM bikri),
t AS (
    SELECT grahak_id, tareekh,
           row_number() OVER w AS n, lead(tareekh) OVER w AS agla
    FROM o WINDOW w AS (PARTITION BY grahak_id
                        ORDER BY tareekh, order_id))
SELECT count(*) AS grahak, median(date_diff('day', tareekh, agla)) AS median,
       round(avg(date_diff('day', tareekh, agla)), 1) AS mean
FROM t WHERE n = 1 AND agla IS NOT NULL
""")
```
Mean median se bada hai: kuch log bahut der se laute. PostgreSQL mein `percentile_cont(0.5) WITHIN GROUP (ORDER BY ...)`.
### Q11.3
```ml
from sqlkit import q

q("""
WITH d AS (
    SELECT tareekh, sum(rakam) AS bikri FROM bikri GROUP BY 1),
c AS (
    SELECT din, coalesce(bikri, 0) AS bikri
    FROM (SELECT unnest(generate_series(DATE '2026-10-01',
                 DATE '2026-10-31', INTERVAL 1 DAY)) AS din)
    LEFT JOIN d ON d.tareekh = din)
SELECT din, round(bikri) AS bikri,
       round(avg(bikri) OVER (ORDER BY din
             ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)) AS saat_din
FROM c QUALIFY din >= DATE '2026-10-25' ORDER BY din
""")
```
Calendar na banao to khaali din ki row hi nahi hoti, aur `6 PRECEDING` saat **din** nahi, saat **row** peeche jaata hai. Shart `QUALIFY` mein hai: `WHERE` mein likhte to pehle ke 6 din kat jaate.
### Q11.4
```ml
from sqlkit import q

q("""
WITH g AS (
    SELECT grahak_id, shehar, sum(rakam) AS kharch
    FROM bikri JOIN grahak USING (grahak_id) GROUP BY 1, 2)
SELECT grahak_id, shehar, round(kharch) AS kharch,
       round(100 * kharch / sum(kharch) OVER (PARTITION BY shehar), 1)
           AS shehar_ka_pct
FROM g ORDER BY shehar_ka_pct DESC, grahak_id LIMIT 3
""")
```
`LIMIT` sabse ant mein chala, isliye % poore shehar par bana.
### Q11.5
`dense_rank`. "Top 3 marks" ka matlab teen alag-alag number. 95, 90, 90, 80 mein `rank` 80 wale ko 4 deta aur woh chhoot jaata; `row_number` do barabar bachchon mein se ek ko peeche kar deta. Pehle poochho: teen **bachche** ya teen **number**?
### Q12.1
```ml
from sqlkit import q

q("""
WITH pehla AS (
    SELECT grahak_id, min(date_trunc('month', tareekh)) AS cohort
    FROM bikri GROUP BY 1),
a AS (
    SELECT p.grahak_id, max(CASE WHEN
             date_diff('month', p.cohort, b.tareekh) = 1
             THEN 1 ELSE 0 END) AS aaya
    FROM pehla p JOIN bikri b USING (grahak_id)
    WHERE p.cohort < DATE '2026-12-01' GROUP BY 1)
SELECT g.zariya, count(*) AS grahak, round(100 * avg(a.aaya), 1) AS m1
FROM a JOIN grahak g USING (grahak_id)
GROUP BY 1 ORDER BY m1 DESC
""")
```
Offline ka dher chhota hai, uske % par faisla mat lo.
### Q12.2
```ml
from sqlkit import q

q("""
WITH n AS (
    SELECT grahak_id, count(DISTINCT order_id) AS n FROM bikri GROUP BY 1)
SELECT g.shehar, count(*) AS pehla,
       sum(CASE WHEN n >= 2 THEN 1 ELSE 0 END) AS doosra,
       round(100.0 * avg(CASE WHEN n >= 2 THEN 1 ELSE 0 END), 1) AS pct
FROM n JOIN grahak g USING (grahak_id) GROUP BY 1 ORDER BY pct
""")
```
Lucknow sabse kamzor hai: 82% hi doosra order karte hain. Par 78 log mein 7 log ka farak hi yahan 9 point bana deta hai.
### Q12.3
```ml
from sqlkit import q

q("""
WITH g AS (
    SELECT grahak_id, max(tareekh) AS aakhri, sum(rakam) AS kul
    FROM bikri GROUP BY 1)
SELECT CASE WHEN date_diff('day', aakhri, DATE '2026-12-31') > 60
            THEN 'churned' ELSE 'zinda' END AS haalat,
       count(*) AS grahak, round(sum(kul)) AS pehle_ki_bikri
FROM g GROUP BY 1 ORDER BY 1
""")
```
60 din tumne chuna hai. Report mein likho, aur 30 aur 90 par bhi chala kar dekho ki kahani badalti hai ya nahi.
### Q12.4
```ml
from sqlkit import q

q("""
WITH d AS (SELECT DISTINCT grahak_id, tareekh FROM orders),
t AS (
    SELECT *, date_diff('day', DATE '2025-01-01', tareekh)
              - row_number() OVER (PARTITION BY grahak_id
                                   ORDER BY tareekh) AS tapu
    FROM d)
SELECT grahak_id, min(tareekh) AS shuru, count(*) AS lagataar_din
FROM t GROUP BY grahak_id, tapu
ORDER BY lagataar_din DESC, shuru LIMIT 3
""")
```
`DISTINCT` zaroori hai: ek din mein do order ho to row number aage nikal jaata aur tapu toot jaata.
### Q12.5
```ml
from sqlkit import q

q("""
WITH m AS (
    SELECT s.category, year(b.tareekh) AS saal, sum(b.rakam) AS bikri
    FROM bikri b JOIN saaman s USING (saaman_id)
    WHERE month(b.tareekh) = 11 GROUP BY 1, 2)
SELECT a.category, round(p.bikri) AS nov_25, round(a.bikri) AS nov_26,
       round(100 * (a.bikri / p.bikri - 1), 1) AS yoy
FROM m a JOIN m p ON p.category = a.category AND p.saal = a.saal - 1
ORDER BY yoy DESC
""")
```
Tyohaar 119% badha, par Rs 4433 se. Rupaye mein sabse zyada Anaaj badha: Rs 9447. Percent aur rakam dono do.
### Q13.1
```ml
from riyamart import ganda
from sqlkit import db, q

f = ganda()
db.execute(f"""CREATE TABLE ki AS SELECT * FROM read_csv(
    '{f}/items.csv', all_varchar = true)""")
q("""
WITH t AS (
    SELECT CAST(replace(daam, 'Rs ', '') AS INTEGER) AS daam,
           CAST(kitne AS INTEGER) AS kitne FROM ki)
SELECT CASE WHEN kitne BETWEEN 1 AND 20 THEN 'theek' ELSE 'alag rakho' END
           AS haalat, count(*) AS line, min(kitne) AS min, max(kitne) AS max,
       count(*) - count(daam) AS daam_khaali
FROM t GROUP BY 1 ORDER BY line DESC""")
```
8 line alag. 500 aur 999 kisi ki ungli phisalne se aaye lagte hain, -1 aur 0 ka matlab team se poochho. Hatao mat, alag table mein rakho.
### Q13.2
```ml
from sqlkit import q

q("""
SELECT count(*) AS line,
       sum(CASE WHEN i.daam <> s.daam THEN 1 ELSE 0 END) AS alag
FROM items i JOIN saaman s ON s.saaman_id = i.saaman_id
""")
```
Yahan 0. Asli dukaan mein daam badalte hain, tab 0 na aana galti nahi hai: `items.daam` us **din** ka daam hai. Isiliye bikri hamesha `items.daam` se nikaalo.
### Q13.3
```sql norun
SELECT DATE_FORMAT(tareekh, '%Y-%m-01') AS m,
       SUM(CASE WHEN haal = 'cancel' THEN 1 ELSE 0 END) AS cancel
FROM orders
GROUP BY 1;
```
Yahan MySQL nahi tha, isliye yeh chalaya nahi gaya. `DATE_FORMAT` text deta hai, tareekh nahi. Aage hisaab karna ho to `CAST(... AS DATE)`.
### Q13.4
```ml
from sqlkit import q

q("""
WITH a AS (SELECT * FROM (VALUES (1), (2), (3)) t(id)),
b AS (SELECT * FROM (VALUES (1), (NULL)) t(id))
SELECT (SELECT count(*) FROM a WHERE id NOT IN (SELECT id FROM b))
           AS not_in,
       (SELECT count(*) FROM a WHERE NOT EXISTS
           (SELECT 1 FROM b WHERE b.id = a.id)) AS not_exists
""")
```
`2 NOT IN (1, NULL)` ka matlab "2 alag hai 1 se **aur** alag hai pata-nahi se". Doosre hisse ka jawab bhi pata nahi, isliye row gayi.
### Q13.5
(1) Dashboard kaunsi query bhej raha hai, woh nikaalo aur akele chalao. (2) Poochho kitne din ka data chahiye, aur tareekh ki shart lagao. (3) `EXPLAIN` se dekho kaunsi table poori padhi ja rahi hai, column par function to nahi. (4) Roz ek baar chhoti summary table (din x shehar) banao aur dashboard use padhe. Har kadam ke baad dobara naapo.
### R3.1
`c` SELECT mein banta hai, `WHERE` usse pehle chalta hai. `HAVING count(*) > 5` likho, `GROUP BY` ke baad.
### R3.2
Jinki jodi nahi mili unka `b.status` NULL hai, shart jhooth ho jaati hai, aur LEFT JOIN INNER ban jaata hai. Shart `ON` mein le jao.
### R3.3
```ml
from sqlkit import q

q("""
SELECT g.shehar, count(*) AS orders,
       round(100.0 * avg(CASE WHEN o.haal = 'cancel' THEN 1 ELSE 0 END), 1)
           AS cancel_pct
FROM orders o JOIN grahak g ON g.grahak_id = o.grahak_id
WHERE o.tareekh >= DATE '2026-01-01'
GROUP BY g.shehar HAVING count(*) > 400 ORDER BY cancel_pct DESC
""")
```
### R3.4
(1) Join se pehle ka sahi `sum` note karo. (2) Ek-ek join hata kar chalao: kaunse join par number uchhla? (3) Us table mein `GROUP BY key HAVING count(*) > 1` dekho. Phir us table ko pehle sahi grain par lao.
### R3.5
```ml
from sqlkit import q

q("""
WITH o AS (
    SELECT grahak_id, order_id, tareekh, sum(rakam) AS rakam
    FROM bikri GROUP BY 1, 2, 3),
t AS (
    SELECT *, row_number() OVER (PARTITION BY grahak_id
                  ORDER BY rakam DESC, order_id) AS r FROM o)
SELECT grahak_id, tareekh, round(rakam) AS rakam
FROM t WHERE r = 1 ORDER BY rakam DESC, grahak_id LIMIT 3
""")
```
### R3.6
Unka agla mahina abhi aaya hi nahi. Jab tak poora mahina guzar na jaaye, us khaane mein 0 nahi, NULL likho.
### R3.7
`lag` pichhli **row** lega, yani do mahine purani, aur usse MoM bol dega. Pehle sab mahino ki calendar table banao, ya `mahina - 1 month` par self join.
### R3.8
`DATE_DIFF(b, a, DAY)`. BigQuery mein baad wali tareekh pehle aati hai aur unit ant mein.
### P3
```ml file=banao.py
"""8 sawaal aur 5 jaanch ko .sql file mein rakho."""
from pathlib import Path

JAANCH = {
    "order key": """SELECT count(*) - count(DISTINCT order_id) FROM orders""",
    "grahak key": """SELECT count(*) - count(DISTINCT grahak_id)
FROM grahak""",
    "anath order": """SELECT count(*) FROM orders o WHERE NOT EXISTS
(SELECT 1 FROM grahak g WHERE g.grahak_id = o.grahak_id)""",
    "rakam plus mein": "SELECT count(*) FROM bikri WHERE rakam <= 0",
    "tareekh had mein": """SELECT count(*) FROM orders
WHERE tareekh NOT BETWEEN DATE '2025-01-01' AND DATE '2026-12-31'"""}

SAWAAL = [
("2026 ki bikri 2025 se kitni badhi?", """
WITH saal AS (SELECT year(tareekh) AS s, sum(rakam) AS b
              FROM bikri GROUP BY 1)
SELECT s AS saal, round(b) AS bikri,
       round(100 * (b / lag(b) OVER (ORDER BY s) - 1), 1) AS yoy
FROM saal ORDER BY s"""),
("Diwali ke baad kaunsi category sabse zyada giri?", """
WITH cat_mahina AS (
  SELECT s.category, month(b.tareekh) AS m, sum(b.rakam) AS b
  FROM bikri b JOIN saaman s USING (saaman_id)
  WHERE b.tareekh >= DATE '2026-10-01' GROUP BY 1, 2)
SELECT o.category, round(o.b) AS okt, round(n.b) AS nov,
       round(n.b - o.b) AS farak
FROM cat_mahina o JOIN cat_mahina n
  ON n.category = o.category AND n.m = 11
WHERE o.m = 10 ORDER BY farak LIMIT 3"""),
("Upar ke 10% grahak kitna late hain?", """
WITH grahak_kul AS (SELECT grahak_id, sum(rakam) AS b
                    FROM bikri GROUP BY 1),
dher AS (SELECT *, ntile(10) OVER (ORDER BY b DESC, grahak_id) AS d
         FROM grahak_kul)
SELECT count(*) FILTER (WHERE d = 1) AS grahak,
       round(100 * sum(b) FILTER (WHERE d = 1) / sum(b), 1) AS hissa
FROM dher"""),
("Kaunse zariye ke grahak agle mahine laut-te hain?", """
WITH pehla AS (SELECT grahak_id, min(date_trunc('month', tareekh)) AS c
               FROM bikri GROUP BY 1),
lauta AS (
  SELECT p.grahak_id, max(CASE WHEN date_diff('month', c, tareekh) = 1
                          THEN 1 ELSE 0 END) AS l
  FROM pehla p JOIN bikri USING (grahak_id)
  WHERE c < DATE '2026-12-01' GROUP BY 1)
SELECT zariya, count(*) AS grahak, round(100 * avg(l), 1) AS m1
FROM lauta JOIN grahak USING (grahak_id) GROUP BY 1 ORDER BY m1 DESC"""),
("Kitne account ne kabhi order nahi kiya?", """
WITH shehar_grahak AS (
  SELECT g.shehar, CASE WHEN o.grahak_id IS NULL THEN 1 ELSE 0 END AS khaali
  FROM grahak g LEFT JOIN (SELECT DISTINCT grahak_id FROM orders) o
    ON o.grahak_id = g.grahak_id)
SELECT shehar, count(*) AS sab, sum(khaali) AS kabhi_nahi,
       round(100 * avg(khaali), 1) AS pct
FROM shehar_grahak GROUP BY 1 ORDER BY pct DESC"""),
("Har shehar ka number 1 saaman?", """
WITH shehar_saaman AS (
  SELECT g.shehar, s.saaman, sum(b.rakam) AS b
  FROM bikri b JOIN grahak g USING (grahak_id)
               JOIN saaman s USING (saaman_id) GROUP BY 1, 2),
r AS (SELECT *, row_number() OVER (PARTITION BY shehar
             ORDER BY b DESC, saaman) AS n FROM shehar_saaman)
SELECT shehar, saaman, round(b) AS bikri
FROM r WHERE n = 1 ORDER BY bikri DESC"""),
("Naye grahak kis timahi mein kam hone lage?", """
WITH pehla AS (SELECT grahak_id, min(tareekh) AS t FROM bikri GROUP BY 1)
SELECT date_trunc('quarter', t) AS timahi, count(*) AS naye
FROM pehla WHERE t >= DATE '2025-10-01' GROUP BY 1 ORDER BY 1"""),
("Agle mahine kise phone karein?", """
WITH g AS (
  SELECT grahak_id, max(tareekh) AS aakhri, sum(rakam) AS kul,
         count(DISTINCT order_id) AS orders FROM bikri GROUP BY 1)
SELECT grahak_id, aakhri, orders, round(kul) AS kul FROM g
WHERE orders >= 10
  AND aakhri BETWEEN DATE '2026-09-01' AND DATE '2026-11-15'
ORDER BY kul DESC, grahak_id LIMIT 3"""),
]


def likho():
    f = Path("sawaal")
    f.mkdir(exist_ok=True)
    for i, (naam, sql) in enumerate(SAWAAL, start=1):
        (f / f"{i}.sql").write_text(f"-- {naam}{sql}\n")
    return f
```
Runner. Matlab ki line number dekh kar likhi hai:
```ml
from banao import JAANCH, likho
from sqlkit import db, q

MATLAB = [
    "2026 lagbhag 2.9 guna. Dukaan 2025 mein nayi thi, isliye % bada hai.",
    "Girne ki wajah Mithai hai. Baaki koi category 3 hazaar bhi nahi giri.",
    "54 log se 33%. Inhe sambhalna sabse zaroori.",
    "Instagram 39%, Dost 47%. Farak hai, par jaanch abhi baaki.",
    "Har shehar mein 7 se 12% account khaali. Pehla-order coupon do.",
    "Har jagah Chawal. Yeh stock se kabhi khatam na ho.",
    "July se naye grahak 121 se 44, phir 16. Asli khatra yahi hai.",
    "Bade grahak jo 6 hafte se nahi aaye. Pehla phone 193 ko.",
]
gadbad = {k: db.execute(s).fetchall()[0][0] for k, s in JAANCH.items()}
bure = {k: v for k, v in gadbad.items() if v}
if bure:
    raise SystemExit(f"report band: {bure}")
print(f"JAANCH: {len(gadbad)} mein {len(gadbad)} OK")
for p in sorted(likho().glob("*.sql")):
    naam, sql = p.read_text().split("\n", 1)
    print(f"\n{p.stem}. {naam[3:]}")
    q(sql)
    print("->", MATLAB[int(p.stem) - 1])
```
Do jawab pandas se milao:
```ml
from riyamart import bikri

b = bikri()
b = b[b["haal"] == "pahuncha"]
s = b.groupby(b["tareekh"].dt.year)["rakam"].sum()
print("saal:", s.round().astype(int).to_dict(),
      round(100 * (s[2026] / s[2025] - 1), 1))
g = b.groupby("grahak_id")["rakam"].sum().sort_values(ascending=False)
print("upar 54:", round(100 * g.head(54).sum() / g.sum(), 1))
```
