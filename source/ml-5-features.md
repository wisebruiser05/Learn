# Part 5: Feature Engineering

## 22. Feature kya hai, aur Scaling: talent show ke do judge

### Kahani
School ke talent show mein do judge the. Pehli judge 10 mein se number deti thi, doosra judge 1000 mein se. Sab jod diye gaye. Nateeja? Pehli judge ki baat ka koi asar hi nahi hua. 10 mein 3 mile ya 9, kul 1000 ke saamne kuch nahi. Dono ke number ek hi paimaane par laana zaroori tha. Isi ko **scaling** kehte hain.

### Matlab kya hai
- **Feature engineering** = kachche data ko aise number mein badalna jisse model aasaani se seekh sake.
- **Domain feature** = kaam ki samajh se bana feature. Doctor wajan aur kad se BMI banata hai. Broker daam aur size se "rate per square foot".
- **Scaling** = sab features ko ek jaise paimaane par lana. Kram nahi badalta, sirf paimaana.

| Scaler | Kya karta hai | Kab |
|---|---|---|
| **Standard** | mean 0, std 1 | pehli pasand |
| **Min-max** | 0 se 1 ke beech | had pata ho (photo ka pixel 0-255), neural network |
| **Robust** | median ghatao, IQR se bhaag | outlier hon |

Kise scaling chahiye?

| Chahiye | Nahi chahiye |
|---|---|
| KNN, K-Means, SVM (doori) | Decision tree |
| Linear/Logistic **regularization** ke saath | Random Forest |
| Neural network, gradient descent, PCA | Gradient boosting (XGBoost waghairah) |

Tree sirf poochta hai "size 800 se bada hai?". Paimaana badlo to sawaal ka number badlega, jawab nahi.

### Code
Teeno scaler pehle khud:

```ml
import numpy as np
from sklearn.preprocessing import MinMaxScaler, RobustScaler, StandardScaler

x = np.array([20, 22, 25, 27, 30, 400.0])          # 400 outlier
q1, med, q3 = np.percentile(x, [25, 50, 75])
khud = {"standard": (x - x.mean()) / x.std(),
        "min-max": (x - x.min()) / (x.max() - x.min()),
        "robust": (x - med) / (q3 - q1)}
X = x.reshape(-1, 1)
for naam, S in zip(khud, (StandardScaler, MinMaxScaler, RobustScaler)):
    lib = S().fit_transform(X).ravel()
    print(f"{naam:<9}", khud[naam].round(2), np.allclose(khud[naam], lib))
```

Ab dekho kis model ko farak padta hai. Wine data mein proline sainkdon mein hai, baaki chhote:

```ml
import numpy as np
from sklearn.datasets import load_wine
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import RepeatedStratifiedKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

X, y = load_wine(return_X_y=True)
cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=0)
print(f"{'model':<8}{'bina':>6}{'scale':>7}")
for naam, m in {"KNN": KNeighborsClassifier(), "SVM": SVC(),
                "tree": DecisionTreeClassifier(random_state=0),
                "forest": RandomForestClassifier(50, random_state=0),
                }.items():
    a = cross_val_score(m, X, y, cv=cv).mean()
    b = cross_val_score(make_pipeline(StandardScaler(), m), X, y,
                        cv=cv).mean()
    print(f"{naam:<8}{a:>6.0%}{b:>7.0%}")
```

**Domain feature** ki taakat. Bimari ka khatra BMI par tika hai (data banaya hua), par humare paas wajan aur kad hain:

```ml
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

rng = np.random.default_rng(0)
wajan, kad = rng.uniform(45, 110, 1000), rng.uniform(1.4, 1.95, 1000)
bmi = wajan / kad ** 2
khatra = 2 * np.abs(bmi - 22) + rng.normal(0, 2, 1000)

for naam, X in {
    "wajan, kad": np.column_stack([wajan, kad]),
    "BMI": bmi[:, None],
    "|BMI - 22|": np.abs(bmi - 22)[:, None],
}.items():
    a, b, ya, yb = train_test_split(X, khatra, random_state=0)
    r2 = LinearRegression().fit(a, ya).score(b, yb)
    print(f"{naam:<12} R2 {r2:.2f}")
```

**Live mein kya hota hai:** scaler train se seekha, naya data had se bahar aaya:

```ml
import numpy as np
from sklearn.preprocessing import MinMaxScaler, StandardScaler

train, live = np.array([[10.0], [20], [30]]), np.array([[25.0], [60]])
print("min-max      :", MinMaxScaler().fit(train).transform(live).ravel())
print("min-max, clip:", MinMaxScaler(clip=True).fit(train)
      .transform(live).ravel())
s = StandardScaler().fit(train)
print("standard     :", s.transform(live).ravel().round(2),
      "| yaad:", s.mean_, s.scale_.round(2))
print("wapas        :", s.inverse_transform(s.transform(live)).ravel())
```

### Line by line
- Min-max mein 400 ne baaki sabko 0 aur 0.03 ke beech daba diya. Robust mein pehle paanch number phaile rahe. Outlier khud bada hi raha, gayab nahi hua.
- KNN aur SVM scaling se bahut sudhre. Tree aur forest mein koi khaas farak nahi. Table ki baat sach nikli.
- R2 = 1 matlab perfect, 0 matlab average bolne jaisa (Chapter 30). Kachche number se model ne kam seekha. BMI se behtar, aur "22 se kitna door" se bahut achha. Wahi data, wahi model, sirf samajh jodi. Doctor se 10 minute ki baat ek bade model se zyada de sakti hai.
- Seedhi line "22 ke dono taraf khatra" nahi samajh sakti. `abs` ne woh mod seedha kar diya.
- Live mein 60 aaya, train ka sabse bada 30 tha. Min-max ne 2.5 diya. `clip=True` se 1 par ruk jaata hai. Kaunsa sahi hai yeh model par tika hai, par **chup-chaap** mat hone do: had se bahar ki ginti par nazar rakho.
- Scaler ke paas `mean_` aur `scale_` yaad hain. Model ke saath inhe bhi save karna zaroori hai.

### Galti mat karna
Har batch par naya `fit_transform`. Live mein ek grahak aaya, uspar `fit_transform` chalaya: mean wahi khud, std 0, scaled value hamesha 0. Model har insaan ko "average" samjhega aur koi error nahi aayega. `fit` ek baar train par, uske baad sirf `transform`.

Aur 0/1 wale column (flag, one-hot) ko scale karna zaroori nahi hota.

### Yaad rakho
Doori ya weight wale model ko scale karo, tree ko nahi. Sabse achha feature kaam ki samajh se aata hai.

### Practice
Q22.1 Ghar ke data mein `daam`, `size`, `kamre`, `bana_saal`, `bikne_ka_saal` hain. Daam batana hai. 3 domain features banao, aur batao kaunsa leak hai: `daam / size`.
Q22.2 Kaunsa scaler: (a) photo ke pixel, (b) kamai, kuch arabpati ke saath, (c) taapmaan aur nami, logistic regression, (d) Random Forest.
Q22.3 `Standard` class khud banao: `fit`, `transform`, `inverse`. Ek hi value wale column (std 0) par crash na ho.
Q22.4 Wine data par sirf proline ko 1000 se bhaag do. KNN ka score kitna badla? Kyun?
Q22.5 Kaunsa kaam sirf train se seekhna chahiye aur kaunsa har row par akela ho sakta hai: BMI, mean se scaling, log, median bharna, percentile rank.

