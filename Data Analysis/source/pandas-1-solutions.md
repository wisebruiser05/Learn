### Q1.1
```ml
import pandas as pd
d = pd.DataFrame({"naam": ["Riya", "Aman", "Zoya", "Dev", "Isha"],
                  "umar": [11, 12, 10, 14, 11],
                  "shehar": ["Pune", "Agra", "Pune", "Delhi", "Agra"]})
print(d.shape, d.dtypes.astype(str).to_dict())
print(d.loc[d["umar"].idxmax(), "naam"])
```
### Q1.2
```ml
from chaipoint import bikri
g = bikri()["grahak"]
print("alag:", g.nunique())
print(g.value_counts().head(3))
```
### Q1.3
```ml
import pandas as pd
d = pd.DataFrame({"fees": [1, 2]})
print(type(d["fees"]).__name__, d["fees"].shape)
print(type(d[["fees"]]).__name__, d[["fees"]].shape)
```
### Q1.4
```ml
import pandas as pd
a = pd.Series([1, 2, 3])
b = pd.Series([10, 20, 30], index=[2, 1, 0])
print("naam se :", (a + b).tolist())
print("jagah se:", (a + b.to_numpy()).tolist())
```
`a[0]` ko `b` ka index 0 wala mila, yani 30. `to_numpy()` naam hata deta hai.
### Q1.5
```ml
import pandas as pd

def pehli_nazar(df):
    return pd.DataFrame({"dtype": df.dtypes.astype(str),
                         "khaali": df.isna().sum(),
                         "alag": df.nunique()})

print(pehli_nazar(pd.DataFrame({"naam": ["Riya", None, "Dev"],
                                "umar": [11, 12, 11]})))
```
Teeno Series ka index column ke naam hain, isliye apne aap sahi jude. Yeh function rakh lo, har project mein lagega.
### Q2.1
```ml
import io
import pandas as pd
t = "naam|phone\nRiya|0987654321\nAman|0912345678"
d = pd.read_csv(io.StringIO(t), sep="|", dtype={"phone": "str"})
print(d)
```
### Q2.2
```ml
import os
import pandas as pd
from chaipoint import bikri

d = bikri()
d.to_csv("b.csv", index=False); d.to_parquet("b.parquet")
print("parquet chhoti hai:",
      os.path.getsize("b.parquet") < os.path.getsize("b.csv"))
print(pd.read_csv("b.csv")["tareekh"].dtype,
      "|", pd.read_parquet("b.parquet")["tareekh"].dtype)
```
### Q2.3
```ml
import io
import pandas as pd
t = "naam,rs\nRiya,10\nAman,khaali\nZoya,N/A\nDev,\n"
d = pd.read_csv(io.StringIO(t), na_values=["khaali"])
print(d["rs"].isna().sum(), d["rs"].dtype)
```
"N/A" aur khaali jagah Pandas khud pehchanta hai. Apna shabd hi batana tha.
### Q2.4
```ml
import pandas as pd
from chaipoint import bikri

d = bikri()
with pd.ExcelWriter("mahine.xlsx") as w:
    for m, t in d.groupby(d["tareekh"].dt.strftime("%Y-%m")):
        t.to_excel(w, sheet_name=m, index=False)
sab = pd.read_excel("mahine.xlsx", sheet_name=None)
print({k: len(v) for k, v in sab.items()})
print(sum(len(v) for v in sab.values()) == len(d))
```
### Q2.5
```ml
import io
import pandas as pd
t = """Sharma Traders
Jaipur
GST 08XXXX
naam,rs
Riya,10
Aman,20
Total,30
"""
d = pd.read_csv(io.StringIO(t), skiprows=3)
total = d.loc[d["naam"] == "Total", "rs"].item()
d = d[d["naam"] != "Total"]
print(d["rs"].sum() == total, len(d))
```
"Total" line ko phenkne se pehle usse apna jod mila liya. `skipfooter=1, engine="python"` se bhi chhod sakte ho, par tab yeh jaanch haath se jaati hai.
### Q3.1
```ml
from chaipoint import bikri
d = bikri()
print(d.loc[(d["dukaan"] == "College") & (d["cheez"] == "Lassi"),
            ["tareekh", "kitne", "rakam"]]
      .sort_values("rakam", ascending=False).head(3))
```
### Q3.2
```ml
from chaipoint import bikri
d = bikri()
print((d["tareekh"].dt.day_of_week >= 5).mean().round(3))
```
Hafte ke 7 mein 2 din = 28.6%. Isse zyada aaya, matlab weekend mein bheed hai.
### Q3.3
```ml
from chaipoint import bikri
kaun = [7, 70]
print(bikri().query("grahak in @kaun and payment == 'Cash'")
      [["bill", "grahak", "rakam"]])
```
### Q3.4
```ml
from chaipoint import bikri
d = bikri()
print(len(d.iloc[::100]), len(d.sample(frac=0.1, random_state=3)))
```
`random_state` hi seed hai.
### Q3.5
```ml
from chaipoint import bikri
d = bikri()
print(len(d.loc[0:4]), len(d.iloc[0:4]))
s = d.sort_values("rakam", kind="stable")
print(len(s.loc[0:4]), "|", len(s.iloc[0:4]))
```
Sort ke baad `loc[0:4]` ka matlab "naam 0 wali row se naam 4 wali row tak, beech mein jo bhi aaye". Index phenta hua ho to `loc` slice par bharosa mat karo, `head` ya `iloc` lo.
### Q4.1
```ml
import numpy as np
from chaipoint import bikri
d = bikri()
d["din_type"] = np.where(d["tareekh"].dt.day_of_week >= 5,
                         "weekend", "weekday")
print(d.groupby("din_type")["rakam"].mean().round(1))
```
Average bill lagbhag ek jaisa hai. Weekend mein bill **zyada** hain, bade nahi.
### Q4.2
```ml
from chaipoint import bikri
pct = {"Chai": 60, "Samosa": 40, "Lassi": 35, "Vada Pav": 45,
       "Biscuit": 20}
d = bikri()
d["munafa"] = d["rakam"] * d["cheez"].map(pct) / 100
assert d["munafa"].notna().all()          # koi cheez chhooti to nahi
print(d.groupby("dukaan")["munafa"].sum().round())
```
### Q4.3
```ml
import pandas as pd
u = pd.Series([4, 12, 18, 35, 60, 80])
print(pd.cut(u, [0, 18, 60, 120], right=False,
             labels=["bachcha", "bada", "bujurg"]).tolist())
```
`right=False` se dabba `[18, 60)` bana, 18 shaamil, 60 agle mein.
### Q4.4
Kuch nahi badla. `d[...]` ne copy di, us copy ka `rakam` 0 hua, aur copy phenk di gayi. Sahi:
```ml
from chaipoint import bikri
d = bikri()
d.loc[d["kitne"] > 3, "rakam"] = 0
print((d["rakam"] == 0).sum() == (d["kitne"] > 3).sum())
```
### Q4.5
```ml
import pandas as pd
d = pd.DataFrame(columns=["Order ID", " Total Amount", "City "])
d.columns = d.columns.str.strip().str.lower().str.replace(" ", "_")
print(d.columns.tolist())
```
`strip` pehle, warna `_total_amount` ban jaata.
### R1.1
`shape` (bhejne wale se ginti milao), `head` aur `sample`, `info` (type aur khaali), `describe` (ajeeb min/max), `value_counts` text column par, aur `duplicated().sum()`.
### R1.2
`loc` naam dekhta hai aur aakhri naam shaamil hota hai: 2, 3, 4, 5. `iloc` jagah dekhta hai, Python slice ki tarah: 2, 3, 4.
### R1.3
Account number ko number maan liya, aur khaali khaana hone se float bana. Shuru ke 0 bhi gaye honge. `dtype={"account_no": "str"}` ke saath dobara padho. Bani hui table ko `astype(str)` karne se 0 wapas nahi aate.
### R1.4
Pandas index se jodta hai. Ek table filter ya sort hui hogi, index nahi mile. Agar kram sach mein same hai to dono par `reset_index(drop=True)`. Nahi to kisi id par `merge`.
### R1.5
`map` anjaan value ko `NaN` banata hai, isliye naya ya galat naam pakda jaata hai. `replace` use chup-chaap waisa hi chhod deta hai.
### R1.6
Grade: `cut`, kyunki had tay hai. Top 10%: `qcut`, kyunki ginti ka hissa chahiye. `qcut` se grade doge to 10% bachche fail hi honge, chahe sab achhe hon.
### R1.7
```ml
from chaipoint import bikri
print(bikri().query("payment == 'UPI'").nlargest(5, "rakam")
      [["bill", "rakam"]].to_string(index=False))
```
### R1.8
`pd.concat([df, naya])`, `df.ffill()`, `df.map(str)`. Loop mein ek-ek row jodni ho to pehle list banao, aakhir mein ek `DataFrame`.
### P1
```ml
import json
import numpy as np
import pandas as pd

# ---- files banao (project ka diya hua code)
pd.DataFrame({
    "isbn": ["00101", "00102", "00103", "00104", "00105"],
    "naam": ["Panchatantra", "Malgudi Days", "Godan",
             "Akbar Birbal", "Atlas"],
    "daam": [150, 299, 250, 120, 800]}).to_excel("kitaab.xlsx", index=False)
sadasya = [{"id": i, "log": {"naam": n, "umar": u}} for i, n, u in [
    (1, "Riya", 11), (2, "Aman", 34), (3, "Dadi", 68), (4, "Zoya", 17)]]
json.dump(sadasya, open("sadasya.json", "w"))
open("lenden.csv", "w").write("""isbn;sadasya;liya;wapas
00101;1;05/01/2026;12/01/2026
00102;2;06/01/2026;30/01/2026
00101;3;14/01/2026;-
00104;1;14/01/2026;20/01/2026
00103;4;20/01/2026;25/02/2026
00101;2;02/02/2026;10/02/2026
00102;4;02/02/2026;-
""")

# ---- kholo
k = pd.read_excel("kitaab.xlsx", dtype={"isbn": "str"})
s = pd.json_normalize(json.load(open("sadasya.json"))).rename(
    columns={"log.naam": "naam", "log.umar": "umar"})
l = pd.read_csv("lenden.csv", sep=";", dtype={"isbn": "str"},
                na_values=["-"], parse_dates=["liya", "wapas"],
                date_format="%d/%m/%Y")
assert k["isbn"].str.len().eq(5).all() and l["isbn"].str.len().eq(5).all()
assert str(l["wapas"].dtype).startswith("datetime64")
print(f"jaanch: kitaab {len(k)} row, len-den {len(l)} row, "
      f"khaali wapasi {l['wapas'].isna().sum()}")

# ---- column banao
aaj = pd.Timestamp("2026-02-28")
naam = k.set_index("isbn")["naam"]
s["group"] = pd.cut(s["umar"], [0, 18, 60, 120], right=False,
                    labels=["bachche", "bade", "bujurg"])
l = l.assign(
    kitaab=l["isbn"].map(naam),
    kaun=l["sadasya"].map(s.set_index("id")["naam"]),
    group=l["sadasya"].map(s.set_index("id")["group"]),
    din=(l["wapas"].fillna(aaj) - l["liya"]).dt.days,
)
l["jurmana"] = np.maximum(l["din"] - 14, 0) * 2
assert l[["kitaab", "kaun"]].notna().all().all()

# ---- jawab
top = l["kitaab"].value_counts()
print(f"1. Sabse zyada baar li gayi kitaab: {top.index[0]} ({top.iloc[0]})")
print("2. Abhi bahar kitni:", l["wapas"].isna().sum())
der = l[l["jurmana"] > 0].sort_values("jurmana", ascending=False)
print("3. Der se lautane wale:")
print(der[["kaun", "kitaab", "din", "jurmana"]].to_string(index=False))
print("   kul jurmana Rs", l["jurmana"].sum())
print("4. Umar group wise len-den:", l["group"].value_counts().to_dict())
din = l["liya"].dt.day_name().value_counts()
print("5. Sabse vyast din:", din.index[0], din.iloc[0])
print("6. Jo kabhi nahi gayi:", k.loc[~k["isbn"].isin(l["isbn"]),
                                     "naam"].tolist())

# ---- extra
with pd.ExcelWriter("report.xlsx") as w:
    der.to_excel(w, sheet_name="report", index=False)
    l.to_excel(w, sheet_name="saaf_data", index=False)
print("Excel se wapas:", pd.read_excel("report.xlsx", sheet_name="saaf_data")
      ["isbn"].tolist()[:2])
```
Aakhri line dekho: Excel mein `isbn` text ki tarah likha gaya tha, phir bhi wapas padhte waqt `101` number ban gaya. Isliye padhne wale ko bhi `dtype={"isbn": "str"}` dena padega.

Jurmana mein do log abhi bhi kitaab rakhe hue hain. Unka jurmana roz badhega, isliye report mein "28 Feb tak" likhna zaroori hai.
