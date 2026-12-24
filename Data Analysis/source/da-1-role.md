## Is book ko kaise padhein

Yeh book ek naukri ke liye hai: **Data Analyst**. Har chapter do sawaal ka jawab deta hai: analyst kaam par iska kya karta hai, aur interview mein kya poocha jaata hai.

**Pehle kya aana chahiye?** Python book ke Part 1 aur 2 (list, dictionary, function). NumPy aur Pandas ki books isi folder mein hain. Pandas ke Chapter 1 se 4 padh kar aao, baaki saath-saath padh sakte ho.

**Kram:** Excel, SQL, safai, EDA, chart, dashboard, naukri. Yahi kram kaam mein bhi chalta hai: pehle data lao, phir saaf karo, phir samjho, phir dikhao.

**Har chapter ka tareeka wahi hai:** kahani, matlab, code, line by line, galti, practice. Hints sawaal ke neeche hain, poore jawab alag Solutions PDF mein. Pehle khud socho.

**Excel aur Power BI ke baare mein sach:** yeh dono program book banane wale computer par nahi the. Excel ke formule humne file mein likhe, aur ek Python library (`formulas`) se ginwaye. Jo wahan nahi chala, uske paas saaf likha hai ki output nahi dikhaya. Tum unhe apne Excel mein zaroor chalao.

**Install karo:**

```sh norun
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install pandas numpy matplotlib seaborn openpyxl xlsxwriter
pip install duckdb pyarrow requests lxml beautifulsoup4
pip install pandera sqlalchemy fastapi uvicorn pytest formulas
```

Dashboard wali libraries (Plotly, Streamlit) apne chapter mein aayengi. Excel nahi hai to **Excel for the web** (browser wala, Microsoft account se) ya LibreOffice se shuru kar sakte ho.

## Study Plan: tick lagate jao

{{TICKS}}

# Part 1: Role aur soch

## Riya Mart: poori guide ka ek hi data

Is guide mein ek hi nakli dukaan chalegi: **Riya Mart**, ek online kirana app. Data hum khud banate hain, isliye har computer par bilkul same milega. Asli company ka data aisa hi hota hai: kai table, aur kachchi file mein dher saari gandagi.

| Table | Ek row ka matlab | Khaas columns |
|---|---|---|
| `grahak` | ek customer | `grahak_id`, `naam`, `shehar`, `kab_juda`, `zariya` |
| `saaman` | ek product | `saaman_id`, `saaman`, `category`, `daam`, `laagat` |
| `orders` | ek order | `order_id`, `grahak_id`, `tareekh`, `haal`, `payment`, `chhoot` |
| `items` | order ki ek line | `order_id`, `saaman_id`, `kitne`, `daam` |

Yeh file ek baar bana lo, `riyamart.py` naam se. `saaf()` saaf table deta hai. `ganda()` wahi data asli duniya jaisi gandagi ke saath CSV, Excel aur JSON mein likhta hai:

```python lib=riyamart.py
"""Riya Mart: nakli dukaan ka data. Seed pakka hai, har baar same."""
import numpy as np
import pandas as pd
from pathlib import Path

SAAMAN = [("Doodh 1L", "Dairy", 60, 52), ("Paneer 200g", "Dairy", 90, 70),
          ("Dahi 400g", "Dairy", 45, 36), ("Atta 5kg", "Anaaj", 260, 225),
          ("Chawal 5kg", "Anaaj", 420, 350), ("Toor Dal", "Anaaj", 160, 138),
          ("Chips", "Snacks", 20, 13), ("Namkeen 400g", "Snacks", 110, 78),
          ("Biscuit", "Snacks", 30, 21), ("Chai 500g", "Drinks", 280, 215),
          ("Coffee 100g", "Drinks", 190, 140), ("Cola 1L", "Drinks", 65, 48),
          ("Sabun", "Ghar", 40, 28), ("Detergent 1kg", "Ghar", 130, 98),
          ("Mithai Box", "Tyohaar", 450, 300)]
SHEHAR = ["Jaipur", "Delhi", "Pune", "Lucknow", "Indore"]


def saaf(n_grahak=600, n_orders=6000, seed=7):
    r = np.random.default_rng(seed)
    din0 = pd.Timestamp("2025-01-01")
    grahak = pd.DataFrame({
        "grahak_id": np.arange(1, n_grahak + 1),
        "naam": r.choice(["Riya", "Aman", "Zoya", "Dev", "Meera", "Kabir",
                          "Isha", "Arjun"], n_grahak),
        "shehar": r.choice(SHEHAR, n_grahak, p=[.3, .25, .2, .15, .1]),
        "kab_juda": din0 + pd.to_timedelta(
            np.sort(r.integers(0, 540, n_grahak)), unit="D"),
        "zariya": r.choice(["Dost", "Instagram", "Google", "Offline"],
                           n_grahak, p=[.35, .3, .25, .1])})
    saaman = pd.DataFrame(SAAMAN,
                          columns=["saaman", "category", "daam", "laagat"])
    saaman.insert(0, "saaman_id", np.arange(101, 101 + len(saaman)))

    # orders: weekend aur Diwali mein zyada, kuch grahak bahut wafadaar
    wafa = r.gamma(0.8, 1.0, n_grahak) + 0.05
    g = r.choice(n_grahak, n_orders, p=wafa / wafa.sum())
    juda = (grahak["kab_juda"].to_numpy()[g] - din0.to_datetime64()
            ) // np.timedelta64(1, "D")
    din = juda + (r.beta(1.0, 1.4, n_orders) * (730 - juda)).astype(int)
    tareekh = din0 + pd.to_timedelta(din, unit="D")
    vazan = 1 + 0.5 * (tareekh.day_of_week >= 5) + 1.5 * (
        (tareekh.month == 10) & (tareekh.day >= 10))
    rakho = np.sort(r.choice(n_orders, int(n_orders * .8), replace=False,
                             p=vazan / vazan.sum()))
    orders = pd.DataFrame({
        "grahak_id": g[rakho] + 1, "tareekh": tareekh[rakho],
        "haal": r.choice(["pahuncha", "cancel", "wapas"], len(rakho),
                         p=[.9, .06, .04]),
        "payment": r.choice(["UPI", "COD", "Card"], len(rakho),
                            p=[.62, .25, .13]),
        "chhoot": r.choice([0, 5, 10, 20], len(rakho), p=[.6, .2, .15, .05])})
    orders = orders.sort_values(["tareekh", "grahak_id"], ignore_index=True)
    orders.insert(0, "order_id", np.arange(5001, 5001 + len(orders)))

    # items: Mithai sirf October mein zyada
    kitni = r.integers(1, 5, len(orders))
    kaun = np.repeat(np.arange(len(orders)), kitni)
    p = np.array([9, 5, 6, 5, 4, 5, 9, 5, 8, 4, 3, 6, 5, 4, 1.0])
    diwali = np.where(np.arange(15) == 14, 25, p)
    oct_ = (orders["tareekh"].dt.month == 10).to_numpy()[kaun]
    s = np.where(oct_, r.choice(15, len(kaun), p=diwali / diwali.sum()),
                 r.choice(15, len(kaun), p=p / p.sum()))
    items = pd.DataFrame({
        "order_id": orders["order_id"].to_numpy()[kaun],
        "saaman_id": s + 101, "kitne": r.integers(1, 4, len(kaun)),
        "daam": saaman["daam"].to_numpy()[s]})
    items = items.drop_duplicates(["order_id", "saaman_id"],
                                  ignore_index=True)
    return {"grahak": grahak, "saaman": saaman,
            "orders": orders, "items": items}


def bikri(d=None):
    """Sab jod kar ek chaudi table: ek row = order ki ek line."""
    d = d or saaf()
    t = (d["items"].merge(d["orders"], on="order_id", validate="m:1")
         .merge(d["grahak"], on="grahak_id", validate="m:1")
         .merge(d["saaman"].drop(columns="daam"), on="saaman_id",
                validate="m:1"))
    t["rakam"] = t["kitne"] * t["daam"] * (1 - t["chhoot"] / 100)
    t["munafa"] = t["rakam"] - t["kitne"] * t["laagat"]
    return t


def ganda(folder="kachcha", seed=11):
    """Asli duniya jaisi files: alag likhavat, khaali khaane, dohraav."""
    r, f, d = np.random.default_rng(seed), Path(folder), saaf()
    f.mkdir(exist_ok=True)
    o = d["orders"].copy()
    n = len(o)
    t = o["tareekh"]
    o["tareekh"] = np.where(r.random(n) < .3, t.dt.strftime("%d/%m/%Y"),
                            t.dt.strftime("%Y-%m-%d"))
    o["payment"] = np.where(r.random(n) < .2, o["payment"].str.lower() + " ",
                            o["payment"])
    o.loc[r.random(n) < .04, "payment"] = None
    o["chhoot"] = o["chhoot"].astype(str) + "%"
    o = pd.concat([o, o.sample(60, random_state=1)], ignore_index=True)
    o.columns = [" Order ID", "Grahak ID", "Tareekh", "Haal", "Payment ",
                 "Chhoot"]
    o.to_csv(f / "orders.csv", index=False)

    g = d["grahak"].copy()
    galat = {"Delhi": "New Delhi", "Jaipur": "jaipur ", "Pune": "PUNE"}
    m = r.random(len(g)) < .25
    g.loc[m, "shehar"] = g.loc[m, "shehar"].replace(galat)
    g.loc[r.random(len(g)) < .05, "zariya"] = None
    g.to_excel(f / "grahak.xlsx", index=False)

    i = d["items"].copy()
    i["daam"] = i["daam"].astype(object)
    i.loc[r.random(len(i)) < .1, "daam"] = "Rs " + i["daam"].astype(str)
    i.loc[i.sample(8, random_state=2).index, "kitne"] = [500, 999, -1, 0] * 2
    i.to_csv(f / "items.csv", index=False)
    d["saaman"].to_json(f / "saaman.json", orient="records")
    return f
```

Chalo dekhein kya bana:

```ml
from riyamart import saaf, bikri

d = saaf()
for naam, t in d.items():
    print(f"{naam:<7} {t.shape[0]:>6} rows, {t.shape[1]} columns")
b = bikri(d)
print("bikri() ", b.shape)
print("pehla order:", d["orders"]["tareekh"].min().date(),
      "| aakhri:", d["orders"]["tareekh"].max().date())
print(d["orders"]["haal"].value_counts().to_string())
```

Do baatein abhi se yaad rakho. `bikri()` mein ek row **ek order ki ek line** hai, poora order nahi. Aur `cancel` aur `wapas` wale order bhi usi mein hain. Unhe bikri mein jodna is guide ki sabse aam galti hogi.

## 1. Data analyst karta kya hai: mohalle ka cricket scorer

### Kahani
Mohalle ki team ka scorer Aman khud batting nahi karta. Par captain har faisle se pehle usi ko dekhta hai: "aakhri 5 over mein kaun run deta hai?" Aman register kholta hai, ginta hai, aur ek line mein bolta hai: "Dev ko mat dena, 12 run har over". Data analyst company ka scorer hai. Uska kaam register rakhna nahi, **faisla aasaan karna** hai.

### Matlab kya hai
**Data analyst** = jo data se sawaal ka jawab nikaalta hai aur use aise batata hai ki koi faisla le sake.

Aas-paas ke role aksar mil jaate hain. Farak sawaal se samjho:

| Role | Roz ka sawaal | Zyada auzaar | Deta kya hai |
|---|---|---|---|
| **Data analyst** | kya hua, kyun hua? | SQL, Excel, BI, Python | jawab, report, dashboard |
| **BI analyst / BI developer** | sab ek hi number kaise dekhein? | Power BI, DAX, SQL | dashboard, data model |
| **Business analyst** | kaam ka tareeka kaise badlein? | Excel, meeting, document | requirement, process |
| **Data scientist** | aage kya hoga? | Python, statistics, ML | model, experiment |
| **Data engineer** | data samay par, sahi kaise aaye? | SQL, Python, pipeline | saaf table, warehouse |

- **BI** = Business Intelligence. Company ke number ko dashboard mein rozana dikhana.
- **MIS** = Management Information System. India mein "MIS executive" aksar roz ki Excel report banata hai. Bahut log yahin se analyst bante hain.
- **Ad-hoc** sawaal = achanak aaya ek baar ka sawaal.
- **Stakeholder** = jise tumhare jawab se faisla lena hai.

