# Part 6: Regression, kitna hoga?

## 28. Linear Regression khud banao

### Kahani
Auto wale bhaiya ka meter kharab hai. Riya ne copy mein likha: 2 km ke 55, 4 km ke 85, 6 km ke 115. Usne graph par points lagaye aur ek seedhi line kheench di. Ab woh 5 km ka kiraya bina pooche bata sakti hai. Linear regression bas yahi hai: points ke beech se sabse achhi line.

### Matlab kya hai
- **Regression** = number ka andaza.
- **Line** = `y = w * x + b`. **w** (slope) = x ek badhe to y kitna badhe. **b** (intercept) = x zero ho tab ka y.
- **Residual** = asli minus andaza. Kitna chooke.
- **Least squares** = woh line jisme residual ke **square** ka jod sabse chhota ho. Square isliye ki plus aur minus ek doosre ko na kaatein, aur badi galti zyada chubhe.
- **Coefficient** = har feature ka apna `w`. Kai feature ho to `y = w1*x1 + w2*x2 + ... + b`.
- **Normal equation** = `w` seedha nikaalne ka formula: `(X'X) w = X'y`.

Line tab achha kaam karti hai jab yeh **assumptions** (shartein) lagbhag sach hon:

| Shart | Matlab | Tooti to |
|---|---|---|
| Seedha rishta | x badhne par y ek jaisa badhe | andaza ek taraf galat |
| Rows alag-alag | ek row doosri par na tiki ho | bharosa jhootha |
| Phailaav barabar | chhote aur bade y par galti ek jaisi | bade par bharosa kam |
| Features ek doosre ki copy na hon | alag jaankari dein | coefficient hilte hain |

### Code
Ek feature ke liye haath se. Data mein thoda shor hai:

```ml
import numpy as np

km     = np.array([1, 2, 3, 4, 5, 6])
kiraya = np.array([42, 53, 72, 84, 101, 113])

dx, dy = km - km.mean(), kiraya - kiraya.mean()
w = (dx * dy).sum() / (dx ** 2).sum()
b = kiraya.mean() - w * km.mean()
print(f"kiraya = {w:.2f} * km + {b:.2f}")

residual = kiraya - (w * km + b)
print("residual:", residual.round(1), "| jod:", abs(round(residual.sum(), 6)))

for w2 in (w - 1, w, w + 1):                   # line thodi hilao
    print(f"w={w2:.2f} square ka jod:",
          round(((kiraya - (w2 * km + b)) ** 2).sum(), 1))
```

Ab kai feature. Ghar ka data banaya hua hai: asli niyam hume pata hai, dekhte hain model use dhoond paata hai ya nahi.

```ml
import numpy as np
from sklearn.linear_model import LinearRegression

rng = np.random.default_rng(0)
n = 200
size  = rng.uniform(400, 1500, n)              # sq ft
umar  = rng.uniform(0, 30, n)                  # saal
metro = rng.uniform(0.2, 8, n)                 # km door
daam  = 10 + 0.05 * size - 0.4 * umar - 2 * metro + rng.normal(0, 4, n)

X = np.column_stack([size, umar, metro])       # lakh rupaye mein daam
A = np.column_stack([X, np.ones(n)])           # aakhri column = b
w = np.linalg.solve(A.T @ A, A.T @ daam)       # normal equation
print("haath se:", w.round(3))

m = LinearRegression().fit(X, daam)
print("sklearn :", m.coef_.round(3), round(m.intercept_, 3))
print("naya ghar:", round(m.predict([[900, 5, 1.5]])[0], 1), "lakh")
```

Do feature ek doosre ki copy hon to kya hota hai:

```ml
import numpy as np
from sklearn.linear_model import LinearRegression

for seed in range(3):
    rng = np.random.default_rng(seed)
    feet = rng.uniform(400, 1500, 60)
    meter = feet * 0.0929 + rng.normal(0, 0.5, 60)   # wahi cheez, naya naap
    daam = 0.05 * feet + rng.normal(0, 4, 60)
    m = LinearRegression().fit(np.column_stack([feet, meter]), daam)
    p = m.predict([[1000, 92.9]])[0]
    print(f"feet {m.coef_[0]:+.3f}  meter {m.coef_[1]:+.3f}  "
          f"andaza {p:.1f}")
```

