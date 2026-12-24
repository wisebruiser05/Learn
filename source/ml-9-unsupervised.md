# Part 9: Unsupervised, bina jawab ke seekhna

## 48. K-Means: teen matke, sahi jagah

### Kahani
Gaon mein teen matke rakhne hain taaki sabko paani paas mile. Pehle teen jagah andaze se rakh do. Har ghar apne sabse paas wale matke se jud gaya. Ab har matka apne gharon ke theek beech mein khiska do. Kuch gharon ka paas wala matka badal gaya? Phir se. Jab kuch na badle, ruk jao.

### Matlab kya hai
Ab tak har row ka jawab pata tha. **Unsupervised** mein jawab hota hi nahi, sirf data. Hum usme shakal dhoondte hain.

- **Clustering** = ek jaise cheezon ki toliyan banana.
- **K-Means** = upar wali matke ki kahani. `k` = kitni toli, yeh tum batate ho.
- **Centroid** = toli ka beech (average).
- **Inertia** = har point ki apne centroid se doori ke square ka jod. Kam = kasi hui toli.
- **k-means++** = shuru ki jagah samajh kar chunna: pehle ek random, phir jo sabse door hain unhe zyada mauka.
- **Elbow** (kohni) = `k` badhate jao, inertia girti jaati hai. Jahan girna achanak dheema ho, wahan kohni.
- **Silhouette** = har point: apni toli mein kitna paas (`a`), doosri sabse paas wali toli se kitna door (`b`). `(b - a) / max(a, b)`. 1 = saaf toli, 0 = beech mein, minus = shayad galat toli.

### Code
Matke wali kahani, NumPy mein:

```ml
import numpy as np
from sklearn.cluster import KMeans
from sklearn.datasets import make_blobs

X, asli = make_blobs(300, centers=[[0, 0], [5, 0], [2.5, 4]],
                     cluster_std=0.9, random_state=0)

def kmeans(X, k, seed):
    rng = np.random.default_rng(seed)
    c = X[rng.choice(len(X), k, replace=False)]        # shuru: k point
    for kadam in range(100):
        d = ((X[:, None] - c) ** 2).sum(axis=2)        # har jodi ki doori
        kiska = d.argmin(axis=1)                       # 1. paas wala
        naya = np.array([X[kiska == j].mean(0) if (kiska == j).any()
                         else c[j] for j in range(k)]) # 2. beech mein aao
        if np.allclose(naya, c):
            break
        c = naya
    return c, kiska, d.min(axis=1).sum(), kadam

c, kiska, inertia, kadam = kmeans(X, 3, seed=0)
print("ruka:", kadam, "kadam par | inertia", inertia.round(1))
print("centre:", c[np.argsort(c[:, 0])].round(1).tolist())
km = KMeans(3, n_init=10, random_state=0).fit(X)
print("sklearn inertia:", round(km.inertia_, 1))
```

Shuru ki jagah kitni zaroori hai? 8 toliyan, 30 baar chalao:

```ml
import numpy as np
from sklearn.cluster import KMeans
from sklearn.datasets import make_blobs

X, _ = make_blobs(600, centers=8, cluster_std=0.6, random_state=3)

def plus_plus(X, k, rng):
    c = [X[rng.integers(len(X))]]
    while len(c) < k:                          # door wale ko zyada mauka
        d = ((X[:, None] - np.array(c)) ** 2).sum(2).min(1)
        c.append(X[rng.choice(len(X), p=d / d.sum())])
    return np.array(c)

for naam in ("random", "k-means++"):
    r = []
    for seed in range(30):
        rng = np.random.default_rng(seed)
        c = (plus_plus(X, 8, rng) if naam == "k-means++"
             else X[rng.choice(len(X), 8, replace=False)])
        r.append(KMeans(8, init=c, n_init=1).fit(X).inertia_)
    r = np.array(r)
    print(f"{naam:<10} sabse achha {r.min():.0f}, average {r.mean():.0f}, "
          f"sahi jawab {(r < r.min() * 1.02).sum()}/30 baar")
```

`k` kaise chunein:

```ml fig
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.datasets import make_blobs
from sklearn.metrics import silhouette_score

X, _ = make_blobs(500, centers=[[0, 0], [5, 0], [2.5, 4], [8, 5]],
                  cluster_std=0.9, random_state=0)
ks = range(2, 9)
inertia, sil = [], []
for k in ks:
    km = KMeans(k, n_init=10, random_state=0).fit(X)
    inertia.append(km.inertia_)
    sil.append(silhouette_score(X, km.labels_))
    print(f"k={k}: inertia {km.inertia_:6.0f}  silhouette {sil[-1]:.2f}")
fig, (a, b) = plt.subplots(1, 2, figsize=(8, 3))
a.plot(ks, inertia, "o-"); a.set(xlabel="k", title="inertia (kohni)")
b.plot(ks, sil, "o-"); b.set(xlabel="k", title="silhouette")
```

Asli kaam: grahakon ko toliyon mein baantna. **RFM** = kitne din pehle aaya (Recency), kitni baar (Frequency), kitna kharch (Money):

```ml
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

rng = np.random.default_rng(0)                 # banaye hue grahak
def toli(n, din, baar, kharcha):               # Recency, Frequency, Money
    return pd.DataFrame({"kitne_din_pehle": rng.gamma(4, din / 4, n),
                         "kitni_baar": rng.poisson(baar, n) + 1,
                         "kul_kharcha": rng.lognormal(np.log(kharcha),
                                                      0.4, n)})
d = pd.concat([toli(300, 10, 20, 15000), toli(500, 25, 4, 2000),
               toli(200, 180, 3, 1800)], ignore_index=True)

taiyaar = make_pipeline(FunctionTransformer(np.log1p), StandardScaler())
Z = taiyaar.fit_transform(d)
km = KMeans(3, n_init=10, random_state=0).fit(Z)
t = d.groupby(km.labels_).median().round(0).astype(int)
t["log"] = np.bincount(km.labels_)
print(t.sort_values("kul_kharcha", ascending=False).to_string())

milaan = []                                    # kya groups tikte hain?
for s in range(10):
    j = np.random.default_rng(s).choice(len(Z), 700, replace=False)
    dusra = KMeans(3, n_init=10, random_state=s).fit(Z[j])
    milaan.append(adjusted_rand_score(km.labels_, dusra.predict(Z)))
print("70% data par dobara, milaan:", np.mean(milaan).round(2))
```

