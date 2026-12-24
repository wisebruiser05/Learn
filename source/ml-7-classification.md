# Part 7: Classification, kaunsa hoga?

## 33. Logistic Regression: haan ka kitna chance?

### Kahani
Riya ke bhai ka test hai. Papa poochte hain, "Paas hoga?" Riya "haan" ya "nahi" nahi bolti. Woh dekhti hai ki usne kitne ghante padha, aur bolti hai, "70% chance hai." Ek ghanta aur padh le to chance badhega, par 100% se upar kabhi nahi jayega. Logistic regression yahi karta hai.

### Matlab kya hai
- **Classification** = kaunse dabbe mein? Paas ya fail, spam ya asli.
- Chapter 28 ki seedhi line `w * x + b` kuch bhi bol sakti hai: minus 2, 1.7. Chance 0 aur 1 ke beech hona chahiye.
- **Sigmoid** = ek function jo kisi bhi number ko 0 aur 1 ke beech daba deta hai: `1 / (1 + e^-z)`.
- **Logistic regression** = pehle line se score nikaalo, phir sigmoid se chance. Naam mein "regression" hai, kaam classification ka.
- **Odds** = hone ka chance bhaag na hone ka chance. 80% chance matlab odds 4: "chaar ke muqable ek".
- **Log loss** = saza. Galat baat par jitna zyada bharosa, utni badi saza.
- **Decision boundary** = woh rekha jahan chance theek 50% hai. Ek taraf paas, doosri taraf fail.

Coefficient ka matlab yahan thoda alag hai: `x` ek badha to odds `e^w` guna ho jaate hain.

### Code
Pehle do chhote purze:

```ml
import numpy as np

def sigmoid(z):
    return 1 / (1 + np.exp(-z))

for z in (-4, -1, 0, 1, 4):
    print(f"score {z:+d} -> chance {sigmoid(z):.2f}")

def log_loss(y, p):
    return -np.log(p if y == 1 else 1 - p)

print("Bachcha paas hua. Model ne kitna chance bola tha?")
for p in (0.9, 0.5, 0.1, 0.01):
    print(f"  {p:<5} saza {log_loss(1, p):.2f}")
```

Ab poora model haath se. Yeh Chapter 29 wala gradient descent hi hai, bas andaze par sigmoid laga hai:

```ml
import numpy as np
from sklearn.linear_model import LogisticRegression

ghante = np.array([1, 2, 2, 3, 4, 4, 5, 6, 7, 8])
paas   = np.array([0, 0, 0, 1, 0, 1, 0, 1, 1, 1])

w = b = 0.0
for kadam in range(20_001):
    p = 1 / (1 + np.exp(-(w * ghante + b)))
    if kadam in (0, 100, 20_000):
        loss = -np.where(paas == 1, np.log(p), np.log(1 - p)).mean()
        print(f"kadam {kadam:>5}: loss {loss:.3f}  w {w:.2f}  b {b:.2f}")
    galti = p - paas                           # chance minus sach
    w -= 0.05 * (galti * ghante).mean()
    b -= 0.05 * galti.mean()

m = LogisticRegression(alpha=0).fit(ghante[:, None], paas)
print(f"sklearn: w {m.coef_[0, 0]:.2f}  b {m.intercept_[0]:.2f}")
print("5 ghante:", m.predict_proba([[5]])[0].round(2), "[fail, paas]")
print("50-50 kahan:", round(-b / w, 1), "ghante")
print("ek ghanta badha to odds kitne guna:", round(np.exp(w), 2))
```

Do feature ho to boundary ek rekha ban jaati hai. Data banaya hua hai:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(0)
n = 400
ghante = rng.uniform(0, 8, n)
neend = rng.uniform(3, 10, n)
score = 0.9 * ghante + 0.5 * neend - 6.5
paas = rng.random(n) < 1 / (1 + np.exp(-score))
X = np.column_stack([ghante, neend])

m = LogisticRegression(alpha=0).fit(X[:300], paas[:300])
print("weights:", m.coef_[0].round(2), "b:", m.intercept_.round(2))
print("odds guna:", np.exp(m.coef_[0]).round(2))
print("naye 100 par sahi:", round(m.score(X[300:], paas[300:]), 2))

plt.figure(figsize=(5.6, 3.6))
for ok, rang, naam in ((0, "tab:red", "fail"), (1, "tab:blue", "paas")):
    plt.scatter(*X[paas == ok].T, s=10, color=rang, label=naam)
gx = np.array([0, 8])
w1, w2 = m.coef_[0]
for chance, dhaari in ((0.1, ":"), (0.5, "-"), (0.9, "--")):
    z = np.log(chance / (1 - chance))          # chance se score
    plt.plot(gx, (z - m.intercept_[0] - w1 * gx) / w2, dhaari,
             color="black", label=f"chance {chance:.0%}")
plt.ylim(3, 10); plt.xlabel("padhai (ghante)"); plt.ylabel("neend (ghante)")
plt.legend(loc="center left", bbox_to_anchor=(1, 0.5))
```

Feature zyada aur rows kam hon to ratta lagta hai. Chapter 32 wali lagaam yahan bhi chalti hai:

```ml
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss

rng = np.random.default_rng(0)
X = rng.normal(size=(1060, 30))
chance = 1 / (1 + np.exp(-(1.5 * X[:, 0] - X[:, 1])))
y = (rng.random(1060) < chance).astype(int)
tr, te = slice(0, 60), slice(60, None)         # 60 rows, 30 feature

print("alpha   sabse bada weight  train loss  test loss")
for a in (0.001, 1, 10, 1000):
    m = LogisticRegression(alpha=a, max_iter=5000).fit(X[tr], y[tr])
    print(f"{a:<8}{abs(m.coef_).max():>12.2f}"
          f"{log_loss(y[tr], m.predict_proba(X[tr])):>15.2f}"
          f"{log_loss(y[te], m.predict_proba(X[te])):>11.2f}")
l1 = LogisticRegression(alpha=10, l1_ratio=1).fit(X[tr], y[tr])
print("L1 ke baad bache feature:", np.flatnonzero(l1.coef_[0]).tolist())
```

### Line by line
- Score 0 matlab 50%. Score 4 par 98%, minus 4 par 2%. Kinaron par sigmoid chapta ho jaata hai.
- Bachcha paas hua aur model ne 0.01 bola tha: saza 4.61. 0.9 bola tha: 0.11. Isliye model jhoothe bharose se darta hai.
- `galti = p - paas`: chance minus sach. Gradient ki shakal linear regression jaisi hi nikalti hai.
- `kadam 0` par loss 0.693 hai. Yeh "hamesha 50% bolo" ka log loss hai. Yaad rakho: do dabbe wale sawaal mein, jahan dono barabar hon, 0.69 ke aas-paas matlab model ne kuch nahi seekha.
- Haath ka aur sklearn ka `w`, `b` same. `alpha=0` matlab lagaam band.
- 5 ghante par 69%, aur 4.1 ghante par 50-50. Har ghanta odds ko 2.39 guna karta hai. Dhyan do: **odds** guna hue, chance nahi.
- Graph mein teeno rekhayein seedhi hain aur ek doosre ke barabar chalti hain. Rekha ke aas-paas laal aur neele mile hue hain, kyunki kismat ka bhi haath hai. Isliye naye 100 par 81% sahi, 100% nahi.
- Aakhri code: `alpha` 0.001 par train loss 0.00 aur test loss 8.87. Weight 12 tak pahunch gaya. Model ne 60 rows rat li aur naye data par poore bharose se galat bola.
- Default `alpha=1` bhi yahan test par 0.69 se kharab hai. Default sirf shuruaat hai, chunna cross-validation se (Chapter 41).
- **L1** (`l1_ratio=1`) ne sirf feature 0 bachaya. Asli kaam ke do the, 0 aur 1. Lagaam zyada kasi to kaam ka feature bhi gaya.

Ek zaroori baat purane code ke liye. Bahut si kitaabon mein `LogisticRegression(C=10)` milega. `C` ulta chalta hai: `C = 1 / alpha`. scikit-learn 1.10 se `alpha` aaya aur `C` hataya ja raha hai. Tumhare paas purana version ho aur `alpha` par error aaye, to `C=1/alpha` likho.

### Galti mat karna
Pehli: scaling bhoolna. Lagaam weight ke size par lagti hai, isliye pehle `StandardScaler`. Log yeh bhool jaate hain kyunki model bina error ke chal jaata hai.

Doosri: 0/1 ke jawab par `LinearRegression` chalana. Woh 1.4 ya minus 0.2 jaisa "chance" bhi de sakta hai.

### Yaad rakho
Line se score, sigmoid se chance, log loss se saza. Har nayi classification mein pehla asli model yahi rakho: tez, samajhne layak, aur harana mushkil.

### Practice
Q33.1 `w = 0.8`, `b = -3`. 5 ghante padhne par score aur chance? Upar ki table se andaza lagao.
Q33.2 Sach `[1, 0, 1]`, chance `[0.8, 0.3, 0.6]`. Log loss haath se code karo aur sklearn se milao.
Q33.3 `load_breast_cancer` par scale + logistic lagao. Test accuracy aur teen sabse bade weight, odds ke saath.
Q33.4 Dost kehta hai "w = 0.7 matlab chance 70% badh gaya". Usko sahi baat samjhao.
Q33.5 Train log loss 0.00, test 5. Kya hua, aur kaunsa ek button ghumaoge?

## 34. Confusion Matrix: galti kis kism ki?

### Kahani
School ki nurse bukhar jaanchti hai. Do tarah se galti ho sakti hai. Theek bachche ko ghar bhej diya: uski padhai gayi. Bukhar wale ko class mein baitha diya: poori class beemar. Dono galti hain, par barabar nahi. Isliye "kitne sahi" kaafi nahi, yeh bhi poochho ki "kaunsi galti".

### Matlab kya hai
Jise dhoond rahe ho use **positive** (1) bolo. Bukhar, fraud, spam.

| | Model bola 1 | Model bola 0 |
|---|---|---|
| **Sach 1** | **TP** pakda | **FN** chhoot gaya |
| **Sach 0** | **FP** jhootha alarm | **TN** sahi chhoda |

Is table ko **confusion matrix** kehte hain. Isse sab naap bante hain:

| Naap | Sawaal | Formula |
|---|---|---|
| **Accuracy** | kul kitne sahi? | (TP + TN) / sab |
| **Precision** | jinhe pakda, unme kitne sach mein the? | TP / (TP + FP) |
| **Recall** | jitne the, unme se kitne pakde? | TP / (TP + FN) |
| **Specificity** | theek walon mein kitno ko chhoda? | TN / (TN + FP) |
| **F1** | precision aur recall dono theek? | 2PR / (P + R) |
| **F-beta** | F1, par ek ko zyada wazan | beta 2: recall, beta 0.5: precision |
| **MCC** | chaaron khaane mila kar ek number | -1 se 1, tukka = 0 |

Teen ya zyada class ho to average ke tareeke:

- **Macro** = har class ka number nikaalo, seedha average. Chhoti class ki bhi poori awaaz.
- **Micro** = saari ginti ek saath jodo. Badi class ki awaaz zyada.
- **Weighted** = macro jaisa, par class ke size ka wazan.

### Code
Nurse ke 10 bachche, haath se gino:

```ml
import numpy as np

