### Q19.1
```ml
from martkit import order_table

m = order_table()["munafa"]
print(m.describe().round(0).astype(int).to_string())
print("skew:", round(m.skew(), 2), "| ghaate wale order:",
      f"{(m < 0).mean():.1%}")
```
Median Rs 77, par max 707: poonch rakam se bhi lambi (skew 1.82). 1.5% order ghaate mein gaye. Wajah chhoot ho sakti hai: doodh jaise saaman par margin kam hai, 20% chhoot use kha jaati hai.
### Q19.2
```ml fig
import matplotlib.pyplot as plt
from martkit import NEELA, order_table, saja

r = order_table()["rakam"]
fig, axs = plt.subplots(1, 3, figsize=(9, 2.8))
for ax, n in zip(axs, (4, 30, 400)):
    ax.hist(r, bins=n, color=NEELA)
    saja(ax, f"{n} dabbe", "rakam (Rs)")
fig.tight_layout()
```
4 dabbe: bas "chhote zyada" dikhta hai, 100-200 wali choti gayab. 30: shakal saaf. 400: nukeele danda, jo asal mein pakke daam (20, 60, 90) ki wajah se hain. Report mein 30 wala, daam samajhne ke liye 400 wala.
### Q19.3
```ml
from riyamart import saaf

d = saaf()
n = d["orders"].groupby("grahak_id").size()
n = n.reindex(d["grahak"]["grahak_id"], fill_value=0)
print("ek bhi order nahi:", (n == 0).sum(), "| mean:", round(n.mean(), 1),
      "| median:", n.median())
bade = n.sort_values(ascending=False).head(len(n) // 5)
print(f"upar ke 20% grahak = {bade.sum() / n.sum():.0%} order")
```
61 log jude par ek bhi order nahi kiya. `orders` se shuru karte to yeh log dikhte hi nahi. Upar ke 20% grahak aadhe se zyada order dete hain.
### Q19.4
Nahi. "Aam aadmi" ke liye median: 22,000. Mean ko kuch bahut ameer log upar kheenchte hain. Sahi title: "Aadhe log 22,000 ya usse kam kamate hain."
### Q19.5
```ml
import pandas as pd

def ek_nazar(s):
    """Ek column ka chhota card, uske type ke hisaab se."""
    c = {"khaali%": round(100 * s.isna().mean(), 1), "alag": s.nunique()}
    if pd.api.types.is_datetime64_any_dtype(s):
        c |= {"se": s.min().date(), "tak": s.max().date()}
    elif pd.api.types.is_numeric_dtype(s):
        c |= {"median": float(s.median()),
              "p99": round(float(s.quantile(.99)), 1),
              "tedha": round(s.skew(), 1)}
    else:
        v = s.value_counts(normalize=True)
        c |= {"sabse zyada": v.index[0], "uska%": round(100 * v.iloc[0], 1)}
    return c

from martkit import order_table
o = order_table()
for k in ("rakam", "payment", "tareekh"):
    print(k, "->", ", ".join(f"{a} {b}" for a, b in
                             ek_nazar(o[k]).items()))
```
Type ke hisaab se alag sawaal. Isi ko loop mein har column par chala do to chhoti profile report ban jaati hai.
### Q20.1
```ml
from martkit import order_table

o = order_table()
o["weekend"] = o["tareekh"].dt.day_of_week >= 5
din = o.groupby("weekend")["tareekh"].nunique()
g = o.groupby("weekend")["rakam"].agg(["size", "mean"])
g["order_roz"] = g["size"] / din
print(g.round(1).to_string())
```
Rakam lagbhag barabar, par weekend par roz 7.0 order, baaki din 6.3. Sirf ginti milate to 2977 vs 1330 dikhta aur lagta weekend kharab hai. Hafte mein 5 aam din aur 2 weekend din hote hain, isliye **per din** nikaala.
### Q20.2
```ml
from martkit import order_table

o = order_table()
g = o.groupby("grahak_id").agg(order=("order_id", "size"),
                               kharcha=("rakam", "sum"),
                               aov=("rakam", "mean"))
print(g.corr(method="spearman").round(2).to_string())
```
Order aur kharcha 0.94: ganit, kyunki kharcha = order x AOV. Kaam ki khoj doosri hai: order aur AOV ka sirf 0.15. Yaani zyada baar aane wale log har baar bada order nahi karte. Do alag aadatein, do alag campaign.
### Q20.3
(1) Ulta rishta: jahan chori zyada, wahan sarkar zyada police bhejti hai. (2) Confounder: sheher bada hai to dono zyada. Per 1 lakh log dekho. (3) Naapna: police zyada to report bhi zyada likhi jaati hai.
### Q20.4
```ml
import pandas as pd
from martkit import pahunchi

t = pahunchi()
p = pd.crosstab(t["shehar"], t["category"], values=t["rakam"],
                aggfunc="sum", normalize="index").mul(100).round(1)
print(p.to_string())
print("\nshehron mein farak (point):")
print((p.max() - p.min()).round(1).to_frame().T.to_string(index=False))
```
Tyohaar mein sabse bada farak (5.6 point): Pune 14.9, Indore 9.3. Par Indore ke order sabse kam hain (424), to ise pakka maanne se pehle CI dekho.
### Q20.5
```ml
import pandas as pd

d = pd.DataFrame({"saal": [2025, 2025, 2026, 2026],
                  "kaun": ["purana", "naya"] * 2,
                  "grahak": [800, 200, 850, 1150],
                  "aov": [600, 300, 630, 330]})
print(d.pivot(index="saal", columns="kaun", values="aov").to_string())
w = (d["grahak"] * d["aov"]).groupby(d["saal"]).sum()
print((w / d.groupby("saal")["grahak"].sum()).round(0).to_dict())
```
Dono group ka AOV 30 badha. Par 2026 mein naye (chhote order wale) grahak 20% se 57.5% ho gaye. Kul AOV mix ki wajah se gira. Yeh buri khabar nahi hai: naye log zyada aa rahe hain.
### Q21.1
(a) Label: "vaade ke samay se 10 minute se zyada late" (haan/na). Ek row = ek delivery. Kat = order dene ka pal; delivery boy ka asli raasta leak hai. (b) Label: "coupon milne se **extra** order". Yeh sirf A/B test se milta hai: jo waise bhi kharidte unhe coupon dena nuksaan hai. Ek row = ek grahak, kat = coupon bhejne ka din.
### Q21.2
```ml
import pandas as pd
from pehchan import pehchano

d = pd.DataFrame({
    "patient_id": range(1, 201),
    "umar": [20 + i % 60 for i in range(200)],
    "ward": [["A", "B", "C"][i % 3] for i in range(200)],
    "bharti": pd.date_range("2026-01-01", periods=200).strftime("%d/%m/%Y"),
    "jaate_waqt_dawai": [["X", "Y"][i % 2] for i in range(200)],
    "phir_bharti": [i % 2 if i % 9 else 0 for i in range(200)]})
print(pehchano(d, label="phir_bharti").round(2)
      .to_string(index=False, na_rep="-"))
```
`jaate_waqt_dawai` par LEAK jhanda sahi disha mein hai: hospital se jaate waqt ki dawai bharti ke waqt pata nahi hoti. Par agar andaza **chhutti ke waqt** lagana hai to yeh sahi feature hai! Kat tareekh faisla karti hai. "Label ho sakta hai" wala jhanda galat hai, woh bas do value dekh kar bola.
### Q21.3
```ml
import pandas as pd
from pehchan import akela_auc
from riyamart import bikri

t = bikri().groupby("order_id").agg(
    haal=("haal", "first"), payment=("payment", "first"),
    shehar=("shehar", "first"), chhoot=("chhoot", "first"),
    cheezein=("kitne", "sum"), rakam=("rakam", "sum"))
t["cancel"] = (t["haal"] == "cancel").astype(int)
print("cancel ka hissa:", f"{t['cancel'].mean():.1%}")
for k in ("payment", "shehar", "chhoot", "cheezein", "rakam", "haal"):
    print(f"{k:<9} AUC {akela_auc(t[k], t['cancel']):.2f}")
```
`haal` ka 1.00 label khud hai. Baaki sab 0.51-0.53, yaani tukka. Manager ko: "In columns se cancel ka andaza nahi lag sakta. Delivery ka samay, stock khatam hona, aur cancel ki wajah record karna shuru karein." "Nahi mila" bhi ek jawab hai, aur mahino ka bekaar model banane se bachata hai.
### Q21.4
```ml
import pandas as pd
from riyamart import bikri

t = bikri()
kat = pd.Timestamp("2026-07-01")
sahi = t[t["tareekh"] < kat].groupby("grahak_id")["order_id"].nunique()
galat = t.groupby("grahak_id")["order_id"].nunique().loc[sahi.index]
aage = t[t["tareekh"].between(kat, "2026-08-29")]["grahak_id"].unique()
y = sahi.index.isin(aage)
farak = galat - sahi
print("kat ke baad ke order, wapas aaye :", round(farak[y].mean(), 1))
print("kat ke baad ke order, nahi aaye  :", round(farak[~y].mean(), 1))
```
Laute hue logon ke 5.1 extra order `kul_orders` mein jud gaye, na lautne walon ke 0.8. Yaani column ke andar jawab ka tukda chhupa hai. (0.8 zero nahi, kyunki kuch log 60 din ke baad laute, aur kuch ke order cancel ya wapas hue.)
### Q21.5
"Sabko 'na' bolne wale ki accuracy kitni hai?" Woh bhi 98.5%. Poocho: jinko haan bola unmein kitne sahi (precision), asli haan mein se kitne pakde (recall), aur list ke upar ke 100 naam mein kitne haan.
### Q22.1
```ml
import pandas as pd
from martkit import order_table

o = order_table()
q = o.groupby(o["tareekh"].dt.to_period("Q"))["rakam"].sum()
print(pd.DataFrame({"bikri": q, "QoQ%": 100 * q.pct_change(),
                    "YoY%": 100 * q.pct_change(4)})
      .loc["2026Q1":].round(0).astype(int).to_string())
```
"Q4 2026 ki bikri Rs 3.98 lakh rahi: pichhle saal ke Q4 se 27% zyada, par Q3 se 24% kam. Girawat November aur December mein aayi." YoY ki raftaar 876, 432, 201, 27 ghat rahi hai, yeh chhupana nahi.
### Q22.2
7 (ya 14, 28). 10 din mein kabhi do weekend aate hain kabhi ek, to average khud hafte ke saath hilega. 7 ke guna mein har baar barabar weekend.
### Q22.3
```ml
import pandas as pd

roz = pd.Series([10, 12], index=pd.to_datetime(["2026-05-01", "2026-05-04"]))
print("galat average:", roz.mean())
pura = roz.asfreq("D", fill_value=0)
print(pura.tolist())
print("sahi average :", pura.mean())
```
2 aur 3 May ko row thi hi nahi. `asfreq("D", fill_value=0)` ne unhe 0 kiya. Dhyan: pehle pakka karo ki us din sach mein 0 order the, data gayab nahi tha.
### Q22.4
```ml
import numpy as np
from martkit import order_table

n = order_table().set_index("tareekh")["order_id"].resample("D").count()
x = n.loc["2026-03":"2026-09"]
band = x.shift(1).rolling(28).agg(["mean", "std"])
z = (x - band["mean"]) / band["std"]
ajeeb = z[z.abs() > 3]
print("3 std se bahar:", len(ajeeb), "din")
for t, v in ajeeb.items():
    print(t.date(), t.day_name()[:3], "order", x[t],
          "aam", round(band["mean"][t], 1), "z", round(v, 1))
```
`shift(1)` se average sirf **pichhle** dino ka bana. Aaj ka uchhaal average mein aa jaata to khud ko chhupa leta. Do din nikle, dono upar ki taraf. Alarm bajne par pehla sawaal: data dohraaya to nahi?
### Q22.5
```ml
def hisaab(hafta_1, hafta_2):
    return round(100 * (hafta_2 / hafta_1 - 1))

print("tyohaar ke baad:", hisaab(500, 300), "%")
print("tyohaar se pehle wale hafte se:", hisaab(290, 300), "%")
```
"Tyohaar ke hafte se 40% kam, par tyohaar se pehle ke aam hafte se 3% zyada. Yaani bikri wapas aam star par hai." Tulna kisse ki, yeh hamesha likho.
### Q23.1
```ml
from statsmodels.stats.proportion import (confint_proportions_2indep,
                                          proportions_ztest)

p = proportions_ztest([150, 120], [2000, 2000])[1]
lo, hi = confint_proportions_2indep(150, 2000, 120, 2000)
print(f"farak {150 / 2000 - 120 / 2000:+.1%}, CI {100 * lo:+.2f} se "
      f"{100 * hi:+.2f} point, p={p:.3f}")
```
"B mein order 1.5 point zyada dikhe (6.0% se 7.5%), par ghera -0.06 se +3.07 hai. Abhi pakka nahi bol sakte, test lagbhag dugne logon tak chalana chahiye." p 0.059 ko na jeet bolo, na haar. Aur log badhana ho to nayi had pehle likho, warna roz jhaankne wala jaal.
### Q23.2
```ml
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

e = proportion_effectsize(.05, .04)
n = NormalIndPower().solve_power(e, alpha=.05, power=.8)
print("ek taraf:", round(n), "| din:", round(2 * n / 1200, 1))
```
11.2 din. Poore hafte tak badhao: **14 din**, taaki do weekend aa jaayein.
### Q23.3
```ml
import numpy as np
from scipy import stats

rng = np.random.default_rng(1)
jeet = [stats.ttest_ind(rng.normal(size=200), rng.normal(size=200)).pvalue
        < .05 for _ in range(20)]
print("20 metric, asli farak kahin nahi. 'Jeet' mili:", sum(jeet))
print("kam se kam ek jhoothi jeet ka chance:", f"{1 - .95 ** 20:.0%}")
print("Bonferroni had:", .05 / 20)
```
Yahan 1 jhoothi jeet mili. Bonferroni: had ko test ki ginti se bhaag do, 0.05/20 = 0.0025. Isse behtar: ek mukhya metric pehle se tay.
### Q23.4
p = 0.03 matlab: agar A aur B mein koi farak **na** hota, to itna bada farak 100 mein 3 baar ittefaq se dikh jaata. Yeh B ke behtar hone ka chance nahi hai. Manager ko p ki jagah farak aur ghera do.
### Q23.5
```ml
import numpy as np
from martkit import order_table

o = order_table()
j = o.loc[o["shehar"] == "Jaipur", "rakam"].to_numpy()
p = o.loc[o["shehar"] == "Pune", "rakam"].to_numpy()
r = np.random.default_rng(0)
f = [np.median(r.choice(p, len(p))) - np.median(r.choice(j, len(j)))
     for _ in range(3000)]
print("median farak Pune - Jaipur:", np.median(p) - np.median(j))
print("95% CI:", np.percentile(f, [2.5, 97.5]).round(0))
```
Farak -2.5 aur ghera -41 se 39. Dono shehron ke aam order mein farak nahi dikhta.
### Q24.1
18000 + 2500 x 4 = Rs 28,000. 40 saal ke liye nahi: data shayad 0-10 saal ka tha. Uske bahar line kheenchna andaza nahi, tukka hai.
### Q24.2
```ml
import statsmodels.formula.api as smf
from martkit import order_table

m = smf.ols("munafa ~ rakam + chhoot", order_table()).fit()
print(m.params.round(2).to_string(), "\nR2:", round(m.rsquared, 2))
```
"Utni hi rakam wale orders mein, har 1 point chhoot par munafa average Rs 4.6 kam mila."
### Q24.3
```ml
from martkit import order_table
from statsmodels.stats.outliers_influence import variance_inflation_factor

o = order_table()
X = o[["cheezein", "chhoot", "rakam", "munafa"]].assign(ek=1.0)
for i, k in enumerate(X.columns[:-1]):
    print(k, f"{variance_inflation_factor(X.to_numpy(), i):,.1f}")
```
`rakam` aur `munafa` ka VIF 5 ke upar: dono ek hi baat bol rahe hain. Ek hi rakho. Kaunsa? Jo sawaal ke kaam ka ho.
### Q24.4
```ml
import numpy as np
import statsmodels.formula.api as smf
from martkit import order_table

o = order_table()
o["okt"] = (o["tareekh"].dt.month == 10).astype(int)
m = smf.ols("np.log(rakam) ~ cheezein + okt", o).fit(cov_type="HC3")
for k in ("cheezein", "okt"):
    print(k, f"{np.exp(m.params[k]) - 1:+.0%}")
```
Log wale y mein coefficient ka `exp - 1` lagbhag % badlaav hota hai: ek cheez zyada to rakam 34% zyada, October mein 54% zyada, baaki same rakh kar.
### Q24.5
Notification on rakhne wale pehle se wafadaar log hain (confounder: lagaav). On karwane se lagaav paida nahi hota. Jaanch: jinka off hai unmein se aadhe logon ko (sikka uchhaal kar) on karne ko kaho, aur dono group ka kharcha tolo.
### R5.1
Ginti aur khaali %, median, p90 (der wale log), max. Histogram. Shak: 0 ya minus minute, aur 600+ minute (delivery band karna bhool gaye).
### R5.2
Nahi bol sakte. Scatter dekho (U ya do guchhe?), aur segment alag karke dekho (Simpson). Spearman bhi, agar kuch outlier hain.
### R5.3
```ml
from statsmodels.stats.proportion import (confint_proportions_2indep,
                                          proportions_ztest)
print("p:", round(proportions_ztest([260, 200], [4000, 4000])[1], 4))
lo, hi = confint_proportions_2indep(260, 4000, 200, 4000)
print(f"farak +1.5 point, CI {100 * lo:.2f} se {100 * hi:.2f}")
```
B 1.5 point behtar, ghera 0.48 se 2.53, zero bahar. B bhejo. Par click hi manzil nahi: order bhi dekho.
### R5.4
Leak: `refund_ki_rakam` (cancel ke baad banti hai), `delivery_boy_ki_rating_is_order_par` (delivery ke baad). Baaki theek, `grahak_ke_purane_cancel` tab tak theek jab tak is order ko na gine.
### R5.5
(1) 1-9 December ko 1-9 November se tolo. (2) November mein tyohaar ya sale tha? Pichhle saal 1-9 December dekho. (3) Kal tak ka data poora load hua ya nahi. Phir "MTD" likh kar bhejo.
### R5.6
```ml
from martkit import pahunchi

t = pahunchi()
t = t[t["tareekh"].dt.year == 2026]
g = t.groupby("category").agg(rakam=("rakam", "sum"),
                              munafa=("munafa", "sum"))
g["margin%"] = 100 * g["munafa"] / g["rakam"]
print(g.sort_values("rakam", ascending=False).round(1).to_string())
```
Anaaj sabse zyada bika, par margin sabse kam (12%). Tyohaar ka margin 31% sabse achha, aur bikri kam hote hue bhi munafa mein teesre number par.
### R5.7
"Tyohaar ke hafton mein hum ad bhi zyada dete hain aur bikri bhi apne aap badhti hai. Pehla number dono ka asar ad ke khaate mein daal raha tha. Tyohaar alag kiya to Re 1 ad par lagbhag 70 paise, aur ghera 30 paise se Rs 1.08 ka hai."
### R5.8
Farak asli hai par kitna kaam ka? 0.02 point = 10,000 logon mein 2. Lagat, risk aur guardrail dekho. Aksar jawab: nahi, team ka samay kahin aur lagao.
### P5
Table aur label:

```ml file=table.py
import pandas as pd
from martkit import order_table
from riyamart import saaf

DIN = 60


def pehla_order_table(khatam="2026-10-31"):
    """Ek row = ek grahak, sirf pehle order ke waqt ki jaankari."""
    o = order_table().sort_values(["tareekh", "order_id"])
    o["agla"] = o.groupby("grahak_id")["tareekh"].shift(-1)
    p = o.drop_duplicates("grahak_id").copy()
    kul = len(p)
    p = p[p["tareekh"] <= pd.Timestamp(khatam) - pd.Timedelta(days=DIN)]
    g = saaf()["grahak"][["grahak_id", "zariya", "kab_juda"]]
    p = p.merge(g, on="grahak_id", validate="1:1")
    p["intezaar"] = (p["tareekh"] - p["kab_juda"]).dt.days
    p["october"] = (p["tareekh"].dt.month == 10).astype(int)
    p["doosra"] = ((p["agla"] - p["tareekh"]).dt.days <= DIN).astype(int)
    print(f"kul {kul} grahak, {kul - len(p)} hataye (60 din pure nahi)")
    return p.drop(columns=["agla", "kab_juda", "order_id"])
```

Script aur balance:

```ml
from pehchan import pehchano
from table import pehla_order_table

p = pehla_order_table()
print(f"doosra order 60 din mein: {p['doosra'].mean():.0%}\n")
print(pehchano(p, label="doosra").drop(columns="wajah").round(2)
      .to_string(index=False, na_rep="-"))
```

