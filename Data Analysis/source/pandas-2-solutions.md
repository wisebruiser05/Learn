### Q5.1
```ml
import numpy as np
from chaipoint import bikri, DAAM

asli = bikri()
d = asli.copy()
d["rakam"] = d["rakam"].astype("float64")
khaali = np.random.default_rng(0).random(len(d)) < 0.05
d.loc[khaali, "rakam"] = np.nan
print("khaali:", d["rakam"].isna().sum())
d["rakam"] = d["rakam"].fillna(d["kitne"] * d["cheez"].map(DAAM))
print("asli se same:", (d["rakam"] == asli["rakam"]).all())
```
Sabse achha bharna woh hai jahan andaza hai hi nahi: doosre column se hisaab nikal aata hai. Median bharne se pehle hamesha yeh dekho.
### Q5.2
```ml
import pandas as pd

def khaali_report(df):
    n = df.isna().sum()
    r = pd.DataFrame({"ginti": n, "percent": (n / len(df) * 100).round(1)})
    return r[r["ginti"] > 0].sort_values("ginti", ascending=False)

print(khaali_report(pd.DataFrame({"a": [1, None, 3], "b": [1, 2, 3],
                                  "c": [None, None, "x"]})))
```
### Q5.3
```ml
import pandas as pd
u = pd.Series([25, None, 40])
print(u.mean(), u.fillna(0).mean().round(1))
```
0 wala galat: kisi ki umar 0 nahi hai. 32.5 sahi hisaab hai, par sirf 2 logon ka. Report mein dono baat likho.
### Q5.4
```ml
import pandas as pd
a, b = pd.Series([30, None, 32]), pd.Series([31, 29, None])
print(a.combine_first(b).tolist(), a.fillna(b).tolist())
```
SQL mein yahi `COALESCE(a, b)` hai.
### Q5.5
```ml
import pandas as pd
d = pd.DataFrame({"naam": ["Riya", "Aman", "Zoya"],
                  "phone": ["98", None, None],
                  "email": [None, "a@x", None]})
print(d.dropna(subset=["phone", "email"], how="all"))
```
`how="all"` = dono khaali hon tabhi hatao.
### Q6.1
```ml
import pandas as pd
s = pd.Series(["Riya", "riya ", "RIYA", "Aman"])
print(s.nunique(), s.str.strip().str.lower().nunique())
```
### Q6.2
```ml
import pandas as pd
g = pd.DataFrame({"grahak_id": [1, 2, 1, 1],
                  "shehar": ["Pune", "Agra", "Delhi", "Jaipur"],
                  "badla": pd.to_datetime(["2026-01-01", "2026-01-02",
                                           "2026-03-01", "2026-02-01"])})
print(g.sort_values("badla").drop_duplicates("grahak_id", keep="last"))
```
Sort ke bina `keep="last"` sirf file ka aakhri deta: Jaipur, jo galat hai.
### Q6.3
```ml
import pandas as pd
s = pd.Series(["12%", "7.5%", "NA", "9 %"])
n = pd.to_numeric(s.str.replace(r"[%\s]", "", regex=True),
                  errors="coerce") / 100
print(n.round(4).tolist())
```
### Q6.4
```ml
import pandas as pd
s = pd.Series(["True", "False", "yes", "no", None])
haan = {"true": True, "yes": True, "false": False, "no": False}
b = s.str.lower().map(haan).astype("boolean")
print(b.tolist(), b.dtype)
```
`astype(bool)` seedha mat lagana: khaali na ho aisa har text `True` ban jaata hai, `"False"` bhi.
### Q6.5
```ml
import pandas as pd
print(pd.to_datetime(46027, unit="D", origin="1899-12-30").date())
```
Excel din ginta hai. 1900 ko leap year maanne ki purani galti ki wajah se shuru 30 December 1899 likha jaata hai.
### Q7.1
```ml
import pandas as pd
s = pd.Series(["Riya<riya@gmail.com>", "Aman <aman@dukaan.in>"])
t = s.str.extract(r"^(?P<naam>\w+)\s*<(?P<email>[^>]+)>")
t["domain"] = t["email"].str.split("@").str[1]
print(t)
```
### Q7.2
```ml
import pandas as pd
s = pd.Series(["2BHK, Pune, 18k", "1BHK, Delhi, 12.5k"])
t = s.str.extract(r"(?P<kamre>\d+)BHK, (?P<shehar>\w+), (?P<rs>[\d.]+)k")
t["kamre"] = t["kamre"].astype(int)
t["rs"] = (t["rs"].astype(float) * 1000).astype(int)
print(t)
```
### Q7.3
```ml
import pandas as pd
r = pd.Series(["Achha chai", "bekaar service",
               "chai thandi thi, bekaar", "badhiya"])
w = r.str.lower().str.replace(r"[^a-z ]", "", regex=True).str.split()
print(w.explode().value_counts().head(3))
```
`explode` list ke har tukde ko apni row deta hai.
### Q7.4
```ml
import pandas as pd
g = pd.Series(["08ABCDE1234F1Z5", "27XYZ"])
ok = g.str.fullmatch(r"\d{2}[A-Z]{5}\d{4}[A-Z][A-Z0-9]Z[A-Z0-9]")
print(ok.tolist(), g.where(ok).str[:2].tolist())
```
Yeh sirf format ki jaanch hai. Number asli hai ya nahi, woh GST portal batayega.
### Q7.5
```ml
import pandas as pd
s = pd.Series(["Sharma, Riya", "Riya Sharma"])
print(s.str.replace(r"^(\w+),\s*(\w+)$", r"\2 \1", regex=True).tolist())
```
`\2 \1` = doosra bracket, phir pehla. Jisme comma nahi, woh waisa hi raha.
### Q8.1
```ml
from chaipoint import bikri
roz = bikri().resample("D", on="tareekh")["rakam"].sum()
g = roz.groupby(roz.index.day_name()).agg(["sum", "size", "mean"]).round()
print(g.sort_values("mean", ascending=False))
```
Pehle roz ka jod, phir din ke naam ka average. 6 mahine mein kuch din 25 baar aaye, kuch 26 baar, isliye kul se tulna galat hoti.
### Q8.2
```ml
from chaipoint import bikri
d = bikri()
m = (d.groupby([d["tareekh"].dt.to_period("M"), "dukaan"])["rakam"]
     .sum().unstack())
print(m)
print((m.pct_change() * 100).round(1))
```
### Q8.3
```ml
from chaipoint import bikri
d = bikri()
t = d.loc[d["grahak"] == 74, "tareekh"].sort_values()
print(t.diff().dt.days.mean().round(1), "din,", len(t), "bill")
```
`diff()` = is row minus pichhli row. Yahi "agle bill tak kitne din" wala number hai.
### Q8.4
```ml
import pandas as pd
b = pd.offsets.CustomBusinessDay(15, holidays=["2026-03-04"])
print((pd.Timestamp("2026-02-25") + b).strftime("%a %d %b %Y"))
```
### Q8.5
```ml
import pandas as pd
t = pd.Series(pd.to_datetime(["2026-01-05 22:30", "2026-01-06 01:15",
                              "2026-01-06 08:00"]))
print((t - pd.Timedelta(hours=5)).dt.normalize().dt.date.tolist())
```
5 ghante ghata kar tareekh lo. 01:15 pichhle din mein chala gaya, 08:00 usi din raha. Raat wale dhande (dhaba, taxi, hospital) mein yeh niyam pehle tay karo.
### R2.1
(1) Khaali kyun hai: poocha nahi, bataya nahi, ya system ki galti? (2) Kya kisi khaas group mein zyada khaali hai (ek dukaan, ek mahina)? (3) Faisle mein umar chahiye bhi ya nahi? Nahi chahiye to bharo hi mat.
### R2.2
`df["x"]` copy jaisi hai (Copy-on-Write), badlaav usi par hua aur gayab. `df["x"] = df["x"].fillna(0)`.
### R2.3
Likhavat alag hai ("Riya", "riya "), ya kisi aur column mein farak hai (naya phone). Pehle istri, phir `subset` ke saath.
### R2.4
Jo nahi bane unki list: `s[num.isna() & s.notna()].value_counts()`. Aksar "1,200" ya "Rs" nikalta hai. Saaf karke dobara chalao, phir kul milao.
### R2.5
Doosri tareekh mein 13 hai, jo mahina nahi ho sakta, isliye file din pehle likhti hai: 1 February. Par pakka file wale se poochho. `pd.to_datetime(s, format="%d/%m/%Y")`.
### R2.6
```ml
import pandas as pd
s = pd.Series(["10 kg", "500 g", "2 kg"])
t = s.str.extract(r"(?P<n>[\d.]+)\s*(?P<u>kg|g)")
print((t["n"].astype(float) * t["u"].map({"kg": 1, "g": 0.001})).tolist())
```
### R2.7
`rolling(7)` 7 **row** leta hai, chahe woh 12 din mein phaili hon. `rolling("7D")` 7 **din** leta hai, chahe row 4 hi hon. Gayab din ka matlab 0 bikri ho to pehle `resample("D").sum()`.
### R2.8
Jab lagbhag har value alag ho (naam, email, id): memory aur badh sakti hai. Aur jab nayi value jodni ho jo list mein nahi, tab error aata hai, pehle `cat.add_categories` karna padta hai.
### P2
```ml
import numpy as np
import pandas as pd

def gandi_file(path="tiffin.csv", seed=8):
    r = np.random.default_rng(seed)
    n = 190
    din = pd.to_datetime("2026-01-01") + pd.to_timedelta(
        np.sort(r.integers(0, 90, n)), unit="D")
    naam = r.choice(["Riya Sharma", "riya  sharma", "AMAN Verma",
                     "Aman Verma ", "Zoya Khan", "Dev"], n)
    d = pd.DataFrame({
        " Tareekh": np.where(r.random(n) < .4, din.strftime("%d/%m/%Y"),
                             din.strftime("%Y-%m-%d")),
        "Grahak Naam": naam,
        "Phone ": r.choice(["+91 98765 43210", "09812345678",
                            "9900112233", "12345"], n),
        "Tiffin": r.choice(["1", "2", "3", "ek", "2 "], n),
        "Rakam": r.choice(["Rs 90", "180", "1,170", "Rs.270", "", "-"],
                          n, p=[.3, .3, .05, .2, .1, .05])})
    d = pd.concat([d, d.sample(10, random_state=1)])
    d.to_csv(path, index=False)

DAAM = 90
log = []

def likho(kadam, pehle, baad, kya):
    log.append({"kadam": kadam, "pehle": pehle, "baad": baad,
                "kya hua": kya})

def naam_theek(d):
    d = d.rename(columns=lambda c: c.strip().lower().replace(" ", "_"))
    likho("column ke naam", len(d), len(d), ", ".join(d.columns))
    return d

def dohraav(d):
    n = d.drop_duplicates(ignore_index=True)
    likho("poora dohraav", len(d), len(n), f"{len(d) - len(n)} hate")
    return n

def istri(d):
    s = (d["grahak_naam"].str.strip()
         .str.replace(r"\s+", " ", regex=True).str.title())
    likho("grahak naam", len(d), len(d),
          f"alag naam {d['grahak_naam'].nunique()} se {s.nunique()}")
    return d.assign(grahak_naam=s)

def tareekh(d):
    iso = pd.to_datetime(d["tareekh"], format="%Y-%m-%d", errors="coerce")
    desi = pd.to_datetime(d["tareekh"], format="%d/%m/%Y",
                          errors="coerce")
    t = iso.fillna(desi)
    assert t.notna().all(), d.loc[t.isna(), "tareekh"].unique()
    likho("tareekh", len(d), len(d), f"{iso.isna().sum()} desi format")
    return d.assign(tareekh=t)

def number(d):
    tif = pd.to_numeric(d["tiffin"].str.strip().replace("ek", "1"))
    rs = pd.to_numeric(d["rakam"].str.replace(r"(?i)rs\.?|,|\s", "",
                                              regex=True), errors="coerce")
    kharab = d.loc[rs.isna() & d["rakam"].notna(), "rakam"].unique()
    likho("rakam", len(d), len(d),
          f"{rs.isna().sum()} bhare, na bane: {kharab.tolist()}")
    return d.assign(tiffin=tif, rakam_bhari=rs.isna(),
                    rakam=rs.fillna(tif * DAAM).astype(int),
                    shak=rs.notna() & (rs != tif * DAAM))

def phone(d):
    p = d["phone"].str.replace(r"\D", "", regex=True).str[-10:]
    ok = p.str.fullmatch(r"[6-9]\d{9}")
    likho("phone", len(d), len(d), f"{(~ok).sum()} galat")
    return d.assign(phone=p.where(ok), phone_theek=ok)

gandi_file()
kachcha = pd.read_csv("tiffin.csv", dtype="str")
s = kachcha
for kadam in (naam_theek, dohraav, istri, tareekh, number, phone):
    s = kadam(s)
print(pd.DataFrame(log).to_string(index=False))
print("khaali bache:", s.isna().sum()[lambda x: x > 0].to_dict())
print("shak wali row:", s["shak"].sum(), "| Rs", s.loc[s["shak"],
                                                      "rakam"].sum())
m = s.groupby(s["tareekh"].dt.strftime("%b"), sort=False)["rakam"].sum()
print("Mahine ki kamai:", m.to_dict())
g = s.groupby("grahak_naam")["tareekh"].nunique()
print("Sabse zyada din wala grahak:", g.idxmax(), g.max())
s.to_parquet("saaf.parquet")
print("wapas same:", pd.read_parquet("saaf.parquet").equals(s))

do = s[s.duplicated(["grahak_naam", "tareekh"], keep=False)]
print("\nek din, ek grahak, kai bill:", len(do), "row")
print(do.head(4)[["tareekh", "grahak_naam", "tiffin", "rakam"]])
```
Bahut saari row "shak" mein hain. Yahan yeh isliye hai ki nakli data mein tiffin aur rakam alag-alag phenke gaye. Asli duniya mein itna shak nikle to kaam roko aur poochho: shayad daam badla, shayad rakam kai din ki hai.

Extra: ek din do bill dohraav bhi ho sakte hain (do baar likha) aur sach bhi (dopahar aur raat ka tiffin). Data mein samay ya bill number nahi hai, isliye sirf data dekh kar pakka nahi keh sakte. Malik se poochna padega, aur aage se bill number likhne ko bolna.