## 23. Category ko number banao: laal + neela = hara?

### Kahani
Aman ne kapdon ke rang computer mein daale: laal = 1, hara = 2, neela = 3. Computer ne average nikaala: laal aur neela milao to 2, yani hara! Aur neela laal se "teen guna bada". Bakwaas. Rang ke beech koi chhota-bada nahi hota. Par T-shirt ke size mein hota hai: S, M, L. Dono ko alag tareeke se number banana padega.

### Matlab kya hai
- **Nominal** = bina kram ki category: rang, sheher. **Ordinal** = kram wali: S < M < L.
- **Cardinality** = kitni alag value. Rang 5 (low). Pin code hazaron (**high cardinality**).

| Tareeka | Kaise | Kab |
|---|---|---|
| **One-hot** | har value ka apna 0/1 column | kam value, koi kram nahi |
| **Ordinal** | S=0, M=1, L=2 | kram ho, ya tree model |
| **Frequency** | kitni baar aaya | "kitna aam hai" kaam ki baat ho |
| **Target encoding** | us value ka average target | zyada value, sambhal kar |
| **Hashing** | hash se tay dabbe | lakhon value, nayi roz |

- **Cross-fitting** = target encoding mein apne hi jawab ko na dekhna. Data ko 5 hisson mein baanto, har hisse ka average **baaki 4** se nikaalo.
- **Smoothing** = 2 baar aayi value ka average bharose layak nahi, use poore average ki taraf kheencho.
- **Unseen category** = live mein aayi aisi value jo train mein kabhi nahi thi.

### Code
```ml
import pandas as pd
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder

train = pd.DataFrame({"rang": ["laal", "hara", "laal", "neela", "pila"],
                      "size": ["S", "L", "M", "S", "M"]})
live = pd.DataFrame({"rang": ["hara", "jamuni"], "size": ["L", "XXL"]})

o = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
o.set_output(transform="pandas").fit(train[["rang"]])
print(o.transform(live[["rang"]]).astype(int).to_string(index=False))

# kam aane wale rang ek dabbe mein; naya rang bhi usi mein
k = OneHotEncoder(min_frequency=2, handle_unknown="infrequent_if_exist",
                  sparse_output=False).set_output(transform="pandas")
k.fit(train[["rang"]])
print(k.transform(live[["rang"]]).astype(int).to_string(index=False))

s = OrdinalEncoder(categories=[["S", "M", "L"]],
                   handle_unknown="use_encoded_value", unknown_value=-1)
print("train size:", s.fit_transform(train[["size"]]).ravel(),
      "| live:", s.transform(live[["size"]]).ravel())
```

`pd.get_dummies` report ke liye theek, model ke liye jaal:

```ml
import pandas as pd

train = pd.DataFrame({"rang": ["laal", "hara", "neela"]})
live = pd.DataFrame({"rang": ["hara", "jamuni"]})
print("train columns:", list(pd.get_dummies(train)))
print("live columns :", list(pd.get_dummies(live)))
```

**Target encoding ka dhokha.** Yahan `dukaan` 400 alag hain aur `y` se **koi rishta nahi**. Sahi AUC 0.5 hona chahiye:

```ml
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.preprocessing import TargetEncoder

rng = np.random.default_rng(0)
d = pd.DataFrame({"dukaan": rng.integers(0, 400, 2000).astype(str),
                  "y": rng.integers(0, 2, 2000)})
a, b = train_test_split(d, test_size=0.3, random_state=0)
a, b = a.copy(), b.copy()

# seedha: apna jawab bhi average mein shaamil
avg = a.groupby("dukaan").y.mean()
a["seedha"], b["seedha"] = a.dukaan.map(avg), b.dukaan.map(avg)
b["seedha"] = b.seedha.fillna(a.y.mean())

# khud cross-fitting: har hisse ka average baaki 4 hisson se
a["khud"] = np.nan
for tr, te in StratifiedKFold(5, shuffle=True, random_state=0).split(a, a.y):
    m = a.iloc[tr].groupby("dukaan").y.mean()
    a.iloc[te, a.columns.get_loc("khud")] = a.dukaan.iloc[te].map(m)
a["khud"], b["khud"] = a.khud.fillna(a.y.mean()), b.seedha

te = TargetEncoder(cv=StratifiedKFold(5, shuffle=True, random_state=0))
a["library"] = te.fit_transform(a[["dukaan"]], a.y).ravel()
b["library"] = te.transform(b[["dukaan"]]).ravel()

for c in ("seedha", "khud", "library"):
    m = LogisticRegression().fit(a[[c]], a.y)
    s = [roc_auc_score(t.y, m.predict_proba(t[[c]])[:, 1]) for t in (a, b)]
    print(f"{c:<8} train AUC {s[0]:.2f} | test AUC {s[1]:.2f}")
```

Jab category mein sach mein khabar ho, tab sab tareekon ka muqabla:

```ml
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import KFold, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import (FunctionTransformer, OneHotEncoder,
                                   OrdinalEncoder, StandardScaler,
                                   TargetEncoder)
from sklearn.feature_extraction import FeatureHasher

rng = np.random.default_rng(0)
asar = rng.normal(0, 10, 500)                      # 500 pin code
pin = np.minimum(rng.zipf(1.3, 4000), 500) - 1     # kuch bahut aam
X = pd.DataFrame({"pin": pin.astype(str)})
y = 100 + asar[pin] + rng.normal(0, 4, 4000)
a, b, ya, yb = train_test_split(X, y, random_state=0)
print("alag pin:", a.pin.nunique(), "| test mein naye:",
      (~b.pin.isin(a.pin)).sum())

ulajh = FunctionTransformer(lambda d: [[p] for p in d.pin])
unk = dict(handle_unknown="use_encoded_value", unknown_value=-1)
enc = {
    "ordinal": make_pipeline(OrdinalEncoder(**unk), StandardScaler()),
    "one-hot": OneHotEncoder(handle_unknown="ignore"),
    "hash 64": make_pipeline(ulajh, FeatureHasher(64, input_type="string")),
    "target": make_pipeline(TargetEncoder(
        cv=KFold(5, shuffle=True, random_state=0)), StandardScaler()),
}
print(f"{'average bolo':<13} galti {np.abs(yb - ya.mean()).mean():.2f}")
for naam, e in enc.items():
    m = make_pipeline(e, Ridge()).fit(a, ya)
    n = e.transform(a[:1]).shape[1]
    print(f"{naam:<13} galti {mean_absolute_error(yb, m.predict(b)):.2f}"
          f"   columns {n}")
```