Naam par mat jao. Ek company ka "business analyst" doosri company ka "data analyst" hota hai. **Job description** padho.

**Level** aam taur par aise hote hain. Saal har company mein alag hain, isliye kaam dekho:

| Level | Tumse kya umeed |
|---|---|
| **Fresher / junior** | bataye hue sawaal ka sahi number, samay par |
| **Analyst** | dhundhle sawaal ko khud saaf karna, dashboard sambhalna |
| **Senior** | galat sawaal ko rokna, metric tay karna, doosron ka kaam jaanchna |
| **Lead / manager** | kis sawaal par team ka samay jaaye, yeh chunna |

**2026 mein India ke job posts kya maangte hain?** Do ginti dekho, dono ki apni had hai:

| Skill | AccioJob: fresher drives | BeInCareer: LinkedIn posts |
|---|---|---|
| Excel | 86% | 38% |
| SQL | 61% | 68% |
| Power BI | 45% | 58% |
| Python | 39% | 30% |
| Tableau | 3% | 18% |
| Communication | 41% | 78% |
| **Sample** | 392 hiring drives, 1 Jan se 3 Dec 2026 | 50 posts, 22 Nov 2026 |

AccioJob ke drives data analyst aur business analyst ke hain, sirf freshers ke. 2 saal ya zyada anubhav wale role usne hata diye. Company khud coaching bechti hai, isliye uska sample sirf wahi companies hain jo uske paas aayi. BeInCareer ne LinkedIn ke "data analyst", "business analyst" aur "power bi developer" posts padhe, aur un 50 mein sirf 3 fresher ke layak the.

Excel 86% hai ya 38%? **Dono sahi ho sakte hain.** Log alag, posts alag, ginne ka tareeka alag. BeInCareer khud likhta hai ki Excel shayad kam gina gaya, kyunki kai post use likhte hi nahi. Kaam ki baat dono mein ek hai: Excel, SQL, Power BI aur Python, saath mein apni baat samjhana. Isi kram mein yeh book chalti hai.

### Code
Aise survey bante kaise hain? 8 nakli posts par khud banao. Tab pata chalega ki percent kitni aasani se hilta hai:

```ml
import re

POSTS = [   # nakli job posts, asli jaisi likhavat
    "Fresher Data Analyst. Advanced Excel, pivot table, MIS report.",
    "Data Analyst: SQL, Excel, Power BI. Good communication.",
    "Business Analyst. Excel, stakeholder communication, SQL a plus.",
    "Analyst, product team. SQL, Python, A/B testing, dashboards.",
    "MIS Executive. MS Excel, VLOOKUP, daily report.",
    "BI Analyst. Power BI, DAX, SQL, Excel. 2+ years.",
    "Data Analyst. SQL, Python (pandas), Tableau. 3+ years.",
    "Data Analyst. PowerBI, MySQL, Excel, Python.",
]
SKILL = {"Excel": r"excel", "SQL": r"\bsql", "Power BI": r"power ?bi",
         "Python": r"python", "Communication": r"communicat"}

def hissa(posts):
    return {s: sum(bool(re.search(p, x.lower())) for x in posts)
            / len(posts) for s, p in SKILL.items()}

sab = hissa(POSTS)
naye = hissa([p for p in POSTS if not re.search(r"\d\+ years", p)])
print(f"{'skill':<15}{'sab 8':>7}{'2+ saal wale hata kar':>24}")
for s in SKILL:
    print(f"{s:<15}{sab[s]:>7.0%}{naye[s]:>24.0%}")
```

Ab analyst ka asli din. Subah 10 baje Riya Mart ki malkin likhti hai: "November mein bikri aadhi ho gayi kya?? Dopahar tak batao."

```ml
from riyamart import bikri

b = bikri()
b["mahina"] = b["tareekh"].dt.strftime("%Y-%m")
print("kachcha jod, Nov:",
      round(b.loc[b["mahina"] == "2026-11", "rakam"].sum()))

sahi = b[b["haal"] == "pahuncha"]          # cancel, wapas bikri nahi
nov = sahi[sahi["mahina"] == "2026-11"]
okt = sahi[sahi["mahina"] == "2026-10"]
print("sahi jod, Nov   :", round(nov["rakam"].sum()))
print("sahi jod, Oct   :", round(okt["rakam"].sum()))
print(f"badlaav         : {nov['rakam'].sum() / okt['rakam'].sum() - 1:.0%}")

def bina_mithai(t):
    return t.loc[t["category"] != "Tyohaar", "rakam"].sum()
print("bina Mithai, Oct:", round(bina_mithai(okt)))
print("bina Mithai, Nov:", round(bina_mithai(nov)))

pichhla = sahi.loc[sahi["mahina"] == "2025-11", "rakam"].sum()
print("Nov 2025        :", round(pichhla))
```

### Line by line
- Pehle code mein SQL 62% aaya, yani 8 mein 5. Par aakhri post `MySQL` maang raha hai, aur `\bsql` (shabd ki shuruaat mein sql) use nahi pakadta. Sahi ginti 6 hai. Asli survey mein bhi aisi galti hoti hai.
- 2+ saal wale do post hatate hi Excel 75% se 83% ho gaya aur SQL 62% se 50%. Data wahi hai, sirf **sample** badla. Upar ki table ka farak bhi aise hi banta hai.
- `kachcha jod` 121224 tha, sahi 111386. Kareeb 10 hazaar cancel aur wapas order ke the.
- "Aadhi ho gayi" sach hai: 50% kam. Par October mein Mithai Box biki thi. Mithai hata kar October 101522 aur November 101666 hai, yani baaki dukaan wahin ki wahin khadi hai.
- Nov 2025 se tulna karo to bikri badhi hai. Tyohaar wale dhande mein pichhle **mahine** se nahi, pichhle **saal ke usi mahine** se bhi milao.

Dopahar ka jawab aisa hoga. Pehle faisla, phir saboot, phir agla kadam:

```text
Haan, November Rs 1.11 lakh, October se 50% kam.
Kaaran: October mein Diwali ki Mithai. Use hata dein to
October aur November lagbhag barabar hain.
Pichhle November se 40% zyada.
Dhyan: sirf pahunche hue order gine hain.
Agla kadam: December bhi girta dikh raha hai, kal tak dekh kar bataunga.
```