### Line by line
- Do hi kadam hain: "paas wala chuno" aur "beech mein aao". 4 kadam par ruk gaya, aur sklearn ka inertia bhi wahi 477.7.
- Random shuruaat: 30 mein se sirf 3 baar sahi jawab, average inertia 1353 jabki sabse achha 399. K-Means kabhi-kabhi galat jagah **atak** jaata hai.
- k-means++ ka average 514, bahut behtar, par sahi sirf 7 baar. Isliye `n_init=10` likho: das baar chalao, sabse achha rakho. sklearn ka default (`"auto"`) k-means++ ke saath sirf ek baar chalata hai.
- Kohni 4 par saaf hai: 2016 se 773, phir 685. Silhouette bhi 4 par sabse oonchi (0.65). Humne 4 toli hi banayi thi. Asli data mein itna saaf kam hi milta hai.
- Inertia akela mat dekho: woh `k` badhane par ghatti hi rehti hai.
- RFM mein pehle `log` (kharcha ek taraf bahut khincha hota hai), phir scale. K-Means doori par chalta hai, Chapter 36 wali baat.
- Table padho aur **naam do**: pehli toli 9 din pehle aayi, 21 baar, Rs 15,817 = "pakke grahak". Doosri kabhi-kabhi aane wale. Teesri 161 din se gayab = "ja chuke". Number wali toli kisi ke kaam ki nahi, naam wali hai.
- Aakhri line: 70% data par dobara banayi, toliyan bilkul wahi (1.0). Asli data mein yeh number neeche aaye, jaise 0.5, to toliyan kismat ki hain, unpar marketing ka paisa mat lagao.

K-Means ki **had**: woh gol, lagbhag barabar phailaav wali toli maan kar chalta hai. Lambi, chaand jaisi ya bahut alag ghanepan wali toli mein galat hota hai. Outlier centroid ko kheench lete hain. Aur woh hamesha `k` toli dega, chahe data mein ek bhi na ho.

### Galti mat karna
"Silhouette 0.65 hai, isliye toliyan sach hain." Toli sach tab hai jab usse koi **kaam** alag ho. Do toli ko ek hi message bhejna hai to do toli ka kya fayda? `k` chunte waqt marketing team se bhi poochho ki woh kitni toli sambhal sakti hai.

### Yaad rakho
Paas wala chuno, beech mein aao, dohrao. Scale karo, kai baar shuru karo, toli ko naam do, aur jaancho ki tikti hai.

### Practice
Q48.1 Point 1, 2, 9, 10. Shuru ke centre 1 aur 2. Haath se chalao jab tak ruk na jaye.
Q48.2 Ek point: apni toli se average doori 2, sabse paas wali doosri toli se 8. Silhouette?
Q48.3 Umar (saal) aur kamai (rupaye) par K-Means, bina scale aur scale ke saath. Asli toli umar mein hai. Kya hua?
Q48.4 Teen toli ki median: (2 din, 30 baar, Rs 200), (100 din, 1 baar, Rs 8000), (5 din, 3 baar, Rs 5000). Naam do aur ek-ek kaam batao.
Q48.5 `make_moons` par K-Means aur DBSCAN. Asli group se milaan aur silhouette dono dekho. Kaunsa naap jhooth bola?

## 49. Hierarchical, DBSCAN, GMM: toli banane ke aur tareeke

### Kahani
Mele mein log khade hain. Ek tareeka: sabse paas ke do log haath pakdein, phir paas ki toliyan, ant mein poora mela ek zanjeer. Doosra: jahan bheed ghani hai wahi toli, akela khada aadmi kisi ka nahi. Teesra: "yeh aadmi 70% cricket wali toli ka, 30% kabaddi wali ka". Teeno sahi hain, sawaal alag hai.

### Matlab kya hai

| Tareeka | Khayal | k batana? | Akele point |
|---|---|---|---|
| **Hierarchical** (agglomerative) | paas ke jodte jao | baad mein kaato | kisi toli mein aa jaate hain |
| **DBSCAN** | ghani jagah = toli | nahi | **noise** (-1) |
| **HDBSCAN** | DBSCAN, par alag ghanepan bhi | nahi | noise (-1) |
| **GMM** (Gaussian Mixture) | kai ghantiyan mili hui, chance mein jawab | haan | kam chance |

- **Dendrogram** = judne ka ped. Oonchai = kitni doori par jude. Kahin bhi kaato, utni toli.
- **Linkage** = do toli ki doori kaise naapein: **single** (sabse paas ke do), **complete** (sabse door ke do), **average**, **ward** (jodne se phailaav kitna badha).
- **eps** = padosi ki had. **min_samples** = bheed kehne ke liye kitne log.
- **Core point** = jiske `eps` ke andar `min_samples` log hon (khud ko mila kar).
- **EM** = GMM seekhne ka tareeka. E: har point kis ghanti ka, kitne percent? M: un percent se ghantiyan dobara naapo. K-Means ka naram roop.

### Code
Hierarchical haath se, 5 point:

```ml
import numpy as np
from scipy.cluster.hierarchy import linkage

x = np.array([1, 2, 6, 7, 15.0])
naam = ["A", "B", "C", "D", "E"]
toli = [[i] for i in range(5)]
print("haath se (average linkage):")
while len(toli) > 1:
    best = min(((np.mean([abs(x[i] - x[j]) for i in a for j in b]), p, q)
                for p, a in enumerate(toli) for q, b in enumerate(toli)
                if p < q))
    d, p, q = best
    print(f"  {'+'.join(naam[i] for i in toli[p]):<7} aur "
          f"{'+'.join(naam[i] for i in toli[q]):<4} doori {d:.2f}")
    toli[p] += toli.pop(q)
print("scipy ki doori:", linkage(x[:, None], "average")[:, 2].round(2))
```

Dendrogram, aur linkage badalne ka asar:

```ml fig
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import dendrogram, linkage
from sklearn.cluster import AgglomerativeClustering
from sklearn.datasets import load_iris, make_moons
from sklearn.metrics import adjusted_rand_score

X, y = load_iris(return_X_y=True)
chhota = X[::6]                                # 25 phool
plt.figure(figsize=(6.5, 3))
dendrogram(linkage(chhota, "ward"), color_threshold=4)
plt.ylabel("kitni doori par jude")

M, my = make_moons(300, noise=0.05, random_state=0)
print("asli group se milaan (1 = poora):")
for l in ("ward", "average", "complete", "single"):
    a = AgglomerativeClustering(3, linkage=l).fit_predict(X)
    b = AgglomerativeClustering(2, linkage=l).fit_predict(M)
    print(f"  {l:<9} iris {adjusted_rand_score(y, a):.2f}   "
          f"chaand {adjusted_rand_score(my, b):.2f}")
```

DBSCAN haath se, chaand ke data aur 20 bhatke hue point par:

```ml
import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.datasets import make_moons
from sklearn.metrics import adjusted_rand_score

rng = np.random.default_rng(0)
M, y = make_moons(300, noise=0.06, random_state=0)
X = np.r_[M, rng.uniform([-2, -1.5], [3, 2], (20, 2))]    # 20 bhatke hue

def dbscan(X, eps, min_samples):
    d = np.sqrt(((X[:, None] - X) ** 2).sum(2))
    padosi = [np.flatnonzero(r <= eps) for r in d]        # khud bhi
    core = np.array([len(p) >= min_samples for p in padosi])
    label, naya = np.full(len(X), -1), 0                  # -1 = shor
    for i in range(len(X)):
        if label[i] != -1 or not core[i]: continue
        kaam = [i]; label[i] = naya
        while kaam:                                       # bheed failti hai
            p = kaam.pop()
            if not core[p]: continue
            for q in padosi[p]:
                if label[q] == -1:
                    label[q] = naya; kaam.append(q)
        naya += 1
    return label

a = dbscan(X, 0.2, 6)
b = DBSCAN(eps=0.2, min_samples=6).fit_predict(X)
print("haath aur sklearn ka milaan:", adjusted_rand_score(a, b))
for eps in (0.05, 0.1, 0.2, 0.5):
    l = DBSCAN(eps=eps, min_samples=6).fit_predict(X)
    print(f"eps {eps:<5} group {l.max() + 1:>2}  shor {(l == -1).sum():>3}  "
          f"chaand se milaan {adjusted_rand_score(y, l[:300]):.2f}")
```

Chaaron ek saath, alag-alag ghanepan wale data par:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from sklearn.cluster import DBSCAN, HDBSCAN, KMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.mixture import GaussianMixture

rng = np.random.default_rng(1)
X = np.r_[rng.normal([0, 0], 0.15, (150, 2)),              # ghana
          rng.normal([5, 5], 1.0, (150, 2)),               # phaila hua
          rng.normal(0, 1, (150, 2)) * [3, 0.3] + [4, -2]] # lamba
y = np.repeat([0, 1, 2], 150)
models = {"KMeans": KMeans(3, n_init=10, random_state=0),
          "DBSCAN 0.3": DBSCAN(eps=0.3, min_samples=8),
          "HDBSCAN": HDBSCAN(min_cluster_size=20),
          "GMM": GaussianMixture(3, n_init=5, random_state=0)}
fig, ax = plt.subplots(1, 4, figsize=(10, 2.7), sharey=True)
for a, (naam, m) in zip(ax, models.items()):
    l = m.fit_predict(X)
    a.scatter(*X[l >= 0].T, c=l[l >= 0], s=5, cmap="viridis")
    a.scatter(*X[l < 0].T, s=8, color="red", marker="x"); a.set_title(naam)
    print(f"{naam:<11} group {len(set(l) - {-1})}, shor {(l < 0).sum():>3}, "
          f"milaan {adjusted_rand_score(y, l):.2f}")
```

EM haath se:

```ml
import numpy as np
from sklearn.mixture import GaussianMixture

rng = np.random.default_rng(0)                 # do tarah ke grahak
x = np.r_[rng.normal(200, 40, 300), rng.normal(500, 100, 200)]
m, s, p = np.array([100., 600.]), np.array([100., 100.]), np.array([.5, .5])
for i in range(1, 101):
    # E: har point kis ghanti ka, kitne percent
    g = p * np.exp(-0.5 * ((x[:, None] - m) / s) ** 2) / s
    g /= g.sum(1, keepdims=True)
    # M: un percent se ghantiyan dobara naapo
    w = g.sum(0)
    m = (g * x[:, None]).sum(0) / w
    s = np.sqrt((g * (x[:, None] - m) ** 2).sum(0) / w)
    p = w / len(x)
    if i in (1, 5, 100):
        print(f"chakkar {i:>3}: average {m.round(0)}, std {s.round(0)}, "
              f"hissa {p.round(2)}")
g = GaussianMixture(2, random_state=0).fit(x[:, None])
j = g.means_.ravel().argsort()
print("sklearn     : average", g.means_.ravel()[j].round(0))
print("Rs 320 wala:", g.predict_proba([[320]])[0, j].round(2))
print("BIC:", {k: round(GaussianMixture(k, random_state=0)
                        .fit(x[:, None]).bic(x[:, None])) for k in (1, 2, 3)})
```

### Line by line
- A-B 1 par jude, C-D 1 par, dono toli 5 par, aur E akela 11 par. Badi chhalaang (5 se 11) kehti hai ki E alag hai. scipy ki doori wahi.
- Graph mein 25 phool. Upar neeli line 13 ke upar jaati hai: do hisse bahut alag hain. Neeche wale 4.4 par bante hain. Kahan kaatna hai, yeh tum tay karte ho.
- Iris (gol toli) par average aur ward achhe, single kamzor. Chaand par ulta: single 1.00. Single linkage zanjeer banata jaata hai, isliye lambi shakal pakadta hai, par ek do shor point do toliyon ko bhi jod dete hain.
- DBSCAN ka haath wala aur sklearn wala poora same. Do chaand, aur bhatke hue zyada tar noise.
- `eps` ka khel dekho: 0.05 par 312 point shor, 0.1 par 13 tukde, 0.2 par bilkul sahi, 0.5 par sab ek toli. Bahut naazuk button hai. Chunne ka tareeka Q49.2 mein.
- Teesre data mein ek toli ghani, ek phaili, ek lambi. K-Means ne lambi toli ko do mein baant diya. DBSCAN ko ek hi `eps` sab par nahi baitha: 226 point shor. HDBSCAN ne har toli ka apna ghanapan samjha (0.92), kinare ke 29 ko shor bola.
- GMM ne 1.00 diya. Par dhyan do: data humne ghantiyon se hi banaya tha, yaani GMM ke ghar ka maidan. Asli data mein aisa waada nahi.
- EM mein pehle chakkar se hi average 203 aur 511 par aa gaye, 5 ke baad badlaav na ke barabar. Rs 320 wala grahak: 15% pehli toli, 85% doosri. K-Means aisa bata hi nahi sakta.
- **BIC** = fit kitna achha, minus zyada ghantiyon ki saza. Kam = achha. 2 par sabse kam.

Kaunsa chunein: gol toli aur bahut rows: K-Means. Shakal ajeeb, shor zyada: HDBSCAN. Percent chahiye: GMM. Rishte ka ped dikhana hai aur rows kuch hazaar tak: hierarchical (woh har jodi ki doori rakhta hai, memory rows ke square se badhti hai).

### Galti mat karna
DBSCAN ka noise (-1) ek toli samajh kar uska average nikaalna. Woh toli nahi, bache hue log hain. Aur DBSCAN mein `predict` nahi hota: naye grahak ke liye alag tareeka sochna padega (jaise sabse paas wale core point ki toli).

### Yaad rakho
Gol = K-Means. Ajeeb shakal + shor = (H)DBSCAN. Percent = GMM. Ped = hierarchical.

### Practice
Q49.1 Dendrogram mein judne ki doori: 1, 1, 2, 2.5, 9. Kul 6 point. Kahan kaatoge, kitni toli?
Q49.2 `eps` chunne ke liye har point ke 6ve padosi ki doori nikaalo. Kahan achanak badhti hai?
Q49.3 Tareeka chuno: (a) sheher mein accident ki ghani jagah, (b) 10 lakh grahak 5 toli mein, (c) 40 bhashaon ka parivaar.
Q49.4 GMM se sirf woh grahak alag karo jinka chance kisi bhi toli mein 90% se kam hai. Woh kahan baithe hain?
Q49.5 K-Means GMM ka khaas roop hai. Kaunsi do baatein maan leta hai?

## 50. PCA: parchhai se pehchano

### Kahani
Haath se deewar par parchhai banao. Haathi ki parchhai saamne se dekho to gola, bagal se dekho to soond, pair, poonch sab dikhe. Cheez wahi, bas sahi **disha** se dekha. PCA data ki sabse zyada batane wali parchhai dhoondta hai.

### Matlab kya hai
- **Dimensionality reduction** = bahut se feature ki jagah kuch.
- **Variance** = phailaav. PCA maan leta hai ki jahan phailaav zyada, wahan baat zyada.
- **Component** = nayi disha, purane feature ka mel. Pehli disha mein sabse zyada phailaav, doosri usse 90 degree par, aur aage aise hi.
- **Explained variance ratio** = har disha kul phailaav ka kitna hissa sambhalti hai.
- **SVD** = matrix ko todne ka tareeka jisse dishayein seedhi mil jaati hain (Chapter 5 ke eigenvector wahi hain).
- **Reconstruction** = kam number se purana data wapas banana. Kuch khota hai.

### Code
Kad aur wajan, do number ki jagah ek:

```ml
import numpy as np
from sklearn.decomposition import PCA