### Line by line
- `handle_unknown="ignore"` ne jamuni ko sab 0 kar diya: "pata nahi kaunsa". Default `error` hota hai, jo live mein crash karega.
- `min_frequency=2` ne ek-ek baar aaye rang ko ek dabbe mein daal diya, aur naya rang bhi wahin gaya. Asli kaam mein yeh bahut achha default hai.
- `OrdinalEncoder` ko kram **khud** batao. Na batao to woh akshar ke kram se rakhega: L, M, S.
- `get_dummies` ne live mein alag columns bana diye. Model ko train wale columns chahiye. Isliye model ke liye hamesha encoder jo `fit` se yaad rakhta hai.
- Seedhe target encoding mein train AUC bahut oonchi aayi, test 0.5: poora dhokha. Ek dukaan average mein sirf 3-4 baar aayi thi, to uske average mein har row ka apna jawab bahut bhaari tha. Cross-fitting wale dono mein train ka number jhooth nahi bolta.
- `fit_transform` cross-fitting karta hai, `fit` ke baad `transform` nahi karta. Isliye train par hamesha `fit_transform`, ya bas pipeline mein daal do, woh sahi hi karega. `TargetEncoder` ka purana `random_state` ab hata rahe hain, seed ke liye `cv=` mein splitter do.
- Aakhri table: ordinal lagbhag average jaisa, kyunki pin ke number mein koi kram nahi. One-hot aur target dono sabse achhe, lagbhag barabar. Par one-hot ko 269 columns lage aur target encoding ko sirf **ek**. Hashing ne 64 mein kaam chalaya, par alag pin ek dabbe mein takra gaye, isliye galti beech ki.

Bahut zyada category ho to neural network mein **embedding** bhi hoti hai: har category ka apna chhota vector, jo training mein seekha jaata hai (Chapter 56 ka matrix factorization isi parivaar ka hai).

### Galti mat karna
ID ko category bana dena. `order_id` har row mein alag hai, uska one-hot ya target encoding sirf ratna hai. Aur sheher ki spelling theek kiye bina encode karna: `Delhi` aur `delhi ` do column ban jaate hain (Chapter 19).

### Yaad rakho
Kam value: one-hot. Kram ho: ordinal. Zyada value: target encoding cross-fitting ke saath. Naye ke liye hamesha raasta rakho.

### Practice
Q23.1 Kaunsi encoding: (a) khoon ka group, (b) padhai (10vi, 12vi, BA, MA), (c) 20,000 dukaan ID, tree model, (d) haan/na, (e) roz naye bante URL.
Q23.2 Frequency encoding khud likho: train se seekho, live ke naye sheher ko 0 do.
Q23.3 Smoothing wala target encoding: `(jod + m * poora_average) / (ginti + m)`. `m=10` ke saath 2 baar aayi aur 200 baar aayi category par dikhao.
Q23.4 One-hot mein ek column hata sakte hain (`drop="first"`). Kyun, aur kis model mein iski zaroorat hai?
Q23.5 Hashing mein 1000 naam 64 dabbon mein. Kitne dabbon mein ek se zyada naam aaye? Takraav ka model par kya asar?

## 24. Number ko badlo: dhol aur phusphusahat

### Kahani
Riya phusphusati hai, phir normal bolti hai, phir shaadi ka dhol bajta hai. Dhol ki awaaz ki taakat phusphusahat se karodon guna hai, par kaan ko itna farak nahi lagta. Kaan **guna** ko **jod** ki tarah sunta hai. Isliye awaaz decibel mein naapte hain, jo ek **log** hai. Kamai, daam aur views ke liye model ko bhi aise hi kaan chahiye.

### Matlab kya hai
- **Log transform** = bade number ko sikodna. 10, 100, 1000 ban jaate hain 1, 2, 3 (log10). Guna ka farak barabar kadam ban jaata hai.
- **log1p** = `log(1 + x)`. 0 par bhi chalta hai. Ulta: `expm1`.
- **Power transform** = data ko khud sabse achhi power se seedha karna. **Box-Cox** sirf 0 se bade number par, **Yeo-Johnson** 0 aur minus par bhi.
- **Binning** = number ko dabbon mein baantna: umar 0-12, 13-19, 20-59, 60+. **Equal width** = barabar chaudaai, **quantile** = har dabbe mein barabar log.
- **Ratio** = do number ka bhaag: karz / kamai. Aksar dono akele se zyada bolta hai.
- **Clipping** = had se bahar ko had par rok dena (Chapter 19 ka cap).

| Haalat | Kya karo |
|---|---|
| lambi daayin poonch, sab > 0 | log ya log1p |
| pata nahi kaunsa | Yeo-Johnson |
| asar seedha nahi, U jaisa | binning, ya spline |
| tree model | aksar kuch nahi: kram wahi rehta hai |
| target hi lambi poonch wala | target ka log |

### Code
```ml
import numpy as np
from scipy.stats import skew
from sklearn.preprocessing import PowerTransformer

rng = np.random.default_rng(0)
kamai = rng.lognormal(10, 1, 5000)
munafa = kamai - 20_000                    # minus bhi hai
print("log10:", np.log10([10, 100, 1000, 10000]))
print("log1p(0):", np.log1p(0), "| wapas:", np.expm1(np.log1p(99)).round())

def pt(x, m):
    p = PowerTransformer(method=m).fit(x[:, None])
    return p.transform(x[:, None]).ravel(), p.lambdas_[0]

print(f"kamai      tedhapan {skew(kamai):5.1f}")
print(f"log        tedhapan {skew(np.log(kamai)):5.1f}")
z, lam = pt(kamai, "box-cox")
print(f"Box-Cox    tedhapan {skew(z):5.1f}   lambda {lam:.2f} (0 = log)")
z, lam = pt(munafa, "yeo-johnson")
print(f"munafa {skew(munafa):.1f} -> Yeo-Johnson {skew(z):.1f}")
try:
    pt(munafa, "box-cox")
except ValueError as e:
    print("Box-Cox munafa par:", str(e)[:58])
```

**Target ka log.** Daam guna-guna mein badhte hain, to galti bhi percent mein hoti hai:

```ml
import numpy as np
from sklearn.compose import TransformedTargetRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

rng = np.random.default_rng(0)
size = rng.lognormal(7, 0.5, 2000)
daam = 50 * size ** 1.3 * rng.lognormal(0, 0.2, 2000)
a, b, ya, yb = train_test_split(size[:, None], daam, random_state=0)
la, lb = np.log(a), np.log(b)

seedha = LinearRegression().fit(a, ya).predict(b)
m = TransformedTargetRegressor(LinearRegression(), func=np.log,
                               inverse_func=np.exp).fit(la, ya)
logwala = m.predict(lb)
sasta = yb < np.quantile(yb, 0.25)
for naam, p in {"seedha": seedha, "log-log": logwala}.items():
    g = np.abs(p - yb) / yb
    print(f"{naam:<8} median galti {np.median(g):.0%}, "
          f"saste gharon par {np.median(g[sasta]):.0%}, "
          f"minus daam {int((p < 0).sum())}")
print("seekhi hui power:", m.regressor_.coef_.round(2), "(asli 1.3)")
print(f"log-log ka kul andaza / asli kul: {logwala.sum() / yb.sum():.3f}")
```

