### Q1.1
(a) data engineer, (b) BI developer (kai jagah data analyst), (c) data scientist, (d) data analyst, (e) business analyst. Chhoti company mein (b) aur (d) ek hi insaan karta hai.
### Q1.2
```ml
import re

POSTS = ["Advanced Excel, pivot table", "SQL, Excel, Power BI",
         "Excel, SQL a plus", "SQL, Python, A/B testing", "MS Excel",
         "Power BI, DAX, SQL, Excel", "SQL, Python (pandas), Tableau",
         "PowerBI, MySQL, Excel, Python"]
for pattern in (r"\bsql", r"sql"):
    n = sum(bool(re.search(pattern, p.lower())) for p in POSTS)
    print(f"{pattern:<6} {n} / {len(POSTS)} = {n / len(POSTS):.0%}")
```
75% ho gaya. Par ab `NoSQL` bhi gina jaayega. Isliye pattern badalne ke baad hamesha 10 post khud padh kar milao.
### Q1.3
LinkedIn aur Naukri par "data analyst" + apna sheher likho, sabse naye 20 posts ka text haath se copy karo (website se apne aap uthane ke niyam Chapter 14 mein). Shabd: Excel, SQL, Power BI, Tableau, Python, communication, saal ka anubhav. Report mein likho: kitne posts aur kahan se, kis tareekh ko, aur kaunse shabd kaise gine. Ek hi company ka ek hi post do baar aaya ho to ek gino.
### Q1.4
```ml
from riyamart import bikri

b = bikri()
b = b[b["haal"] == "pahuncha"]
m = b.groupby(b["tareekh"].dt.strftime("%Y-%m"))["rakam"].sum().round()
print(m.tail(3).to_string())
print(f"Nov se Dec: {m.iloc[-1] / m.iloc[-2] - 1:.0%}")
print("aakhri order:", b["tareekh"].max().date())
```
Bhejne se pehle jaancho ki mahina **poora** hai ya nahi. Yahan data 29 December tak hai, to do din baaki hain. Par do din 42% ki giraavat nahi samjha sakte. Yeh sach mein giri hai, aur iska kaaran Chapter 35 mein dhoondhenge.
### Q1.5
"November mein Rs 1.11 lakh ki bikri hui, October se aadhi, kyunki October mein Diwali ki Mithai biki thi. Mithai hata kar dekhein to dono mahine barabar hain, isliye abhi ghabrane ki baat nahi." Doosri line mein matlab hai, sirf number nahi.
### Q2.1
(a) "Kaunse grahak 60 din se nahi aaye, taaki unhe coupon bhejein?" (b) "Pehla order karne walon mein se kitne 30 din mein doosra karte hain, aur kya onboarding badalni chahiye?" (c) "Instagram se aaye grahak ka kharch vasool hota hai ya agle mahine ka budget Google par daalein?" Teeno mein faisla dikh raha hai.
### Q2.2
Kamai = naye student x fees + purane student x renew rate x fees. Aur andar: naye student = demo lene wale x demo se admission ka percent; demo lene wale = visitor x demo ka percent. Guardrail: refund %, aur course poora karne walon ka %. Sirf admission badhaoge to log jhoothe vaade par bhi aa jaayenge, aur refund badhega.
### Q2.3
```ml
from riyamart import saaf

o = saaf()["orders"]
o["timahi"] = o["tareekh"].dt.to_period("Q").astype(str)
r = (o["haal"] == "cancel").groupby(o["timahi"]).agg(["mean", "size"])
r["cancel %"] = (100 * r["mean"]).round(1)
print(r.loc["2026Q2":, ["cancel %", "size"]].to_string())
```
Cancel % yahan bikri girne ki kahani nahi batata. Dhyan do: agar pehle `pahuncha` se chhaan lete to cancel hamesha 0 aata. Rate ke neeche wala number (denominator) hamesha sab order hona chahiye.
### Q2.4
```ml
from riyamart import bikri

b = bikri()
b = b[b["haal"] == "pahuncha"]
t = b.groupby("shehar").agg(bikri=("rakam", "sum"),
                            grahak=("grahak_id", "nunique"),
                            order=("order_id", "nunique"))
t["order_per_grahak"] = (t["order"] / t["grahak"]).round(1)
t["AOV"] = (t["bikri"] / t["order"]).round()
print(t.round().sort_values("bikri", ascending=False)
      .assign(order_per_grahak=t["order_per_grahak"]).to_string())
```
Hypothesis galat nikli. Jaipur ka AOV Rs 559 hai, baaki shehron jaisa hi. Jaipur mein **grahak** zyada hain (168), bas. Order bada karne ka offer yahan se nahi nikalta.
### Q2.5
Tareeka 1: door ke order lena hi band kar do. Tareeka 2: "pahuncha" button gate par pahunchne se pehle daba do. Guardrail: kitne order mana kiye, grahak ki "nahi mila" shikayat, cancel %. Metric ke saath ek sample ko phone karke bhi jaancho.
### Q3.1
Aadhaar: id (aur niji jaankari). Jersey number: id ya categorical, iska average bekaar hai. Tapmaan: numeric. "Bahut achha / theek / kharab": ordinal. IFSC: id/code. Bijli ke unit: numeric. Janm tithi: date (aur niji). WhatsApp message: text, unstructured.
### Q3.2
```ml
from riyamart import saaf

s = saaf()["saaman"]
for c in ("saaman_id", "saaman", "daam"):
    print(f"{c:<10} dohri: {s.duplicated(c).sum()}")
```
Aaj `saaman` aur `daam` dono alag-alag hain, par yeh ittefaq hai. Kal "Chips" ka naam "Chips 50g" ho gaya to purane order anaath ho jaayenge. Id ka koi matlab nahi hota, isliye use badalne ki zaroorat bhi nahi padti.
### Q3.3
```ml
import pandas as pd

def kism(s):
    t = s.dropna().astype(str)
    if s.dtype == "str" and t.str.fullmatch(r"\d+").all():
        return "code"
    return "categorical ya text"

print(kism(pd.Series(["011045", "302001"])))
print(kism(pd.Series(["Pune", "Delhi"])))
```
Text ke roop mein aaye ank aksar PIN, phone ya account number hote hain. Unhe number mat banao.
### Q3.4
Label: `30_din_mein_dobara` (haan/na). Feature: `zariya`, pehle order ki rakam, `shehar`. Leakage: kul orders ki ginti aur aakhri order ki tareekh, kyunki dono pehle order ke **baad** ki baatein jaante hain. Ek aur baat: jo pichhle 30 din mein aaye unka label abhi pata hi nahi hai, unhe hata do.
### Q3.5
```ml
from riyamart import saaf

d = saaf()
o = d["orders"].assign(fee=30)
j = o.merge(d["items"], on="order_id", validate="1:m")
print("sahi fee  :", o["fee"].sum())
print("galat fee :", j["fee"].sum())
print("theek kiya:", j.drop_duplicates("order_id")["fee"].sum())
```
Order wala number order wali table se hi jodo. Join ke baad jodna hi ho to pehle order par ek row karo.
### Q4.1
(a) mean x log, yani seedha jod. (b) median, warna do director sab badal denge. (c) p90 ya p95: vaada wahi karo jo 10 mein 9 baar poora ho. (d) mean, saath mein std, taaki pata chale kisi din kitni zyada lag sakti hai.
### Q4.2
```ml
from riyamart import bikri

b = bikri()
b = b[b["haal"] == "pahuncha"]
o = b.groupby(["order_id", "shehar"], as_index=False)["rakam"].sum()
t = o.groupby("shehar")["rakam"].agg(["mean", "median", "size"])
t["farak"] = t["mean"] - t["median"]
print(t.round().astype(int).sort_values("farak").to_string())
```
Pune mein sabse zyada, Rs 141. Wahan kuch bade order mean ko zyada kheench rahe hain. Par farak har shehar mein hai, isliye report mein median zaroor likho.
### Q4.3
1 percentage point kam, ya 25 percent kam ((4 - 3) / 4). Boss ko: "return 4% se 3% hua". Dono number likh do to galatfehmi ho hi nahi sakti.
### Q4.4
```ml
x = 100
for b in (1.10, 0.90, 1.10):
    x *= b
    print(round(x, 2))
```
Aakhir mein 108.9, yani kul 8.9% badha, 10% nahi. Percent badlaav judte nahi, gunaa hote hain.
### Q4.5
```ml
import pandas as pd

t = pd.DataFrame({"teacher": ["A", "A", "B", "B"],
                  "class": ["aasaan", "mushkil"] * 2,
                  "bachche": [20, 80, 80, 20],
                  "pass": [19, 48, 72, 10]})
t["%"] = (100 * t["pass"] / t["bachche"]).round()
print(t.to_string(index=False))
g = t.groupby("teacher")[["bachche", "pass"]].sum()
print((100 * g["pass"] / g["bachche"]).round().to_string())
```
A dono class mein behtar, par use mushkil class ke 80 bachche mile. Jod kar B aage dikhta hai.
### R1.1
Data engineer: raat ka job fail hua kya, table bhari kya. BI developer: dashboard ka refresh aur data model theek hai kya. Analyst: sabko batata hai ki aaj ka number kab milega, aur tab tak purana number bhejne layak hai ya nahi.
### R1.2
Kitne posts, aur kis source se? Kis role aur kis anubhav ke? Kab ke, aur "chahiye" kaise gina: shabd dhoond kar ya company ki list se?
### R1.3
Metric: aaj kitne tiffin gaye. KPI: mahine mein kitne bachchon ne tiffin jaari rakha. Guardrail: bacha hua khaana ya pet kharab hone ki shikayat.
### R1.4
`items` mein ek row ek order ki ek **line** hai. 4 cheezon wala order 4 baar ginega. Sahi: `items["order_id"].nunique()`.
### R1.5
Label: `loan_chuka_diya`. Feature: loan lete waqt ki mahine ki kamai. Id: `loan_id`. Leakage: `recovery_agent_ka_naam`, jo tabhi bharta hai jab koi nahi chukata.
### R1.6
```ml
margin, bikri = [10, 20, 30], [100, 50, 10]
kul = sum(m * b for m, b in zip(margin, bikri)) / sum(bikri)
print("weighted:", kul, "| seedha:", sum(margin) / 3)
```
14.4%. Seedha average 20% bolta, jo galat hai.
### R1.7
p90 aur p95, aur vaade se late order ka percent. Average ke andar kuch bahut late order chhupe ho sakte hain. Phir ilaake aur ghante ke hisaab se todo.
### R1.8
Yeh dekh kar kya faisla loge? Kis se tulna karni hai aur kis samay ki? Kab tak aur kis roop mein chahiye?
### P1
```ml
import pandas as pd
from pandas.api import types as T
from riyamart import bikri, saaf

NIJI = {("grahak", "naam")}
KEYS = {"grahak": ["grahak_id"], "saaman": ["saaman_id"],
        "orders": ["order_id"], "items": ["order_id", "saaman_id"]}
RISHTE = [("orders", "grahak_id", "grahak"), ("items", "order_id", "orders"),
          ("items", "saaman_id", "saaman")]
MATLAB = {
    ("grahak", "grahak_id"): "grahak ki pehchaan",
    ("grahak", "naam"): "pehla naam, NIJI",
    ("grahak", "shehar"): "delivery ka shehar",
    ("grahak", "kab_juda"): "account banne ki tareekh",
    ("grahak", "zariya"): "kahan se pata chala",
    ("saaman", "saaman_id"): "product ki pehchaan",
    ("saaman", "saaman"): "product ka naam",
    ("saaman", "category"): "product ka dher",
    ("saaman", "daam"): "aaj ka bechne ka daam, Rs",
    ("saaman", "laagat"): "kharid ka daam, Rs",
    ("orders", "order_id"): "order ki pehchaan",
    ("orders", "grahak_id"): "kis grahak ka",
    ("orders", "tareekh"): "order lagne ki tareekh",
    ("orders", "haal"): "pahuncha, cancel, wapas; order ke BAAD bharta hai",
    ("orders", "payment"): "UPI, COD, Card",
    ("orders", "chhoot"): "poore order par chhoot, percent",
    ("items", "order_id"): "kis order ki line",
    ("items", "saaman_id"): "kaunsa product",
    ("items", "kitne"): "kitne packet",
    ("items", "daam"): "us din ka ek packet ka daam, Rs"}

def kism(s):
    if T.is_datetime64_any_dtype(s): return "date"
    if s.name.endswith("_id"): return "id"
    if T.is_numeric_dtype(s):
        return "numeric" if s.nunique() > 10 else "numeric, kam value"
    return "categorical" if s.nunique() / len(s) < .5 else "text"

def dictionary(d):
    rows = []
    for naam, t in d.items():
        for c in t:
            if (naam, c) not in MATLAB:
                raise ValueError(f"matlab likho: {naam}.{c}")
            udaharan = "(niji)" if (naam, c) in NIJI else str(t[c].iloc[0])
            rows.append([naam, c, kism(t[c]), t[c].nunique(),
                         round(100 * t[c].isna().mean(), 1), udaharan,
                         MATLAB[naam, c]])
    return pd.DataFrame(rows, columns=["table", "column", "kism", "alag",
                                       "khaali %", "udaharan", "matlab"])

def keys(d):
    out = [[f"{n}: {' + '.join(k)}", int(d[n].duplicated(k).sum())]
           for n, k in KEYS.items()]
    out += [[f"{a}.{c} -> {b}", int((~d[a][c].isin(d[b][c])).sum())]
            for a, c, b in RISHTE]
    return pd.DataFrame(out, columns=["jaanch", "gadbad"])

def kpi(d):
    b = bikri(d)
    b = b[b["tareekh"].dt.year == 2026]
    ok = b[b["haal"] == "pahuncha"]
    order = ok.groupby("order_id")["rakam"].sum()
    sab = d["orders"][d["orders"]["tareekh"].dt.year == 2026]
    return pd.Series({
        "bikri": ok["rakam"].sum(), "orders": len(order),
        "AOV mean": order.mean(), "AOV median": order.median(),
        "margin %": 100 * ok["munafa"].sum() / ok["rakam"].sum(),
        "bura %": 100 * (sab["haal"] != "pahuncha").mean(),
    }).round(1).rename_axis("kpi").reset_index(name="2026")

PLAN = pd.DataFrame({
    "sawaal": "Q4 2026 mein bikri kyun giri?",
    "faisla": "marketing ka paisa naye grahak par ya purane par",
    "hypothesis": "naye grahak aana band ho gaye",
    "metric": "active grahak, order per grahak, AOV",
    "guardrail": "margin %, bura %",
    "had": "marketing kharch ka data nahi hai"}.items(),
    columns=["cheez", "jawab"])

d = saaf()
sheets = {"Dictionary": dictionary(d), "Keys": keys(d),
          "KPI": kpi(d), "Plan": PLAN}
with pd.ExcelWriter("dossier.xlsx") as w:
    for naam, t in sheets.items():
        t.to_excel(w, sheet_name=naam, index=False)

wapas = pd.read_excel("dossier.xlsx", sheet_name=None)
print(wapas["Dictionary"][["table", "column", "kism", "alag",
                           "udaharan"]].head(8).to_string(index=False))
print(wapas["Keys"].to_string(index=False))
print(wapas["KPI"].to_string(index=False))
print(f"{len(d)} tables, {len(wapas['Dictionary'])} columns, "
      f"{wapas['Keys']['gadbad'].sum()} key gadbad")
```
Extra challenge: gandi files par ek jhalak:
```ml
import pandas as pd
from riyamart import ganda

f = ganda()
o = pd.read_csv(f / "orders.csv")
o.columns = o.columns.str.strip()
i = pd.read_csv(f / "items.csv")
print("orders key dohri:", o.duplicated("Order ID").sum())
print("galat kism      :", {"Tareekh": str(o["Tareekh"].dtype),
                            "Chhoot": str(o["Chhoot"].dtype),
                            "daam": str(i["daam"].dtype)})
print("payment ke alag naam:", sorted(o["Payment"].dropna().unique()))
```
Primary key toot gayi, tareekh, chhoot aur daam text ban gaye, aur payment ke 3 naam 6 ho gaye (chhote akshar aur peeche khaali jagah). Part 4 isi list ko theek karta hai.
