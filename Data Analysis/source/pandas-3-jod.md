# Part 3: Jodna aur ginna

## 9. Groupby: mithai ke dher

### Kahani
Shaadi ke baad 200 lifafe bache the. Dadi ne kaha "pehle rishte ke hisaab se dher lagao: mama ki taraf, chacha ki taraf, dost. Phir har dher gino. Phir ek kaagaz par teeno ka jod likho." Teen kadam: **baanto, hisaab karo, jodo**. Boss ka lagbhag har sawaal, "dukaan wise", "mahine wise", "cheez wise", isi teen kadam se banta hai.

### Matlab kya hai
- **groupby** = dher banao. **Key** = kis baat se dher bane.
- **agg** = har dher ka ek jawab. **Named agg** = jawab wale column ka naam khud rakho.
- **transform** = dher ka jawab, par har row ke saamne. Row utni hi rehti hain.
- **filter** = poora dher rakho ya phenko.
- **size** = kitni row (khaali bhi). **count** = kitni **bhari** value.
- **nunique** = kitni alag value.
- **observed** = category mein jo dher khaali hain, woh dikhein ya nahi.

| Kaam | Row kitni bachti hain | Sawaal |
|---|---|---|
| `agg` | har dher ki ek | "dukaan wise kul?" |
| `transform` | sab | "is bill ka dukaan mein kitna hissa?" |
| `filter` | chune hue dher ki sab | "sirf bade grahakon ke bill" |

### Code
```ml
from chaipoint import bikri

d = bikri()
print(d.groupby("dukaan")["rakam"].sum())
r = d.groupby("dukaan", as_index=False).agg(
    bill=("bill", "size"),
    grahak=("grahak", "nunique"),
    kul=("rakam", "sum"),
    ausat=("rakam", "mean"),
    sabse_bada=("rakam", "max"),
).round(1)
print(r)
```

**Do key**, aur hissa:

```ml
from chaipoint import bikri

d = bikri()
g = (d.groupby(["dukaan", "payment"])["rakam"].sum()
     .rename("kul").reset_index())
g["hissa %"] = (g["kul"] / g.groupby("dukaan")["kul"].transform("sum")
                * 100).round(1)
print(g)
print("jaanch:", g.groupby("dukaan")["hissa %"].sum().round().to_dict())
```

**transform**: har row ko apne dher se milao. **filter**: poora dher chuno.

```ml
from chaipoint import bikri

d = bikri()
d["cheez_avg"] = d.groupby("cheez")["kitne"].transform("mean").round(2)
d["avg_se_zyada"] = d["kitne"] > d["cheez_avg"]
print(d[["cheez", "kitne", "cheez_avg", "avg_se_zyada"]].head(3))

pakke = d.groupby("grahak").filter(lambda t: len(t) >= 20)
print("20+ bill wale grahak:", pakke["grahak"].nunique(),
      "| unke bill:", len(pakke), "| unki rakam:",
      f"{pakke['rakam'].sum() / d['rakam'].sum():.0%}")
```

**size, count, aur gayab dher**. Yahan log aksar galat ginte hain:

```ml
import pandas as pd

d = pd.DataFrame({"dukaan": ["A", "A", "B", None],
                  "rating": [5, None, 4, 3]})
print(d.groupby("dukaan")["rating"].agg(["size", "count", "mean"]))
print("khaali key ke saath:",
      d.groupby("dukaan", dropna=False).size().to_dict())

s = pd.Series(["S", "M", "S"], dtype=pd.CategoricalDtype(["S", "M", "L"]))
t = pd.DataFrame({"size": s, "n": [2, 1, 4]})
print("observed=True :", t.groupby("size")["n"].sum().to_dict())
print("observed=False:",
      t.groupby("size", observed=False)["n"].sum().to_dict())
```

Apna function, aur ek hi column par kai kaam:

```ml
from chaipoint import bikri

d = bikri()

def p90(s):
    return s.quantile(0.9)

print(d.groupby("dukaan")["rakam"].agg(["median", p90, "max"]))
upi = d.groupby("dukaan")["payment"].agg(lambda s: (s == "UPI").mean())
print("UPI hissa:", upi.round(2).to_dict())
tez = (d["payment"] == "UPI").groupby(d["dukaan"]).mean()
print("bina lambda:", tez.round(2).to_dict())
```

