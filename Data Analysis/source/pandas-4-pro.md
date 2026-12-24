# Part 4: Pro

## 13. Graph seedhe Pandas se: ek nazar mein haal

### Kahani
Doctor pehle report ke 40 number nahi padhte. Woh ECG ki line dekhte hain, ek jhatke mein pata chal jaata hai ki dil theek chal raha hai ya nahi. Phir zaroorat ho to number dekhte hain. Data ke saath bhi pehle ek jaldi wala graph banao, sundar nahi, bas dekhne layak. Pandas se woh ek line mein ban jaata hai.

### Matlab kya hai
- **`df.plot()`** = Pandas ka graph. Andar Matplotlib chalti hai.
- **kind** = kaunsa graph: `line`, `bar`, `barh`, `hist`, `box`, `scatter`.
- **ax** = graph ka dabba. `plot` yahi wapas deta hai, isse title aur label lagate hain.
- **Quick look** = khud ke liye jaldi wala graph. Boss wala graph alag cheez hai.
- **Styler** (`df.style`) = table par rang, format, bar. Sirf dikhane ke liye, data nahi badalta.

| Sawaal | Graph |
|---|---|
| Samay ke saath kya hua? | `line` |
| Kaun bada, kaun chhota? | `barh` |
| Value kaise phaili hain? | `hist`, `box` |
| Do number ka rishta? | `scatter` |

### Code
**Line**: roz ki bikri bahut kaanpti hai, saath mein 7 din ka average:

```ml fig
import matplotlib.pyplot as plt
from chaipoint import bikri

roz = bikri().resample("D", on="tareekh")["rakam"].sum()
t = roz.to_frame("roz").assign(avg7=roz.rolling(7).mean())
ax = t.plot(figsize=(7, 3), color=["#c9d3e0", "#1f4e79"],
            title="Roz ki bikri aur 7 din ka average")
ax.set_xlabel(""); ax.set_ylabel("Rs"); ax.set_ylim(0)
plt.tight_layout()
```

**Barh**: kram mein, taaki aankh ko mehnat na ho:

```ml fig
import matplotlib.pyplot as plt
from chaipoint import bikri

g = bikri().groupby("cheez")["rakam"].sum().sort_values() / 1000
ax = g.plot.barh(figsize=(6, 2.8), color="#1f4e79",
                 title="Chai aur Lassi lagbhag barabar kamate hain")
ax.bar_label(ax.containers[0], fmt="%.1f", padding=3)
ax.set_xlabel("6 mahine ki bikri, hazaar Rs"); ax.set_ylabel("")
ax.margins(x=0.1)
plt.tight_layout()
```

**Hist aur box**: phailaav. **subplots** se do graph bagal mein:

```ml fig
import matplotlib.pyplot as plt
from chaipoint import bikri

d = bikri()
fig, (a, b) = plt.subplots(1, 2, figsize=(8, 3))
d["rakam"].plot.hist(bins=25, ax=a, color="#1f4e79", title="Bill ki rakam")
a.set_xlabel("Rs"); a.set_ylabel("kitne bill")
d.pivot(columns="dukaan", values="rakam").plot.box(ax=b,
                                                   title="Dukaan wise")
b.set_ylabel("Rs")
plt.tight_layout()
```

**Pivot se seedha graph**. Har column ek line:

```ml fig
import matplotlib.pyplot as plt
from chaipoint import bikri

d = bikri()
p = d.pivot_table(index=d["tareekh"].dt.to_period("M"), columns="dukaan",
                  values="rakam", aggfunc="sum") / 1000
ax = p.plot(marker="o", figsize=(7, 3), title="Mahine ki bikri, dukaan wise")
ax.set_xlabel(""); ax.set_ylabel("hazaar Rs"); ax.set_ylim(0)
ax.legend(title="", ncols=3)
plt.tight_layout()
print(p.round(1))
```

**Table par rang.** `style` ka natija HTML hai. Notebook mein seedha dikhta hai, yahan file mein likha:

```ml
from chaipoint import bikri

d = bikri()
p = d.pivot_table(index="cheez", columns="dukaan", values="rakam",
                  aggfunc="sum")
p["Kul"] = p.sum(axis=1)
s = (p.style
     .format("Rs {:,.0f}")
     .background_gradient(cmap="Blues", subset=["Bazaar", "College",
                                                "Station"], axis=None)
     .bar(subset=["Kul"], color="#f2b632")
     .set_caption("6 mahine ki bikri")
     .set_table_styles([{"selector": "th, td",
                         "props": "padding: 6px 10px; white-space: nowrap; "
                                  "font-family: Arial"}]))
open("index.html", "w").write(s.to_html())
print(type(s).__name__, "| asli table ka dtype wahi:", p["Kul"].dtype)
```

```shot 560
shot Browser mein table
```

