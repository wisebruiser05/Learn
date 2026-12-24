## Is book ko kaise padhein

Yeh book **ML Roadmap** page ke har topic ko sikhati hai: maths se lekar live model tak. Pehle **Python book** padh lo. List, dictionary, function aur class aani chahiye.

**Har chapter ka tareeka wahi hai:** kahani, matlab, code, line by line, galti, practice.

**Hints:** har sawaal ke neeche hint hai. Pehle khud socho, phir hint, solution sabse aakhir mein.

**Pehle haath se, phir library se.** Zaroori algorithm hum pehle khud likhenge, taaki andar ki baat samajh aaye. Phir wahi kaam library se karenge, kyunki naukri mein library hi chalti hai.

**Data kahan se aayega?** Har example ka data chhota hai. Ya to code khud banata hai, ya scikit-learn ke saath aata hai. Banaya hua data hoga to wahan likha hoga. Uske nateeje ko asli duniya ka sach mat maanna.

**Install karo:**

```sh norun
python -m venv venv
source venv/bin/activate
pip install numpy pandas scikit-learn matplotlib
```

Baaki libraries (XGBoost, PyTorch, MLflow) unke chapter mein aayengi.

**Roadmap ke saath kaise padhein?** Book ke aakhir mein **Topic Map** hai. Chapter khatam karo, phir roadmap page par us topic ko tick karo.

## Study Plan: tick lagate jao

{{TICKS}}

# Part 1: ML ki shuruaat

## 1. ML kya hai: aam wale chacha ka raaz

### Kahani
Aam wale chacha aam ko haath mein lekar bata dete hain: "yeh meetha niklega". Unke paas koi formula nahi hai. Unhone hazaron aam dekhe, chhue aur chakhe hain. Machine Learning mein computer ko bhi hum formula nahi dete. Hum use bahut saare aam dikhate hain, aur woh khud niyam dhoondta hai.

### Matlab kya hai
- **Machine Learning (ML)** = data se pattern seekhna, aur us pattern se naye par andaza lagana.
- **Feature** = jo hum dekh sakte hain. Aam ka wajan, narmi.
- **Label** = jo hum batana chahte hain. Meetha ya khatta. Ise **target** bhi kehte hain.
- **Example** ya **row** = ek aam, uske features aur label ke saath.
- **Training** = example dekh kar seekhna.
- **Model** = seekhne ke baad jo niyam bana.
- **Inference** ya **prediction** = model se naye aam ke baare mein poochna.

| | Niyam wala program | ML |
|---|---|---|
| Niyam kaun banata hai | insaan | data se nikalta hai |
| Kya chahiye | saaf niyam | bahut saare example |
| Galti | niyam galat ho to | hamesha thodi rahegi |
| Kaaran batana | aasaan | kabhi-kabhi mushkil |

### Code
Yahan 10 aam hain. Hum sirf ek feature lete hain, narmi (0 se 10). Pehle insaan ka niyam, phir computer ka khud dhoonda hua niyam:

```ml
narmi  = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
meetha = [0, 0, 0, 1, 0, 1, 1, 1, 1, 1]      # 1 = meetha

def sahi_kitne(had):
    andaza = [1 if n >= had else 0 for n in narmi]
    return sum(a == m for a, m in zip(andaza, meetha))

print("insaan ka niyam (narmi >= 8):", sahi_kitne(8), "/ 10")

# training: har had aazmao, sabse achhi rakho
sabse_achhi = max(range(1, 11), key=sahi_kitne)
print("seekhi hui had:", sabse_achhi)
print("us par:", sahi_kitne(sabse_achhi), "/ 10")

# inference: naya aam
naya = 6
print("naya aam meetha?", "haan" if naya >= sabse_achhi else "nahi")
```

Wahi kaam scikit-learn se, do feature ke saath:

```ml
from sklearn.tree import DecisionTreeClassifier, export_text

X = [[1, 200], [2, 180], [3, 260], [4, 300], [5, 150],
     [6, 280], [7, 240], [8, 310], [9, 200], [10, 290]]
y = [0, 0, 0, 1, 0, 1, 1, 1, 1, 1]

model = DecisionTreeClassifier(max_depth=2, random_state=0)
model.fit(X, y)                               # training
print(export_text(model, feature_names=["narmi", "wajan"]))
print("naya aam:", model.predict([[4, 290]])[0])   # inference
```