rng = np.random.default_rng(0)                 # 200 bachche
kad = rng.normal(140, 10, 200)                 # cm
wajan = 0.9 * (kad - 140) + 35 + rng.normal(0, 3, 200)
X = np.column_stack([kad, wajan])

Z = X - X.mean(0)                              # 1. beech ko zero par
U, S, Vt = np.linalg.svd(Z, full_matrices=False)       # 2. SVD
var = S ** 2 / (len(X) - 1)
print("disha 1:", Vt[0].round(2), "| disha 2:", Vt[1].round(2))
print("hissa  :", (var / var.sum()).round(3))
naya = Z @ Vt[0]                               # 3. do number ki jagah ek
wapas = np.outer(naya, Vt[0]) + X.mean(0)      # 4. wapas do
print("pehla bachcha:", X[0].round(1), "->", naya[0].round(1), "->",
      wapas[0].round(1))

p = PCA(2).fit(X)
print("sklearn hissa:", p.explained_variance_ratio_.round(3))
print("wahi disha:", np.allclose(abs(p.components_), abs(Vt)))
```

Haath ke likhe digit, 64 number:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline

X, y = load_digits(return_X_y=True)
X = X / 16
p = PCA().fit(X)
jod = p.explained_variance_ratio_.cumsum()
for h in (0.5, 0.8, 0.9, 0.95):
    print(f"{h:.0%} variance ke liye {np.searchsorted(jod, h) + 1} of 64")
for k in (2, 10, 30, 64):
    s = cross_val_score(make_pipeline(
        PCA(k, random_state=0), LogisticRegression(max_iter=1000)), X, y,
        cv=3)
    print(f"{k:>2} component: accuracy {s.mean():.3f}")

fig, ax = plt.subplots(1, 5, figsize=(8, 2))
for a, k in zip(ax, (1, 5, 15, 30, 64)):
    q = PCA(k, random_state=0).fit(X)
    a.imshow(q.inverse_transform(q.transform(X[:1])).reshape(8, 8),
             cmap="gray_r"); a.set_title(f"{k} number"); a.axis("off")
```

Aur jab PCA nuksaan karta hai:

```ml
import numpy as np
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline

rng = np.random.default_rng(0)
y = np.tile([0, 1], 250)
X = np.column_stack([rng.normal(0, 10, 500), rng.normal(0, 8, 500),
                     y + rng.normal(0, 0.3, 500)])     # jawab chhote mein
print("variance:", X.var(0).round(1))
for k in (2, 3):
    m = make_pipeline(PCA(k), LogisticRegression())
    print(f"PCA({k}): variance bacha "
          f"{PCA(k).fit(X).explained_variance_ratio_.sum():.1%}, accuracy "
          f"{cross_val_score(m, X, y, cv=5).mean():.2f}")
```

### Line by line
- Kad aur wajan saath badhte hain. Disha 1 dono ka mel hai (0.73 aur 0.68) aur 97% phailaav akele sambhalti hai. Ise "bada bachcha" keh sakte ho.
- Nishaan minus hai, koi baat nahi: disha ulti bhi ho sakti hai. Isliye tulna `abs` se ki. Alag version mein nishaan badal bhi sakta hai, uspar logic mat likho.
- Pehla bachcha: (141.3, 34.1) ek number -0.3 ban gaya, wapas (140.4, 35.1). Thoda khoya, zyada bacha.
- Digits: 64 mein se 21 disha mein 90% phailaav. 30 component par accuracy 0.929, poore 64 par 0.932. Aadhe se kam number, lagbhag wahi kaam.
- Photo mein: 1 number se sirf dhabba, 5 se zero ki shakal aane lagi, 30 par asli ke bahut paas.
- PCA pipeline ke **andar** hai, taaki test fold se disha na seekhe.
- Aakhri code sabse zaroori: do bekaar feature ka phailaav bada, kaam wale ka chhota. PCA(2) ne 99.8% variance bacha li aur jawab phenk diya: accuracy 0.53, yaani tukka! **Zyada variance matlab zyada kaam ka, yeh sach nahi.** PCA ne `y` dekha hi nahi tha.

Upar ke code mein humne scale nahi kiya. Scale karte to teeno barabar hote. Isliye niyam: units alag hon to pehle `StandardScaler`. Photo ke pixel jaise ek hi unit wale mein zaroori nahi.

**Kab use karein:** bahut jude hue feature, KNN ya clustering se pehle, 2D graph, data chhota karke bachana, shor kam karna. **Kab nahi:** tree/boosting se pehle (unhe aam taur par madad nahi milti), jab har feature ka matlab samjhana ho, ya rishta mudta hua ho (PCA sirf seedhi parchhai leta hai).

### Galti mat karna
"95% variance rakhi, to 95% jaankari bachi." Nahi, tumhare sawaal ke liye 0% bhi bach sakti hai, abhi dekha. Component ki ginti ko hyperparameter maano aur aakhri accuracy se chuno.

### Yaad rakho
PCA = sabse phaili hui disha. Scale karo, pipeline mein rakho, aur aakhri kaam se jaancho.

### Practice
Q50.1 Explained ratio `[0.50, 0.25, 0.10, 0.08, 0.07]`. 90% ke liye kitne component?
Q50.2 Wine data par PCA bina scale aur scale ke saath. Pehla component kis feature se bana, kitna percent?
Q50.3 PCA se ajeeb photo pakdo: digit seekho, phir pixel phenti hui photo do. Wapas banane ki galti kitni?
Q50.4 Dost ne poore data par PCA `fit` kiya, phir train/test baanta. Kya galat?
Q50.5 8 feature hain, XGBoost chalana hai. Pehle PCA lagaoge?

