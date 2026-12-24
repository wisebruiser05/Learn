# Part 4: Data ki taiyaari

## 16. Data kahan se aata hai: khichdi ka saamaan

### Kahani
Riya ko khichdi banani hai. Chawal ghar ke dabbe se, daal kirane se, sabzi mandi se, aur ghee padosi se. Har cheez alag jagah se, alag haalat mein. Daal mein kankad ho sakta hai, sabzi baasi ho sakti hai. Achhi cook pehle saamaan dekhti hai, phir pakaati hai. ML mein data bhi aise hi aata hai: kai jagah se, thoda ganda.

### Matlab kya hai

| Kahan se | Kaisa hota hai | Kya dhyan |
|---|---|---|
| **CSV / Excel** | kisi ne bheja | type bigadte hain, purana ho sakta hai |
| **Database** | app ka asli data | sirf padhne ka access, live database par bhaari query nahi |
| **API** | doosri service, JSON | page-page karke, limit, retry |
| **Logs** | har ghatna ki line | bahut bada, bekaar lines |
| **Website se uthana** (scraping) | HTML | niyam aur ijaazat pehle dekho |

- **Label** = sahi jawab. Kahin bana-banaya milta hai (order wapas hua ya nahi), kahin insaan lagata hai.
- **Annotation** = insaan ka label lagana. Iske liye likhe hue niyam (guideline) chahiye.
- **Agreement** = do log ek hi cheez par kitna sehmat. **Cohen's kappa** isme se ittefaq ko hata kar naapta hai: 1 = poori sehmati, 0 = jitni kismat se hoti.
- **Sampling** = sab mein se kuch chunna. **Random** = sabko barabar mauka. **Stratified** = har group se uske hisse jitna.
- **Bias** = data asli duniya jaisa nahi hai.
  - **Selection bias**: sirf app wale log, baaki chhoot gaye.
  - **Survivorship bias**: sirf wahi dikh rahe jo bache. Band ho chuki dukaanein list mein hain hi nahi.
  - **Label bias**: label lagane wale ki apni soch.
- **Consent** = logon ki ijaazat. Data jis kaam ke liye liya, usi mein lagao. Kam lo, naam-phone hatao, aur jab kaam khatam ho mitao. Kanoon ki baat Chapter 73.
- **Data dictionary** = har column ka matlab, unit, kahan se aaya, kab pata chalta hai.
- **Schema** = har column ka type aur sahi had. **Validation** = naya data schema par jaanchna, pakaane se pehle.

### Code
Ek hi kaam ke liye teen jagah se data. Database SQLite hai, API ka jawab yahan nakli JSON hai:

```ml
import json
import re
import sqlite3
import pandas as pd

# 1. database: jod-ghatana wahin karwao, kam data mangao
db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE orders (id INT, cust INT, rupaye INT, status TEXT);
INSERT INTO orders VALUES (1,7,250,'done'),(2,7,90,'cancel'),
                          (3,8,400,'done'),(4,9,120,'done');""")
orders = pd.read_sql("""SELECT cust, COUNT(*) AS order_ginti,
    SUM(rupaye) AS kul FROM orders WHERE status = ? GROUP BY cust""",
    db, params=("done",))

# 2. API: JSON ke andar JSON
jawab = json.loads("""{"next": null, "items": [
  {"id": 7, "pata": {"sheher": "Delhi", "pin": "011045"}},
  {"id": 8, "pata": {"sheher": "Pune"}}]}""")
cust = pd.json_normalize(jawab["items"]).rename(
    columns={"id": "cust", "pata.sheher": "sheher", "pata.pin": "pin"})

# 3. log: regex se kaam ki cheez
log = """2026-01-03T10:00:01 INFO cust=7 page=/chai ms=120
2026-01-03T10:00:04 INFO cust=8 page=/home ms=95
toota hua line
2026-01-03T10:00:09 ERROR cust=7 page=/pay ms=3000"""
rows = [m.groupdict() for m in re.finditer(
    r"^\S+ (?P<level>\w+) cust=(?P<cust>\d+) .*ms=(?P<ms>\d+)", log, re.M)]
logs = pd.DataFrame(rows).astype({"cust": int, "ms": int})
print(f"log: {len(logs)} line padhi, {len(log.splitlines())} mein se")

sab = (orders.merge(cust, on="cust", how="left")
       .merge(logs.groupby("cust", as_index=False).ms.max(), how="left"))
print(sab)
```

**Label par sehmati.** Do log 100 mail par spam ka label lagate hain:

```ml
import numpy as np
from sklearn.metrics import cohen_kappa_score

def kappa(a, b):
    sehmat = np.mean(a == b)
    ittefaq = sum(np.mean(a == k) * np.mean(b == k) for k in (0, 1))
    return (sehmat - ittefaq) / (1 - ittefaq)

riya = np.array([1] * 10 + [0] * 90)
aman = riya.copy(); aman[[0, 1, 2, 20, 21]] = 1 - aman[[0, 1, 2, 20, 21]]
sust = np.zeros(100, dtype=int)              # sab par "spam nahi" laga diya
for naam, x in [("aman", aman), ("sust", sust)]:
    print(f"{naam}: sehmat {np.mean(riya == x):.0%}, kappa "
          f"{kappa(riya, x):.2f}, sklearn {cohen_kappa_score(riya, x):.2f}")
```

**Sample ka jhukaav:**

```ml
import numpy as np
import pandas as pd

rng = np.random.default_rng(0)
log = pd.DataFrame({"gaon": rng.random(20_000) < 0.4})
log["app"] = rng.random(20_000) < np.where(log.gaon, 0.1, 0.7)
log["kharch"] = np.where(log.gaon, 300, 900) + rng.normal(0, 100, 20_000)

print("asli average       :", log.kharch.mean().round())
print("random 500         :", log.sample(500, random_state=1).kharch
      .mean().round())
print("sirf app wale 500  :", log[log.app].sample(500, random_state=1)
      .kharch.mean().round())
print("sirf app wale saare:", log[log.app].kharch.mean().round())
s = log.groupby("gaon").sample(frac=0.025, random_state=1)
print("stratified         :", s.kharch.mean().round(), f"({len(s)} log)")
```

**Schema ki jaanch**, model se pehle darwaze par:

```ml
import pandas as pd

SCHEMA = {   # data dictionary aur jaanch ek hi jagah
    "umar":   dict(type="number", had=(0, 110), khaali=0.05,
                   matlab="saal, form se, signup par pata"),
    "sheher": dict(type="str", values={"Delhi", "Pune", "Agra"}, khaali=0,
                   matlab="delivery ka sheher"),
}

def jaancho(d, schema):
    gadbad = [f"column gayab: {c}" for c in schema if c not in d]
    for c, r in schema.items():
        if c not in d:
            continue
        s, bhare = d[c], d[c].dropna()
        if s.isna().mean() > r["khaali"]:
            gadbad.append(f"{c}: khaali {s.isna().mean():.0%}")
        if r["type"] == "number" and not pd.api.types.is_numeric_dtype(s):
            gadbad.append(f"{c}: number nahi, {s.dtype} hai")
        elif "had" in r and (n := (~bhare.between(*r["had"])).sum()):
            gadbad.append(f"{c}: {n} value had {r['had']} se bahar")
        if "values" in r and (naye := set(bhare) - r["values"]):
            gadbad.append(f"{c}: anjaan value {sorted(naye)}")
    return gadbad

achha = pd.DataFrame({"umar": [12, 40], "sheher": ["Delhi", "Pune"]})
kharab = pd.DataFrame({"umar": [12, 400, None],
                       "sheher": ["Delhi", "pune", "Agra"]})
print("achha :", jaancho(achha, SCHEMA))
for g in jaancho(kharab, SCHEMA):
    print("kharab:", g)
```

