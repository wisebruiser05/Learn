# Part 2: Excel

## Excel ko Python se kaise chalayenge

Is part mein formule asli Excel ke hain. Book banane wale computer par Excel nahi hai, isliye hum formule `openpyxl` se file mein likhte hain aur `formulas` library se ginwate hain. Phir wahi number pandas se milate hain. Yeh sirf seekhne ka tareeka nahi: automatic report ki jaanch bhi aise hi hoti hai.

Yeh chhoti kit ek baar bana lo. `sheet()` DataFrame ko sheet mein likhta hai, `gino()` formule gin kar jawab deta hai:

```python lib=excelkit.py
"""Excel file banao, aur formule bina Excel ke ginwao."""
import formulas
from openpyxl import Workbook


def sheet(wb, naam, df):
    """DataFrame ko sheet mein likho, pehli row header."""
    ws = wb.create_sheet(naam)
    ws.append(list(df.columns))
    for r in df.astype(object).itertuples(index=False):
        ws.append([x.to_pydatetime() if hasattr(x, "to_pydatetime") else x
                   for x in r])
    return ws


def nayi():
    wb = Workbook()
    wb.remove(wb.active)
    return wb


def saada(x):
    """numpy ke number ko seedha Python number banao."""
    if isinstance(x, (bool, str)) or not hasattr(x, "__float__"):
        return x if isinstance(x, (bool, str)) else str(x)
    x = round(float(x), 2)
    return int(x) if x.is_integer() else x


def gino(path, naam):
    """Ek sheet ke saare khaane, formule gin kar: {"B2": 14455.0, ...}"""
    hal = formulas.ExcelModel().loads(str(path)).finish().calculate()
    out = {}
    for key, v in hal.items():
        if f"]{naam.upper()}'!" not in str(key) or not hasattr(v, "value"):
            continue
        r = v.ranges[0]
        for i, row in enumerate(v.value.tolist()):
            for j, x in enumerate(row):
                col = chr(64 + r["n1"] + j)
                out[f"{col}{int(r['r1']) + i}"] = saada(x)
    return out
```

Is kit ki had hai. `formulas` library Excel ki nakal hai, Excel nahi. Woh **table ke naam wale formule** (`Orders[haal]`), pivot, slicer aur chart nahi jaanti. Aise har jagah likha hoga ki output nahi dikhaya. Jo formula yahan chala, use bhi apne Excel mein ek baar zaroor chalao.

## 5. Excel ki neev: chai ki tapri ka khaata

### Kahani
Tapri wale kaka ke khaate mein hazaar line hain: tareekh, kaun, kitni chai. Mahine ke ant mein sawaal aate hain: "Verma ji ne kitne ki pi?", "50 se upar ke kitne bill?" Kaka ek-ek line par ungli rakh kar jodte hain. Excel ka `SUMIFS` wahi ungli hai, bas thakti nahi. Aur kal nayi line judi to jawab khud badal jaata hai.

### Matlab kya hai
- **Cell reference** = khaane ka pata, jaise `B2`. Formula neeche kheencho to pata bhi khisakta hai (**relative**).
- **`$`** = taala. `$B$2` kahin nahi khisakta (**absolute**). `$B2` mein sirf column band, `B$2` mein sirf row band (**mixed**). F4 dabane se `$` lagta hai.
- **Table** (Ctrl+T) = data ko naam wali table banana. Nayi row judte hi formule, chart aur pivot usse khud shaamil kar lete hain. Formula mein `Orders[haal]` likhte ho, `D2:D5000` nahi. Ise **structured reference** kehte hain.
- **Data validation** = khaane par pehra. Sirf list wali value, ya 0 se 50 ke beech ka number.

Roz ke formule:

| Formula | Kaam |
|---|---|
| **SUMIFS**(jodo, jahan1, shart1, ...) | shart wali rakam jodo |
| **COUNTIFS**(jahan1, shart1, ...) | shart wali line gino |
| **AVERAGEIFS**(average, jahan1, shart1, ...) | shart wala average |
| **IF**(sawaal, haan, nahi) | do raaste |
| **IFERROR**(formula, warna) | error aaye to yeh dikhao |
| `TRIM`, `PROPER`, `LEFT`, `RIGHT`, `MID`, `SUBSTITUTE`, `TEXTJOIN` | text |
| `TEXT`, `EOMONTH`, `NETWORKDAYS`, `WEEKDAY` | tareekh |

Excel mein **tareekh asal mein number** hai, isliye `E2-D2` se seedhe din milte hain. Aur ek sheet mein 1,048,576 row se zyada nahi aati. Usse bada data SQL ya Power Query mein rakho.

### Code
Pehle `$` ka khel. `C2` ka formula neeche aur daayein kheenchne par kya banta hai:

```ml
from openpyxl.formula.translate import Translator

for f in ("=B2*E1", "=B2*$E$1", "=B2*E$1", "=$B2*E1"):
    t = Translator(f, origin="C2")
    print(f"{f:<10} neeche: {t.translate_formula('C3'):<10}"
          f" daayein: {t.translate_formula('D2')}")
```

Ab December 2026 ki report. `Data` sheet mein lines, `Report` sheet mein formule:

```ml
from excelkit import gino, nayi, sheet
from riyamart import bikri

b = bikri()
b = b[b["tareekh"] >= "2026-12-01"]
b = b[["order_id", "tareekh", "shehar", "category", "haal",
       "kitne", "rakam"]]
wb = nayi()
sheet(wb, "Data", b)
n = len(b) + 1                                   # aakhri row
S, C, H, R = (f"Data!${c}$2:${c}${n}" for c in "CDEG")

w = wb.create_sheet("Report")
w.append(["Shehar", "Bikri", "Line", "Average", "Bada Anaaj"])
for i, shehar in enumerate(["Jaipur", "Delhi", "Pune", "Goa"], start=2):
    w[f"A{i}"] = shehar
    w[f"B{i}"] = f'=SUMIFS({R},{S},$A{i},{H},"pahuncha")'
    w[f"C{i}"] = f'=COUNTIFS({S},$A{i},{H},"pahuncha")'
    w[f"D{i}"] = f'=IFERROR(AVERAGEIFS({R},{S},$A{i},{H},"pahuncha"),"-")'
    w[f"E{i}"] = f'=COUNTIFS({S},$A{i},{C},"Anaaj",{R},">=500")'
wb.save("dec.xlsx")

print("B2 mein:", w["B2"].value)
k = gino("dec.xlsx", "Report")
for i in range(1, 6):
    print([k[f"{c}{i}"] for c in "ABCDE"])

ok = b[b["haal"] == "pahuncha"]                  # pandas se milao
print(ok.groupby("shehar")["rakam"].agg(["sum", "size", "mean"])
      .round(2).loc[["Jaipur", "Delhi", "Pune"]].to_string())
```

