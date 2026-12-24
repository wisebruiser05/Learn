# Part 2: Asli kaam

## 6. Broadcasting: ek chutki namak, poore bhagone mein

### Kahani
Dadi ne halwai se kaha "har mithai par 5 rupaye badha do". Halwai ne 40 parchi nahi maangi, ek hi number sab par laga diya. Phir Dadi boli "laddu par 5, barfi par 10, peda par 2". Ab 3 number the, aur woh har dukaan ki poori row par lag gaye. Chhoti cheez khud phail kar badi ke barabar ho gayi. NumPy mein is phailne ka naam **broadcasting** hai.

### Matlab kya hai
- **Broadcasting** = alag shape ki do array ka hisaab, jahan chhoti array apne aap dohra di jaati hai. Asli mein copy nahi banti, bas waisa maana jaata hai.
- **Niyam 1** = shape ko **daayein** se milao.
- **Niyam 2** = har jagah dono number barabar hon, ya ek 1 ho, ya wahan kuch na ho.
- **Niyam 3** = 1 wala phail kar doosre jitna ho jaata hai. Warna error.
- **Normalize** = number ko ek jaise paimane par laana, taaki tulna ho sake.
- **keepdims=True** = jo axis daba, use 1 bana kar rakho, gayab mat karo.

| Badi | Chhoti | Chalega? | Natija |
|---|---|---|---|
| `(4, 3)` | ek number | haan | `(4, 3)` |
| `(4, 3)` | `(3,)` | haan, har row par | `(4, 3)` |
| `(4, 3)` | `(4,)` | nahi: 3 aur 4 | error |
| `(4, 3)` | `(4, 1)` | haan, har column par | `(4, 3)` |
| `(4, 1)` | `(3,)` | haan, dono phaile | `(4, 3)` |

### Code
```ml
import numpy as np

#              Laddu Barfi Peda
daam = np.array([[20,  40,  15],      # dukaan 1
                 [22,  38,  16],      # dukaan 2
                 [18,  45,  14],      # dukaan 3
                 [25,  50,  20]])     # dukaan 4
print("sab par 5:\n", daam + 5)
badhao = np.array([5, 10, 2])                # (3,): har mithai ka alag
print("mithai wise:\n", daam + badhao)
```

Har dukaan ka alag kiraya jodna hai. 4 number, 4 row. Phir bhi seedha nahi chalega:

```ml fail
import numpy as np
daam = np.ones((4, 3))
kiraya = np.array([1, 2, 3, 4])
daam + kiraya
```

`(4, 3)` aur `(4,)` ko daayein se milao: 3 aur 4. Nahi mile. Kiraye ko khada karo:

```ml
import numpy as np

daam = np.array([[20, 40, 15], [22, 38, 16], [18, 45, 14], [25, 50, 20]])
kiraya = np.array([1, 2, 3, 4])
print(kiraya.reshape(-1, 1).shape)
print(daam + kiraya.reshape(-1, 1))
```

**Row ka hissa** aur **column ka normalize**, analyst ka roz ka kaam:

```ml
import numpy as np

#              Doodh Atta Chips   (bikri, hazaar Rs)
b = np.array([[20.0,  5.0, 25.0],     # Jaipur
              [35.0, 10.0,  5.0],     # Delhi
              [ 8.0,  8.0,  4.0]])    # Pune

hissa = b / b.sum(axis=1, keepdims=True) * 100
print("har shehar mein kis cheez ka kitna %:\n", hissa)
print("jaanch, row jod:", hissa.sum(axis=1))

col = b / b.sum(axis=0) * 100
print("har cheez kis shehar se kitna %:\n", col.round(1))
```

Do test alag paimane par hain, ek 20 ka, ek 100 ka. Tulna ke liye do tareeke:

```ml
import numpy as np

t = np.array([[12, 70], [18, 50], [6, 95], [14, 65]])    # /20, /100

mm = (t - t.min(axis=0)) / (t.max(axis=0) - t.min(axis=0))
print("min-max (0 se 1):\n", mm.round(2))
z = (t - t.mean(axis=0)) / t.std(axis=0)
print("z-score:\n", z.round(2))
print("z ka mean, std:", np.allclose(z.mean(axis=0), 0), z.std(axis=0))
```

Do line se poori table: khadi line aur leti line milao.

```ml
import numpy as np

kilo = np.array([1, 2, 5])
bhaav = np.array([40, 60, 110])          # aloo, pyaaz, seb
print("rate chart:\n", kilo[:, None] * bhaav)
print("shape:", kilo[:, None].shape, "aur", bhaav.shape)
```

### Line by line
- `daam + badhao`: `(4, 3)` aur `(3,)`. Daayein se 3 aur 3 mile, baayein kuch nahi tha, to 4 baar phaila. Har row par laga.
- Error message mein dono shape likhe hote hain. Unhe kaagaz par daayein se mila kar likho, galti dikh jaayegi.
- `keepdims=True` se `sum` ka shape `(3, 1)` raha, `(3,)` nahi. Isliye har row apne hi jod se bati. Row ka jod 100 aaya, jaanch paas.
- Column ke liye `keepdims` ki zaroorat nahi padi, kyunki `(3,)` apne aap har row par lagta hai.
- **Min-max**: sabse chhota 0, sabse bada 1. Ek bahut bada number aa jaaye to baaki sab 0 ke paas chipak jaate hain.
- **Z-score**: "average se kitne std upar ya neeche". Pehle bachche ka 12/20 z mein lagbhag 0 hai, matlab class ke average ke paas.
- `kilo[:, None]` wahi hai jo `kilo[:, np.newaxis]`. `None` chhota likhne ka tareeka hai.