sach  = np.array([1, 1, 1, 1, 0, 0, 0, 0, 0, 0])   # 1 = bukhar hai
bola  = np.array([1, 1, 1, 0, 1, 0, 0, 0, 0, 0])

TP = int(((bola == 1) & (sach == 1)).sum())
FP = int(((bola == 1) & (sach == 0)).sum())
FN = int(((bola == 0) & (sach == 1)).sum())
TN = int(((bola == 0) & (sach == 0)).sum())
print("TP", TP, "FP", FP, "FN", FN, "TN", TN)

precision = TP / (TP + FP)
recall = TP / (TP + FN)
print("accuracy   ", (TP + TN) / len(sach))
print("precision  ", precision, "| recall", recall)
print("specificity", round(TN / (TN + FP), 2))
print("F1         ", 2 * precision * recall / (precision + recall))
```

Ab accuracy ka jaal. 1000 len-den mein 20 fraud:

```ml
import numpy as np
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
    fbeta_score, matthews_corrcoef, precision_score, recall_score)

rng = np.random.default_rng(0)
sach = np.zeros(1000, int); sach[:20] = 1      # 1000 mein 20 fraud
aalsi = np.zeros(1000, int)                    # hamesha "sab theek"
model = sach.copy()
model[:5] = 0                                  # 5 fraud chhoote
model[rng.choice(np.arange(20, 1000), 30, replace=False)] = 1

print(confusion_matrix(sach, model), "<- row = sach, column = bola")
print("naam   acc   prec  rec   F1    F2    F0.5  MCC")
for naam, p in (("aalsi", aalsi), ("model", model)):
    n = [accuracy_score(sach, p),
         precision_score(sach, p, zero_division=0), recall_score(sach, p),
         f1_score(sach, p), fbeta_score(sach, p, beta=2),
         fbeta_score(sach, p, beta=0.5), matthews_corrcoef(sach, p)]
    print(naam, " ".join(f"{v:5.2f}" for v in n))
```

Teen phal, jinme aam bahut zyada:

```ml
import numpy as np
from sklearn.metrics import classification_report, f1_score

sach = ["aam"] * 80 + ["seb"] * 15 + ["kela"] * 5
bola = (["aam"] * 78 + ["seb"] * 2             # 80 aam
        + ["seb"] * 11 + ["aam"] * 4           # 15 seb
        + ["kela"] * 1 + ["aam"] * 4)          # 5 kele
print(classification_report(sach, bola, digits=2))
for a in ("micro", "macro", "weighted"):
    print(f"{a:<9} F1 {f1_score(sach, bola, average=a):.2f}")
```

### Line by line
- Nurse ne 4 bukhar walon mein se 3 pakde (recall 0.75). Jin 4 ko pakda unme 3 sach mein beemar the (precision 0.75).
- `aalsi` model kuch nahi karta, bas "sab theek" bolta hai. Accuracy 0.98! Asli model ki accuracy usse **kam** hai, 0.96, jabki usne 20 mein se 15 fraud pakde. Yahi **accuracy ka jaal** hai: jab ek class bahut chhoti ho, accuracy mat dekho.
- Aalsi ka recall, F1 aur MCC teeno 0. Yeh naap dhoka nahi khaate.
- Model ka recall 0.75 aur precision 0.33 hai. Isliye F2 (recall ko wazan) 0.60 aur F0.5 (precision ko wazan) 0.38.
- sklearn mein matrix ki **row sach hai, column andaza**. Kuch doosre tools ulta dikhate hain, isliye hamesha likha dekho.
- Phal wali report: accuracy 0.90, sab khush. Par 5 kelon mein se sirf 1 pakda gaya (recall 0.20). Macro F1 0.69 ne yeh bata diya, micro aur weighted ne chhupa liya.
- Har item ka ek hi label ho to micro F1 aur accuracy same number hote hain. Dono 0.90 hain, dekho.

Kaam par kaunsa naap? Pehle poochho kaunsi galti mehngi hai:

| Kaam | Mehngi galti | Dekho |
|---|---|---|
| Bimari ki pehli jaanch | FN: mareez chhoota | recall |
| Spam filter | FP: zaroori mail gayi | precision |
| Dono galti mehngi, class chhoti | dono | F1, MCC, PR curve (Chapter 35) |
| Dono class barabar, galti barabar | koi nahi | accuracy theek hai |

### Galti mat karna
Akela recall ya akela precision mat batao. Sabko "fraud" bol do to recall 1.00 ho jaata hai. Ek ko pakka karke doosra batao: "95% fraud pakadte hain, aur har 10 alarm mein 4 sach hote hain." Aur F1 ko raja mat maano: woh maan leta hai ki dono galti barabar mehngi hain, jo asal mein kam hi hota hai.

### Yaad rakho
Precision: pakde hue mein kitne sach. Recall: sach walon mein kitne pakde. Pehle galti ki keemat, phir naap.

### Practice
Q34.1 TP 40, FP 10, FN 20, TN 930. Accuracy, precision, recall, F1 nikaalo. "Sabko 0" wale ki accuracy?
Q34.2 Precision ya recall: (a) airport par bag ki jaanch, (b) mail apne aap delete karna, (c) bachchon ke app mein gandi video rokna?
Q34.3 `naap(sach, bola)` likho jo precision, recall, F1 de aur zero se bhaag par na tute.
Q34.4 Model A: precision 0.5, recall 0.5. Model B: precision 1.0, recall 0.33. F1 dono ka 0.5 ke paas. Fraud wali team kaunsa legi aur kyun?
Q34.5 Team boli "accuracy 99.2%". Tum kaunse do sawaal poochhoge?

## 35. Threshold, ROC, PR, Calibration: had kahan rakhein?

### Kahani
Dadi ke ghar ka smoke alarm bahut naazuk hai. Tadka lagte hi baj jaata hai, to Dadi ne battery nikaal di. Kam naazuk karo to asli aag par bhi der se bajega. Alarm wahi hai, bas button kahan rakha hai, isi se sab badalta hai. Model ke chance par bhi aisa ek button hota hai.

### Matlab kya hai
- **Threshold** (had) = chance isse upar to "haan". `predict` andar 0.5 lagata hai, par 0.5 koi jaadu nahi.
- Had neeche karo: recall badhega, jhoothe alarm bhi.
- **FPR** (false positive rate) = theek walon mein kitno par jhootha alarm. Yeh 1 minus specificity hai.
- **ROC curve** = har had par recall aur FPR ka graph. **ROC-AUC** = uske neeche ka ilaaka. Seedha matlab: ek asli fraud aur ek asli theek uthao, kitni baar fraud ka number upar hai? 0.5 = tukka, 1 = perfect.
- **PR curve** = har had par precision aur recall. **PR-AUC** (sklearn mein `average_precision_score`) = uska ilaaka. Tukke ka number positive ke hisse jitna hota hai, 0.5 nahi.
- **Calibration** = "70% chance" bola to 100 mein sach mein 70 baar hua? **Calibration curve** yahi dikhata hai.
- **Brier score** = chance aur sach ke farak ke square ka average. Kam = achha.
- **Platt scaling** = score par ek chhota logistic lagana. **Isotonic** = seedhi-dar-seedhi mapping, zyada azaad, par data zyada chahiye.

### Code
AUC ko haath se samjho:

```ml
import numpy as np
from sklearn.metrics import roc_auc_score