Text aur tareekh. Ek row, 12 formule:

```ml
import datetime as dt
from excelkit import gino, nayi

wb = nayi()
w = wb.create_sheet("Saf")
w["A2"], w["B2"], w["C2"] = "  riya SHARMA ", "RM-2026-0042", "Rs 1,250"
w["D2"], w["E2"] = dt.datetime(2026, 11, 14), dt.datetime(2026, 12, 3)
formule = {
    "naam saaf": '=PROPER(TRIM(A2))',
    "saal (text)": '=MID(B2,4,4)',
    "saal (number)": '=VALUE(MID(B2,4,4))',
    "order number": '=RIGHT(B2,4)',
    "rakam": '=VALUE(SUBSTITUTE(SUBSTITUTE(C2,"Rs ",""),",",""))',
    "mahina": '=TEXT(D2,"yyyy-mm")',
    "mahine ka ant": '=TEXT(EOMONTH(D2,0),"dd-mm-yyyy")',
    "kitne din": '=E2-D2',
    "kaam ke din": '=NETWORKDAYS(D2,E2)',
    "hafte ka din": '=WEEKDAY(D2,2)',
    "der hui?": '=IF(E2-D2>14,"der","samay par")',
    "ek line": '=TEXTJOIN(" | ",TRUE,PROPER(TRIM(A2)),TEXT(D2,"mmm yyyy"))',
}
for i, f in enumerate(formule.values(), start=2):
    w[f"G{i}"] = f
wb.save("saf.xlsx")
k = gino("saf.xlsx", "Saf")
for i, (naam, f) in enumerate(formule.items(), start=2):
    print(f"{naam:<14}{k[f'G{i}']!r}")
```

Table aur data validation file mein aise jaate hain:

```ml
import openpyxl
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo
from excelkit import nayi, sheet
from riyamart import saaf

wb = nayi()
w = sheet(wb, "Orders", saaf()["orders"].tail(50))
t = Table(displayName="Orders", ref=f"A1:F{w.max_row}")
t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2",
                                  showRowStripes=True)
w.add_table(t)
haal = DataValidation(type="list", formula1='"pahuncha,cancel,wapas"',
                      showErrorMessage=True, errorTitle="Galat haal",
                      error="List mein se chuno")
chhoot = DataValidation(type="whole", operator="between",
                        formula1="0", formula2="50", showErrorMessage=True)
for niyam, jagah in ((haal, "D2:D51"), (chhoot, "F2:F51")):
    w.add_data_validation(niyam)
    niyam.add(jagah)
w["H1"], w["H2"] = "Pahunche", '=COUNTIFS(Orders[haal],"pahuncha")'
wb.save("orders.xlsx")

w = openpyxl.load_workbook("orders.xlsx")["Orders"]
print("table:", w.tables["Orders"].ref)
for v in w.data_validations.dataValidation:
    print("niyam:", v.sqref, v.type, v.formula1, v.formula2 or "")
print("H2   :", w["H2"].value)
```

`H2` ka jawab yahan nahi dikhaya, kyunki `formulas` table ke naam nahi samajhti. Excel mein file kholo, jawab khud aa jaayega.

### Line by line
- `=B2*$E$1` neeche gaya to `B2` khisak kar `B3` hua, `$E$1` wahin raha. GST rate ya target ek khaane mein ho to us par `$` lagao, warna doosri row khaali khaane se gunaa karegi.
- `$A2` mein sirf column band hai, taaki formula neeche aaye to `A3`, `A4` ka shehar pakde, par daayein jaane par bhi column A se na hate.
- Goa ki bikri 0 hai aur average `-`. `AVERAGEIFS` ko kuch na mile to woh `#DIV/0!` deta hai, `IFERROR` ne use sambhala.
- Excel aur pandas ke teeno number barabar hain. Naye formule ka pehla test yahi hai: kisi doosre raaste se milao.
- `MID` se nikla saal `'2026'` text hai. Usse `2026` number se milaoge to match nahi hoga. `VALUE` lagao.
- `NETWORKDAYS` ne 14 diye. Yeh shanivaar-ravivar hatata hai, par tyohaar nahi. Tyohaar ki list teesre khaane mein deni padti hai.
- `WEEKDAY(D2,2)` = 6, yani shanivaar. `2` ka matlab somvaar se ginti shuru.

**Shart likhne ke niyam:** `">=500"` poora quotes mein. Khaane se lena ho to `">="&B1`. `"Jai*"` matlab Jai se shuru. Tareekh ki shart mein `">="&DATE(2026,12,1)` likho, `"01/12/2026"` nahi, kyunki woh computer ki setting se badal jaati hai.

### Galti mat karna
- `IFERROR` har jagah mat lagao. Woh galat sheet naam ka error bhi chhupa deta hai. Pehle bina `IFERROR` ke chalao, phir sirf jaane-pehchane error ke liye lagao.
- `SUMIFS` mein sab range barabar lambi honi chahiye. `D2:D500` ke saath `A2:A400` = `#VALUE!`.
- Formula ke andar number mat chhupao: `=B2*0.18`. Rate ko naam wale khaane mein rakho. Kal rate badla to 40 jagah dhoondhna padega.
- `DATEDIF` purane Lotus ke liye rakha gaya hai, aur Microsoft khud likhta hai ki kuch haalat mein galat jawab de sakta hai. Din ke liye seedha ghatao.

**Interview mein:** aksar ek sheet dete hain aur kehte hain "Delhi ke December ke Rs 500 se bade order ka total". `SUMIFS` likho, aur phir filter laga kar neeche status bar ke Sum se milao. Milane wali aadat par number milte hain.

### Yaad rakho
Data ek sheet, formule doosri sheet. Range par `$`, aur har number doosre raaste se ek baar milao.

