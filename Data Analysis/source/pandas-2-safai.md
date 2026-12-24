# Part 2: Safai

## 5. Khaali khaane: khaali dabba ya khaali zero

### Kahani
Dadi ne dabbe khole. Ek par likha tha "cheeni: 0", matlab dekha aur cheeni khatam thi. Doosre par kuch likha hi nahi tha. Kya usme daal khatam hai? Ya kisi ne dekha hi nahi? Dono dabbe khaali dikhte hain, par baat alag hai. Aman ne dono par 0 likh diya aur daal do baar khareed li. Data mein khaali khaana yahi doosra dabba hai: **pata nahi**.

### Matlab kya hai
- **NaN** = "not a number", Pandas ka khaali ka aam nishaan. **NaT** = khaali tareekh. **`pd.NA`** = naye type (`Int64`, `boolean`) ka khaali.
- **isna / notna** = khaali hai? / bhara hai?
- **dropna** = khaali wali row ya column hatao.
- **fillna** = khaali mein kuch bharo.
- **ffill / bfill** = pichhli / agli value se bharo.
- **interpolate** = do jaane number ke beech seedhi line se bharo.
- **Fill per group** = har group ka apna number bharo, poori table ka ek nahi.

| Khaali kyun | Example | Kya karo |
|---|---|---|
| Ho hi nahi sakta | Cash bill mein UPI id | khaali rehne do |
| 0 hi tha | us din dukaan band | 0 bharo, par poochh kar |
| Likhna bhool gaye | umar nahi likhi | group ka median + nishaan |
| Kram wala data | tapmaan ka ek ghanta | `interpolate` ya `ffill` |
| Zaroori cheez hi nahi | rakam khaali | row alag karo, wajah dhoondo |

### Code
Pehle **naapo**, phir socho:

```ml
import pandas as pd

d = pd.DataFrame({
    "naam": ["Riya", "Aman", None, "Dev", "Isha", "Kabir"],
    "class": ["5A", "5A", "5B", "5B", "5A", "5B"],
    "marks": [80, None, 60, None, 90, 50],
    "bus": [None, None, "B2", None, None, None]})
print(d.isna().sum().to_dict())
print((d.isna().mean() * 100).round().to_dict())
print(d[d["marks"].isna()])
print("poori bhari row:", d.notna().all(axis=1).sum())
```

**dropna** ke char roop:

```ml
import pandas as pd

d = pd.DataFrame({"naam": ["Riya", None, "Dev"], "marks": [80, 60, None],
                  "bus": [None, "B2", None]})
print("koi bhi khaali     :", len(d.dropna()))
print("sirf naam zaroori  :", len(d.dropna(subset=["naam"])))
print("kam se kam 2 bhare :", len(d.dropna(thresh=2)))
print("column 50%+ khaali :",
      d.columns[d.isna().mean() > 0.5].tolist())
```

**fillna**: ek number sab mein, ya har class ka apna:

```ml
import pandas as pd

d = pd.DataFrame({"class": ["5A", "5A", "5A", "5B", "5B", "5B"],
                  "marks": [80, None, 90, 50, None, 60]})
d["tha_khaali"] = d["marks"].isna()          # nishaan pehle lagao
d["sab_ka"] = d["marks"].fillna(d["marks"].median())
class_ka = d.groupby("class")["marks"].transform("median")
d["class_ka"] = d["marks"].fillna(class_ka)
print(d)
print("average:", d[["marks", "sab_ka", "class_ka"]].mean().to_dict())
```

Kram wale data mein **ffill** aur **interpolate**:

```ml
import pandas as pd

t = pd.DataFrame(
    {"daam": [40, None, None, 46, None],
     "taap": [20.0, None, None, 26.0, None]},
    index=pd.date_range("2026-01-01", periods=5))
t["daam_f"] = t["daam"].ffill()
t["daam_f1"] = t["daam"].ffill(limit=1)
t["taap_i"] = t["taap"].interpolate(limit_area="inside")
print(t)
```

Int mein khaali, aur naye type ka `pd.NA`:

```ml
import pandas as pd

g = pd.Series([3, None, 5])
print("aam   :", g.dtype, g.tolist())
g2 = g.astype("Int64")                       # bada I
print("Int64 :", g2.dtype, g2.tolist(), "| jod", g2.sum())
print("NaN == NaN:", float("nan") == float("nan"),
      "| NA == 1:", pd.NA == 1)
print("sab khaali ka sum:", pd.Series([None, None], dtype=float).sum(),
      "| min_count=1:",
      pd.Series([None, None], dtype=float).sum(min_count=1))
```

