# Part 10: Khaas problems

## 54. Time series 1: samajhna, lassi wale ki copy

### Kahani
Lassi wale Pappu ji roz raat ko copy mein likhte hain: aaj kitne glass bike. Do saal ki copy dekh kar Riya ko teen cheez dikhi. Dukaan dheere-dheere badh rahi hai. Har Sunday ko bheed hoti hai. Aur kuch din bas aise hi upar-neeche ho jaate hain. In teeno ko alag-alag pehchaan lo, to aage ka andaza aasaan ho jaata hai.

### Matlab kya hai
- **Time series** = samay ke kram mein likhe number. Kram hi jaankari hai: rows ko shuffle kiya to baat khatam.
- **Trend** = lambi disha. Badh raha hai, ghat raha hai, ya ruka hai.
- **Season** (seasonality) = tay samay par lautne wala pattern. Har hafte, har saal.
- **Noise** = jo bacha, jiska koi niyam nahi mila.
- **Lag** = pichhli value. Lag 1 = kal, lag 7 = pichhle hafte ka yahi din.
- **Autocorrelation (ACF)** = series ka apni hi purani copy se correlation. Lag 7 par bada ho to hafte wala pattern hai.
- **Stationarity** = average, phailaav aur lag ka rishta samay ke saath na badle. Trend wali series stationary nahi hoti.
- **Differencing** = aaj minus kal. Isse trend aksar hat jaata hai. Aaj minus 7 din pehle se hafte wala pattern hatta hai.
- **Naive baseline** = "kal bhi aaj jaisa". **Seasonal naive** = "is Sunday bhi pichhle Sunday jaisa".

| Jodne ka tareeka | Kab |
|---|---|
| **Additive**: trend + season + noise | Sunday ko hamesha lagbhag 30 glass zyada |
| **Multiplicative**: trend x season x noise | Sunday ko hamesha lagbhag 30% zyada. Log lo to yeh additive ban jaata hai |

### Code
Data banaya hua hai, isliye humein asli niyam pata hai. Is file ko chapter ke saare block use karenge:

```ml file=lassi.py
import numpy as np
import pandas as pd

def copy_kholo(din=730, seed=0):
    rng = np.random.default_rng(seed)
    t = np.arange(din)
    hafta = np.array([-10, -8, -5, 0, 5, 12, 30])   # Mon ... Sun
    dates = pd.date_range("2024-01-01", periods=din)     # Monday
    y = 100 + 0.08 * t + hafta[t % 7] + rng.normal(0, 6, din)
    return pd.Series(y.round(), index=dates, name="glass")
```

Teeno hisse haath se alag karo:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from lassi import copy_kholo

y = copy_kholo()
trend = y.rolling(7, center=True).mean()       # 7 din = poora hafta
bacha = y - trend
season = bacha.groupby(bacha.index.day_of_week).mean()
season -= season.mean()                        # jod zero rakho
noise = bacha - y.index.day_of_week.map(season)

print("season (Mon..Sun):", season.round(1).tolist())
print("trend: roz", round((trend.iloc[-4] - trend.iloc[3]) / 723, 3))
print("noise ka std:", round(noise.std(), 1))

fig, ax = plt.subplots(3, 1, figsize=(6.5, 4.6), sharex=True)
y.iloc[:120].plot(ax=ax[0], title="asli (pehle 120 din)", lw=1)
trend.iloc[:120].plot(ax=ax[1], title="trend", lw=1)
y.index[:120].day_of_week.map(season).to_series(y.index[:120]).plot(
    ax=ax[2], title="season", lw=1)
fig.tight_layout()
```

Library se wahi kaam, aur autocorrelation:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from lassi import copy_kholo
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.stattools import acf

y = copy_kholo()
s = seasonal_decompose(y, period=7).seasonal[:7]
print("statsmodels season:", s.round(1).tolist())

def mera_acf(x, lag):
    d = np.asarray(x) - np.mean(x)
    return (d[lag:] * d[:-lag]).sum() / (d * d).sum()

farak = y.diff().dropna()                      # aaj - kal
print("lag    asli  statsmodels  aaj-kal")
for lag in (1, 2, 3, 7, 14):
    print(f"{lag:>3}{mera_acf(y, lag):>8.2f}{acf(y, nlags=14)[lag]:>11.2f}"
          f"{mera_acf(farak, lag):>12.2f}")

plt.figure(figsize=(6, 2.6))
plt.bar(range(1, 22), [mera_acf(farak, k) for k in range(1, 22)])
plt.xticks([7, 14, 21]); plt.axhline(0, color="gray", lw=0.8)
plt.xlabel("lag (din)"); plt.ylabel("ACF, aaj - kal")
```

Kya series stationary hai? Aur sabse sasta andaza kitna chookta hai?

```ml
import numpy as np
from lassi import copy_kholo
import warnings
from statsmodels.tsa.stattools import adfuller, kpss
warnings.filterwarnings("ignore")          # KPSS: table ki had

y = copy_kholo()
for naam, s in (("asli", y), ("aaj - pichhla hafta", y.diff(7).dropna())):
    adf = adfuller(s, result_object=True).pvalue
    k = kpss(s, regression="c", nlags="auto")[1]
    print(f"{naam:<20} ADF p={adf:.3f}  KPSS p={k:.3f}")

te = y.index[-56:]                             # aakhri 8 hafte
for naam, p in (("poore data ka average", y[:-56].mean()),
                ("naive: kal jaisa", y.shift(1)[te]),
                ("pichhle hafte jaisa", y.shift(7)[te])):
    print(f"{naam:<24} MAE {abs(y[te] - p).mean():.1f}")
```

### Line by line
- 7 din ka average hafte ka pattern mita deta hai, kyunki har khidki mein ek-ek Monday se Sunday hota hai. Jo bacha woh trend. Humne trend 0.08 roz daala tha, mila 0.079.
- `center=True` sirf **samajhne** ke liye theek hai: isme aane wale 3 din bhi jude hain. Andaza lagane wale feature mein yeh chori hai.
- Season mein Sunday +26.7 aur Monday -14.2. Yeh "average din se kitna alag" hai. statsmodels ka jawab bilkul same.
- ACF: asli series mein lag 1, 2, 3 sab bade hain, kyunki trend hai. Kal ka farak lene par lag 7 (0.81) aur 14 (0.78) akele khade dikhte hain. Yahi hafte wala pattern hai.
- **ADF** test maan kar chalta hai ki series stationary **nahi** hai. Chhota p = stationary maan sakte ho. **KPSS** ulta hai: chhota p = stationary nahi. Asli series par dono bole "nahi", pichhle hafte se farak lene par dono bole "theek". (KPSS ki table 0.01 se 0.1 tak hi hai, isliye wahi kinare dikhe.)
- Sabse seekhne wali baat aakhri mein: poore data ka average 29.6 chooka, "pichhle hafte jaisa" sirf 5.8. Data mein shor 6 ka hai aur do din ke shor ka farak bhi judta hai, to koi bada model bhi yahan zyada kamaal nahi karega.

### Galti mat karna
Chhutti, tyohaar aur dukaan band wale din ko chupchaap series mein mat chhodo. Ek Diwali ka din season ko bhi bigaad deta hai aur trend ko bhi. Aise din ka alag column banao (`tyohaar = 1`). Aur gayab tareekh dhoondo: `y.asfreq("D")` lagao to jo din likha hi nahi gaya, woh `NaN` ban kar dikh jayega. Bina iske lag 7 galat din ko uthayega.

### Yaad rakho
Pehle graph, phir trend, season aur noise. Koi bhi bada model tab tak mat banao jab tak seasonal naive ka number na likh lo.

