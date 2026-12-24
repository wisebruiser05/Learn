## Is book ko kaise padhein

Yeh **Data Analysis** folder ki pehli book hai. Raasta yeh hai: **Python book**, phir **NumPy** (yeh), phir **Pandas**, phir **Data Analyst** wali guide. Python se bas itna chahiye: list, loop, function, dictionary.

NumPy chhoti library hai, par data ka har auzaar isi par khada hai. Pandas ke column ke andar aksar NumPy ka array hota hai. Graph banane wali Matplotlib array leti hai. Isliye yahan jo aadat banegi (shape dekho, axis socho, mask se chhaanto), woh aage har din kaam aayegi.

**Har chapter ka tareeka wahi hai:** kahani, matlab, code, line by line, galti, practice.

**Hints:** har sawaal ke neeche hint hai. Pehle khud socho, phir hint, solution sabse aakhir mein.

**Example kahan se aayenge?** Dukaan ke bill, bachchon ke marks, haaziri, cricket. Sab data nakli hai, code khud banata hai. ML book ke chapter 11 mein NumPy ka chhota roop tha, ML ke liye. Yahan hum analyst ki nazar se poora seekhenge.

**Install karo:**

```sh norun
python -m venv venv
source venv/bin/activate
pip install numpy
```

Windows par doosri line `venv\Scripts\activate` hogi. Is book ka har output NumPy 2 se nikla hai. Purane NumPy 1 mein kuch cheezein alag dikhti hain. Jahan farak hai wahan likha hoga.

**Kaise chalayein?** Example ko `.py` file mein likh kar chalao, ya Jupyter notebook mein. Code ko copy mat karo, haath se likho. Phir ek number badlo aur pehle se andaza lagao ki kya aayega.

## Study Plan: tick lagate jao

{{TICKS}}

# Part 1: Array ki neev

## 1. NumPy kyun: ek-ek roti ya poora tawa

### Kahani
Dhabe par do rasoiye hain. Pehla har roti ke liye dabba kholta hai, atta dekhta hai, sochta hai "yeh atta hai ya maida?", phir ek roti banata hai. Doosre ke paas badi bhatti hai: 50 loi ek jaisi, ek saath andar, ek saath bahar. Roti wahi hai. Farak yeh hai ki doosra har loi par dobara nahi sochta. Python ki list pehla rasoiya hai, NumPy ka array doosra.

### Matlab kya hai
- **NumPy** = Python ki library, jo bahut saare number par ek saath kaam karti hai. Naam "Numerical Python" se bana.
- **Array** = ek hi type ke number, memory mein ek line mein rakhe hue. Iska asli naam **ndarray** hai, matlab "n dimension wala array".
- **Element** = array ka ek number.
- **Vectorization** = loop khud na likhna. Poore array ko ek hukum dena.
- **Library ka import** = `import numpy as np`. `np` naam poori duniya mein chalta hai, tum bhi yahi rakho.

| | Python list | NumPy array |
|---|---|---|
| Andar kya | kuch bhi, mila-jula | ek hi type |
| Memory | har number ka alag dabba, upar se uska pata | number seedhe, line se |
| `* 2` ka matlab | list do baar | har number doguna |
| Naya number jodna | `append`, aasaan | nayi array banti hai |
| Kab lo | chhoti, badalti cheezein, naam-pate | bahut saare number par hisaab |

### Code
Pehla farak: `*` ka matlab hi alag hai.

```ml
import numpy as np

daam_list = [60, 90, 45]                # doodh, paneer, dahi
daam = np.array([60, 90, 45])

print("list  * 2:", daam_list * 2)
print("array * 2:", daam * 2)
print("5% mehenga:", daam * 1.05)
print("type:", type(daam).__name__, "| kitne:", daam.size)
```

Ab poora bill. Loop se, phir NumPy se:

```ml
import numpy as np

daam   = [60, 90, 45, 260]
kitne  = [2, 1, 3, 1]

kul, kadam = 0, 0
for d, k in zip(daam, kitne):
    kul += d * k
    kadam += 1
print("loop:", kul, "| Python ke chakkar:", kadam)

d, k = np.array(daam), np.array(kitne)
print("har line ka paisa:", d * k)
print("NumPy:", (d * k).sum(), "| Python ke chakkar: 0")
```

**Speed kahan se aati hai?** Yahan time nahi naapenge, kyunki woh har computer par alag aata hai. Kaam ginenge:

```ml
import numpy as np

n = 1_000_000
print("List par n number jodna:")
for kaam in ("agla dabba dhoondo", "type poocho", "jodo",
             "jawab ka naya dabba banao"):
    print(f"   {kaam:<28}{n:>10,} baar")

print("Array par:")
for kaam, baar in (("type poocho", 1), ("jodo (C ke andar)", n)):
    print(f"   {kaam:<28}{baar:>10,} baar")
print("jawab:", np.arange(n).sum())
```