### Line by line
- `agg(naya_naam=("column", "kaam"))` likho. Purane code mein `agg({"rakam": ["sum", "mean"]})` milta hai, jisse do manzil wale column ban jaate hain aur baad mein sir dard.
- `as_index=False` se `dukaan` aam column raha, index nahi bana. Excel mein bhejna ho to yahi chahiye.
- Hissa nikaalte waqt `transform("sum")` ne har row ke saamne **us dukaan ka** jod rakha. Seedha `.sum()` se bhaag dete to poori company ka hissa aata. Dono sahi sawaal hain, bas alag.
- `filter` ke andar har dher ek chhoti table hai. Lambda ek baar har dher par chalta hai, isliye lakhon dher ho to `transform("size") >= 20` se chhaanto, wahi natija.
- A dukaan: `size` 2, `count` 1, kyunki ek rating khaali thi. "Kitne bill" ke liye `size`, "kitni rating mili" ke liye `count`.
- Khaali key wali row default mein **gayab** ho gayi! Isliye groupby ka jod poore jod se kam aa sakta hai. `dropna=False` lagao.
- `L` size kabhi nahi bika. `observed=False` ne use 0 ke saath dikhaya. Pandas 3 mein default `True` hai, Pandas 2 mein `False` tha. Purani report ki row achanak kam ho jaayein to yahi wajah ho sakti hai.
- `(shart).groupby(...).mean()` hissa nikaalne ka saaf tareeka hai, lambda ki zaroorat nahi.

### Galti mat karna
Average ka average. Har dukaan ka average nikaal kar unka average lena "poori company ka average" nahi hai:

```ml
from chaipoint import bikri

d = bikri()
print("average ka average:",
      d.groupby("dukaan")["rakam"].mean().mean().round(2))
print("sahi average      :", d["rakam"].mean().round(2))
```

Yahan farak chhota hai kyunki dukaanein milti-julti hain. Ek dukaan ke 5 bill aur doosri ke 5000 ho to farak bada hoga. Upar ka number banana ho to hamesha kachche data se banao.

Groupby ke baad ek aadat: `r["kul"].sum() == d["rakam"].sum()` jaancho.

### Yaad rakho
`agg` chhota karta hai, `transform` utna hi rakhta hai. Khaali key gayab hoti hai. Jod milao.

### Practice
Q9.1 Har cheez ki kul ginti (`kitne`), kul rakam, aur kul rakam mein percent hissa, bade se chhote.
Q9.2 Har dukaan ka sabse zyada bikne wala cheez (rakam se).
Q9.3 Har mahine kitne alag grahak aaye, aur per grahak average kharch?
Q9.4 Har grahak ka kul, bill ki ginti, pehla aur aakhri din. Sabse zyada kharch wale 5.
Q9.5 Sirf un dukaanon ke bill rakho jinka average bill Rs 64 se upar hai: `filter` se, aur `transform` se.

## 10. Merge, join, concat: rishtedaar milao

### Kahani
Ek register mein baarat ke log hain, doosre mein unke khaane ki pasand. Dono mein naam hai. Naam milakar ek list banani hai. Kuch log pasand wale register mein nahi hain. Ek naam "Rahul" dono taraf do-do baar hai, to chaar jodi ban gayi aur paneer ki 4 plate zyada order ho gayi. Table jodna aasaan hai. **Sahi** jodna hunar hai.

### Matlab kya hai
- **merge** = do table ko common column (**key**) se bagal mein jodo.
- **concat** = ek jaisi table ko neeche-neeche chipkao.
- **join** = index se merge ka chhota roop.
- **anti join** = pehli table ki woh row jinka doosri mein koi nahi.
- **Grain** = "ek row ka matlab kya hai?" Merge se pehle dono ka grain pata hona chahiye.
- **Row explosion** = key dono taraf dohrayi hui, to row guna ho jaati hain.
- **validate** = "yeh rishta one-to-one / many-to-one hona chahiye", warna error.
- **indicator** = har row kahan se aayi.
- **merge_asof** = theek barabar na mile to **pichhla sabse paas** wala.