### Line by line
- Residual ka jod 0 aata hai: line points ke theek beech se guzarti hai.
- `w` ko upar ya neeche, kisi bhi taraf hilaya to square ka jod badh gaya. Isliye wahi sabse achhi line hai.
- Haath ka aur sklearn ka jawab same hai. Asli niyam (0.05, -0.4, -2) ke paas pahunche, bilkul wahi nahi, kyunki data mein shor hai.
- Coefficient padhna seekho: `-2` ke aas-paas ka matlab "baaki sab same ho, to metro se 1 km door hone par daam kareeb 2 lakh kam".
- Teesre code mein feet aur meter ke coefficient har baar alag, kabhi ulte sign ke bhi. Par **andaza** har baar 50 ke paas. Matlab andaza theek, par coefficient ka matlab mat nikaalo. Ise **multicollinearity** kehte hain, Chapter 26.
- `np.linalg.inv` ki jagah `solve` use kiya: tez aur number kam bigadte hain. sklearn andar aur bhi pakka tareeka (SVD) lagata hai.

### Galti mat karna
Data ki had ke bahar andaza mat lagao. Riya ne 1 se 6 km dekha hai. 300 km ka kiraya us line se nikaaloge to galat hoga: wahan auto jaata hi nahi. Ise **extrapolation** kehte hain. Live API mein check lagao ki feature training ki had mein hai.

Aur bada coefficient = zaroori feature, yeh bhi galat hai. `size` ka 0.05 chhota dikhta hai, par size sainkdon mein hota hai. Tulna karni ho to pehle scale karo.

### Yaad rakho
Sabse kam square wali line. Coefficient = baaki sab same, ek badhao, kitna badla.

### Practice
Q28.1 Model: `daam = 0.04 * size - 0.5 * umar + 12`. 1000 sq ft, 10 saal purane ghar ka daam? Umar ek saal badhi to kitna farak?
Q28.2 Pehle code mein ek galat entry jodo: 7 km ka 400. `w` kitna badla? Isse kya seekha?
Q28.3 Ghar wale data ko `StandardScaler` se scale karke coefficient dekho. Sabse zaroori feature kaunsa hai?
Q28.4 Likho: coefficient `+3` hone par bhi hum "isse daam badhta hai" kyun nahi keh sakte?
Q28.5 `andaza(size)` function banao jo training ki had ke bahar hone par error de.

## 29. Gradient Descent: dheere-dheere utro

### Kahani
Aman raat mein pahaad par hai, torch nahi hai. Woh pair se dhalaan mehsoos karta hai aur ek kadam neeche rakhta hai. Agar har kadam se pehle poora pahaad naapega to subah ho jayegi. Thodi si zameen mehsoos karke chal dega to raasta thoda tedha hoga, par pahunchega jaldi.

### Matlab kya hai
Pichhle chapter mein jawab formula se mil gaya. Phir gradient descent kyun? Kyunki logistic regression aur neural network ke liye aisa seedha formula nahi hota, aur crore rows ho to formula bhaari padta hai.

- **Loss** = galti ka number. Yahan **MSE**: galti ke square ka average.
- **Loss surface** = har `w, b` par loss ki oonchai. Linear regression mein yeh ek katori jaisa hai: ek hi sabse neeche ka point.
- **Gradient** = sabse tez chadhai ki disha. Hum ulta chalte hain.
- **Learning rate** = kadam ka size.
- **Convergence** = loss ka ghatna lagbhag ruk gaya.

| Tareeka | Ek kadam mein data | Kaisa |
|---|---|---|
| **Batch** | poora | seedha, par har kadam mehnga |
| **Stochastic (SGD)** | 1 row | tez kadam, tedha raasta |
| **Mini-batch** | 32-256 rows | beech ka, deep learning mein yahi |

### Code
Batch gradient descent, bina scaling aur scaling ke saath:

```ml
import numpy as np

rng = np.random.default_rng(0)
size = rng.uniform(400, 1500, 200)
umar = rng.uniform(0, 30, 200)
daam = 10 + 0.05 * size - 0.4 * umar + rng.normal(0, 4, 200)
X = np.column_stack([size, umar])

def gd(X, y, lr, kadam):
    A = np.column_stack([X, np.ones(len(X))])
    w = np.zeros(A.shape[1])
    for _ in range(kadam):
        galti = A @ w - y
        w -= lr * 2 * A.T @ galti / len(y)     # MSE ka gradient
        if not np.isfinite(w).all() or abs(w).max() > 1e9:
            return "phat gaya"
    return round(float(((A @ w - y) ** 2).mean()), 2)

Z = (X - X.mean(0)) / X.std(0)
sabse_kam = np.linalg.lstsq(np.column_stack([X, np.ones(200)]), daam)[1]
print("formula ka MSE:", round(float(sabse_kam[0]) / 200, 2))
for lr in (1e-3, 1e-7):
    print(f"bina scale, lr {lr:g}, 500 kadam:", gd(X, daam, lr, 500))
for lr in (0.001, 0.1, 1.1):
    print(f"scale karke, lr {lr:g}, 500 kadam:", gd(Z, daam, lr, 500))
```