### Line by line
- `isna().mean()` se percent nikalta hai. `bus` 83% khaali hai, par yeh galti nahi hai: baaki bachche bus se aate hi nahi.
- `dropna()` bina soche chalaya to 3 mein se 0 row bachi! Hamesha `subset` do: kaun sa column sach mein zaroori hai.
- Poori table ka median 70 hai. 5A ke bachche 80-90 wale hain, unme 70 bharna unhe girana hai. `transform` ne har row ke saamne us class ka median rakha: 85 aur 55. `fillna` ne wahi bhara jahan khaali tha.
- Teeno column ka kul average 70 hi raha! Kul number mein galti nahi dikhti. Class ka number dekhoge tab dikhegi.
- `tha_khaali` column rakhna mat bhoolo. Baad mein koi pooche "yeh 85 asli hai ya bhara hua", to jawab hai.
- `ffill` daam ke liye theek hai: naya daam nahi likha to purana chal raha hoga. `limit=1` se bahut purani value aage nahi khinchti.
- `interpolate` ne 20 aur 26 ke beech 22, 24 bhare. `limit_area="inside"` se aakhri khaali waisa hi raha, kyunki uske aage kuch pata nahi.
- Pandas ke `sum`, `mean`, `count` khaali ko chup-chaap chhod dete hain. Isliye "average 72" ke saath hamesha likho "50 mein se 38 bachchon ka".
- Sab khaali ka `sum` 0 aata hai! "Bikri 0" aur "data nahi aaya" ek jaise dikhenge. `min_count=1` se `NaN` milega.
- `fillna(method="ffill")` purana roop hai, ab `TypeError` deta hai. `.ffill()` likho.

### Galti mat karna
`df["marks"].fillna(0, inplace=True)` likhna. Pandas 3 mein `df["marks"]` ek copy jaisi hai, to asli table mein kuch nahi badalta. Bina error ke. Sahi: `df["marks"] = df["marks"].fillna(0)` ya `df = df.fillna({"marks": 0})`.

Aur sabse badi galti: data bhar kar kisi ko na batana. Report mein ek line zaroori hai: "12% umar khaali thi, class ke median se bhari".

### Yaad rakho
Pehle poochho **kyun** khaali hai. Phir naapo, nishaan lagao, bharo, aur likho ki kya bhara.

### Practice
Q5.1 `bikri()` ki copy mein 5% `rakam` random jagah khaali karo. Bina andaze ke wapas theek kaise bharoge? (Ishara: `kitne` aur `cheez` bache hain.)
Q5.2 `khaali_report(df)`: sirf woh column jinme khaali hai, ginti aur percent, bade se chhote.
Q5.3 Umar `[25, None, 40]` ka `mean` 32.5 hai. 0 bhar kar kya aayega? Kaunsa galat aur kyun?
Q5.4 Do sensor hain, `a = [30, None, 32]`, `b = [31, 29, None]`. `a` mile to `a`, warna `b`. Ek function se.
Q5.5 Naam, phone, email teeno mein se **ek bhi** contact (phone ya email) ho to row rakho. Kaise?

## 6. Dohraav aur galat type: do baar likhi parchi

### Kahani
Shaadi ke card ki list mein "Sharma ji" teen baar aa gaye: ek baar chacha ne likha, ek baar bua ne, ek baar Aman ne. Teen card chale gaye. Upar se mehmaan ki ginti mein kisi ne "5" likha, kisi ne "paanch". Jod kaise lagega? Data mein bhi yahi do rog sabse aam hain: ek cheez do baar, aur number ki jagah text.

### Matlab kya hai
- **duplicated** = "yeh row pehle aa chuki hai?" **drop_duplicates** = dohraav hatao.
- **subset** = kis column se tay hoga ki do row ek hain. **keep** = pehli, aakhri ya koi nahi.
- **to_numeric** = text ko number banao. **to_datetime** = text ko tareekh banao.
- **errors="coerce"** = jo na bane use khaali kar do. `"raise"` (default) = ruk jao.
- **astype** = pakka type badlo, sab theek hona chahiye.
- **category** = kam alag value wala text, andar chhote number ban kar.
- **str dtype** = Pandas 3 ka text type.
- **memory_usage** = table kitni RAM le rahi hai.

