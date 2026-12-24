# Part 4: Data lana aur saaf karna

## 14. Data padhna: paanch gaon ke paanch dabbe

### Kahani
Shaadi mein paanch gaon se laddu aaye. Ek steel ke dabbe mein, ek kaagaz mein, ek mein upar "Total 50" ki parchi bhi thi, aur ek dabba khulta hi nahi tha kyunki uska dhakkan ulta ghoomta tha. Laddu sab achhe hain, par har dabba **kholne ka tareeka** alag hai. File bhi aise hi hoti hai. Zyadatar galti data mein nahi, kholne mein hoti hai.

### Matlab kya hai

| Dabba | Kahan milta hai | Kholte waqt dhyan |
|---|---|---|
| **CSV** | har jagah | separator, encoding, type kho jaata hai |
| **Excel** | business team | kaunsi sheet, header kis row par, chhupi rows |
| **JSON** | API, app | andar ke andar data, `json_normalize` |
| **Parquet** | data team | type saath aata hai, chhota, sirf chahiye wale column |
| **Database** | app, warehouse | wahin chhaan kar lao, poori table mat kheencho |
| **API** | payment, ads, CRM | token, page, limit, dobara koshish |
| **HTML table** | website | ijaazat aur niyam pehle |

- **Encoding** = akshar ko byte mein likhne ka niyam. Aaj **UTF-8** chalta hai. Purane Windows program aksar **cp1252** (ya "ANSI") likhte hain. Galat chashme se padho to `é` ki jagah `Ã©` dikhta hai. Is kachre ko **mojibake** kehte hain.
- **BOM** = file ke shuru mein chhupa nishaan. Excel ko Hindi CSV sahi dikhani ho to `encoding="utf-8-sig"` se likho.
- **API** = doosre program se data maangne ka raasta. **Token** = pehchaan patr. **Pagination** = data page-page karke milna.
- **Web scraping** = page se data uthana. Kram: pehle dekho API ya download button hai kya, phir site ki shartein (terms) aur `robots.txt`, phir dheere-dheere. Login ke peeche ka ya logon ka niji data mat uthao.

pandas ke padhne wale option Pandas book ke Chapter 2 mein vistaar se hain. Yahan hum woh jaal dekhenge jo analyst ko roz milte hain.

### Code
Bank ki file: upar do faltu line, neeche total, `;` se alag, Europe wale number (`1.250,50`), aur purani encoding:

```ml
from pathlib import Path
import pandas as pd

Path("bank.csv").write_bytes((
    "Bank of Bharat (nakli);;\nStatement: Dec 2026;;\n"
    "Tareekh;Naam;Rakam\n03/12/2026;José;1.250,50\n"
    "04/12/2026;Zoë;90,00\nTotal;;1.340,50\n").encode("cp1252"))

print(Path("bank.csv").read_bytes()[:60])      # pehle kachcha dekho
for enc in ("utf-8", "cp1252"):
    try:
        t = pd.read_csv("bank.csv", encoding=enc, sep=";", skiprows=2,
                        skipfooter=1, engine="python",
                        decimal=",", thousands=".")
        print(enc, "se khuli:")
        print(t.to_string(index=False))
    except UnicodeDecodeError as e:
        print(enc, "nahi chali:", e.reason)
print("galat chashma:", "café".encode("utf-8").decode("cp1252"))
```

PIN code ka zero, aur JSON ke andar JSON:

```ml
from io import StringIO
import pandas as pd

csv = "naam,pin\nRiya,011045\nAman,302001\n"
print("bina dtype:", pd.read_csv(StringIO(csv))["pin"].tolist())
print("dtype str :", pd.read_csv(StringIO(csv),
                                 dtype={"pin": "str"})["pin"].tolist())

jawab = [{"order_id": 1, "grahak": {"id": 7, "shehar": "Pune"},
          "items": [{"id": 101, "n": 2}, {"id": 104, "n": 1}]},
         {"order_id": 2, "grahak": {"id": 9}, "items": []}]
t = pd.json_normalize(jawab, "items", ["order_id", ["grahak", "shehar"]],
                      errors="ignore")
print(t.to_string(index=False))
print("order aaye:", len(jawab), "| table mein:", t["order_id"].nunique())
```

CSV aur Parquet ka farak, aur database se sirf zaroori data:

```ml
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text
from riyamart import saaf

o = saaf()["orders"]
o.to_csv("o.csv", index=False)
o.to_parquet("o.parquet", index=False)
for f, padho in (("o.csv", pd.read_csv), ("o.parquet", pd.read_parquet)):
    print(f"{f:<10}{Path(f).stat().st_size / 1000:>6.0f} KB, tareekh:",
          padho(f)["tareekh"].dtype)
w = pd.read_parquet("o.parquet", columns=["order_id", "haal"],
                    filters=[("haal", "==", "wapas")])
print("sirf wapas:", w.shape)

db = create_engine("sqlite:///dukaan.db")       # company mein: postgresql://
o.to_sql("orders", db, index=False, if_exists="replace")
sql = text("""SELECT payment, count(*) AS orders FROM orders
              WHERE tareekh >= :se GROUP BY payment ORDER BY payment""")
print(pd.read_sql(sql, db, params={"se": "2026-12-01"})
      .to_string(index=False))
```

**API.** Asli company ki jagah hum apne computer par ek nakli server chalate hain. Yeh teen asli mushkilein deta hai: token maangta hai, 100-100 karke deta hai, aur doosri baar jaan-boojh kar 503 (thaka hua) bolta hai:

```python lib=nakli_api.py
"""Nakli payment company ki API, isi computer par chalti hai."""
import socket
import threading
import time
import uvicorn
from fastapi import FastAPI, Header, HTTPException, Query
from riyamart import saaf

app, aaye = FastAPI(), []
SAB = saaf()["orders"].tail(250).astype({"tareekh": "str"})


@app.get("/orders")
def orders(page: int = Query(1, ge=1), size: int = Query(100, le=100),
           authorization: str = Header("")):
    if authorization != "Bearer nakli-token":
        raise HTTPException(401, "token galat")
    aaye.append(page)
    if len(aaye) == 2:                       # doosri baar jaan-boojh kar
        raise HTTPException(503, "thodi der baad aao")
    ant = page * size
    return {"total": len(SAB), "next": page + 1 if ant < len(SAB) else None,
            "items": SAB.iloc[ant - size:ant].to_dict("records")}


def shuru():
    """Server ko peeche chalao, uska pata lautao."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    srv = uvicorn.Server(uvicorn.Config(app, port=port, log_level="error"))
    threading.Thread(target=srv.run, daemon=True).start()
    while not srv.started:
        time.sleep(0.02)
    return f"http://127.0.0.1:{port}"
```

Ab hamara kaam, yaani data laane wala:

```ml
import os
import time
import pandas as pd
import requests
from nakli_api import shuru

URL = shuru() + "/orders"
print("bina token:", requests.get(URL, timeout=5).status_code)
os.environ.setdefault("PAY_TOKEN", "nakli-token")   # asli: .env file se

def page_lao(n, koshish=4):
    for k in range(koshish):
        r = requests.get(URL, params={"page": n, "size": 100}, timeout=5,
                         headers={"Authorization":
                                  f"Bearer {os.environ['PAY_TOKEN']}"})
        if r.status_code in (429, 500, 502, 503):
            print(f"page {n}: {r.status_code}, thoda ruko")
            time.sleep(0.1 * 2 ** k)                # 0.1, 0.2, 0.4 ...
            continue
        r.raise_for_status()                        # 401, 404: ruk jao
        return r.json()
    raise RuntimeError(f"page {n} nahi mila")

rows, n = [], 1
while n:
    j = page_lao(n)
    rows += j["items"]
    n = j["next"]
t = pd.DataFrame(rows)
print("mile:", len(t), "| server ka total:", j["total"],
      "| dohri id:", t["order_id"].duplicated().sum())
```

**HTML table.** Page ka text yahan code mein hi hai, internet se nahi aaya:

```ml
from io import StringIO
from urllib.robotparser import RobotFileParser
import pandas as pd

niyam = RobotFileParser()
niyam.parse(["User-agent: *", "Disallow: /account/", "Crawl-delay: 5"])
print("bhaav wala page:", niyam.can_fetch("*", "https://x.example/bhaav"),
      "| account:", niyam.can_fetch("*", "https://x.example/account/7"),
      "| ruko:", niyam.crawl_delay("*"), "second")

page = """<table><tr><td>menu</td></tr></table>
<table id="bhaav"><tr><th>Cheez</th><th>Bhaav</th></tr>
<tr><td>Pyaaz</td><td>Rs 32</td></tr>
<tr><td>Tamatar</td><td>Rs 48</td></tr></table>"""
print("sab table:", len(pd.read_html(StringIO(page))))
t = pd.read_html(StringIO(page), attrs={"id": "bhaav"})[0]
t["Bhaav"] = t["Bhaav"].str.replace("Rs ", "").astype(int)
print(t.to_string(index=False))
```

### Line by line
- `read_bytes()[:60]` se file ka asli chehra dikhta hai: `;` hai, aur `\n`. Excel mein khol kar mat dekho, woh khud kuch badal deta hai (PIN ka zero, lambe number, tareekh).
- `utf-8` ne **error** diya. Yeh achha hai. `cp1252` lagbhag har byte ko kuch na kuch maan leta hai, isliye galat file bhi bina error ke khul jaati hai aur `cafÃ©` jaisa kachra deti hai. Pehle utf-8 aazmao, phir baaki.
- `skipfooter=1` na lagate to "Total" ek grahak ban jaata aur kul rakam **do guna** aati.
- JSON se 2 order aaye par table mein 1 hi bacha: khaali `items` wala order gayab. `json_normalize` chetavni nahi deta. Isliye aayi hui aur bachi hui ginti hamesha chhapo.
- CSV mein `tareekh` text ban gayi, Parquet mein date hi rahi, aur file teen guna chhoti. Beech ke kaam ke liye Parquet, insaan ko bhejne ke liye CSV ya Excel.
- `:se` wala **parameter** SQL mein seedha text jodne se bachata hai (SQL injection).
- API: 503 par ruk kar dobara koshish ki, 401 par nahi karte. Token galat hai to 4 baar poochhne se sahi nahi hoga. Aakhir mein 250 = 250 aur dohri 0: yahi teen number tumhara saboot hain.

### Galti mat karna
- Token code mein mat likho, aur GitHub par kabhi mat daalo. `.env` file ya company ka secret store.
- `except: pass` se page chhod dena sabse mehngi galti hai. Report 8% kam dikhayegi aur kisi ko pata nahi chalega.
- Excel ki file mein filter laga ho sakta hai ya row chhupi ho sakti hai. pandas woh sab padhta hai, tumhe Excel mein nahi dikhta. Ginti milao.

**Interview mein:** "CSV khul nahi rahi, kya karoge?" Kram: kachche byte dekho, encoding, separator, faltu upar-neeche ki line, phir type.

### Yaad rakho
Kholne se pehle byte dekho, kholne ke baad ginti milao: source mein kitni, haath mein kitni.

### Practice
Q14.1 Ek function `kholo(path)` likho jo pehle utf-8, phir cp1252 aazmaye, aur batae kaunsi chali. Dono tarah ki file par chalao.
Q14.2 `json_normalize` wale example mein khaali order ko bachao: order 2 bhi table mein dikhe, item khaali ho.
Q14.3 API wale code mein token galat karke chalao. Kitni baar server ko poocha gaya? Yeh sahi hai kya?
Q14.4 `grahak.xlsx` (ganda wali) se sirf `grahak_id` aur `shehar` padho, aur poochho file mein kitni sheet hain.
Q14.5 Ek site par bhaav roz badalta hai. Uthana shuru karne se pehle ke 5 sawaal likho.

## 15. Pehli jaanch: dukaan kholne se pehle ka chakkar

### Kahani
Halwai subah chulha jalane se pehle ek chakkar lagata hai: doodh aaya, kitna aaya, khatta to nahi, cheeni ke dabbe mein namak to nahi. Paanch minute lagte hain. Jis din yeh chakkar nahi lagaya, us din 200 rasgulle namkeen bane. Data ka yahi chakkar **profiling** hai. Safai se pehle, chart se pehle.

### Matlab kya hai
**Data profiling** = table ka health check-up: kitni row, kya type, kitna khaali, kitne alag, had kya, dohraav kitna.

**Data quality dimensions** = data "achha hai" ka matlab chhe sawaal mein. Interview mein inhi naamon se poocha jaata hai:

| Dimension | Sawaal | Riya Mart mein |
|---|---|---|
| **Completeness** | khaali kitna? | `payment` khaali |
| **Uniqueness** | dohri to nahi? | 60 order do baar |
| **Validity** | niyam ke andar? | `kitne` = -1 |
| **Consistency** | ek cheez ek hi naam se? | `UPI` aur `upi ` |
| **Accuracy** | sach se milta hai? | 999 packet Coffee? |
| **Timeliness** | samay par aaya? | aakhri order kis din ka |

Accuracy sabse mushkil hai: file ko dekh kar pata nahi chalta. Kisi doosre source (bank, warehouse) se milana padta hai.

### Code
Ek kaam ka function, jo naukri mein har nayi file par chalega. `shak` column sirf ishaara hai, faisla nahi:

```python lib=profilekit.py
"""Kisi bhi nayi table ki pehli jaanch."""
import pandas as pd
from pandas.api import types as T


def shak(s):
    """Ek column dekh kar chetavni ki list."""
    v, out = s.dropna(), []
    if s.isna().any():
        out.append("khaali")
    if v.nunique() <= 1:
        out.append("ek hi value")
    if T.is_numeric_dtype(s) and not T.is_bool_dtype(s):
        q1, q3 = v.quantile([.25, .75])
        had = 3 * (q3 - q1)
        n = ((v < q1 - had) | (v > q3 + had)).sum()
        if n:
            out.append(f"{n} bahut door")
        if (v < 0).any():
            out.append("minus")
    elif not T.is_datetime64_any_dtype(s):
        t = v.astype(str)
        if (t != t.str.strip()).any():
            out.append("kinaare khaali jagah")
        if t.str.strip().str.lower().nunique() < t.nunique():
            out.append("likhavat alag")
        ank = pd.to_numeric(t, errors="coerce").notna().mean()
        if ank > 0.5:
            out.append(f"{ank:.0%} number jaisa")
        elif t.str.contains(r"\d{4}-\d\d-\d\d|\d\d/\d\d/\d{4}").mean() > .5:
            out.append("tareekh jaisa")
        elif t.str.contains(r"\d").mean() > .5:
            out.append("number + text")
    return ", ".join(out)


def profile(t):
    """Ek row = ek column."""
    p = pd.DataFrame({
        "type": t.dtypes.astype(str),
        "khaali%": (100 * t.isna().mean()).round(1),
        "alag": t.nunique(),
        "min": [t[c].dropna().min() for c in t],
        "max": [t[c].dropna().max() for c in t],
        "shak": [shak(t[c]) for c in t]})
    return p
```

Teeno gandi file par chalao:

```ml
import pandas as pd
from profilekit import profile
from riyamart import ganda

f = ganda()
sab = {"orders": pd.read_csv(f / "orders.csv"),
       "items": pd.read_csv(f / "items.csv"),
       "grahak": pd.read_excel(f / "grahak.xlsx")}
for naam, t in sab.items():
    p = profile(t)
    print(f"{naam}: {len(t)} rows, poori dohri {t.duplicated().sum()}")
    print(p[["type", "khaali%", "alag", "shak"]].to_string(), "\n")
print("column ke naam:", sab["orders"].columns.tolist())
```

`shak` ne jahan ungli rakhi, wahan nazar daalo. Number ke liye kinaare, text ke liye ginti:

```ml
import pandas as pd
from riyamart import ganda

f = ganda()
i = pd.read_csv(f / "items.csv")
o = pd.read_csv(f / "orders.csv")
g = pd.read_excel(f / "grahak.xlsx")
print("kitne:", i["kitne"].value_counts().to_dict())
print("daam :", i["daam"].iloc[8:13].tolist())
print("tareekh:", o["Tareekh"].sample(4, random_state=1).tolist())
print("payment:", o["Payment "].value_counts(dropna=False).to_dict())
print(g["shehar"].value_counts().to_string())
```

Chhe dimension ka **scorecard**, jo tum team ko bhejoge:

```ml
import pandas as pd
from riyamart import ganda

f = ganda()
o = pd.read_csv(f / "orders.csv").rename(columns=str.strip)
i = pd.read_csv(f / "items.csv")
g = pd.read_excel(f / "grahak.xlsx")
din = pd.to_datetime(o["Tareekh"], format="%Y-%m-%d",
                     errors="coerce").max()

theek = {
    "completeness: payment bhara": o["Payment"].notna(),
    "uniqueness: order_id ek baar": ~o.duplicated("Order ID"),
    "validity: kitne 1 se 20": i["kitne"].between(1, 20),
    "consistency: payment likhavat": o["Payment"].dropna()
        .isin(["UPI", "COD", "Card"]),
    "consistency: tareekh ISO": o["Tareekh"].str.match(r"\d{4}-\d\d-\d\d$"),
    "rishta: order ka grahak hai": o["Grahak ID"].isin(g["grahak_id"]),
}
for naam, s in theek.items():
    print(f"{naam:<32}{100 * s.mean():>7.2f}%  gadbad {(~s).sum()}")
print("timeliness: aakhri din", din.date())
```

### Line by line
- `kitne` par `4 bahut door, minus`: 500 aur 999 pakde gaye. Par -1 aur 0 ko "door" nahi bola, sirf `minus`. Aur 0 ka to zikr hi nahi. Script 0 packet ko galat nahi maanti, **tum** maante ho. Isliye value_counts zaroori hai.
- `daam` ka type `str` hai aur 90% number jaisa: 10% mein "Rs " laga hai. Ek bhi text value poore column ko text bana deti hai, aur `sum()` ulta-pulta jod dega.
- Column ke naam mein bhi gandagi hai: `' Order ID'` aur `'Payment '`. `o["Payment"]` likho to `KeyError`. Isliye scorecard mein `rename(columns=str.strip)` pehle.
- `naam` mein sirf 8 alag naam hain par koi `shak` nahi. Nakli data hai. Asli data mein 600 log aur 8 naam dekh kar turant poochhna.
- Scorecard mein sabse kharab line tareekh ki hai (kareeb 70%), phir payment ki likhavat. `kitne` 99.93% theek hai par uske 8 line sabse khatarnaak hain: 500 Mithai Box akele Rs 2.25 lakh bana dega. **Percent nahi, asar dekho.**
- `timeliness` ne 28 December bola, jabki aakhri order 29 ka hai. Humne sirf ISO wali tareekh padhi thi, aur 29 wali slash mein likhi thi. Safai se pehle ka har number aisa hi kachcha hota hai.

Do cheez aur, jo profile mein nahi dikhti:

- **Ginti ka trend:** har din kitni row aayi? Kisi din 0 ya aadhi ho to file adhoori hai, dukaan band nahi.
- **Column ka naya matlab:** `haal` mein kal se "raaste mein" aane lage to purani query chup-chaap galat ho jaayegi.

### Galti mat karna
- `df.head()` dekh kar "data saaf hai" mat bolo. Pehli 5 row aksar sabse saaf hoti hain. `sample()` aur `tail()` bhi dekho.
- Profile karte-karte safai shuru mat karo. Pehle poori list banao, phir ek saath tay karo, nahi to aadhi cheez do baar badlegi.
- Automatic profiling report 40 panne ki banti hai aur koi nahi padhta. 6 line ka scorecard padha jaata hai.

**Interview mein:** "Data quality kaise naapoge?" Chhe dimension bolo, har ek ka ek example do, aur kaho ki accuracy ke liye doosra source chahiye.

### Yaad rakho
Type, khaali, alag, had, dohraav. Phir poochho: kaunsi gadbad paise ko hilati hai?

### Practice
Q15.1 `shak` mein ek niyam jodo: number column mein 0 ho to "0 hai N baar" bole. `items` par chalao.
Q15.2 Gandi `orders.csv` mein har mahine kitni row aayi? Sirf ISO tareekh se gino to kya galatfehmi hogi?
Q15.3 500 aur 999 wali lines ko na hataya jaaye to kul bikri kitni phoolti hai? Rupaye mein batao.
Q15.4 `profile()` ko `saaf()` ki `orders` par chalao. Koi `shak` bacha kya? Aur kya ab bol sakte ho ki data sahi hai?
Q15.5 Tumhe roz subah 7 baje file milti hai. Timeliness aur completeness ki do jaanch likho jo report se pehle chalein.