**Binning** aur **ratio:**

```ml
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import KBinsDiscretizer, SplineTransformer

umar = pd.Series([3, 15, 19, 35, 61, 80])
print(pd.cut(umar, [0, 12, 19, 59, 120],
             labels=["bachcha", "teen", "bada", "senior"]).tolist())
kamai = pd.Series([10, 12, 15, 20, 30, 400])
print("barabar chaudaai:", pd.cut(kamai, 3, labels=False).tolist())
print("barabar log     :", pd.qcut(kamai, 3, labels=False).tolist())

rng = np.random.default_rng(0)
u = rng.uniform(5, 85, 1500)[:, None]          # U shape: dono kinaare zyada
kharch = 0.05 * (u.ravel() - 40) ** 2 + rng.normal(0, 8, 1500)
for naam, t in {"seedha": None, "4 dabbe": KBinsDiscretizer(4),
                "10 dabbe": KBinsDiscretizer(10),
                "spline": SplineTransformer()}.items():
    m = make_pipeline(t, LinearRegression()) if t else LinearRegression()
    print(f"{naam:<9} R2 {cross_val_score(m, u, kharch).mean():.2f}")

d = pd.DataFrame({"karz": [5, 50, 0, 8], "kamai": [50, 500, 20, 0]})
print((d.karz / d.kamai).tolist(), "<- 0 se bhaag")
print((d.karz / d.kamai.replace(0, np.nan)).tolist(), "<- saaf khaali")
```

### Line by line
- Log ke baad tedhapan 0 ho gaya. Box-Cox ne khud `lambda` 0 ke paas chuna, yani usne bhi log hi dhoonda.
- Box-Cox munafe par ruk gaya, kyunki usme minus tha. Yeo-Johnson chal gaya, par tedhapan 3.6 se 0.7 hi hua: har shakal poori seedhi nahi hoti.
- `TransformedTargetRegressor` target ka log leta hai, model sikhata hai, aur jawab ko khud wapas rupaye mein laata hai. Haath se karoge to `exp` bhoolna aam galti hai.
- Seedha model saste gharon par zyada galat hai (18%) aur 3 gharon ka daam minus bata diya! Woh mehnge gharon ki badi galti kam karne mein laga hai. Log wale ki galti sab gharon par 14%, aur daam kabhi minus nahi.
- Aakhri line: log-log ka kul andaza asli se 1.6% kam aaya. `exp` lene par model **median** jaisa batata hai, mean nahi. Ek ghar ke liye theek, par kul bikri jodni ho to yeh kami yaad rakho (correction lagta hai, jaise **Duan smearing**).
- `cut` ne 400 ki wajah se baaki sabko dabba 0 mein daal diya. `qcut` ne barabar log rakhe.
- U shape par seedhi line bekaar, dabbe ne sambhala, 10 dabbe ne aur achha. **Spline** (judi hui chikni curves) sabse achha aur sirf kuch hi columns mein.
- 0 se bhaag ka `inf` model ko crash kara deta hai. Pehle 0 ko khaali banao, phir Chapter 18 ka ilaaj.

### Galti mat karna
Bina soche umar ko dabbon mein daalna. 19 aur 20 alag dabbe, par 20 aur 59 ek. Binning khabar **phenkti** hai. Tree model khud achhe dabbe dhoond leta hai, use kachcha number do. Binning tab jab niyam sach mein dabbe wala ho (senior discount 60 se), ya linear model mein U shape ho.

### Yaad rakho
Guna wali cheez ka log lo. Ratio mein kaam ki samajh chhupi hoti hai. Tree ko number waise hi do.

### Practice
Q24.1 Views: `[0, 3, 40, 900, 2_000_000]`. `log1p` lo aur wapas laao. `log` kyun nahi?
Q24.2 In par log loge ya nahi: (a) taapmaan Celsius, (b) population, (c) exam percent, (d) website par bitaya samay, (e) saal (2026).
Q24.3 Loan data ke 4 columns: kamai, karz, EMI, naukri ke saal. 3 ratio features banao aur ek line mein matlab likho.
Q24.4 `KBinsDiscretizer` mein 3, 10, 50, 300 dabbe karke 200 rows wale U shape data par R2 dekho. Zyada dabbe se kya hota hai?
Q24.5 `Ratio` transformer banao (sklearn jaisa) jo do column ka bhaag de, 0 ko khaali maane, aur train ke 99 percentile par clip kare.

## 25. Tareekh, text, jagah: raat ke 11 aur 1 baje

### Kahani
Aman ne poocha: raat 11 baje aur raat 1 baje mein kitna farak? Computer bola: 23 aur 1, yani 22 ghante. Aman hansa: "arre, sirf 2 ghante!" Ghadi gol hoti hai, number line seedhi. Tareekh, text aur jagah, teeno aisi cheezein hain jinhe seedha number bana do to matlab kho jaata hai.

### Matlab kya hai
**Tareekh se:**

- **Calendar features** = hafte ka din, mahina, ghanta, chhutti hai kya, tankhwah ka hafta, tyohaar mein kitne din baaki.
- **Cyclical encoding** = gol cheez ko gol hi rakho: `sin(2*pi*ghanta/24)` aur `cos(2*pi*ghanta/24)`. Dono saath, ghadi ki sui ki jagah jaise.
- **Lag** = pichhli value: kal ki bikri, 7 din pehle ki bikri.
- **Kitna samay beeta** = aakhri order se kitne din.

**Text se:**

- **Bag of words** = har shabd ek column, kitni baar aaya. Kram bhool jaate hain.
- **TF-IDF** = jo shabd is document mein zyada ho par sab mein aam na ho, uska wajan zyada. "hai" ka kam, "kharaab" ka zyada.
- Seedhe features: lambai, kitne ank, kitne `!`.

**Jagah se:**

- **Doori** = do lat/lon ke beech. Zameen gol hai, isliye **haversine** formula.

### Code
```ml
import numpy as np
import pandas as pd

d = pd.DataFrame({"kab": pd.to_datetime(
    ["2026-01-25 23:00", "2026-01-26 01:00", "2026-01-31 13:00"])})
chhutti = pd.to_datetime(["2026-01-26"])
t = d.kab.dt
d["ghanta"], d["hafte_ka_din"] = t.hour, t.day_of_week       # 0 = Monday
d["weekend"] = (t.day_of_week >= 5).astype(int)
d["chhutti"] = t.normalize().isin(chhutti).astype(int)
d["mahina_khatam"] = t.is_month_end.astype(int)
d["sin"] = np.sin(2 * np.pi * d.ghanta / 24).round(2)
d["cos"] = np.cos(2 * np.pi * d.ghanta / 24).round(2)
print(d.drop(columns="kab").to_string(index=False))

def doori(i, j):
    return round(float(np.hypot(d.sin[i] - d.sin[j], d.cos[i] - d.cos[j])), 2)
print("23 aur 1 baje:", doori(0, 1), "| 23 aur 13 baje:", doori(0, 2))
```

