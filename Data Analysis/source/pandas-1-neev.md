## Is book ko kaise padhein

Yeh **Data Analysis** folder ki doosri book hai. Pehle **Python book** aur **NumPy book** padh lo. NumPy se `shape`, `axis`, mask aur `nan` aana chahiye. Is book ke baad **Data Analyst** guide hai, jahan Excel, SQL, graph, dashboard aur interview aata hai.

Analyst ka zyada samay graph banane mein nahi, data kholne, saaf karne aur jodne mein jaata hai. Woh poora kaam Pandas ka hai. Isliye yeh book chhoti nahi hai, aur safai par poora ek part hai.

**Har chapter ka tareeka wahi hai:** kahani, matlab, code, line by line, galti, practice.

**Hints:** har sawaal ke neeche hint hai. Pehle khud socho, phir hint, solution sabse aakhir mein.

**ML book padhi hai?** Uske chapter 12 aur 13 mein Pandas ka chhota roop tha. Yahan hum analyst ki tarah har auzaar ko poora kholenge.

**Install karo:**

```sh norun
python -m venv venv
source venv/bin/activate
pip install pandas openpyxl pyarrow matplotlib
```

`openpyxl` Excel ke liye, `pyarrow` Parquet file ke liye, `matplotlib` graph ke liye. Aage do-teen chapter mein ek-ek aur library aayegi, wahin bataya jaayega.

**Zaroori baat: yeh Pandas 3 hai.** Internet par zyada tar tutorial Pandas 1 ya 2 ke hain. Woh code yahan kabhi error dega, kabhi chup-chaap alag kaam karega. Teen bade farak:

| Baat | Purana | Pandas 3 |
|---|---|---|
| Text ka type | `object` | `str` |
| `df["a"][0] = 5` | kabhi chalta tha | kabhi nahi chalta (Copy-on-Write) |
| `df.append`, `fillna(method=...)`, `applymap` | the | hata diye gaye |

Version dekhne ke liye: `python -c "import pandas; print(pandas.__version__)"`.

## Chai Point: is book ki dukaan

Chhote example ka data wahin code mein milega. Bade example ke liye ek nakli dukaan hai: **Chai Point**, 3 dukaan, 6 mahine ke bill. Yeh file ek baar bana lo, `chaipoint.py` naam se, aur apne code ke folder mein rakho:

```python lib=chaipoint.py
"""Chai Point: nakli dukaan ka data. Seed pakka hai, har baar same."""
import numpy as np
import pandas as pd

DAAM = {"Chai": 15, "Samosa": 20, "Lassi": 50, "Vada Pav": 30,
        "Biscuit": 10}


def bikri(n=1200, seed=4):
    """Ek row = ek bill ki ek cheez."""
    r = np.random.default_rng(seed)
    din = pd.date_range("2026-01-01", "2026-06-30")
    vazan = 1 + 0.6 * (din.day_of_week >= 5)          # weekend mein bheed
    d = pd.DataFrame({
        "tareekh": np.sort(r.choice(din, n, p=vazan / vazan.sum())),
        "dukaan": r.choice(["Station", "College", "Bazaar"], n,
                           p=[.5, .3, .2]),
        "cheez": r.choice(list(DAAM), n, p=[.4, .25, .1, .15, .1]),
        "grahak": r.integers(1, 81, n),
        "kitne": r.integers(1, 6, n),
        "payment": r.choice(["UPI", "Cash", "Card"], n, p=[.6, .3, .1])})
    d.insert(0, "bill", np.arange(1001, 1001 + n))
    d["rakam"] = d["kitne"] * d["cheez"].map(DAAM)
    return d


def dukaanein():
    """Ek row = ek dukaan. Airport abhi khuli hai, bikri nahi hui."""
    return pd.DataFrame({
        "dukaan": ["Station", "College", "Bazaar", "Airport"],
        "manager": ["Riya", "Aman", "Zoya", "Dev"],
        "kiraya": [18000, 12000, 9000, 40000]})
```

Seed pakka hai, isliye tumhare computer par bhi wahi number aane chahiye jo book mein hain.

## Study Plan: tick lagate jao

{{TICKS}}

# Part 1: Pehli mulaqat

## 1. Series aur DataFrame: haaziri ka register

### Kahani
Teacher ke register mein upar likha hai: roll number, naam, class, fees. Har bachcha ek row, har baat ek column. Roll number se teacher seedha us bachche tak pahunch jaati hai, use "teesri line wala" nahi bolna padta. NumPy ki tray mein sirf number the aur koi naam nahi. **Pandas** wahi tray hai, jis par ab har row aur har column ka naam likha hai.