### Galti mat karna
Sabse khatarnaak galti woh hai jisme error **nahi** aata. Table square ho to galat disha bhi chal jaati hai:

```ml
import numpy as np

b = np.array([[20.0, 5.0, 25.0], [35.0, 10.0, 5.0], [8.0, 8.0, 4.0]])
galat = b / b.sum(axis=1) * 100          # keepdims bhool gaye
print(galat.round(1))
print("row jod:", galat.sum(axis=1).round(1), "<- 100 nahi")
```

3 x 3 thi, isliye `(3,)` chup-chaap row par lag gaya, jabki har column par lagna tha. Percentage banate hi jod 100 hai ya nahi, hamesha jaancho.

Doosri galti: `(5,)` aur `(5, 1)` ko jodna ya ghatana. Natija `(5, 5)` ban jaata hai. 1 lakh rows par yeh RAM kha jaata hai.

### Yaad rakho
Shape daayein se milao. Barabar ya 1, tabhi chalega. Percent ke baad jod 100 dekho.

### Practice
Q6.1 Bina chalaye batao: `(5, 4)` ke saath `(4,)`, `(5,)`, `(5, 1)`, `(1, 4)`, `(2, 4)` mein kaunsa chalega?
Q6.2 `b` ke har shehar se us shehar ka apna average ghatao. Row ka jod ab kya hona chahiye?
Q6.3 1 se 10 tak ka pahada (10 x 10 table) ek line mein banao.
Q6.4 Daam `[100, 250, 400]` par chhoot `[0, 10, 25]` percent. Har daam aur har chhoot ka 3 x 3 rate chart banao.
Q6.5 `a = np.arange(5)`, `b = a.reshape(-1, 1)`. `(a - b).shape` kya hai? Agar tumhe sirf 5 number chahiye the to kya theek karoge?

## 7. Sort, dhoondo, gino: result board ka kaam

### Kahani
Result aaya. Peon ne number bade se chhote laga diye: 95, 88, 71. Par naam lagana bhool gaya! Ab kaun pehla hai? Teacher boli "number mat lagao, **roll number** lagao us kram mein. Phir naam, class, photo, sab usi kram mein laga lenge." Yahi `sort` aur `argsort` ka farak hai.

### Matlab kya hai
- **sort** = value kram mein. **argsort** = value kram mein lagane ke liye **jagahein**.
- **argmax / argmin** = sabse bade / chhote ki jagah.
- **unique** = alag-alag value. `return_counts=True` se ginti bhi.
- **isin** = "kya yeh us list mein hai?" Har element ke liye True/False.
- **searchsorted** = sorted list mein number kahan baithega. Slab aur category ke liye.
- **top-k** = sabse bade k. `argpartition` poora sort kiye bina deta hai.
- **bincount** = 0, 1, 2 ... kitni baar aaya.
- **histogram** = number ko dabbon (bins) mein baant kar ginna.

### Code
```ml
import numpy as np

naam  = np.array(["Riya", "Aman", "Zoya", "Dev", "Isha"])
marks = np.array([71, 88, 95, 40, 88])

print("sort   :", np.sort(marks))
kram = np.argsort(-marks, kind="stable")     # minus = bada pehle
print("argsort:", kram)
print("board  :", naam[kram], marks[kram])
print("pehla  :", naam[marks.argmax()], "| aakhri:", naam[marks.argmin()])
print("top 2  :", naam[kram[:2]])

kram2 = np.lexsort((naam, -marks))           # pehle marks, phir naam
print("barabari mein naam se:", naam[kram2])
```

**unique** se ginti. Yeh Pandas ke `value_counts` jaisa hai:

```ml
import numpy as np

pay = np.array(["UPI", "COD", "UPI", "Card", "UPI", "COD", "upi"])
kaun, kitne = np.unique(pay, return_counts=True)
for k, n in zip(kaun, kitne):
    print(f"{k:<5}{n}  {n / len(pay):.0%}")

safe = np.strings.upper(pay)
print("saaf karke:", dict(zip(*[x.tolist() for x in
                                np.unique(safe, return_counts=True)])))
```

**isin**, aur do list ka milaan:

```ml
import numpy as np

order_grahak  = np.array([3, 7, 3, 9, 1, 12])
master_grahak = np.array([1, 2, 3, 7])

mila = np.isin(order_grahak, master_grahak)
print("master mein hain   :", mila)
print("anjaan grahak      :", np.unique(order_grahak[~mila]))
print("jinhone order nahi kiya:",
      np.setdiff1d(master_grahak, order_grahak))
print("dono mein          :",
      np.intersect1d(order_grahak, master_grahak))
```

**searchsorted**: umar ko group mein daalo. `if` ki lambi seedhi nahi chahiye:

```ml
import numpy as np

umar  = np.array([8, 18, 17, 35, 60, 72])
had   = np.array([18, 35, 60])               # sorted hona zaroori
naam  = np.array(["bachcha", "jawan", "adhed", "bujurg"])
jagah = np.searchsorted(had, umar, side="right")
print(jagah)
print(naam[jagah])
```

**bincount, histogram, aur top-k:**

