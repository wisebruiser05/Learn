# Part 3: Auzaar

## 11. NumPy: ande ki tray

### Kahani
Aman ek-ek anda jeb mein rakh kar laata tha. 30 ande, 30 chakkar. Dukaandaar ne tray di: 5 row, 6 column. Ab ek hi baar mein sab uth gaye. Python ki list jeb hai, NumPy ka array tray hai. Sab ande ek jaise, line se, ek saath uthne wale.

### Matlab kya hai
- **NumPy** = Python mein number ki badi table par tez kaam karne ki library. Pandas aur scikit-learn isi ke upar bane hain.
- **Array** (`ndarray`) = ek hi type ke number, ek saath rakhe hue.
- **Shape** = kitni row, kitne column. `(5, 6)`.
- **dtype** = number ka type: `int64`, `float64`, `float32`, `bool`.
- **Axis** = kis disha mein kaam ho. `axis=0` = rows ko daba do, har **column** ka ek jawab. `axis=1` = columns ko daba do, har **row** ka ek jawab.
- **Mask** = True/False ka array, jisse chhaant sakte ho.
- **Vectorization** = loop likhne ki jagah poore array par ek saath kaam. Loop andar C mein chalta hai, isliye tez.
- **Random generator** = `np.random.default_rng(seed)`. Same seed, same number.
- **Reshape** = wahi number, nayi tray.
- **View** aur **copy** = view matlab usi tray ki khidki (badla to asli badla). Copy matlab nayi tray.

### Code
```ml
import numpy as np

# 3 bachche, 4 test ke number
n = np.array([[70, 80, 90, 60],
              [40, 55, 35, 50],
              [88, 92, 95, 99]])
print("shape", n.shape, "| dtype", n.dtype, "| kul", n.size)
print("Riya ka doosra test:", n[0, 1])
print("teesra test, sabka :", n[:, 2])
print("har bachche ka average (axis=1):", n.mean(axis=1))
print("har test ka average    (axis=0):", n.mean(axis=0).round(1))
print("har bachche ka sabse achha test:", n.argmax(axis=1))
```

**Mask** se chhaanto, badlo, gino. Aur `nan` (khaali number) ka dhyan:

```ml
import numpy as np

taap = np.array([31.0, 45.5, np.nan, 29.0, -99.0, 38.2])
theek = (taap > -50) & ~np.isnan(taap)       # &, |, ~ aur bracket
print("mask :", theek)
print("saaf :", taap[theek])
print("garam din:", (taap[theek] > 35).sum())

taap = np.where(taap == -99, np.nan, taap)   # -99 matlab "nahi naapa"
print("mean:", taap.mean(), "| nanmean:", np.nanmean(taap).round(2))
print("bade se chhota:", np.argsort(-taap[theek]))
```

**Vectorization** kitna farak laata hai, khud naapo:

```ml
import time
import numpy as np

rng = np.random.default_rng(0)
daam, ginti = rng.uniform(1, 100, 1_000_000), rng.integers(1, 9, 1_000_000)

t = time.perf_counter()
a = 0.0
for d, g in zip(daam, ginti):
    a += d * g
loop = time.perf_counter() - t

t = time.perf_counter()
b = (daam * ginti).sum()
vec = time.perf_counter() - t

print("jawab same:", np.isclose(a, b))
print("10 guna se zyada tez:", loop > 10 * vec)
```

**Reshape, view aur copy:**

```ml
import numpy as np

a = np.arange(12)
tray = a.reshape(3, 4)
print(tray)
print("-1 = khud ginno:", a.reshape(2, -1).shape, a.reshape(-1, 1).shape)

khidki = tray[0]              # slice = view
khidki[0] = 100
print("asli bhi badla:", a[0])

nayi = tray[tray > 5]         # mask = copy
nayi[:] = 0
print("asli nahi badla:", tray[2])

alag = tray[1].copy()         # shak ho to copy
alag[0] = -1
print("safe:", tray[1])
```

**Random aur dtype** ke do jaal:

```ml
import numpy as np

r1, r2 = np.random.default_rng(42), np.random.default_rng(42)
print("same seed:", r1.integers(0, 100, 5), r2.integers(0, 100, 5))
print("phento   :", r1.permutation(5), "| chuno:",
      r1.choice(["aam", "kela", "seb"], 2, replace=False))

print("0.1 + 0.2 == 0.3:", 0.1 + 0.2 == 0.3,
      "| isclose:", np.isclose(0.1 + 0.2, 0.3))
x = np.array([120, 100], dtype=np.int8)      # int8: -128 se 127
print("int8 jod:", x + x)
for t in (np.float64, np.float32, np.int8):
    print(f"{t.__name__:<8} 10 lakh number = "
          f"{np.zeros(1_000_000, t).nbytes / 1e6:.0f} MB")
```