## 51. t-SNE aur UMAP: sundar naksha, adhoora sach

### Kahani
Duniya gol hai, naksha chapta. Kaagaz par laane ke liye kahin kheenchna padta hai: naksho mein Greenland bahut bada dikhta hai. t-SNE bhi 64 dimension ko kaagaz par laata hai. Padosi aksar padosi rehte hain, par size aur doori khinch jaati hai. Naksha kaam ka hai, bas pata ho ki kahan jhooth hai.

### Matlab kya hai
- **t-SNE** = har point ke padosi dekho, aur 2D mein aisi jagah dhoondo ki padosi wahi rahein. Sirf **dekhne** ke liye.
- **Perplexity** = kareeb kitne padosi dhyan mein rakhein. Aam taur par 5 se 50, aur rows ki ginti se kam.
- **UMAP** = milta-julta khayal, aksar tez, aur naye point ko usi nakshe par rakh sakta hai.
- **Trustworthiness** = 2D mein jo paas dikhte hain, kya woh asli mein bhi paas the? 1 = haan.

| Naksha sach bolta hai | Naksha yeh NAHI batata |
|---|---|
| kaun kiska padosi hai | do toli ke beech ki asli doori |
| kya saaf alag jhund hain | toli kitni phaili hui hai |
| kaunse label uljhe hue hain | axis ka matlab (koi matlab nahi) |

### Code
```ml fig
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE, trustworthiness

X, y = load_digits(return_X_y=True)
X, y = X[:700], y[:700]
fig, ax = plt.subplots(1, 2, figsize=(9, 4))
for a, (naam, m) in zip(ax, {
        "PCA": PCA(2, random_state=0),
        "t-SNE": TSNE(perplexity=30, random_state=0, n_jobs=2)}.items()):
    Z = m.fit_transform(X)
    a.scatter(*Z.T, c=y, cmap="tab10", s=8); a.set_title(naam)
    for n in range(10):
        a.text(*Z[y == n].mean(0), str(n), fontsize=13, weight="bold")
    print(f"{naam:<6} padosi kitne bache: "
          f"{trustworthiness(X, Z, n_neighbors=10):.3f}")
```

Ab jhooth pakdo. Upar: sirf shor, koi group nahi. Neeche: teen group, jinka size aur doori alag hai:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from sklearn.manifold import TSNE

rng = np.random.default_rng(0)
shor = rng.normal(size=(200, 20))              # koi group nahi
teen = np.r_[rng.normal(0, 0.3, (70, 20)),     # chhota, ghana
             rng.normal(0, 2, (70, 20)) + 8,   # phaila hua
             rng.normal(0, 0.3, (70, 20)) + 60]            # bahut door
fig, ax = plt.subplots(2, 3, figsize=(8, 5))
for r, (naam, X) in enumerate((("sirf shor", shor), ("3 group", teen))):
    for c, perp in enumerate((3, 30, 60)):
        Z = TSNE(perplexity=perp, random_state=0, n_jobs=2).fit_transform(X)
        col = "tab:blue" if r == 0 else np.repeat(["C0", "C1", "C2"], 70)
        ax[r, c].scatter(*Z.T, s=6, c=col)
        ax[r, c].set_title(f"{naam}, perp {perp}", fontsize=9)
        ax[r, c].set_xticks([]); ax[r, c].set_yticks([])
        if r and perp == 30:
            m = [Z[i:i + 70] for i in (0, 70, 140)]
            f = [k.std(0).mean().round(1) for k in m]
            D = lambda a, b: np.linalg.norm(a.mean(0) - b.mean(0)).round(0)
print("asli phailaav  : 0.3, 2, 0.3 | t-SNE mein:", *f)
print("asli doori 1-2 :", round(8 * 20 ** .5), "| 1-3:",
      round(60 * 20 ** .5))
print("t-SNE doori 1-2:", D(m[0], m[1]), "| 1-3:", D(m[0], m[2]))
```

UMAP alag library hai (`umap-learn`), is book ke computer par nahi hai. Code sirf dikhaya hai, chalaya nahi:

```ml norun
import umap

u = umap.UMAP(n_neighbors=15, min_dist=0.1, random_state=0)
Z = u.fit_transform(Xtr)       # seekho aur naksha banao
Znaya = u.transform(Xte)       # naye point usi nakshe par
```

### Line by line
- PCA mein digit ek doosre par chadhe hue hain, t-SNE mein zyada tar digit ka apna jhund. Trustworthiness 0.817 vs 0.993.
- t-SNE mein digit 1 aur 9 ek se zyada tukdon mein hain. Matlab kuch log 1 alag tarah se likhte honge. Yeh ek **sawaal** hai jise photo khol kar dekho, jawab nahi.
- Asli phailaav 0.3, 2, 0.3 tha. t-SNE mein teeno 1.3! Doosri toli kareeb saat guna phaili thi, nakshe ne chhupa diya.
- Asli doori 36 aur 268. Nakshe mein 29 aur 27. Teesri toli "bahut door" thi, nakshe ne woh bhi mita diya.
- Upar wali line: perplexity 3 par bilkul bekaar shor mein bhi chhote-chhote gucche dikhte hain. Kisi ne yeh slide mein laga kar "dekho segments!" bol diya to poori team galat raaste par.
- Perplexity 60 par wahi teen toli lambi lakeerein ban gayi. Isliye ek hi naksha dekh kar faisla mat karo.

Sahi istemal: 3-4 perplexity aur 2 seed par banao. Jo shakal har baar rahe, uspar socho. Feature bahut hon to pehle PCA se 30-50 par lao, tez bhi hoga aur shor bhi kam (Q51.4). Rows zyada hon to namoona lo.

### Galti mat karna
t-SNE ke 2 number par K-Means chala kar "toliyan mil gayi" bolna, ya unhe model ke feature banana. sklearn ke `TSNE` mein `transform` hai hi nahi: naya point aaya to poora naksha dobara banega aur sabki jagah badal jayegi. Clustering asli (ya PCA wale) data par karo, t-SNE se sirf rang bhar kar dekho.

### Yaad rakho
Padosi par bharosa, doori aur size par nahi. Naksha sawaal deta hai, saboot nahi.

### Practice
Q51.1 Sach ya jhooth: (a) nakshe mein bada jhund = zyada phailaav, (b) do jhund paas = asli mein paas, (c) x-axis = pehla feature, (d) dono jhund alag dikhe to aage jaanchna chahiye.
Q51.2 `init="random"` ke saath 2 seed par t-SNE chalao. Digit 0 ka jhund kahan gaya? Padosi bache?
Q51.3 Live app mein har naye grahak ko nakshe par dikhana hai. t-SNE, UMAP, ya PCA?
Q51.4 Pipeline likho (code ya shabd): 500 feature, 50,000 rows, ek nazar mein dekhna hai.
Q51.5 Team ne t-SNE dekh kar 7 segment bana diye. Tum kaunsi do jaanch maangoge?

## 52. Anomaly detection: bheed mein ajeeb kaun?

### Kahani
Dadi ka bijli ka bill har mahine 200 unit. Ek baar 900! Meter kharab ya geyser khula reh gaya. Kisi ne Dadi ko "900 galat hai" nahi sikhaya tha. Unhe bas pata hai ki **aam** kya hota hai. Anomaly detection yahi hai: aam seekho, jo usse door ho use bolo.

### Matlab kya hai
- **Anomaly** / outlier = jo baaki jaisa nahi. Fraud, kharab machine, galat entry, ya koi nayi achhi cheez bhi.
- **z-score** = average se kitne std door. **Robust z** = average ki jagah median, std ki jagah **MAD** (median se doori ka median).

| Tareeka | Khayal | Achha kab |
|---|---|---|
| Robust z | ek number ki had | ek-ek feature, samjhana aasaan |
| **Isolation Forest** | random kaat: ajeeb jaldi akela | table, bahut rows, pehla model |
| **LOF** (Local Outlier Factor) | mere padosi ghane, main akela? | alag-alag ghanepan |
| **One-Class SVM** | aam data ke chaaron taraf ghera | saaf aam data, kam rows, tuning ka samay |

- **contamination** = tum batate ho ki kitne percent ajeeb honge. Model yeh khud nahi jaanta.
- **Global** ajeeb = sabse door. **Local** ajeeb = apne mohalle ke hisaab se door. **Contextual** = waqt ke hisaab se ajeeb (Q52.5).

### Code
z-score aur uska jaal:

```ml
import numpy as np