```ml
import numpy as np

rng = np.random.default_rng(3)
star = np.array([5, 4, 5, 1, 3, 5, 4])
print("bincount:", np.bincount(star))          # 0 star se shuru

shehar_id = np.array([0, 1, 0, 2, 1])
rakam     = np.array([100, 50, 200, 80, 70])
print("shehar wise jod:", np.bincount(shehar_id, weights=rakam))

bill = rng.gamma(2, 150, 1000)
ginti, kinaare = np.histogram(bill, bins=[0, 200, 400, 800, 3000])
for a, b, n in zip(kinaare, kinaare[1:], ginti):
    print(f"Rs {a:>4.0f}-{b:<5.0f}{n:>4}  {'#' * (n // 15)}")

k = np.argpartition(bill, -3)[-3:]             # top 3, kram pakka nahi
k = k[np.argsort(-bill[k])]                    # ab kram lagao
print("top 3 bill:", bill[k].round())
```

### Line by line
- `argsort` ne `[2 1 4 0 3]` diya: pehle number par index 2 wala (Zoya). Isi kram se naam aur marks dono sahi lage. Alag-alag `sort` karoge to naam aur number ka rishta toot jaayega.
- Aman aur Isha dono 88. `kind="stable"` ka matlab: barabari mein pehle wala pehle hi rahe. `lexsort` mein **aakhri** key sabse zaroori hoti hai, ulta lagta hai, dhyan rakho.
- `np.unique` ne "upi" aur "UPI" ko alag gina. Computer ke liye alag hi hain. `np.strings.upper` ne ek kiya. Yeh NumPy 2 mein hai, purane code mein `np.char.upper` milega.
- `isin` ne turant bataya ki grahak 9 aur 12 master list mein nahi. Do system ke data ka pehla milaan aise hi hota hai.
- `side="right"` se 18 saal wala "jawan" bana, "bachcha" nahi. Had par kaun kahan jaayega, yeh `side` tay karta hai. Business se poochh lo ki "18 se upar" mein 18 shaamil hai ya nahi.
- `bincount(..., weights=rakam)` groupby ka chhota bhai hai: har shehar ka jod, bina loop.
- Histogram mein aakhri dabba dono kinaare leta hai, baaki sirf baayan. Dabbe ke bahar ki value **gini nahi jaati**, isliye `ginti.sum()` ko `len` se milao.
- `argpartition` poora sort nahi karta, bas top 3 ek taraf kar deta hai. 1000 number par farak nahi, karodon par hai.

### Galti mat karna
`argmax` ke jawab par aankh band karke bharosa. Do baatein:

- Barabari mein sirf **pehla** milta hai. "Topper kaun" ka jawab do log ho sakte hain: `naam[marks == marks.max()]`.
- Array mein `nan` ho to `argmax` us `nan` ki jagah deta hai. `np.nanargmax` lagao.

```ml
import numpy as np

m = np.array([88, np.nan, 95, 95])
print("argmax:", m.argmax(), "| nanargmax:", np.nanargmax(m))
print("sab topper:", np.flatnonzero(m == np.nanmax(m)))
```

### Yaad rakho
Kram chahiye to `argsort`, kyunki naam bhi saath chalna chahiye. Ginne se pehle likhavat saaf karo.

### Practice
Q7.1 Run `[45, 102, 8, 77]` aur khiladi `["A", "B", "C", "D"]`. Sabse zyada se kam run wala board banao, rank ke saath.
Q7.2 Ek hafte ke 50 random star (1 se 5) banao. Har star ki ginti aur percent do, chahe koi star ek baar bhi na aaya ho.
Q7.3 `searchsorted` se marks ka grade: 0-39 F, 40-59 C, 60-79 B, 80 se upar A. Marks `[39, 40, 59, 60, 95]`.
Q7.4 Kal ke order `[101, 102, 103, 105]`, aaj ki file mein `[102, 103, 104, 105, 105]`. Kaunse naye, kaunse gayab, kaunse do baar?
Q7.5 `np.histogram([10, 20, 30, 500], bins=[0, 20, 40])` ka jod 4 kyun nahi aata?

## 8. Random aur simulation: sikka 10 hazaar baar uchhalo

### Kahani
Aman ne poocha "aakhri over mein 12 run chahiye, jeet ki kitni chance?" Riya ne formula nahi dhoonda. Usne chitthiyan banayi: 0, 1, 2, 4, 6, out. Chhe chitthi nikaalo, ek over ho gaya. Yahi over 10,000 baar khela, aur gina ki kitni baar 12 bane. Mushkil sawaal, seedha tareeka: khel kar dekh lo. Computer yeh kaam pal bhar mein karta hai.

### Matlab kya hai
- **Generator** = random number ki machine. `rng = np.random.default_rng(seed)`.
- **Seed** = shuruaat ka number. Same seed, same "random" number. Isse report dobara chalane par wahi aati hai.
- **Distribution** = kaunsa number kitni baar aayega, uska dhang.
- **choice** = thaile mein se chuno. **shuffle / permutation** = phento.
- **Simulation** = asli duniya ka chhota nakli roop, jise baar-baar chalate hain.
- **Monte Carlo** = bahut baar random chala kar jawab ka andaza lagana.
- **Bootstrap** = apne hi data se baar-baar sample lekar dekhna ki jawab kitna hil sakta hai.

| Distribution | Kab | Example |
|---|---|---|
| `integers` | barabar chance wale pure number | paasa |
| `uniform` | do had ke beech kuch bhi | bus 0-10 minute mein |
| `normal` | beech mein bheed, dono taraf kam | lambai, wajan |
| `poisson` | ek samay mein kitni baar hua | ek ghante mein order |
| `binomial` | n koshish mein kitni safal | 100 email mein kitne click |
| `exponential` | agli ghatna tak ka intezaar | agla call |

