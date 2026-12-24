### Q16.1
(a) Selection bias: jo gym nahi jaate unse poocha hi nahi. (b) Survivorship bias: wahi 5 niyam maanne wali hazaron band companies list mein nahi hain. (c) Label bias: model manager ki purani pasand-napasand seekh lega.
### Q16.2
```ml
import pandas as pd

def jaancho(d, schema):
    gadbad = []
    for c, r in schema.items():
        if r.get("unique") and (n := d[c].dropna().duplicated().sum()):
            gadbad.append(f"{c}: {n} value dohrayi hui")
    return gadbad

d = pd.DataFrame({"id": [1, 2, 2, 3, 3, 3]})
print(jaancho(d, {"id": {"unique": True}}))
```
Khaali ko pehle hata diya, warna do `NaN` bhi dohraav gine jaate.
### Q16.3
```ml
from collections import Counter

photo = [["kutta", "kutta", "billi"], ["billi"] * 3,
         ["kutta", "billi", "gaay"], ["gaay", "gaay", "gaay"],
         ["billi", "kutta", "billi"], ["gaay", "kutta", "billi"]]
for i, v in enumerate(photo):
    label, n = Counter(v).most_common(1)[0]
    print(i, label if n >= 2 else "dobara dekho", f"({n}/3)")
```
2/3 wale bhi sambhal kar rakho: model ki galti aksar inhi par hoti hai.
### Q16.4
"Review mein koi saaf tareef ya saaf shikayat na ho to **neutral** lagao." "Shak ho to andaza mat lagao, 'pata nahi' chuno aur ek line kaaran likho." Phir 50 example dono se dobara karwao aur kappa dekho.
### Q16.5
Ek example (kirane ki delivery): `doori_km` | km, seedhi line | map service | order lete waqt | pata nahi mila. `samay` | minute | delivery app | **delivery ke baad** (yeh label hai) | order cancel. `barish` | haan/na, andaza | mausam service | order lete waqt | service band thi. Isi tarah baaki do. "Kab pata chalta hai" wala khaana leakage pakadta hai.
### Q17.1
```ml
import pandas as pd
from sklearn.datasets import load_wine

d = load_wine(as_frame=True).data
t = pd.DataFrame({"min": d.min(), "max": d.max(),
                  "tedha": d.skew().round(2)})
print(t.sort_values("tedha", ascending=False).head(4))
print("sabse bada max:", d.max().idxmax(), d.max().max())
```
Magnesium aur malic_acid sabse tedhe hain. Scaling chahiye: proline 1680 tak jaata hai aur kai column 1 ke aas-paas hain.
### Q17.2
```ml
import pandas as pd

def ishaare(d):
    out = []
    for c in d:
        alag, khaali = d[c].nunique(), d[c].isna().mean()
        if khaali > 0.5:
            out.append(f"{c}: {khaali:.0%} khaali")
        if alag == len(d) and not pd.api.types.is_float_dtype(d[c]):
            out.append(f"{c}: ID jaisa, feature mat banao")
        if alag <= 1:
            out.append(f"{c}: ek hi value, bekaar")
    return out

d = pd.DataFrame({"id": [1, 2, 3, 4], "desh": ["IN"] * 4,
                  "note": [None, None, None, "x"], "umar": [9, 9, 8, 7]})
print(*ishaare(d), sep="\n")
```
`note` do baar aaya, dono baatein sach hain.
### Q17.3
```ml
import numpy as np
import pandas as pd

rng = np.random.default_rng(0)
n = 1200                                  # chapter wale data ka chhota roop
size, mahina = rng.lognormal(6.6, 0.4, n), rng.integers(1, 13, n)
d = pd.DataFrame({"mahina": mahina,
                  "kiraya": 8000 + 14 * size + rng.normal(0, 2500, n)})
t = d.groupby("mahina").kiraya.agg(["median", "size"]).round()
print(t.T.astype(int).to_string())
print("mahinon ka farak:", int(t["median"].max() - t["median"].min()),
      "| poore data ka IQR:",
      int(d.kiraya.quantile(.75) - d.kiraya.quantile(.25)))
```
Farak hai, par upar-neeche bina kisi tarteeb ke, aur har mahine mein lagbhag 100 hi ghar hain. Yeh kismat lagti hai, aur sach mein data banate waqt mahine ka koi asar rakha hi nahi tha. Asli data mein do saal ka data dekho: wahi mahine dono saal upar hain kya?
### Q17.4
Column hatao. Yeh tareekh tabhi bharti hai jab grahak **ja chuka** hai, yani yeh jawab hi hai. Khaali = nahi gaya. Isse banaya koi feature (`din_baaki`) bhi hatao.
### Q17.5
Random split mein ek hi grahak ki rows train aur test dono mein chali jaayengi. Model grahak ko pehchaan kar jawab dega, number jhootha achha aayega. Aur 40 rows wala grahak 1 row wale se 40 guna zyada asar daalega. Group split karo, ya ek grahak ki ek row banao.
### Q18.1
(a) MCAR (jab tak battery garmi mein zyada khatam na hoti ho!). (b) MNAR: zyada peene wale zyada chhupate hain. (c) MAR: khaali hona phone ke model se samajh aata hai.
### Q18.2
`order_ginti` mein 0: na milne ka matlab sach mein zero order. Tareekh mein koi asli tareekh mat bharo. "Kitne din pehle" ko khaali chhodo ya ek bahut badi value do, aur `kabhi_order_nahi` flag lagao.
### Q18.3
```ml
import numpy as np
from sklearn.datasets import load_wine
from sklearn.impute import KNNImputer, SimpleImputer
from sklearn.preprocessing import StandardScaler

def imputer_jaancho(X, imputer, hissa, seed=0):
    m = np.random.default_rng(seed).random(X.shape) < hissa
    B = imputer.fit_transform(np.where(m, np.nan, X))
    return np.sqrt(np.mean((B[m] - X[m]) ** 2)).round(2)

X = StandardScaler().fit_transform(load_wine().data)
for h in (0.05, 0.3, 0.6):
    print(h, "mean", imputer_jaancho(X, SimpleImputer(), h),
          "| KNN", imputer_jaancho(X, KNNImputer(), h))
```
Jitna zyada khaali, KNN ka fayda utna kam: padosi bhi adhoore hain.
### Q18.4
```ml
import pandas as pd
from sklearn.impute import SimpleImputer

d = pd.DataFrame({"rang": ["laal", None, "laal", "neela"]})
for s in (SimpleImputer(strategy="most_frequent"),
          SimpleImputer(strategy="constant", fill_value="pata nahi")):
    print(s.fit_transform(d).ravel().tolist())
```
"pata nahi" aksar behtar hai: khaali hone ki khabar bachi rehti hai. `most_frequent` tab jab khaali bahut kam hon.
### Q18.5
Do baatein: bache hue 15% ka target se rishta hai kya, aur khaali hona khud target se juda hai kya (flag bana kar dekho). Dono nahi to hatao. Yeh bhi poocho: kya column abhi naya shuru hua hai? Tab aage ka data bhara aayega.
### Q19.1
```ml
import numpy as np
x = np.array([10, 12, 11, 13, 12, 95.0])
z = (x - x.mean()) / x.std()
med = np.median(x)
rz = (x - med) / (1.4826 * np.median(np.abs(x - med)))
print("z:", z.round(1), "| pakda:", x[np.abs(z) > 3])
print("robust:", rz.round(1), "| pakda:", x[np.abs(rz) > 3])
```
### Q19.2
```ml
import numpy as np

class Cap:
    def fit(self, x):
        self.low, self.high = np.nanpercentile(x, [1, 99])
        return self
    def transform(self, x):
        return np.clip(x, self.low, self.high)

rng = np.random.default_rng(0)
c = Cap().fit(rng.normal(100, 10, 5000))
print("had:", round(c.low), round(c.high))
print(c.transform(np.array([50, 100, 900, np.nan])).round())
```
Khaali khaali hi raha, yeh sahi hai: cap ka kaam bharna nahi.
### Q19.3
```ml
import numpy as np
t = np.array([36.6, 98.0, 37.2, 100.4, 38.0])
f = t > 45
print(np.where(f, (t - 32) * 5 / 9, t).round(1), "| badle:", f.sum())
```
Unit ki galti ka ishara: histogram mein do alag pahaad, beech mein khaali.
### Q19.4
```ml
import difflib

SAHI, PURANA = ["bengaluru", "pune"], {"bangalore": "bengaluru"}
def theek(s):
    s = s.strip().lower()
    if m := difflib.get_close_matches(s, [*PURANA, *SAHI], n=1, cutoff=0.8):
        s = PURANA.get(m[0], m[0])
    return s.title()

print([theek(s) for s in ["Bangalore", "bengaluru", "Banglore",
                          "Pune", "pune ", "Nagpur"]])
```
Nagpur ko zabardasti nahi badla. `cutoff` chhota karoge to alag sheher bhi mil jaayenge, isliye badlaav ki list ek baar aankh se dekho.
### Q19.5
(a) Khaali banao, namumkin hai. (b) Rakho, asli hai; log lena madad karega. (c) Rakho, fraud model mein yahi to dhoondna hai. (d) Insaan itna click nahi karta, bot hai. Insaanon ke model se alag karo, par alag se gino.
### Q20.1
(a) Time split. (b) Group split, mareez ke hisaab se. (c) Random, stratify ke saath (tareekh ho to time split aur bhi achha). (d) Group split, **sheher** ke hisaab se: poora sheher test mein.
### Q20.2
Scaler ne test ka mean aur std dekh liya. Theek:
```ml
from sklearn.datasets import load_wine
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_wine(return_X_y=True)
a, b, ya, yb = train_test_split(X, y, stratify=y, random_state=0)
m = make_pipeline(StandardScaler(), LogisticRegression()).fit(a, ya)
print(round(m.score(b, yb), 3))
```
Scaling ka leak aksar chhota hota hai, par feature chunne aur target encoding ka bahut bada. Aadat ek hi rakho: sab pipeline mein.
### Q20.3
```ml
import pandas as pd

def leak_jaanch(train, test, key):
    return {"same_rows": len(train.drop_duplicates()
                             .merge(test.drop_duplicates())),
            "same_key": len(set(train[key]) & set(test[key]))}

a = pd.DataFrame({"user": [1, 1, 2, 3], "x": [5, 6, 7, 8]})
b = pd.DataFrame({"user": [3, 4, 2], "x": [9, 1, 7]})
print(leak_jaanch(a, b, "user"))
```
Yeh function training script mein `assert` ke saath rakho.
### Q20.4
Dawai bimari pata chalne ke **baad** di jaati hai: jawab ka doosra roop. Hospital ka naam: agar gambhir mareez ek bade hospital mein hi bheje jaate hain to model bimari nahi, hospital pehchaanega. Naye hospital mein bekaar.
### Q20.5
2 April ya usse pehle tak ke loan (1 July se 90 din peeche). Uske baad ke loan ka "default nahi hua" abhi pakka nahi. Unhe 0 maanoge to label hi galat ho jaayega.
### Q21.1
```ml
tp, bola, asli, n = 60, 150, 100, 10_000
fp, fn = bola - tp, asli - tp
print(f"accuracy {(n - fp - fn) / n:.1%}, precision {tp / bola:.0%}, "
      f"recall {tp / asli:.0%}")
print(f"'sab saaf' ki accuracy {(n - asli) / n:.1%}")
```
Bewakoof ki accuracy model se bhi zyada hai, phir bhi model hi kaam ka hai.
### Q21.2
```ml
import numpy as np

rng = np.random.default_rng(0)
P = np.array([[1, 1], [2, 1], [1, 2], [2, 2], [8, 8]], dtype=float)
i = 0
doori = np.linalg.norm(P - P[i], axis=1)
padosi = P[np.argsort(doori)[1:3]]            # 0 khud hai, use chhodo
q = padosi[rng.integers(2)]
naya = P[i] + rng.random() * (q - P[i])
print("se", P[i], "tak", q, "| naya", naya.round(2))
```
`[8, 8]` se naya banate to woh door tak khaali jagah mein bhi point bana deta. Yahi SMOTE ki kamzori hai.
### Q21.3
```ml
from imblearn.over_sampling import SMOTE
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score
from sklearn.model_selection import train_test_split

X, y = make_classification(6000, n_features=10, n_informative=5,
                           weights=[0.98], flip_y=0.02, random_state=3)
def ap(a, b, ya, yb):
    m = RandomForestClassifier(100, random_state=0).fit(a, ya)
    return average_precision_score(yb, m.predict_proba(b)[:, 1])

Xs, ys = SMOTE(random_state=0).fit_resample(X, y)
print("SMOTE pehle (galat):", round(ap(*train_test_split(
    Xs, ys, stratify=ys, random_state=0)), 2))
a, b, ya, yb = train_test_split(X, y, stratify=y, random_state=0)
a, ya = SMOTE(random_state=0).fit_resample(a, ya)
print("split pehle (sahi) :", round(ap(a, b, ya, yb), 2))
```
Galat tareeke mein do dhokhe ek saath: test mein train ke points ke "judwa" hain, aur test 50-50 ho gaya jo asli duniya nahi hai.
### Q21.4
```ml
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import (TunedThresholdClassifierCV,
                                     train_test_split)

X, y = make_classification(20_000, n_features=10, n_informative=5,
                           weights=[0.98], flip_y=0.005, random_state=3)
a, b, ya, yb = train_test_split(X, y, stratify=y, random_state=0)
m = TunedThresholdClassifierCV(LogisticRegression(), scoring="f1").fit(a, ya)
print("had:", round(float(m.best_threshold_), 2))
seedha = LogisticRegression().fit(a, ya)
print(f"F1: had 0.5 par {f1_score(yb, seedha.predict(b)):.2f}, "
      f"chuni had par {f1_score(yb, m.predict(b)):.2f}")
```
Yeh andar cross-validation se had chunta hai, isliye alag validation set nahi chahiye.
### Q21.5
Chance se sort karke upar ke 50 roz do. Metric **precision@50**: un 50 mein kitne asli nikle, aur recall@50: kul fraud ka kitna hissa pakda. Threshold rakhoge to kisi din 500 aayenge aur kisi din 5.
### R4.1
Ek row matlab kya? Har column kab bharta hai? Khaali ka kya matlab? Kaunse log ya din isme nahi hain? Beech mein tareeka kab badla? (Aur: ijaazat kis kaam ki hai?)
### R4.2
MCAR: us din machine kharab thi. MAR: jawan logon ki jaanch kam hoti hai, umar hamare paas hai. MNAR: jinhe lagta hai sugar zyada hai woh darr kar jaanch hi nahi karwate.
### R4.3
```ml
import re

def saaf_phone(s):
    d = re.sub(r"\D", "", str(s))
    if len(d) == 12 and d.startswith("91"):
        d = d[2:]
    elif len(d) == 11 and d.startswith("0"):
        d = d[1:]
    return d if re.fullmatch(r"[6-9]\d{9}", d) else None

for s in ["+91 98100-11111", "09810011111", "12345", None, "9810011111"]:
    print(s, "->", saaf_phone(s))
```
Sirf "aakhri 10 ank" lene se 15 ank ka kachra bhi sahi lagne lagta, isliye lambai bhi dekhi. (Niyam India ke mobile ke liye hai, simplified.)
### R4.4
Outlier khud mean aur std ko apni taraf kheench leta hai (masking), aur 10 rows mein z 3 se upar ja hi nahi sakta. MAD wala robust z ya IQR use karo.
### R4.5
Target leak: jawab ke baad wala column; ilaaj: "kab pata chalta hai" poochna. Contamination: poore data par scaling ya feature chunna; ilaaj: pipeline. Group ya dohraav leak: wahi insaan dono taraf; ilaaj: group split, pehle dohraav hatao.
### R4.6
Time se: pehle 4 mahine train, 5va validation, 6tha test. Sawaal "naye users par kaisa" hai to test ke users train mein na hon. Churn 1.5% hai, to har hisse mein kitne churn aaye yeh gino. Label pakka hone ka samay beech mein `gap` chhodo.
### R4.7
Precision kitni giri? PR-AUC badla kya? Wahi 85% recall purane model ka threshold neeche karke milta kya? SMOTE split ke baad lagaya tha? Test asli anupaat par hai?
### R4.8
Naya user kabhi aaya hi nahi, median bharoge to model maanega woh "10 din pehle aaya tha". Khaali ka matlab yahan "kabhi nahi" hai. `naya_user` flag lagao, aur value alag rakho.
### P4
```ml file=kit.py
import re
import numpy as np
import pandas as pd

NAAM = {"aagra": "Agra"}
COLS = ["phone", "umar", "sheher", "kamai", "order"]

def saaf_sheher(s):
    s = s.str.strip().str.lower()
    return s.map(NAAM).fillna(s.str.title())

def nakli_ko_khaali(d):
    return d.assign(umar=d.umar.where(d.umar.between(0, 110)),
                    kamai=d.kamai.where(d.kamai >= 0))

class Safai:
    def fit(self, d):
        d = nakli_ko_khaali(d).drop_duplicates()
        self.median_ = d[["umar", "kamai"]].median()
        self.cap_ = float(d.kamai.quantile(0.99))
        self.sheher_ = set(saaf_sheher(d.sheher).dropna())
        return self

    def transform(self, d):
        if gayab := set(COLS) - set(d):
            raise ValueError(f"column gayab: {sorted(gayab)}")
        r = {"aaye": len(d)}
        s = nakli_ko_khaali(d)
        sheher = saaf_sheher(s.sheher)
        naya = ~sheher.isin(self.sheher_)
        r["sheher ek jaisa kiya"] = int((sheher != s.sheher).sum())
        r["anjaan sheher"] = int(naya.sum())
        s = s.assign(sheher=sheher.mask(naya, "Anya"),
                     phone=s.phone.str.replace(r"\D", "", regex=True))
        dup = s.duplicated()
        r["dohraye"], s = int(dup.sum()), s[~dup]

        kharab = ~s.phone.str.fullmatch(r"\d{10}").astype(bool)
        alag = s[kharab].assign(kaaran="phone galat")
        s = s[~kharab].copy()

        s["umar_khaali"] = s.umar.isna().astype(int)
        r["umar khaali bhari"] = int(s.umar.isna().sum())
        r["kamai khaali bhari"] = int(s.kamai.isna().sum())
        s = s.fillna(self.median_.to_dict())
        r["kamai cap ki"] = int((s.kamai > self.cap_).sum())
        s["kamai"] = s.kamai.clip(upper=self.cap_)
        r["quarantine"], r["bache"] = len(alag), len(s)
        return s.reset_index(drop=True), alag, r

def jaanch(d):
    g = []
    if d.isna().any().any(): g.append("khaali bacha hai")
    if not d.umar.between(0, 110).all(): g.append("umar had se bahar")
    if (d.kamai < 0).any(): g.append("kamai minus")
    if d.phone.duplicated().any(): g.append("phone dohraya")
    return g

def farak(a, b, had=0.05):
    """train aur live: khaali aur sheher ke hisse ka farak"""
    out = []
    if abs(x := b.umar_khaali.mean() - a.umar_khaali.mean()) > had:
        out.append(f"umar khaali {x:+.0%}")
    h = (b.sheher.value_counts(normalize=True)
         .sub(a.sheher.value_counts(normalize=True), fill_value=0))
    out += [f"sheher {k} {v:+.0%}" for k, v in h.items() if abs(v) > had]
    return out
```
Ab data, aur train par `fit`, live par sirf `transform`:
```ml
import numpy as np
import pandas as pd
from kit import Safai, farak, jaanch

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

k = Safai().fit(ganda_data())
live = ganda_data(300, seed=9)
live.loc[:59, "sheher"] = "Surat"                  # naya sheher khula
saaf = {}
for naam, d in [("train", ganda_data()), ("live", live)]:
    saaf[naam], alag, r = k.transform(d)
    print(f"{naam}: aaye {r['aaye']} | dohraye {r['dohraye']} hataye | "
          f"quarantine {r['quarantine']} | bache {r['bache']}")
    assert r["aaye"] == r["dohraye"] + r["quarantine"] + r["bache"]
    for x in ("sheher ek jaisa kiya", "anjaan sheher", "umar khaali bhari",
              "kamai khaali bhari", "kamai cap ki"):
        print(f"  {x:<22}{r[x]}")
    print("  quarantine ke kaaran:", alag.kaaran.value_counts().to_dict())
    print("  jaanch:", jaanch(saaf[naam]) or "OK")
print("chetavni:", farak(saaf["train"], saaf["live"]))
```
```ml pytest
import numpy as np
import pandas as pd
import pytest
from kit import Safai, jaanch

def d(**k):
    base = {"phone": ["9810000001", "9810000002", "9810000003"],
            "umar": [20.0, 30.0, 40.0], "sheher": ["Delhi", " delhi", "Pune"],
            "kamai": [100.0, 200.0, 300.0], "order": [1, 2, 3]}
    return pd.DataFrame(base | k)

def test_koi_row_gayab_nahi():
    x = pd.concat([d(phone=["123", "9810000002", "9810000003"])] * 2)
    s, q, r = Safai().fit(d()).transform(x)
    assert (r["aaye"], r["dohraye"], len(q), len(s)) == (6, 3, 1, 2)

def test_median_train_ka_hi_lage():
    k = Safai().fit(d())
    s, _, _ = k.transform(d(umar=[np.nan, 80, 90]))
    assert s.umar[0] == 30 and s.umar_khaali.tolist() == [1, 0, 0]

def test_999_median_nahi_bigaadta():
    assert Safai().fit(d(umar=[20, 40, 999.0])).median_["umar"] == 30

def test_naya_sheher_crash_nahi():
    s, _, r = Safai().fit(d()).transform(d(sheher=["Surat", "Pune", None]))
    assert s.sheher.tolist() == ["Anya", "Pune", "Anya"]
    assert r["anjaan sheher"] == 2 and jaanch(s) == []

def test_column_gayab_ho_to_saaf_error():
    with pytest.raises(ValueError, match="kamai"):
        Safai().fit(d()).transform(d().drop(columns="kamai"))
```
Dhyan do: `transform` ke andar kahin `median()` ya `quantile()` nahi hai. Sab `fit` se aaya. Isliye wahi object `joblib` se save karke live server par chala sakte ho (Chapter 67). `farak` ne naya sheher pakad liya. Aur `jaanch` ne live mein ek aur cheez pakdi: "phone dohraya". Humne Surat sirf pehli 60 rows mein likha, isliye kuch phone do alag sheher ke saath aa gaye. Poori row same nahi thi, to `duplicated` ne nahi pakda. Asli kaam mein yahi hota hai: grahak ne sheher badla. Yahan insaan tay kare ki kaunsi row nayi hai. Asli kaam mein yeh chetavni kisi insaan ke phone par jaani chahiye.