### Line by line
- Roz ki line itni kaanpti hai ki kuch samajh nahi aata. 7 din ke average ne weekend ka utaar-chadhaav hata diya.
- `ax.set_ylim(0)`: axis 0 se. Bar mein yeh zaroori hai, kyunki aankh lambai dekhti hai. Line mein bhi achhi aadat hai, jab tak badlaav bahut chhota na ho.
- `barh` mein naam seedhe padhe jaate hain. `sort_values()` se sabse bada upar aata hai.
- Title mein nateeja likha: "Chai aur Lassi lagbhag barabar kamate hain". "Cheez wise bikri" se log ko khud sochna padta.
- Histogram mein zyada bill chhoti rakam ke hain aur ek patli poonchh 250 tak jaati hai. Isi wajah se mean median se bada tha (chapter 1).
- `d.pivot(columns="dukaan", values="rakam")` ne har dukaan ka alag column banaya. `box` ko yahi roop chahiye.
- `background_gradient(axis=None)` ne poori table ko ek paimane par rang diya. Default har column ka alag paimana leta hai.
- `Styler` `jinja2` library maangta hai: `pip install jinja2`.

### Galti mat karna
Ek graph mein 12 line daal dena, ya do bilkul alag paimane ek axis par. Bikri (hazaron mein) aur bill ki ginti (saikdon mein) ek saath daaloge to doosri line zameen par chipak jaayegi. Do chhote graph banao: `p.plot(subplots=True)`.

Aur pivot mein khaali mahina ho to line wahan toot jaati hai, ya dhyan na do to do mahine door ke point seedhe jud jaate hain. Pehle `resample` ya `reindex` se saare mahine lao.

Sundar, boss wale graph aur kahani sunana: Data Analyst guide ka chapter 25 se 28.

### Yaad rakho
Pehle khud ke liye ek line ka graph. Title mein nateeja, bar 0 se.

### Practice
Q13.1 Hafte ke din wise **average roz ki bikri** ka bar graph, Monday se Sunday kram mein.
Q13.2 Har grahak ke bill ki ginti aur kul kharch ka scatter. Kya rishta dikhta hai?
Q13.3 Payment ka mahine wise hissa (percent) stacked bar mein.
Q13.4 `style` se woh khaane laal karo jahan mahine ki bikri pichhle mahine se kam hai.
Q13.5 Tumhare dost ne 5 cheez ke hisse ka pie banaya. Kya bologe, aur kya banaoge?

## 14. Tez aur bada data: bori ek baar mein ya baar-baar

### Kahani
Godown se 100 bori chawal laana hai. Aman ek-ek bori scooter par laata hai, 100 chakkar. Riya ne tempo mangwaya: ek chakkar. Dadi ne poochha "poore 100 kyun la rahe ho? Aaj to bas 5 bori basmati chahiye." Teeno ne kuch sikhaya: ek saath uthao, sahi gaadi lo, aur **jo nahi chahiye use uthao hi mat**.

### Matlab kya hai
- **Vectorize** = row-row function ki jagah poore column par kaam.
- **Chunk** = file ko tukdon mein padhna.
- **Column pruning** = sirf zaroori column padhna.
- **Filter pushdown** = shart file padhte waqt hi lagana, baad mein nahi.
- **Parquet** = column wise file, jisme yeh dono mumkin hain.
- **pyarrow** = woh library jo Parquet padhti hai, aur `str` column ko andar se rakhti hai.
- **DuckDB** = tumhare laptop par chalne wala SQL engine, jo file par seedha query karta hai.
- **Polars** = Pandas jaisi doosri library: kai core par chalti hai, plan bana kar kaam karti hai.
- **Out of memory** = RAM khatam, program band.

Mota andaza, pakka niyam nahi. Pandas banane wale Wes McKinney ne 2017 mein likha tha: data se 5 se 10 guna RAM rakho. Naya Pandas text mein kam jagah leta hai, par yeh andaza surakshit hai:

| Data | Kya lo |
|---|---|
| RAM ka 1/5 tak | Pandas, aaram se |
| RAM ke aas-paas | kam column, category, Parquet |
| RAM se bada, ek laptop | DuckDB ya Polars, ya chunks |
| Company ka bahut bada data | warehouse (BigQuery, Snowflake), SQL se |

### Code
Kaam kitni baar chalta hai, gino:

```ml
import numpy as np
from chaipoint import bikri

d = bikri()
ginti = {"n": 0}

def slab(row):
    ginti["n"] += 1
    if row["rakam"] >= 150: return "bada"
    if row["rakam"] >= 50: return "beech"
    return "chhota"

a = d.apply(slab, axis=1)
b = np.select([d["rakam"] >= 150, d["rakam"] >= 50], ["bada", "beech"],
              "chhota")
print("apply:", ginti["n"], "baar function")
print("select: 2 shart + 1 select, poore column par")
print("jawab same:", (a == b).all())
```

**Memory** kam karne ka ek function, jo pehle jaanchta hai:

```ml
import pandas as pd
from chaipoint import bikri

def halka(d):
    n = d.copy()
    for c in n.columns:
        if pd.api.types.is_integer_dtype(n[c]):
            n[c] = pd.to_numeric(n[c], downcast="integer")
        elif n[c].dtype == "str" and n[c].nunique() < 0.1 * len(n):
            n[c] = n[c].astype("category")
    return n

d = pd.concat([bikri()] * 100, ignore_index=True)        # 1.2 lakh row
h = halka(d)
mb = [t.memory_usage(deep=True).sum() / 1e6 for t in (d, h)]
print(f"{mb[0]:.1f} MB -> {mb[1]:.1f} MB")
print(h.dtypes)
print("jod same:", d["rakam"].sum() == h["rakam"].sum())
```