### Practice
Q54.1 In mein trend, season ya dono batao: (a) ghar ki bijli ka bill 5 saal ka, (b) bachche ki lambai, (c) metro mein har ghante ki bheed.
Q54.2 `copy_kholo` mein Sunday ka asar 30 se 0 kar do (naya data khud banao). Lag 7 ka ACF kitna bacha?
Q54.3 Series ko shuffle karke lag 1 aur lag 7 ka ACF nikaalo. Kya hua aur kyun?
Q54.4 5 din gayab wali ek series par `asfreq` chala kar gayab tareekhein nikaalo.
Q54.5 Sunday ko hamesha 30% zyada bikta hai, aur dukaan dugni ho gayi. Additive ya multiplicative? Data ke saath kya karoge?

## 55. Time series 2: aage ka andaza, bina bhavishya jhaanke

### Kahani
Ab Pappu ji ko kal ka doodh mangwana hai. Zyada mangwaya to phat jayega, kam mangwaya to grahak laut jaayenge. Aman ne ek model banaya jo purane data par kamaal tha. Pakda gaya: usne kal ka average nikaalte waqt kal ko bhi jod liya tha. Time series mein sabse badi chori yahi hai, bhavishya mein jhaankna.

### Matlab kya hai
- **Forecast** = aage ka andaza. **Horizon** = kitna aage: 1 din, 7 din.
- **Moving average** = pichhle k din ka average hi agla andaza.
- **Exponential smoothing** = `level = alpha * aaj + (1 - alpha) * purana level`. Naye din ka vazan zyada. **Holt-Winters** isme trend aur season bhi jodta hai.
- **ARIMA(p, d, q)** = **AR**: pichhle p din se. **I**: d baar differencing. **MA**: pichhli q galtiyon se. **SARIMA** mein yahi teeno season ke liye bhi: `(P, D, Q, 7)`.
- **Lag wala ML** = har din ek row, features: kal, 7 din pehle, 7 din ka average, din ka naam. Phir koi bhi regression model.
- **Backtesting** = guzre hue samay mein khade hokar baar-baar andaza lagao aur sach se milao. Train hamesha test se pehle ka.
- **MASE** = model ka MAE, bhaag train par seasonal naive ka MAE. 1 se kam = us sasti trick se behtar. Unit nahi hai, isliye lassi aur samosa dono ki tulna ho sakti hai.

| Tareeka | Kab uthao |
|---|---|
| Seasonal naive | hamesha, baseline |
| Holt-Winters / SARIMA | ek ya kuch series, saaf season |
| Lag wala boosting | sainkdon series, offer, mausam jaise features |
| Bade foundation / deep models | hazaron series, aur team ke paas samay |

### Code
Wahi lassi wali copy, par ab trend beech mein mudta hai, taaki kaam thoda asli lage (data banaya hua):

```ml file=lassi.py
import numpy as np
import pandas as pd

def copy_kholo(din=730, seed=1):
    rng = np.random.default_rng(seed)
    t = np.arange(din)
    hafta = np.array([-10, -8, -5, 0, 5, 12, 30])
    trend = 100 + 25 * np.sin(t / 110)         # garmi mein upar
    offer = rng.random(din) < 0.1              # 10% din offer
    y = trend + hafta[t % 7] + 25 * offer + rng.normal(0, 6, din)
    dates = pd.date_range("2024-01-01", periods=din)
    return pd.DataFrame({"glass": y.round(), "offer": offer.astype(int)},
                        index=dates)
```

Exponential smoothing haath se, phir statsmodels se:

```ml
from lassi import copy_kholo
from statsmodels.tsa.holtwinters import (ExponentialSmoothing,
                                         SimpleExpSmoothing)

y = copy_kholo().glass

def smoothing(y, alpha):
    level = y[0]
    for v in y[1:]:
        level = alpha * v + (1 - alpha) * level
    return level                               # agle din ka andaza

for a in (0.1, 0.5, 1.0):
    lib = SimpleExpSmoothing(y, initialization_method="known",
                             initial_level=y.iloc[0])
    lib = lib.fit(smoothing_level=a, optimized=False).forecast(1).iloc[0]
    print(f"alpha {a}: haath se {smoothing(y.to_numpy(), a):.2f}"
          f"  statsmodels {lib:.2f}")

hw = ExponentialSmoothing(y, trend="add", seasonal="add",
                          seasonal_periods=7).fit()
print("Holt-Winters agla hafta:", hw.forecast(7).round().tolist())
```

Backtest: 8 hafte, har hafte model dobara sikhao aur agle 7 din bolo. Teen tarah ke model:

```ml
import warnings
import numpy as np
import pandas as pd
from lassi import copy_kholo
from sklearn.ensemble import HistGradientBoostingRegressor
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX
warnings.filterwarnings("ignore")

d = copy_kholo()

def seasonal_naive(tr, te):
    return tr.glass.to_numpy()[-7:]

def moving_avg(tr, te):
    return np.full(7, tr.glass[-7:].mean())

def holt_winters(tr, te):
    return ExponentialSmoothing(tr.glass, trend="add", damped_trend=True,
        seasonal="add", seasonal_periods=7).fit().forecast(7).to_numpy()

def sarima(tr, te):
    tr = tr[-365:]                             # tezi ke liye 1 saal
    m = SARIMAX(tr.glass, exog=tr[["offer"]], order=(1, 0, 1),
                seasonal_order=(0, 1, 1, 7)).fit(disp=False)
    return m.forecast(7, exog=te[["offer"]]).to_numpy()

def features(d):                               # sab kam se kam 7 din purane
    f = pd.DataFrame({"offer": d.offer, "din": d.index.day_of_week})
    f["lag7"], f["lag14"] = d.glass.shift(7), d.glass.shift(14)
    f["avg28"] = d.glass.shift(7).rolling(28).mean()
    return f

def lag_ml(tr, te):
    poora = pd.concat([tr, te.assign(glass=np.nan)])   # sach chhupa kar
    F = features(poora)
    m = HistGradientBoostingRegressor(max_iter=80, random_state=0)
    m.fit(F.loc[tr.index][35:], tr.glass[35:])
    return m.predict(F.loc[te.index])

models = [moving_avg, seasonal_naive, holt_winters, sarima, lag_ml]
galti = {m.__name__: [] for m in models}
for h in range(8, 0, -1):
    kaat = len(d) - 7 * h
    tr, te = d[:kaat], d[kaat:kaat + 7]
    for m in models:
        galti[m.__name__].append(abs(te.glass.to_numpy() - m(tr, te)))

naap = abs(d.glass - d.glass.shift(7))[:-56].mean()
print("naam             MAE   MASE  sabse kharab hafta")
for naam, g in galti.items():
    g = np.array(g)
    print(f"{naam:<15}{g.mean():>5.1f}{g.mean() / naap:>7.2f}"
          f"{g.mean(1).max():>12.1f}")
```

Leakage dekho. Same model, bas `shift` bhool gaye:

```ml
from lassi import copy_kholo
import pandas as pd
from sklearn.linear_model import LinearRegression

d = copy_kholo()
def jaanch(avg):
    X = pd.DataFrame({"avg": avg, "lag7": d.glass.shift(7)})[7:]
    y = d.glass[7:]
    m = LinearRegression().fit(X[:-56], y[:-56])
    return abs(y[-56:] - m.predict(X[-56:])).mean()

print("galat, aaj bhi average mein:",
      round(jaanch(d.glass.rolling(3).mean()), 1))
print("sahi, kal tak ka average   :",
      round(jaanch(d.glass.shift(1).rolling(3).mean()), 1))
```