### Matlab kya hai
- **DataFrame** = poori table. Log chhote mein `df` likhte hain.
- **Series** = ek column. Values + unke naam.
- **Index** = row ke naam. Kuch na do to 0, 1, 2.
- **Columns** = column ke naam.
- **dtype** = column ka type. Har column ka apna alag.
- **shape** = (rows, columns). **size** = kul khaane.

| dtype | Kya | Kahan milega |
|---|---|---|
| `int64`, `float64` | number | daam, ginti |
| `str` | text | naam, shehar |
| `datetime64[us]` | tareekh | bill ka din |
| `bool` | haan / na | paas hua? |
| `category` | kam alag value wala text | payment |
| `object` | mila-jula, khatre ki ghanti | gande column |

### Code
Dictionary se table: har key ek column.

```ml
import pandas as pd

df = pd.DataFrame({
    "naam": ["Riya", "Aman", "Zoya", "Dev"],
    "class": ["5A", "5B", "5A", "5B"],
    "fees": [1200, 900, 1500, 1100],
    "haaziri": [92.5, 74.0, 88.0, 61.5]})
print(df)
print("shape:", df.shape, "| size:", df.size)
print(df.dtypes)
```

List of dictionary se bhi banti hai. API se data aksar aise hi aata hai. Aur **Series**:

```ml
import pandas as pd

rows = [{"naam": "Riya", "fees": 1200},
        {"naam": "Aman", "fees": 900, "chhoot": 50}]
print(pd.DataFrame(rows))                  # jo nahi tha, NaN

fees = pd.Series([1200, 900, 1500], index=["Riya", "Aman", "Zoya"],
                 name="fees")
print(fees)
print("Zoya:", fees["Zoya"], "| sabse zyada kisne:", fees.idxmax())
print("naam:", fees.index.tolist())
```

Nayi table mili to **pehle 5 kaam**. Chai Point par karte hain:

```ml
from chaipoint import bikri

d = bikri()
print(d.head(3))
print(d.sample(2, random_state=1))
print("kitni row, column:", d.shape)
```

```ml
from chaipoint import bikri

d = bikri()
d.info()
```

```ml
from chaipoint import bikri

d = bikri()
print(d[["kitne", "rakam"]].describe().round(1))
print(d.describe(include="str"))
print(d["payment"].value_counts())
print(d["payment"].value_counts(normalize=True).round(2).to_dict())
```

**Index milata hai.** Yeh Pandas ki sabse khaas aadat hai:

```ml
import pandas as pd

jan = pd.Series({"Riya": 100, "Aman": 200})
feb = pd.Series({"Aman": 50, "Riya": 10, "Zoya": 70})
print(jan + feb)                           # naam se jude, jagah se nahi
print(jan.add(feb, fill_value=0))
```

### Line by line
- `df["fees"]` se ek Series milti hai, `df[["fees"]]` se ek column wali DataFrame. Do bracket ka farak chhota dikhta hai, par natija alag type ka hai.
- `head` sirf shuru dikhata hai. Gandagi aksar beech mein hoti hai, isliye `sample` bhi dekho.
- `info` ek hi jagah teen sawaal ka jawab hai: kitni row, har column mein kitni **bhari** hui, aur type kya hai. "Non-Null Count" 1200 se kam ho to wahan khaali khaane hain.
- `describe` ka `50%` hi median hai. `rakam` ka mean 65.1 aur median 50: kuch bade bill average ko upar kheench rahe hain.
- `describe(include="str")` text ke liye: `unique` kitne alag, `top` sabse zyada kaunsa, `freq` kitni baar.
- `value_counts` analyst ka sabse zyada chalne wala function hai. `normalize=True` se hissa milta hai.
- `jan + feb` mein Aman ka 200 aur 50 juda, jabki jagah alag thi. Zoya jan mein nahi thi, isliye `NaN`. `add(..., fill_value=0)` ne khaali ko 0 maana.

### Galti mat karna
Column ko `df.class` ya `df.count` se bulana. `class` Python ka apna shabd hai, aur `count` DataFrame ka apna function. `df.rakam` padhne mein chal jaata hai, par naya column `df.naya = 5` se **nahi** banta. Hamesha `df["naam"]` likho.

Doosri galti: number wala column `str` ya `object` dikhe aur tum aage badh jao. `"100" + "200"` ka jod `"100200"` hota hai. `dtypes` padhna aadat banao.

### Yaad rakho
Nayi table? `shape`, `head`, `info`, `describe`, `value_counts`. Phir hi kuch aur.

