### Q34.1
"Gaya" = plan khatam hue 30 din ho gaye aur renew nahi kiya. Freeze wala gaya nahi, par active bhi nahi: alag gino. Sadasya hai par 30 din se aaya nahi: yeh "khatre mein" hai, churn se pehle ka ishaara. 30 din kyun? Data dekho: kitne log itne din baad laut-te hain.
### Q34.2
```ml
gaya, kharcha, margin = 24000, 8000, .30
print("ROAS", gaya / kharcha)
print("munafa ad ke baad Rs", round(margin * gaya - kharcha))
print("barabar ka ROAS", round(1 / margin, 1))
```
ROAS 3 sunne mein achha, par Rs 800 ka nuksaan pehle order par.
### Q34.3
```ml
from martkit import order_table

o = order_table()
o["m"] = o["tareekh"].dt.to_period("M")
log = o.groupby("m")["grahak_id"].agg(set)
for m in ("2026-05", "2026-08", "2026-10"):
    p = log.index.get_loc(m)
    a, b = log.iloc[p], log.iloc[p + 1]
    print(f"{m}: {len(a)} grahak, agle mahine {len(a & b) / len(a):.0%} laute")
```
Teeno mahine ka % ghat raha hai. December ka data 29 tareekh tak hai, isliye October theek, November ka mat nikaalo.
### Q34.4
Bhaari chhoot sabko (margin gaya), ya ad band kar do: sirf pakke log aayenge, conversion upar, order neeche. Isliye saath mein guardrail: kul order aur margin.
### Q34.5
Leading: signup, cart mein daalna, app crash. Lagging: saal ki bikri, churn.
### Q35.1
```ml
import numpy as np

a, b = {"order": 382, "aov": 540}, {"order": 300, "aov": 560}
kul = b["order"] * b["aov"] - a["order"] * a["aov"]
print("farak:", kul)
L = np.log(b["order"] * b["aov"] / (a["order"] * a["aov"]))
for k in a:
    print(k, round(np.log(b[k] / a[k]) / L * kul))
```
Order kam hone se Rs 45,062 gaye, AOV se Rs 6,782 aaye.
### Q35.2
```ml
from martkit import pahunchi

t = pahunchi()
m = t["tareekh"].dt.strftime("%Y-%m")
p = t.pivot_table(index="shehar", columns="category", values="rakam",
                  aggfunc="sum", observed=True)
a = t[m == "2026-08"].groupby(["shehar", "category"])["rakam"].sum()
b = t[m == "2026-11"].groupby(["shehar", "category"])["rakam"].sum()
f = b.sub(a, fill_value=0).sort_values()
print(f.head(5).round(0).astype(int).to_string())
print("in 5 ka hissa:", f"{f.head(5).sum() / f.sum():.0%}")
```
5 jode mein aadhi girawat. Sab bade sheher ki badi category hain, yaani koi ek jagah nahi tooti.
### Q35.3
Tracking toot gayi (event aana band)? Theek kis ghante se? Sab device par ya ek par? Ek din mein itna girna aadat nahi hoti: release ya payment gateway par shak. Order table se milao: order wahi hain to sirf tracking tooti hai.
### Q35.4
```ml
conv = {"app": (.10, .10), "web": (.02, .02)}
log = {"app": (6000, 5000), "web": (4000, 9000)}
for i, h in enumerate(("pichhla", "yeh")):
    o = sum(conv[k][i] * log[k][i] for k in conv)
    print(h, "hafta:", f"{o / sum(log[k][i] for k in log):.1%}",
          f"({o:.0f} order)")
```
Web par log zyada aaye (shayad naya ad), jinka conversion kam hai. Order utne hi. Koi dikkat nahi, bas **mix** badla.
### Q35.5
Agar sach hai to: girawat sale ki tareekh se shuru ho, sale ke baad laute, sale wali category aur sheher mein zyada ho, naye se zyada daam dekhne wale grahak jaayein. Yahan girawat 3 mahine chali aur har category mein hai, to akeli yeh wajah nahi lagti.
### Q36.1
Fan-out: order mein 4 cheez to fees 4 baar jud gayi. Fees order ke star par alag jodo.
### Q36.2
```ml
from pehredar import chalao, database

con = database()
for s in ("SELECT 1; DROP TABLE orders", "SELECT * FROM 'kisi.csv'",
          "SELECT naam FROM grahak",
          "SELECT COUNT(*) FROM orders"):
    try:
        print("chala:", chalao(con, s).fetchall())
    except Exception as e:
        print("roka :", type(e).__name__)
```
Pehla `ValueError` hamara niyam. Doosra: bahar ki file band. Teesra: `naam` column database mein daala hi nahi.
### Q36.3
Fan-out aur galat ginti: model ko nahi pata ki `items` mein ek order kai baar hai. `COUNT(*)` ko order samajh lega.
### Q36.4
```ml
import pandas as pd

ai = {"New Delhi": "Delhi", "dilli": "Delhi", "PUNE": "Pune",
      "Jaipr": "Jaipur", "Poona": "Pune", "Dehli": "Indore"}
sahi_list = {"Delhi", "Pune", "Jaipur", "Indore", "Lucknow"}
insaan = {"Dehli": "Delhi", "Poona": "Pune", "Jaipr": "Jaipur"}
bahar = [k for k, v in ai.items() if v not in sahi_list]
galat = {k: ai[k] for k in insaan if ai[k] != insaan[k]}
print("list se bahar:", bahar, "| sample mein galat:", galat)
print(f"sample {len(insaan)}, sahi {len(insaan) - len(galat)}")
```
"List se bahar" wali jaanch paas ho gayi, kyunki Indore asli sheher hai. Galti sirf haath ke sample ne pakdi. Isliye dono chahiye.
### Q36.5
(1) Bot ka database user read-only, aur sirf user ki apni row (RLS). (2) SQL ka pehredar: ek SELECT, khule column. (3) Ticket ka text "data" hai, hukum nahi: use SQL banane wale prompt mein mat daalo. Prompt mein "mat maanna" likhna akela taala nahi hai.
### Q37.1
Payment/haal mein naya anjaan shabd aaya; NULL ka % aam se zyada; har sheher ka data aaya; kal ke kul se order table aur payment system ka jod mile.
### Q37.2
```ml
import logging
import sys
import pandas as pd
from martkit import order_table

def jaancho(o, din):
    aaj = (o["tareekh"] == din).sum()
    purane = [(o["tareekh"] == din - pd.Timedelta(weeks=k)).sum()
              for k in range(1, 5)]
    aam = pd.Series(purane).median()
    return aaj, aam, aaj >= .5 * aam

o = order_table()
for d in ("2026-11-21", "2026-11-28"):
    print(d, *jaancho(o, pd.Timestamp(d)))
adha = o.drop(o[o["tareekh"] == "2026-11-28"].index[2:])
print("adhi file:", *jaancho(adha, pd.Timestamp("2026-11-28")))
```
Chhoti dukaan mein 7 order ka din aam hai, isliye had aadhi rakhi. Zyada tight karoge to roz jhootha alarm.
### Q37.3
```ml
import time

def koshish(kaam, baar=3, ruko=0.01):
    for k in range(1, baar + 1):
        try:
            return kaam()
        except ConnectionError as e:
            print(f"koshish {k}: {e}")
            if k == baar:
                raise
            time.sleep(ruko * 2 ** k)

jawab = iter([ConnectionError("net gaya"), ConnectionError("net gaya"), 42])
def lao():
    x = next(jawab)
    if isinstance(x, Exception):
        raise x
    return x
print(koshish(lao))
```
Har baar do guna rukna = backoff. Sirf network jaisi galti par dobara, `KeyError` par nahi: woh dobara bhi hogi.
### Q37.4
(1) Us tareekh ki row pehle delete, phir insert, ek transaction mein. (2) (tareekh, shehar) par unique key aur `INSERT ... ON CONFLICT DO UPDATE`.
### Q37.5
Ek `order_rakam` model, ek test set, finance ka dastakhat. Teeno Excel usi se padhein. Farak ki list banao, ek-ek definition tay karo, purani file band.
### Q38.1
PII: email, device ID (ek insaan se juda). Khatra: pin code (baaki ke saath), sheher + janm tareekh. order_id akela kam, par order table se jude to insaan tak. Sirf sheher: akela nahi.
### Q38.2
```ml
import pandas as pd

d = pd.DataFrame({"dept": ["HR", "Tech", "Sales"],
                  "log": [3, 40, 57], "avg_salary": [61000, 90000, 48000]})
had = 5
d["avg_salary"] = (d["avg_salary"].astype(object)
                   .where(d["log"] >= had, "<5 log"))
print(d.to_string(index=False))
kul = 65190
print("ghata kar HR: Rs", round((kul * 100 - 40 * 90000 - 57 * 48000) / 3))
```
Ek dabba chhupaya to **doosra bhi** chhupao, ya kul mat do. Ghata kar nikal aata hai.
### Q38.3
```ml
import pandas as pd

haan = pd.DataFrame({"group": ["A"] * 200 + ["B"] * 200,
                     "yogya": ([1] * 100 + [0] * 100) * 2,
                     "chuna": [1] * 90 + [0] * 10 + [0] * 100
                     + [1] * 60 + [0] * 40 + [0] * 100})
print(haan.groupby("group")["chuna"].mean().to_string())
print("yogya mein se chuna:",
      haan.query("yogya == 1").groupby("group")["chuna"].mean().to_dict())
```
Yogya logon mein se chune gaye: 90% banaam 60%. Kul ka % (45 banaam 30) bhi ishaara deta hai, par "yogya kam the" wala bahana isi number se khatam hota hai.
### Q38.4
Kuch nahi. Nakli data ki script do (`riyamart.py` jaisi) ya khula sarkari data. "Thoda sa" bhi doosron ka hai.
### Q38.5
(1) Finance se likhit definition aur tareekh. (2) `metrics.yml` mein naya version, PR. (3) Purane mahine dobara nikaalo, dono number saath dikhao. (4) Dashboard par note aur khadi line. (5) Report walon ko email: kya, kyun, kitna farak. (6) Purani report par "v1 definition" likho, badlo mat.
### Q39.1
Namoona: "November 2026 mein bikri August se 40% kam thi. 81% farak kam kharidar se (211 se 139), daam se lagbhag kuch nahi. July se koi naya grahak nahi juda: signup pehle jaancho."
### Q39.2
"SQL ke 3 model aur 3 test banaye, jisse bikri ki definition ek jagah aayi." "Hafte ki report Python se automatic ki; kharab data par report rukti hai aur log mein wajah likhti hai." Dono Chapter 37 mein tumne sach mein kiye.
### Q39.3
Chhupao mat, naapo: "Roz 80 bill ka milaan, mahine ke stock ki Excel banayi, sabse zyada bikne wali 20 cheez ki list se order kiya." Number apne asli rakho. Dhanda jaanna analyst ki taakat hai.
### Q39.4
```ml
import re

KAAM = ["banaya", "ghataya", "badhaya", "nikaala", "jaancha", "joda"]
def dekho(l):
    d = []
    if not re.search(r"\d", l):
        d.append("number nahi")
    if not any(k in l.lower() for k in KAAM):
        d.append("kaam wala shabd nahi")
    if len(l.split()) > 28:
        d.append("lambi")
    return d or "theek"

for l in ("Data analysis ke liye responsible tha",
          "Python script banaya: 4,860 row ki safai 2 ghante se 1 minute"):
    print(dekho(l), "|", l)
```
Script khokhli line pakadti hai, jhooth nahi. Woh tumhari zimmedari.
### Q39.5
Data dictionary padho ya banao, 3 purani report dobara nikaalo, team ke 3 logon se 20 minute. Hafte ke ant mein manager ko 5 line: kya samjha, kya sawaal, kya karna chahta hoon.
### Q40.1
```ml
import duckdb
import pandas as pd

e = pd.DataFrame({"naam": ["Riya", "Aman", "Zoya", "Dev"],
                  "tankha": [50, 70, 70, 60]})
print(duckdb.sql("""SELECT naam, tankha FROM e
QUALIFY DENSE_RANK() OVER (ORDER BY tankha DESC) = 2""").fetchall())
```
`LIMIT 1 OFFSET 1` 70 deta: do logon ki tankha 70 hai. Isliye `DENSE_RANK`.
### Q40.2
"Pehle definition: time kis se gina, vaada badla kya? Phir kab se: achanak ya dheere. Tod kar: sheher, ghanta, restaurant ka taiyaar hona, rider ka pahunchna, raasta. Jis tukde ka samay badha wahan jaunga. Bheed badhi aur rider wahi? To peak ghante mein rider/order dekhunga. Sifarish: ek sheher mein peak rider badha kar 2 hafte ka test, kharcha guardrail."
### Q40.3
Auto ki ginti x din mein savaari. Doosri taraf se: aabaadi x auto lene wale % x savaari. Dono 2 guna ke andar milein to theek. Jaanch: ek auto roz 15 savaari, 12 ghante: mumkin.
### Q40.4
Namoona: S: hafte ki report mein cancel order bhi gin liye. T: theek karna aur bharosa bachana. A: khud bataya, sahi number bheja, definition file aur test joda. R: agle mahine wahi galti test ne pakdi. Apni asli kahani likho, interviewer 3 sawaal aur poochega.
### Q40.5
"Pehle shaant rehkar dono ki definition, tareekh aur filter milaunga. Ek order uthakar dono mein dhoondhunga. Farak ki wajah ek line mein likhunga. Main galat to maan kar theek karunga; definition alag to malik se ek tay karwaunga."
### R8.1
4 x 20% = 80 paise per rupaya: pehle order par nuksaan (barabar 5 par). Phir bhi chalaoge jab 12 mahine ka LTV CAC se kaafi upar ho aur payback tak cash ho.
### R8.2
Sach hai? Kis se? Kab se? Kaunsa hissa? Kahan? Kya badla? Saboot aur ulti jaanch.
### R8.3
Definition ka filter hai? Join se row badhi? Jaane hue number se mila? NULL, dohraav, tareekh ke kinare?
### R8.4
```ml
print("farak", 300 * 500 - 400 * 450)
print("order wala", (300 - 400) * 450, "AOV wala", (500 - 450) * 300)
```
### R8.5
Do baar chale to bhi wahi nateeja. Tareekh wali file ko overwrite karna, ya delete phir insert.
### R8.6
Pseudonymised: chaabi se wapas juda ja sakta hai, ab bhi personal data. Anonymised: kisi tarah wapas nahi.
### R8.7
"Python script se 4,860 row ki safai ki, 60 dohraav hataye, 4 test jode." Kaam + number + sach.
### R8.8
Jinka pehla order 7 din se kam purana hai unhe hatao: unhe mauka mila hi nahi.
### P8
**1. Safai**, har badlaav ki ginti ke saath:

```ml file=dhulai.py
"""Kachchi files -> saaf tables. Har badlaav ki ginti ke saath."""
import json
import re
from pathlib import Path

import pandas as pd

SHEHAR = {"new delhi": "Delhi", "delhi": "Delhi", "jaipur": "Jaipur",
          "pune": "Pune", "lucknow": "Lucknow", "indore": "Indore"}


def safai(folder):
    f, note = Path(folder), {}
    o = pd.read_csv(f / "orders.csv")
    o.columns = [re.sub(r"\W+", "_", c.strip().lower()) for c in o.columns]
    note["order rows aayi"] = len(o)
    ulta = o["tareekh"].str.contains("/")
    iso = pd.to_datetime(o["tareekh"].where(~ulta), format="%Y-%m-%d")
    desi = pd.to_datetime(o["tareekh"].where(ulta), format="%d/%m/%Y")
    o["tareekh"] = iso.fillna(desi)
    note["dd/mm wali tareekh"] = int(ulta.sum())
    o["payment"] = (o["payment"].str.strip().str.upper()
                    .replace({"CARD": "Card"}).fillna("Pata nahi"))
    note["payment khaali"] = int((o["payment"] == "Pata nahi").sum())
    o["chhoot"] = o["chhoot"].str.rstrip("%").astype(int)
    o = o.drop_duplicates()
    note["order bache"] = len(o)

    g = pd.read_excel(f / "grahak.xlsx")
    s = g["shehar"].str.strip().str.lower().map(SHEHAR)
    note["shehar theek kiye"] = int((s != g["shehar"]).sum())
    g["shehar"], g["zariya"] = s, g["zariya"].fillna("Pata nahi")

    i = pd.read_csv(f / "items.csv")
    i["daam"] = (i["daam"].astype(str).str.replace("Rs ", "")
                 .astype(float))
    ajeeb = ~i["kitne"].between(1, 20)
    note["ajeeb kitne, alag rakhe"] = int(ajeeb.sum())
    p = pd.DataFrame(json.loads((f / "saaman.json").read_text()))
    return {"orders": o, "grahak": g, "items": i[~ajeeb],
            "saaman": p, "ajeeb": i[ajeeb]}, note


def jodo(d):
    t = (d["items"].merge(d["orders"], on="order_id", validate="m:1")
         .merge(d["grahak"], on="grahak_id", validate="m:1")
         .merge(d["saaman"].drop(columns="daam"), on="saaman_id",
                validate="m:1"))
    t["rakam"] = t["kitne"] * t["daam"] * (1 - t["chhoot"] / 100)
    t["munafa"] = t["rakam"] - t["kitne"] * t["laagat"]
    return t
```