### Code
```ml
import pandas as pd

d = pd.DataFrame({
    "bill": [1, 2, 2, 3, 3],
    "kab": ["10:00", "10:05", "10:05", "10:09", "11:30"],
    "rs": [50, 80, 80, 40, 60]})
print("poori row same   :", d.duplicated().sum())
print("bill number same :", d.duplicated("bill").sum())
print(d[d.duplicated("bill", keep=False)])
print("aakhri rakho:\n", d.drop_duplicates("bill", keep="last"))
```

**to_numeric**: aur jo nahi bana, use dekho:

```ml
import pandas as pd

rs = pd.Series(["120", "1,450", "Rs 80", " 95 ", "muft", None])
seedha = pd.to_numeric(rs, errors="coerce")
print("seedha:", seedha.tolist())
saaf = rs.str.replace(r"rs|,|\s", "", regex=True, case=False)
num = pd.to_numeric(saaf, errors="coerce")
print("saaf  :", num.tolist())
print("nahi bane:", rs[num.isna() & rs.notna()].tolist())
```

**to_datetime** aur sabse zahreela jaal, do format ek column mein:

```ml
import pandas as pd

t = pd.Series(["2026-01-05", "05/01/2026", "2026-02-30", "kal"])
iso = pd.to_datetime(t, format="%Y-%m-%d", errors="coerce")
desi = pd.to_datetime(t, format="%d/%m/%Y", errors="coerce")
print(pd.DataFrame({"kachcha": t, "iso": iso, "desi": desi,
                    "saaf": iso.fillna(desi)}))
galat = pd.to_datetime(t[:2], format="mixed", dayfirst=True)
print("mixed + dayfirst:", galat.dt.strftime("%d %b").tolist())
```

**object** column pakdo, jisme type mile-jule hain:

```ml
import pandas as pd

d = pd.DataFrame({"kitne": [5, "6", 7.0, "saat"], "naam": list("abcd")})
print(d.dtypes.to_dict())
print(d["kitne"].map(type).map(lambda t: t.__name__).value_counts()
      .to_dict())
```

**category, dtype aur memory**:

```ml
import pandas as pd
from chaipoint import bikri

d = pd.concat([bikri()] * 50, ignore_index=True)      # 60,000 row
c = d.astype({"dukaan": "category", "cheez": "category",
              "payment": "category", "kitne": "int8", "rakam": "int16"})
kb = pd.DataFrame({"pehle": d.memory_usage(deep=True),
                   "baad": c.memory_usage(deep=True)}) // 1024
print(kb)
print("kul:", kb["pehle"].sum(), "->", kb["baad"].sum(), "KB")
```

Category ka ek aur fayda: apna **kram**:

```ml
import pandas as pd

s = pd.Series(["M", "XL", "S", "M"])
kram = pd.CategoricalDtype(["S", "M", "L", "XL"], ordered=True)
c = s.astype(kram)
print("text ka sort :", s.sort_values().tolist())
print("size ka sort :", c.sort_values().tolist())
print("M se bade    :", (c > "M").sum())
print(c.value_counts(sort=False).to_dict())
```

### Line by line
- Bill 2 poora same tha: yeh sach mein dohraav hai, hatao. Bill 3 ka samay aur rakam alag: yeh shayad **update** hai, ya do alag bill ko ek number mil gaya. Hatane se pehle poochho.
- `keep=False` se dono row dikhti hain. Pehle dekho, phir hatao.
- "aakhri rakho" tabhi sahi hai jab table samay se sorted ho. Pehle `sort_values("kab")`.
- `to_numeric` ne "1,450" ko bhi khaali kar diya. `errors="coerce"` chup-chaap data khaata hai. Isliye saaf karke dobara chalaya, aur **jo nahi bane** unki list nikaali. Yeh aakhri line hamesha likho.
- `2026-02-30` hoti hi nahi, `NaT` ban gayi. "kal" bhi.
- `05/01/2026` 5 January hai. Har format ko alag padha, phir `fillna` se joda. Aakhri line dekho: `format="mixed", dayfirst=True` ne `2026-01-05` ko **1 May** bana diya! Koi error nahi. Isliye do format ho to alag-alag padho.
- `object` dtype dikhe to `map(type)` se dekho andar kya-kya hai.
- `category` ne text ko 0, 1, 2 mein badla aur naam ek hi baar likhe. `dukaan` jaise column mein bada fayda, `naam` ya `email` mein nahi, kyunki wahan har value alag hai.
- `int16` 32,767 tak hi jaata hai. Ek bill ke liye theek, par jodte waqt Pandas `sum` khud bada type leta hai. `rakam * 1000` jaisa hisaab kar rahe ho to pehle `int64` lo.
- Size ka sort bina category ke M, M, S, XL aata hai. Mahine ke naam, rating, class: sab mein yahi trick.

