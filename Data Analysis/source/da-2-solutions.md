### Q5.1
`F2`: `=E2*$H$1`. Bina `$` ke row 3 mein `=E3*H2` banega. `H2` khaali hai, isliye GST 0 aayega, bina kisi error ke. Isiliye aisi galti der se pakdi jaati hai.
### Q5.2
```ml
from excelkit import gino, nayi, sheet
from riyamart import bikri

b = bikri()
b = b[b["tareekh"] >= "2026-12-01"][["shehar", "haal", "payment", "rakam"]]
wb = nayi()
sheet(wb, "Data", b)
n = len(b) + 1
w = wb.create_sheet("R")
for i, s in enumerate(["Jaipur", "Delhi", "Pune"], start=1):
    w[f"A{i}"] = s
    w[f"B{i}"] = (f"=SUMIFS(Data!$D$2:$D${n},Data!$A$2:$A${n},$A{i},"
                  f'Data!$B$2:$B${n},"pahuncha",Data!$C$2:$C${n},"COD")')
wb.save("cod.xlsx")
k = gino("cod.xlsx", "R")
ok = b[(b["haal"] == "pahuncha") & (b["payment"] == "COD")]
p = ok.groupby("shehar")["rakam"].sum()
for i in (1, 2, 3):
    print(k[f"A{i}"], k[f"B{i}"], "| pandas:", p[k[f"A{i}"]])
```
Shart jodte jaao, bas `SUMIFS` mein do-do ke jode mein: jahan, shart.
### Q5.3
```ml
from excelkit import gino, nayi

wb = nayi()
w = wb.create_sheet("I")
for i, x in enumerate(["INV/2026/0917", "INV/2026/12345"], start=1):
    w[f"A{i}"] = x
    w[f"B{i}"] = f"=MID(A{i},5,4)"
    w[f"C{i}"] = f"=RIGHT(A{i},4)"
    w[f"D{i}"] = f"=MID(A{i},10,99)"
wb.save("inv.xlsx")
k = gino("inv.xlsx", "I")
for i in (1, 2):
    print([k[f"{c}{i}"] for c in "ABCD"])
```
`RIGHT(...,4)` ne 12345 ka pehla ank kaat diya. Column D sahi hai: 10ve akshar se aage sab. Naye Excel mein `TEXTAFTER(A1,"/",2)` aur saaf hai.
### Q5.4
```ml
from excelkit import gino, nayi

wb = nayi()
w = wb.create_sheet("L")
for i, x in enumerate([1000, 999, 400, 399], start=1):
    w[f"A{i}"] = x
    w[f"B{i}"] = f'=IF(A{i}>=1000,"bada",IF(A{i}>=400,"beech","chhota"))'
wb.save("l.xlsx")
k = gino("l.xlsx", "L")
print([(k[f"A{i}"], k[f"B{i}"]) for i in range(1, 5)])
```
Hamesha kinaare wale number (999, 1000) jaancho. `>` aur `>=` ki galti wahin dikhti hai.
### Q5.5
(1) Rakam column text hai, number nahi (khaane ke kone mein hara nishaan). (2) Shart mein peeche khaali jagah: `"Delhi "`. (3) Tareekh text hai, asli tareekh nahi. (4) Range galat sheet ya galat column ki hai, ya `">500"` ki jagah `>500` bina quotes. Jaanch: `=ISNUMBER(D2)` aur `=LEN(A2)`.
### Q6.1
```ml
from excelkit import gino, nayi, sheet
from riyamart import saaf

s = saaf()["saaman"]
wb = nayi()
sheet(wb, "S", s)
w = wb.create_sheet("R")
for c, col in (("A", "D"), ("B", "E")):
    w[f"{c}1"] = (f"=INDEX(S!${col}$2:${col}$16,"
                  'MATCH("Chai 500g",S!$B$2:$B$16,0))')
wb.save("r.xlsx")
k = gino("r.xlsx", "R")
print("daam:", k["A1"], "laagat:", k["B1"])
print(s.set_index("saaman").loc["Chai 500g", ["daam", "laagat"]].to_dict())
```
### Q6.2
`VLOOKUP` sirf pehle column mein dhoondta hai aur daayein deta hai. Id daayein hai to jawab baayein hai. Yeh do chalenge: `=XLOOKUP(G1,B2:B99,A2:A99)` aur `=INDEX(A2:A99,MATCH(G1,B2:B99,0))`.
### Q6.3
```ml
from excelkit import gino, nayi

wb = nayi()
w = wb.create_sheet("F")
for row in [[0, 0], [2, 20], [5, 40]]:
    w.append(row)
for i, x in enumerate([1.9, 2, 5, 7.5], start=1):
    w[f"D{i}"] = x
    w[f"E{i}"] = f"=VLOOKUP(D{i},$A$1:$B$3,2,TRUE)"
wb.save("f.xlsx")
k = gino("f.xlsx", "F")
print([(k[f"D{i}"], k[f"E{i}"]) for i in range(1, 5)])
```
Theek 2 km par Rs 20 aur 5 par Rs 40 laga. Agar niyam "5 tak 20" hai to had ko thoda badalna padega. Boundary kis taraf hai, yeh hamesha poochho.
### Q6.4
```ml
from openpyxl.worksheet.formula import ArrayFormula
from excelkit import gino, nayi, sheet
from riyamart import bikri

b = bikri()
b = b[(b["tareekh"] >= "2026-12-01") & (b["haal"] == "pahuncha")]
b = b[["category", "rakam"]]
n, alag = len(b) + 1, b["category"].nunique()
wb = nayi()
sheet(wb, "Data", b)
w = wb.create_sheet("R")
C, R = f"Data!$A$2:$A${n}", f"Data!$B$2:$B${n}"
w["A1"] = ArrayFormula(f"A1:A{alag}", f"=_xlfn.UNIQUE({C})")
w["B1"] = ArrayFormula(f"B1:B{alag}", f"=SUMIFS({R},{C},A1:A{alag})")
wb.save("u.xlsx")
k = gino("u.xlsx", "R")
rows = [(k[f"A{i}"], k[f"B{i}"]) for i in range(1, alag + 1)]
print(sorted(rows, key=lambda r: -r[1])[:3])
print(b.groupby("category")["rakam"].sum().nlargest(3).to_dict())
```
Excel mein kram bhi formula se: `=SORT(HSTACK(A1#,B1#),2,-1)`, ya `SORTBY(A1#,B1#,-1)`.
### Q6.5
Pehle 312 mein se 5 id lo aur source file mein `Ctrl+F` se dhoondo. Phir `=LEN(A2)` aur `=ISNUMBER(A2)` dono taraf milao: lambai alag to khaali jagah, type alag to text-number. `=XLOOKUP(TRIM(A2)&"",...)` jaisa saaf key wala lookup chalao. Jo ab bhi `#N/A` hain woh sach mein nahi hain. Report mein likho: "312 mein se itne saaf karne par mile, itne sach mein gayab".
### Q7.1
```ml
from riyamart import bikri

b = bikri()
b = b[(b["haal"] == "pahuncha") & (b["tareekh"].dt.year == 2026)]
sahi = b.pivot_table(index="shehar", columns="payment",
                     values="order_id", aggfunc="nunique")
print(sahi.to_string())
print("line ginne par Jaipur UPI:",
      len(b[(b["shehar"] == "Jaipur") & (b["payment"] == "UPI")]))
```
Default Count har **line** ginega, order do-teen guna dikhenge. Excel mein pivot banate waqt "Add this data to the Data Model" tick karo, tab Values mein **Distinct Count** milta hai.
### Q7.2
```ml
from riyamart import bikri

b = bikri()
b = b[(b["haal"] == "pahuncha") & (b["tareekh"].dt.year == 2026)]
p = b.pivot_table(index="shehar", columns="payment",
                  values="order_id", aggfunc="nunique")
print((100 * p.div(p.sum(axis=1), axis=0)).round(1).to_string())
```
`div(..., axis=0)` har row ko uske apne jod se baant-ta hai. Row total 100 aana chahiye.
### Q7.3
Nahi. Calculated field har column ka **jod** leta hai. `order_id` ka jod bekaar number hai, order ki ginti nahi. Do raaste: data mein har order ki sirf pehli line par `1` wala column banao aur `=rakam/pehli_line` rakho, ya Data Model mein measure banao (Chapter 32).
### Q7.4
`=AND($F2<TODAY(),$G2<>"paid",$F2<>"")`. Range row 2 se shuru karo. Aakhri shart zaroori hai: khaali tareekh Excel ke liye 0 hai, yani aaj se hamesha pehle.
### Q7.5
Leta hua bar chart, bade se chhota, top 5 aur "baaki 7". Boss ko: "12 tukdon mein aankh farak nahi pakad paati, bar mein pehle second mein dikh jaata hai kaun aage hai". Dono bana kar saath mein dikha do, behas khatam.
### Q8.1
From Folder; Combine and Transform; sample file par Remove Top Rows (3); Use First Row as Headers; product column chun kar baaki rakhte hue Unpivot Other Columns; tareekh aur rakam ka Changed Type; faltu column hatao; Close & Load. Ant mein file ki ginti aur row ki ginti jaancho.
### Q8.2
```ml
from pathlib import Path
import pandas as pd

SHEHAR = {"Delhi", "Pune"}
f = Path("fs")
f.mkdir(exist_ok=True)
pd.DataFrame({"saaman_id": [1], "Delhi": [5], "Pune": [6]}).to_csv(
    f / "bikri_2026-08.csv", index=False)
pd.DataFrame({"saaman_id": [1], "Delhi": [7]}).to_csv(
    f / "bikri_2026-09.csv", index=False)

def refresh(kam_se_kam=3):
    files, gadbad = sorted(f.glob("bikri_*.csv")), []
    if len(files) < kam_se_kam:
        gadbad.append(f"sirf {len(files)} file mili")
    for p in files:
        if kam := SHEHAR - set(pd.read_csv(p, nrows=0).columns):
            gadbad.append(f"{p.name}: column nahi {sorted(kam)}")
    if gadbad:
        raise ValueError("; ".join(gadbad))

try:
    refresh()
except ValueError as e:
    print("ruka:", e)
```
Saari gadbad ek saath batao, ek-ek karke nahi. Varna manager ko teen baar file bhejni padegi.
### Q8.3
```ml
from excelkit import gino, nayi

wb = nayi()
w = wb.create_sheet("D")
bikri = [("2026-08", 186414), ("2026-09", 150636), ("2026-10", 222662)]
for i, (m, r) in enumerate(bikri, start=1):
    w[f"A{i}"], w[f"B{i}"] = m, r
for col, chuna in (("E", "2026-10"), ("F", "2026-08")):
    w[f"{col}1"] = chuna
    pichhla = (f'TEXT(EDATE(DATE(LEFT({col}1,4),RIGHT({col}1,2),1),-1),'
               '"yyyy-mm")')
    w[f"{col}2"] = (f"=IFERROR(SUMIFS(B1:B3,A1:A3,{col}1)/"
                    f'SUMIFS(B1:B3,A1:A3,{pichhla})-1,"pichhla nahi")')
wb.save("d.xlsx")
k = gino("d.xlsx", "D")
print(k["E1"], k["E2"], "|", k["F1"], k["F2"])
```
October mein +48%. Pehle mahine ka pichhla data hi nahi, isliye 0 se bhaag hota; `IFERROR` ne saaf shabd likh diya.
### Q8.4
(a) Append: wahi column, aur rows. (b) Merge: `grahak_id` par, naya column. (c) Append.
### Q8.5
Nahi karega: (1) yeh tay karna ki "bikri" mein cancel gine jaayein ya nahi, (2) number galat ho to zimmedari lena aur stakeholder se poochhna. Achha karta hai: formula likhna ya kisi purane lambe formule ko samjhana.
### R2.1
`=C3*$F$1` aur `=$B3*G$1`. Pehle mein `B2` poora khula tha. Doosre mein column B band aur row khuli; `F$1` ka column khula, row band.
### R2.2
`SUMIFS` ko batana padta hai kya jodna hai. `COUNTIFS` sirf line ginta hai, isliye seedhe jahan-shart se shuru.
### R2.3
Column number toot-ta hai, baayein nahi dekhta, default approximate, sirf pehla match. XLOOKUP Excel 2016 aur 2019 mein nahi hai.
### R2.4
0 ka matlab ab do ho gaye: sach mein zero, ya mila hi nahi. Average neeche khinchega aur koi pakdega nahi. "nahi mila" likho aur unhe gino.
### R2.5
Sahi jab `order` column asli ginti ho jo jod sakti ho (har row mein us din ke order). Galat jab `order` id ho, ya ek order kai row mein ho.
### R2.6
```ml
from excelkit import gino, nayi

wb = nayi()
w = wb.create_sheet("PTM")
for i, (r, n) in enumerate([(1, "Riya"), (2, "Aman")], start=1):
    w[f"A{i}"], w[f"B{i}"] = r, n
for i, r in enumerate([2, 7], start=1):
    w[f"D{i}"] = r
    w[f"E{i}"] = (f"=_xlfn.XLOOKUP(D{i},$A$1:$A$2,$B$1:$B$2,"
                  '"list mein nahi")')
wb.save("ptm.xlsx")
k = gino("ptm.xlsx", "PTM")
print(k["D1"], k["E1"], "|", k["D2"], k["E2"])
```
### R2.7
Append: January ka register ke neeche February ka. Merge: roll number se bachche ka section laana. Unpivot: har din ek column tha, ab `din` aur `khaya` do column.
### R2.8
Formula likha gaya par uski ginti hui value file mein nahi thi. Desktop Excel kholte hi gin leta hai, phone ka preview nahi. Ilaaj: `write_formula` mein value bhi do, ya sirf dekhne wali copy mein value likho, ya PDF bhejo.
### P2
```ml file=mis.py
from pathlib import Path
import pandas as pd
from excelkit import gino
from riyamart import SHEHAR, bikri

def data_lao(mahina):
    b = bikri()
    b = b[b["haal"] == "pahuncha"].copy()
    b["mahina"] = b["tareekh"].dt.strftime("%Y-%m")
    if mahina not in set(b["mahina"]):
        raise ValueError(f"{mahina} ka data nahi hai")
    pichhla = str(pd.Period(mahina) - 1)
    cols = ["mahina", "shehar", "saaman", "rakam", "munafa"]
    return b.loc[b["mahina"].isin([mahina, pichhla]), cols], pichhla

def report(mahina, folder="."):
    d, pichhla = data_lao(mahina)
    abhi = d[d["mahina"] == mahina]
    top = abhi.groupby("saaman")["rakam"].sum().nlargest(5)
    n, akhri = len(d) + 1, 8 + len(SHEHAR)
    M, S, R = (f"Data!${c}$2:${c}${n}" for c in "ABD")
    path = Path(folder, f"riya-mart-{mahina}.xlsx")
    formule = {
        "B3": f'=SUMIFS({R},{M},"{mahina}")',
        "B4": f'=SUMIFS({R},{M},"{pichhla}")',
        "B5": '=IF(B4=0,"pichhla nahi",B3/B4-1)'}
    for i, s in enumerate(SHEHAR, start=9):
        formule[f"B{i}"] = f'=SUMIFS({R},{M},"{mahina}",{S},A{i})'
        formule[f"C{i}"] = f"=B{i}/$B$3"

    with pd.ExcelWriter(path, engine="xlsxwriter") as x:
        wb, w = x.book, x.book.add_worksheet("Report")
        jw = wb.add_worksheet("Jaanch")
        d.to_excel(x, sheet_name="Data", index=False)
        mota = wb.add_format({"bold": True})
        paisa = wb.add_format({"num_format": "#,##0"})
        pct = wb.add_format({"num_format": "0.0%"})
        w.set_column("A:F", 16)
        w.write("A1", f"Riya Mart MIS: {mahina} (sirf pahunche order)", mota)
        w.write_column("A3", ["Bikri", f"Pichhla ({pichhla})", "Badlaav"])
        w.write_row("A8", ["Shehar", "Bikri", "Hissa"], mota)
        w.write_column("A9", SHEHAR)
        for cell, f in formule.items():
            w.write_formula(cell, f, pct if cell == "B5" or cell[0] == "C"
                            else paisa)
        w.write_row("E8", ["Top 5 (value)", "Rs"], mota)
        w.write_column("E9", list(top.index))
        w.write_column("F9", [float(v) for v in top], paisa)
        w.conditional_format(f"C9:C{akhri}", {"type": "data_bar",
                             "min_type": "num", "min_value": 0})
        c = wb.add_chart({"type": "bar"})
        c.add_series({"categories": f"=Report!$A$9:$A${akhri}",
                      "values": f"=Report!$B$9:$B${akhri}"})
        c.set_title({"name": f"{mahina}: shehar ki bikri"})
        c.set_legend({"none": True})
        w.insert_chart("A16", c)
        niyam = {"shehar ka jod = kul": f"SUM(Report!B9:B{akhri})",
                 "pandas = Excel": repr(float(abhi["rakam"].sum()))}
        for i, (naam, f) in enumerate(niyam.items(), start=1):
            jw.write(f"A{i}", naam)
            jw.write_formula(
                f"B{i}", f'=IF(ABS({f}-Report!B3)<0.01,"OK","GALAT")')
        jw.write_row("A3", ["khaali shehar nahi",
                            "OK" if abhi["shehar"].notna().all()
                            else "GALAT"])
        jw.write_row("A4", ["har shehar maujood",
                            "OK" if set(SHEHAR) == set(abhi["shehar"])
                            else "GALAT"])
    r, j = gino(path, "Report"), gino(path, "Jaanch")
    ok = sum(j[f"B{i}"] == "OK" for i in range(1, 5))
    if ok < 4:
        path = path.rename(path.with_name("GALAT-" + path.name))
    return {"mahina": mahina, "bikri": r["B3"], "badlaav": r["B5"],
            "ok": ok, "file": path.name}
```
Chalao, teen mahine aur ek galat mahina:
```ml
import pandas as pd
from mis import report

nateeje = [report(m) for m in ("2026-01", "2026-10", "2025-01")]
for r in nateeje:
    b = r["badlaav"]
    b = f"{b:+.0%}" if not isinstance(b, str) else b
    print(f"{r['mahina']} bani | jaanch: {r['ok']}/4 OK | "
          f"bikri {r['bikri']:.0f} ({b}) | {r['file']}")
pd.DataFrame(nateeje).to_excel("suchi.xlsx", index=False)
try:
    report("2027-03")
except ValueError as e:
    print("ruka:", e)
```
January 2025 mein sirf 4 pahunche order the, har shehar se nahi. Isliye chautha niyam `GALAT` bola aur file ka naam badal gaya. Yahan data galat nahi, dukaan nayi thi. Alarm bajna sahi hai, faisla insaan karega.