| `how` | Kya bachta hai | Kab |
|---|---|---|
| `left` | baayin table poori | sabse zyada kaam ka |
| `inner` | jo dono mein | jab pakka ho ki baaki nahi chahiye |
| `outer` | dono ka sab | do system ka milaan |
| `left_anti` | baayin ke woh jo daayin mein nahi | gayab dhoondna |

### Code
Bill ke saath manager jodo. Pehle hi `validate` aur `indicator`:

```ml
from chaipoint import bikri, dukaanein

d, k = bikri(), dukaanein()
j = d.merge(k, on="dukaan", how="left", validate="many_to_one",
            indicator=True)
print("row pehle, baad:", len(d), len(j))
print(j["_merge"].value_counts().to_dict())
print(j.groupby("manager")["rakam"].sum())
```

Chaar `how` ek saath dekho:

```ml
import pandas as pd

a = pd.DataFrame({"id": [1, 2, 3], "naam": ["Riya", "Aman", "Zoya"]})
b = pd.DataFrame({"id": [2, 3, 4], "thali": ["veg", "jain", "veg"]})
for how in ("inner", "left", "outer", "left_anti"):
    print(how)
    print(a.merge(b, on="id", how=how).to_string(index=False))
```

**Row explosion**: bina error ke paisa badh gaya.

```ml
import pandas as pd

bill = pd.DataFrame({"grahak": [1, 1, 2], "rs": [100, 50, 70]})
phone = pd.DataFrame({"grahak": [1, 1, 2],              # 1 ke do phone
                      "phone": ["98..", "99..", "97.."]})
j = bill.merge(phone, on="grahak", how="left")
print(j)
print("asli Rs", bill["rs"].sum(), "| merge ke baad Rs", j["rs"].sum())
try:
    bill.merge(phone, on="grahak", validate="many_to_one")
except pd.errors.MergeError as e:
    print("validate:", str(e).split("\n")[0])
ek = phone.drop_duplicates("grahak")                    # pehle ek banao
print("theek:", bill.merge(ek, on="grahak")["rs"].sum())
```

Key ke naam alag, aur do column ke naam same:

```ml
import pandas as pd

jan = pd.DataFrame({"dukaan": ["A", "B"], "kul": [100, 80]})
feb = pd.DataFrame({"naam": ["A", "B"], "kul": [120, 60]})
j = jan.merge(feb, left_on="dukaan", right_on="naam",
              suffixes=("_jan", "_feb")).drop(columns="naam")
j["farak"] = j["kul_feb"] - j["kul_jan"]
print(j)
```

**concat**: 3 mahine ki file neeche-neeche:

```ml
import pandas as pd

m = {"jan": pd.DataFrame({"bill": [1, 2], "rs": [50, 60]}),
     "feb": pd.DataFrame({"bill": [3], "Rs": [70]})}       # naam alag!
s = pd.concat(m, names=["mahina", "x"]).reset_index("mahina")
print(s)
m["feb"] = m["feb"].rename(columns=str.lower)
theek = pd.concat(m.values(), ignore_index=True)
print("theek:", theek.shape, "| khaali:", theek.isna().sum().sum())
```

**merge_asof**: us din ka daam kya tha? Daam har din nahi badalta:

```ml
import pandas as pd

bill = pd.DataFrame({"din": pd.to_datetime(["2026-01-05", "2026-02-10",
                                            "2026-03-01"]), "kg": [2, 1, 3]})
rate = pd.DataFrame({"din": pd.to_datetime(["2026-01-01", "2026-02-01",
                                            "2026-02-20"]),
                     "daam": [40, 45, 50]})
j = pd.merge_asof(bill, rate, on="din")        # dono din se sorted
j["rs"] = j["kg"] * j["daam"]
print(j)
```