Baaki din mein kya hota hai? Ek aam din mein thoda SQL, thodi safai, ek dashboard ki shikayat, do meeting, aur bahut saara "yeh number kahan se aaya?" Chart banana sabse chhota hissa hai.

### Galti mat karna
- "Number bhej diya, kaam khatam." Number ke saath uska matlab aur had bhi bhejo.
- 10 auzaar ek saath mat seekho. Ek role ke 20 post kholo, khud gino, phir kram banao (Practice Q1.3).
- Kisi blog ka "90% companies" dekh kar daro mat. Pehle poochho: kitne posts, kahan ke, kis tareekh ke?

**Interview mein:** "Data analyst aur data scientist mein farak?" Rata hua jawab mat do. Ek hi data par do sawaal bolo: "bikri kyun giri" analyst ka hai, "agle mahine kaunsa grahak chhod jaayega" scientist ka.

### Yaad rakho
Analyst ka maal chart nahi, sahi faisla hai. Survey ka percent sample ke saath hi padho.

### Practice
Q1.1 Kaun sa role: (a) roz raat orders ki table bharna, (b) dashboard mein nayi KPI jodna, (c) "kaunsa grahak chhod jaayega" ka model, (d) "Pune mein cancel kyun badhe", (e) refund ka naya process likhna.
Q1.2 `SKILL` ka SQL pattern theek karo taaki `MySQL` bhi gina jaaye. Ab kitne percent?
Q1.3 Apne sheher ke 20 asli posts ka text ek list mein daalne ka plan likho: kahan se, kaunse shabd, aur kaunsi 3 baatein report mein zaroor likhoge?
Q1.4 December 2026 ki sahi bikri nikaalo aur November se milao. Jawab bhejne se pehle kaunsi ek cheez jaanchoge?
Q1.5 Malkin ko bhejne wala jawab do line mein likho, bina kisi technical shabd ke: "sahi Nov 111386, Oct 222662, bina Mithai lagbhag barabar".

## 2. Sawaal se faisle tak: Dadi ka ghar kharch

### Kahani
Dadi ne poocha: "is mahine paisa zyada kyun gaya?" Riya turant bill jodne lagi. Aman ne roka: "Dadi, zyada matlab kis se zyada? Aur jaan kar karogi kya?" Dadi boli: "doodh wale ko badlun ya bijli bachaun, yeh tay karna hai." Ab sawaal saaf tha. Sirf doodh aur bijli ke bill dekhne the, saare nahi.

### Matlab kya hai
- **Business question** = woh sawaal jiske jawab se koi kuch alag karega. "Bikri dikhao" sawaal nahi hai. "Diwali ke baad discount band karein ya nahi" sawaal hai.
- **Metric** = naapne layak number, jiski pakki paribhasha ho. "Active grahak = jisne pichhle 30 din mein kam se kam 1 order paaya."
- **KPI** (Key Performance Indicator) = woh thode se metric jinse company apni jeet-haar naapti hai. Har KPI metric hai, har metric KPI nahi.
- **Metric tree** = bade number ko chhote number mein todna, taaki pata chale kaunsi daal hili.
- **Guardrail** = woh number jo bigadna nahi chahiye jab hum doosra number badha rahe hain. Bikri badhao, par munafa ya cancel rate mat bigaado.
- **Hypothesis** = jaanchne layak andaza. "Bikri isliye giri kyunki kam grahak aaye." Data ise galat bhi saabit kar sake, tabhi hypothesis hai.
- **Analysis plan** = kaam se pehle ek panne ka note: sawaal, metric, data, tareeka, kab tak.

Riya Mart ka metric tree:

```text
Bikri
 = Grahak  x  Order per grahak  x  AOV
                                   = Line per order x Rakam per line
 Guardrail: margin %, cancel %, wapas %
```

**AOV** = Average Order Value, ek order ki average rakam.

Sawaal lene ke waqt **stakeholder se yeh 6 baatein** poochho. Yeh aadat tumhe aadhe kaam se bachayegi:

1. Is jawab se kaunsa faisla hoga?
2. Kaun faisla lega, aur kab tak?
3. Kis se tulna: pichhla mahina, pichhla saal, ya target?
4. "Bikri" mein kya gina jaata hai: cancel, wapas, discount, tax?
5. Tumhe khud kya lagta hai, kya hua hoga?
6. Jawab kaisa chahiye: ek line, sheet, ya dashboard?

### Code
Metric tree ko teen timahi (quarter) par chalao. Aakhri column batata hai ki kaunsi daal hili:

```ml
import pandas as pd
from riyamart import bikri

b = bikri()
b = b[b["haal"] == "pahuncha"]
b["timahi"] = b["tareekh"].dt.to_period("Q").astype(str)

def ped(t):
    grahak, order = t["grahak_id"].nunique(), t["order_id"].nunique()
    return pd.Series({
        "bikri": t["rakam"].sum(),
        "grahak": grahak,
        "order per grahak": order / grahak,
        "AOV": t["rakam"].sum() / order,
        "line per order": len(t) / order,
        "margin %": 100 * t["munafa"].sum() / t["rakam"].sum()})

p = pd.DataFrame({q: ped(b[b["timahi"] == q])
                  for q in ["2026Q2", "2026Q3", "2026Q4"]})
p["Q3 se Q4 %"] = 100 * (p["2026Q4"] / p["2026Q3"] - 1)
print(p.round(1).to_string())

q = p["2026Q3"]
wapas = q["grahak"] * q["order per grahak"] * q["AOV"]
print("ped ka gunaa bikri ke barabar?", round(wapas) == round(q["bikri"]))
```

Ab ek hypothesis. Marketing kehti hai: "20% chhoot dene se log zyada saamaan lete hain". **Guardrail** saath mein dekho:

```ml
from riyamart import bikri

b = bikri()
b = b[b["haal"] == "pahuncha"]
b["bina_chhoot"] = b["kitne"] * b["daam"]

t = b.groupby("chhoot").agg(
    order=("order_id", "nunique"), tokri=("bina_chhoot", "sum"),
    rakam=("rakam", "sum"), munafa=("munafa", "sum"))
print((t[["tokri", "rakam", "munafa"]].div(t["order"], axis=0))
      .round().astype(int).assign(order=t["order"]).to_string())
print("margin %:", (100 * t["munafa"] / t["rakam"]).round(1).to_dict())
```