### Practice
Q1.1 5 doston ka DataFrame banao: naam, umar, shehar. Shape, dtypes aur sabse badi umar wale ka naam dikhao.
Q1.2 `bikri()` mein kitne alag grahak hain, aur sabse zyada baar kaun aaya?
Q1.3 `df["fees"]` aur `df[["fees"]]` ka type aur shape print karo.
Q1.4 `a = pd.Series([1, 2, 3])` aur `b = pd.Series([10, 20, 30], index=[2, 1, 0])`. `a + b` kya dega? Jagah se jodna ho to?
Q1.5 `pehli_nazar(df)` function likho jo har column ka dtype, khaali ki ginti aur alag value ki ginti ek table mein de.

## 2. Files padho aur likho: daak ka dabba

### Kahani
Daakghar mein roz chitthiyan aati hain: koi lifafe mein, koi parcel mein, koi postcard. Daakiya sabko khol kar ek hi register mein likhta hai. Par agar pin code galat padh liya, to chitthi galat shehar chali jaayegi. Analyst ke paas bhi data CSV, Excel, JSON aur database se aata hai. Kholte waqt ki chhoti galti aage ke har number mein chalti hai.

### Matlab kya hai
- **CSV** = saada text, har row ek line, beech mein comma. Type yaad nahi rakhta.
- **sep** = beech ka nishaan. Kabhi `;`, kabhi tab, kabhi `|`.
- **encoding** = akshar bytes mein kaise likhe. Aam taur par `utf-8`. Excel se nikli purani file mein kabhi `cp1252`.
- **na_values** = kaunse shabd ko khaali maanna hai.
- **usecols** = sirf yeh column padho. **chunksize** = tukdon mein padho.
- **Parquet** = column ke hisaab se rakhi, dabi hui file. Type yaad rakhti hai.
- **read_sql** = database se query ka natija seedha table mein.

| Format | Type bachta hai? | Insaan padh sakta hai? | Kab |
|---|---|---|---|
| CSV | nahi | haan | sabko bhejna |
| Excel | kuch had tak | haan | boss, accounts |
| JSON | thoda | haan | API |
| Parquet | haan | nahi | apna kaam, bada data |

### Code
Pehle ek asli jaisi gandi file. `;` se alag, tareekh din pehle, khaali ke liye "NA" aur "-":

```text file=grahak.csv
id;naam;pin;tareekh;kharch;note
1;Riya;011045;05/01/2026;1,200;
2;Aman;400001;17/01/2026;-;VIP
3;Zoya;011032;02/02/2026;900;NA
4;Dev;560001;11/02/2026;2,450;purana
```

Bina soche padho:

```ml
import pandas as pd

d = pd.read_csv("grahak.csv")
print("shape:", d.shape)
d = pd.read_csv("grahak.csv", sep=";")
print(d)
print(d.dtypes)
```

Teen gadbad: PIN ka 0 gaya, kharch text raha, tareekh text rahi. Sab kuch padhte waqt hi theek ho sakta hai:

```ml
import pandas as pd

d = pd.read_csv(
    "grahak.csv", sep=";",
    dtype={"pin": "str"},              # code hai, number nahi
    thousands=",",                     # 1,200 -> 1200
    na_values=["-"],                   # "NA" ko Pandas khud jaanta hai
    parse_dates=["tareekh"], date_format="%d/%m/%Y",
    usecols=["id", "naam", "pin", "tareekh", "kharch"])
print(d)
print(d.dtypes)
```

**encoding** ki galti pehchano:

```ml
import pandas as pd

with open("purani.csv", "w", encoding="cp1252") as f:
    f.write("cafe,rs\nCafé Riya,120\n")
try:
    pd.read_csv("purani.csv")
except UnicodeDecodeError as e:
    print("error:", str(e)[:45])
print(pd.read_csv("purani.csv", encoding="cp1252"))
```

**Excel**: kai sheet, aur upar ki faltu line:

```ml
import pandas as pd

a = pd.DataFrame({"naam": ["Riya", "Aman"], "fees": [1200, 900]})
b = pd.DataFrame({"naam": ["Zoya"], "fees": [1500]})
with pd.ExcelWriter("school.xlsx", engine="openpyxl") as w:
    a.to_excel(w, sheet_name="5A", index=False, startrow=1)
    b.to_excel(w, sheet_name="5B", index=False, startrow=1)
    w.sheets["5A"]["A1"] = "Sunrise School, fees list"

print(pd.read_excel("school.xlsx", sheet_name="5A", skiprows=1))
sab = pd.read_excel("school.xlsx", sheet_name=None, skiprows=1)
print("sheets:", list(sab))
print(pd.concat(sab, names=["class", "n"]).reset_index("class"))
```

**JSON, Parquet, SQL**:

```ml
import json
import sqlite3
import pandas as pd

api = [{"id": 1, "grahak": {"naam": "Riya", "shehar": "Pune"}, "rs": 90},
       {"id": 2, "grahak": {"naam": "Aman", "shehar": "Agra"}, "rs": 40}]
print(pd.json_normalize(api))                 # andar wali dict bhi khuli

d = pd.DataFrame({"din": pd.to_datetime(["2026-01-05", "2026-01-06"]),
                  "pin": ["011045", "400001"], "rs": [90, 40]})
d.to_csv("d.csv", index=False)
d.to_parquet("d.parquet")
print("csv    :", pd.read_csv("d.csv").dtypes.astype(str).to_dict())
print("parquet:", pd.read_parquet("d.parquet").dtypes.astype(str).to_dict())

con = sqlite3.connect("dukaan.db")
d.to_sql("bill", con, index=False, if_exists="replace")
print(pd.read_sql("SELECT pin, rs FROM bill WHERE rs > ?", con,
                  params=[50]))
con.close()
```

**Badi file**, tukdon mein. Poori file RAM mein kabhi nahi aati:

```ml
import pandas as pd
from chaipoint import bikri

bikri().to_csv("badi.csv", index=False)
jod = {}
for tukda in pd.read_csv("badi.csv", chunksize=400,
                         usecols=["dukaan", "rakam"]):
    print("tukda:", len(tukda), "row")
    for k, v in tukda.groupby("dukaan")["rakam"].sum().items():
        jod[k] = jod.get(k, 0) + v
print(jod)
```

### Line by line
- Pehli baar `shape` `(4, 1)` aaya. Ek hi column? Matlab `sep` galat hai. Yeh sabse pehla ishaara hai.
- `011045` se `11045` ban gaya. PIN, phone, Aadhaar, account number, product code: inka jod nahi hota, isliye `str`.
- `date_format="%d/%m/%Y"` ne saaf bataya ki pehla din hai. Na batao to `05/01/2026` 5 January hai ya 1 May, Pandas andaza lagata hai. Tareekh par andaza nahi chalta.
- `kharch` mein ek khaali tha, isliye column `float64` ban gaya. Int column mein `NaN` nahi rehta. Chapter 5 mein `Int64` dekhenge.
- `UnicodeDecodeError` aaye to encoding badlo. Error na aaye par `CafÃ©` jaisa dikhe, tab bhi encoding galat hai.
- Excel mein code text ki tarah likha ho, tab bhi `read_excel` use number bana sakta hai aur 0 uda deta hai. Isliye wahan bhi `dtype={"pin": "str"}` do.
- `sheet_name=None` ne sab sheet ek dictionary mein di: naam aur table. `concat` ne unhe jod kar sheet ka naam column bana diya. 12 mahine ki 12 sheet ka yahi ilaaj hai.
- CSV se wapas aane par `din` text ban gaya aur `pin` number. Parquet ne dono sambhaal kar rakhe.
- SQL mein `?` aur `params` likha, f-string nahi. Wajah: SQL injection. Databases book mein poori kahani hai. PostgreSQL ya MySQL ke liye SQLAlchemy ka engine `con` ki jagah do.
- `index=False` likhna mat bhoolna. Warna agli baar file mein `Unnamed: 0` naam ka faltu column milega.

### Galti mat karna
Excel mein CSV khol kar save kar dena, phir Pandas mein padhna. Excel bina poochhe `011045` ko `11045`, lambe number ko `1.23E+15`, aur `3-4` ko tareekh bana sakta hai. Kachchi file ko hamesha jaisi mili waisi rakho, alag folder mein. Dekhna ho to copy khol lo.

Doosri baat: `read_csv` ke baad row ki ginti file bhejne wale se milao. "Aapki file mein 48,210 row hain na?" Yeh ek sawaal kai din bacha sakta hai.

### Yaad rakho
Code wale number `str`, tareekh ka format saaf, `index=False`. Kachchi file ko haath nahi lagana.

### Practice
Q2.1 Yeh text `io.StringIO` se padho: `"naam|phone\nRiya|0987654321\nAman|0912345678"`. Phone ka 0 bachna chahiye.
Q2.2 `bikri()` ko CSV aur Parquet dono mein save karo. `os.path.getsize` se size milao, aur padhne ke baad `tareekh` ka dtype dekho.
Q2.3 CSV mein "khaali", "N/A" aur "" teeno khaali ke liye likhe hain. Padh kar khaali ki ginti nikaalo.
Q2.4 Har mahine ki bikri alag sheet mein ek Excel file mein likho. Phir sab sheet padh kar row ki ginti milao.
Q2.5 File mein upar 3 line company ka naam-pata hai, neeche aakhri line "Total". Kaise padhoge?

## 3. Chunna: almaari se sahi kapda