### Line by line
- `axis` yaad rakhne ka tareeka: shape `(3, 4)` mein `axis=1` lagaya to 4 gayab, bache 3 jawab. Jo axis likho wahi gayab.
- Mask jodne ke liye `and` nahi, `&` likhte hain, aur har shart bracket mein.
- `-99` jaise jaadui number asli data mein bahut milte hain. Inhe pehle `nan` banao. Phir `mean` bhi `nan` ho jaata hai, jo achha hai: chup-chaap galat jawab se behtar hai ki shor mache. `nanmean` jaan-boojh kar likho.
- `argsort` number nahi, unki **jagah** deta hai. Isi se "top 5" nikalta hai.
- Vectorized wala jawab wahi, par bahut tez. Niyam: loop ke andar `array[i]` likh rahe ho to ruk kar socho ki poore array par ho sakta hai kya.
- `reshape(-1, 1)` bahut kaam aayega: scikit-learn ko `X` hamesha 2D chahiye, chahe ek hi feature ho.
- Slice view hota hai, mask copy. `khidki` badli to `a` bhi badal gaya. Kisi function ko array de kar hairan mat hona ki asli badal gaya.
- `int8` mein 120 + 120 = -16 aaya: dabba bhar gaya aur ghoom gaya, koi error nahi. Chhota dtype memory bachata hai (8 MB vs 1 MB), par pehle dekho ki number us mein aate hain.

### Galti mat karna
Purana code `np.random.seed(0)` aur `np.random.rand()` likhta hai. Yeh poore program ka ek hi common generator hai: kisi doosri library ne ek number le liya to tumhare saare number badal gaye. Apna `rng = np.random.default_rng(0)` banao aur function ko argument mein do.

### Yaad rakho
Shape dekho, axis socho, mask se chhaanto, loop se bacho. Jo axis likha wahi gayab.

### Practice
Q11.1 7 din x 3 dukaan ki bikri (random, 100 se 500) banao. Har dukaan ka kul, har din ka kul, aur sabse achha din nikaalo.
Q11.2 Bina loop ke 1 se 100 tak ke woh number lo jo 3 ya 5 se bant jaate hain. Unka jod?
Q11.3 `X` (100, 3) random banao. Har column ko `(x - mean) / std` karo aur dikhao ki mean 0, std 1 hai.
Q11.4 `a = np.arange(6); b = a[2:5]; b[0] = 99`. Ab `a` kya hai? Aur `b = a[[2, 3, 4]]` likhte to?
Q11.5 10 points (2D) ke beech saari doori ki (10, 10) table bina loop ke banao. (Ishara: broadcasting.)

## 12. Pandas 1: haaziri register kholo

### Kahani
Teacher ka register: har row ek bachcha, har column ek baat. Naam, class, fees, janamdin. NumPy ki tray mein sirf ek type ke number aate the. Register mein naam bhi hai, tareekh bhi, aur kuch khaane khaali bhi. **Pandas** computer ka register hai.

### Matlab kya hai
- **DataFrame** = poori table. **Series** = uska ek column.
- **Index** = har row ka naam (roll number). Pandas do table jodte waqt index se milata hai.
- **`read_csv`** = file se table. Bahut saari setting yahin sahi kar lo to aage aaram.
- **`loc`** = naam se dhoondo. **`iloc`** = jagah (0, 1, 2) se dhoondo.
- **Filter** = shart wali rows. `df[df.fees > 500]`.
- **dtype** = column ka type. Pandas 3 mein text ka type `str` hai (purane mein `object` dikhta tha), tareekh ka `datetime64`.
- **`category`** = kam alag value wala text. Andar chhote number ban kar rehta hai, memory bachti hai.
- **Copy-on-Write** (Pandas 3 mein hamesha chalu) = ek table se nikaali cheez hamesha copy jaisi hoti hai. Use badla to asli nahi badlega.

### Code
Pehle ek CSV file banate hain, jaisi asli duniya mein milti hai, thodi gandi:

```text file=bachche.csv
roll,naam,pin,class,fees,janam
1,Riya,011045,5A,1200,2015-03-10
2,Aman,400001,5B,NA,2014-11-02
3,Chhotu,011045,5A,900,2015-07-21
4,Sana,560001,5B,1500,2015-01-30
5,Kabir,011032,5A,nahi diya,2014-12-15
```

```ml
import pandas as pd

d = pd.read_csv("bachche.csv")
print(d.dtypes)
print("pin dekho:", d.pin.tolist()[:2])
```

Do gadbad ho gayi: PIN ka shuru wala 0 ud gaya, aur fees text ban gayi. Sahi tareeka:

```ml
import pandas as pd

d = pd.read_csv("bachche.csv", dtype={"pin": "str", "class": "category"},
                na_values=["nahi diya"], parse_dates=["janam"])
print(d.dtypes)
print(d.head(3))
print("\nkhaali fees:", d.fees.isna().sum())
print(d.fees.describe().round(1).to_string())
```

**Dhoondna aur chhaantna:**

```ml
import pandas as pd

d = pd.read_csv("bachche.csv", dtype={"pin": "str"}, index_col="roll",
                na_values=["nahi diya"], parse_dates=["janam"])
print(d.loc[3, "naam"], "|", d.iloc[0, 0])       # naam se | jagah se
print(d.loc[2:4, ["naam", "fees"]])              # loc mein 4 bhi shaamil
print(d[(d["class"] == "5A") & (d.fees > 1000)].naam.tolist())
print(d[d.pin.str.startswith("011")].naam.tolist())
print(d.query("fees < 1300").sort_values("fees").naam.tolist())
print(d["class"].value_counts().to_dict())
```

**Naye column.** Loop nahi, poora column ek saath:

```ml
import pandas as pd

d = pd.read_csv("bachche.csv", na_values=["nahi diya"],
                parse_dates=["janam"])
naya = d.assign(
    chhoot=pd.col("fees") * 0.1,
    saal=pd.col("janam").dt.year,
    bada=lambda t: t.fees > 1000,            # purana tareeka, yeh bhi theek
)
naya["fees"] = naya.fees.fillna(0)
naya.loc[naya.naam == "Aman", "fees"] = 1000        # sahi tareeka
print(naya[["naam", "fees", "chhoot", "saal", "bada"]])
```

**Copy-on-Write** aur **memory:**

```ml
import numpy as np
import pandas as pd

d = pd.DataFrame({"naam": ["Riya", "Aman"], "fees": [1200, 900]})
sasta = d[d.fees < 1000]
sasta["fees"] = 0
print("asli wahi raha:", d.fees.tolist())
d["fees"][0] = 5                       # chained: do kadam, asar nahi hota
print("chained ke baad:", d.fees.tolist())
d.loc[0, "fees"] = 5                   # ek kadam
print("loc ke baad    :", d.fees.tolist())

rng = np.random.default_rng(0)
b = pd.DataFrame({
    "sheher": rng.choice(["Delhi", "Mumbai", "Bengaluru"], 200_000),
    "ginti": rng.integers(0, 100, 200_000)})
chhota = b.astype({"sheher": "category", "ginti": "int8"})
for naam, t in [("pehle", b), ("baad mein", chhota)]:
    print(f"{naam:<10}{t.memory_usage(deep=True).sum() / 1e6:.1f} MB")
```

File RAM se badi ho to tukdon mein padho. Sirf zaroori column mangao:

```ml
import pandas as pd

kul = 0
for tukda in pd.read_csv("bachche.csv", usecols=["fees"], chunksize=2,
                         na_values=["nahi diya"]):
    kul += tukda.fees.sum()
    print("tukda", len(tukda), "row, ab tak", kul)
```

### Line by line
- `011045` ek number lagta hai par hai text. PIN, phone, Aadhaar, account number: inka jod-ghatana nahi hota, isliye hamesha `str`. 
- Ek shabd "nahi diya" ne poora fees column text bana diya. `read_csv` ke turant baad `d.dtypes` dekhna aadat bana lo.
- `NA` ko Pandas khud khaali samajhta hai. Apne shabd `na_values` mein do.
- `loc[2:4]` mein 4 shaamil hai, kyunki yeh naam hain. `iloc[2:4]` mein 4 shaamil nahi, Python list ki tarah.
- `d["class"]` likha, `d.class` nahi: `class` Python ka apna shabd hai. Naam mein space ho tab bhi bracket.
- `pd.col("fees")` Pandas 3 mein naya hai. Matlab "jis table par laga rahe ho uska fees". Purane code mein `lambda` milega.
- Fees khaali thi to `chhoot` bhi `NaN`. `fees > 1000` khaali par `False` deta hai, jo dhokha hai: "bada nahi" aur "pata nahi" alag baatein hain.
- `d["fees"][0] = 5` se asli nahi badla. Pandas 3 yahan `ChainedAssignmentError` naam ki warning bhi deta hai (yahan nahi dikhayi). Hamesha ek hi `.loc[row, column] = value`.
- `category` aur `int8` se memory kai guna kam. Par category tabhi jab alag value kam hon: naam ya email ko category mat banao.

### Galti mat karna
Do table ko seedha jod dena jinka index alag hai. `a + b` mein Pandas row ki jagah nahi, index milata hai. Filter ke baad index mein chhed ho jaate hain, aur naya column jodte hi `NaN` aa jaate hain. `NaN` achanak dikhein to index dekho, zaroorat ho to `.reset_index(drop=True)`.

### Yaad rakho
Padhte hi `head`, `dtypes`, `isna().sum()`. Badalna ho to ek `.loc` mein.

### Practice
Q12.1 `bachche.csv` se 5A ke bachchon ka naam aur janam mahina nikaalo.
Q12.2 `a = pd.Series([1, 2, 3], index=[0, 1, 2])`, `b = pd.Series([10, 20, 30], index=[1, 2, 3])`. `a + b` kya dega, aur kyun?
Q12.3 1 lakh rows ka DataFrame banao: `status` (3 value), `umar` (0-100), `daam` (float). Memory aadhi se kam karo.
Q12.4 Function `pehli_nazar(d)` likho jo har column ka dtype, khaali percent aur alag value ki ginti de.
Q12.5 `fees` mein "1,200", "Rs 900", "khaali" likha aaya. Ise number banao; jo na bane woh `NaN`.

## 13. Pandas 2: mele ke stall ka hisaab

### Kahani
Mele mein 3 stall the. Shaam ko sabki parchiyan ek dabbe mein aa gayi: kisne, kis stall par, kya, kitne ka. Riya ne pehle parchiyan stall ke hisaab se alag ki, phir har dher ka jod nikaala, phir ek kaagaz par teeno jod likhe. Alag karo, hisaab karo, jodo. Pandas ka **groupby** yahi teen kadam hai.

### Matlab kya hai
- **`groupby`** = dher banao. **`agg`** = har dher ka number (jod, average, ginti).
- **`transform`** = dher ka number nikaal kar har row ke saamne wapas likh do. Feature banane mein bahut kaam ka.
- **`merge`** = do table ko common column se jodo. SQL ka JOIN.

| `how` | Kaun bachta hai |
|---|---|
| `inner` | jo dono mein hai |
| `left` | baayin table ke sab |
| `outer` | dono ke sab |