rng = np.random.default_rng(0)
bijli = np.r_[rng.normal(200, 15, 50), 420, 900, 880]  # roz ka unit
z = (bijli - bijli.mean()) / bijli.std()
print("z-score > 3      :", bijli[abs(z) > 3].round(0))
mid = np.median(bijli)
mad = np.median(abs(bijli - mid))
rz = 0.6745 * (bijli - mid) / mad              # robust z
print("robust z > 3.5   :", bijli[abs(rz) > 3.5].round(0))
```

Isolation Forest ka dil, haath se:

```ml
import numpy as np

rng = np.random.default_rng(0)
X = rng.normal(0, 1, (256, 2)); X[0] = [6, 6]  # ek ajeeb

def kaato(X, i, rng, depth=0):                 # point i akela hone tak
    if len(X) <= 1 or depth > 30:
        return depth
    f = rng.integers(X.shape[1])
    had = rng.uniform(X[:, f].min(), X[:, f].max())
    udhar = (X[:, f] <= had) == (X[i, f] <= had)
    return kaato(X[udhar], udhar[:i].sum(), rng, depth + 1)

beech = int(np.argmin((X ** 2).sum(1)))
for naam, i in (("ajeeb", 0), ("beech wala", beech)):
    print(f"{naam:<11}", np.mean([kaato(X, i, rng) for _ in range(300)])
          .round(1), "kaat mein akela")
```

Do mohalle, ek ghana ek khula. Do tarah ke ajeeb point:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from sklearn.covariance import EllipticEnvelope
from sklearn.ensemble import IsolationForest
from sklearn.metrics import average_precision_score
from sklearn.neighbors import LocalOutlierFactor
from sklearn.preprocessing import StandardScaler
from sklearn.svm import OneClassSVM

rng = np.random.default_rng(0)
theek = np.r_[rng.normal([0, 0], 0.4, (300, 2)),       # ghana mohalla
              rng.normal([7, 7], 1.5, (300, 2))]       # khula mohalla
global_ = rng.uniform([-4, 9], [-1, 12], (8, 2))       # sabse door
local = rng.normal([0, 0], 0.1, (8, 2)) + [2.6, 0]     # ghane ke paas
X = StandardScaler().fit_transform(np.r_[theek, global_, local])
naam = np.r_[np.zeros(600), np.ones(8), np.full(8, 2)]
models = {"Isolation Forest": IsolationForest(n_estimators=300,
                                              random_state=0),
          "LOF": LocalOutlierFactor(n_neighbors=35),
          "One-Class SVM": OneClassSVM(nu=0.03, gamma=1),
          "Elliptic": EllipticEnvelope(random_state=0)}
print("PR-AUC            door wale  mohalle ke paas wale")
fig, ax = plt.subplots(1, 4, figsize=(10, 2.8), sharey=True)
for a, (n, m) in zip(ax, models.items()):
    m.fit(X)
    s = -(m.negative_outlier_factor_ if n == "LOF"
          else m.score_samples(X))             # bada = zyada ajeeb
    pr = [average_precision_score(naam[naam != 3 - k] == k,
                                  s[naam != 3 - k]) for k in (1, 2)]
    print(f"{n:<18}{pr[0]:<11.2f}{pr[1]:.2f}")
    top = np.argsort(-s)[:16]
    a.scatter(*X.T, s=4, color="gray"); a.set_title(n, fontsize=9)
    a.scatter(*X[top].T, s=22, facecolors="none", edgecolors="red")
```

Label thode hon to? Aur jaanch kaise karein:

```ml
import numpy as np
from sklearn.datasets import make_classification
from sklearn.ensemble import (HistGradientBoostingClassifier,
                              IsolationForest)
from sklearn.metrics import average_precision_score

rng = np.random.default_rng(0)
X, y = make_classification(8000, 10, n_informative=5, n_redundant=2,
                           weights=[0.98], flip_y=0, class_sep=1.2,
                           random_state=0)
Xtr, ytr, Xte, yte = X[:5000], y[:5000], X[5000:], y[5000:]
iso = IsolationForest(n_estimators=300, random_state=0).fit(Xtr)
s = -iso.score_samples(Xte)                    # bada = zyada ajeeb

def p_at(k, s):
    return yte[np.argsort(-s)[:k]].mean()

print(f"tukka            precision@50 {yte.mean():.2f}")
print(f"Isolation Forest precision@50 {p_at(50, s):.2f}  PR-AUC "
      f"{average_precision_score(yte, s):.2f}")
for n in (10, 30, 90):                         # kitne fraud ke label mile
    pos = np.flatnonzero(ytr == 1)[:n]
    neg = rng.choice(np.flatnonzero(ytr == 0), 1500, replace=False)
    j = np.r_[pos, neg]
    m = HistGradientBoostingClassifier(max_iter=60, random_state=0)
    q = m.fit(Xtr[j], ytr[j]).predict_proba(Xte)[:, 1]
    print(f"{n:>2} fraud label    precision@50 {p_at(50, q):.2f}  PR-AUC "
          f"{average_precision_score(yte, q):.2f}")
```