### Line by line
- Smoothing ka poora raaz ek line hai. alpha 1.0 par andaza bas aakhri din ki value (109) hai, yaani naive. Chhota alpha = lambi yaad.
- `lag_ml` mein test wale 7 din ke `glass` ko `NaN` kar diya, tab features banaye. Galti se jhaankna mumkin hi nahi raha.
- Har feature kam se kam 7 din purana hai, kyunki hum 7 din aage tak bol rahe hain.
- Seasonal naive ka MASE khud 1.11 hai. Naap train ke average se bana hai, aur yeh 8 hafte us se thode mushkil nikle.
- SARIMA sabse aage (0.61). Usko sahi dhaancha mila: hafte ka pattern aur offer, aur data bhi waise hi bana tha. Lag wala ML (0.73) ek hi series par peeche hai, par sainkdon dukaan ho to ek hi model sabse seekh sakta hai.
- Holt-Winters ko offer ka pata hi nahi, isliye uska sabse kharab hafta 15.6 hai aur SARIMA ka 8.1. Average ke saath sabse kharab hafta bhi dekho.
- Leakage wala model 9.1 dikhata hai, imaandaar wala 10.3. Farak chhota lagta hai, isiliye pakda nahi jaata. Live hote hi 9.1 gayab ho jayega, kyunki aaj ka number aaj subah nahi hota.

### Galti mat karna
`train_test_split` (jo shuffle karta hai) time series par mat lagao. `TimeSeriesSplit` lo ya upar jaisa loop likho. Aur har feature ke liye ek sawaal poochho: **"andaza lagate waqt mere paas yeh number hoga?"** Kal ka mausam nahi hoga, sirf uska forecast hoga. 7 din aage bolna hai to lag 1 kaam nahi aayega, kyunki 6 din baad wale din ka "kal" abhi aaya hi nahi.

### Yaad rakho
Seasonal naive se shuru, backtest se faisla, MASE 1 se neeche. Feature sirf wahi jo us waqt sach mein haath mein ho.

### Practice
Q55.1 Smoothing haath se: values 10, 20, 30, alpha 0.5, shuru ka level 10. Agla andaza?
Q55.2 alpha 1 ka matlab kaunsa purana dost hai?
Q55.3 `mase(asli, andaza, train, m)` likho. Train `[10, 20, 12, 22]`, m = 2, asli `[14, 24]`, andaza `[13, 25]`.
Q55.4 `TimeSeriesSplit(n_splits=3)` ko 12 rows par chala kar dikhao ki train hamesha test se pehle hai.
Q55.5 Doodh kam mangwane ka nuksaan zyada mangwane se 3 guna hai. Kaunsa quantile bologe, aur kyun?

## 56. Recommendation: tumhe yeh bhi pasand aayega

### Kahani
Mohalle ki library mein Sharma aunty kitaab batati hain. Naya bachcha aaye to sabse mashhoor kitaab pakda deti hain. Aman ko bhoot wali kahani pasand hai, to ek aur bhoot wali. Aur Riya ke liye yaad karti hain: "Meena ki pasand bilkul tumhare jaisi hai, usne yeh padhi thi". App bhi yahi teen tarkeeb lagata hai.

### Matlab kya hai

| Tareeka | Soch | Kamzori |
|---|---|---|
| **Popularity** | sabko sabse mashhoor | sabko same |
| **Content-based** | cheez ke gun dekho: genre, author | hamesha ek jaisa |
| **Collaborative filtering** | milte-julte logon ki pasand | naye par fail |
| **Matrix factorization** | har user aur item ka chhota vector, dot product = pasand | naye par fail |
| **Two-tower** | ek chhota network user ke features se vector banaye, doosra item ke features se | data aur mehnat |

- **Explicit feedback** = user ne khud number diya, 4 star. **Implicit feedback** = click, dekha, kharida. Yahan "nahi dekha" ka matlab "napasand" **nahi** hota, shayad dikha hi nahi.
- **Cold start** = naya user ya naya item, jiska koi itihaas nahi. Ilaaj: popularity, features, ya 3 pasand poochh lo.
- **Precision@k** = dikhayi k cheezon mein se kitni sach mein pasand aayi. **Recall@k** = pasand ki cheezon mein se kitni k mein aa gayi. **NDCG** = upar wali jagah ka vazan zyada.
- **Retrieval + ranking** = lakhon mein se pehle 200 jaldi chuno, phir bade model se unhe sajao.

### Code
Chhoti si library, data haath se likha hua. Content aur collaborative saath mein:

```ml
import numpy as np

kitaab = ["Bhoot Haveli", "Bhoot Raat", "Cricket King", "Cricket Kid",
          "Space Trip"]
gun = np.array([[1, 0, 0], [1, 0, 0], [0, 1, 0], [0, 1, 0], [0, 0, 1]])
# rows = log, columns = kitaab, 0 = padhi nahi
R = np.array([[5, 0, 1, 0, 4],                 # Aman
              [4, 5, 1, 1, 5],                 # Meena
              [1, 1, 5, 4, 1],                 # Chhotu
              [1, 0, 4, 5, 0]])                # Golu

def cos(a, b):
    n = np.linalg.norm(a) * np.linalg.norm(b)
    return a @ b / n if n else 0.0

aman = R[0]
print("popularity (naye bachche ko):", kitaab[(R > 0).sum(0).argmax()])

pasand = (aman - aman[aman > 0].mean()) * (aman > 0) @ gun
content = gun @ pasand
content[aman > 0] = -np.inf                    # padhi hui hatao
print("content (Aman)      :", kitaab[content.argmax()])

M = np.where(R > 0, R - np.array([r[r > 0].mean() for r in R])[:, None], 0)
sim = np.array([cos(M[0], m) for m in M])
print("kaun Aman jaisa      :", dict(zip(["Meena", "Chhotu", "Golu"],
                                   sim[1:].round(2).tolist())))
score = sim[1:] @ M[1:]
score[aman > 0] = -np.inf
print("collaborative (Aman):", kitaab[score.argmax()])
```

Ab matrix factorization zero se. 300 log, 80 kitaab, banaya hua data. Test: jo rating chhupayi, use kitna sahi bolte hain, aur top 5 mein kitni pasand ki nikli:

```ml file=rating.py
import numpy as np

def banao(seed=0, U=300, I=80):
    rng = np.random.default_rng(seed)
    log, item = rng.normal(size=(U, 3)), rng.normal(size=(I, 3))
    mashhoor = rng.normal(0, 0.5, I)
    sach = 3 + mashhoor + 0.6 * log @ item.T + rng.normal(0, 0.4, (U, I))
    sach = sach.clip(1, 5)
    dekha = rng.random((U, I)) < 0.25
    u, i = np.nonzero(dekha)
    test = rng.random(len(u)) < 0.25
    return u, i, sach[u, i], test
```

```ml
import numpy as np
from rating import banao

u, i, r, test = banao()
tr = ~test
U, I, K = u.max() + 1, i.max() + 1, 3
rng = np.random.default_rng(0)

mu = r[tr].mean()
P, Q = rng.normal(0, 0.1, (U, K)), rng.normal(0, 0.1, (I, K))
bu, bi = np.zeros(U), np.zeros(I)

def andaza(u, i):
    return mu + bu[u] + bi[i] + (P[u] * Q[i]).sum(-1)

rmse = lambda m: np.sqrt(((r[m] - andaza(u[m], i[m])) ** 2).mean())
kram, lr, lam = np.flatnonzero(tr), 0.03, 0.05
print(f"shuru       test RMSE {rmse(test):.2f}")
for epoch in range(1, 31):
    rng.shuffle(kram)
    for j in kram:                             # ek rating, ek kadam
        a, b = u[j], i[j]
        e = r[j] - andaza(a, b)
        bu[a] += lr * (e - lam * bu[a])
        bi[b] += lr * (e - lam * bi[b])
        P[a], Q[b] = (P[a] + lr * (e * Q[b] - lam * P[a]),
                      Q[b] + lr * (e * P[a] - lam * Q[b]))
    if epoch in (1, 5, 15, 30):
        print(f"epoch {epoch:>2}: train {rmse(tr):.2f}  test {rmse(test):.2f}")

def precision_at(k, score):
    hisse = []
    for a in range(U):
        j = np.flatnonzero(test & (u == a))
        if len(j) >= k + 2:
            top = j[np.argsort(-score(a, i[j]))[:k]]
            hisse.append((r[top] >= 3.5).mean())
    return np.mean(hisse), len(hisse)

avg = np.array([r[tr & (i == b)].mean() for b in range(I)])
print("precision@3 popularity: %.2f (%d log)"
      % precision_at(3, lambda a, b: avg[b]))
print("precision@3 MF        : %.2f (%d log)" % precision_at(3, andaza))
```