**Memory** ka farak asli mein naapte hain:

```ml
import sys
import numpy as np

n = 1_000_000
lst = [i + 1000 for i in range(n)]
arr = np.arange(1000, n + 1000)

pate   = sys.getsizeof(lst)                    # sirf pate (address)
dabbe  = sum(sys.getsizeof(x) for x in lst)    # asli number
print(f"list : {(pate + dabbe) / 1e6:.0f} MB")
print(f"array: {arr.nbytes / 1e6:.0f} MB ({arr.itemsize} byte har number)")
```

Array mein sab ek type ke hote hain. Milavat doge to NumPy sabko ek jaisa bana dega:

```ml
import numpy as np

print(np.array([1, 2, 3.5]))            # sab float
print(np.array([1, 2, "teen"]))         # sab text!
```

### Line by line
- `daam_list * 2` ne list ko do baar likh diya. `daam * 2` ne har daam doguna kiya. Hisaab ke liye doosra chahiye.
- `d * k` = pehla pehle se, doosra doosre se. Ise **element-wise** kaam kehte hain. `.sum()` ne sabko joda. Dono tareeke se 605 aaya.
- NumPy mein bhi andar loop chalta hai, par woh C bhasha mein likha hai. Type ek hi baar dekha jaata hai, kyunki sab ek jaise hain. Python ki list ko har number par dobara poochna padta hai.
- Upar "4 kaam" samjhane ke liye aasaan ginti hai. Asli computer mein aur bhi baatein hoti hain, par wajah yahi hai.
- List mein 10 lakh number ne 36 MB liye, array ne 8 MB. List pehle number ka pata rakhti hai, phir number alag dabbe mein.
- `[1, 2, "teen"]` se sab text ban gaya. `1` ab `'1'` hai, jod nahi hoga. Array banate hi dekho ki type wahi hai jo tum chahte the.

### Galti mat karna
Har cheez ko array mat banao. 5 item ki list par loop bilkul theek hai, NumPy se koi fayda nahi. Naam, pata, phone mila-jula data ho to dictionary ya Pandas lo.

Doosri galti: array par `for` loop chalana. `for x in arr` list se bhi dheema padta hai, kyunki har number ko C se Python mein laana padta hai. Array liya hai to hisaab bhi array ko hi karne do. Apne computer par farak dekhna ho to notebook mein `%timeit` lagao.

### Yaad rakho
Ek type, ek line, ek hukum. Isi se NumPy tez hai.

### Practice
Q1.1 `marks = [40, 55, 72]` hai. Sabko 5 grace number do: ek baar list se, ek baar NumPy se.
Q1.2 `[10, 20] + [1, 2]` aur `np.array([10, 20]) + np.array([1, 2])` mein kya farak aayega? Pehle andaza lagao, phir chalao.
Q1.3 5 cheezon ke daam aur ginti lo. NumPy se kul bill nikaalo, aur Rs 500 se upar ho to 10% chhoot do.
Q1.4 `np.array([1, 2, "3"]).sum()` mein kya hoga, aur kyun?
Q1.5 Kiske liye list, kiske liye array: (a) 10 lakh bill ki rakam, (b) ek grahak ka naam, phone, shehar, (c) kiraane ki 6 cheezein, (d) ek saal ka roz ka tapmaan?

## 2. Array banana aur pehchanna: dabbe par chipka label

### Kahani
Dadi ki rasoi mein har dabbe par label hai: "chawal, 5 kilo, bada dabba". Dabba khole bina pata chal jaata hai ki andar kya hai aur kitna aa sakta hai. Ek din Aman ne 5 kilo wale dabbe mein 7 kilo daala, bahar gir gaya. Har array par bhi aisa label hota hai: shape, dtype. Analyst ka pehla kaam label padhna hai.

### Matlab kya hai
- **shape** = kitni row, kitne column. `(3, 4)` matlab 3 row, 4 column.
- **ndim** = kitni disha. 1 = line, 2 = table, 3 = tables ka dher.
- **size** = kul kitne number.
- **dtype** = number ka type. `int64`, `float64`, `bool`, `int8` waghairah.
- **astype** = type badal kar **nayi** array dena.
- **nan** ("not a number") = yahan number nahi hai. **inf** = anant, jaise 5 / 0.
- **Overflow** = number dabbe se bada ho gaya. NumPy ke int mein yeh chup-chaap ghoom jaata hai.
- **Float precision** = float number lagbhag sahi rakhta hai, bilkul sahi nahi.

| dtype | Kahan tak | Byte | Kab |
|---|---|---|---|
| `int8` | -128 se 127 | 1 | umar, rating |
| `int32` | lagbhag 214 crore | 4 | ginti |
| `int64` | bahut bada | 8 | default, bill number |
| `float32` | lagbhag 7 ank tak sahi | 4 | bahut bada data |
| `float64` | lagbhag 15 ank tak sahi | 8 | default |
| `bool` | True / False | 1 | mask |