Teeno tareekon ka raasta ek graph mein:

```ml fig
import matplotlib.pyplot as plt
import numpy as np

rng = np.random.default_rng(1)
x = rng.normal(size=256)
y = 3 * x + 2 + rng.normal(0, 1, 256)

def raasta(batch, lr, epochs):
    w = b = 0.0
    loss, dekhi = [], []
    kitni = 0
    for _ in range(epochs):
        kram = rng.permutation(256)
        for i in range(0, 256, batch):
            j = kram[i:i + batch]
            e = w * x[j] + b - y[j]
            w -= lr * 2 * (e * x[j]).mean()
            b -= lr * 2 * e.mean()
            kitni += len(j)
            dekhi.append(kitni)
            loss.append(((w * x + b - y) ** 2).mean())
    return dekhi, loss

plt.figure(figsize=(6, 3.4))
for naam, batch, lr in (("batch 256", 256, 0.1), ("mini-batch 32", 32, 0.1),
                        ("SGD 1", 1, 0.02)):
    d, l = raasta(batch, lr, 6)
    plt.plot(d, l, label=naam, lw=1.2)
    print(f"{naam:<14} kadam {len(l):>5}, aakhri loss {l[-1]:.2f}")
plt.xlabel("kitni rows dekhi"); plt.ylabel("poore data par loss")
plt.yscale("log"); plt.legend()
```

Library mein:

```ml
import numpy as np
from sklearn.linear_model import LinearRegression, SGDRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(0)
X = np.column_stack([rng.uniform(400, 1500, 5000),
                     rng.uniform(0, 30, 5000)])
y = 10 + 0.05 * X[:, 0] - 0.4 * X[:, 1] + rng.normal(0, 4, 5000)

for m in (LinearRegression(), make_pipeline(
        StandardScaler(), SGDRegressor(random_state=0))):
    m.fit(X, y)
    print(type(m).__name__, m.predict([[900, 5]]).round(1))
```

### Line by line
- `A.T @ galti` = har feature ki kitni galti hai. Yahi gradient ka dil hai.
- Bina scale: `lr 0.001` par phat gaya, aur itna chhota `lr` jisme nahi phata, usme 500 kadam baad bhi loss formula se door hai. Wajah: `size` sainkdon mein hai, isliye katori ek taraf bahut patli khaai jaisi hai.
- Scale karte hi `lr 0.1` ne formula wala MSE pa liya. `0.001` abhi raaste mein hai, `1.1` phat gaya.
- Graph mein batch wale ne 6 baar poora data dekh kar sirf 6 kadam liye. Mini-batch ne utne hi data mein 48 kadam liye aur bahut neeche pahuncha. SGD sabse jaldi gira, par ant mein hilta rehta hai.
- Loss 1 ke aas-paas ruk gaya, 0 nahi hua. Data mein humne itna shor dala hi tha. Usse neeche koi imaandaar model nahi ja sakta.

### Galti mat karna
Loss `nan` ya badhta jaye to code mein bug dhoondne se pehle do cheez dekho: features scale kiye? learning rate 10 guna kam karke dekha? 10 mein se zyada tar baar yahin dikkat hoti hai.

### Yaad rakho
Scale karo, sahi kadam chuno, mini-batch lo, loss ka graph dekho.

### Practice
Q29.1 1,00,000 rows, batch 100, 3 epoch: kitne kadam? SGD (batch 1) mein kitne?
Q29.2 `gd` mein aisa jodo ki loss ka sudhaar 0.0001 se kam ho to apne aap ruk jaye. Kitne kadam lage?
Q29.3 Gradient sahi hai ya nahi, yeh numeric tareeke se jaancho: `w` ko 0.00001 hila kar loss ka farak dekho.
Q29.4 SGD ant mein hilta kyun hai? Ek ilaaj batao.
Q29.5 Formula aur gradient descent: kab kaunsa? Do-do kaaran.