### Line by line
- Aam z-score ne 420 ko chhod diya. 900 aur 880 ne average aur std dono ko phula diya, unke peeche 420 chhup gaya. Ise **masking** kehte hain. Median wale robust z ne teeno pakde.
- Ajeeb point average 2.2 random kaat mein akela ho gaya, beech wala 13.8 mein. Isolation Forest bas yahi ginti hai, bahut se pedon par.
- Do mohalle wale graph mein laal gole har model ke sabse ajeeb 16 hain. Door wale 8 ko Isolation Forest (0.95) aur LOF (1.00) dono ne pakda.
- Ghane mohalle ke paas khade 8 ko sirf LOF ne pakda (1.00). Baaki ke liye woh "beech ke" hi the. Khule mohalle mein itni doori aam hai, ghane mein nahi: LOF yahi samajhta hai.
- One-Class SVM yahan kamzor raha. `nu` aur `gamma` badalne se badlega, par bina label ke sahi `gamma` kaise chunoge? Yahi uski asli dikkat hai.
- **Elliptic Envelope** ek hi ghanti maanta hai, yahan do mohalle hain, isliye haara.
- Aakhri code sabse kaam ka: Isolation Forest ke top 50 mein 10% fraud, tukke se paanch guna par phir bhi kam. Sirf 10 fraud ke label mile to supervised model ke top 50 mein 84% sach nikle, 30 label par 96%. Yeh banaya hua data aasaan hai, asli mein itna nahi milega. Par seekh sach hai: **label mil sakein to thode label bhi sone jaise hain.**

Kaam ka chakkar: (1) niyam aur Isolation Forest se top 50 nikaalo, (2) insaan dekhe aur label lagaye, (3) label se supervised model, (4) dono saath chalao, kyunki supervised sirf purani tarah ka fraud pehchanta hai, naya nahi.

**Label ke bina jaanch:** `precision@k` (top k insaan ko dikhao, gino kitne sach), purane pakde hue case daal kar dekho ki upar aate hain ya nahi, aur haath se ajeeb rows bana kar milao.

### Galti mat karna
`contamination=0.05` rakha aur bola "5% data kharab hai". Woh tumne khud bola tha! Bilkul theek data par bhi woh 5% ko ajeeb bol dega (Q52.2). Score lo, aur had utni rakho jitne case team roz dekh sakti hai.

### Yaad rakho
Ajeeb = aam se door, galat nahi. Isolation Forest se shuru, insaan se label, precision@k se jaanch.

### Practice
Q52.1 `[10, 11, 9, 10, 5000]` par z-score nikaalo. 5000 ka z kitna? 3 ki had se pakda gaya?
Q52.2 Bilkul aam data par `contamination` 0.01, 0.05, 0.2. Kitne ajeeb bole?
Q52.3 LOF ko sirf aam data par seekhne do, phir naye point jaancho (`novelty=True`).
Q52.4 10,000 machine reading, ek bhi label nahi. Do hafte mein kaise dikhaoge ki tumhara model kaam karta hai?
Q52.5 Dukaan ki bikri aam din 100, ravivar 300. Ek mangalwar 290. Din ke hisaab se robust z se pakdo.

## 53. Saath kya bikta hai: Association rules

### Kahani
Kirane wale bhaiya ne dekha: chai patti lene wale aksar biscuit bhi lete hain. Unhone dono paas rakh diye. Phir socha "sab roti lete hain, to roti har cheez ke saath jaati hai". Arre, roti to waise bhi sab lete hain! Saath hona aur **khaas** saath hona, do alag baat.

### Matlab kya hai
Niyam aisa dikhta hai: `biscuit -> chai`.

| Naap | Sawaal | Formula |
|---|---|---|
| **Support** | kitne bill mein dono? | dono wale bill / kul bill |
| **Confidence** | biscuit wale bill mein chai kitni baar? | support(dono) / support(biscuit) |
| **Lift** | chai waise jitni bikti, usse kitna guna zyada? | confidence / support(chai) |

- Lift 1 = koi rishta nahi. 1 se zyada = saath pasand. 1 se kam = ek doosre ki jagah.
- **Apriori** = saari jodiyan mat jaancho. "Kesar" hi kam bikta hai to "kesar + doodh" usse zyada kaise bikega? Chhota tukda kam, to bada bhi kam.
- **FP-Growth** = wahi jawab, ek ped bana kar, bade data par tez.

### Code
8 bill, haath se:

```ml
bill = [{"roti", "sabzi", "dahi"}, {"roti", "sabzi"}, {"roti", "chai"},
        {"chai", "biscuit"}, {"chai", "biscuit", "roti"},
        {"roti", "sabzi", "chai"}, {"chai", "biscuit"}, {"roti", "dahi"}]
n = len(bill)

def support(*cheez):
    return sum(set(cheez) <= b for b in bill) / n

def niyam(a, b):
    s = support(a, b)
    conf = s / support(a)
    print(f"{a:>8} -> {b:<8} support {s:.2f}  confidence {conf:.2f}  "
          f"lift {conf / support(b):.2f}")

niyam("biscuit", "chai")
niyam("sabzi", "roti")
niyam("chai", "roti")
niyam("chai", "biscuit")
print("roti har kisi mein:", support("roti"))
```

Apriori poora, 3000 banaye hue bill par. Humne chhupa kar do rishte dale hain: bread se anda, chawal se dal:

```ml
from collections import Counter
from itertools import combinations
import numpy as np

rng = np.random.default_rng(0)                 # banaye hue 3000 bill
saaman = ["doodh", "bread", "anda", "chai", "biscuit", "maggi", "sabun",
          "tel", "chawal", "dal", "namak", "pyaaz"]
chance = [.45, .3, .2, .3, .2, .15, .1, .15, .25, .2, .1, .3]
bill = []
for _ in range(3000):
    b = {s for s, c in zip(saaman, chance) if rng.random() < c}
    if "bread" in b and rng.random() < 0.5: b.add("anda")
    if "chawal" in b and rng.random() < 0.7: b.add("dal")
    bill.append(frozenset(b))

def apriori(bill, kam_se_kam):
    n, sab = len(bill), {}
    toli = {frozenset([s]) for b in bill for s in b}
    k = 1
    while toli:
        ginti = Counter(t for b in bill for t in toli if t <= b)
        pakke = {t: c / n for t, c in ginti.items() if c / n >= kam_se_kam}
        print(f"size {k}: {len(toli):>3} jaanche, {len(pakke):>2} bache")
        sab |= pakke
        k += 1
        toli = {a | b for a in pakke for b in pakke if len(a | b) == k}
        toli = {t for t in toli                # har chhota tukda pakka ho
                if all(frozenset(c) in pakke for c in combinations(t, k - 1))}
    return sab

s = apriori(bill, 0.06)
niyam = []
for t in s:
    for r in range(1, len(t)):
        for a in map(frozenset, combinations(t, r)):
            conf = s[t] / s[a]
            niyam.append((conf / s[t - a], conf, s[t], a, t - a))
niyam = [x for x in niyam if x[1] >= 0.4]
niyam.sort(key=lambda x: (-x[0], sorted(x[3])))
print("kul niyam:", len(niyam))
for lift, conf, sup, a, b in niyam[:6]:
    print(f"{' + '.join(sorted(a)):<16} -> {' + '.join(sorted(b)):<13} "
          f"sup {sup:.2f} conf {conf:.2f} lift {lift:.2f}")
```