### Code
Array banane ke tareeke:

```ml
import numpy as np

print("array   :", np.array([12, 15, 9]))
print("zeros   :", np.zeros(4))
print("ones    :", np.ones(3, dtype=int))
print("full    :", np.full(3, 7))
print("arange  :", np.arange(0, 60, 15))       # 60 shaamil nahi
print("linspace:", np.linspace(0, 100, 5))     # 100 shaamil hai
print("table:\n", np.zeros((2, 3)))
```

Label padho. Yeh chaar cheezein har naye array par dekho:

```ml
import numpy as np

haaziri = np.array([[1, 1, 0, 1],     # Riya
                    [1, 0, 0, 1],     # Aman
                    [1, 1, 1, 1]])    # Zoya

print("shape:", haaziri.shape, "| ndim:", haaziri.ndim,
      "| size:", haaziri.size, "| dtype:", haaziri.dtype)

ek = np.array([5, 6, 7])
print("ek line ka shape:", ek.shape, "| len:", len(ek))
```

**astype** se type badlo:

```ml
import numpy as np

daam = np.array(["60", "45.50", "110"])       # CSV se text aaya
print(daam.dtype, "->", daam.astype(float))
f = np.array([2.9, -2.9, 3.5])
print("int   :", f.astype(int))               # kaat deta hai
print("round :", np.round(f))
print("bool  :", np.array([0, 3, -1]).astype(bool))
```

**Overflow**: koi error nahi, bas galat jawab.

```ml
import numpy as np

wajan = np.array([100, 120], dtype=np.int8)
print("int8 : ", wajan + wajan)
print("int16: ", wajan.astype(np.int16) * 2)
print("had  : ", np.iinfo(np.int8).min, "se", np.iinfo(np.int8).max)

rakam = np.array([50_000, 60_000], dtype=np.int32)
print("rakam * rakam (int32):", rakam * rakam)
print("int64 mein           :", rakam.astype(np.int64) ** 2)
```

Bahut bada number seedha chhote dabbe mein daaloge to NumPy 2 rok deta hai:

```ml fail
import numpy as np
np.array([10, 300], dtype=np.int8)
```

**Float precision, nan aur inf:**

```ml
import numpy as np

a = np.array([0.1, 0.2])
print("jod == 0.3 ?", a.sum() == 0.3, "|", repr(float(a.sum())))
print("isclose    ?", np.isclose(a.sum(), 0.3))
print("float32 mein 16777216 + 1 =",
      int(np.float32(16777216) + np.float32(1)))

with np.errstate(divide="ignore", invalid="ignore"):
    print("5/0, -5/0, 0/0:", np.array([5, -5, 0]) / 0)

taap = np.array([31.0, np.nan, 29.0])
print("nan == nan ?", np.nan == np.nan)
print("isnan:", np.isnan(taap), "| sum:", taap.sum())
```

### Line by line
- `arange` Python ke `range` jaisa hai: aakhri number shaamil nahi. `linspace` mein tum **kitne** number chahiye batate ho, aur aakhri shaamil hota hai.
- `zeros` default mein float deta hai, isliye `0.` dikha. Int chahiye to `dtype=int` likho.
- Table banane ke liye shape bracket mein do: `np.zeros((2, 3))`. Ek bracket bhoolna sabse aam galti hai.
- `(3,)` ek line hai. `(3, 1)` ek column wali table. Dono alag hain, chapter 4 mein farak dikhega.
- `astype(int)` round nahi karta, dashamlav kaat deta hai: 2.9 se 2. Paise mein yeh galti mehengi padti hai.
- `int8` mein 100 + 100 = -56 aaya. Dabba bhar gaya aur ginti neeche se shuru ho gayi. `int32` mein 50,000 ka square bhi galat aaya, kyunki 250 crore uski had se bahar hai.
- 0.1 + 0.2 theek 0.3 nahi hai, isliye float par `==` mat lagao, `isclose` lagao. Paise ka pakka hisaab karna ho to paise (100 = Re 1) mein int rakho, ya database ka decimal type.
- `float32` ne 16777216 + 1 ko bhi 16777216 hi rakha. Bade jod ke liye `float64` rakho.
- `nan` kisi ke barabar nahi, khud ke bhi nahi. Isliye `np.isnan` se dhoondo. Ek bhi `nan` ho to `sum` bhi `nan`.

### Galti mat karna
Khaali jagah ko 0 ya -99 se bharna. "Test mein 0 aaya" aur "test diya hi nahi" alag baatein hain. 0 bharoge to average gir jaayega. Khaali ko `nan` rakho aur hisaab mein jaan-boojh kar chhodo (chapter 5).

