# Part 2: Zaroori maths

## 5. Vector aur Matrix: kirane ki list ka ganit

### Kahani
Riya kirane ki dukaan par gayi. Ek parchi par likha tha kya kitna lena hai: 2 kilo chawal, 1 tel, 3 sabun. Deewar par rate list thi: 60, 150, 30. Dukaandaar ne kitna x rate karke sab jod diya. Bas, Riya ne **dot product** dekh liya. Phir dukaandaar ne 50 gharon ki parchi ek saath computer mein daali. Woh **matrix multiply** tha.

### Matlab kya hai
- **Vector** = number ki ek list, jisme jagah ka matlab hota hai. Pehla number chawal, doosra tel.
- **Dot product** = jodi-jodi guna karo, phir sab jodo. Jawab ek number.
- **Norm** = vector ki lambai: har number ka square, jod, phir root. Do vector ke farak ka norm = unke beech ki doori.
- **Cosine similarity** = dot product, dono ki lambai se bhaag. 1 matlab ek hi disha, 0 matlab koi rishta nahi, -1 matlab ulti disha.
- **Matrix** = number ki table. Rows aur columns. ML mein row = ek example, column = ek feature.
- **Matrix multiply** (`@`) = pehli table ki har row ka doosri table ke har column ke saath dot product.
- **Transpose** (`.T`) = rows ko columns bana do.
- **Inverse** = woh matrix jo asar ko ulta kar de. Jaise x 4 ka ulta x 1/4.
- **Eigenvector** = aisa teer jise matrix ghumati nahi, sirf lamba ya chhota karti hai. Kitna guna, woh **eigenvalue** hai.
- **Broadcasting** = chhoti list ko NumPy apne aap poori table par laga deta hai.

Shape ka niyam yaad rakho:

```text
(50 ghar x 3 cheez)  @  (3 cheez x 2 dukaan)  =  (50 ghar x 2 dukaan)
             ^           ^
             yeh dono same hone chahiye
```

### Code
Pehle haath se, phir NumPy se:

```ml
import math
import numpy as np

kitna = [2, 1, 3]            # chawal, tel, sabun
rate  = [60, 150, 30]

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

def norm(a):
    return math.sqrt(dot(a, a))

print("bill haath se:", dot(kitna, rate))
print("bill NumPy se:", np.array(kitna) @ np.array(rate))
print("norm [3, 4]:", norm([3, 4]), np.linalg.norm([3, 4]))

# kis dost ki pasand Riya jaisi hai? (meetha, teekha, khatta)
riya, aman, chhotu = [5, 1, 2], [10, 2, 4], [1, 5, 1]
for naam, v in [("aman", aman), ("chhotu", chhotu)]:
    cos = dot(riya, v) / (norm(riya) * norm(v))
    doori = norm([x - y for x, y in zip(riya, v)])
    print(f"{naam:<7} cosine {cos:.2f}  doori {doori:.2f}")
```

Ab teen ghar aur do dukaan ek saath:

```ml
import numpy as np

ghar = np.array([[2, 1, 3],        # Riya
                 [0, 2, 1],        # Aman
                 [5, 1, 0]])       # Dadi
rate = np.array([[60, 55],         # chawal: dukaan A, dukaan B
                 [150, 160],       # tel
                 [30, 25]])        # sabun
print("shapes:", ghar.shape, "@", rate.shape)
print(ghar @ rate)
print("rate.T shape:", rate.T.shape)

# broadcasting: har cheez par alag discount, poori table par
discount = np.array([0.9, 1.0, 0.5])       # shape (3,)
print(ghar * discount)
# har ghar ka kitna hissa: har row ko uske jod se bhaag
print((ghar / ghar.sum(axis=1, keepdims=True)).round(2))
```

Shape na mile to NumPy turant rok deta hai:

```ml fail
import numpy as np

ghar = np.ones((50, 3))
rate = np.ones((2, 3))          # ulti rakh di
print(ghar @ rate)
```

**Inverse ka idea.** 2 samosa + 1 chai = Rs 40. 1 samosa + 3 chai = Rs 45. Ek-ek ka daam?

```ml
import numpy as np

A = np.array([[2, 1], [1, 3]])
bill = np.array([40, 45])
print("solve  :", np.linalg.solve(A, bill))
print("inverse:", (np.linalg.inv(A) @ bill).round(6))

B = np.array([[2, 1], [4, 2]])     # doosra bill bas pehle ka doguna
print("rank:", np.linalg.matrix_rank(B), "of", len(B))
try:
    np.linalg.inv(B)
except np.linalg.LinAlgError as e:
    print("error:", e)
```

**Eigenvector ki tasveer.** Kai teer par wahi matrix lagao. Neela = pehle, laal = baad mein:

```ml fig
import matplotlib.pyplot as plt
import numpy as np

M = np.array([[2.0, 1.0], [1.0, 2.0]])
val, vec = np.linalg.eigh(M)
print("eigenvalues:", val.round(2))
v = vec[:, 1]
print("M @ v == bada eigenvalue * v:", np.allclose(M @ v, val[1] * v))

fig, ax = plt.subplots(figsize=(4.6, 4.6))
for k in np.deg2rad(np.arange(0, 180, 22.5)):
    a = np.array([np.cos(k), np.sin(k)])
    b = M @ a
    ax.plot([0, b[0]], [0, b[1]], color="tab:red", lw=1.5)
    ax.plot([0, a[0]], [0, a[1]], color="tab:blue", lw=3)
ax.set_aspect("equal"); ax.grid(alpha=0.3)
ax.set_title("neela: pehle, laal: matrix ke baad")
```

### Line by line
- Bill dono tareeke se 360 aaya. ML mein yahi hota hai: features x weights ka jod. Linear model ka poora andaza `X @ w + b` hai, yani hazaron logon ka "bill" ek line mein.
- Aman ke number Riya ke theek doguna hain. Cosine 1.00 hai (pasand ek jaisi), par doori zero nahi (Aman bas zyada khaata hai). Chhotu ka cosine kam hai. Sawaal ke hisaab se chuno: disha dekhni hai to cosine, matra bhi dekhni hai to doori.
- `ghar @ rate` ki pehli row Riya hai: dukaan A mein 360, dukaan B mein 345. Dadi ko bhi B sasti padegi, Aman ko A.
- `discount` ki shape `(3,)` thi aur table `(3, 3)`. NumPy ne use har row par laga diya. `keepdims=True` se jod ki shape `(3, 1)` rahi, isliye bhaag har row par sahi laga.
- `solve` se samosa Rs 15 aur chai Rs 10 nikla. Asli kaam mein `inv` ki jagah `solve` likho: tez hai aur number ki galti kam hoti hai.
- Matrix B mein doosra bill koi nayi baat nahi bata raha. Isliye rank 1 hai aur inverse banta hi nahi ("Singular matrix"). ML mein yahi tab hota hai jab ek column doosre ki copy ho (Chapter 26).
- Tasveer mein zyada tar teer lambe bhi hue aur ghoome bhi. 45 degree wala teer (upar-daayein) nahi ghooma, bas 3 guna lamba hua. Woh eigenvector hai. 135 degree wala bhi nahi ghooma aur uski lambai same rahi (eigenvalue 1), isliye uska laal teer neele ke neeche chhupa hai.
- PCA (Chapter 50) isi idea se data ki sabse "phaili hui" disha dhoondta hai. Wahan **SVD** bhi milega: kisi bhi matrix ko ghumao, kheencho, ghumao mein todna.