### Galti mat karna
`errors="coerce"` laga kar aage badh jaana. 10,000 mein se 900 khaali ho gaye aur total 9% kam aaya, kisi ko pata nahi chala. Har type badalne ke baad gino:

```ml
import pandas as pd

def number_banao(s, had=0.02):
    n = pd.to_numeric(s, errors="coerce")
    kharab = s[n.isna() & s.notna()]
    if len(kharab) > had * len(s):
        raise ValueError(f"{len(kharab)} nahi bane: "
                         f"{kharab.unique()[:3].tolist()}")
    return n

print(number_banao(pd.Series(["1", "2", "3"])).tolist())
try:
    number_banao(pd.Series(["1", "2k", "3"]))
except ValueError as e:
    print("ruka:", e)
```

### Yaad rakho
Dohraav hatane se pehle poochho "kis column se ek?". `coerce` ke baad gino kitne gaye.

### Practice
Q6.1 `["Riya", "riya ", "RIYA", "Aman"]` mein kitne alag log? Pehle seedha gino, phir saaf karke.
Q6.2 Grahak table mein ek `grahak_id` ki kai row hain, `badla` tareekh ke saath. Har grahak ki sabse nayi row rakho.
Q6.3 `["12%", "7.5%", "NA", "9 %"]` ko 0.12 jaise number mein badlo.
Q6.4 `"True"`, `"False"`, `"yes"`, `"no"`, khaali: is column ko asli `boolean` banao.
Q6.5 Excel ne tareekh ko number bana diya: `46027`. Ise tareekh banao. (Ishara: `unit="D"`, `origin="1899-12-30"`.)

## 7. Text: naam ki istri

### Kahani
Dhobi ke paas ek hi kameez teen haal mein aati hai: mudi hui, ulti, gile kinaare wali. Istri ke baad teeno ek jaisi. Naam aur pate bhi aise hi aate hain: "  riya SHARMA", "Riya  Sharma", "Sharma, Riya". Insaan ke liye ek, computer ke liye teen alag grahak. Text ki istri ka saamaan Pandas mein `.str` ke andar rakha hai.

### Matlab kya hai
- **`.str`** = poore column par text ka kaam, ek saath. Khaali khaana khaali hi rehta hai.
- **strip, lower, upper, title** = kinaare ki jagah, akshar ka size.
- **replace** = badlo. **contains, startswith** = hai kya?
- **split** = kaato. `expand=True` se alag column.
- **Regex** = text ka naksha. `\d` = ank, `+` = ek ya zyada, `\s` = khaali jagah, `( )` = yeh hissa nikaalo.
- **extract** = regex ke bracket wala hissa column bana do.
- **len, zfill, cat** = lambai, shuru mein 0, jodna.

### Code
```ml
import pandas as pd

n = pd.Series(["  riya SHARMA", "Riya  Sharma", "aman-verma", None])
saaf = (n.str.strip()
         .str.replace(r"[\s\-]+", " ", regex=True)
         .str.title())
print(saaf.tolist())
print("alag naam:", n.nunique(), "->", saaf.nunique())
print(saaf.str.split(" ", n=1, expand=True)
      .rename(columns={0: "pehla", 1: "aakhri"}))
```

**contains** se dhoondo, aur `na` ka dhyan:

```ml
import pandas as pd

c = pd.Series(["Chai (cutting)", "masala chai", "Coffee", "CHAI kulhad"])
print("chai   :", c.str.contains("chai", case=False).tolist())
print("shuru  :", c.str.startswith("Chai").tolist())
print("bracket:", c.str.contains("(", regex=False).tolist())
print("lambai :", c.str.len().tolist())
print("do shabd mein se koi:",
      c.str.contains("masala|kulhad", case=False).sum())
```