### Line by line
- Merge se pehle 1200, baad mein 1200. `many_to_one` ka matlab: baayin mein ek dukaan bahut baar, daayin mein ek hi baar. Yeh analyst ka sabse aam rishta hai.
- `left_anti` mein sirf Riya: uski thali ka pata nahi. Pandas 3 mein yeh naya hai. Purane mein `indicator=True` laga kar `_merge == "left_only"` chhaantte the.
- Grahak 1 ke 2 bill x 2 phone = 4 row. Rs 220 se 370 ho gaya. Koi error nahi aata. `validate` ne turant pakda.
- Theek karne ka tareeka: daayin table ko pehle key par ek row wala banao. "Kaunsa phone rakhna hai" yeh business ka sawaal hai.
- `suffixes` na do to `kul_x`, `kul_y` banta hai, jo ek hafte baad kisi ko yaad nahi rehta.
- `concat` ne `rs` aur `Rs` ko do column bana diya aur khaali khaane aa gaye. Jodne se pehle dekho ki sab file ke column same hain: `{k: list(v) for k, v in m.items()}`.
- `merge_asof` ne 10 February ke liye 1 February wala daam liya. Bilkul barabar tareekh nahi thi, to pichhla sabse paas. Dono table ka sorted hona zaroori hai.
- `join` index par kaam karta hai: `d.join(k.set_index("dukaan"), on="dukaan")`. Merge aata hai to alag se yaad karne ki zaroorat nahi.

### Galti mat karna
Do key ka type alag hona. Ek file mein `id` number, doosri mein text:

```ml fail
import pandas as pd
a = pd.DataFrame({"id": [1, 2], "x": [5, 6]})
b = pd.DataFrame({"id": ["1", "2"], "y": [7, 8]})
a.merge(b, on="id")
```

Yahan kam se kam error aaya. Zyada khatarnaak: dono text, par ek mein `"Pune "` hai. Tab error nahi, bas khaali khaane aate hain. Merge ke baad yeh teen jaanch hamesha: row ki ginti, paise ka jod, aur kitne nahi mile.

### Yaad rakho
Grain dekho, `how="left"`, `validate="many_to_one"`, phir row aur paisa milao.

### Practice
Q10.1 `dukaanein()` mein kaunsi dukaan ki koi bikri nahi? `left_anti` se.
Q10.2 Har dukaan ka munafa: bikri ka 45% minus 6 mahine ka kiraya. Airport bhi dikhna chahiye.
Q10.3 `jodo(a, b, on)` function likho jo left merge kare, row badhne par error de, aur nahi mili row ka percent print kare.
Q10.4 Kal ki aur aaj ki price list se batao: naya saaman, hata hua, daam badla. (`outer` + `indicator`.)
Q10.5 Offer table: `shuru`, `khatam`, `naam`. Har bill par us din ka offer lagao, `merge_asof` se. Offer khatam ho gaya ho to khaali.

## 11. Pivot aur melt: lambi list, chaudi table

### Kahani
Dudhwale ki diary mein likha hai: "1 tareekh, Sharma, 2 litre. 1 tareekh, Khan, 1 litre..." Bahut lambi list. Dadi ne calendar banaya: row mein ghar, column mein tareekh, khaane mein litre. Ab ek nazar mein dikhta hai kisne kab nahi liya. Computer ko lambi list pasand hai, insaan ko chaudi table. Tumhe dono ke beech aana-jaana aana chahiye.

### Matlab kya hai
- **Long (lambi)** = har baat ek row. **Wide (chaudi)** = ek baat ki value column mein phaili hui.
- **Tidy data** = har row ek observation, har column ek baat, har khaane mein ek value.
- **pivot_table** = lambi se chaudi, saath mein hisaab. Excel ka pivot table yahi hai.
- **pivot** = bas ghumana, bina hisaab. Dohraav ho to error.
- **crosstab** = do column ki ginti ki table.
- **melt** = chaudi se lambi.
- **stack / unstack** = index ki manzil ko column mein, ya wapas.
- **MultiIndex** = ek se zyada manzil wala index.

### Code
```ml
from chaipoint import bikri

d = bikri()
d["mahina"] = d["tareekh"].dt.strftime("%m-%b")
p = d.pivot_table(index="cheez", columns="dukaan", values="rakam",
                  aggfunc="sum", fill_value=0, margins=True,
                  margins_name="Kul")
print(p)
q = d.pivot_table(index="mahina", values=["rakam", "bill"],
                  aggfunc={"rakam": "sum", "bill": "count"})
print(q.head(2))
```