### Code
```ml
import numpy as np

rng = np.random.default_rng(42)
print("paasa   :", rng.integers(1, 7, size=8))      # 7 shaamil nahi
print("0 se 1  :", rng.random(3).round(2))
print("lambai  :", rng.normal(150, 7, 4).round(1))
print("order/ghanta:", rng.poisson(6, 8))
print("100 email, 8% click:", rng.binomial(100, 0.08, 5))

r1, r2 = np.random.default_rng(7), np.random.default_rng(7)
print("same seed, same number:", r1.integers(0, 100, 4),
      r2.integers(0, 100, 4))
```

**choice** aur **shuffle**:

```ml
import numpy as np

rng = np.random.default_rng(1)
log = np.array(["Riya", "Aman", "Zoya", "Dev", "Isha", "Kabir"])
print("lucky draw (dobara nahi):", rng.choice(log, 2, replace=False))
print("wapas daal kar          :", rng.choice(["H", "T"], 6))
print("alag chance:", rng.choice(["UPI", "COD"], 8, p=[0.8, 0.2]))
print("phenta hua kram:", rng.permutation(log))
rng.shuffle(log)                    # yeh usi array ko badalta hai
print("do team:", log[:3], log[3:])
```

**Monte Carlo**: aakhri over mein 12 run ki chance (chances nakli hain):

```ml
import numpy as np

rng = np.random.default_rng(0)
run    = [0, 1, 2, 4, 6]
chance = [0.30, 0.35, 0.10, 0.15, 0.10]

over = rng.choice(run, size=(10_000, 6), p=chance)    # 10,000 over
kul = over.sum(axis=1)
print("pehla over:", over[0], "=", kul[0])
print("average run per over:", kul.mean().round(2))
print("12 ya zyada:", (kul >= 12).mean())
for n in (10, 100, 1000, 10_000):
    print(f"{n:>6} over par andaza: {(kul[:n] >= 12).mean():.3f}")
```

**Bootstrap**: 40 bill ka median mila. Kal doosre 40 hote to kitna badalta?

```ml
import numpy as np

rng = np.random.default_rng(5)
bill = rng.gamma(2, 150, 40).round()         # humare paas bas yeh 40 hain
print("median:", np.median(bill))

baar = rng.choice(bill, size=(5000, 40), replace=True)
med = np.median(baar, axis=1)
neeche, upar = np.percentile(med, [2.5, 97.5])
print(f"95% range: Rs {neeche:.0f} se Rs {upar:.0f}")
```

### Line by line
- `integers(1, 7)` 1 se 6 deta hai. `endpoint=True` likho to 7 bhi shaamil ho jaayega.
- `size=(10_000, 6)` ne ek baar mein 10,000 over bana diye. Row = over, column = ball. Loop nahi chahiye.
- `(kul >= 12).mean()` = kitne hisse over mein 12 bane. Yahi chance ka andaza hai.
- 10 over par 0.400 aaya, par woh kismat thi: 100 par 0.450 ho gaya. 1000 aur 10,000 par jawab tik gaya. Itne baar chalao ki jawab tumhare kaam ke level par hilna band ho jaaye.
- Humne wicket nahi gina aur har ball ko alag maana. Asli match mein aisa nahi hota. Simulation ka jawab utna hi sachcha hai jitni tumhari maani hui baatein. Unhe report mein likho.
- Bootstrap mein `replace=True` zaroori hai: ek bill do baar bhi aa sakta hai. Warna har baar wahi 40 aate aur median kabhi nahi badalta.
- "Median 236, range itni" bolna "median 236 hai" se zyada imaandaar hai. Statistics ki poori baat Data Analyst guide ke chapter 23 mein.

### Galti mat karna
Purane tutorial mein `np.random.seed(0)` aur `np.random.rand(5)` milega. Yeh chalta hai, par poore program ka ek hi saajha generator hai. Koi doosri library beech mein ek number le le to tumhare saare number khisak jaate hain. Apna `rng` banao aur function ko argument mein do:

```ml
import numpy as np

def lucky(naam, kitne, rng):
    return rng.choice(naam, kitne, replace=False).tolist()

print(lucky(["Riya", "Aman", "Zoya"], 1, np.random.default_rng(9)))
```

Function ke **andar** `default_rng(0)` mat likho. Tab har baar bulane par wahi number milenge, aur 1000 simulation asal mein ek hi simulation hogi. Aur seed tab tak badalte rehna jab tak man-pasand jawab na aaye, yeh dhokha hai.

### Yaad rakho
`rng = np.random.default_rng(seed)`, ek baar bahar. Mushkil chance ka sawaal? Hazaar baar khel kar gino.

### Practice
Q8.1 Do paase 1 lakh baar phenko. Jod 7 kitni baar? Asli jawab 6/36 se milao.
Q8.2 30 bachchon mein se 5 ko bina dohraav chuno, aur do baar chalane par wahi 5 aayein.
Q8.3 Dukaan mein ghante ke average 6 grahak aate hain (Poisson). Din mein 10 ghante. Kitne din 70 se zyada grahak aayenge? 10,000 din chalao.
Q8.4 23 logon mein kam se kam do ka janamdin ek hi din ho, iski chance simulation se nikaalo.
Q8.5 Bootstrap mein `replace=False` kar do. Range kya aayi, aur kyun?

## 9. Matrix ka ganit: do parchi, do anjaan daam

### Kahani
Riya ne 2 samose aur 1 chai li, Rs 50 diye. Aman ne 1 samosa aur 3 chai li, Rs 50 diye. Ek samosa kitne ka? Kaagaz par do equation bana kar nikaal sakte ho. Agar 50 cheezein aur 50 parchi hon to? Tab parchiyon ko **matrix** mein rakho aur NumPy se bolo "solve karo".