`october` ko script ne "label ho sakta hai" bola, kyunki usme do value hain. Woh feature hai. Label 66% haan, balance theek.

Har group ki jaanch, n aur ghere ke saath:

```ml
import pandas as pd
from scipy import stats
from statsmodels.stats.proportion import proportion_confint
from table import pehla_order_table

p = pehla_order_table()
p["intezaar_grp"] = pd.cut(p["intezaar"], [-1, 14, 60, 600],
                           labels=["0-14", "15-60", "60+"])
p["rakam_grp"] = pd.qcut(p["rakam"], 3, labels=["chhota", "beech", "bada"])
p["chhoot_mili"] = p["chhoot"] > 0
for k in ("zariya", "shehar", "payment", "chhoot_mili", "rakam_grp",
          "intezaar_grp"):
    x = pd.crosstab(p[k], p["doosra"])
    pv = stats.chi2_contingency(x).pvalue
    print(f"{k}  (p={pv:.3f})")
    for naam, (na, ha) in x.iterrows():
        lo, hi = proportion_confint(ha, ha + na, method="wilson")
        print(f"   {naam!s:<10} n={ha + na:<4} {ha / (ha + na):>4.0%}  "
              f"CI {lo:.0%} se {hi:.0%}")
```

Khoj ka chart:

```ml fig
import matplotlib.pyplot as plt
import pandas as pd
from martkit import NEELA, saja
from statsmodels.stats.proportion import proportion_confint
from table import pehla_order_table

p = pehla_order_table()
d = pd.cut(p["intezaar"], [-1, 14, 60, 600],
           labels=["0-14 din", "15-60 din", "60+ din"])
g = p.groupby(d, observed=True)["doosra"].agg(["sum", "size"])
m = 100 * g["sum"] / g["size"]
lo, hi = proportion_confint(g["sum"], g["size"], method="wilson")
fig, ax = plt.subplots(figsize=(6.5, 3))
ax.errorbar(g.index.astype(str), m, yerr=[m - 100 * lo, 100 * hi - m],
            fmt="o", ms=8, capsize=6, color=NEELA)
ax.set_ylim(0, 100)
ax.margins(x=.2)
saja(ax, "Judne ke baad jaldi pehla order, to doosra bhi",
     "judne se pehle order tak", "60 din mein doosra order (%)")
```

Report:

```text
Sawaal: pehle order ke baad 60 din mein doosra kaun karta hai? (508 grahak)
Khoj: jo judne ke 60 din baad pehla order karte hain, unmein sirf 44%
      laute (CI 37-52). 14 din mein karne wale 80% (73-86).
Shayad: Indore aur bada pehla order. p 0.05 ke paas, par 6 test kiye,
        to had 0.05/6 = 0.008 hai. Abhi mat maano.
Nahi mila: zariya aur chhoot se koi saaf farak nahi.
Agla kadam: naye grahak ko pehle 14 din mein yaad dilane ka A/B test.
```

Dhyan do: "jaldi order karwao to log rukenge" yeh **saboot nahi** hai. Shayad jinko zaroorat hai wahi jaldi order karte hain. Isliye agla kadam test hai, poora launch nahi.