## 16. Safai 1: naam, type, khaali, dohraav, category

### Kahani
Riya ke ghar mein mehmaanon ki list ban rahi hai. "Sharma ji", "sharma ji ", "Sharma Uncle": teen naam, ek aadmi. Do log do baar likhe hain. Kuch ke aage "kitne log aayenge?" khaali hai. Mummy boli: "khaali matlab zero nahi beta, matlab phone karke poochhna hai." Safai ka aadha kaam yahi hai: jo pata nahi use **pata nahi** hi rehne dena.

### Matlab kya hai
Safai ka kram, jo lagbhag hamesha chalta hai:

1. **Column ke naam**: chhote akshar, `_`, kinaare saaf.
2. **Dohri rows**: pehle poori same, phir key wali.
3. **Type**: number, date, category.
4. **Category ki likhavat**: ek cheez, ek naam.
5. **Khaali khaane**: samjho, phir tay karo.

Khaali hone ki teen wajah. Naam angrezi ke hain, matlab seedhe:

| Naam | Matlab | Example | Kya karo |
|---|---|---|---|
| **MCAR** | bas kismat se | form par chai gir gayi | chhod do ya hata do, average nahi bigdega |
| **MAR** | kisi **doosre** column se juda | purane app mein payment save nahi hota tha | us column ke hisaab se bharo ya baanto |
| **MNAR** | **khud ki** value se juda | zyada kamai wale kamai nahi likhte | bharna khatarnaak, saaf likho |

Khaali ka ilaaj, analyst ke liye:

- **Hata do**: tab jab bahut kam ho aur wajah kismat ho.
- **"pata nahi" bana do**: category ke liye sabse imaandaar.
- **Median ya group median**: number ke liye, aur saath mein `_bhara_hua` flag.
- **0**: sirf tab jab khaali ka matlab sach mein zero ho (order nahi kiya).

Pandas ke tareeke (fillna, ffill, interpolate) Pandas book ke Chapter 5 mein hain. Yahan faisla seekhte hain.

### Code
Orders ko kadam-kadam. Har kadam ke baad ginti:

```ml
import pandas as pd
from riyamart import ganda

o = pd.read_csv(ganda() / "orders.csv")
o.columns = o.columns.str.strip().str.lower().str.replace(" ", "_")
print("naam :", o.columns.tolist())

poori = o.duplicated().sum()
key = o.duplicated("order_id").sum()
print(f"dohri: poori row {poori}, order_id {key}")
o = o.drop_duplicates(ignore_index=True)

p = o["payment"].str.strip().str.lower()
o["payment"] = p.map({"upi": "UPI", "cod": "COD", "card": "Card"})
anjaan = p.notna() & o["payment"].isna()
print("map mein na mila:", anjaan.sum())

o["chhoot"] = o["chhoot"].str.rstrip("%").astype(int)
o["haal"] = o["haal"].astype("category")
print(o.dtypes.astype(str).to_string())
print(o["payment"].value_counts(dropna=False).to_dict())
```

Khaali payment: kismat hai ya wajah? Doosre column ke hisaab se khaali ka % dekho:

```ml
import pandas as pd
from riyamart import ganda

o = pd.read_csv(ganda() / "orders.csv").rename(columns=str.strip)
o = o.drop_duplicates()
o["khaali"] = o["Payment"].isna()
for c in ("Haal", "Chhoot"):
    r = o.groupby(c)["khaali"].agg(["mean", "size"])
    print(c, {k: f"{100 * m:.1f}% ({n})"
              for k, m, n in r.itertuples()})
```

**Bharne ka asar.** 184 khaali payment ko sabse aam wale (UPI) se bhar dein to? Aur sach kahan ho sakta hai?

```ml
import pandas as pd
from riyamart import ganda, saaf

o = pd.read_csv(ganda() / "orders.csv").rename(columns=str.strip)
o = o.drop_duplicates()
p = o["Payment"].str.strip().str.upper()
n, upi, khaali = len(p), (p == "UPI").sum(), p.isna().sum()

print(f"sirf bhare hue mein UPI  : {100 * upi / (n - khaali):.1f}%")
print(f"UPI se bhar diya         : {100 * (upi + khaali) / n:.1f}%")
print(f"kam se kam, zyada se zyada: {100 * upi / n:.1f}%"
      f" se {100 * (upi + khaali) / n:.1f}%")
sach = saaf()["orders"]["payment"].eq("UPI").mean()
print(f"sach (nakli data hai, isliye pata hai): {100 * sach:.1f}%")
```

Shehar ki likhavat aur purane naam. `mapping` ko code mein nahi, alag table mein socho, taaki business wale bhi dekh sakein:

```ml
import pandas as pd
from riyamart import ganda, saaf

g = pd.read_excel(ganda() / "grahak.xlsx")
NAAM = {"new delhi": "Delhi"}
SAHI = {"Jaipur", "Delhi", "Pune", "Lucknow", "Indore"}

pehle = g["shehar"].nunique()
s = g["shehar"].str.strip().str.lower().replace(NAAM).str.title()
print(f"alag shehar: {pehle} se {s.nunique()}")
print("anjaan     :", sorted(set(s) - SAHI))
print("badli rows :", (s != g["shehar"]).sum())
print("sach se mile:", (s == saaf()["grahak"]["shehar"]).all())

pehle_ka = g.groupby("shehar")["grahak_id"].count()
print("Delhi pehle:", pehle_ka["Delhi"], "| ab:", (s == "Delhi").sum())
```

### Line by line
- Poori dohri row 60 aur `order_id` wali bhi 60. Yani har dohri row bilkul same thi: file do baar export hui. Agar key wali zyada hoti, to ek order ke do **alag** roop hote, aur poochhna padta kaunsa naya hai.
- `map` mein jo naam nahi hai woh NaN ban jaata hai. Isliye `anjaan` gina. Kal "Wallet" aaya to yeh 0 nahi rahega. `replace` use karte to "wallet" chup-chaap nikal jaata.
- `haal` ko `category` banaya: kam jagah, aur galat value daalo to error.
- Khaali payment: pahuncha aur cancel mein lagbhag 4%, wapas mein 1.9%. Wapas sirf 208 hain, 4 row ka khel hai. Koi bada pattern nahi dikhta, to MCAR maan kar chal sakte hain. **Pakka** kabhi nahi hota: MNAR data se dikh hi nahi sakta.
- UPI: bhare hue mein 62.8%, sach 62.6%. UPI se bhar diya to 64.2%. 184 row ne hi 1.6 point jhooth jod diya.
- `kam se kam, zyada se zyada` tareeka report mein bahut kaam aata hai: "UPI 60 se 64% ke beech hai". Koi maan kar chalne wali baat nahi.
- Delhi mein pehle 109 dikh rahe the, asli 149. Sirf ek naam ne Delhi ko chhota shehar bana rakha tha.

