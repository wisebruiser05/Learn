# Part 5: EDA aur statistics

## 19. EDA 1, ek column: har dabba khol kar dekho

### Kahani
Riya ne Nani ka purana store room saaf karna shuru kiya. Usne ek saath sab nahi phailaya. Ek dabba khola: kitne chamach, sabse bada kaunsa, koi toota to nahi? Dabba band, chit lagayi, agla dabba. Jab har dabba samajh aa gaya, tab socha ki kaunsa kiske saath rakhna hai. Data mein bhi pehle **ek column**, phir do.

### Matlab kya hai
**EDA** (Exploratory Data Analysis) = data se pehli lambi baatcheet. Ek column akela dekhna **univariate** EDA hai. Kaunsa column hai, usse tay hota hai kya dekhna hai:

| Column | Number | Chart | Sawaal |
|---|---|---|---|
| numeric (rakam) | median, mean, percentile, skew | **histogram**, **box plot** | aam order kitna? poonch kitni lambi? |
| category (payment) | ginti, hissa % | **bar chart** | kaun hava hai? kaun bahut chhota? |
| tareekh | pehli, aakhri, khaali din | line | data kab se kab tak? beech mein gap? |
| id | alag kitne | koi nahi | ek row ka matlab pakka hai? |

- **Distribution** = values kaise phaili hain. Kahan bheed, kahan ek-do.
- **Summary** = us phailaav ka chhota card: count, median, p10, p90, max.
- **Skew** = ek taraf ki lambi poonch. 0 ke paas = dono taraf barabar. 1 se upar = daayin poonch lambi.
- **Transformation** = number ko doosre paimaane par dekhna. Paise aur ginti par aksar **log**, kyunki wahan "dugna" ka matlab hota hai, "Rs 100 zyada" ka nahi.
- **Pareto** = thodi cheezein, zyada paisa. Bar ko bade se chhote lagao aur jodte jao.

Sabse pehla kaam ganit nahi, **definition** hai. Hum is hisse mein "bikri" sirf un orders ko bolenge jinka `haal` **pahuncha** hai. Cancel aur wapas bahar. Manager ka number tumse alag aaye to sabse pehle yahi jaancho.

### Code
Aage ke saare chapter yeh chhoti file use karenge. `NEELA`, `NARANGI` jaise rang colour-blind logon ko bhi alag dikhte hain:

```python lib=martkit.py
"""Chhote auzaar jo aage har chapter mein kaam aayenge."""
from riyamart import bikri

NEELA, NARANGI, HARA, SLETI = "#0072B2", "#D55E00", "#009E73", "#9AA3AF"


def pahunchi():
    """Sirf woh lines jinka order pahuncha. Yahi hamari 'bikri' hai."""
    t = bikri()
    return t[t["haal"] == "pahuncha"].reset_index(drop=True)


def order_table():
    """Ek row = ek pahuncha hua order."""
    return pahunchi().groupby("order_id", as_index=False).agg(
        grahak_id=("grahak_id", "first"), tareekh=("tareekh", "first"),
        shehar=("shehar", "first"), payment=("payment", "first"),
        chhoot=("chhoot", "first"), cheezein=("kitne", "sum"),
        rakam=("rakam", "sum"), munafa=("munafa", "sum"))


def saja(ax, title, x="", y=""):
    """Chart ka title baayein, faltu border gayab."""
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    ax.set(xlabel=x, ylabel=y)
    ax.spines[["top", "right"]].set_visible(False)
    return ax
```

Pehla card:

```ml
from martkit import order_table

o = order_table()
r = o["rakam"]
print("rows:", len(o), "| alag order_id:", o["order_id"].nunique(),
      "| khaali:", r.isna().sum())
print(r.describe(percentiles=[.1, .25, .5, .75, .9, .99])
      .round(0).astype(int).to_string())
print("skew:", round(r.skew(), 2))
bade = r[r >= r.quantile(.9)]
print(f"upar ke 10% order = {bade.sum() / r.sum():.0%} paisa")
```

Ab tasveer. Baayein asli, daayein log paimaana:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from martkit import NARANGI, NEELA, order_table, saja

r = order_table()["rakam"]
fig, (a, b) = plt.subplots(1, 2, figsize=(9, 3.4))
a.hist(r, bins=np.arange(0, 2700, 100), color=NEELA, edgecolor="white")
a.axvline(r.median(), color="black")
a.axvline(r.mean(), color=NARANGI, ls="--")
a.text(r.median() - 30, 640, "median", ha="right")
a.text(r.mean() + 40, 640, "mean", color=NARANGI)
a.set_ylim(0, 700)
saja(a, "Zyada order chhote, poonch daayin", "order ki rakam (Rs)",
     "kitne order")
b.hist(np.log10(r), bins=30, color=NEELA, edgecolor="white")
b.set_xticks([1, 2, 3], ["10", "100", "1,000"])
saja(b, "Log ke baad poonch baayin ho gayi", "rakam (log paimaana, Rs)")
fig.tight_layout()
```

Do group ka **box plot** aur category ka bar:

```ml fig
import matplotlib.pyplot as plt
from martkit import NEELA, SLETI, order_table, saja

o = order_table()
o["mahina"] = o["tareekh"].dt.month.map(lambda m: "Oct" if m == 10
                                        else "baaki")
fig, (a, b) = plt.subplots(1, 2, figsize=(9, 3))
d = [o.loc[o["mahina"] == m, "rakam"] for m in ("baaki", "Oct")]
box = a.boxplot(d, orientation="horizontal", patch_artist=True, widths=.6,
                tick_labels=["baaki", "Oct"], medianprops={"color": "black"})
for p, c in zip(box["boxes"], (SLETI, NEELA)):
    p.set_facecolor(c)
saja(a, "October ke order bade", "order ki rakam (Rs)")
g = o["payment"].value_counts(normalize=True).mul(100).sort_values()
b.barh(g.index, g, color=[SLETI, SLETI, NEELA])
for i, v in enumerate(g):
    b.text(v + 1, i, f"{v:.0f}%", va="center")
b.set_xlim(0, 75)
saja(b, "Har 5 mein 3 order UPI se", "order ka hissa (%)")
fig.tight_layout()
```

Paisa kis saaman se aata hai (Pareto):

```ml
from martkit import pahunchi

t = pahunchi()
s = t.groupby("saaman")["rakam"].sum().sort_values(ascending=False)
p = s.to_frame("rakam")
p["hissa%"] = (100 * s / s.sum()).round(1)
p["jod%"] = p["hissa%"].cumsum().round(1)
print(p.head(8).to_string())
print(f"\n80% paisa: {(s.cumsum() / s.sum() < .8).sum() + 1} "
      f"saaman mein, kul {len(s)}")
```

EDA ka asli faayda: kisi faisle ko number dena. Manager ne poocha: "free delivery kitne par rakhein?"

```ml
from martkit import order_table

r = order_table()["rakam"]
q1, q3 = r.quantile([.25, .75])
had = q3 + 1.5 * (q3 - q1)
print(f"IQR ki had: Rs {had:.0f}, usse upar {(r > had).sum()} order "
      f"({(r > had).mean():.1%}), unka paisa {r[r > had].sum() / r.sum():.1%}")

for lagaan in (399, 499, 599):
    mila = (r >= lagaan).mean()
    paas = ((r < lagaan) & (r >= lagaan - 100)).mean()
    print(f"free delivery Rs {lagaan}: abhi {mila:.0%} order paar, "
          f"{paas:.0%} sirf Rs 100 door")