### Practice
Q5.1 `E2:E50` mein bikri hai aur `H1` mein GST rate. `F2` ka formula likho jo neeche kheenchne par sahi rahe. Bina `$` ke row 3 mein kya banega?
Q5.2 December ki report mein ek column jodo: COD wale pahunche order ki rakam. Pandas se milao.
Q5.3 `"INV/2026/0917"` se saal aur number alag karo, `MID` aur `RIGHT` se. Phir socho `"INV/2026/12345"` par kya tootega.
Q5.4 Order ki rakam se level: 1000 ya zyada "bada", 400 ya zyada "beech", warna "chhota". `IF` ke andar `IF` se likho, aur 1000, 999, 400, 399 par jaancho.
Q5.5 Tumhare saathi ki `SUMIFS` 0 de rahi hai par data dikh raha hai. 4 wajah likho.

## 6. Dhoondna aur naye formule: PTM ki list

### Kahani
PTM ke din teacher ke paas do kaagaz hain. Ek par roll number aur marks, doosre par roll number aur mummy ka phone. Riya ke marks kharab hain, uska phone chahiye. Teacher pehle kaagaz se roll number leti hai, doosre mein ungli neeche lati hai, phir daayein. Bas yahi `VLOOKUP` hai. Aur agar kisi ne doosre kaagaz mein beech mein ek naya column jod diya, to ungli galat khaane par rukegi.

### Matlab kya hai

| Formula | Kaise dhoondta hai | Kamzori |
|---|---|---|
| **VLOOKUP**(kya, table, kaunsa column, FALSE) | pehle column mein neeche | column ginna padta hai, baayein nahi dekh sakta |
| **INDEX** + **MATCH** | MATCH row batata hai, INDEX value deta hai | lamba likhna |
| **XLOOKUP**(kya, kahan, kya do, "nahi mila") | dono column alag-alag batao | Excel 2016 aur 2019 mein nahi |

**Exact match** = bilkul wahi. **Approximate match** = usse chhota sabse paas wala, slab ke liye kaam ka.

**Dynamic array** formule ek khaane mein likhte ho, jawab kai khaanon mein phail jaata hai. Ise **spill** kehte hain:

- **FILTER**(data, shart, "koi nahi") = shart wali rows.
- **UNIQUE**(range) = alag-alag value.
- **SORT**(data, kaunsa column, -1) = kram. -1 matlab bade se chhota.
- **LET**(naam, value, ..., hisaab) = formule ke andar variable. Lamba formula padhne layak banta hai, aur ek hi hisaab do baar nahi hota.
- `A1#` = "A1 se jitna phaila hai woh sab".
- **`#SPILL!`** = phailne ki jagah mein kuch pada hai. Use hatao.

LET, FILTER, UNIQUE, SORT aur XLOOKUP Microsoft 365, Excel 2021, 2024 aur browser wale Excel mein milte hain. Company mein purana Excel ho to file bhejne se pehle poochho.

### Code
Teen tareeke, ek hi sawaal: is id ka daam kya hai? 999 naam ki koi id hai hi nahi:

```ml
from excelkit import gino, nayi, sheet
from riyamart import saaf

wb = nayi()
sheet(wb, "Saaman", saaf()["saaman"])     # A id, B naam, C category, D daam
w = wb.create_sheet("Dhoondo")
w.append(["id", "VLOOKUP", "INDEX+MATCH", "XLOOKUP", "FALSE bhoole"])
for i, x in enumerate([104, 115, 999], start=2):
    w[f"A{i}"] = x
    w[f"B{i}"] = f"=VLOOKUP(A{i},Saaman!$A$2:$E$16,4,FALSE)"
    w[f"C{i}"] = (f"=INDEX(Saaman!$D$2:$D$16,"
                  f"MATCH(A{i},Saaman!$A$2:$A$16,0))")
    w[f"D{i}"] = (f"=_xlfn.XLOOKUP(A{i},Saaman!$A$2:$A$16,"
                  'Saaman!$D$2:$D$16,"nahi mila")')
    w[f"E{i}"] = f"=VLOOKUP(A{i},Saaman!$A$2:$E$16,4)"
wb.save("dhoondo.xlsx")
k = gino("dhoondo.xlsx", "Dhoondo")
for i in range(1, 5):
    print([k[f"{c}{i}"] for c in "ABCDE"])
```

Ab wahi galti jo har office mein hoti hai: kisi ne data mein ek column beech mein jod diya. Yahan nayi file aayi hai jisme `brand` column zyada hai, par `4` wahi purana:

```ml
from excelkit import gino, nayi, sheet
from riyamart import saaf

s = saaf()["saaman"]
naya = s.copy()
naya.insert(2, "brand", "Riya")
for naam, t, daam in [("purani file", s, "D"), ("nayi file", naya, "E")]:
    wb = nayi()
    sheet(wb, "Saaman", t)
    w = wb.create_sheet("D")
    w["A1"] = "=VLOOKUP(104,Saaman!$A$2:$F$16,4,FALSE)"
    w["B1"] = (f"=_xlfn.XLOOKUP(104,Saaman!$A$2:$A$16,"
               f"Saaman!${daam}$2:${daam}$16)")
    wb.save("n.xlsx")
    k = gino("n.xlsx", "D")
    print(f"{naam:<12} VLOOKUP: {k['A1']:<6} XLOOKUP: {k['B1']}")
```

Approximate match ka sahi kaam: slab. Pehla column chhote se bada hona zaroori hai:

```ml
from excelkit import gino, nayi

wb = nayi()
w = wb.create_sheet("Slab")
for row in [[0, "chhota"], [500, "beech"], [1000, "bada"]]:
    w.append(row)
for i, x in enumerate([120, 500, 999, 2500], start=1):
    w[f"D{i}"] = x
    w[f"E{i}"] = f"=VLOOKUP(D{i},$A$1:$B$3,2,TRUE)"
    w[f"F{i}"] = f"=_xlfn.XLOOKUP(D{i},$A$1:$A$3,$B$1:$B$3,,-1)"
wb.save("slab.xlsx")
k = gino("slab.xlsx", "Slab")
for i in range(1, 5):
    print([k[f"{c}{i}"] for c in "DEF"])
```

Naye formule. Excel mein sirf pehle khaane mein likhna hota hai. Yahan `openpyxl` ko phailne ki jagah (`A1:A5`) pehle batani padti hai:

```ml
from openpyxl.worksheet.formula import ArrayFormula
from excelkit import gino, nayi, sheet
from riyamart import bikri

b = bikri()
b = b[(b["tareekh"] >= "2026-12-01") & (b["haal"] == "pahuncha")]
b = b[["order_id", "shehar", "saaman", "rakam"]]
n = len(b) + 1
wb = nayi()
sheet(wb, "Data", b)
w = wb.create_sheet("Naya")
S, R = f"Data!$B$2:$B${n}", f"Data!$D$2:$D${n}"

w["A1"] = ArrayFormula("A1:A5", f"=_xlfn._xlws.SORT(_xlfn.UNIQUE({S}))")
w["B1"] = ArrayFormula("B1:B5", f"=SUMIFS({R},{S},A1:A5)")
w["D1"] = ArrayFormula(
    "D1:E3", "=_xlfn._xlws.SORT(_xlfn._xlws.FILTER("
    f'Data!$C$2:$D${n},({S}="Indore")*({R}>=400),"koi nahi"),2,-1)')
w["G1"] = (f'=_xlfn.LET(_xlpm.kul,SUMIFS({R},{S},"Delhi"),'
           f'_xlpm.line,COUNTIFS({S},"Delhi"),_xlpm.kul/_xlpm.line)')
wb.save("naya.xlsx")
k = gino("naya.xlsx", "Naya")
print("shehar, bikri:", [(k[f"A{i}"], k[f"B{i}"]) for i in range(1, 6)][:3])
print("Indore, 400+ :", [(k[f"D{i}"], k[f"E{i}"]) for i in range(1, 4)])
print("Delhi average:", k["G1"])
print("pandas       :", round(b[b["shehar"] == "Delhi"]["rakam"].mean(), 2))
```

Excel ki formula bar mein yahi cheez itni saaf dikhti hai:

```text
A1: =SORT(UNIQUE(Data!B2:B271))
B1: =SUMIFS(Data!D:D, Data!B:B, A1#)
D1: =SORT(FILTER(Data!C2:D271,
         (Data!B2:B271="Indore")*(Data!D2:D271>=400), "koi nahi"), 2, -1)
G1: =LET(kul, SUMIFS(Data!D:D, Data!B:B, "Delhi"),
         line, COUNTIFS(Data!B:B, "Delhi"),
         kul/line)
```

### Line by line
- 104 aur 115 par chaaron sahi hain. 999 par asli khel: `VLOOKUP` aur `INDEX+MATCH` ne `#N/A` diya, `XLOOKUP` ne "nahi mila". Aur `FALSE` bhoolne wale ne **450** de diya, jo Mithai Box ka daam hai!
- Aisa isliye ki `VLOOKUP` mein chautha khaana na do to default **approximate** match hai. Jo id hai hi nahi, uska bhi daam aa gaya, bina kisi error ke. Yeh Excel ki sabse khatarnaak chuppi hai. `XLOOKUP` ka default exact hai.
- Naya column judte hi `VLOOKUP` ka chautha column daam nahi, category ho gaya: `Anaaj`. Yahan text dikha to pakda gaya. Agar chautha column `laagat` hota to galat number chup-chaap chala jaata. `XLOOKUP` mein hum seedha daam wala column batate hain, ginti nahi. Usi workbook mein column insert karo to Excel yeh pata khud khiska deta hai.
- Slab mein 999 "beech" hai aur 500 bhi "beech". `-1` ka matlab: bilkul wahi, warna usse chhota.
- `_xlfn.` aur `_xlpm.` file ke andar ke naam hain. Python se likhte waqt lagte hain, Excel mein type karte waqt nahi. Bhool gaye to Excel `#NAME?` dikhata hai.
- `openpyxl` ka `ArrayFormula` purane tareeke ka fixed size wala array hai. Khud phailne wala chahiye to `xlsxwriter` ka `write_dynamic_array_formula` use karo.
- `FILTER` mein do shart ke beech `*` = "aur", `+` = "ya". Teesra khaana chhod do aur kuch na mile to `#CALC!` aata hai.

Do shart par lookup chahiye (shehar **aur** mahina)? Number chahiye to `SUMIFS` hi sabse aasaan hai. Text chahiye to `XLOOKUP(1,(A2:A99="Pune")*(B2:B99="Oct"),C2:C99)`.

### Galti mat karna
- Lookup se pehle key ki jaanch karo. Data mein ek id do baar ho to `VLOOKUP` aur `XLOOKUP` sirf **pehli** dete hain, chup-chaap.
- `"104"` (text) aur `104` (number) alag hain. `#N/A` ki sabse aam wajah yahi hai. `VALUE` ya `--A2` se number banao. Doosri wajah: peeche khaali jagah, `TRIM` lagao.
- Spill formula table (Ctrl+T) ke andar nahi chalta. Table ke bahar likho.

**Interview mein:** "VLOOKUP ki kamiyan batao" ka poora jawab: column number toot-ta hai, baayein nahi dekhta, default approximate, sirf pehla match. Ilaaj: XLOOKUP, ya purane Excel mein INDEX+MATCH.

### Yaad rakho
XLOOKUP lo. VLOOKUP dikhe to pehle aakhri `FALSE` dekho.

### Practice
Q6.1 Naam se daam dhoondo: `INDEX+MATCH` se "Chai 500g" ka daam, aur `laagat` bhi. Pandas se milao.
Q6.2 Id daayein column mein hai aur naam baayein. `VLOOKUP` kyun nahi chalega? Do formule likho jo chalenge.
Q6.3 Delivery slab banao: 0-2 km Rs 0, 2-5 km Rs 20, 5 se upar Rs 40. 1.9, 2, 5, 7.5 par jaancho.
Q6.4 `UNIQUE` aur `SUMIFS` se har category ki December bikri nikaalo, bade se chhote kram mein. Pandas se milao.
Q6.5 10,000 id ki list par `VLOOKUP` mein 312 `#N/A` aaye. Tum kaise pata lagaoge ki id sach mein nahi hai, ya sirf likhavat alag hai?

## 7. Pivot, chart, conditional formatting: shaadi ka hisaab

### Kahani
Shaadi ke baad 400 lifafe hain. Papa ek hi dher ko teen baar chhaantte hain: rishtedar ke hisaab se, shehar ke hisaab se, phir "kisne kitna diya" ke hisaab se. Har baar poora dher phir se. **Pivot table** mein lifafe ek baar daalo, aur mouse se kheench kar jaise chaho waise chhaanto.