Yeh bhi yaad rahe: `nan` float hai. Int array mein `nan` nahi rakh sakte, poori array float karni padegi. Isi wajah se Pandas mein ginti wala column achanak `3.0` dikhne lagta hai.

### Yaad rakho
Naya array mila? Pehle `shape`, `dtype`, aur kitne `nan`.

### Practice
Q2.1 `arange` se 0 se 100 tak ke 5 ke multiple (100 shaamil) banao. Phir wahi `linspace` se.
Q2.2 5 x 7 ki table banao jisme sab `True` ho: 5 bachche, 7 din, sab haazir. Uska dtype aur size dikhao.
Q2.3 `np.array(["12", "15", "NA"]).astype(float)` chalao. Kya hua? "NA" ko `nan` kaise banaoge?
Q2.4 Umar ki array (0 se 110) ke liye sabse chhota sahi dtype kaunsa? 10 lakh logon par `int64` se kitni memory bachegi?
Q2.5 `np.array([0.1, 0.1, 0.1]).sum() == 0.3` ka jawab dekho. Phir sahi tareeke se jaancho.

## 3. Chunna: bogie, seat, aur khidki

### Kahani
Train mein tumhari seat "bogie 3, seat 21" hai. TT ko poori train nahi dekhni padti, do number se seat mil jaati hai. Kabhi woh kehta hai "bogie 3 ki seat 20 se 30 dikhao", kabhi "jin ke paas ticket nahi woh khade ho jao". Pehla **index**, doosra **slice**, teesra **mask** hai. Array mein bhi isi teen tareeke se chunte hain.

### Matlab kya hai
- **Index** = jagah ka number, 0 se shuru. `a[0]` pehla, `a[-1]` aakhri.
- **Slice** = `shuru:aakhir:step`. Aakhir shaamil nahi. **Step** = kitna kood kar.
- **2D index** = `a[row, column]`. `:` ka matlab "sab".
- **Fancy index** = jagahon ki list do, wahi number milenge, usi kram mein.
- **Boolean mask** = True/False ka array. True wale bachte hain.
- **View** = asli array ki khidki. Kuch copy nahi hua. Badloge to asli bhi badlega.
- **Copy** = alag array. Asli safe.

| Tareeka | Example | Kya milta hai |
|---|---|---|
| ek number | `a[2]` | ek value |
| slice | `a[1:4]` | **view** |
| fancy | `a[[0, 3]]` | **copy** |
| mask | `a[a > 50]` | **copy** |

### Code
Ek line par:

```ml
import numpy as np

bikri = np.array([120, 90, 150, 200, 80, 300, 310])   # som se ravi

print("som:", bikri[0], "| ravi:", bikri[-1])
print("mangal se guru:", bikri[1:4])
print("aakhri do din :", bikri[-2:])
print("ek chhod kar  :", bikri[::2])
print("ulta          :", bikri[::-1])
```

Table par. Row pehle, column baad mein:

```ml
import numpy as np

#              Doodh Atta Chips
b = np.array([[20,   5,   30],     # Jaipur
              [35,   8,   22],     # Delhi
              [15,   4,   40],     # Pune
              [10,   9,   12]])    # Indore

print("Delhi ke chips :", b[1, 2])
print("Pune ki row    :", b[2])
print("atta ka column :", b[:, 1])
print("pehli 2 row, aakhri 2 column:\n", b[:2, -2:])
```

**Fancy index** aur **mask**:

```ml
import numpy as np

shehar = np.array(["Jaipur", "Delhi", "Pune", "Indore"])
bikri  = np.array([55, 65, 59, 31])

print("Indore, phir Delhi:", bikri[[3, 1]])

mask = bikri > 50
print("mask :", mask)
print("bade :", shehar[mask])
print("50 aur 60 ke beech:", shehar[(bikri > 50) & (bikri < 60)])
print("chhote ya sabse bade:", shehar[(bikri < 40) | (bikri > 60)])
print("Delhi ke alawa    :", bikri[~(shehar == "Delhi")])
print("kitne > 50:", mask.sum(), "| kitne %:", mask.mean() * 100)
```

Mask se **badalna** bhi hota hai:

```ml
import numpy as np

marks = np.array([33, 71, -1, 88, 105, 46])
galat = (marks < 0) | (marks > 100)
print("galat entry:", marks[galat], "jagah:", np.flatnonzero(galat))

saaf = marks.astype(float)          # copy, taaki asli bacha rahe
saaf[galat] = np.nan
print("saaf:", saaf)
print("asli:", marks)
```

**View ya copy?** Yahi sabse bada jaal hai:

```ml
import numpy as np

bikri = np.array([120, 90, 150, 200])

khidki = bikri[:2]             # slice = view
khidki[0] = 0
print("view badla, asli:", bikri)
print("memory saajhi?", np.shares_memory(bikri, khidki))

alag = bikri[[2, 3]]           # fancy = copy
alag[0] = 0
print("copy badli, asli:", bikri)

safe = bikri[:2].copy()        # shak ho to copy()
safe[:] = -5
print("asli phir bhi   :", bikri)
```