```

### Line by line
- 4307 rows aur 4307 alag `order_id`: ek row = ek order, pakka. Yeh line har analysis ki pehli line honi chahiye.
- Median 435, mean 559. Mean ko kuch bade orders upar kheench rahe hain. "Aam order kitne ka" ka jawab **median** hai. "Kul paisa kitna" ke liye mean x ginti.
- Upar ke 10% order se 28% paisa. Yahi lambi poonch hai, aur isi liye skew 1.14 hai.
- Log wale chart mein poonch **baayein** chali gayi. Yaani log ne zaroorat se zyada kheench diya. Log har jagah jaadu nahi hai: lagao, dekho, tab rakho.
- Box plot: dabba beech ke 50% order hai (p25 se p75), andar ki line median. Muchh ke bahar ke gol nishaan **door ke point** hain, "galat" nahi. October ka dabba poora daayein khiska hua hai.
- 9 saaman se 80% paisa, kul 15 mein se. Kitaabon wala "20% se 80%" yahan nahi mila. Apne data se bolo, kahaavat se nahi.
- IQR ki had se upar 73 order hain aur unmein 6.2% paisa hai. Unhe "outlier" bol kar hata dete to asli paisa gayab ho jaata.
- Rs 499 par 44% order pehle se paar hain, aur 9% sirf 100 rupaye door. Yahi 9% log shayad ek biscuit aur jod dein. Yeh **shayad** hai: sach A/B test batayega (Chapter 23).

### Galti mat karna
- Sirf `describe()` dekh kar aage badh jaana. Do pahaad wala data (bachche aur bade ek saath) aur ek pahaad wala data same mean de sakte hain. Hamesha ek chart.
- Histogram ka ek hi `bins` maan lena. 4 dabbe sach chhupate hain, 400 dabbe shor dikhate hain (Q19.2).
- Har chart ke neeche "to kya?" na likhna. Ek line: **maine dekha ..., isliye ...**. Line na bane to chart hatao.

**Interview mein:** "Naya dataset mila, pehle 15 minute mein kya karoge?" Jawab ka kram: ek row ka matlab, date range, khaali aur dohraav, zaroori number ka distribution, aur definition ka ek sawaal manager se.

### Yaad rakho
Pehle definition, phir ek column, phir ek line ka matlab. Tedhe data mein median bolo aur poonch ka hissa batao.

### Practice
Q19.1 `munafa` column ka summary aur skew nikaalo. Kitne % order ghaate mein gaye?
Q19.2 `rakam` ka histogram 4, 30 aur 400 dabbon ke saath banao. Kaunsa kya chhupata hai?
Q19.3 Har grahak ne kitne order diye (0 wale bhi)? Upar ke 20% grahak kitne % order dete hain?
Q19.4 Mean 40,000 aur median 22,000: yeh ek sheher ki tankhwah hai. Akhbaar ka title "aam aadmi 40,000 kamata hai" theek hai?
Q19.5 Function `ek_nazar(s)` likho jo column ke type (number, category, tareekh) ke hisaab se alag summary de.

## 20. EDA 2, do aur zyada column: kaun kiske saath chalta hai

### Kahani
Aman ne dekha ki jis din colony mein ice cream zyada bikti hai, usi din swimming pool mein bheed bhi zyada hoti hai. Usne socha ice cream khaane se log tairne jaate hain. Dadi hansi: "beta, dono ke peeche garmi hai." Do cheezein saath chalein, iska matlab yeh nahi ki ek doosre ko chala rahi hai.

### Matlab kya hai
Do column saath dekhna = **bivariate** EDA. Joda dekh kar tareeka chuno:

| Joda | Dekho | Chart |
|---|---|---|
| category + number | har group ka median, mean, **ginti** | box, bar, dot |
| number + number | **scatter**, correlation | scatter |
| category + category | crosstab, % | **heatmap** |
| samay + number | mahine ka jod | line (Chapter 22) |

- **Correlation** = do number ek seedhi line par kitna saath chalte hain, -1 se +1. **Pearson** seedhi line naapta hai. **Spearman** sirf kram dekhta hai, isliye ek pagal point se kam hilta hai.
- **Segment** = data ka ek hissa: ek sheher, naye grahak, October. "Poora average" aksar kisi bhi asli grahak jaisa nahi hota.
- **Confounder** = teesri cheez jo dono ko hilati hai (garmi).
- **Simpson's paradox** = har segment mein ek jeetta hai, par jod mein doosra. Wajah: dono ke paas segments ka **mix** alag hai.

Correlation ke 4 jaal: (1) U jaisa rishta 0 dikhta hai, (2) ek outlier 0 ko 0.9 bana deta hai, (3) jo column ek doosre se hi bane hain woh saath chalenge hi, (4) confounder.

### Code
Category aur number. `ginti` hamesha saath rakho:

```ml
from martkit import order_table

o = order_table()
o["din"] = o["tareekh"].dt.day_name().str[:3]
kram = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
g = o.groupby("din")["rakam"].agg(order="size", median="median",
                                  mean="mean").loc[kram]
print(g.round(0).astype(int).T.to_string())
s = o.groupby("shehar")["rakam"].agg(order="size", median="median",
                                     mean="mean", std="std")
s["order%"] = 100 * s["order"] / s["order"].sum()
print("\n", s.round(0).astype(int).sort_values("order", ascending=False)
      .to_string(), sep="")
```

Number aur number:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from martkit import NARANGI, NEELA, order_table, saja

o = order_table()
r = np.random.default_rng(0)
fig, (a, b) = plt.subplots(1, 2, figsize=(9, 3.6))
a.scatter(o["cheezein"] + r.uniform(-.3, .3, len(o)), o["rakam"], s=5,
          alpha=.25, color=NEELA)
m = o.groupby("cheezein")["rakam"].median().loc[:10]
a.plot(m.index, m, color=NARANGI, lw=2.5)
a.text(10.2, m.iloc[-1] - 60, "median", color=NARANGI, fontweight="bold")
saja(a, "Cheezein badhi to rakam badhi", "order mein cheezein", "Rs")
g = o.groupby("chhoot")["rakam"].agg(["mean", "sem"])
b.errorbar(range(4), g["mean"], yerr=1.96 * g["sem"], fmt="o", color=NEELA,
           capsize=5)
b.set_xticks(range(4), [f"{c}%" for c in g.index])
b.set_ylim(0, 700)
saja(b, "Zyada chhoot par order bada nahi hua", "chhoot", "mean rakam (Rs)")
fig.tight_layout()
```

Correlation ki table, aur uske jaal banaye hue data par:

```ml
import numpy as np
import pandas as pd
from martkit import order_table

o = order_table()
k = ["cheezein", "chhoot", "rakam", "munafa"]
print(o[k].corr().round(2).to_string())
print("spearman cheezein-rakam:",
      round(o["cheezein"].corr(o["rakam"], method="spearman"), 2))

x = np.linspace(-3, 3, 61)
print("\nU jaisa rishta (y = x*x):", abs(round(np.corrcoef(x, x * x)[0, 1], 2)))
r = np.random.default_rng(1)
a, b = r.normal(size=30), r.normal(size=30)
print("sirf shor:", round(np.corrcoef(a, b)[0, 1], 2))
a[0], b[0] = 15, 15                                 # ek pagal point
print("shor + ek outlier: pearson", round(np.corrcoef(a, b)[0, 1], 2),
      "| spearman", round(pd.Series(a).corr(pd.Series(b), "spearman"), 2))
```

Teen cheezein ek saath: mahina, category, paisa. Har mahine ko 100 maan kar:

```ml fig
import matplotlib.pyplot as plt
import seaborn as sns
from martkit import pahunchi

t = pahunchi()
t = t[t["tareekh"].between("2026-01-01", "2026-12-31")]
p = t.pivot_table(index="category", columns=t["tareekh"].dt.month,
                  values="rakam", aggfunc="sum")
p = 100 * p / p.sum()                               # har mahina = 100
fig, ax = plt.subplots(figsize=(8.5, 3))
sns.heatmap(p, annot=True, fmt=".0f", cmap="Blues", ax=ax, linewidths=.5,
            cbar_kws={"label": "mahine ka hissa (%)"})
ax.set_title("Tyohaar sirf October mein chamka (2026)", loc="left",
             fontweight="bold")
ax.set(xlabel="mahina", ylabel="")
```

**Simpson**, do delivery company ka nakli data:

```ml
import pandas as pd

d = pd.DataFrame({
    "company": ["Tez", "Tez", "Pakki", "Pakki"],
    "ilaaka": ["paas", "door", "paas", "door"],
    "delivery": [900, 100, 200, 800],
    "samay_par": [810, 50, 190, 480]})
kul = d.groupby("company")[["delivery", "samay_par"]].sum()
print((100 * kul["samay_par"] / kul["delivery"]).round(1).to_string())
d["samay%"] = 100 * d["samay_par"] / d["delivery"]
print("\n", d.pivot(index="company", columns="ilaaka", values="samay%")
      .to_string(), sep="")
bhaar = d.groupby("ilaaka")["delivery"].sum() / d["delivery"].sum()
d["bhaar"] = d["ilaaka"].map(bhaar)
print("\nbarabar mix par:",
      (d["samay%"] * d["bhaar"]).groupby(d["company"]).sum().round(1)
      .to_dict())
```

### Line by line
- Shehron ka median 414 se 448 ke beech hai aur std 440 ke aas-paas. Itne phailaav mein yeh farak chhota hai. "Lucknow ke log zyada kharch karte hain" mat likhna. Farak **ginti** mein hai: Jaipur 32% order deta hai.
- Hafte ke dino mein bhi rakam lagbhag same. Sat aur Sun ko order ki ginti thodi zyada hai. Weekend par log **zyada baar** aate hain, **zyada bada** order nahi karte.
- Scatter mein points ko thoda hilaya (jitter), warna sab ek khadi line par chipak jaate. Median ki line saaf upar jaati hai.
- Chhoot wala chart: 20% wale ka mean kam hai. Isme aadhi baat to ganit hai: 20% chhoot se bill khud 20% ghatta hai. Title mein "chhoot se bikri ghati" likhna galat hoga. Error bar 20% par sabse lambi hai, kyunki order sabse kam hain (205).
- `rakam` aur `munafa` ka 0.87 koi khoj nahi. Munafa rakam se hi bana hai (jaal 3).
- `y = x*x` ek pakka rishta hai, par correlation 0. Isliye **pehle scatter, phir number**.
- Sirf shor tha (-0.16). Ek point 15, 15 par rakha: Pearson 0.9! Spearman -0.01 par shaant raha.
- Heatmap ek nazar mein: October mein Tyohaar 54%, baaki mahino mein 1 se 13%. Dhyan: Anaaj October mein 17% hua, iska matlab Anaaj ki bikri giri yeh **nahi**. Hissa gira, kyunki doosra hissa phoola. Hissa aur asli number dono dekho.
- Tez company kul mein 86% samay par, Pakki 67%. Par "paas" mein bhi Pakki aage (95 vs 90), "door" mein bhi (60 vs 50). Tez ko 90% aasaan (paas) delivery mili. Barabar mix par Pakki 79.2, Tez 72.0.

