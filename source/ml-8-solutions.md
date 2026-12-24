### Q41.1
800 train, 200 test, paanch baar. `12 * 5 = 60` fit, aur ant mein poore data par ek aur.
### Q41.2
```ml
import numpy as np

def folds(n, k, seed=0):
    kram = np.random.default_rng(seed).permutation(n)
    for te in np.array_split(kram, k):
        yield np.setdiff1d(kram, te), te

dekhe = []
for tr, te in folds(10, 3):
    print("train", tr, "test", np.sort(te))
    assert not set(tr) & set(te)
    dekhe += te.tolist()
print("har row ek hi baar test mein:", sorted(dekhe) == list(range(10)))
```
`array_split` bachi hui row khud baant deta hai (10 rows, 3 tukde: 4, 3, 3). `assert` se jaanch code ke saath hi rehti hai.
### Q41.3
(a) TimeSeriesSplit. (b) GroupKFold, group = kisaan. (c) StratifiedKFold. (d) KFold shuffle ke saath. Par ek hi building ke kai flat hon to group.
### Q41.4
```ml
import numpy as np
from sklearn.datasets import make_classification
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.model_selection import RepeatedStratifiedKFold, cross_val_score

X, y = make_classification(800, 15, n_informative=5, flip_y=0.1,
                           random_state=0)
cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=0)
a = cross_val_score(RandomForestClassifier(60, random_state=0), X, y,
                    cv=cv, n_jobs=2)
b = cross_val_score(ExtraTreesClassifier(60, random_state=0), X, y,
                    cv=cv, n_jobs=2)
print(f"A {a.mean():.3f} (std {a.std():.3f})  "
      f"B {b.mean():.3f} (std {b.std():.3f})")
f = b - a
print(f"farak {f.mean():+.3f}, B jeeta {(f > 0).sum()}, barabar "
      f"{(f == 0).sum()}, A jeeta {(f < 0).sum()} fold")
```
B ka average 0.009 zyada hai, par fold ka std hi 0.024-0.029 hai, aur 15 mein se 4 fold A jeeta, 2 barabar. "B shayad thoda behtar" kaho, "B behtar hai" nahi. Same fold par farak dekhne se fold ki mushkil kat jaati hai. Fold aapas mein azaad nahi hote (train rows saanjhi hain), isliye is par seedha t-test bhi zyada bharosa dikhata hai.
### Q41.5
```ml
import numpy as np
from sklearn.feature_selection import SelectKBest
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline

rng = np.random.default_rng(0)
X, y = rng.normal(size=(100, 2000)), np.tile([0, 1], 50)   # poora tukka
chune = SelectKBest(k=20).fit_transform(X, y)              # sab dekh kar
print("chhantai bahar :", cross_val_score(
    LogisticRegression(), chune, y, cv=5).mean().round(2))
print("chhantai andar :", cross_val_score(
    make_pipeline(SelectKBest(k=20), LogisticRegression()), X, y,
    cv=5).mean().round(2))
```
Data poora tukka hai! Bahar chhantai karne se 0.9 aa gaya, kyunki 2000 mein se 20 kismat wale feature test rows dekh kar chune gaye. Pipeline ke andar sach dikha.
### Q42.1
```ml
import numpy as np

for n in (10, 100, 10_000):
    print(n, round((1 - 1 / n) ** n, 3))
rng = np.random.default_rng(0)
j = rng.integers(0, 10_000, 10_000)
print("sach mein:", 1 - len(np.unique(j)) / 10_000)
```
Yeh `1/e` = 0.368 ke paas jaata hai. Isliye har ped kareeb 63% alag rows dekhta hai, 37% OOB.
### Q42.2
```ml
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier

X, y = make_classification(6000, 20, n_informative=6, flip_y=0.05,
                           random_state=3)
for n in (5, 20, 100, 400):
    rf = RandomForestClassifier(n, random_state=0, n_jobs=2)
    rf.fit(X[:1000], y[:1000])
    print(f"{n:>3} ped: test {rf.score(X[1000:], y[1000:]):.3f}")
```
Ped badhane se test number sudharta hai aur phir ruk jaata hai, girta nahi. Zyada ped se forest mein overfitting nahi badhti, sirf samay aur file ka size.
### Q42.3
Nahi. Patte par training ke kirayon ka average hai aur average sabse bade se upar nahi jaata. 40 hazaar ke neeche hi rahega.
### Q42.4
```ml
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance

rng = np.random.default_rng(0)
a, b = rng.normal(size=(2, 1500))
y = (a + 0.5 * b + rng.normal(0, 0.5, 1500) > 0).astype(int)
copy = a + rng.normal(0, 0.01, 1500)
for naam, X in (("a, b", np.column_stack([a, b])),
                ("a, b, a ki copy", np.column_stack([a, b, copy]))):
    rf = RandomForestClassifier(100, min_samples_leaf=5, max_features=1,
                                random_state=0, n_jobs=2)
    rf.fit(X[:1000], y[:1000])
    p = permutation_importance(rf, X[1000:], y[1000:], random_state=0)
    print(f"{naam:<16} andar {rf.feature_importances_.round(2)}  "
          f"permutation {p.importances_mean.round(2)}")
```
Andar wali importance `a` aur uski copy mein bant gayi (0.70 se 0.37 aur 0.37). Permutation bhi 0.33 se 0.11 gir gayi: ek ko phento to model doosri se kaam chala leta hai. `a` kam zaroori nahi hua! Jude hue feature ko saath mein phento, ya ek rakho.
### Q42.5
(1) Ek insaan ki kai rows: uski behen row ped ne dekhi thi. (2) Samay wala data: ped ne aage ka din dekh kar pichhla bataya. Dono mein GroupKFold / TimeSeriesSplit.
### Q43.1
Average 20, residual `[-10, 0, 10]`. Naye andaze: `[19, 20, 21]`. Agla ped `[-9, 0, 9]` par seekhega.
### Q43.2
Agle ped ko pichhle ki bachi galti chahiye, to line mein hi banenge. Library ek ped **ke andar** ka kaam (alag feature ki had dhoondna) baant kar tez hoti hai.
### Q43.3
```ml
import numpy as np
from sklearn.datasets import make_moons
from sklearn.metrics import accuracy_score, log_loss
from sklearn.tree import DecisionTreeRegressor

X, y = make_moons(800, noise=0.3, random_state=0)
Xtr, ytr, Xte, yte = X[:400], y[:400], X[400:], y[400:]
sig = lambda s: 1 / (1 + np.exp(-s))
s = np.zeros(400); st = np.zeros(400)          # score, chance nahi
for i in range(1, 101):
    t = DecisionTreeRegressor(max_depth=2, random_state=0)
    t.fit(Xtr, ytr - sig(s))                   # sach minus chance
    s += 0.5 * t.predict(Xtr); st += 0.5 * t.predict(Xte)
    if i in (1, 10, 100):
        print(f"{i:>3} ped: log loss {log_loss(yte, sig(st)):.3f}, "
              f"accuracy {accuracy_score(yte, st > 0):.3f}")
```
Accuracy pehle ped se hi 0.88 thi, par log loss 0.622 se 0.235 hua: chance sachche hote gaye. (Asli library patte ki value thodi aur hoshiyari se nikaalti hai.)
### Q43.4
Lagbhag do guna ped, aur samay bhi lagbhag do guna. Early stopping khud sahi ginti dhoond lega.
### Q43.5
Un rows ka wazan badhta hi jayega, kyunki woh har baar "galat" hongi. Model galat label ke peeche bhagega. Ganda label ho to gradient boosting log loss ke saath, ya Random Forest zyada sehta hai. Pehle label saaf karo.
### Q44.1
`max_depth` ghatao, `min_child_weight` badhao, `subsample`/`colsample_bytree` 0.7 karo, `reg_lambda` badhao. Saath mein chhota `learning_rate` + early stopping. Aur jaancho ki leakage to nahi.
### Q44.2
```ml
from sklearn.datasets import make_classification
from sklearn.metrics import average_precision_score, recall_score
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

X, y = make_classification(6000, 12, n_informative=5, weights=[0.96],
                           flip_y=0.01, class_sep=0.7, random_state=0)
Xtr, Xte, ytr, yte = train_test_split(X, y, stratify=y, random_state=0)
w = (ytr == 0).sum() / (ytr == 1).sum()
print("scale_pos_weight:", round(w, 1), "| sach mein positive",
      f"{yte.mean():.1%}")
for s in (1, w):
    m = XGBClassifier(n_estimators=100, max_depth=4, learning_rate=0.1,
                      scale_pos_weight=s, n_jobs=2, random_state=0)
    p = m.fit(Xtr, ytr).predict_proba(Xte)[:, 1]
    print(f"{s:>5.1f}: recall@0.5 {recall_score(yte, p > 0.5):.2f}  PR-AUC "
          f"{average_precision_score(yte, p):.2f}  average chance "
          f"{p.mean():.1%}")
```
Recall 0.15 se 0.57 hua, par PR-AUC **ghata** aur average chance 15.8% ho gaya jabki sach 4.5% hai. Wazan ne chance bigaad diye. Aksar behtar: wazan mat do, had neeche karo (Chapter 35).
### Q44.3
```ml
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from xgboost import XGBClassifier

rng = np.random.default_rng(0)
s = pd.Series(rng.choice(["Delhi", "Patna"], 400), dtype="category")
y = (rng.random(400) < np.where(s == "Delhi", 0.8, 0.2)).astype(int)
X = pd.DataFrame({"shehar": s})
naya = pd.DataFrame({"shehar": pd.Series(["Delhi", "Goa"],
                                         dtype="category")})
h = HistGradientBoostingClassifier(random_state=0).fit(X, y)
print("HistGB :", h.predict_proba(naya)[:, 1].round(2))
x = XGBClassifier(n_estimators=20, enable_categorical=True).fit(X, y)
try:
    print("XGBoost:", x.predict_proba(naya)[:, 1].round(2))
except Exception as e:
    print("XGBoost:", type(e).__name__, "| Goa ka naam message mein:",
          "Goa" in str(e))
```
HistGB ne Goa ko "khaali" maan kar chup-chaap jawab de diya. XGBoost ne error diya. Error shor machata hai par chhupta nahi; live API mein pehle hi anjaan category pakdo aur "baaki" mein daalo.
### Q44.4
```ml
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor

rng = np.random.default_rng(1)
size = rng.uniform(400, 1500, 150)
daam = 0.05 * size + rng.normal(0, 8, 150)
g = np.linspace(400, 1500, 200)[:, None]
for naam, c in (("bina niyam", None), ("niyam ke saath", [1])):
    m = HistGradientBoostingRegressor(monotonic_cst=c, random_state=0)
    p = m.fit(size[:, None], daam).predict(g)
    print(f"{naam:<15} ghar bada par daam kam: "
          f"{(np.diff(p) < -1e-9).sum()} jagah")
```
Bina niyam ke shor ki wajah se 12 jagah bada ghar sasta nikla. Grahak yeh dekh kar bharosa kho dega. **Monotonic constraint** kam data mein model ko samajhdaar bhi rakhta hai.
### Q44.5
Pehle nahi. 500 rows par logistic regression ya chhota tree aazmao, dono samjhana aasaan. Boosting CV mein saaf jeete tabhi socho, aur tab SHAP saath mein.
### Q45.1
```ml
from math import comb

def vote(n, p):
    return sum(comb(n, k) * p ** k * (1 - p) ** (n - k)
               for k in range(n // 2 + 1, n + 1))

for n in (1, 5, 25, 101):
    print(n, round(vote(n, 0.7), 3), "|", round(vote(n, 0.45), 3))
```
5 model: 0.837. Par 45% wale model jodne se **aur bura** hota hai: 101 par 0.156. Tukke se kharab log mil kar sach nahi banate. Aur asli model kabhi poore azaad nahi hote, to itna fayda nahi milta.
### Q45.2
(b). Teeno alag tarah sochte hain, to galtiyan alag jagah. (a) mein teeno lagbhag ek hi galti karenge. Shart yeh ki KNN aur logistic bahut kamzor na hon.
### Q45.3
Jab models usi data par seekhe hon jis par mukhiya seekh raha hai. Tab mukhiya ratte wale jawab dekhta hai, jaise aakhri code mein hua. Prefit tabhi jab mukhiya ke liye alag data ho.
### Q45.4
"0.002 fold ke hilne jitna ho sakta hai, aur jawab 5 guna dheema, 3 model sambhalne padenge. Abhi ek model rakhte hain. Agar yeh 0.002 itne rupaye laata hai to hisaab dikhata hoon."
### Q45.5
```ml
import numpy as np
from sklearn.ensemble import (HistGradientBoostingRegressor,
                              RandomForestRegressor)
from sklearn.linear_model import RidgeCV
from sklearn.metrics import root_mean_squared_error as rmse

rng = np.random.default_rng(0)
X = rng.uniform(-2, 2, (900, 6))
y = (3 * X[:, 0] + np.sin(3 * X[:, 1]) * 3 + X[:, 2] * X[:, 3]
     + rng.normal(0, 1, 900))
p = []
for m in (RidgeCV(), RandomForestRegressor(150, random_state=0, n_jobs=2),
          HistGradientBoostingRegressor(random_state=0)):
    p.append(m.fit(X[:500], y[:500]).predict(X[500:]))
    print(f"{type(m).__name__:<30} {rmse(y[500:], p[-1]):.2f}")
print(f"{'teeno ka average':<30} {rmse(y[500:], np.mean(p, 0)):.2f}")
print(f"{'sirf do ped wale':<30} {rmse(y[500:], np.mean(p[1:], 0)):.2f}")
```
Nahi! Average 1.87, sabse achha akela 1.45. Kamzor model ne kheench liya. Sirf do ped wale lene par bhi 1.62. Average tab jeetta hai jab model lagbhag barabar achhe aur alag hon. Warna wazan do ya stacking.
### Q46.1
`4 * 4 * 3 * 5 = 240` fit. 4800 second = 80 minute.
### Q46.2
```ml
import numpy as np
from scipy.stats import loguniform

rng = np.random.default_rng(0)
a = rng.uniform(0.001, 1, 10_000)
b = loguniform(0.001, 1).rvs(10_000, random_state=0)
for lo, hi in ((0.001, 0.01), (0.01, 0.1), (0.1, 1)):
    print(f"{lo}-{hi}: uniform {((a >= lo) & (a < hi)).mean():.0%}, "
          f"log {((b >= lo) & (b < hi)).mean():.0%}")
```
Uniform ka 90% hissa 0.1 se 1 mein gaya. 0.001-0.01 ko sirf 1%. Log mein har dahai barabar.
### Q46.3
```ml
import numpy as np
import optuna

optuna.logging.set_verbosity(optuna.logging.WARNING)
def f(x, y):
    return (x - 3) ** 2 + (y + 1) ** 2         # sabse kam: x=3, y=-1

def naapo(t):
    return f(t.suggest_float("x", -10, 10), t.suggest_float("y", -10, 10))

tpe, tukka = [], []
for seed in range(5):
    for lst, s in ((tpe, optuna.samplers.TPESampler(seed=seed)),
                   (tukka, optuna.samplers.RandomSampler(seed=seed))):
        st = optuna.create_study(sampler=s)
        st.optimize(naapo, n_trials=60)
        lst.append(st.best_value)
print("TPE   :", np.round(tpe, 2), "average", np.mean(tpe).round(2))
print("random:", np.round(tukka, 2), "average", np.mean(tukka).round(2))
```
TPE average 0.21, random 1.45. Pichhle nateejon se seekhna kaam aaya. Yahan function chikna aur bina shor ka hai, asli tuning mein fayda isse kam hota hai.
### Q46.4
Wajah: bahut koshish se validation rat gaya; ya test ka data alag (naya mahina, naye log); ya CV mein leakage. Ilaaj: kam koshish aur zyada fold, nested CV se imaandaar number, aur split ko live jaisa banana.
### Q46.5
Ek ghante mein 30 fit. Pehle data ka 20-30% namoona lo aur `learning_rate` bada (0.1-0.2) rakho, to fit chhota ho. 3 fold, Optuna + pruning, 3-4 button hi. Aakhri 10 minute poore data par chhote `learning_rate` ke saath early stopping.
### Q47.1
Feature sach mein bekaar hai, ya uska judwa doosra feature maujood hai jisse model kaam chala leta hai. Jude feature ko saath mein phent kar dekho.
### Q47.2
```ml
import pandas as pd
from sklearn.datasets import load_wine
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

d = load_wine(as_frame=True)
Xtr, Xte, ytr, yte = train_test_split(d.data, d.target, stratify=d.target,
                                      test_size=0.4, random_state=0)
m = make_pipeline(StandardScaler(), LogisticRegression()).fit(Xtr, ytr)
r = permutation_importance(m, Xte, yte, n_repeats=30, random_state=0,
                           scoring="neg_log_loss")
print(pd.DataFrame({"asar": r.importances_mean, "std": r.importances_std},
                   index=d.data.columns).nlargest(4, "asar").round(3))
```
Accuracy ki jagah log loss isliye ki yahan accuracy lagbhag 1 hai aur chhota asar chhup jaata.
### Q47.3
```ml
import numpy as np
import shap
from sklearn.linear_model import LinearRegression

rng = np.random.default_rng(0)
X = rng.normal([50, 10], [10, 3], (100, 2))
y = 2 * X[:, 0] - 5 * X[:, 1] + rng.normal(0, 1, 100)
m = LinearRegression().fit(X, y)
e = shap.LinearExplainer(m, X)(X[:1])
print("haath se:", (m.coef_ * (X[0] - X.mean(0))).round(2))
print("shap    :", e.values[0].round(2))
print("jod:", (e.base_values[0] + e.values[0].sum()).round(2),
      "| model:", m.predict(X[:1])[0].round(2))
```
Dono same, aur jod model ke jawab ke barabar. Linear model mein SHAP koi jaadu nahi, seedha guna hai.
### Q47.4
```ml
BAAT = {"purani_kisht_chooki": "Pichhli kuch kisht samay par nahi aayi",
        "loan_mahine": "Loan ki avadhi lambi hai",
        "kamai_hazaar": "Maang ke hisaab se kamai kam hai",
        "naukri_saal": "Abhi ki naukri nayi hai"}

def wajah(shap_values, kitni=2):
    """+ = risk badhaya. Sirf wahi jo sach mein khilaaf gaye."""
    khilaaf = [(v, k) for k, v in shap_values.items() if v > 0]
    return [BAAT[k] for v, k in sorted(khilaaf, reverse=True)[:kitni]]

print(wajah({"purani_kisht_chooki": 2.09, "loan_mahine": 0.63,
             "kamai_hazaar": 0.46, "naukri_saal": 0.26}))
print(wajah({"purani_kisht_chooki": -0.6, "loan_mahine": 0.5,
             "kamai_hazaar": -0.1, "naukri_saal": -0.2}))
```
Doosre grahak ke liye sirf ek wajah aayi, kyunki baaki cheezein uske **paksh** mein thi. Zabardasti do wajah mat banao. Har vaakya ek insaan (legal team) ne padha hona chahiye.
### Q47.5
"SHAP batata hai ki model discount dekh kar jawab badalta hai. Ho sakta hai discount unhi ko milta ho jo waise bhi khareedte. Pehle chhota A/B test karte hain (Chapter 72), phir double."
### R8.1
GroupKFold, group = mareez. Warna usi mareez ki photo dono taraf hogi aur model chehra yaad kar lega.
### R8.2
Forest variance ghatata hai (azaad pedon ka average). Boosting chhote, bias wale pedon se shuru karke bias ghatata hai. Zyada ped ka khatra boosting mein, isliye early stopping.
### R8.3
Phone number ki har value alag hai, ped usse rows rat leta hai. Permutation importance test par dekho, aur yeh column hatao.
### R8.4
Taaki mukhiya wahi dekhe jo live mein milega: aisi row ka jawab jo model ne pehle nahi dekhi. Train wale jawab ratte ke hote hain.
### R8.5
Had badhao, jaise 2 se 12, aur dobara search. Jawab beech mein aana chahiye.
### R8.6
Test wala, jo ek hi baar khula. 0.91 mein kismat mili hui hai. Test nahi bacha to nested CV ka number.
### R8.7
Is feature ne is row ka jawab aam jawab se 0.8 upar khiskaya. Classification mein yeh aksar log-odds hota hai, percent nahi.
### P8
```ml
import numpy as np
import optuna
import pandas as pd
import shap
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score
from sklearn.model_selection import (GroupKFold, GroupShuffleSplit, KFold,
                                     cross_val_score)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

optuna.logging.set_verbosity(optuna.logging.WARNING)
rng = np.random.default_rng(3)                 # banaya hua data
M = 700                                        # mareez, 5-5 appointment
n = M * 5
mareez = np.repeat(np.arange(M), 5)
aadat = rng.normal(0, 1.3, M)[mareez]          # chhupi baat, data mein nahi
d = pd.DataFrame({
    "umar": rng.integers(5, 85, M)[mareez],
    "doori_km": rng.exponential(6, M).round(1)[mareez],
    "kitne_din_pehle": rng.integers(0, 45, n),
    "sms_gaya": rng.integers(0, 2, n),
    "subah": rng.integers(0, 2, n),
})
s = (-2.2 + 0.06 * d.kitne_din_pehle * (1 - 0.7 * d.sms_gaya)
     + 0.08 * d.doori_km + 1.0 * (d.umar.between(18, 30)) + aadat)
y = (rng.random(n) < 1 / (1 + np.exp(-s))).astype(int)
print(f"{n} appointment, {M} mareez, nahi aaye {y.mean():.0%}")

b, te = next(GroupShuffleSplit(1, test_size=0.2, random_state=0)
             .split(d, y, mareez))
Xb, yb, gb = d.iloc[b], y[b], mareez[b]
folds = list(GroupKFold(4).split(Xb, yb, gb))

def cv(m, f=folds):
    return -cross_val_score(m, Xb, yb, cv=f, scoring="neg_log_loss")

xgb = lambda **p: XGBClassifier(n_jobs=2, random_state=0, **p)
rf = RandomForestClassifier(150, min_samples_leaf=10, random_state=0,
                            n_jobs=2)
jhootha = cv(RandomForestClassifier(150, random_state=0, n_jobs=2),
             KFold(4, shuffle=True, random_state=0))
sachcha = cv(RandomForestClassifier(150, random_state=0, n_jobs=2))
print(f"gehra RF: KFold {jhootha.mean():.3f}, GroupKFold "
      f"{sachcha.mean():.3f}")

models = {"logistic": make_pipeline(StandardScaler(), LogisticRegression()),
          "random forest": rf, "xgb default": xgb()}

def naapo(t):
    return cv(xgb(
        n_estimators=t.suggest_int("n_estimators", 50, 300, step=50),
        learning_rate=t.suggest_float("learning_rate", 0.02, 0.3, log=True),
        max_depth=t.suggest_int("max_depth", 2, 6),
        min_child_weight=t.suggest_int("min_child_weight", 1, 30),
        subsample=t.suggest_float("subsample", 0.5, 1.0))).mean()

study = optuna.create_study(sampler=optuna.samplers.TPESampler(seed=0))
study.optimize(naapo, n_trials=25)
models["xgb tuned"] = xgb(**study.best_params)

print("\nmodel          log loss (CV)   fold ka std")
score = {}
for naam, m in models.items():
    c = cv(m); score[naam] = c.mean()
    print(f"{naam:<15}{c.mean():.3f}           {c.std():.3f}")
chuna = min(score, key=score.get)
m = models[chuna].fit(Xb, yb)
p = m.predict_proba(d.iloc[te])[:, 1]
print(f"\nChuna: {chuna}. Naye mareez par: log loss {log_loss(y[te], p):.3f}"
      f", AUC {roc_auc_score(y[te], p):.3f}")
print("sabko average bolo:",
      round(log_loss(y[te], np.full(len(te), yb.mean())), 3))

e = shap.TreeExplainer(models["xgb tuned"].fit(Xb, yb))(d.iloc[te])
print("\n|SHAP| ka average:")
for c, v in sorted(zip(d.columns, abs(e.values).mean(0)),
                   key=lambda t: -t[1]):
    print(f"  {c:<16} {v:.2f}")
i = int(np.argmax(p))
print("sabse zyada khatra:", f"{p[i]:.0%}")
for j in np.argsort(-e.values[i])[:2]:
    print(f"  {d.columns[j]} = {d.iloc[te[i], j]}")
```
Seekhne wali baatein:

- Bina lagaam ka gehra forest KFold mein 0.657 aur GroupKFold mein 0.666. Farak chhota hai, par jhooth ek hi taraf hai: usi mareez ki doosri appointment dekh kar.
- **XGBoost default "sabko average bolo" se bhi kharab** (0.787 vs 0.657)! Data mein shor bahut hai, default depth 6 ne rat liya. Tuning ke baad 0.609.
- Logistic 0.615 ke saath tuned XGBoost ke bilkul paas hai. Asli hospital mein logistic se shuru karna samajhdaari hai: samjhana aasaan.
- AUC 0.694: chamatkar nahi, par chhupi aadat table mein hai hi nahi. Isse aage model nahi, naya data le jayega (jaise pichhli baar aaya tha ya nahi).

Extra: hamare data mein SMS sikke se tay hua, isliye rishta = asar. Asli hospital mein SMS shayad unhi ko jaata hai jinka number sahi hai, aur woh waise bhi aate hain. Pakka karne ke liye kuch logon ko random SMS bhejna padega.