### Line by line
- `bikri[1:4]` ne index 1, 2, 3 diye. 4 shaamil nahi. Kitne milenge? `4 - 1 = 3`.
- `b[1, 2]` = row 1, column 2. `b[1][2]` bhi chalta hai, par woh pehle poori row nikaalta hai. Hamesha comma wala likho.
- `b[:, 1]` mein column nikla par seedhi line ban kar aaya, shape `(4,)`.
- Mask jodne ke liye `&` (aur), `|` (ya), `~` (nahi). Har shart apne bracket mein. `and` likhoge to error aayega.
- `mask.sum()` ne True gine, kyunki True = 1. `mask.mean()` ne hissa diya. "Kitne percent bill 500 se upar?" ka jawab ek hi line mein.
- `flatnonzero` ne True ki jagah batayi. Boss ko "kaunsi row galat hai" batane ke liye kaam ki cheez.
- `khidki[0] = 0` se asli `bikri` badal gayi. NumPy ne memory bachane ke liye copy nahi ki. Fancy wale mein asli safe raha.

### Galti mat karna
Function ke andar aayi array ko seedha badal dena. Neeche wala function dekhne mein masoom hai:

```ml
import numpy as np

def galat_saaf(a):
    a[a < 0] = 0               # bulane wale ki array badal gayi!
    return a

def sahi_saaf(a):
    return np.where(a < 0, 0, a)       # nayi array

x = np.array([5, -2, 7])
print(sahi_saaf(x), "| asli:", x)
print(galat_saaf(x), "| asli:", x)
```

Kachcha data badal gaya to "pehle kya tha" kabhi pata nahi chalega. Function hamesha nayi array de. Pandas 3 mein yeh jaal kam ho gaya hai (Copy-on-Write), NumPy mein abhi bhi hai.

### Yaad rakho
Slice khidki hai, mask aur list copy hai. Shak ho to `.copy()`.

### Practice
Q3.1 `np.arange(1, 32)` ko mahine ke din maano. Har 7va din (7, 14, 21, 28) nikaalo.
Q3.2 Upar wali `b` se har shehar ka sirf doodh aur chips nikaalo (column 0 aur 2).
Q3.3 Bill `[250, 1200, 480, 3300, 90, 700]` hain. Rs 500 se upar walon ki ginti, percent, aur unka jod nikaalo.
Q3.4 `a = np.arange(5); b = a[1:3]; b[:] = 9` ke baad `a` kya hai? `b = a[[1, 2]]` likhte to?
Q3.5 `marks[(marks > 40) and (marks < 60)]` mein kya error aata hai? Sahi likho.

## 4. Shape badlo: wahi 12 ande, nayi tray

### Kahani
Riya ke paas 12 ande hain. 3 x 4 ki tray mein rakho, 2 x 6 mein rakho, ya ek lambi line mein. Ande wahi 12 hain, bas rakhne ka dhang badla. Par 5 x 3 ki tray mein nahi aayenge, kyunki 15 chahiye. Doosri dukaan se ek aur tray aayi to use neeche bhi rakh sakte ho aur bagal mein bhi. Data ke saath bhi roz yahi hota hai.

### Matlab kya hai
- **reshape** = wahi number, naya shape. Kul ginti same honi chahiye.
- **-1** = "yeh tum khud gin lo". Sirf ek jagah likh sakte ho.
- **ravel** = sab ko ek line bana do (ho sake to view). `flatten` wahi, par hamesha copy.
- **Transpose** (`.T`) = row ban gaye column, column ban gaye row.
- **concatenate** = maujooda disha mein jodo. **stack** = nayi disha banakar jodo.
- **vstack** = neeche jodo. **hstack** = bagal mein jodo. `concatenate` ke chhote naam.
- **split** = barabar tukdon mein kaato.
- **newaxis** = ek khaali disha jodo: `(4,)` se `(4, 1)`.

### Code
28 din ki bikri ek line mein aayi. Hafte ke hisaab se rakhna hai:

```ml
import numpy as np

bikri = np.arange(101, 129)            # 28 din
hafte = bikri.reshape(4, 7)            # 4 hafte, 7 din
print(hafte)
print("har somvar:", hafte[:, 0])
print("-1 se:", bikri.reshape(-1, 7).shape, bikri.reshape(2, -1).shape)
print("wapas line:", hafte.ravel()[:5], "...")
```

Ginti na mile to error:

```ml fail
import numpy as np
np.arange(30).reshape(4, 7)
```

**Transpose** aur **order** ka jaal:

```ml
import numpy as np

t = np.array([[70, 80, 90],        # Riya: hindi, maths, science
              [40, 55, 35]])       # Aman
print("shape", t.shape, "-> .T", t.T.shape)
print(t.T)
print("reshape(3, 2) alag cheez hai:")
print(t.reshape(3, 2))
```

**Jodna**: neeche ya bagal mein.

```ml
import numpy as np

jan = np.array([[10, 20], [30, 40]])       # 2 dukaan, 2 cheez
feb = np.array([[11, 21], [31, 41]])

print("neeche (axis=0):\n", np.concatenate([jan, feb], axis=0))
print("bagal (axis=1):\n", np.concatenate([jan, feb], axis=1))
dono = np.stack([jan, feb])
print("stack shape:", dono.shape, "| feb, dukaan 1, cheez 0:",
      dono[1, 1, 0])
```

Naya column jodna ho to pehle use khada karo:

```ml
import numpy as np

t = np.array([[70, 80], [40, 55], [88, 92]])
kul = t.sum(axis=1)
print("kul ka shape:", kul.shape, "| khada:", kul[:, np.newaxis].shape)
print(np.hstack([t, kul[:, np.newaxis]]))
print("aasaan roop:\n", np.column_stack([t, kul])[:1])
```

**split**: training camp ke 12 din, 3 barabar hisse. Barabar na ho to `array_split`:

```ml
import numpy as np

din = np.arange(1, 13)
for hissa in np.split(din, 3):
    print(hissa)
print([len(x) for x in np.array_split(np.arange(10), 3)])
```

### Line by line
- `reshape(4, 7)` ne pehli 7 value pehli row mein rakhi, agli 7 doosri mein. NumPy row bharta jaata hai. Isliye data tareekh ke kram mein hona zaroori hai.
- `reshape(-1, 7)` = "7 column pakke, row khud gin lo". 28 / 7 = 4.
- `.T` ne Riya ki row ko pehla column bana diya. Har number apne insaan ke saath raha. `reshape(3, 2)` ne sab mila diya: pehli row mein Riya ke 2 number, doosri mein Riya ka teesra aur Aman ka pehla. Shape dono ka `(3, 2)` hai, matlab bilkul alag.
- `concatenate` mein disha pehle se thi: 2 row + 2 row = 4 row. `stack` ne nayi disha banayi: `(2, 2, 2)`, matlab mahina, dukaan, cheez.
- `kul` ek line thi `(3,)`. `hstack` ko table chahiye, isliye `kul[:, np.newaxis]` se `(3, 1)` banaya. `column_stack` yeh khud kar deta hai.
- `split` barabar na ho to error deta hai. `array_split` 4, 3, 3 kar deta hai.

### Galti mat karna
Table ghumani ho to `reshape` mat lagao, `.T` lagao. Reshape error nahi dega, bas Riya ke number Aman ke ho jaayenge. Jaanch aasaan hai: ek jaana-pehchana number pakdo (Riya ka maths 80) aur dekho ki nayi jagah par bhi woh Riya ka maths hi hai.

Doosri galti: loop ke andar `np.append` ya `concatenate`. Har baar poori nayi array banti hai, 1000 baar mein 1000 copy. Python ki list mein `append` karo, aakhir mein ek baar `np.array(lst)`.

### Yaad rakho
Reshape = nayi tray, wahi kram. `.T` = ghumana. Jodne se pehle dono ke shape print karo.

### Practice
Q4.1 24 ghante ka tapmaan `np.arange(24)` hai. 4 pahar x 6 ghante ki table banao aur har pahar ka average nikaalo.
Q4.2 `(3, 4)`, `(2, -1)`, `(5, -1)`, `(-1, 1)`: 12 number ki array par kaunsa reshape chalega, aur shape kya banega?
Q4.3 3 bachchon ke 2 test hain `[[5, 6], [7, 8], [9, 10]]`. Teesre test ke number `[1, 2, 3]` column ki tarah jodo.
Q4.4 Do din ki bikri `a = [1, 2, 3]` aur `b = [4, 5, 6]` hai. `concatenate`, `vstack`, `column_stack` teeno ka shape pehle socho, phir dekho.
Q4.5 30 din ka data hai aur tumhe hafte ki table chahiye. `reshape(-1, 7)` fail hoga. Do tareeke batao.

## 5. Hisaab ek saath: poori class ka result ek baar mein

### Kahani
Result ka din hai. Teacher ke paas register hai: row mein bachche, column mein vishay. Principal poochti hain "har bachche ka average?" Teacher har row par daayein chalti hai. Phir poochti hain "har vishay ka average?" Ab woh har column par neeche chalti hai. Register ek, disha do. NumPy mein is disha ka naam **axis** hai.