### Galti mat karna
- 20 column ka correlation heatmap bana kar sabse gehra dabba "insight" bol dena. Pehle poocho: kya ek column doosre se hi bana hai?
- Group ka average dikhana, ginti chhupana. 3 order wala sheher hamesha sabse upar ya sabse neeche aayega.
- Do company, do saal, do team ko jod ke number se tolna, mix dekhe bina.

**Interview mein:** "Conversion har channel mein badha, par kul mein gira. Kaise?" Yeh Simpson hai: kam conversion wale channel ka traffic badh gaya. Bolo ki tum mix alag karke dikhaoge (Chapter 35).

### Yaad rakho
Pehle scatter, phir correlation. Har average ke saath ginti. Jod ka number ulta lage to mix dekho.

### Practice
Q20.1 Weekend par mean rakam aur **roz ke** order nikaalo, baaki dino se milao. Sirf ginti milana galat kyun hoga?
Q20.2 Grahak ke star par order, kharcha aur AOV ka Spearman correlation nikaalo. Kaunsa rishta khoj hai, kaunsa ganit?
Q20.3 "Jin sheheron mein zyada police hai wahan zyada chori hai." Teen alag wajah socho.
Q20.4 Sheher x category ka heatmap wala table banao (har sheher = 100). Kis category mein shehron ka farak sabse bada hai?
Q20.5 2026 mein purane aur naye dono grahak ka AOV badha, par kul AOV 540 se 458 gira. Aise number banao aur wajah batao.

## 21. Feature aur label dhoondo: kaunsa sawaal, kaunsa ishaara

### Kahani
Mele mein ek baba bola: "main bata sakta hoon kaun kal phir aayega." Riya ne dekha, baba har aadmi ki kalai par **kal ka** ticket dekh raha tha. Ticket hai to "tum aaoge!" Yeh jyotish nahi, chori hai. Phir Riya ne apna tareeka banaya: jo pichhle hafte teen baar aaya, jo aaj der tak ruka, woh shayad phir aayega. Yeh cheezein aaj **pata hain**. "Kal phir aayega" **label** hai, "teen baar aaya" **feature**, aur kal ka ticket **leak**.

### Matlab kya hai
- **Label** (target) = jo jaanna ya andaza lagana hai. Ek saaf sawaal ka jawab: haan/na, ya ek number.
- **Feature** = woh jaankari jo us waqt pata hai aur label ka ishaara deti hai.
- **Kat tareekh** (cutoff) = woh din jahan khade ho kar dekh rahe ho. Feature uske **pehle** se, label uske **baad** se.
- **Target leakage** = label ke baad bana, ya label se hi bana column. Number shaandaar, kaam zero.
- **Class balance** = label mein haan kitne %. 2% ya 98% ho to seedha accuracy dhokha dega.
- **Signal check** = feature aur label mein kuch rishta hai bhi? Group rate, correlation, **mutual information** (koi bhi shakal ka rishta, 0 = kuch nahi), ek chhota **tree**.

Business ke sawaal se label tak:

| Manager bola | Label | Kab pata chalega |
|---|---|---|
| "grahak ruk kyun nahi rahe" | agle 60 din mein order: haan/na | 60 din baad |
| "cancel kam karo" | `haal == cancel` | delivery ke din |
| "agle mahine kitna maal" | agle 30 din ki ginti (number) | 30 din baad |
| "achhe grahak kaun" | agle 90 din ka munafa | 90 din baad |

Achhe label ke 4 sawaal: (1) kisi **faisle** se juda hai? (2) ek hi matlab hai, sabke liye? (3) kat tareekh ke baad ka hai? (4) kitne haan hain, seekhne layak?

Column dekh kar uska kaam pehchano: **id**, **date**, **numeric**, **category**, **text**, **constant** (ek hi value, hatao), **leaky**, **label**. Yeh kaam aadha script kar sakti hai. Baaki aadha tumhari naukri hai.

### Code
**Kadam 1: script.** Har column ka andaza, wajah ke saath. Yeh file har project mein le jaao:

```python lib=pehchan.py
"""Har column ka andaza: kya hai, aur kahan shak hai. Faisla insaan ka."""
import re
import warnings
import pandas as pd
from pandas.api import types as pt
from sklearn.metrics import roc_auc_score

ID_NAAM = r"(^|_)(id|code|number|phone|email)$"
LABEL_NAAM = r"label|target|haal|status|churn|wapas|fraud|cancel|kharida"
BAAD_NAAM = r"baad|agla|agli|refund|wajah|reason|band_hone"


def tareekh_hai(s):
    """95% text tareekh ban jaaye to tareekh maano."""
    if not s.astype(str).str.contains(r"\d{2,4}[-/]\d", regex=True).mean() > .9:
        return False
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return pd.to_datetime(s, errors="coerce",
                              format="mixed").notna().mean() > .95


def kaam(naam, s):
    """Ek column -> (andaza, wajah)."""
    s = s.dropna()
    alag, n = s.nunique(), len(s)
    if alag <= 1:
        return "constant", "ek hi value"
    if pt.is_datetime64_any_dtype(s):
        return "date", "dtype"
    if re.search(ID_NAAM, naam.lower()):
        return "id", "naam se"
    if pt.is_numeric_dtype(s):
        if alag == n and pt.is_integer_dtype(s):
            return "id", "har row alag"
        if alag <= 12:
            return "category", f"number, {alag} value"
        return "numeric", f"{alag} value"
    if tareekh_hai(s):
        return "date", "text mein tareekh"
    if s.astype(str).str.split().str.len().mean() >= 3:
        return "text", "lambe jumle"
    if alag / n > .5:
        return "id" if alag == n else "text", f"{alag} alag / {n}"
    return "category", f"{alag} value"


def akela_auc(s, y):
    """Yeh ek column akela label ko kitna alag karta hai? 0.5 = tukka."""
    if pt.is_datetime64_any_dtype(s):
        s = s.astype("int64").where(s.notna())
    elif not pt.is_numeric_dtype(s):
        if s.nunique() > 20:
            return float("nan")
        s = s.map(y.groupby(s).mean()).astype(float)
    a = roc_auc_score(y, s.fillna(s.min() - 1))
    return max(a, 1 - a)


def pehchano(df, label=None):
    rows = []
    for c in df.columns:
        k, wajah = kaam(c, df[c])
        shak = []
        if df[c].isna().mean() > .4:
            shak.append("zyada khaali")
        if c == label:
            shak.append("LABEL")
        elif k == "category" and (df[c].nunique() == 2
                                  or re.search(LABEL_NAAM, c.lower())):
            shak.append("label ho sakta hai")
        if re.search(BAAD_NAAM, c.lower()) and c != label:
            shak.append("naam se leak?")
        auc = float("nan")
        if label and c != label and k not in ("id", "constant", "text"):
            auc = akela_auc(df[c], df[label])
            if auc > .85:
                shak.append("LEAK?")
        rows.append((c, k, wajah, auc, ", ".join(shak)))
    t = pd.DataFrame(rows, columns=["column", "andaza", "wajah", "auc",
                                    "shak"])
    return t if label else t.drop(columns="auc")
```

Riya Mart ki badi table par:

```ml
from pehchan import pehchano
from riyamart import bikri

print(pehchano(bikri()).to_string(index=False))
```

**Kadam 2: label ki table banao.** Sawaal: "1 July 2026 ko, kaun agle 60 din mein phir order karega?" Ek row = ek grahak. `grahak_card` sahi tareeka hai. `gande_columns` jaan-boojh kar kuch kharab columns jodta hai:

```ml file=card.py
import numpy as np
import pandas as pd
from riyamart import saaf, bikri


def grahak_card(kat="2026-07-01", din=60):
    """Ek row = ek grahak, `kat` ki subah tak jo pata tha. Label = aage."""
    kat = pd.Timestamp(kat)
    t = bikri()
    t = t[t["haal"] == "pahuncha"]
    pehle = t[t["tareekh"] < kat]
    aage = t[t["tareekh"].between(kat, kat + pd.Timedelta(days=din),
                                  inclusive="left")]
    f = pehle.groupby("grahak_id").agg(
        orders=("order_id", "nunique"), kharcha=("rakam", "sum"),
        chhoot=("chhoot", "mean"), categories=("category", "nunique"),
        pehla=("tareekh", "min"), aakhri=("tareekh", "max"))
    f["din_shaant"] = (kat - f.pop("aakhri")).dt.days
    f["din_purana"] = (kat - f.pop("pehla")).dt.days
    f[f"wapas_{din}"] = f.index.isin(aage["grahak_id"]).astype(int)
    g = saaf()["grahak"].set_index("grahak_id")[["shehar", "zariya"]]
    return g.join(f, how="inner").reset_index()


def gande_columns(c):
    """Asli kaam jaisi table: kuch faltu, kuch khatarnaak columns jodo."""
    r, t = np.random.default_rng(5), bikri()
    c = c.copy()
    c["desh"] = "India"
    c["pincode"] = 302001 + r.integers(0, 90, len(c))
    c["rating"] = r.integers(1, 6, len(c))
    kul = t.groupby("grahak_id")["order_id"].nunique()
    c["kul_orders"] = c["grahak_id"].map(kul)          # poore data se!
    baad = t[(t["tareekh"] >= "2026-07-01") & (t["tareekh"] < "2026-08-30")]
    c["agla_kharcha"] = c["grahak_id"].map(
        baad.groupby("grahak_id")["rakam"].sum()).fillna(0)
    return c
```

60 din hi kyun? Alag khidki aazma kar dekho:

```ml
import pandas as pd
from card import grahak_card

for din in (15, 30, 60, 90, 180):
    c = grahak_card(din=din)
    y = c[f"wapas_{din}"]
    print(f"agle {din:>3} din: {len(c)} grahak, wapas aaye {y.mean():.0%}")

c = grahak_card()
print("\n", c.head(3).drop(columns=["zariya", "categories", "chhoot"]).round(1)
      .to_string(index=False), sep="")
```

**Kadam 3: script ko phansao.** Label batao, aur gande columns do:

```ml
from card import gande_columns, grahak_card
from pehchan import pehchano

c = gande_columns(grahak_card())
print(pehchano(c, label="wapas_60").round(2)
      .to_string(index=False, na_rep="-"))
```

**Kadam 4: signal check.** Group rate, correlation, mutual information:

```ml
import pandas as pd
from card import grahak_card
from sklearn.feature_selection import mutual_info_classif

c = grahak_card()
y = c["wapas_60"]
dabbe = pd.cut(c["din_shaant"], [0, 15, 30, 60, 120, 600])
print(y.groupby(dabbe, observed=True).agg(grahak="size", wapas="mean")
      .round(2).to_string())
print("\n", y.groupby(c["shehar"]).agg(grahak="size", wapas="mean").round(2)
      .to_string(), sep="")

X = c.select_dtypes("number").drop(columns=["grahak_id", "wapas_60"])
s = pd.DataFrame({
    "spearman": X.corrwith(y, method="spearman"),
    "mutual_info": mutual_info_classif(X, y, random_state=0)})
print("\n", s.sort_values("spearman", key=abs, ascending=False).round(2)
      .to_string(), sep="")
```

Tasveer mein, manager ke liye:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from card import grahak_card
from martkit import NEELA, SLETI, saja

c = grahak_card()
naam = ["0-15", "16-30", "31-60", "61-120", "120+"]
d = pd.cut(c["din_shaant"], [0, 15, 30, 60, 120, 600], labels=naam)
g = c.groupby(d, observed=True)["wapas_60"].agg(["mean", "size"])
fig, ax = plt.subplots(figsize=(7, 3.2))
ax.bar(naam, 100 * g["mean"], color=NEELA)
for i, (m, n) in enumerate(zip(g["mean"], g["size"])):
    ax.text(i, 100 * m + 1.5, f"{m:.0%}  (n={n})", ha="center")
ax.axhline(100 * c["wapas_60"].mean(), color="black", ls="--", lw=1)
ax.text(4.45, 100 * c["wapas_60"].mean() + 1.5, "sabka average", ha="right")
ax.set_ylim(0, 85)
saja(ax, "Jitni der shaant, utna kam wapas", "aakhri order ko kitne din",
     "60 din mein wapas (%)")
```

Do sawaal ka **chhota tree**, aur do mahine baad ke data par jaanch:

```ml
from card import grahak_card
from sklearn.metrics import roc_auc_score
from sklearn.tree import DecisionTreeClassifier, export_text

k = ["orders", "kharcha", "chhoot", "categories", "din_shaant",
     "din_purana"]
c = grahak_card()
ped = DecisionTreeClassifier(max_depth=2, min_samples_leaf=30,
                             random_state=0).fit(c[k], c["wapas_60"])
print(export_text(ped, feature_names=k, show_weights=True, decimals=0))

naya = grahak_card(kat="2026-09-01")               # do mahine baad ka sach
p = ped.predict_proba(naya[k])[:, 1]
print("naye samay par AUC:", round(roc_auc_score(naya["wapas_60"], p), 2))
```

**Kadam 5: naye feature.** Purane columns ko jod-tod kar:

```ml
from card import grahak_card
from pehchan import akela_auc

c = grahak_card()
c["aov"] = c["kharcha"] / c["orders"]
c["raftaar"] = c["orders"] / c["din_purana"].clip(lower=30) * 30
c["der"] = c["din_shaant"] / (c["din_purana"] / c["orders"]).clip(lower=1)
c["ek_hi_baar"] = (c["orders"] == 1).astype(int)
for k in ("orders", "din_shaant", "aov", "raftaar", "der", "ek_hi_baar"):
    print(f"{k:<11} akela AUC {akela_auc(c[k], c['wapas_60']):.2f}")
```

**Kadam 6: ML team ko saunpna.** Table akeli mat bhejo, saath mein ek patra bhejo:

```ml
import json
from card import grahak_card

c = grahak_card()
c.to_parquet("grahak_card.parquet", index=False)
patra = {
    "ek_row": "ek grahak jiska kam se kam 1 order pahuncha",
    "kat_tareekh": "2026-07-01 (is din ki subah tak ka data)",
    "label": "wapas_60: agle 60 din mein order pahuncha = 1",
    "rows": len(c), "label_1_ka_hissa": round(c["wapas_60"].mean(), 3),
    "mat_lena": {"grahak_id": "id",
                 "kul_orders": "kat ke baad ke order bhi ginta hai"},
    "jaanch": "2026-09-01 ke kat par bhi dekho, random split nahi",
    "baseline": "din_shaant <= 30 ho to 1"}