- **`pivot_table`** = lambi table ko chaudi banao (row x column).
- **`melt`** = chaudi ko wapas lambi.
- **`dt`** = tareekh ke hisse. **`resample`** = tareekh se dher (din se hafta, mahina).
- **`rolling`** = pichhle kuch din ki khidki, jo aage khisakti hai.
- **Method chaining** = ek kaam ke baad agla kaam, ek hi dor mein, bina beech ke naam ke.
- **Polars** = Pandas jaisi doosri library, bade data par tez. Neeche dekho.

### Code
```ml file=mela.py
import pandas as pd

bikri = pd.DataFrame({
    "tareekh": pd.to_datetime(["2026-01-03", "2026-01-03", "2026-01-04",
                               "2026-01-10", "2026-02-01", "2026-02-02"]),
    "stall": ["chaat", "jhoola", "chaat", "chaat", "jhoola", "kulfi"],
    "grahak": [1, 2, 1, 3, 9, 2],
    "rupaye": [60, 50, 80, 40, 50, 30],
})
grahak = pd.DataFrame({
    "grahak": [1, 2, 3, 4],
    "sheher": ["Delhi", "Agra", "Delhi", "Pune"],
})
```

```ml
from mela import bikri

g = bikri.groupby("stall").agg(
    parchi=("rupaye", "size"),
    kul=("rupaye", "sum"),
    ausat=("rupaye", "mean"),
    alag_grahak=("grahak", "nunique"),
)
print(g)

bikri["stall_ka_kul"] = bikri.groupby("stall").rupaye.transform("sum")
bikri["hissa"] = (bikri.rupaye / bikri.stall_ka_kul).round(2)
print(bikri[["stall", "rupaye", "stall_ka_kul", "hissa"]])
```

**Merge** sabse zyada galti isi mein hoti hai. `indicator` aur `validate` lagao:

```ml
import pandas as pd
from mela import bikri, grahak

j = bikri.merge(grahak, on="grahak", how="left", indicator=True,
                validate="many_to_one")
print(j[["grahak", "rupaye", "sheher", "_merge"]])
print("pehle", len(bikri), "row, baad mein", len(j))

# grahak table mein galti se Riya (1) do baar aa gayi
do_baar = pd.concat([grahak, grahak.head(1)])
galat = bikri.merge(do_baar, on="grahak", how="left")
print("dohraav ke baad:", len(galat), "row, kul Rs", galat.rupaye.sum(),
      "| asli Rs", bikri.rupaye.sum())
try:
    bikri.merge(do_baar, on="grahak", validate="many_to_one")
except pd.errors.MergeError as e:
    print("validate ne roka:", str(e)[:58])
```

**Pivot, melt, dates:**

```ml
from mela import bikri

b = bikri.assign(mahina=bikri.tareekh.dt.strftime("%Y-%m"))
chaudi = b.pivot_table(index="mahina", columns="stall", values="rupaye",
                       aggfunc="sum", fill_value=0)
print(chaudi)
lambi = chaudi.reset_index().melt(id_vars="mahina", value_name="rupaye")
print(lambi.head(3))

print("\nhafte ka din:", bikri.tareekh.dt.day_name().tolist()[:3])
print(bikri.resample("ME", on="tareekh").rupaye.sum())
```

**Rolling**, aur ek poori **chain**:

```ml
import pandas as pd
from mela import bikri, grahak

roz = (bikri.set_index("tareekh").rupaye
       .resample("D").sum()             # jis din bikri nahi, 0
       .loc["2026-01-03":"2026-01-08"])
print(pd.DataFrame({"roz": roz, "3 din": roz.rolling(3).mean().round(1),
                    "kal tak": roz.shift(1).rolling(3).mean().round(1)}))

top = (
    bikri
    .merge(grahak, on="grahak", how="left")
    .assign(sheher=lambda t: t.sheher.fillna("pata nahi"))
    .groupby("sheher", as_index=False)
    .agg(kul=("rupaye", "sum"))
    .sort_values("kul", ascending=False)
)
print(top.to_string(index=False))
```

Data RAM mein tight ho jaaye to **Polars** dekho. Yahan sirf dikhane ke liye, output nahi chalaya:

```ml norun
import polars as pl

jawab = (
    pl.scan_csv("bikri.csv")            # lazy: abhi padha nahi
    .filter(pl.col("rupaye") > 0)
    .group_by("stall")
    .agg(pl.col("rupaye").sum())
    .collect()                          # ab poora plan ek saath chala
)
```

### Line by line
- `agg(naya_naam=("column", "kaam"))` se saaf naam wale column milte hain. `size` rows ginta hai, `count` sirf bhari hui, `nunique` alag-alag.
- `agg` se 6 rows ki 3 bani, `transform` se 6 ki 6 rahi. "Is order ka apne stall mein hissa" jaise feature `transform` se bante hain.
- `left` merge mein grahak 9 ka sheher `NaN` aaya aur `_merge` ne `left_only` bola. Yeh asli duniya mein roz hota hai: bikri mein aisa grahak jo master table mein nahi. `inner` lagaate to uske Rs 50 chup-chaap gayab ho jaate.
- Grahak table mein ek row do baar thi, to Riya ki 2 parchi 4 ban gayi aur kul paisa badh gaya. Code mein koi error nahi aata. `validate="many_to_one"` ne pakad liya.
- `ME` = mahine ka aakhri din (month end). Purane code ka `"M"` Pandas 3 mein error deta hai.
- `rolling(3)` pehle do din `NaN` deta hai, kyunki 3 din poore nahi hue. `shift(1)` ek din peeche khiskata hai: "kal tak ka average". Andaza lagana ho to yahi wala chahiye, kyunki aaj ki bikri aaj subah pata nahi hoti.
- Chain ko upar se neeche recipe ki tarah padho. Beech mein atko to neeche ki lines hata kar chalao.
- Polars mein `scan_csv` plan banata hai aur `collect` par chalata hai, isliye sirf zaroori column padhta hai. Chhote data par Pandas kaafi hai. Bahut bada data ho to pehle SQL database mein hi jod-ghatana kar lo.