### Matlab kya hai
- **Pivot table** = lambi data ko chhoti summary mein badalna. Chaar khaane: **Rows**, **Columns**, **Values**, **Filters**.
- **Slicer** = button wala filter. Click karo, pivot badal jaata hai. Ek slicer ko kai pivot se jod sakte ho (Report Connections).
- **Calculated field** = pivot ke andar apna formula, jaise `= munafa / rakam`.
- **Conditional formatting** = niyam ke hisaab se rang. **Data bar**, **color scale**, ya apna formula.
- **Pivot chart** = pivot se juda chart, saath mein badalta hai.

Pivot banane ka raasta: data par click, Ctrl+T se table, phir Insert > PivotTable. `category` ko Rows mein, `tareekh` ko Columns mein (Excel use mahine ya quarter mein group kar deta hai), `rakam` ko Values mein. Values par right click > **Show Values As** > % of Column Total se hissa milta hai. Data badle to **Refresh** dabana padta hai, pivot apne aap nahi badalta.

**Kaunsa chart?** Chapter 25 mein poori baat, Excel ke liye itna kaafi hai:

| Sawaal | Chart |
|---|---|
| Kaun bada, kaun chhota | bar (naam lambe hon to leta hua) |
| Samay ke saath kya hua | line |
| Kul ka hissa, 2 se 3 tukde | stacked bar ya pie |
| Do number ka rishta | scatter |

### Code
Pivot, slicer aur unka calculated field Python file mein bana kar nahi dikha sakte, `openpyxl` naya pivot nahi banata. Par pivot ka **hisaab** pandas se bilkul wahi hai, aur kaam par isi se pivot ko jaanchte bhi hain:

```ml
from riyamart import bikri

b = bikri()
b = b[(b["haal"] == "pahuncha") & (b["tareekh"].dt.year == 2026)]
b["timahi"] = "Q" + b["tareekh"].dt.quarter.astype(str)

p = b.pivot_table(index="category", columns="timahi", values="rakam",
                  aggfunc="sum", margins=True, margins_name="Kul")
print(p.round().astype(int).to_string())

p = p.drop(index="Kul", columns="Kul")           # % of Column Total
print("\n% of column")
print((100 * p / p.sum()).round(1).to_string())
```

**Calculated field ka jaal.** Excel ka calculated field pehle har column ka **jod** nikaalta hai, phir formula lagata hai. Row-row par nahi. Do formule dekho:

```ml
from riyamart import bikri

b = bikri()
b = b[(b["haal"] == "pahuncha") & (b["tareekh"].dt.year == 2026)]
b["line_rakam"] = b["kitne"] * b["daam"]           # row par
g = b.groupby("category")[["kitne", "daam", "line_rakam",
                           "rakam", "munafa"]].sum()

g["field: kitne*daam"] = g["kitne"] * g["daam"]     # jod par, galat
g["field: munafa/rakam"] = (g["munafa"] / g["rakam"]).round(3)
print(g[["line_rakam", "field: kitne*daam",
         "field: munafa/rakam"]].to_string())
```

Ab mahine ki report: target, haalat, rang aur chart. Rang Excel mein dikhega, isliye hum yeh jaanchte hain ki niyam kis row par lagega:

```ml
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule, DataBarRule, FormulaRule
from openpyxl.styles import PatternFill
from excelkit import gino, nayi, sheet
from riyamart import bikri

b = bikri()
b = b[(b["haal"] == "pahuncha") & (b["tareekh"].dt.year == 2026)]
t = (b.groupby(b["tareekh"].dt.strftime("%Y-%m"))["rakam"].sum()
     .round().astype(int).rename_axis("mahina").reset_index(name="bikri"))
t["target"] = 150_000
wb = nayi()
w = sheet(wb, "Mahina", t)
w["D1"], w["E1"] = "farak", "haalat"
for i in range(2, 14):
    w[f"D{i}"] = f"=B{i}/C{i}-1"
    w[f"D{i}"].number_format = "0%"
    w[f"E{i}"] = f'=IF(B{i}>=C{i},"paar",IF(B{i}>=0.8*C{i},"paas","kam"))'

laal, hara = PatternFill(bgColor="F8CBAD"), PatternFill(bgColor="C6E0B4")
rang = w.conditional_formatting
rang.add("B2:B13", DataBarRule("num", 0, "max", color="9DC3E6"))
rang.add("D2:D13", CellIsRule(operator="lessThan", formula=["-0.2"],
                              fill=laal))
rang.add("A2:A13", FormulaRule(formula=['$E2="paar"'], fill=hara))

c = BarChart()
c.title, c.legend = "2026: mahine ki bikri (Rs)", None
c.add_data(Reference(w, min_col=2, min_row=1, max_row=13),
           titles_from_data=True)
c.set_categories(Reference(w, min_col=1, min_row=2, max_row=13))
w.add_chart(c, "G2")
wb.save("mahina.xlsx")

k = gino("mahina.xlsx", "Mahina")
for i in range(1, 14):
    laal_hai = "laal" if i > 1 and k[f"D{i}"] < -0.2 else ""
    print(*[f"{k[f'{c}{i}']!s:<9}" for c in "ABCDE"], laal_hai)
w = openpyxl.load_workbook("mahina.xlsx")["Mahina"]
print("niyam:", [(str(r.sqref), r.rules[0].type)
                 for r in w.conditional_formatting])
```

Wahi chart yahan matplotlib se, taaki pata chale Excel mein kya dikhna chahiye:

```ml fig
import matplotlib.pyplot as plt
from riyamart import bikri

b = bikri()
b = b[(b["haal"] == "pahuncha") & (b["tareekh"].dt.year == 2026)]
t = b.groupby(b["tareekh"].dt.month)["rakam"].sum() / 1000
fig, ax = plt.subplots(figsize=(7, 3))
ax.bar(t.index, t, color=["#2F75B5" if x >= 150 else "#F4B183" for x in t])
ax.axhline(150, color="#444444", ls="--", lw=1)
ax.text(0.5, 155, "target 150", fontsize=8)
ax.set_xticks(range(1, 13))
ax.set(xlabel="2026 ka mahina", ylabel="bikri (hazaar Rs)",
       title="May se October target paar, November se neeche")
```