**Parquet**: sirf do column, sirf ek dukaan:

```ml
import pandas as pd
from chaipoint import bikri

d = pd.concat([bikri()] * 50, ignore_index=True)
d.to_parquet("bikri.parquet", index=False)
t = pd.read_parquet("bikri.parquet", columns=["tareekh", "rakam"],
                    filters=[("dukaan", "==", "Bazaar")])
print("poori:", d.shape, "| mili:", t.shape)
print("jod:", t["rakam"].sum() == d.loc[d["dukaan"] == "Bazaar",
                                        "rakam"].sum())
```

**DuckDB** seedha file par, aur Pandas ki table par bhi. `pip install duckdb`:

```ml
import duckdb
import pandas as pd
from chaipoint import bikri

pd.concat([bikri()] * 50).to_parquet("bikri.parquet", index=False)
print(duckdb.sql("""
    SELECT dukaan, count(*) AS bill, avg(rakam)::DECIMAL(9, 1) AS ausat
    FROM 'bikri.parquet'
    WHERE cheez = 'Lassi'
    GROUP BY dukaan ORDER BY dukaan
""").df())

d = bikri()                                   # Python ki table, wahi SQL
print(duckdb.sql("SELECT count(DISTINCT grahak) AS log FROM d").df())
```

**Chunks** mein average. Yahan ek jaal hai:

```ml
import pandas as pd
from chaipoint import bikri

bikri().to_csv("b.csv", index=False)
jod, ginti, tukde_avg = 0, 0, []
for t in pd.read_csv("b.csv", chunksize=500, usecols=["rakam"]):
    jod += t["rakam"].sum(); ginti += len(t)
    tukde_avg.append(t["rakam"].mean())
print("sahi  :", round(jod / ginti, 3))
print("galat :", round(sum(tukde_avg) / len(tukde_avg), 3))
print("asli  :", round(bikri()["rakam"].mean(), 3))
```

**Polars** ka roop dekh lo. Yahan sirf dikhane ke liye hai, isliye output nahi hai:

```ml norun
import polars as pl

jawab = (
    pl.scan_parquet("bikri.parquet")          # abhi kuch padha nahi
    .filter(pl.col("cheez") == "Lassi")
    .group_by("dukaan")
    .agg(pl.len().alias("bill"), pl.col("rakam").mean().alias("ausat"))
    .sort("dukaan")
    .collect()                                # ab poora plan ek saath
)
```

### Line by line
- `apply` ne 1200 baar Python function chalaya. `select` ne poore column par 3 kaam kiye. Row 10 lakh ho to pehla 10 lakh baar chalega, doosra tab bhi 3 kaam.
- `halka` mein do niyam: int ko utna hi chhota karo jitna number maange, text ko category tabhi jab alag value 10% se kam hon. Aakhir mein jod milaya, taaki pata rahe kuch bigda nahi.
- Parquet se 8 ki jagah 2 column aaye aur sirf Bazaar ki row. CSV mein yeh mumkin nahi: ek column chahiye tab bhi har line padhni padti hai.
- DuckDB ke `FROM 'bikri.parquet'` mein koi database nahi, koi import nahi. `FROM d` mein usne Python ka variable dhoondh liya. Bada groupby SQL mein karo, chhota natija Pandas mein lao.
- Chunks ka average ka average galat aaya, kyunki aakhri tukda 200 row ka tha. Jod aur ginti alag rakho. Median aur `nunique` chunks mein aise nahi jodte, unke liye DuckDB lo.
- Polars mein `scan_parquet` plan hai, `collect` par kaam hota hai. Isliye woh khud sirf zaroori column aur row padhta hai.

### Galti mat karna
Naapne se pehle tez karna. 2 second ka script jo din mein ek baar chalta hai, use tez karne mein 2 din mat lagao. Kram yeh rakho: (1) sahi jawab, (2) kaunsa kadam dheema hai, naapo (`%timeit`, `%prun`), (3) usi ko theek karo.

Doosri galti: 5 GB ki CSV ko `read_csv` se khol kar "laptop kharab hai" bolna. CSV se bani table RAM mein file se badi bhi ho sakti hai. Pehle `nrows=1000` se dekho, column chuno, ek baar Parquet bana lo, phir usi par kaam karo.

### Yaad rakho
Kam column, kam row, sahi type, phir vectorize. Data RAM se bada ho to DuckDB.

### Practice
Q14.1 `d.apply(lambda r: r["rakam"] * 0.95 if r["payment"] == "Cash" else r["rakam"], axis=1)` ko bina `apply` likho, aur jawab milao.
Q14.2 `badi.csv` (10 baar `bikri()`) ko chunks se padh kar har `cheez` ka kul nikaalo, aur poori table se milao.
Q14.3 DuckDB se: har mahine ki bikri aur kitne alag grahak. Natija Pandas table mein.
Q14.4 `iterrows` wala loop: har row par pichhli row se farak nikaal raha hai. Kya likhoge?
Q14.5 Dost bolta hai "Pandas dheema hai, sab Polars mein likh dete hain". Tum kaunse 3 sawaal poochoge?