```ml
from riyamart import ganda
from dhulai import jodo, safai

d, note = safai(ganda())
for k, v in note.items():
    print(f"{k:<26}{v:>6}")
t = jodo(d)
print("jodi hui rows", len(t), "| pahuncha bikri Rs",
      f"{t.loc[t['haal'] == 'pahuncha', 'rakam'].sum():,.0f}")
```

Asli bikri 24.08 lakh thi, hamari 24.05: 8 ajeeb row alag rakhi, unki rakam gayi (0.1%). Yeh report mein likha jaayega. 999 ko "shayad 9" banana andaaza hota.

**2. Test:**

```ml pytest
import pandas as pd
import pytest
from riyamart import bikri, ganda
from dhulai import jodo, safai


@pytest.fixture(scope="module")
def d(tmp_path_factory):
    return safai(ganda(tmp_path_factory.mktemp("x") / "kachcha"))[0]


def test_key_unique(d):
    assert d["orders"]["order_id"].is_unique
    assert d["grahak"]["grahak_id"].is_unique


def test_khaali_nahi(d):
    assert d["orders"]["tareekh"].notna().all()
    assert d["grahak"]["shehar"].notna().all()


def test_jod_se_row_nahi_badhi(d):
    assert len(jodo(d)) == len(d["items"])


def test_asli_ke_kareeb(d):
    def kul(t):
        return t.loc[t["haal"] == "pahuncha", "rakam"].sum()
    assert kul(jodo(d)) == pytest.approx(kul(bikri()), rel=.005)
```