print(json.dumps(patra, indent=1))
```

### Line by line
Script kahan **sahi** rahi:

- Id, tareekh, constant (`desh`), aur `haal` ko label ka ummeedwar bola.
- `agla_kharcha` par do jhande: naam se, aur akela AUC 0.97 se. Agle 60 din ka kharcha label ka hi doosra naam hai. (**AUC** = ek haan aur ek na uthao, kitni baar haan wala upar aata hai. 0.5 tukka, 1 perfect.)

Script kahan **galat** rahi, aur insaan ne kya kiya:

| Column | Script | Sach |
|---|---|---|
| `kul_orders` | koi jhanda nahi (0.78) | **leak**: kat ke baad ke order bhi gine. Sabse khatarnaak, kyunki chupchaap hai |
| `pincode` | numeric | category ya jagah ka code. Iska average bekaar hai |
| `rating` | category | kram wala number (ordinal). Median nikaal sakte ho |
| `naam` | category | insaan ka naam, **PII**. Feature mein nahi, report mein nahi (Chapter 38) |
| `saaman_id`, `grahak_id` | id | sahi, par `items` mein yeh dohraate hain: foreign key hain |
| `daam` | numeric | sahi, par sirf 15 value: saaman ka hi doosra naam |

`kul_orders` ko pakadne ka ek hi tareeka hai: har column par poocho, **"yeh number kis tareekh tak ke data se bana?"** AUC ki had 0.85 se 0.75 kar dete to yeh pakda jaata, par tab achhe feature bhi roz jhootha alarm bajaate.

- Khidki: 15 din mein sirf 21% wapas, 180 din mein 75%. 60 din par 55%, lagbhag aadha-aadha. Kirana roz ki cheez hai, isliye 180 din "wapas" bolna manager ke kaam ka nahi. Khidki **business** se chuno, balance se sirf jaancho.
- Group rate: 0-15 din shaant wale 72% laute, 120+ wale 33%. Har dabbe mein 76 se zyada log hain, to yeh ishaara bharose layak hai.
- Indore 71% dikha, par sirf 45 log hain. Ise "shayad" wali list mein rakho.
- Mutual information ne `din_shaant` ko 0.01 diya, jabki group rate saaf farak dikhata hai. 474 rows par MI ka andaza bahut hilta hai. Ek hi check par faisla mat karo.
- Tree ne pehla sawaal khud chuna: 48 din se kam shaant? Phir purana kitna, aur order kitne. `weights` mein pehla number "nahi aaya", doosra "aaya". Do mahine baad ke data par AUC 0.68: ishaara asli hai, par kamzor. Yeh "pakka batayega" wala model nahi, "kisko pehle message bhejein" wali list hai.
- Naya feature `raftaar` (30 din mein kitne order) akela 0.73, jo dono purane columns se behtar hai. `der` sunne mein samajhdaar tha par 0.52. Feature ka idea achha lagna kaafi nahi, naapo.
- Patra mein `kat_tareekh`, `label` ki definition, balance, kya nahi lena, aur ek **baseline** hai. ML team ka model is seedhe niyam se behtar na ho to model ki zaroorat nahi. Aage ka kaam ML book mein.

### Galti mat karna
- `poore data` par groupby karke feature banana, phir label jodna. Feature ki line mein `tareekh < kat` na dikhe to ruk jaao.
- Label ki jagah aasaan column utha lena. "Churn" chahiye tha, par table mein `account_band` tha, jo sirf woh log hain jinhone button daba kar account band kiya. Zyada tar chupchaap chale jaate hain.
- Script ke jawab ko sach maan lena. Woh naam aur ginti dekhti hai, matlab nahi.

**Interview mein:** "Yeh table hai, churn ka model banana hai, kaunse column loge?" Column ginane se pehle bolo: churn ki definition, kat tareekh, aur har column "us waqt pata tha?". Yahi teen baatein junior aur achhe analyst ka farak dikhati hain.

### Yaad rakho
Label = faisle se juda sawaal, kat ke baad. Feature = kat se pehle pata. Zyada achha feature = pehle leak ka shak.

### Practice
Q21.1 In sawaalon ke liye label, ek row ka matlab aur kat tareekh likho: (a) kaunse delivery late hogi, (b) kis grahak ko Diwali ka coupon bhejein.
Q21.2 Hospital ki chhoti table banao: `patient_id`, `umar`, `ward`, bharti ki tareekh (dd/mm/yyyy text), `jaate_waqt_dawai`, `phir_bharti` (label). `pehchano` chalao. Kaunsa jhanda sahi hai?
Q21.3 Order ka label `cancel` banao. `payment`, `shehar`, `chhoot`, `cheezein`, `rakam`, `haal` ka akela AUC nikaalo. Manager ko kya bologe?
Q21.4 `kul_orders` leak kyun hai, number se dikhao: kat ke **baad** ke order un logon ke kitne the jo laute, aur unke jo nahi laute?
Q21.5 Class balance 1.5% haan hai. "Accuracy 98.5% aayi" sun kar kya poochoge?

## 22. Samay ka data: kal, aaj aur Diwali

### Kahani
Dadi ka achar ka dhandha hai. 10 tareekh ko Aman ne register dekha aur ghabra gaya: "Dadi, is mahine bikri 60% gir gayi!" Dadi ne chashma utaara: "beta, mahina abhi 10 din ka hai, pichhla 31 din ka tha." Analyst ki sabse aam aur sabse mehngi galti yahi hai.

### Matlab kya hai
- **Trend** = lambe samay ka rukh.
- **Seasonality** = pakki dohrane wali chaal: har weekend, har October.
- **Noise** = roz ka uchhal-kood, jiska koi khaas matlab nahi.
- **Moving average** = pichhle k din ka average, hilta hua. 7 ya 28 din lo, taaki hafte ke dino ka asar kat jaaye.
- **MoM / YoY** = pichhle mahine se / pichhle saal **usi** mahine se badlaav. Tyohaar wale dhandhe mein YoY zyada imaandaar.
- **Forecast** = aage ka andaza. **Baseline** = sabse seedha andaza ("pichhla hafta jaisa"). Har naya tareeka pehle ise haraaye.
- **Backtest** = purani tareekh par khade ho kar andaza lagao, phir sach se milao. Kai baar.
- **MAE** = average kitna galat.

### Code
**Adhoore mahine ka jaal.** Maan lo aaj 14 August 2026 hai:

```ml
import pandas as pd
from martkit import pahunchi

t = pahunchi()
aaj = pd.Timestamp("2026-08-14")
t = t[t["tareekh"] <= aaj]                       # maan lo aaj 14 August hai
m = t.groupby(t["tareekh"].dt.to_period("M"))["rakam"].sum()
print(m.tail(3).to_string())
print(f"galat: poora July vs adha August = {m.iloc[-1] / m.iloc[-2] - 1:+.0%}")

din = t["tareekh"].dt.day <= aaj.day
b = t[din].groupby(t["tareekh"].dt.to_period("M"))["rakam"].sum()
print(f"sahi : 1-14 July vs 1-14 August = {b.iloc[-1] / b.iloc[-2] - 1:+.0%}")
```

MoM, YoY aur 3 mahine ka average:

```ml
import pandas as pd
from martkit import pahunchi

t = pahunchi()
m = t.groupby(pd.Grouper(key="tareekh", freq="MS"))["rakam"].sum()
d = pd.DataFrame({"bikri": m})
d["MoM%"] = 100 * d["bikri"].pct_change()
d["YoY%"] = 100 * d["bikri"].pct_change(12)
d["pichhle_3_avg"] = d["bikri"].rolling(3).mean()
d.index = d.index.strftime("%Y-%m")
print(d.loc["2026-04":"2026-11"].round(0).astype(int).to_string())
```

Roz ka data aur 28 din ka average:

```ml fig
import matplotlib.pyplot as plt
from martkit import NARANGI, NEELA, SLETI, order_table, saja

roz = order_table().set_index("tareekh")["rakam"].resample("D").sum()
roz = roz.loc["2026-01":"2026-11"]
fig, ax = plt.subplots(figsize=(9, 3.4))
ax.plot(roz.index, roz, color=SLETI, lw=.8)
ax.plot(roz.rolling(28).mean(), color=NEELA, lw=2.5)
ax.axvspan("2026-10-10", "2026-10-31", color=NARANGI, alpha=.15, lw=0)
ax.text(roz.index[-40], 13200, "tyohaar", color=NARANGI, ha="center")
ax.text(roz.index[45], 6900, "28 din ka average", color=NEELA,
        fontweight="bold", ha="center")
ax.set_ylim(0, 14500)
saja(ax, "Roz ki bikri kaanpti hai, average rukh dikhata hai", "",
     "bikri (Rs)")
```

Trend aur hafte ki chaal alag karna (**decomposition**):

```ml
import pandas as pd
from martkit import order_table
from statsmodels.tsa.seasonal import seasonal_decompose

n = order_table().set_index("tareekh")["order_id"].resample("D").count()
n = n.loc["2026-03-01":"2026-09-30"]
s = seasonal_decompose(n, model="additive", period=7)
hafta = s.seasonal.iloc[:7]
hafta.index = hafta.index.day_name().str[:3]
print("average order roz:", round(n.mean(), 1))
print("hafte ki chaal:\n ",
      " ".join(f"{k} {v:+.1f}" for k, v in hafta.items()))
trend = s.trend.dropna()
print("trend: March shuru", round(trend.iloc[0], 1), "| June ant",
      round(trend.loc["2026-06-30"], 1), "| Sep ant",
      round(trend.iloc[-1], 1))
```

**Forecast**, baseline se shuru. 12 alag tareekhon par khade ho kar agle 14 din ke order ka andaza:

```ml
import numpy as np
import pandas as pd
from martkit import order_table
from statsmodels.tsa.holtwinters import ExponentialSmoothing

n = order_table().set_index("tareekh")["order_id"].resample("D").count()
h = 14
tareeke = {
    "kal jaisa": lambda a: np.repeat(a.iloc[-1], h),
    "pichhla hafta": lambda a: np.tile(a.iloc[-7:], 2),
    "28 din average": lambda a: np.repeat(a.iloc[-28:].mean(), h),
    "Holt-Winters": lambda a: ExponentialSmoothing(
        a.astype(float), trend="add", damped_trend=True, seasonal="add",
        seasonal_periods=7).fit().forecast(h).to_numpy()}
galti = {k: [] for k in tareeke}
for kat in pd.date_range("2026-04-01", "2026-09-15", freq="14D"):
    pehle = n[(n.index < kat) & (n.index >= "2026-01-01")]
    sach = n.loc[kat:].iloc[:h].to_numpy()
    for k, f in tareeke.items():
        galti[k].append(np.abs(f(pehle) - sach).mean())
print("average order roz:", round(n.loc["2026-04":"2026-09"].mean(), 1),
      "| jaanch:", len(galti["kal jaisa"]), "baar, har baar 14 din")
for k, v in galti.items():
    print(f"{k:<15} average galti {np.mean(v):.1f} order roz")
