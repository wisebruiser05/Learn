### Q33.1
`0.8 * 5 - 3 = 1`. Table mein score +1 ka chance 0.73, yaani 73%.
### Q33.2
```ml
import numpy as np
from sklearn.metrics import log_loss

y, p = np.array([1, 0, 1]), np.array([0.8, 0.3, 0.6])
har = -np.where(y == 1, np.log(p), np.log(1 - p))
print(har.round(3), "average", round(har.mean(), 4))
print("sklearn:", round(log_loss(y, p), 4))
```
Har row ki saza alag nikaali, phir average. Sabse badi saza teesri ki: sach haan tha aur model ne sirf 0.6 bola.
### Q33.3
```ml
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

d = load_breast_cancer()
Xtr, Xte, ytr, yte = train_test_split(d.data, d.target, stratify=d.target,
                                      random_state=0)
m = make_pipeline(StandardScaler(), LogisticRegression()).fit(Xtr, ytr)
print("test accuracy:", round(m.score(Xte, yte), 3), "| 1 =",
      d.target_names[1])
w = m[-1].coef_[0]
for i in np.argsort(-abs(w))[:3]:
    print(f"{d.feature_names[i]:<22} w {w[i]:+.2f}  "
          f"odds x {np.exp(w[i]):.2f}")
```
Yahan 1 = benign (theek). Weight minus hai, matlab yeh naap badhe to theek hone ke odds ghatte hain. Scale karne ke baad "ek badhna" matlab ek std badhna hai. Is data ke bahut se feature ek doosre ki copy jaise hain, isliye ek-ek weight ko akela sach mat maano.
### Q33.4
`w` score mein judta hai, chance mein nahi. `e^0.7` lagbhag 2, matlab **odds** do guna. Chance kitna badhega yeh is par hai ki pehle kahan the: 50% se 67% hoga, par 98% se sirf 99%.
### Q33.5
Overfitting: model ne train rat liya aur jhoothe bharose se bol raha hai. `alpha` badhao (purane code mein `C` ghatao), aur sahi value cross-validation se chuno.
### Q34.1
Kul 1000. Accuracy = 970/1000 = 0.97. Precision = 40/50 = 0.80. Recall = 40/60 = 0.67. F1 = 2 * 0.8 * 0.667 / 1.467 = 0.73. "Sabko 0" ki accuracy 940/1000 = 0.94: isliye 0.97 utna bada nahi jitna sunne mein lagta hai.
### Q34.2
(a) Recall: chhootna khatarnak, dobara jaanch sasti. (b) Precision: zaroori mail delete ho gayi to wapas nahi. (c) Recall: ek bhi nikal gayi to bura, achhi video rukne par insaan dekh lega.
### Q34.3
```ml
from sklearn.metrics import precision_recall_fscore_support

def naap(sach, bola):
    jodi = list(zip(sach, bola))
    tp, fp, fn = (jodi.count(j) for j in ((1, 1), (0, 1), (1, 0)))
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return round(p, 3), round(r, 3), round(f, 3)

sach, bola = [1, 1, 0, 0, 1], [1, 0, 1, 0, 1]
print(naap(sach, bola))
print([round(float(x), 3) for x in precision_recall_fscore_support(
    sach, bola, average="binary")[:3]])
print("kabhi 1 nahi bola:", naap(sach, [0] * 5))
```
Zero wale case ko pehle soch lena hi achhe function ki nishaani hai. sklearn mein yahi kaam `zero_division` karta hai.
### Q34.4
B jab bolta hai sahi bolta hai, par 3 mein se 2 fraud chhod deta hai. Fraud mehnga hai aur alarm dekhne wale log hain, to zyada tar team A legi: aadhe fraud pakde jaate hain. Agar har alarm par card band ho jaata hai aur grahak naaraaz hota hai, to B. F1 ne yeh farak dikhaya hi nahi.
### Q34.5
"Positive class kitni badi hai?" (1% ho to kuch na karne wala model bhi 99% laata hai) aur "precision aur recall kitne hain, baseline ke saamne?"
### Q35.1
Jodiyan: (0.8 vs 0.6) sahi, (0.8 vs 0.2) sahi, (0.4 vs 0.6) galat, (0.4 vs 0.2) sahi. AUC = 3/4 = 0.75.
### Q35.2
```ml
import numpy as np

def had_for_recall(y, p, chahiye=0.9):
    y, p = np.asarray(y), np.asarray(p)
    for had in np.unique(p)[::-1]:             # oonchi se neeche
        if (p[y == 1] >= had).mean() >= chahiye:
            return float(had)

rng = np.random.default_rng(0)
y = (rng.random(2000) < 0.1).astype(int)
p = np.clip(rng.normal(0.25 + 0.35 * y, 0.15), 0, 1)
had = had_for_recall(y, p)
bola = p >= had
print(f"had {had:.2f} | recall {bola[y == 1].mean():.2f}"
      f" | precision {y[bola].mean():.2f}")
```
Oonchi se neeche chale, isliye pehli jagah jo mili wahi sabse kam jhoothe alarm wali hai. 90% pakadne ki keemat: precision sirf 0.36. Yeh had validation data par nikaalni hai.
### Q35.3
`50 / (50 + 2000) = 0.024`. 2.4% shak par bhi test karao. Yeh tabhi sahi hai jab model ke chance calibrated hon.
### Q35.4
```ml
import numpy as np
from sklearn.metrics import brier_score_loss, roc_auc_score

y = np.array([1, 0, 1, 0])
p = np.array([0.8, 0.3, 0.6, 0.1])
print("Brier haath se:", round(((p - y) ** 2).mean(), 4),
      "| sklearn:", round(brier_score_loss(y, p), 4))
q = p ** 3
print("p cube karke: Brier", round(brier_score_loss(y, q), 4),
      "| AUC", roc_auc_score(y, p), "->", roc_auc_score(y, q))
```
Cube karne se kram wahi raha, isliye AUC wahi. Par 0.6 ab 0.22 ban gaya, sachchai bigdi, isliye Brier kharab.
### Q35.5
Fraud bahut kam ho to AUC achha hone par bhi list ke upar jhoothe alarm bhar jaate hain, kyunki theek log hazaron guna zyada hain. Team ke kaam ka naap: **precision@100** (top 100 mein kitne sach), aur PR-AUC.
### Q36.1
4.5 se doori: 6 (1.5), 2 (2.5), 7 (2.5), 1 (3.5), 9 (4.5). k=1: B. k=3: B, A, B = B. k=5: 3 B, 2 A = B.
### Q36.2
```ml
import numpy as np
from sklearn.neighbors import KNeighborsClassifier

X = np.array([[1.0], [4.0], [4.2], [9.0]])
y = np.array(["A", "B", "B", "A"])

def knn(naya, k):
    d = abs(X[:, 0] - naya)
    vote = {}
    for i in np.argsort(d)[:k]:
        vote[str(y[i])] = vote.get(str(y[i]), 0) + 1 / (d[i] + 1e-9)
    return max(vote, key=vote.get), {k: round(float(v), 2)
                                     for k, v in vote.items()}

print("wajan wala :", knn(1.5, 3))
for w in ("uniform", "distance"):
    m = KNeighborsClassifier(3, weights=w).fit(X, y)
    print(f"sklearn {w:<8}:", m.predict([[1.5]])[0])
```
Do B the par door, ek A bahut paas. Wazan dene se A jeeta. `1e-9` isliye ki doori 0 ho to bhaag na phate.
### Q36.3
Hamesha sabse badi class bolega: yeh to baseline ban gaya. Even k mein 2-2 ki barabari ho sakti hai. Do class mein odd k lo.
### Q36.4
```ml
import numpy as np
from sklearn.neighbors import KNeighborsRegressor

size = np.array([[500], [600], [800], [1000], [1200]])
daam = np.array([25, 30, 42, 50, 61])
paas = np.argsort(abs(size[:, 0] - 850))[:2]
print("padosi:", size[paas, 0], "average:", daam[paas].mean())
print("sklearn:", KNeighborsRegressor(2).fit(size, daam).predict([[850]]))
print("5000 sq ft:", KNeighborsRegressor(2).fit(size, daam)
      .predict([[5000]]))
```
5000 sq ft par bhi sabse bade do gharon ka average, 55.5 lakh. KNN data ki had ke bahar nahi soch sakta, tree ki tarah.
### Q36.5
Dikkat: poora data memory mein, aur har jawab par crore doori ka hisaab. 300 feature mein "paas" ka matlab bhi kamzor. Raaste: feature ghatao (chhantai ya PCA, Chapter 50) aur ANN index lagao. Ya KNN chhod kar boosting jaisa model lo jo jawab dete waqt training data nahi dekhta.
### Q37.1
`(2 + 1) / (10 + 17) = 3 / 27 = 0.11`.
### Q37.2
```ml
from math import log

p = [0.001] * 200
guna = 1.0
for x in p:
    guna *= x
print("guna:", guna)
print("log ka jod:", round(sum(log(x) for x in p), 1))
```
Guna itna chhota ho gaya ki computer ne 0 maan liya (**underflow**). Log mein wahi baat aaram se likhi jaati hai.
### Q37.3
(a) GaussianNB. (b) MultinomialNB. (c) BernoulliNB.
### Q37.4
```ml
def badlo(p, pehle, ab):
    """p = spam ka chance; pehle/ab = spam ka hissa training/live mein"""
    odds = p / (1 - p)
    odds *= (ab / (1 - ab)) / (pehle / (1 - pehle))
    return odds / (1 + odds)

for p in (0.5, 0.9, 0.99):
    print(f"{p} -> {badlo(p, 0.5, 0.05):.2f}")
```
0.9 wala bharosa live mein sirf 0.32 hai! Asli duniya mein spam kam hai, to saboot zyada chahiye. Yeh tab chalta hai jab spam ka hissa hi badla ho, spam ki shakal nahi.
### Q37.5
Nahi, dono mein shabd wahi hain, ginti wahi. Ilaaj: do shabd saath gino (**bigram**, `ngram_range=(1, 2)`), tab "accha nahi" apna alag feature banta hai.
### Q38.1
Lambai = `sqrt(9 + 16) = 5`. Margin = `2 / 5 = 0.4`. `w` chhota to sadak chaudi. Isliye SVM `w` ko chhota rakhne ki koshish karta hai.
### Q38.2
```ml
from sklearn.datasets import make_circles
from sklearn.model_selection import cross_val_score
from sklearn.svm import SVC

X, y = make_circles(400, noise=0.1, factor=0.5, random_state=0)
for k in ("linear", "rbf"):
    print(k, cross_val_score(SVC(kernel=k), X, y, cv=5).mean().round(2))
r = (X ** 2).sum(axis=1, keepdims=True)        # beech se doori ka square
print("linear + naya feature",
      cross_val_score(SVC(kernel="linear"), r, y, cv=5).mean().round(2))
```
Linear tukka laga raha tha. Beech se doori wala ek feature banaya to linear bhi perfect. Kernel yahi kaam chupke se karta hai. Sahi feature sochna kabhi-kabhi bade model se behtar hai.
### Q38.3
```ml
from sklearn.datasets import load_wine
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

X, y = load_wine(return_X_y=True)
for naam, m in (("bina scale", SVC()),
                ("scale", make_pipeline(StandardScaler(), SVC()))):
    print(f"{naam:<11}", cross_val_score(m, X, y, cv=5).mean().round(2))
```
Ek line ka farak. KNN mein bhi yahi dekha tha, dono doori par chalte hain.
### Q38.4
Overfitting. `gamma` ghatao (nazar door tak) aur `C` ghatao (galti ko thoda maaf karo). Dono ka grid saath mein, cross-validation se.
### Q38.5
Nahi. RBF SVM ka training samay rows ke square jaisa ya usse tez badhta hai, 5 lakh par bahut lamba. `LinearSVC`, `SGDClassifier` ya gradient boosting lo. Zid ho to 10-20 hazaar ke namoone par aazma kar dekho ki fayda hai bhi ya nahi.
### Q39.1
`1 - (0.6² + 0.4²) = 1 - 0.52 = 0.48`.
### Q39.2
```ml
from math import log2

def H(*n):
    return -sum(x / sum(n) * log2(x / sum(n)) for x in n if x)

pehle = H(5, 5)
baad = 0.4 * H(4, 0) + 0.6 * H(1, 5)
print(f"pehle {pehle:.3f}  baad {baad:.3f}  gain {pehle - baad:.3f}")
```
Gain 0.61 bits: achha sawaal. Perfect sawaal ka gain 1 hota.
### Q39.3
```ml
import numpy as np
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

X, y = load_wine(return_X_y=True)
Xtr, Xte, ytr, yte = train_test_split(X, y, stratify=y, random_state=0)
s = StandardScaler().fit(Xtr)
a = DecisionTreeClassifier(random_state=0).fit(Xtr, ytr).predict(Xte)
b = DecisionTreeClassifier(random_state=0).fit(
    s.transform(Xtr), ytr).predict(s.transform(Xte))
print("alag jawab:", int((a != b).sum()), "of", len(yte))
```
Tree sirf "kis taraf" dekhta hai. Scaling se kram nahi badalta, had bas naye naap mein likhi jaati hai.
### Q39.4
```ml
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.tree import DecisionTreeClassifier

d = load_breast_cancer()
rng = np.random.default_rng(0)
for i in range(4):
    j = rng.choice(len(d.data), 300, replace=False)
    t = DecisionTreeClassifier(random_state=0).fit(d.data[j], d.target[j])
    print(f"{d.feature_names[t.tree_.feature[0]]:<22} "
          f"<= {t.tree_.threshold[0]:.2f}  patte {t.get_n_leaves()}")
```
Pehla sawaal kabhi "worst radius", kabhi "worst perimeter", aur patton ki ginti 11 se 15. Data thoda badla, ped badla. Yahi variance hai, aur isi ka fayda Random Forest uthata hai (Chapter 42).
### Q39.5
Sabse mehnge wale patte ka average, yaani purane daam ki had ke andar hi. Naye mehnge model par hamesha kam bolega. Ilaaj: naya data, ya naye daam ka percent andaza lagao, ya linear hissa jodo.
### Q40.1
```ml
import numpy as np

def softmax(z):
    e = np.exp(z - np.max(z))
    return (e / e.sum()).round(3)

print(softmax(np.array([1, 1, 1])))
print(softmax(np.array([1000, 1001])))
```
Sab barabar to sab ka ek tihai. Doosre mein `exp(1000)` computer ki had se bahar hai, isliye pehle sabse bada ghataya: `[-1, 0]`.
### Q40.2
(a) Multi-label. (b) Multi-class. (c) Ordinal. (d) Multi-class.
### Q40.3
OvR: 20. OvO: `20 * 19 / 2 = 190`. Har OvO model sirf do class ka data dekhta hai, isliye chhota hota hai.
### Q40.4
```ml
import numpy as np

rng = np.random.default_rng(0)
p = rng.beta(5, 1, 10_000)                     # sabse bada chance
sahi = rng.random(10_000) < p                  # calibrated model
print("had   insaan ko  kul kharcha")
for had in (0, 0.5, 0.7, 0.8, 0.9, 0.95):
    do = p < had
    kul = 5 * do.sum() + 25 * (~do & ~sahi).sum()
    print(f"{had:<6}{do.mean():<11.0%}Rs {kul}")
```
Khud karo to nuksaan `(1 - p) * 25`, insaan ko do to 5. Barabar tab jab `1 - p = 0.2`, yaani had **0.8**. Table mein bhi sabse sasta wahi hai. Yeh data maan kar bana hai ki chance calibrated hain, asli model mein pehle yeh jaancho.
### Q40.5
Har class ka recall aur ginti saath mein dekho. Aksar chhoti class doob rahi hoti hain. Phir confusion matrix se sabse uljhi jodiyan nikaalo: label galat hain, class mila deni chahiye, ya un class ka data aur chahiye?
### R7.1
Sigmoid: ek score ko chance banata hai. Softmax: kai score ko aise chance jinka jod 1. Log loss: galat baat par jitna bharosa, utni badi saza.
### R7.2
TP 8, FP 42, FN 2, TN 948. Precision 8/50 = 0.16, recall 8/10 = 0.80, accuracy 956/1000 = 0.956. "Sabko 0" ki accuracy 0.99 hoti, phir bhi yeh model zyada kaam ka hai.
### R7.3
AUC sirf kram dekhta hai. Chance bahut bade ya chhote bole to Brier bigadta hai. Ilaaj: calibration (Platt ya isotonic), alag data ya cross-validation par.
### R7.4
```ml
from sklearn.metrics import f1_score

sach = ["A"] * 90 + ["B"] * 10
bola = ["A"] * 100
print("micro", f1_score(sach, bola, average="micro"),
      "| macro", round(f1_score(sach, bola, average="macro",
                                zero_division=0), 2))
```
Micro ne chhupa liya, macro ne pakad liya ki B class poori doobi hai.
### R7.5
KNN, SVM, regularized logistic: haan. Tree: nahi. Gaussian Naive Bayes: nahi, woh har feature ka apna average aur phailaav rakhta hai.
### R7.6
Chinta ki. Poora ped har row ko apna patta de sakta hai. Test ya cross-validation dekho, aur depth ya `min_samples_leaf` lagao.
### R7.7
Multinomial Naive Bayes aur regularized logistic regression, dono text par tez aur majboot. Doori wale model 5000 feature mein pareshan hote hain: sab point lagbhag barabar door dikhte hain.
### P7
```ml
import numpy as np
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, brier_score_loss,
                             precision_score, recall_score)
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

rng = np.random.default_rng(11)                # banaya hua data
n = 8000
d = pd.DataFrame({
    "daam": rng.lognormal(6.5, 0.6, n).round(),
    "purane_order": rng.poisson(3, n),
    "purani_wapsi": rng.beta(1, 6, n).round(2),
    "pata_poora": rng.integers(0, 2, n),
    "shehar": rng.choice(["bada", "chhota", "gaon"], n, p=[.5, .3, .2]),
})
score = (-2.6 + 5 * d.purani_wapsi - 0.25 * d.purane_order
         - 0.9 * d.pata_poora + 0.5 * np.log(d.daam / 600)
         + d.shehar.map({"bada": 0, "chhota": 0.3, "gaon": 0.8}))
y = (rng.random(n) < 1 / (1 + np.exp(-score))).astype(int)
print(f"{n} order, wapas aaye {y.mean():.1%}")

Xb, Xte, yb, yte = train_test_split(d, y, stratify=y, test_size=0.2,
                                    random_state=0)
Xtr, Xva, ytr, yva = train_test_split(Xb, yb, stratify=yb, test_size=0.25,
                                      random_state=0)

WAPSI, CALL, BACHE = 150, 12, 0.6              # call se 60% wapsi rukti
def kharcha(y, call):
    bache_hue = WAPSI * np.where(call, 1 - BACHE, 1)
    return int((y * bache_hue).sum() + CALL * call.sum())

def pipe(model):
    num = ["daam", "purane_order", "purani_wapsi"]
    return make_pipeline(make_column_transformer(
        (StandardScaler(), num),
        (OneHotEncoder(handle_unknown="ignore"), ["shehar"]),
        remainder="passthrough"), model)

models = {"logistic": pipe(LogisticRegression()),
          "naive bayes": pipe(GaussianNB()),
          "tree": pipe(DecisionTreeClassifier(max_depth=5, random_state=0))}
hadein = np.linspace(0.01, 0.6, 60)
print("model        PR-AUC  Brier  had   validation kharcha")
result = {}
for naam, m in models.items():
    p = m.fit(Xtr, ytr).predict_proba(Xva)[:, 1]
    had = min(hadein, key=lambda h: kharcha(yva, p >= h))
    result[naam] = (kharcha(yva, p >= had), had)
    print(f"{naam:<13}{average_precision_score(yva, p):.2f}    "
          f"{brier_score_loss(yva, p):.3f}  {had:.2f}  "
          f"Rs {result[naam][0]}")
chuna = min(result, key=result.get)
m, had = models[chuna], result[chuna][1]
print("Chuna:", chuna, "| formula wali had:",
      round(CALL / (WAPSI * BACHE), 3))

p = m.predict_proba(Xte)[:, 1]
call = p >= had
print("\nTEST (ek hi baar)")
for naam, c in (("kisi ko nahi", np.zeros(len(yte), bool)),
                ("sabko", np.ones(len(yte), bool)), ("model se", call)):
    print(f"call {naam:<13} Rs {kharcha(yte, c)}")
print(f"call {call.mean():.0%} order par | recall "
      f"{recall_score(yte, call):.2f} | precision "
      f"{precision_score(yte, call):.2f}")
for s in ("bada", "chhota", "gaon"):
    j = (Xte.shehar == s).to_numpy()
    print(f"  {s:<7} order {j.sum():>4}  sach {yte[j].mean():.0%}  "
          f"model {p[j].mean():.0%}  recall "
          f"{recall_score(yte[j], call[j]):.2f}")

pata_nahi = abs(p - had) < 0.02
print(f"had ke bilkul paas (insaan dekhe): {pata_nahi.mean():.0%}")
```
Logistic jeeta, aur yeh koi chamatkar nahi: data humne sigmoid se hi banaya tha. Asli data par tree ya boosting jeet sakta hai.

Validation wali had formula wali ke bilkul paas hai, kyunki logistic ke chance yahan sachche hain. Test par model wala tareeka dono seedhe tareekon se sasta hai: sabko call karna to kuch na karne se bhi mehnga pada.

Recall 0.52 dekh kar mat ghabrao. Yahan maqsad sab wapsi pakadna nahi, rupaye bachana hai. Shehar wale hisse mein dekho: "chhota" ka recall sabse kam hai. Asli kaam mein poochho kyun, aur kya yeh insaaf hai (Chapter 73).