### Galti mat karna
Merge ke baad row ginti na dekhna. Har merge ke baad do cheez jaancho: `len` pehle jitni hai? Aur jod (rupaye) wahi hai? Bahut si galat reports yahin se nikalti hain. Aur `groupby` mein jis row ki key `NaN` ho woh default mein **gayab** ho jaati hai. Dikhani ho to `dropna=False`.

### Yaad rakho
Alag karo, hisaab karo, jodo. Har merge mein `validate`, aur baad mein `len`.

### Practice
Q13.1 `bikri` mein har grahak ka kul kharch, parchi ki ginti aur aakhri tareekh nikaalo.
Q13.2 `inner`, `left`, `outer` teeno se `bikri` aur `grahak` jodo. Har ek mein kitni row, aur kyun?
Q13.3 Har stall ki sabse badi parchi wali poori row nikaalo.
Q13.4 30 din ki random bikri banao. 7 din ka rolling average, aur "pichhle hafte isi din" wala column jodo.
Q13.5 Har mahine mein kitne **naye** grahak aaye (jinki pehli parchi us mahine ki hai)?

## 14. Graph banao: Dadi ka sugar chart

### Kahani
Dadi ki sugar ki 60 reading ek copy mein likhi thi. Doctor ne number dekhe aur kuch samajh nahi aaya. Riya ne ek line graph bana diya. Doctor turant bola: "har ravivar ko upar jaata hai, us din mithai khaati ho kya?" Dadi hans padi. Number wahi the, tasveer ne kahani bata di.

### Matlab kya hai
Pehle sawaal, phir graph:

| Sawaal | Graph |
|---|---|
| Samay ke saath kya hua? | **line** |
| Kaun bada, kaun chhota? | **bar** |
| Do number ka rishta? | **scatter** |
| Ek number kaisa phaila hai? | **hist** (histogram) |
| Kai group ka phailaav? | **box** |
| Table mein garam-thanda kahan? | **heatmap** |

- **Matplotlib** = Python ki sabse purani graph library. `fig` = kaagaz, `ax` = kaagaz par ek dabba.
- **Seaborn** = Matplotlib ke upar bani, statistics wale graph ek line mein.
- **Box plot** padhna: dabbe ki beech wali line median, dabba = 25 se 75 percentile, moonchh (whisker) = us se 1.5 IQR tak ka data, bahar ke gole = door ke points.

### Code
Chhe graph ek saath (data banaya hua hai):

```ml fig
import matplotlib.pyplot as plt
import numpy as np

rng = np.random.default_rng(0)
din = np.arange(60)
sugar = 120 + 30 * (din % 7 == 6) + rng.normal(0, 6, 60)
chalna = rng.uniform(0, 60, 60)
wajan = 80 - 0.15 * chalna + rng.normal(0, 2, 60)

fig, axs = plt.subplots(2, 3, figsize=(10, 6))
a, b, c, d, e, f = axs.flat
a.plot(din, sugar, marker=".", lw=1)
a.set(title="line: Dadi ki sugar", xlabel="din", ylabel="mg/dL")
b.bar(["chaat", "jhoola", "kulfi"], [180, 100, 30])
b.set(title="bar: stall ki bikri", ylabel="Rs")
c.scatter(chalna, wajan, s=14, alpha=0.7)
c.set(title="scatter: chalna aur wajan", xlabel="minute", ylabel="kg")
d.hist(sugar, bins=15, edgecolor="white")
d.set(title="hist: sugar", xlabel="mg/dL", ylabel="kitne din")
e.boxplot([sugar[din % 7 != 6], sugar[din % 7 == 6]],
          tick_labels=["baaki din", "ravivar"])
e.set(title="box: ravivar alag hai")
t = rng.poisson(5, (4, 7)) + np.array([0, 0, 0, 0, 2, 6, 8])
im = f.imshow(t, cmap="Blues", aspect="auto")
f.set_xticks(range(7), list("SMBGSSR"))
f.set_yticks(range(4), ["subah", "dopahar", "shaam", "raat"])
f.set_title("heatmap: grahak"); fig.colorbar(im, ax=f)
fig.tight_layout()
```

**Jhooth bolne wala graph.** Dono mein data bilkul same hai:

```ml fig
import matplotlib.pyplot as plt

naam, daam = ["hamara", "unka"], [96, 94]
fig, (a, b) = plt.subplots(1, 2, figsize=(7, 3))
a.bar(naam, daam); a.set_ylim(93, 96.5)
a.set_title("dhokha: axis 93 se shuru")
b.bar(naam, daam); b.set_ylim(0, 115); b.bar_label(b.containers[0])
b.set_title("imaandaar: axis 0 se")
fig.tight_layout()
```

