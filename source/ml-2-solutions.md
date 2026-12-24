### Q5.1
Haath se: 1x3 + 0x5 + 2x1 = 5. Norm: root(1+0+4) = 2.24 aur root(9+25+1) = 5.92.
```ml
import numpy as np

a, b = np.array([1, 0, 2]), np.array([3, 5, 1])
print(a @ b, np.linalg.norm(a).round(2), np.linalg.norm(b).round(2))
```
### Q5.2
`X` = (100, 8), `W` = (8, 3), jawab (100, 3). Beech ka 8 dono mein same hai. Ek neural network ki layer bhi theek yahi karti hai.
### Q5.3
```ml
import numpy as np

X = np.array([[1, 10], [2, 20], [3, 30], [6, 60]], dtype=float)
naya = X - X.mean(axis=0)          # (4, 2) - (2,)
print(naya)
print("naye average:", naya.mean(axis=0))
```
Ise data ko **center** karna kehte hain. Scaling (Chapter 22) ka pehla kadam yahi hai.
### Q5.4
```ml
import numpy as np

y = np.array([1.0, 2, 3, 4, 5])
p = np.array([[1.0], [2], [3], [4], [5]])      # andaza ekdum sahi hai
print("galat shape:", (y - p).shape, "| galti:", np.abs(y - p).mean())
p1 = p.ravel()
assert y.shape == p1.shape
print("sahi shape :", (y - p1).shape, "| galti:", np.abs(y - p1).mean())
```
Andaza bilkul sahi tha par galti 1.6 dikhi. Koi error nahi aaya, isliye yeh galti bahut khatarnaak hai.
### Q5.5
```ml
import numpy as np

film = {"Dhoom": [9, 2, 1], "Hasi": [1, 9, 2], "Aansu": [1, 1, 9],
        "Takkar": [8, 3, 2], "Masti": [3, 8, 1]}
def cos(a, b):
    a, b = np.array(a), np.array(b)
    return a @ b / (np.linalg.norm(a) * np.linalg.norm(b))

pasand = "Dhoom"
rank = sorted((n for n in film if n != pasand),
              key=lambda n: -cos(film[pasand], film[n]))
for n in rank:
    print(f"{n:<7} {cos(film[pasand], film[n]):.2f}")
```
Yeh chhota content-based recommendation hai (Chapter 56).
### Q6.1
Niyam se: `6 * w + 2`, `w=4` par 26.
```ml
f = lambda w: 3 * w ** 2 + 2 * w
h = 1e-5
print(round((f(4 + h) - f(4 - h)) / (2 * h), 4), 6 * 4 + 2)
```
### Q6.2
```ml
for lr in (0.5, 1.0):
    w, raasta = 0.0, []
    for _ in range(5):
        w -= lr * 2 * (w - 5)
        raasta.append(w)
    print(lr, raasta)
```
0.5 par kadam = `(w - 5)`, yani theek utna jitna door ho: ek kadam mein pahunch gaye. 1.0 par kadam doguna hai, isliye 5 ke is paar se us paar, hamesha 0 aur 10 ke beech uchhalta rehta hai. Asli loss itni seedhi nahi hoti, isliye 0.5 ka jaadu wahan nahi chalta.
### Q6.3
```ml
import numpy as np

p = np.array([0.0, 0.0])
for _ in range(100):
    g = np.array([2 * (p[0] - 2), 2 * (p[1] + 1)])
    p -= 0.1 * g
print(p.round(4))
```
### Q6.4
```ml
import numpy as np

x = np.array([1.0, 2, 3, 4, 5]); y = np.array([12.0, 21, 33, 39, 52])
loss = lambda p: np.mean((p[0] * x + p[1] - y) ** 2)

def galat_gradient(p):
    g = p[0] * x + p[1] - y
    return np.array([np.mean(g * x), 2 * np.mean(g)])     # pehla 2 gayab

p, h = np.array([1.0, 0.0]), 1e-5
naapa = np.array([(loss(p + h * e) - loss(p - h * e)) / (2 * h)
                  for e in np.eye(2)])
print("formula:", galat_gradient(p).round(3))
print("naapa  :", naapa.round(3))
print("pakdi galti:", (~np.isclose(galat_gradient(p), naapa)).tolist())
```
Pehla number aadha hai, doosra theek. Isse pata chal jaata hai galti `w` wale formula mein hai.
### Q6.5
Learning rate bahut bada hai, ya gradient ghatane ki jagah jod diya. Pehle lr 10 guna kam karo. Phir bhi badhe to minus ka nishan dekho. (Features scale na hona bhi pehle kaaran jaisa hi asar deta hai.)
### Q7.1
```ml
bimar, swasth = 10, 990
sahi, jhooth = bimar * 0.9, swasth * 0.09
print(sahi, round(jhooth, 1), f"{sahi / (sahi + jhooth):.1%}")
```
Positive aane par bhi 10 mein se lagbhag 9 log swasth hain. Isliye doctor doosra, alag test karwate hain.
### Q7.2
```ml
import numpy as np

jodi = [(a, b) for a in range(1, 7) for b in range(1, 7)]
print("ginti:", sum(a + b == 7 for a, b in jodi), "/ 36 =", round(6 / 36, 4))
rng = np.random.default_rng(0)
phenko = rng.integers(1, 7, (1_000_000, 2)).sum(axis=1)
print("simulation:", (phenko == 7).mean().round(4))
```
### Q7.3
```ml
inaam = 120
print("average inaam:", inaam / 6, "| ticket: 30")
print("barabari ka inaam:", 30 * 6)
```
Har khel mein average Rs 10 ka nuksaan. Rs 180 inaam ho tab khel barabari ka hai.
### Q7.4
```ml
import numpy as np

rng = np.random.default_rng(0)
class_ = np.sort(rng.integers(0, 365, (100_000, 30)), axis=1)
do_same = (np.diff(class_, axis=1) == 0).any(axis=1)
print(f"{do_same.mean():.1%}")
```
70% ke aas-paas. Sunne mein ajeeb, par 30 bachchon mein 435 jodiyan hoti hain. Isi wajah se bade data mein "ittefaq" bahut milte hain.
### Q7.5
```ml
upar = 0.4 * 0.2
print(f"{upar / (upar + 0.02 * 0.8):.1%}")
```
Ek shabd ne 20% ko 83% bana diya. Naive Bayes (Chapter 37) yahi kaam saare shabdon ke saath karta hai.
### Q8.1
(a) Poisson. (b) Binomial. (c) Long tail. (d) Uniform. (e) Normal. (b) mein maana hai ki bachche ek doosre se independent hain.
### Q8.2
```ml
from scipy.stats import norm
print(round(10_000 * norm(1000, 5).cdf(990)))
```
Yeh average se 2 std neeche hai. 95% beech mein, to dono taraf milakar 5%, aur ek taraf lagbhag 2.3%.
### Q8.3
```ml
from scipy.stats import poisson
d = poisson(6)
print(f"12 ya zyada: {d.sf(11):.1%} | 99% ke liye taiyaari: {d.ppf(0.99):.0f}")
```
`sf(11)` = 11 se zyada, yani 12 ya upar. `sf(12)` likhna aam galti hai.
### Q8.4
```ml
import numpy as np

rng = np.random.default_rng(0)
avg = rng.random((5000, 30)).mean(axis=1)
print("averages ka std:", avg.std().round(4))
print("std / sqrt(n)  :", round((1 / 12) ** 0.5 / 30 ** 0.5, 4))
print("2 std ke andar :", np.mean(np.abs(avg - 0.5) < 2 * avg.std()))
```
Uniform (0 se 1) ka std root(1/12) hota hai. 2 std ke andar lagbhag 95% hai, yani average ki shakal normal jaisi ho gayi.
### Q8.5
```ml
from math import log2
H = lambda p: -sum(x * log2(x) for x in p)
print(round(H([0.5, 0.5]), 2), round(H([0.9, 0.1]), 2))
```
Tree 9-1 wala pasand karega. Us dabbe mein "laal" bolo to 10 mein 9 baar sahi.
### Q9.1
```ml
import numpy as np
from statistics import mode

k = [20, 22, 25, 25, 28, 30, 900]
print("mean", np.mean(k), "| median", np.median(k), "| mode", mode(k))
```
"Average kamai 150 hazaar" sach hai par dhokha hai: 7 mein se 6 log 30 se zyada nahi kamaate. Median (25) imaandaar hai.
### Q9.2
```ml
import numpy as np
for n, x in {"A": [40, 42, 38, 41, 39], "B": [0, 100, 5, 95, 0]}.items():
    print(n, "mean", np.mean(x), "std", np.std(x, ddof=1).round(1))
```
Average ek jaisa, phailaav bilkul alag. 40 run chahiye to A pakka hai. 90 chahiye to sirf B kar sakta hai. Phailaav bura nahi hota, haalat par tika hai.
### Q9.3
Shayad nahi. Confounder: ghar ka mahaul, maa-baap ki padhai, paisa. Yeh kitaabein bhi laate hain aur number bhi. Pata karna ho to kuch schools ko random chun kar kitaabein do, baaki ko nahi, phir farak dekho.
### Q9.4
```ml
from scipy.stats import pearsonr, spearmanr

x, y = [1, 2, 3, 4, 100], [1, 2, 3, 4, -50]
print("sab      :", round(pearsonr(x, y)[0], 2), round(spearmanr(x, y)[0], 2))
print("ek hataya:", round(pearsonr(x[:4], y[:4])[0], 2),
      round(spearmanr(x[:4], y[:4])[0], 2))
```
Ek point ne Pearson ko +1 se lagbhag -1 kar diya. Spearman sirf kram dekhta hai, isliye 0 tak gira. Isliye scatter plot ke bina correlation mat maano.
### Q9.5
```ml
import pandas as pd

d = pd.DataFrame({"dawai": ["X", "X", "Y", "Y"],
                  "mareez": ["halka", "gambhir"] * 2,
                  "kul": [100, 900, 900, 100],
                  "theek": [95, 540, 810, 50]})
d["percent"] = (100 * d.theek / d.kul).round(1)
print(d.to_string(index=False))
k = d.groupby("dawai")[["kul", "theek"]].sum()
print((100 * k.theek / k.kul).round(1).to_string())
```
X dono mein behtar hai, par use zyada tar gambhir mareez mile, isliye kul mein haar gayi.
### Q10.1
```ml
import numpy as np
rng = np.random.default_rng(0)
print(f"{(rng.binomial(20, 0.5, 200_000) >= 14).mean():.1%}")
```
6% ke aas-paas: kismat se bhi ho sakta hai. Pakka bolne ke liye aur sikke chahiye.
### Q10.2
```ml
import numpy as np

rng = np.random.default_rng(0)
sahi = np.array([1] * 170 + [0] * 30)
acc = rng.choice(sahi, (10_000, 200)).mean(axis=1)
print(np.percentile(acc, [2.5, 97.5]).round(3))
```
Bolo: "85%, lagbhag 80 se 90 ke beech". Doosra model 87% laaye to is test set par yeh kehna mushkil hai ki woh behtar hai.
### Q10.3
(a) Welch t-test: average ka farak. (b) Chi-square: ginti ki table. (c) **Paired** t-test (`ttest_rel`): wahi log do baar, isliye har insaan ka apna farak dekho.
### Q10.4
```ml
import numpy as np
from scipy import stats

rng = np.random.default_rng(0)
jhaanka = ant_mein = 0
for _ in range(500):
    a, b = rng.normal(0, 1, (2, 2000))          # asal mein farak zero
    p = [stats.ttest_ind(a[:n], b[:n]).pvalue for n in range(100, 2001, 100)]
    jhaanka += min(p) < 0.05
    ant_mein += p[-1] < 0.05
print(f"roz jhaanka: {jhaanka / 500:.0%} jhoothi jeet")
print(f"sirf ant mein dekha: {ant_mein / 500:.0%}")
```
Jhaankne se jhoothi jeet kai guna badh gayi. Beech mein dekhna zaroori ho to iske liye bane tareeke (**sequential testing**) use karo.
### Q10.5
"Farak asli lagta hai, par bahut chhota: 10,000 log mein 2 khareed. Isse kitne rupaye aayenge, aur 3 mahine mein team aur kya bana sakti hai? Agar kharcha zyada hai to mat badlo." Statistical significance aur kaam ka farak do alag cheezein hain.
### R2.1
`(200,)`. Har row (example) ka ek andaza, features x weights ka jod.
### R2.2
Ghatana hai. Naya `w = w - 0.1 * 8`, yani 0.8 kam.
### R2.3
```ml
kharab, achhe = 100, 9900
a, b = kharab * 0.95, achhe * 0.02
print(a, b, f"{a / (a + b):.1%}")
```
Har teen alarm mein lagbhag ek sach. Camera se seedha phenkna galat hoga. Pehle ek insaan dekhe.
### R2.4
Lambi poonch daayein taraf: kuch delivery bahut der se. Grahak ko median ya usse behtar p90 batao: "10 mein 9 order itne minute mein". Sirf average bologe to samajh nahi aayega ki buri haalat kitni buri hai.
### R2.5
```ml
import numpy as np

def ci(x, stat, baar=5000, seed=0):
    rng = np.random.default_rng(seed)
    x = np.asarray(x)
    s = [stat(rng.choice(x, len(x))) for _ in range(baar)]
    return np.percentile(s, [2.5, 97.5])

x = np.random.default_rng(1).lognormal(3, 1, 200)
print("median", np.median(x).round(1), "CI", ci(x, np.median).round(1))
print("mean  ", x.mean().round(1), "CI", ci(x, np.mean).round(1))
```
`choice` default mein wapas daal kar uthata hai, yahi bootstrap ko chahiye.
### R2.6
Dark mode wale log pehle se zyada app chalate hain. Dark mode ne unse nahi khareedwaya. Sahi tareeka: random aadhe logon ke liye default dark, baaki ke liye purana, phir khareed ka farak dekho.
### R2.7
Type 1: jhootha alarm. Screening mein swasth insaan ko dar aur ek aur test; spam filter mein zaroori mail spam mein gayi. Type 2: chhoot gaya. Screening mein cancer nahi pakda; spam filter mein ek spam inbox mein aayi. Screening mein Type 2 mehnga hai, spam filter mein Type 1.
### R2.8
Sirf kismat se bhi 100 mein lagbhag 5 aate. To 6 koi khaas khabar nahi. Holm ya FDR sudhaar lagao, ya naye data par dobara jaancho.
### P2
```ml
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, chisquare
from statsmodels.stats.multitest import multipletests

def data_banao(seed=7, n=24_000):
    rng = np.random.default_rng(seed)
    d = pd.DataFrame({
        "group": rng.choice(["A", "B"], n),
        "phone": rng.choice(["mobile", "desktop"], n, p=[0.7, 0.3]),
    })
    p = 0.060 + 0.012 * (d.group == "B") + 0.03 * (d.phone == "desktop")
    d["khareeda"] = rng.random(n) < p
    d["rupaye"] = np.where(d.khareeda, rng.lognormal(6.2, 0.8, n), 0)
    return d.round({"rupaye": 0})

def conversion(d):
    """farak (B - A) point mein, uska 95% CI, aur p"""
    a, b = (d.khareeda[d.group == g] for g in "AB")
    farak = b.mean() - a.mean()
    se = np.sqrt(sum(x.mean() * (1 - x.mean()) / len(x) for x in (a, b)))
    p = chi2_contingency(pd.crosstab(d.group, d.khareeda))[1]
    return a.mean(), b.mean(), farak, farak - 1.96 * se, farak + 1.96 * se, p

def kamai_ci(d, baar=2000):
    rng = np.random.default_rng(0)
    a, b = (d.rupaye[d.group == g].to_numpy() for g in "AB")
    f = [rng.choice(b, len(b)).mean() - rng.choice(a, len(a)).mean()
         for _ in range(baar)]
    return a.mean(), b.mean(), *np.percentile(f, [2.5, 97.5])

def faisla(low, high):
    return "lagao" if low > 0 else "hatao" if high < 0 else "aur data"

def report(d):
    g = d.group.value_counts().sort_index()
    p = chisquare(g).pvalue
    print(f"1. Batwara: A {g['A']} B {g['B']} (p = {p:.2f})",
          "theek" if p > 0.01 else "BIGDA HUA, RUKO")
    a, b, f, lo, hi, p = conversion(d)
    print(f"2. Khareeda: A {a:.2%} B {b:.2%} | farak {100 * f:.2f} point, "
          f"95% CI\n   {100 * lo:.2f} se {100 * hi:.2f} (p = {p:.4f})")
    ka, kb, klo, khi = kamai_ci(d)
    print(f"3. Prati grahak kamai: A Rs {ka:.1f} B Rs {kb:.1f} | "
          f"95% CI {klo:.1f} se {khi:.1f}")
    naam = ["mobile", "desktop"]
    r = [conversion(d[d.phone == n]) for n in naam]
    ok = multipletests([x[-1] for x in r], method="holm")[1]
    for n, x, q in zip(naam, r, ok):
        print(f"4. {n:<8} farak {100 * x[2]:+.2f} point, p (Holm) {q:.3f}")
    print("5. Faisla:", faisla(lo, hi))

report(data_banao())

print("\nPower (300 seed):")
for n in (24_000, 6_000):
    jeet = sum(faisla(*conversion(data_banao(s, n))[3:5]) == "lagao"
               for s in range(300))
    print(f"n = {n}: {jeet / 300:.0%} baar asli farak pakda")
```
Dhyan se dekho: data mein asli farak 1.2 point ka hai, phir bhi is baar CI 0 ko chhoo gaya aur report ne "aur data" bola. Yeh Type 2 error hai. Power 95% ka matlab hi yeh hai ki 20 mein lagbhag ek baar asli farak chhoot jaata hai. Seed badal kar behtar nateeja dhoondna cheating hoti. Imaandaar raasta: aur log lo.

Batwara `p > 0.01` par theek maana, kyunki yeh jaanch bahut baar hoti hai aur hume sirf bada gadbad pakadna hai. Kamai ka CI chauda hai: kuch bade order average ko hilate hain, isliye faisla conversion par rakha. Mobile akela "jeet" raha hai, par poora test nahi jeeta, isliye sirf mobile dekh kar mat uchhlo: use agle test ka sawaal banao. Aur desktop par p bada aane to iska matlab "wahan asar nahi" nahi hai: aadhe-chauthai data mein power kam hoti hai.