## 30. Regression ke number: kitna chooke?

### Kahani
Do dost aam ka wajan batate hain. Riya har baar 10 gram chookti hai. Aman 9 baar bilkul sahi, par ek baar 100 gram chook gaya. Dono ki average galti 10 gram hai! Kaun behtar? Agar ek badi galti se dukaan ka bada nuksaan hota hai, to Riya. Sahi number chunna bhi ek faisla hai.

### Matlab kya hai

| Naap | Matlab | Dhyan |
|---|---|---|
| **MAE** | galti ka average, usi unit mein | samjhana sabse aasaan |
| **MSE** | galti ke square ka average | unit ajeeb (rupaye ka square) |
| **RMSE** | MSE ka square root | badi galti ko zyada saza |
| **R2** | "hamesha average bolo" se kitna behtar. 1 = perfect, 0 = average jaisa, minus = usse bhi kharab | unit nahi, tulna sirf usi data par |
| **Adjusted R2** | R2, par faaltu feature jodne par saza | sirf training wale R2 ke liye |
| **MAPE** | percent galti | asli value 0 ke paas ho to phat jaata hai |

- **Residual plot** = andaza vs galti ka graph. Koi shakal dikhe to model kuch chhod raha hai.
- **Prediction interval** = ek number nahi, had: "45 se 58 lakh ke beech".
- **Quantile** = "90% baar asli isse neeche rahega" wala andaza.

### Code
Riya aur Aman, aur MAPE ka jaal:

```ml
import numpy as np
from sklearn.metrics import (mean_absolute_error as mae, r2_score,
                             root_mean_squared_error as rmse)

asli = np.array([210, 250, 190, 230, 270, 200, 220, 240, 260, 180])
riya = asli + np.array([10, -10] * 5)
aman = asli.copy(); aman[4] += 100
for naam, p in (("Riya", riya), ("Aman", aman)):
    print(f"{naam}: MAE {mae(asli, p):.0f}  RMSE {rmse(asli, p):.1f}  "
          f"R2 {r2_score(asli, p):.2f}")

bikri  = np.array([100, 120, 1, 110])          # teesre din dukaan band thi
andaza = np.array([ 95, 125, 6, 105])
ape = abs(bikri - andaza) / bikri * 100
print("har din ki percent galti:", ape.round(0), "MAPE:", ape.mean().round())
print("MAE:", mae(bikri, andaza))
print("WAPE:", round(abs(bikri - andaza).sum() / bikri.sum() * 100, 1))
```

Average number ke peeche chhupi baat dekhna:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

rng = np.random.default_rng(0)
umar = rng.uniform(0, 10, 300)                 # gaadi ki umar
daam = 8 * np.exp(-0.25 * umar) + rng.normal(0, 0.25, 300)
m = LinearRegression().fit(umar[:200, None], daam[:200])
p = m.predict(umar[200:, None])
r = daam[200:] - p
print("test R2:", round(r2_score(daam[200:], p), 2))
for a, b in ((0, 2), (2, 7), (7, 10)):
    j = (umar[200:] >= a) & (umar[200:] < b)
    print(f"umar {a}-{b} saal: average galti {r[j].mean():+.2f} lakh")

plt.figure(figsize=(6, 3.2))
plt.scatter(p, r, s=12); plt.axhline(0, color="gray")
plt.xlabel("andaza (lakh)"); plt.ylabel("residual")
```

Had batana, do tareekon se:

```ml
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import LinearRegression

rng = np.random.default_rng(0)
x = rng.uniform(1, 10, 1500)
y = 5 * x + rng.normal(0, 0.8 * x)             # bade x par zyada shor
X = x[:, None]
tr, cal, te = slice(0, 700), slice(700, 1100), slice(1100, 1500)

def report(naam, neeche, upar):
    andar = ((y[te] >= neeche) & (y[te] <= upar)).mean()
    c = x[te] < 3
    print(f"{naam:<10} andar {andar:.0%} | chaudai: chhote x par "
          f"{(upar - neeche)[c].mean():.1f}, bade par "
          f"{(upar - neeche)[~c].mean():.1f}")

m = LinearRegression().fit(X[tr], y[tr])       # conformal
had = np.quantile(abs(y[cal] - m.predict(X[cal])), 0.9)
p = m.predict(X[te])
report("conformal", p - had, p + had)