### Matlab kya hai
- **Matrix** = 2D array, jisse hum guna wala khaas hisaab karte hain.
- **Dot product** = do line ka jodi-jodi guna, phir sab jod. Bill ka hisaab yahi hai.
- **`@`** = matrix guna. Pehle ka column number = doosre ka row number hona chahiye: `(3, 2) @ (2, 4)` se `(3, 4)`.
- **Identity** = matrix ki duniya ka "1". `np.eye(3)`.
- **Inverse** = ulta matrix. `A @ inverse = identity`.
- **solve** = `A @ x = b` mein `x` nikaalo.
- **Least squares** = jab theek jawab hai hi nahi, to sabse kam galti wala jawab. Seedhi line fit karna yahi hai.
- **Distance matrix** = har point se har point ki doori ki table.

### Code
```ml
import numpy as np

kitne = np.array([[2, 1, 0],       # Riya: samosa, chai, jalebi
                  [1, 3, 2]])      # Aman
daam  = np.array([15, 10, 25])

print("Riya ka bill, haath se:", 2 * 15 + 1 * 10 + 0 * 25)
print("sabka bill (@):", kitne @ daam)

do_dukaan = np.array([[15, 18], [10, 8], [25, 20]])   # (3, 2)
print("(2,3) @ (3,2):\n", kitne @ do_dukaan)
print("* alag cheez hai:\n", kitne * daam)
```

Ab ulta sawaal: bill pata hai, daam nahi. **solve**:

```ml
import numpy as np

A = np.array([[2, 1],        # Riya: 2 samose, 1 chai
              [1, 3]])       # Aman: 1 samosa, 3 chai
b = np.array([50, 50])

x = np.linalg.solve(A, b)
print("samosa, chai:", x)
print("jaanch:", np.allclose(A @ x, b))
print("inverse se bhi:", np.linalg.inv(A) @ b)
print("A @ inverse:\n", (A @ np.linalg.inv(A)).round(10))
```

Doosri parchi pehli ki hi doguni ho to nayi jaankari nahi milti. Matrix **singular** hai:

```ml fail
import numpy as np
np.linalg.solve(np.array([[2, 1], [4, 2]]), np.array([50, 100]))
```

**Least squares**: kiraya aur ghar ka size. 6 ghar, ek seedhi line:

```ml
import numpy as np

size   = np.array([400, 550, 600, 750, 900, 1000])      # sq ft
kiraya = np.array([8.2, 10.9, 12.1, 14.8, 18.3, 19.7])  # hazaar Rs

A = np.column_stack([size, np.ones(len(size))])
(m, c), *_ = np.linalg.lstsq(A, kiraya)
print(f"kiraya = {m:.4f} * size + {c:.2f}")
print(f"800 sq ft ka andaza: {m * 800 + c:.1f} hazaar")
print("har ghar ki galti:", (kiraya - A @ [m, c]).round(2))
print("polyfit bhi wahi:", np.polyfit(size, kiraya, 1).round(4))
```

**Distance matrix**: 4 dukaan naksha par (km mein). Kaun kiske paas?

```ml
import numpy as np

naam = np.array(["Jaya Nagar", "Station", "Bazaar", "College"])
p = np.array([[0, 0], [3, 4], [0, 5], [6, 8]])

farak = p[:, None, :] - p[None, :, :]          # (4, 4, 2)
D = np.sqrt((farak ** 2).sum(axis=2))
print(D.round(1))
np.fill_diagonal(D, np.inf)                    # khud ko mat gino
for n, j, d in zip(naam, D.argmin(axis=1), D.min(axis=1)):
    print(f"{n:<11}sabse paas {naam[j]} ({d:.1f} km)")
```

### Line by line
- `kitne @ daam`: Riya 40, Aman 95. Har row ka daam ke saath dot product. Excel ka SUMPRODUCT yahi hai.
- `(2, 3) @ (3, 2)`: beech ke 3 mile aur gayab, bacha `(2, 2)`. Row = insaan, column = dukaan. Beech wale number na milein to error.
- `*` ne jodi-jodi guna kiya par joda nahi. `*` aur `@` ko mat milao.
- `solve` ne samosa 20, chai 10 bataya. Hamesha `A @ x` se wapas jaancho. `inv` se bhi aata hai, par `solve` seedha aur zyada bharose ka hai. Asli kaam mein `solve` lo.
- "Singular matrix" ka matlab: tumhare paas utni alag jaankari nahi jitne sawaal hain.
- Kiraye ki line mein 1 wala column `c` ke liye hai. Bina uske line zabardasti 0 se guzarti.
- `m` ka matlab: 1 sq ft badhne par kiraya itne hazaar badhta hai, yani lagbhag Rs 20. Yeh 6 nakli gharon ki baat hai, 400 se 1000 sq ft ke andar. 5000 sq ft par yeh line mat lagao.
- Distance table symmetric hai: A se B = B se A. Diagonal par 0 hota hai, use `inf` na karo to har dukaan "sabse paas khud" bolegi.

### Galti mat karna
Line fit hui, isliye wajah mil gayi: aisa mat bolo. Line rishta batati hai, kaaran nahi. Aur `lstsq` hamesha koi na koi line de dega, chahe data gol ghere mein ho. Pehle graph dekho, galti (residual) dekho.

Doosri galti: 50,000 grahakon ki distance matrix banana. 50,000 x 50,000 float64 = 20 GB. Pehle hisaab lagao: row x row x 8 byte. Tukdon mein karo ya kisi khaas library se.

### Yaad rakho
`@` = guna phir jod. Beech ke number milne chahiye. Ulta sawaal ho to `solve`, theek jawab na ho to `lstsq`.