### Galti mat karna
- Number wale column mein khaali ko 0 mat banao. Average neeche gir jaata hai aur "khaali" ka nishaan mit jaata hai.
- `dropna()` bina soche: ek row ke 20 mein se ek bekaar column khaali tha, aur poori row gayi. `subset=` do.
- Dohri row hatane se pehle poochho: grahak ne sach mein do baar 1 packet Chips liya ho to? Bina order_id ke dohraav pakka nahi hota.

**Interview mein:** "Missing value kaise handle karoge?" ka galat jawab: "mean se bhar dunga". Sahi shuruaat: "pehle dekhunga kyun khaali hai, kitna hai, aur kis faisle mein lagega."

### Yaad rakho
Naam, dohraav, type, likhavat, khaali. Khaali ko bharne se pehle uski wajah poochho.

### Practice
Q16.1 MCAR, MAR ya MNAR: (a) thermometer ki battery khatam, (b) 40 se upar wale gym form mein wajan nahi likhte... kyunki unka wajan zyada hai, (c) Android app mein location column bana hi nahi.
Q16.2 `zariya` ke 35 khaali khaane: kya yeh kisi shehar mein zyada hain? Code se dekho aur faisla likho.
Q16.3 `kab_juda` se mahina nikaal kar gino. Kya koi mahina gayab hai? Yeh kaunsi dimension ki jaanch hai?
Q16.4 Ek function `naam_saaf(cols)` likho jo `" Order ID"`, `"Rakam (Rs)"`, `"Order ID"` ko saaf kare aur do column ek jaise ban jaayein to error de.
Q16.5 Delivery time ke 8% khaane khaali hain, aur team kehti hai "jab delivery bahut late hoti hai to boy app band kar deta hai". Average nikaaloge? Kya likhoge?

## 17. Safai 2: tareekh, rupaye, naap aur ajeeb number

### Kahani
Nani ki purani diary mein likha hai: "3/4 ko aana, dhai kilo aam, 1.2 lakh ka makaan". Riya padhti hai 4 March, Aman padhta hai 3 April. Dono pakke hain. "Dhai kilo" ko "2500 gram" banana aasaan hai, par 3/4 ka jawab diary mein nahi, **Nani** ke paas hai. Ajeeb likhavat ka ilaaj aksar code nahi, ek sawaal hota hai.

### Matlab kya hai
- **Do format wali tareekh** = ek hi column mein `2026-12-05` aur `05/12/2026`. Har format ko alag padho, phir jodo.
- **Currency** = `Rs 1,250`, `₹90`, `1.2 lakh`, `(300)`. Accounting mein bracket ka matlab minus.
- **Unit** = kg aur g, lakh aur crore, paise aur rupaye. Ek column, ek unit, aur naam mein unit: `wajan_g`.
- **Outlier** = baaki sab se bahut door. **IQR niyam**: p25 - 1.5 x IQR se neeche ya p75 + 1.5 x IQR se upar.
- **Business rule** = dhande se aaya niyam. "Ek line mein 20 se zyada packet hum bechte hi nahi." Statistics se behtar, kyunki kaaran bata sakta hai.
- **Fuzzy matching** = milta-julta naam dhoondna. `Jaypur` aur `Jaipur` ka **score** 0 se 1 ke beech.

Outlier milne par teen raaste, aur teeno ka naam log mein likho: **theek karo** (sach pata hai), **alag rakho** (sach nahi pata), **rehne do** (asli hai).

### Code
Tareekh. Pehle dekho andaze se padhne par kitni galat hoti hain:

```ml
import pandas as pd
from riyamart import ganda

o = pd.read_csv(ganda() / "orders.csv").rename(columns=str.strip)
s = o["Tareekh"]
iso = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
india = pd.to_datetime(s, format="%d/%m/%Y", errors="coerce")
sahi = iso.fillna(india)
print("ISO:", iso.notna().sum(), "| DD/MM:", india.notna().sum(),
      "| dono nahi:", sahi.isna().sum())
print("had:", sahi.min().date(), "se", sahi.max().date())

for naam, k in [("mixed", {}), ("mixed + dayfirst", {"dayfirst": True})]:
    t = pd.to_datetime(s, format="mixed", **k)
    galat = t != sahi
    print(f"{naam:<17} galat {galat.sum():>5}, jaise "
          f"{s[galat].iloc[0]} -> {t[galat].iloc[0].date()}")
```

Rupaye. Ek function jo har likhavat samjhe, aur jo na samjhe use bataye:

```ml
import re
import numpy as np
import pandas as pd

def paisa(x):
    if pd.isna(x):
        return np.nan
    t = str(x).lower().replace(",", "").strip()
    m = re.search(r"\d+(\.\d+)?", t)
    if not m:
        return np.nan
    v = float(m[0])
    if "lakh" in t:
        v *= 1e5
    elif "cr" in t:
        v *= 1e7
    return -v if t.startswith(("-", "(")) else v

s = pd.Series(["Rs 1,250", "₹90", "1.2 lakh", "450/-", "(300)",
               "2 cr", "free", None])
r = s.map(paisa)
print(pd.DataFrame({"kachcha": s, "rakam": r}).to_string(index=False))
print("samajh nahi aaye:", s[s.notna() & r.isna()].tolist())
```

Unit: product ke naam se wajan nikaalo, sab gram (ya ml) mein, phir 100 gram ka daam milao:

```ml
import pandas as pd
from riyamart import saaf

s = saaf()["saaman"]
x = s["saaman"].str.extract(r"(?P<n>\d+)\s*(?P<unit>kg|g|L)\b")
s["naap"] = pd.to_numeric(x["n"]) * x["unit"].map(
    {"kg": 1000, "g": 1, "L": 1000})
s["rs_per_100"] = (100 * s["daam"] / s["naap"]).round(1)
print(s.dropna()[["saaman", "daam", "naap", "rs_per_100"]]
      .sort_values("rs_per_100", ascending=False).head(5)
      .to_string(index=False))
print("naap nahi mila:", s.loc[s["naap"].isna(), "saaman"].tolist())
```

Outlier: IQR niyam ko bikri par chalao, phir dekho kisko pakda:

```ml
import pandas as pd
from riyamart import bikri, ganda

b = bikri()
b = b[b["haal"] == "pahuncha"]
q1, q3 = b["rakam"].quantile([.25, .75])
had = q3 + 1.5 * (q3 - q1)
door = b[b["rakam"] > had]
print(f"IQR had Rs {had:.0f}: {len(door)} line ({len(door) / len(b):.1%}),"
      f" bikri ka {door['rakam'].sum() / b['rakam'].sum():.0%}")
print("kaun hain:", door["saaman"].value_counts().to_dict())

i = pd.read_csv(ganda() / "items.csv")
print("\nbusiness rule, kitne 1 se 20 ke bahar:")
print(i[~i["kitne"].between(1, 20)].to_string(index=False))
```

Fuzzy naam, Python ke apne `difflib` se:

```ml
from difflib import SequenceMatcher

SAHI = ["Jaipur", "Delhi", "Pune", "Lucknow", "Indore"]

def milao(naam):
    n = naam.strip().lower()
    score = {k: SequenceMatcher(None, n, k.lower()).ratio() for k in SAHI}
    k = max(score, key=score.get)
    return k, score[k]

for n in ["jaipur ", "Lucknw", "Jaypur", "New Delhi", "Indaur",
          "Kanpur", "Bangalore", "Dilli"]:
    k, v = milao(n)
    faisla = "apne aap" if v >= 0.9 else "insaan dekhe" if v >= 0.6 \
        else "naya naam"
    print(f"{n:<10} -> {k:<8} {v:.2f}  {faisla}")
```

### Line by line
- `mixed` ne 529 tareekh galat padhi: `09/01/2025` ko 1 September bana diya. Koi error nahi, sirf bikri galat mahine mein.
- `dayfirst=True` se theek hona chahiye tha, par ulta 1225 galat ho gayi! Ab `2025-01-12` jaisi saaf ISO tareekh bhi 1 December ban gayi. Isliye niyam: har format ko **khud likh kar** alag padho, phir `fillna` se jodo.
- `dono nahi: 0` aur `had` dono dekhe. Had 2025 se 2026 ke beech hai, isliye koi 2062 jaisi typing galti nahi.
- `paisa` ne "free" ko NaN rakha aur alag se bataya. Use 0 banana hai ya nahi, yeh team tay karegi.
- 100 gram par Coffee sabse mehngi hai. Doodh ke 1L ko 1000 maana, yani ml. Gram aur ml ko mila kar "sasta" mat bolo, bas ek category ke andar milao.
- IQR niyam ne 9% line ko outlier bola, aur wahi bikri ka 36% hain! Chawal, Mithai, Atta, Chai: yeh hamare **sabse achhe** order hain. Hata dete to dukaan ka sabse bada hissa gayab. Jis data ki poonchh lambi ho, wahan IQR sirf dekhne ke liye hai, hatane ke liye nahi.
- Business rule ne theek 8 line pakdi aur har ek ka kaaran bola ja sakta hai.
- `Kanpur` ka score 0.67 hai, theek `Indaur` jitna. Ek asli alag shehar hai, doosra Indore ki galat spelling. Score nahi bata sakta kaun kaun hai. Aur `Dilli` 0.40 par "naya naam" ho gaya, jabki woh Delhi hi hai. Isliye beech wale insaan ko do, aur unke jawab mapping table mein likh lo. Agli baar machine ko yaad rahega.

### Galti mat karna
- Outlier ko chup-chaap mat hatao. Report mein ek line: "8 line alag rakhi, kaaran kitne 1-20 se bahar, asar Rs itna".
- Do din baad `05/12/2026` format badla to? Har mahine ki row ginti dekho: 13 se 31 tareekh wale din khaali dikhein to din-mahina ulta pada hai.
- Lambe naam (company, pata) par fuzzy match se do alag grahak ko ek mat bana do. Refund galat aadmi ko jaayega. Phone ya GST number jaisi pakki key dhoondo.

**Interview mein:** "Outlier milega to kya karoge?" Pehle poochho galti hai ya asli. Phir teen raaste bolo, aur Mithai Box wala example do.

### Yaad rakho
Format khud likho. Outlier pehle samjho, phir chhuo. Fuzzy score sujhav hai, faisla nahi.

### Practice
Q17.1 Ek column mein `2026-12-05`, `05/12/2026`, `5 Dec 2026` teeno hain. Function likho jo teeno padhe aur na padhi gayi ginti bataye.
Q17.2 Slash wali orders mein se kitni aisi hain jahan din aur mahina dono 12 ya kam hain (yani dono tarah padhi ja sakti hain)? Yeh ginti kyun zaroori hai?
Q17.3 Har `category` ke andar alag IQR had laga kar dekho kitni line pakdi jaati hain. Poore data wali had se kya badla?
Q17.4 `paisa` ko `"1,20,000.50"`, `"-Rs 45"`, `"Rs. 99"` aur `"12-15"` par chalao. Kaunsa galat hai, aur kya karoge?
Q17.5 "Ramesh Kumar, 98xxxx1111" aur "Ramesh Kumaar, 98xxxx1111": ek hi aadmi? Tumhara niyam kya hoga?

## 18. Jodna, jaanchna, pipeline: tiffin ki factory

### Kahani
Pehle din Riya ne 5 tiffin haath se banaye. Swaad achha. Phir 200 ka order aaya. Ab har kadam likha hua chahiye, har dabba bandh hone se pehle ek chakhne wala chahiye, aur ek register jisme likha ho kitni roti aayi, kitni gayi, kitni jali. Agar machine beech mein ruk jaaye to dobara chalane par 400 tiffin nahi banne chahiye. **Pipeline** yahi hai: safai jo roz, bina tumhare, sahi chale.

### Matlab kya hai
- **Pipeline** = kachcha se saaf tak ke likhe hue kadam, ek command mein.
- **Join ki jaanch** = `validate="m:1"` (daayein key ek baar), `indicator=True` (kaun nahi mila).
- **Reconciliation** (milaan) = do alag source ka total milana, aur har rupaye ke farak ka **kaaran** likhna.
- **Quarantine** = kharab row ko hatana nahi, alag table mein kaaran ke saath rakhna.
- **Cleaning log** = kaunsa kadam, kitni row, kyun. Tumhari yaad-dasht aur tumhara bachav.
- **Idempotent** = ek baar chalao ya das baar, nateeja same. Isliye purani file mein jodo mat (append), poori nayi likho.
- **pandera** = DataFrame ke niyam code mein: type, had, allowed value, unique.
- **Test** = chhota nakli input, jiska sahi jawab tumhe pata hai.

### Code
Poori safai ek file mein. Chapter 16 aur 17 ke kadam hi hain, bas ab har kadam log mein likha jaata hai:

```python lib=safai.py
"""kachcha/ se saaf/ : dobara chalao to bhi wahi nateeja."""
from pathlib import Path
import pandas as pd

SHEHAR = {"new delhi": "Delhi"}          # purana naam: naya naam
PAYMENT = {"upi": "UPI", "cod": "COD", "card": "Card"}


class Log:
    def __init__(self):
        self.rows = []

    def likho(self, table, kadam, kitni, kaaran=""):
        self.rows.append((table, kadam, int(kitni), kaaran))

    def table(self):
        return pd.DataFrame(self.rows,
                            columns=["table", "kadam", "rows", "kaaran"])


def column_naam(t):
    return t.rename(columns=lambda c: c.strip().lower().replace(" ", "_"))


def saaf_orders(t, log):
    t = column_naam(t)
    n = len(t)
    t = t.drop_duplicates()
    log.likho("orders", "poori dohri row hatai", n - len(t))
    s = t["tareekh"].str.strip()
    iso = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    ind = pd.to_datetime(s, format="%d/%m/%Y", errors="coerce")
    log.likho("orders", "DD/MM/YYYY tareekh badli", ind.notna().sum())
    p = t["payment"].str.strip().str.lower()
    log.likho("orders", "payment likhavat", (
        t["payment"].notna() & (p.map(PAYMENT) != t["payment"])).sum())
    log.likho("orders", "payment khaali -> pata nahi", p.isna().sum())
    return t.assign(
        tareekh=iso.fillna(ind),
        payment=p.map(PAYMENT).fillna("pata nahi"),
        chhoot=t["chhoot"].str.rstrip("%").astype(int)
    ).reset_index(drop=True)


def saaf_grahak(t, log):
    t = column_naam(t)
    s = t["shehar"].str.strip().str.lower()
    s = s.replace(SHEHAR).str.title()
    log.likho("grahak", "shehar ek jaisa", (s != t["shehar"]).sum())
    log.likho("grahak", "zariya khaali -> pata nahi",
              t["zariya"].isna().sum())
    return t.assign(shehar=s, zariya=t["zariya"].fillna("pata nahi"))


def saaf_items(t, log):
    t = column_naam(t)
    d = t["daam"].astype(str)
    log.likho("items", "daam se Rs hataya", d.str.startswith("Rs").sum())
    t = t.assign(daam=pd.to_numeric(d.str.replace("Rs ", "")))
    theek = t["kitne"].between(1, 20)
    log.likho("items", "alag rakhi", (~theek).sum(), "kitne 1-20 se bahar")
    return (t[theek].reset_index(drop=True),
            t[~theek].assign(kaaran="kitne 1-20 se bahar"))


def chalao(kachcha="kachcha", saaf="saaf"):
    k, s, log = Path(kachcha), Path(saaf), Log()
    s.mkdir(exist_ok=True)
    items, alag = saaf_items(pd.read_csv(k / "items.csv"), log)
    out = {"orders": saaf_orders(pd.read_csv(k / "orders.csv"), log),
           "grahak": saaf_grahak(pd.read_excel(k / "grahak.xlsx"), log),
           "saaman": pd.read_json(k / "saaman.json"),
           "items": items, "alag_items": alag}
    for naam, t in out.items():
        t.to_parquet(s / f"{naam}.parquet", index=False)
    log.table().to_csv(s / "safai_log.csv", index=False)
    return out, log.table()
```

Chalao, do baar. Doosri baar bhi file bilkul same honi chahiye:

```ml
import hashlib
from pathlib import Path
from riyamart import ganda
from safai import chalao

def chhaap():                         # sab file ka ek nishaan
    return hashlib.md5(b"".join(p.read_bytes() for p in
                                sorted(Path("saaf").iterdir()))).hexdigest()

ganda()
out, log = chalao()
print(log.drop(columns="kaaran").to_string(index=False))
pehla = chhaap()
chalao()
print("dobara chalaya, file same:", chhaap() == pehla)
print("rows:", {k: len(t) for k, t in out.items()})
```

**Reconciliation.** Finance team kehti hai poori bikri Rs 2407992.75 hai (yahan hum use `saaf()` se nikaalte hain). Hamari safai se kitni aayi, aur farak kyun?

```ml
from riyamart import bikri, ganda
from safai import chalao

ganda()
s, _ = chalao()
key = ["order_id", "grahak_id", "tareekh", "haal", "chhoot"]
j = s["items"].merge(s["orders"][key], on="order_id", how="left",
                     validate="m:1", indicator=True)
print("jodi nahi mili:", (j["_merge"] != "both").sum(),
      "| rows pehle aur baad:", len(s["items"]), len(j))

def rakam(t):
    t = t[t["haal"] == "pahuncha"]
    return (t["kitne"] * t["daam"] * (1 - t["chhoot"] / 100)).sum()

finance = bikri().query("haal == 'pahuncha'")["rakam"].sum()
hamari = rakam(j)
print("finance:", finance, "| hamari:", hamari,
      "| farak:", finance - hamari, f"({1 - hamari / finance:.2%})")

a = s["alag_items"].merge(s["orders"][key], on="order_id")
a["asli_kitne"] = a.merge(bikri(), on=["order_id", "saaman_id"],
                          how="left")["kitne_y"].to_numpy()
print(a[["order_id", "kitne", "asli_kitne", "daam", "haal"]]
      .to_string(index=False))
print("alag rakhi lines ki asli rakam:",
      rakam(a.assign(kitne=a["asli_kitne"])))
```

**pandera** se niyam. Pehle saaf data par, phir jaan-boojh kar kharab par:

```ml
import pandas as pd
import pandera.pandas as pa
from riyamart import ganda
from safai import chalao

ORDERS = pa.DataFrameSchema({
    "order_id": pa.Column(int, unique=True),
    "grahak_id": pa.Column(int, pa.Check.gt(0)),
    "tareekh": pa.Column("datetime64[us]", pa.Check.in_range(
        pd.Timestamp("2025-01-01"), pd.Timestamp("2026-12-31"))),
    "haal": pa.Column(str, pa.Check.isin(["pahuncha", "cancel", "wapas"])),
    "payment": pa.Column(str, pa.Check.isin(
        ["UPI", "COD", "Card", "pata nahi"])),
    "chhoot": pa.Column(int, pa.Check.in_range(0, 50)),
}, strict=True)                       # anjaan column bhi mana

ganda()
o = chalao()[0]["orders"]
print("saaf data theek:", len(ORDERS.validate(o, lazy=True)), "rows")

kharab = o.head(5).copy()
kharab.loc[1, "payment"] = "Wallet"
kharab.loc[2, "chhoot"] = 90
kharab.loc[3, "order_id"] = kharab.loc[0, "order_id"]
try:
    ORDERS.validate(kharab, lazy=True)
except pa.errors.SchemaErrors as e:
    f = e.failure_cases
    print(f.assign(check=f["check"].astype(str).str[:20])
          [["column", "check", "failure_case", "index"]]
          .to_string(index=False))
```

**Test.** Chhota input, pata jawab:

```ml pytest
import pandas as pd
from safai import Log, saaf_grahak, saaf_items, saaf_orders

def kachche_orders():
    return pd.DataFrame({
        " Order ID": [1, 1, 2, 3], "Grahak ID": [7, 7, 8, 9],
        "Tareekh": ["05/02/2026", "05/02/2026", "2026-02-05", "2026-02-06"],
        "Haal": ["pahuncha"] * 4, "Payment ": ["upi ", "upi ", None, "COD"],
        "Chhoot": ["5%", "5%", "0%", "20%"]})

def test_dohri_row_hati_aur_din_mahina_sahi():
    t = saaf_orders(kachche_orders(), Log())
    assert t["order_id"].tolist() == [1, 2, 3]
    assert t.loc[0, "tareekh"] == t.loc[1, "tareekh"]      # 5 February

def test_khaali_payment_upi_nahi_banta():
    t = saaf_orders(kachche_orders(), Log())
    assert t["payment"].tolist() == ["UPI", "pata nahi", "COD"]

def test_koi_item_gayab_nahi_hota():
    k = pd.DataFrame({"order_id": [1, 1, 2], "saaman_id": [101, 102, 101],
                      "kitne": [2, 999, 0], "daam": ["Rs 60", "90", "60"]})
    theek, alag = saaf_items(k, Log())
    assert len(theek) + len(alag) == len(k)
    assert theek["daam"].tolist() == [60]

def test_shehar_dobara_chalane_par_same():
    g = pd.DataFrame({"shehar": ["New Delhi", "jaipur "],
                      "zariya": [None, "Dost"]})
    ek = saaf_grahak(g, Log())
    assert saaf_grahak(ek, Log()).equals(ek)
```