### Line by line
- `sahi_kitne` ek had lekar ginta hai ki kitne aam par andaza sahi baitha.
- Training ka matlab yahan bas itna tha: 10 had aazmao, sabse achhi rakho. Bade models mein bhi idea yahi hai: aise number dhoondo jinse galti kam ho.
- Seekhi hui had par bhi 10 mein se 9 hi sahi hain. Narmi 5 wala aam khatta nikla, narmi 4 wala meetha. Sirf ek feature se dono theek nahi ho sakte.
- `X` = features ki table, `y` = labels. ML ki duniya mein yahi do naam har jagah milenge.
- Tree ne khud do sawaal banaye. Unhe `export_text` se padh sakte ho. Har model itna saaf nahi hota.

Ek zaroori baat: humne model ko **unhi** aamon par jaancha jinse woh seekha tha. Yeh galat tareeka hai. Chapter 4 mein sahi tareeka aayega.

### Galti mat karna
Har kaam mein ML mat lagao. ML **mat** lagao jab:

- niyam saaf likha ja sakta hai (GST ka hisaab, umar 18 se upar hai ya nahi)
- example hi nahi hain
- ek bhi galti nahi chal sakti aur koi jaanchne wala bhi nahi
- andaza aane ke baad koi kuch alag karega hi nahi

### Yaad rakho
Feature dekho, label seekho, naye par andaza lagao. Niyam likh sakte ho to ML ki zaroorat nahi.

### Practice
Q1.1 Ghar ka kiraya batane wale model ke 4 features aur 1 label likho.
Q1.2 `meetha` ki list mein narmi 5 wale ko 1 kar do. Ab seekhi hui had kya hai, aur kitne sahi?
Q1.3 In mein se kahan ML lagaoge, kahan seedha niyam: (a) ATM mein PIN sahi hai ya nahi, (b) email spam hai ya nahi, (c) bijli ka bill, (d) photo mein kutta hai ya billi.
Q1.4 `sahi_kitne` ki jagah `galti_kitni` likho aur `min` se had dhoondo. Jawab wahi aana chahiye.
Q1.5 Tumhara dost bolta hai "model 10 mein 9 sahi hai, dukaan par laga dete hain". Tum kya poochoge?

## 2. ML ki kism: teacher, akele, ya inaam

### Kahani
Teen bachche alag tarah se seekhte hain. Riya ke paas teacher hai, jo har sawaal ka sahi jawab batati hai. Aman ko button ka dabba mila, bina kisi jawab ke. Usne khud rang aur size se dher bana diye. Chhotu cycle seekh raha hai: gira to dard, chala to maza. ML mein bhi yahi teen bade tareeke hain.

### Matlab kya hai

| Kism | Data mein jawab hai? | Kya milta hai | Example |
|---|---|---|---|
| **Supervised** | haan | naye ka jawab | spam, ghar ka daam |
| **Unsupervised** | nahi | chhupa hua dhaancha | grahakon ke dher |
| **Reinforcement** (RL) | nahi, par inaam milta hai | kya karna chahiye | game, robot |

Supervised ke do roop:

- **Classification** = kaunsa dabba? (spam ya nahi, kutta ya billi)
- **Regression** = kitna? (daam, tapmaan, kitne din)

Beech ke do tareeke, jab label kam hon:

- **Semi-supervised** = thode label, bahut saara bina label ka data. Dono se seekho.
- **Self-supervised** = data khud sawaal ban jaata hai. Vaakya ka ek shabd chhupao aur poochho kya tha. LLM ki badi padhai aise hi hoti hai.

Models ko aur teen tarah se bhi baantte hain. Interview mein yeh shabd aate hain:

- **Batch** = poore data par ek saath seekho, kabhi-kabhi dobara. **Online** = naya data aate hi thoda-thoda seekho.
- **Parametric** = tay ginti ke number seekhta hai, data kitna bhi ho (seedhi line). **Non-parametric** = data badhe to model bhi badh sakta hai (KNN, tree).
- **Model based** = seekh kar niyam rakhta hai, data phenk sakte ho. **Instance based** = purane example hi saath rakhta hai aur unse milata hai (KNN).

### Code
Ek hi data par teen tarah ke kaam. Data 6 grahakon ka hai: mahine mein kitni baar aaye, aur kitna kharch kiya:

```ml
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.cluster import KMeans

aana   = np.array([[1], [2], [3], [10], [11], [12]])
kharch = np.array([100, 210, 290, 1000, 1110, 1190])
wapas  = np.array([0, 0, 0, 1, 1, 1])     # agle mahine aaye?

r = LinearRegression().fit(aana, kharch)          # kitna?
print("regression, 5 baar aaye:", round(r.predict([[5]])[0]))

c = LogisticRegression().fit(aana, wapas)         # kaunsa?
print("classification, 9 baar aaye:", c.predict([[9]])[0])

k = KMeans(n_clusters=2, n_init=10, random_state=0)
dher = k.fit_predict(aana)                        # koi label nahi
print("unsupervised dher:", (dher == dher[0]).astype(int))
```

Reinforcement: do golgappe wale hain. Kaunsa achha hai, pehle se pata nahi. Bas khao aur inaam dekho:

```ml
import numpy as np

rng = np.random.default_rng(0)
asli = [0.4, 0.7]                 # achha lagne ki chance, hume pata nahi
baar, inaam = [0, 0], [0, 0]

for din in range(200):
    if rng.random() < 0.1 or 0 in baar:
        i = int(rng.integers(2))              # naya aazmao
    else:
        i = int(inaam[1] / baar[1] > inaam[0] / baar[0])
    baar[i] += 1
    inaam[i] += int(rng.random() < asli[i])

print("kitni baar gaye:", baar)
print("andaza:", [round(a / b, 2) for a, b in zip(inaam, baar)])
```

Online learning: data tukdon mein aata hai, model har tukde se thoda seekhta hai:

```ml
import numpy as np
from sklearn.linear_model import SGDClassifier

rng = np.random.default_rng(1)
m = SGDClassifier(random_state=0)
Xt = rng.normal(size=(500, 2)); yt = (Xt.sum(1) > 0).astype(int)

for hafta in range(1, 5):
    X = rng.normal(size=(20, 2)); y = (X.sum(1) > 0).astype(int)
    m.partial_fit(X, y, classes=[0, 1])       # sirf naya data
    print(f"hafta {hafta}: {m.score(Xt, yt):.0%} sahi")
```

### Line by line
- Regression ne number diya, classification ne dabba (0 ya 1). Dono mein `fit` ke andar jawab bhi diya tha.
- `KMeans` ko sirf `aana` diya, koi jawab nahi. Phir bhi usne kam aane wale aur zyada aane wale alag kar diye. Dher ka naam rakhna hamara kaam hai.
- RL wale mein `asli` humne sirf duniya banane ke liye likha. Seekhne wala code use kabhi seedha nahi dekhta, bas inaam dekhta hai. Zyada baar kahan gaya, khud dekho.
- 10% baar jaan-boojh kar kismat se chunte hain. Isse bina, shuru ki ek kharab plate ke baad achhi dukaan hamesha ke liye chhoot sakti thi. Chapter 58 mein poori baat.
- `partial_fit` purana data dobara nahi maangta. Har model mein yeh method nahi hota. Yahan sawaal aasaan tha, isliye pehle hafte mein hi 95% aa gaya. Aage number thoda gira bhi: online model har naye tukde ke saath hilta rehta hai, isliye live mein us par nazar rakhni padti hai.

### Galti mat karna
Sawaal ko galat kism mein mat daalo. "Agle hafte kitna doodh bikega" regression hai. Agar tumhe sirf itna chahiye ki "stock khatam hoga ya nahi", to wahi data classification ban jaata hai, aur aksar aasaan hota hai. Pehle dekho ki faisla kya lena hai.

Aur dher (clusters) ko sach mat maano. KMeans ko bolo 5 dher banao, to woh 5 bana hi dega, chahe data mein koi dher na ho.

### Yaad rakho
Jawab hai to supervised. Nahi hai to unsupervised. Inaam hai to reinforcement.

### Practice
Q2.1 Kism batao: (a) kal ka tapmaan, (b) news ko khel/film/desh mein baantna, (c) grahakon ke dher, (d) robot ka chalna seekhna, (e) chhupa hua shabd batana.
Q2.2 Ek hi data se ek regression sawaal aur ek classification sawaal banao: school ke bachchon ki haaziri ka register.
Q2.3 Golgappe wale code mein 0.1 ko 0 karke chalao, phir 1.0 karke. Kitni baar kahan gaye, aur kyun?
Q2.4 `KMeans` se 3 dher banwao. Kya teesra dher kaam ka hai?
Q2.5 KNN parametric hai ya non-parametric? Model based ya instance based? Kaaran likho.

## 3. ML project ka raasta: sawaal se live tak