Implicit feedback aur two-tower ki soch, PyTorch mein. "Kharida" 1 hai, aur "nahi kharida" mein se kuch namoone 0 maan liye (**negative sampling**):

```ml
import numpy as np
import torch
from torch import nn

torch.manual_seed(0); rng = np.random.default_rng(0)
umar = rng.integers(0, 3, 400)                 # 0 bachcha 1 yuva 2 bada
genre = rng.integers(0, 3, 60)                 # item ka genre
chance = np.where(umar[:, None] == genre[None], 0.25, 0.02)
kharida = rng.random((400, 60)) < chance

class Tower(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Embedding(3, 8), nn.Linear(8, 4))
    def forward(self, x):
        return nn.functional.normalize(self.net(x), dim=-1)

user_t, item_t = Tower(), Tower()
opt = torch.optim.Adam([*user_t.parameters(), *item_t.parameters()], 0.02)
U, I = torch.tensor(umar), torch.tensor(genre)
haan = torch.tensor(np.argwhere(kharida))
for _ in range(150):
    na = torch.stack([torch.randint(400, (len(haan),)),
                      torch.randint(60, (len(haan),))], 1)
    jodi = torch.cat([haan, na])
    y = torch.cat([torch.ones(len(haan)), torch.zeros(len(na))])
    s = 5 * (user_t(U[jodi[:, 0]]) * item_t(I[jodi[:, 1]])).sum(-1)
    loss = nn.functional.binary_cross_entropy_with_logits(s, y)
    opt.zero_grad(); loss.backward(); opt.step()

with torch.no_grad():                          # bilkul naya user, umar se
    naye = user_t(torch.tensor([0, 1, 2])) @ item_t(torch.arange(3)).T
print("row = naya user ki umar, column = genre")
print(naye.numpy().round(1))
```

### Line by line
- Naye bachche ko "Bhoot Haveli": sabse zyada logon ne wahi padhi. Aman woh padh chuka hai, isliye use popularity se kuch naya nahi milta.
- Content: Aman ne bhoot wali ko average se upar diya, isliye doosri bhoot wali. Kisi aur insaan ka data laga hi nahi.
- Collaborative: Meena (0.64) Aman jaisi hai, Chhotu aur Golu ulte. Har insaan ke number mein se uska apna average ghataya, kyunki koi sabko 5 deta hai, koi kanjoos hai.
- Yahan dono tareeke ek hi kitaab par pahunche. Asli duniya mein aksar alag jawab dete hain, isliye dono ko mila kar **hybrid** banate hain.
- MF ka test RMSE 1.03 se 0.51 aaya. Data mein shor hi 0.4 ka tha, to bahut aage jaane ki jagah nahi. Train 0.34 aur test 0.51: thoda overfitting, `lam` usi ki lagaam hai.
- Precision@3: sabko mashhoor cheez dikhane par 0.39, MF par 0.54. Yeh sirf un cheezon par naapa hai jinki rating test mein maujood thi.
- Two-tower ko user ka number nahi, sirf umar di. Isliye **naye** user ke liye bhi jawab hai: har umar ke liye apna genre plus, baaki minus. Live mein item ke vector pehle se bana kar rakhte hain aur sabse paas wale jaldi dhoondte hain (vector search, AI Agents book Chapter 78).

### Galti mat karna
Offline number par poora bharosa mat karo. Tumhare paas sirf unhi cheezon ka data hai jo purane system ne dikhayi thi. Jo dikhi hi nahi, uska jawab nahi pata. Isliye aakhri faisla A/B test se (Chapter 72), aur thoda **exploration** rakho: 5% jagah par nayi cheezein dikhao. Warna app ek hi tarah ki cheez dikhata rahega, log wahi click karenge, aur model aur pakka hota jayega. Ise **feedback loop** kehte hain.

### Yaad rakho
Naya aaya to popularity ya features. Itihaas hai to collaborative ya matrix factorization. Naap precision@k, faisla A/B test.

### Practice
Q56.1 Precision@5 aur recall@5: 5 dikhayi, 2 pasand aayi, pasand ki kul 4 cheezein thi.
Q56.2 Pehle code mein Golu ke liye collaborative recommendation nikaalo.
Q56.3 `ndcg(k)` likho: list `[1, 0, 1]` (1 = pasand) ka score. Best kram `[1, 1, 0]`.
Q56.4 MF mein `K` ko 1, 3 aur 10 karke test RMSE dekho (rating.py wala data). Kya dikha?
Q56.5 Naya item aaj hi app mein aaya. Collaborative kyun nahi chalega, aur pehle din tum kya karoge?

## 57. Purana NLP: LLM se pehle ke auzaar

### Kahani
Post office mein Ramu kaka chitthiyan chhaantte hain. Poori chitthi nahi padhte, bas kuch shabd dekhte hain: "bill", "shaadi", "naukri". Ek second mein sahi dabba. Har chitthi padhne ke liye professor bulana mehnga padega. Purane NLP ke tareeke Ramu kaka hain, aur bade LLM professor.

### Matlab kya hai
- **Cleaning** = chhote akshar, faaltu nishaan aur link hatana, spelling ek jaisi. Utna hi karo jitna kaam aaye: "!!!" spam ka achha ishaara hai.
- **Token** = text ka tukda, yahan ek shabd. **Stop words** = "hai", "the", "aur". Kabhi hatao, kabhi nahi: "nahi" hata diya to matlab ulta.
- **Stemming / lemmatization** = "khelna, khela, khelte" ko ek jad par lana. TF-IDF mein kabhi kaam aata hai.
- **N-gram** = n shabd saath mein. "achha nahi" ek bigram hai. **Character n-gram** = 3-5 akshar ke tukde. Hinglish mein bahut kaam ke: "accha, acha, achha" ke tukde milte hain.
- **TF-IDF** = shabd is document mein zyada, baaki mein kam, to vazan zyada (Chapter 25).
- **Word embedding** = har shabd ka vector, matlab paas to vector paas. **Word2Vec** aur **GloVe** iske mashhoor naam. Soch: shabd ko uske padosiyon se pehchano.
- **Topic modeling** = bina label ke, documents mein se vishay nikaalna. **LDA** aur **NMF**.

| Kaam | Purana tareeka behtar | LLM behtar |
|---|---|---|
| Label ho, tay categories | haan: sasta, tez, apne computer par | |
| Lakhon message roz | haan | kharcha dekho |
| Sirf 10 example, ajeeb sawaal | | haan |
| Naya text likhna, saar banana | | haan |
| Kaaran shabdon mein dikhana ho | haan, weight dikh jaate hain | |

Sach: pehle TF-IDF + logistic chalao. LLM ka number usse kitna upar hai, tab kharcha karo. Transformer aur LLM andar se AI Agents book ke Chapter 56 se 62 mein hain.

### Code
Message ka data banaya hua hai: kuch saanche, unme badalte shabd aur spelling:

```ml file=chitthi.py
import numpy as np

SAANCHE = {
 "delivery": ["order abhi tak nahi {aaya}", "delivery {kab} aayegi",
              "parcel galat ghar chala gaya", "{kitne} din se wait kar raha"],
 "payment": ["paisa {kat} gaya par order nahi hua", "refund {kab} milega",
             "upi fail hua paise wapas do", "bill mein {galat} amount"],
 "quality": ["{doodh} kharab nikla", "sabzi bilkul {taaza} nahi thi",
             "packet khula hua tha", "{doodh} achha nahi tha"],
}
BADLO = {"aaya": ["aaya", "aya", "pahucha"], "kab": ["kab", "kb", "kab tak"],
         "kitne": ["2", "3", "kitne"], "kat": ["kat", "cut", "katt"],
         "galat": ["galat", "glt", "zyada"], "doodh": ["doodh", "dudh",
         "paneer", "aam"], "taaza": ["taaza", "taza", "fresh"]}
SHURU = ["", "bhai ", "hello ", "sir ", "please dekho "]

def banao(n=600, seed=0):
    rng = np.random.default_rng(seed)
    X, y = [], []
    for _ in range(n):
        k = rng.choice(list(SAANCHE))
        s = rng.choice(SAANCHE[k])
        s = s.format(**{a: rng.choice(b) for a, b in BADLO.items()})
        if rng.random() < 0.08:                # kuch label galat
            k = rng.choice(list(SAANCHE))
        X.append(str(rng.choice(SHURU)) + s); y.append(str(k))
    return X, y
```

TF-IDF classifier, shabd aur character n-gram dono. Test mein nayi spelling bhi daali:

```ml
import re
from chitthi import banao
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

def saaf(t):
    t = re.sub(r"https?://\S+", " link ", t.lower())
    return re.sub(r"[^a-z0-9 ]+", " ", t)

print("tokens :", saaf("Order nahi AAYA!! dekho https://x.in/1").split())

X, y = banao()
tr, te = slice(0, 400), slice(400, 600)
nayi = ["delivry kbb aaygi", "paneerr khrab nikla", "refnd kabb milga",
        "sabjii tazaa nhi"]
sahi = ["delivery", "quality", "payment", "quality"]
for naam, v in (
        ("shabd 1-2", TfidfVectorizer(preprocessor=saaf,
                                      ngram_range=(1, 2))),
        ("akshar 2-4", TfidfVectorizer(preprocessor=saaf,
                                       analyzer="char_wb",
                                       ngram_range=(2, 4)))):
    m = make_pipeline(v, LogisticRegression(alpha=0.2)).fit(X[tr], y[tr])
    p = m.predict(nayi)
    print(f"{naam:<11} test {m.score(X[te], y[te]):.2f} | tooti spelling"
          f" {(p == sahi).sum()}/4 {p.tolist()}")

m = make_pipeline(TfidfVectorizer(preprocessor=saaf),
                  LogisticRegression(alpha=0.2)).fit(X[tr], y[tr])
naam = m[0].get_feature_names_out()
for k, w in zip(m[1].classes_, m[1].coef_):
    print(f"{k:<9}", naam[w.argsort()[-4:][::-1]].tolist())
```

Word embedding khud banao. Ginti karo kaunsa shabd kiske paas aata hai, phir SVD se chhota karo:

```ml
import numpy as np

rng = np.random.default_rng(0)
jagah = {"jaanwar": ["kutta", "billi", "gaay"],
         "khana": ["roti", "chawal", "dal"]}
saath = {"jaanwar": ["bhaga", "soya", "doodh", "gali"],
         "khana": ["khaya", "pakaya", "garam", "thali"]}
vaakya = []
for _ in range(2000):                          # banaye hue chhote vaakya
    k = rng.choice(list(jagah))
    vaakya.append([str(rng.choice(jagah[k])), *map(str, rng.choice(
        saath[k], 2, replace=False)), str(rng.choice(["aaj", "kal"]))])

shabd = sorted({w for v in vaakya for w in v})
no = {w: k for k, w in enumerate(shabd)}
C = np.zeros((len(shabd), len(shabd)))
for v in vaakya:
    for a in v:
        for b in v:
            if a != b:
                C[no[a], no[b]] += 1

# PPMI: saath aana kismat se kitna zyada hai
p = C / C.sum()
with np.errstate(divide="ignore"):
    ppmi = np.maximum(np.log(p / np.outer(p.sum(1), p.sum(0))), 0)
U, S, _ = np.linalg.svd(ppmi)
E = U[:, :3] * np.sqrt(S[:3])                  # har shabd = 3 number

def paas(w, k=2):
    n = np.linalg.norm(E, axis=1)
    s = E @ E[no[w]] / (n * n[no[w]])
    return [(shabd[j], round(float(s[j]), 2))
            for j in np.argsort(-s) if shabd[j] != w][:k]

for w in ("kutta", "roti"):
    print(w, "->", paas(w))
print("kutta aur billi ek vaakya mein:", int(C[no["kutta"], no["billi"]]))
```

Topic modeling: label bilkul mat dikhao, sirf messages do:

```ml
from chitthi import banao
from sklearn.decomposition import NMF, LatentDirichletAllocation
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

X, _ = banao()
roko = ["bhai", "hello", "sir", "please", "dekho", "nahi", "hua", "gaya"]
for naam, v, m in (
        ("NMF", TfidfVectorizer(stop_words=roko),
         NMF(3, random_state=0, max_iter=500)),
        ("LDA", CountVectorizer(stop_words=roko),
         LatentDirichletAllocation(3, random_state=0))):
    m.fit(v.fit_transform(X))
    shabd = v.get_feature_names_out()
    print(naam)
    for t in m.components_:
        print("  ", shabd[t.argsort()[-5:][::-1]].tolist())
```

### Line by line
- Dono classifier test par 0.94. Humne 8% message ke label jaan-boojh kar bigaade the, isliye 1.00 kabhi nahi aayega. Itna saaf data asli duniya mein bhi nahi milta.
- Tooti spelling par farak dikha: shabd wale ne chaaron ko "quality" bola. Usne in shabdon ko kabhi dekha hi nahi, to bas ek hi class bolta gaya. 2/4 bhi tukka hai. Akshar wale ne "refnd" mein "ref" aur "khrab" mein "rab" pehchaan liya: 4/4.
- Weights ke bade shabd seedha padhe ja sakte hain. Boss poochhe "kyun bola", to yahi dikhao. "par" aur "tha" bhi list mein hain: model ne saanchon ki aadat bhi seekh li.
- Embedding: kutta aur billi **kabhi** ek vaakya mein saath nahi aaye (0), phir bhi unke vector same nikle, kyunki dono ke padosi same hain. Similarity theek 1.0 isliye ki data bahut saaf banaya hai. Asli text mein 0.6 jaisa milta hai.
- **PPMI** = do shabd ka saath aana kismat se kitna zyada hai. Isse "aaj, kal" jaise har jagah wale shabd ka zor kam hota hai. Word2Vec ginti ki table nahi banata, chhota network padosi ka andaza lagana seekhta hai. Soch wahi.
- Topic modeling ka nateeja imaandaari se dekho: NMF ke ek topic mein kharab packet, ek mein upi, par teesre mein delivery aur refund mil gaye ("kab" dono mein hai). LDA aur bhi uljha. 4-6 shabd ke message par topic modeling kamzor hai. Lambe documents par behtar, aur wahan bhi naam insaan ko dena padta hai.

### Galti mat karna
Stop words ki taiyaar English list Hinglish par aankh band karke mat lagao, aur "nahi" kabhi mat hatao jab bhaav (sentiment) nikaalna ho. Doosri galti: `TfidfVectorizer` ko poore data par fit karke phir baantna. Test ke shabd aur unki ginti train mein aa jaati hai. Pipeline ke andar rakho.

### Yaad rakho
Kam label wala chhota text kaam: TF-IDF + linear model pehle. Tooti spelling: character n-gram. Naya likhna ya samajh ho: LLM.