**Report mein lagane layak graph.** Title mein **baat**, sirf naam nahi:

```ml fig
import matplotlib.pyplot as plt
import numpy as np

rng = np.random.default_rng(3)
din = np.arange(60)
order = 200 + 40 * (din >= 35) + rng.normal(0, 15, 60)

fig, ax = plt.subplots(figsize=(7, 3.2))
ax.plot(din, order, color="lightgray", lw=1.5)
hafta = np.convolve(order, np.ones(7) / 7, mode="valid")
ax.plot(din[6:], hafta, color="tab:blue", lw=2.5)
ax.axvline(35, color="tab:red", ls="--")
ax.annotate("naya app", (35, 175), xytext=(5, 0),
            textcoords="offset points", color="tab:red")
ax.set_title("Naye app ke baad roz ke order badhe", loc="left")
ax.set(xlabel="din", ylabel="order"); ax.set_ylim(0)
ax.spines[["top", "right"]].set_visible(False)
fig.savefig("order.png", dpi=150, bbox_inches="tight")
print("pehle", order[:35].mean().round(), "| baad", order[35:].mean().round())
```

Seaborn mein wahi cheezein chhoti ho jaati hain (yahan chalaya nahi, isliye tasveer nahi):

```ml norun
import seaborn as sns

sns.histplot(data=d, x="sugar", hue="ravivar")
sns.boxplot(data=d, x="din", y="sugar")
sns.heatmap(d.corr(numeric_only=True), annot=True, center=0)
```

### Line by line
- Hamesha `fig, ax = plt.subplots()` se shuru karo aur `ax.` par kaam karo. `plt.plot` wala chhota tareeka do graph hote hi uljha deta hai.
- Line graph mein har 7 din par nok dikhti hai. Wahi baat box plot mein: ravivar ka dabba upar hai. Histogram mein do pahaad dikhte hain. Teen graph, ek hi kahani.
- Scatter mein neeche jaata hua badal: jo zyada chala uska wajan kam. (Chapter 9 yaad karo: yeh wajah sabit nahi karta.)
- `alpha=0.7` se ek doosre par chadhe point dikhte hain. Point lakhon hon to `hexbin` ya sample lo.
- Dhokhe wale graph mein `hamara` teen guna lagta hai, asal mein farak 2 ka hai. **Bar** ka axis hamesha 0 se. Line graph mein 0 zaroori nahi, par axis saaf likha ho.
- Aakhri graph mein roz ka shor halka gray, 7 din ka average mota neela. Neeli line app aane ke baad ek hafta lagakar upar jaati hai, kyunki usme pichhle din bhi mile hue hain.
- `savefig` file banata hai. Script mein `plt.show()` ki jagah yahi use karo, aur loop mein graph banao to baad mein `plt.close(fig)`, warna memory bharti jaayegi.

### Galti mat karna
Pie chart mein 9 tukde, do alag y-axis, 3D bar, laal-hara ek saath. Pie mein aankh kona theek se nahi naap paati, bar lagao. Do y-axis se koi bhi do line "saath chalti" dikha sakte ho. Laal aur hara kai logon ko ek jaisa dikhta hai, to neela-narangi lo, aur rang ke saath naam bhi likho.

### Yaad rakho
Pehle sawaal, phir graph. Title mein nateeja likho, bar ka axis 0 se.

### Practice
Q14.1 Kaunsa graph: (a) 12 mahine ki bikri, (b) 5 sheher mein order, (c) umar ka phailaav, (d) ghar ka size aur daam, (e) 4 teachers ki class ke number.
Q14.2 `load_wine` ke `alcohol` ka histogram, teeno kism ke liye ek hi graph mein, alag rang se.
Q14.3 `load_wine` ke pehle 6 features ki correlation ka heatmap banao, har khaane mein number ke saath.
Q14.4 Ek jhootha graph banao (data sahi, dikhawa galat) aur uske paas uska imaandaar roop.
Q14.5 Dost ne 1 lakh points ka scatter banaya, sirf neela dhabba dikh raha hai. Do ilaaj code mein dikhao.

## 15. Notebook se project tak: Dadi ki recipe

### Kahani
Dadi ka achaar lajawab hai. Par poocho kaise banta hai to bolti hain "andaaz se". Dadi ek mahine ke liye gaon gayi, aur kisi se waisa achaar nahi bana. Phir Riya ne sab likh liya: kitna namak, kitni dhoop, kaunsa dabba. Ab koi bhi bana sakta hai. Notebook "andaaz se" hai. Project likhi hui recipe hai.

### Matlab kya hai
- **Jupyter notebook** (`.ipynb`) = code, output aur notes ek hi page par, tukdon (**cells**) mein. Dekhne-samajhne ke liye shaandaar.
- **Kernel** = woh Python jo peeche chal raha hai aur sab variable yaad rakhta hai.
- **Hidden state** = cell mita di, par uska variable kernel mein abhi bhi hai. Sabse badi musibat.
- **Reproducibility** = wahi code, wahi data, wahi nateeja. Aaj, agle saal, kisi aur ke laptop par.
- **Virtual env** = har project ka apna alag Python dabba, apne version ke saath.
- **Config** = setting ek file mein, code mein bikhri hui nahi.
- **Seed** = random ko pakka karne wala number.

