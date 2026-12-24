# Part 8: Ensemble aur Tuning, akele se behtar

## 41. Cross-validation: ek test par bharosa mat karo

### Kahani
Aman ne ek mock test diya: 95! Papa khush. Riya boli, "Us paper mein wahi sawaal aaye jo kal padhe the. Paanch alag paper do, phir average dekho." Paanch paper mein number aaye 78, 91, 85, 80, 88. Ab sach pata chala, aur yeh bhi ki number kitna hilta hai.

### Matlab kya hai
- **k-fold cross-validation** = data ke `k` tukde. Har baar ek tukda jaanch ke liye, baaki se seekho. `k` number milte hain, average lo.
- **Fold** = ek tukda.
- **Score ka variance** = fold-fold par number kitna hilta hai. Average ke saath `std` bhi likho.

Tukde kaise karein, yeh data par hai:

| Data | Tareeka |
|---|---|
| Rows alag-alag, regression | **KFold** (`shuffle=True`) |
| Classification, khaaskar chhoti class | **StratifiedKFold**: har fold mein class ka hissa barabar |
| Ek insaan ki kai rows | **GroupKFold**: ek insaan ek hi taraf |
| Samay wala data | **TimeSeriesSplit**: purane se seekho, naye par jaancho |

- **Nested CV** = CV ke andar CV. Andar wala button chunta hai, bahar wala imaandaar number deta hai.

### Code
Ek split kitna dhoka deta hai, aur k-fold haath se:

```ml
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_breast_cancer(return_X_y=True)
X, y = X[:150], y[:150]                        # chhota data
m = make_pipeline(StandardScaler(), LogisticRegression())

ek_baar = []
for seed in range(8):
    a, b, c, d = train_test_split(X, y, test_size=0.2, random_state=seed)
    ek_baar.append(round(m.fit(a, c).score(b, d), 2))
print("ek split, 8 alag seed:", ek_baar)

kram = np.random.default_rng(0).permutation(len(X))
score = []
for tukda in np.array_split(kram, 5):          # k-fold haath se
    baaki = np.setdiff1d(kram, tukda)
    score.append(m.fit(X[baaki], y[baaki]).score(X[tukda], y[tukda]))
print("5 fold:", np.round(score, 2),
      f"average {np.mean(score):.2f}, std {np.std(score):.2f}")
s = cross_val_score(m, X, y, cv=KFold(5, shuffle=True, random_state=0))
print("sklearn:", s.round(2), f"average {s.mean():.2f}")
```

Chaar tarah ke tukde:

```ml
import numpy as np
from sklearn.model_selection import (GroupKFold, KFold, StratifiedKFold,
                                     TimeSeriesSplit)

y = np.array([0] * 9 + [1] * 3)                # 12 rows, 3 positive
mareez = np.repeat(["Riya", "Aman", "Dadi", "Golu"], 3)
X = np.zeros((12, 1))

print("har test fold mein positive:")
for naam, cv in (("KFold", KFold(3)), ("Stratified", StratifiedKFold(3))):
    print(f"  {naam:<11}", [int(y[te].sum()) for _, te in cv.split(X, y)])
print("GroupKFold, test mein kaun:")
print("  ", [sorted(set(mareez[te].tolist())) for _, te in
             GroupKFold(4).split(X, y, mareez)])
print("TimeSeriesSplit:")
for tr, te in TimeSeriesSplit(3).split(X):
    print(f"   din {tr[0]}-{tr[-1]} se seekho, {te[0]}-{te[-1]} par jaancho")
```

Ek hi mareez ki kai photo hon to? Yahan bimari poora tukka hai, koi model sach mein nahi seekh sakta:

```ml
import numpy as np
from sklearn.model_selection import GroupKFold, KFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier

rng = np.random.default_rng(0)                 # 40 mareez, 10 photo each
mareez = np.repeat(np.arange(40), 10)
chehra = rng.normal(size=(40, 5))[mareez]      # har mareez ka apna rang
X = chehra + rng.normal(0, 0.2, (400, 5))
y = rng.integers(0, 2, 40)[mareez]             # bimari: poora tukka
m = KNeighborsClassifier(3)
print("KFold     :", cross_val_score(
    m, X, y, cv=KFold(5, shuffle=True, random_state=0)).mean().round(2))
print("GroupKFold:", cross_val_score(
    m, X, y, groups=mareez, cv=GroupKFold(5)).mean().round(2))
```

Aur tuning ka number kyun jhootha hota hai:

```ml
import numpy as np
from sklearn.model_selection import (GridSearchCV, StratifiedKFold,
                                     cross_val_score)
from sklearn.svm import SVC

andar = StratifiedKFold(3, shuffle=True, random_state=0)
bahar = StratifiedKFold(5, shuffle=True, random_state=1)
grid = {"C": [0.1, 1, 10, 100], "gamma": [0.001, 0.01, 0.1, 1]}
seedha, nested = [], []
for seed in range(10):                         # y ka X se koi rishta nahi
    rng = np.random.default_rng(seed)
    X, y = rng.normal(size=(60, 10)), np.tile([0, 1], 30)
    g = GridSearchCV(SVC(), grid, cv=andar)
    seedha.append(g.fit(X, y).best_score_)
    nested.append(cross_val_score(g, X, y, cv=bahar).mean())
print("sach: 0.50 se behtar mumkin hi nahi")
print("best_score_ ka average:", np.mean(seedha).round(2))
print("nested CV ka average  :", np.mean(nested).round(2))
```

### Line by line
- Ek hi model, ek hi data, sirf seed badla: 0.90 se 1.00 tak. Koi 1.00 wala seed dikha kar khush ho sakta hai. Test mein sirf 30 rows thi.
- 5 fold ka average 0.93, std 0.03. sklearn ka average 0.95 hai kyunki usne tukde alag kiye. Dono ek hi baat keh rahe hain: "0.94 ke aas-paas".
- Pipeline poori CV ke andar gayi, isliye scaler ne har baar sirf train dekha.
- Bina shuffle ke `KFold` ne saare positive ek hi fold mein daal diye: `[0, 0, 3]`. Stratified ne `[1, 1, 1]`.
- Mareez wala code dekho: KFold bola 0.98, GroupKFold bola 0.55. Sach tukka hai (0.5)! KFold mein usi mareez ki doosri photo train mein thi, model ne chehra pehchana, bimari nahi. Aisa asli projects mein baar-baar hota hai.
- Aakhri code: `y` aur `X` ka koi rishta hi nahi, phir bhi `best_score_` average 0.59. Kyunki 16 button mein se sabse lucky chuna gaya. Nested CV ne 0.49 bola, sach.

Kitne fold? Aam taur par 5. Data bahut chhota ho to 10 ya `RepeatedStratifiedKFold`. Data bahut bada (lakhon rows) ho to ek achha validation split bhi kaafi hai.

CV ke baad kaunsa model live jaata hai? Koi fold wala nahi. CV sirf **tareeka** jaanchta hai. Tareeka chun lo, phir poore training data par dobara `fit`. Aur ek alag test set ant tak chhupa kar rakho.

**LOOCV** (Leave-One-Out) = har baar sirf **ek** row test, baaki sab training. 30 rows to 30 model:

```ml
from sklearn.datasets import load_iris
from sklearn.model_selection import KFold, LeaveOneOut, cross_val_score
from sklearn.neighbors import KNeighborsClassifier

X, y = load_iris(return_X_y=True)
m = KNeighborsClassifier(5)
for naam, cv in [("LOOCV ", LeaveOneOut()),
                 ("5-fold", KFold(5, shuffle=True, random_state=0))]:
    s = cross_val_score(m, X, y, cv=cv)
    print(naam, "model bane:", len(s), "| accuracy:", round(s.mean(), 3))
```

Bahut chhote data (jaise 40 mareez) mein kaam ka. Bade data mein itne model banana mehnga hai aur faayda kam, isliye aam taur par 5 ya 10 fold.