### Galti mat karna
Broadcasting chup-chaap galat jawab bhi de deta hai. `y` ki shape `(100,)` aur andaze ki `(100, 1)` ho to `y - andaza` ki shape `(100, 100)` ban jaati hai. Koi error nahi, par average galti bilkul galat. Ghataane se pehle shape chhaapo, ya code mein likho: `assert y.shape == andaza.shape`.

### Yaad rakho
Dot product = jodi guna, phir jod. `(a x b) @ (b x c)` se `(a x c)`. Shak ho to pehle `.shape` dekho.

### Practice
Q5.1 `[1, 0, 2]` aur `[3, 5, 1]` ka dot product aur dono ke norm haath se nikaalo, phir code se milao.
Q5.2 100 grahak, 8 features, 3 alag models ke weights. `X` aur `W` ki shape kya ho ki `X @ W` se har grahak ke 3 number milein?
Q5.3 `X` ek (4, 2) table banao. Bina loop ke har column ka average ghatao aur dikhao ki naye average 0 hain.
Q5.4 `y` (5,) aur `p` (5, 1) lekar upar wali broadcasting galti dikhao, phir theek karo.
Q5.5 5 films ke vector banao (action, comedy, drama) aur "Riya ko yeh film pasand aayi" se sabse milti film cosine se dhoondo.

## 6. Derivative aur Gradient: garam-thande nal ka khel

### Kahani
Aman naha raha hai. Paani bahut thanda hai. Usne garam nal zara sa ghumaya aur mehsoos kiya: behtar hua. Thoda aur ghumaya. Phir lagaa ab zyada garam ho gaya, to thoda wapas. Woh do cheez dekh raha tha: kis taraf ghumane se behtar hota hai, aur kitna. Yahi **derivative** hai. Model bhi apne number isi tarah ghumata hai.

### Matlab kya hai
- **Slope** = ek kadam aage jaane par kitna upar ya neeche. Plus matlab upar, minus matlab neeche, 0 matlab samtal.
- **Derivative** = kisi curve par ek jagah ka slope. "Isko zara sa badhaaun to nateeja kitna badlega?"
- **Partial derivative** = kai nal hain, par abhi sirf ek ghuma rahe hain. Baaki ko haath nahi lagaya.
- **Gradient** = saare partial derivative ek vector mein. Yeh sabse tez **upar** jaane ki disha hai. Neeche jaana ho to iska ulta.
- **Chain rule** = ek ke baad ek asar ho to slopes guna hote hain.
- **Minimum** = sabse neeche ki jagah, jahan slope 0 hai. **Local minimum** = aas-paas mein sabse neeche, par poore mein nahi.
- **Learning rate** = ek baar mein nal kitna ghumana hai.
- **Loss** = galti ka ek number. Training matlab loss ka minimum dhoondna.

Bas itne niyam se bahut kaam chal jaata hai:

| Function | Derivative |
|---|---|
| koi pakka number | 0 |
| `3 * w` | 3 |
| `w ** 2` | `2 * w` |
| `(w - 5) ** 2` | `2 * (w - 5)` |

### Code
Slope haath se naapo: zara sa aage, zara sa peeche, farak dekho.

```ml
def f(w):
    return (w - 5) ** 2          # loss, sabse kam w=5 par

def slope(f, w, h=1e-5):
    return (f(w + h) - f(w - h)) / (2 * h)

for w in (2, 5, 7):
    print(f"w={w}: loss {f(w)}, naapa {slope(f, w):+.3f}, "
          f"niyam se {2 * (w - 5):+d}")

# chain rule: chini -> mithaas -> khushi
# mithaas = 3 * chini,  khushi = mithaas ** 2
def khushi(chini):
    return (3 * chini) ** 2
chini = 2
print("chain rule:", 2 * (3 * chini) * 3,
      "| naapa:", round(slope(khushi, chini), 3))
```

Ab neeche utro. Learning rate teen tarah ka:

```ml
def slope(w):
    return 2 * (w - 5)

for lr in (0.01, 0.3, 1.1):
    w, raasta = 0.0, []
    for _ in range(8):
        w = w - lr * slope(w)          # slope ki ulti taraf
        raasta.append(round(w, 1))
    print(f"lr {lr:<4}", raasta)
```

Asli model mein do nal: `w` aur `b`. Gradient formula se, phir jaanch ki formula sahi hai:

```ml
import numpy as np

ghante = np.array([1.0, 2, 3, 4, 5])
number = np.array([12.0, 21, 33, 39, 52])

def loss(p):
    w, b = p
    return np.mean((w * ghante + b - number) ** 2)

def gradient(p):
    w, b = p
    galti = w * ghante + b - number
    return np.array([2 * np.mean(galti * ghante), 2 * np.mean(galti)])

def naapo(f, p, h=1e-5):               # numeric check
    g = np.zeros_like(p)
    for i in range(len(p)):
        aage, peeche = p.copy(), p.copy()
        aage[i] += h; peeche[i] -= h
        g[i] = (f(aage) - f(peeche)) / (2 * h)
    return g

p = np.array([1.0, 0.0])
print("formula:", gradient(p).round(4))
print("naapa  :", naapo(loss, p).round(4))

for kadam in range(2001):
    if kadam in (0, 10, 100, 2000):
        print(f"kadam {kadam:<5} w={p[0]:6.3f} b={p[1]:6.3f} "
              f"loss={loss(p):8.3f}")
    p -= 0.05 * gradient(p)
print("seedha jawab:", np.polyfit(ghante, number, 1).round(3))
```

Local minimum: shuruaat alag, nateeja alag.

