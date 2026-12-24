### Q48.1
```ml
import numpy as np

x, c = np.array([1, 2, 9, 10.0]), np.array([1, 2.0])
for i in range(1, 5):
    kiska = abs(x[:, None] - c).argmin(1)
    naya = np.array([x[kiska == j].mean() for j in (0, 1)])
    print(f"chakkar {i}: tolian {kiska}, centre {naya}")
    if (naya == c).all(): break
    c = naya
```
Shuruaat kharab thi (dono centre ek hi taraf), phir bhi is chhote data mein sambhal gaya. Bade data mein hamesha nahi sambhalta.
### Q48.2
`(8 - 2) / 8 = 0.75`. Saaf apni toli mein hai.
### Q48.3
```ml
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(0)
umar = np.r_[rng.normal(22, 2, 150), rng.normal(60, 3, 150)]   # 2 toli
kamai = rng.normal(40000, 12000, 300)          # toli se koi rishta nahi
X, asli = np.column_stack([umar, kamai]), np.repeat([0, 1], 150)
for naam, Z in (("bina scale", X),
                ("scale", StandardScaler().fit_transform(X))):
    l = KMeans(2, n_init=10, random_state=0).fit_predict(Z)
    print(f"{naam:<11} milaan {adjusted_rand_score(asli, l):.2f}")
```
Bina scale ke model ne kamai par baanta, kyunki uske number hazaron mein hain. Umar wali asli toli dikhi hi nahi: milaan 0.
### Q48.4
Pehli: "roz ke chhote grahak", unhe combo dikhao taaki bill bada ho. Doosri: "ek baar bada kharch kar ke gaye", wapas bulane ka message. Teesri: "naye achhe grahak", swaagat aur doosre mahine tak dhyan. Naam aise do ki dukaan wala sunte hi samjhe.
### Q48.5
```ml
from sklearn.cluster import DBSCAN, KMeans
from sklearn.datasets import make_moons
from sklearn.metrics import adjusted_rand_score, silhouette_score

X, y = make_moons(300, noise=0.05, random_state=0)
for m in (KMeans(2, n_init=10, random_state=0), DBSCAN(eps=0.2)):
    l = m.fit_predict(X)
    print(f"{type(m).__name__:<7} milaan {adjusted_rand_score(y, l):.2f}"
          f"  silhouette {silhouette_score(X, l):.2f}")
```
Silhouette ne K-Means ko behtar bataya, jabki DBSCAN bilkul sahi tha! Silhouette ko gol, kasi hui toli pasand hai. Ajeeb shakal par us par bharosa mat karo.
### Q49.1
2.5 aur 9 ke beech, jaise 5 par. 6 point, 4 jod ho chuke, to `6 - 4 = 2` toli.
### Q49.2
```ml
import numpy as np
from sklearn.datasets import make_moons
from sklearn.neighbors import NearestNeighbors

rng = np.random.default_rng(0)
M, _ = make_moons(300, noise=0.06, random_state=0)
X = np.r_[M, rng.uniform([-2, -1.5], [3, 2], (20, 2))]
d = NearestNeighbors(n_neighbors=6).fit(X).kneighbors(X)[0][:, -1]
for q in (50, 80, 90, 94, 96, 98, 100):
    print(f"{q:>3}% point ka 6va padosi {np.percentile(d, q):.2f} ke andar")
```
94% point tak doori 0.18 hai, phir seedha 0.49. Kohni 0.18 ke thoda upar: `eps = 0.2`, wahi jo sahi nikla tha. Aakhri kuch percent bhatke hue point hain.
### Q49.3
(a) DBSCAN ya HDBSCAN: ghanapan aur bikhre accident noise. (b) K-Means (ya `MiniBatchKMeans`). (c) Hierarchical: parivaar ka ped hi jawab hai.
### Q49.4
```ml
import numpy as np
from sklearn.mixture import GaussianMixture

rng = np.random.default_rng(0)
x = np.r_[rng.normal(200, 40, 300), rng.normal(500, 100, 200)][:, None]
g = GaussianMixture(2, random_state=0).fit(x)
pakka = g.predict_proba(x).max(1) >= 0.9
print("pakke:", pakka.sum(), "| beech ke:", (~pakka).sum())
print("beech wale kahan:", x[~pakka].min().round(), "se",
      x[~pakka].max().round())
```
Beech wale do ghanti ke milne ki jagah par hain, Rs 278 se 323. In par zabardasti label mat lagao, dono toli wala offer dikha sakte ho.
### Q49.5
Sab ghantiyan gol aur ek jaise phailaav ki, aur har point 100% ek hi toli ka.
### Q50.1
0.50, 0.75, 0.85, 0.93: **4** component.
### Q50.2
```ml
from sklearn.datasets import load_wine
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

d = load_wine()
for naam, X in (("bina scale", d.data),
                ("scale", StandardScaler().fit_transform(d.data))):
    p = PCA(2).fit(X)
    i = abs(p.components_[0]).argmax()
    print(f"{naam:<11} pehla component {p.explained_variance_ratio_[0]:.1%}"
          f", sabse zyada: {d.feature_names[i]}")
```
Bina scale proline ne sab kha liya, kyunki uske number sainkdon mein hain. 99.8% dekh kar khush mat ho: yeh sirf ek feature hai. Scale ke baad 36.2%, asli mel.
### Q50.3
```ml
import numpy as np
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA

X = load_digits().data
p = PCA(20, random_state=0).fit(X)
rng = np.random.default_rng(0)
def chook(A):
    return ((A - p.inverse_transform(p.transform(A))) ** 2).mean(1)
print("asli digit  :", chook(X).mean().round(1))
print("phenta hua  :", chook(rng.permuted(X, axis=1)).mean().round(1))
```
Phenti photo ki galti kai guna zyada. PCA ne "digit kaise dikhte hain" seekha, jo waisa nahi woh wapas nahi banta. Yeh bhi anomaly detection hai (Chapter 66 mein autoencoder isi khayal par).
### Q50.4
Leakage: dishayein test rows dekh kar bani. Asar aksar chhota hota hai, par number imaandaar nahi raha. Pehle baanto, PCA pipeline mein.
### Q50.5
Nahi. 8 feature kam hi hain, tree ek-ek feature par sawaal karta hai aur PCA unhe mila kar matlab bhi mita deta hai. SHAP mein "component 3" kisi ko samajh nahi aayega.
### Q51.1
(a) Jhooth. (b) Jhooth, zaroori nahi. (c) Jhooth, axis ka koi matlab nahi. (d) Sach.
### Q51.2
```ml
from sklearn.datasets import load_digits
from sklearn.manifold import TSNE, trustworthiness

X, y = load_digits(return_X_y=True)
X, y = X[:400], y[:400]
for seed in (0, 1):
    Z = TSNE(init="random", random_state=seed, n_jobs=2).fit_transform(X)
    print(f"seed {seed}: 0 ka beech {Z[y == 0].mean(0).round(0)}, "
          f"padosi bache {trustworthiness(X, Z):.2f}")
```
Jhund nakshe ke doosre kone mein chala gaya, par padosi wahi rahe. Isliye "upar daayein wala jhund" jaisi baat ka koi matlab nahi. sklearn ka default `init="pca"` jagah ko zyada sthir rakhta hai.
### Q51.3
UMAP (`transform` hai) ya PCA (sabse seedha aur hamesha same). t-SNE nahi, uske sklearn wale roop mein naye point ka raasta hi nahi.
### Q51.4
10,000 rows ka namoona, `StandardScaler`, `PCA(50)`, phir `TSNE(perplexity=30)` aur ek baar 50 par. Rang mein label ya koi zaroori feature bharo.
### Q51.5
(1) Wahi toli asli/PCA data par clustering se bhi banti hai? (2) Alag seed, alag perplexity aur 70% data par tikti hai? Aur ek sawaal: har segment ke saath kya **alag** karoge?
### Q52.1
```ml
import numpy as np

x = np.array([10, 11, 9, 10, 5000])
print("z:", ((x - x.mean()) / x.std()).round(2))
mid = np.median(x); mad = np.median(abs(x - mid))
print("robust z:", (0.6745 * (x - mid) / mad).round(1).tolist())
```
5000 ka z sirf 2.0! 5 point mein z is se upar ja hi nahi sakta, kyunki woh khud std ko phula deta hai. 3 ki had se kabhi nahi pakda jayega. Robust z ne hazaron mein bataya.
### Q52.2
```ml
import numpy as np
from sklearn.ensemble import IsolationForest

X = np.random.default_rng(0).normal(size=(1000, 3))    # koi ajeeb nahi
for c in (0.01, 0.05, 0.2):
    p = IsolationForest(contamination=c, random_state=0).fit_predict(X)
    print(f"contamination {c}: {(p == -1).sum()} ko ajeeb bola")
```
Data mein kuch ajeeb nahi tha, phir bhi jitna maanga utna de diya.
### Q52.3
```ml
import numpy as np
from sklearn.neighbors import LocalOutlierFactor

rng = np.random.default_rng(0)
theek = rng.normal(size=(500, 2))              # sirf theek data
m = LocalOutlierFactor(n_neighbors=20, novelty=True).fit(theek)
print(m.predict([[0, 0], [1, -1], [6, 6]]), "(1 = theek, -1 = naya)")
```
`novelty=True` ke saath `predict` sirf naye data par chalao, training rows par nahi.
### Q52.4
Score se roz ke top 20 lo, saath mein 20 random reading bhi. Engineer ko bina bataye dono dikhao. Do hafte mein: top wale mein kitne sach (precision@20) vs random mein kitne. Saath mein kuch purani pata kharabi aur haath se banayi kharabi daal kar dekho ki upar aati hain. Yahi label agle model ka khazana hain.
### Q52.5
```ml
import numpy as np
import pandas as pd

rng = np.random.default_rng(0)
d = pd.DataFrame({"din": np.arange(140) % 7})
d["bikri"] = np.where(d.din == 6, 300, 100) + rng.normal(0, 10, 140)
d.loc[80, "bikri"] = 290                       # aam din, ravivar jaisi

def rz(s):
    mad = (s - s.median()).abs().median()
    return 0.6745 * (s - s.median()) / mad

print("sirf range se: 290 kya sabse bada hai?", d.bikri.max() == 290)
z = d.groupby("din").bikri.transform(rz)
print("din ke hisaab se:", z[z.abs() > 5].round(0).to_dict())
```
290 kul data mein aam number hai, ravivar ko roz hota hai. Par us din ke hisaab se bahut ajeeb. Isse **contextual anomaly** kehte hain.
### Q53.1
Support `100/1000 = 0.10`. Confidence `100/400 = 0.25`. Lift `0.25 / 0.20 = 1.25`. Halka sa rishta.
### Q53.2
```ml
niyam = [({"bread"}, "anda", 1.9), ({"chawal"}, "dal", 2.2),
         ({"chawal", "doodh"}, "dal", 2.25), ({"chai"}, "biscuit", 1.6)]

def salah(tokri, kitni=2):
    """Jo pehle se tokri mein hai woh mat batao; best lift pehle."""
    best = {}
    for agar, phir, lift in niyam:
        if agar <= tokri and phir not in tokri:
            best[phir] = max(lift, best.get(phir, 0))
    return sorted(best, key=best.get, reverse=True)[:kitni]

print(salah({"chawal", "doodh", "chai"}))
print(salah({"chawal", "dal"}))
```
Doosri tokri mein dal pehle se hai, to khaali list. Kuch na bolna faaltu bolne se behtar.
### Q53.3
Nahi. Thaili 95% log waise hi lete hain, `x` se koi farak nahi.
### Q53.4
5 bill kismat ho sakte hain. Zyada mahine ka data jodo, agle mahine ke bill par dobara jaancho, aur jitni jodiyan jaanchi us hisaab se p-value sakht karo. Tab tak faisla mat lo.
### Q53.5
(1) Cheezon ko category mein jodo: "mehnga chocolate" sab brand mila kar. (2) Mehngi cheezon ke liye alag, neechi support ki had, ya support ki jagah kamai (rupaye) se chhaanto.
### R9.1
Paas wale centre se jodo, centre ko beech mein lao. Kamzori: `k` batana padta hai, gol toli maanta hai, outlier aur kharab shuruaat se bigadta hai (koi do).
### R9.2
HDBSCAN ya DBSCAN. Percent chahiye to GMM.
### R9.3
PCA `y` nahi dekhta. Jawab kam phailaav wale feature mein tha aur woh phenk diya gaya.
### R9.4
Nahi pakka. t-SNE door ki doori sahi nahi rakhta. Asli data mein doori naapo.
### R9.5
Feature banao, robust z aur Isolation Forest se score, roz ke top 20-50 insaan ko dikhao, label jama karo, precision@k likho. Label aate hi supervised model.
### R9.6
`0.8 / 0.85 = 0.94`. 1 se kam: saath hone ki khaas wajah nahi, balki thoda kam.
### R9.7
K-Means, DBSCAN, PCA: haan (units alag hon to). Isolation Forest: nahi, woh ek-ek feature ko random had par kaatta hai.
### P9
```ml fig
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

rng = np.random.default_rng(5)                 # banaya hua data
rows = []
def toli(ids, din_beech, bill, raat, chhod_gaye=0):
    for g in ids:
        t = chhod_gaye + rng.exponential(din_beech)
        while t < 365:                         # t = kitne din pehle
            rows.append((g, t, rng.lognormal(np.log(bill), 0.4),
                         rng.random() < raat))
            t += rng.exponential(din_beech)
toli(range(0, 150), 6, 900, 0.1)               # har hafte ka ration
toli(range(150, 400), 15, 150, 0.8)            # raat ka chhota order
toli(range(400, 550), 12, 500, 0.2, 150)       # chhod kar chale gaye
toli(range(550, 555), 0.7, 9000, 0.5)          # shayad dukaandaar
b = pd.DataFrame(rows, columns=["grahak", "din_pehle", "rupaye", "raat"])

g = b.groupby("grahak").agg(
    aakhri=("din_pehle", "min"), kitne=("rupaye", "size"),
    average_bill=("rupaye", "mean"), raat=("raat", "mean"))
g["kul"] = b.groupby("grahak").rupaye.sum()
print(len(b), "bill,", len(g), "grahak")

taiyaar = make_pipeline(FunctionTransformer(np.log1p), StandardScaler())
feat = ["aakhri", "kitne", "average_bill", "raat"]
Z = taiyaar.fit_transform(g[feat])

iso = IsolationForest(n_estimators=300, random_state=0).fit(Z)
g["ajeeb"] = -iso.score_samples(Z)
top = g.nlargest(5, "ajeeb")
print("sabse ajeeb 5:", sorted(top.index.tolist()))
print("  inki kharid kul ka", f"{top.kul.sum() / g.kul.sum():.0%}")
s = g.drop(top.index).copy()
Z = taiyaar.fit_transform(s[feat])

for k in range(2, 7):
    l = KMeans(k, n_init=10, random_state=0).fit_predict(Z)
    ari = []
    for r in range(5):
        j = np.random.default_rng(r).choice(len(Z), len(Z) * 7 // 10, False)
        m = KMeans(k, n_init=10, random_state=r).fit(Z[j])
        ari.append(adjusted_rand_score(l, m.predict(Z)))
    print(f"k={k} silhouette {silhouette_score(Z, l):.2f}  "
          f"tikaau {np.mean(ari):.2f}  sabse chhoti toli "
          f"{np.bincount(l).min()}")

s["toli"] = KMeans(3, n_init=10, random_state=0).fit_predict(Z)
t = s.groupby("toli")[feat].median().round(1)
t["log"] = s.toli.value_counts()
t["kul_hissa"] = (s.groupby("toli").kul.sum() / s.kul.sum()).round(2)
naam = {t.average_bill.idxmax(): "ration wale",
        t.raat.idxmax(): "raat wale", t.aakhri.idxmax(): "ja chuke"}
t.index = [naam[i] for i in t.index]
print(t.to_string())

P = PCA(2, random_state=0)
xy = P.fit_transform(Z)
print("2D mein bacha:", f"{P.explained_variance_ratio_.sum():.0%}")
plt.figure(figsize=(5.2, 3.6))
for i, n in naam.items():
    plt.scatter(*xy[s.toli == i].T, s=9, label=n)
plt.xlabel("PCA 1"); plt.ylabel("PCA 2"); plt.legend()
```
Kya seekha:

- Isolation Forest ke upar ke 5 theek wahi 5 bade kharidaar hain. Woh "kharab" nahi, sabse keemti hain: poori kharid ka 69%! Shayad khud dukaandaar hain. Unhe alag rakho, alag se baat karo.
- `k=3`: silhouette sabse oonchi (0.71) aur tikaau 1.00. `k=4` aur `k=5` bhi tikaau 1.00 hain, isliye sirf tikaau dekh kar faisla nahi hota.
- Kaam: "ration wale" (paisa ka 78%) ko har hafte ki list yaad dilao. "Raat wale" ko raat 9 baje chhote combo. "Ja chuke" ko ek message, aur poochho kyun gaye.
- Naapna: har toli mein se aadhe log random chuno, unhe message, baaki ko nahi. Farak dekho (Chapter 72).
- "Toli 0" agle mahine "toli 2" ho sakti hai. Isliye naam number se nahi, median ke niyam se diya.

Asli data mein toliyan itni saaf nahi hongi. Yahan humne khud alag banayi thi.