### Kahani
Almaari mein kapde do tarah se dhoondte hain. "Neeli wali kameez nikaalo" (naam se), ya "upar se teesri" (jagah se). Aman ne ek din kameez nikaali aur baaki sab mila diye. Ab "upar se teesri" kuch aur hai, par "neeli wali" abhi bhi neeli wali hai. Pandas mein `loc` naam se dhoondta hai, `iloc` jagah se.

### Matlab kya hai
- **`df["a"]`** = ek column. **`df[["a", "b"]]`** = kai column.
- **`loc[row, column]`** = **naam** se. Slice mein aakhri **shaamil**.
- **`iloc[row, column]`** = **jagah** se. Slice mein aakhri shaamil **nahi**.
- **`at` / `iat`** = sirf ek khaana, tez.
- **Boolean filter** = shart wali rows.
- **`query`** = shart ko text mein likho.
- **`isin`** = list mein hai? **`between`** = do ke beech?
- **`sort_values`** = kram. **`nlargest`** = sabse bade n.

### Code
```ml
import pandas as pd

d = pd.DataFrame({
    "naam": ["Riya", "Aman", "Zoya", "Dev", "Isha"],
    "shehar": ["Pune", "Agra", "Pune", "Delhi", "Agra"],
    "kharch": [1200, 450, 3100, 800, 950]},
    index=[11, 12, 13, 14, 15])            # roll number

print(d.loc[13, "naam"], "|", d.iloc[2, 0], "|", d.at[13, "kharch"])
print(d.loc[12:14, ["naam", "kharch"]])    # 14 shaamil
print(d.iloc[1:3])                         # jagah 3 shaamil nahi
print("ek row Series ban jaati hai:", d.loc[11].to_dict())
```

**Shart se chhaantna.** Chaar tareeke, ek hi baat:

```ml
from chaipoint import bikri

d = bikri()
a = d[(d["dukaan"] == "Station") & (d["rakam"] >= 200)]
b = d.query("dukaan == 'Station' and rakam >= 200")
print(len(a), len(b))

had = 200
print(len(d.query("dukaan == 'Station' and rakam >= @had")))
print(a.loc[:, ["bill", "cheez", "rakam"]].head(3))
```

```ml
from chaipoint import bikri

d = bikri()
print("isin   :", d["cheez"].isin(["Chai", "Biscuit"]).sum())
print("ulta   :", (~d["cheez"].isin(["Chai", "Biscuit"])).sum())
print("between:", d["rakam"].between(50, 100).sum(), "(dono shaamil)")
m = d["tareekh"].between("2026-03-01", "2026-03-07")
print("march ka pehla hafta:", m.sum(), "bill, Rs", d.loc[m, "rakam"].sum())
```

**Kram** aur **top n**:

```ml
from chaipoint import bikri

d = bikri()[["bill", "dukaan", "kitne", "rakam"]]
print(d.sort_values(["rakam", "bill"], ascending=[False, True]).head(3))
print(d.nlargest(2, "rakam"))
print("sort ke baad index:", d.sort_values("rakam").index[:4].tolist())
print("reset ke baad     :",
      d.sort_values("rakam", ignore_index=True).index[:4].tolist())
```

**Index** ko naam wala column banao, aur wapas:

```ml
from chaipoint import dukaanein

k = dukaanein().set_index("dukaan")
print(k.loc["College", "kiraya"])
print(k.loc[["Bazaar", "Station"], "manager"].tolist())
print(k.reset_index().columns.tolist())
print("Mall hai?", "Mall" in k.index)
```

### Line by line
- `loc[13, ...]` aur `iloc[2, ...]` dono Zoya par pahunche, alag raaste se. Index 11 se shuru tha, isliye 13 naam hai, 2 jagah.
- `loc[12:14]` ne 3 row di, `iloc[1:3]` ne 2. Yeh farak interview ka pakka sawaal hai.
- Filter mein `&`, `|`, `~` aur har shart ke bracket. NumPy wala hi niyam.
- `query` mein `and` chalta hai, bahar ka variable `@had` se. Column ke naam mein space ho to backtick lagta hai. Lambi shart mein `query` padhna aasaan hai.
- `between` mein dono kinaare shaamil hain. Sirf ek chahiye to `inclusive="left"`.
- Tareekh ko text se tulna kar sakte ho, `"2026-03-01"` apne aap tareekh ban jaata hai. Dhyan: column mein samay bhi ho to `"2026-03-07"` ka matlab us din **subah 12 baje** hai, din bhar ke bill chhoot jaayenge. Tab `< "2026-03-08"` likho.
- Sort ke baad index purana hi saath aata hai. Aage jagah se kaam karna ho to `ignore_index=True`.
- `nlargest(2, "rakam")` barabari mein pehle wale rakhta hai. Sab barabar wale chahiye to `keep="all"`.