**extract**: ek gande column se teen saaf column:

```ml
import pandas as pd

s = pd.Series(["Atta 5kg Rs.260", "Doodh 1 L Rs 60",
               "Sabun 100 g rs.40", "Agarbatti Rs 25"])
naksha = r"^(?P<naam>[A-Za-z]+)\s*(?P<kitna>\d+)?\s*(?P<unit>kg|g|L)?"
t = s.str.extract(naksha)
t["rs"] = pd.to_numeric(s.str.extract(r"(?i)rs\.?\s*(\d+)")[0])
print(t)
```

**Phone** aur **PIN**, jo har Indian file mein milte hain:

```ml
import pandas as pd

p = pd.Series(["+91 98765-43210", "09876543210", "98765 43210", "12345"])
ank = p.str.replace(r"\D", "", regex=True).str[-10:]
theek = ank.str.fullmatch(r"[6-9]\d{9}")
print(pd.DataFrame({"kachcha": p, "ank": ank, "theek": theek}))
pin = pd.Series([11045, 400001]).astype("str").str.zfill(6)
print("pin:", pin.tolist())
print("chhupa kar:", ("******" + ank[theek].str[-4:]).tolist())
```

**Alag likhavat** ko ek karna:

```ml
import pandas as pd

s = pd.Series(["Bengaluru", "bangalore ", "B'lore", "Delhi",
               "New Delhi", "Mumbai", "Mumbay"])
key = s.str.lower().str.replace(r"[^a-z]", "", regex=True)
ek_naam = {"bangalore": "Bengaluru", "blore": "Bengaluru",
           "bengaluru": "Bengaluru", "delhi": "Delhi",
           "newdelhi": "Delhi", "mumbai": "Mumbai"}
saaf = key.map(ek_naam)
print(saaf.tolist())
print("list mein jodne hain:", s[saaf.isna()].tolist())
```

### Line by line
- Kram: pehle `strip`, phir beech ki jagah ek karo, phir akshar. Teen alag naam se do bane.
- `None` waisa hi khaali raha (`nan`). `.str` khaali par nahi tootta.
- `split(" ", n=1)` sirf pehli jagah par kaatta hai, taaki "Riya Devi Sharma" ka aakhri hissa "Devi Sharma" rahe. Naam hamesha do shabd ka nahi hota, isliye ho sake to poora naam bhi rakho.
- `contains` default mein regex samajhta hai. `(` regex mein khaas nishaan hai, isliye `regex=False` lagaya. Bhool jaoge to error aayega.
- Purane Pandas mein khaali par `contains` `NaN` deta tha aur filter tootta tha. `str` dtype mein `False` milta hai. Column `object` ho to `na=False` likho.
- `(?P<naam>...)` bracket ka naam hai, wahi column ka naam bana. `?` = "ho bhi sakta hai, nahi bhi". Agarbatti ka wajan nahi tha, isliye khaali aaya, row nahi giri.
- `(?i)` = chhote-bade akshar ki parwah mat karo.
- `extract` hamesha text deta hai. Number chahiye to `to_numeric`.
- Phone mein pehle sab gair-ank hataye, phir aakhri 10 liye. `fullmatch` = poora text naksha se mile. Indian mobile 6 se 9 se shuru hota hai.
- `Mumbay` list mein nahi tha, isliye `map` ne khaali diya aur humne pakad liya. Andaza lagane ke bajay insaan se poochho, phir dictionary mein jodo. Andaze se milaane ka tareeka (fuzzy) Data Analyst guide ke chapter 17 mein.

### Galti mat karna
`title()` ko har naam par bharosa se lagana. `"DAV school"` se `"Dav School"`, `"McDonald's"` se `"Mcdonald'S"` ban jaata hai. Milaan ke liye alag `key` column banao (chhote akshar, sirf a-z), aur dikhane ke liye asli naam rakho.

Doosri galti: `"10" > "9"` text mein `False` hai, kyunki pehla akshar 1 chhota hai. Text wale number ka sort hamesha gadbad dega: 1, 10, 2.

### Yaad rakho
Istri ka kram: `strip`, beech ki jagah, akshar. Milaan `key` se, dikhana asli naam se.