### Practice
Q57.1 "chai garam hai" ke unigram, bigram aur trigram likho.
Q57.2 `saaf` ko badlo: phone number (10 ank) ko `phone` shabd bana de.
Q57.3 Pehle classifier mein "order nahi aaya paisa bhi kat gaya" ka `predict_proba` dekho. Yeh asli zindagi mein kyun mushkil hai?
Q57.4 `paas("doodh")` kya dega, chalane se pehle socho. Phir chala kar dekho.
Q57.5 Boss: "har support message GPT se label karwao, 5 lakh message roz." Tum pehle kaunse do number maangoge?

## 58. Reinforcement Learning: inaam se seekho

### Kahani
Aman ke school ke bahar teen thele hain: momo, chaat, dosa. Pehle din usne momo khaya, theek tha. Ab roz momo khaye, ya baaki bhi aazmaye? Hamesha aazmata raha to kharab khana bhi khayega. Kabhi nahi aazmaya to shayad sabse achha dosa chhoot jaye. Yeh kheenchataani hi reinforcement learning ka dil hai.

### Matlab kya hai
- **Agent** = jo faisla leta hai. **Environment** = duniya jo jawab deti hai.
- **State** = abhi ki haalat. **Action** = kya kar sakte ho. **Reward** = mila hua inaam, plus ya minus.
- **Policy** = kis state mein kya karna. **Episode** = ek poora khel, shuru se ant tak.
- **Exploration** = naya aazmao. **Exploitation** = jo achha pata hai wahi karo.
- **Bandit** = sabse chhota RL: ek hi state, kai button, kaunsa sabse achha inaam deta hai?
- **Epsilon-greedy** = zyada tar best karo, `epsilon` hisse baar kismat se aazmao.
- **Discount (gamma)** = kal ka inaam aaj se thoda kam keemti. 0.9 matlab har kadam door hone par 10% kam.
- **Q-learning** = table `Q[state, action]` = yahan yeh karne se aage kul kitna inaam. Niyam:

```text
Q[s,a] += lr * (reward + gamma * max(Q[naya s]) - Q[s,a])
```

- **Policy gradient** = Q table nahi, seedha policy sudharo: jis action ke baad average se zyada inaam mila, uska chance badhao.

Kahan lagta hai: game, robot, ad aur news ka bandit, datacenter ki cooling jaise control, aur LLM ko insaan ki pasand par sikhana (RLHF, AI Agents book Chapter 74). Kahan **mat** lagao: jab label pade hon. Supervised sasta aur pakka hai.

### Code
Teen thele, epsilon-greedy. Asli chance agent ko nahi pata:

```ml
import numpy as np

mazaa = [0.5, 0.6, 0.75]                       # momo, chaat, dosa

def khao(eps, din=1000, seed=0):
    rng = np.random.default_rng(seed)
    n, avg, kul = np.zeros(3), np.zeros(3), 0
    for _ in range(din):
        a = rng.integers(3) if rng.random() < eps else avg.argmax()
        r = rng.random() < mazaa[a]
        n[a] += 1
        avg[a] += (r - avg[a]) / n[a]          # chalta hua average
        kul += r
    return kul, n

for eps in (0, 0.1, 1.0):
    k, n = zip(*[khao(eps, seed=s) for s in range(100)])
    print(f"eps {eps}: average maze {np.mean(k):.0f} / 1000 | "
          f"thele {np.mean(n, 0).round().astype(int).tolist()}")
```

Q-learning zero se. 4x4 ka mela: shuru upar-baayein, ghar neeche-daayein, beech mein gaddhe:

```ml
import numpy as np

MELA = ["S...", ".G.G", "...G", "G..H"]        # G gaddha, H ghar
HILO = [(-1, 0), (1, 0), (0, -1), (0, 1)]
TEER = "^v<>"

def kadam(s, a):
    r = min(max(s[0] + HILO[a][0], 0), 3)
    c = min(max(s[1] + HILO[a][1], 0), 3)
    jagah = MELA[r][c]
    inaam = {"H": 1.0, "G": -1.0}.get(jagah, -0.02)
    return (r, c), inaam, jagah in "HG"

rng = np.random.default_rng(0)
Q = np.zeros((4, 4, 4))
jeet = []
for ep in range(600):
    s, khatam = (0, 0), False
    eps = max(0.05, 1 - ep / 300)              # dheere-dheere kam aazmao
    for _ in range(50):
        a = rng.integers(4) if rng.random() < eps else Q[s].argmax()
        s2, inaam, khatam = kadam(s, a)
        aage = 0 if khatam else 0.95 * Q[s2].max()
        Q[s][a] += 0.3 * (inaam + aage - Q[s][a])
        s = s2
        if khatam:
            break
    jeet.append(inaam == 1.0)
for a in (0, 200, 400, 500):
    print(f"episode {a}-{a + 100}: ghar pahunche {sum(jeet[a:a + 100])}%")

for r in range(4):
    print(" ".join(MELA[r][c] if MELA[r][c] in "GH" else TEER[
        Q[r, c].argmax()] for c in range(4)))
```

Library: **Gymnasium** environment dene ka standard tareeka hai. FrozenLake mein zameen phisalti hai, chaaho daayein par jaao kahin aur:

```ml
import gymnasium as gym
import numpy as np

env = gym.make("FrozenLake-v1", is_slippery=True)
rng = np.random.default_rng(0)
Q = np.zeros((env.observation_space.n, env.action_space.n))

def khelo(eps, seekho, seed):
    s, _ = env.reset(seed=seed)
    while True:
        a = int(rng.integers(4) if rng.random() < eps else Q[s].argmax())
        s2, inaam, khatam, samay_khatam, _ = env.step(a)
        if seekho:
            aage = 0 if khatam else 0.99 * Q[s2].max()
            Q[s, a] += 0.1 * (inaam + aage - Q[s, a])
        s = s2
        if khatam or samay_khatam:
            return inaam

andha = np.mean([khelo(1.0, False, k) for k in range(500)])
for ep in range(8000):
    khelo(max(0.05, 1 - ep / 4000), True, 1000 + ep)
seekha = np.mean([khelo(0.0, False, 50_000 + k) for k in range(500)])
print(f"kismat se: {andha:.0%} jeet, seekhne ke baad: {seekha:.0%}")
```

Policy gradient ki soch, wahi teen thele. Har thele ka ek number, softmax se chance:

```ml
import numpy as np

rng = np.random.default_rng(0)
mazaa = [0.5, 0.6, 0.75]
theta, base = np.zeros(3), 0.0
for din in range(1, 5001):
    p = np.exp(theta) / np.exp(theta).sum()
    a = rng.choice(3, p=p)
    r = float(rng.random() < mazaa[a])
    grad = -p; grad[a] += 1                    # log p[a] ka gradient
    theta += 0.05 * (r - base) * grad          # average se behtar? badhao
    base += 0.01 * (r - base)
    if din in (1, 500, 5000):
        print(f"din {din:>4}: chance momo/chaat/dosa", p.round(2))
```

### Line by line
- `avg[a] += (r - avg[a]) / n[a]` = poori list rakhe bina average. Yahi shakal Q-learning mein bhi hai: purana + kadam x (naya - purana).
- eps 0 pehle din momo par atak gaya aur 1,000 din wahi khaya: 502. eps 1 har din kismat: 615. eps 0.1 ne dosa dhoond kar 842 din wahi khaya: 718. Hamesha dosa khate to kareeb 750 milte. Farak seekhne ki keemat hai, ise **regret** kehte hain.
- Q-learning mein kisi ne raasta nahi bataya. Shuru ke 100 episode mein 5% pahunche, aakhri mein 97%. Table se teer padho: S se neeche, neeche, daayein, neeche, daayein, daayein, ghar.
- 100% isliye nahi ki training mein 5% baar ab bhi kismat se kadam hai, aur gaddha paas ho to gir jaate hain.
- FrozenLake phisalne wali zameen hai: agent sahi bole to bhi kabhi kahin aur jaata hai. Isliye 76% bhi bada sudhaar hai, kismat se 3% tha. `terminated` (sach mein khatam) aur `truncated` (samay khatam) alag hain: samay khatam ho to `aage` ko 0 mat karo.
- Policy gradient ne bina kisi table ke dosa ka chance 0.33 se 0.98 kar diya. `base` average inaam hai: "achha" ka matlab average se achha.

