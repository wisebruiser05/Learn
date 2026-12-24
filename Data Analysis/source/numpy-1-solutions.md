### Q1.1
```ml
import numpy as np
marks = [40, 55, 72]
print([m + 5 for m in marks])
print(np.array(marks) + 5)
```
List par `marks + 5` likhoge to `TypeError` aayega. List ko number jodna nahi aata.
### Q1.2
```ml
import numpy as np
print([10, 20] + [1, 2])
print(np.array([10, 20]) + np.array([1, 2]))
```
List ne do list chipka di. Array ne jagah ke hisaab se joda.
### Q1.3
```ml
import numpy as np
daam  = np.array([60, 260, 20, 110, 40])
kitne = np.array([2, 1, 5, 1, 3])
kul = (daam * kitne).sum()
if kul > 500:
    kul = kul * 0.9
print("dena hai: Rs", kul)
```
Kul 710 tha, chhoot ke baad 639.
### Q1.4
```ml fail
import numpy as np
np.array([1, 2, "3"]).sum()
```
Ek text ki wajah se poori array text ban gayi, aur text ka `sum` NumPy nahi karta. Pehle `.astype(int)` karo.
### Q1.5
(a) array: ek type, bahut saare, hisaab chahiye. (b) dictionary ya list: mila-jula data. (c) list kaafi hai. (d) array: 365 number, average aur sabse garam din chahiye honge. Poore saal ki tareekh bhi saath chahiye to Pandas aur achha.
### Q2.1
```ml
import numpy as np
print(np.arange(0, 101, 5))
print(np.linspace(0, 100, 21))
```
0 se 100 tak 5 ke 20 kadam hain, isliye 21 number. `linspace` ne float diye.
### Q2.2
```ml
import numpy as np
h = np.ones((5, 7), dtype=bool)
print(h.shape, h.dtype, h.size)
print(h[0])
```
`np.full((5, 7), True)` bhi sahi hai.
### Q2.3
```ml
import numpy as np
a = np.array(["12", "15", "NA"])
try:
    a.astype(float)
except ValueError as e:
    print("error:", e)
print(np.where(a == "NA", "nan", a).astype(float))
```
Text "nan" ko `float` samajh leta hai. Isliye pehle "NA" ko "nan" banaya. Pandas mein iske liye `to_numeric` hai.
### Q2.4
```ml
import numpy as np
print(np.iinfo(np.int8).max, np.iinfo(np.uint8).max)
n = 1_000_000
bada, chhota = np.zeros(n, np.int64), np.zeros(n, np.int8)
print((bada.nbytes - chhota.nbytes) / 1e6, "MB bache")
```
`int8` 127 tak jaata hai, umar ke liye kaafi. Par do umar jodne se pehle `astype(int)` karo, warna overflow.
### Q2.5
```ml
import numpy as np
s = np.array([0.1, 0.1, 0.1]).sum()
print(s == 0.3, repr(float(s)), np.isclose(s, 0.3))
```
Float ka `==` bharose ka nahi: kabhi kismat se `True` bhi aa jaata hai. Hamesha `isclose`.
### Q3.1
```ml
import numpy as np
din = np.arange(1, 32)
print(din[6::7])
print(din[din % 7 == 0])
```
Pehla tareeka jagah se, doosra shart se. Shart wala zyada saaf hai, kyunki shuru ki jagah galat ginne ka darr nahi.
### Q3.2
```ml
import numpy as np
b = np.array([[20, 5, 30], [35, 8, 22], [15, 4, 40], [10, 9, 12]])
print(b[:, [0, 2]])
```
`b[:, ::2]` bhi chalta hai, par woh kal nayi cheez judne par galat column de sakta hai.
### Q3.3
```ml
import numpy as np
bill = np.array([250, 1200, 480, 3300, 90, 700])
m = bill > 500
print("kitne:", m.sum(), "| percent:", m.mean() * 100)
print("jod:", bill[m].sum())
```
### Q3.4
```ml
import numpy as np
a = np.arange(5); b = a[1:3]; b[:] = 9
print("slice:", a)
a = np.arange(5); b = a[[1, 2]]; b[:] = 9
print("fancy:", a)
```
Slice view hai, isliye asli badla. Fancy copy hai.
### Q3.5
```ml
import numpy as np
marks = np.array([33, 45, 58, 71])
try:
    marks[(marks > 40) and (marks < 60)]
except ValueError as e:
    print("ValueError:", str(e)[:58])
print(marks[(marks > 40) & (marks < 60)])
```
`and` poori array se ek hi True/False maangta hai. 4 value ho to woh kaunsa bole? `&` har jagah alag dekhta hai.
### Q4.1
```ml
import numpy as np
taap = np.arange(24)
pahar = taap.reshape(4, 6)
print(pahar.mean(axis=1))
```
Har row ek pahar hai, isliye `axis=1`.
### Q4.2
```ml
import numpy as np
a = np.arange(12)
for s in [(3, 4), (2, -1), (5, -1), (-1, 1)]:
    try:
        print(s, "->", a.reshape(s).shape)
    except ValueError as e:
        print(s, "-> nahi:", e)
```
12 ko 5 se barabar nahi baant sakte.
### Q4.3
```ml
import numpy as np
t = np.array([[5, 6], [7, 8], [9, 10]])
teesra = np.array([1, 2, 3])
print(np.column_stack([t, teesra]))
```
`np.hstack([t, teesra])` error deta, kyunki `teesra` khada column nahi hai.
### Q4.4
```ml
import numpy as np
a, b = np.array([1, 2, 3]), np.array([4, 5, 6])
print("concatenate :", np.concatenate([a, b]).shape)
print("vstack      :", np.vstack([a, b]).shape)
print("column_stack:", np.column_stack([a, b]).shape)
```
Line ke paas ek hi disha hai, isliye `concatenate` lambi line banata hai. `vstack` har line ko row, `column_stack` har line ko column banata hai.
### Q4.5
```ml
import numpy as np
b = np.arange(1, 31)
print("poore hafte:", b[:len(b) // 7 * 7].reshape(-1, 7).sum(axis=1))
bhara = np.full(35, np.nan)
bhara[:30] = b
print("nan bhar kar:", np.nansum(bhara.reshape(-1, 7), axis=1))
```
Pehla tareeka aakhri 2 din chhod deta hai. Doosre mein aakhri hafta sirf 2 din ka hai, to report mein "adhoora hafta" likhna mat bhoolna.
### Q5.1
```ml
import numpy as np
naam = np.array(["Riya", "Aman", "Zoya"])
vishay = np.array(["Hindi", "Maths", "Science"])
t = np.array([[70, 80, 90], [40, 55, 35], [88, 92, 95]])
kul = t.sum(axis=1)
for n, k, p, v in zip(naam, kul, kul / 300 * 100, t.argmax(axis=1)):
    print(f"{n}: {k}, {p:.1f}%, sabse achha {vishay[v]}")
```
`argmax` value nahi, jagah deta hai. Us jagah se naam nikaala.
### Q5.2
```ml
import numpy as np
b = np.array([5, 8, 0, 12, 9, 20, 18])
ab_tak = b.cumsum()
print(ab_tak)
print("din:", (ab_tak > 30).argmax() + 1)
```
True/False ki array par `argmax` pehla True deta hai. Dhyan: agar ek bhi True na ho to 0 deta hai, isliye pehle `.any()` se jaancho.
### Q5.3
```ml
import numpy as np
u = np.array([80, 250, 400])
bill = (np.minimum(u, 100) * 3
        + np.clip(u - 100, 0, 200) * 5
        + np.maximum(u - 300, 0) * 8)
print(bill)
```
Har slab mein kitne unit aaye, yeh `clip` se nikla. 250 unit: 300 + 750 = 1050.
### Q5.4
```ml
import numpy as np
t = np.array([[70, 80, np.nan, 90], [40, np.nan, np.nan, 50],
              [88, 92, 95, 99], [60, 61, 62, 63], [35, 45, 55, 65]])
diye = (~np.isnan(t)).sum(axis=1)
print("test diye:", diye)
print("average  :", np.nanmean(t, axis=1).round(1))
print("3+ wale  :", np.nanmean(t[diye >= 3], axis=1).round(1))
```
Do test ka average char test ke average ke barabar bharose ka nahi. Isliye ginti saath mein rakho.
### Q5.5
```ml
import numpy as np
t = np.array([[70, 80, 90], [40, 55, 35], [88, 92, 95]])
print(t.sum(axis=0).sum(), t.sum(axis=1).sum(), t.sum())
```
Teeno wahi 9 number jodte hain, bas kram alag. Report mein "shehar wise jod" aur "mahina wise jod" ka kul same hona chahiye. Nahi hai to koi row kahin chhoot gayi ya do baar gini gayi. Par average ke saath yeh jaanch nahi chalti.
### R1.1
`a[0]` `(3,)`, `a[:, 0]` `(5,)`, `a[1:3]` `(2, 3)`, `a.T` `(3, 5)`, `a.sum(axis=0)` `(3,)`. `a[a > 0]` hamesha ek line, lambai utni jitne True.
### R1.2
`uint8` 0 se 255 tak hi rakhta hai. 260 mein se 256 nikal gaya, 4 bacha. Yahi overflow hai, bina error.
```ml
import numpy as np
print(np.array([250], dtype=np.uint8) + np.array([10], dtype=np.uint8))
```
### R1.3
View: `a[2:5]`, `a.reshape(3, 5)` (jab ho sake). Copy: `a[[2, 3]]`, `a[a > 1]`, `a.astype(float)`.
### R1.4
```ml
import numpy as np
umar = np.array([25, 31, -99, 40, 28])
print("galat:", umar.mean(), "| sahi:", umar[umar != -99].mean())
```
### R1.5
```ml
import numpy as np
t = np.array([[1, 2, 3], [4, 5, 6]])
print(t.reshape(3, 2).tolist())
print(t.T.tolist())
```
Reshape ne wahi kram rakha, bas nayi tray. `.T` ne row ko column banaya.
### R1.6
Kuch bahut bade bill hain jo mean ko upar kheench rahe hain. Aadhe bill 210 ya usse kam ke hain. "Aam grahak" ki baat median se karo, aur bade bill alag se dekho: shayad thok ke grahak hain ya galat entry.
### R1.7
```ml
import numpy as np
h = np.array([92, 74, 75, 60, 89])
print(np.select([h >= 90, h >= 75], ["badhiya", "theek"], "kam"))
```
### R1.8
Array ki jagah tay hoti hai. `np.append` har baar nayi array banakar sab copy karta hai. Python list mein `append` karo aur loop ke baad ek baar `np.array(lst)`.
### P1
```ml
import numpy as np

naam = np.array(["Riya", "Aman", "Zoya", "Dev",
                 "Meera", "Kabir", "Isha", "Arjun"])
vishay = np.array(["Hindi", "Maths", "Science", "English"])
marks = np.array([[78, 91, 84, 70], [55, 38, 47, 61],
                  [92, 88, 95, 90], [40, -1, 36, 52],
                  [67, 72, 640, 75], [81, 45, 58, 66],
                  [73, 79, 77, -1], [35, 29, 41, 38]])
PAAS = 40

def saaf(m):
    theek = (m >= 0) & (m <= 100)
    print(f"jaanch: {m.shape[0]} bachche, {m.shape[1]} vishay, "
          f"galat {(m > 100).sum()}, khaali {(m < 0).sum()}")
    return np.where(theek, m, np.nan)

def bachche(s):
    kul = np.nansum(s, axis=1)
    test = (~np.isnan(s)).sum(axis=1)
    pct = kul / (test * 100) * 100
    grade = np.select([pct >= 85, pct >= 70, pct >= 50, pct >= 40],
                      ["A", "B", "C", "D"], "F")
    return kul, test, pct, grade

def vishay_haal(s):
    diye = (~np.isnan(s)).sum(axis=0)
    return (np.nanmean(s, axis=0), np.nanmedian(s, axis=0),
            np.nanmax(s, axis=0), (s >= PAAS).sum(axis=0) / diye * 100)

asli = marks.copy()
s = saaf(marks)
kul, test, pct, grade = bachche(s)
print("rank  naam    kul  test  percent  grade")
for r, i in enumerate(np.argsort(-pct), 1):
    print(f"{r:>4}  {naam[i]:<6}{kul[i]:>5.0f}{test[i]:>6}"
          f"{pct[i]:>9.1f}  {grade[i]}")

avg, med, bada, paas = vishay_haal(s)
print("\nvishay   average  median  sabse zyada  paas %")
for v, a, m, b, p in zip(vishay, avg, med, bada, paas):
    print(f"{v:<9}{a:>7.1f}{m:>8.1f}{b:>13.0f}{p:>8.0f}")
print("sabse mushkil vishay:", vishay[avg.argmin()])

print("\n40 se neeche:")
for j, v in enumerate(vishay):
    print(f"  {v}:", ", ".join(naam[s[:, j] < PAAS]) or "koi nahi")

zero = np.where(marks < 0, 0, s)            # gair-haazir = 0
naya = np.nanmean(zero, axis=1)
pehle = np.argsort(np.argsort(-pct)) + 1
baad = np.argsort(np.argsort(-naya)) + 1
for i in np.flatnonzero(pehle != baad):
    print(f"0 maano to {naam[i]}: rank {pehle[i]} se {baad[i]}")

assert np.array_equal(asli, marks)          # kachcha data safe
```
Meera ka 640 shayad 64 tha, par hum andaza nahi lagate. Usse `nan` rakha aur teacher se poochna report mein likho. `s >= 40` mein `nan` hamesha `False` deta hai, isliye paas percent mein `diye` se bhaag diya, 8 se nahi.

`argsort` do baar kyun? Pehla batata hai "pehle number par kaun hai". Doosra use ulta karke batata hai "is bachche ka number kya hai". Aage chapter 7 mein yeh phir aayega.