### Line by line
- SQL mein `?` se value di, string jod kar nahi. Aur `GROUP BY` database ne kiya, isliye 3 hi row aayi.
- `json_normalize` andar ke JSON ko `pata.sheher` jaise column bana deta hai. Grahak 8 ka pin gayab tha aur grahak 9 API mein tha hi nahi: dono `NaN`. Asli API page-page mein deti hai: `next` khaali hone tak maangte raho.
- Log mein 4 mein se 3 line padhi gayi. Yeh ginti hamesha chhaapo. Kal format badla aur 0 line padhi to pata chalna chahiye.
- Sust insaan ne bina dekhe sab par "nahi" laga diya, phir bhi 90% sehmat. Kappa 0 ne pol khol di. Kappa kam ho to pehle guideline sudharo, logon ko mat daanto.
- Random 500 log bhi asli average ke kareeb aa gaye. "Sirf app wale" **saare** le kar bhi bahut galat. Zyada data bias ko theek nahi karta.
- Schema mein matlab bhi likha hai: yahi data dictionary hai. `pune` aur `Pune` ka farak wahin pakda gaya. Bade project mein yahi kaam **Pandera** ya **Great Expectations** jaisi library karti hai. Idea same hai.

### Galti mat karna
Data milte hi model banana. Pehle data ke maalik se yeh poocho: yeh column **kab** bharta hai? Khaali ka matlab kya hai? Kaunse log isme nahi hain? Kis din se tareeka badla? Aadhe ghante ki yeh baat aksar do hafte bachati hai. Aur niji data (naam, phone, bimari) laptop par CSV mein mat ghumao.

### Yaad rakho
Saamaan dekho, phir pakao. Data kiska hai, kab bana, kaun chhoot gaya: teen sawaal hamesha.

### Practice
Q16.1 Yeh bias kaunsa hai: (a) gym ke andar logon se poocha "exercise pasand hai?", (b) sirf 100 saal purani companies dekh kar "safal hone ke 5 niyam", (c) purane manager ke faislon se hiring model.
Q16.2 `jaancho` mein `unique=True` ka niyam jodo, jo dohrayi hui value pakde.
Q16.3 3 log 6 photos par label lagate hain. Majority vote se label banao, aur jahan teeno alag hon use "dobara dekho" bolo.
Q16.4 "Riya ko 'theek-thaak' review positive laga, Aman ko negative." Guideline mein kaunsi do lines likhoge?
Q16.5 Apne kisi project ke 5 columns ka data dictionary banao: matlab, unit, kahan se, kab pata chalta hai, khaali ka matlab.

## 17. EDA: class mein naya bachcha aaya

### Kahani
Class mein naya bachcha aaya, Kabir. Tum pehle din hi use team ka captain nahi bana dete. Pehle naam poochte ho, kahan se aaya, kya khelta hai, kis baat par chidta hai. Do din mein pata chal jaata hai. Data ke saath bhi pehle dosti karo. Is dosti ka naam **EDA** hai: Exploratory Data Analysis.

### Matlab kya hai
EDA ke 7 sawaal, isi kram mein:

1. **Shape**: kitni rows, kitne columns? Ek row matlab **kya**? (ek ghar? ek ghar ka ek mahina?)
2. **Types**: number, category, tareekh, ID? Kaunsa galat type mein hai?
3. **Gandagi**: khaali, dohraav, namumkin value.
4. **Target**: kaisa phaila hai? Classification ho to kitne percent kaunsa?
5. **Distribution**: har feature ka histogram. Tedha? Do pahaad?
6. **Relation**: feature aur target saath kaise chalte hain?
7. **Shak**: koi feature zaroorat se zyada achha to nahi? Samay ke saath kuch badla?

Do shabd: **univariate** = ek column akela. **Bivariate** = do column saath.

Ek zaroori niyam: test set alag karne ke **baad**, EDA sirf train par karo. Test dekh kar feature banaoge to imtihaan ka paper dekh liya.

### Code
Data banaya hua hai: sheher ke kiraye ke ghar, jaan-boojh kar kuch gadbad ke saath.

```ml file=ghar.py
import numpy as np
import pandas as pd

def ghar_banao(n=1200, seed=0):
    rng = np.random.default_rng(seed)
    d = pd.DataFrame({
        "id": np.arange(n),
        "size": rng.lognormal(6.6, 0.4, n).round(),
        "kamre": rng.integers(1, 5, n),
        "ilaaka": rng.choice(["center", "purana", "naya"], n, p=[.2, .3, .5]),
        "metro_km": rng.exponential(3, n).round(1),
        "mahina": rng.integers(1, 13, n)})
    base = {"center": 9000, "purana": 0, "naya": 3000}
    d["kiraya"] = (4000 + 14 * d["size"] + 1500 * d.kamre
                   + d.ilaaka.map(base) - 500 * d.metro_km.clip(upper=8)
                   + rng.normal(0, 2500, n)).clip(lower=2000).round(-2)
    d["broker_fees"] = (d.kiraya * 0.5 + rng.normal(0, 200, n)).round()
    d.loc[rng.random(n) < 0.12, "metro_km"] = np.nan
    d.loc[rng.choice(n, 6, replace=False), "size"] = 1
    return pd.concat([d, d.sample(15, random_state=1)], ignore_index=True)
```

**Pehli nazar**, ek hi function mein jo har project mein le jaao. Shape, type aur dohraav poore data par dekhna theek hai. Target se rishta sirf train par dekhenge:

```ml
import pandas as pd
from ghar import ghar_banao

def nazar(d):
    num = d.select_dtypes("number")
    t = pd.DataFrame({"dtype": d.dtypes.astype("str"),
                      "khaali%": (100 * d.isna().mean()).round(1),
                      "alag": d.nunique(),
                      "min": num.min(), "median": num.median(),
                      "max": num.max(), "tedha": num.skew().round(1)})
    return t.loc[d.columns]

d = ghar_banao()
print("shape:", d.shape, "| dohraayi rows:", d.duplicated().sum())
print(nazar(d).to_string(na_rep="-"))
print("\nilaaka:", d.ilaaka.value_counts(normalize=True).round(2).to_dict())
```

Ab dohraav hatao, test alag rakho, aur sirf train ko dekho:

```ml fig
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from ghar import ghar_banao

d = ghar_banao().drop_duplicates()
train, test = train_test_split(d, test_size=0.2, random_state=0)
fig, axs = plt.subplots(2, 2, figsize=(8, 6))
a, b, c, e = axs.flat
a.hist(train.kiraya, bins=40); a.set_title("target: kiraya")
b.scatter(train["size"], train.kiraya, s=6, alpha=0.5)
b.set(title="size aur kiraya", xlabel="size (sq ft)")
naam = ["purana", "naya", "center"]
c.boxplot([train.kiraya[train.ilaaka == k] for k in naam], tick_labels=naam)
c.set_title("ilaaka aur kiraya")
e.scatter(train.broker_fees, train.kiraya, s=6, alpha=0.5)
e.set(title="broker_fees: shak!", xlabel="broker_fees")
fig.tight_layout()
```

**Target se rishta** aur **shak ki jaanch:**

```ml
from sklearn.model_selection import train_test_split
from ghar import ghar_banao

d = ghar_banao().drop_duplicates()
train, _ = train_test_split(d, test_size=0.2, random_state=0)
c = train.corr(numeric_only=True, method="spearman").kiraya.drop("kiraya")
print(c.sort_values(ascending=False).round(2).to_string())
print("\nilaaka ka median kiraya:",
      train.groupby("ilaaka").kiraya.median().astype(int).to_dict())
print("metro khaali? median kiraya:",
      train.groupby(train.metro_km.isna()).kiraya.median().to_dict())
print("\nsize < 100 wale:")
print(train.loc[train["size"] < 100, ["size", "kamre", "kiraya"]]
      .to_string(index=False))
```

### Line by line
- 1215 rows par `id` sirf 1200 alag, aur 15 row poori dohrayi hui. Yeh ek hi baat do tarah se dikhi.
- `size` ka min 1 hai. 1 square foot ka ghar nahi hota. Aise 6 ghar hain, unke kiraye normal hain. Yeh khaali ka chhupa roop ya typing galti hai. Chapter 18 aur 19 mein ilaaj.
- `size` aur `metro_km` ka `tedha` 1 se upar: daayin lambi poonch. Log lene ka ishara (Chapter 24).
- Size-kiraya badal upar jaata hai, par baayein kinaare par kuch point size ke bina bhi hain: wahi 1 wale.
- `center` ka dabba sabse upar. Ilaaka kaam ka feature hai.
- `broker_fees` ka correlation 1.00 (poora poora nahi, round karke) aur tasveer ek patli line. Khush mat ho, **shak** karo. Broker ki fees yahan kiraye ka aadha hai aur kiraya tay hone ke **baad** banti hai. Naye ghar ka kiraya batate waqt yeh hogi hi nahi. Yeh **leakage** hai (Chapter 20). Column hatao.
- Metro khaali aur bhare ghar ka median kiraya alag nahi, to yahan khaali hona koi khaas ishara nahi lagta.

EDA ke ant mein graph nahi, **faisle** likho:

```text
1. id se dohraav hatao (15)
2. size < 100 ko khaali maano, maalik se poocho (6)
3. broker_fees hatao: baad mein pata chalta hai
4. size, metro_km par log aazmao
5. metro_km 12% khaali: median + flag
6. Sawaal: data kis sheher ka, kis saal ka? Bina likhe pata nahi
```

### Galti mat karna
50 graph bana kar "EDA ho gaya" bolna. Har graph ke neeche ek line likho: **iska matlab kya, ab kya karenge**. Line na likh pao to graph hatao. Aur automatic report tool ache hain, par woh yeh kabhi nahi batayenge ki `broker_fees` kiraye ke baad aati hai. Woh tumhe data ke maalik se poochna hoga.

### Yaad rakho
Ek row matlab kya? Target kaisa? Kaun zyada hi achha lag raha hai? Ant mein faisle likho.

### Practice
Q17.1 `load_wine(as_frame=True)` par `nazar` chalao. Kaunse do feature sabse tedhe hain? Kya scaling chahiye?
Q17.2 Function `ishaare(d)` likho jo apne aap bole: kaunsa column ID jaisa hai, kaunsa ek hi value wala, kaunsa 50% se zyada khaali.
Q17.3 `ghar_banao` ke data mein har mahine ka median kiraya aur ginti nikaalo. Mahina kaam ka feature lagta hai?
Q17.4 Churn ke data mein `account_band_hone_ki_tareekh` column hai. EDA mein iska correlation bahut bada aaya. Kya karoge?
Q17.5 Ek table mein ek grahak ki 1 se 40 rows hain. "Ek row matlab kya" na poochne se model ki jaanch mein kya galti hogi?

## 18. Khaali khaane: imtihaan ki adhoori copy

### Kahani
Teacher ne copy jaanchi. Teen bachchon ke sawaal 5 ka jawab khaali tha. Riya ka panna galti se phat gaya tha. Aman beemaar tha isliye jaldi chala gaya. Chhotu ko jawab aata hi nahi tha, to chhod diya. Teeno khaali, par kaaran alag. Sabko average number de dena theek hoga kya? Chhotu ko to bahut fayda ho jaayega.

### Matlab kya hai

| Naam | Matlab | Copy mein |
|---|---|---|
| **MCAR** (Missing Completely At Random) | khaali hona poori tarah kismat | Riya ka phata panna |
| **MAR** (Missing At Random) | khaali hona doosre **dikhte** column se samjha ja sakta hai | Aman, beemari register mein likhi hai |
| **MNAR** (Missing Not At Random) | khaali hona usi chhupi value par tika hai | Chhotu ko aata nahi tha |

Data dekh kar pakka nahi bata sakte ki MNAR hai ya nahi. Data ke maalik se poochna padta hai.

Kya kar sakte hain:

- **Drop** = row ya column hata do. Tabhi jab bahut kam ho aur MCAR lage.
- **Mean / median / mode** = beech ki value bhar do. Tedhe data mein median.
- **KNN imputer** = isi jaise 5 rows dekho, unka average.
- **Iterative imputer** = har column ko baaki columns se andaza lagao, kai chakkar.
- **Missing flag** (indicator) = ek naya column: "yahan khaali tha", 0 ya 1.
- **Pichhli value** (forward fill) = sirf samay wale data mein.
- **Kuch mat karo** = kuch model (jaise `HistGradientBoosting`, XGBoost) khaali ko khud sambhal lete hain.

### Code
Teen kaaran, ek hi data. Dekho average kaise jhooth bolta hai:

```ml
import numpy as np

rng = np.random.default_rng(0)
n = 10_000
umar = rng.uniform(20, 60, n)
kamai = 10 + 1.0 * umar + rng.normal(0, 8, n)          # hazaar Rs

khaali = {
    "MCAR": rng.random(n) < 0.3,
    "MAR": rng.random(n) < np.where(umar > 40, 0.55, 0.05),
    "MNAR": rng.random(n) < np.where(kamai > 50, 0.55, 0.05),
}
print(f"asli average: {kamai.mean():.1f}")
for naam, k in khaali.items():
    w = np.polyfit(umar[~k], kamai[~k], 1)           # umar se andaza
    bhara = np.where(k, np.polyval(w, umar), kamai)
    print(f"{naam:<5} khaali {k.mean():.0%} | bas bache hue: "
          f"{kamai[~k].mean():.1f} | umar se bhara: {bhara.mean():.1f}")
```