q = [GradientBoostingRegressor(loss="quantile", alpha=a, max_depth=2,
     n_estimators=100, random_state=0).fit(X[tr], y[tr]).predict(X[te])
     for a in (0.05, 0.95)]
report("quantile", *q)
```

### Line by line
- Riya aur Aman ka MAE barabar, par Aman ka RMSE teen guna se bhi zyada. RMSE badi galti ko pakadta hai.
- MAPE mein ek band din (bikri 1) ki 5 ki galti 500% ban gayi, aur poora average bigad gaya. **WAPE** (kul galti / kul bikri) yahan behtar hai.
- Gaadi wale model ka R2 theek-thaak dikhta hai. Par tukdon mein dekho: nayi aur bahut purani gaadi par andaza average mein **kam**, beech wali par **zyada**. Graph mein points muskaan (U) jaisi shakal banate hain. Matlab rishta seedha nahi hai, Chapter 31 dekho.
- **Conformal** ka tareeka seedha hai: alag rakhe data par dekho 90% galtiyan kitni had mein hain, wahi had laga do. Par yahan had sab jagah barabar hai.
- **Quantile** wale ne chhote x par patli aur bade x par chaudi had di, jo is data ke liye zyada sach hai. "Andar" ka number dono ka jaancho: 90% maanga tha.

### Galti mat karna
Alag data ke R2 ki tulna mat karo. "Mera R2 0.9, tumhara 0.6" ka koi matlab nahi agar sawaal alag hai. Aur boss ko R2 mat batao. Bolo: "10 mein se 9 baar hum 4 lakh ke andar hote hain, aur purana tareeka 9 lakh ke andar tha."

### Yaad rakho
MAE samjhao, RMSE se badi galti pakdo, residual ka graph dekho, aur had bhi batao.

### Practice
Q30.1 Asli `[10, 20, 30]`, andaza `[12, 18, 36]`. MAE, RMSE, R2 haath se, phir code se.
Q30.2 Ambulance ke pahunchne ka samay: MAE ya RMSE? Mithai ki dukaan ki roz ki bikri: MAE ya RMSE? Kaaran do.
Q30.3 Model ka R2 minus 0.3 aaya. Kya yeh ho sakta hai? Iska matlab?
Q30.4 `report(asli, andaza, group)` likho jo har group ka MAE aur average galti (bias) de.
Q30.5 "Kal 100 roti bikegi" aur "90% chance 85 se 118 ke beech". Dukaandaar ke liye doosra kyun behtar, aur woh kya karega?

## 31. Tedhi line: Polynomial aur Bias-Variance

### Kahani
Teen bachche chitra ki line trace kar rahe hain. Chhotu ne scale se ek seedhi line kheech di: chitra se mel hi nahi. Aman ne har dhool ke daane ko bhi chhoo liya: line kaanpti hui. Riya ne chikni, sahi modon wali line banayi. Model bhi teeno tarah ke hote hain.

### Matlab kya hai
- **Polynomial regression** = `x`, `x²`, `x³` ko naye feature bana kar wahi linear model. Line tedhi ho sakti hai.
- **Degree** = sabse badi power.
- **Underfitting** = model zyada seedha (Chhotu).
- **Overfitting** = shor bhi yaad kar liya (Aman).
- **Bias** = data badal-badal kar sikhao, phir bhi average jawab sach se door. Hamesha ek taraf ki galti.
- **Variance** = data thoda badla to jawab bahut badla.

| Dikhta kya hai | Dikkat | Kya karo |
|---|---|---|
| Train galti zyada, validation bhi | bias | behtar feature, bada model, kam regularization |
| Train kam, validation bahut zyada | variance | aur data, chhota model, zyada regularization |
| Dono kam aur paas | theek | live karne ki socho |

- **Validation curve** = model ki taakat badhao, train aur validation dekho.
- **Learning curve** = data badhao, dono dekho. Isse pata chalta hai ki aur data laana kaam aayega ya nahi.

### Code
Degree badha kar dekho:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import root_mean_squared_error as rmse
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

rng = np.random.default_rng(4)
def data(n):
    x = rng.uniform(0, 6, n)
    return x[:, None], np.sin(x) * 3 + x + rng.normal(0, 0.6, n)
Xtr, ytr = data(25)
Xva, yva = data(200)

grid = np.linspace(0.1, 5.9, 200)[:, None]
plt.figure(figsize=(6, 3.4))
plt.scatter(Xtr, ytr, s=18, color="black")
for d in (1, 2, 3, 4, 6, 10, 15):
    m = make_pipeline(PolynomialFeatures(d), StandardScaler(),
                      LinearRegression()).fit(Xtr, ytr)
    print(f"degree {d:>2}: train {rmse(ytr, m.predict(Xtr)):.2f}  "
          f"validation {rmse(yva, m.predict(Xva)):.2f}")
    if d in (1, 4, 15):
        plt.plot(grid, m.predict(grid), label=f"degree {d}")
plt.ylim(-3, 9); plt.legend()
```