### Galti mat karna
Scaling, feature chhantai, ya target encoding CV se **pehle** poore data par karna. Har fold ka test hissa pehle hi dekh liya gaya. Q41.5 mein dekhoge ki isse bekaar data par bhi 0.9 aa jaata hai. Sab kuch pipeline ke andar.

### Yaad rakho
Ek number nahi, average aur phailaav. Tukde waise karo jaise model live mein naya data dekhega.

### Practice
Q41.1 1000 rows, 5 fold. Har baar kitni train, kitni test? 12 button x 5 fold = kul kitne `fit`?
Q41.2 `folds(n, k)` khud likho jo train/test index de. Jaancho ki har row ek hi baar test mein aayi.
Q41.3 Kaunsa split: (a) kal ka stock, (b) 200 kisaanon ke 5000 khet ki photo, (c) 2% fraud, (d) alag-alag ghar ke daam?
Q41.4 Do model ko **same** fold par jaancho aur fold-dar-fold farak dekho. Kya B sach mein behtar hai?
Q41.5 100 rows, 2000 bekaar feature. Pehle best 20 chuno phir CV, aur chhantai CV ke andar. Dono number?

## 42. Random Forest: sau ped ki panchayat

### Kahani
Mele mein matke ke andar kitne kanche? Ek aadmi ka andaza bahut galat ho sakta hai. Par 200 logon ka average aksar sach ke paas hota hai, kyunki koi zyada bolta hai, koi kam. Shart ek: sab ne **apna** dimaag lagaya ho. Sab ek hi aadmi ki nakal karein to 200 log ka matlab ek aadmi.

### Matlab kya hai
Chapter 39 mein dekha: ek gehra ped rat leta hai aur data badalte hi badal jaata hai (variance). Ilaaj: bahut se alag ped, phir vote.

- **Ensemble** = kai model mila kar ek jawab.
- **Bootstrap** = data se utni hi rows wapas rakh-rakh kar uthana. Kuch row do baar, kuch ek baar bhi nahi.
- **Bagging** = har bootstrap par ek ped, phir vote ya average.
- **Random Forest** = bagging + har sawaal par sirf kuch random feature dekhna (`max_features`). Isse ped ek doosre ki nakal nahi karte.
- **Extra Trees** = had bhi random chuno. Ped aur alag, training aur tez.
- **OOB** (out-of-bag) = jo rows ek ped ne dekhi hi nahi, unpar usi ped ki jaanch. Muft ka validation.
- **Feature importance** = kis feature ne kitni impurity ghatayi.

### Code
Forest haath se:

```ml
import numpy as np
from sklearn.datasets import make_moons
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

X, y = make_moons(800, noise=0.35, random_state=2)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.5, random_state=0)
rng = np.random.default_rng(0)
n = len(Xtr)

vote = np.zeros(len(Xte))
oob_vote, oob_n = np.zeros(n), np.zeros(n)
akele = []
for i in range(1, 201):
    j = rng.integers(0, n, n)                  # bootstrap: wapas rakh kar
    t = DecisionTreeClassifier(max_features=1, random_state=i)
    t.fit(Xtr[j], ytr[j])
    akele.append(t.score(Xte, yte))
    vote += t.predict(Xte)
    bahar = np.setdiff1d(np.arange(n), j)      # jo chune nahi gaye
    oob_vote[bahar] += t.predict(Xtr[bahar]); oob_n[bahar] += 1
    if i in (1, 5, 25, 200):
        print(f"{i:>3} ped: test {((vote / i > 0.5) == yte).mean():.3f}")
print("akele ped ka average:", np.mean(akele).round(3))
print("bahar rahe:", round(len(bahar) / n, 2))
print("OOB score:", ((oob_vote / oob_n > 0.5) == ytr).mean().round(3))
rf = RandomForestClassifier(200, max_features=1, oob_score=True,
                            random_state=0).fit(Xtr, ytr)
print(f"sklearn: test {rf.score(Xte, yte):.3f}, OOB {rf.oob_score_:.3f}")
```

Chaaron ki tulna:

```ml
from sklearn.datasets import make_classification
from sklearn.ensemble import (BaggingClassifier, ExtraTreesClassifier,
                              RandomForestClassifier)
from sklearn.model_selection import cross_val_score
from sklearn.tree import DecisionTreeClassifier

X, y = make_classification(1500, 20, n_informative=6, n_redundant=6,
                           flip_y=0.05, random_state=3)
models = {
    "ek ped": DecisionTreeClassifier(random_state=0),
    "bagging": BaggingClassifier(DecisionTreeClassifier(), 100,
                                 random_state=0, n_jobs=2),
    "random forest": RandomForestClassifier(100, random_state=0, n_jobs=2),
    "extra trees": ExtraTreesClassifier(100, random_state=0, n_jobs=2),
}
for naam, m in models.items():
    s = cross_val_score(m, X, y, cv=5)
    print(f"{naam:<14} {s.mean():.3f} (+- {s.std():.3f})")
```

Feature importance ka jaal. `order_id` bilkul bekaar number hai:

```ml
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split

rng = np.random.default_rng(0)
n = 4000
d = pd.DataFrame({"purani_wapsi": rng.integers(0, 2, n),
                  "shehar_chhota": rng.integers(0, 2, n),
                  "order_id": rng.permutation(n)})     # bekaar number
y = (rng.random(n) < 0.15 + 0.4 * d.purani_wapsi
     + 0.2 * d.shehar_chhota).astype(int)
Xtr, Xte, ytr, yte = train_test_split(d, y, random_state=0)
for patta in (1, 30):
    rf = RandomForestClassifier(200, min_samples_leaf=patta, random_state=0,
                                n_jobs=2).fit(Xtr, ytr)
    pi = permutation_importance(rf, Xte, yte, n_repeats=20, random_state=0)
    print(f"min_samples_leaf={patta}: train {rf.score(Xtr, ytr):.2f}, "
          f"test {rf.score(Xte, yte):.2f}")
    print(pd.DataFrame({"andar wala": rf.feature_importances_,
                        "permutation": pi.importances_mean},
                       index=d.columns).round(2).to_string())
```

### Line by line
- Akele ped ka average test par 0.814, 200 ped ka vote 0.858. Har ped kamzor, panchayat behtar.
- 5 ped par number thoda gira (0.818): chhoti panchayat hilti hai. 25 ke baad farak bahut kam.
- Kareeb 38% rows har ped ke bahar rahi. Lambe hisaab se yeh 37% ke paas hota hai (Q42.1).
- OOB 0.865, asli test 0.858. Bina alag validation ke achha andaza mil gaya. Par OOB bhi rows ko alag-alag maanta hai: ek mareez ki kai rows hon to yeh bhi dhoka khayega.
- Ek ped 0.839, bagging 0.910. Forest aur Extra Trees thoda aur. Aakhri teen ka farak std (0.012 se 0.015) jitna hi hai, isliye "Extra Trees hamesha best" mat kehna.
- **Importance ka jaal**: `min_samples_leaf=1` par `order_id` ko 0.77 mila, sabse upar! Kyunki uski hazaron alag value hain, to ratne ke liye sabse aasaan. Permutation importance ne test data par sach bola: 0.01.
- `min_samples_leaf=30` kiya to train 1.00 se 0.72, par test 0.62 se 0.69. Phir bhi `order_id` ko 0.21 mila. Matlab andar wali importance par akele kabhi faisla mat lo.

Kaunse button ghumayein:

| Button | Asar |
|---|---|
| `n_estimators` | zyada = sthir. Ratta nahi badhta, bas samay. 200-500 |
| `min_samples_leaf` | sabse kaam ka lagaam. 1, 5, 20 aazmao |
| `max_features` | chhota = ped zyada alag |
| `max_depth` | model ki file chhoti rakhne ke liye |

Random Forest ki khoobi: bina tuning ke bhi achha chalta hai, scaling nahi chahiye. Kami: file badi, training had ke bahar number nahi bol sakta (Chapter 39 jaisa), aur tables par boosting aksar thoda aage nikalta hai.