**Imputers ka muqabla.** Jahan asli value pata hai wahan khaali karke dekho:

```ml
import numpy as np
from sklearn.datasets import load_wine
from sklearn.impute import IterativeImputer, KNNImputer, SimpleImputer
from sklearn.preprocessing import StandardScaler

X = StandardScaler().fit_transform(load_wine().data)
rng = np.random.default_rng(0)
chhed = rng.random(X.shape) < 0.15
Xk = np.where(chhed, np.nan, X)

for naam, m in {
    "mean": SimpleImputer(),
    "median": SimpleImputer(strategy="median"),
    "KNN (5)": KNNImputer(n_neighbors=5),
    "iterative": IterativeImputer(random_state=0),
}.items():
    B = m.fit_transform(Xk)
    galti = np.sqrt(np.mean((B[chhed] - X[chhed]) ** 2))
    print(f"{naam:<10} galti {galti:.2f} | bhari value ka std "
          f"{B[chhed].std():.2f} (asli {X[chhed].std():.2f})")
```

**Flag ki taakat.** Yahan kamai chhupane wale log hi loan nahi chukate (MNAR, data banaya hua):

```ml
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(1)
n = 6000
kamai = rng.normal(50, 15, n)
chuk = rng.random(n) < 1 / (1 + np.exp((kamai - 35) / 6))    # nahi chukaya
X = np.column_stack([kamai, rng.normal(0, 1, n)])
X[rng.random(n) < np.where(chuk, 0.6, 0.1), 0] = np.nan
a, b, ya, yb = train_test_split(X, chuk, stratify=chuk, random_state=0)

def lr(**k):
    return make_pipeline(SimpleImputer(strategy="median", **k),
                         StandardScaler(), LogisticRegression())
for naam, m in {"median": lr(), "median + flag": lr(add_indicator=True),
                "HistGB, khaali hi chhoda":
                HistGradientBoostingClassifier(random_state=0)}.items():
    p = m.fit(a, ya).predict_proba(b)[:, 1]
    print(f"{naam:<26} AUC {roc_auc_score(yb, p):.3f}")
```

**Samay wala data** aur **train se hi seekhna:**

```ml
import pandas as pd
from sklearn.impute import SimpleImputer

t = pd.Series([20, None, None, None, 26, 27],
              index=pd.date_range("2026-01-01", periods=6), dtype=float)
print(pd.DataFrame({"asli": t, "ffill(1)": t.ffill(limit=1),
                    "beech se": t.interpolate()}))

train = pd.DataFrame({"umar": [10.0, 12, None, 14]})
live = pd.DataFrame({"umar": [None, 90.0]})
imp = SimpleImputer(strategy="median").fit(train)     # sirf train se
print("yaad rakha:", imp.statistics_, "| live:", imp.transform(live).ravel())
```

### Line by line
- MCAR mein bache hue ka average asli ke paas hai. MAR mein bigda, par `umar` se bharne par theek ho gaya. MNAR mein bharne ke baad bhi galat hai, kyunki chhupane ki wajah hi data mein nahi hai. Yahan aur data chahiye, jaadu nahi.
- KNN aur iterative ki galti mean se kaafi kam. Par har column ka aapas mein rishta ho tabhi. Rishta na ho to yeh bhi mean jaise hi hain.
- Mean se bharne par bhari value ka std lagbhag 0 hai: sab ek jaise ho gaye. Isse column ka phailaav sikud jaata hai aur rishte kamzor dikhte hain. Isliye bahut khaali column mein mean khatarnaak hai.
- AUC ek number hai, 0.5 = tukka, 1 = perfect (Chapter 35). Flag lagate hi model bahut sudhra. Khaali hona khud ek khabar thi. `add_indicator=True` bas itna sa kaam hai, isliye default bana lo.
- `HistGradientBoosting` ko khaali ke saath hi de diya aur usne khud seekh liya.
- `interpolate` 4 January ke liye 5 January ki value dekhta hai, yani **bhavishya**. Report ke liye theek, andaza lagane wale model ke liye leakage. `ffill` sirf peeche dekhta hai. `limit` lagao, warna ek mahine purani value chalti rahegi.
- Median 12 train se aaya aur live mein wahi laga. Test ya live par dobara `fit` mat karo.

### Galti mat karna
Khaali ko `0` ya `-1` se bhar kar bhool jaana. Umar 0 wala insaan model ke liye chhota bachcha hai. Aur ulta: jahan khaali ka matlab sach mein "zero" hai (kabhi order nahi kiya, to order ki ginti khaali) wahan median bharna galat hai, 0 sahi hai. Pehle khaali ka **matlab**, phir ilaaj.

Doosri galti: training mein koi khaali nahi tha, live mein aa gaya, aur model crash. Imputer pipeline mein hamesha rakho.

### Yaad rakho
Pehle poocho kyun khaali hai. Shak ho to median + flag, aur sirf train se seekho.

### Practice
Q18.1 MCAR, MAR ya MNAR: (a) sensor ki battery kabhi-kabhi khatam, (b) sharaab peene ka sawaal log khaali chhodte hain, (c) purane phone wale app mein location nahi aati (phone ka model pata hai).
Q18.2 `order_ginti` khaali hai un grahakon ka jo bikri table mein nahi. Kya bharoge? `aakhri_order_ki_tareekh` khaali ho to?
Q18.3 Function `imputer_jaancho(X, imputer, hissa)` likho jo jaan-boojh kar chhed kare aur galti bataye.
Q18.4 `SimpleImputer(strategy="most_frequent")` se text column ke khaane bharo, aur `constant` se "pata nahi" bharo. Kaunsa kab?
Q18.5 Ek column 85% khaali hai. Hataoge? Kaunsi do baatein dekh kar faisla loge?

## 19. Ajeeb number: outliers aur dohraav, mandi ka tarazu

### Kahani
Mandi ke register mein aloo ki khareed likhi hai: 5 kg, 3 kg, 7 kg, 4 kg, 500 kg, 6 kg, -2 kg. Riya boli "500 galat hai, kaat do". Munshi hansa: "woh to hotel wala hai, sabse bada grahak!" Aur -2? "Woh typing galti hai." Dono ajeeb number the. Ek kaat dena bada nuksaan hota, doosra rakhna.

### Matlab kya hai
- **Outlier** = baaki sab se bahut door ka number. Teen kism:
  - **Galti**: -2 kg, umar 400. Sudharo ya khaali banao.
  - **Asli par durlabh**: hotel wala. Rakho.
  - **Alag duniya**: thok (wholesale) aur khudra mile hue. Shayad do alag model chahiye.
- **Z-score** = average se kitne std door. `|z| > 3` par shak.
- **MAD wala z** = mean ki jagah median, std ki jagah median doori. Outlier khud isse nahi bigaad paate.
- **IQR niyam** = `Q1 - 1.5 * IQR` se neeche ya `Q3 + 1.5 * IQR` se upar. Box plot ki moonchh wali baat.
- **Cap** (clip, **winsorize**) = had se bahar wale ko had par la do. Row bachi rehti hai.
- **Duplicate** = wahi cheez do baar. **Exact** = poori row same. **Fuzzy** = thodi alag likhi, par wahi insaan.
- **Inconsistent text** = `Delhi`, `delhi `, `New Delhi`, `DELHI`. Computer ke liye chaar sheher.