### Galti mat karna
Agent wahi karta hai jiska inaam mila, wahi nahi jo tum chahte the. Inaam "jitna zyada der app par ruke" rakha to bhadkane wali cheezein dikhane lagega. Ise **reward hacking** kehte hain. Reward likhne ke baad khud socho: main ise bewakoof banane ke liye kya karta? Aur asli grahakon par aazmane se pehle simulator ya purane log par jaancho, aur aazmane ki had rakho.

### Yaad rakho
Aazmao aur kamao, dono. Label hain to RL mat lagao. Reward hi asli program hai.

### Practice
Q58.1 In mein state, action, reward likho: (a) ludo, (b) traffic signal ka controller.
Q58.2 Bandit mein epsilon ko din ke saath ghatao (`1 / din ** 0.5`). 100 baar ka average 0.1 wale se behtar?
Q58.3 Q-learning mein `gamma = 0` kar do to agent kya seekhega?
Q58.4 `-0.02` wala chhota kharcha kyun rakha? Hata do to raasta kaisa ho sakta hai?
Q58.5 News app: kaunsi headline dikhayein. Bandit ya A/B test? Dono ka ek-ek fayda.

## 59. Kam label mein kaam: poora khet, thode namoone

### Kahani
Dadi ke paas 1,000 beej ke packet hain, naam sirf 20 par likha hai. Sabko khol kar dekhna mehnga hai. Dadi pehle dekhti hain ki packet aapas mein kaise milte hain. Phir sirf wahi packet kholti hain jin par sabse zyada shak hai. Aur Aman se kehti hain: "neele packet mein aksar palak hoti hai". Yeh niyam pakka nahi, par muft hai.

### Matlab kya hai

| Naam | Soch |
|---|---|
| **Semi-supervised** | thode label + bahut saara bina label ka data |
| **Self-training** | model apne pakke jawabon ko label maan kar dobara seekhe |
| **Self-supervised** | data khud sawaal bane: chhupa hua hissa bharo. Phir thode label se kaam sikhao |
| **Active learning** | insaan se sirf unhi ka label mango jahan model sabse confuse ho |
| **Weak supervision** | kai kacche niyam (**labeling functions**) vote dein. Snorkel iska mashhoor naam |
| **Few-shot** | har class ke 1-5 example. Achhe vector hon to sabse paas wala average kaafi |
| **Federated learning** | data phone par hi rahe, sirf model ke weights server par jaayein. **FedAvg** = weights ka average |

Pehle yeh dekho: kya 2 din baith kar 300 label khud likh sakte ho? Aksar yahi sabse sasta ilaaj hai.

### Code
Haath se likhe ank (`load_digits`, scikit-learn ke saath aata hai). Maan lo sirf 50 par label hai, baaki 1,247 bina label:

```ml
import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.semi_supervised import LabelSpreading, SelfTrainingClassifier

X, y = load_digits(return_X_y=True)
Xtr, Xte, ytr, yte = train_test_split(X / 16, y, test_size=500, stratify=y,
                                      random_state=0)
lr = lambda: LogisticRegression(alpha=0.1, max_iter=500)

def khud(y50):                                 # self-training haath se
    yy = y50.copy()
    for _ in range(8):
        m = lr().fit(Xtr[yy >= 0], yy[yy >= 0])
        khaali = np.flatnonzero(yy < 0)
        p = m.predict_proba(Xtr[khaali])
        pakka = khaali[np.argsort(-p.max(1))[:100]]   # sabse pakke 100
        yy[pakka] = m.predict(Xtr[pakka])      # apna jawab hi label
    return m

nateeja = []
for seed in range(5):                          # 5 baar, alag 50 label
    pata = np.random.default_rng(seed).permutation(len(ytr))[:50]
    y50 = np.full(len(ytr), -1); y50[pata] = ytr[pata]   # -1 = pata nahi
    nateeja.append([m.score(Xte, yte) for m in (
        lr().fit(Xtr[pata], ytr[pata]), khud(y50),
        SelfTrainingClassifier(lr(), threshold=0.8).fit(Xtr, y50),
        LabelSpreading(kernel="knn", n_neighbors=7).fit(Xtr, y50))])
for naam, v in zip(("sirf 50 label", "self-training, har baar 100",
                    "self-training, 80% pakka", "LabelSpreading"),
                   np.mean(nateeja, 0)):
    print(f"{naam:<28}{v:.3f}")
print(f"{'saare 1,297 label':<28}{lr().fit(Xtr, ytr).score(Xte, yte):.3f}")
```

Active learning: har ank ka 1 label, yaani 10 se shuru. Har baar 10 aur mango. Kismat se, ya jahan shak ho:

```ml
import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

X, y = load_digits(return_X_y=True)
X = X / 16
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=500, stratify=y,
                                      random_state=0)

def daud(tareeka, seed):
    rng = np.random.default_rng(seed)
    pata = [int(np.flatnonzero(ytr == k)[seed]) for k in range(10)]
    line = []
    while len(pata) <= 150:
        m = LogisticRegression(alpha=0.1, max_iter=500)
        m.fit(Xtr[pata], ytr[pata])
        if len(pata) in (10, 50, 100, 150):
            line.append(m.score(Xte, yte))
        baaki = np.setdiff1d(np.arange(len(ytr)), pata)
        if tareeka == "shak":
            p = np.sort(m.predict_proba(Xtr[baaki]), 1)
            chuno = baaki[np.argsort(p[:, -1] - p[:, -2])[:10]]
        else:
            chuno = rng.choice(baaki, 10, replace=False)
        pata += chuno.tolist()                 # insaan ne label diya
    return line

print("label        10    50   100   150")
for t in ("kismat", "shak"):
    a = np.mean([daud(t, s) for s in range(5)], 0)
    print(f"{t:<8}", " ".join(f"{v:.3f}" for v in a))
```

Weak supervision. Teen kacche niyam vote dete hain, phir un votes par model:

```ml
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

rng = np.random.default_rng(0)
spam = ["free iphone jeeto abhi", "lottery lagi hai link kholo",
        "loan bina kagaz turant", "jeeto free recharge link"]
theek = ["kal milte hain school mein", "maa ne khana bheja hai",
         "cricket khelne aa jao", "link bhej do homework ka"]
def banao(n):                                  # banaya hua data
    y = rng.random(n) < 0.5
    t = [" ".join(rng.permutation(str(rng.choice(
        spam if k else theek)).split())[:4]) for k in y]
    return t, y.astype(int)

ROKO = -1                                      # niyam chup hai
niyam = [lambda t: 1 if "free" in t or "jeeto" in t else ROKO,
         lambda t: 1 if "link" in t else ROKO,
         lambda t: 0 if any(w in t for w in ("maa", "school", "khel"))
         else ROKO]
X, sach = banao(400)
Xte, yte = banao(400)
V = np.array([[f(t) for f in niyam] for t in X])
for k in range(3):
    b = V[:, k] != ROKO
    print(f"niyam {k + 1}: bola {b.mean():.0%} par, "
          f"sahi {(V[b, k] == sach[b]).mean():.0%}")
haan, na = (V == 1).sum(1), (V == 0).sum(1)
bola = haan != na
vote = (haan > na).astype(int)
m = make_pipeline(TfidfVectorizer(), LogisticRegression()).fit(
    [t for t, b in zip(X, bola) if b], vote[bola])
print(f"vote ne label diye: {bola.mean():.0%}, sahi "
      f"{(vote[bola] == sach[bola]).mean():.0%}")
print(f"model naye text par: {m.score(Xte, yte):.0%}, insaan ke label: 0")
```