```

### Line by line
- Poora July aur aadha August tole to -55%. Wahi 1-14 dono taraf rakha to +11%. Ek hi data, do ulti khabar. Dashboard mein adhoora mahina ya to alag rang mein dikhao ya "ab tak" (**MTD**, month to date) likho.
- April ka YoY +390%: dukaan 2025 mein bilkul nayi thi, isliye base chhota hai. Chhote base ka % shaandaar dikhta hai. Saath mein asli rupaye likho.
- October MoM +48%, November -50%. Dono mein koi jaadu ya aafat nahi: beech mein tyohaar tha. YoY dono mein upar (+69, +40), par har mahine **ghatta hua**. Asli khabar yahi hai: badhne ki raftaar dheemi ho rahi hai. Ispar Chapter 35 mein poori jaanch.
- 28 din wali line pehle 27 din khaali hai, aur asli mod ko **der se** pakadti hai, kyunki purane din bhi usme baithe hain.
- `period=7` bola to usne hafte ki chaal nikaali: Sunday aur Thursday average se 0.8 upar, Friday 1.1 neeche, jab average 9.9 hai. Thursday upar kyun? Shayad sirf shor. Data 7 mahine ka hai, kahani banane se pehle doosre saal mein dekho.
- Trend: March 8.3 se June 11.4, phir Sep ant tak 8.1.
- Forecast: Holt-Winters (trend + hafta wala model) aur seedha 28 din ka average barabar nikle, 2.6 order roz ki galti par. "Kal jaisa" 3.3 par haara. Yahan seedha average lagao: samjhana aasaan, tootne ko kuch nahi. Aur manager ko yeh bhi bolo ki 10 mein 2.6 ki galti badi hai, isliye maal thoda extra rakho.

### Galti mat karna
- Jis din order nahi hua us din ki row data mein hoti hi nahi. `groupby` karoge to woh din gayab, average upar. `resample("D")` ya calendar table se 0 bharo (Q22.3).
- Sundar trend line ko do saal aage kheench dena. 24 mahine ke data se 24 mahine ka andaza hawa hai.
- Y-axis kaat kar 2% ke girne ko khaai bana dena (Chapter 28).

**Interview mein:** "Is hafte ki bikri 20% giri, kya karoge?" Pehle teen sawaal: hafta poora hai? data poora aaya hai (kal ki file)? pichhle saal is hafte kya hua tha, tyohaar khiska to nahi? Diwali aur Eid har saal alag tareekh par aate hain, isliye YoY bhi khisak jaata hai.

### Yaad rakho
Barabar lambe samay ko tolo. Pehle baseline, phir model. Tyohaar ko YoY se samjho.

### Practice
Q22.1 Quarter ki bikri, QoQ aur YoY nikaalo. Q4 2026 ke baare mein ek line likho jo sach ho aur daraaye nahi.
Q22.2 Moving average ka ghera 7 rakhoge ya 10, jab weekend par bikri zyada hoti hai? Kyun?
Q22.3 1 May ko 10 order, 4 May ko 12, beech mein kuch nahi. `mean()` 11 deta hai. Sahi average nikaalo.
Q22.4 Alarm banao: jis din order pichhle 28 din ke average se 3 std door ho. March se September 2026 par chalao. Aaj ka din average mein kyun nahi lena?
Q22.5 Tyohaar wale hafte 500 order, agle hafte 300, uske pehle wale aam hafte 290. "40% gir gaye" ko sahi karke likho.

## 23. Farak asli hai ya ittefaq: sikka aur A/B test

### Kahani
Gully cricket mein Kabir ne naya balla liya aur teen match mein 40, 55, 48 banaye. "Balla jaadui hai!" Zoya boli: "purane balle se bhi tu kabhi 50 banata tha." Kitne match ke baad maanein ki balle ka hi kamaal hai? Statistics isi sawaal ka jawab deti hai: jo farak dikha, woh **ittefaq** se bhi aa sakta tha kya?

### Matlab kya hai
- **Sample** = jitna dekha. **Population** = poora sach.
- **95% confidence interval (CI)** = aisa ghera jo is tareeke se baar-baar banao to 100 mein lagbhag 95 baar sach ko pakde. Manager ko p-value se pehle CI do: "farak 0.4 se 2.9 point ke beech".
- **Null hypothesis** = "koi farak nahi hai". Hum isi ko shak ki nazar se dekhte hain.
- **p-value** = agar sach mein koi farak **na** hota, to itna ya isse bada farak ittefaq se kitni baar dikhta. Chhota p = "ittefaq mushkil lagta hai". Yeh **nahi** hai: "naya version behtar hone ka chance".
- **t-test** = do group ke **average** ka farak. **Chi-square** = do category ke rishte ki jaanch. **Proportion z-test** = do **%** ka farak.
- **A/B test** = logon ko sikka uchhaal kar do hisson mein baanto, ek cheez badlo, naapo. Sikke ki wajah se baaki sab barabar, isliye yahan "wajah" bol sakte ho.
- **Sample size** = kitne log chahiye. **Power** (aksar 80%) = asli farak ho to use pakadne ka chance. **MDE** = sabse chhota farak jo tumhare kaam ka hai.
- **Practical vs statistical** = asli hona alag, kaam ka hona alag.

| Naapna | Test |
|---|---|
| order karne walon ka % (A vs B) | proportion z-test |
| average rakam (do group) | t-test (Welch: `equal_var=False`) |
| payment aur haal ka rishta | chi-square |
| median, ya ajeeb data | bootstrap |

### Code
CI ko samajhna. Humein poora sach pata hai, to jaanch sakte hain:

```ml
import numpy as np
from martkit import order_table
from scipy import stats

r = order_table()["rakam"].to_numpy()
print(f"poora sach: mean Rs {r.mean():.0f}")
rng = np.random.default_rng(3)
for n in (50, 200, 800, 3200):
    s = rng.choice(r, n, replace=False)
    a, b = stats.t.interval(.95, n - 1, s.mean(), stats.sem(s))
    print(f"{n:>4} order dekhe: mean {s.mean():.0f}, 95% CI "
          f"{a:.0f} se {b:.0f}")

s = rng.choice(r, 200, replace=False)              # bootstrap: median ka CI
m = np.median(rng.choice(s, (5000, 200)), axis=1)
print("median ka CI (bootstrap):", np.percentile(m, [2.5, 97.5]).round(0))

andar = 0
for _ in range(1000):
    s = rng.choice(r, 200, replace=False)
    a, b = stats.t.interval(.95, 199, s.mean(), stats.sem(s))
    andar += a <= r.mean() <= b
print("1000 CI mein se sach andar:", andar)
```

**A/B test** ka chhota auzaar:

```ml file=ab.py
import numpy as np
from statsmodels.stats.proportion import (confint_proportions_2indep,
                                          proportions_ztest)

def ab(haan_a, n_a, haan_b, n_b):
    """B - A: farak, uska 95% CI, p-value."""
    p = proportions_ztest([haan_b, haan_a], [n_b, n_a])[1]
    lo, hi = confint_proportions_2indep(haan_b, n_b, haan_a, n_a)
    f = haan_b / n_b - haan_a / n_a
    print(f"A {haan_a / n_a:.2%}  B {haan_b / n_b:.2%}  farak "
          f"{100 * f:+.2f} point  CI {100 * lo:+.2f} se {100 * hi:+.2f}"
          f"  p={p:.3f}")
```

Free delivery ka banner (nakli test, 10 hazaar log):

```ml
from ab import ab
from scipy import stats

print("bantwara theek? p =",
      round(stats.chisquare([5021, 4979]).pvalue, 2))
print("order kiya:")
ab(502, 5021, 580, 4979)
print("order mein se cancel (guardrail):")
ab(30, 502, 36, 580)
```

Riya Mart ke data par **t-test** aur **chi-square**:

```ml
import pandas as pd
from martkit import order_table
from riyamart import saaf
from scipy import stats

o = order_table()
okt = o["tareekh"].dt.month == 10
a, b = o.loc[okt, "rakam"], o.loc[~okt, "rakam"]
t = stats.ttest_ind(a, b, equal_var=False)
ci = t.confidence_interval()
print(f"October {a.mean():.0f}, baaki {b.mean():.0f}, farak CI "
      f"{ci.low:.0f} se {ci.high:.0f}, p={t.pvalue:.1g}")

wk = o["tareekh"].dt.day_of_week >= 5
t = stats.ttest_ind(o.loc[wk, "rakam"], o.loc[~wk, "rakam"],
                    equal_var=False)
ci = t.confidence_interval()
print(f"weekend vs baaki: farak CI {ci.low:.0f} se {ci.high:.0f}, "
      f"p={t.pvalue:.2f}")

d = saaf()["orders"]
x = pd.crosstab(d["payment"], d["haal"])
c = stats.chi2_contingency(x)
print("\n", x.to_string(), sep="")
print("kuch farak na hota to:", c.expected_freq[0].round(0), "(COD)")
print(f"chi-square p={c.pvalue:.2f}")
```

**Test se pehle** ka sawaal, kitne log:

```ml
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

base = 0.10
print("abhi 10% log order karte hain. Ek taraf kitne log chahiye?")
for point in (0.5, 1, 2, 5):
    e = proportion_effectsize(base + point / 100, base)
    n = NormalIndPower().solve_power(e, alpha=.05, power=.8)
    print(f"  {point:>3} point ka farak pakadna: {n:>7,.0f}")
```

**Roz jhaankna.** 1000 test jahan A aur B bilkul same hain:

```ml
import numpy as np
from scipy import stats