### Code
Teen tareeke ek saath, bahut chhote data par:

```ml
import numpy as np

x = np.array([5, 3, 7, 4, 500, 6, -2, 5, 4, 6], dtype=float)

z = (x - x.mean()) / x.std()
med = np.median(x)
mad = np.median(np.abs(x - med)) * 1.4826      # 1.4826: std ke barabar unit
rz = (x - med) / mad
q1, q3 = np.percentile(x, [25, 75])
low, high = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)

print("z       :", z.round(1))
print("robust z:", rz.round(1))
print("|z| > 3        :", x[np.abs(z) > 3])
print("|robust z| > 3 :", x[np.abs(rz) > 3])
print(f"IQR ({low:.1f} se {high:.1f}):", x[(x < low) | (x > high)])
```

**Lambi poonch** par wahi niyam andha ho jaata hai:

```ml
import numpy as np

def iqr_bahar(x):
    q1, q3 = np.percentile(x, [25, 75])
    d = 1.5 * (q3 - q1)
    return (x < q1 - d) | (x > q3 + d)

rng = np.random.default_rng(0)
order = rng.lognormal(6, 1, 10_000)          # sab asli, koi galti nahi
m = iqr_bahar(order)
print(f"seedha: {m.mean():.1%} outlier, par kul bikri ka "
      f"{order[m].sum() / order.sum():.0%}")
print(f"log par: {iqr_bahar(np.log(order)).mean():.1%} outlier")
```

**Hataun, cap karun, ya rakhun?** Do haalat: galti wale outlier, aur asli wale:

```ml
import numpy as np
from sklearn.linear_model import HuberRegressor, LinearRegression

rng = np.random.default_rng(0)
x = rng.uniform(0, 10, 200)
y = 5 * x + 20 + rng.normal(0, 3, 200)
xt = np.linspace(0, 10, 50); yt = 5 * xt + 20           # sach
galat = rng.choice(200, 10, replace=False)
y[galat] *= 10                                      # ek zero zyada lag gaya

low, high = np.percentile(y, [1, 94])
seedha = {"rakha": (x, y), "cap kiya": (x, y.clip(low, high)),
          "hataya": (x[y <= high], y[y <= high])}
for naam, (a, b) in seedha.items():
    m = LinearRegression().fit(a[:, None], b)
    print(f"{naam:<10} galti {np.abs(m.predict(xt[:, None]) - yt).mean():.2f}")
m = HuberRegressor().fit(x[:, None], y)
print(f"{'Huber':<10} galti {np.abs(m.predict(xt[:, None]) - yt).mean():.2f}"
      "   (outlier ko kam sunne wala model)")
```

**Gandi likhawat aur dohraav:**

```ml
import difflib
import pandas as pd

d = pd.DataFrame({
    "naam": ["Riya Sharma", "riya  sharma ", "Aman Verma", "Aman Varma",
             "Sana Khan"],
    "phone": ["98100-11111", "+91 9810011111", "9820022222", "9820022222",
              "9830033333"],
    "sheher": ["Delhi", "new delhi", "Mumbai", "Bombay", "Pune"],
    "update": ["2026-01-01", "2026-03-01", "2026-02-01", "2026-01-15",
               "2026-01-20"]})
print("seedha duplicated:", d.duplicated().sum())

NAAM = {"new delhi": "Delhi", "bombay": "Mumbai"}
s = d.assign(
    naam=d.naam.str.split().str.join(" ").str.title(),
    phone=d.phone.str.replace(r"\D", "", regex=True).str[-10:],
    sheher=d.sheher.str.strip().str.lower().replace(NAAM).str.title())
print("safai ke baad (naam + phone):",
      s.duplicated(["naam", "phone"]).sum())

for a, b in s.groupby("phone").naam.agg(list)[lambda t: t.str.len() > 1]:
    print(f"same phone: {a} / {b}, milta-julta "
          f"{difflib.SequenceMatcher(None, a, b).ratio():.2f}")

naya = (s.sort_values("update").drop_duplicates("phone", keep="last")
        .sort_values("naam"))
print(naya.to_string(index=False))
```

### Line by line
- Seedha z-score ne **kuch nahi** pakda! 500 ne khud mean aur std ko itna kheencha ki uska apna z 3 ko paar nahi kar paaya. Ise **masking** kehte hain. 10 number mein is tarah ka z kabhi 3 paar kar hi nahi sakta, chahe number 5 crore ho.
- Robust z aur IQR ne 500 aur -2 dono pakde. Median ko ek bada number nahi hila sakta.
- Pakadna aur hatana alag kaam hai. Niyam sirf ishara deta hai, faisla munshi se poochh kar.
- Order wale data mein ek bhi galti nahi thi, phir bhi IQR ne 7-8% ko outlier bola, aur unme kul bikri ka lagbhag ek-tihaai hissa tha. Unhe hataana sabse achhe grahakon ko hataana hota. Log lene ke baad niyam samajhdaar ho gaya.
- 10 row mein ek zero zyada laga aur line bahut bigad gayi. Hatane se lagbhag theek, cap se beech ka. **Huber** ne bina hataye sambhal liya.
- `94` percentile yahan isliye chuna kyunki hume pata tha 5% galat hain. Asli kaam mein yeh nahi pata hota. Had **train** se nikaalo aur likh kar rakho, wahi had live mein lagao.
- Text safai se do Riya ek hui. Aman Verma aur Varma ka phone same aur naam 0.9 milta hai: shayad ek hi insaan, ya bhai-bahan ka ek phone. Aise jodon ko insaan dekhe.
- `keep="last"` se pehle `sort_values("update")` zaroori hai, warna purani jaankari bach sakti hai.

### Galti mat karna
Notebook mein ek line `df = df[df.kiraya < 50000]` likh kar bhool jaana. Mahine baad live mein 60,000 wala ghar aata hai aur model bekaar jawab deta hai, kisi ko pata nahi kyun. Kitni rows hatayi, kyun, aur aise case live mein aaye to kya hoga: teeno likho. Aur fraud ya machine kharab hone ka model ho to outlier hi tumhara **jawab** hai (Chapter 52).

### Yaad rakho
Pakdo robust tareeke se, poocho maalik se, phir hatao ya cap karo ya rakho. Hatane se pehle dohraav aur likhawat dekho.

### Practice
Q19.1 `[10, 12, 11, 13, 12, 95]` mein outlier z-score se aur robust z se dhoondo.
Q19.2 Class `Cap` banao jiska `fit` train se 1 aur 99 percentile seekhe aur `transform` naye data ko usi had par laaye.
Q19.3 Taapmaan ke data mein kuch rows Fahrenheit mein hain (98, 100) baaki Celsius (36, 37). Pakdo aur theek karo.
Q19.4 Sheher ki list: `["Bangalore", "bengaluru", "Banglore", "Pune", "pune "]`. Do sahi naamon par lao, `difflib.get_close_matches` ki madad se.
Q19.5 In mein hataoge, cap karoge ya rakhoge: (a) umar 230, (b) IPL ke auction mein 20 crore wala khilaadi, (c) credit card par Rs 9 lakh ka ek kharch, fraud model ke liye, (d) website par ek user ke 50,000 click ek ghante mein.

