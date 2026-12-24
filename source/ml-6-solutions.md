### Q28.1
`0.04 * 1000 - 0.5 * 10 + 12 = 40 - 5 + 12 = 47` lakh. Umar ek saal badhi to 0.5 lakh, yaani 50 hazaar kam.
### Q28.2
```ml
import numpy as np

km     = np.array([1, 2, 3, 4, 5, 6])
kiraya = np.array([42, 53, 72, 84, 101, 113])
print("pehle:", np.polyfit(km, kiraya, 1).round(1))
print("baad :", np.polyfit(np.append(km, 7), np.append(kiraya, 400),
                           1).round(1))
```
Ek galat entry ne poori line kheench li, kyunki square badi galti ko bahut bada bana deta hai. Isliye pehle data dekho. Outlier rehne hi hon to `HuberRegressor` jaisa sakht-jaan model dekho.
### Q28.3
```ml
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(0)
size, umar = rng.uniform(400, 1500, 200), rng.uniform(0, 30, 200)
metro = rng.uniform(0.2, 8, 200)
daam = (10 + 0.05 * size - 0.4 * umar - 2 * metro
        + rng.normal(0, 4, 200))
Z = StandardScaler().fit_transform(np.column_stack([size, umar, metro]))
c = LinearRegression().fit(Z, daam).coef_
print(dict(zip(["size", "umar", "metro"], c.round(1).tolist())))
```
Ab matlab hai "feature ek std badhe to daam kitna badle". Size sabse upar hai, jabki pehle uska 0.05 sabse chhota dikhta tha.
### Q28.4
Kyunki coefficient sirf saath chalna batata hai. Ho sakta hai koi teesri cheez dono ko badha rahi ho, jaise achha ilaaka: wahan park bhi zyada, daam bhi zyada. Wajah pakki karne ke liye experiment chahiye.
### Q28.5
```ml
import numpy as np

size = np.array([400, 800, 1200, 1500])
daam = np.array([30, 50, 70, 85])
w, b = np.polyfit(size, daam, 1)

def andaza(s):
    if not size.min() <= s <= size.max():
        raise ValueError(f"size {size.min()}-{size.max()} ke beech do")
    return round(float(w * s + b), 1)

print(andaza(1000))
try:
    andaza(9000)
except ValueError as e:
    print("Error:", e)
```
### Q29.1
Batch 100: 1,000 kadam per epoch, 3 epoch mein 3,000. SGD: 1,00,000 per epoch, kul 3,00,000.
### Q29.2
```ml
import numpy as np

rng = np.random.default_rng(0)
X = rng.normal(size=(200, 2))
y = 4 + X @ [3, -2] + rng.normal(0, 1, 200)
A = np.column_stack([X, np.ones(200)])
w, purana = np.zeros(3), np.inf
for kadam in range(1, 10_001):
    e = A @ w - y
    loss = (e ** 2).mean()
    if purana - loss < 1e-4:
        break
    purana = loss
    w -= 0.05 * 2 * A.T @ e / 200
print("kadam", kadam, "| loss", loss.round(3), "| w", w.round(2))
```
`range` ki had bhi rakhi, taaki galat learning rate par loop hamesha na chale.
### Q29.3
```ml
import numpy as np

x, y = np.array([1., 2., 3.]), np.array([3., 5., 8.])
loss = lambda w: ((w * x - y) ** 2).mean()
w, h = 1.0, 1e-5
print("formula:", round((2 * x * (w * x - y)).mean(), 4))
print("numeric:", round((loss(w + h) - loss(w - h)) / (2 * h), 4))
```
Dono mil gaye to gradient sahi likha hai. Naya loss banao to yeh jaanch zaroor karo.
### Q29.4
Har row apni taraf kheenchti hai, isliye sabse neeche pahunch kar bhi kadam idhar-udhar girta hai. Ilaaj: learning rate ko dheere-dheere ghatao, ya batch bada karo.
### Q29.5
Formula: data chhota, features kam, linear model. Koi learning rate nahi chunna. Gradient descent: bahut badi table, ya aisa model jiska formula hi nahi (logistic, neural network), ya data tukdon mein aata ho.
### Q30.1
```ml
import numpy as np

a, p = np.array([10, 20, 30]), np.array([12, 18, 36])
e = a - p
print("MAE", round(abs(e).mean(), 2), "| RMSE",
      round((e ** 2).mean() ** 0.5, 2), "| R2",
      round(1 - (e ** 2).sum() / ((a - a.mean()) ** 2).sum(), 2))
```
Haath se: galtiyan 2, 2, 6. MAE = 10/3. Square: 4 + 4 + 36 = 44. Average se door: 100 + 0 + 100 = 200. R2 = 1 - 44/200 = 0.78.
### Q30.2
Ambulance: RMSE (ya quantile), kyunki ek bahut badi deri jaan le sakti hai. Mithai: MAE, kyunki har dabbe ka nuksaan barabar hai. Dono jagah galti ki asli keemat nikaal sako to sabse achha.
### Q30.3
Haan, naye data par ho sakta hai. Matlab "hamesha average bolo" bhi is model se behtar hai. Aksar wajah: overfitting, ya live data training se alag.
### Q30.4
```ml
import pandas as pd

def report(asli, andaza, group):
    d = pd.DataFrame({"asli": asli, "p": andaza, "group": group})
    d["galti"] = d.p - d.asli
    return d.groupby("group").galti.agg(
        rows="size", MAE=lambda g: g.abs().mean(), bias="mean")

print(report([10, 20, 30, 40], [12, 22, 25, 45], ["A", "A", "B", "B"]))
```
B ka bias 0 hai par MAE 5: ek baar zyada, ek baar kam. A ka bias +2: hamesha zyada bolta hai. Dono ka ilaaj alag hai.
### Q30.5
Ek number se pata nahi chalta kitna bharosa hai. Had se dukaandaar faisla kar sakta hai: grahak khona mehnga ho to 110 ke aas-paas banaye, bachi roti mehngi ho to 90 ke.
### Q31.1
Bias (underfitting): train bhi shor se bahut upar hai. Ilaaj: behtar feature jodo, ya thoda bada model (tree, boosting).
### Q31.2
Variance (overfitting). Ilaaj: aur data, ya chhota model, ya regularization, ya kam feature.
### Q31.3
```ml
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import root_mean_squared_error as rmse
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, SplineTransformer

rng = np.random.default_rng(4)
def data(n):
    x = rng.uniform(0, 6, n)
    return x[:, None], np.sin(x) * 3 + x + rng.normal(0, 0.6, n)
(Xtr, ytr), (Xva, yva) = data(25), data(200)
for naam, t in (("degree 4", PolynomialFeatures(4)),
                ("spline", SplineTransformer(n_knots=4))):
    m = make_pipeline(t, LinearRegression()).fit(Xtr, ytr)
    print(f"{naam:<9} {rmse(yva, m.predict(Xva)):.2f}")
```
Is baar degree 4 behtar nikla. Naya tareeka hamesha jeetega, yeh zaroori nahi: naap kar chuno. Spline chhote-chhote tukdon mein mudti hai, isliye lambe, kai modon wale rishte mein aksar kaam aati hai. Yahan sirf 25 rows hain, to doosre seed par nateeja badal bhi sakta hai.
### Q31.4
```ml
from sklearn.preprocessing import PolynomialFeatures

p = PolynomialFeatures(2).fit([[1, 2]])
print(p.get_feature_names_out(["a", "b"]).tolist())
print(p.transform([[2, 3]])[0])
```
`a b` wala column interaction hai: dono ka saath ka asar.
### Q31.5
Learning curve. Validation ki galti data badhne par abhi bhi gir rahi ho to haan. Seedhi ho gayi ho to data nahi, model ya feature badlo.
### Q32.1
(a) Lasso ya ElasticNet. (b) Ridge. (c) Poisson regression.
### Q32.2
```ml
import numpy as np
from sklearn.linear_model import LinearRegression, RidgeCV
from sklearn.metrics import root_mean_squared_error as rmse

rng = np.random.default_rng(0)
X = rng.normal(size=(900, 30))
y = 5 * X[:, 0] - 4 * X[:, 1] + 3 * X[:, 2] + rng.normal(0, 2, 900)
for n in (40, 400):
    for m in (LinearRegression(), RidgeCV(alphas=np.logspace(-2, 3, 30))):
        m.fit(X[:n], y[:n])
        print(n, type(m).__name__,
              round(rmse(y[400:], m.predict(X[400:])), 2))
```
Data zyada ho to weights khud hi sambhal jaate hain, lagaam ki zaroorat kam. Regularization ka asli fayda tab hai jab rows kam aur feature zyada hon.
### Q32.3
```ml
import numpy as np
from sklearn.linear_model import Ridge

rng = np.random.default_rng(0)
X = rng.normal(size=(50, 3)); y = X @ [2, 0, -1] + rng.normal(size=50)
a = 10
w = np.linalg.solve(X.T @ X + a * np.eye(3), X.T @ y)
print(w.round(4))
print(Ridge(alpha=a, fit_intercept=False).fit(X, y).coef_.round(4))
```
### Q32.4
```ml
import numpy as np
from sklearn.linear_model import Lasso

rng = np.random.default_rng(0)
X = rng.normal(size=(200, 2))
y = X[:, 0] + X[:, 1] + rng.normal(0, 0.1, 200)
print("same unit  :", Lasso(alpha=0.5).fit(X, y).coef_.round(4))
X[:, 0] *= 1000
print("ek x 1000  :", Lasso(alpha=0.5).fit(X, y).coef_.round(6))
```
Dono feature barabar zaroori the. Bade number wale ko chhota sa weight chahiye, isliye saza lagbhag lagi hi nahi. Doosre ko aadhi saza lagi. Unit badalne se insaaf badal gaya: isliye scale.
### Q32.5
Test se alpha chuna to test ka shor bhi chunaav mein ghus gaya. Phir test ka number asli duniya se achha dikhega. Chunna validation ya cross-validation se, test ant mein.
### R6.1
`w` = har km ka kiraya. `b` = baithte hi kitna. Residual = asli kiraya minus line ka kiraya. Least squares = woh line jisme in galtiyon ke square ka jod sabse kam ho.
### R6.2
Galtiyan `5, 5, 5, 5` aur `0, 0, 0, 20`. Dono ka MAE 5. RMSE pehle ka 5, doosre ka 10.
### R6.3
Features scale kiye? Learning rate bahut bada to nahi? Teesri: data mein pehle se `nan` to nahi?
### R6.4
Train aur validation paas hain, isliye overfitting nahi. Par baseline se bas thoda hi behtar hai: model ne lagbhag kuch nahi seekha. Behtar feature dhoondo.
### R6.5
```ml
import numpy as np
from sklearn.metrics import r2_score

def r2(a, p):
    a, p = np.asarray(a, float), np.asarray(p, float)
    kul = ((a - a.mean()) ** 2).sum()
    if kul == 0:
        raise ValueError("saari asli value same hain, R2 ka matlab nahi")
    return 1 - ((a - p) ** 2).sum() / kul

a, p = [3, 5, 8, 10], [2, 5, 9, 11]
print(round(r2(a, p), 4), round(r2_score(a, p), 4))
```
### R6.6
Lasso. Bharosa adhoora: jude hue features mein se ek chun leta hai, aur data badle to chunaav badal sakta hai. Alag-alag namoone par chala kar dekho kaunse har baar bachte hain.
### R6.7
Barabar phailaav wali shart. Daam jaisi cheez mein aam hai: galti percent mein barabar hoti hai. Target ka log le kar dekho, ya quantile se alag-alag chaudai ki had do.
### P6
```ml
import numpy as np
import pandas as pd
from sklearn.compose import (TransformedTargetRegressor,
                             make_column_transformer)
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression, RidgeCV
from sklearn.metrics import mean_absolute_error as mae
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

rng = np.random.default_rng(7)                  # banaya hua data
n = 600
d = pd.DataFrame({"umar": rng.uniform(0, 10, n).round(1),
                  "gear": rng.choice([1, 7, 21], n),
                  "brand": rng.choice(list("ABC"), n, p=[.5, .3, .2])})
naya = d.brand.map({"A": 6000, "B": 9000, "C": 15000}) + 150 * d.gear
d["daam"] = (naya * 0.82 ** d.umar
             * rng.lognormal(0, 0.12, n)).round(-1)

X, y = d.drop(columns="daam"), d.daam
Xb, Xte, yb, yte = train_test_split(X, y, test_size=0.2, random_state=0)
Xtr, Xva, ytr, yva = train_test_split(Xb, yb, test_size=0.25,
                                      random_state=0)

def pipe(model):
    return make_pipeline(make_column_transformer(
        (StandardScaler(), ["umar"]),
        (OneHotEncoder(handle_unknown="ignore"), ["gear", "brand"])),
        model)

alphas = np.logspace(-3, 3, 13)
models = {
    "baseline (median)": DummyRegressor(strategy="median"),
    "linear": pipe(LinearRegression()),
    "ridge": pipe(RidgeCV(alphas=alphas)),
    "log + ridge": TransformedTargetRegressor(
        pipe(RidgeCV(alphas=alphas)), func=np.log, inverse_func=np.exp),
}
score = {}
for naam, m in models.items():
    score[naam] = mae(yva, m.fit(Xtr, ytr).predict(Xva))
    print(f"{naam:<18} MAE {score[naam]:5.0f}")
chuna = min(score, key=score.get)
m = models[chuna]
print("Chuna:", chuna)

pv, pt = m.predict(Xva), m.predict(Xte)
had = np.quantile(abs(yva - pv), 0.9)           # rupaye wali had
pct = np.quantile(abs(yva - pv) / pv, 0.9)      # percent wali had
print(f"Test MAE {mae(yte, pt):.0f}")
for naam, h in (("rupaye", np.full(len(pt), had)), ("percent", pt * pct)):
    andar = (abs(yte - pt) <= h).mean()
    sasti = pt < np.median(pt)
    print(f"had {naam:<8} andar {andar:.0%} | sasti par +-{h[sasti].mean():.0f}"
          f", mehngi par +-{h[~sasti].mean():.0f}")
for b in "ABC":
    j = Xte.brand == b
    print(f"brand {b}: {j.sum():>2} cycle, MAE {mae(yte[j], pt[j]):.0f}")

def batao(umar, gear, brand):
    if not 0 <= umar <= 10 or gear not in (1, 7, 21) or brand not in "ABC":
        raise ValueError("yeh cycle training ki had ke bahar hai")
    p = m.predict(pd.DataFrame([[umar, gear, brand]], columns=X.columns))[0]
    return (f"Rs {p:.0f} (Rs {p * (1 - pct):.0f} se "
            f"Rs {p * (1 + pct):.0f})")

print("Cycle: 3 saal, 21 gear, brand A ->", batao(3, 21, "A"))
try:
    batao(80, 21, "A")
except ValueError as e:
    print("Error:", e)
```
Daam har saal **guna** hokar ghatta hai, jod-ghatao se nahi. Log lene par guna jod ban jaata hai, isliye seedhi line fit baithti hai. Yeh soch data dekh kar aati hai, model badal-badal kar nahi. Yaad rahe, data humne banaya hai: asli cycle ke data par number alag honge.