### Line by line
- Log mein 60 dohri, 1452 tareekh, 967 payment, 184 khaali, 116 shehar, 1073 daam, 8 alag. Chapter 15 mein slash wali 1466 thi, yahan 1452: 14 slash wali row dohri thi aur pehle hi hat gayi. Kadam ka **kram** ginti badalta hai, isliye kram bhi likha rehna chahiye.
- `chhaap` dono baar same: pipeline idempotent hai. Agar `mode="a"` se jodte to doosri baar rows do guna.
- Finance se farak Rs 2817.5, yani 0.12%. Aur alag rakhi 8 lines ki asli rakam bhi theek 2817.5 nikli. Ab tum bol sakte ho: "farak 0.12% hai, **poora** kaaran 8 line hain, order number yeh rahe". Yahi reconciliation hai. "Thoda farak to hota hai" jawab nahi hai.
- `asli_kitne` hamare paas isliye hai ki data nakli hai. Asli naukri mein yeh number godaam ya billing se maangoge.
- `lazy=True` se pandera saari gadbad ek saath deta hai. Bina iske pehli par ruk jaata.
- `order_id` ki do line dikhi (index 0 aur 3), kyunki dohraav mein dono shaamil hain.
- Test mein 5 February do tareeke se likha: dono ek hi din bane. Yeh ek test tumhe 529 galat tareekh se bachata hai.

Pipeline ka dhaancha, jo har project mein yahi rahega:

```text
kachcha/  (kabhi mat chhuo)
   -> padho      : row ginti likho
   -> saaf karo  : chhote function, har ek log likhe
   -> jaancho    : pandera + rishte + reconciliation
        fail -> ruko, purani saaf file rehne do, message bhejo
   -> saaf/      : poori nayi file, parquet
   -> alag/      : quarantine, kaaran ke saath
```

### Galti mat karna
- Notebook ke 40 cell pipeline nahi hain. "Cell 12 do baar chala diya" se bikri 5% badh chuki hai, kai baar. Kaam pakka hote hi `.py` file bana lo.
- Jaanch fail ho to `print` karke aage mat badho. Ruko. Galat report bhejne se der se bhejna behtar.
- Kachchi file ko theek karke usi naam se save mat karo. Agle mahine sawaal aayega "asli kya tha?"

**Interview mein:** take-home assignment mein yeh teen cheez sabse alag dikhti hain: ek cleaning log, ek reconciliation line, aur 3 chhote test.

### Yaad rakho
Kachcha mat chhuo, har kadam likho, har rupaye ka farak samjhao, dobara chalne layak banao.

### Practice
Q18.1 `chalao` mein ek kadam jodo: agar `items` mein alag rakhi row 1% se zyada hon to error de kar ruk jaao. Do had par dikhao: 1% aur 0.01%.
Q18.2 `grahak` ke liye pandera schema likho: id unique, shehar 5 mein se, `zariya` 5 value (pata nahi ke saath). Saaf data par chalao.
Q18.3 `orders` ko `grahak` se jodo `indicator=True` ke saath. Phir `grahak` se 3 id hata kar dekho kitne order anaath hue aur unki bikri kitni hai.
Q18.4 Yeh kadam idempotent hain kya: (a) `to_csv("x.csv", mode="a")`, (b) `daam * 1.18` usi column mein wapas likhna, (c) `str.strip()`, (d) `DELETE` us din ka, phir `INSERT` us din ka?
Q18.5 Finance ka number tumse 3% zyada hai. Kaaran dhoondhne ke 5 kadam kram se likho.

## Revision Test 4

R4.1 `cafÃ©` dikh raha hai. Kya hua, aur kaise theek karoge?
R4.2 Data quality ke chhe dimension, har ek ka ek sawaal.
R4.3 `pd.to_datetime(s, format="mixed", dayfirst=True)` se kya khatra hai?
R4.4 MCAR, MAR, MNAR: school ki attendance se ek-ek example.
R4.5 API se 1000 mein se 900 row aayi, koi error nahi. 3 wajah.
R4.6 Function likho `iqr_had(s)` jo neeche aur upar ki had de. `[10, 12, 11, 13, 12, 95]` par chalao. 95 ko hataoge?
R4.7 Idempotent ka matlab ek line mein, aur ek todne wala example.
R4.8 Merge ke baad rows badh gayi. `validate` aur `indicator` mein se kaun kya pakadta hai?

## Project 4: Data Safai ki Factory

**Goal:** `ganda()` ki chaaron files se ek pakka `bikri` table banana jise poori company use kare. Ek command, poora log, quarantine, jaanch, aur ek HTML report. Yeh portfolio ka doosra project hai, aur Part 5 ka EDA isi data par ho sakta hai.

**Kaise dikhega:**

```text
padha     : orders 4860 | items 11098 | grahak 600 | saaman 15
saaf      : orders 4800 | items 11090 | alag 8
jaanch    : 7/7 OK
milaan    : finance 2407992.75 | hamara 2405175.25 | farak 0.12%
likha     : saaf/bikri.parquet, saaf/alag.csv, saaf/report.html
```

**Niyam:**

- Koi row chup-chaap gayab na ho: padha = saaf + dohri + alag, har table ke liye.
- `bikri.parquet` ka grain: ek row = ek order ki ek line. Yeh jaanch code mein ho.
- 7 jaanch mein se ek bhi fail ho to `saaf/` ki purani file na badle.
- Finance se farak 0.5% se zyada ho to ruk jaao.
- Dobara chalane par file bilkul same.
- `naam` column saaf table mein nahi jaana chahiye (niji jaankari).

**Steps:**

1. Chapter 18 ki `safai.py` se shuru karo.
2. `JAANCH` ek dictionary: naam aur ek function jo `True` ya `False` de.
3. Pehle sab kuch memory mein banao, jaancho, phir hi likho.
4. Likhne ke liye pehle alag folder (`saaf_naya`), phir naam badlo.
5. HTML report `to_html()` se: log, jaanch, milaan.
6. 4 test, jinme ek test jaan-boojh kar jaanch fail kare aur dekhe ki purani file bachi.

**Extra challenge:** Ek nayi gandagi khud banao (jaise `daam` mein "₹" ya ek order jiska grahak list mein nahi) aur dekho factory use pakadti hai ya nahi. Na pakde to aathvi jaanch jodo.