## 20. Baantna aur Leakage: imtihaan ka paper leak

### Kahani
Aman ke board mein 98 aaye. Sab hairan. Phir pata chala ki paper ek raat pehle WhatsApp par aa gaya tha. Aman ne jhooth nahi bola, usne wahi padha jo mila. Par 98 ka koi matlab nahi raha. Agle saal college mein woh atak gaya. ML mein yahi roz hota hai: model ko galti se jawab dikh jaata hai, number shaandaar, live mein bekaar. Ise **data leakage** kehte hain.

### Matlab kya hai
Teen hisse:

| Hissa | Kaam | Kitna | Kitni baar dekho |
|---|---|---|---|
| **Train** | seekhna | 60-80% | jitna chaho |
| **Validation** | model aur setting chunna | 10-20% | kai baar |
| **Test** | aakhri imaandaar number | 10-20% | ek baar |

Kaise baanto:

- **Random** = rows aapas mein independent hon to.
- **Stratify** = har hisse mein class ka anupaat same.
- **Group split** = ek insaan ki saari rows ek hi taraf. Mareez, grahak, ghar.
- **Time split** = purana train, naya test. Bhavishya batana ho to hamesha yahi.

Leak do tarah ka:

- **Target leakage** = aisa feature jo jawab ke **baad** banta hai, ya jawab ka hi doosra roop hai.
- **Train-test contamination** = test ki jaankari training mein ghus gayi: scaling, imputing ya feature chunna **baantne se pehle** kar diya, ya wahi row dono taraf hai.

### Code
```ml
import numpy as np
from sklearn.model_selection import train_test_split

def teen_hisse(X, y, val=0.2, test=0.2, seed=0):
    X, Xte, y, yte = train_test_split(X, y, test_size=test, stratify=y,
                                      random_state=seed)
    Xtr, Xva, ytr, yva = train_test_split(
        X, y, test_size=val / (1 - test), stratify=y, random_state=seed)
    return (Xtr, ytr), (Xva, yva), (Xte, yte)

y = np.array([1] * 30 + [0] * 970)
for naam, (_, h) in zip(("train", "val", "test"),
                        teen_hisse(np.arange(1000), y)):
    print(f"{naam:<6} {len(h)} rows, haan {h.sum()} ({h.mean():.1%})")
galat = [int(train_test_split(y, test_size=0.2, random_state=s)[1].sum())
         for s in range(10)]
print("bina stratify, test mein haan ki ginti:", galat)
```

**Group leak.** 60 mareez, har ek ki 10 photo. Label sikka uchhaal kar rakha hai, yani seekhne layak **kuch hai hi nahi**:

```ml
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupShuffleSplit, train_test_split

rng = np.random.default_rng(0)
mareez = np.repeat(np.arange(60), 10)
chehra = rng.normal(0, 1, (60, 8))                 # har insaan ki pehchaan
bimar = rng.integers(0, 2, 60)
X = chehra[mareez] + rng.normal(0, 0.3, (600, 8))
y = bimar[mareez]

def score(tr, te):
    m = RandomForestClassifier(100, random_state=0).fit(X[tr], y[tr])
    return m.score(X[te], y[te])

tr, te = train_test_split(np.arange(600), test_size=0.3, random_state=0)
print(f"random split: {score(tr, te):.0%}, dono taraf wale mareez "
      f"{len(set(mareez[tr]) & set(mareez[te]))}")
g = GroupShuffleSplit(10, test_size=0.3, random_state=0)
s = [score(tr, te) for tr, te in g.split(X, y, mareez)]
print(f"group split : average {np.mean(s):.0%}, dono taraf wale mareez 0")
```

**Contamination.** Yahan bhi X aur y dono shor hain. Sahi number 50% hona chahiye:

```ml
import numpy as np
from sklearn.feature_selection import SelectKBest
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline

rng = np.random.default_rng(0)
X, y = rng.normal(size=(100, 5000)), rng.integers(0, 2, 100)

best = SelectKBest(k=20).fit_transform(X, y)         # test bhi dekh liya
galat = cross_val_score(LogisticRegression(), best, y, cv=5).mean()
pipe = make_pipeline(SelectKBest(k=20), LogisticRegression())
sahi = cross_val_score(pipe, X, y, cv=5).mean()
print(f"pehle chuna, phir baanta : {galat:.0%}")
print(f"pipeline ke andar chuna  : {sahi:.0%}")
```

**Time aur target leak:**

```ml
import numpy as np
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import TimeSeriesSplit, train_test_split
from sklearn.neighbors import KNeighborsRegressor

for tr, te in TimeSeriesSplit(3, gap=2).split(np.arange(20)):
    print(f"train 0-{tr[-1]:<3} test {te[0]}-{te[-1]}")

rng = np.random.default_rng(0)
din = np.arange(365)[:, None]
bikri = 100 + 0.5 * din.ravel() + rng.normal(0, 5, 365)
def galti(tr, te):
    m = KNeighborsRegressor(5).fit(din[tr], bikri[tr])
    return mean_absolute_error(bikri[te], m.predict(din[te]))
print("random split galti:",
      round(galti(*train_test_split(np.arange(365), random_state=0)), 1))
print("time split galti  :",
      round(galti(np.arange(274), np.arange(274, 365)), 1))

# target leak pakdo: har feature akela kitna achha hai?
from sklearn.metrics import roc_auc_score
churn = rng.integers(0, 2, 1000)
f = {"umar": rng.normal(40, 10, 1000),
     "shikayat": rng.poisson(1 + churn),
     "retention_call": churn * (rng.random(1000) < 0.97)}
for naam, x in f.items():
    a = roc_auc_score(churn, x)
    print(f"{naam:<15} AUC {a:.2f}", "<- SHAK" if max(a, 1 - a) > .95 else "")
```

### Line by line
- `val / (1 - test)`: bache hue 80% mein se 20 ka matlab 25%. Yahan aksar galti hoti hai.
- Bina stratify test mein "haan" ki ginti 2 se 8 tak hili. Itne kam "haan" par number bharose layak nahi rahta.
- Random split ne 92% diya, jabki label sikka tha! Model ne bimari nahi, **chehra** pehchaana. Group split ne sach bataya: tukke jaisa hi, balki thoda neeche. (Sirf 60 mareez hain, isliye yeh number hilta hai.) Live mein hamesha naya mareez aayega.
- 5000 shor columns mein se 20 aise mil hi jaate hain jo ittefaq se `y` se milte hain. Poore data par chune to test bhi dekh liya, aur bekaar data par bhi shaandaar number. Pipeline ke andar chuna to sach.
- KNN ko random split mein agla aur pichhla din train mein mil gaya, isliye galti chhoti. Asli kaam mein kal ka data nahi hota. Time split ki galti kai guna badi, aur wahi sach hai.
- `gap=2` train aur test ke beech do din chhodta hai. Label der se aata ho to yeh zaroori hai.
- `retention_call`: company phone tabhi karti hai jab grahak jaane lagta hai. Yeh jawab ka hi asar hai. Akele ek feature ka AUC 0.95 se upar ho to seedha maalik se poocho.