```ml fig
import matplotlib.pyplot as plt
import numpy as np

f = lambda w: w ** 4 - 4 * w ** 2 + w
d = lambda w: 4 * w ** 3 - 8 * w + 1

fig, ax = plt.subplots(figsize=(5.6, 3.4))
x = np.linspace(-2.2, 2.1, 200)
ax.plot(x, f(x), color="gray")
for shuru, rang in ((-0.5, "tab:green"), (0.5, "tab:red")):
    w = shuru
    for _ in range(100):
        w -= 0.02 * d(w)
    ax.plot([shuru], [f(shuru)], "o", mfc="white", color=rang)
    ax.plot([w], [f(w)], "o", color=rang)
    print(f"shuru {shuru:+.1f} -> ruka {w:+.2f}, loss {f(w):.2f}")
ax.set_xlabel("w"); ax.set_ylabel("loss")
ax.set_title("khaali gola: shuru, bhara gola: ruka")
```

### Line by line
- `w=2` par slope -6: `w` badhao to loss ghatega. `w=7` par +4: ulta karo. `w=5` par 0: pahunch gaye.
- `h` bahut chhota hai par zero nahi. Aage aur peeche dono taraf naapne se jawab zyada sahi aata hai, isse **central difference** kehte hain.
- Chain rule: chini 1 badhi to mithaas 3 badhi, aur mithaas 1 badhi to khushi `2 * mithaas` badhi. Dono guna: 36. Neural network ki **backpropagation** yahi niyam baar-baar lagana hai (Chapter 60).
- `lr 0.01` sahi taraf ja raha hai par 8 kadam mein 1 tak bhi nahi pahuncha. `0.3` jaldi 5 par pahuncha. `1.1` har kadam par 5 ko paar karke aur door ja raha hai. Ise **diverge** hona kehte hain.
- `formula` aur `naapa` same hain, matlab humne derivative sahi nikaala. Naya formula likhte hi yeh jaanch karo.
- 2000 kadam ke baad `w` aur `b` wahi hain jo `np.polyfit` ne seedhe nikaale. Training ka matlab yahi hai.
- Tasveer mein do gaddhe hain. Hari shuruaat bayein gaddhe mein gayi, jo zyada gehra hai. Laal daayein gaddhe mein atak gayi. Seedhi line wale model ki loss mein ek hi gaddha hota hai, isliye wahan yeh dar nahi. Neural network mein kai gaddhe hote hain, par aam taur par ek achha gaddha kaafi hota hai.

**Jacobian aur Hessian**, do bade naam, chhoti baat. **Gradient** = ek jawab, kai button: har button ki dhalaan ki list. **Jacobian** = kai jawab, kai button: dhalaan ki poori **table**. **Hessian** = dhalaan ki dhalaan: gaddha kitna tez mudta hai.

```ml
import torch
from torch.autograd.functional import hessian, jacobian

def rasoi(x):                       # x = [chini, namak]
    return torch.stack([3 * x[0], x[0] * x[1]])   # mithaas, swaad

def loss(x):
    return x[0] ** 2 + 5 * x[1] ** 2

x = torch.tensor([2.0, 4.0])
print("Jacobian\n", jacobian(rasoi, x))
print("Hessian\n", hessian(loss, x))
```

Jacobian ki doosri row padho: swaad `chini x namak` hai, isliye chini badhane ka asar 4 (namak) aur namak badhane ka asar 2 (chini). Hessian mein 2 aur 10: doosri disha 5 guna tez mudti hai, isliye wahan bada kadam loge to uchhal jaoge. Yahan torch ne nikaala (Chapter 61), haath se nikalne ki zaroorat nahi padti.

### Galti mat karna
Loss `nan` ya bahut bada ho jaaye to log model badal dete hain. Pehle learning rate 10 guna kam karo aur features ko scale karo (Chapter 22). Zyada tar yahi kaaran hota hai. Doosri galti: gradient **jodna**. Upar jaana ho to jodo, neeche jaana ho to ghatao. Ek minus ka nishan bhoole to loss badhta jaayega.

### Yaad rakho
Derivative = "zara sa badlun to kya hoga". Gradient ke ulte chalo, chhote kadam se.

### Practice
Q6.1 `f(w) = 3 * w ** 2 + 2 * w` ka derivative niyam se nikaalo aur `w=4` par naap kar jaancho.
Q6.2 `(w - 5) ** 2` ke liye lr 0.5 aur 1.0 aazmao. Dono mein kya hota hai, aur kyun?
Q6.3 `loss(a, b) = (a - 2) ** 2 + (b + 1) ** 2` ka gradient likho aur gradient descent se minimum dhoondo.
Q6.4 `gradient` function mein jaan-boojh kar ek `2` hata do. Numeric check se dikhao ki galti pakdi gayi.
Q6.5 Tumhare dost ka loss har kadam par badh raha hai: 10, 40, 160, 640. Do sabse mumkin kaaran batao.

## 7. Probability aur Bayes: society ki jhoothi ghanti

### Kahani
Aman ki society ke gate par nayi machine lagi. Chor aaye to 99% baar ghanti bajti hai. Shareef aadmi par sirf 5% baar galti se bajti hai. Ek din ghanti baji aur guard chillaya: "99% pakka chor hai!" Dadi boli: "beta, gate se hazaar log nikalte hain, tab unme do chor hote hain." Dadi sahi thi. Is chapter mein hum ginenge kyun.

### Matlab kya hai
- **Probability** = kitni ummeed, 0 (kabhi nahi) se 1 (pakka).
- **Event** = jo ho sakta hai: "ghanti baji".
- **Conditional probability** `P(A | B)` = B ho chuka hai, ab A ki kitni chance. Padho: "A, jab B pata hai".
- **Independence** = ek ka hona doosre ki chance nahi badalta. Do sikke. Tab `P(A aur B) = P(A) x P(B)`.
- **Bayes theorem** = ulta sawaal ka jawab. Pata hai `P(ghanti | chor)`, chahiye `P(chor | ghanti)`.
- **Base rate** ya **prior** = saboot dekhne se pehle ki chance. Yahan chor kitne aam hain.
- **Posterior** = saboot dekhne ke baad ki chance.
- **Base rate mistake** = prior bhool jaana. Guard ne yahi kiya.
- **Expected value** = lambe samay ka average nateeja: har nateeja x uski chance, sab ka jod.

```text
                 P(ghanti | chor) x P(chor)
P(chor | ghanti) = --------------------------
                        P(ghanti)
```

### Code
Pehle sirf ginti. 1,00,000 log, 1000 mein 2 chor:

```ml
log = 100_000
chor = log * 2 // 1000
shareef = log - chor

sahi_ghanti = chor * 0.99
jhoothi_ghanti = shareef * 0.05
print("chor:", chor, "| shareef:", shareef)
print(f"chor par ghanti: {sahi_ghanti:.0f}")
print(f"shareef par ghanti: {jhoothi_ghanti:.0f}")
print(f"P(chor | ghanti) = "
      f"{sahi_ghanti / (sahi_ghanti + jhoothi_ghanti):.1%}")

def bayes(prior, pakda, jhootha):
    upar = pakda * prior
    return upar / (upar + jhootha * (1 - prior))

print("\nprior    ek ghanti   do ghanti")
for prior in (0.002, 0.05, 0.3):
    ek = bayes(prior, 0.99, 0.05)
    do = bayes(ek, 0.99, 0.05)        # purana jawab ab naya prior
    print(f"{prior:<8} {ek:<11.1%} {do:.1%}")
```

Formula par shak ho to **simulation** karo: computer se lakhon baar khel khilwao.

```ml
import numpy as np

rng = np.random.default_rng(0)
n = 1_000_000
chor = rng.random(n) < 0.002
ghanti = np.where(chor, rng.random(n) < 0.99, rng.random(n) < 0.05)
print(f"P(ghanti | chor) = {ghanti[chor].mean():.1%}")
print(f"P(chor | ghanti) = {chor[ghanti].mean():.1%}")

# independence: do sikke, aur do cheezein jo judi hui hain
a, b = rng.random(n) < 0.5, rng.random(n) < 0.5
print("sikke  :", (a & b).mean().round(3), "~", (a.mean() * b.mean()).round(3))
baarish = rng.random(n) < 0.3
chhata = np.where(baarish, rng.random(n) < 0.8, rng.random(n) < 0.1)
print("chhata :", (baarish & chhata).mean().round(3), "vs",
      (baarish.mean() * chhata.mean()).round(3))
```

**Expected value** se faisla. Mele ka lucky draw, aur ek asli kaam wala sawaal:

```ml
import numpy as np

# ticket Rs 20: 1% chance Rs 500, 10% chance Rs 50
inaam  = np.array([500, 50, 0])
chance = np.array([0.01, 0.10, 0.89])
print("ek ticket ka average inaam: Rs", round(inaam @ chance, 2))

# transaction roken? galat rok = Rs 50, chhoota fraud = Rs 4000
for p in (0.005, 0.0125, 0.05):
    rok, jaane_do = (1 - p) * 50, p * 4000
    print(f"fraud chance {p:.2%}: rokne ka nuksaan {rok:6.2f}, "
          f"na rokne ka {jaane_do:6.2f} ->",
          "roko" if rok < jaane_do else "jaane do")

# bahut chhoti chance guna karo to computer 0 bol deta hai
p = np.full(400, 0.1)
print("guna:", p.prod(), "| log ka jod:", np.log(p).sum().round(1))
```

### Line by line
- 1,00,000 mein 200 chor aur 99,800 shareef. Shareef par sirf 5% galti bhi 4990 jhoothi ghanti hai. Chor wali ghanti 198. Isliye ghanti ke baad bhi chor hone ki chance sirf 3.8% hai, 99% nahi.
- Pehli ghanti ne chance 0.2% se 3.8% ki. Doosri alag jaanch ne 44% ki. Saboot judta hai: pehla posterior agla prior ban jaata hai. Shart yeh hai ki dono jaanch independent hon. Wahi machine dobara bajao to nayi baat nahi pata chalti.
- Prior badla to jawab bahut badla. 30% prior par ek hi ghanti kaafi bhaari hai. Isliye wahi medical test alag logon mein alag matlab rakhta hai.
- Simulation ne bhi lagbhag wahi number diye. Maths aur ginti dono mile to bharosa.
- Sikkon mein guna karna sahi baitha. Baarish aur chhate mein asli 0.24 hai par guna karne se kam aata hai: dono jude hain, isliye seedha guna galat hai.
- Ticket Rs 20 ka hai, average inaam Rs 10. Ek baar jeet sakte ho, par lambe samay mein haar.
- Fraud wale mein sirf 5% shak par bhi rokna sasta hai, kyunki chhoota fraud mehnga hai. 1.25% par faisla lagbhag barabari ka hai. **Threshold** 50% hona zaroori nahi (Chapter 35).
- 400 chhoti chance guna ki to 0 aa gaya (**underflow**). Log ka jod sambhal gaya. Isliye Naive Bayes aur neural network log mein ginte hain.

### Galti mat karna
"Model 99% sahi pakadta hai" sun kar maan lena ki uska har alarm 99% sahi hai. Yeh do alag sawaal hain: `P(alarm | fraud)` aur `P(fraud | alarm)`. Kam hone wali cheez (fraud, bimari, machine fail) mein zyada tar alarm jhoothe ho sakte hain. Live karne se pehle ginno: roz kitne alarm aayenge, aur unhe dekhne wale kitne log hain?

### Yaad rakho
Ulta sawaal poochho to prior mat bhoolo. Confuse ho to 1,00,000 log likho aur gino.

### Practice
Q7.1 Bimari 1000 mein 10 logon ko hai. Test 90% bimaron ko pakadta hai, 9% swasth logon par jhootha. Positive aaya to bimari ki chance?
Q7.2 Do paase phenko. Jod 7 aane ki chance ginti se nikaalo, phir simulation se.
Q7.3 Mele ka khel: Rs 30 do, 6 aaya to Rs 120 milega. Khelna chahiye? Kitne inaam par khel barabari ka hoga?
Q7.4 30 bachchon ki class mein kisi do ka janamdin ek hi din hone ki chance simulation se nikaalo (365 din, sab barabar maano).
Q7.5 Spam filter: 20% mail spam. "Inaam" shabd 40% spam mein aur 2% achhi mail mein aata hai. "Inaam" wali mail spam hone ki chance?

## 8. Distributions: halwai ke laddu

### Kahani
Halwai ka har laddu 50 gram ka hona chahiye. Par koi 48 ka hai, koi 52 ka. 70 gram wala shayad hi kabhi. Agar 1000 laddu taul kar unke dher banao, to beech mein uncha pahaad banega aur kinaare khaali. Dher ki is shakal ko **distribution** kehte hain. Alag kaam ki alag shakal hoti hai, aur shakal pehchaan li to aage ka hisaab aasaan.

### Matlab kya hai

| Distribution | Kab banti hai | Example |
|---|---|---|
| **Normal** (ghanti jaisi) | bahut saare chhote-chhote asar judein | laddu ka wajan, kad |
| **Uniform** | sab barabar | paasa, random number |
| **Binomial** | n baar koshish, har baar haan/na | 20 mein se kitne grahak khareedenge |
| **Poisson** | tay samay mein kitni baar hua | ek ghante mein kitne phone |
| **Long tail** (lambi poonch) | zyada tar chhote, kuch bahut bade | kamai, order ka daam, video ke views |