### Galti mat karna
"Train accuracy 1.00 hai, forest overfit ho gaya" bol kar ghabrana. Gehre ped train rows ko yaad rakhte hi hain. Forest ko OOB ya CV se naapo. Aur `feature_importances_` ka graph boss ko dene se pehle ek random column jod kar dekho: jo feature usse neeche hai, uspar bharosa mat karo.

### Yaad rakho
Alag-alag ped, phir vote: variance ghatta hai. Importance ke liye permutation dekho.

### Practice
Q42.1 `n` rows se `n` baar uthaya. Ek row ke ek baar bhi na aane ka chance 10, 100, 10000 rows par nikaalo.
Q42.2 Ped 5, 20, 100, 400 karke test accuracy dekho. Zyada ped se overfitting hoti hai?
Q42.3 Forest se kiraya ka andaza. Training mein sabse bada kiraya 40 hazaar tha. Naye mahal ka andaza 40 se upar jayega?
Q42.4 Ek zaroori feature ki lagbhag copy jod do. Dono tarah ki importance ka kya hua?
Q42.5 OOB score kab jhootha hoga? Do haalat batao.

## 43. Boosting: pichhli galti se seekho

### Kahani
Riya ne drawing banayi. Chacha ne kaha "naak thodi upar". Sudhaara. Dadi ne kaha "aankh chhoti". Sudhaara. Har baar poori drawing nahi banayi, bas bachi hui galti theek ki. Boosting mein har naya ped sirf yeh dekhta hai ki ab tak kitni galti **bachi** hai.

### Matlab kya hai

| | Random Forest | Boosting |
|---|---|---|
| Ped | saath-saath, azaad | ek ke baad ek |
| Har ped | gehra | chhota (depth 2-8) |
| Kya ghatata hai | variance | pehle bias |
| Zyada ped | nuksaan nahi | overfitting ho sakti hai |

- **AdaBoost** = jo row galat hui uska wazan badhao, agla ped us par dhyan dega.
- **Gradient boosting** = agla ped seedha **residual** (bachi galti) par sikhao. Aur seedhe bolein to: loss ka ulta gradient.
- **learning_rate** = har ped ki kitni baat maano. Chhota = dheere aur pakka, ped zyada chahiye.
- **n_estimators** = kitne ped.
- **Early stopping** = validation sudharna band, to ruk jao.

### Code
Gradient boosting haath se, poora:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.tree import DecisionTreeRegressor

rng = np.random.default_rng(0)
x = np.sort(rng.uniform(0, 6, 100))[:, None]
y = np.sin(x[:, 0]) * 3 + x[:, 0] + rng.normal(0, 0.5, 100)

p = np.full(100, y.mean())                     # shuru: sabko average
fig, ax = plt.subplots(1, 3, figsize=(9, 2.8), sharey=True)
kahan = iter(ax)
for i in range(1, 51):
    bacha = y - p                              # abhi kitni galti bachi
    t = DecisionTreeRegressor(max_depth=2, random_state=0).fit(x, bacha)
    p += 0.3 * t.predict(x)                    # thoda sa sudhaar
    if i in (1, 5, 50):
        print(f"{i:>2} ped: train RMSE {((y - p) ** 2).mean() ** .5:.2f}")
        a = next(kahan)
        a.scatter(x, y, s=7, color="gray"); a.step(x[:, 0], p, where="mid")
        a.set_title(f"{i} ped")
sk = GradientBoostingRegressor(n_estimators=50, learning_rate=0.3,
                               max_depth=2, random_state=0).fit(x, y)
print("sklearn se sabse bada farak:", abs(sk.predict(x) - p).max().round(6))
```

AdaBoost ka khayal, sirf ek-sawaal wale pedon se (inhe **stump** kehte hain):

```ml
import numpy as np
from sklearn.ensemble import AdaBoostClassifier
from sklearn.tree import DecisionTreeClassifier

rng = np.random.default_rng(0)
X = rng.normal(size=(600, 2))
y = np.where((X ** 2).sum(axis=1) > 1.4, 1, -1)       # gole ke bahar = 1
Xtr, ytr, Xte, yte = X[:300], y[:300], X[300:], y[300:]

wazan = np.full(300, 1 / 300)
kul = np.zeros(300)
for i in range(1, 101):
    t = DecisionTreeClassifier(max_depth=1, random_state=0)
    t.fit(Xtr, ytr, sample_weight=wazan)       # sirf ek sawaal ka ped
    galat = t.predict(Xtr) != ytr
    e = wazan[galat].sum()
    awaaz = 0.5 * np.log((1 - e) / e)          # achha ped, badi awaaz
    wazan *= np.exp(np.where(galat, awaaz, -awaaz))
    wazan /= wazan.sum()                       # galat rows ka wazan badha
    kul += awaaz * t.predict(Xte)
    if i in (1, 10, 100):
        print(f"{i:>3} ped: test {(np.sign(kul) == yte).mean():.2f}")
    if i == 1:
        print("    galat row ab", (wazan[galat][0] / wazan[~galat][0])
              .round(2), "guna bhaari")
m = AdaBoostClassifier(n_estimators=100, random_state=0).fit(Xtr, ytr)
print("sklearn:", round(m.score(Xte, yte), 2))
```

Learning rate, kitne ped, aur kab rukna:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import make_classification
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import log_loss
from sklearn.model_selection import train_test_split

X, y = make_classification(1500, 15, n_informative=5, flip_y=0.1,
                           random_state=1)
Xtr, Xva, ytr, yva = train_test_split(X, y, test_size=0.4, random_state=0)
plt.figure(figsize=(6, 3.4))
for lr in (0.5, 0.1, 0.03):
    m = GradientBoostingClassifier(n_estimators=400, learning_rate=lr,
                                   max_depth=3, random_state=0)
    m.fit(Xtr, ytr)
    va = [log_loss(yva, p) for p in m.staged_predict_proba(Xva)]
    b = int(np.argmin(va))
    print(f"lr {lr:<5} sabse achha {b + 1:>3} ped par: {va[b]:.3f}  |  "
          f"400 ped par: {va[-1]:.3f}")
    plt.plot(va, label=f"lr {lr}")
plt.ylim(0.2, 0.8); plt.xlabel("kitne ped"); plt.ylabel("validation log loss")
plt.legend()

m = GradientBoostingClassifier(n_estimators=1000, learning_rate=0.1,
                               validation_fraction=0.2, n_iter_no_change=15,
                               random_state=0).fit(Xtr, ytr)
print("early stopping:", m.n_estimators_, "ped, validation",
      round(log_loss(yva, m.predict_proba(Xva)), 3))
```

### Line by line
- Shuruaat average se. Har ped `y - p` par seekha, aur uska sirf 30% joda (`0.3`). 50 ped mein train RMSE 1.20 se 0.24.
- sklearn se farak 0. Yani gradient boosting ka dil yahi das line hai.
- Graph: 1 ped par ek mota sa seedhi jaisa aakar, 5 par shakal aane lagi, 50 par line har mod pakadti hai. Par dhyan se dekho, 50 wale mein chhote-chhote kaante bhi hain: shor yaad hona shuru. Data mein shor 0.5 tha aur train RMSE usse neeche aa gaya.
- AdaBoost: ek sawaal wala ped 0.64. Gole wala sawaal ek seedhi had se nahi katta. 100 stump mil kar 0.95. Pehle ped ke baad galat rows 2.09 guna bhaari ho gayi.
- Learning rate 0.5: 7 ped par hi sabse achha, phir validation loss upar bhaaga (400 par 1.041). 0.03: dheere utra, 338 par sabse achha. Sabse neeche ke number aapas mein paas hain (0.429, 0.424, 0.422). Farak yeh ki chhote rate mein galti se zyada ped lagane ka nuksaan kam hai.
- Early stopping 49 ped par ruk gaya aur loss 0.439 raha, jabki 123 par 0.424 tha. Wajah: usne train mein se 20% apni jaanch ke liye rakha, aur 15 ped tak sudhaar na dikhne par ruk gaya. `n_iter_no_change` bada karoge to der se rukega.