### Practice
Q7.1 `["Riya<riya@gmail.com>", "Aman <aman@dukaan.in>"]` se naam, email aur domain alag column mein.
Q7.2 `["2BHK, Pune, 18k", "1BHK, Delhi, 12.5k"]` se kamre (2, 1), shehar aur kiraya (18000, 12500).
Q7.3 Review `["Achha chai", "bekaar service", "chai thandi thi, bekaar", "badhiya"]` mein har shabd kitni baar? (`split`, `explode`.)
Q7.4 GST number 15 akshar ka hota hai, pehle 2 state code. `["08ABCDE1234F1Z5", "27XYZ"]` mein kaunsa format theek hai, aur state code?
Q7.5 `"Sharma, Riya"` aur `"Riya Sharma"` dono ko `"Riya Sharma"` banao, ek hi Series mein.

## 8. Tareekh: panchang aur ghadi

### Kahani
Dadi panchang dekhti hain: aaj kaunsa din, agla mangal kab, pichhle saal Diwali kis tareekh ko thi. Dudhwala bas "kal" likhta hai. Mahine ke aakhir mein hisaab lagao to "kal" ka koi matlab nahi bachta. Tareekh text ho to sirf padh sakte ho. Tareekh **sach mein tareekh** ho to use ghata sakte ho, mahine mein baant sakte ho, aur pichhle hafte se tulna kar sakte ho.

### Matlab kya hai
- **Timestamp** = ek pal. **Timedelta** = do pal ka farak. **Period** = poora mahina ya quarter.
- **`.dt`** = tareekh ke hisse: `year`, `month`, `day_of_week` (0 = Monday), `day_name()`.
- **resample** = samay ke dher: din se hafta, mahina. `"D"`, `"W"`, `"ME"` (month end), `"QE"`.
- **rolling** = pichhle kuch din ki chalti khidki.
- **shift** = column ko neeche khiskao, "kal ki value".
- **pct_change** = pichhle se kitne percent badla.
- **Time zone** = ghadi kis desh ki hai. India = `Asia/Kolkata`, UTC se 5:30 aage.
- **Business day** = kaam ka din, shani-ravi aur chhutti nahi.

### Code
```ml
import pandas as pd
from chaipoint import bikri

d = bikri()
t = d["tareekh"].iloc[[0, 400, 1199]]
print(pd.DataFrame({
    "tareekh": t, "mahina": t.dt.month, "din": t.dt.day_name(),
    "dow": t.dt.day_of_week, "quarter": t.dt.quarter,
    "hafta": t.dt.isocalendar().week, "period": t.dt.to_period("M")}))
print("kab se kab:", d["tareekh"].min().date(), d["tareekh"].max().date())
```

**Timedelta**: farak, aur aage ki tareekh:

```ml
import pandas as pd

d = pd.DataFrame({
    "order": pd.to_datetime(["2026-01-30 18:00", "2026-02-02 09:30"]),
    "mila": pd.to_datetime(["2026-02-02 10:00", "2026-02-02 21:00"])})
d["laga"] = d["mila"] - d["order"]
d["din"] = d["laga"].dt.days
d["ghante"] = d["laga"].dt.total_seconds() / 3600
print(d[["laga", "din", "ghante"]])
x = pd.Timestamp("2026-01-31")
print("30 din baad:", (x + pd.Timedelta(days=30)).date(),
      "| ek mahina baad:", (x + pd.DateOffset(months=1)).date())
print("mahine ka pehla din:", x.to_period("M").start_time.date())
```

**resample**: roz ki bikri se hafta aur mahina:

```ml
from chaipoint import bikri

d = bikri()
roz = d.resample("D", on="tareekh")["rakam"].sum()
print("din:", len(roz), "| bina bikri ke din:", (roz == 0).sum())
m = d.resample("ME", on="tareekh").agg(rakam=("rakam", "sum"),
                                       bill=("bill", "size"))
m["badhat %"] = (m["rakam"].pct_change() * 100).round(1)
print(m)
print(d.resample("W", on="tareekh")["rakam"].sum().head(2))
```

**rolling** aur **shift**:

```ml
import pandas as pd
from chaipoint import bikri

roz = bikri().resample("D", on="tareekh")["rakam"].sum()
t = pd.DataFrame({"rakam": roz})
t["7 din avg"] = t["rakam"].rolling(7).mean().round()
t["kal"] = t["rakam"].shift(1)
t["pichhle hafte"] = t["rakam"].shift(7)
t["vs hafta %"] = (t["rakam"].pct_change(7) * 100).round()
print(t.iloc[[0, 1, 6, 7, 8]])
```