### Practice
Q9.1 3 dukaan, 4 cheezein. Bikri `(3, 4)` aur daam `(4,)` khud banao. Har dukaan ki kamai `@` se nikaalo aur `(b * d).sum(axis=1)` se milao.
Q9.2 3 pen + 2 copy = 85. 1 pen + 4 copy = 95. Daam nikaalo.
Q9.3 Shape batao ya "error" bolo: `(3,4)@(4,)`, `(4,)@(4,)`, `(3,4)@(3,4)`, `(3,4)@(3,4).T`.
Q9.4 Vazan: test 30%, project 20%, exam 50%. 3 bachchon ka final number `@` se. Vazan ka jod 1 hai, yeh bhi jaancho.
Q9.5 Garmi `[30, 32, 35, 38, 40]` aur kulfi ki bikri `[50, 58, 75, 88, 99]`. Line fit karo aur 36 degree ka andaza do. 5 degree ka andaza kyun nahi doge?

## 10. Tez, files, aur Pandas se dosti: dukaan band karne se pehle

### Kahani
Raat ko dukaan band karne se pehle Dadi teen kaam karti hain. Saamaan sahi khaane mein rakhti hain (**file mein save**). Kal ke liye tareekh likhti hain (**datetime64**). Aur hisaab ki copy badi dukaan ko bhejti hain (**Pandas**). Yeh chapter wahi aakhri kaam hai, taaki NumPy akela na rahe, tumhare poore kaam mein jud jaaye.

### Matlab kya hai
- **Loop vs vector** = ek-ek karke Python mein, ya poora array ek saath.
- **Memory layout** = table memory mein row ke hisaab se (C order) rakhi hoti hai. Paas-paas rakha saamaan jaldi uthta hai, isliye row-row padhna column-column se aasaan padta hai.
- **npy / npz** = NumPy ki apni file. `npy` ek array, `npz` kai array ek saath. dtype aur shape bache rehte hain.
- **loadtxt / genfromtxt** = CSV jaisi text file se array. `genfromtxt` khaali khaane sambhalta hai.
- **datetime64** = tareekh ka dtype. **timedelta64** = do tareekh ka farak.
- **to_numpy** = Pandas se array. **pd.DataFrame(arr)** = array se Pandas.

### Code
Loop ko vector banane ke char aam dhaanche:

```ml
import numpy as np

bill = np.array([120, 640, 80, 1500, 300])

# 1. if wala loop -> where
print("delivery:", np.where(bill >= 500, 0, 40))
# 2. ginne wala loop -> mask.sum()
print("bade bill:", (bill >= 500).sum())
# 3. pichhle se tulna -> slice ka farak
print("pichhle se zyada:", bill[1:] > bill[:-1])
# 4. dhoondne wala loop -> lookup array
rate = np.array([0, 5, 12, 18])                 # slab 0, 1, 2, 3 ka GST
slab = np.array([1, 3, 0, 2, 3])
print("GST:", rate[slab], "->", bill * rate[slab] / 100)
```

**Memory layout** ko dekho. `strides` = agle number tak kitne byte koodna hai:

```ml
import numpy as np

t = np.zeros((1000, 50))
print("row mein agla:", t.strides[1], "byte door")
print("column mein agla:", t.strides[0], "byte door")
print("C order?", t.flags["C_CONTIGUOUS"],
      "| .T ka?", t.T.flags["C_CONTIGUOUS"])
```

**Files**:

```ml
import numpy as np

b = np.array([[20, 5], [35, 8]], dtype=np.int16)
np.save("bikri.npy", b)
w = np.load("bikri.npy")
print("npy:", w.dtype, w.shape, np.array_equal(b, w))

np.savez_compressed("sab.npz", bikri=b, daam=np.array([60, 260]))
with np.load("sab.npz") as f:
    print("npz mein:", f.files, "| daam:", f["daam"])

np.savetxt("bikri.csv", b, delimiter=",", fmt="%d",
           header="doodh,atta", comments="")
print(open("bikri.csv").read().strip())
print("loadtxt:", np.loadtxt("bikri.csv", delimiter=",", skiprows=1))
```

Khaali khaane wali file:

```ml
import io
import numpy as np

f = io.StringIO("din,bikri,grahak\n1,200,12\n2,,9\n3,150,\n")
a = np.genfromtxt(f, delimiter=",", skip_header=1)
print(a)
print("average bikri:", np.nanmean(a[:, 1]))
```

**datetime64**:

```ml
import numpy as np

order  = np.array(["2026-01-30", "2026-02-02"], dtype="datetime64[D]")
pahuncha = np.array(["2026-02-03", "2026-02-04"], dtype="datetime64[D]")
din = pahuncha - order
print("kitne din:", din, "| number:", din.astype(int))
print("mahina:", order.astype("datetime64[M]"))
print("7 din baad:", order + np.timedelta64(7, "D"))
print("hafte ke din ginno:", np.busday_count(order, pahuncha))
print("feb ke din:", np.arange("2026-02", "2026-03",
                              dtype="datetime64[D]").size)
```

**Pandas se dosti**:

```ml
import numpy as np
import pandas as pd

arr = np.array([[70, 80], [40, 55], [88, 92]])
df = pd.DataFrame(arr, columns=["hindi", "maths"],
                  index=["Riya", "Aman", "Zoya"])
print(df)
print("wapas array:", df["maths"].to_numpy())
df["grade"] = np.where(df["maths"] >= 60, "paas", "dhyan do")
print(df)
print("milavat ka dtype:", df.to_numpy().dtype)
print("sirf number     :", df[["hindi", "maths"]].to_numpy().dtype)
```