sach   = np.array([1, 1, 0, 1, 0, 0])
chance = np.array([.9, .7, .6, .4, .3, .1])

print("had   recall  FPR")
for had in (0.8, 0.5, 0.2):
    bola = chance >= had
    print(f"{had}   {bola[sach == 1].mean():.2f}    "
          f"{bola[sach == 0].mean():.2f}")

# AUC: ek asli fraud, ek asli theek. Kitni baar fraud ka number upar?
haan, nahi = chance[sach == 1], chance[sach == 0]
jodi = [(h > x) + 0.5 * (h == x) for h in haan for x in nahi]
print("jodiyan:", len(jodi), "| sahi kram:", int(sum(jodi)))
print("AUC haath se:", round(float(np.mean(jodi)), 3),
      "| sklearn:", round(roc_auc_score(sach, chance), 3))
```

Ek hi model, do duniya: aadhe fraud, aur sirf 1% fraud:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (average_precision_score, precision_recall_curve,
                             roc_auc_score, roc_curve)

rng = np.random.default_rng(0)
def data(fraud, theek):                        # model ke score
    s = np.r_[rng.normal(2, 1, fraud), rng.normal(0, 1, theek)]
    return np.r_[np.ones(fraud), np.zeros(theek)], s

fig, (a, b) = plt.subplots(1, 2, figsize=(8, 3.4))
for naam, f, t in (("aadhe-aadhe", 5000, 5000), ("1% fraud", 200, 19800)):
    y, s = data(f, t)
    print(f"{naam:<12} ROC-AUC {roc_auc_score(y, s):.2f}  "
          f"PR-AUC {average_precision_score(y, s):.2f}  "
          f"(tukke ka PR-AUC {y.mean():.2f})")
    fpr, tpr, _ = roc_curve(y, s); a.plot(fpr, tpr, label=naam)
    p, r, _ = precision_recall_curve(y, s); b.plot(r, p, label=naam)
a.plot([0, 1], [0, 1], ":", color="gray", label="tukka")
a.set(xlabel="FPR", ylabel="recall (TPR)", title="ROC")
b.set(xlabel="recall", ylabel="precision", title="PR")
a.legend(); b.legend(); fig.tight_layout()
```

Ab had rupaye se chuno. Fraud chhoota to Rs 500 gaye, jhootha alarm Rs 20 ka:

```ml
import numpy as np
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

X, y = make_classification(6000, 8, n_informative=4, weights=[0.95],
                           class_sep=0.8, flip_y=0.01, random_state=1)
Xb, Xte, yb, yte = train_test_split(X, y, stratify=y, random_state=0)
Xtr, Xva, ytr, yva = train_test_split(Xb, yb, stratify=yb, random_state=0)
m = LogisticRegression().fit(Xtr, ytr)

FN, FP = 500, 20                               # rupaye: chhoota, jhootha
def kharcha(y, p, had):
    bola = p >= had
    return int(FN * (~bola & (y == 1)).sum() + FP * (bola & (y == 0)).sum())

pva, pte = m.predict_proba(Xva)[:, 1], m.predict_proba(Xte)[:, 1]
hadein = np.linspace(0.01, 0.99, 99)
best = min(hadein, key=lambda h: kharcha(yva, pva, h))
print("formula wali had:", round(FP / (FP + FN), 3))
print("validation wali had:", round(best, 2))
for naam, h in (("0.5", 0.5), ("formula", FP / (FP + FN)),
                ("validation", best)):
    print(f"{naam:<11} test ka kharcha Rs {kharcha(yte, pte, h)}")
print("kisi ko mat roko: Rs", kharcha(yte, pte, 2))
```

Yahi kaam sklearn apne aap, cross-validation ke saath:

```ml
import numpy as np
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, make_scorer
from sklearn.model_selection import (TunedThresholdClassifierCV,
                                     train_test_split)

X, y = make_classification(6000, 8, n_informative=4, weights=[0.95],
                           class_sep=0.8, flip_y=0.01, random_state=1)
Xb, Xte, yb, yte = train_test_split(X, y, stratify=y, random_state=0)

def bachat(y, bola):                           # bada = achha
    tn, fp, fn, tp = confusion_matrix(y, bola, labels=[0, 1]).ravel()
    return -(500 * fn + 20 * fp)

m = TunedThresholdClassifierCV(
    LogisticRegression(), scoring=make_scorer(bachat), cv=5)
m.fit(Xb, yb)
print("chuni had:", round(m.best_threshold_, 2))
print("test ka kharcha Rs", -bachat(yte, m.predict(Xte)))
```

Aakhir mein: kya model ka "95%" sach mein 95% hai?

```ml fig
import matplotlib.pyplot as plt
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.datasets import make_classification
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB

X, y = make_classification(8000, 12, n_informative=3, n_redundant=7,
                           flip_y=0.1, random_state=2)
Xtr, Xte, ytr, yte = train_test_split(X, y, random_state=0)

models = {
    "bina ilaaj": GaussianNB(),
    "Platt": CalibratedClassifierCV(GaussianNB(), method="sigmoid", cv=5),
    "isotonic": CalibratedClassifierCV(GaussianNB(), method="isotonic",
                                       cv=5),
}
plt.figure(figsize=(5, 3.8))
plt.plot([0, 1], [0, 1], ":", color="gray", label="perfect")
for naam, m in models.items():
    p = m.fit(Xtr, ytr).predict_proba(Xte)[:, 1]
    upar = p > 0.95
    print(f"{naam:<11} Brier {brier_score_loss(yte, p):.3f}  "
          f"AUC {roc_auc_score(yte, p):.3f}  | 95%+ bola {upar.sum():>4} "
          f"baar" + (f", sach {yte[upar].mean():.0%}" if upar.any() else ""))
    sach, bola = calibration_curve(yte, p, n_bins=10, strategy="uniform")
    plt.plot(bola, sach, "o-", ms=4, label=naam)
plt.xlabel("model ne kitna chance bola"); plt.ylabel("sach mein kitna hua")
plt.legend()
```

### Line by line
- 3 fraud, 3 theek: 9 jodiyan. 8 mein fraud upar tha, isliye AUC 8/9 = 0.889. AUC sirf **kram** dekhta hai, had nahi, chance ki sachchai bhi nahi.
- Doosre code mein dono data ka score ek jaisa bana hai. ROC-AUC dono mein 0.92, dono curve lagbhag ek. Par PR-AUC 0.92 se 0.25 ho gaya. 19,800 theek logon par 5% FPR bhi 990 jhoothe alarm hai, aur yeh sirf PR dikhata hai.
- 0.25 ko akela kharab mat bolo: tukka 0.01 deta. Chhoti class ho to PR-AUC ko hamesha tukke ke saath likho.
- **Kharche wali had**: chance `p` par alarm tab bajao jab `p * 500 > (1 - p) * 20`. Isse had `20 / 520 = 0.038` nikli. Matlab 4% shak par bhi jaanch karo, kyunki chhootna bahut mehnga hai.
- 0.5 par kharcha Rs 41,740: "kisi ko mat roko" se bhi zyada! Had badalte hi Rs 13,000 ke aas-paas. Model wahi, bas button ghumaya.
- Formula wali had tab sahi baithti hai jab chance sachche (calibrated) hon. Validation wali had ko iski zaroorat nahi, par use itna data chahiye ki kismat se na chuni jaye.
- `make_scorer(bachat)`: scorer mein bada = achha, isliye kharche ke aage minus. `best_threshold_` 5 fold se aayi.
- Naive Bayes ne 735 baar 95% se zyada bola, par sach 88% baar hua. Graph mein neeli line chhote chance par upar aur bade par neeche hai: model apne aap par zyada bharosa karta hai. Platt aur isotonic rekha ke paas hain, Brier 0.146 se 0.130 aur 0.126 hua.
- AUC teeno mein 0.896. Ilaaj ne kram nahi badla, sirf bharosa sachcha kiya.