**crosstab**: ginti aur hissa.

```ml
import pandas as pd
from chaipoint import bikri

d = bikri()
print(pd.crosstab(d["dukaan"], d["payment"]))
print((pd.crosstab(d["dukaan"], d["payment"], normalize="index") * 100)
      .round(1))
```

**melt**: Excel wali chaudi table ko lambi banao. Yeh safai ka roz ka kaam hai:

```ml
import pandas as pd

chaudi = pd.DataFrame({"naam": ["Riya", "Aman"], "class": ["5A", "5B"],
                       "Jan": [22, 18], "Feb": [20, None],
                       "Mar": [24, 21]})
lambi = chaudi.melt(id_vars=["naam", "class"], var_name="mahina",
                    value_name="haaziri")
print(lambi)
print(lambi.dropna().groupby("naam")["haaziri"].mean())
wapas = lambi.pivot(index=["naam", "class"], columns="mahina",
                    values="haaziri")[["Jan", "Feb", "Mar"]].reset_index()
print(wapas.columns.tolist())
```

Column ke naam mein **do baatein** chhupi hon:

```ml
import pandas as pd

d = pd.DataFrame({"dukaan": ["A", "B"], "bikri_2025": [100, 80],
                  "bikri_2026": [130, 70], "kharch_2025": [60, 50],
                  "kharch_2026": [90, 40]})
t = d.melt(id_vars="dukaan")
t[["kya", "saal"]] = t["variable"].str.split("_", expand=True)
saaf = t.pivot(index=["dukaan", "saal"], columns="kya",
               values="value").reset_index()
saaf["munafa"] = saaf["bikri"] - saaf["kharch"]
print(saaf)
```

**MultiIndex** aur **unstack**:

```ml
from chaipoint import bikri

d = bikri()
g = d.groupby(["dukaan", "payment"])["rakam"].agg(["sum", "size"])
print(g.head(4))
print(g.loc[("College", "UPI"), "sum"], "|",
      g.xs("Card", level="payment")["size"].to_dict())
u = g.unstack("payment")
print(u.columns.tolist()[:3])
u.columns = [f"{a}_{b}" for a, b in u.columns]       # seedha naam
print(u.reset_index().iloc[:, :4])
```

### Line by line
- `pivot_table` mein chaar baatein: row kya, column kya, value kya, hisaab kya. `aggfunc` na do to **mean** lagta hai, sum nahi. Yeh Excel se alag hai, aur chup-chaap galti karwata hai.
- `margins=True` se "Kul" wali row aur column. Pivot ka kul kachche jod se milao.
- `crosstab` ka `normalize="index"` har row ko 100 banata hai. `"columns"` har column ko.
- Do sawaal alag hain: "Station ke kitne bill UPI hain" (index) aur "UPI ke kitne bill Station ke hain" (columns). Table ke title mein likho kaunsa hai.
- `melt` mein `id_vars` = jo waise hi rahein. Baaki sab column neeche aa gaye. 2 row x 3 mahine = 6 row.
- `strftime("%m-%b")` se `01-Jan` bana, taaki kram sahi rahe. Sirf `Jan` likhte to Apr sabse pehle aata.
- `pivot` ne wapas chaudi ki. Column A-Z kram mein aate hain, isliye `[["Jan", "Feb", "Mar"]]` se kram theek kiya.
- MultiIndex se value `("College", "UPI")` jaisi jodi se milti hai. `xs` ek manzil kaat kar deta hai.
- `unstack` ke baad column do manzil ke ho jaate hain. Seedha naam bana do, warna Excel aur baaki log pareshan honge.

### Galti mat karna
`pivot` lagaya aur error aaya, to jaldi mein `pivot_table` laga diya:

```ml
import pandas as pd

d = pd.DataFrame({"naam": ["Riya", "Riya", "Aman"],
                  "vishay": ["Maths", "Maths", "Maths"],
                  "marks": [80, 40, 70]})
try:
    d.pivot(index="naam", columns="vishay", values="marks")
except ValueError as e:
    print("pivot:", e)
print(d.pivot_table(index="naam", columns="vishay", values="marks"))
print(d[d.duplicated(["naam", "vishay"], keep=False)])
```

