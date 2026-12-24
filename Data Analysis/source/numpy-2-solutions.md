### Q6.1
`(4,)` haan, har row par. `(5,)` nahi: daayein se 4 aur 5. `(5, 1)` haan. `(1, 4)` haan. `(2, 4)` nahi: 5 aur 2.
```ml
import numpy as np
for s in [(4,), (5,), (5, 1), (1, 4), (2, 4)]:
    try:
        print(s, np.broadcast_shapes((5, 4), s))
    except ValueError:
        print(s, "nahi")
```
`np.broadcast_shapes` bina data ke jaanch deta hai.
### Q6.2
```ml
import numpy as np
b = np.array([[20.0, 5.0, 25.0], [35.0, 10.0, 5.0], [8.0, 8.0, 4.0]])
f = b - b.mean(axis=1, keepdims=True)
print(f.round(1))
print("row jod 0:", np.allclose(f.sum(axis=1), 0))
```
Average ghatao to upar aur neeche wale barabar kat jaate hain.
### Q6.3
```ml
import numpy as np
n = np.arange(1, 11)
print(n[:, None] * n)
```
### Q6.4
```ml
import numpy as np
daam, chhoot = np.array([100, 250, 400]), np.array([0, 10, 25])
print(daam[:, None] * (100 - chhoot) / 100)
```
Row = daam, column = chhoot.
### Q6.5
```ml
import numpy as np
a = np.arange(5)
b = a.reshape(-1, 1)
print((a - b).shape, "|", (a - b.ravel()).shape)
```
`(5,)` aur `(5, 1)` dono phail kar `(5, 5)` ban gaye. `ravel` se dono ko ek jaisi line banao.
### Q7.1
```ml
import numpy as np
run, k = np.array([45, 102, 8, 77]), np.array(["A", "B", "C", "D"])
for r, i in enumerate(np.argsort(-run), 1):
    print(r, k[i], run[i])
```
### Q7.2
```ml
import numpy as np
star = np.random.default_rng(0).integers(1, 6, 50)
g = np.bincount(star, minlength=6)[1:]
for s, n in enumerate(g, 1):
    print(s, "star:", n, f"{n / 50:.0%}")
```
`minlength=6` se 0 ginti wala star bhi dikhta hai. `np.unique` use chhod deta.
### Q7.3
```ml
import numpy as np
m = np.array([39, 40, 59, 60, 95])
print(np.array(list("FCBA"))[np.searchsorted([40, 60, 80], m, "right")])
```
### Q7.4
```ml
import numpy as np
kal, aaj = np.array([101, 102, 103, 105]), np.array([102, 103, 104, 105, 105])
print("naye :", np.setdiff1d(aaj, kal))
print("gayab:", np.setdiff1d(kal, aaj))
v, n = np.unique(aaj, return_counts=True)
print("do baar:", v[n > 1])
```
`setdiff1d(a, b)` = `a` mein hai par `b` mein nahi. Kram badloge to matlab badal jaayega.
### Q7.5
```ml
import numpy as np
print(np.histogram([10, 20, 30, 500], bins=[0, 20, 40]))
```
500 kisi dabbe mein nahi aaya, isliye chup-chaap chhoot gaya. Aakhri kinaara `np.inf` rakho to sab gine jaayenge. 20 doosre dabbe mein gaya.
### Q8.1
```ml
import numpy as np
rng = np.random.default_rng(0)
jod = rng.integers(1, 7, (100_000, 2)).sum(axis=1)
print((jod == 7).mean().round(3), "| asli:", round(6 / 36, 3))
```
### Q8.2
```ml
import numpy as np
for _ in range(2):
    rng = np.random.default_rng(12)
    print(np.sort(rng.choice(np.arange(1, 31), 5, replace=False)))
```
Seed pakka hai, isliye dono baar wahi. Lucky draw mein seed pehle se sabke saamne batao, warna log shak karenge.
### Q8.3
```ml
import numpy as np
rng = np.random.default_rng(0)
din = rng.poisson(6, (10_000, 10)).sum(axis=1)
print("average:", din.mean().round(1), "| 70 se zyada:", (din > 70).mean())
```
Average 60 ke paas hai. Phir bhi kuch din 70 paar jaate hain. Staff sirf average dekh kar rakhoge to un dino line lagegi.
### Q8.4
```ml
import numpy as np
rng = np.random.default_rng(0)
j = np.sort(rng.integers(0, 365, (20_000, 23)), axis=1)
print(((np.diff(j, axis=1) == 0).any(axis=1)).mean().round(2))
```
Sort ke baad same janamdin paas aa jaate hain, isliye `diff` 0 aata hai. Jawab lagbhag aadha, jo logon ko chaunkata hai. Humne har din ki chance barabar maani.
### Q8.5
```ml
import numpy as np
rng = np.random.default_rng(5)
bill = rng.gamma(2, 150, 40).round()
med = [np.median(rng.choice(bill, 40, replace=False)) for _ in range(500)]
print(np.percentile(med, [2.5, 97.5]))
```
Har baar wahi 40 bill aaye, bas kram alag. Median hila hi nahi, range zero. Bootstrap ka poora kaam `replace=True` se hai.
### Q9.1
```ml
import numpy as np
rng = np.random.default_rng(0)
b, d = rng.integers(0, 20, (3, 4)), np.array([60, 260, 20, 110])
print(b @ d, (b * d).sum(axis=1))
```
### Q9.2
```ml
import numpy as np
print(np.linalg.solve([[3, 2], [1, 4]], [85, 95]))
```
Pen Rs 15, copy Rs 20. Jaanch: 45 + 40 = 85.
### Q9.3
`(3,4)@(4,)` se `(3,)`. `(4,)@(4,)` se ek number. `(3,4)@(3,4)` error: beech mein 4 aur 3. `(3,4)@(4,3)` se `(3, 3)`.
### Q9.4
```ml
import numpy as np
v = np.array([0.3, 0.2, 0.5])
assert np.isclose(v.sum(), 1)
m = np.array([[70, 80, 60], [90, 50, 85], [40, 95, 55]])
print(m @ v)
```
### Q9.5
```ml
import numpy as np
g, k = np.array([30, 32, 35, 38, 40]), np.array([50, 58, 75, 88, 99])
m, c = np.polyfit(g, k, 1)
print(f"har degree par {m:.1f} zyada | 36 par: {m * 36 + c:.0f}")
print(f"5 par: {m * 5 + c:.0f}")
```
5 degree par minus mein bikri! Line sirf 30 se 40 ke beech dekhi hai. Uske bahar bharosa mat karo.
### Q10.1
```ml
import numpy as np
b = np.array([40, 120, 75, 200])
print(b * np.where(b >= 100, 0.05, 0.02), "hazaar")
```
### Q10.2
```ml
import numpy as np
np.savez("bill.npz", naam=np.array(["doodh", "atta"]),
         daam=np.array([60, 260]), ginti=np.array([2, 1]))
with np.load("bill.npz") as f:
    print(f.files, (f["daam"] * f["ginti"]).sum())
```
### Q10.3
```ml
import numpy as np
shuru = np.array(["2026-01-31", "2026-03-01"], dtype="datetime64[D]")
khatam = shuru + np.timedelta64(30, "D")
aaj = np.datetime64("2026-03-05")
print(khatam, "| khatam?", khatam < aaj)
```
"30 din" aur "ek mahina" alag baatein hain. Business se poochh lo.
### Q10.4
```ml fail
import numpy as np
np.array([[1, 2], [3]])
```
Row ki lambai alag hai, tray nahi ban sakti. Ya to khaali jagah `nan` se bharo, ya list ki list rakho, ya lambi table banao: (bachcha, test, marks). Teesra tareeka Pandas mein sabse kaam ka hai.
### Q10.5
```ml
import numpy as np
import pandas as pd
df = pd.DataFrame({"daam": [60, 90, np.nan, 260]})
d = df["daam"].to_numpy()
df["z"] = ((d - np.nanmean(d)) / np.nanstd(d)).round(2)
print(df)
```
Khaali daam ka z bhi khaali raha, jo sahi hai.
### R2.1
`t / t.sum(axis=1, keepdims=True)`. Bina `keepdims` jod ka shape `(6,)` hoga, `(6, 3)` se nahi milega, error. Table `(3, 3)` hoti to error bhi nahi aata, bas galat jawab.
### R2.2
`sort` ne marks ka kram badla, naam wahin rahe. Rishta toot gaya. Upar se `sort` chhote se bade lagata hai. `naam[marks.argmax()]` likho.
### R2.3
```ml
import numpy as np
b = np.array([90, 500, 999, 1000])
print(np.array(["chhota", "beech", "bada"])
      [np.searchsorted([500, 1000], b, "right")])
```
### R2.4
Har baar seed se wahi number niklenge. 1000 simulation asal mein ek hai, aur jawab par jhootha bharosa ban jaayega. `rng` bahar ek baar banao, function ko do.
### R2.5
```ml
import numpy as np
rng = np.random.default_rng(0)
print((rng.binomial(20, 0.3, 100_000) >= 10).mean().round(3))
```
Average 6 hai, 10 kabhi-kabhar hi hoga.
### R2.6
`A @ B` se `(4, 5)`. `B @ A` error: 5 aur 4. `A * B` error: daayein se 3 aur 5.
### R2.7
```ml
import numpy as np
a, b = np.array([3, 1, 2]), np.array([1, 2, 3])
print(np.array_equal(np.sort(a), np.sort(b)))
```
`sort` dohraav bhi pakadta hai. `unique` lagate to do baar wali id chhup jaati.
### R2.8
(a) CSV, `savetxt`. (b) `npy`: chhoti, type bacha rehta hai. (c) `npz`.
### P2
```ml
import numpy as np

RUN   = np.array([0, 1, 2, 4, 6, 0])          # aakhri = out
OUT   = 5
TIGER = np.array([0.33, 0.38, 0.08, 0.11, 0.05, 0.05])
BAAZ  = np.array([0.36, 0.33, 0.07, 0.11, 0.07, 0.06])

def khelo(chance, n, rng):
    """n paari. Har row ek match, har column ek ball."""
    assert np.isclose(chance.sum(), 1), "chance ka jod 1 nahi"
    ball = rng.choice(6, size=(n, 120), p=chance)
    out = (ball == OUT).cumsum(axis=1)
    chalu = out < 10                      # 10va out hote hi khatam
    return (RUN[ball] * chalu).sum(axis=1), out[:, -1] >= 10

def haal(naam, s):
    a, b = np.percentile(s, [5, 95])
    print(f"{naam:<11}: average {s.mean():.0f}, "
          f"90% match {a:.0f} se {b:.0f} ke beech")

# test: out nahi, har ball 1 run
s, _ = khelo(np.array([0, 1, 0, 0, 0, 0]), 3, np.random.default_rng(0))
assert (s == 120).all()

N, rng = 20_000, np.random.default_rng(2026)
print("MAAN KAR CHALE: har ball alag, chance poore match mein same,")
print("extra run nahi, doosri team target dekh kar khel nahi badalti.\n")
t, t_all = khelo(TIGER, N, rng)
b, b_all = khelo(BAAZ, N, rng)
haal("Team Tiger", t); haal("Team Baaz", b)
print(f"Tiger jeeti: {(t > b).mean():.1%}  Baaz: {(b > t).mean():.1%}  "
      f"barabar: {(t == b).mean():.1%}")

print("\nScore ka histogram (Tiger)")
g, k = np.histogram(t, bins=np.arange(t.min() // 20 * 20,
                                      t.max() + 21, 20))
for a, n in zip(k, g):
    print(f"{a:>3}-{a + 19:<4}{'#' * int(n / N * 100)} {n / N:.0%}")
assert g.sum() == N                       # koi match chhoota nahi

naya = BAAZ + np.array([-0.02, 0, 0, 0, 0.02, 0])
b2, _ = khelo(naya, N, rng)
print(f"\nAgar Baaz 6 zyada maare: jeet {(b > t).mean():.1%} se "
      f"{(b2 > t).mean():.1%}")

print("\nExtra: andaza kitna hilta hai")
for n in (100, 1000, 20_000):
    print(f"{n:>6} match: Tiger {(t[:n] > b[:n]).mean():.1%}")
print(f"20 over poore khele: Tiger {(~t_all).mean():.0%}, "
      f"Baaz {(~b_all).mean():.0%}")
```
Dil yahan hai: `(n, 120)` ka array aur out ka `cumsum`. `RUN[ball]` ne ghatna ke number ko run mein badla. `chalu` mask ne 10va out hone ke baad ke run hata diye. 10vi ball khud out hai, uska run 0 hai, isliye `< 10` se koi run nahi chhoota.

Report bhejte waqt "Tiger ki jeet ki chance itni" ke saath maani hui baatein zaroor bhejo. Asli match mein doosri team target dekh kar khelti hai, isliye yeh number asli match ka bhavishya nahi hai.
