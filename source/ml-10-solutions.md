### Q54.1
(a) Dono: garmi mein AC ka season, aur saal-dar-saal badhne ka trend. (b) Sirf trend, aur woh bhi ek umar ke baad ruk jaata hai. (c) Season: roz subah aur shaam ki bheed. Ek saath do season bhi hain, roz ka aur hafte ka.
### Q54.2
```ml
import numpy as np
import pandas as pd

rng = np.random.default_rng(0)
t = np.arange(730)
for sunday in (30, 0):
    hafta = np.array([-10, -8, -5, 0, 5, 12, sunday])
    y = pd.Series(100 + 0.08 * t + hafta[t % 7] + rng.normal(0, 6, 730))
    print(f"Sunday +{sunday}: aaj-kal ka lag 7 ACF",
          round(y.diff().autocorr(7), 2))
```
ACF ghata par gaya nahi: Monday se Saturday tak ka pattern abhi bhi hai. Sirf Sunday se hafta nahi banta.
### Q54.3
```ml
import numpy as np
import pandas as pd

rng = np.random.default_rng(0)
t = np.arange(730)
hafta = np.array([-10, -8, -5, 0, 5, 12, 30])
y = pd.Series(100 + 0.08 * t + hafta[t % 7] + rng.normal(0, 6, 730))
s = y.sample(frac=1, random_state=0).reset_index(drop=True)
for lag in (1, 7):
    print(f"lag {lag}: asli {y.autocorr(lag):.2f}, "
          f"shuffle {s.autocorr(lag):.2f}")
```
Shuffle ke baad dono lagbhag 0. Average aur std wahi hain, par saari jaankari kram mein thi.
### Q54.4
```ml
import pandas as pd

d = pd.date_range("2025-03-01", periods=20)
y = pd.Series(range(20), index=d).drop(d[[3, 4, 9, 15, 16]])
poora = y.asfreq("D")
print(poora[poora.isna()].index.strftime("%d %b").tolist())
```
### Q54.5
Multiplicative. Dukaan dugni hui to 30% bhi dugna glass hai. `np.log(y)` lo: guna jod ban jaata hai, phir additive tareeke chalte hain. Ant mein `np.exp` se wapas laao. Kisi din 0 bikri ho to `log1p` lo.
### Q55.1
Level 10. 20 aaya: 0.5 x 20 + 0.5 x 10 = 15. 30 aaya: 0.5 x 30 + 0.5 x 15 = **22.5**. Pehli value 10 se level wahi 10 rehta hai.
### Q55.2
Naive baseline, "kal bhi aaj jaisa". Purana level poora bhool jaata hai.
### Q55.3
```ml
import numpy as np

def mase(asli, andaza, train, m):
    train = np.asarray(train, float)
    naap = abs(train[m:] - train[:-m]).mean()
    if naap == 0:
        raise ValueError("train mein koi badlaav nahi, MASE nahi banega")
    return abs(np.subtract(asli, andaza)).mean() / naap

print(mase([14, 24], [13, 25], [10, 20, 12, 22], 2))
```
Train par seasonal naive ki galti 2 aur 2, average 2. Hamari galti 1. Isliye 0.5: sasti trick se aadhi galti.
### Q55.4
```ml
import numpy as np
from sklearn.model_selection import TimeSeriesSplit

for tr, te in TimeSeriesSplit(n_splits=3).split(np.arange(12)):
    print("train", tr[0], "se", tr[-1], "| test", te.tolist(),
          "| theek:", bool(tr.max() < te.min()))
```
### Q55.5
Quantile = kam ka nuksaan / (kam ka + zyada ka) = 3 / (3 + 1) = 0.75. Matlab aisa number bolo jisse 75% din maang neeche rahe. Thoda doodh bachega, par grahak kam lautenge.
### Q56.1
Precision@5 = 2/5 = 0.4. Recall@5 = 2/4 = 0.5.
### Q56.2
```ml
import numpy as np

kitaab = ["Bhoot Haveli", "Bhoot Raat", "Cricket King", "Cricket Kid",
          "Space Trip"]
R = np.array([[5, 0, 1, 0, 4], [4, 5, 1, 1, 5],
              [1, 1, 5, 4, 1], [1, 0, 4, 5, 0]])
M = np.where(R > 0, R - np.array([r[r > 0].mean() for r in R])[:, None], 0)
n = np.linalg.norm(M, axis=1)
sim = M @ M[3] / (n * n[3]); sim[3] = 0
score = sim @ M
score[R[3] > 0] = -np.inf
print("milaan:", sim.round(2).tolist())
print("score :", score.round(2).tolist())
print("Golu ko:", kitaab[score.argmax()])
```
Dono bachi kitaabon ka score minus hai. Matlab sabse achhi bhi shayad pasand na aaye. Aise mein app ko chup rehna chahiye ya popularity dikhani chahiye. Hamesha top 1 dikhana zaroori nahi.
### Q56.3
```ml
import numpy as np

def ndcg(pasand):
    vazan = 1 / np.log2(np.arange(2, len(pasand) + 2))
    dcg = (np.array(pasand) * vazan).sum()
    best = (np.sort(pasand)[::-1] * vazan).sum()
    return dcg / best if best else 0.0

print(round(ndcg([1, 0, 1]), 3), ndcg([1, 1, 0]), round(ndcg([0, 1, 1]), 3))
```
Pehli jagah ka vazan 1, doosri ka 0.63, teesri ka 0.5. Isliye pasand ki cheez neeche gayi to score gira. Precision@3 teeno ka same hota.
### Q56.4
```ml
import numpy as np

rng = np.random.default_rng(0)                 # rating.py jaisa data
log, item = rng.normal(size=(300, 3)), rng.normal(size=(80, 3))
sach = (3 + rng.normal(0, 0.5, 80) + 0.6 * log @ item.T
        + rng.normal(0, 0.4, (300, 80))).clip(1, 5)
u, i = np.nonzero(rng.random((300, 80)) < 0.25)
r, test = sach[u, i], rng.random(len(u)) < 0.25
tr = ~test

def als(K, lam=2.0, daur=15):                  # baari-baari solve
    g = np.random.default_rng(1)
    mu = r[tr].mean()
    P = np.column_stack([g.normal(0, .1, (300, K)), np.ones(300)])
    Q = np.column_stack([g.normal(0, .1, (80, K)), np.zeros(80)])
    I = lam * np.eye(K + 1)
    for _ in range(daur):
        for A, B, x, z in ((Q, P, i, u), (P, Q, u, i)):
            for k in range(len(A)):
                j = tr & (x == k)
                b = B[z[j]]
                A[k] = np.linalg.solve(b.T @ b + I, b.T @ (r[j] - mu))
    e = r - mu - (P[u] * Q[i]).sum(1)
    return [np.sqrt((e[s] ** 2).mean()) for s in (tr, test)]

for K in (1, 3, 10):
    print(f"K={K:<3} train {als(K)[0]:.2f}  test {als(K)[1]:.2f}")
```
Yahan ek naya tareeka dikhaya: **ALS**. Item pakad kar user ke vector Ridge se nikaalo, phir ulta. Data mein 3 chhupe swaad the. K = 1 kam padta hai. K = 10 par train aur neeche jaata hai par test wapas upar: shor yaad ho gaya.
### Q56.5
Us par kisi ka click ya rating nahi, isliye uska koi vector nahi sikha. Pehle din: genre, daam, photo se content-based ya two-tower. Saath mein thodi jagah nayi cheezon ke liye pakki rakho, taaki data aaye.
### Q57.1
Unigram: chai, garam, hai. Bigram: "chai garam", "garam hai". Trigram: "chai garam hai".
### Q57.2
```ml
import re

def saaf(t):
    t = re.sub(r"https?://\S+", " link ", t.lower())
    t = re.sub(r"(?<!\d)\d{10}(?!\d)", " phone ", t)
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", t).split())

print(saaf("Call karo 9876543210 par!! Rs 500 milenge"))
```
Ab model har alag number ko alag shabd nahi maanega. Aur niji number log mein bhi nahi jayega.
### Q57.3
```ml
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

X = ["order nahi aaya", "delivery kab aayegi", "parcel nahi mila",
     "paisa kat gaya", "refund kab milega", "upi fail paisa wapas"]
y = ["delivery"] * 3 + ["payment"] * 3
m = make_pipeline(TfidfVectorizer(), LogisticRegression(alpha=0.2))
m.fit(X, y)
p = m.predict_proba(["order nahi aaya paisa bhi kat gaya"])[0]
print(dict(zip(m.classes_.tolist(), p.round(2).tolist())))
```
Message mein do shikayat hain, par model ko ek hi dabba chunna hai. Isliye dono ke chance beech mein. Asli ilaaj multi-label (Chapter 40), ya kam bharose par insaan ko bhejna. (Yeh chhota data hai, chapter wala chalaoge to number alag honge.)
### Q57.4
Jaanwar wale group ke shabd, kyunki doodh isi group mein aata hai.
```ml
import numpy as np

rng = np.random.default_rng(0)
g = [(["kutta", "billi", "gaay"], ["bhaga", "soya", "doodh", "gali"]),
     (["roti", "chawal", "dal"], ["khaya", "pakaya", "garam", "thali"])]
V = [[str(rng.choice(a)), *map(str, rng.choice(b, 2, replace=False))]
     for a, b in (g[rng.integers(2)] for _ in range(2000))]
w = sorted({s for v in V for s in v})
C = np.zeros((len(w), len(w)))
for v in V:
    for a in v:
        for b in v:
            C[w.index(a), w.index(b)] += a != b
p = C / C.sum()
with np.errstate(divide="ignore"):
    M = np.maximum(np.log(p / np.outer(p.sum(1), p.sum(0))), 0)
U, S, _ = np.linalg.svd(M)
E = U[:, :3] * S[:3] ** 0.5
E /= np.linalg.norm(E, axis=1, keepdims=True)
s = E @ E[w.index("doodh")]
print([w[j] for j in np.argsort(-s) if w[j] != "doodh"][:3])
```
Jaanwar aur unke kaam dono aaye. Khane wala koi shabd nahi, jabki asli zindagi mein doodh khane ki cheez hai. Embedding wahi jaanta hai jo us text mein tha.
### Q57.5
Ek: ek message ka kharcha x 5 lakh x 30 = mahine ka bill. Do: hamare label wale test set par TF-IDF model ka number aur GPT ka number. Farak chhota ho to chhota model, aur sirf uncertain message LLM ko.
### Q58.1
(a) State: board par sab goti aur paasa. Action: kaunsi goti chalni hai. Reward: jeet par +1, haar par 0. (b) State: har taraf kitni gaadi khadi hain. Action: kaunsi light hari. Reward: minus kul intezaar ka samay.
### Q58.2
```ml
import numpy as np

mazaa = [0.5, 0.6, 0.75]
def khao(eps, seed, din=1000):
    rng = np.random.default_rng(seed)
    n, avg, kul = np.zeros(3), np.zeros(3), 0
    for d in range(1, din + 1):
        a = rng.integers(3) if rng.random() < eps(d) else avg.argmax()
        r = rng.random() < mazaa[a]
        n[a] += 1; avg[a] += (r - avg[a]) / n[a]; kul += r
    return kul

for naam, f in (("hamesha 0.1", lambda d: 0.1),
                ("ghatta hua", lambda d: 1 / d ** 0.5)):
    print(naam, round(np.mean([khao(f, s) for s in range(100)])))
```
Shuru mein zyada aazmao, baad mein kam. Yahan farak chhota hai. Lambe samay mein bada hota hai, kyunki 0.1 wala hamesha 10% din barbaad karta rahega.
### Q58.3
Sirf turant ka inaam dekhega. Ghar tak pahunchne ka +1 sirf aakhri kadam par hai, isliye us se pehle wale kadam ko uska pata hi nahi chalega. Raasta seekhega hi nahi, bas gaddhe se bachega jab woh bagal mein ho.
### Q58.4
Taaki lamba ghoomna mehnga lage. Hata do to sirf `gamma` jaldi ke liye kheenchta hai. `gamma = 1` bhi ho to 6 kadam aur 40 kadam barabar, aur agent mazे se ghoomega.
### Q58.5
Bandit: test ke dauraan hi achhi headline ko zyada log milte hain, aur khabar ek din mein purani ho jaati hai. A/B test: saaf jawab ki farak kitna hai aur kitna pakka, jo bade faisle ke liye chahiye.
### Q59.1
(a) Self-supervised, phir thode label. (b) Active learning. (c) Federated learning.
### Q59.2
```ml
import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

X, y = load_digits(return_X_y=True)
Xtr, Xte, ytr, yte = train_test_split(X / 16, y, test_size=500, stratify=y,
                                      random_state=0)
for naam, ulta in (("shak", 1), ("sabse pakka", -1)):
    s = []
    for seed in range(3):
        pata = [int(np.flatnonzero(ytr == k)[seed]) for k in range(10)]
        while len(pata) <= 100:
            m = LogisticRegression(alpha=0.1, max_iter=500)
            m.fit(Xtr[pata], ytr[pata])
            baaki = np.setdiff1d(np.arange(len(ytr)), pata)
            p = np.sort(m.predict_proba(Xtr[baaki]), 1)
            shak = np.argsort(ulta * (p[:, -1] - p[:, -2]))
            pata += baaki[shak[:10]].tolist()
        s.append(m.score(Xte, yte))
    print(f"{naam:<12} 100 label par {np.mean(s):.3f}")
```
Jo model ko pehle se pata hai, uska label khareedna paisa barbaad hai. Insaan ka samay wahan lagao jahan model atka hai.
### Q59.3
```ml
import numpy as np

spam = ["free iphone jeeto abhi", "lottery lagi hai link kholo",
        "loan bina kagaz turant", "jeeto free recharge link"]
theek = ["kal milte hain school mein", "maa ne khana bheja hai",
         "cricket khelne aa jao", "link bhej do homework ka"]
niyam = [lambda t: 1 if "free" in t or "jeeto" in t else -1,
         lambda t: 1 if "link" in t else -1,
         lambda t: 0 if any(w in t for w in ("maa", "school", "khel"))
         else -1,
         lambda t: 1 if "loan" in t or "lottery" in t else -1]
for k in (3, 4):
    bola = sahi = 0
    for sach, dher in ((1, spam), (0, theek)):
        for t in dher:
            v = [f(t) for f in niyam[:k]]
            if v.count(1) != v.count(0):
                bola += 1
                sahi += (v.count(1) > v.count(0)) == sach
    print(f"{k} niyam: {bola}/8 vaakya par vote, {sahi} sahi")
```
Ab har vaakya par vote hai. Homework wala phir bhi galat: "link" akela kamzor ishaara hai. Us niyam ko hatao ya "link" + "homework" par chup karao. (Yahan poore vaakya liye, chapter mein kuch shabd kat jaate the.)
### Q59.4
Nahi, 100 row wale ko 10,000 wale jitna vazan nahi milna chahiye. FedAvg ginti ke hisaab se average leta hai: `W = (n1 * W1 + n2 * W2) / (n1 + n2)`. Yahan vazan 0.01 aur 0.99. Par phir chhote school ki baat dab sakti hai: har school ka number alag bhi dekho.
### Q59.5
(1) Galat label pakke ho gaye aur failte gaye, had (threshold) dheeli thi. (2) Bina label ka data alag duniya ka hai, jaise doosre camera ki photo. Teesri: model ek hi class ko pasand karta hai, isliye wahi class badhti gayi. Har class ke naye label gino.
### R10.1
Trend: har saal bill badh raha hai. Season: May-June mein AC se upar. Noise: ek mahine mehmaan aaye the.
### R10.2
"Hamari trick (pichhle hafte jaisa) is model se behtar hai, isliye abhi model live nahi karenge." MASE 1 se upar matlab baseline jeeta. Phir backtest mein dekho kaunse hafte kharab the.
### R10.3
Average mein aaj ka glass bhi hai, jo andaza lagate waqt pata nahi. Leakage. 7 din aage bolna ho to: `d.glass.shift(7).rolling(7).mean()`.
### R10.4
```ml
def precision_at_k(dikhaya, pasand, k):
    if k < 1:
        raise ValueError("k kam se kam 1")
    return sum(x in pasand for x in dikhaya[:k]) / k

print(round(precision_at_k([3, 7, 1], {1, 3, 9}, 3), 2))
```
3 mein se 3 aur 1 pasand ke, yaani 2/3. List k se chhoti ho to bhi k se bhaag: khaali jagah bhi galti hai.
### R10.5
Naye ka itihaas nahi, isliye collaborative ke paas kuch nahi. User: 3 pasand poochho, ya popularity. Item: uske features se content-based, aur thodi jagah pakki do.
### R10.6
"Hamare label wale test par dono ka number kitna hai?" aur "roz kitne message, kitna kharcha, kitni der?"
### R10.7
0: pehli theek-thaak cheez par atak jaata hai, behtar ka pata hi nahi chalta. 1: pata chal gaya phir bhi us par tikta nahi, hamesha tukka.
### R10.8
(1) Bina label ki photo se achha vector lo: self-supervised, ya pehle se sikha model (Chapter 64). (2) Active learning se 80 photo chuno, har class se kuch. (3) Baaki 20 label sirf jaanch ke liye alag, kismat se chune hue. Jaanch wale ko shak se mat chuno, warna number asli se kharab dikhega.
### P10
Pehle data aur features, ek file mein, taaki test bhi wahi code jaanche:
```ml file=mithai.py
import numpy as np
import pandas as pd

def data(din=732, seed=0):                     # banaya hua data
    rng = np.random.default_rng(seed)
    t = np.arange(din)
    hafta = np.array([0, 0, 3, 5, 10, 25, 30])
    tyohaar = np.isin(t % 366, [25, 66, 230, 300, 301, 302, 358])
    maang = (90 + 0.05 * t + hafta[t % 7] + 60 * tyohaar
             + rng.normal(0, 9, din))
    return pd.DataFrame({"dabbe": maang.round(), "tyohaar": tyohaar * 1},
                        index=pd.date_range("2024-01-01", periods=din))

def features(d):
    s = d.dabbe.shift(7)                       # 7 din aage ka andaza
    return pd.DataFrame({
        "din": d.index.day_of_week, "tyohaar": d.tyohaar, "lag7": s,
        "lag14": d.dabbe.shift(14), "avg28": s.rolling(28).mean(),
        "lag7_tyohaar": d.tyohaar.shift(7)}, index=d.index)
```
```ml pytest
import numpy as np
from mithai import data, features

def test_aaj_ka_number_feature_mein_nahi():
    d = data()
    pehle = features(d).iloc[-7:]
    d.iloc[-7:, d.columns.get_loc("dabbe")] = 99_999
    assert np.allclose(features(d).iloc[-7:], pehle)
```
```ml
import numpy as np
import pandas as pd
from mithai import data, features
from sklearn.ensemble import HistGradientBoostingRegressor as HGB

d = data()
aage = pd.date_range(d.index[-1], periods=8)[1:]
F = features(pd.concat([d, pd.DataFrame(
    {"dabbe": np.nan, "tyohaar": 0}, index=aage)]))

def model(**kw):
    return HGB(max_iter=60, max_depth=3, min_samples_leaf=10,
               random_state=0, **kw)

def sikhao(kaat, **kw):
    din = d.index[35:kaat]
    return model(**kw).fit(F.loc[din], d.dabbe[din])

Q = 140 / (140 + 60)
def kharcha(asli, banaye):
    kam = np.maximum(asli - banaye, 0)
    return (140 * kam + 60 * np.maximum(banaye - asli, 0)).mean()

asli, naive, avg, upar = [], [], [], []
for h in range(8, 0, -1):
    kaat = len(d) - 7 * h
    din = d.index[kaat:kaat + 7]
    asli += d.dabbe[din].tolist()
    naive += F.lag7[din].tolist()
    avg += sikhao(kaat).predict(F.loc[din]).tolist()
    upar += sikhao(kaat, loss="quantile", quantile=Q
                   ).predict(F.loc[din]).tolist()
asli, naive, avg, upar = map(np.array, (asli, naive, avg, upar))

naap = abs(d.dabbe - F.lag7[d.index])[:-56].mean()
print("backtest 8 hafte")
for naam, p in (("seasonal naive", naive), ("lag model", avg)):
    mae = abs(asli - p).mean()
    print(f"{naam:<15} MAE {mae:4.1f}  MASE {mae / naap:.2f}")
print(f"quantile {Q:.2f}")
for naam, p in (("naive", naive), ("lag model", avg), ("quantile", upar)):
    print(f"{naam:<10} roz ka kharcha Rs {kharcha(asli, p):4.0f}, "
          f"maang poori {(p >= asli).mean():.0%} din")

p = sikhao(len(d), loss="quantile", quantile=Q).predict(F.loc[aage])
print("Agla hafta:", ", ".join(f"{t:%a} {v:.0f}" for t, v in zip(aage, p)))
```
Test pehle likha: agar kabhi koi `shift` bhool gaya to test wahi pakad lega. MAE wala number boss ko samjhane ke liye hai, par faisla kharche se hota hai: andaze ke barabar banane se sasta hai thoda zyada banana, kyunki khaali haath lauta grahak mehnga hai. Extra challenge ke liye ek hi table mein teeno mithai rakho, `mithai` column ko category banao aur har shift `groupby("mithai")` ke andar karo, warna laddu ka lag barfi mein chala jayega.
