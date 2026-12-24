### Q9.1
```ml
from chaipoint import bikri
d = bikri()
r = d.groupby("cheez").agg(kitne=("kitne", "sum"), kul=("rakam", "sum"))
r["hissa %"] = (r["kul"] / r["kul"].sum() * 100).round(1)
print(r.sort_values("kul", ascending=False))
```
### Q9.2
```ml
from chaipoint import bikri
g = bikri().groupby(["dukaan", "cheez"], as_index=False)["rakam"].sum()
print(g.loc[g.groupby("dukaan")["rakam"].idxmax()])
```
Pehle har jodi ka jod, phir har dukaan mein sabse bade ki jagah.
### Q9.3
```ml
from chaipoint import bikri
d = bikri()
r = d.groupby(d["tareekh"].dt.to_period("M")).agg(
    grahak=("grahak", "nunique"), kul=("rakam", "sum"))
r["per grahak"] = (r["kul"] / r["grahak"]).round()
print(r)
```
Mahino ke `grahak` ko jod kar "kul grahak" mat bolna: ek hi insaan har mahine gina gaya hai.
### Q9.4
```ml
from chaipoint import bikri
print(bikri().groupby("grahak").agg(
    kul=("rakam", "sum"), bill=("bill", "size"),
    pehla=("tareekh", "min"), aakhri=("tareekh", "max"))
    .nlargest(5, "kul"))
```
### Q9.5
```ml
from chaipoint import bikri
d = bikri()
a = d.groupby("dukaan").filter(lambda t: t["rakam"].mean() > 64)
b = d[d.groupby("dukaan")["rakam"].transform("mean") > 64]
print(a.equals(b), b["dukaan"].unique().tolist(), len(b))
```
`transform` wala bade data par tez hai.
### Q10.1
```ml
from chaipoint import bikri, dukaanein
print(dukaanein().merge(bikri()[["dukaan"]].drop_duplicates(),
                        on="dukaan", how="left_anti"))
```
### Q10.2
```ml
from chaipoint import bikri, dukaanein
b = bikri().groupby("dukaan", as_index=False)["rakam"].sum()
j = dukaanein().merge(b, on="dukaan", how="left", validate="1:1")
j["rakam"] = j["rakam"].fillna(0)            # sach mein 0 bikri
j["munafa"] = j["rakam"] * 0.45 - j["kiraya"] * 6
print(j[["dukaan", "rakam", "munafa"]])
```
Dukaan wali table baayin rakhi, isliye Airport nahi chhooti. Sab ghaate mein hain! Nakli data mein bill kam hain, par asli report mein bhi yahi baat pehle pakadni hoti hai: "kya humare paas saare bill hain?"
### Q10.3
```ml
import pandas as pd

def jodo(a, b, on):
    j = a.merge(b, on=on, how="left", validate="many_to_one",
                indicator=True)
    nahi = (j["_merge"] == "left_only").mean()
    print(f"nahi mile: {nahi:.1%}")
    assert len(j) == len(a)
    return j.drop(columns="_merge")

a = pd.DataFrame({"id": [1, 1, 9]}); b = pd.DataFrame({"id": [1, 2],
                                                       "x": [5, 6]})
print(jodo(a, b, "id"))
```
`validate` daayin taraf ka dohraav rokta hai, isliye row badh hi nahi sakti. `assert` doosra taala hai.
### Q10.4
```ml
import pandas as pd
kal = pd.DataFrame({"saaman": ["Chai", "Lassi", "Biscuit"],
                    "daam": [15, 50, 10]})
aaj = pd.DataFrame({"saaman": ["Chai", "Lassi", "Coffee"],
                    "daam": [18, 50, 40]})
j = kal.merge(aaj, on="saaman", how="outer", indicator=True,
              suffixes=("_kal", "_aaj"))
print("naya :", j.loc[j["_merge"] == "right_only", "saaman"].tolist())
print("hata :", j.loc[j["_merge"] == "left_only", "saaman"].tolist())
m = (j["_merge"] == "both") & (j["daam_kal"] != j["daam_aaj"])
print("badla:\n", j.loc[m, ["saaman", "daam_kal", "daam_aaj"]])
```
### Q10.5
```ml
import pandas as pd
o = pd.DataFrame({"shuru": pd.to_datetime(["2026-01-10", "2026-03-01"]),
                  "khatam": pd.to_datetime(["2026-01-20", "2026-03-05"]),
                  "naam": ["Sankranti", "Holi"]})
b = pd.DataFrame({"din": pd.to_datetime(["2026-01-05", "2026-01-15",
                                         "2026-02-01", "2026-03-03"])})
j = pd.merge_asof(b, o, left_on="din", right_on="shuru")
j["naam"] = j["naam"].where(j["din"] <= j["khatam"])
print(j[["din", "naam"]])
```
`merge_asof` ne sirf shuru dekha. Khatam ki jaanch humne khud lagayi. Offer ek doosre par chadhe hue hon to yeh tareeka kaafi nahi.
### Q11.1
```ml
from chaipoint import bikri
d = bikri()
din = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
       "Saturday", "Sunday"]
print(d.pivot_table(index=d["tareekh"].dt.day_name(), columns="dukaan",
                    values="bill", aggfunc="count").reindex(din))
```
### Q11.2
```ml
from chaipoint import bikri
d = bikri()
p = d.pivot_table(index="cheez", columns=d["tareekh"].dt.month,
                  values="rakam", aggfunc="sum", fill_value=0)
h = p / p.sum() * 100
print(h.round(1)); print(h.sum().round().tolist())
```
### Q11.3
```ml
import pandas as pd
d = pd.DataFrame({"naam": ["Riya", "Aman"], "Maths_T1": [80, 50],
                  "Maths_T2": [85, 55], "Hindi_T1": [70, 60],
                  "Hindi_T2": [72, 66]})
t = d.melt(id_vars="naam", value_name="marks")
t[["vishay", "test"]] = t["variable"].str.split("_", expand=True)
print(t.drop(columns="variable").head(3), t.shape)
```
### Q11.4
```ml
from chaipoint import bikri
d = bikri()
a = d.groupby(["dukaan", "cheez"])["rakam"].sum().unstack()
b = d.pivot_table(index="dukaan", columns="cheez", values="rakam",
                  aggfunc="sum")
print(a.equals(b))
```
### Q11.5
```ml
import pandas as pd
h = pd.DataFrame({"naam": ["Riya", "Riya", "Aman"], "din": [1, 2, 1]})
c = pd.crosstab(h["naam"], h["din"]).stack().rename("aaya").reset_index()
print(c[c["aaya"] == 0])
```
Chaudi banane se khaali jodi khud ban jaati hai (0), phir lambi karke chhaant lo. Par jis din **koi** nahi aaya woh din table mein hoga hi nahi, uske liye `reindex` se poore din do.
### Q12.1
```ml
from chaipoint import bikri
d = bikri().sort_values(["grahak", "rakam", "tareekh"],
                        ascending=[True, False, False])
print(d.groupby("grahak").head(1)
      [["grahak", "tareekh", "cheez", "rakam"]].head(3))
```
### Q12.2
```ml
from chaipoint import bikri
d = bikri()
g = (d.groupby([d["tareekh"].dt.month.rename("mahina"), "grahak"])
     ["rakam"].sum().reset_index())
g["rank"] = g.groupby("mahina")["rakam"].rank(
    method="min", ascending=False).astype(int)
print(g[g["rank"] <= 3].sort_values(["mahina", "rank"]).head(6))
```
### Q12.3
```ml
from chaipoint import bikri
roz = (bikri().pivot_table(index="tareekh", columns="dukaan",
                           values="rakam", aggfunc="sum")
       .asfreq("D").fillna(0))
print(len(roz), roz.rolling(7).mean().round(1).iloc[[5, 6, -1]])
```
Chaudi table mein har column alag group hai, isliye `rolling` seedha chal gaya. `asfreq("D")` ne gayab din jode.
### Q12.4
```ml
from chaipoint import bikri
d = bikri().sort_values(["grahak", "tareekh"])
d["gap"] = d.groupby("grahak")["tareekh"].diff().dt.days
print(d.groupby("grahak")["gap"].max().nlargest(3))
```
### Q12.5
```ml
import pandas as pd
r = pd.Series(list("WWLWWWL"))
t = (r != r.shift()).cumsum()
s = r.groupby(t).agg(["first", "size"])
print("lambi jeet:", s.loc[s["first"] == "W", "size"].max())
print("abhi:", s.iloc[-1].tolist())
```
### R3.1
`agg` 4, `transform` 100, `filter` 60.
### R3.2
Kuch `shehar` khaali hain. Groupby unhe chhod deta hai. `groupby("shehar", dropna=False)`.
### R3.3
Grahak table mein kuch `grahak_id` do ya zyada baar hain. `grahak["grahak_id"].duplicated().sum()` dekho, aur merge mein `validate="many_to_one"` rakho.
### R3.4
`orders.merge(grahak, on="grahak_id", how="left_anti")`, phir unki rakam ka jod: woh 6% hona chahiye. Aksar wajah: id ka type, space, ya naye grahak jo master mein abhi nahi aaye.
### R3.5
`aggfunc="sum"`. Default mean hai.
### R3.6
```ml
import pandas as pd
d = pd.DataFrame({"c": ["A"] * 4 + ["B"], "n": list("pqrst"),
                  "m": [90, 80, 80, 70, 60]})
print(d[d.groupby("c")["m"].rank(method="min", ascending=False) <= 2])
```
### R3.7
Dukaan badalte hi doosri dukaan ka mahina ghat jaayega. Har dukaan ki pehli row khaali honi chahiye. `groupby("dukaan")["rakam"].diff()`.
### R3.8
`read_excel(sheet_name=None)` se sab sheet, `concat` se jodo (sheet ka naam = mahina), `melt` se 31 column ko `din` aur `kitna` banao, mahina + din se asli tareekh (`errors="coerce"`, kyunki 31 February nahi hoti), khaali hatao. Ab lambi table: tareekh, saaman, kitna.
### P3
```ml
import textwrap
import numpy as np
import pandas as pd

def league(seed=21):
    r = np.random.default_rng(seed)
    khiladi = pd.DataFrame({
        "khiladi": ["Riya", "Aman", "Zoya", "Dev", "Isha", "Kabir",
                    "Meera", "Arjun", "Tara", "Neel", "Sana", "Om"],
        "team": np.repeat(["Sher", "Baaz", "Cheeta", "Hathi"], 3)})
    teams, rows, match = ["Sher", "Baaz", "Cheeta", "Hathi"], [], []
    for m in range(1, 31):
        a, b = r.choice(teams, 2, replace=False)
        din = pd.Timestamp("2026-02-01") + pd.Timedelta(days=m)
        match.append((m, din, r.choice(["Nehru Park", "Station Ground"]),
                      a, b))
        for t in (a, b):
            for k in khiladi.loc[khiladi["team"] == t, "khiladi"]:
                rows.append((m, k, int(r.gamma(2, 15))))
    paari = pd.DataFrame(rows, columns=["match", "khiladi", "run"])
    paari = pd.concat([paari, paari.iloc[[3, 40]]], ignore_index=True)
    match = pd.DataFrame(match, columns=["match", "din", "maidan",
                                         "team1", "team2"])
    return khiladi, match, paari

khiladi, match, paari = league()
p = paari.drop_duplicates(["match", "khiladi"], ignore_index=True)
kul = p["run"].sum()
d = (p.merge(khiladi, on="khiladi", how="left", validate="m:1")
     .merge(match[["match", "din", "maidan"]], on="match", how="left",
            validate="m:1")
     .sort_values(["khiladi", "match"], ignore_index=True))
assert d["run"].sum() == kul
print(f"jaanch: paari {len(d)} row, bina team ke "
      f"{d['team'].isna().sum()}, dohraav {len(paari) - len(p)}")

# ---- 1. points table
t = d.groupby(["match", "team"], as_index=False)["run"].sum()
t["saamne"] = t.groupby("match")["run"].transform("sum") - t["run"]
t["farak"] = t["run"] - t["saamne"]
t["point"] = np.select([t["farak"] > 0, t["farak"] == 0], [2, 1], 0)
pt = t.groupby("team").agg(
    khele=("match", "size"), jeete=("point", lambda s: (s == 2).sum()),
    points=("point", "sum"), net=("farak", "sum"))
print("1. Points table")
print(pt.sort_values(["points", "net"], ascending=False))
assert pt["points"].sum() == 2 * len(match) and pt["net"].sum() == 0

# ---- 2. har team ke top 2
s = d.groupby(["team", "khiladi"], as_index=False).agg(
    run=("run", "sum"), paari=("run", "size"), ausat=("run", "mean"))
s = s.sort_values("run", ascending=False)
print("\n2. Har team ke top 2")
print(s.groupby("team").head(2).sort_values(["team", "run"],
      ascending=[True, False]).round(1).to_string(index=False))

# ---- 3. form
d["form"] = (d.groupby("khiladi")["run"]
             .transform(lambda x: x.rolling(5).mean()))
f = d.groupby("khiladi").agg(poora=("run", "mean"), abhi=("form", "last"))
f["farak"] = f["abhi"] - f["poora"]
print("\n3. Sabse achhi form")
print(f.nlargest(3, "farak").round(1))

# ---- 4. maidan
m = d.pivot_table(index="khiladi", columns="maidan", values="run",
                  aggfunc=["mean", "size"]).round(1)
m.columns = [f"{a} {b.split()[0]}" for a, b in m.columns]
m["farak"] = m["mean Nehru"] - m["mean Station"]
print("\n4. Maidan ka raja")
print(m.sort_values("farak", key=abs, ascending=False).head(3))

# ---- 5. 30+ streak
d["bada"] = d["run"] >= 30
badla = d["bada"] != d.groupby("khiladi")["bada"].shift()
st = (d.assign(tukda=badla.cumsum())[d["bada"]]
      .groupby(["khiladi", "tukda"]).size())
print("\n5. Sabse lambi 30+ streak:", st.max(), "paari,",
      sorted(st[st == st.max()].index.get_level_values(0).unique()))

# ---- 6. orange cap
w = (d.pivot(index="match", columns="khiladi", values="run").fillna(0)
     .cumsum())
cap = w.idxmax(axis=1)
badla = cap[cap != cap.shift()]
print("6. Orange cap (match: kaun aage aaya)")
print(textwrap.fill(", ".join(f"{k}: {v}" for k, v in badla.items()), 66))
```
`saamne` nikaalne ki trick: match ka kul minus apna run. Doosri team ko merge karne ki zaroorat nahi padi.

Kul run mein Neel sabse aage hai, par Hathi ne 19 match khele aur Baaz ne 14. Per paari average mein Kabir aage hai. "Sabse zyada" bolne se pehle dekho ki sabko barabar mauka mila ya nahi.

Do jaanch report ko bachati hain: points ka jod har match mein 2 hai, aur net farak ka jod 0. Kuch aur aaye to kahin gadbad hai.

Maidan wale sawaal par sambhal kar bolo. `size` column dekho: har maidan par bahut kam paari hain, aur run waise bhi bahut hilte hain. Data bana hi aise hai ki maidan ka koi asar nahi. Phir bhi bada farak dikh raha hai! Isi ko kismat kehte hain. Kitna farak asli maanein, yeh Data Analyst guide ke chapter 23 mein.