## 15. Saaf code aur test: recipe jo koi bhi bana sake

### Kahani
Dadi ki kheer sabko pasand hai. Recipe poochho to bolti hain "thoda doodh, andaze se cheeni, phir dekh lena". Koi aur bana hi nahi paata. Nani ki copy mein likha hai: "1 litre doodh, 100 g chawal, 20 minute, chakh kar jaancho". Notebook ka code Dadi ki recipe hai. Company ko Nani ki copy chahiye: kadam saaf, aur har kadam ke baad jaanch.

### Matlab kya hai
- **Method chaining** = ek kaam ke baad agla kaam, ek hi dor mein, beech ke naam ke bina.
- **pipe** = apne function ko chain mein lagana.
- **Pure function** = table le, **nayi** table de, bahar kuch na badle.
- **assert_frame_equal** = test ke liye: do table bilkul same hain?
- **Schema** = table ka vaada: kaunse column, kaunsa type, kaunsi had.
- **pandera** = schema likhne aur jaanchne ki library. `pip install pandera`.
- **Warning** = "abhi chal gaya, par dhyan do". **Error** = "ruk gaya".

### Code
Pehle woh code jo sab likhte hain. Paanch naam, kaunsa kab bana, yaad rakhna mushkil:

```ml norun
df2 = df[df["rakam"] > 0]
df2["mahina"] = df2["tareekh"].dt.month
df3 = df2.groupby(["mahina", "dukaan"])["rakam"].sum()
df4 = df3.reset_index()
df_final = df4.sort_values("rakam", ascending=False)
```

Wahi kaam ek **chain** mein. Upar se neeche recipe ki tarah padho:

```ml
import pandas as pd
from chaipoint import bikri

jawab = (
    bikri()
    .query("rakam > 0")
    .assign(mahina=pd.col("tareekh").dt.month)
    .groupby(["mahina", "dukaan"], as_index=False)
    .agg(kul=("rakam", "sum"))
    .sort_values("kul", ascending=False, ignore_index=True)
)
print(jawab.head(3))
```

Bade kaam ko **function** mein baanto, **pipe** se jodo:

```ml file=safai.py
"""Bill ki safai. Har function table leta hai, nayi table deta hai."""
import pandas as pd


def naam_saaf(d):
    return d.rename(columns=lambda c: c.strip().lower().replace(" ", "_"))


def rakam_number(d, column="rakam"):
    s = d[column].str.replace(r"(?i)rs\.?|,|\s", "", regex=True)
    return d.assign(**{column: pd.to_numeric(s, errors="coerce")})


def dohraav_hatao(d, key):
    return d.drop_duplicates(key, keep="last", ignore_index=True)


def gst_jodo(d, rate):
    return d.assign(gst=(d["rakam"] * rate / 100).round(2))
```

```ml
import pandas as pd
from safai import dohraav_hatao, gst_jodo, naam_saaf, rakam_number

kachcha = pd.DataFrame({" Bill": [1, 2, 2], "Rakam ": ["Rs 100", "1,200",
                                                       "1,250"]})
saaf = (kachcha
        .pipe(naam_saaf)
        .pipe(rakam_number)
        .pipe(dohraav_hatao, key="bill")
        .pipe(gst_jodo, rate=5))
print(saaf)
print("kachcha wahi raha:", kachcha.columns.tolist())
```

**Test**. Chhota input, haath se likha hua jawab:

```ml pytest
import pandas as pd
import pytest
from pandas.testing import assert_frame_equal
from safai import dohraav_hatao, rakam_number

def test_rakam_ke_roop():
    d = pd.DataFrame({"rakam": ["Rs 100", "1,200", "rs.50", "muft"]})
    chahiye = pd.DataFrame({"rakam": [100.0, 1200.0, 50.0, None]})
    assert_frame_equal(rakam_number(d), chahiye)

def test_aakhri_bacha():
    d = pd.DataFrame({"bill": [1, 1], "rs": [10, 20]})
    chahiye = pd.DataFrame({"bill": [1], "rs": [20]})
    assert_frame_equal(dohraav_hatao(d, "bill"), chahiye)

def test_khaali_table():
    d = pd.DataFrame({"bill": [], "rs": []})
    assert len(dohraav_hatao(d, "bill")) == 0

@pytest.mark.parametrize("text, number", [("Rs 5", 5), ("  7 ", 7)])
def test_ek_ek(text, number):
    d = rakam_number(pd.DataFrame({"rakam": [text]}))
    assert d["rakam"].item() == number
```

`assert_frame_equal` farak dhoond kar batata hai:

```ml
import pandas as pd
from pandas.testing import assert_frame_equal

a = pd.DataFrame({"rs": [10, 20]})
for b in (pd.DataFrame({"rs": [10, 25]}), pd.DataFrame({"rs": [10., 20.]})):
    try:
        assert_frame_equal(a, b)
    except AssertionError as e:
        print([l for l in str(e).split("\n") if l][1])
assert_frame_equal(a, pd.DataFrame({"rs": [10., 20.]}), check_dtype=False)
```