### Galti mat karna
Yeh checklist har project mein chalao:

- Baantna **pehle**, baaki sab baad mein. `fit` sirf train par.
- Dohraayi rows baantne se pehle hatao.
- Har feature: "andaze ke waqt yeh pata hoga?" Haan ka saboot do.
- Ek insaan ki kai rows? Group split. Samay hai? Time split. Dono hain to dono.
- Number bahut achha aaya? Party nahi, jaanch.

### Yaad rakho
Baantna wahi sahi hai jo live jaisa ho. Zyada achha number = pehle leak dhoondo.

### Practice
Q20.1 Kaise baantoge: (a) kal ka share price, (b) 500 mareez ki 5000 X-ray, (c) 10,000 alag logon ka loan, 3% default, (d) naye sheher mein app kaisa chalega.
Q20.2 Leak kahan hai: "poore data par `StandardScaler().fit_transform(X)`, phir `train_test_split`, phir model". Teen line mein theek karo.
Q20.3 Function `leak_jaanch(train, test, key)` likho jo dono taraf ki common rows aur common key ki ginti de.
Q20.4 Hospital ka model 99% sahi. Ek feature hai "kaunsi dawai di gayi". Kya gadbad? Aur "hospital ka naam" kaise leak ban sakta hai?
Q20.5 Loan ka label 90 din baad pata chalta hai. Aaj 1 July hai. Train mein kis tareekh tak ke loan le sakte ho? Kyun?

## 21. Ek taraf jhuka data: hazaar mein paanch nakli note

### Kahani
Bank ke cashier ke paas 1000 note aate hain, 5 nakli. Ek naye cashier ne bina dekhe sab par "asli" ki mohar laga di. Hisaab lagaya to 99.5% sahi! Manager ne use nikaal diya, kyunki kaam hi nakli pakadna tha. Jab ek class bahut kam ho, accuracy hum sabko ullu bana deti hai.

### Matlab kya hai
- **Class imbalance** = ek jawab bahut zyada, doosra bahut kam. Fraud, bimari, machine fail, ad par click.
- Kam wali class ko **positive** ya minority kehte hain. Aksar wahi kaam ki hoti hai.
- **Recall** = asli nakli note mein se kitne pakde. **Precision** = jinhe nakli bola unme se kitne sach mein nakli. (Poori baat Chapter 34.)
- **PR-AUC** (average precision) = har threshold par precision-recall ka ek number. Tukke ka number = positive ka hissa, isliye 0.02 baseline bhi ho sakta hai. (Chapter 35.)

Ilaaj, isi kram mein aazmao:

| Ilaaj | Kya karta hai | Dhyan |
|---|---|---|
| **Sahi metric** | accuracy chhodo | hamesha pehla kadam |
| **Threshold** | 0.5 ki jagah apni had | sabse sasta aur kaafi baar kaafi |
| **`class_weight`** | kam wali galti zyada mehngi | chance ka matlab badal jaata hai |
| **Undersampling** | zyada wali class kam karo | data phenkte ho, par tez |
| **Oversampling** | kam wali rows dohrao | ratne ka khatra |
| **SMOTE** | do kam-wale points ke beech naya nakli point | neeche padho |

**SMOTE ki had:** woh maanta hai ki do nakli note ke beech ka point bhi nakli note hi hoga. Shor wale ya mile-jule data mein yeh galat hai. Text ID aur category par seedha nahi chalta (`SMOTENC` alag hai). Aur bahut columns ho to "beech" ka matlab hi nahi rahta. Kai asli kaamon mein sahi threshold aur achha model isse kam nahi padte, isliye jaanch kar hi rakho.

### Code
Data banaya hua: 2% fraud, thoda mila-jula.

```ml file=note.py
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split

def note_banao():
    """train, validation, test. 1 = nakli"""
    X, y = make_classification(
        20_000, n_features=10, n_informative=5, weights=[0.98],
        class_sep=1.0, flip_y=0.005, random_state=3)
    X, Xte, y, yte = train_test_split(X, y, test_size=0.25, stratify=y,
                                      random_state=0)
    Xtr, Xva, ytr, yva = train_test_split(X, y, test_size=1 / 3,
                                          stratify=y, random_state=0)
    return Xtr, Xva, Xte, ytr, yva, yte
```

```ml
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score,
                             precision_score, recall_score)
from note import note_banao

Xtr, Xva, Xte, ytr, yva, yte = note_banao()
print("train mein nakli:", ytr.sum(), "/", len(ytr))
for naam, m in {"sab asli": DummyClassifier(),
                "logistic": LogisticRegression()}.items():
    p = m.fit(Xtr, ytr).predict_proba(Xva)[:, 1]
    h = p >= 0.5
    print(f"{naam:<9} accuracy {accuracy_score(yva, h):.1%}, recall "
          f"{recall_score(yva, h):.0%}, precision "
          f"{precision_score(yva, h, zero_division=0):.0%}, PR-AUC "
          f"{average_precision_score(yva, p):.2f}")
```

**Saare ilaaj ek saath.** Sampling sirf train par, isliye `imblearn` ka pipeline:

```ml
from imblearn.over_sampling import SMOTE, RandomOverSampler
from imblearn.pipeline import make_pipeline
from imblearn.under_sampling import RandomUnderSampler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, precision_score,
                             recall_score)
from note import note_banao

Xtr, Xva, Xte, ytr, yva, yte = note_banao()
L = LogisticRegression
models = {
    "kuch nahi": L(),
    "class_weight": L(class_weight="balanced"),
    "undersample": make_pipeline(RandomUnderSampler(random_state=0), L()),
    "oversample": make_pipeline(RandomOverSampler(random_state=0), L()),
    "SMOTE": make_pipeline(SMOTE(random_state=0), L()),
}
print("asli nakli ka hissa:", f"{yva.mean():.1%}")
print(f"{'':<13}recall  precision  PR-AUC  average chance")
for naam, m in models.items():
    p = m.fit(Xtr, ytr).predict_proba(Xva)[:, 1]
    h = p >= 0.5
    print(f"{naam:<13}{recall_score(yva, h):>5.0%}"
          f"{precision_score(yva, h):>10.0%}"
          f"{average_precision_score(yva, p):>9.2f}{p.mean():>12.1%}")
```

**Threshold paise se chuno.** Chhoota nakli note = Rs 500, ek note haath se jaanchna = Rs 20:

```ml
import numpy as np
from sklearn.linear_model import LogisticRegression
from note import note_banao

Xtr, Xva, Xte, ytr, yva, yte = note_banao()
m = LogisticRegression().fit(Xtr, ytr)

def kharcha(y, h):
    return 500 * int((y & ~h).sum()) + 20 * int(h.sum())

p = m.predict_proba(Xva)[:, 1]
hads = np.linspace(0.01, 0.6, 60)
had = min(hads, key=lambda t: kharcha(yva == 1, p >= t))    # validation par
print(f"chuni hui had: {had:.2f}   (ganit se 20/500 = {20 / 500:.2f})")

pt, yt = m.predict_proba(Xte)[:, 1], yte == 1
for naam, h in {"kuch mat jaancho": pt > 2, "had 0.50": pt >= 0.5,
                f"had {had:.2f}": pt >= had, "sab jaancho": pt >= 0}.items():
    print(f"{naam:<17} pakde {(yt & h).sum():>3}/{yt.sum()}, "
          f"jaanch {h.sum():>4}, kharcha Rs {kharcha(yt, h)}")
```

### Line by line
- "Sab asli" wala accuracy mein logistic ke bilkul paas hai, par recall 0. Isliye accuracy yahan band.
- Doosri table ka sabak: `class_weight`, under, over, SMOTE sabne recall badhaya aur precision giraya. Par PR-AUC sudhra nahi, balki 0.25 se 0.09-0.10 par gir gaya. PR-AUC batata hai ki asli nakli note ko list mein upar rakhne ki samajh kaisi hai. Yahan balance karne se woh samajh bigdi. Har data par aisa nahi hota, isliye naapna zaroori hai. Recall chahiye to pehle bina balance wale model ki had neeche karke dekho.
- "Average chance" dekho: asli 2.2% nakli hain, par balance karne wale model average mein 35% ya zyada bolte hain. Unki chance ab sach nahi. Chance dikhani ho (doctor, loan) to yeh nuksaan hai. (Theek karna: Chapter 35.)
- `imblearn` ka `make_pipeline` sampling sirf `fit` mein karta hai, `predict` mein nahi. SMOTE pehle, phir split karoge to naye nakli points test mein ghus jaayenge: pakka leak.
- Threshold `validation` par chuna, `test` par ek baar naapa. Ganit bhi yahi kehta hai: jaanch tab karo jab `chance x 500 > 20`, yani chance > 0.04. Dono paas-paas aaye (0.05 aur 0.04), kyunki sampling na karne se chance bharose layak thi.
- 0.5 ki had ne 111 mein se sirf 1 pakda, yani lagbhag kuch na karne jaisa. Sab jaanchne ka kharcha sabse zyada. Beech ki had ne sabse kam kharcha diya.

### Galti mat karna
Test set ko bhi balance kar dena. Test ko asli duniya jaisa hi rakho (2%). 50-50 test par precision shaandaar dikhegi, live mein bahut kam niklegi, kyunki wahan asli note bahut zyada hain. Aur "imbalance hai" sunte hi SMOTE lagana: pehle metric, phir threshold, phir `class_weight`, aur kam wali class ka **aur asli data** laana. 5 nakli note se koi bhi tareeka jaadu nahi karega.

### Yaad rakho
Accuracy bhoolo, had paise se chuno, sampling sirf train ke andar.

### Practice
Q21.1 10,000 mein 100 fraud. Model ne 150 ko fraud bola, 60 sahi. Accuracy, precision, recall nikaalo. "Sab saaf" bolne wale ki accuracy?
Q21.2 SMOTE khud banao: 5 kam-wale points se ek naya point, do padosiyon ke beech.
Q21.3 SMOTE ko split se **pehle** lagao aur baad mein, dono ka test PR-AUC dikhao (RandomForest ke saath). Farak kyun?
Q21.4 `TunedThresholdClassifierCV` se F1 ke liye had chuno (`note.py` jaisa data).
Q21.5 Jaanchne wale sirf 50 case roz dekh sakte hain. Threshold ki jagah kya karoge? Kaunsa metric?

## Revision Test 4

R4.1 Data milne par maalik se poochne wale 5 sawaal likho.
R4.2 MCAR, MAR, MNAR: ek hi example (sugar ki jaanch) se teeno.
R4.3 Function `saaf_phone(s)` likho jo "+91 98100-11111", "09810011111" ko 10 ank mein laaye, aur galat ko `None` de.
R4.4 Z-score ne 10 rows ke data mein outlier nahi pakda. Kyun, aur kya karoge?
R4.5 Teen alag leakage ke example do, har ek ka ilaaj ek line mein.
R4.6 Ek app ka data: 5 lakh rows, 20 hazaar users, 6 mahine, 1.5% churn. Kaise baantoge?
R4.7 "SMOTE lagaya, recall 40% se 85% hua, model behtar ho gaya." Kya poochoge?
R4.8 Column `kitne_din_pehle_aaya` khaali hai naye users ke liye. Median bharna kyun galat hai?

## Project 4: Data Safai aur Jaanch Kit

**Goal:** Ek chhoti library banao jo gande grahak data ko jaanche, saaf kare, kharab rows alag rakhe, aur batae ki usne kya-kya badla. Same kit train aur live dono par chale. Data banaya hua hai.

**Kaise dikhega:**

```text
aaye 1030 | dohraye ... hataye | alag rakhe (quarantine) ... | bache ...
kya badla:
  sheher ek jaisa kiya      ...
  umar khaali bhari         ...
  kamai cap ki              ...
quarantine ke kaaran: {...}
jaanch: OK
```

**Niyam:**

- Data maker yeh hai:

```ml norun
import numpy as np
import pandas as pd

def ganda_data(n=1000, seed=5):
    rng = np.random.default_rng(seed)
    d = pd.DataFrame({
        "phone": [f"98{x:08d}" for x in rng.choice(10**8, n, False)],
        "umar": rng.integers(18, 70, n).astype(float),
        "sheher": rng.choice(["Delhi", " delhi", "DELHI", "Pune", "pune",
                              "Agra", "Aagra"], n),
        "kamai": rng.lognormal(10, 0.6, n).round(),
        "order": rng.poisson(3, n)})
    d.loc[rng.random(n) < 0.08, "umar"] = np.nan
    d.loc[rng.choice(n, 7, False), "umar"] = 999
    d.loc[rng.choice(n, 5, False), "kamai"] = -1
    d.loc[rng.choice(n, 9, False), "phone"] = "12345"
    return pd.concat([d, d.sample(30, random_state=0)], ignore_index=True)
```

- Koi row chup-chaap gayab na ho: aaye = dohraye + quarantine + bache.
- Median aur cap ki had sirf `fit` (train) mein seekho. `transform` naye data par wahi lagaye.
- 999 aur -1 khaali maane jaayein. Phone 10 ank ka na ho to quarantine.
- Har khaali umar ke saath `umar_khaali` flag.
- Kam se kam 4 pytest test.

**Steps:**

1. `Safai` class: `fit(d)`, `transform(d)` jo (saaf, quarantine, report) de.
2. Text aur phone ki safai alag chhote functions mein.
3. `jaanch(d)` jo saaf data par schema check kare aur gadbad ki list de.
4. Train par `fit`, ek alag seed ke "live" data par `transform`.
5. Test likho: ginti ka hisaab, had train wali, khaali input, naya sheher.

**Extra challenge:** Report mein train aur live ka farak jodo: khaali ka percent, median umar, har sheher ka hissa. Farak ek had se zyada ho to chetavni do. (Yeh Chapter 71 ke drift ki pehli seedhi hai.)