Kaam shuru karne se pehle ka plan aisa dikhta hai:

```text
Sawaal     : 20% chhoot band karein ya nahi?
Faisla     : marketing head, shukravar tak
Hypothesis : 20% chhoot se tokri badi hoti hai
Galat kab  : tokri bina chhoot walon jitni ya chhoti nikle
Metric     : tokri (chhoot se pehle ki rakam) per order
Guardrail  : munafa per order, margin %
Data       : orders + items, 2025-26, sirf pahunche hue
Had        : chhoot kise mili, yeh kisne tay kiya pata nahi
Jawab      : ek chart + do line
```

### Line by line
- `p` mein Q4 ki bikri Q3 se 24% giri. Grahak 19.9% kam, order per grahak 20% kam. AOV ulta 18.6% **badha**. To "log kam kharch kar rahe hain" wali baat galat hai. Log kam aa rahe hain, aur kam baar.
- `ped ka gunaa` barabar aaya. Metric tree ki pehli jaanch yahi hai: daaliyan jod ya gunaa kar wapas bada number bane. Nahi bana to kahin ginti dohri hai.
- AOV aur margin dono Q4 mein upar hain. Q4 mein October hai, yani Mithai. Yeh sirf shak hai, saboot Chapter 35 mein nikaalenge.
- Chhoot wali table: `tokri` chhoot se pehle ki rakam hai. Bina chhoot Rs 581, 20% chhoot par Rs 568. Tokri badi nahi hui, yani hypothesis ko is data se koi sahara nahi mila.
- Munafa per order dekho: bina chhoot Rs 128, 20% par Rs 13. Guardrail na dekhte to "20% wale bhi theek order dete hain" bol kar nikal jaate.
- **Had** wali line zaroori hai. Humne sirf dekha hai, experiment nahi kiya. Ho sakta hai chhoot kisi khaas grahak ko hi mili ho. Pakka jawab A/B test se aata hai, Chapter 23.

### Galti mat karna
- **Vanity metric** mat pakdo: "kul app download" hamesha badhta hi hai. Poochho: yeh number neeche bhi ja sakta hai kya? Aur neeche gaya to koi kuch karega?
- Ek metric ki do paribhasha mat chalne do. Finance ki bikri tax ke saath, marketing ki bina tax: meeting ka poora ghanta isi mein jaata hai.
- Jab metric hi target ban jaaye to log usi ko khush karne lagte hain. "Zyada order" par inaam doge to ek order ke teen tukde honge. Ilaaj: guardrail.

**Interview mein:** "Swiggy ki success kaise naapoge?" jaise sawaal ka dhaancha: maksad, ek mukhya metric, uska ped, do guardrail, aur ek line ki had.

### Yaad rakho
Pehle faisla poochho, phir metric tay karo, phir data kholo. Har target ke saath ek guardrail.

### Practice
Q2.1 Inhe achhe business question mein badlo: (a) "grahakon ka data dikhao", (b) "app kaisi chal rahi hai", (c) "Instagram ka kya scene hai".
Q2.2 Online coaching ki kamai ka metric tree banao, kam se kam 3 daal, aur 2 guardrail.
Q2.3 `ped` mein `cancel %` guardrail jodo (saare order par ginna hoga, sirf pahunche hue par nahi). Teeno timahi ka number batao.
Q2.4 "Jaipur mein bikri zyada hai kyunki wahan log bada order dete hain." Ise hypothesis maan kar jaancho: shehar ke hisaab se grahak, order per grahak aur AOV.
Q2.5 Delivery team ka target hai "average delivery time kam karo". Do tareeke likho jinse number sudhrega par grahak ka bura hoga. Guardrail kya rakhoge?

## 3. Data ko pehchano: almaari mein kya kahan rakha hai

### Kahani
Riya ki mausi ne almaari dikhayi: "yahan sab hai". Andar bill, photo, dawai ke parche aur chaabi ek saath the. Riya ne pehle kuch dhoondha nahi. Usne har cheez par parchi lagayi: yeh kya hai, kiska hai, ek hai ya do. Naye data ke saath bhi pehla ghanta parchi lagane ka hota hai.

### Matlab kya hai
- **Structured data** = row aur column wala. Orders ki table.
- **Semi-structured** = dhaancha hai par table nahi. JSON, log.
- **Unstructured** = koi tay khaana nahi. Review, photo, call recording.

Har column ki ek **kism** hoti hai, aur kism se tay hota hai ki us par kya chal sakta hai:

| Kism | Example | Kya karo | Kya mat karo |
|---|---|---|---|
| **Numeric** | `rakam`, `kitne` | jod, median, histogram | bina unit ke jodna |
| **Categorical** | `shehar`, `payment` | group, ginti | average |
| **Ordinal** | rating, T-shirt size, `chhoot` ke slab | group, kram, median | farak ko barabar maanna |
| **Date** | `tareekh` | mahina, hafta, din ka farak | text ki tarah sort |
| **ID** | `order_id`, PIN code, phone | jodna, ginna | jod, average |
| **Text** | review, `naam` | saaf karo, shabd dhoondo | seedha group |

- **Grain** = ek row ka matlab. Kisi bhi table ka pehla sawaal: "ek row kya hai?" `orders` ka grain order hai, `items` ka grain order ki ek line.
- **Primary key** = woh column (ya column ka jod) jo har row mein alag ho. `items` mein yeh `order_id` + `saaman_id` hai. Do column wali key ko **composite key** kehte hain.
- **Foreign key** = doosri table ki primary key ki taraf ishaara. `orders.grahak_id` se `grahak` table milti hai.
- **Data dictionary** = har column ka matlab, kism, unit, kahan se aaya, kab bharta hai.

ML wale teen naam bhi analyst ko aane chahiye, kyunki "in columns se kya andaza lag sakta hai" ab tumse bhi poocha jaata hai:

- **Label** = jo hum jaanna ya batana chahte hain. "Yeh order cancel ya wapas hua?" Riya Mart mein `haal`.
- **Feature** = jo us waqt se **pehle** pata hota hai aur label par asar daal sakta hai. `payment`, `shehar`, `chhoot`.
- **ID** = na label, na feature. Sirf pehchaan.
- **Leakage** = feature mein jawab ka chup-chaap ghus jaana: aisa column jo label ke **baad** bharta hai.