**3. SQL:**

```ml
import duckdb
from riyamart import ganda
from dhulai import jodo, safai

t = jodo(safai(ganda())[0]).query("haal == 'pahuncha'")
print(duckdb.sql("""
WITH o AS (SELECT order_id, grahak_id, tareekh, SUM(rakam) AS r
           FROM t GROUP BY ALL),
p AS (SELECT *, MIN(tareekh) OVER (PARTITION BY grahak_id) AS pehla FROM o)
SELECT strftime(tareekh, '%Y-%m') AS mahina, ROUND(SUM(r))::INT AS bikri,
  COUNT(DISTINCT grahak_id) AS kharidar,
  COUNT(DISTINCT grahak_id) FILTER (WHERE date_trunc('month', pehla)
    = date_trunc('month', tareekh)) AS naye,
  ROUND(SUM(r) / COUNT(*))::INT AS aov
FROM p WHERE tareekh BETWEEN '2026-05-01' AND '2026-11-30'
GROUP BY 1 ORDER BY 1""").df().to_string(index=False))
```

**4. EDA**, do chart:

```ml fig
import matplotlib.pyplot as plt
from martkit import NARANGI, NEELA, saja
from riyamart import ganda
from dhulai import jodo, safai

t = jodo(safai(ganda())[0]).query("haal == 'pahuncha'")
m = t["tareekh"].dt.to_period("M")
pehla = t.groupby("grahak_id")["tareekh"].transform("min").dt.to_period("M")
naya = t[m == pehla].groupby(m)["grahak_id"].nunique()
purana = t[m != pehla].groupby(m)["grahak_id"].nunique()
k = [f"2026-{i:02d}" for i in range(1, 12)]
fig, (a, b) = plt.subplots(1, 2, figsize=(9, 3.2))
for ax, s, c, title in ((a, purana, NEELA, "Purane kharidar: August se kam"),
                        (b, naya, NARANGI, "Naye: May ke baad sookhe")):
    y = [s[i] for i in k]
    ax.plot(range(1, 12), y, color=c, marker="o", lw=2)
    ax.annotate(str(y[-1]), (11, y[-1]), (0, 8),
                textcoords="offset points", ha="center", fontweight="bold")
    ax.set_ylim(0, max(y) * 1.15)
    ax.set_xticks([1, 3, 5, 7, 9, 11],
                  ["Jan", "Mar", "May", "Jul", "Sep", "Nov"])
    saja(ax, title, "", "log")
fig.tight_layout()
```