Classification mein kya badalta hai? Ped score (log-odds) mein jodte hain, sigmoid se chance banta hai, aur bachi galti = sach minus chance. Q43.3 mein khud banaoge.

### Galti mat karna
`n_estimators` ko grid mein tune karna. Bada number do (jaise 2000), `learning_rate` chuno, aur early stopping ko khud rukne do. Aur jis validation par ruke, wahi number final mat batao: usne rukne ka faisla dekha hai. Final ke liye alag test.

### Yaad rakho
Chhote ped, ek ke baad ek, har baar bachi galti par. Learning rate chhota, rukna validation se.

### Practice
Q43.1 `y = [10, 20, 30]`. Shuru average se. Pehla ped residual ko bilkul sahi seekh gaya, learning rate 0.1. Naye andaze?
Q43.2 Boosting ko 10 computer par saath-saath ped banane ko kyun nahi de sakte, jaise forest mein?
Q43.3 Do class ke liye boosting haath se: `y - sigmoid(score)` par ped, score mein jodo.
Q43.4 Learning rate 0.1 se 0.05 kiya. Ped lagbhag kitne chahiye honge? Training samay?
Q43.5 Data ke 5% label galat hain. AdaBoost un rows ke saath kya karega?

## 44. XGBoost, LightGBM, CatBoost: teen bhai

### Kahani
Ek hi recipe se teen halwai jalebi banate hain. Ek ki kadhai badi, ek ka haath tez, ek ko meetha naapna sabse achha aata hai. Jalebi teeno ki achhi. Table wale data (rows aur columns) par aaj bhi yahi teen naam sabse zyada kaam aate hain.

### Matlab kya hai
Teeno gradient boosting hain, kuch sudhaar ke saath: regularization, **histogram** (number ko 255 jaise dabbon mein baant kar had dhoondna, bahut tez), khaali khaane khud sambhalna.

| | Ped kaise badhta hai | Category | Khaas baat |
|---|---|---|---|
| **XGBoost** | level-dar-level | `enable_categorical=True` | sabse zyada use, bahut button |
| **LightGBM** | **leaf-wise**: jis patte se sabse fayda | khud, dabbe do toli mein | bade data par tez, chhote par ratta ka khatra |
| **CatBoost** | **symmetric**: ek level par ek hi sawaal | sabse majboot, target encoding andar | bina tuning achha |
| **HistGradientBoosting** | leaf-wise | `category` dtype khud | sklearn mein hi, kuch install nahi |

Mukhya button (XGBoost ke naam):

| Button | Kaam | Shuruaat |
|---|---|---|
| `learning_rate` | har ped ki awaaz | 0.05 - 0.1 |
| `n_estimators` + `early_stopping_rounds` | kitne ped | 2000 + 50 |
| `max_depth` | ped ki gehrai | 3 - 8 |
| `min_child_weight` | patte mein kam se kam wazan | 1 - 20 |
| `subsample`, `colsample_bytree` | har ped ko kuch rows / columns | 0.6 - 1 |
| `reg_lambda`, `reg_alpha` | L2, L1 saza | 1, 0 |

### Code
Logistic ke saamne:

```ml
import numpy as np
from sklearn.datasets import make_classification
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

X, y = make_classification(6000, 20, n_informative=8, flip_y=0.05,
                           random_state=5)
Xb, Xte, yb, yte = train_test_split(X, y, test_size=0.25, random_state=0)
Xtr, Xva, ytr, yva = train_test_split(Xb, yb, test_size=0.25,
                                      random_state=0)

xgb = XGBClassifier(n_estimators=2000, learning_rate=0.1, max_depth=5,
                    subsample=0.8, colsample_bytree=0.8,
                    early_stopping_rounds=30, n_jobs=2, random_state=0)
xgb.fit(Xtr, ytr, eval_set=[(Xva, yva)], verbose=False)
print("XGBoost ruka:", xgb.best_iteration + 1, "ped par")
hgb = HistGradientBoostingClassifier(max_iter=2000, early_stopping=True,
                                     random_state=0).fit(Xb, yb)
print("HistGB ruka :", hgb.n_iter_, "ped par")
for naam, m in (("logistic", LogisticRegression().fit(Xb, yb)),
                ("XGBoost", xgb), ("HistGB", hgb)):
    p = m.predict_proba(Xte)[:, 1]
    print(f"{naam:<9} AUC {roc_auc_score(yte, p):.3f}  "
          f"log loss {log_loss(yte, p):.3f}")
```

Khaali khaane aur category, bina kisi taiyaari ke:

```ml
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

rng = np.random.default_rng(0)                 # banaya hua data
n = 4000
d = pd.DataFrame({
    "umar": rng.uniform(18, 70, n),
    "kamai": rng.lognormal(10, 0.5, n),
    "shehar": pd.Categorical(rng.choice(list("PQRSTU"), n)),
})
s = (d.umar - 44) / 15 + d.shehar.isin(["Q", "T"]) * 2.0 - 0.7
y = (rng.random(n) < 1 / (1 + np.exp(-s))).astype(int)
chhupaya = rng.random(n) < np.where(y == 1, 0.4, 0.1)
d.loc[chhupaya, "kamai"] = np.nan              # khaali hona bhi ishaara
print("khaali kamai:", d.kamai.isna().mean().round(2),
      "| shehar ka dtype:", d.shehar.dtype)

Xtr, Xte, ytr, yte = train_test_split(d, y, random_state=0)
for m in (XGBClassifier(n_estimators=80, max_depth=3, learning_rate=0.1,
                        enable_categorical=True, n_jobs=2, random_state=0),
          HistGradientBoostingClassifier(max_iter=80, max_depth=3,
                                         random_state=0)):
    m.fit(Xtr, ytr)
    print(f"{type(m).__name__:<31} test {m.score(Xte, yte):.3f}")
    a = pd.DataFrame({"umar": [44.0] * 2, "kamai": [22000.0, np.nan],
                      "shehar": pd.Categorical(["P", "P"],
                                               list("PQRSTU"))})
    print("   wahi insaan, kamai pata / khaali:",
          m.predict_proba(a)[:, 1].round(2))
```

LightGBM aur CatBoost is book ke computer par install nahi hain, isliye yeh code sirf dikhaya hai, chalaya nahi. Output nahi hai:

```ml norun
from lightgbm import LGBMClassifier, early_stopping
from catboost import CatBoostClassifier

lgb = LGBMClassifier(n_estimators=2000, learning_rate=0.05, num_leaves=31)
lgb.fit(Xtr, ytr, eval_X=Xva, eval_y=yva,
        callbacks=[early_stopping(50)])

cat = CatBoostClassifier(iterations=2000, learning_rate=0.05, depth=6,
                         cat_features=["shehar"], verbose=False)
cat.fit(Xtr, ytr, eval_set=(Xva, yva), early_stopping_rounds=50)
```

`eval_X` aur `eval_y` LightGBM 4.7 se hain. Purane version mein `eval_set=[(Xva, yva)]` likhte the.

### Line by line
- 2000 ped ki ijaazat di, XGBoost 142 par ruk gaya, HistGB 94 par.
- AUC: logistic 0.889, dono boosting 0.936 aur 0.935. Dono bhai barabar. Library badalne se zyada fayda achhe feature se milta hai.
- XGBoost ko validation alag diya. HistGB ne `early_stopping=True` par khud 10% nikaal liya. Default `'auto'` mein yeh 10,000 se zyada rows par hi chalu hota hai.
- Khaali kamai wala code: data aisa banaya ki jinka jawab 1 hai woh kamai zyada baar chhupate hain. Dono model ne yeh khud pakad liya: wahi insaan, kamai pata ho to 0.23, khaali ho to 0.67 (XGBoost) aur 0.61.
- Kaise? Har sawaal par model seekhta hai ki khaali wale **kis taraf** jaayein. Isliye tree boosting se pehle median bharna zaroori nahi, balki kabhi-kabhi ishaara mita deta hai.
- Par socho: khaali hona live mein bhi usi wajah se hoga? Form badal gaya aur sabki kamai khaali aane lagi to model sabko khatra bolega.