Bias aur variance ko sach mein naapna. 200 alag training set banao, aur ek hi jagah ka andaza dekho:

```ml
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

rng = np.random.default_rng(0)
sach = lambda x: np.sin(x) * 3 + x
yahan = np.array([[1.5], [3.0], [4.5]])

print("degree  bias^2  variance")
for d in (1, 4, 12):
    p = []
    for _ in range(200):
        x = rng.uniform(0, 6, 25)
        y = sach(x) + rng.normal(0, 0.6, 25)
        m = make_pipeline(PolynomialFeatures(d), StandardScaler(),
                          LinearRegression()).fit(x[:, None], y)
        p.append(m.predict(yahan))
    p = np.array(p)
    bias2 = ((p.mean(0) - sach(yahan.ravel())) ** 2).mean()
    print(f"{d:>6}{bias2:>8.2f}{p.var(0).mean():>10.2f}")
```

Aur data laayein ya nahi? Learning curve se poochho:

```ml
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import root_mean_squared_error as rmse
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

rng = np.random.default_rng(1)
def data(n):
    x = rng.uniform(0, 6, n)
    return x[:, None], np.sin(x) * 3 + x + rng.normal(0, 0.6, n)
Xva, yva = data(500)
X, y = data(800)
for d in (1, 8):
    print(f"degree {d}:")
    for n in (15, 50, 200, 800):
        m = make_pipeline(PolynomialFeatures(d), StandardScaler(),
                          LinearRegression()).fit(X[:n], y[:n])
        print(f"  {n:>3} rows: train {rmse(y[:n], m.predict(X[:n])):.2f}"
              f"  validation {rmse(yva, m.predict(Xva)):.2f}")
```

### Line by line
- Degree badhne par train galti ghatti hi jaati hai. Validation degree 3-4 par sabse neeche hai, phir badhne lagti hai. Sabse neeche wali degree chuno, train dekh kar kabhi nahi.
- Degree 1 mein bias bada: 200 baar sikhao, har baar ek hi taraf galat. Degree 12 mein bias 0.00 hai, par variance degree 4 se do guna se zyada: har baar ka jawab idhar-udhar. Degree 4 mein dono chhote hain.
- Data mein shor 0.6 ka hai. Isliye validation RMSE 0.6 ke paas aa jaye to samjho isse zyada nahi nichod sakte.
- Learning curve: degree 1 par 200 se 800 rows karne par bhi validation wahi 1.44 raha. Aur data laana paisa barbaad hai, model badlo. Degree 8 par data badhte hi train aur validation paas aa gaye: yahan data kaam aaya.

### Galti mat karna
Polynomial ko data ki had ke bahar mat chalao. Degree 10 ki line 0-6 mein theek dikhegi, aur 7 par hazaron mein bhaag jayegi. Kai feature hon to degree badhane par feature bhi bahut badhte hain: 20 feature, degree 3 = 1,771 column. Kaam par tedhe rishte ke liye zyada tar tree wale models (Chapter 42-44) ya **spline** (`SplineTransformer`) lete hain.

### Yaad rakho
Dono kharab = bias. Sirf validation kharab = variance. Ilaaj ulte hain, isliye pehle pehchano.

### Practice
Q31.1 Train RMSE 9, validation 9.4, shor lagbhag 2. Dikkat kya hai? Do ilaaj.
Q31.2 Train 1, validation 7. Dikkat? Do ilaaj.
Q31.3 Upar ke data par `SplineTransformer` + linear lagao aur degree 4 se tulna karo.
Q31.4 `PolynomialFeatures(2)` se do feature `a, b` ke kaunse column bante hain? Naam nikaalo.
Q31.5 Boss kehta hai "data double kar do, model theek ho jayega". Haan bolne se pehle kaunsa graph dikhaoge?