**Ghadi ka asar model par**, aur **lag:**

```ml
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

rng = np.random.default_rng(0)
g = np.arange(24 * 60)                                     # 60 din, har ghanta
h = g % 24
mang = 50 + 30 * np.cos(2 * np.pi * (h - 20) / 24) + rng.normal(0, 5, len(g))
X = {"ghanta seedha": h[:, None],
     "sin + cos": np.column_stack([np.sin(2 * np.pi * h / 24),
                                   np.cos(2 * np.pi * h / 24)])}
for naam, x in X.items():
    m = LinearRegression().fit(x[:1000], mang[:1000])
    print(f"{naam:<14} R2 {m.score(x[1000:], mang[1000:]):.2f}")

b = pd.DataFrame({"dukaan": ["A"] * 4 + ["B"] * 4,
                  "din": [1, 2, 3, 4] * 2,
                  "bikri": [10, 12, 11, 15, 90, 95, 92, 99]})
b = b.sort_values(["dukaan", "din"])
g = b.groupby("dukaan").bikri
b["kal"] = g.shift(1)
b["pichhle 2 ka avg"] = g.transform(lambda s: s.shift(1).rolling(2).mean())
print(b.to_string(index=False))
```

**Text:** pehle TF-IDF khud, phir library:

```ml
import math
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

docs = ["khana accha hai", "khana kharab hai", "delivery late hai hai"]
c = CountVectorizer()
print(pd.DataFrame(c.fit_transform(docs).toarray(),
                   columns=c.get_feature_names_out()).to_string())

def tfidf(shabd, doc):
    tf = doc.split().count(shabd)
    df = sum(shabd in x.split() for x in docs)
    return tf * (math.log((1 + len(docs)) / (1 + df)) + 1)

khud = {w: tfidf(w, docs[1]) for w in docs[1].split()}
lamba = math.sqrt(sum(v * v for v in khud.values()))
print("khud   :", {w: round(v / lamba, 2) for w, v in khud.items()})
v = TfidfVectorizer().fit(docs)
r = v.transform([docs[1]]).toarray()[0]
print("sklearn:", {w: round(float(r[v.vocabulary_[w]]), 2) for w in khud})
print("naya shabd:", v.transform(["paneer mast"]).nnz, "column bhare")
```

**Jagah:**

```ml
import numpy as np

def haversine(lat1, lon1, lat2, lon2):
    """do jagah ke beech km, zameen ki gol satah par"""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6371 * np.arcsin(np.sqrt(a))

print("Delhi-Mumbai:", haversine(28.61, 77.21, 19.08, 72.88).round(), "km")
dukaan = np.array([[28.63, 77.22], [28.55, 77.25], [28.70, 77.10]])
ghar = (28.61, 77.21)
d = haversine(*ghar, dukaan[:, 0], dukaan[:, 1])
print("dukaan tak:", d.round(1), "| sabse paas:", d.argmin(),
      "| 5 km mein:", (d < 5).sum())
```

### Line by line
- 23 aur 1 baje ki doori ab chhoti, 23 aur 13 ki bahut badi (ghadi mein lagbhag aamne-saamne). Ghadi wapas gol ho gayi.
- Seedha `ghanta` se linear model lagbhag kuch nahi seekha, `sin + cos` se bahut. Tree model mein `ghanta` seedha bhi aksar chal jaata hai, kyunki woh kai jagah kaat sakta hai. Mahina aur hafte ka din bhi gol hain.
- `sin` akela kaafi nahi: 3 baje aur 9 baje ka `sin` same hota hai. Dono do.
- Lag mein `groupby` zaroori hai. Iske bina dukaan B ka "kal" dukaan A ki aakhri bikri hoti. Aur `shift(1)` pehle, `rolling` baad mein, taaki aaj ka jawab feature mein na aaye.
- Bag of words mein "khana accha" aur "khana kharab" ke beech farak sirf ek column ka hai. Kram gaya, to "accha nahi" mushkil hai. `ngram_range=(1, 2)` do shabd ke jode bhi rakhta hai (Chapter 57).
- "hai" har document mein hai, isliye uska wajan sabse kam, "kharab" ka sabse zyada. Humara haath ka hisaab sklearn se mila.
- Naye shabd par 0 column bhare: vocabulary sirf train se aati hai.
- Haversine seedhi hawa wali doori hai. Sadak ki doori zyada hogi, uske liye map service chahiye. Sheher ke andar mausam, pul aur traffic bhi asar daalte hain.

### Galti mat karna
Tareekh ko `20260125` jaisa number bana dena. 31 January aur 1 February ke beech 70 ka farak dikhega. Doosri galti: **timezone**. Server UTC mein likhta hai: India ki subah 5 baje wahan pichhle din ki raat 11:30 hai. `tz_convert("Asia/Kolkata")` ke **baad** ghanta aur din nikaalo. Teesri: lag banate waqt yeh maanna ki kal ka data subah tak aa hi jaayega. Asli pipeline mein kabhi 2 din der bhi hoti hai.

### Yaad rakho
Gol cheez sin aur cos se. Lag mein pehle group, phir shift. Vocabulary sirf train se.

### Practice
Q25.1 "2026-01-25 20:00 UTC" India mein kaunsa din aur ghanta hai? Pandas se nikaalo.
Q25.2 Hafte ke din ko sin/cos banao aur dikhao ki ravivar aur somvar paas hain.
Q25.3 Review text se 5 seedhe features nikaalo (lambai, shabd, `!`, ank, BADE akshar ka hissa) bina kisi library ke.
Q25.4 Har grahak ke liye "aakhri order se kitne din" nikaalo, har order ke waqt par. Pehle order par kya likhoge?
Q25.5 10 shehron ke lat/lon do; naye point ke liye sabse paas ka sheher aur uski doori do. Lat aur lon ko seedha feature dene mein kya kami hai?

## 26. Naye feature aur chhantai: team ka selection

### Kahani
Selector ke paas 100 khilaadi hain, team mein 11 chahiye. Sabse zyada run wale 11 chune to gendbaaz ek bhi nahi. Do wicketkeeper ek jaise hain, ek kaafi hai. Aur Kabir akela average hai, par Aman ke saath uski jodi kamaal ki hai. Feature chunna bhi yahi hai: kaun kaam ka, kaun copy, aur kaunsi jodi.

### Matlab kya hai
**Naye banao:**

- **Interaction** = do feature ka milkar asar: `lambai x chaudai`, "baarish aur office ka samay".
- **Aggregate** = group ka number har row par: is dukaan ka average bill, is grahak ke 30 din ke order.

**Chhantai** (feature selection), teen tareeke:

| Tareeka | Kaise | Example |
|---|---|---|
| **Filter** | model se pehle, har feature ka number | correlation, **mutual information** |
| **Wrapper** | feature jodo-hatao, model baar-baar chalao | RFE, sequential |
| **Embedded** | model khud chhaant-ta hai | Lasso, tree ki importance |