### Line by line
- Q4 mein Tyohaar 34.9% hai, Q3 mein 6.4%. Baaki sab category ka hissa gira. "Anaaj ka hissa gir gaya" sach hai, par Anaaj ka paisa bhi Q3 ke 213402 se 103571 hua. Hissa aur rakam **dono** dekho.
- `kitne*daam` wala field Anaaj ke liye 90 crore bata raha hai, asli 7 lakh hai. Kyunki usne poore saal ke packet ko poore saal ke daam ke jod se gunaa kiya. Aise gunaa ke liye data mein naya column banao, pivot mein nahi.
- `munafa/rakam` wala field sahi hai: margin hota hi jod / jod hai. Chapter 4 ka weighted average yaad karo.
- `$E2="paar"` mein `$` column par hai. Yeh niyam poori row par lagaoge tab bhi har khaana column E hi dekhega.
- `farak` par laal teen mahine hain: February, November, December. September 0 dikh raha hai: Rs 150636, bas target ke paar.
- Data bar 0 se shuru kiya hai (`"num", 0`). Sabse chhoti value se shuru karo to chhota farak bhi bada dikhta hai.

**Slicer se pehle socho:** ek slicer se sab pivot tabhi badlenge jab sab pivot **ek hi data** (pivot cache) se bane hon. Isliye ek pivot copy karke doosra banao, dobara Insert mat karo.

### Galti mat karna
- Pivot ke khaanon ko haath se `=B5` se mat pakdo. Pivot hila to galat khaana aayega. `GETPIVOTDATA` use karo, ya report `SUMIFS` se banao.
- "Count of rakam" dikhe to ruk jao: column mein kahin text ya khaali khaana hai, isliye Excel ne jod ki jagah ginti chun li.
- Pivot file bhejoge to andar poora data (cache) bhi jaata hai. Salary wali file mein yeh leak hai. Sirf value chipka kar bhejo.
- 5 rang ka conditional formatting mat karo. Rang ka ek hi matlab rakho: "yahan dekho".

**Interview mein:** 15 minute ka kaam aksar yahi hota hai: "is data se category x mahina pivot, top 3 category, ek chart, ek line insight." Insight wali line sabse zyada number deti hai.

### Yaad rakho
Pivot jawab dhoondhne ke liye, formule wali report roz bhejne ke liye. Calculated field jod par chalta hai.

### Practice
Q7.1 Shehar x payment ka pivot banao: 2026 ke pahunche order ki **ginti** (line ki nahi). Excel ka default Count kya galti karega?
Q7.2 Pivot mein "% of Row Total" pandas se banao: har shehar mein UPI, COD, Card ka hissa.
Q7.3 AOV ko calculated field se nikaal sakte ho kya? `rakam` aur `order_id` hain. Kyun nahi, aur kya karoge?
Q7.4 Conditional formatting ka formula likho: poori row peeli ho agar `F` column ki due date aaj se pehle hai aur `G` mein "paid" nahi hai.
Q7.5 Boss ne 12 category ka pie chart maanga. Tum kya banaoge aur ek line mein kaise samjhaoge?

## 8. Power Query aur Excel dashboard: ek baar pakao, roz parso

### Kahani
Har somvaar Riya 5 store ki file kholti hai, copy karti hai, khaali line hatati hai, shehar ke column ko lamba karti hai. Do ghante. Dadi boli: "beti, roz atta goondhne ke liye machine le aa. Ek baar bata de kaise goondhna hai." **Power Query** wahi machine hai. Tum ek baar kadam dikhate ho, phir har somvaar sirf **Refresh**.

### Matlab kya hai
- **Power Query** = Excel (aur Power BI) ka safai wala hissa. Data > Get Data. Char kaam: jodo (Connect), badlo (Transform), milao (Combine), rakho (Load). Asli file kabhi nahi badalti.
- **Applied Steps** = tumhare har kadam ki list. Refresh par wahi kram phir chalta hai. Peeche ki bhasha ka naam **M** hai.
- **Import from Folder** = folder ki sab file ek table. Sab file mein column ke naam same hone chahiye.
- **Append** = neeche jodna (August + September). **Merge** = side mein jodna, lookup jaisa (id se category).
- **Unpivot** = chaude data ko lamba karna. Har shehar ek column tha, ab ek `shehar` column.
- **Refresh** = naya data, wahi kadam.

Kab kya:

| Haalat | Auzaar |
|---|---|
| Ek baar ka chhota sawaal | formula, pivot |
| Har hafte wahi file, wahi safai | Power Query |
| Lakhon row, kai log | SQL, Power BI |
| Poori report file banani hai, bina haath lagaye | Python (Chapter 37) |

**Copilot in Excel** = Excel ke andar AI saathi. Formula likhta hai, samjhata hai, chart aur summary banata hai. Alag license lagta hai. Microsoft khud likhta hai ki woh galti kar sakta hai aur finance jaise faisle bina jaanche mat lo.

**Python in Excel** = khaane mein `=PY` likh kar Python. Yeh tumhare computer par nahi, **Microsoft ke cloud** par chalta hai, isliye internet aur sahi Microsoft 365 plan chahiye. Windows, Mac aur browser mein hai, mobile par nahi chalta.

```ml norun
# Excel ke =PY khaane ke andar aisa dikhta hai
df = xl("Orders[#All]", headers=True)
df.groupby("shehar")["rakam"].median()
```

### Code
Store manager har mahine aisi chaudi file bhejta hai. Power Query mein kadam: From Folder, Combine, Unpivot, Merge. M bhasha mein pehle teen kadam aise dikhte hain; Merge uske baad ek alag kadam hai. Excel nahi tha, isliye yeh code chalaya nahi gaya:

```text
let
  Source  = Folder.Files("C:\RiyaMart\store_files"),
  SirfCsv = Table.SelectRows(Source, each [Extension] = ".csv"),
  Mahina  = Table.AddColumn(SirfCsv, "mahina",
              each Text.Middle([Name], 6, 7)),
  Khola   = Table.AddColumn(Mahina, "T",
              each Table.PromoteHeaders(Csv.Document([Content]))),
  Sab     = Table.ExpandTableColumn(Khola, "T",
              {"saaman_id","Delhi","Indore","Jaipur","Lucknow","Pune"}),
  Chuna   = Table.SelectColumns(Sab, {"mahina","saaman_id",
              "Delhi","Indore","Jaipur","Lucknow","Pune"}),
  Lamba   = Table.UnpivotOtherColumns(Chuna,
              {"mahina","saaman_id"}, "shehar", "rakam"),
  Bhara   = Table.SelectRows(Lamba, each [rakam] <> ""),
  Type    = Table.TransformColumnTypes(Bhara,
              {{"rakam", type number}, {"saaman_id", Int64.Type}})
in
  Type
```