### Code
Pehle haath se: grain aur key jaancho. Yeh jaanch har naye data par chalao:

```ml
from riyamart import saaf

d = saaf()

def key_hai(t, key):
    dohri = t.duplicated(key).sum()
    return "haan" if dohri == 0 else f"nahi, {dohri} dohri"

print("orders: order_id            ", key_hai(d["orders"], ["order_id"]))
print("items:  order_id            ", key_hai(d["items"], ["order_id"]))
print("items:  order_id + saaman_id",
      key_hai(d["items"], ["order_id", "saaman_id"]))
print("grahak: naam                ", key_hai(d["grahak"], ["naam"]))

# foreign key: koi order bina grahak ka to nahi? aur ulta?
o, g = d["orders"], d["grahak"]
print("order jinka grahak nahi mila:",
      (~o["grahak_id"].isin(g["grahak_id"])).sum())
print("grahak jinka koi order nahi :",
      (~g["grahak_id"].isin(o["grahak_id"])).sum())
```

Ab chhoti script jo kism ka **pehla andaza** lagati hai. Faisla tumhara:

```ml
from pandas.api import types as T
from riyamart import bikri

def pehchano(s):
    alag = s.nunique()
    if alag <= 1:
        return "constant", "hatao"
    if T.is_datetime64_any_dtype(s):
        return "date", "mahina, hafta nikaalo"
    if s.name.endswith("_id"):
        return "id", "jodo aur gino, average nahi"
    if T.is_numeric_dtype(s):
        if alag <= 10:
            return "ordinal?", "slab hai ya ginti, khud dekho"
        return "numeric", "jod, median, histogram"
    if alag / len(s) > 0.5:
        return "text", "padho, group mat karo"
    return "categorical", "group karo"

t = bikri()
print(f"{'column':<11}{'dtype':<16}{'alag':>5}  {'kism':<13}kaam")
for c in t:
    kism, kaam = pehchano(t[c])
    print(f"{c:<11}{str(t[c].dtype):<16}{t[c].nunique():>5}  "
          f"{kism:<13}{kaam}")
```

Feature kaun, leakage kaun? Label ko har column ke dher mein baant kar dekho. `refund_hua` humne jaan-boojh kar joda hai, jaise asli table mein refund team ka column hota hai:

```ml
import pandas as pd
from riyamart import saaf

d = saaf()
o = d["orders"].merge(d["grahak"], on="grahak_id", validate="m:1")
o["bura"] = (o["haal"] != "pahuncha").astype(int)       # label
o["refund_hua"] = (o["haal"] == "wapas").astype(int)    # baad mein bhara

def ishaara(t, label, chhodo):
    """Sabse bure dher aur sabse achhe dher ke label rate ka farak."""
    out = {}
    for c in t.columns.drop([label, *chhodo]):
        if c.endswith("_id") or t[c].nunique() > 20:
            continue
        rate = 100 * t.groupby(c)[label].mean()
        out[c] = rate.max() - rate.min()
    return pd.Series(out).sort_values(ascending=False).round(1)

print(f"kul bura rate: {100 * o['bura'].mean():.1f}%")
print(ishaara(o, "bura", chhodo=["haal"]).to_string())
```

### Line by line
- `items` mein `order_id` akela key nahi: 6298 rows dohri hain. Iska matlab galti nahi, matlab grain "line" hai. `order_id` ko gino to `nunique` se, `count` se nahi.
- `naam` 592 baar dohraya. Naam se kabhi do table mat jodo.
- 61 grahak ne kabhi order nahi kiya. Yeh gadbad nahi, kaam ki khabar hai: marketing unhe pehla order dilwa sakti hai.
- Script ne `kitne` aur `chhoot` dono ko `ordinal?` kaha. Insaan ko dikhta hai ki `kitne` asli ginti hai (jodo), aur `chhoot` 4 slab hai (group karo). Script yahan nahi pahunch sakti.
- `naam` ko script ne categorical kaha, kyunki nakli data mein sirf 8 naam hain. Asli data mein yeh text hota, aur **niji jaankari** bhi. Report mein naam mat daalo.
- `haal` poore data mein label ka kaccha roop hai. Hum `bura` isi se bana rahe hain, isliye `haal` ko feature mein rakhna cheating hoti. `chhodo` usi ke liye hai.
- `refund_hua` ka farak 93.8 hai, baaki sab 5 se neeche. Itna achha column milte hi khush mat ho, shak karo. Refund order wapas aane ke **baad** hota hai: yahi leakage hai.
- Baaki columns ka farak 4 point ya kam hai. Yeh itna chhota hai ki sirf kismat bhi ho sakta hai. Poora tareeka Chapter 21 mein, aur kismat ki jaanch Chapter 23 mein.

**Data dictionary** ka ek tukda. Yeh file data ke saath hi rakho:

| Column | Kism | Matlab | Unit | Kab bharta hai |
|---|---|---|---|---|
| `order_id` | id, primary key | ek order | nahi | order lagte waqt |
| `tareekh` | date | order ki tareekh | din, India time | order lagte waqt |
| `chhoot` | ordinal | poore order par chhoot | percent, 0/5/10/20 | order lagte waqt |
| `haal` | categorical, label | pahuncha, cancel, wapas | nahi | order ke **baad** |

### Galti mat karna
- PIN code aur phone ko number mat banao. `011045` number bante hi `11045` ho jaata hai.
- Grain jaane bina `sum` mat karo. `orders` ko `items` se jodne ke baad order ki `delivery_fee` har line par dohrayegi, aur jod do-teen guna aa sakta hai.
- "Kab bharta hai" wala khaana khaali mat chhodo. Leakage wahin pakdi jaati hai.

**Interview mein:** "Aapko ek nayi table mili, sabse pehle kya karoge?" Jawab: ek row ka matlab (grain), primary key ki jaanch, tareekh ki had, khaali khaane, phir ek total ko kisi jaani hui report se milana.

### Yaad rakho
Ek row kya hai, key kya hai, column kis kism ka hai, kab bharta hai. Yeh chaar jawab pehle, analysis baad mein.