| Kaam | Kahan |
|---|---|
| Data dekhna, graph, ek idea aazmana | notebook |
| Jo dobara chalega: safai, features, training | `.py` file mein function |
| Setting | `config.toml` |
| Sach mein kaam ke nateeje | script se, notebook se nahi |

### Code
Notebook chalane ke liye (yahan output nahi dikhaya):

```sh norun
python -m venv .venv
source .venv/bin/activate
pip install jupyterlab pandas scikit-learn
pip freeze > requirements.lock.txt
jupyter lab
# poori notebook upar se neeche, saaf kernel mein:
jupyter nbconvert --to notebook --execute 01_eda.ipynb --output saaf.ipynb
```

**Hidden state** kaise kaat-ta hai. Yahan cells ko nakli tareeke se chalate hain:

```ml
cells = {
    1: "daam = [100, 200, 300]",
    2: "daam = [d * 1.18 for d in daam]     # GST",
    3: "print('kul:', round(sum(daam)))",
}
def chalao(kram):
    kernel = {}                       # naya kernel, kuch yaad nahi
    for k in kram:
        exec(cells[k], kernel)

print("upar se neeche:"); chalao([1, 2, 3])
print("cell 2 galti se do baar:"); chalao([1, 2, 2, 3])
try:
    chalao([3])
except NameError as e:
    print("sirf cell 3, naye kernel mein:", e)
```

Ab wahi kaam ek chhote project mein. Dhaancha:

```text
roti-andaza/
  README.md            kaise chalayein, kya milta hai
  config.toml          setting
  requirements.lock.txt
  data/raw/            asli data, kabhi haath mat lagao
  data/processed/      code ne banaya, mitao to dobara ban jaaye
  notebooks/           01_eda.ipynb ... sirf dekhne ke liye
  src/                 asli code
  tests/
  models/  reports/    code ne banaya
```

```toml file=config.toml
seed = 42

[data]
din = 200

[model]
kism = "ridge"
alpha = 1.0
test_hissa = 0.25
```

```ml file=src/data.py
import numpy as np
import pandas as pd

def banao(din: int, seed: int) -> pd.DataFrame:
    """Roti ki bikri. Data banaya hua hai."""
    rng = np.random.default_rng(seed)
    d = pd.DataFrame({"din": np.arange(din)})
    d["ravivar"] = (d.din % 7 == 6).astype(int)
    d["taap"] = rng.uniform(15, 40, din)
    d["bikri"] = 60 + 40 * d.ravivar + d.taap + rng.normal(0, 5, din)
    return d

def baanto(d: pd.DataFrame, test_hissa: float):
    """Samay se baanto: purana seekhne ko, naya jaanchne ko."""
    if not 0 < test_hissa < 1:
        raise ValueError(f"test_hissa 0 aur 1 ke beech ho: {test_hissa}")
    kaat = round(len(d) * (1 - test_hissa))
    return d.iloc[:kaat], d.iloc[kaat:]
```

```ml file=src/train.py
import json
import tomllib
from pathlib import Path

from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Lasso, Ridge
from sklearn.metrics import mean_absolute_error

from src.data import baanto, banao

COLS = ["ravivar", "taap"]
MODELS = {"ridge": Ridge, "lasso": Lasso}

def main(config="config.toml") -> dict:
    c = tomllib.loads(Path(config).read_text())
    purana, naya = baanto(banao(c["data"]["din"], c["seed"]),
                          c["model"]["test_hissa"])
    kism = c["model"]["kism"]
    nateeja = {}
    for naam, m in {"bewakoof": DummyRegressor(),
                    kism: MODELS[kism](alpha=c["model"]["alpha"])}.items():
        m.fit(purana[COLS], purana.bikri)
        galti = mean_absolute_error(naya.bikri, m.predict(naya[COLS]))
        nateeja[naam] = round(float(galti), 2)
    Path("reports").mkdir(exist_ok=True)
    Path("reports/nateeja.json").write_text(
        json.dumps({"config": c, "galti": nateeja}, indent=2))
    return nateeja

if __name__ == "__main__":
    print(main())
```

Do baar chalao, dono baar same aana chahiye. Phir test:

```ml
from pathlib import Path
from src.train import main

pehla, doosra = main(), main()
print("nateeja:", pehla)
print("dobara same:", pehla == doosra)
print("file bani:", Path("reports/nateeja.json").exists())
```

```ml pytest
import pytest
from src.data import baanto, banao

def test_same_seed_same_data():
    assert banao(50, 1).equals(banao(50, 1))
    assert not banao(50, 1).equals(banao(50, 2))

def test_test_wale_din_baad_ke_hain():
    purana, naya = baanto(banao(100, 0), 0.25)
    assert len(naya) == 25 and purana.din.max() < naya.din.min()

def test_galat_hissa_rukta_hai():
    with pytest.raises(ValueError):
        baanto(banao(10, 0), 1.5)
```

### Line by line
- Cell 2 do baar chala to GST do baar lag gaya. Notebook dekhne mein bilkul theek lagegi. Ilaaj: **Restart Kernel and Run All** karke hi kisi ko bhejo, aur cell mein `daam = ... daam ...` ki jagah naya naam rakho.
- `banao` aur `baanto` function hain, isliye unka test likh paaye. Cell ka test nahi likh sakte.
- Setting `config.toml` mein hai. Alpha badalna ho to code nahi chhedna. Aur `nateeja.json` mein config bhi saath save hai: 3 mahine baad bhi pata hoga ki yeh number kaise aaya. Chapter 69 mein MLflow yahi bade roop mein karega.
- Same config, same seed, same nateeja. PyTorch mein iske alag seed hain (Chapter 61), aur alag machine par aakhri decimal thode hil sakte hain.
- `requirements.lock.txt` mein theek version likhe hain. "Mere laptop par chalta hai" ki aadhi bimari yahin khatam. `uv` jaise tool yeh kaam tez karte hain.