- **Mutual information** = feature jaan kar target ki uljhan kitni kam hui. Tedha rishta bhi pakadta hai.
- **Permutation importance** = ek column ko phento, dekho number kitna gira. Zyada gira = zaroori.
- **Multicollinearity** = do ya zyada feature lagbhag ek hi baat bolte hain.
- **VIF** (Variance Inflation Factor) = ek feature ko baaki features se kitna bata sakte ho. 1 = bilkul alag. 5-10 se upar = shak.

Kyun chhaantein? Model tez, samajhna aasaan, live mein kam cheez tootti hai, aur shor kam.

### Code
```ml
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import PolynomialFeatures

rng = np.random.default_rng(0)
d = pd.DataFrame({"lambai": rng.uniform(5, 20, 500),
                  "chaudai": rng.uniform(5, 20, 500)})
rang_kharch = 12 * d.lambai * d.chaudai + rng.normal(0, 60, 500)
r2 = lambda X: cross_val_score(LinearRegression(), X, rang_kharch).mean()
print(f"alag-alag: {r2(d):.3f}")
print(f"+ guna   : {r2(d.assign(area=d.lambai * d.chaudai)):.3f}")
p = PolynomialFeatures(interaction_only=True, include_bias=False)
print("sab jodiyan:", p.fit(d).get_feature_names_out().tolist())
print("50 features ki jodiyan:", 50 * 49 // 2)

# aggregate: train se seekho, live par milao
train = pd.DataFrame({"dukaan": ["A", "A", "B"], "bill": [100, 200, 900]})
live = pd.DataFrame({"dukaan": ["B", "C"], "bill": [450, 300]})
avg = train.groupby("dukaan").bill.mean()
live["dukaan_avg"] = live.dukaan.map(avg).fillna(train.bill.mean())
live["avg_se_kitna"] = (live.bill / live.dukaan_avg).round(2)
print(live.to_string(index=False))
```

**Filter.** Correlation aur mutual information ka farak:

```ml file=team.py
import numpy as np
import pandas as pd

def team_banao(n=1500, seed=0):
    """y asal mein seedha, gol aur jodi1*jodi2 se banta hai"""
    r = np.random.default_rng(seed)
    X = pd.DataFrame({
        "seedha": r.normal(size=n), "gol": r.normal(size=n),
        "jodi1": r.normal(size=n), "jodi2": r.normal(size=n)})
    X["seedha_copy"] = X.seedha + r.normal(0, 0.1, n)
    for i in range(5):
        X[f"shor{i}"] = r.normal(size=n)
    y = (2 * X.seedha + 1.5 * X.gol ** 2 + 2 * X.jodi1 * X.jodi2
         + r.normal(0, 0.5, n))
    return X, y
```

```ml
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.feature_selection import mutual_info_regression
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split
from team import team_banao

X, y = team_banao()
a, b, ya, yb = train_test_split(X, y, random_state=0)
rf = RandomForestRegressor(200, min_samples_leaf=3, random_state=0,
                           n_jobs=2).fit(a, ya)
pi = permutation_importance(rf, b, yb, n_repeats=10, random_state=0)
t = pd.DataFrame({
    "corr": a.corrwith(ya).abs(),
    "mutual_info": mutual_info_regression(a, ya, random_state=0),
    "permutation": pi.importances_mean})
print(t.round(2).to_string())
print("test R2:", round(rf.score(b, yb), 2))
```

**Wrapper aur embedded:**

```ml
import numpy as np
from sklearn.feature_selection import RFECV, SequentialFeatureSelector
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LassoCV
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor
from team import team_banao

X, y = team_banao()
Z = StandardScaler().fit_transform(X)
l = LassoCV(cv=5, random_state=0).fit(Z, y)
print("Lasso ne rakhe  :", X.columns[np.abs(l.coef_) > 0.05].tolist())
r = RFECV(DecisionTreeRegressor(min_samples_leaf=10, random_state=0),
          min_features_to_select=2, cv=5).fit(X, y)
print("RFECV ne rakhe  :", X.columns[r.support_].tolist())
h = HistGradientBoostingRegressor(max_iter=60, random_state=0)
s = SequentialFeatureSelector(h, n_features_to_select=4, cv=3).fit(X, y)
chune = X.columns[s.get_support()].tolist()
print("Sequential, 4   :", chune)
print(f"sab 10 se R2 {cross_val_score(h, X, y).mean():.3f}, "
      f"in 4 se {cross_val_score(h, X[chune], y).mean():.3f}")
```

**Multicollinearity aur VIF:**

```ml
import numpy as np
from sklearn.linear_model import LinearRegression
from team import team_banao

X, y = team_banao()
naam = ["seedha", "seedha_copy", "gol", "shor0"]

def vif(X, c):
    baaki = X.drop(columns=c)
    return 1 / (1 - LinearRegression().fit(baaki, X[c]).score(baaki, X[c]))

print("VIF:", {c: round(vif(X[naam], c), 1) for c in naam})
rng = np.random.default_rng(0)
for cols in (["seedha", "seedha_copy"], ["seedha"]):
    w = []
    for _ in range(200):                      # bootstrap: weight kitna hilta
        i = rng.integers(0, 150, 150)
        w.append(LinearRegression().fit(X[cols].iloc[i], y.iloc[i]).coef_[0])
    print(f"{' + '.join(cols):<21} seedha ka weight {np.mean(w):.1f} "
          f"+- {np.std(w):.1f}")
```

### Line by line
- Guna wala ek column jodte hi R2 upar. Linear model khud guna nahi seekh sakta, tumhe dena padta hai. Par 50 features ki 1225 jodiyan banti hain, isliye sab mat banao, samajh se chuno.
- Dukaan C train mein nahi thi, to poora average mila. Bina `fillna` ke `NaN` aata.
- `gol` ka correlation lagbhag 0, par mutual information ne pakad liya. `jodi1` aur `jodi2` ko **dono** filter ne kam aanka, kyunki woh akele kuch nahi bolte, sirf saath mein. Permutation importance ne unhe shor (0.00) se alag dikhaya, kyunki forest ne jodi thodi seekh li thi. Filter tez hai par andha bhi.
- `seedha` aur `seedha_copy` ne importance aapas mein **baant** li. Ek ko phento to doosra bacha leta hai. Isliye "importance kam hai" matlab hamesha "bekaar" nahi.
- Lasso ne sirf seedhe rishte wale rakhe: woh linear hai, gol aur jodi use nahi dikhte. Chhantai usi tarah ke model se karo jo baad mein lagana hai.
- RFECV ne paanchon kaam ke column rakhe aur shor hata diya. Sequential ne 4 chune, copy mein se ek hi rakha, aur score 0.827 se 0.851 hua. Shor hataana faayda de sakta hai. Par yeh tareeka dheema hai: har kadam par kai model.
- `seedha` aur copy ka VIF bahut bada. Asar neeche: dono saath to `seedha` ka weight -0.6 +- 2.1, yani kabhi plus kabhi minus. Akela ho to 2.0 par tika rehta hai, jo asli number hai. **Andaza** phir bhi theek aata hai. Dikkat tab hai jab weight dekh kar kahani bolni ho ("TV ads se itna fayda").