Wahi kadam pandas mein, chala kar. `refresh()` ko baar-baar chala sakte ho:

```ml
from pathlib import Path
import pandas as pd
from riyamart import bikri, saaf

b = bikri()
b = b[b["haal"] == "pahuncha"]
b["mahina"] = b["tareekh"].dt.strftime("%Y-%m")
f = Path("store_files")
f.mkdir(exist_ok=True)

def store_file(mahina):                    # manager ki chaudi file
    (b[b["mahina"] == mahina].pivot_table(
        index="saaman_id", columns="shehar", values="rakam",
        aggfunc="sum").round().reset_index()
     .to_csv(f / f"bikri_{mahina}.csv", index=False))

def refresh():
    hisse = [pd.read_csv(p).assign(mahina=p.stem[-7:])    # folder
             for p in sorted(f.glob("bikri_*.csv"))]
    t = pd.concat(hisse, ignore_index=True)               # append
    t = t.melt(id_vars=["saaman_id", "mahina"], var_name="shehar",
               value_name="rakam").dropna(subset="rakam") # unpivot
    s = saaf()["saaman"][["saaman_id", "category"]]
    return t.merge(s, on="saaman_id", how="left", validate="m:1")

store_file("2026-08")
store_file("2026-09")
print(pd.read_csv(f / "bikri_2026-08.csv").head(2).to_string(index=False))
t = refresh()
print(t.head(2).to_string(index=False))
print(len(t), "rows,", t["mahina"].unique().tolist())

store_file("2026-10")                                     # nayi file aayi
t = refresh()
print(t.pivot_table(index="category", columns="mahina", values="rakam",
                    aggfunc="sum").astype(int).to_string())
```

Ab **dashboard**, poora code se. `xlsxwriter` nayi file banane mein aage hai (format, chart, dropdown), `openpyxl` purani file kholne-badalne mein:

```ml
import pandas as pd
from excelkit import gino
from riyamart import bikri

b = bikri()
b = b[(b["haal"] == "pahuncha") & (b["tareekh"] >= "2026-07-01")]
b["mahina"] = b["tareekh"].dt.strftime("%Y-%m")
data = (b.groupby(["mahina", "shehar", "category"], as_index=False)
        .agg(bikri=("rakam", "sum"), munafa=("munafa", "sum")).round(2))
n = len(data) + 1
MAH, SHE, BIK, MUN = (f"Data!${c}$2:${c}${n}" for c in "ABDE")
mahine = sorted(data["mahina"].unique())

with pd.ExcelWriter("dashboard.xlsx", engine="xlsxwriter") as x:
    wb = x.book
    w = wb.add_worksheet("Dashboard")            # pehli sheet yahi
    data.to_excel(x, sheet_name="Data", index=False)
    f = lambda **k: wb.add_format(k)
    halka, sir = f(font_color="#666666"), f(bold=True, bottom=1)
    paisa, pct = f(num_format="#,##0"), f(num_format="0.0%")
    KPI = {"num_format": "#,##0", "bold": True, "font_size": 16}

    w.hide_gridlines(2)
    w.set_column("A:G", 13)
    w.write("A1", "Riya Mart: July se December 2026",
            f(bold=True, font_size=16))
    w.write("A2", "Sirf pahunche hue order. Mahina chuno:", halka)
    w.write("E2", "2026-10", f(bold=True, bg_color="#FFF2CC"))
    w.data_validation("E2", {"validate": "list", "source": mahine})

    w.write_row("A4", ["Bikri (Rs)", "", "Munafa (Rs)", "", "Margin"], halka)
    w.write_formula("A5", f"=SUMIFS({BIK},{MAH},$E$2)", f(**KPI))
    w.write_formula("C5", f"=SUMIFS({MUN},{MAH},$E$2)", f(**KPI))
    w.write_formula("E5", "=IFERROR(C5/A5,0)",
                    f(**{**KPI, "num_format": "0.0%"}))

    w.write_row("A7", ["Shehar", "Bikri", "Hissa"], sir)
    for i, s in enumerate(sorted(data["shehar"].unique()), start=8):
        w.write(f"A{i}", s)
        w.write_formula(f"B{i}", f"=SUMIFS({BIK},{MAH},$E$2,{SHE},A{i})",
                        paisa)
        w.write_formula(f"C{i}", f"=B{i}/$A$5", pct)
    w.write_row("A15", ["Mahina", "Bikri"], sir)
    for i, m in enumerate(mahine, start=16):
        w.write(f"A{i}", m)
        w.write_formula(f"B{i}", f"=SUMIFS({BIK},{MAH},A{i})", paisa)
    c = wb.add_chart({"type": "column"})
    c.add_series({"categories": "=Dashboard!$A$16:$A$21",
                  "values": "=Dashboard!$B$16:$B$21",
                  "fill": {"color": "#2F75B5"}})
    c.set_title({"name": "October Mithai se upar, phir giraavat"})
    c.set_legend({"none": True})
    w.insert_chart("D7", c)
    w.set_landscape()
    w.fit_to_pages(1, 1)                         # print ek panne par

k = gino("dashboard.xlsx", "Dashboard")
print("KPI   :", k["A5"], k["C5"], k["E5"])
for i in range(8, 13):
    print("       ", k[f"A{i}"], k[f"B{i}"], k[f"C{i}"])
asli = b.loc[b["mahina"] == "2026-10", "rakam"].sum()
print("pandas se barabar      :", k["A5"] == asli)
print("shehar ka jod = kul    :",
      sum(k[f"B{i}"] for i in range(8, 13)) == k["A5"])
```

Ek chhupa jaal: Python se likha formula tab tak **khaali** hai jab tak Excel use kholta nahi:

```ml
import pandas as pd
import xlsxwriter

for naam, extra in [("bina value", []), ("value ke saath", [40])]:
    wb = xlsxwriter.Workbook("f.xlsx")
    w = wb.add_worksheet()
    w.write_row("A1", ["daam", "dugna"])
    w.write("A2", 20)
    w.write_formula("B2", "=A2*2", None, *extra)
    wb.close()
    print(f"{naam:<15}", pd.read_excel("f.xlsx").iloc[0].to_dict())
```

