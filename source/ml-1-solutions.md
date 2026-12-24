### Q1.1
Features: kitne kamre, kitna bada (square feet), kaunsa ilaaka, bus stop se doori. Label: mahine ka kiraya. Rang jaisi cheez bhi likh sakte ho, par woh shayad kaam na aaye.
### Q1.2
```ml
narmi  = list(range(1, 11))
meetha = [0, 0, 0, 1, 1, 1, 1, 1, 1, 1]

def sahi_kitne(had):
    return sum((n >= had) == bool(m) for n, m in zip(narmi, meetha))

had = max(range(1, 11), key=sahi_kitne)
print(had, sahi_kitne(had))
```
Ab ek hi had se sab saaf alag ho jaate hain, isliye 10 mein 10. Data badla, niyam badla.
### Q1.3
(a) niyam: PIN ya to milta hai ya nahi. (b) ML: spam ke roop roz badalte hain. (c) niyam: unit x rate. (d) ML: kutte ka niyam likhna namumkin jaisa hai.
### Q1.4
```ml
narmi  = list(range(1, 11))
meetha = [0, 0, 0, 1, 0, 1, 1, 1, 1, 1]

def galti_kitni(had):
    return sum((n >= had) != bool(m) for n, m in zip(narmi, meetha))

had = min(range(1, 11), key=galti_kitni)
print("had", had, "| galti", galti_kitni(had))
```
Zyada sahi dhoondo ya kam galti dhoondo, baat ek hi hai. ML mein aam taur par galti (loss) kam karte hain. Yahan 4 aur 6 dono par ek hi galti hai, `min` pehla wala deta hai.
### Q1.5
"Yeh 9 sahi un aamon par hain jinse seekha, ya naye par? Kitne aam the, sirf 10? Galat nikla to grahak kya karega? Chacha khud kitne sahi batate hain?"
### Q2.1
(a) regression, supervised. (b) classification, supervised. (c) unsupervised. (d) reinforcement. (e) self-supervised.
### Q2.2
Regression: is mahine Riya kitne din aayegi? Classification: kya Aman kal aayega, haan ya na? Data wahi, sawaal alag.
### Q2.3
```ml
import numpy as np

def khelo(naya):
    rng = np.random.default_rng(0)
    baar, inaam = [0, 0], [0, 0]
    for _ in range(200):
        if rng.random() < naya or 0 in baar:
            i = int(rng.integers(2))
        else:
            i = int(inaam[1] / baar[1] > inaam[0] / baar[0])
        baar[i] += 1
        inaam[i] += int(rng.random() < [0.4, 0.7][i])
    return baar, sum(inaam)

for naya in (0, 0.1, 1.0):
    print(naya, *khelo(naya))
```
Pehla number = kahan kitni baar, doosra = kul inaam. `1.0` par hamesha kismat se chunte ho: seekha hua kabhi use nahi hota. `0` par kabhi naya nahi aazmate. Is baar kismat achhi thi: pehli hi plate se sahi dukaan mil gayi, isliye inaam sabse zyada aaya. Seed badal kar dekho: shuru mein achhi dukaan ki plate kharab nikli to poore 200 din galat dukaan par nikal sakte hain.
### Q2.4
```ml
import numpy as np
from sklearn.cluster import KMeans

aana = np.array([[1], [2], [3], [10], [11], [12]])
k = KMeans(n_clusters=3, n_init=10, random_state=0).fit(aana)
for d in np.unique(k.labels_):
    print(aana[k.labels_ == d].ravel())
```
Teen dher ban gaye, par ek saaf group bas toot gaya. Dukaandaar in do tukdon ke saath kuch alag nahi karega, isliye teesra dher kaam ka nahi.
### Q2.5
Non-parametric: data badhega to yaad rakhe example bhi badhenge. Instance based: woh koi formula nahi banata, naye point ko purane examples se milata hai.
### Q3.1
Ek achha jawab: Faisla: kis bachche ke ghar teacher phone kare. Label: kya bachcha agle hafte 2 din se zyada chhutti karega. Kab: har shukravaar sham. Features: pichhle 4 hafte ki haaziri, ghar se doori, mausam, pariksha paas hai ya nahi. Galti: bekaar phone (5 minute) aur chhoota bachcha (padhai ka nuksaan, zyada mehnga). Baseline: jo pichhle hafte nahi aaya usi ko phone.
### Q3.2
```ml
import numpy as np

rng = np.random.default_rng(3)
r = np.arange(60) % 7 == 6
bikri = (90 + 40 * r + rng.normal(0, 6, 60)).round()[:42]
r = r[:42]
plan = np.where(r, bikri[r].mean().round(), bikri[~r].mean().round())
for extra in (-6, -3, 0, 3, 6):
    p = plan + extra
    n = np.maximum(p - bikri, 0) * 12 + np.maximum(bikri - p, 0) * 5
    print(f"{extra:+d} roti: Rs {int(n.sum())}")
```
Ab bachi roti mehngi hai, isliye average se thodi **kam** banana sasta padta hai. Data wahi, keemat badli, faisla badla.
### Q3.3
```ml
import numpy as np

rng = np.random.default_rng(3)
r = np.arange(60) % 7 == 6
bikri = (90 + 40 * r + rng.normal(0, 6, 60)).round()
plan = bikri[35:53]                    # din 42-59 ke liye 7 din pehle
asli = bikri[42:60]
n = np.maximum(plan - asli, 0) * 5 + np.maximum(asli - plan, 0) * 12
print("pichhle hafte jaisa: Rs", int(n.sum()))
```
Yeh ravivar ko apne aap pakad leta hai, bina kisi niyam ke. Par ek din ka shor poora aa jaata hai, isliye "din ke hisaab se" wale average (Rs 619) se kaafi kharab hai. Phir bhi "roz ka average" (Rs 1289) se behtar hai. Time series mein yeh bahut mashhoor baseline hai.
### Q3.4
Milenge: kal ki bikri, aaj ka mausam **andaza**, mahina. Nahi milenge: aaj sham ki asli baarish, aaj ke kul grahak. Dhyan do: seekhte waqt bhi mausam ka andaza hi use karo, asli mausam nahi.
### Q3.5
Ek, sudhaar wahan hua jahan faisla badalta hi nahi (98 ki jagah 97 roti). Do, cook model ka number dekhta hi nahi, ya use bharosa nahi. Aur bhi ho sakte hain: number der se pahunchta hai.
### Q4.1
```ml
import numpy as np
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

X, y = load_wine(return_X_y=True)
for t in (0.1, 0.7):
    s = []
    for seed in range(30):
        a, b, ya, yb = train_test_split(X, y, test_size=t, stratify=y,
                                        random_state=seed)
        m = DecisionTreeClassifier(random_state=0).fit(a, ya)
        s.append(m.score(b, yb))
    print(f"test {t:.0%}: {len(b)} rows, average {np.mean(s):.0%}, "
          f"{min(s):.0%} se {max(s):.0%}")
```
Chhote test set mein number bahut hilta hai: ek galti se hi kai percent gir jaate hain. Bade test set mein number kam hilta hai, par model ko seekhne ke liye kam data mila, isliye average bhi gir gaya. Isliye 20-30% beech ka raasta hai.
### Q4.2
```ml
from sklearn.datasets import load_breast_cancer
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_breast_cancer(return_X_y=True)
a, b, ya, yb = train_test_split(X, y, test_size=0.3, stratify=y,
                                random_state=42)
for m in (DummyClassifier(),
          make_pipeline(StandardScaler(), KNeighborsClassifier())):
    print(f"{m.fit(a, ya).score(b, yb):.1%}")
```
Bewakoof model bhi 60% se upar hai, kyunki ek class zyada hai. Isliye sirf "mera model 65% sahi" sun kar khush mat hona.
### Q4.3
```ml
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

X, y = load_wine(return_X_y=True)
a, b, ya, yb = train_test_split(X, y, test_size=0.3, stratify=y,
                                random_state=42)
for gehraai in (None, 2):
    m = DecisionTreeClassifier(max_depth=gehraai, random_state=0)
    m.fit(a, ya)
    print(gehraai, f"train {m.score(a, ya):.0%} test {m.score(b, yb):.0%}")
```
Chhota ped train par 100% nahi laata, kyunki use rattne ki jagah nahi mili. Train aur test ka farak dekho, sirf train mat dekho. Ek hi batware se pakka mat maanna ki kaunsa behtar hai.
### Q4.4
```ml
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_wine(return_X_y=True)
a, b, ya, yb = train_test_split(X, y, test_size=0.3, stratify=y,
                                random_state=42)
m = make_pipeline(StandardScaler(), KNeighborsClassifier()).fit(a, ya)
p = m.predict_proba(b)
for i in p.max(axis=1).argsort(kind="stable")[:4]:
    print("chance", p[i], "| bola", p[i].argmax(), "| asli", yb[i])
```
5 padosiyon mein se 3-2 ka vote sabse kam pakka hota hai. Live system mein aise case insaan ko bhej sakte ho.
### Q4.5
"Hamesha 'nahi' bolne wala bewakoof model 95% sahi hota. Hamara usse bhi kharab hai. Yeh dekhte hain ki asli 'haan' mein se hum kitne pakad rahe hain." Is number ka naam recall hai, Chapter 34.
### R1.1
Features: tapmaan, khaansi, kitne din se. Label: flu hai ya nahi. Training: doctor ne saalon mein hazaron mareez dekhe aur nateeje jaane. Inference: aaj naya mareez aaya aur doctor ne andaza lagaya.
### R1.2
Classification dabba batata hai: spam/nahi, phal ki kism. Regression number batata hai: ghar ka daam, kal ka tapmaan.
### R1.3
Niyam saaf ho, example na hon, ya andaze se koi faisla na badle. Chauthi: ek bhi galti nahi chal sakti aur jaanch karne wala koi nahi.
### R1.4
Model ne ratt liya, samjha nahi. Ise overfitting kehte hain. Asli duniya mein 62% jaisa hi milega.
### R1.5
Baseline batata hai ki bina mehnat ke kitna milta hai. Uske bina 94% wala model live ho sakta hai, jabki "hamesha nahi" bolne se 95% milta.
### R1.6
```ml
def baanto(rows, hissa=0.7):
    if not 0 < hissa < 1:
        raise ValueError("hissa 0 aur 1 ke beech ho")
    kaat = round(len(rows) * hissa)
    return rows[:kaat], rows[kaat:]

purana, naya = baanto(["som", "mangal", "budh", "guru", "shukra"], 0.6)
print(purana, naya)
```
Phentna nahi hai, warna shukravaar dekh kar mangal ka andaza lagaoge.
### R1.7
Spam filter ki accuracy 97 se 98 hui, par jo 1% badha woh pehle bhi log khud delete kar dete the. Support ki shikayat utni hi rahi.
### P1
```ml
from sklearn.datasets import load_breast_cancer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

X, y = load_breast_cancer(return_X_y=True)
print(f"data: {X.shape[0]} rows, {X.shape[1]} features")
bacha, Xte, ybacha, yte = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=1)
Xtr, Xva, ytr, yva = train_test_split(
    bacha, ybacha, test_size=0.25, stratify=ybacha, random_state=1)

models = {
    "bewakoof": DummyClassifier(),
    "tree": DecisionTreeClassifier(max_depth=4, random_state=0),
    "KNN": make_pipeline(StandardScaler(), KNeighborsClassifier()),
    "logistic": make_pipeline(StandardScaler(), LogisticRegression()),
}
number = {}
print(f"{'model':<12}validation")
for naam, m in models.items():
    number[naam] = m.fit(Xtr, ytr).score(Xva, yva)
    print(f"{naam:<12}{number[naam]:.1%}")

chuna = max(number, key=number.get)
m = models[chuna]
print("Chuna:", chuna)
print(f"Test (sirf ek baar): {m.score(Xte, yte):.1%}")

def gino(X_, y_, had):
    """had: malignant (0) ki chance itni ho to mareez bolo"""
    mareez = m.predict_proba(X_)[:, 0] >= had
    chhoote = int(((y_ == 0) & ~mareez).sum())
    alarm = int(((y_ == 1) & mareez).sum())
    return chhoote, alarm

print("Chhoote hue mareez:", gino(Xte, yte, 0.5)[0],
      "/", int((yte == 0).sum()))
print("had   chhoote  jhoothe alarm (validation)")
for had in (0.5, 0.3, 0.1, 0.05):
    print(f"{had:<6}{gino(Xva, yva, had)[0]:<9}{gino(Xva, yva, had)[1]}")
print("Yeh seekhne ka project hai, asli ilaaj ke liye nahi.")
```
Validation do baar kaam aaya: model chunne mein, aur had dekhne mein. Had neeche karne par model jaldi "mareez" bolta hai: chhoote kam ya utne hi, jhoothe alarm zyada ya utne hi. Kaunsi had sahi hai, yeh doctor aur galti ki keemat batayegi, accuracy nahi.