- **Population** = sab ke sab. **Sampling** = usme se kuch uthana. ML mein hum hamesha sample par kaam karte hain.
- **Central Limit Theorem (CLT)** = data ki shakal kaisi bhi ho, bade sample ke **average** ki shakal normal jaisi ho jaati hai. (Simplified: poonch bahut hi bhaari ho to yeh dheere hota hai ya toot jaata hai.)
- **Standard error** = sample ka average kitna hilta hai. Lagbhag `std / sqrt(n)`.
- **68-95-99.7 niyam** = normal mein average se 1, 2, 3 std ke andar itne percent data.
- **Entropy** = hairani ya uljhan ka naap, **bits** mein. Pakka pata ho to 0. Sikka barabar ka ho to 1 bit.

### Code
Chaar shakal ek saath dekho:

```ml fig
import matplotlib.pyplot as plt
import numpy as np

rng = np.random.default_rng(0)
data = {
    "normal: laddu (gram)": rng.normal(50, 2, 5000),
    "binomial: 20 mein kitne": rng.binomial(20, 0.3, 5000),
    "poisson: phone per ghanta": rng.poisson(4, 5000),
    "long tail: order (Rs)": rng.lognormal(6, 1, 5000),
}
fig, axs = plt.subplots(2, 2, figsize=(7.2, 4.8))
for ax, (naam, x) in zip(axs.flat, data.items()):
    khaane = 40 if naam[0] in "nl" else np.arange(x.max() + 2) - 0.5
    ax.hist(x[x < 4000], bins=khaane, color="tab:blue",
            edgecolor="white", lw=0.4)
    ax.axvline(x.mean(), color="tab:red")
    ax.axvline(np.median(x), color="black", ls="--")
    ax.set_title(naam, fontsize=10)
    print(f"{naam:<27} mean {x.mean():6.1f}  median {np.median(x):6.1f}")
fig.suptitle("laal: mean, kaali tooti: median")
fig.tight_layout()
```

SciPy se asli sawaalon ke jawab:

```ml
import numpy as np
from scipy import stats

laddu = stats.norm(50, 2)
print(f"46 se 54 ke beech: {laddu.cdf(54) - laddu.cdf(46):.1%}")
print(f"45 se halka: {laddu.cdf(45):.2%}")

grahak = stats.binom(20, 0.3)
print(f"20 mein theek 6 khareedein: {grahak.pmf(6):.1%}")
print(f"10 ya zyada: {grahak.sf(9):.1%}")

phone = stats.poisson(4)
print("95% ghanton mein itne ya kam phone:", int(phone.ppf(0.95)))

# log normal na ho to 3-std ka niyam dhokha deta hai
rng = np.random.default_rng(0)
order = rng.lognormal(6, 1, 100_000)
had = order.mean() + 3 * order.std()
print(f"mean+3std ke upar: {np.mean(order > had):.2%} "
      f"(normal hota to {stats.norm.sf(3):.2%})")
print(f"sabse bade 1% order = kul bikri ka "
      f"{np.sort(order)[-1000:].sum() / order.sum():.0%}")
```

**CLT** apni aankh se. Order ki shakal lambi poonch wali hai, par average ki?

```ml
import numpy as np
from scipy.stats import skew

rng = np.random.default_rng(1)
std = np.sqrt((np.e - 1) * np.exp(2 * 6 + 1))      # lognormal ka asli std
print("n      averages ka std   std/sqrt(n)   tedhapan")
for n in (1, 10, 100, 1000):
    avg = rng.lognormal(6, 1, (5000, n)).mean(axis=1)
    print(f"{n:<6} {avg.std():<17.1f} {std / n ** 0.5:<13.1f} "
          f"{skew(avg):.1f}")
```

**Entropy** khud banao:

```ml
import math

def entropy(chances):
    return -sum(p * math.log2(p) for p in chances if p > 0) + 0.0

for naam, p in [("pakka", [1.0]), ("sikka", [0.5, 0.5]),
                ("tedha sikka", [0.9, 0.1]), ("paasa", [1 / 6] * 6)]:
    print(f"{naam:<12} {entropy(p):.2f} bits")
```

### Line by line
- Pehle teen graph mein mean aur median paas-paas hain. Long tail wale mein mean daayein khisak gaya: kuch bahut bade order use kheench rahe hain. (Rs 4000 se bade order hain, par graph mein nahi dikhaye, warna baaki sab ek patli lakeer ban jaata.)
- Normal ke liye 2 std ke andar 95% aaya, jaisa niyam kehta hai.
- `pmf` = theek itna hone ki chance. `cdf` = itna ya isse kam. `sf` = isse zyada. `ppf` = ulta sawaal: kitne tak 95% ho jaata hai. Call centre mein log rakhne ka hisaab `ppf` se hota hai: average 4 hai, par 8 phone ki taiyaari rakho.
- Lambi poonch mein "mean + 3 std ke upar" wale 1% se bhi zyada nikle, jabki normal mein lagbhag 0.13% hote. Isliye outlier ka andha niyam yahan galat alarm dega (Chapter 19).
- Sabse bade 1% order akele kul bikri ka 9% hain. Aise data mein average galti kuch hi orders se tay hoti hai. `log` lena madad karta hai (Chapter 24).
- CLT: `n` badhne par averages ka std `std / sqrt(n)` ke paas-paas chalta hai. 100 guna data par galti sirf 10 guna kam. Tedhapan 0 ki taraf jaata hai, par dheere, kyunki poonch bhaari hai.
- Entropy: paase mein sabse zyada uljhan, pakki baat mein 0. Decision tree isi se sawaal chunta hai (Chapter 39), aur classification ki **log loss** isi parivaar ki hai.

### Galti mat karna
Har cheez ko normal maan lena. Website ka response time, kamai, order value aur views lambi poonch wale hote hain. Wahan "average 200 ms" bolna adhoora hai. **p95** ya **p99** bolo: 95% log itne se kam rukte hain. Aur Poisson mein bhi shart hai: ghatnayein ek doosre se independent hon. Cricket match khatam hote hi 500 order aaye to Poisson galat andaza dega.

### Yaad rakho
Pehle histogram, phir formula. Average ki shakal normal hoti hai, data ki zaroori nahi.

### Practice
Q8.1 Kaunsi distribution: (a) ek din mein website par error ki ginti, (b) 50 mein se kitne bachche paas, (c) logon ki kamai, (d) paasa, (e) machine se bhari bottle ka paani.
Q8.2 Bottle normal(1000, 5) ml hai. 990 se kam wali bottle reject hoti hai. 10,000 mein kitni reject? 
Q8.3 Dukaan par ghante mein average 6 grahak aate hain. 12 ya zyada aane ki chance? Kitne grahak ki taiyaari rakhein ki 99% ghante sambhal jaayein?
Q8.4 Uniform data (0 se 1) lekar CLT dikhao: 5000 baar 30 number ka average lo, std nikaalo aur `std / sqrt(n)` se milao.
Q8.5 Do dabbe: ek mein 5 laal 5 neele, doosre mein 9 laal 1 neela. Dono ki entropy nikaalo. Decision tree kaunsa dabba pasand karega?