`.gitignore` mein `data/`, `models/`, `.venv/` aur `.env` daalo. Data aur password Git mein nahi jaate.

### Galti mat karna
"Pehle sab notebook mein likh lete hain, baad mein saaf karenge." 40 cells ke baad woh baad mein kabhi nahi aata. Niyam: jo code **doosri baar** copy karo, usi din use `src/` mein function banao aur notebook mein import karo. Aur raw data ko kabhi haath se mat badlo. Excel mein ek khaana theek kiya to kisi ko pata nahi chalega. Badlaav hamesha code se.

### Yaad rakho
Notebook = rough copy. Function + config + seed + version = recipe jo koi bhi bana le.

### Practice
Q15.1 Yeh notebook mein kyun khatarnaak hai: `df = df.drop(columns=["x"])` wali cell ko do baar chalana? Theek kaise karoge?
Q15.2 Is code ko function, config aur seed ke saath likho: `X = np.random.rand(100); print(X[:70].mean(), X[70:].mean())`
Q15.3 Apne project ke liye README ki 6 zaroori lines likho.
Q15.4 `hash_nikalo(path)` function banao jo data file ka SHA-256 ke pehle 12 akshar de. Iska reproducibility mein kya kaam?
Q15.5 Kaunsi cheez Git mein jaayegi: `src/`, `data/raw/` (2 GB), `config.toml`, `.env`, `.venv/`, `tests/`, `requirements.lock.txt`, `models/model.joblib`?

## Revision Test 3

R3.1 `a` ki shape (6, 4) hai. `a.sum(axis=0)`, `a[a > 0]`, `a[:, 1]`, `a.reshape(-1, 2)` ki shape batao.
R3.2 `df[df.x > 1]["y"] = 0` se kuch nahi badla. Kyun? Sahi line likho.
R3.3 Merge ke baad kul bikri 10 lakh se 13 lakh ho gayi. Kya hua hoga, aur kaise pakdoge?
R3.4 `agg` aur `transform` ka farak ek example se.
R3.5 Function `top_n(d, group, value, n)` likho jo har group ki top `n` rows de.
R3.6 Boss ko do bar ka graph mila, axis 90 se shuru. Kya bologe?
R3.7 Notebook tumhare paas chalti hai, dost ke paas `NameError`. Do sabse aam kaaran?

## Project 3: Dukaan ki Bikri ka Vishleshan

**Goal:** Teen table (orders, items, customers) jod kar ek report banao jo dukaan ke malik ke 5 sawaalon ka jawab de, ek graph ke saath. Data banaya hua hai, aur jaan-boojh kar thoda ganda hai.

**Kaise dikhega:**

```text
jaanch: orders ..., dohraye ..., bina grahak ...
1. Mahine ki bikri: Jan ... Feb ...
2. Top 3 cheezein: ...
3. Sheher: ...
4. Kitne grahak dobara aaye: ...%
5. Sabse vyast din: ...
```

**Niyam:**

- Yeh data maker use karo:

```ml norun
import numpy as np
import pandas as pd

def data_banao(seed=11, n=3000):
    rng = np.random.default_rng(seed)
    cust = pd.DataFrame({
        "cust": np.arange(400),
        "sheher": rng.choice(["Delhi", "delhi ", "Pune", "Agra"], 400)})
    orders = pd.DataFrame({
        "order": np.arange(n),
        "cust": rng.integers(0, 410, n),          # 400+ master mein nahi
        "din": pd.Timestamp("2026-01-01")
        + pd.to_timedelta(rng.integers(0, 120, n), unit="D")})
    orders = pd.concat([orders, orders.sample(40, random_state=1)])
    items = pd.DataFrame({
        "order": np.repeat(np.arange(n), 2),
        "cheez": rng.choice(["chai", "biscuit", "sabun", "chawal"], 2 * n,
                            p=[0.4, 0.3, 0.2, 0.1]),
        "ginti": rng.integers(1, 5, 2 * n)})
    daam = {"chai": 120, "biscuit": 30, "sabun": 45, "chawal": 400}
    items["rupaye"] = items.cheez.map(daam) * items.ginti
    return orders, items, cust
```

- Pehle dohraye hue order hatao. Sheher ke naam saaf karo.
- Har merge mein `validate` ho, aur jodne ke baad kul rupaye items table ke jod ke barabar ho (`assert`).
- Jin grahakon ka sheher nahi mila unhe "pata nahi" mein dikhao, phenko mat.
- Kaam functions mein baanto: `saaf`, `jodo`, `report`, `graph`.

**Steps:**

1. `saaf`: `drop_duplicates`, sheher par `strip` aur `title`.
2. `jodo`: items + orders + customers, `how="left"`.
3. Paanch sawaal, har ek ek chain mein.
4. Hafte ki bikri ka line graph, title mein nateeja.

**Extra challenge:** Cohort table banao: jis mahine grahak pehli baar aaya, uske 1, 2, 3 mahine baad kitne percent wapas aaye.