### Kahani
Dadi ne kaha "dukaan theek kar do". Aman ne turant nayi machine kharid li. Dadi boli: "arre, mujhe to bas roz bachne wali 20 roti kam karni thi!" Aman ne sawaal samjhe bina kaam shuru kar diya. ML ke bahut se project isi tarah bekaar jaate hain.

### Matlab kya hai
Pehla kadam code nahi, **problem framing** hai: business ke sawaal ko ML ke sawaal mein badalna.

| Sawaal | Roti ki dukaan |
|---|---|
| Kya faisla lena hai? | subah kitni roti banayein |
| Kya batana hai (label)? | aaj kitni bikegi |
| Kab batana hai? | subah 6 baje |
| Us waqt kya pata hota hai (features)? | din, mausam ka andaza, kal ki bikri |
| Galti ki keemat? | bachi roti Rs 5, khoya grahak Rs 12 |
| Abhi kaise hota hai (**baseline**)? | roz 100 |

Do alag number hote hain:

- **ML metric** = model kitna sahi (galti, accuracy).
- **Business metric** = dukaan ko kya mila (paisa, samay, khush grahak).

Poora raasta:

```text
sawaal -> data -> EDA -> baseline -> features -> model
   ^                                               |
   |                                            jaanch
   +---- nazar rakho <---- live karo <-------------+
```

Yeh gol chakkar hai. Jaanch ke baad aksar wapas data par aana padta hai. **CRISP-DM** isi raaste ka mashhoor naam wala dhaancha hai: business samjho, data samjho, data taiyaar karo, model, jaanch, live.

Kaun kya karta hai:

| Role | Kaam |
|---|---|
| **Domain expert** | asli kaam ka jaankar, jaise dukaandaar |
| **Data analyst** | kya hua, report |
| **Data engineer** | data saaf aur samay par laana |
| **Data scientist** | sawaal, features, model |
| **ML engineer** | model ko live chalana aur sambhalna |

Chhoti company mein ek hi insaan yeh sab karta hai.

### Code
60 din ki roti ki bikri (data banaya hua hai). Teen tareeke, aur unka hisaab **rupaye** mein:

```ml
import numpy as np

rng = np.random.default_rng(3)
din = np.arange(60)
ravivar = din % 7 == 6
bikri = (90 + 40 * ravivar + rng.normal(0, 6, 60)).round().astype(int)

def nuksaan(banayi, bikni_thi):
    bachi = np.maximum(banayi - bikni_thi, 0) * 5
    khoya = np.maximum(bikni_thi - banayi, 0) * 12
    return int((bachi + khoya).sum())

purana, naya = slice(0, 42), slice(42, 60)       # samay se baanta
b, r = bikri[purana], ravivar[purana]

plan = {
    "roz 100 (abhi)": np.full(18, 100),
    "roz ka average": np.full(18, round(b.mean())),
    "din ke hisaab se": np.where(ravivar[naya], round(b[r].mean()),
                                 round(b[~r].mean())),
}
for naam, banayi in plan.items():
    galti = np.abs(banayi - bikri[naya]).mean()
    print(f"{naam:<17} galti {galti:4.1f} roti, "
          f"nuksaan Rs {nuksaan(banayi, bikri[naya])}")
```

Ab galti ki keemat dekho. Grahak khona mehnga hai, to thodi zyada roti banana faayde ka ho sakta hai:

```ml
import numpy as np

rng = np.random.default_rng(3)
ravivar = np.arange(60) % 7 == 6
bikri = (90 + 40 * ravivar + rng.normal(0, 6, 60)).round()
plan = np.where(ravivar, bikri[:42][ravivar[:42]].mean().round(),
                bikri[:42][~ravivar[:42]].mean().round())

def nuksaan(p, s):
    return int((np.maximum(p - s, 0) * 5 + np.maximum(s - p, 0) * 12).sum())

for extra in (0, 3, 6, 12):
    seekh = nuksaan(plan[:42] + extra, bikri[:42])
    print(f"+{extra:<2} roti: purane 42 din mein nuksaan Rs {seekh}")
```

### Line by line
- `purana` 42 din seekhne ke liye, `naya` 18 din jaanchne ke liye. Samay wale data mein hamesha purane se seekho aur naye par jaancho.
- "Din ke hisaab se" koi bada model nahi hai, bas ravivar ka alag average. Phir bhi woh dono seedhe tareekon se kam nuksaan deta hai. Yeh tumhara naya baseline hai: ab koi bhi bada model ise haraye, tabhi kaam ka.
- Doosre code mein har plan mein thodi roti jodi. `extra` humne **purane** dinon par chuna, naye par nahi, warna yeh cheating hoti.
- Galti ka number roti mein tha, faisla rupaye mein hua. Yahi ML metric aur business metric ka farak hai.