Riya ko 60 mil gaya, jo kisi test mein nahi tha! `pivot` ka error tumhe bata raha tha ki Riya do baar hai. Pehle poochho kyun, phir hisaab chuno.

### Yaad rakho
Kaam lambi table par karo, dikhao chaudi. `pivot_table` mein `aggfunc` hamesha likho.

### Practice
Q11.1 Row mein hafte ka din, column mein dukaan, khaane mein **bill ki ginti**. Din Monday se Sunday kram mein.
Q11.2 Har cheez ka har mahine mein hissa (percent, column ka jod 100).
Q11.3 Excel table: `naam, Maths_T1, Maths_T2, Hindi_T1, Hindi_T2`. Ise tidy banao: naam, vishay, test, marks.
Q11.4 `groupby(["dukaan", "cheez"])["rakam"].sum()` ko `unstack` aur `pivot_table` dono se chaudi karo. Same hai?
Q11.5 Haaziri ki lambi table mein sirf aane wale din likhe hain. Kaunsa bachcha kis din **nahi** aaya, kaise nikaaloge?

## 12. Window: apne aas-paas dekho

### Kahani
Race khatam hui. Riya ko sirf apna time nahi chahiye. Use jaanna hai: main kaunse number par thi, mere aage wale se kitni peeche thi, aur ab tak meri team ka kul kya hai. Iske liye race ko dabana nahi hai, har runner ko apni row chahiye, saath mein aas-paas ka hisaab. Isi ko **window** kehte hain: har row apni khidki se bahar dekhti hai.

### Matlab kya hai
- **Window** = har row ke liye, uske aas-paas ki row ka hisaab. Row kam nahi hoti.
- **rank** = kaunsa number. `min`, `dense`, `first`: barabari ke alag niyam.
- **cumsum per group** = har group mein ab tak ka jod.
- **shift / diff per group** = apne group ki pichhli row.
- **rolling per group** = apne group ki pichhli kuch row.
- **cumcount** = group mein yeh kaunsi row hai (0 se).
- **first / last** = group ki pehli aur aakhri value.
- **Streak** = lagataar kitni baar.

| `method` | 90, 80, 80, 70 ka rank | SQL mein |
|---|---|---|
| `min` | 1, 2, 2, 4 | RANK |
| `dense` | 1, 2, 2, 3 | DENSE_RANK |
| `first` | 1, 2, 3, 4 | ROW_NUMBER |

### Code
```ml
import pandas as pd

r = pd.DataFrame({"team": ["Lal", "Lal", "Lal", "Neel", "Neel"],
                  "naam": ["Riya", "Aman", "Dev", "Zoya", "Isha"],
                  "ank": [90, 80, 80, 95, 70]})
g = r.groupby("team")["ank"]
r["min"] = g.rank(method="min", ascending=False).astype(int)
r["dense"] = g.rank(method="dense", ascending=False).astype(int)
r["first"] = g.rank(method="first", ascending=False).astype(int)
r["top se peeche"] = g.transform("max") - r["ank"]
print(r)
```

**Top n har group mein.** Interview ka sabse aam sawaal, teen tareeke:

```ml
from chaipoint import bikri

d = bikri()
g = (d.groupby(["dukaan", "cheez"], as_index=False)["rakam"].sum()
     .sort_values(["dukaan", "rakam"], ascending=[True, False]))
print(g.groupby("dukaan").head(2))
g["no"] = g.groupby("dukaan")["rakam"].rank(method="min",
                                            ascending=False)
print("rank se  :", g[g["no"] <= 2]["cheez"].tolist())
g["n"] = g.groupby("dukaan").cumcount() + 1
print("cumcount :", g[g["n"] <= 2]["cheez"].tolist())
```

**Ab tak ka jod** har dukaan mein, aur target ka percent:

```ml
from chaipoint import bikri

d = bikri()
m = (d.groupby(["dukaan", d["tareekh"].dt.month.rename("mahina")])
     ["rakam"].sum().reset_index())
g = m.groupby("dukaan")["rakam"]
m["ab_tak"] = g.cumsum()
m["pichhla"] = g.shift(1)
m["badla"] = g.diff()
m["kul ka %"] = (m["ab_tak"] / g.transform("sum") * 100).round()
print(m.head(8))
```

**Rolling per group**, sahi jagah wapas rakhna:

```ml
import pandas as pd

r = pd.DataFrame({"khiladi": ["Riya", "Aman"] * 4,
                  "match": [1, 1, 2, 2, 3, 3, 4, 4],
                  "run": [10, 50, 30, 20, 80, 0, 40, 60]})
r = r.sort_values(["khiladi", "match"])
r["avg3"] = (r.groupby("khiladi")["run"]
             .transform(lambda s: s.rolling(3).mean()).round(1))
r["career"] = (r.groupby("khiladi")["run"]
               .transform(lambda s: s.expanding().mean()).round(1))
print(r)
print(r.groupby("khiladi")["run"].agg(["first", "last"]))
```

**Streak**: lagataar kitne din haazir? Yeh trick yaad kar lo:

```ml
import pandas as pd

h = pd.DataFrame({"din": range(1, 11),
                  "aaya": [1, 1, 0, 1, 1, 1, 1, 0, 0, 1]})
naya = h["aaya"] != h["aaya"].shift()          # yahan haal badla
h["tukda"] = naya.cumsum()                     # har tukde ka number
print(h.T.to_string(header=False))
s = (h[h["aaya"] == 1].groupby("tukda")["din"]
     .agg(shuru="min", khatam="max", kitne="size"))
print(s)
print("sabse lambi streak:", s["kitne"].max(), "din")
```

### Line by line
- Teeno rank mein farak sirf barabari par hai. "Do logon ko doosra inaam" mein `min` ya `dense`? `min` mein teesra inaam kisi ko nahi, `dense` mein Dev ke baad wala teesra. Pehle niyam poochho.
- `head(2)` sabse chhota tareeka hai, par pehle sort zaroori hai. Barabari mein jo upar aaya wahi, doosra chhoot jaayega. `rank(method="min") <= 2` barabar walon ko bhi rakhta hai.
- `cumsum` group badalte hi 0 se shuru hua. Kram tareekh ka hona chahiye, warna "ab tak" ka matlab nahi.
- `shift(1)` ne har dukaan ke pehle mahine ko khaali rakha. Bina `groupby` ke `shift` karte to College ke January mein Bazaar ka June aa jaata! Yeh galti report mein dhoondna bahut mushkil hai.
- `groupby(...).rolling(3).mean()` seedha bhi chalta hai, par index do manzil ka ho jaata hai. `transform` se natija apni row par hi baithta hai.
- Streak: jab bhi haal badla, `cumsum` ek badh gaya. Lagataar same din ko ek hi number mila. Phir seedha `groupby`. SQL mein yahi "gaps and islands" kehlata hai.

### Galti mat karna
Aage ki jaankari ka istemaal. "Pichhle 3 match ka average dekh kar aaj ka andaza" mein aaj ka match shaamil nahi hona chahiye:

```ml
import pandas as pd

run = pd.Series([10, 30, 80, 40])
print(pd.DataFrame({
    "run": run,
    "aaj shaamil": run.rolling(3, min_periods=1).mean().round(1),
    "sirf pehle ke": run.shift(1).rolling(3, min_periods=1)
                        .mean().round(1)}))
```

Report mein pehla theek hai ("form kaisi hai"). Andaza lagane mein doosra. ML mein is galti ko **leakage** kehte hain.

### Yaad rakho
Sort karo, group karo, phir window. Barabari ka niyam pehle poochho.

### Practice
Q12.1 Har grahak ka sabse bada bill, poori row ke saath. Barabari mein sabse naya.
Q12.2 Har mahine top 3 grahak (kul rakam se), rank ke saath, barabari dono ko.
Q12.3 Har dukaan mein roz ki bikri ka 7 din ka rolling average. Jis din bikri nahi, woh din bhi gina jaaye.
Q12.4 Har grahak ke lagataar bill ke beech sabse lamba gap kitna? Kaunse 3 grahak sabse lambe samay gayab rahe?
Q12.5 Match ke natije `W W L W W W L` hain. Sabse lambi jeet ki streak, aur abhi chal rahi streak batao.