## 32. Ridge, Lasso, ElasticNet: lagaam lagao

### Kahani
School trip. Teacher ka niyam: "bag 5 kilo se bhaari nahi". Ab Riya sochti hai kya sach mein chahiye. Paani haan, teen jode joote nahi. Model ko bhi weights ki had do, to woh sirf kaam ki cheez par zor lagata hai.

### Matlab kya hai
**Regularization** = loss mein weights ke size ki saza jodna.

| Naam | Saza | Asar |
|---|---|---|
| **Ridge** (L2) | weights ke square ka jod | sab chhote, koi poora zero nahi |
| **Lasso** (L1) | weights ke size ka jod | kuch bilkul 0: apne aap feature chhaant deta hai (**sparse**) |
| **ElasticNet** | dono mila kar | jab kai feature aapas mein jude hon |

- **alpha** = saza kitni sakht. 0 = aam linear regression. Bahut bada = sab weights lagbhag 0.
- alpha **hyperparameter** hai: validation ya cross-validation se chuno.
- **Scaling zaroori**: saza weight ke size par lagti hai, aur weight ka size feature ki unit par tika hai.

Aur ek parivaar: **GLM** (Generalized Linear Model). Jab jawab ginti ho (0, 1, 2 call), to seedhi line minus bhi bol sakti hai. **Poisson regression** hamesha 0 se upar bolta hai. Daam jaise plus wale jhuke number ke liye **Gamma**.

### Code
40 rows, 30 feature, jinme se sirf 3 kaam ke:

```ml
import numpy as np
from sklearn.linear_model import (ElasticNetCV, LassoCV, LinearRegression,
                                  RidgeCV)
from sklearn.metrics import root_mean_squared_error as rmse
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(0)
X = rng.normal(size=(540, 30))
y = 5 * X[:, 0] - 4 * X[:, 1] + 3 * X[:, 2] + rng.normal(0, 2, 540)
Xtr, ytr, Xte, yte = X[:40], y[:40], X[40:], y[40:]

models = {
    "linear": LinearRegression(),
    "ridge": RidgeCV(alphas=np.logspace(-2, 3, 30)),
    "lasso": LassoCV(cv=5, random_state=0),
    "elastic": ElasticNetCV(cv=5, l1_ratio=[.5, .9], random_state=0),
}
print("naam      train   test  zero nahi")
for naam, m in models.items():
    p = make_pipeline(StandardScaler(), m).fit(Xtr, ytr)
    print(f"{naam:<8}{rmse(ytr, p.predict(Xtr)):>7.2f}"
          f"{rmse(yte, p.predict(Xte)):>7.2f}{(m.coef_ != 0).sum():>8}")
print("lasso ke bade 3:", np.argsort(-abs(models["lasso"].coef_))[:3])
```

alpha badhane par weights kaise sikudte hain:

```ml
import numpy as np
from sklearn.linear_model import Lasso, Ridge

rng = np.random.default_rng(0)
X = rng.normal(size=(100, 4))
y = 5 * X[:, 0] - 2 * X[:, 1] + 0.3 * X[:, 2] + rng.normal(0, 1, 100)
print("alpha   ridge                       lasso")
for a in (0.01, 0.5, 2, 6):
    r = Ridge(alpha=a * 100).fit(X, y).coef_.round(1)
    l = Lasso(alpha=a).fit(X, y).coef_.round(1)
    print(f"{a:<6}", " ".join(f"{v + 0:5.1f}" for v in r), "   ",
          " ".join(f"{v + 0:5.1f}" for v in l))
```

Ginti ke liye Poisson:

```ml
import numpy as np
from sklearn.linear_model import LinearRegression, PoissonRegressor

rng = np.random.default_rng(0)
thand = rng.uniform(0, 10, 400)[:, None]       # 10 = bahut thand
icecream = rng.poisson(np.exp(3 - 0.4 * thand.ravel()))

for m in (LinearRegression(), PoissonRegressor(alpha=0)):
    m.fit(thand, icecream)
    print(f"{type(m).__name__:<17}", m.predict([[0], [5], [10]]).round(1))
print("asli average     ", np.exp(3 - 0.4 * np.array([0, 5, 10])).round(1))
```