### Galti mat karna
Had ko **test** par mat chuno. Validation ya cross-validation par chuno, test par ek baar jaancho. Upar bhi yahi kiya hai.

Doosri: `class_weight="balanced"` ya oversampling (Chapter 21) lagane ke baad model ke chance bade ho jaate hain, kyunki usne nakli hissa dekha hai. Us chance ko seedha "itne percent" mat bolo. Pehle calibrate karo, ya had se kaam chalao.

### Yaad rakho
AUC kram dekhta hai, calibration sachchai, aur had faisla karti hai. Had rupaye se chuno, 0.5 se nahi.

### Practice
Q35.1 Sach `[1, 0, 1, 0]`, chance `[0.8, 0.6, 0.4, 0.2]`. AUC haath se.
Q35.2 `had_for_recall(y, p, 0.9)` likho: sabse oonchi had jisme recall kam se kam 0.9 ho.
Q35.3 Bimari chhoot jaaye to nuksaan Rs 2000, faaltu test Rs 50. Formula wali had?
Q35.4 Chance ka cube kar do. AUC badlega? Brier badlega? Code se dikhao.
Q35.5 ROC-AUC 0.95 hai, par team roz sirf top 100 alarm dekhti hai aur unme 5 hi sach nikalte hain. Kaise? Kaunsa naap dekhna tha?

## 36. KNN: padosi se poochho

### Kahani
Aman naye mohalle mein aaya hai. Use jaanna hai ki paani kab aata hai. Woh sabse paas ke 3 ghar mein poochta hai: do bole subah, ek bola shaam. Aman maan leta hai subah. Koi formula nahi, koi padhai nahi. Bas paas walon se poochho. **KNN** yahi hai.

### Matlab kya hai
- **KNN** (K-Nearest Neighbors) = naye point ke sabse paas ke `k` purane point dhoondo, unka vote lo.
- **k** = kitne padosi. Chhota k = har shor sun leta hai (variance). Bada k = sab ek jaisa bolne lagta hai (bias).
- **Distance** = doori naapne ka tareeka:

| Doori | Kaise | Kab |
|---|---|---|
| **Euclidean** | seedhi line | aam number |
| **Manhattan** | gali-gali chal kar | jab ek-do feature mein bade jhatke hon |
| **Cosine** | disha ka farak, lambai nahi | text aur embedding |

- **Curse of dimensionality** = feature bahut badhe to sab point ek doosre se lagbhag barabar door ho jaate hain. "Paas" ka matlab hi mit jaata hai.
- KNN training mein kuch nahi seekhta, sirf data rakh leta hai. Saari mehnat jawab dete waqt. Ise **lazy learning** bhi kehte hain.

### Code
Aam ya nimbu? Poora KNN bas kuch line mein:

```ml
from collections import Counter
import numpy as np

# [wajan gram, meethaas 0-10]
X = np.array([[150, 7], [170, 8], [160, 7], [120, 3], [110, 2], [130, 3]])
y = ["aam", "aam", "aam", "nimbu", "nimbu", "nimbu"]

def knn(naya, k):
    doori = np.sqrt(((X - naya) ** 2).sum(axis=1))   # seedhi doori
    paas = np.argsort(doori)[:k]
    vote = Counter(y[i] for i in paas)
    print(naya, "padosi:", [(y[i], round(float(doori[i]), 1))
                            for i in paas])
    return vote.most_common(1)[0][0]

print("->", knn([155, 6], 3))
print("->", knn([131, 8], 3))
```

Ab asli sawaal, scaling. Wine data sklearn ke saath aata hai:

```ml
from sklearn.datasets import load_wine
from sklearn.model_selection import cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_wine(return_X_y=True)
print("feature ka phailaav:", X.std(0).min().round(2), "se",
      X.std(0).max().round(0))
print("k    bina scale  scale karke")
for k in (1, 5, 15, 45, 101):
    m = KNeighborsClassifier(k)
    a = cross_val_score(m, X, y, cv=5).mean()
    b = cross_val_score(make_pipeline(StandardScaler(), m), X, y,
                        cv=5).mean()
    print(f"{k:<5}{a:.2f}        {b:.2f}")
```

Faaltu feature jodte jao:

```ml
import numpy as np
from sklearn.model_selection import cross_val_score
from sklearn.neighbors import KNeighborsClassifier

rng = np.random.default_rng(0)
print("feature  sabse paas/sabse door   KNN accuracy")
for d in (2, 10, 100, 1000):
    X = rng.normal(size=(500, d))              # sirf pehle 2 kaam ke
    y = (X[:, 0] + X[:, 1] > 0).astype(int)
    doori = np.sqrt(((X[1:] - X[0]) ** 2).sum(axis=1))
    acc = cross_val_score(KNeighborsClassifier(5), X, y, cv=5).mean()
    print(f"{d:<9}{doori.min() / doori.max():<24.2f}{acc:.2f}")
```

### Line by line
- 155 gram, meethaas 6: teeno padosi aam. Aasaan.
- 131 gram, meethaas 8: itna meetha to aam hi hoga! Par KNN bola nimbu. Wajan ka farak dasiyon mein hai aur meethaas ka 0-10 mein, isliye doori mein sirf wajan bola. Meethaas ki awaaz dab gayi.
- Wine mein yahi baat bade paimane par: ek feature ka phailaav 0.12 hai, doosre ka 314. Bina scale 0.7 ke aas-paas, scale karke 0.95. Itna farak sirf ek line se.
- `k` 5 se 45 tak lagbhag barabar, 101 par gir kar 0.75. 142 training rows mein 101 padosi ka matlab poora mohalla hi vote de raha hai.
- Teesre code mein sirf 2 feature kaam ke hain. 1000 feature par sabse paas wala point bhi sabse door wale ki 91% doori par hai. Accuracy 0.96 se 0.55, yaani lagbhag tukka.

Kab lein: data chhota, feature kam, aur baseline ya "is jaisa aur dikhao" chahiye. Kab nahi: crore rows aur tez jawab. Tab **ANN** (approximate nearest neighbor) wale index lagte hain, jo thodi si galti ke badle bahut tez hote hain. Vector search bhi andar se yahi padosi dhoondna hai.

### Galti mat karna
`fit` jaldi ho gaya to khush mat ho. KNN poora training data saath le kar chalta hai: memory bhi, aur har jawab par doori ka hisaab bhi. Live karne se pehle ek jawab ka samay naapo, `fit` ka nahi. Aur dhyan rahe, training data mein kisi ki niji jaankari hai to woh model ki file ke andar baithi hai.

### Yaad rakho
Paas walon ka vote. Pehle scale, phir k chuno, aur faaltu feature hatao.

### Practice
Q36.1 Number line par: 1 = A, 2 = A, 6 = B, 7 = B, 9 = B. Naya point 4.5 par k=1, k=3 aur k=5 ka jawab?
Q36.2 Paas wale padosi ko zyada wazan do (1 / doori). Haath se likho aur sklearn ke `weights="distance"` se milao.
Q36.3 k = total rows rakh diya. Model kya bolega? Aur do class mein k even kyun nahi lete?
Q36.4 KNN se ghar ka daam: 2 padosi ka average. 5000 sq ft par kya hota hai?
Q36.5 1 crore grahak, 300 feature, jawab 50 millisecond mein chahiye. KNN ki do dikkat aur do raaste batao.

## 37. Naive Bayes: shabd gin kar pakdo

### Kahani
Riya ke phone par message aaya: "FREE inaam jeeto". Padhte hi woh samajh gayi. Kaise? Pichhle spam mein "free" aur "inaam" baar-baar the, doston ke message mein kabhi nahi. Riya ne dimaag mein ginti rakhi hai. Naive Bayes wahi ginti copy mein likhta hai.

### Matlab kya hai
- **Bayes theorem** (Chapter 7) = purana andaza lo, naye saboot se badlo.
- **Prior** = message padhne se pehle ka andaza: kul mein kitne spam hote hain.
- **Likelihood** = spam mein yeh shabd kitni baar aata hai.
- **Naive** (bhola) = model maan leta hai ki har shabd doosre se azaad hai. Yeh sach nahi, "free" ke saath "inaam" aksar aata hai. Phir bhi faisla aksar sahi hota hai.
- **Laplace smoothing** = har shabd ki ginti mein thoda jod do, taaki koi chance poora zero na ho.

| Kism | Feature | Kahan |
|---|---|---|
| **MultinomialNB** | ginti | text |
| **BernoulliNB** | hai ya nahi | chhote text, tick wale khaane |
| **GaussianNB** | aam number, ghanti jaisa phailaav | naap-tol |

### Code
Spam filter, bina kisi library ke:

```ml
from collections import Counter
from math import exp, log

spam = ["free inaam jeeto", "free recharge jeeto abhi", "inaam free link"]
asli = ["kal milte hain", "recharge ho gaya", "abhi ghar aa jao",
        "kal test hai"]

ginti = {"spam": Counter(" ".join(spam).split()),
         "asli": Counter(" ".join(asli).split())}
kul = len(spam) + len(asli)
shuru = {"spam": len(spam) / kul, "asli": len(asli) / kul}
shabd = set(ginti["spam"]) | set(ginti["asli"])

def score(msg, a):                             # a = Laplace smoothing
    s = {}
    for c in ginti:
        s[c] = log(shuru[c])
        for w in msg.split():
            if w not in shabd: continue        # kabhi dekha hi nahi
            p = (ginti[c][w] + a) / (ginti[c].total() + a * len(shabd))
            s[c] += log(p) if p else float("-inf")
    return s

def chance_spam(msg, a=1):
    s = score(msg, a)
    return 1 / (1 + exp(s["asli"] - s["spam"]))

for m in ("free inaam", "kal ghar", "free recharge kal"):
    print(f"{m:<20} spam ka chance {chance_spam(m):.2f}")
print("bina smoothing:", score("free recharge kal", 0))
```

sklearn se milao:

```ml
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline

msg = ["free inaam jeeto", "free recharge jeeto abhi", "inaam free link",
       "kal milte hain", "recharge ho gaya", "abhi ghar aa jao",
       "kal test hai"]
y = ["spam"] * 3 + ["asli"] * 4
m = make_pipeline(CountVectorizer(), MultinomialNB(alpha=1)).fit(msg, y)
print("classes:", m.classes_)
for t in ("free inaam", "kal ghar", "free recharge kal"):
    print(f"{t:<20}", m.predict_proba([t])[0].round(2))

nb = m[-1]
farak = nb.feature_log_prob_[1] - nb.feature_log_prob_[0]
naam = m[0].get_feature_names_out()
print("spam ki taraf:", naam[np.argsort(-farak)[:3]].tolist())
print("50 baar 'free':", m.predict_proba(["free " * 50])[0].round(4))
```

Shabd nahi, number ho to? Har class ka average aur phailaav yaad rakho (Gaussian):

```ml
import numpy as np
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB

X, y = load_iris(return_X_y=True)
Xtr, Xte, ytr, yte = train_test_split(X, y, stratify=y, test_size=0.3,
                                      random_state=0)

def seekho(X, y):
    return {c: (X[y == c].mean(0), X[y == c].var(0), (y == c).mean())
            for c in np.unique(y)}

def bolo(model, X):
    s = []
    for m, v, p in model.values():             # ghanti ki oonchai ka log
        log_p = -0.5 * (np.log(2 * np.pi * v) + (X - m) ** 2 / v)
        s.append(log_p.sum(1) + np.log(p))
    return np.argmax(s, axis=0)

p = bolo(seekho(Xtr, ytr), Xte)
sk = GaussianNB().fit(Xtr, ytr).predict(Xte)
print("haath se:", round((p == yte).mean(), 3))
print("sklearn se kitne jawab alag:", (p != sk).sum())
```

### Line by line
- `shuru` = prior. 7 mein se 3 message spam the.
- Kai chhote chance ko guna karne se number itna chhota ho jaata hai ki computer 0 maan leta hai. Isliye **log** ka jod.
- `(ginti + 1) / (kul + shabdon ki kism)`: yahi Laplace smoothing hai, `a = 1`.
- "free recharge kal" bina smoothing ke dono taraf `-inf`: "kal" spam mein kabhi nahi aaya aur "free" asli mein kabhi nahi. Ek anjaan jodi ne poora hisaab maar diya. Smoothing ke saath jawab 0.58: "pakka nahi, thoda spam".
- Humara aur sklearn ka jawab ek hi hai: 0.92, 0.13, 0.58.
- 50 baar "free" likha to chance seedha 1. Bhola model har "free" ko naya saboot ginta hai, jabki pehle ke baad kuch naya nahi mila. Isliye Naive Bayes ke chance par bharosa kam, kram par zyada. Chapter 35 mein yahi dikha tha.
- Iris par haath ka GaussianNB 97.8% sahi, aur sklearn se ek bhi jawab alag nahi.

Kab lein: text ka pehla baseline, bahut kam training data, bahut tez training. Aksar logistic regression + TF-IDF thoda behtar hota hai, par naap kar dekho (Chapter 57).

### Galti mat karna
Training mein aadhe spam rakhe, live mein 5% hain. Model ka prior galat hai aur woh har jagah spam dekhega. Ya to asli hissa rakho, ya `class_prior` do, ya had validation se chuno.

Doosri: spam bhejne wale seekhte hain. "FREE" band hua to "FR33" aayega. Aise model ko baar-baar naye data par sikhana padta hai.

### Yaad rakho
Gino, thoda jodo (smoothing), log ka jod lo. Kram theek, bharosa zyada.

### Practice
Q37.1 Spam mein kul 10 shabd, "jeeto" 2 baar. Kul 17 alag shabd. Laplace (1) ke saath "jeeto" ka chance?
Q37.2 200 shabd, har ek ka chance 0.001. Seedha guna karke aur log se: dono dikhao.
Q37.3 Kaunsa NB: (a) khoon ki report ke number, (b) news ki category, (c) 20 haan/nahi wale sawaal?
Q37.4 Training mein 50% spam, live mein 5%. Model ne 0.9 bola. Sudhara hua chance nikaalne ka function likho.
Q37.5 "accha nahi" aur "nahi accha" mein is model ko farak dikhega? Ek ilaaj?

## 38. SVM: sabse chaudi sadak

### Kahani
Do gaon ke beech sadak banani hai. Panchayat ka niyam: sadak jitni chaudi ho sake utni, par kisi ka ghar na tute. Sadak ki jagah kaun tay karta hai? Sirf woh do-teen ghar jo kinare par hain. Gaon ke andar wale ghar kahin bhi hon, sadak nahi hilti. **SVM** do class ke beech aisi hi sadak banata hai.

### Matlab kya hai
- **SVM** (Support Vector Machine) = do class ke beech sabse chaudi khaali patti dhoondne wala model.
- **Margin** = us patti ki chaudai, `2 / ||w||`.
- **Support vectors** = kinare par (ya patti ke andar) baithe point. Sirf inse sadak tay hoti hai.
- **C** = galti ki keemat. Bada C = ek bhi ghar patti mein mat aane do, chahe sadak patli ho. Chhota C = kuch aa jaayein to chalega.
- **Hinge loss** = margin ke bahar sahi taraf ho to saza 0, warna jitna andar utni saza.
- **Kernel trick** = data seedhi rekha se na bante to use bade space mein le jao. Trick yeh ki wahan sach mein jaane ki zaroorat nahi: do point ka milaan ek chhote formula se mil jaata hai.
- **RBF kernel** = "kitne paas ho" wala milaan. **gamma** = nazar kitni door tak. Bada gamma = sirf bilkul paas wala dikhe.

### Code
Haath se hinge loss par gradient descent, phir sklearn:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from sklearn.svm import SVC

rng = np.random.default_rng(3)
X = np.r_[rng.normal([0, 0], 0.7, (30, 2)), rng.normal([3, 3], 0.7, (30, 2))]
y = np.repeat([-1, 1], 30)

w, b, lam = np.zeros(2), 0.0, 0.01             # haath se: hinge loss
for t in range(1, 20_001):
    m = y * (X @ w + b)
    j = m < 1                                  # margin ke andar ya galat
    lr = 1 / (lam * (t + 1000))
    w -= lr * (lam * w - (y[j, None] * X[j]).sum(0) / len(X))
    b -= lr * (-y[j].sum() / len(X))
sv = SVC(kernel="linear", C=1 / (lam * len(X))).fit(X, y)
print("haath se w:", w.round(2), "b:", round(b, 2))
print("sklearn  w:", sv.coef_[0].round(2), "b:", sv.intercept_.round(2))
print("sadak ki chaudai:", round(2 / np.linalg.norm(sv.coef_), 2))
print("support vectors:", len(sv.support_), "of", len(X))
door = np.setdiff1d(np.arange(60), sv.support_)[:20]
kam = SVC(kernel="linear", C=sv.C).fit(np.delete(X, door, 0),
                                       np.delete(y, door))
print("20 door wale hata kar w:", kam.coef_[0].round(2))

plt.figure(figsize=(5, 3.8))
plt.scatter(*X.T, c=y, cmap="coolwarm", s=16)
plt.scatter(*X[sv.support_].T, s=90, facecolors="none", edgecolors="black")
gx = np.array([-1.5, 4.5])
for c, d in ((-1, "--"), (0, "-"), (1, "--")):
    plt.plot(gx, (c - sv.intercept_[0] - sv.coef_[0, 0] * gx)
             / sv.coef_[0, 1], d, color="black")