### Matlab kya hai
- **ufunc** (universal function) = woh function jo har element par ek saath chalta hai: `np.sqrt`, `np.round`, `+`, `*`.
- **Aggregation** = bahut se number ka ek jawab: `sum`, `mean`, `min`, `max`.
- **axis=0** = row ki disha dab jaati hai, har **column** ka ek jawab.
- **axis=1** = column ki disha dab jaati hai, har **row** ka ek jawab.
- **std** (standard deviation) = number average se aam taur par kitna door hain.
- **percentile** = p percent number isse neeche ya barabar. 50va percentile = **median**.
- **nan functions** = `nansum`, `nanmean`: khaali ko chhod kar hisaab.
- **cumsum** = ab tak ka jod.
- **where** = shart sahi to yeh, warna woh. **select** = kai shartein.

### Code
```ml
import numpy as np

#              Hindi Maths Science
t = np.array([[70,   80,   90],     # Riya
              [40,   55,   35],     # Aman
              [88,   92,   95]])    # Zoya

print("poore register ka average:", t.mean().round(1))
print("har bachche ka (axis=1)  :", t.mean(axis=1).round(1))
print("har vishay ka (axis=0)   :", t.mean(axis=0).round(1))
print("vishay mein sabse zyada  :", t.max(axis=0))
print("std har vishay ka        :", t.std(axis=0).round(1))
print("bachche jo sab mein paas :", (t >= 40).all(axis=1))
print("bachche jo kahin bhi fail:", (t < 40).any(axis=1))
```

**ufunc**: har number par ek saath.

```ml
import numpy as np

rakam = np.array([100.0, 249.5, 999.99])
print("GST 18%   :", np.round(rakam * 1.18, 2))
print("upar round:", np.ceil(rakam), "| neeche:", np.floor(rakam))
print("jo bada ho:", np.maximum(rakam, 200))
print("50-500 mein rakho:", np.clip(rakam, 50, 500))
print("hafte, bache din:", np.divmod(np.array([10, 21]), 7))
```

**Mean, median, percentile**: ek ameer grahak average bigaad deta hai.

```ml
import numpy as np

bill = np.array([120, 150, 160, 180, 200, 210, 9000])
print("mean  :", bill.mean().round(1))
print("median:", np.median(bill))
print("25, 50, 90 percentile:", np.percentile(bill, [25, 50, 90]))
print("std, poore data ka   :", bill.std().round(1))
print("std, sample ka       :", bill.std(ddof=1).round(1))
```

**Khaali khaane** aur **cumsum**:

```ml
import numpy as np

bikri = np.array([200, np.nan, 150, 300, np.nan, 250])
print("sum:", bikri.sum(), "| nansum:", np.nansum(bikri))
print("nanmean:", np.nanmean(bikri),
      "| khaali din:", np.isnan(bikri).sum())
print("0 bhar kar mean:", np.nan_to_num(bikri).mean())

roz = np.array([200, 100, 150, 300])
print("ab tak ka jod:", roz.cumsum())
print("kal se farak :", np.diff(roz))
print("ab tak sabse achha:", np.maximum.accumulate(roz))
```

**where** aur **select** se label lagao:

```ml
import numpy as np

marks = np.array([92, 38, 67, 75, 40])
print(np.where(marks >= 40, "paas", "fail"))

grade = np.select(
    [marks >= 90, marks >= 75, marks >= 40],
    ["A", "B", "C"], default="F")
print(grade)
print("grace ke baad:", np.where((marks >= 35) & (marks < 40), 40, marks))
```

### Line by line
- Yaad rakhne ka tareeka: **jo axis likha, woh shape se gayab**. `t` ka shape `(3, 3)` hai, `(row, column)`. `axis=1` se column gayab, har row ka ek jawab bacha.
- `(t >= 40).all(axis=1)` = "is row mein sab True hain?" `any` = "ek bhi True hai?" Aman science mein fail, isliye pehle mein `False`, doosre mein `True`.
- `np.maximum(a, b)` har jagah do mein se bada leta hai. `np.max(a)` poori array ka sabse bada. Naam milte hain, kaam alag.
- Bill mein ek 9000 ne average 1431.4 kar diya, jabki 7 mein se 6 log 210 ya usse kam kharch karte hain. Median 180 sach ke paas hai. Report mein dono likho.
- `std()` NumPy mein `n` se bhaag deta hai. `ddof=1` se `n - 1` se. Pandas ka `std` default mein `n - 1` leta hai, isliye dono ke jawab alag aate hain. Boss poochhe "Excel se kyun nahi milta", to yahi dekho.
- `nansum` ne khaali din ko chhoda. `nanmean` 225 aaya, par 0 bhar kar 150. Dukaan band thi (0 sahi) ya data nahi aaya (`nan` sahi)? Yeh faisla tumhara hai, NumPy ka nahi.
- `select` upar se neeche dekhta hai aur pehli sahi shart leta hai. Isliye 92 ko "A" mila, "B" ya "C" nahi. Shart hamesha sabse kadi se shuru karo.