### Galti mat karna
Filter ka natija khaali aaya aur tumne "bikri nahi hui" likh diya. Aksar wajah likhavat hoti hai:

```ml
import pandas as pd

d = pd.DataFrame({"shehar": ["Pune", "pune ", "PUNE"], "rs": [10, 20, 30]})
print("seedha:", d.loc[d["shehar"] == "Pune", "rs"].sum())
saaf = d["shehar"].str.strip().str.title()
print("saaf karke:", d.loc[saaf == "Pune", "rs"].sum())
print("pehle dekho:", d["shehar"].unique().tolist())
```

Filter lagane se pehle `unique()` ya `value_counts()` dekho. Aur `NaN` kisi bhi tulna mein `False` deta hai, to `d[d.x > 5]` aur `d[d.x <= 5]` ka jod poori table nahi hota agar khaali khaane hain.

### Yaad rakho
`loc` naam, aakhri shaamil. `iloc` jagah, aakhri nahi. Shart ke har tukde par bracket.

### Practice
Q3.1 `bikri()` se College dukaan ke Lassi wale bill, sirf `tareekh`, `kitne`, `rakam`, bade se chhote, pehle 3.
Q3.2 Kitne percent bill weekend (shani, ravi) ke hain? `dt.day_of_week` 5 aur 6.
Q3.3 Grahak 7 ya 70 ke Cash wale bill `query` se. `@` ke saath list use karo.
Q3.4 Har 100vi row nikaalo. Aur bina phente 10% random sample lo jo dobara chalane par wahi aaye.
Q3.5 `d.loc[0:4]` aur `d.iloc[0:4]` mein kitni row aayengi? `d.sort_values("rakam")` ke baad `loc[0:4]` kya dega?

## 4. Column banao, badlo: bill par mohar

### Kahani
Accounts wale chacha har bill par kuch na kuch jodte hain. "Yeh bada bill hai" ki mohar, GST ka column, mahine ka naam. Woh asli bill par nahi likhte, uski photocopy par likhte hain. Kal koi pooche "bill asal mein kya tha", to asli saaf hai. Pandas 3 bhi isi tarah sochta hai: jo tumne nikaala woh copy hai.

### Matlab kya hai
- **assign** = naye column ke saath **nayi** table. Asli wahi rehti hai.
- **map** = har value ko dictionary ya function se badlo.
- **apply** = apna Python function har value ya har row par. Aakhri raasta, kyunki dheema hai.
- **where / mask** = shart jahan sahi na ho / sahi ho, wahan badlo.
- **cut** = tay had wale dabbe. **qcut** = barabar **ginti** wale dabbe.
- **rename, drop** = naam badlo, hatao.
- **Copy-on-Write (CoW)** = ek table se nikaali cheez hamesha copy jaisi. Use badla to asli nahi badlega.
- **Chained assignment** = do bracket mein badalna: `df[...][...] = x`. Pandas 3 mein kabhi asar nahi karta.

### Code
```ml
import numpy as np
from chaipoint import bikri

d = bikri()[["dukaan", "cheez", "kitne", "rakam"]].head(4)
d["gst"] = (d["rakam"] * 0.05).round(2)
d["bada"] = d["rakam"] >= 50
d["label"] = np.where(d["rakam"] >= 50, "bada", "chhota")
print(d)
```

**assign** mein pichhle naye column agle mein kaam aa jaate hain. `pd.col` Pandas 3 ki nayi cheez hai:

```ml
import pandas as pd
from chaipoint import bikri

d = bikri()
n = d.assign(
    mahina=pd.col("tareekh").dt.month,
    daam=pd.col("rakam") / pd.col("kitne"),
    weekend=lambda t: t["tareekh"].dt.day_of_week >= 5,
)
print(n[["tareekh", "rakam", "mahina", "daam", "weekend"]].head(3))
print("asli mein weekend hai?", "weekend" in d.columns)
```

**map** (dictionary se), aur jo dictionary mein nahi uska kya:

```ml
import pandas as pd

p = pd.Series(["UPI", "Cash", "Card", "Paytm"])
fees = {"UPI": 0.0, "Cash": 0.0, "Card": 1.8}
print(p.map(fees).tolist())
print(p.map(fees).isna().sum(), "naya tareeka:", p[p.map(fees).isna()].tolist())
print(p.replace({"Paytm": "UPI"}).tolist())      # baaki wahi rahe
```

**cut** aur **qcut**:

```ml
import pandas as pd
from chaipoint import bikri

d = bikri()
had = [0, 30, 100, float("inf")]
d["size"] = pd.cut(d["rakam"], bins=had, labels=["chhota", "beech", "bada"])
print(d["size"].value_counts(sort=False))
print("Rs 30 kahan gaya?", d.loc[d["rakam"] == 30, "size"].unique().tolist())

g = d.groupby("grahak")["rakam"].sum()
char = pd.qcut(g, 4, labels=["kam", "theek", "achha", "khaas"])
print(char.value_counts(sort=False).to_dict())
print("khaas grahak kam se kam Rs", g[char == "khaas"].min())
```

**Kai sharton** wala column, **rename**, **drop**:

```ml
import pandas as pd

d = pd.DataFrame({"Naam ": ["Riya", "Aman", "Zoya"],
                  "Haaziri %": [92, 74, 60], "x": [0, 0, 0]})
d = d.rename(columns={"Naam ": "naam", "Haaziri %": "haaziri"})
d = d.drop(columns="x")
d["haal"] = d["haaziri"].case_when([
    (d["haaziri"] >= 90, "badhiya"),
    (d["haaziri"] >= 75, "theek"),
    (d["haaziri"] < 75, "kam")])
print(d)
print(d["haaziri"].where(d["haaziri"] >= 75, 0).tolist(),
      d["haaziri"].clip(upper=90).tolist())
```

**Copy-on-Write** ko apni aankh se dekho:

```ml
import warnings
import pandas as pd

d = pd.DataFrame({"naam": ["Riya", "Aman"], "fees": [1200, 900]})
kam = d[d["fees"] < 1000]
kam["fees"] = 0                         # sirf `kam` badla
print("asli:", d["fees"].tolist())

with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    d["fees"][0] = 5                    # chained
print("chained ke baad:", d["fees"].tolist())
print("warning:", w[0].category.__name__)

d.loc[d["naam"] == "Riya", "fees"] = 5  # ek kadam, sahi
print("loc ke baad    :", d["fees"].tolist())
```

### Line by line
- `d["gst"] = ...` seedha table badalta hai, `assign` nayi deta hai. Notebook mein ek cell do baar chal jaaye to `assign` wala nuksaan nahi karta.
- `pd.col("rakam")` ka matlab "jis table par laga rahe ho, uska rakam". Purane code mein iske liye `lambda t: t["rakam"]` milega. Dono sahi hain.
- `map` ko "Paytm" nahi mila to `NaN` diya. Yeh achhi baat hai: naya payment pakda gaya. `replace` jo na mile use waisa hi chhod deta hai.
- `cut` mein daayan kinaara shaamil hota hai: `(0, 30]`. Isliye Rs 30 "chhota" bana. Ulta chahiye to `right=False`. Sabse chhoti value pehle kinaare par ho to `include_lowest=True`.
- `cut` ne rupaye ke hisaab se baanta, dabbon mein ginti alag. `qcut` ne ginti lagbhag barabar rakhi: 20, 20, 22, 18. Theek 20 nahi, kyunki barabar kharch wale grahak ek hi dabbe mein rehte hain. Grahakon ke "top 25%" ke liye `qcut`.
- `case_when` SQL ke CASE WHEN jaisa hai: pehli sahi shart jeetti hai. NumPy ka `np.select` bhi wahi kaam karta hai.
- `where` jahan shart **sahi hai** wahan value rakhta hai. `np.where` se ulta mat samajhna.
- Chained line ne kuch nahi badla, sirf `ChainedAssignmentError` naam ki warning di. Purane Pandas mein yeh kabhi chalta tha, kabhi nahi, aur `SettingWithCopyWarning` aati thi. Ab niyam seedha hai: `.loc[row, column] = value`.

### Galti mat karna
Har kaam `apply(axis=1)` se karna. Yeh har row ke liye ek Python function chalata hai:

```ml
import numpy as np
from chaipoint import bikri

d = bikri()
ginti = 0

def chhoot(row):
    global ginti
    ginti += 1
    return row["rakam"] * 0.1 if row["kitne"] >= 4 else 0

a = d.apply(chhoot, axis=1)
b = np.where(d["kitne"] >= 4, d["rakam"] * 0.1, 0)
print("same jawab:", np.allclose(a, b), "| function", ginti, "baar chala")
```

1200 row par chal jaata hai, 50 lakh par chai pi kar aana padega. Pehle poochho: kya yeh `+ - * /`, `np.where`, `map`, `cut`, `.str` ya `.dt` se ho sakta hai? Aksar ho jaata hai. `apply` tab lo jab sach mein koi aur raasta na ho, jaise kisi library ka ek-ek value wala function.