plt.ylim(-2, 5)
```

Kernel trick ka sach, do line mein:

```ml
import numpy as np

a, b = np.array([1., 2.]), np.array([3., 0.5])

def bada(v):                                   # 2 number se 3 number
    return np.array([v[0] ** 2, v[1] ** 2, 2 ** 0.5 * v[0] * v[1]])

print("lamba raasta :", round(bada(a) @ bada(b), 6))
print("chhota raasta:", round((a @ b) ** 2, 6))

def rbf(a, b, gamma):
    return np.exp(-gamma * ((a - b) ** 2).sum())

for g in (0.1, 1, 10):
    print(f"gamma {g:<4} 1 door: {rbf(np.zeros(1), np.ones(1), g):.4f}"
          f"   2 door: {rbf(np.zeros(1), 2 * np.ones(1), g):.4f}")
```

Chaand jaise do mude hue group par `gamma` aur `C`:

```ml
from sklearn.datasets import make_moons
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

X, y = make_moons(600, noise=0.25, random_state=0)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.5, random_state=0)

def dekho(naam, **k):
    m = make_pipeline(StandardScaler(), SVC(**k)).fit(Xtr, ytr)
    print(f"{naam:<22} train {m.score(Xtr, ytr):.2f}  test "
          f"{m.score(Xte, yte):.2f}  support {m[-1].n_support_.sum():>3}")

dekho("linear", kernel="linear")
for g in (0.01, 1, 100):
    dekho(f"rbf C=1 gamma={g}", gamma=g)
for C in (0.01, 1, 1000):
    dekho(f"rbf gamma=1 C={C}", gamma=1, C=C)
```

### Line by line
- Haath ka aur sklearn ka `w`, `b` same aaya. Sadak ki chaudai 1.66.
- 60 mein se sirf 3 support vector (graph mein gola). 20 door wale point hata diye, `w` wahi raha. Yahi SVM ki khaas baat hai.
- `bada` 2 number ke 3 number banata hai, phir dot product. `(a @ b) ** 2` ne bina bade space mein gaye wahi 16 de diya. RBF ka bada space to anant (infinite) hota hai, wahan jaana sambhav hi nahi, par formula phir bhi chhota hai.
- gamma 0.1 par 2 door wala bhi 0.67 milta hai. gamma 10 par 1 door wala bhi ajnabi.
- Chaand par: linear test 0.85. RBF gamma 1 par 0.91. gamma 0.01 linear jaisa hi raha, kyunki nazar itni door tak hai ki sab ek jaisa dikhta hai.
- gamma 100: train 0.99, test 0.90, aur 300 mein se 280 point support vector. Matlab lagbhag har point yaad kar liya. Support vector bahut zyada hon to yeh ratte ya mushkil data ka ishaara hai.
- C 0.01: train 0.53. Lagaam itni sakht ki kuch seekha hi nahi.

SVM chance nahi deta, sirf score. Chance chahiye to calibration lagao:

```ml
from sklearn.calibration import CalibratedClassifierCV
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

X, y = load_breast_cancer(return_X_y=True)
Xtr, Xte, ytr, yte = train_test_split(X, y, stratify=y, random_state=0)
svm = make_pipeline(StandardScaler(), SVC())
print("sirf score:", svm.fit(Xtr, ytr).decision_function(Xte[:3]).round(2))
m = CalibratedClassifierCV(svm, ensemble=False, cv=5).fit(Xtr, ytr)
print("chance    :", m.predict_proba(Xte[:3])[:, 1].round(2))
print("test accuracy:", round(m.score(Xte, yte), 3))
```

`SVC(probability=True)` wala purana tareeka scikit-learn 1.9 se hataya ja raha hai. Naye code mein `CalibratedClassifierCV` likho.

**Kab use karein:** rows kuch hazaar tak, feature bahut (text, gene), aur class saaf alag. RBF SVM ka training samay rows badhne par bahut tezi se badhta hai, kam se kam rows ke square jaisa. Dasiyon hazaar ke upar `LinearSVC` ya `SGDClassifier` lo, ya boosting (Chapter 44).

### Galti mat karna
Bina scale kiye SVM chala kar "SVM bekaar hai" bolna. Yeh doori par chalta hai, KNN jaisa. Aur `C` aur `gamma` ko alag-alag mat tune karo: dono jude hain. Dono ka grid log paimane par lo: 0.01, 0.1, 1, 10, 100.

### Yaad rakho
Sabse chaudi sadak, kinare wale ghar tay karte hain. Scale karo, `C` aur `gamma` saath mein chuno.

### Practice
Q38.1 `w = [3, 4]`. Margin ki chaudai? `w` chhota hoga to sadak chaudi ya patli?
Q38.2 `make_circles` par linear aur RBF. Phir `x² + y²` naya feature bana kar linear. Kya dikha?
Q38.3 Wine data par SVC bina scale aur scale ke saath.
Q38.4 Train 1.00, test 0.60, lagbhag har row support vector. `gamma` aur `C` ko kis taraf ghumaoge?
Q38.5 5 lakh rows, 40 feature. RBF SVM loge? Kyun ya kyun nahi?

## 39. Decision Tree: bees sawaal ka khel

### Kahani
Aman ek jaanwar sochta hai, Riya sawaal poochti hai. "Kya yeh paani mein rehta hai?" achha sawaal hai: aadhe jaanwar ek baar mein kat gaye. "Kya iska naam Sheru hai?" bekaar sawaal: 99 baar "nahi" milega aur kuch pata nahi chalega. Decision tree har kadam par sabse achha sawaal dhoondta hai.

### Matlab kya hai
- **Decision tree** = haan/nahi ke sawaalon ka ped. **Root** = pehla sawaal, **leaf** (patta) = jawab.
- **Impurity** = dher kitna mila-jula hai. Sab ek jaise = 0.
- **Gini** = dher se do cheez uthao, alag class ki hone ka chance: `1 - (p1² + p2² + ...)`.
- **Entropy** = kitna anishchit, bits mein (Chapter 8).
- **Information gain** = sawaal poochne se impurity kitni ghati.
- **Depth** = kitne sawaal gehra. **Pruning** = kam kaam ki daaliyan kaatna.
- **Regression tree** = patte par class ki jagah number ka average, aur impurity ki jagah galti ka square.

### Code
Sabse achha pehla sawaal, haath se:

```ml
import numpy as np

def gini(y):
    p = np.bincount(y) / len(y)
    return 1 - (p ** 2).sum()

def entropy(y):
    p = np.bincount(y) / len(y)
    p = p[p > 0]
    return -(p * np.log2(p)).sum() + 0.0

for naam, y in (("sab ek jaise", [0, 0, 0, 0]), ("3 aur 1", [0, 0, 0, 1]),
                ("aadhe-aadhe", [0, 0, 1, 1])):
    y = np.array(y)
    print(f"{naam:<13} gini {gini(y):.3f}  entropy {entropy(y):.3f}")

def best_split(X, y):
    best = (0, None, None)                     # (fayda, feature, had)
    for f in range(X.shape[1]):
        v = np.unique(X[:, f])
        for had in (v[:-1] + v[1:]) / 2:       # do value ke beech
            b = X[:, f] <= had
            baad = b.mean() * gini(y[b]) + (~b).mean() * gini(y[~b])
            if gini(y) - baad > best[0] + 1e-12:
                best = (gini(y) - baad, f, had)
    return best

# [umar, screen ghante] -> chashma?
X = np.array([[8, 1], [9, 5], [12, 6], [30, 2], [35, 7], [40, 1]])
y = np.array([0, 1, 1, 0, 1, 0])
fayda, f, had = best_split(X, y)
print(f"poochho: {['umar', 'screen'][f]} <= {had}?  fayda {fayda:.3f}")
```

Wahi kaam baar-baar karo, ped ban gaya:

```ml
import numpy as np
from sklearn.datasets import load_iris
from sklearn.tree import DecisionTreeClassifier, export_text

def gini(y):
    return 1 - ((np.bincount(y) / len(y)) ** 2).sum()

def best_split(X, y):
    best = (0, None, None)
    for f in range(X.shape[1]):
        v = np.unique(X[:, f])
        for had in (v[:-1] + v[1:]) / 2:
            b = X[:, f] <= had
            baad = b.mean() * gini(y[b]) + (~b).mean() * gini(y[~b])
            if gini(y) - baad > best[0] + 1e-12:
                best = (gini(y) - baad, f, had)
    return best

def ped(X, y, depth):
    _, f, had = best_split(X, y)
    if depth == 0 or f is None:
        return int(np.bincount(y).argmax())    # patta: sabse zyada vote
    b = X[:, f] <= had
    return (f, round(float(had), 2), ped(X[b], y[b], depth - 1),
            ped(X[~b], y[~b], depth - 1))