**pandera**: aane wale data ka darbaan.

```ml
import pandas as pd
import pandera.pandas as pa

vaada = pa.DataFrameSchema({
    "bill": pa.Column(int, unique=True),
    "rakam": pa.Column(float, pa.Check.in_range(1, 5000)),
    "payment": pa.Column(str, pa.Check.isin(["UPI", "Cash", "Card"])),
}, strict=True)

aaya = pd.DataFrame({"bill": [1, 2, 2], "rakam": [50.0, -10.0, 80.0],
                     "payment": ["UPI", "Cash", "upi"]})
try:
    vaada.validate(aaya, lazy=True)
except pa.errors.SchemaErrors as e:
    print(e.failure_cases[["column", "check", "failure_case", "index"]])
print("saaf row paas:", len(vaada.validate(aaya.iloc[[0]])))
```

### Line by line
- Chain mein koi beech ka naam nahi, isliye "yeh `df3` purana wala hai ya naya" wali galti nahi hoti. Atko to neeche ki lines comment karke chalao.
- Chain 8-10 kadam se lambi ho jaaye to function mein todo aur `pipe` lagao. `pipe(gst_jodo, rate=5)` = `gst_jodo(d, rate=5)`.
- Har function ne nayi table di. `kachcha` waisa hi raha, isliye cell dobara chalao to bhi wahi natija.
- Test mein jawab haath se likha, code se nahi nikaala. Warna code ki galti test mein bhi aa jaayegi.
- `assert_frame_equal` ne pehle mein batayi ki value alag hai, doosre mein ki type alag. `a.equals(b)` sirf True/False deta hai, kyun nahi batata.
- `lazy=True` ne saari galtiyan ek saath dikhayi: do baar wala bill, minus rakam, aur "upi". Bina `lazy` ke pehli par ruk jaata.
- `strict=True` = anjaan column aaya to bhi roko. Agle mahine file ka roop badla to pehle din pata chal jaayega.

### Galti mat karna
Warning ko band kar dena. `warnings.filterwarnings("ignore")` upar likh dena, taaki screen saaf dikhe. Chained assignment ki warning yahi bata rahi thi ki tumhara badlaav hua hi nahi.

Roz milne wale message:

| Message | Matlab | Theek karo |
|---|---|---|
| `KeyError: 'rakam'` | column nahi hai | `list(d)` dekho, space ya bada akshar |
| `ChainedAssignmentError` | badlaav copy par hua | ek `.loc[row, column]` |
| `truth value of a Series is ambiguous` | `and` ya `if series:` | `&`, bracket, `.any()` |
| `Can only use .str accessor` | column text nahi hai | `dtypes`, `astype("str")` |
| `Can only use .dt accessor` | tareekh text hai | `pd.to_datetime` |
| `Length of values (3) does not match length of index (4)` | list chhoti ya badi | lambai, ya index se jodo |
| `cannot reindex on an axis with duplicate labels` | index dohraya hua | `reset_index(drop=True)` |
| `Error tokenizing data` | kisi line mein zyada comma | `sep`, `on_bad_lines="warn"` |
| `Pandas4Warning` | agle version mein hatega | message mein naya naam likha hota hai |

### Yaad rakho
Chhote pure function, `pipe` se jodo, chhote test, aur darwaze par schema.

### Practice
Q15.1 Upar wale "paanch naam" jaise apne kisi purane code ko ek chain mein badlo.
Q15.2 Function `top_n(d, group, value, n)` likho aur uske do test: aam haal, aur jab group mein n se kam row hon.
Q15.3 Chaipoint ke `bikri()` ke liye pandera schema likho. `rakam == kitne * daam` ki jaanch bhi poori table par.
Q15.4 Yeh function mein kya galat hai: `def saaf(d): d["x"] = d["x"].fillna(0); return d`? Test se pakdo.
Q15.5 `log_karo(d, naam)` banao jo chain ke beech mein lage, row ki ginti print kare, aur table waisi hi aage de.

## 16. Interview: 30 sawaal

### Kahani
Cricket ke trial mein selector 3 ghante ka match nahi dikhwata. Woh 12 ball deta hai: ek yorker, ek bouncer, ek spin. Har ball kuch jaanchti hai. Pandas ke interview mein bhi wahi 10-12 tarah ke sawaal ghoom kar aate hain, bas kahani badalti hai: kabhi salary, kabhi order, kabhi login. Ball pehchan lo, shot khud nikal aayega.

### Matlab kya hai
- **Live coding** = screen share karke code. Chup mat raho, soch bol kar batao.
- **Edge case** = kinaare ka haal: khaali, barabari, ek hi row, dohraav.
- **Follow-up** = "ab data 100 guna hai to?" Asli jaanch yahi hai.

Har sawaal par char kadam:

1. Ek row ka matlab poochho, aur khaali ya dohraav hai kya.
2. Barabari ka niyam poochho.
3. Seedha hal likho, chhote data par jaancho.
4. Ek jaanch bolo: row ki ginti, jod.

### Code
Pehle 12 sawaal ek hi chhote data par:

```ml file=data.py
import pandas as pd

log = pd.DataFrame({
    "id": [1, 2, 3, 4, 5, 6, 7],
    "naam": ["Riya", "Aman", "Zoya", "Dev", "Isha", "Kabir", "Om"],
    "team": ["IT", "IT", "HR", "HR", "IT", "Sales", None],
    "tankhwah": [90, 70, 60, 60, 90, 50, 40],
    "manager": [None, 1, 1, 3, 1, 3, 6]})
order = pd.DataFrame({
    "log_id": [1, 1, 2, 5, 5, 5, 9],
    "din": pd.to_datetime(["2026-01-01", "2026-01-02", "2026-01-05",
                           "2026-01-01", "2026-01-02", "2026-01-03",
                           "2026-01-04"]),
    "rs": [100, 50, 80, 30, 60, 90, 20]})
```

**1.** Doosri sabse badi tankhwah. **2.** Har team mein sabse zyada kamane wale. **3.** Team ke average se zyada kamane wale. **4.** Manager se zyada tankhwah wale.

```ml
from data import log

print("1.", log["tankhwah"].drop_duplicates().nlargest(2).iloc[-1])

m = log.groupby("team")["tankhwah"].transform("max")
print("2.", log.loc[log["tankhwah"] == m, "naam"].tolist())

a = log.groupby("team")["tankhwah"].transform("mean")
print("3.", log.loc[log["tankhwah"] > a, "naam"].tolist())

j = log.merge(log[["id", "tankhwah"]], left_on="manager", right_on="id",
              suffixes=("", "_boss"))
print("4.", j.loc[j["tankhwah"] > j["tankhwah_boss"], "naam"].tolist())
```

**5.** Kisne kabhi order nahi kiya. **6.** Kaunse order kisi anjaan ke hain. **7.** Har insaan ka kul, 0 wale bhi. **8.** Jinhone 3 din lagataar order kiya.

```ml
import pandas as pd
from data import log, order

print("5.", log.loc[~log["id"].isin(order["log_id"]), "naam"].tolist())
print("6.", order.loc[~order["log_id"].isin(log["id"]), "log_id"].tolist())

k = order.groupby("log_id")["rs"].sum()
print("7.", log.set_index("naam")["id"].map(k).fillna(0).astype(int)
      .to_dict())

o = order.drop_duplicates(["log_id", "din"]).sort_values(["log_id", "din"])
no = o.groupby("log_id").cumcount()
o["tukda"] = o["din"] - pd.to_timedelta(no, unit="D")
s = o.groupby(["log_id", "tukda"]).size()
print("8.", s[s >= 3].index.get_level_values("log_id").tolist())
```

**9.** Har insaan ka aakhri order. **10.** Ab tak ka jod aur kul ka percent. **11.** Pichhle order se kitna badla. **12.** Do row jo poori same hain, unhe dhoondo aur hatao.

```ml
import pandas as pd
from data import order

o = order.sort_values(["log_id", "din"])
print("9.\n", o.groupby("log_id").tail(1).to_string(index=False))
g = o.groupby("log_id")["rs"]
o["ab_tak"] = g.cumsum()
o["percent"] = (o["ab_tak"] / g.transform("sum") * 100).round()
o["badla"] = g.diff()
print("10-11.\n", o.to_string(index=False))
do = pd.concat([order, order.head(1)])
print("12.", do.duplicated().sum(), "|", len(do.drop_duplicates()))
```

**13.** Comma wale text ki ginti. **14.** Chaudi table ko lambi. **15.** Har mahine naye grahak. **16.** Do list ka farak. **17.** Median har group mein bharo. **18.** Percent wali crosstab.

```ml
import pandas as pd

t = pd.Series(["chai,samosa", "chai", "lassi,chai"])
print("13.", t.str.split(",").explode().value_counts().to_dict())

w = pd.DataFrame({"naam": ["Riya"], "Jan": [5], "Feb": [7]})
print("14.", w.melt("naam", var_name="mahina").values.tolist())

b = pd.DataFrame({"g": [1, 2, 1, 3], "din": pd.to_datetime(
    ["2026-01-05", "2026-01-09", "2026-02-01", "2026-02-03"])})
pehla = b.groupby("g")["din"].min().dt.strftime("%Y-%m")
print("15.", pehla.value_counts().sort_index().to_dict())

a, c = pd.Index([1, 2, 3]), pd.Index([2, 3, 4])
print("16.", a.difference(c).tolist(), c.difference(a).tolist())

d = pd.DataFrame({"k": ["x", "x", "x", "y"], "v": [1, None, 3, 8]})
print("17.", d["v"].fillna(d.groupby("k")["v"].transform("median"))
      .tolist())
x = pd.DataFrame({"shehar": ["A", "A", "B"], "pay": ["UPI", "COD", "UPI"]})
print("18.\n", pd.crosstab(x["shehar"], x["pay"], normalize="index"))
```

### Line by line
**19. `loc` aur `iloc`?** Naam se, aakhri shaamil. Jagah se, aakhri nahi.

**20. `merge`, `join`, `concat`?** Column se bagal mein. Index se bagal mein. Neeche (ya bagal) chipkana.