rng = np.random.default_rng(0)
dhokha_ek, dhokha_roz = 0, 0
for _ in range(1000):                         # A aur B bilkul same hain
    a = rng.binomial(500, .1, 14).cumsum()    # 14 din, roz 500 log
    b = rng.binomial(500, .1, 14).cumsum()
    n = 500 * np.arange(1, 15)
    p = (a + b) / (2 * n)
    z = (b - a) / n / np.sqrt(2 * p * (1 - p) / n)
    pval = 2 * stats.norm.sf(abs(z))
    dhokha_ek += pval[-1] < .05
    dhokha_roz += (pval < .05).any()
print(f"14 din baad ek baar dekha : {dhokha_ek / 10:.0f}% jhoothi jeet")
print(f"roz dekha, p<0.05 par ruke: {dhokha_roz / 10:.0f}% jhoothi jeet")
```

Asli aur kaam ka, dono:

```ml fig
import matplotlib.pyplot as plt
from martkit import HARA, NARANGI, SLETI, saja
from statsmodels.stats.proportion import confint_proportions_2indep

test = [("Naya button\n(2,000 log har taraf)", 200, 224, 2000, SLETI),
        ("Font badla\n(5 lakh log)", 50000, 50900, 500000, NARANGI),
        ("Free delivery\n(20,000 log)", 2000, 2420, 20000, HARA)]
fig, ax = plt.subplots(figsize=(7.5, 3.2))
for i, (naam, a, b, n, c) in enumerate(test):
    lo, hi = confint_proportions_2indep(b, n, a, n)
    ax.plot([100 * lo, 100 * hi], [i, i], color=c, lw=5)
    ax.plot(100 * (b - a) / n, i, "o", color="black")
ax.axvline(0, color="black", lw=1)
ax.axvline(1, color="black", ls="--", lw=1)
ax.text(1.03, 2.42, "itna ho to kharcha nikle")
ax.set_yticks(range(3), [t[0] for t in test])
ax.set_ylim(-.5, 2.7)
saja(ax, "Sirf free delivery ka farak asli bhi hai, kaam ka bhi",
     "B - A, order karne walon mein farak (point)")
```

### Line by line
- Data 4 guna to CI ka ghera lagbhag aadha: 200 par 482-603, 800 par 524-589. 50 order dekh kar 646 bolna aur bas number de dena, yahi galti hai: ghera 508 se 785 tha.
- 1000 mein 948 baar CI ne sach pakda. Yahi 95% ka matlab hai.
- **Bootstrap** = apne hi sample se dobara-dobara uthao aur har baar median nikaalo. Median jaise number ke liye seedha formula nahi hota, wahan yeh kaam aata hai.
- Test se pehle **bantwara jaancho** (sample ratio mismatch): 5021 aur 4979, p 0.67, theek. Yeh p bahut chhota aata to test ka code toota hua hai, result mat dekho.
- Banner: +1.65 point, CI +0.43 se +2.87. Zero andar nahi, to farak asli lagta hai. Par yeh 0.43 bhi ho sakta hai. Kharcha tab bhi niklega?
- **Guardrail** cancel: farak +0.23, CI -2.73 se +3.10. Iska matlab "cancel nahi badha" **nahi** hai. Matlab hai "is data se pata nahi chalta". Ghera itna chauda hai.
- October ka order Rs 164 se 271 bada, ittefaq nahi. Par October mein tyohaar **aur** alag saaman dono the. Yeh sikka uchhaal wala test nahi, isliye "mahine ne kiya" nahi bol sakte.
- Weekend: CI -26 se 33, p 0.82. Rakam ka farak dikhta nahi. Chapter 20 ka andaza theek tha.
- COD par log aksar bolte hain "cancel zyada". Chi-square p 0.21: is data mein payment aur `haal` ka rishta dikha nahi. Nakli data hai, isliye asli company mein yeh khud jaanchna.
- Chhota farak pakadna mehnga: 5 point ke liye 680 log, 0.5 point ke liye 57,756. Farak aadha karo to log lagbhag chaar guna.
- Roz dekh kar "p < 0.05, ruk jaao" kiya to 23% baar jhoothi jeet, jabki farak tha hi nahi. Ek baar ant mein dekha to 4%. Isliye kitne din chalega, **pehle likho**.
- Aakhri chart: font wala farak asli hai (5 lakh log), par 0.18 point ka, kharcha nahi nikalta. Naye button ka ghera zero ke dono taraf: aur log chahiye. Free delivery ka poora ghera kaam ki had ke daayein.

### Galti mat karna
- p = 0.06 ko "koi farak nahi" bolna. Sahi: "saboot kam hai, ghera yeh raha".
- 20 metric dekhna aur jo jeeta use title bana dena. 20 mein ek baar jeet ittefaq hai (Q23.3). Ek **mukhya metric** pehle tay karo.
- Test do din chala kar band karna. Kam se kam poore hafte, taaki weekend bhi aaye.
- Naya group khud chunna ("Pune ko naya, Delhi ko purana"). Sikka zaroori hai.

**Interview mein:** "p-value samjhao, 10 saal ke bachche ko." Jawab: "Maan lo sikka bilkul seedha hai. Tab bhi 10 mein 9 baar head aa sakta hai, par bahut kam. p-value batati hai kitna kam. Bahut kam ho to hum sikke par shak karte hain."

### Yaad rakho
Farak ke saath ghera do. Log aur din pehle tay karo. Asli hai? Kaam ka hai? Dono poocho.

### Practice
Q23.1 A: 2000 mein 120 order. B: 2000 mein 150. Farak, CI, p nikaalo. Manager ko do line likho.
Q23.2 Abhi 4% log kharidte hain, 5% chahiye. Roz 1200 log aate hain (dono taraf mila kar). Test kitne din chalega?
Q23.3 20 metric par do bilkul same group tolo. Kitni jhoothi jeet mili? Ilaaj ka naam batao.
Q23.4 Dost bola: "p = 0.03, matlab 97% chance hai ki B behtar hai." Theek karo.
Q23.5 Jaipur aur Pune ke order ki **median** rakam ka farak aur uska CI bootstrap se nikaalo.

## 24. Regression se samjhao: kaunsi cheez kitna kheenchti hai

### Kahani
Papa auto ka bill samjha rahe the: "Rs 30 baithne ke, phir har kilometer 15." Yaani bill = 30 + 15 x km. Regression ulta kaam karta hai: use 100 bill aur kilometer do, woh khud 30 aur 15 dhoondh nikaalta hai. Aur raat, baarish, saamaan ka charge bhi alag-alag bata deta hai. Analyst iska use **andaza** se zyada **samjhaane** ke liye karta hai.

### Matlab kya hai
- **Linear regression**: `y = b0 + b1*x1 + b2*x2 ...`. Aisi line jo galtiyon ke square ka jod sabse kam kare.
- **Coefficient** = baaki sab same rakh kar, x ek badhe to y **average** kitna badle. "Baaki sab same" sabse keemti hissa hai.
- **Simple** = ek x. **Multiple** = kai x saath.
- **R2** = y ke phailaav ka kitna hissa model ne samjhaya, 0 se 1.
- **Residual** = asli - andaza.
- **Dummy** = category ko 0/1 mein badalna. Ek category "base" banti hai, baaki uske mukable.
- **Logistic regression** = jab jawab haan/na ho. Coefficient `exp` karke **odds ratio** banta hai: 1 se upar = chance badhta hai.
- **Multicollinearity** = do x lagbhag ek hi baat bolte hain. Coefficient dono mein bant kar bekaar ho jaata hai. **VIF** se naapo, 5-10 se upar to socho.

Maanyataayein (assumptions), seedhi bhasha mein: rishta lagbhag seedhi line ho; rows ek doosre par na tiki hon (ek grahak ke 50 order?); galti har jagah barabar phaili ho; koi ek point line ko akela na kheenche.

### Code
Ek x:

```ml
import statsmodels.formula.api as smf
from martkit import order_table

o = order_table()
m = smf.ols("rakam ~ cheezein", o).fit()
print(m.params.round(1).to_string())
print("R2:", round(m.rsquared, 2))
print("5 cheezon wala order, andaza: Rs",
      round(m.params @ [1, 5]))
```

Kai x. `C(shehar)` category ko 0/1 mein badalta hai:

```ml
import statsmodels.formula.api as smf
from martkit import order_table

o = order_table()
o["october"] = (o["tareekh"].dt.month == 10).astype(int)
m = smf.ols("rakam ~ cheezein + chhoot + october + C(shehar)", o).fit(
    cov_type="HC3")
t = m.conf_int().set_axis(["ci_se", "ci_tak"], axis=1)
t.insert(0, "coef", m.params)
t["p"] = m.pvalues.round(3)
print(t.round(3).to_string())
print("R2:", round(m.rsquared, 2))
```

**Confounder pakadna.** Nakli data, jahan asli jawab humne khud daala:

```ml
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