Kaunsa lein? Pehle `HistGradientBoosting` ya XGBoost, jo haath mein ho. Rows crore mein: LightGBM. Bahut si category, hazaron value wali: CatBoost. Phir apne data par CV se naapo. Tukkon se library mat badlo.

### Galti mat karna
Live mein category ka dtype alag hona. Training mein "shehar" ki list alag thi, live mein naya shehar aaya. XGBoost naye shehar par error deta hai, HistGB use khaali maan leta hai (Q44.3). Dono ka vyavhaar pehle test karo, aur "baaki" naam ki category training mein hi rakho.

Doosri: photo, awaaz, lambe text par boosting ka zor lagana. Wahan deep learning (Part 11). Boosting table ka raja hai.

### Yaad rakho
Table data ho to boosting pehla bada model. Early stopping, chhota learning rate, aur `max_depth`/`min_child_weight` se lagaam.

### Practice
Q44.1 Train AUC 0.99, validation 0.80. XGBoost ke teen button batao aur kis taraf ghumaoge.
Q44.2 4% positive data par `scale_pos_weight` lagao aur bina uske. Recall, PR-AUC aur average chance dekho.
Q44.3 Training mein Delhi aur Patna, live mein Goa. HistGB aur XGBoost kya karte hain?
Q44.4 "Ghar bada to daam kam nahi hona chahiye." Yeh niyam model mein daalo (`monotonic_cst`) aur jaancho.
Q44.5 500 rows, 8 feature, doctor ko har faisla samjhana hai. XGBoost loge?

## 45. Voting aur Stacking: teen doctor ki raay

### Kahani
Dadi ki tabiyat ke liye teen doctor se poocha. Ek dil ka, ek pet ka, ek haddi ka. Seedha vote le sakte ho. Ya bade doctor se poocho, jo jaanta hai ki kis baat par kis doctor ki sunni chahiye. Pehla tareeka voting hai, doosra stacking.

### Matlab kya hai
- **Hard voting** = har model ek vote, zyada wala jeeta.
- **Soft voting** = chance ka average. Jo zyada pakka hai uski baat zyada.
- **Stacking** = ek naya model (**meta-model**, hamara "mukhiya") baaki models ke jawab dekh kar final jawab deta hai.
- **Out-of-fold** (OOF) prediction = har row ka jawab us model se jisne woh row training mein nahi dekhi. Mukhiya isi se seekhta hai.
- **Diversity** = model alag-alag jagah galti karein. Yahi asli taakat hai.

### Code
Vote ka hisaab, aur diversity kyun zaroori:

```ml
import numpy as np

sach = np.array([1, 1, 0, 0])
riya = np.array([.9, .4, .05, .2])             # chance
aman = np.array([.6, .6, .55, .1])
dadi = np.array([.8, .7, .55, .3])
sab = np.array([riya, aman, dadi])

hard = (sab > 0.5).sum(axis=0) >= 2
soft = sab.mean(axis=0) > 0.5
print("akele sahi:", ((sab > 0.5) == sach).sum(axis=1), "of 4")
print("hard vote :", hard.astype(int), (hard == sach).sum())
print("soft chance:", sab.mean(axis=0).round(2), (soft == sach).sum())

rng = np.random.default_rng(0)
print("\n3 model, har ek 80% sahi. Galtiyan kitni judi hui?")
for saath in (0, 0.5, 1):
    sab_ki = rng.random(100_000) < 0.8         # ek hi sikka
    apni = rng.random((3, 100_000)) < 0.8      # apna-apna sikka
    wahi = rng.random((3, 100_000)) < saath
    sahi = np.where(wahi, sab_ki, apni)
    print(f"  {saath:.0%} saath: vote {(sahi.sum(0) >= 2).mean():.2f}")
```

Stacking haath se, phir library se:

```ml
import numpy as np
from sklearn.datasets import make_classification
from sklearn.ensemble import (HistGradientBoostingClassifier,
                              RandomForestClassifier, StackingClassifier,
                              VotingClassifier)
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.model_selection import cross_val_predict, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

X, y = make_classification(2000, 15, n_informative=6, flip_y=0.08,
                           class_sep=0.8, random_state=4)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.4, random_state=0)
base = [("log", make_pipeline(StandardScaler(), LogisticRegression())),
        ("rf", RandomForestClassifier(150, random_state=0, n_jobs=2)),
        ("hgb", HistGradientBoostingClassifier(max_iter=60, random_state=0))]

def report(naam, p):
    print(f"{naam:<19} log loss {log_loss(yte, p):.3f}  "
          f"accuracy {((p > 0.5) == yte).mean():.3f}")

oof, test = [], []
for naam, m in base:                           # haath se stacking
    oof.append(cross_val_predict(m, Xtr, ytr, cv=5,
                                 method="predict_proba")[:, 1])
    test.append(m.fit(Xtr, ytr).predict_proba(Xte)[:, 1])
    report(naam, test[-1])
mukhiya = LogisticRegression().fit(np.column_stack(oof), ytr)
print("mukhiya ke weights:", mukhiya.coef_[0].round(1))
report("stacking haath se",
       mukhiya.predict_proba(np.column_stack(test))[:, 1])
report("StackingClassifier", StackingClassifier(base, cv=5).fit(
    Xtr, ytr).predict_proba(Xte)[:, 1])
report("soft voting", VotingClassifier(base, voting="soft").fit(
    Xtr, ytr).predict_proba(Xte)[:, 1])
```

Mukhiya ko train ke jawab de diye to?

```ml
import numpy as np
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.model_selection import cross_val_predict, train_test_split

X, y = make_classification(2000, 15, n_informative=6, flip_y=0.08,
                           class_sep=0.8, random_state=4)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.4, random_state=0)
rf = RandomForestClassifier(150, random_state=0, n_jobs=2).fit(Xtr, ytr)
log = LogisticRegression().fit(Xtr, ytr)
test = np.column_stack([m.predict_proba(Xte)[:, 1] for m in (log, rf)])
galat = np.column_stack([m.predict_proba(Xtr)[:, 1] for m in (log, rf)])
sahi = np.column_stack([cross_val_predict(
    m, Xtr, ytr, cv=5, method="predict_proba")[:, 1] for m in (log, rf)])
for naam, Z in (("train par hi", galat), ("out-of-fold", sahi)):
    k = LogisticRegression().fit(Z, ytr)
    print(f"{naam:<13} weights {k.coef_[0].round(1)}  test log loss "
          f"{log_loss(yte, k.predict_proba(test)):.3f}")
```

### Line by line
- Teesri row dekho: sach 0. Do doctor bole 0.55 (bas zara sa haan), ek bola 0.05 (pakka nahi). Hard vote haan bol kar galat hua, soft ka average 0.38, sahi.
- Soft tabhi achha jab chance sachche hon. Ek model jhootha 0.99 bolta rahe to sabko kheench lega. Isliye calibration (Chapter 35).
- Teen model 80% wale: azaad galtiyan to vote 0.90. Poori tarah ek jaisi galtiyan to 0.80, zero fayda. XGBoost ko teen baar alag seed se chalana lagbhag yahi aakhri haalat hai.
- Stacking: sabse achha akela model 0.377 log loss, stacking 0.357. Haath ka aur `StackingClassifier` ka number same.
- Soft voting 0.377: sabse achhe akele model jitna hi. Kamzor logistic ne average ko peeche kheencha. Mukhiya ne use sabse kam wazan diya (1.0).
- Aakhri code mein mukhiya ne train par ke jawab dekhe: forest ne train rat rakha tha, to mukhiya ne us par andha bharosa kar liya (weight 9.9). Test log loss 0.379. Out-of-fold se 0.365.

