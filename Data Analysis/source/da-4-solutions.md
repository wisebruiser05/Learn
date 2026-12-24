### Q14.1
```ml
from pathlib import Path
import pandas as pd

def kholo(path):
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return pd.read_csv(path, encoding=enc), enc
        except UnicodeDecodeError:
            continue
    raise ValueError(f"{path}: encoding samajh nahi aayi")

Path("a.csv").write_bytes("naam\nरिया\n".encode("utf-8"))
Path("b.csv").write_bytes("naam\nJosé\n".encode("cp1252"))
for f in ("a.csv", "b.csv"):
    t, enc = kholo(f)
    print(f, enc, t["naam"].tolist())
```
`utf-8-sig` dono utf-8 (BOM ke saath aur bina) padh leta hai. Kram zaroori hai: cp1252 pehle rakhte to Hindi bhi "khul" jaati, par kachre ki tarah.
### Q14.2
```ml
import pandas as pd

jawab = [{"order_id": 1, "items": [{"id": 101, "n": 2}, {"id": 104, "n": 1}]},
         {"order_id": 2, "items": []}]
o = pd.json_normalize(jawab)[["order_id"]]
i = pd.json_normalize(jawab, "items", ["order_id"])
i["order_id"] = i["order_id"].astype(int)
print(o.merge(i, on="order_id", how="left").to_string(index=False))
```
Orders ki apni table banao, items ki apni, phir left join. Do grain, do table.
### Q14.3
```ml
import requests
from nakli_api import aaye, shuru

URL = shuru() + "/orders"
poocha = 0
try:
    for k in range(4):
        poocha += 1
        r = requests.get(URL, timeout=5,
                         headers={"Authorization": "Bearer galat"})
        if r.status_code in (429, 500, 502, 503):
            continue
        r.raise_for_status()
except requests.HTTPError as e:
    print("ruka:", e.response.status_code, "| koshish:", poocha)
```
Sirf ek baar, aur yahi sahi hai. 401 ka matlab "tum nahi", "baad mein aao" nahi. Baar-baar koshish se account band bhi ho sakta hai.
### Q14.4
```ml
import pandas as pd
from riyamart import ganda

p = ganda() / "grahak.xlsx"
print("sheet:", pd.ExcelFile(p).sheet_names)
t = pd.read_excel(p, usecols=["grahak_id", "shehar"])
print(t.shape, t.head(2).to_dict("records"))
```
### Q14.5
API ya download button hai kya? Site ki shartein kya kehti hain? `robots.txt` us page ko mana karta hai kya? Data mein kisi insaan ki niji jaankari hai kya? Din mein kitni baar chahiye, aur kitna dheere maangu ki site par bojh na pade? Company ke kaam ke liye ho to legal team se bhi poochho.
### Q15.1
```ml
import pandas as pd
from profilekit import shak
from riyamart import ganda

def shak2(s):
    out = shak(s)
    if pd.api.types.is_numeric_dtype(s) and (n := (s == 0).sum()):
        out += f", 0 hai {n} baar"
    return out.strip(", ")

i = pd.read_csv(ganda() / "items.csv")
for c in i:
    print(f"{c:<10}", shak2(i[c]) or "theek")
```
### Q15.2
```ml
import pandas as pd
from riyamart import ganda

s = pd.read_csv(ganda() / "orders.csv")["Tareekh"]
iso = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
sab = iso.fillna(pd.to_datetime(s, format="%d/%m/%Y", errors="coerce"))
t = pd.DataFrame({"sirf_iso": iso.dt.strftime("%Y-%m").value_counts(),
                  "sab": sab.dt.strftime("%Y-%m").value_counts()})
print(t.sort_index().tail(4).to_string())
```
Sirf ISO se har mahina kareeb 30% chhota dikhta hai. Koi keh dega "data adhoora aaya", jabki bas format alag tha.
### Q15.3
```ml
import pandas as pd
from riyamart import ganda, saaf

i = pd.read_csv(ganda() / "items.csv")
i["daam"] = pd.to_numeric(i["daam"].astype(str).str.replace("Rs ", ""))
o = saaf()["orders"]
j = i.merge(o[o["haal"] == "pahuncha"], on="order_id")
j["rakam"] = j["kitne"] * j["daam"] * (1 - j["chhoot"] / 100)
bade = j[j["kitne"] >= 500]
kul, galat = j["rakam"].sum(), bade["rakam"].sum()
print(f"kul {kul:.0f}, inme se {len(bade)} line ka {galat:.0f}")
print(f"phoolav: {galat / (kul - galat):.0%}")
```
11 hazaar mein 4 line, aur bikri 25% phool gayi. Isliye chhota percent bhi dekhna padta hai.
### Q15.4
```ml
from profilekit import profile
from riyamart import saaf

print(profile(saaf()["orders"])[["type", "alag", "shak"]].to_string())
```
Ek bhi `shak` nahi bacha, yani likhavat, type aur khaali sab theek. Par iska matlab "data sahi hai" nahi: profile yeh nahi jaanta ki koi order do baar bill hua ya bilkul gayab hai. Accuracy ke liye finance se milaan hi karna hoga (Chapter 18).
### Q15.5
```ml
import pandas as pd

def subah(t, aaj, aam_ginti):
    gadbad = []
    if t["tareekh"].max() < aaj - pd.Timedelta(days=1):
        gadbad.append(f"purana data, aakhri {t['tareekh'].max().date()}")
    if len(t) < 0.5 * aam_ginti:
        gadbad.append(f"sirf {len(t)} row, aam taur par {aam_ginti}")
    return gadbad or ["OK"]

t = pd.DataFrame({"tareekh": pd.to_datetime(["2026-12-20"] * 3)})
print(subah(t, pd.Timestamp("2026-12-23"), aam_ginti=10))
```
`aam_ginti` pichhle 4 hafte ke usi din ka median lo, kyunki ravivar aur mangal alag hote hain.
### Q16.1
(a) MCAR. (b) MNAR: khaali hona khud wajan par tika hai. (c) MAR: khaali hona app ke type se samajh aata hai.
### Q16.2
```ml
import pandas as pd
from riyamart import ganda

g = pd.read_excel(ganda() / "grahak.xlsx")
s = g["shehar"].str.strip().str.lower().replace({"new delhi": "delhi"})
r = g["zariya"].isna().groupby(s).agg(["sum", "mean", "size"])
r["mean"] = (100 * r["mean"]).round(1)
print(r.to_string())
```
Har shehar mein 5 se 9% ke beech, aur ginti 5 se 10 ki. Koi pakka pattern nahi. Faisla: "pata nahi" rakhenge, bharenge nahi, aur report mein 35 likhenge.
### Q16.3
```ml
import pandas as pd
from riyamart import ganda

g = pd.read_excel(ganda() / "grahak.xlsx")
m = g["kab_juda"].dt.to_period("M").value_counts().sort_index()
sab = pd.period_range("2025-01", "2026-12", freq="M")
print("gayab:", [str(x) for x in sab.difference(m.index)])
print("aakhri mahina:", m.index[-1], m.iloc[-1])
```
Timeliness aur completeness. July 2026 ke baad koi naya account nahi hai. Yeh ya to export ki galti hai, ya sach mein naye grahak band ho gaye. Turant poochho, kyunki bikri ki poori kahani isi par tiki hai.
### Q16.4
```ml
import re

def naam_saaf(cols):
    out = [re.sub(r"[^a-z0-9]+", "_", c.strip().lower()).strip("_")
           for c in cols]
    if len(set(out)) < len(out):
        raise ValueError(f"do column ek jaise: {out}")
    return out

print(naam_saaf([" Order ID", "Rakam (Rs)"]))
try:
    naam_saaf([" Order ID", "Order ID"])
except ValueError as e:
    print(e)
```
### Q16.5
Yeh MNAR hai: jo gayab hain wahi sabse late hain. Average jhootha achha aayega. Main likhunga: "92% order ka median itna hai. Baaki 8% ka samay nahi mila aur woh shayad sabse late the, isliye asli number isse kharab hai." Saath mein khaali ka % har hafte dikhaunga, aur app theek karwane ko kahunga.
### Q17.1
```ml
import pandas as pd

def din_padho(s):
    t = pd.Series(pd.NaT, index=s.index, dtype="datetime64[us]")
    for f in ("%Y-%m-%d", "%d/%m/%Y", "%d %b %Y"):
        t = t.fillna(pd.to_datetime(s, format=f, errors="coerce"))
    return t, int((s.notna() & t.isna()).sum())

s = pd.Series(["2026-12-05", "05/12/2026", "5 Dec 2026", "kal", None])
t, nahi = din_padho(s)
print(t.dt.strftime("%d %b %Y").tolist(), "| nahi padhi:", nahi)
```
### Q17.2
```ml
import pandas as pd
from riyamart import ganda

s = pd.read_csv(ganda() / "orders.csv")["Tareekh"]
x = s[s.str.contains("/")].str.split("/", expand=True).astype(int)
dono = (x[0] <= 12) & (x[1] <= 12)
print("slash:", len(x), "| dono tarah padhi jaaye:", dono.sum(),
      "| din > 12:", (x[0] > 12).sum(), "| beech wala > 12:",
      (x[1] > 12).sum())
```
Beech wala number kabhi 12 se upar nahi gaya, isliye pakka DD/MM hai. Agar dono taraf 12 se upar milte to file mein do format mile hue hote. 574 ka sach sirf isi saboot se pata chalta hai.
### Q17.3
```ml
from riyamart import bikri

b = bikri()
b = b[b["haal"] == "pahuncha"]
def had(s):
    q1, q3 = s.quantile([.25, .75])
    return q3 + 1.5 * (q3 - q1)
h = b.groupby("category")["rakam"].transform(had)
print("category wali had:", (b["rakam"] > h).sum(),
      "| ek hi had:", (b["rakam"] > had(b["rakam"])).sum())
print((b["rakam"] > h).groupby(b["category"]).sum().to_dict())
```
Ab Chawal, Mithai aur Chai nahi pakde gaye, sirf Snacks ki 421 line. Aur woh sab Namkeen hain, jiska daam Chips aur Biscuit se kai guna hai. Dher badla to "outlier" bhi badal gaya. Yahi saboot hai ki outlier koi sach nahi, ek nazariya hai.
### Q17.4
```ml
import re
import pandas as pd

def paisa(x):
    t = str(x).lower().replace(",", "").strip()
    m = re.search(r"\d+(\.\d+)?", t)
    v = float(m[0])
    return -v if t.startswith(("-", "(")) else v

for x in ["1,20,000.50", "-Rs 45", "Rs. 99", "12-15"]:
    n = len(re.findall(r"\d+(?:\.\d+)?", x.replace(",", "")))
    print(f"{x:<12} {paisa(x):>9}", "<- do number, alag rakho" if n > 1
          else "")
```
`12-15` ek range hai aur function ne chup-chaap 12 le liya. Jahan do number milein, NaN do aur ginti batao.
### Q17.5
Phone same aur naam 90% se zyada milta hai: ek maan sakte hain, par apne aap mat jodo, `shayad_ek` flag lagao. Sirf naam milta ho to kabhi nahi. Ghar mein ek phone se do log bhi order karte hain. Jodna ho to purani dono id sambhal kar rakho, taaki wapas alag ho sake.
### Q18.1
```ml
import pandas as pd
from riyamart import ganda
from safai import Log, saaf_items

def pakki_items(t, had):
    theek, alag = saaf_items(t, Log())
    hissa = len(alag) / len(t)
    if hissa > had:
        raise ValueError(f"alag {hissa:.3%} > had {had:.2%}, ruk gaye")
    return theek

t = pd.read_csv(ganda() / "items.csv")
print("1% had   :", len(pakki_items(t, 0.01)), "rows")
try:
    pakki_items(t, 0.0001)
except ValueError as e:
    print("0.01% had:", e)
```
Had pichhle mahino ke aam hisse se thodi upar rakho. Bahut kam rakhoge to roz jhootha alarm, aur log dekhna band kar denge.
### Q18.2
```ml
import pandera.pandas as pa
from riyamart import SHEHAR, ganda
from safai import chalao

GRAHAK = pa.DataFrameSchema({
    "grahak_id": pa.Column(int, unique=True),
    "naam": pa.Column(str),
    "shehar": pa.Column(str, pa.Check.isin(SHEHAR)),
    "kab_juda": pa.Column("datetime64[us]"),
    "zariya": pa.Column(str, pa.Check.isin(
        ["Dost", "Instagram", "Google", "Offline", "pata nahi"]))},
    strict=True)
ganda()
g = chalao()[0]["grahak"]
print("theek:", len(GRAHAK.validate(g, lazy=True)))
```
### Q18.3
```ml
from riyamart import bikri, saaf

d = saaf()
g = d["grahak"][~d["grahak"]["grahak_id"].isin([193, 28, 5])]
j = d["orders"].merge(g, on="grahak_id", how="left",
                      validate="m:1", indicator=True)
anath = j[j["_merge"] == "left_only"]
b = bikri(d)
r = b[(b["haal"] == "pahuncha") & b["order_id"].isin(anath["order_id"])]
print("anath order:", len(anath), "| bikri Rs", round(r["rakam"].sum()))
```
`inner` join karte to yeh bikri chup-chaap gayab ho jaati. Isliye left join, `_merge` ki ginti, aur anath ko "pata nahi" shehar dena.
### Q18.4
(a) Nahi, har baar rows judengi. (b) Nahi, har baar 18% aur badhega. Naya column banao. (c) Haan, saaf ko phir saaf karne se kuch nahi badalta. (d) Haan, us din ka purana hat kar naya aata hai. Bas dono ek transaction mein ho.
### Q18.5
(1) Paribhasha milao: tax, cancel, wapas, delivery fee dono mein kya hai. (2) Samay milao: kaunsi tareekh, order ki ya paise aane ki, aur raat 12 baje kiska. (3) Mahina, phir din par todo: farak kis din mein hai? (4) Us din ke order id dono list se anti join karo. (5) Bache hue 10 order haath se dekho aur kaaran likho. Farak ka har hissa jab tak naam na pa jaaye, tab tak kaam baaki hai.
### R4.1
UTF-8 file cp1252 ke chashme se padhi gayi. `encoding="utf-8"` se dobara padho. Kachra already save ho chuka ho to asli file wapas maango.
### R4.2
Completeness: khaali kitna? Uniqueness: dohri? Validity: niyam ke andar? Consistency: ek naam? Accuracy: sach se milta hai? Timeliness: samay par aaya?
### R4.3
ISO tareekh `2025-01-12` bhi 1 December padhi jaati hai, bina error. Har format alag padho.
### R4.4
MCAR: register par paani gir gaya. MAR: ek hi teacher attendance likhna bhoolta hai. MNAR: jo bachcha bimaar hai uski bimari ki baat khaali hai, kyunki woh aaya hi nahi batane.
### R4.5
Ek page fail hua aur code ne chhod diya; data laate samay naye order aaye aur page khisak gaye; filter ya access ki wajah se tumhe kam dikhta hai. `total` se ginti milao.
### R4.6
```ml
import pandas as pd

def iqr_had(s):
    q1, q3 = s.quantile([.25, .75])
    return float(q1 - 1.5 * (q3 - q1)), float(q3 + 1.5 * (q3 - q1))

s = pd.Series([10, 12, 11, 13, 12, 95])
print(iqr_had(s))
```
95 had se bahar hai, par hataunga tabhi jab kaaran pata ho. Marks hain to 95 sabse achha bachcha hai, umar hai to shayad Dadi.
### R4.7
Kitni baar bhi chalao, nateeja same. Todne wala: roz ki file ko purani file ke neeche jodna, bina dekhe ki aaj ka pehle se hai ya nahi.
### R4.8
`validate="m:1"` daayein ki dohri key par error deta hai, isliye rows badhne se pehle hi pakad leta hai. `indicator=True` woh rows dikhata hai jinhe jodi nahi mili.
### P4
```ml file=factory.py
"""Ek command: kachcha/ se saaf/bikri.parquet, jaanch ke baad hi."""
import shutil
from pathlib import Path
import pandas as pd
from riyamart import SHEHAR, bikri as finance_bikri
from safai import Log, saaf_grahak, saaf_items, saaf_orders

COLS = ["order_id", "saaman_id", "grahak_id", "tareekh", "haal", "payment",
        "chhoot", "shehar", "zariya", "saaman", "category", "kitne",
        "daam", "laagat", "rakam"]


def padho(k):
    k = Path(k)
    return {"orders": pd.read_csv(k / "orders.csv"),
            "items": pd.read_csv(k / "items.csv"),
            "grahak": pd.read_excel(k / "grahak.xlsx"),
            "saaman": pd.read_json(k / "saaman.json")}


def banao(kachcha):
    log, d = Log(), {}
    d["orders"] = saaf_orders(kachcha["orders"], log)
    d["grahak"] = saaf_grahak(kachcha["grahak"], log).drop(columns="naam")
    d["items"], d["alag"] = saaf_items(kachcha["items"], log)
    t = (d["items"]
         .merge(d["orders"], on="order_id", how="left", validate="m:1")
         .merge(d["grahak"], on="grahak_id", how="left", validate="m:1")
         .merge(kachcha["saaman"].drop(columns="daam"), on="saaman_id",
                how="left", validate="m:1"))
    t["rakam"] = t["kitne"] * t["daam"] * (1 - t["chhoot"] / 100)
    d["bikri"] = t[COLS].sort_values(["order_id", "saaman_id"],
                                     ignore_index=True)
    return d, log.table()


def kul(t):
    return t.loc[t["haal"] == "pahuncha", "rakam"].sum()


JAANCH = {
    "koi item gayab nahi": lambda k, d: len(k["items"])
        == len(d["items"]) + len(d["alag"]),
    "orders = padha - dohri": lambda k, d: len(d["orders"])
        == len(k["orders"].drop_duplicates()),
    "grain: order + saaman": lambda k, d: not d["bikri"].duplicated(
        ["order_id", "saaman_id"]).any(),
    "har line ka order, grahak, saaman": lambda k, d: d["bikri"][
        ["haal", "shehar", "category"]].notna().all().all(),
    "shehar 5 mein se": lambda k, d: d["grahak"]["shehar"].isin(SHEHAR).all(),
    "tareekh 2025-26": lambda k, d: d["orders"]["tareekh"].between(
        "2025-01-01", "2026-12-31").all(),
    "rakam plus mein": lambda k, d: (d["bikri"]["rakam"] > 0).all()}


def chalao(kachcha="kachcha", saaf="saaf", had=0.005):
    k = padho(kachcha)
    d, log = banao(k)
    j = {naam: bool(f(k, d)) for naam, f in JAANCH.items()}
    if not all(j.values()):
        raise ValueError(f"jaanch fail: {[n for n, ok in j.items() if not ok]}")
    fin, ham = kul(finance_bikri()), kul(d["bikri"])
    farak = abs(fin - ham) / fin
    if farak > had:
        raise ValueError(f"finance se farak {farak:.2%}")
    naya, s = Path(saaf + "_naya"), Path(saaf)
    shutil.rmtree(naya, ignore_errors=True)
    naya.mkdir()
    d["bikri"].to_parquet(naya / "bikri.parquet", index=False)
    d["alag"].to_csv(naya / "alag.csv", index=False)
    milaan = pd.DataFrame({"finance": [fin], "hamara": [ham],
                           "farak": [fin - ham]})
    jt = pd.Series(j, name="theek").rename_axis("jaanch").reset_index()
    (naya / "report.html").write_text(
        "<h1>Safai report</h1>" + "".join(
            f"<h2>{n}</h2>{t.to_html(index=False)}" for n, t in
            [("Kadam", log), ("Jaanch", jt), ("Milaan", milaan)]))
    shutil.rmtree(s, ignore_errors=True)
    naya.rename(s)
    return {"padha": {n: len(t) for n, t in k.items()},
            "saaf": {n: len(d[n]) for n in ("orders", "items", "alag")},
            "jaanch": f"{sum(j.values())}/{len(j)} OK",
            "milaan": f"finance {fin} | hamara {ham} | farak {farak:.2%}",
            "likha": sorted(p.name for p in s.iterdir())}
```
```ml
from factory import chalao
from riyamart import ganda

ganda()
for k, v in chalao().items():
    print(f"{k:<8}: {v}")
```
Test. Aakhri test sabse zaroori hai: jaanch fail, purani file zinda:
```ml pytest
import pandas as pd
import pytest
from factory import chalao
from riyamart import ganda

@pytest.fixture
def jagah(tmp_path):
    ganda(tmp_path / "k")
    return str(tmp_path / "k"), str(tmp_path / "s")

def test_naam_nahi_jaata_aur_grain_sahi(jagah):
    chalao(*jagah)
    t = pd.read_parquet(jagah[1] + "/bikri.parquet")
    assert "naam" not in t
    assert not t.duplicated(["order_id", "saaman_id"]).any()

def test_dobara_chalao_same(jagah):
    chalao(*jagah)
    a = pd.read_parquet(jagah[1] + "/bikri.parquet")
    chalao(*jagah)
    assert a.equals(pd.read_parquet(jagah[1] + "/bikri.parquet"))

def test_milaan_had_se_bahar_to_ruko(jagah):
    with pytest.raises(ValueError, match="finance"):
        chalao(*jagah, had=0.0001)

def test_anath_order_par_ruko_purani_file_bache(jagah):
    chalao(*jagah)
    p = jagah[0] + "/orders.csv"
    o = pd.read_csv(p)
    o.loc[0, "Grahak ID"] = 99999          # yeh grahak hai hi nahi
    o.to_csv(p, index=False)
    with pytest.raises(ValueError, match="grahak"):
        chalao(*jagah)
    assert len(pd.read_parquet(jagah[1] + "/bikri.parquet")) == 11090
```
`saaf_naya` mein likh kar naam badalna isliye: likhte-likhte bijli gayi to purani `saaf/` poori hai, aadhi nahi. Extra challenge mein "₹" jodoge to `to_numeric` error dega. Woh bhi achha hai: chup-chaap galat hone se rukna behtar.