### Galti mat karna
Average ka average. Do dukaan hain: ek ke 2 bill ka average 500, doosri ke 100 bill ka average 100. "Kul average 300" bolna galat hai:

```ml
import numpy as np

ausat, ginti = np.array([500, 100]), np.array([2, 100])
print("galat:", ausat.mean())
print("sahi :", np.average(ausat, weights=ginti).round(1))
```

`np.average` mein `weights` do, ya seedha kul paisa / kul bill nikaalo. Dashboards mein yeh galti roz milti hai.

### Yaad rakho
Jo axis likha woh gayab. Average ke saath median, aur `nan` par soch kar faisla.

### Practice
Q5.1 `t` ke har bachche ka kul aur percentage (300 mein se) nikaalo. Sabse achha vishay kiska kaunsa hai?
Q5.2 7 din ki bikri `[5, 8, 0, 12, 9, 20, 18]` hai. Kaunse din tak kul bikri 30 paar kar gayi?
Q5.3 Bijli ka bill: 100 unit tak Rs 3, agle 200 par Rs 5, uske upar Rs 8 per unit. `units = [80, 250, 400]` ka bill bina loop ke.
Q5.4 5 bachche, 4 test, do khaane `nan`. Har bachche ka average nikaalo, aur sirf unhe rakho jinhone kam se kam 3 test diye.
Q5.5 `t.sum(axis=0).sum()`, `t.sum(axis=1).sum()` aur `t.sum()` barabar kyun hain? Yeh report jaanchne mein kaise kaam aata hai?

## Revision Test 1

R1.1 `a` ka shape `(5, 3)` hai. `a[0]`, `a[:, 0]`, `a[1:3]`, `a.T`, `a.sum(axis=0)`, `a[a > 0]` ka shape batao.
R1.2 `np.array([250], dtype=np.uint8) + np.array([10], dtype=np.uint8)` ka jawab 4 aata hai. Kyun?
R1.3 Kaunsa view, kaunsa copy: `a[2:5]`, `a[[2, 3]]`, `a[a > 1]`, `a.reshape(3, 5)`, `a.astype(float)`?
R1.4 Umar `[25, 31, -99, 40, 28]` mein -99 matlab "nahi bataya". Sahi average nikaalo.
R1.5 `reshape(3, 2)` aur `.T` mein farak ek chhoti table se dikhao.
R1.6 100 bill ka mean 900 aur median 210 hai. Data ke baare mein kya pata chala?
R1.7 `sthiti` banao: haaziri 75 se kam to "kam", 75 se 89 "theek", 90 ya upar "badhiya". Haaziri `[92, 74, 75, 60, 89]`.
R1.8 Loop ke andar `np.append` kyun bura hai? Kya likhoge?

## Project 1: Class ke marks ka machine

**Goal:** Sirf NumPy se (Pandas nahi) poori class ka result banao: khaali khaane sambhalo, percentage, grade, rank, aur har vishay ka haal.

**Kaise dikhega:**

```text
jaanch: 8 bachche, 4 vishay, galat ..., khaali ...
rank  naam    kul  test  percent  grade
   1  ...
...
vishay   average  median  sabse zyada  paas %
...
sabse mushkil vishay: ...
```

**Niyam:**

- Yeh data lo. -1 matlab bachcha gair-haazir tha. 100 se upar ka number galat entry hai:

```ml norun
import numpy as np

naam = np.array(["Riya", "Aman", "Zoya", "Dev",
                 "Meera", "Kabir", "Isha", "Arjun"])
vishay = np.array(["Hindi", "Maths", "Science", "English"])
marks = np.array([[78, 91, 84, 70], [55, 38, 47, 61],
                  [92, 88, 95, 90], [40, -1, 36, 52],
                  [67, 72, 640, 75], [81, 45, 58, 66],
                  [73, 79, 77, -1], [35, 29, 41, 38]])
```

- Kachchi `marks` ko badalna mana hai. Saaf array alag bane.
- Percentage sirf un vishayon par jinka number hai. Kitne test gine, yeh bhi dikhao.
- Ek bhi `for` loop hisaab ke liye nahi. Sirf print karne ke liye loop chalega.
- Kaam functions mein: `saaf`, `bachche`, `vishay_haal`.

**Steps:**

1. `saaf`: 0 se 100 ke bahar sab `nan`.
2. `nansum`, `isnan`, aur percentage.
3. `select` se grade: 85 A, 70 B, 50 C, 40 D, baaki F.
4. `argsort` se rank ka kram (chhota sa jhalak agle part ka).
5. Vishay ka average, median, sabse zyada, paas percent.
6. `assert` se jaancho ki kachcha data nahi badla.

**Extra challenge:** Har vishay mein class ko 40 se neeche wale bachchon ke naam do. Aur batao: agar gair-haazir ko 0 maante to kiski rank kitni badal jaati?