### Galti mat karna
Poore data par feature chunna, phir cross-validation. Chapter 20 mein dekha: shor par bhi 85% aa gaya tha. Selection pipeline ke **andar** ho. (Upar wale code sirf samjhane ke liye poore data par chale.)

Aur permutation importance **test ya validation** par naapo. Train par naapoge to ratta hua shor bhi zaroori dikhega.

### Yaad rakho
Naye feature samajh se, chhantai naap kar. Copy wale feature importance baant lete hain.

### Practice
Q26.1 Delivery ke data mein do interaction aur do aggregate features socho, ek-ek line kaaran ke saath.
Q26.2 Permutation importance khud likho aur sklearn se milao.
Q26.3 `statsmodels` ke `variance_inflation_factor` se `load_wine` ke pehle 7 features ka VIF nikaalo. `standardize=False` karke dobara nikaalo. Farak kyun?
Q26.4 `SelectKBest` ko pipeline mein daal kar `k` = 1, 3, 5, 10 ka cross-validation score dekho (`team_banao` jaisa data).
Q26.5 Aadha data: 300 features, 200 rows. Pehle kya karoge? Teen kadam kram se.

## 27. Pipeline: sab ek dor mein, golgappe ki dukaan

### Kahani
Golgappe wale ke haath dekho: puri phodo, aloo bharo, pani dubao, do. Hamesha wahi kram. Ek din naya ladka aaya, usne pehle pani bhara phir phoda. Sab gir gaya. Model ka kaam bhi aisa hai: khaali bharo, encode karo, scale karo, andaza lagao. Training aur live, dono jagah bilkul wahi kram, wahi number. **Pipeline** yahi dor hai.

### Matlab kya hai
- **Pipeline** = kadam ek ke baad ek. Ek hi `fit`, ek hi `predict`.
- **ColumnTransformer** = alag column par alag kaam, phir sab jodo.
- **Custom transformer** = apna kadam, jisme `fit` (seekho) aur `transform` (lagao) ho.
- **Bina leakage** = cross-validation har baar poori pipeline ko sirf train hisse par `fit` karta hai.
- **Training-serving skew** = training mein feature ek tarah bana, live mein doosri tarah. Model wahi, jawab bekaar.
- **Feature store** = features ka common godaam: ek baar likho, training aur live dono wahin se lein. **Offline store** = poora itihaas, training ke liye. **Online store** = sirf taaza value, tez jawab ke liye.
- **Point-in-time sahi** = har purani row ko wahi feature value mile jo **us din** pata thi.

```text
           +-- number: median + flag -> scale --+
row  --->  +-- category: khaali -> one-hot -----+--> model --> andaza
           +-- dukaan: target encoding ---------+
           '----------- ek hi pipeline object, ek hi file -----------'
```

### Code
Data banaya hua hai: grahak agle mahine wapas aayega ya nahi.

```ml file=grahak.py
import numpy as np
import pandas as pd

def grahak_banao(n=4000, seed=0):
    r = np.random.default_rng(seed)
    d = pd.DataFrame({
        "umar": r.integers(18, 70, n).astype(float),
        "kharch": r.lognormal(6, 1, n).round(),
        "order": r.integers(1, 30, n),
        "sheher": r.choice(["Delhi", "Pune", "Agra", "Surat"], n,
                           p=[.5, .3, .18, .02]),
        "dukaan": r.integers(0, 80, n).astype(str)})
    asar = r.normal(0, 1, 80)
    s = (0.9 * np.log(d.kharch / d.order) - 4 + 0.8 * (d.sheher == "Pune")
         + asar[d.dukaan.astype(int)] - 0.8 * (d.umar > 60))
    y = (r.random(n) < 1 / (1 + np.exp(-s))).astype(int)
    d.loc[r.random(n) < 0.1, "umar"] = np.nan
    d.loc[r.random(n) < 0.05, "sheher"] = None
    return d, y
```

```ml file=dor.py
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import (OneHotEncoder, StandardScaler,
                                   TargetEncoder)

class NayeFeature(TransformerMixin, BaseEstimator):
    """har order ka kharch, clip ki had train se"""
    def __init__(self, had=0.99):
        self.had = had                      # sirf setting, koi hisaab nahi

    def fit(self, X, y=None):
        self.cap_ = float((X.kharch / X.order).quantile(self.had))
        return self                         # seekhi cheez ke ant mein _

    def transform(self, X):
        p = (X.kharch / X.order).clip(upper=self.cap_)
        return X.assign(per_order=np.log1p(p), kharch=np.log1p(X.kharch))

def dor_banao(model=None):
    number = make_pipeline(SimpleImputer(strategy="median",
                                         add_indicator=True),
                           StandardScaler())
    category = make_pipeline(
        SimpleImputer(strategy="constant", fill_value="pata nahi"),
        OneHotEncoder(handle_unknown="infrequent_if_exist",
                      min_frequency=100, sparse_output=False))
    target = TargetEncoder(cv=StratifiedKFold(5, shuffle=True,
                                              random_state=0))
    return Pipeline([
        ("naye", NayeFeature()),
        ("columns", ColumnTransformer([
            ("num", number, ["umar", "kharch", "order", "per_order"]),
            ("cat", category, ["sheher"]),
            ("dukaan", target, ["dukaan"]),
        ], verbose_feature_names_out=False).set_output(transform="pandas")),
        ("model", model or LogisticRegression()),
    ])
```

```ml
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import cross_val_score, train_test_split
from dor import dor_banao
from grahak import grahak_banao

X, y = grahak_banao()
a, b, ya, yb = train_test_split(X, y, test_size=0.2, stratify=y,
                                random_state=0)
for naam, m in {"bewakoof": DummyClassifier(), "dor": dor_banao()}.items():
    s = cross_val_score(m, a, ya, cv=5, scoring="roc_auc")
    print(f"{naam:<9} CV AUC {s.mean():.3f} +- {s.std():.3f}")
dor = dor_banao().fit(a, ya)
print("model ko itne columns mile:", dor[:-1].transform(b[:1]).shape[1])
print(dor[:-1].transform(b[:2]).round(2).T.to_string(header=False))
```

**Setting badalna, save karna, live chalana:**

```ml
import joblib
import pandas as pd
from sklearn.model_selection import GridSearchCV, train_test_split
from dor import dor_banao
from grahak import grahak_banao

X, y = grahak_banao()
a, b, ya, yb = train_test_split(X, y, test_size=0.2, stratify=y,
                                random_state=0)
g = GridSearchCV(dor_banao(), {
    "naye__had": [0.9, 0.99],
    "columns__dukaan__smooth": ["auto", 50]}, scoring="roc_auc").fit(a, ya)
print("achhi setting:", g.best_params_)
print("test (ek baar):", round(g.score(b, yb), 3))

joblib.dump(g.best_estimator_, "dor.joblib")
live = joblib.load("dor.joblib")                   # doosra program, server
naya = pd.DataFrame([{"umar": None, "kharch": 900, "order": 3,
                      "sheher": "Nagpur", "dukaan": "9999"}])
naya["umar"] = naya.umar.astype(float)
print("khaali umar, naya sheher, nayi dukaan:",
      live.predict_proba(naya)[0, 1].round(2))
```