## Revision Test 3

R3.1 `agg`, `transform`, `filter`: 100 row, 4 group. Teeno ke baad kitni row? (filter mein 2 group paas hue, 60 row.)
R3.2 `df.groupby("shehar")["rs"].sum().sum()` poore `df["rs"].sum()` se kam hai. Kyun?
R3.3 orders (5000 row) ko grahak se left merge kiya, 5230 row aayi. Kya hua? Do line ka code jo pakde.
R3.4 `inner` merge ke baad bikri 6% kam. Un grahakon ko kaise dhoondoge?
R3.5 `pivot_table` ne bikri ki jagah ajeeb chhote number diye. Kya bhool gaye?
R3.6 Har class ke top 2 bachche, barabari wale bhi. Ek chain.
R3.7 Har dukaan ka "is mahine minus pichhla mahina" nikaalna hai. `groupby` ke bina `diff()` kyun galat?
R3.8 12 sheet, har ek mein row = saaman, column = 31 din. Is data ko kaam ka kaise banaoge? Kadam likho.

## Project 3: Gully Cricket League ka scoreboard

**Goal:** 4 team, 12 khiladi, 30 match ke lambe data se poori league ki report: points table, top scorer, form, streak, aur "kaunsa khiladi kis maidan ka raja".

**Kaise dikhega:**

```text
jaanch: paari ... row, bina team ke ..., dohraav ...
1. Points table
team  khele jeete ... points
2. Orange cap: har team ke top 2
3. Form: aakhri 5 paari ka average vs poora
4. Maidan ka raja (pivot)
5. Sabse lambi 30+ streak: ...
6. Kis din orange cap kiske sar thi: ...
```

**Niyam:**

- Data maker:

```ml norun
import numpy as np
import pandas as pd

def league(seed=21):
    r = np.random.default_rng(seed)
    khiladi = pd.DataFrame({
        "khiladi": ["Riya", "Aman", "Zoya", "Dev", "Isha", "Kabir",
                    "Meera", "Arjun", "Tara", "Neel", "Sana", "Om"],
        "team": np.repeat(["Sher", "Baaz", "Cheeta", "Hathi"], 3)})
    teams, rows, match = ["Sher", "Baaz", "Cheeta", "Hathi"], [], []
    for m in range(1, 31):
        a, b = r.choice(teams, 2, replace=False)
        din = pd.Timestamp("2026-02-01") + pd.Timedelta(days=m)
        match.append((m, din, r.choice(["Nehru Park", "Station Ground"]),
                      a, b))
        for t in (a, b):
            for k in khiladi.loc[khiladi["team"] == t, "khiladi"]:
                rows.append((m, k, int(r.gamma(2, 15))))
    paari = pd.DataFrame(rows, columns=["match", "khiladi", "run"])
    paari = pd.concat([paari, paari.iloc[[3, 40]]], ignore_index=True)
    match = pd.DataFrame(match, columns=["match", "din", "maidan",
                                         "team1", "team2"])
    return khiladi, match, paari
```

- Do paari dohrayi hui hain, pehle hatao. Har merge mein `validate`.
- Team ka score = uske 3 khiladi ka jod. Jeet 2 point, barabar 1.
- Har kadam ke baad kul run ka jod wahi rahe (`assert`).
- Loop nahi. Sab groupby, merge, pivot aur window se.

**Steps:**

1. Paari + khiladi + match jodo. Ek saaf lambi table.
2. Match aur team par jod, phir usi match ki doosri team ka score saamne lao (`transform`).
3. Points table.
4. Top 2, form (rolling 5), pivot, streak.
5. Orange cap: har khiladi ka `cumsum`, phir har match ke baad sabse aage kaun.

**Extra challenge:** Net farak (apne run minus saamne wale ke) se points table ki barabari todo. Aur batao: kya koi khiladi sirf ek maidan par achha khelta hai, ya yeh kismat ho sakti hai? Kitni paari dekh kar bol rahe ho?
