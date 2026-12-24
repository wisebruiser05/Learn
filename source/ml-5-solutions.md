### Q22.1
`umar = bikne_ka_saal - bana_saal`, `size_per_kamra = size / kamre`, `naya_hai = umar < 5`. `daam / size` leak hai: usme jawab (daam) khud baitha hai. Haan, **aas-paas ke doosre** bike hue gharon ka purana rate theek hai.
### Q22.2
(a) Min-max: had 0-255 pakki hai. (b) Pehle log, phir standard; ya robust. (c) Standard. (d) Koi nahi.
### Q22.3
```ml
import numpy as np

class Standard:
    def fit(self, X):
        self.mean, s = X.mean(axis=0), X.std(axis=0)
        self.std = np.where(s == 0, 1, s)       # 1 se bhaag = kuch nahi
        return self
    def transform(self, X):
        return (X - self.mean) / self.std
    def inverse(self, Z):
        return Z * self.std + self.mean

X = np.array([[1.0, 7], [2, 7], [6, 7]])
s = Standard().fit(X)
print(s.transform(X).round(2).tolist())
print(np.allclose(s.inverse(s.transform(X)), X))
```
Ek hi value wala column 0 ban gaya. Use hata dena aur bhi achha hai.
### Q22.4
```ml
from sklearn.datasets import load_wine
from sklearn.model_selection import cross_val_score
from sklearn.neighbors import KNeighborsClassifier

d = load_wine(as_frame=True)
k = KNeighborsClassifier()
chhota = d.data.assign(proline=d.data.proline / 1000)
print("pehle:", cross_val_score(k, d.data, d.target).mean().round(2))
print("baad :", cross_val_score(k, chhota, d.target).mean().round(2))
print(d.data.std().nlargest(3).round(1).to_dict())
```
Ab doori mein magnesium aur alcalinity ki chalti hai. Ek ko chhota karna kaafi nahi, **sabko** ek paimaane par lao.
### Q22.5
Har row akele: BMI, log. Train se seekhna: mean se scaling, median bharna, percentile rank (kis logon mein rank? train ke).
### Q23.1
(a) One-hot. (b) Ordinal, kram khud batao. (c) Target encoding ya frequency; gradient boosting mein seedhi category bhi de sakte ho (Chapter 44). (d) Ek 0/1 column. (e) Hashing, ya URL ke hisse (domain) nikaal kar.
### Q23.2
```ml
import pandas as pd
train = pd.Series(["Delhi", "Delhi", "Pune", "Delhi", "Agra"])
hissa = train.value_counts(normalize=True)
print(pd.Series(["Delhi", "Agra", "Surat"]).map(hissa).fillna(0).tolist())
```
Khatra: Pune aur Agra ka hissa same (0.2) hai, to model dono ko ek hi samjhega.
### Q23.3
```ml
def naram(jod, ginti, poora, m=10):
    return (jod + m * poora) / (ginti + m)

poora = 0.10
print("2 baar, dono haan  :", round(naram(2, 2, poora), 2), "(seedha 1.0)")
print("200 baar, 60 haan  :", round(naram(60, 200, poora), 2),
      "(seedha 0.3)")
```
Do baar aayi category par bharosa nahi kiya, 200 baar aayi par kiya.
### Q23.4
Laal, hara, neela mein laal = 0, hara = 0 to neela pakka 1. Teesra column nayi baat nahi batata. Bina regularization wali linear regression mein iss se weight uljhate hain (Chapter 26 ka multicollinearity). Ridge, tree, KNN mein zaroorat nahi. `drop` karoge to anjaan category aur hatayi hui category ek jaisi (sab 0) dikhengi.
### Q23.5
```ml
import hashlib
from collections import Counter

dabba = Counter(int(hashlib.md5(f"naam{i}".encode()).hexdigest(), 16) % 64
                for i in range(1000))
print("dabbe jinme ek se zyada:", sum(v > 1 for v in dabba.values()))
print("sabse bhara:", max(dabba.values()), "| sabse khaali:",
      min(dabba.values()))
```
Alag naam ek hi feature share karte hain, to model unhe alag nahi kar sakta. Dabbe badhao (2 ki power, jaise 1024). Python ka apna `hash()` mat lo: har baar program chalane par text ka hash badal jaata hai.
### Q24.1
```ml
import numpy as np
v = np.array([0, 3, 40, 900, 2_000_000])
z = np.log1p(v)
print(z.round(2), np.expm1(z).round().astype(int))
```
`log(0)` minus infinity hai. `log1p` 0 ko 0 rakhta hai.
### Q24.2
(b) aur (d) par haan: guna ka farak, lambi poonch. (a) Nahi: 0 Celsius asli zero nahi, minus bhi hota hai. (c) Nahi: 0-100 ki had hai. (e) Nahi: `aaj - saal` lo.
### Q24.3
`karz / kamai`: kitna bojh hai. `EMI / mahine ki kamai`: har mahine kitna kat jaata hai. `karz / EMI`: kitne mahine baaki (lagbhag, byaaj chhod kar). Kamai 0 ho to khaali, aur ek flag.
### Q24.4
```ml
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import KBinsDiscretizer

rng = np.random.default_rng(0)
u = rng.uniform(5, 85, 200)[:, None]
k = 0.05 * (u.ravel() - 40) ** 2 + rng.normal(0, 15, 200)
cv = KFold(5, shuffle=True, random_state=0)
for n in (3, 10, 50, 100):
    m = make_pipeline(KBinsDiscretizer(n), LinearRegression())
    print(f"{n} dabbe: train {m.fit(u, k).score(u, k):.2f} "
          f"| CV {cross_val_score(m, u, k, cv=cv).mean():.2f}")
```
Train badhta jaata hai, CV ek jagah ke baad girta hai: ek dabbe mein 2-4 log bache to unka shor hi yaad ho gaya. 300 dabbe to 200 rows mein ban hi nahi sakte, isliye 100 tak dikhaya.
### Q24.5
```ml
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

class Ratio(TransformerMixin, BaseEstimator):
    def __init__(self, upar, neeche, had=0.99):
        self.upar, self.neeche, self.had = upar, neeche, had
    def _r(self, X):
        return X[self.upar] / X[self.neeche].replace(0, np.nan)
    def fit(self, X, y=None):
        self.cap_ = self._r(X).quantile(self.had)
        return self
    def transform(self, X):
        return self._r(X).clip(upper=self.cap_).to_frame("ratio")

d = pd.DataFrame({"karz": [5, 10, 20, 9], "kamai": [50, 50, 50, 0]})
r = Ratio("karz", "kamai").fit(d)
live = pd.DataFrame({"karz": [900, 1], "kamai": [1, 0]})
print("had:", round(r.cap_, 3), "| live:",
      r.transform(live).ratio.round(3).tolist())
```
Khaali yahin nahi bhara: woh agla kadam (imputer) karega. Ek kadam, ek kaam.
### Q25.1
```ml
import pandas as pd
t = pd.Timestamp("2026-01-25 20:00", tz="UTC").tz_convert("Asia/Kolkata")
print(t, "|", t.day_name(), t.hour)
```
UTC mein ravivar tha, India mein somvar aur 26 January ki chhutti! Timezone bhoolte to dono feature galat.
### Q25.2
```ml
import numpy as np
def gol(d):
    k = 2 * np.pi * d / 7
    return np.array([np.sin(k), np.cos(k)])
din = {"som": 0, "guru": 3, "ravi": 6}
for a, b in [("som", "ravi"), ("som", "guru")]:
    print(a, b, np.linalg.norm(gol(din[a]) - gol(din[b])).round(2))
```
### Q25.3
```ml
def features(t):
    akshar = [c for c in t if c.isalpha()]
    return {"lambai": len(t), "shabd": len(t.split()), "!": t.count("!"),
            "ank": sum(c.isdigit() for c in t),
            "BADE": round(sum(c.isupper() for c in akshar)
                          / max(len(akshar), 1), 2)}

for t in ["BAHUT KHARAB!!! 2 ghante late", "theek hai", ""]:
    print(features(t))
```
### Q25.4
```ml
import pandas as pd
o = pd.DataFrame({"grahak": [1, 2, 1, 1], "din": pd.to_datetime(
    ["2026-01-01", "2026-01-03", "2026-01-11", "2026-01-12"])})
o = o.sort_values(["grahak", "din"])
o["pichhle_se_din"] = o.groupby("grahak").din.diff().dt.days
o["pehla_order"] = o.pichhle_se_din.isna().astype(int)
print(o.to_string(index=False))
```
Pehle order par khaali chhodo aur flag lagao. 0 likhoge to matlab banega "aaj hi dobara aaya".
### Q25.5
```ml
import numpy as np

sheher = {"Delhi": (28.61, 77.21), "Mumbai": (19.08, 72.88),
          "Kolkata": (22.57, 88.36), "Chennai": (13.08, 80.27),
          "Bengaluru": (12.97, 77.59), "Hyderabad": (17.39, 78.49),
          "Pune": (18.52, 73.86), "Jaipur": (26.91, 75.79),
          "Lucknow": (26.85, 80.95), "Agra": (27.18, 78.01)}
naam, P = list(sheher), np.radians(list(sheher.values()))

def paas(lat, lon):
    a, b = np.radians([lat, lon])
    h = (np.sin((P[:, 0] - a) / 2) ** 2
         + np.cos(a) * np.cos(P[:, 0]) * np.sin((P[:, 1] - b) / 2) ** 2)
    km = 2 * 6371 * np.arcsin(np.sqrt(h))
    return naam[km.argmin()], round(float(km.min()))

print(paas(27.5, 77.7), paas(18.9, 73.2))
```
Seedha lat/lon linear model ke liye bekaar hai: "jitna uttar utna mehnga" jaisa niyam sach nahi hota. Tree inhe chaukor tukdon mein kaat leta hai, phir bhi "metro se doori" jaisi cheez zyada saaf bolti hai.
### Q26.1
Interaction: `doori x bheed ka samay` (traffic mein har km mehnga), `baarish x bike` (car par asar kam). Aggregate: is dukaan ka pichhle 30 din ka average taiyaari samay, is ilaake mein pichhle ghante ke order. Dono aggregate sirf **pichhle** data se.
### Q26.2
```ml
import numpy as np
from sklearn.datasets import load_wine
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split

d = load_wine(as_frame=True)
a, b, ya, yb = train_test_split(d.data, d.target, test_size=0.4,
                                stratify=d.target, random_state=0)
m = RandomForestClassifier(100, max_depth=3, random_state=0).fit(a, ya)

def khud(m, X, y, baar=50):
    rng, asli = np.random.default_rng(0), m.score(X, y)
    out = {}
    for c in X:
        s = [m.score(X.assign(**{c: rng.permutation(X[c])}), y)
             for _ in range(baar)]
        out[c] = asli - np.mean(s)
    return out

k = khud(m, b, yb)
s = permutation_importance(m, b, yb, n_repeats=50, random_state=0)
s = dict(zip(b, s.importances_mean))
for c in sorted(k, key=k.get)[::-1][:4]:
    print(f"{c:<16} khud {k[c]:.3f}  sklearn {s[c]:.3f}")
```
Number thode alag, kyunki phentna alag hua. Kram lagbhag wahi.
### Q26.3
```ml
from sklearn.datasets import load_wine
from statsmodels.stats.outliers_influence import variance_inflation_factor

X = load_wine(as_frame=True).data.iloc[:, :7]
for i, c in enumerate(X):
    sahi = variance_inflation_factor(X.values, i)
    kachcha = variance_inflation_factor(X.values, i, standardize=False)
    print(f"{c:<18} {sahi:5.1f}   bina center kiye {kachcha:6.1f}")
```
Center kiye bina VIF jhootha aur bahut bada aata hai: `alcohol` hamesha 11-15 hai, to "0 se door hona" hi rishta lagne lagta hai. Sahi wale mein sirf total_phenols aur flavanoids thode upar hain, 5 se neeche. Naya statsmodels columns ko khud center karta hai (`standardize=True`). Purane version mein yeh nahi tha, isliye bahut se code mein pehle `add_constant` dikhega. Kaunsa version hai, yeh dekh lo.
### Q26.4
```ml
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.feature_selection import SelectKBest, mutual_info_regression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import Pipeline

r = np.random.default_rng(0)
X = pd.DataFrame(r.normal(size=(1500, 10)))
y = 2 * X[0] + 1.5 * X[1] ** 2 + 2 * X[2] * X[3] + r.normal(0, 0.5, 1500)
mi = lambda X, y: mutual_info_regression(X, y, random_state=0)
p = Pipeline([("chuno", SelectKBest(mi)),
              ("m", HistGradientBoostingRegressor(max_iter=80,
                                                  random_state=0))])
for k in (1, 3, 5, 10):
    p.set_params(chuno__k=k)
    print(k, cross_val_score(p, X, y).mean().round(3))
```
Column 2 aur 3 sirf saath mein bolte hain. Filter ek-ek ko akela dekhta hai, isliye unhe shor se neeche rakh sakta hai. Yahan `k=5` par bhi score poore 10 se kaafi kam hai: filter ne kaam ki cheez phenk di. Chhantai ke baad hamesha "sab rakha" se milao.
### Q26.5
Ek: ek hi value wale, 60% se zyada khaali, aur ek jaise (correlation 0.95+) hatao. Do: kaam ke jaankar ke saath baith kar 20-30 chuno. Teen: Ridge ya Lasso cross-validation ke saath, selection pipeline ke andar. 200 rows par bada model ratega.
### Q27.1
Pehle imputer, phir scaler, aur text column alag raaste par. `ColumnTransformer([("num", make_pipeline(SimpleImputer(), StandardScaler()), num_cols), ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols)])`. (sklearn ka `StandardScaler` khaali ko chhod kar chal jaata hai, par text par crash karega.)
### Q27.2
```ml
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

def per_order(X):
    return X.assign(per_order=X.kharch / X.order)

d = pd.DataFrame({"kharch": [100.0, 900, 400], "order": [1, 3, 4]})
print(FunctionTransformer(per_order).transform(d).per_order.tolist())
print(make_pipeline(FunctionTransformer(per_order), StandardScaler())
      .fit_transform(d).shape)
```
Class tab chahiye jab train se kuch **yaad** rakhna ho: clip ki had, median, average. `lambda` mat do: `joblib` use save nahi kar paata.
### Q27.3
Scaling zaroori nahi. Median bharna bhi nahi, khaali khud sambhalta hai. Sheher ko `OrdinalEncoder` ya seedhe category (`categorical_features="from_dtype"`) bana sakte ho. Rakhna hai: `per_order` ratio, `dukaan` ki encoding, aur nayi category ka raasta.
### Q27.4
```ml file=chhoti_dor.py
import numpy as np
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

def data(n=200, seed=0):
    r = np.random.default_rng(seed)
    d = pd.DataFrame({"umar": r.normal(40, 10, n),
                      "sheher": r.choice(["Delhi", "Pune"], n)})
    return d, (d.umar + r.normal(0, 5, n) > 40).astype(int)

def dor():
    return make_pipeline(make_column_transformer(
        (make_pipeline(SimpleImputer(), StandardScaler()), ["umar"]),
        (OneHotEncoder(handle_unknown="ignore"), ["sheher"])),
        LogisticRegression())
```
```ml pytest
import numpy as np
import pandas as pd
import pytest
from chhoti_dor import data, dor

@pytest.fixture(scope="module")
def m():
    return dor().fit(*data())

def test_row_ginti(m):
    X, _ = data(37, 1)
    assert m[:-1].transform(X).shape[0] == 37

def test_khaali_aur_naya(m):
    X = pd.DataFrame({"umar": [np.nan], "sheher": ["Surat"]})
    assert 0 <= m.predict_proba(X)[0, 1] <= 1

def test_akela_ya_saath_jawab_same(m):
    X, _ = data(100, 2)
    saath = m.predict_proba(X)
    akela = np.vstack([m.predict_proba(X.iloc[[i]]) for i in range(100)])
    np.testing.assert_allclose(saath, akela)
```
### Q27.5
Ek: 100 live requests ka kachcha data aur server ke banaye features save karo. Do: wahi kachcha data training wali pipeline se guzaaro. Teen: column dar column milao, jahan farak ho wahan code dekho (unit, log, timezone, khaali, kram). Chaar: sab same nikle to skew nahi hai; tab leakage (Chapter 20) ya badli hui duniya (Chapter 71) dekho.
### R5.1
Chahiye: KNN aur SVM (doori par chalte hain), neural network ya regularized linear (weight aur gradient paimaane par tike). Nahi: decision tree, random forest, gradient boosting: woh sirf "itne se bada?" poochte hain.
### R5.2
One-hot: koi jhootha kram nahi; 5000 columns. Ordinal: ek column; jhootha kram, linear mein bekaar. Target: ek column mein poori khabar; leak ka khatra. Hashing: nayi value par bhi chalta hai; takraav, aur samjhana mushkil.
### R5.3
Dukaan "X" ek hi baar aayi aur uska `y` = 1. Seedha average = 1, yani feature mein jawab likha hai. Cross-fitting mein X ka average baaki hisson se aata hai, jahan X hai hi nahi, to poora average milta hai. Model ratne se bach gaya.
### R5.4
```ml
import numpy as np
def gol(x, ghera):
    k = 2 * np.pi * np.asarray(x) / ghera
    return np.column_stack([np.sin(k), np.cos(k)])
m = gol([12, 1, 6], 12)
print("Dec-Jan:", np.linalg.norm(m[0] - m[1]).round(2),
      "| Dec-Jun:", np.linalg.norm(m[0] - m[2]).round(2))
```
### R5.5
"Dono ek hi baat bolte hain, isliye importance bant gayi. Ek hatao, dobara naapo, tab doosre ka asli number dikhega. Dono hataaye to shayad sabse kaam ki khabar chali jaaye."
### R5.6
Train: `fit_transform` (ya pipeline ka `fit`). Validation: sirf `transform`. Live: sirf `transform`, save ki hui file se.
### R5.7
Pichhle saal us din grahak ke 2 order the, aaj 40 hain. 40 mein woh order bhi hain jo label ke **baad** aaye: bhavishya ka leak. Har label ki tareekh tak ki ginti lo (`merge_asof`, ya us din tak ka count).
### R5.8
`ghanta_sin`, `ghanta_cos`, `weekend`, `chhutti`, `bheed_ka_samay` (12-14, 19-21), `mahine ke pehle 5 din` (tankhwah). Aur: pichhle ek ghante ke order ki ginti.
### P5
```ml file=delivery.py
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import StandardScaler, TargetEncoder

def delivery_banao(n=6000, seed=3):
    r = np.random.default_rng(seed)
    kab = (pd.Timestamp("2026-01-01")
           + pd.to_timedelta(np.sort(r.uniform(0, 90 * 24 * 60, n)), "min"))
    duk = r.integers(0, 60, n)
    dlat, dlon = r.normal(28.6, .05, 60), r.normal(77.2, .05, 60)
    d = pd.DataFrame({
        "kab": kab.floor("min"), "dukaan": duk.astype(str),
        "dukaan_lat": dlat[duk], "dukaan_lon": dlon[duk],
        "ghar_lat": dlat[duk] + r.normal(0, .02, n),
        "ghar_lon": dlon[duk] + r.normal(0, .02, n),
        "cheezein": r.integers(1, 9, n),
        "note": r.choice(["", "jaldi bhejo", "gate par phone karna",
                          "lift kharab hai, 4th floor", "extra chatni"], n,
                         p=[.5, .15, .15, .1, .1])})
    km = 111 * np.hypot(d.ghar_lat - d.dukaan_lat,
                        0.88 * (d.ghar_lon - d.dukaan_lon))
    h = d.kab.dt.hour
    bheed = np.exp(-((h - 20) ** 2) / 6) + .5 * np.exp(-((h - 13) ** 2) / 4)
    d["minute"] = (8 + 4 * km * (1 + .6 * bheed) + 1.5 * d.cheezein
                   + 10 * bheed + r.normal(0, 5, 60)[duk]
                   + 6 * d.note.str.contains("lift") + r.normal(0, 4, n))
    d["deliver_hua"] = d.kab + pd.to_timedelta(d.minute, "min")
    d.loc[r.random(n) < .06, "cheezein"] = np.nan
    return d.round({"minute": 1})

def haversine(a, b, c, d):
    a, b, c, d = map(np.radians, (a, b, c, d))
    h = np.sin((c - a) / 2) ** 2 + np.cos(a) * np.cos(c) * np.sin(
        (d - b) / 2) ** 2
    return 2 * 6371 * np.arcsin(np.sqrt(h))

class Naye(TransformerMixin, BaseEstimator):
    """saare naye columns; 'bheed' train ke ghante-average se seekha"""
    def fit(self, X, y):
        y = pd.Series(np.asarray(y), index=X.index)
        avg = y.groupby(X.kab.dt.hour).mean()
        self.bheed_ = (avg - avg.min()) / (avg.max() - avg.min())
        return self
    def transform(self, X):
        h, km = X.kab.dt.hour, haversine(X.dukaan_lat, X.dukaan_lon,
                                         X.ghar_lat, X.ghar_lon)
        bheed = h.map(self.bheed_).fillna(self.bheed_.mean())
        return X.assign(
            km=km, sin=np.sin(2 * np.pi * h / 24),
            cos=np.cos(2 * np.pi * h / 24), bheed=bheed,
            weekend=(X.kab.dt.day_of_week >= 5).astype(int),
            lift=X.note.str.contains("lift").astype(int), km_bheed=km * bheed)

GROUPS = {
    "kachche columns": ["dukaan_lat", "dukaan_lon", "ghar_lat", "ghar_lon",
                        "cheezein"],
    "+ doori": ["km"],
    "+ samay": ["sin", "cos", "bheed", "weekend"],
    "+ dukaan": ["dukaan"],
    "+ note ka text": ["lift"],
    "+ km x bheed": ["km_bheed"],
}
MODELS = {"ridge": lambda: Ridge(),
          "histgb": lambda: HistGradientBoostingRegressor(random_state=0)}

def dor(cols, model):
    num = [c for c in cols if c != "dukaan"]
    parts = [("num", make_pipeline(SimpleImputer(strategy="median"),
                                   StandardScaler()), num)]
    if "dukaan" in cols:
        parts.append(("duk", TargetEncoder(
            target_type="continuous",
            cv=KFold(5, shuffle=True, random_state=0)), ["dukaan"]))
    return Pipeline([("naye", Naye()), ("cols", ColumnTransformer(parts)),
                     ("model", MODELS[model]())])
```
```ml
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error as mae
from delivery import GROUPS, MODELS, delivery_banao, dor

d = delivery_banao()
# deliver_hua leak hai: delivery khatam hone par hi pata chalta hai
X, y = d.drop(columns=["minute", "deliver_hua"]), d.minute
n = len(d); i, j = int(.6 * n), int(.8 * n)
tr, va, te = slice(0, i), slice(i, j), slice(j, n)
print(f"train {i} | validation {j - i} | test {n - j} (samay se baanta)")

g = mae(y[va], np.full(j - i, y[tr].median()))
print(f"{'':<18}{'ridge':>7}{'histgb':>8}   (galti, minute)")
print(f"{'bewakoof (median)':<18}{g:>7.2f}{g:>8.2f}")
cols, sab = [], {}
for naam, naye in GROUPS.items():
    cols = cols + naye
    for m in MODELS:
        p = dor(cols, m).fit(X[tr], y[tr]).predict(X[va])
        sab[naam, m] = (mae(y[va], p), cols)
    print(f"{naam:<18}{sab[naam, 'ridge'][0]:>7.2f}"
          f"{sab[naam, 'histgb'][0]:>8.2f}")

chuna = min(sab, key=lambda k: sab[k][0])
print("Chuna:", chuna[1], "|", chuna[0], "tak")
m = dor(sab[chuna][1], chuna[1]).fit(X[:j], y[:j])
galti = np.abs(y[te] - m.predict(X[te]))
print(f"Test (ek baar): galti {galti.mean():.2f} minute | "
      f"10 minute ke andar {(galti < 10).mean():.1%}")

pi = permutation_importance(m, X[te], y[te], n_repeats=5, random_state=0,
                            scoring="neg_mean_absolute_error")
print("\ncolumn phentne par galti kitni badhi (minute):")
print(pd.Series(pi.importances_mean, X.columns).sort_values()
      .iloc[::-1].round(2).to_string())
```
**Extra challenge ka jawab:** haan. Interaction dete hi Ridge 3.41 par aa gaya aur HistGradientBoosting (3.58) se thoda aage nikla. Sahi feature mile to seedha model bhi kaafi hota hai.

Lat aur lon phentne se galti sabse zyada badhi, kyunki `km` unhi se banta hai: model sabse zyada **doori** par tika hai, phir dukaan aur samay par.

Bata do ki `deliver_hua` kyun hataya: usme jawab chhupa hai aur order lete waqt woh khaali hota hai. Galti 4 ka shor data mein daala hi gaya tha, isliye average galti lagbhag 3.2 minute se neeche koi model nahi ja sakta (normal shor ka average absolute 0.8 x std hota hai). Isse pata chalta hai ki aur mehnat ka fayda kitna bacha hai. Asli duniya mein yeh farsh pata nahi hota.