**Time zone**: server UTC likhta hai, dukaan IST mein chalti hai:

```ml
import pandas as pd

s = pd.Series(["2026-01-31 18:00", "2026-01-31 20:15"])
utc = pd.to_datetime(s, utc=True)
ist = utc.dt.tz_convert("Asia/Kolkata")
print(pd.DataFrame({"utc": utc.dt.strftime("%d %b %H:%M"),
                    "ist": ist.dt.strftime("%d %b %H:%M"),
                    "mahina_utc": utc.dt.month,
                    "mahina_ist": ist.dt.month}))
print(ist.dt.tz_localize(None).dtype)          # zone hata diya
```

**Business day** aur chhuttiyan, aur India ka financial year:

```ml
import numpy as np
import pandas as pd

chhutti = ["2026-01-26"]
din = pd.bdate_range("2026-01-23", "2026-01-28", freq="C",
                     holidays=chhutti)
print("kaam ke din:", din.strftime("%a %d").tolist())
print("3 kaam ke din baad:",
      (pd.Timestamp("2026-01-23")
       + pd.offsets.CustomBusinessDay(3, holidays=chhutti)).date())
t = pd.Series(pd.to_datetime(["2026-03-31", "2026-04-01"]))
fy = t.dt.year - np.where(t.dt.month < 4, 1, 0)
print("FY:", (fy.astype("str") + "-"
              + ((fy + 1) % 100).astype("str").str.zfill(2)).tolist())
print("FY quarter:", t.dt.to_period("Q-MAR").astype("str").tolist())
```

### Line by line
- `day_of_week` 0 = Monday, 6 = Sunday. Purane code mein `dayofweek` milega, Pandas 3 use hatane ki warning deta hai.
- Pehla order 2 din 16 ghante mein pahuncha. `.dt.days` ne sirf 2 diya, poora sach `ghante` mein hai: 64.
- 31 January + 30 din = 2 March, par + 1 mahina = 28 February. Subscription aur EMI mein yeh farak jhagda karwata hai.
- `resample("D")` ne woh din bhi 0 ke saath diye jab bikri nahi hui. `groupby("tareekh")` unhe gayab kar deta. Average roz ki bikri mein farak padta hai.
- `W` ka hafta Sunday ko khatam hota hai. Label mein aakhri din dikhta hai. Pehla hafta 1 se 4 January, sirf 4 din ka: adhoora.
- `"M"` aur `"H"` ab error dete hain. `"ME"` aur `"h"` likho.
- `rolling(7)` pehle 6 din `NaN`. 7 din ki khidki weekend ka utaar-chadhaav barabar kar deti hai.
- `shift(7)` = pichhle hafte ka **wahi din**. Sunday ko Sunday se milao, Saturday se nahi. Par yeh tabhi sahi jab har din ki row ho, isliye pehle `resample("D")`.
- UTC mein 31 January raat 20:15 India mein 1 February hai. Mahine ka hisaab zone badle bina kiya to bill galat mahine mein chala jaata hai.
- `Q-MAR` = financial year March mein khatam. 31 March `2026Q4`, 1 April `2027Q1`. Pandas saal ko us saal se bulata hai jisme woh **khatam** hota hai.

### Galti mat karna
Adhoore mahine ko poore se milana. Aaj 10 tareekh hai aur report bolti hai "is mahine bikri 73% gir gayi!" Mahina abhi khatam hi nahi hua. Ya to aakhri adhoora mahina hatao, ya dono mahino ke pehle 10 din milao:

```ml
import pandas as pd
from chaipoint import bikri

d = bikri()
d = d[d["tareekh"] <= "2026-06-10"]              # aaj 10 June maano
m = d.groupby(d["tareekh"].dt.to_period("M"))["rakam"].sum()
print("galat:", f"{m['2026-06'] / m['2026-05'] - 1:.0%}")
p = d[d["tareekh"].dt.day <= 10]
m = p.groupby(p["tareekh"].dt.to_period("M"))["rakam"].sum()
print("sahi :", f"{m['2026-06'] / m['2026-05'] - 1:.0%}")
```

### Yaad rakho
Format batao, zone jaano, adhoora mahina alag rakho. Har din ki row chahiye to `resample`.