**Training-serving skew** pakadna, aur **point-in-time** join:

```ml
import numpy as np
import pandas as pd

kharch = pd.Series([100.0, 900, 0])
training = np.log1p(kharch)                  # Python team ne likha
server = np.log10(kharch + 1)                # server team ne "log" samjha
print("skew:", (~np.isclose(training, server)).sum(), "/ 3 row alag")

orders = pd.DataFrame({"grahak": [7, 7], "din": pd.to_datetime(
    ["2026-03-10", "2026-03-20"]), "wapas_aaya": [1, 0]})
feature = pd.DataFrame({"grahak": [7, 7, 7], "din": pd.to_datetime(
    ["2026-03-01", "2026-03-15", "2026-03-25"]), "kul_order": [2, 5, 9]})
galat = orders.assign(kul_order=feature.kul_order.iloc[-1])
sahi = pd.merge_asof(orders.sort_values("din"), feature.sort_values("din"),
                     on="din", by="grahak")
print("aaj ki value (galat):", galat.kul_order.tolist())
print("us din ki value     :", sahi.kul_order.tolist())
```

### Line by line
- `NayeFeature` ke `__init__` mein sirf setting rakhi, hisaab `fit` mein. sklearn copy banate waqt isi par bharosa karta hai. Seekhi cheez ke naam ke ant mein `_`.
- `set_output(transform="pandas")` se beech ka nateeja naam wale columns mein milta hai. Isse jaanchna aasaan.
- `per_order` ratio humne samajh se banaya, uska clip train se seekha.
- `add_indicator=True` se `missingindicator_umar` column aaya. Surat 100 se kam baar aaya, isliye `infrequent` column mein gaya. Naya sheher bhi wahin jaayega.
- Baseline AUC 0.5 tha, dor kaafi upar. `cross_val_score` ne har chakkar mein imputer, encoder, sab sirf train hisse se seekhe. Tumhe leakage ke liye kuch alag nahi karna pada.
- `naye__had` = "naye" kadam ki `had` setting. `__` se andar tak jaate hain. Preprocessing ki setting bhi model ki tarah tune ho sakti hai.
- Poori dor ek file mein gayi. Live mein khaali umar, naya sheher, nayi dukaan sab aaye aur crash nahi hua. (joblib file sirf bharose wali jagah se kholo, Chapter 67.) File load karne wale program ke paas `dor.py` bhi hona chahiye.
- Skew: `log1p` aur `log10` dono "log" hain, par teen mein se do row alag. Isliye feature ka code **ek hi jagah** likho. Test: 100 asli live rows lo, dono raaste se feature banao, milao.
- `merge_asof` har order ko us din tak ki aakhri value deta hai: 2 aur 5. "Aaj ki value" 9 dono par lagana bhavishya dekhna hai. Feature store ka sabse bada kaam yahi hai. Chhoti team ko store nahi chahiye: ek common Python module aur `merge_asof` bahut door le jaata hai.

### Galti mat karna
Notebook mein safai, `.py` mein model, aur live server mein safai dobara haath se likhi hui. Teen jagah, teen farak. Aur `ColumnTransformer` mein ek chupi baat: jin columns ka naam nahi liya woh **gir** jaate hain (`remainder="drop"`). Naya column joda par list mein likhna bhool gaye to koi error nahi. Isliye `get_feature_names_out()` ya upar ki tarah columns chhaap kar dekho.

### Yaad rakho
Safai se model tak ek hi object. Jo train mein chala, wahi file live mein.

### Practice
Q27.1 Is dor ka kram galat hai, theek karo: `StandardScaler -> SimpleImputer -> OneHotEncoder` sab columns par.
Q27.2 `FunctionTransformer` se ek kadam banao jo `kharch / order` jode, bina class likhe. Class kab zaroori hai?
Q27.3 `dor_banao` mein `HistGradientBoostingClassifier` lagao. Kaunse kadam ab zaroori nahi rahe?
Q27.4 pytest likho jo jaanche ki (a) `transform` row ginti nahi badalta, (b) khaali aur nayi category par crash nahi, (c) ek row akele aur 100 ke saath, dono mein andaza same.
Q27.5 Live mein AUC training se bahut kam hai. Skew dhoondne ke 4 kadam likho.

## Revision Test 5

R5.1 Kaunse models ko scaling chahiye aur kyun? Teen ke naam, teen jinhe nahi chahiye.
R5.2 5,000 value wali category hai. One-hot, ordinal, target, hashing: har ek ka ek fayda, ek khatra.
R5.3 Target encoding mein cross-fitting kya bachaata hai? Chhote example se.
R5.4 Function `gol(x, ghera)` likho jo sin aur cos de. Mahina 12 aur 1 paas hain, dikhao.
R5.5 Model A mein `kamai` ka importance 0.02, `kamai` ki copy ka 0.03. Boss bola dono hata do. Kya bologe?
R5.6 `fit`, `transform`, `fit_transform`: train, validation, live, kahan kaunsa?
R5.7 Har grahak ka "kul order" feature aaj ke database se nikaal kar pichhle saal ke label ke saath joda. Galti kya hai?
R5.8 Ek `kab` (datetime) column se 6 features likho jo delivery ke samay ka andaza lagane mein kaam aayein.

## Project 5: Delivery ka Samay, Feature Pipeline

**Goal:** Khane ki delivery mein kitne minute lagenge, yeh batao. Asli kaam model nahi, **features** hain: har feature group ka fayda alag naapo aur baseline se milao. Data banaya hua hai.

**Kaise dikhega:**

```text
train ... | validation ... | test ... (samay se baanta)
bewakoof (median)            galti ... min
kachche columns              galti ...
+ doori                      galti ...
+ samay                      galti ...
+ dukaan                     galti ...
+ note ka text               galti ...
Chuna: ...
Test (ek baar): galti ... | 10 minute ke andar ...%
```

**Niyam:**

- Data maker yeh hai:

```ml norun
import numpy as np
import pandas as pd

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
```

- Ek column leak hai. Use dhoondo, hatao, aur report mein likho kyun.
- Samay se baanto: pehle 60% train, agle 20% validation, aakhri 20% test. Test ek hi baar.
- Har feature group ek pipeline kadam ho. Kuch bhi poore data par `fit` na ho.
- Kam se kam do model: `Ridge` aur `HistGradientBoostingRegressor`.

**Steps:**

1. EDA ke 7 sawaal train par (Chapter 17).
2. Transformer banao: doori (haversine), samay (sin/cos, weekend), note (lift hai kya).
3. Groups ek-ek karke jodo, har baar validation par **MAE** (average kitne minute galat).
4. Sabse achha chuno, test par ek baar.
5. Permutation importance se batao model kis par tika hai.

**Extra challenge:** `doori x bheed` wali interaction Ridge ko do. Kya Ridge ab HistGradientBoosting ke barabar aata hai?