Few-shot: bina label ke data se pehle chhota vector seekho, phir har ank ke 1, 3 ya 10 example. Asli self-supervised mein vector bada network seekhta hai, yahan uski jagah PCA hai. Usi block mein federated averaging bhi:

```ml
import numpy as np
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.linear_model import SGDClassifier
from sklearn.model_selection import train_test_split
from sklearn.neighbors import NearestCentroid

X, y = load_digits(return_X_y=True)
Xtr, Xte, ytr, yte = train_test_split(X / 16, y, test_size=500, stratify=y,
                                      random_state=0)
vec = PCA(20, random_state=0).fit(Xtr)         # label nahi dekha
for k in (1, 3, 10):
    s = []
    for seed in range(20):
        rng = np.random.default_rng(seed)
        j = np.concatenate([rng.choice(np.flatnonzero(ytr == c), k,
                                       replace=False) for c in range(10)])
        s.append(NearestCentroid().fit(vec.transform(Xtr[j]), ytr[j])
                 .score(vec.transform(Xte), yte))
    print(f"har ank ke {k:>2} example: {np.mean(s):.2f}")

# 5 school, har ek ke paas apna data. Sirf weights bahar jaate hain
hisse = np.array_split(np.argsort(ytr // 2, kind="stable"), 5)
W, b = np.zeros((10, 64)), np.zeros(10)
for daur in range(1, 21):
    naye = []
    for h in hisse:
        m = SGDClassifier(loss="log_loss", learning_rate="constant",
                          eta0=0.05, random_state=daur)
        m.partial_fit(Xtr[h[:1]], ytr[h[:1]], classes=range(10))
        m.coef_, m.intercept_ = W.copy(), b.copy()
        m.partial_fit(Xtr[h], ytr[h])          # apne ghar mein seekha
        naye.append((m.coef_, m.intercept_))
    W = np.mean([w for w, _ in naye], 0)
    b = np.mean([c for _, c in naye], 0)
    if daur in (1, 5, 20):
        print(f"FedAvg daur {daur:>2}:",
              round(((Xte @ W.T + b).argmax(1) == yte).mean(), 2))
print("school 1 ke paas sirf yeh ank:", np.unique(ytr[hisse[0]]).tolist())
```

### Line by line
- Sirf 50 label par 0.827. Haath wali self-training 0.814, yaani thodi **kharab** hui: har baar zabardasti 100 jode, chahe model pakka na ho. Library wali ne sirf 80% se zyada pakke jode, to 0.865.
- LabelSpreading ne 0.905: milti-julti photo ko padosi maan kar label failaya. Ank waale data mein ek jaise ank paas-paas hote hain, isliye chala. Har data mein nahi chalega.
- Active learning: 100 label par kismat 0.889, shak 0.931. Yani shak wale 100 label, kismat wale 150 se bhi aage. Shuru ke 10 par dono same, kyunki shuruaat same hai.
- Weak supervision: "link" wala niyam sirf 65% sahi hai, kyunki homework wala message bhi link bolta hai. Phir bhi vote 85% sahi, aur us par bana model naye text par 90%. Model un shabdon ko bhi seekh leta hai jo kisi niyam mein nahi the. Asli Snorkel har niyam ka bharosa bhi naapta hai, seedha vote nahi.
- Few-shot: har ank ke sirf 3 example par 0.80. Vector achha ho to classifier chhota chal jaata hai. LLM ko prompt mein 3 example dena bhi few-shot kehlata hai, par wahan training nahi hoti.
- FedAvg: school 1 ke paas sirf 0, 1, 2 hain, phir bhi milkar bana model sab ank par 0.89. Har school ka data alag shakal ka ho (**non-IID**) to federated learning mushkil hota hai, isliye 20 daur lage.

### Galti mat karna
Self-training apni galti ko bhi pakka kar leta hai: ek baar galat label laga to agla model usi se seekhta hai. Isliye chhota sa **insaan ka label kiya hua** validation set alag rakho, jise koi niyam ya model na chhue. Uske bina "label badhe, model behtar" sirf ummeed hai. Federated learning mein bhi sirf "data bahar nahi gaya" kehna kaafi nahi: weights se bhi kuch baatein nikal sakti hain, isliye asli system mein **secure aggregation** aur differential privacy (Chapter 73) jodte hain.

### Yaad rakho
Pehle khud 200 label likho. Phir active learning. Niyam likh sakte ho to weak supervision. Aur jaanch hamesha insaan ke label par.

### Practice
Q59.1 Kaunsa tareeka? (a) lakhon photo, 0 label, badi company, (b) doctor ka 1 ghanta mehnga hai, (c) phone ka keyboard, data private.
Q59.2 Active learning wale code mein "sabse pakka" chuno (ulta). Kya hota hai?
Q59.3 Weak supervision mein chautha niyam jodo jo "loan" ya "lottery" par spam bole. Vote ne kitne label diye?
Q59.4 FedAvg mein school ke data ki ginti alag ho (100 aur 10,000 rows). Seedha average theek hai? Formula likho.
Q59.5 Self-training ke baad test 2% gira. Do wajah socho.

## Revision Test 10

R10.1 Trend, season, noise: ek-ek line, apne ghar ke bijli bill se.
R10.2 Forecast ka MASE 1.3 aaya. Boss ko kya bologe?
R10.3 `features(d)` mein `d.glass.rolling(7).mean()` likha hai, bina shift. Dikkat batao aur theek karo.
R10.4 Precision@k function likho: `dikhaya` list aur `pasand` set lekar. `[3, 7, 1]`, `{1, 3, 9}`, k = 3.
R10.5 Cold start kya hai? User aur item, dono ke liye ek-ek ilaaj.
R10.6 "TF-IDF purana hai, seedha LLM lagao." Do sawaal jo tum poochoge.
R10.7 Epsilon 0 aur epsilon 1, dono kharab kyun?
R10.8 10,000 bina label ki photo, 100 label ka budget. Kram se teen kadam likho.

## Project 10: Mithai ki Dukaan ka Kal

**Goal:** Mithai ki dukaan ke liye agle 7 din ka andaza, aur usse seedha faisla: har din kitne dabbe banayein. Bachi mithai ka nuksaan aur khaali haath laute grahak ka nuksaan, dono ka hisaab.

**Kaise dikhega:**

```text
backtest 8 hafte
seasonal naive   MAE ...  MASE ...
lag model        MAE ...  MASE ...
roz ka kharcha: andaze ke barabar banao Rs ..., quantile se banao Rs ...
Agla hafta: Mon 118, Tue 121, ...
```

**Niyam:**

- Data khud banao, fixed seed: 2 saal roz ke dabbe, hafte ka pattern, dheere badhta trend, aur saal mein kuch tyohaar ke din.
- Har feature sirf woh jo 7 din pehle pata ho. Tyohaar ki tareekh pehle se pata hoti hai, woh chalega.
- Baseline seasonal naive. Model backtest mein use haraye tabhi chuno.
- Kharcha: ek dabba bacha to Rs 60, ek grahak khaali laute to Rs 140.
- Ek pytest jo pakde ki koi feature aaj ka number nahi dekhta.

**Steps:**

1. Data maker, graph mein aankh se dekho.
2. `features(d)`: din, tyohaar, lag 7, lag 14, 28 din ka average (shift 7 ke baad).
3. Backtest loop, 8 hafte, naive aur model dono.
4. Quantile model banao: kaunsa quantile? `140 / (140 + 60)`.
5. Dono tareekon ka kharcha jodo aur tulna karo.
6. Leakage test: test wale dino ka `glass` badal do, features wahi rehne chahiye.

**Extra challenge:** Teen mithai (laddu, barfi, jalebi) ke liye ek hi model banao, mithai ka naam feature ho. Kya sabka MASE 1 se neeche hai?