### Line by line
- `rate[slab]` ko dhyan se dekho. Slab number hi index ban gaya. Har bill ko uska rate mil gaya, bina `if`.
- Row mein agla number 8 byte door hai, column mein 400 byte door. Isliye bade table par row ke saath chalna aasaan hai. Aam kaam mein iski chinta mat karo, bas jaan lo ki `.T` ke baad kuch cheezein dheemi kyun hoti hain.
- `npy` mein `int16` bacha raha. CSV mein type nahi bachta: `loadtxt` ne sab float diya.
- `genfromtxt` ne khaali khaane ko `nan` banaya. `loadtxt` yahan error deta.
- `busday_count` ne somvar se shukravar gine, shuru ka din shaamil, aakhri nahi. Chhuttiyan `holidays=` mein dete hain.
- `df.to_numpy()` poori table par lagaya to text ki wajah se dtype `object` ban gaya. Uspar tez hisaab nahi hota. Pehle number wale column chuno.
- Pandas 3 mein `to_numpy()` aksar **sirf padhne wali** array deta hai. Use badalna ho to `.to_numpy(copy=True)`, warna "assignment destination is read-only" milega.
- NumPy kab, Pandas kab? Naam wale column, tareekh, khaali, jodna: Pandas. Ek hi type ke number par bhaari ganit, simulation: NumPy.

### Galti mat karna
Yeh chhe error sabse zyada milte hain. Message padhna seekho:

| Message | Matlab | Theek karo |
|---|---|---|
| `could not be broadcast together` | shape nahi mile | dono shape print, `reshape(-1, 1)` |
| `truth value of an array ... ambiguous` | `if arr:` ya `and` | `.any()`, `.all()`, `&` |
| `index 5 is out of bounds` | jagah hai hi nahi | `len` dekho, 0 se ginti |
| `cannot convert float NaN to integer` | int mein nan | pehle nan ka faisla |
| `inhomogeneous shape` | har row ki lambai alag | lambai barabar karo |
| `only integer scalar arrays can be converted` | poori array wahan di jahan ek int chahiye | `concatenate([a, b])` mein list bracket |

Aur ek suraksha ki baat: anjaan insaan ki `.npy` file ko `allow_pickle=True` se kabhi mat kholo. Us file mein chhupa code tumhare computer par chal sakta hai. Default `False` hai, waisa hi rehne do.

### Yaad rakho
Number bade to vector, file ke liye `npy`/`npz`, naam aur tareekh aaye to Pandas.

### NumPy interview: 25 sawaal

**1. List aur array mein farak?** Array mein ek hi type, memory mein lagataar. Isliye hisaab tez, memory kam. List mein kuch bhi, aur `append` aasaan.

**2. `ndarray` kya hai?** NumPy ki n-dimension wali array, jiske paas shape, dtype aur data hota hai.

**3. Vectorization kya hai?** Python loop ki jagah poore array par ek hukum. Loop andar C mein chalta hai.

**4. Broadcasting ke niyam?** Shape daayein se milao. Barabar ho, ya 1 ho, ya ho hi nahi. Warna error.

**5. View aur copy?** Slice view deta hai, fancy aur mask copy. `np.shares_memory` se jaancho.

**6. `axis=0` ka matlab?** Rows dab jaati hain, har column ka ek jawab.

**7. `reshape` aur `resize`?** `reshape` naya roop deta hai, kul ginti same. `arr.resize` usi array ko badalta hai, ginti bhi badal sakta hai.

**8. `ravel` aur `flatten`?** Dono ek line. `ravel` ho sake to view, `flatten` hamesha copy.

**9. `arange` aur `linspace`?** Pehle mein kadam batate ho, doosre mein ginti.

**10. `np.dot`, `@`, `*`?** `*` jodi-jodi guna. `@` matrix guna. 2D par `dot` aur `@` ek jaise.

**11. `nan` ko kaise dhoondoge?** `np.isnan`. `== np.nan` kabhi True nahi hota.

**12. `nan` ke saath average?** `np.nanmean`, aur saath mein khaali ki ginti batao.

**13. `np.where` ke do roop?** Teen argument: if-else. Ek argument: True ki jagahein.

**14. Top 3 ki jagah?** `np.argsort(-a)[:3]`. Bahut bada data ho to `argpartition`.

**15. Har value kitni baar?** `np.unique(a, return_counts=True)`. Chhote int ke liye `bincount`.

**16. Do array barabar hain?** Int: `np.array_equal`. Float: `np.allclose`.

**17. Int overflow kya hai?** Dabbe se bada number chup-chaap ghoom jaata hai. `np.iinfo` se had dekho.

**18. `float32` kab?** Bahut bada data aur 7 ank ki sahi-pan kaafi ho. Paise ke bade jod mein nahi.

**19. Seed kyun?** Taaki random wala kaam dobara wahi aaye. `default_rng(seed)`.

**20. `std` NumPy aur Pandas mein alag kyun?** NumPy `ddof=0`, Pandas `ddof=1`.

**21. Do mask kaise jodoge?** `(a > 1) & (a < 5)`. Bracket zaroori, `and` nahi.

**22. Line ko column kaise banaoge?** `a[:, None]` ya `a.reshape(-1, 1)`.

**23. `np.append` loop mein kyun nahi?** Har baar poori copy. List mein jodo, aakhir mein array banao.

**24. Moving average bina loop?** `cumsum` ka farak, ya `np.convolve(a, np.ones(3) / 3, "valid")`.

**25. NumPy chhod kar Pandas kab?** Jab column ke naam, alag type, tareekh, khaali khaane ya join chahiye.

Interviewer aksar kehta hai "chala kar dikhao". 7, 13 aur 24 yahan hain:

```ml
import numpy as np

a = np.array([4, 8, 6, 10, 2])
print("where, jagah:", np.where(a > 5)[0])
print("3 ka moving avg:", np.convolve(a, np.ones(3) / 3, "valid").round(2))
c = np.concatenate([[0], a.cumsum()])
print("cumsum se      :", ((c[3:] - c[:-3]) / 3).round(2))
r = np.arange(4); r.resize(6, refcheck=False)
print("resize:", r)
```

### Practice
Q10.1 Bina loop ke: sales team ke har insaan ki bikri `[40, 120, 75, 200]` hazaar par commission: 100 se kam 2%, 100 ya upar 5%.
Q10.2 3 array (naam, daam, ginti) ek `npz` mein save karo, wapas padho, aur kul nikaalo.
Q10.3 Subscription `["2026-01-31", "2026-03-01"]` ko shuru hui. 30 din ki hai. Aaj "2026-03-05" maano. Kaunsi khatam ho gayi?
Q10.4 `np.array([[1, 2], [3]])` se kya hota hai? Aise data ko kaise rakhoge?
Q10.5 Ek DataFrame ke `daam` column (kuch `nan`) ko NumPy mein lekar z-score nikaalo aur naya column bana kar wapas rakho.

## Revision Test 2

R2.1 `(6, 3)` ki table hai. Har row ko uske jod se bhaag dene ki line likho, aur batao `keepdims` na ho to kya hoga.
R2.2 `naam` aur `marks` do array hain. `np.sort(marks)` ke baad `naam[0]` ko topper kyun nahi keh sakte?
R2.3 Bill `[90, 500, 999, 1000]` ko slab mein daalo: 500 se kam "chhota", 500 se 999 "beech", 1000 se "bada".
R2.4 Function ke andar `rng = np.random.default_rng(0)` likha hai aur use 1000 baar bulaya. Kya gadbad?
R2.5 Ek nakli bank kehta hai "10 mein se 3 grahak app kholte hain". 20 grahakon mein kam se kam 10 app kholein, iski chance simulation se.
R2.6 `A` ka shape `(4, 3)`, `B` ka `(3, 5)`. `A @ B`, `B @ A`, `A * B` ka kya hoga?
R2.7 Do system ki order id list hai. Ek NumPy line se batao kya dono mein bilkul wahi id hain, kram alag ho sakta hai.
R2.8 Kaunsi file: (a) boss ko Excel mein kholna hai, (b) 5 crore number kal phir chahiye, (c) teen array ek saath dost ko.

## Project 2 (Final): Cricket simulation report

**Goal:** Do team ke beech 20 over ka match hazaaron baar khelo aur ek report banao: jeet ki chance, average score, aur "agar X badle to kya hoga" ka jawab. Sab NumPy se.

**Kaise dikhega:**

```text
MAAN KAR CHALE: ...
Team Tiger : average ..., 90% match ... se ... ke beech
Team Baaz  : average ..., 90% match ... se ... ke beech
Tiger jeeti: ...%  Baaz: ...%  barabar: ...%
Score ka histogram (Tiger)
...
Agar Baaz 6 zyada maare: jeet ...% se ...%
```

**Niyam:**

- Chances nakli hain. Har ball: 0, 1, 2, 4, 6 ya out. 10 out hone par paari khatam.
- Yeh team lo (chance ka jod 1 hona chahiye, `assert` se jaancho):

```ml norun
import numpy as np

RUN   = np.array([0, 1, 2, 4, 6, 0])          # aakhri = out
TIGER = np.array([0.33, 0.38, 0.08, 0.11, 0.05, 0.05])
BAAZ  = np.array([0.36, 0.33, 0.07, 0.11, 0.07, 0.06])
```

- Ball ya match ke liye Python loop nahi. Poore 20,000 match ek hi array mein.
- Ek `rng`, bahar se function ko diya jaaye. Do baar chalane par wahi report.
- Report mein maani hui baatein pehle likho.

**Steps:**

1. `khelo(chance, n, rng)`: `(n, 120)` ka array, har khaane mein kaunsi ghatna.
2. Out ka `cumsum`. 10 se kam out tak hi run gino.
3. Average, 5va aur 95va percentile, jeet ka hisaab.
4. `np.histogram` se text wala graph.
5. "Agar" wala sawaal: Baaz ke 0 mein se 2% ghata kar 6 mein daalo, phir chalao.
6. Test: agar out ki chance 0 aur har ball 1 ho to score 120 hi aana chahiye.

**Extra challenge:** Jeet ki chance ka andaza 100, 1000 aur 20,000 match par kitna hilta hai, dikhao. Aur batao ki kitne percent paari mein team bina all out hue poore 20 over kheli.

## Aage kya?

NumPy ho gaya. Ab tum shape dekh kar baat samajh lete ho, mask se chhaantte ho aur mushkil chance ko khel kar nikaalte ho.

- **Agla kadam: Pandas book.** Wahan array ko naam wale column, tareekh aur khaali khaane milenge. `where`, `select`, mask, `axis`, `nan`: sab wahan bhi yahi hain.
- **Phir Data Analyst guide.** Excel, SQL, safai, graph, dashboard aur interview.
- **Roz ki practice:** koi bhi 10 number uthao (kharcha, kadam, screen time) aur 5 sawaal NumPy se poochho.
- **Maths aur ML ki taraf jaana ho** to ML book ka chapter 5 se 10 padho.
- Atko to `help(np.percentile)` chalao ya numpy.org ki user guide kholo. AI se poochho to jawab ko chhote array par khud chala kar jaancho.