## 9. Statistics: data ka haal, cricket ke scoreboard se

### Kahani
Aman ke paanch match ke run: 12, 8, 10, 14, 156. Woh sabko bolta hai "mera average 40 hai". Par asal mein paanch mein se chaar baar woh 15 bhi nahi bana paya. Average jhooth nahi bol raha, par poori baat bhi nahi bata raha. Statistics ka kaam hai kam number mein **sahi** haal batana.

### Matlab kya hai
Beech kahan hai:

- **Mean** = jod / ginti. Ek bada number ise kheench leta hai.
- **Median** = line mein lagao, beech wala. Ek ajeeb number se nahi hilta.
- **Mode** = sabse zyada baar aane wala. Category ke liye bhi chalta hai.

Kitna phaila hai:

- **Variance** = average se doori ka square, uska average. **Standard deviation (std)** = uska root, isliye unit wahi (run).
- **Percentile** = itne percent data isse neeche. 25, 50, 75 wale ko **quartile** kehte hain.
- **IQR** = 75 percentile minus 25 percentile. Beech ke aadhe data ki chaudaai.

Do cheezein saath kaise chalti hain:

- **Covariance** = saath badhti hain (plus) ya ulti (minus). Par number unit par tika hai.
- **Correlation** = covariance ko dono ke std se bhaag. Hamesha -1 se +1. **Pearson** seedhi line ka rishta naapta hai, **Spearman** sirf kram (rank) ka.
- **Causation** = ek ki **wajah** se doosra. Correlation se yeh sabit nahi hota.
- **Confounder** = chhupa hua teesra kaaran jo dono ko hila raha hai.
- **Simpson's paradox** = har group mein ek jeet raha hai, par sab jodo to doosra jeet jaata hai.

### Code
```ml
import numpy as np

run = np.array([12, 8, 10, 14, 156])
def variance(x, ddof=0):
    m = sum(x) / len(x)
    return sum((v - m) ** 2 for v in x) / (len(x) - ddof)

print("mean", run.mean(), "| median", np.median(run))
print("variance", variance(run), np.var(run))
print("std (sample)", round(variance(run, 1) ** 0.5, 2),
      round(np.std(run, ddof=1), 2))
p25, p75 = np.percentile(run, [25, 75])
print("p25", p25, "| p75", p75, "| IQR", p75 - p25)

bina = run[run < 100]
print("156 hatao: mean", bina.mean(), "| median", np.median(bina))
```

Correlation khud banao, aur uski kamzori dekho:

```ml
import numpy as np
from scipy.stats import pearsonr, spearmanr

def corr(x, y):
    dx, dy = x - x.mean(), y - y.mean()
    cov = (dx * dy).mean()
    return cov / (x.std() * y.std())

x = np.arange(-5, 6).astype(float)
for naam, y in {"seedha 2x": 2 * x, "ulta -x": -x,
                "gol x^2": x ** 2, "tez e^x": np.exp(x)}.items():
    print(f"{naam:<10} khud {corr(x, y):+.2f}  "
          f"pearson {pearsonr(x, y)[0]:+.2f}  "
          f"spearman {spearmanr(x, y)[0]:+.2f}")
```

**Confounder:** ice cream bechne se pankhe nahi bikte. Garmi dono ko bechti hai (data banaya hua hai):

```ml
import numpy as np

rng = np.random.default_rng(0)
garmi = rng.uniform(20, 42, 1000)
ice   = 10 * garmi + rng.normal(0, 40, 1000)
pankhe = 2 * garmi + rng.normal(0, 8, 1000)
print("sab din     :", np.corrcoef(ice, pankhe)[0, 1].round(2))
ek_jaise = (garmi > 30) & (garmi < 31)
print("30-31 degree:", np.corrcoef(ice[ek_jaise], pankhe[ek_jaise])[0, 1]
      .round(2), f"({ek_jaise.sum()} din)")

# ice cream ki sale zabardasti badhao: pankhe hile kya?
ice_sale = ice + 200
print("sale ke baad pankhe:", pankhe.mean().round(1), "(wahi)")
```

**Simpson's paradox:** do courier, kaun time par pahunchata hai?

```ml
import pandas as pd

d = pd.DataFrame({
    "courier": ["Tez", "Tez", "Pakka", "Pakka"],
    "doori":   ["paas", "door", "paas", "door"],
    "parcel":  [900, 100, 200, 800],
    "samay_par": [810, 50, 184, 480],
})
d["percent"] = 100 * d.samay_par / d.parcel
print(d.to_string(index=False))
kul = d.groupby("courier")[["parcel", "samay_par"]].sum()
print("\nkul milakar:")
print((100 * kul.samay_par / kul.parcel).round(1).to_string())
```

### Line by line
- Mean 40, median 12. Dono sahi hain, sawaal alag hai. "Kul run kitne honge" ke liye mean, "aam din kaisa hota hai" ke liye median.
- 156 hataya to mean 40 se 11 par gira, median 12 se 11 par. Isliye median ko **robust** kehte hain.
- `ddof=1` matlab `n` ki jagah `n - 1` se bhaag. Sample se poori duniya ka andaza lagate waqt yahi use hota hai. Dhyan: NumPy ka default 0 hai, Pandas ka `.std()` default 1.
- `gol x^2` mein rishta ekdum pakka hai par correlation 0. Correlation sirf seedhi line dekhta hai. Hamesha scatter plot bhi dekho. `e^x` mein kram pakka hai, isliye Spearman 1, Pearson kam.
- Ice cream aur pankhe ka rishta mazboot dikha. Ek hi garmi wale din liye to lagbhag gayab. Aur ice cream ki sale badhane se pankhe nahi hile. Model ke liye correlation kaam ka hai (andaza), par **faisle** ke liye causation chahiye.
- Courier: Pakka paas mein bhi behtar (92 vs 90), door mein bhi (60 vs 50). Phir bhi kul mein Tez 86% aur Pakka 66.4%. Kaaran: Tez ke paas zyada tar aasaan (paas wale) parcel the. Kul number ne galat kahani batayi.

### Galti mat karna
Report mein sirf ek kul number dena. Boss Tez ko chun leta aur door ke grahak naraaz hote. Hamesha poochho: "kya group alag-alag mushkil ke hain?" Phir group ke hisaab se todo. ML mein bhi: model ka kul number achha, par ek sheher ya ek umar ke group mein bekaar, yeh roz hota hai.