May mein 45 naye, November mein 3. Purane August ke baad ghate.

**5. Aunty ka shak:** "COD wale zyada cancel karte hain."

```ml
import numpy as np
import pandas as pd
from scipy import stats
from riyamart import ganda
from dhulai import safai

o = safai(ganda())[0]["orders"].query("payment != 'Pata nahi'")
t = pd.crosstab(o["payment"] == "COD", o["haal"] == "cancel")
n, x = t.sum(axis=1), t[True]
p = x / n
se = np.sqrt((p * (1 - p) / n).sum())
f = p[True] - p[False]
print(f"COD cancel {p[True]:.1%} ({n[True]}), baaki {p[False]:.1%} "
      f"({n[False]})")
print(f"farak {f:+.1%}, 95% CI {f - 1.96 * se:+.1%} se {f + 1.96 * se:+.1%}, "
      f"p {stats.chi2_contingency(t, correction=False).pvalue:.2f}")
```

COD ka cancel thoda **kam** nikla, aur farak ki range mein zero hai. Data is shak ka saath nahi deta. COD band karne ki wajah nahi. Payment khaali wale 184 ke aas-paas order is test se bahar rakhe, yeh bhi likho.

**6. Dashboard:**

```ml file=app.py
import pandas as pd
import plotly.express as px
import streamlit as st
from riyamart import ganda
from dhulai import jodo, safai

st.set_page_config("Riya Mart", layout="wide")


@st.cache_data
def data():
    d, note = safai(ganda())
    t = jodo(d).query("haal == 'pahuncha'")
    t["mahina"] = t["tareekh"].dt.strftime("%Y-%m")
    return t[t["mahina"].between("2026-01", "2026-11")], note


t, note = data()
st.title("Riya Mart: grahak kam ho rahe hain")
shehar = st.selectbox("Shehar", ["Sab", *sorted(t["shehar"].unique())])
if shehar != "Sab":
    t = t[t["shehar"] == shehar]
m = t.groupby("mahina").agg(bikri=("rakam", "sum"),
                            kharidar=("grahak_id", "nunique"),
                            order=("order_id", "nunique"))
a, b = m.loc["2026-08"], m.loc["2026-11"]
for c, k in zip(st.columns(3), m.columns):
    c.metric(f"{k.title()}, November", f"{b[k]:,.0f}",
             f"{b[k] / a[k] - 1:+.0%} August se")
g = px.bar(m.reset_index(), x="mahina", y="kharidar", height=270,
           color_discrete_sequence=["#0072B2"], title="Har mahine kharidar")
g.update_xaxes(type="category", title="")
g.update_layout(margin=dict(t=40, b=10))
st.plotly_chart(g)
st.caption("Bikri = pahuncha hua order, chhoot ke baad. Nakli data.")
with st.expander("Safai mein kya badla"):
    st.table(pd.Series(note, name="ginti"))
```