**21. `apply`, `map`, `transform`?** `map` ek Series ki har value. `apply` row, column ya group par apna function. `transform` group ka jawab har row ke saamne.

**22. `size` aur `count`?** `size` sab row, `count` sirf bhari.

**23. `NaN`, `None`, `pd.NA`?** `NaN` float ka khaali. `None` Python ka, text column mein daalo to `NaN` dikhta hai. `pd.NA` naye type ka: tulna mein `<NA>` deta hai. Dhoondna teeno ko `isna()` se.

**24. Copy-on-Write kya hai?** Pandas 3 mein nikaali hui cheez copy jaisi hai. Badlaav sirf usi par. Chained assignment kabhi asli ko nahi badalta.

**25. Merge ke baad row kyun badhi?** Daayin table mein key dohrayi. `validate="many_to_one"`.

**26. `groupby` mein khaali key?** Default mein hat jaati hai. `dropna=False`.

**27. `category` kab?** Kam alag value, bahut row. Memory kam, apna kram bhi. Naam ya id par nahi.

**28. 10 GB ki CSV, 8 GB RAM?** `usecols`, `dtype`, `chunksize`, ya DuckDB se seedha file par. Phir Parquet mein rakho.

**29. `pivot` aur `pivot_table`?** `pivot` sirf ghumata hai, dohraav par error. `pivot_table` hisaab karta hai, default mean.

**30. `inplace=True` lagana chahiye?** Nahi. Chain tootti hai, aur `df["x"].fillna(0, inplace=True)` Pandas 3 mein kuch nahi karta. Natija naam mein rakho.

Code ke jawab par dhyan do:

- **1** mein `drop_duplicates` zaroori hai, warna do log 90 par ho to doosra bhi 90 aata.
- **2** mein barabari wale sab aaye (Riya aur Isha dono, Zoya aur Dev dono). `idxmax` sirf ek deta. Om ki team khaali thi, woh chhoot gaya. Interviewer ko yeh bolo.
- **4** mein jawab khaali list hai: koi apne manager se zyada nahi kamata. Isha barabar hai, zyada nahi.
- **8** ka jaadu: lagataar din mein se kram number ghatao to sabka natija **same** tareekh aata hai. Chapter 12 wala tukda, doosre raaste se.

### Galti mat karna
Turant type karne lagna. Sabse aam wajah jisse log girte hain woh Pandas nahi, sawaal na poochhna hai. "Top 3" mein barabari ka kya? "Active grahak" kaun? 20 second poochhne mein lagao.

Aur AI se seekha hua lamba one-liner mat likho jo tum khud samjha na sako. "Is line ko badlo" bolenge to phans jaoge.

### Yaad rakho
Sawaal pehchano: dher, jodna, window ya safai. Ek row ka matlab poochho, hal likho, jod milao.

### Practice
Q16.1 Login table: `user`, `din`. Har din ke **7 din mein active** alag user kitne? (Chhota data khud banao.)
Q16.2 Tankhwah mein har team ka top 1 aur bottom 1 ek hi table mein.
Q16.3 `aaye` aur `gaye` samay ki table se: kisi ek pal mein zyada se zyada kitne log dukaan mein the?
Q16.4 `bikri()` mein jinhone chai li par Lassi kabhi nahi li, aise grahak.
Q16.5 Upar ke sawaal 3 ko `transform` ke bina, `merge` se karo. Kaunsa behtar, kyun?

## Revision Test 4

R4.1 `d.apply(f, axis=1)` ki jagah pehle kaunsi 4 cheezein sochoge?
R4.2 50 column ki 3 GB CSV se sirf 4 column ka mahine wise jod chahiye, roz. Kya karoge?
R4.3 Is line mein do galti hain: `df[df.x > 1]["y"].fillna(0, inplace=True)`.
R4.4 Test likhna hai ki merge function row nahi badhata. 5 line mein.
R4.5 Boss: "is mahine average bill 65 se 71 ho gaya, badhiya!" Tum kaunse 3 number aur dekhoge?
R4.6 `assert_frame_equal` dtype ki wajah se fail hai, value same hain. `check_dtype=False` lagaoge ya nahi?
R4.7 Roz subah ek file aati hai. Ek din us mein `Rakam` ki jagah `Amount` aaya aur report 0 dikha gayi. Kaise bachte?
R4.8 Interview: "har shehar ke top 3 grahak, 1 crore row". Pandas ka hal aur phir bade data ka hal bolo.

## Project 4 (Final): Kiraya aur kharcha report

**Goal:** Dadi ke makaan mein 8 kamre hain. Kachchi files (kiraya CSV, kharcha Excel, kirayedar JSON) se har mahine ki report banao: kitna aaya, kitna baaki, kitna kharch, kitna bacha. Aakhir mein ek format ki hui Excel file jo Dadi seedha khol sake.

**Kaise dikhega:**

```text
SAFAI LOG
...
MAHINE KA HAAL
mahina   banta  aaya  baaki  kharcha  bacha
2026-01  ...
BAAKI WALE: ...
sab jaanch paas
Dadi-ki-report.xlsx: Saar, Baaki, Kharcha, Data
```

**Niyam:**