### Line by line
- Linear ne train par sabse kam galti laayi aur test par sabse zyada: 40 rows mein 30 weights, ratta pakka.
- Lasso ne bahut se feature 0 kar diye, aur asli teeno (0, 1, 2) sabse bade nikle. Par gino: 3 se zyada bache hain. Lasso madad karta hai, pakka sach nahi batata.
- alpha wali table mein lasso ek-ek karke weights ko 0 karta hai, sabse chhota pehle. Ridge sabko dheere-dheere sikodta hai.
- Ridge ke aage `a * 100` isliye ki sklearn mein Ridge galti ka **jod** leta hai aur Lasso **average**. Isliye dono ke alpha ki seedhi tulna mat karna.
- Zyada thand par LinearRegression ne minus ice cream bechi! Poisson kabhi 0 se neeche nahi jaata, aur asli average ke paas hai.

### Galti mat karna
Poore data par `StandardScaler` ya `LassoCV` chala kar phir train/test mat baanto. Test ki jhalak chunaav mein aa jaati hai. Pehle baanto, sab kuch pipeline ke andar rakho.

Doosri: lasso ne feature ko 0 kiya, to "yeh cheez bekaar hai" mat bolo. Do jude hue feature mein se woh aksar ek ko rakhta hai, doosre ko phenkta hai. Data thoda badla to chunaav ulta bhi ho sakta hai.

### Yaad rakho
Ridge sabko chhota karta hai, lasso kuch ko hata deta hai. Scale zaroori, alpha validation se.

### Practice
Q32.1 In mein kya loge: (a) 500 feature, shak hai 10 hi kaam ke, (b) 20 feature sab thode-thode kaam ke, (c) roz ki shikayaton ki ginti?
Q32.2 Pehle code mein train 40 ki jagah 400 rows karo. Linear aur ridge ka farak kahan gaya?
Q32.3 Ridge ka formula `(X'X + aI) w = X'y` se khud banao aur sklearn se milao (bina intercept).
Q32.4 Ek feature ko 1000 se guna karke lasso lagao, bina scale kiye. Kya hua?
Q32.5 alpha chunne ke liye test set kyun nahi?

## Revision Test 6

R6.1 `w`, `b`, residual, least squares: auto ke kiraye se samjhao.
R6.2 MAE same, RMSE alag. Kaise? Ek chhota example do.
R6.3 Gradient descent ka loss `nan` ho gaya. Pehli do jaanch?
R6.4 Train RMSE 2, validation 2.1, par baseline (average) ka RMSE 2.2 hai. Kya model achha hai?
R6.5 `r2(asli, andaza)` numpy se khud likho aur sklearn se milao.
R6.6 Ridge aur lasso mein se kaunsa feature chhaanta hai, aur uski chhantai par kitna bharosa?
R6.7 Residual plot mein bade andaze par points zyada phaile hain. Kaunsi shart tooti, aur kya karoge?

## Project 6: Purani Cycle ka Sahi Daam

**Goal:** Purani cycle bechne wali website ke liye daam batane wala model. Sirf number nahi, had bhi, aur boss ke samajhne layak report bhi.

**Kaise dikhega:**

```text
baseline (median)  MAE 2347
linear             MAE  ...
Chuna: ...
Test MAE ... | 90% had ke andar: ...
Cycle: 3 saal, 21 gear, brand A -> Rs ... (Rs ... se Rs ...)
```

**Niyam:**

- Data khud banao (code Steps mein bataye tareeke se), fixed seed ke saath, aur report mein likho ki data banaya hua hai.
- 60% train, 20% validation, 20% test. Test sirf ek baar.
- Kam se kam teen models: linear, ridge, aur daam ke **log** par ridge.
- Naap MAE, rupaye mein. Saath mein brand ke hisaab se MAE.
- Had ke bahar ka input (jaise umar 80 saal) saaf error de.

**Steps:**

1. 600 cycle banao: umar 0-10 saal, gear 1/7/21, brand A/B/C. Naya daam brand aur gear se, phir har saal 18% kam, upar se percent wala shor.
2. Baseline: train ka median sabke liye.
3. Pipeline: umar scale, brand aur gear one-hot.
4. Log wale model ke liye `TransformedTargetRegressor` dekho.
5. Validation se model chuno, validation ki galtiyon se 90% had banao, test par jaancho.

**Extra challenge:** Had ko rupaye ki jagah **percent** mein banao, taaki sasti cycle par patli aur mehngi par chaudi ho. Dono tareekon ki chaudai ki tulna karo.