Causation sabit karna ho to **experiment** karo: logon ko random do group mein baanto (A/B test, agla chapter). Purane data se bhi kuch kiya ja sakta hai (causal inference), par woh alag aur mushkil vishay hai.

### Yaad rakho
Mean ke saath median, beech ke saath phailaav, kul ke saath group. Saath chalna wajah nahi hota.

### Practice
Q9.1 Kamai (hazaar mein): 20, 22, 25, 25, 28, 30, 900. Mean, median, mode nikaalo. Naukri ke vigyapan mein kaunsa imaandaar hai?
Q9.2 Do batsman: A = 40, 42, 38, 41, 39 aur B = 0, 100, 5, 95, 0. Mean aur std nikaalo. Aakhri over mein kise bhejoge?
Q9.3 "Jin bachchon ke ghar zyada kitaabein hain unke number zyada aate hain." Kya sabko kitaabein baant dene se number badhenge? Confounder socho.
Q9.4 `x = [1, 2, 3, 4, 100]`, `y = [1, 2, 3, 4, -50]`. Pearson aur Spearman nikaalo. Aakhri point hata kar phir nikaalo.
Q9.5 Apna Simpson's paradox banao: do dawai, halke aur gambhir mareez. Table aur kul dono dikhao.

## 10. Farak asli hai ya kismat: biscuit ka imtihaan

### Kahani
Riya bolti hai: "main aankh band karke bata sakti hoon kaunsa biscuit mehnga wala hai". Aman ne 10 baar chakhaya, Riya 8 baar sahi. Kya sach mein pehchaanti hai, ya tukka? Aman ne sikka uchhaal kar dekha: sirf tukke se 8 ya zyada kitni baar aata hai? Bahut kam baar aata hai to maano, varna nahi. Yahi **hypothesis test** hai: "agar sab kismat hoti, to aisa nateeja kitni baar dikhta?"

### Matlab kya hai
- **Sampling error** = sample poori duniya nahi hai, isliye number thoda idhar-udhar hoga hi.
- **Confidence interval (CI)** = ek number ki jagah ek range. 95% CI ka tareeka 100 baar dohrao to lagbhag 95 range asli number ko pakdengi.
- **Bootstrap** = apne hi sample se dobara-dobara (wapas daal kar) sample uthao, aur dekho number kitna hilta hai. Formula ki zaroorat nahi.
- **Null hypothesis** = "koi farak nahi, sab kismat".
- **p-value** = null sach ho to itna bada ya isse bada farak dikhne ki chance. Chhota p matlab kismat se mushkil.
- **t-test** = do group ke **average** mein farak. **Chi-square test** = do group ki **ginti** (haan/na, category) mein farak.

| | Asal mein farak nahi | Asal mein farak hai |
|---|---|---|
| Humne kaha "farak hai" | **Type 1 error** (jhootha alarm) | sahi |
| Humne kaha "saabit nahi" | sahi | **Type 2 error** (chhoot gaya) |

- **Alpha** = kitna Type 1 error manzoor hai, aksar 5%.
- **Power** = asli farak ho to use pakadne ki chance. Aksar 80% rakhte hain. Kam data = kam power.
- **Multiple testing** = 20 cheez jaancho to ek kismat se "jeet" hi jaayegi.
- **Effect size** = farak kitna **bada** hai. p-value yeh nahi batata.

### Code
Riya ka imtihaan, phir bootstrap CI:

```ml
import numpy as np

rng = np.random.default_rng(0)
tukke = rng.binomial(10, 0.5, 100_000)          # sirf sikka
print(f"tukke se 8 ya zyada: {np.mean(tukke >= 8):.1%}")

# 40 grahak ka intezaar (minute), data banaya hua
intezaar = rng.exponential(12, 40)
print(f"sample ka average: {intezaar.mean():.1f}")
baar = rng.choice(intezaar, (10_000, 40), replace=True)
for naam, x in [("mean", baar.mean(axis=1)),
                ("median", np.median(baar, axis=1))]:
    a, b = np.percentile(x, [2.5, 97.5])
    print(f"{naam:<7} 95% CI: {a:.1f} se {b:.1f}")
```

**Do group ka farak.** Pehle khud (permutation test), phir SciPy:

```ml
import numpy as np
from scipy import stats

rng = np.random.default_rng(4)
purana = rng.normal(30, 8, 60)       # delivery ke minute
naya   = rng.normal(26, 8, 60)       # naya raasta
farak = purana.mean() - naya.mean()

# "koi farak nahi" to naam ka koi matlab nahi: phento aur dobara gino
sab = np.concatenate([purana, naya])
phente = np.array([(lambda s: s[:60].mean() - s[60:].mean())
                   (rng.permutation(sab)) for _ in range(10_000)])
print(f"farak {farak:.2f} minute")
print(f"permutation p = {np.mean(np.abs(phente) >= abs(farak)):.4f}")

t = stats.ttest_ind(purana, naya, equal_var=False)       # Welch t-test
ci = t.confidence_interval(0.95)
print(f"t-test      p = {t.pvalue:.4f}")
print(f"farak ka 95% CI: {ci.low:.2f} se {ci.high:.2f}")
```

**Ginti ke liye chi-square.** Laal button par 1000 mein 52 click, hare par 1000 mein 74:

```ml
from scipy.stats import chi2_contingency

table = [[52, 948],      # laal: click, nahi
         [74, 926]]      # hara
chi2, p, dof, ummeed = chi2_contingency(table)
print("farak na hota to click:", ummeed[:, 0])
print(f"chi2 {chi2:.2f}, p = {p:.3f}")

# wahi percent, 4 guna data
p4 = chi2_contingency([[4 * v for v in r] for r in table])[1]
print(f"4 guna data: p = {p4:.6f}")
```

**Kitna data chahiye (power), aur multiple testing ka jaal:**

```ml
import numpy as np
from scipy import stats
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

for naya in (0.06, 0.055, 0.052):
    e = proportion_effectsize(naya, 0.05)
    n = NormalIndPower().solve_power(e, alpha=0.05, power=0.8)
    print(f"5% -> {naya:.1%} pakadne ko har group mein {n:,.0f} log")

rng = np.random.default_rng(5)          # 20 button, asal mein sab barabar
p = [stats.ttest_ind(rng.normal(0, 1, 200), rng.normal(0, 1, 200)).pvalue
     for _ in range(20)]
print("\n20 bekaar jaanch, p < 0.05:", sum(v < 0.05 for v in p))
print("Holm sudhaar ke baad:", multipletests(p, method="holm")[0].sum())
print(f"kam se kam ek jhooth ki chance: {1 - 0.95 ** 20:.0%}")
```