Kaam par ek panne ka note likho, code se pehle:

```text
Kiske liye   : dukaan ka cook
Kab          : roz subah 6 baje
Kya batayenge: aaj kitni roti bikegi
Woh kya karega: utni roti banayega
Aaj ka tareeka: roz 100
Jeet matlab  : hafte ka nuksaan aaj se kam se kam 30% kam
Fail ho to   : roz 100 par wapas
```

### Galti mat karna
Aisa feature mat socho jo faisle ke waqt pata hi nahi hota. "Aaj ki dopahar ki bheed" subah 6 baje nahi milegi, par purane register mein likhi hogi. Register se model banaoge to number shaandaar aayega, aur live mein model bekaar hoga. Har feature ke aage likho: **kab** milta hai.

### Yaad rakho
Faisla pehle, model baad mein. Baseline ko harao, aur jeet ko rupaye mein batao.

### Practice
Q3.1 "School mein bachche kam aa rahe hain, AI laga do." Upar wali table ke 6 sawaal bhar kar ise ML ka sawaal banao.
Q3.2 Bachi roti ka nuksaan Rs 12 aur khoye grahak ka Rs 5 kar do. Ab `extra` badhana chahiye ya ghatana? Code se dikhao.
Q3.3 Ek aur baseline jodo: "pichhle hafte isi din jitni biki". Uska nuksaan nikaalo.
Q3.4 In features mein se kaunse subah 6 baje milenge: kal ki bikri, aaj ka mausam andaza, aaj sham ki baarish, mahina, aaj ke kul grahak?
Q3.5 Model ki galti 5% kam hui par dukaan ko koi fayda nahi hua. Do kaaran socho.

## 4. Pehla model: poora chakkar

### Kahani
Aman ne maths ki kitaab ke 50 sawaal ratt liye. Teacher ne wahi 50 pooche, to 50 sahi. Phir teacher ne 10 **naye** sawaal diye, to 3 sahi. Asli number kaunsa hai? 3 wala. Model ka imtihaan bhi hamesha naye sawaalon se hota hai.

### Matlab kya hai
- **Train set** = jisse model seekhta hai.
- **Test set** = jo alag rakha hai, sirf imtihaan ke liye.
- **Accuracy** = kitne percent sahi.
- **scikit-learn** = Python ki sabse mashhoor ML library. Har model mein wahi method:

| Method | Kaam |
|---|---|
| `fit(X, y)` | seekho |
| `predict(X)` | jawab do |
| `predict_proba(X)` | har jawab ki chance do (sab models mein nahi) |
| `score(X, y)` | naapo |

- **DummyClassifier** = jaan-boojh kar bewakoof model. Jaise hamesha sabse aam jawab dena. Yeh tumhara **baseline** hai.

### Code
Data scikit-learn ke saath aata hai: 178 wine, 13 naap (features), 3 kism (label).

```ml
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split

d = load_wine()
X, y = d.data, d.target
print("table:", X.shape, "| kism:", d.target_names.tolist())
print("har kism kitni:", [int((y == k).sum()) for k in range(3)])

Xtr, Xte, ytr, yte = train_test_split(
    X, y, test_size=0.3, stratify=y, random_state=42)
print("train:", len(Xtr), "| test:", len(Xte))
```

Pehle bewakoof model, phir do asli:

```ml
from sklearn.datasets import load_wine
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

X, y = load_wine(return_X_y=True)
Xtr, Xte, ytr, yte = train_test_split(
    X, y, test_size=0.3, stratify=y, random_state=42)

models = {
    "bewakoof": DummyClassifier(strategy="most_frequent"),
    "tree": DecisionTreeClassifier(random_state=0),
    "padosi (KNN)": KNeighborsClassifier(),
    "scale + KNN": make_pipeline(StandardScaler(),
                                 KNeighborsClassifier()),
}
print(f"{'model':<14}{'train':>7}{'test':>7}")
for naam, m in models.items():
    m.fit(Xtr, ytr)
    print(f"{naam:<14}{m.score(Xtr, ytr):>7.0%}{m.score(Xte, yte):>7.0%}")
```

Ek hi baar baantna kismat bhi ho sakta hai. 20 alag tarah se baant kar dekho:

```ml
import numpy as np
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

X, y = load_wine(return_X_y=True)
number = []
for s in range(20):
    a, b, ya, yb = train_test_split(X, y, test_size=0.3,
                                    stratify=y, random_state=s)
    m = DecisionTreeClassifier(random_state=0).fit(a, ya)
    number.append(m.score(b, yb))
print(f"sabse kam {min(number):.0%}, sabse zyada {max(number):.0%}, "
      f"average {np.mean(number):.0%}")
```

### Line by line
- `stratify=y` se train aur test dono mein teeno kism ka anupaat same rehta hai.
- `random_state=42` se har baar wahi batwara hota hai. 42 mein koi jaadu nahi, koi bhi number chalega.
- Tree ka train number 100% hai. Yeh khushi ki baat nahi, usne ratt liya hai. Kaam ka number test wala hai.
- KNN akela kamzor tha, par `StandardScaler` ke saath bahut sudhra. KNN doori naapta hai, aur ek feature (proline) ke number sainkdon mein hain, isliye wahi sab par chhaya tha. Scaling ne sabko barabar mauka diya. Chapter 22 mein poori baat.
- `make_pipeline` scaling aur model ko ek dor mein baandhta hai. Scaler sirf train se seekhta hai, test se nahi.
- Aakhri code: wahi model, wahi data, sirf batwara alag, phir bhi number upar-neeche. Isliye "94% vs 92%" par turant faisla mat lo. Ilaaj **cross-validation** hai, Chapter 41.

### Galti mat karna
Test set ko baar-baar dekh kar model mat badlo. 30 model aazma kar test par sabse achha chuna, to test bhi practice paper ban gaya. Chunne ke liye alag **validation** set ya cross-validation use karo, aur test sirf ant mein, ek baar.

### Yaad rakho
Baanto, bewakoof model ko naapo, apna model sikhao, naye par jaancho. Train ka number sirf shak ke liye dekho.

### Practice
Q4.1 `test_size` ko 0.1 aur 0.7 karke tree chalao. Test number par bharosa kis mein kam hai, aur kyun?
Q4.2 `load_breast_cancer` data par bewakoof model aur `scale + KNN` ka test number nikaalo.
Q4.3 Tree mein `max_depth=2` lagao. Train aur test ka farak kaise badla?
Q4.4 KNN ke `predict_proba` se woh test wine dhoondo jin par model sabse kam pakka tha.
Q4.5 Data mein 95% "nahi" hai. Tumhara model 94% sahi hai. Boss khush hai. Tum kya bologe?

## Revision Test 1

R1.1 Feature, label, training, inference: ek hi example (doctor aur bukhar) se chaaron samjhao.
R1.2 Classification aur regression mein farak, do-do example ke saath.
R1.3 Teen haalat batao jab ML nahi lagana chahiye.
R1.4 Model train par 100%, test par 62%. Iska matlab kya hai?
R1.5 Baseline kyun zaroori hai? Ek galat faisla batao jo baseline na hone se ho sakta hai.
R1.6 Ek function `baanto(rows, hissa)` likho jo samay ke kram wali list ko purane aur naye hisse mein baante, bina phente.
R1.7 ML metric sudhra par business metric nahi. Ek example do.

## Project 1: Bimari Pehchano Mock

**Goal:** Ek chhota par imaandaar ML report program banao. Data `load_breast_cancer` hai. Program kai models ko ek hi tareeke se jaanche aur saaf batae ki bewakoof model se kitna behtar hain.

**Kaise dikhega:**

```text
data: 569 rows, 30 features
model            validation
bewakoof         62.3%
tree             ...
Chuna: ...
Test (sirf ek baar): ...
Chhoote hue mareez: ...
```

**Niyam:**

- Data teen hisson mein: 60% train, 20% validation, 20% test, teeno mein anupaat same.
- Model validation se chuno. Test sirf ek baar chalao.
- Aakhir mein batao kitne asli mareez model ne chhod diye. Is data mein label `0` ka matlab malignant (khatarnaak) hai.
- Report mein ek line ho ki yeh seekhne ka project hai, asli ilaaj ke liye nahi.

**Steps:**

1. `train_test_split` do baar chalao: pehle test alag, phir bache hue mein se validation.
2. Models ki dictionary banao, bewakoof ke saath.
3. Loop mein `fit` aur validation `score`.
4. Sabse achha chuno, test par ek baar jaancho.
5. Asli `0` mein se jinhe model ne `1` kaha, unhe gino.

**Extra challenge:** `predict_proba` se had badlo taaki chhoote hue mareez kam hon. Dekho kitne jhoothe alarm badhte hain. Had validation se chuno.