def bolo(p, x):
    while isinstance(p, tuple):
        p = p[2] if x[p[0]] <= p[1] else p[3]
    return p

d = load_iris()
X, y = d.data[:, 2:], d.target                 # petal length, width
p = ped(X, y, 2)
print("haath ka ped:", p)
print("sahi:", round(np.mean([bolo(p, x) for x in X] == y), 3))
t = DecisionTreeClassifier(max_depth=2, random_state=0).fit(X, y)
print("sklearn sahi:", round(t.score(X, y), 3))
print(export_text(t, feature_names=["lambai", "chaudai"]))
```

Kitna gehra? Aur chhantai:

```ml
import numpy as np
from sklearn.datasets import make_classification
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.tree import DecisionTreeClassifier

X, y = make_classification(1200, 10, n_informative=4, flip_y=0.15,
                           random_state=0)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.4, random_state=0)
print("depth  patte  train  test")
for d in (1, 3, 5, 10, None):
    t = DecisionTreeClassifier(max_depth=d, random_state=0).fit(Xtr, ytr)
    print(f"{str(d):<7}{t.get_n_leaves():<7}{t.score(Xtr, ytr):.2f}   "
          f"{t.score(Xte, yte):.2f}")

poora = DecisionTreeClassifier(random_state=0)
alphas = poora.cost_complexity_pruning_path(Xtr, ytr).ccp_alphas[:-1]
cv = [cross_val_score(DecisionTreeClassifier(random_state=0, ccp_alpha=a),
                      Xtr, ytr, cv=5).mean() for a in alphas[::4]]
a = alphas[::4][int(np.argmax(cv))]
t = DecisionTreeClassifier(random_state=0, ccp_alpha=a).fit(Xtr, ytr)
print(f"chhantai ke baad: {t.get_n_leaves()} patte, "
      f"train {t.score(Xtr, ytr):.2f}, test {t.score(Xte, yte):.2f}")
```

Number wala ped:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from sklearn.tree import DecisionTreeRegressor

rng = np.random.default_rng(0)
x = np.sort(rng.uniform(0, 10, 120))
y = np.sin(x) * 3 + x + rng.normal(0, 0.6, 120)
g = np.linspace(-1, 14, 400)
plt.figure(figsize=(6, 3.4))
plt.scatter(x, y, s=9, color="gray")
for d in (2, 5):
    t = DecisionTreeRegressor(max_depth=d, random_state=0)
    p = t.fit(x[:, None], y).predict(g[:, None])
    plt.step(g, p, where="mid", label=f"depth {d}")
    print(f"depth {d}: {t.get_n_leaves()} alag jawab, "
          f"x=11 par {p[g > 11][0]:.1f}, x=14 par {p[-1]:.1f}")
plt.axvline(10, ls=":", color="black"); plt.legend()
```

### Line by line
- Aadhe-aadhe dher sabse uljha hua: gini 0.5, entropy 1. Dono naap ka kram ek hi hai, chunaav aksar ek jaisa aata hai. Isme time mat gawao.
- `best_split` ne har feature ki har had aazmayi. "screen <= 3.5?" ne dono dher bilkul saaf kar diye: gini 0.5 se 0, fayda 0.5. Umar ki koi had itni achhi nahi thi.
- Hamare ped ka pehla sawaal lambai par (2.45), sklearn ka chaudai par (0.80). Kyun? Dono se pehla dher bilkul saaf hota hai, yaani **barabari**. sklearn feature ka kram `random_state` se milata hai. Dono 96% sahi. Yaad rakho: ek ped ka "kaaran" hi akela sach nahi hota.
- `ped` apne aap ko bulata hai (recursion): baant do, phir har hisse par wahi kaam. Ise **greedy** kehte hain, kyunki sirf abhi ka sabse achha sawaal dekhta hai, aage ki nahi sochta.
- Depth table: bina had ke ped train par 1.00, test par 0.80. Depth 5 par test 0.85. Wahi overfitting, Chapter 31.
- `ccp_alpha` = har patte ka kiraya. Kiraya wasool na ho to daali kaato. 83 patte se 12, aur test 0.80 se 0.85. `alpha` cross-validation se chuna, test dekh kar nahi.
- Regression tree ka graph seedhiyon jaisa hai. 10 ke baad (jahan data khatam) line chapti: x 11 ho ya 14, jawab wahi. Tree kabhi dekhi hui had ke bahar ka number nahi bol sakta.

Tree ki khoobiyan: scaling nahi chahiye, tedhe rishte aur feature ka mel khud pakadta hai, aur boss ko dikha sakte ho. Kami: data thoda badla to ped poora badal jaata hai. Iska ilaaj agle Part mein hai: ek nahi, sau ped.

### Galti mat karna
`customer_id` ya phone number feature mein chhod dena. Tree usse perfect sawaal bana lega ("id <= 4512?") aur train par 100% layega. ID, serial number, aur jawab ke baad bharne wale khaane pehle hi hatao.

### Yaad rakho
Har kadam par sabse achha sawaal. Depth, `min_samples_leaf` ya `ccp_alpha` se roko, warna rat lega.

### Practice
Q39.1 Dher mein 6 aam, 4 seb. Gini nikaalo.
Q39.2 10 cheezein (5-5). Sawaal ke baad: 4 (sab A) aur 6 (1 A, 5 B). Entropy se information gain?
Q39.3 Wine par tree bina scale aur scale ke saath. Kitne jawab badle? Kyun?
Q39.4 Breast cancer data ke 4 alag 300-row namoone lo. Har ped ka pehla sawaal chhaapo. Kya seekha?
Q39.5 Purani cycle ke daam ka tree hai. Company ne naya model nikaala jo ab tak ke sabse mehnge se do guna mehnga hai. Tree kya bolega?

## 40. Do se zyada class: kaunsa dabba?

### Kahani
Courier ke godaam mein parcel aate hain: Delhi, Mumbai, Patna, Jaipur. Chhantne wala ek hi dabba chunta hai. Kabhi ek parcel par do sticker hote hain: "naazuk" aur "jaldi". Aur kabhi pata padha hi nahi jaata. Samajhdaar aadmi use zabardasti kisi dabbe mein nahi daalta, bade sahab ki mez par rakh deta hai.

### Matlab kya hai

| Sawaal | Naam | Misaal |
|---|---|---|
| Kai class, ek hi sahi | **multi-class** | Delhi / Mumbai / Patna |
| Kai label, ek saath kai sahi | **multi-label** | naazuk + jaldi |
| Class mein kram hai | **ordinal** | 1 se 5 star |
| Pakka nahi, insaan ko do | **abstain** | "pata nahi" |

- **Softmax** = kai score ko aise chance mein badalna jinka jod 1 ho. Sigmoid ka bada bhai.
- **One-vs-rest** (OvR) = har class ke liye ek model: "Delhi ya baaki sab?"
- **One-vs-one** (OvO) = har jodi ke liye ek model, phir vote. `k` class mein `k(k-1)/2` model.
- **Hamming loss** = multi-label mein kul tick mein se kitne galat.
- **Top-k accuracy** = sahi jawab pehle k andazon mein tha?

### Code
Softmax regression haath se:

```ml
import numpy as np
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression

def softmax(z):
    z = z - z.max(axis=1, keepdims=True)       # bade number phatein nahi
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)

print(softmax(np.array([[2.0, 1.0, 0.1]])).round(2))

X, y = load_iris(return_X_y=True)
X = (X - X.mean(0)) / X.std(0)
Y = np.eye(3)[y]                               # one-hot jawab
W, b, alpha = np.zeros((4, 3)), np.zeros(3), 1.0
for _ in range(5000):
    galti = softmax(X @ W + b) - Y
    W -= 0.5 * (X.T @ galti + alpha * W) / len(X)
    b -= 0.5 * galti.mean(0)
m = LogisticRegression(alpha=alpha, max_iter=1000).fit(X, y)
print("haath se:", softmax(X[[70]] @ W + b)[0].round(3))
print("sklearn :", m.predict_proba(X[[70]])[0].round(3))
```

Teen tareeke haath ke likhe digits par, aur "pata nahi" bolna:

```ml
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, top_k_accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.multiclass import OneVsOneClassifier, OneVsRestClassifier

X, y = load_digits(return_X_y=True)
X = X / 16
Xtr, Xte, ytr, yte = train_test_split(X, y, stratify=y, random_state=0)
base = LogisticRegression(max_iter=1000)
for naam, m in (("softmax", base), ("one-vs-rest", OneVsRestClassifier(base)),
                ("one-vs-one", OneVsOneClassifier(base))):
    m.fit(Xtr, ytr)
    print(f"{naam:<12} model {len(getattr(m, 'estimators_', [1])):>2}  "
          f"accuracy {m.score(Xte, yte):.3f}")

p = base.predict_proba(Xte)
print("pehle 2 andazon mein sahi:",
      round(top_k_accuracy_score(yte, p, k=2), 3))
c = confusion_matrix(yte, base.predict(Xte))
c[range(10), range(10)] = 0
a, b = divmod(int(c.argmax()), 10)
print(f"sabse zyada gadbad: asli {a} ko {b} bola, {c.max()} baar")

print("\nabstain: pakka na ho to insaan ko do")
for had in (0, 0.6, 0.9):
    pakka = p.max(1) >= had
    sahi = (p.argmax(1) == yte)[pakka].mean()
    print(f"had {had:<4} khud kiya {pakka.mean():.0%}, unme sahi {sahi:.3f}")
```