**Kab karna chahiye?** Khud se poochho: fayda rupaye mein kitna hai? Stacking matlab live mein 3 model chalana, 3 ko monitor karna, 3 ko dobara sikhana. Competition mein 0.001 bhi jeet hai. Kaam par aksar ek achha boosting model kaafi hai. Fayda bada ho aur samay ki had na ho, tab karo.

### Galti mat karna
Mukhiya ko bhaari model banana. Woh sirf 3-5 column dekh raha hai, uske liye logistic ya ridge kaafi hai. Aur group ya samay wala data ho to stacking ke andar ka `cv` bhi waisa hi hona chahiye, warna leakage andar se aayega.

### Yaad rakho
Alag soch wale model jodo. Mukhiya ko sirf out-of-fold jawab dikhao. Fayda kharche se bada ho tabhi.

### Practice
Q45.1 5 azaad model, har ek 70% sahi. Hard vote kitna sahi? Aur agar har ek 45% sahi ho?
Q45.2 Kaunsi teen ki toli behtar: (a) XGBoost teen seed, (b) XGBoost + logistic + KNN? Kyun?
Q45.3 `StackingClassifier` mein `cv="prefit"` kab khatarnak hai?
Q45.4 Stacking se AUC 0.912 se 0.914 hua, jawab dene ka samay 5 guna. Boss ko kya bologe?
Q45.5 Regression mein teen model ka average banao. Kya average hamesha sabse achhe se behtar hota hai?

## 46. Hyperparameter Tuning: button kaise ghumayein

### Kahani
Purane radio par gaana pakadna hai. Aman har station ek-ek karke dekhta hai: grid. Riya yahan-wahan ghumati hai: random. Dadi sunti hain ki kahan awaaz saaf aayi, phir usi ke aas-paas dheere ghumati hain. Dadi wala tareeka **Bayesian** hai.

### Matlab kya hai
- **Parameter** = model khud seekhta hai (weights). **Hyperparameter** = tum chunte ho (depth, learning rate).
- **Search space** = kaunse button, kahan se kahan tak.

| Tareeka | Kaise | Kab |
|---|---|---|
| **Grid search** | har mel aazmao | 1-2 button |
| **Random search** | random mel, tay ginti mein | 3+ button, achhi shuruaat |
| **Halving** | sabko thode data par, aadhe-tihai aage | bahut khiladi, bada data |
| **Bayesian** (Optuna ka **TPE**) | pichhle nateeje dekh kar agla chuno | har koshish mehngi ho |

- **Pruning** = beech mein hi dikh jaye ki koshish kharab hai to rok do.
- **AutoML** = tool jo model bhi chune, tune bhi kare (jaise FLAML, AutoGluon). Achha baseline deta hai, par data samajhna aur leakage pakadna phir bhi tumhara kaam.

### Code
Grid aur random, dono ko 9 koshish:

```ml
import numpy as np
from scipy.stats import loguniform, randint
from sklearn.datasets import make_classification
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV

X, y = make_classification(1500, 15, n_informative=6, flip_y=0.08,
                           random_state=7)
m = HistGradientBoostingClassifier(max_iter=60, random_state=0)
grid = GridSearchCV(m, {"learning_rate": [0.03, 0.1, 0.3],
                        "max_leaf_nodes": [7, 15, 31]},
                    scoring="neg_log_loss", cv=3, n_jobs=2)
rand = RandomizedSearchCV(m, {"learning_rate": loguniform(0.01, 0.5),
                              "max_leaf_nodes": randint(4, 40),
                              "min_samples_leaf": randint(5, 60),
                              "l2_regularization": loguniform(1e-3, 10)},
                          n_iter=9, scoring="neg_log_loss", cv=3, n_jobs=2,
                          random_state=0)
for naam, s in (("grid", grid), ("random", rand)):
    s.fit(X, y)
    print(f"{naam:<7} {len(s.cv_results_['params'])} koshish, log loss "
          f"{-s.best_score_:.3f}")
    for k, v in s.best_params_.items():
        print(f"    {k} = {v:.3g}")
    lr = s.cv_results_["param_learning_rate"]
    print("    alag learning rate aazmaye:", len(set(lr)))
```

Halving, tournament ki tarah:

```ml
import numpy as np
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier
from sklearn.experimental import enable_halving_search_cv  # noqa: F401
from sklearn.model_selection import HalvingRandomSearchCV
from scipy.stats import randint

X, y = make_classification(2400, 15, n_informative=6, random_state=7)
s = HalvingRandomSearchCV(
    RandomForestClassifier(30, random_state=0),
    {"max_depth": randint(2, 20), "min_samples_leaf": randint(1, 40)},
    n_candidates=18, factor=3, min_resources=240, cv=3, random_state=0)
s.fit(X, y)
for i in range(s.n_iterations_):
    print(f"round {i + 1}: {s.n_candidates_[i]:>2} khiladi, "
          f"{s.n_resources_[i]} rows")
print("jeeta:", s.best_params_, round(s.best_score_, 3))
```

Optuna, pichhle se seekh kar:

```ml
import numpy as np
import optuna
from sklearn.datasets import make_classification
from sklearn.model_selection import StratifiedKFold, train_test_split
from xgboost import XGBClassifier
from sklearn.metrics import log_loss

optuna.logging.set_verbosity(optuna.logging.WARNING)
X, y = make_classification(1500, 15, n_informative=6, flip_y=0.08,
                           random_state=7)
Xb, Xte, yb, yte = train_test_split(X, y, test_size=0.3, random_state=0)
folds = list(StratifiedKFold(3, shuffle=True, random_state=0)
             .split(Xb, yb))

def banao(p):
    return XGBClassifier(n_estimators=120, n_jobs=2, random_state=0, **p)

def naapo(trial):
    p = {"learning_rate": trial.suggest_float("learning_rate", 0.01, 0.5,
                                              log=True),
         "max_depth": trial.suggest_int("max_depth", 2, 8),
         "min_child_weight": trial.suggest_int("min_child_weight", 1, 20),
         "subsample": trial.suggest_float("subsample", 0.5, 1.0),
         "reg_lambda": trial.suggest_float("reg_lambda", 0.01, 30,
                                           log=True)}
    loss = []
    for i, (a, b) in enumerate(folds):
        m = banao(p).fit(Xb[a], yb[a])
        loss.append(log_loss(yb[b], m.predict_proba(Xb[b])))
        trial.report(float(np.mean(loss)), i)
        if trial.should_prune():               # kharab hai, aage mat jao
            raise optuna.TrialPruned()
    return float(np.mean(loss))

study = optuna.create_study(
    direction="minimize", sampler=optuna.samplers.TPESampler(seed=0),
    pruner=optuna.pruners.MedianPruner(n_startup_trials=8))
study.optimize(naapo, n_trials=40)

hua = [t for t in study.trials if t.state.name == "COMPLETE"]
print("koshish:", len(study.trials), "| beech mein roki:",
      len(study.trials) - len(hua))
for n in (10, 20, 40):
    print(f"pehli {n} mein sabse kam:",
          round(min(t.value for t in hua if t.number < n), 3))
for k, v in study.best_params.items():
    print(f"  {k} = {v:.3g}")
imp = optuna.importance.get_param_importances(study)
print("sabse asar:", next(iter(imp)))
for naam, p in (("default", {}), ("tuned", study.best_params)):
    m = banao(p).fit(Xb, yb)
    print(f"{naam:<8} test log loss "
          f"{log_loss(yte, m.predict_proba(Xte)):.3f}")
```

Aur ab chetavni. Yahan saare model bilkul barabar hain, sab 80%:

```ml
import numpy as np

rng = np.random.default_rng(0)
asli = 0.80                                    # sab model sach mein 80%
print("kitne aazmaye   validation par best   usi ka test")
for kitne in (1, 10, 100, 1000):
    v, t = [], []
    for _ in range(200):
        va = rng.binomial(200, asli, kitne) / 200      # 200 rows
        te = rng.binomial(200, asli, kitne) / 200
        v.append(va.max()); t.append(te[va.argmax()])
    print(f"{kitne:<16}{np.mean(v):<22.3f}{np.mean(t):.3f}")
```

### Line by line
- 9 koshish mein grid ne sirf 3 alag learning rate dekhe, random ne 9. Kaunsa button zaroori hai yeh pehle se nahi pata hota, isliye random zyada zameen dekhta hai. Is baar dono ka nateeja barabar (0.396, 0.397), kyunki grid ki list humne achhi chuni thi.
- `loguniform`: 0.01 se 0.1 aur 0.1 se 1 ko barabar mauka. Learning rate aur saza wale button hamesha log paimane par (Q46.2).
- `neg_log_loss`: sklearn mein bada = achha, isliye minus. Chhaapte waqt wapas plus kiya.
- Halving: 18 khiladi 240 rows par, 6 aage 720 par, 2 final 2160 par. Yeh sklearn mein abhi bhi "experimental" hai, isliye woh ajeeb import.
- Optuna: 40 koshish, 11 beech mein roki. Sabse kam loss 10 koshish par 0.461, 40 par 0.418. Test par default 0.504, tuned 0.408. Fayda sach mein hai.
- Best depth 8 aur `min_child_weight` 1: dono hamari had ke **kinare** par. Matlab shayad behtar jawab had ke bahar hai. Search space badhao aur dobara chalao.
- Aakhri table sabse zaroori hai. 1000 barabar model aazmaye to validation par sabse achha 0.886 dikha, test par wahi 0.799. Validation set bhi rat jaata hai! Ise **validation par overfitting** kehte hain. Ilaaj: CV, bada validation, kam koshish, aur ek test jo ant mein ek baar khule.

Kaam ka kram: (1) baseline, (2) default boosting, (3) achhe feature, (4) 30-50 koshish ki tuning. Tuning aakhri kuch percent deti hai, feature aksar usse zyada.

### Galti mat karna
Poore CV ko bina soche `n_jobs=-1` par chalana. Model ke andar bhi thread hain aur bahar bhi: 8 x 8 kaam, memory khatam. Ek jagah hi parallel karo: ya search ka `n_jobs`, ya model ka.

Aur har koshish ka naya random fold mat lo. Sab button ek hi fold par jaancho, warna farak button ka hai ya fold ka, pata nahi chalega.

### Yaad rakho
3+ button: random ya Optuna. Log paimana, kinare par jawab ho to had badhao, test ek hi baar.

### Practice
Q46.1 Grid: 4 depth, 4 rate, 3 subsample, 5 fold. Kitne `fit`? Ek mein 20 second lage to kitna samay?
Q46.2 0.001 se 1 tak: 10,000 number uniform aur log uniform se lo. Har dahai mein kitne pade?
Q46.3 Optuna se `(x-3)² + (y+1)²` ko sabse kam karo. TPE aur random ko 5-5 seed par milao.
Q46.4 Tuning mein 0.90, test par 0.86. Do wajah aur do ilaaj.
Q46.5 Sirf 1 ghanta hai aur ek `fit` 2 minute ka. Tuning ka plan likho.

## 47. Model kyun bola: SHAP

### Kahani
Bank ne Aman ke chacha ka loan mana kar diya. Chacha ne poocha "kyun?" Manager bola "computer ne bola." Chacha gussa ho gaye, aur sahi hue. Agar manager kehta "pichhli teen kisht chooki, aur loan ki avadhi lambi hai", to chacha ko pata hota kya sudhaarna hai.

### Matlab kya hai

| Sawaal | Auzaar |
|---|---|
| Poore model ke liye kaunsa feature zaroori? | **permutation importance** |
| Feature badle to jawab average mein kaise badle? | **partial dependence** (PDP) |
| **Is ek** grahak ka jawab aisa kyun? | **SHAP**, **LIME** |

- **Permutation importance** = ek column phent do. Galti jitni badhi, feature utna zaroori.
- **Partial dependence** = sabke liye ek feature ki value same kar do, average jawab dekho. **ICE** = wahi, par har row ki alag line.
- **SHAP** = "aam" jawab se is jawab tak ka farak, features mein imaandaari se baanta hua. Khayal game theory ka hai (Shapley value): har feature ko har toli mein jod kar dekho, average fayda lo.
- **LIME** = is ek row ke aas-paas nakli rows bana kar wahan ek chhota seedha model lagana. Aasaan khayal, par nateeja chalane par thoda badal sakta hai.

### Code
Pehle do auzaar haath se:

```ml
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor

rng = np.random.default_rng(0)
n = 3000
d = pd.DataFrame({"size": rng.uniform(400, 1500, n),
                  "umar": rng.uniform(0, 30, n),
                  "metro_km": rng.uniform(0.2, 8, n),
                  "kismat": rng.normal(size=n)})       # bekaar
y = (10 + 0.05 * d["size"] - 0.4 * d.umar - 6 * np.log(d.metro_km)
     + rng.normal(0, 3, n))
Xtr, Xte, ytr, yte = train_test_split(d, y, random_state=0)
m = XGBRegressor(n_estimators=200, max_depth=4, learning_rate=0.1,
                 n_jobs=2, random_state=0).fit(Xtr, ytr)

def galti(X):
    return abs(yte - m.predict(X)).mean()

print(f"galti: {galti(Xte):.1f} lakh")
for c in d.columns:                            # permutation haath se
    X = Xte.copy()
    X[c] = rng.permutation(X[c].to_numpy())
    print(f"  {c:<9} phenta to galti {round(galti(X) - galti(Xte), 1) + 0:+}")

print("\nmetro_km badlo, baaki wahi (partial dependence):")
for km in (0.5, 1, 2, 4, 8):
    X = Xte.copy(); X["metro_km"] = km
    print(f"  {km:>3} km: average daam {m.predict(X).mean():.1f} lakh")
```

SHAP haath se. Teen feature hain, to har toli aazma sakte hain:

```ml
from itertools import combinations
from math import factorial
import numpy as np

def model(size, metro, park):                  # lakh mein
    return 20 + 0.04 * size - 3 * metro + (5 if park and size > 900 else 0)

aam  = {"size": 800, "metro": 4, "park": 0}    # aam ghar
yeh  = {"size": 1200, "metro": 1, "park": 1}   # hamara ghar

def v(pata):                                   # sirf yeh feature pata hon
    return model(**{k: (yeh if k in pata else aam)[k] for k in aam})

n = len(aam)
print("shuru (aam ghar):", v(()))
kul = v(())
for f in aam:
    baaki = [k for k in aam if k != f]
    phi = 0
    for r in range(n):
        for s in combinations(baaki, r):       # har mumkin toli
            w = factorial(r) * factorial(n - r - 1) / factorial(n)
            phi += w * (v((*s, f)) - v(s))
    kul += phi
    print(f"  {f:<6} {phi:+.2f}")
print("jod:", round(kul, 2), "| model ka jawab:", v(aam))
```

Library se, banaye hue loan data par:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from xgboost import XGBClassifier

rng = np.random.default_rng(0)                 # banaya hua loan data
n = 3000
d = pd.DataFrame({"kamai_hazaar": rng.lognormal(3.4, 0.5, n).round(1),
                  "purani_kisht_chooki": rng.poisson(0.7, n),
                  "loan_mahine": rng.choice([6, 12, 24, 36], n),
                  "naukri_saal": rng.exponential(4, n).round(1)})
s = (-1.2 - 0.03 * d.kamai_hazaar + 0.9 * d.purani_kisht_chooki
     + 0.03 * d.loan_mahine - 0.1 * d.naukri_saal)