r = np.random.default_rng(4)                   # nakli: 3 saal ke hafte
n = 156
tyohaar = r.choice([0, 1], n, p=[.75, .25])
ad = 20 + 30 * tyohaar + r.normal(0, 5, n)    # tyohaar par ad bhi zyada
bikri = 200 + 0.5 * ad + 90 * tyohaar + r.normal(0, 12, n)
d = pd.DataFrame({"ad": ad, "tyohaar": tyohaar, "bikri": bikri})
for f in ("bikri ~ ad", "bikri ~ ad + tyohaar"):
    m = smf.ols(f, d).fit()
    lo, hi = m.conf_int().loc["ad"]
    print(f"{f:<21} ad ka coef {m.params['ad']:.2f} "
          f"(CI {lo:.2f} se {hi:.2f}), R2 {m.rsquared:.2f}")
print("asli asar jo humne daala tha: 0.50")
```

**Residual** dekhna:

```ml fig
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
from martkit import NARANGI, NEELA, order_table, saja

o = order_table()
m = smf.ols("rakam ~ cheezein", o).fit()
fig, ax = plt.subplots(figsize=(7, 3.4))
ax.scatter(m.fittedvalues, m.resid, s=5, alpha=.25, color=NEELA)
ax.axhline(0, color=NARANGI, lw=2)
saja(ax, "Galti bade orders par phail jaati hai", "andaza (Rs)",
     "asli - andaza (Rs)")
```

**Logistic**: kaun 60 din mein lautega?

```ml
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from riyamart import bikri

t = bikri()
t = t[t["haal"] == "pahuncha"]
kat = pd.Timestamp("2026-07-01")
p, a = t[t["tareekh"] < kat], t[t["tareekh"].between(kat, "2026-08-29")]
g = p.groupby("grahak_id").agg(orders=("order_id", "nunique"),
                               aakhri=("tareekh", "max"))
g["shaant_hafte"] = (kat - g["aakhri"]).dt.days / 7
g["wapas"] = g.index.isin(a["grahak_id"]).astype(int)
m = smf.logit("wapas ~ orders + shaant_hafte", g).fit(disp=0)
print(pd.DataFrame({"coef": m.params, "odds_ratio": np.exp(m.params),
                    "p": m.pvalues}).round(3).to_string())
log = pd.DataFrame({"orders": [1, 5, 15, 15],
                    "shaant_hafte": [20, 4, 1, 12]})
log["chance"] = m.predict(log).round(2)
print("\n", log.to_string(index=False), sep="")
```

### Line by line
- Har extra cheez par bill average Rs 121 badhta hai. `Intercept` -1.7 ka koi matlab nahi: 0 cheezon wala order hota hi nahi.
- R2 0.4: rakam ka 40% phailaav sirf ginti se samajh aa gaya. Baaki "kaunsa saaman" hai (chips ya chawal).
- Multiple mein padhna seekho: "**baaki sab same** ho to October ka order Rs 263 bada (221 se 304)". Shehar ke saare ghere zero ke dono taraf: sheher ka farak nahi dikhta. Delhi table mein nahi hai, kyunki woh base hai.
- `chhoot` -4.99: har 1 point chhoot par bill Rs 5 kam. Bill 500 ke aas-paas ho to 1% khud Rs 5 hai. Yaani chhoot ne order **bada nahi kiya**, sirf bill kaata. Yeh analyst ki kaam ki khoj hai, par saboot nahi: chhoot kise mili, yeh pehle se tay tha kya? A/B test maango.
- Ad wala data: akele ad ka coef 3.32, yaani "Re 1 lagao, Rs 3.32 kamao!" Tyohaar ko saath rakha to 0.69, ghera 0.30 se 1.08. Asli 0.50 is ghere mein hai, pehle wale mein nahi tha. Pehla R2 bhi 0.86 tha, dekhne mein shaandaar. **R2 bada hona sach hone ka saboot nahi.**
- Residual chart: baayein galti chhoti, daayein bahut badi. Barabar phaili honi chahiye thi. Isliye humne `cov_type="HC3"` lagaya: coefficient wahi rehta hai, par CI is phailaav ko maan kar banta hai.
- Logistic: har extra purane order par lautne ke odds 1.068 guna. Har shaant hafte par 0.963 guna, yaani ghatte hain. Odds chance nahi hai, isliye manager ko neeche wali table do: 1 order aur 20 hafte shaant = 38%, 15 order aur 1 hafta = 76%.

### Galti mat karna
- "x badhega to y badhega" likhna, jab data sirf dekha gaya hai (observational). Likho: "x zyada wale orders mein y zyada **dikha**". Wajah ke liye A/B test, ya kam se kam confounder ki list.
- Data ke bahar jaana. 12 cheezon tak ka data hai, 100 cheezon ka bill mat batao.
- Do coefficient ka size seedha tolna, jab ek "cheezein" mein hai aur doosra "%" mein.

**Interview mein:** "R2 kya hai? 0.3 kharab hai?" Jawab: sawaal par tika hai. Insaan ke bartaav mein 0.3 kaafi hota hai agar coefficient bharose ka ho. Machine ke sensor mein 0.9 bhi kam ho sakta hai. Aur zyada columns daalne se R2 kabhi ghatta nahi, isliye **adjusted R2** ya naye data par jaanch dekho.

### Yaad rakho
Coefficient = baaki sab same rakh kar kitna farak. Ghera saath do. Regression rishta batata hai, wajah nahi.

### Practice
Q24.1 `tankhwah = 18000 + 2500 * saal_anubhav`. 4 saal wale ki tankhwah? Kya 40 saal wale ke liye lagaoge?
Q24.2 `munafa` ko `rakam` aur `chhoot` se samjhao. Chhoot ke coefficient ko ek jumle mein likho.
Q24.3 `cheezein`, `chhoot`, `rakam`, `munafa` ka VIF nikaalo. Kaunse do ek saath nahi rakhne chahiye?
Q24.4 `np.log(rakam)` par `cheezein` aur October ka regression karo. Coefficient ko % mein kaise padhoge?
Q24.5 "Jo grahak app ka notification on rakhte hain woh dugna kharch karte hain. Sabka on kar do." Kya gadbad hai? Kaise jaanchoge?

## Revision Test 5

R5.1 Naye column `delivery_minute` ka univariate EDA: kaunse 4 number, kaunsa chart, kaunse 2 shak?
R5.2 Pearson 0.05 aaya. Kya rishta nahi hai? Do cheezein jo tum ab dekhoge.
R5.3 Email A: 4000 mein 200 click. Email B: 4000 mein 260. p aur CI nikaalo, faisla likho.
R5.4 "Cancel hoga ya nahi" ke liye in mein se kaunse feature leak hain: `payment`, `refund_ki_rakam`, `order_ka_ghanta`, `delivery_boy_ki_rating_is_order_par`, `grahak_ke_purane_cancel`?
R5.5 Aaj 9 December hai. December ki bikri November se 70% kam dikh rahi hai. Teen kadam likho.
R5.6 2026 ke liye category ka rakam, munafa aur margin % nikaalo. Kaunsi category sabse zyada bechi, kaunsi sabse achhi kamai deti hai?
R5.7 Regression mein ad ka coefficient 3.32 se 0.69 ho gaya jab tyohaar joda. Manager ko 3 line mein samjhao.
R5.8 Test ka p 0.001 hai aur farak 0.02 point ka. Launch karein?

## Project 5: Doosra order kaun karta hai

**Goal:** Riya Mart ki manager boli: "Log ek baar kharid kar gayab ho jaate hain. Kaun?" Pehle order ki jaankari se pata karo ki 60 din mein **doosra order** kaun karta hai. Label tum banaoge, feature tum chunoge, aur jo ishaara bharose layak hai sirf wahi likhoge.

**Kaise dikhega:**

```text
kul ... grahak, ... hataye (60 din pure nahi)
doosra order 60 din mein: ...%
zariya  (p=...)
   Dost       n=...   ...%  CI ...% se ...%
   ...
Khoj: ...
Shayad: ...
Nahi mila: ...
Agla kadam: ...
```

**Niyam:**

- Ek row = ek grahak. Feature sirf pehle order ke waqt tak ki jaankari.
- Bikri = sirf pahuncha hua order.
- Data 31 October 2026 tak ka maano. Jin grahakon ko 60 din pure nahi mile unhe hatao, aur ginti batao.
- `pehchano` chalao aur likho ki uska kaunsa andaza galat tha.
- Har group ke saath n aur 95% CI. Kitne test kiye, yeh bhi likho.
- Ant mein: 1 pakki baat, 1 shayad, 1 "nahi mila", 1 agla kadam.

**Steps:**

1. `order_table()` ko samay se lagao, har grahak ka pehla aur agla order nikaalo.
2. Label `doosra` banao, adhoore grahak hatao.
3. Judne se pehle order tak ke din (`intezaar`) jaise 2 naye feature banao.
4. `pehchano`, group rate, chi-square chalao.
5. Ek chart, jiska title hi khoj ho.
6. 6 line ki report likho.

**Extra challenge:** Label 60 ki jagah 30 aur 90 din karke dobara chalao. Kya wahi khoj bachti hai? Jo khoj ek setting badalne se gir jaaye use report se hatao.