### Practice
Q8.1 `bikri()` mein kis hafte ke din ki **ek din ki average** bikri sabse zyada hai? (Kul nahi, average.)
Q8.2 Har dukaan ki mahine wise bikri aur pichhle mahine se percent badlaav.
Q8.3 Grahak 74 ke do lagataar bill ke beech average kitne din ka farak hai?
Q8.4 Bill 25 February 2026 ko bana, "15 kaam ke din mein paisa". Kis tareekh tak? 4 March ki chhutti maano.
Q8.5 Dukaan 22:00 se 02:00 bhi khuli rehti hai. "2026-01-06 01:15" ka bill kis din ki bikri hai? Column `dukaan_din` banao, jisme din subah 5 baje badalta hai.

## Revision Test 2

R2.1 `umar` 30% khaali hai. Bharne se pehle kaunse 3 sawaal poochoge?
R2.2 `df["x"].fillna(0, inplace=True)` chalaya, phir bhi `isna().sum()` wahi. Kyun?
R2.3 `drop_duplicates()` ke baad bhi ek grahak do baar hai. Do wajah batao.
R2.4 `to_numeric(errors="coerce")` ke baad kul bikri 8% kam. Agla kadam?
R2.5 `["1/2/2026", "13/2/2026"]`: pehli tareekh 1 February hai ya 2 January? Code kaise likhoge?
R2.6 Text column `["10 kg", "500 g", "2 kg"]` ko kilo ke number mein badlo.
R2.7 Roz ki bikri mein kuch din gayab hain. `rolling(7)` aur `rolling("7D")` mein kya farak padega?
R2.8 `category` kab nuksaan karti hai?

## Project 2: Tiffin service ki gandi register

**Goal:** Ek tiffin service ki 200 row ki gandi file ko saaf karo, har badlaav ki ginti likho (cleaning log), aur saaf data Parquet mein rakho.

**Kaise dikhega:**

```text
kadam                      pehle  baad  kya hua
column ke naam               200   200  ...
poora dohraav                200   ...  ...
...
khaali bache: ...
Mahine ki kamai: ...
Sabse zyada din wala grahak: ...
```

**Niyam:**

- Gandi file is code se banao:

```ml norun
import numpy as np
import pandas as pd

def gandi_file(path="tiffin.csv", seed=8):
    r = np.random.default_rng(seed)
    n = 190
    din = pd.to_datetime("2026-01-01") + pd.to_timedelta(
        np.sort(r.integers(0, 90, n)), unit="D")
    naam = r.choice(["Riya Sharma", "riya  sharma", "AMAN Verma",
                     "Aman Verma ", "Zoya Khan", "Dev"], n)
    d = pd.DataFrame({
        " Tareekh": np.where(r.random(n) < .4, din.strftime("%d/%m/%Y"),
                             din.strftime("%Y-%m-%d")),
        "Grahak Naam": naam,
        "Phone ": r.choice(["+91 98765 43210", "09812345678",
                            "9900112233", "12345"], n),
        "Tiffin": r.choice(["1", "2", "3", "ek", "2 "], n),
        "Rakam": r.choice(["Rs 90", "180", "1,170", "Rs.270", "", "-"],
                          n, p=[.3, .3, .05, .2, .1, .05])})
    d = pd.concat([d, d.sample(10, random_state=1)])
    d.to_csv(path, index=False)
```

- Kachchi file kabhi mat badlo.
- Ek tiffin Rs 90 ka hai. Khaali rakam isi se bharo, aur `rakam_bhari` naam ka nishaan column rakho.
- Rakam `tiffin * 90` se na mile to row hatao mat, `shak` column mein `True` likho.
- Har kadam ek function, aur log mein ek line. Jo value na bani uski list dikhao.

**Steps:**

1. Sab text ki tarah padho (`dtype="str"`), taaki kuch chup-chaap na badle.
2. Column ke naam, dohraav, naam ki istri.
3. Tareekh do format, alag-alag.
4. Tiffin aur rakam number mein. "ek" = 1.
5. Phone jaancho: `phone_theek`.
6. Mahine ki kamai aur grahak ki ginti nikaalo. Parquet mein save, wapas padh kar milao.

**Extra challenge:** Ek hi grahak ke ek hi din do bill hain kya? Unhe dhoondo aur batao ki yeh dohraav hai ya sach. Kya sirf data dekh kar pata chal sakta hai?