Ek review, kai label:

```ml
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, hamming_loss
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import MultiLabelBinarizer

review = ["khana thanda tha", "delivery late aayi", "khana accha tha",
          "late aaya aur khana thanda", "paise zyada liye",
          "bill mein paise galat", "delivery late aur paise zyada",
          "swaad accha laga"]
label = [{"khana"}, {"delivery"}, {"khana"}, {"khana", "delivery"},
         {"paisa"}, {"paisa"}, {"delivery", "paisa"}, {"khana"}]
mlb = MultiLabelBinarizer()
Y = mlb.fit_transform(label)
print(mlb.classes_.tolist(), "|", Y[3], "=", label[3] == {"khana",
                                                          "delivery"})
m = make_pipeline(CountVectorizer(), OneVsRestClassifier(
    LogisticRegression(alpha=0.1))).fit(review, Y)
for t in ("khana late aaya", "khana accha par paise zyada", "namaste"):
    p = m.predict_proba([t])[0]
    print(f"{t:<28}", p.round(2), mlb.inverse_transform(m.predict([t]))[0])

a = np.array([[1, 1, 0], [0, 1, 0]]); b = np.array([[1, 0, 0], [0, 1, 0]])
print("poori row sahi:", (a == b).all(1).mean(), "| hamming loss:",
      round(hamming_loss(a, b), 2))
```

Star rating: 5 ki jagah 4 bolna chhoti galti, 1 bolna badi:

```ml
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import cohen_kappa_score, mean_absolute_error as mae

rng = np.random.default_rng(0)
X = rng.normal(size=(3000, 3))
chhupa = X @ [1.5, -1, 0.5] + rng.logistic(size=3000)
y = np.digitize(chhupa, [-3, -1.2, 1, 2.8])    # 0..4 = 1 se 5 star
tr, te = slice(0, 2000), slice(2000, None)

# "0 se zyada?", "1 se zyada?", ... chaar chhote sawaal
upar = np.column_stack([
    LogisticRegression().fit(X[tr], y[tr] > k).predict_proba(X[te])[:, 1]
    for k in range(4)])
ordinal = (upar > 0.5).sum(axis=1)
aam = LogisticRegression().fit(X[tr], y[tr]).predict(X[te])
for naam, p in (("softmax", aam), ("ordinal", ordinal)):
    k = cohen_kappa_score(y[te], p, weights="quadratic")
    print(f"{naam:<8} accuracy {(p == y[te]).mean():.2f}  "
          f"kitne star chooke {mae(y[te], p):.2f}  kappa {k:.2f}")
```

### Line by line
- `[2, 1, 0.1]` ke chance `0.66, 0.24, 0.10`. Sabse bade ko ghatana (`z - z.max()`) jawab nahi badalta, bas `exp` ko phatne se bachata hai.
- Softmax ka gradient phir wahi: chance minus sach. Haath ka aur sklearn ka jawab teen decimal tak same.
- Digits par teeno tareeke 0.96-0.97 ke beech. 450 test photo par itna farak kismat bhi ho sakta hai. Zyada tar sklearn models multi-class khud sambhalte hain, isliye OvR/OvO khud tabhi lagao jab model sirf do class jaanta ho.
- **Abstain** ka fayda dekho: had 0.6 par model 95% khud karta hai aur unme 98.8% sahi. Had 0.9 par 72% khud, aur is test mein ek bhi galti nahi. 100% hamesha rahega, yeh waada mat karna.
- `Y[3]` = `[1 1 0]`: delivery aur khana dono par tick. "namaste" par kisi label ka chance 0.5 se upar nahi, isliye jawab khaali. Yeh sahi vyavhaar hai.
- Hamming loss 0.17 (6 mein 1 tick galat), par "poori row sahi" 0.5. Dono sach hain, isliye batao kaunsa naap bol rahe ho.
- **Ordinal trick**: "0 se zyada?", "1 se zyada?" aise chaar chhote model, haan gin lo. Accuracy dono ki 0.46, par ordinal thoda kam star se chooka (0.64 vs 0.67). Farak chhota hai. Aisi jagah accuracy ki jagah average chook ya **weighted kappa** dekho, jo door ki galti ko zyada saza deta hai.

### Galti mat karna
Multi-label sawaal par softmax lagana. Softmax ke chance ka jod 1 hota hai, isliye "khana" badhega to "delivery" zabardasti ghatega. Multi-label mein har label ka apna sigmoid (OvR) chahiye.

Aur ek "baaki" class zaroor socho. Model ne sirf 4 shehar dekhe hain, paanchva aaya to bhi unhi chaar mein se ek bolega, kabhi poore bharose se. Abstain thodi madad karta hai, poori nahi.

### Yaad rakho
Ek hi sahi = softmax. Kai sahi = har label ka sigmoid. Kram hai = ordinal. Pakka nahi = insaan ko do.

### Practice
Q40.1 Softmax haath se code karo: `[1, 1, 1]` aur `[1000, 1001]`. Doosre mein kya dhyan rakhna pada?
Q40.2 Kism batao: (a) film ke genre, (b) blood group, (c) dard 0 se 10, (d) khet ki photo mein kaunsi ek fasal?
Q40.3 20 class: OvR mein kitne model, OvO mein kitne?
Q40.4 Model ki galti Rs 25 ki, insaan ko dene ka kharcha Rs 5. Abstain ki sahi had formula se kya hogi? Banaye hue data par jaancho.
Q40.5 100 class, macro F1 kam hai par accuracy achhi. Agla kadam kya hoga?

## Revision Test 7

R7.1 Sigmoid, softmax, log loss: ek-ek line mein, bina formula.
R7.2 1000 mein 10 positive. Model ne 50 ko 1 bola, unme 8 sahi. Precision, recall aur accuracy?
R7.3 ROC-AUC bilkul same, par ek model ka Brier score bahut kharab. Kaise? Ilaaj?
R7.4 90 A aur 10 B. Model sabko A bolta hai. Micro F1 aur macro F1 code se nikaalo.
R7.5 In mein kaun scaling maangta hai: KNN, tree, SVM, Naive Bayes (Gaussian), regularized logistic?
R7.6 Gini 0 wala patta aur 100% train accuracy: khushi ki baat hai ya chinta ki?
R7.7 Chhota data, 5000 shabd wale feature, spam ya nahi. Pehle kaunse do model aazmaoge? RBF KNN jaisa kyun nahi?

## Project 7: Kaunsa Parcel Wapas Aayega?

**Goal:** Online dukaan cash on delivery par saamaan bhejti hai. Kuch grahak darwaze par mana kar dete hain, aur dukaan ka aane-jaane ka paisa doobta hai. Aisa model banao jo bataye **kise pehle phone karein**, aur sabit karo ki isse rupaye bachte hain.

**Kaise dikhega:**

```text
model        PR-AUC  Brier  had   validation kharcha
logistic     ...
Chuna: ... | formula wali had: ...
TEST (ek hi baar)
call kisi ko nahi  Rs ...
call sabko         Rs ...
call model se      Rs ...
```

**Niyam:**

- Data khud banao, fixed seed ke saath, aur likho ki banaya hua hai. Wapsi 10% se kam rakho.
- Hisaab (nakli): wapsi Rs 150, phone call Rs 12, call karne se 60% wapsi ruk jaati hai.
- Kam se kam teen model: logistic, Naive Bayes, tree. Chunaav validation ke kharche se.
- Accuracy report mein mat likho. PR-AUC, Brier, had, recall, precision likho.
- Test ek hi baar. "Kisi ko nahi" aur "sabko call" dono se tulna.

**Steps:**

1. 8000 order banao: daam, purane order, purani wapsi ka hissa, pata poora hai ya nahi, shehar ki kism. Score banao, sigmoid se chance, phir sikka uchhaalo.
2. 60/20/20 stratify ke saath baanto.
3. Pipeline: number scale, shehar one-hot.
4. Kharche ka function likho aur validation par sabse sasti had dhoondo. Haath ke formula se milao.
5. Test par rupaye, aur har shehar ki kism ka recall alag se dekho.

**Extra challenge:** Jin order ka chance had ke bilkul paas hai, unhe "insaan dekhe" wali list mein daalo. Kitne percent order aise hain?