- Kachchi files is code se banao (`kachcha.py` naam se rakho, phir `from kachcha import banao`). Files ko haath se badalna mana hai:

```python lib=kachcha.py
"""Dadi ke makaan ki kachchi files. Sab nakli."""
import json
from pathlib import Path
import numpy as np
import pandas as pd

MAHINE = ["2026-01", "2026-02", "2026-03", "2026-04"]

def banao(folder="kachcha", seed=17):
    r, f = np.random.default_rng(seed), Path(folder)
    f.mkdir(exist_ok=True)
    naam = ["Riya Sharma", "Aman Verma", "Zoya Khan", "Dev Patel",
            "Isha Nair", "Kabir Das", "Meera Joshi", "Om Singh"]
    kiraya = [6000, 5500, 7000, 5500, 6500, 5000, 7500, 6000]
    log = [{"kamra": 101 + i, "kirayedar": {"naam": n, "kiraya": k},
            "se": "2026-03-01" if i == 7 else "2025-06-01"}
           for i, (n, k) in enumerate(zip(naam, kiraya))]
    (f / "kirayedar.json").write_text(json.dumps(log))

    rows = []
    for m in MAHINE:
        for i, (n, k) in enumerate(zip(naam, kiraya)):
            if i == 7 and m < "2026-03": continue       # Om baad mein aaya
            if r.random() < .1: continue                # diya hi nahi
            din = pd.Timestamp(m + "-01") + pd.Timedelta(
                days=int(r.integers(0, 20)))
            de = k if r.random() > .15 else k // 2      # aadha diya
            rows.append({
                "Tareekh ": din.strftime(r.choice(["%d/%m/%Y",
                                                   "%Y-%m-%d"])),
                "Kamra": f"Room {101 + i}" if r.random() < .3 else 101 + i,
                "Rakam": r.choice([f"Rs {de:,}", str(de), f"{de}/-"]),
                "Tareeka": r.choice(["UPI", "upi ", "Cash", None])})
    d = pd.DataFrame(rows)
    d = pd.concat([d, d.iloc[[2, 11]]])                 # do baar likha
    d.to_csv(f / "kiraya.csv", index=False)

    with pd.ExcelWriter(f / "kharcha.xlsx", engine="openpyxl") as w:
        for m in MAHINE:
            t = pd.DataFrame({
                "kya": ["Bijli", "Paani", "Safai", "Marammat"],
                "rs": [int(r.integers(2500, 4500)), 800, 1500,
                       int(r.choice([0, 1200, 9000]))]})
            t.to_excel(w, sheet_name=m, index=False, startrow=2)
            w.sheets[m]["A1"] = f"Dadi Niwas, {m}"
    return f
```

- Kaam pure function mein, `pipe` se jude hue. Notebook nahi, ek `report.py`.
- Har merge mein `validate`. Kachche paise ka jod aur report ka jod milna chahiye.
- Om March mein aaya. Uska January baaki mat dikhana!
- Kam se kam 3 test (`assert_frame_equal` ya `assert`), aur saaf table par pandera schema.

**Steps:**

1. Kholo: CSV sab text mein, JSON `json_normalize`, Excel ki sab sheet `concat`.
2. Safai: naam, dohraav, tareekh do format, `Room 101` se 101, rakam number, tareeka.
3. Schema se jaancho. Galat ho to ruk jao.
4. "Kaun sa mahina, kis se kitna banta hai" ki poori table: kirayedar x mahina (`how="cross"`), sirf `se` ke baad wale.
5. Mile hue paise jodo, baaki nikaalo, kharcha jodo, bacha nikaalo.
6. Excel: 4 sheet, Rs format, moti header, column chaude, baaki wale laal, ek chart.
7. Excel ko wapas padh kar jod milao.

**Extra challenge:** Ek aur sheet "Aadat": har kirayedar aam taur par mahine ki kis tareekh ko deta hai, aur kitni baar aadha diya. Aur socho: `python report.py` ko har mahine ki 25 tareekh ko apne aap kaise chalaoge?

## Aage kya?

Tumne poora Pandas dekh liya: file kholna, safai, jodna, ginna, window, graph, test aur ek asli report. Naukri mein roz yahi hota hai.

- **Agla kadam: Data Analyst guide.** Wahan yeh hunar Excel, SQL, statistics, dashboard, Power BI aur interview ke saath judta hai. Riya Mart naam ki badi nakli dukaan par poora project bhi hai.
- **Apna data lo.** UPI ka statement, screen time, cricket ka score, ghar ka kharcha. Apne sawaal ka jawab dhoondne se jo seekhte ho woh rehta hai. Bank ka data internet par ya AI ko mat do.
- **Roz ek chhota sawaal:** chapter 16 ke 30 mein se ek, bina dekhe.
- **SQL saath mein seekho.** groupby = GROUP BY, merge = JOIN, window = OVER. Soch ek hi hai. Databases book kaam aayegi.
- **Atko to** pandas.pydata.org ki "User Guide" padho. Purana jawab mile to pehle dekho ki woh Pandas ke kis version ka hai.
- **ML ki taraf jaana ho** to ML book. Uske chapter 16 se saaf data ka asli istemaal shuru hota hai.