### Line by line
- Teesri file folder mein daali aur `refresh()` chalaya: October apne aap aa gaya. Naya code zero. Tyohaar ka 121142 bhi wahin dikh gaya.
- `.dropna(subset="rakam")` unpivot ke baad ki khaali jagah hatata hai: us shehar mein woh cheez biki hi nahi. M mein yahi kaam `Bhara` kadam karta hai.
- `validate="m:1"` pakdega agar saaman ki list mein id dohri ho. Power Query mein yeh chetavni nahi milti, row chup-chaap badh jaati hain. Merge se pehle aur baad ki row ginti dekho.
- Dashboard ka dhaancha: upar **ek sawaal**, phir 3 KPI, phir tod (shehar), phir samay ka chart. Data alag sheet mein. Peela khaana hi ek jagah hai jahan user kuch badle.
- `E2` badalte hi saare `SUMIFS` badlenge. Isliye bina pivot aur macro ke bhi dashboard hilta hai.
- `KPI` ka jod aur shehar ka jod dono jaanche. Yeh do `True` har report ke code mein rakho.
- Aakhri code: bina value ke pandas ne `dugna` **0** padha. Excel mein khologe to 40 dikhega, par phone ke preview, email preview ya doosre program 0 dikha sakte hain. Isliye `write_formula` ke aakhri khaane mein ginti hui value bhi do. `openpyxl` se likho to wahan `NaN` aata hai.

### Galti mat karna
- Power Query mein "Changed Type" kadam column ke naam par chalta hai. Manager ne `Delhi` ko `New Delhi` kar diya to refresh tootega. Yeh achha hai: chup-chaap galat hone se tootna behtar.
- File ka raasta `C:\Users\riya\Desktop` mat rakho. Riya chhutti par gayi to refresh kisi se nahi hoga. Shared folder lo.
- Dashboard mein 14 chart mat bharo. Har chart ke neeche likho kaunsa sawaal; na likh pao to hatao.
- Copilot ne formula diya? Chhoti table par haath se milao, phir lagao. Aur grahak ka niji data AI mein daalne se pehle company ka niyam dekho.

**Interview mein:** "Har hafte 20 file aati hain, kya karoge?" Jawab mein yeh kadam bolo: From Folder, ek sample par safai, unpivot, merge, row ginti ki jaanch, refresh. Phir "file kam aayi to?" ka jawab: file ki ginti bhi report par dikhaunga.

### Yaad rakho
Kadam ek baar likho, refresh roz karo. Dashboard = ek sawaal, teen KPI, ek chunne wala khaana, do jaanch.

### Practice
Q8.1 Power Query ke kadam bolo (naam se): 12 mahine ki file, har file mein upar 3 faltu line, tareekh ek column mein, har product alag column.
Q8.2 `refresh()` mein do jaanch jodo: file ki ginti 3 se kam ho to ruk jaao, aur kisi file mein koi shehar ka column kam ho to uska naam batao.
Q8.3 Dashboard mein "pichhle mahine se badlaav %" ka KPI jodo, sirf formula se. October chuna ho to jawab kya hoga? Pehla mahina chuna ho to?
Q8.4 Append aur Merge: (a) UPI ki file aur Card ki file, (b) order aur grahak ka shehar, (c) January aur February. Kaunsa kahan?
Q8.5 Boss kehta hai "Copilot sab bana dega, tumhari kya zaroorat?" Do kaam batao jo Copilot nahi karega, aur ek jo woh achha karta hai.

## Revision Test 2

R2.1 `=B2*$F$1`, `=$B2*F$1`: dono ko C2 se D3 par copy karo. Kya banega?
R2.2 `SUMIFS` aur `COUNTIFS` mein pehla khaana alag kyun hai?
R2.3 VLOOKUP ki 4 kamiyan aur XLOOKUP kis Excel mein nahi milta.
R2.4 `=IFERROR(VLOOKUP(A2,Data!A:D,3,FALSE),0)` se 0 aaya. Report mein iska kya khatra hai?
R2.5 Pivot ka calculated field `= bikri / order` kab sahi, kab galat?
R2.6 Code likho: ek formula-wali sheet jo roll number ke liye `XLOOKUP` se naam laaye, na mile to "list mein nahi".
R2.7 Append, merge, unpivot: tiffin ke register se ek-ek example.
R2.8 Python se bani Excel file phone par kholi to sab jagah 0 hai. Kyun, aur ilaaj?

## Project 2: MIS Report ki Machine

**Goal:** Ek function jo kisi bhi mahine ki poori Excel report bana de: `report("2026-10")`. Formule zinda hon, rang ho, chart ho, aur report khud batae ki uske number sahi hain. Yahi kaam har mahine MIS wale log do din mein karte hain.

**Kaise dikhega:**

```text
riya-mart-2026-10.xlsx
  Report : KPI (is mahine, pichhle mahine, badlaav %),
           shehar table, top 5 saaman, chart
  Jaanch : 4 niyam, har ek OK ya GALAT
  Data   : us mahine aur pichhle mahine ki lines
terminal : 2026-10 bani | jaanch: 4/4 OK | bikri 222662 (+48%)
```

**Niyam:**

- KPI, badlaav aur shehar table **formule** hon, chipke hue number nahi.
- Pichhla mahina khud niklna chahiye, January ka pichhla December.
- Data mein sirf `pahuncha`, aur yeh baat report par likhi ho.
- Jaanch sheet: shehar ka jod = kul, pandas ka jod = Excel ka jod, koi khaali shehar nahi, har shehar maujood.
- Jis mahine ka data nahi, us par saaf error.

**Steps:**

1. `data_lao(mahina)` jo do mahine ki lines de.
2. `Data` sheet likho, phir `Report` ke formule ek dictionary se.
3. Pichhle mahine ke liye `pd.Period(mahina) - 1`.
4. Top 5 pandas se nikaalo aur seedhe likho, saath mein likho ki yeh value hai.
5. `gino` se file wapas padho aur jaanch chalao. Sab OK na ho to file ka naam badal kar `GALAT-` laga do.

**Extra challenge:** Report ko 3 mahine ke liye loop mein chalao, aur ek `suchi.xlsx` banao jisme har mahine ki bikri aur jaanch ka nateeja ho. Phir January 2025 chala kar dekho ki pichhla mahina na hone par kya hota hai.