### Practice
Q3.1 Kism batao: Aadhaar number, cricket jersey number, tapmaan, "bahut achha / theek / kharab", IFSC code, bijli ke unit, janm tithi, WhatsApp message.
Q3.2 `saaman` table ki primary key kaunsi hai? Kya `saaman` (naam) bhi key ban sakta hai? Code se jaancho aur batao ki phir bhi id kyun behtar hai.
Q3.3 `pehchano` mein ek naya niyam jodo: agar text column ki saari value sirf ank hain, to "code" bolo. `["011045", "302001"]` par dikhao.
Q3.4 Sawaal: "grahak pehle order ke 30 din ke andar dobara aayega?" Label kaunsa? In mein feature kaun, leakage kaun: `zariya`, pehle order ki rakam, kul orders ki ginti, `shehar`, aakhri order ki tareekh.
Q3.5 Ek order par Rs 30 delivery fee hai. `orders` ko `items` se jod kar fee ka jod galat kaise aata hai, code se dikhao. Phir sahi karo.

## 4. Statistics jitni roz chahiye: sabzi wale ka average

### Kahani
Gali mein 9 ghar mahine ka 20 hazaar kamate hain, aur 10va ghar 20 lakh. Average nikla 2 lakh 18 hazaar. Sabzi wala yeh sun kar daam badha de to 9 ghar bhookhe rahenge. Average jhooth nahi bola, par usne gali ki asli haalat bhi nahi batayi. Analyst ka kaam sahi number **chunna** hai.

### Matlab kya hai
- **Mean** (average) = jod / ginti. Bade number se khinch jaata hai.
- **Median** = line mein lagao, beech wala. Ek-do ajeeb number se nahi hilta.
- **Mode** = sabse zyada baar aane wala. Category ke liye.
- **Spread** (failaav) = number kitne bikhre hain. **Range** = max - min. **Std** (standard deviation) = average se aam doori. **IQR** = beech ke 50% ki chaudai, p75 - p25.
- **Percentile** = p90 matlab 90% isse neeche. Delivery time jaise kaam mein p90 average se zyada kaam ka hai: "10 mein 9 order itne minute mein".
- **Skew** (tedhapan) = ek taraf lambi poonchh. Rakam, kamai, delivery time aksar **daayi** taraf lambe hote hain: mean > median.
- **Weighted average** = har number ko uske vazan se gino. Percent ka average nikaalna ho to lagbhag hamesha yahi.
- **Percentage** aur **percentage point**: 4% se 5% = 1 **percentage point** badha, par 25 **percent** badha. Dono sach, matlab alag.
- **Simpson's paradox** = har dher mein A jeete, par sab jod kar B jeete. Kaaran: dono ke dher alag size ke hain.
- **Population** = sab. **Sample** = unka ek hissa. Sample ka number hamesha thoda hilta hai.

### Code
Riya Mart ka ek order "aam taur par" kitne ka hai?

```ml
from riyamart import bikri

b = bikri()
b = b[b["haal"] == "pahuncha"]
order = b.groupby("order_id")["rakam"].sum()      # grain: ek order

print("mean   :", round(order.mean()))
print("median :", round(order.median()))
print("std    :", round(order.std()))
print("p25, p75, p90, p99:",
      order.quantile([.25, .75, .9, .99]).round().astype(int).tolist())
print("IQR    :", round(order.quantile(.75) - order.quantile(.25)))
print("skew   :", round(order.skew(), 2))
print("mean se bade order:", f"{(order > order.mean()).mean():.0%}")

galat = order.copy()
galat.iloc[0] = 500_000                    # kisi ne zero zyada maare
print("ek galat entry ke baad mean, median:",
      round(galat.mean()), round(galat.median()))
```

Dekh bhi lo:

```ml fig
import matplotlib.pyplot as plt
from riyamart import bikri

b = bikri()
order = (b[b["haal"] == "pahuncha"]
         .groupby("order_id")["rakam"].sum())
fig, ax = plt.subplots(figsize=(7, 3))
ax.hist(order, bins=40, color="#9ecae1")
ax.axvline(order.median(), color="#08519c", label="median")
ax.axvline(order.mean(), color="#d94801", ls="--", label="mean")
ax.set(xlabel="ek order ki rakam (Rs)", ylabel="kitne order",
       title="Zyada order chhote hain, kuch bade mean ko kheenchte hain")
ax.legend()
```

**Percent ka average.** Har category ka margin alag hai. Kul margin kya hai?

```ml
from riyamart import bikri

b = bikri()
b = b[b["haal"] == "pahuncha"]
g = b.groupby("category")[["rakam", "munafa"]].sum()
g["margin"] = 100 * g["munafa"] / g["rakam"]
g["hissa"] = 100 * g["rakam"] / g["rakam"].sum()
print(g[["margin", "hissa"]].round(1).to_string())
print("seedha average  :", round(g["margin"].mean(), 1))
print("weighted average:",
      round((g["margin"] * g["hissa"]).sum() / 100, 1))
print("kul munafa / kul bikri:",
      round(100 * g["munafa"].sum() / g["rakam"].sum(), 1))
```

**Simpson's paradox.** Do godaam, nakli data. Kaunsa behtar deliver karta hai?

```ml
import pandas as pd

t = pd.DataFrame({
    "godaam": ["A", "A", "B", "B"],
    "doori": ["paas", "door", "paas", "door"],
    "order": [200, 800, 800, 200],
    "time_par": [190, 600, 736, 130]})
t["%"] = 100 * t["time_par"] / t["order"]
print(t.to_string(index=False))

g = t.groupby("godaam")[["order", "time_par"]].sum()
print("\nsab jod kar %:",
      (100 * g["time_par"] / g["order"]).round(1).to_dict())
print("dono ko aadha paas, aadha door dein:",
      t.groupby("godaam")["%"].mean().round(1).to_dict())
```

**Sample kitna hilta hai?** Poore data ko population maano aur 500 baar chhota sample lo:

```ml
import numpy as np
from riyamart import bikri

b = bikri()
order = b[b["haal"] == "pahuncha"].groupby("order_id")["rakam"].sum()
rng = np.random.default_rng(0)
print("sab orders ka mean:", round(order.mean()))
for n in (20, 100, 1000):
    m = [rng.choice(order, n, replace=False).mean() for _ in range(500)]
    neeche, upar = np.percentile(m, [2.5, 97.5])
    print(f"sample {n:>4}: 95% baar mean {neeche:.0f} se {upar:.0f}")
```