### Line by line
- Tukke se 8 ya zyada sirf 5.5% baar. Yeh 5% ki lakeer ke bilkul paas hai. Imaandaar jawab: "shayad pehchaanti hai, 20 baar aur chakhao".
- Average 10.0 aaya, par data humne 12 ke average se banaya tha. Yahi sampling error hai. CI (7.6 se 12.6) ne 12 ko pakad liya. Range kaafi chaudi hai: 40 grahak se bas itna hi pata chalta hai. Bootstrap ka tareeka median, ratio, model ki accuracy, sab par chalta hai.
- Permutation test ka idea poora p-value samjha deta hai: naam phento, farak dekho, gino kitni baar asli jitna bada aaya. t-test ka p uske paas hi aaya.
- `equal_var=False` wala **Welch t-test** hai. Dono group ka phailaav alag ho tab bhi theek chalta hai, isliye ise hi default maano.
- CI p-value se zyada kaam ka hai: batata hai farak **kitna** ho sakta hai. Zero us range mein nahi, isliye farak asli lagta hai. Par woh chhota bhi ho sakta hai aur bada bhi.
- Button: 5.2% vs 7.4% bada lagta hai, par p 0.05 ke aas-paas hai. Wahi percent 4 guna data par ekdum saaf. p-value farak aur data ki matra, dono par tika hai.
- Power: 5% se 6% pakadne ko har group mein 8 hazaar se zyada log chahiye. 5% se 5.2% ke liye lagbhag 1.9 lakh. Yeh hisaab test **shuru** karne se pehle karo.
- 20 bekaar jaanch mein bhi ek "jeet" nikal aayi. **Holm** ya **Bonferroni** sudhaar lakeer ko kada kar deta hai, aur woh jhoothi jeet gayab ho gayi.

### Galti mat karna
- **Roz jhaankna (peeking).** Test chalte hue roz p dekho aur jis din 0.05 se neeche aaye rok do. Isse jhootha alarm 5% se bahut zyada ho jaata hai (Q10.4 mein khud dekho). Kitne log chahiye pehle likho, tab tak ruko.
- **p = 0.03 matlab "97% chance ki naya behtar hai".** Galat. p null ko sach maan kar nikla hai.
- **p bada matlab "farak nahi hai".** Galat. Shayad data kam tha.
- **Chhota p matlab bada fayda.** Galat. Karodon log hon to 0.01% ka farak bhi "significant" ho jaayega, jo kisi kaam ka nahi.

### Yaad rakho
Poochho: "sirf kismat hoti to aisa kitni baar dikhta?" Phir range batao, sirf haan ya na nahi.

### Practice
Q10.1 Aman ne 20 mein 14 sikke sahi bataye. Simulation se nikaalo: tukke se 14 ya zyada kitni baar?
Q10.2 Tumhare model ne 200 test rows par 170 sahi kiye. Accuracy ka 95% bootstrap CI nikaalo. Kya "85%" bolna kaafi hai?
Q10.3 In sawaalon ke liye test chuno: (a) do dukaan ke average bill, (b) ladke/ladkiyon mein cricket/kabaddi ki pasand, (c) ek hi 30 log ka wajan diet se pehle aur baad.
Q10.4 Peeking dikhao: farak zero hai, par har 100 log ke baad (20 baar) p dekho aur 0.05 se neeche aate hi "jeet" bol do. 500 aise test mein kitne jhoothe?
Q10.5 Naya page: conversion 5.00% se 5.02%, p = 0.001, 5 crore log. Page badalne mein 3 mahine lagenge. Kya bologe?

## Revision Test 2

R2.1 `X` ki shape (200, 5) hai, `w` ki (5,). `X @ w` ki shape kya hai, aur ML mein iska matlab?
R2.2 Loss ka gradient `w` ke liye +8 hai. `w` ko badhana hai ya ghatana? Learning rate 0.1 ho to kitna?
R2.3 Machine 1% product kharab banati hai. Camera 95% kharab pakadta hai, 2% achhe par jhootha. Camera ne "kharab" bola. Sach mein kharab hone ki chance?
R2.4 Average delivery 30 minute, median 22 minute. Data ki shakal kaisi hai? Grahak ko kaunsa number bataoge?
R2.5 Ek function `ci(x, stat, baar=5000)` likho jo kisi bhi statistic ka 95% bootstrap CI de. Median par chalao.
R2.6 "Jo log app ka dark mode use karte hain woh 2 guna khareedte hain, to sabka dark mode on kar do." Galti kahan hai? Sahi tareeka?
R2.7 Type 1 aur Type 2 error ko cancer screening aur spam filter, dono mein samjhao. Kahan kaunsa mehnga hai?
R2.8 100 features ko target ke saath jaancha, 6 mein p < 0.05. Kya yeh 6 kaam ke hain?

## Project 2: A/B Test ki Imaandaar Report

**Goal:** Ek online dukaan ne naya checkout page banaya. Aadhe grahakon ko purana (A), aadhon ko naya (B) dikhaya. Program data padhe aur ek aisi report de jis par boss paise ka faisla le sake. Data banaya hua hai.

**Kaise dikhega:**

```text
1. Batwara theek? A ... B ... (p = ...)
2. Khareeda: A ...% B ...% | farak ... point, 95% CI ... se ...
3. Prati grahak kamai: A Rs ... B Rs ... | 95% CI ... se ...
4. Group: mobile ... desktop ... (sudhaar ke baad)
5. Faisla: ...
```

**Niyam:**

- Data yahi function se banao, seed mat badlo:

```ml norun
import numpy as np
import pandas as pd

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
```

- Sabse pehle dekho ki batwara 50-50 ke aas-paas hai (**sample ratio mismatch**). Bigda ho to aage ka nateeja mat maano.
- Har farak ke saath 95% CI ho. Sirf p-value nahi.
- Group (mobile, desktop) ki jaanch par multiple testing ka sudhaar lagao.
- Faisla ek saaf niyam se ho, jo code mein pehle se likha ho.

**Steps:**

1. Batwara: `chisquare` se A aur B ki ginti jaancho.
2. Conversion ka farak: chi-square ka p aur farak ka CI.
3. `rupaye` lambi poonch wala hai (zyada tar 0). Uske average ke farak ka bootstrap CI nikaalo.
4. Mobile aur desktop alag-alag, Holm sudhaar ke saath.
5. Faisle ka niyam: conversion ka CI poora 0 se upar ho to "lagao", poora neeche to "hatao", warna "aur data".

**Extra challenge:** Is project ke data mein asli farak tumhe pata hai (1.2 point). 300 alag seed par test chala kar **power** nikaalo: kitni baar report ne asli farak pakda? Phir `n` ko 6000 karke dekho.