y = (rng.random(n) < 1 / (1 + np.exp(-s))).astype(int)  # 1 = doob gaya
m = XGBClassifier(n_estimators=100, max_depth=3, learning_rate=0.1,
                  n_jobs=2, random_state=0).fit(d[:2500], y[:2500])

e = shap.TreeExplainer(m)(d[2500:])
print("poore data par |SHAP| ka average:")
print(pd.Series(abs(e.values).mean(0), d.columns).round(2)
      .sort_values(ascending=False).to_string())

i = int(np.argmax(m.predict_proba(d[2500:])[:, 1]))
print("\nek grahak:")
for j in np.argsort(-abs(e.values[i])):
    print(f"  {d.columns[j]:<20} = {d.iloc[2500 + i, j]:<6} "
          f"asar {e.values[i, j]:+.2f}")
jod = e.base_values[i] + e.values[i].sum()
print(f"shuru {e.base_values[i]:+.2f}, jod {jod:+.2f} -> chance "
      f"{1 / (1 + np.exp(-jod)):.2f} | model "
      f"{m.predict_proba(d[2500 + i:2501 + i])[0, 1]:.2f}")
shap.plots.beeswarm(e, show=False, plot_size=(7, 3))
```

Aur ab had. Garmi se ice cream bikti hai, pankhe to bas saath chalte hain:

```ml
import numpy as np
import pandas as pd
import shap
from xgboost import XGBRegressor

rng = np.random.default_rng(0)
n = 3000
temp = rng.normal(30, 5, n)                    # asli wajah: garmi
d = pd.DataFrame({"temp": temp,
                  "pankhe_chale": temp * 2 + rng.normal(0, 1, n)})
y = 5 * temp + rng.normal(0, 3, n)             # ice cream
for seed in (0, 1, 2):
    m = XGBRegressor(n_estimators=60, max_depth=3, colsample_bytree=0.5,
                     n_jobs=2, random_state=seed).fit(d, y)
    s = abs(shap.TreeExplainer(m)(d[:500]).values).mean(0)
    print("  ".join(f"{c} {v:.1f}" for c, v in zip(d.columns, s)))
```

### Line by line
- `size` phenta to galti 16.5 lakh badhi, `kismat` phenta to 0.0. Phentna **test** par karo, train par ratta bhi zaroori dikhega.
- PDP: metro 0.5 km par 53.8, 8 km par 38.9. 1 se 2 km jaane mein 3.5 gira, 4 se 8 mein 4.0: paas ka har km zyada mehnga. Data mein `log` wala rishta dala tha, model ne pakad liya.
- Haath wala SHAP: aam ghar 40, hamara 70. 30 ka farak bata: size 18.5, metro 9, park 2.5. Jod poora 70.
- Park ka 5 lakh fayda tabhi milta hai jab ghar 900 se bada ho. Yeh dono ka mila-jula kaam hai, isliye SHAP ne 5 ko aadha-aadha baanta: 2.5 park ko, 2.5 size ko (16 + 2.5 = 18.5).
- 3 feature mein 8 toli. 30 feature mein 100 crore se zyada. Isliye `TreeExplainer` ped ki banawat ka fayda utha kar jaldi nikaalta hai.
- Loan wale mein SHAP ka number **log-odds** mein hai, percent mein nahi. Jod +2.26, sigmoid ke baad 0.91, model ka chance bhi 0.91.
- Graph (beeswarm): har bindu ek grahak. Laal = feature ki value badi. Kisht zyada chooki (laal) daayin taraf: khatra badha. Kamai zyada (laal) baayin taraf: khatra ghata.
- Aakhri code: model sirf seed se badla. Kabhi pankhe zyada zaroori (11.5), kabhi temp (14.5). Jude hue feature mein shrey idhar-udhar ho jaata hai. Aur pankhe chalane se ice cream nahi bikegi!

Isliye **had yaad rakho**: SHAP **model** ko samjhata hai, duniya ko nahi. "Model ne yeh dekha" kaho, "is wajah se hua" nahi.

**Grahak ko samjhana** alag hunar hai:

```text
Galat : "purani_kisht_chooki ka SHAP +2.09 hai"
Sahi  : "Do badi wajah: pichhli kuch kisht samay par nahi aayi, aur loan
         ki avadhi lambi hai. 6 mahine samay par kisht doge to dobara
         aavedan karo. Galat lage to yahan shikayat karo."
```

Sirf 2-3 wajah, aam bhasha mein, aur jahan ho sake yeh bhi ki kya badal sakta hai. Loan jaise faislon mein kai desh mein wajah batana kanoon bhi maangta hai. Apni legal team se poochho.

### Galti mat karna
SHAP graph sundar dikha aur sab maan gaye. Pehle dekho model achha hai bhi ya nahi: kharab model ki safai bhi kharab. SHAP ka sabse bada fayda aksar **bug pakadna** hai: koi feature shak se zyada upar ho to wahan leakage dhoondo.

### Yaad rakho
Permutation = kaun zaroori, PDP = kaise badle, SHAP = is ek ka kyun. Teeno model ki baat hai, duniya ki wajah nahi.

### Practice
Q47.1 Feature phenta, galti nahi badhi. Do alag wajah batao.
Q47.2 Wine data par scale + logistic, phir `permutation_importance` se upar ke 4 feature.
Q47.3 Linear model ka SHAP = `w * (x - average)`. Code se jaancho, `LinearExplainer` se milao.
Q47.4 `wajah(shap_values)` likho: sabse badi 2 wajah aam bhasha mein, sirf woh jo khilaaf gayi.
Q47.5 Boss: "SHAP kehta hai discount zaroori hai, to discount double kar do." Kya bologe?

## Revision Test 8

R8.1 Ek mareez ki 10 photo hain. Kaunsa CV, aur kyun?
R8.2 Forest aur boosting: kaun variance ghatata hai, kaun bias se shuru karta hai? Zyada ped ka khatra kisme?
R8.3 `feature_importances_` mein `phone_number` sabse upar hai. Kya hua?
R8.4 Stacking mein out-of-fold prediction kyun?
R8.5 Best `max_depth` = 8 aaya aur had 2 se 8 thi. Agla kadam?
R8.6 200 model aazmaye, best CV 0.91. Boss ko kaunsa number doge?
R8.7 SHAP +0.8 ka matlab ek line mein. Yeh percent hai?

## Project 8: Appointment par Kaun Nahi Aayega

**Goal:** Chhote hospital mein bahut se log appointment le kar aate nahi. Model banao jo naye mareez ke liye bhi sahi chale. Asli imtihaan model ka nahi, **jaanch ke tareeke** ka hai.

**Kaise dikhega:**

```text
gehra RF: KFold ..., GroupKFold ...
model          log loss (CV)   fold ka std
logistic       ...
xgb tuned      ...
Chuna: ... Naye mareez par: log loss ..., AUC ...
sabse zyada khatra: ...%
```

**Niyam:**

- Data khud banao: 700 mareez, har ek ki 5 appointment. Har mareez ki ek chhupi aadat ho jo table mein nahi hai.
- Test mein poore naye mareez (`GroupShuffleSplit`). CV `GroupKFold`.
- Kam se kam chaar model: logistic, random forest, XGBoost default, XGBoost tuned (Optuna, 25 koshish).
- Average ke saath fold ka std bhi likho.
- Test ek baar. "Sabko average bolo" se tulna.

**Steps:**

1. Data banao: umar, doori, kitne din pehle li, SMS gaya ya nahi, subah ya shaam.
2. Gehre forest ko KFold aur GroupKFold dono se naapo. Farak likho.
3. Fold ek baar banao, sab model unhi par.
4. Optuna: 5 button, log paimana jahan chahiye.
5. SHAP se upar ke feature, aur sabse zyada khatre wale ek mareez ki do wajah.

**Extra challenge:** SMS bhejne se fayda hota dikhta hai. Kya yeh wajah hai ya sirf rishta? Hamare data mein SMS sikke se tay hua tha. Asli hospital mein aisa hoga? Teen line likho.
