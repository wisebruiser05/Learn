### Q13.1
```ml fig
import matplotlib.pyplot as plt
from chaipoint import bikri

roz = bikri().resample("D", on="tareekh")["rakam"].sum()
g = roz.groupby(roz.index.day_of_week).mean()
g.index = ["Som", "Mangal", "Budh", "Guru", "Shukra", "Shani", "Ravi"]
ax = g.plot.bar(rot=0, figsize=(6, 2.8), color="#1f4e79",
                title="Shanivar sabse bhaari, mangal sabse halka")
ax.set_ylabel("ek din ki average bikri, Rs")
plt.tight_layout()
```
Number (0-6) se group kiya, isliye kram apne aap sahi raha. Naam baad mein lagaye.
### Q13.2
```ml fig
import matplotlib.pyplot as plt
from chaipoint import bikri

g = bikri().groupby("grahak").agg(bill=("bill", "size"),
                                  kul=("rakam", "sum"))
g.plot.scatter("bill", "kul", figsize=(5, 3), color="#1f4e79", alpha=.6)
plt.tight_layout()
print("correlation:", round(g["bill"].corr(g["kul"]), 2))
```
Zyada bill, zyada kharch: yeh hona hi tha. Kaam ki baat un grahakon mein hai jo bheed se door hain: kam bill par bada kharch.
### Q13.3
```ml fig
import matplotlib.pyplot as plt
import pandas as pd
from chaipoint import bikri

d = bikri()
p = pd.crosstab(d["tareekh"].dt.strftime("%m-%b"), d["payment"],
                normalize="index") * 100
ax = p[["UPI", "Cash", "Card"]].plot.bar(
    stacked=True, rot=0, figsize=(6.5, 3),
    color=["#1f4e79", "#f2b632", "#b8c4d6"],
    title="Har mahine aadhe se zyada bill UPI se")
ax.set_xlabel(""); ax.set_ylabel("bill ka %")
ax.legend(title="", loc="upper left", bbox_to_anchor=(1, 1))
plt.tight_layout()
print(p.round(1))
```
### Q13.4
```ml
from chaipoint import bikri

d = bikri()
p = d.pivot_table(index=d["tareekh"].dt.month, columns="dukaan",
                  values="rakam", aggfunc="sum")
def laal(s):
    return ["background-color: #f8c9c4" if x else "" for x in s.diff() < 0]
open("index.html", "w").write(p.style.apply(laal).to_html())
print("laal khaane:", int((p.diff() < 0).sum().sum()))
```
```shot 320
shot Giravat wale mahine
```
Pehla mahina laal nahi hota, kyunki uske pehle kuch nahi: `NaN < 0` `False` hai.
### Q13.5
Pie mein 25% aur 23% ka farak aankh nahi pakadti. Do-teen hisson ke liye chal jaata hai, 5 ke liye nahi. Kram wala `barh` banao, saamne number likho, title mein nateeja.
### Q14.1
```ml
import numpy as np
from chaipoint import bikri

d = bikri()
a = d.apply(lambda r: r["rakam"] * 0.95 if r["payment"] == "Cash"
            else r["rakam"], axis=1)
b = d["rakam"] * np.where(d["payment"] == "Cash", 0.95, 1)
print(np.allclose(a, b))
```
### Q14.2
```ml
import pandas as pd
from chaipoint import bikri

b = pd.concat([bikri()] * 10)
b.to_csv("badi.csv", index=False)
t = [x.groupby("cheez")["rakam"].sum() for x in pd.read_csv(
    "badi.csv", usecols=["cheez", "rakam"], chunksize=5000)]
kul = pd.concat(t).groupby(level=0).sum()
print(kul.to_dict())
print(kul.equals(b.groupby("cheez")["rakam"].sum()))
```
Har tukde ka chhota jod rakho, aakhir mein jod ka jod.
### Q14.3
```ml
import duckdb
from chaipoint import bikri

d = bikri()
print(duckdb.sql("""
    SELECT strftime(tareekh, '%Y-%m') AS mahina, sum(rakam)::BIGINT AS kul,
           count(DISTINCT grahak) AS grahak
    FROM d GROUP BY mahina ORDER BY mahina""").df())
```
`::BIGINT` ke bina DuckDB ka int jod Pandas mein float ban kar aata hai.
### Q14.4
`d["x"].diff()`. Group ke andar ho to `d.groupby("g")["x"].diff()`. `iterrows` har row ko nayi Series banata hai, isliye sabse dheema raasta hai.
### Q14.5
(1) Kaunsa kadam dheema hai, naapa kya? (2) Data kitna bada hai, RAM se zyada? (3) Baaki team aur purana code kya use karta hai, sab ko dobara seekhna padega? Aksar `apply` hatane aur Parquet lagane se kaam ho jaata hai.
### Q15.1
Tumhara code alag hoga. Jaanch yeh hai: beech mein koi `df2` na ho, har line ek kaam kare, aur purane aur naye natije par `assert_frame_equal` paas ho.
```ml
import pandas as pd
from pandas.testing import assert_frame_equal
from chaipoint import bikri

d = bikri()
x = d[d["payment"] == "UPI"]
x = x.groupby("cheez")["rakam"].mean()
purana = x.sort_values().reset_index()
naya = (d.query("payment == 'UPI'").groupby("cheez", as_index=False)
        .agg(rakam=("rakam", "mean"))
        .sort_values("rakam", ignore_index=True))
assert_frame_equal(purana, naya)
print("same")
```
### Q15.2
```ml pytest
import pandas as pd

def top_n(d, group, value, n):
    r = d.groupby(group)[value].rank(method="min", ascending=False)
    return d[r <= n]

D = pd.DataFrame({"g": ["a", "a", "a", "b"], "v": [3, 9, 9, 1]})

def test_barabari():
    assert top_n(D, "g", "v", 1)["v"].tolist() == [9, 9, 1]

def test_kam_row():
    assert len(top_n(D, "g", "v", 10)) == 4
```
### Q15.3
```ml
import pandera.pandas as pa
from chaipoint import DAAM, bikri

vaada = pa.DataFrameSchema(
    {"bill": pa.Column(int, unique=True),
     "tareekh": pa.Column("datetime64[us]"),
     "cheez": pa.Column(str, pa.Check.isin(list(DAAM))),
     "kitne": pa.Column(int, pa.Check.in_range(1, 5)),
     "rakam": pa.Column(int, pa.Check.gt(0))},
    checks=pa.Check(lambda d: d["rakam"]
                    == d["kitne"] * d["cheez"].map(DAAM)))
print("paas:", vaada.validate(bikri()).shape)
kharab = bikri(); kharab.loc[5, "rakam"] = 1
try:
    vaada.validate(kharab, lazy=True)
except pa.errors.SchemaErrors as e:
    print("pakda, galat row:", e.failure_cases["index"].unique().tolist())
```
### Q15.4
Function ne bulane wale ki table badal di. `d["x"] = ...` naya nikaala hua column nahi, usi table mein likhna hai, isliye Copy-on-Write yahan nahi bachata.
```ml
import pandas as pd

def saaf(d):
    d["x"] = d["x"].fillna(0)
    return d

def theek(d):
    return d.assign(x=d["x"].fillna(0))

for f in (saaf, theek):
    a = pd.DataFrame({"x": [1, None]})
    pehle = a.copy()
    f(a)
    print(f.__name__, "asli safe:", a.equals(pehle))
```
### Q15.5
```ml
from chaipoint import bikri

def log_karo(d, naam):
    print(f"{naam:<12}{len(d):>6} row")
    return d

r = (bikri().pipe(log_karo, "shuru")
     .query("payment == 'UPI'").pipe(log_karo, "sirf UPI")
     .drop_duplicates("grahak").pipe(log_karo, "ek grahak"))
```
Kis kadam par row gayab hui, turant dikhta hai.
### Q16.1
```ml
import pandas as pd

l = pd.DataFrame({"user": [1, 2, 1, 3], "din": pd.to_datetime(
    ["2026-01-01", "2026-01-03", "2026-01-09", "2026-01-10"])})
din = pd.date_range(l["din"].min(), l["din"].max(), name="aaj").to_frame(
    index=False)
j = din.merge(l, how="cross")
gap = (j["aaj"] - j["din"]).dt.days
print(j[gap.between(0, 6)].groupby("aaj")["user"].nunique()
      .rename(lambda t: t.day).to_dict())
```
`nunique` ko `rolling` mein seedha nahi laga sakte, isliye din x login ki jodi banayi. Bada data ho to yeh jodi bahut badi ho jaati hai, tab SQL ya pehle `drop_duplicates(["user", "din"])`.
### Q16.2
```ml
import pandas as pd
d = pd.DataFrame({"team": ["IT", "IT", "IT", "HR", "HR"],
                  "naam": list("ABCDE"), "rs": [90, 70, 50, 60, 40]})
g = d.groupby("team")["rs"]
print(pd.concat([d.loc[g.idxmax()].assign(kya="top"),
                 d.loc[g.idxmin()].assign(kya="bottom")])
      .sort_values("team").to_string(index=False))
```
### Q16.3
```ml
import pandas as pd
d = pd.DataFrame({"aaye": pd.to_datetime(["2026-01-01 10:00",
                                          "2026-01-01 10:10",
                                          "2026-01-01 11:00"]),
                  "gaye": pd.to_datetime(["2026-01-01 10:30",
                                          "2026-01-01 11:05",
                                          "2026-01-01 11:20"])})
e = pd.concat([pd.Series(1, d["aaye"]), pd.Series(-1, d["gaye"])])
ab = e.groupby(level=0).sum().sort_index().cumsum()
print("max", ab.max(), "log,", ab.idxmax().strftime("%H:%M"), "baje")
```
Aana +1, jaana -1, phir samay ke kram mein cumsum. Hotel, parking, meeting room: sab yahi sawaal hai. Theek usi pal par koi jaaye aur koi aaye to ginti ka niyam poochho.
### Q16.4
```ml
from chaipoint import bikri
d = bikri()
chai = set(d.loc[d["cheez"] == "Chai", "grahak"])
lassi = set(d.loc[d["cheez"] == "Lassi", "grahak"])
print(sorted(chai - lassi))
```
`d[d["cheez"] != "Lassi"]` galat hota: woh sirf row hatata hai, grahak nahi.
### Q16.5
```ml
import pandas as pd
d = pd.DataFrame({"naam": list("ABCD"), "team": ["x", "x", "y", "y"],
                  "rs": [90, 70, 60, 60]})
a = d.groupby("team", as_index=False).agg(avg=("rs", "mean"))
j = d.merge(a, on="team", how="left", validate="m:1")
print(j.loc[j["rs"] > j["avg"], "naam"].tolist())
```
`transform` chhota hai aur row badhne ka khatra nahi. `merge` wala tareeka SQL jaisa hai, aur tab kaam aata hai jab average kisi doosri file se aaye.
### R4.1
Seedha column ganit, `np.where` ya `np.select`, `map` dictionary se, aur `.str` / `.dt` / `cut`. Inse na ho tabhi `apply`.
### R4.2
Ek baar CSV se Parquet bana lo (chunks ya DuckDB se), roz sirf 4 column padho. Ya seedha DuckDB mein `SELECT ... GROUP BY` file par. Sawaal yeh bhi: file roz poori kyun aati hai, sirf naya din nahi aa sakta?
### R4.3
Filter ki copy par kaam, aur `["y"]` par `inplace`. Dono ka asar asli par nahi. `df.loc[(df["x"] > 1) & df["y"].isna(), "y"] = 0`.
### R4.4
```ml pytest
import pandas as pd

def jodo(a, b):
    return a.merge(b, on="id", how="left", validate="m:1")

def test_row_nahi_badhi():
    a = pd.DataFrame({"id": [1, 1, 2, 9]})
    b = pd.DataFrame({"id": [1, 2], "x": [5, 6]})
    j = jodo(a, b)
    assert len(j) == len(a)
    assert j["x"].isna().sum() == 1
```
### R4.5
Bill ki ginti (kahin chhote bill wale grahak chale to nahi gaye), kul bikri, aur median. Average badh sakta hai jab dhanda ghat raha ho.
### R4.6
Pehle poochho kyun alag hai. int se float bana matlab kahin khaali aaya tha. Wajah samajh kar jaan-boojh kar chhodna theek hai, bas test hara karne ke liye nahi.
### R4.7
File padhte hi schema ki jaanch: zaroori column na ho to **ruko** aur khabar bhejo. 0 wali report bhejne se report na bhejna behtar hai. Saath mein: "kul 0 ya pichhle din se bahut alag ho to roko".
### R4.8
Pandas: `groupby(["shehar", "grahak"])` ka jod, phir shehar mein `rank` ya sort + `head(3)`. 1 crore row 3 column ke saath aksar RAM mein aa jaati hai, `category` lagao. Usse bada ho to wahi kaam DuckDB ya warehouse mein: `GROUP BY`, phir `RANK() OVER (PARTITION BY shehar ORDER BY kul DESC)`.
### P4
Pehle `report.py`, saare pure function:
```ml file=report.py
"""Dadi Niwas: kachchi files se mahine ki report."""
import json
from pathlib import Path
import pandas as pd
import pandera.pandas as pa

VAADA = pa.DataFrameSchema({
    "tareekh": pa.Column("datetime64[us]"),
    "kamra": pa.Column(int, pa.Check.in_range(101, 108)),
    "rakam": pa.Column(int, pa.Check.in_range(1, 10000)),
    "tareeka": pa.Column(str, pa.Check.isin(["UPI", "Cash",
                                             "pata nahi"])),
}, strict=True)


def tareekh_do_format(s):
    iso = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    return iso.fillna(pd.to_datetime(s, format="%d/%m/%Y",
                                     errors="coerce"))


def saaf_kiraya(d):
    """Kachchi kiraya file (sab text) se saaf table."""
    d = d.rename(columns=lambda c: c.strip().lower())
    d = d.drop_duplicates(ignore_index=True)
    pay = d["tareeka"].str.strip().str.lower()
    return d.assign(
        tareekh=tareekh_do_format(d["tareekh"]),
        kamra=d["kamra"].str.extract(r"(\d+)")[0].astype(int),
        rakam=d["rakam"].str.replace(r"\D", "", regex=True).astype(int),
        tareeka=pay.map({"upi": "UPI", "cash": "Cash"})
                   .fillna("pata nahi"))


def padho(folder):
    f = Path(folder)
    k = pd.json_normalize(json.loads((f / "kirayedar.json").read_text()))
    k = k.rename(columns={"kirayedar.naam": "naam",
                          "kirayedar.kiraya": "kiraya"})
    k["se"] = pd.to_datetime(k["se"], format="%Y-%m-%d")
    kachcha = pd.read_csv(f / "kiraya.csv", dtype="str")
    sheets = pd.read_excel(f / "kharcha.xlsx", sheet_name=None, skiprows=2)
    kh = (pd.concat(sheets, names=["mahina", "x"]).reset_index("mahina")
          .reset_index(drop=True))
    return k, kachcha, kh


def haal(k, p, mahine):
    """Har kirayedar x har mahina: kitna banta hai, kitna aaya."""
    m = pd.DataFrame({"mahina": mahine})
    t = k.merge(m, how="cross")
    t = t[t["se"].dt.strftime("%Y-%m") <= t["mahina"]]
    aaya = (p.assign(mahina=p["tareekh"].dt.strftime("%Y-%m"))
            .groupby(["kamra", "mahina"], as_index=False)
            .agg(aaya=("rakam", "sum")))
    t = t.merge(aaya, on=["kamra", "mahina"], how="left", validate="1:1")
    t["aaya"] = t["aaya"].fillna(0).astype(int)
    return t.assign(baaki=t["kiraya"] - t["aaya"]).drop(columns="se")


def saar(t, kh):
    s = t.groupby("mahina").agg(banta=("kiraya", "sum"),
                                aaya=("aaya", "sum"),
                                baaki=("baaki", "sum"))
    s["kharcha"] = kh.groupby("mahina")["rs"].sum()
    return s.assign(bacha=s["aaya"] - s["kharcha"]).reset_index()
```
Test:
```ml pytest
import pandas as pd
from pandas.testing import assert_frame_equal
from report import haal, saaf_kiraya

def test_safai():
    d = pd.DataFrame({"Tareekh ": ["05/01/2026", "2026-01-06"],
                      "Kamra": ["Room 101", "102"],
                      "Rakam": ["Rs 6,000", "5500/-"],
                      "Tareeka": ["upi ", None]})
    chahiye = pd.DataFrame({
        "tareekh": pd.to_datetime(["2026-01-05", "2026-01-06"]),
        "kamra": [101, 102], "rakam": [6000, 5500],
        "tareeka": ["UPI", "pata nahi"]})
    assert_frame_equal(saaf_kiraya(d), chahiye)

K = pd.DataFrame({"kamra": [101, 108], "naam": ["R", "O"],
                  "kiraya": [100, 50],
                  "se": pd.to_datetime(["2025-01-01", "2026-02-01"])})
P = pd.DataFrame({"tareekh": pd.to_datetime(["2026-01-03", "2026-01-09"]),
                  "kamra": [101, 101], "rakam": [40, 40]})

def test_baad_mein_aaya():
    t = haal(K, P, ["2026-01", "2026-02"])
    assert t[t["kamra"] == 108]["mahina"].tolist() == ["2026-02"]

def test_do_kisht_judi():
    t = haal(K, P, ["2026-01"])
    assert t["aaya"].tolist() == [80] and t["baaki"].tolist() == [20]
```
Ab chalao aur Excel banao:
```ml
import pandas as pd
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from kachcha import MAHINE, banao
from report import VAADA, haal, padho, saaf_kiraya, saar

k, kachcha, kh = padho(banao())
p = VAADA.validate(kachcha.pipe(saaf_kiraya), lazy=True)
print("SAFAI LOG")
print(f"kiraya: {len(kachcha)} row se {len(p)}, tareeka khaali "
      f"{(p['tareeka'] == 'pata nahi').sum()}")
t = haal(k, p, MAHINE)
s = saar(t, kh)
print("\nMAHINE KA HAAL"); print(s.to_string(index=False))
baaki = (t[t["baaki"] > 0].groupby(["kamra", "naam"], as_index=False)
         .agg(mahine=("mahina", ", ".join), baaki=("baaki", "sum"))
         .sort_values("baaki", ascending=False))
print("\nBAAKI WALE"); print(baaki.to_string(index=False))

assert t["aaya"].sum() == p["rakam"].sum()           # koi paisa na chhoote
assert s["kharcha"].sum() == kh["rs"].sum()
assert (t["baaki"] >= 0).all()
print("sab jaanch paas")

FILE = "Dadi-ki-report.xlsx"
sheets = {"Saar": s, "Baaki": baaki, "Kharcha": kh, "Data": t}
with pd.ExcelWriter(FILE, engine="openpyxl") as w:
    for naam, table in sheets.items():
        table.to_excel(w, sheet_name=naam, index=False)
        ws = w.sheets[naam]
        ws.freeze_panes = "A2"
        for i, c in enumerate(table.columns, 1):
            ws.cell(1, i).font = Font(bold=True, color="FFFFFF")
            ws.cell(1, i).fill = PatternFill("solid", fgColor="1F4E79")
            lamba = max(len(str(x)) for x in [c, *table[c]])
            ws.column_dimensions[get_column_letter(i)].width = lamba + 4
            if c != "kamra" and pd.api.types.is_numeric_dtype(table[c]):
                for cell in ws[get_column_letter(i)][1:]:
                    cell.number_format = '"Rs "#,##0'
                    if c == "baaki" and cell.value > 0:
                        cell.font = Font(color="C0392B", bold=True)
    ws = w.sheets["Saar"]
    g = BarChart(); g.title = "Aaya aur kharcha"
    for col in (3, 5):                               # aaya, kharcha
        g.add_data(Reference(ws, min_col=col, min_row=1,
                             max_row=len(s) + 1), titles_from_data=True)
    g.set_categories(Reference(ws, min_col=1, min_row=2,
                               max_row=len(s) + 1))
    ws.add_chart(g, "A8")

wapas = pd.read_excel(FILE, sheet_name=None)
print(f"{FILE}:", ", ".join(wapas))
assert wapas["Saar"]["bacha"].sum() == s["bacha"].sum()

x = p.assign(din=p["tareekh"].dt.day).merge(
    k[["kamra", "naam", "kiraya"]], on="kamra", validate="m:1")
print("\nAADAT")
print(x.groupby("naam").agg(
    aam_din=("din", "median"),
    aadha=("rakam", lambda r: int((r < x.loc[r.index, "kiraya"]).sum())))
    .sort_values("aam_din", ascending=False).head(4))
```
Sabse zaroori line `how="cross"` wali hai. Jisne kuch nahi diya uski kiraya file mein row hi nahi hoti. Sirf mile hue paise dekhte to "nahi diya" kabhi dikhta hi nahi. Isliye pehle **banta kitna hai** ki poori table, phir usme mila hua paisa.

Excel mein "Rs" sirf format hai, andar number hai. Isliye Dadi wahan bhi jod laga sakti hain. Rakam ko `f"Rs {x}"` text bana kar likhte to `SUM` 0 deta.

Ek kami bhi likh do: hum maan rahe hain ki paisa jis mahine aaya usi mahine ka kiraya hai. February mein diya January ka baaki is report mein February ka gina jaayega. Dadi se niyam poochho.

Apne aap chalane ke liye Mac/Linux par `cron`, Windows par Task Scheduler. `0 9 25 * *` ka matlab: har mahine ki 25 ko subah 9 baje. Error aaye to khabar kaise milegi, yeh Data Analyst guide ke chapter 37 mein.