### Yaad rakho
Badalna ho to ek `.loc`. Naya column ho to poora column ek saath. `apply` aakhri raasta.

### Practice
Q4.1 `bikri()` mein `din_type` column: "weekend" ya "weekday". Dono ka average bill?
Q4.2 Har cheez ka munafa percent dictionary mein hai: Chai 60, Samosa 40, Lassi 35, Vada Pav 45, Biscuit 20. Munafa Rs mein nikaalo, dukaan wise jod.
Q4.3 Umar `[4, 12, 18, 35, 60, 80]` ko "bachcha" (18 se kam), "bada" (18-59), "bujurg" (60+) mein daalo `cut` se. 18 aur 60 sahi jagah hone chahiye.
Q4.4 `d[d.kitne > 3]["rakam"] = 0` ke baad `d` mein kya badla? Sahi line likho.
Q4.5 Sab column ke naam chhote akshar mein, space ki jagah `_`: `["Order ID", " Total Amount", "City "]`.

## Revision Test 1

R1.1 Nayi CSV mili. Pehle 5 minute mein kaunse 6 kaam karoge, kram se?
R1.2 `df.loc[2:5]` 4 row deta hai, `df.iloc[2:5]` 3. Kyun?
R1.3 `read_csv` ke baad `account_no` column mein `9.876543e+11` dikh raha hai. Kya hua, kaise bachoge?
R1.4 `df["naya"] = df2["x"]` ke baad aadhe `NaN` aa gaye, jabki dono mein utni hi row hain. Kyun?
R1.5 `map` aur `replace` mein ek farak jo data ki jaanch mein kaam aata hai.
R1.6 `cut` aur `qcut`: exam ke grade ke liye kaunsa, "top 10% grahak" ke liye kaunsa?
R1.7 `rakam` ka top 5 bill, sirf UPI wale, ek hi chain mein.
R1.8 Purana code: `df = df.append(row)`, `df.fillna(method="ffill")`, `df.applymap(str)`. Pandas 3 mein teeno ki jagah kya?

## Project 1: Mohalle ki library

**Goal:** Library ki kitaabein, sadasya aur len-den teen alag file format mein hain. Unhe sahi type ke saath kholo, naye column banao, aur 6 sawaalon ke jawab do.

**Kaise dikhega:**

```text
jaanch: kitaab ... row, len-den ... row, khaali wapasi ...
1. Sabse zyada baar li gayi kitaab: ...
2. Abhi bahar kitni: ...
3. Der se lautane wale: ... (jurmana Rs ...)
4. Umar group wise len-den: ...
5. Sabse vyast din: ...
6. Jo kitaab kabhi nahi gayi: ...
```

**Niyam:**

- Pehle yeh code chala kar files banao:

```ml norun
import json
import pandas as pd

kitaab = pd.DataFrame({
    "isbn": ["00101", "00102", "00103", "00104", "00105"],
    "naam": ["Panchatantra", "Malgudi Days", "Godan",
             "Akbar Birbal", "Atlas"],
    "daam": [150, 299, 250, 120, 800]})
kitaab.to_excel("kitaab.xlsx", index=False)

sadasya = [{"id": i, "log": {"naam": n, "umar": u}} for i, n, u in [
    (1, "Riya", 11), (2, "Aman", 34), (3, "Dadi", 68), (4, "Zoya", 17)]]
json.dump(sadasya, open("sadasya.json", "w"))

open("lenden.csv", "w").write("""isbn;sadasya;liya;wapas
00101;1;05/01/2026;12/01/2026
00102;2;06/01/2026;30/01/2026
00101;3;14/01/2026;-
00104;1;14/01/2026;20/01/2026
00103;4;20/01/2026;25/02/2026
00101;2;02/02/2026;10/02/2026
00102;4;02/02/2026;-
""")
```

- `isbn` ka shuru wala 0 har jagah bachna chahiye. Tareekh sach mein tareekh ho.
- Jurmana: 14 din se zyada par Rs 2 roz. Jo abhi wapas nahi aayi unhe "28/02/2026" tak gino.
- `apply` ek bhi baar nahi. Jodne ke liye `map` kaafi hai, `merge` chapter 10 mein aayega.

**Steps:**

1. Teeno file kholo, `dtypes` dekho, `assert` se type jaancho.
2. JSON ko `json_normalize` se seedha karo.
3. Din, der aur jurmana ke column banao.
4. Umar ko `cut` se group mein daalo aur `map` se len-den mein lao.
5. Chhe sawaal, har jawab ek chhoti line.

**Extra challenge:** Natija ko ek Excel file mein do sheet mein likho: "report" aur "saaf_data". Phir wapas padh kar jaancho ki `isbn` ka 0 bacha ya nahi.