```dash 900
shot Poora page: sab sheher
type [data-testid="stSelectbox"] input | Delhi
wait 500
key Enter
wait 1200
shot Delhi chuna
```

```ml
from streamlit.testing.v1 import AppTest

a = AppTest.from_file("app.py", default_timeout=20).run()
print("error:", len(a.exception), [x.value for x in a.metric])
a.selectbox[0].set_value("Delhi").run()
print("error:", len(a.exception), [x.delta for x in a.metric])
```

**7. Excel report**, chart aur alag rakhi rows ke saath:

```ml
import pandas as pd
from riyamart import ganda
from dhulai import jodo, safai

d, note = safai(ganda())
t = jodo(d).query("haal == 'pahuncha'")
m = (t.groupby(t["tareekh"].dt.strftime("%Y-%m"))
     .agg(bikri=("rakam", "sum"), kharidar=("grahak_id", "nunique"),
          order=("order_id", "nunique")).round(0).reset_index())
with pd.ExcelWriter("riya-mart.xlsx", engine="xlsxwriter") as w:
    m.to_excel(w, sheet_name="Mahina", index=False)
    pd.Series(note, name="ginti").to_excel(w, sheet_name="Safai")
    d["ajeeb"].to_excel(w, sheet_name="Alag rakhe", index=False)
    s, k = w.sheets["Mahina"], w.book.add_chart({"type": "line"})
    n = len(m)
    k.add_series({"name": "Kharidar", "categories": ["Mahina", 1, 0, n, 0],
                  "values": ["Mahina", 1, 2, n, 2]})
    s.set_column("A:D", 12)
    s.insert_chart("F2", k)
print({k: x.shape for k, x in
       pd.read_excel("riya-mart.xlsx", sheet_name=None).items()})
```

**8. Presentation**, 5 slide:

```text
1. Jawab: dukaan mein naye log aana band ho gaye.
   November bikri August se 40% kam. Kharidar 211 se 139.
2. Tyohaar? October ka uchhaal mithai se tha. Par August mein
   mithai nahi thi, tab bhi hum 40% neeche hain.
3. Kya theek hai: daam, chhoot, order ki rakam (Rs 546 se 551).
   COD par shak galat nikla.
4. Kya karein:
   a. Aaj: signup ka raasta khud chala kar dekho (July se zero)
   b. Is hafte: August ke 136 gaye grahak ko message, aadhe ko,
      aadhe se tulna
   c. Mahine bhar: naye aur laute grahak, har Somvaar
5. Kya nahi pata: signup kyun ruka, ad ka kharcha, competitor.
   Data: 60 dohraav hataye, 8 galat rows alag rakhi.
```

Kisi ko message bhejne se pehle consent dekhna (Chapter 38). "Aadhe se tulna" isliye ki kuch log waise bhi laut aate.