### Line by line
- Mean 559, median 435. Sirf 40% order mean se bade hain. "Aam order 559 ka hai" kehna galat tasveer hai, "aadhe order 435 se kam ke hain" sahi.
- Phir bhi mean bekaar nahi. Kul bikri = mean x orders. Paisa jodna ho to mean, aam grahak samjhana ho to median. Dono likho.
- Ek galat entry ne mean ko 559 se 675 kar diya. Median 435 hi raha.
- Skew 1.14 hai, plus: daayi taraf poonchh. Chart mein wahi dikhta hai.
- Margin ka seedha average 22.0, weighted 19.2. Sahi 19.2 hai, kyunki woh kul munafa / kul bikri se milta hai. Anaaj sabse zyada bikta hai aur uska margin sabse kam hai. Seedhe average ne Anaaj aur Ghar ko barabar maan liya.
- Godaam: A paas mein bhi behtar (95 vs 92) aur door mein bhi (75 vs 65). Phir bhi jod kar A 79.0 aur B 86.6. A ke 80% order door ke hain, jo mushkil hain. Barabar mix par A 85.0 aur B 78.5: A sach mein behtar hai.
- 20 order ka sample 381 se 774 tak hil gaya. 1000 ka sirf 535 se 584. Isliye "is hafte 20 order dekhe, AOV gir gaya" par meeting mat bulao.

Report mein likhne ka sahi tareeka:

| Galat | Sahi |
|---|---|
| Cancel rate 1% badha (6% se 7%) | 1 percentage point badha, 6% se 7% |
| Average order Rs 559 | Median Rs 435, mean Rs 559 (kuch bade order) |
| Conversion 50% badha | 2 se 3 order hua, 100 logon mein |

### Galti mat karna
- Average ka average mat nikaalo. Jod ko jod se baanto.
- Chhote dher ka percent mat uchhaalo. 3 mein se 2 = 67%, par iska matlab kuch nahi. Saath mein **n** likho.
- 20% badha phir 20% ghata = wahin nahi. 100 se 120, phir 96.
- Percent kis ka hai, yeh hamesha likho. "Pune ka 30%" ka matlab Pune ke order ka 30%, ya 30% order Pune ke?

**Interview mein:** "Mean kab, median kab?" ke baad agla sawaal aksar Simpson's paradox hota hai. Upar wala godaam example ratt lo, haath se 4 number likh kar samjhao.

### Yaad rakho
Mean ke saath median, percent ke saath n. Jod kar dekho, phir tod kar bhi dekho.

### Practice
Q4.1 Kahan mean, kahan median, kahan p90: (a) mahine ki kul salary ka budget, (b) "hamari company mein aam salary", (c) delivery ka vaada, (d) roz ki average roti.
Q4.2 Har shehar ka mean aur median order nikaalo. Kis shehar mein dono ka farak sabse zyada hai?
Q4.3 Wapas (return) rate 4% se 3% hua. Percentage point aur percent dono mein likho. Kaunsa boss ko bologe?
Q4.4 100 par 10% badhao, phir 10% ghatao, phir 10% badhao. Aakhri number? Kul kitne percent badla?
Q4.5 Apna Simpson's paradox banao: do teacher, do class (aasaan, mushkil), pass percent. Har class mein A behtar, jod kar B behtar.

## Revision Test 1

R1.1 Analyst, BI developer, data engineer: "roz subah ka dashboard khaali aaya" par teeno kya karenge?
R1.2 "86% jobs mein Excel chahiye." Is line par teen sawaal poochho.
R1.3 Metric, KPI aur guardrail: school ke tiffin service ka ek-ek example.
R1.4 `items` table mein `len(items)` ko "kitne order" kehna galat kyun hai? Sahi kya hai?
R1.5 Label, feature, id, leakage: loan chukane wale data se ek-ek column.
R1.6 Teen store ka margin 10%, 20%, 30% hai aur bikri 100, 50, 10. Kul margin nikaalo. Code ya haath se.
R1.7 "Average delivery 25 minute" achha dikh raha hai par shikayat badh rahi hai. Kaunsa number dekhoge?
R1.8 Boss bolta hai "bas data dikha do". Tum kaunse 3 sawaal poochoge?

## Project 1: Riya Mart ka Data Dossier

**Goal:** Kisi bhi company mein pehle hafte ka kaam: data ko samajh kar ek chhoti file banana jise team roz khole. Usme data dictionary, key ki jaanch, KPI aur ek analysis plan ho.

**Kaise dikhega:**

```text
dossier.xlsx
  Dictionary : table | column | kism | alag | khaali % | udaharan | matlab
  Keys       : grahak: grahak_id OK | orders: order_id OK | ...
  KPI        : bikri, orders, AOV (mean, median), margin %, bura %
  Plan       : sawaal, faisla, hypothesis, metric, guardrail, had
terminal     : 4 tables, 20 columns, 0 key gadbad
```

**Niyam:**

- `kism`, `alag`, `khaali %` aur `udaharan` code se bhare. `matlab` tum haath se likho, har column ka.
- Bina `matlab` wala column ho to program ruk jaaye aur uska naam bataye.
- Primary key aur foreign key dono ki jaanch ho.
- KPI sirf 2026 ke pahunche hue order par, sivaay `bura %` ke, jo sab order par hai.
- Naam (`naam`) jaise niji column ka udaharan file mein nahi aana chahiye.

**Steps:**

1. Dictionary banao: `{("orders", "haal"): "pahuncha, cancel ya wapas", ...}`.
2. `saaf()` ki chaar table par loop lagao, har column ki ek row.
3. `KEYS` aur `RISHTE` (foreign key) ki list banao, har ek ko jaancho.
4. KPI ek function mein nikaalo.
5. Plan ek chhoti dictionary se.
6. `pd.ExcelWriter` se chaar sheet likho, phir wapas padh kar jaancho.

**Extra challenge:** Wahi program `ganda()` ki files par chalao. Kaunsi key toot-ti hai, aur kaunse column ki kism galat pakdi jaati hai? Yeh list Part 4 mein kaam aayegi.