Kismat ka jaal. Yahan 40 cheezein hain, sab tukke se, koi rishta nahi:

```ml
from itertools import combinations
import numpy as np
from scipy.stats import fisher_exact

rng = np.random.default_rng(1)
B = rng.random((400, 40)) < 0.08               # 40 cheez, sab tukka
r = []
for i, j in combinations(range(40), 2):
    a, b = B[:, i], B[:, j]
    saath = (a & b).sum()
    lift = saath / 400 / (a.mean() * b.mean())
    t = [[saath, (a & ~b).sum()], [(~a & b).sum(), (~a & ~b).sum()]]
    r.append((lift, int(saath), fisher_exact(t, "greater").pvalue))
r.sort(reverse=True)
print("jodiyan:", len(r))
for l, s, p in r[:3]:
    print(f"lift {l:.1f}  sirf {s} bill  p-value {p:.4f}")
print("p < 0.05 wali:", sum(x[2] < 0.05 for x in r))
print("Bonferroni ke baad:", sum(x[2] < 0.05 / len(r) for x in r))
```

### Line by line
- `biscuit -> chai`: confidence 1.00 (har biscuit wale ne chai li), lift 1.60. Khaas rishta.
- `chai -> roti`: confidence 0.60 sunne mein achha. Par roti waise hi 0.75 bill mein hai, to lift 0.80. Chai wale roti **kam** lete hain! Sirf confidence dekhte to ulta samajhte.
- Lift dono taraf same hai (chai-biscuit 1.60), confidence nahi (1.00 aur 0.60). Kisko kiske paas dikhana hai, yeh confidence batata hai.
- Apriori: 12 cheez, 66 jodi, phir teen-teen ki sirf 45 toli jaanchi. Bina chhantai 220 hoti.
- Dono chhupe rishte mil gaye: `chawal -> dal` lift 2.24, `bread -> anda` 1.90.
- Sabse upar `chawal + doodh -> dal` 2.25 hai. Par `chawal -> dal` 2.24 hi tha! Doodh ne kuch nahi joda. Aise faaltu lambe niyam hata do.
- Aakhri code: bilkul tukke wale data mein bhi lift 3.0 mil gaya, sirf 7 bill se. 780 jodi jaanchi, 11 ka p-value 0.05 se kam. Bonferroni (Chapter 10) ke baad 0. **Bahut jodiyan jaanchoge to kuch hamesha khaas dikhengi.** Isliye support ki had rakho, aur niyam ko agle mahine ke bill par dobara jaancho.

Kaam mein: dukaan mein saamaan ki jagah, combo offer, "saath mein yeh bhi" wala dabba. Bade app mein har grahak ke liye alag salah chahiye hoti hai, woh recommendation hai (Chapter 56). Association rules uska samajhne layak, seedha baseline hai.

### Galti mat karna
"Bread sasti kar do, anda zyada bikega." Niyam saath bikna batata hai, wajah nahi. Aur jo saath waise hi bikta hai us par discount dena paisa jalana hai: grahak dono poore daam mein le hi raha tha. Chhota test karo (Chapter 72).

### Yaad rakho
Support = kitna aam, confidence = kitna pakka, lift = kitna khaas. Lift dekhe bina niyam mat bolo.

### Practice
Q53.1 1000 bill: doodh 400, bread 200, dono 100. `doodh -> bread` ka support, confidence, lift?
Q53.2 `salah(tokri)` likho: niyam ki list se best lift wali 2 cheezein, jo pehle se tokri mein na hon.
Q53.3 `x -> thaili` ka confidence 0.95, lift 1.0. Yeh niyam kaam ka hai?
Q53.4 Lift 6, par support 0.0005 (10,000 mein 5 bill). Kya karoge?
Q53.5 Dukaan ki mehangi cheez ka support hamesha kam hota hai aur woh chhant jaati hai. Do ilaaj?

## Revision Test 9

R9.1 K-Means ke do kadam aur do kamzoriyan.
R9.2 Tareeka chuno: chaand jaisi toli aur 5% shor. Aur agar har grahak ka "kitne percent kis toli mein" chahiye?
R9.3 PCA(2) ne 98% variance rakhi par classifier tukka ho gaya. Kaise?
R9.4 t-SNE nakshe mein do jhund bahut door hain. Boss: "yeh sabse alag log hain". Sahi?
R9.5 Fraud ke label nahi hain. Pehla hafta kaise shuru karoge?
R9.6 Confidence 0.8, us cheez ka apna support 0.85. Lift aur matlab?
R9.7 Scaling kisme zaroori: K-Means, DBSCAN, PCA, Isolation Forest?

## Project 9: Kirana App ke Grahak Kaun Hain

**Goal:** Kirana app ke paas ek saal ke bill hain aur koi label nahi. Kaccha bill data le kar grahakon ki toliyan banao, unhe naam do, ajeeb grahak alag karo, aur har toli ke liye ek kaam batao.

**Kaise dikhega:**

```text
... bill, 555 grahak
sabse ajeeb 5: [...]
k=2 silhouette ...  tikaau ...  sabse chhoti toli ...
             aakhri  kitne  average_bill  raat  log  kul_hissa
ration wale     ...
raat wale       ...
```

**Niyam:**

- Data bill ke roop mein banao (ek row = ek bill), fixed seed ke saath. Har grahak ka feature `groupby` se khud nikaalo.
- Jo toli tumne data mein daali, uska naam model ko mat batana.
- Pehle ajeeb grahak alag, phir clustering.
- `k` teen cheez se chuno: silhouette, tikaau (70% data par dobara), aur toli ka size.
- Final report mein toli ka **naam**, number nahi.

**Steps:**

1. Teen tarah ke grahak ke bill: har hafte ration, raat ke chhote order, aur jo chhod kar ja chuke. 5 bade kharidaar bhi mila do.
2. Feature: aakhri bill kitne din pehle, kitne bill, average bill, raat ka hissa.
3. Log, scale, Isolation Forest se upar ke 5 dekho.
4. K-Means k=2 se 6. Table banao.
5. Median table se naam do, aur PCA ka 2D graph banao.

**Extra challenge:** Har toli ke liye ek kaam likho aur yeh bhi ki woh kaam chala ya nahi, kaise naapoge. Aur socho: agle mahine toliyan dobara banayi to "toli 0" wahi rahegi?
