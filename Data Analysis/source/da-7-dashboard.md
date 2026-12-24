# Part 7: Dashboards

## 29. Dashboard ka design: gaadi ka speedometer

### Kahani
Gaadi ke samne kya dikhta hai? Speed, petrol, garmi. Bas. Engine mein 200 cheezein chal rahi hain, par driver ko sirf woh dikhta hai jisse woh **abhi kuch kar sake**. Aman ne apni dukaan ka dashboard banaya: 23 chart, 14 filter, 6 rang. Papa ne kholkar band kar diya aur phone uthaya: "beta, aaj kitni bikri hui?" Us din dashboard fail ho gaya.

### Matlab kya hai
**Dashboard** = ek screen jo baar-baar aane wale sawaalon ka jawab turant de. **Report** ek baar ka gehra jawab hai. Dono alag cheezein hain.

Banane se **pehle** 4 sawaal:

1. **Kaun** dekhega (audience)? CEO hafte mein ek baar, ya store manager har ghante?
2. Woh dekh kar **kya karega**? Kuch nahi, to mat banao.
3. Uske **top 3-5 sawaal** unke apne shabdon mein.
4. Har number ki **definition** kya hai, aur maalik kaun?

| Audience | Chahiye | Nahi chahiye |
|---|---|---|
| CEO | 4-6 KPI, target se farak, trend | 40 row ki table |
| Manager | kahan gadbad, drill down | company ka poora itihaas |
| Rozana kaam wala | aaj ki list, kya karna hai | saal bhar ka YoY |

**Layout**, upar se neeche:

- Upar: **KPI card**. Naam, number, pichhle se farak. Akela number adhoora hai.
- Beech: trend (kab hua?).
- Neeche: tod kar (kahan hua?), phir table.
- **Filter** upar ya baayein, 3-5 tak. Default aisa ki bina chhue kaam ka jawab mile.
- Aankh baayein-upar se shuru hoti hai: sabse zaroori wahin.

**Wireframe** = kaagaz par dabbe. Code se pehle, 5 minute ka kaam, ek hafte ki dobara mehnat bachata hai:

```text
+------------------------------------------------------+
| Bikri      | Order      | AOV        | Grahak        |
| number, %  | number, %  | number, %  | number, %     |
+------------------------------------------------------+
| Hafte ki bikri (line)                                |
+---------------------------+--------------------------+
| Shehar (bar)              | Category (bar)           |
+---------------------------+--------------------------+
| Data kab tak ka | definition | sawaal kisse poochein |
+------------------------------------------------------+
```

### Code
KPI card ka hisaab. **Theek utni hi lambi** pichhli khidki se tolo:

```ml file=kpi.py
import pandas as pd


def kpi(o, se, tak):
    """Is khidki ke 4 number, aur theek utni hi lambi pichhli khidki."""
    se, tak = pd.Timestamp(se), pd.Timestamp(tak)
    lambai = tak - se + pd.Timedelta(days=1)

    def ek(a, b):
        x = o[o["tareekh"].between(a, b)]
        g = x["grahak_id"].nunique()
        return {"Bikri (Rs)": x["rakam"].sum(), "Order": len(x),
                "AOV (Rs)": x["rakam"].mean(), "Grahak": g}
    ab, pehle = ek(se, tak), ek(se - lambai, se - pd.Timedelta(days=1))
    return pd.DataFrame({"ab": ab, "pehle": pehle}).assign(
        badlaav=lambda d: d["ab"] / d["pehle"] - 1)
```

```ml
from kpi import kpi
from martkit import order_table

k = kpi(order_table(), "2026-11-01", "2026-11-30")
for naam, r in k.iterrows():
    teer = "upar" if r["badlaav"] > 0 else "neeche"
    print(f"{naam:<11}{r['ab']:>9,.0f}   {abs(r['badlaav']):.0%} {teer} "
          f"(pehle {r['pehle']:,.0f})")
```

Wireframe ko tasveer mein, tool kholne se pehle:

```ml fig
import matplotlib.pyplot as plt
from kpi import kpi
from martkit import NARANGI, NEELA, SLETI, order_table, pahunchi, saja

o, t = order_table(), pahunchi()
nov = t[t["tareekh"].between("2026-11-01", "2026-11-30")]
k = kpi(o, "2026-11-01", "2026-11-30")
fig = plt.figure(figsize=(10, 6))
gs = fig.add_gridspec(3, 4, height_ratios=[.7, 2, 1.7], hspace=.6, wspace=.55)
for i, (naam, r) in enumerate(k.iterrows()):
    ax = fig.add_subplot(gs[0, i])
    ax.axis("off")
    ax.text(0, .95, naam, color="#667085", fontsize=9)
    ax.text(0, .4, f"{r['ab']:,.0f}", fontsize=19, fontweight="bold")
    ax.text(0, .02, f"{r['badlaav']:+.0%} pichhle 30 din se", fontsize=9,
            color=NARANGI if r["badlaav"] < 0 else NEELA)
a = fig.add_subplot(gs[1, :])
w = o.set_index("tareekh")["rakam"].resample("W").sum() / 1000
w = w.loc["2026-06-07":"2026-11-29"]
a.plot(w.index, w, color=NEELA, lw=2)
a.set_ylim(0)
saja(a, "Hafte ki bikri (hazaar Rs)")
b, c = fig.add_subplot(gs[2, :2]), fig.add_subplot(gs[2, 2:])
for ax, col in ((b, "shehar"), (c, "category")):
    g = nov.groupby(col)["rakam"].sum().sort_values() / 1000
    ax.barh(g.index, g, color=SLETI)
    ax.bar_label(ax.containers[0], fmt="%.0f", padding=3, fontsize=8)
    ax.set_xticks([])
    saja(ax, f"November: {col} (hazaar Rs)")
```

**User se test.** Kisi asli user ko 5 sawaal do, ghadi dekho, **madad mat karo**:

```ml
jaanch = [("Is mahine bikri kitni?", 4, True),
          ("Kis sheher mein sabse zyada?", 6, True),
          ("October se kitna farak?", 9, True),
          ("Sirf Pune dikhao", 41, False),
          ("Yeh number kab ka hai?", 60, False)]
theek = [s for s, sec, mila in jaanch if mila and sec <= 10]
print(f"10 second mein jawab: {len(theek)}/{len(jaanch)}")
for s, sec, mila in jaanch:
    if s not in theek:
        print("sudhaaro:", s, f"({sec}s, {'mila' if mila else 'nahi mila'})")
```

### Line by line
- `kpi` November ke 30 din ko 2 se 31 October se tolta hai. Dono 30 din. Yeh khidki poori tyohaar wali hai, isliye -49% daraata hai. Card ke saath "tyohaar ke baad" likhna ya YoY dikhana dashboard banane wale ki zimmedari hai.
- Teen number 26 se 29% gire, bikri 49%. Kyunki bikri = order x AOV: 0.71 x 0.72 lagbhag 0.51. Card aise chuno jo ek doosre ko samjhayein.
- Chart mein bikri ki line zero se shuru hai, title chhota hai. Dashboard mein title sawaal ka naam ho sakta hai, kyunki number roz badlega. "Bikri giri" jaisa pakka sandesh kal galat ho jaayega. Report mein ulta (Chapter 28).
- Test mein 5 mein 3 jawab 10 second mein mile. Do mein dikkat: filter mila nahi, aur data ki tareekh likhi nahi thi. Yeh dono galti banane wale ko kabhi nahi dikhti, kyunki use sab pata hai.

### Galti mat karna
- Sab kuch jodte jaana. Naya chart aaye to poocho kaunsa hatega. Har mahine dekho kaunsa page koi nahi kholta, use band karo.
- "Last updated" na likhna. Kal ka data dekh kar aaj ka faisla ho jaata hai.
- Laal-hara se achha-bura batana. Cancel % badhna bura hai, bikri badhna achha. Disha metric ke saath badalti hai (Q29.3).
- Dashboard bana kar chhod dena. Pehle hafte user ke saath baitho.

**Interview mein:** "Zomato jaisi company ke delivery manager ke liye dashboard design karo." Tool ka naam mat lo. Bolo: kaun, uska faisla, 5 sawaal, 4 KPI definition ke saath, layout, filter, test kaise karoge.

### Yaad rakho
Sawaal pehle, chart baad mein. Har number ke saath tulna, definition aur tareekh.

### Practice
Q29.1 School ke principal ke liye dashboard: 4 KPI aur unki definition likho.
Q29.2 Ek dashboard mein 14 filter hain. Kaise kam karoge?
Q29.3 Function `rang(badlaav, bada_achha)` likho: 5% se kam badlaav sleti, achha neela, bura narangi, pehle ka data na ho to alag jawab.
Q29.4 Manager bole "sab kuch ek page par chahiye". Kya poochoge, kya doge?
Q29.5 Dashboard ki bikri Rs 1.11 lakh, finance ki file Rs 1.21 lakh. Kahan-kahan dekhoge?

## 30. Streamlit dashboard: Python se website

### Kahani
Zoya ko website banani nahi aati, par Python aati hai. Usne kaagaz par likha: "yahan title, yahan dropdown, yahan chart", aur kaagaz khud website ban gaya. **Streamlit** wahi jaadu ka kaagaz hai: upar se neeche likho, page upar se neeche ban jaata hai.

### Matlab kya hai
- **Streamlit** = Python library, jo script ko web page bana deti hai. HTML nahi likhna.
- **Rerun** = user kuch bhi chhue, **poori script upar se dobara chalti hai**. Streamlit ki yahi ek baat samajh lo, baaki aasaan.
- **Widget** = `selectbox`, `slider`, `button`. Value seedha variable mein aati hai.
- **Cache** = `@st.cache_data`: function ka jawab yaad rakho, taaki har rerun par file dobara na padhni pade. `ttl=3600` = ek ghante baad taaza lao. Database connection jaisi cheez ke liye `@st.cache_resource`.
- **Session state** = `st.session_state`: rerun ke beech ki yaad, har user ki alag.
- **Layout** = `columns`, `sidebar`, `tabs`, `expander`.
- **Multi-page** = `st.Page` aur `st.navigation`.

Install: `pip install streamlit`. Chalao: `streamlit run app.py`.

### Code
Poora dashboard, 50 line se kam:

```ml file=app.py
import streamlit as st
from martkit import pahunchi

st.set_page_config(page_title="Riya Mart", layout="wide")


@st.cache_data(ttl=3600)
def data():
    return pahunchi()


t = data()
st.title("Riya Mart: bikri")
with st.sidebar:
    shehar = st.selectbox("Shehar", ["Sab"] + sorted(t["shehar"].unique()))
    mahine = t["tareekh"].dt.strftime("%Y-%m")
    chune = st.select_slider("Mahine", sorted(mahine.unique()),
                             value=("2026-06", "2026-11"))
    st.caption("Bikri = sirf pahuncha hua order. Data 29 Dec 2026 tak.")

d = t[mahine.between(*chune)]
if shehar != "Sab":
    d = d[d["shehar"] == shehar]
if d.empty:
    st.warning("Is chunaav mein koi order nahi.")
    st.stop()

order = d["order_id"].nunique()
a, b, c = st.columns(3)
a.metric("Bikri (lakh Rs)", f"{d['rakam'].sum() / 1e5:.2f}")
b.metric("Order", f"{order:,}")
c.metric("AOV", f"Rs {d['rakam'].sum() / order:,.0f}")

st.subheader("Mahine ki bikri")
m = d.groupby(d["tareekh"].dt.strftime("%Y-%m"))["rakam"].sum()
st.bar_chart(m, color="#0072B2", height=230, y_label="Rs", x_label="")

with st.expander("Table aur download"):
    x = d.groupby("category", as_index=False)[["rakam", "munafa"]].sum()
    st.dataframe(x.round(0), hide_index=True)
    st.download_button("CSV lo", x.to_csv(index=False), "category.csv")
```

Yeh asli browser ki tasveer hai:

```dash 900
shot Shuru mein: sab sheher, June se November
type [data-testid="stSelectbox"] input | Pune
wait 500
key Enter
wait 1200
shot Pune chuna: teeno card aur chart badle
```

**Test.** `AppTest` bina browser ke app chalata hai, button dabata hai, number padhta hai:

```ml pytest
from streamlit.testing.v1 import AppTest


def chalao():
    at = AppTest.from_file("app.py", default_timeout=30).run()
    assert not at.exception
    return at


def test_khulta_hai():
    at = chalao()
    assert at.title[0].value == "Riya Mart: bikri"
    assert [m.label for m in at.metric] == [
        "Bikri (lakh Rs)", "Order", "AOV"]


def test_filter_number_badalta_hai():
    at = chalao()
    sab = int(at.metric[1].value.replace(",", ""))
    at.sidebar.selectbox[0].select("Pune").run()
    pune = int(at.metric[1].value.replace(",", ""))
    assert 0 < pune < sab


def test_shehar_ka_jod_sab_ke_barabar():
    at, jod = chalao(), 0
    sab = int(at.metric[1].value.replace(",", ""))
    for s in at.sidebar.selectbox[0].options[1:]:
        at.sidebar.selectbox[0].select(s).run()
        jod += int(at.metric[1].value.replace(",", ""))
    assert jod == sab
```

**Session state** kyun chahiye:

```ml file=ginti.py
import streamlit as st

n = 0
if st.button("Bina yaad"):
    n += 1
st.write("bina yaad:", n)

st.session_state.setdefault("n", 0)
if st.button("Yaad ke saath"):
    st.session_state.n += 1
st.write("yaad:", st.session_state.n)
```

```ml
from streamlit.testing.v1 import AppTest

at = AppTest.from_file("ginti.py").run()
for _ in range(3):
    at.button[0].click().run()
    at.button[1].click().run()
print("3-3 baar dabaya ->", [m.value for m in at.markdown])
```

**Multi-page.** Har page alag file, `app.py` sirf darwaza:

```ml file=hisse/bikri.py
import plotly.express as px
import streamlit as st
from martkit import pahunchi

st.header("Bikri")
t = st.cache_data(pahunchi)()
t = t[t["tareekh"].between("2026-01-01", "2026-11-30")]
g = (t.assign(mahina=t["tareekh"].dt.strftime("%Y-%m"))
     .groupby(["mahina", "category"], as_index=False)["rakam"].sum())
g["kya"] = g["category"].where(g["category"] == "Tyohaar", "baaki")
g = g.groupby(["mahina", "kya"], as_index=False)["rakam"].sum()
fig = px.bar(g, x="mahina", y="rakam", color="kya", height=380,
             color_discrete_map={"Tyohaar": "#D55E00", "baaki": "#9AA3AF"},
             labels={"rakam": "Rs", "mahina": "", "kya": ""})
fig.update_xaxes(type="category")
st.plotly_chart(fig)
```

```ml file=hisse/grahak.py
import streamlit as st
from martkit import order_table

st.header("Top grahak (bina naam)")
n = st.number_input("Kitne", 3, 20, 5)
g = order_table().groupby("grahak_id").agg(order=("order_id", "size"),
                                           kharcha=("rakam", "sum"))
st.dataframe(g.nlargest(n, "kharcha").round(0))
```

```ml file=app.py
import streamlit as st

st.set_page_config(page_title="Riya Mart", layout="wide")
pages = {"Dekho": [
    st.Page("hisse/bikri.py", title="Bikri", default=True),
    st.Page("hisse/grahak.py", title="Grahak")]}
st.navigation(pages).run()
```

```dash 900
shot Bikri wala page, baayein menu
click =Grahak
wait 1500
shot Grahak wala page
```

### Line by line
- `st.stop()` khaali data par ruk jaata hai. Na ho to neeche `/ order` mein zero se bhaag ka laal error user ko dikhta.
- Bikri card mein lakh likha, poora number nahi. Chhoti screen par card `Rs 1,034...` kaat deta hai, aur kata hua number galat number hai. Apna app patli screen par zaroor kholo.
- Pune chunte hi poori script dobara chali, par `data()` cache se aaya.
- Teesra test sabse keemti hai: har sheher ke order ka jod "Sab" ke barabar. Dashboard ka filter chupchaap kuch chhod raha ho to yahin pakda jaata hai.
- `ginti.py`: bina yaad wala 3 click ke baad bhi 0 dikhata hai. Har rerun mein `n = 0` phir se chalta hai, aur doosra button dabate hi pehle wala click bhool gaya. `session_state` wala 3 par hai.
- Grahak page par naam nahi, sirf `grahak_id`. Dashboard ka link ghoomta hai.

**Deploy ke raaste:**

| Kahan | Kab | Dhyan |
|---|---|---|
| Streamlit Community Cloud | portfolio, nakli data | GitHub repo se judta hai. Public repo = public app. Docs ke hisaab se ek samay mein ek hi private app |
| Company ka server / Docker | asli company data | login aur HTTPS aage lagao |
| Snowflake ke andar Streamlit | data wahin ho | data bahar nahi jaata |

Password `st.secrets` mein, kabhi code ya GitHub par nahi.

### Galti mat karna
- Bade data ko bina cache padhna: har click par 10 second.
- `cache_data` wale function ke andar user ka apna data le aana bina use argument banaye. Cache **sab users mein saanjhi** hai: ek ka jawab doosre ko dikh sakta hai. User ya role ko argument mein do.
- Lakhon row `st.dataframe` mein bhejna. Pehle groupby ya SQL mein ginti.
- Filter ko hi suraksha samajhna. "Pune chuna hua hai" se Delhi chhupta nahi.

**Kab Streamlit, kab Power BI?** Streamlit: Python ka model, khaas hisaab, chhoti team, git mein code. Power BI: 200 log, Excel wale user, rights, email subscription, bina code ke badlaav.

**Interview mein:** Streamlit app ka chalta hua link resume mein ho to interviewer use khol kar todne ki koshish karega. Khaali filter aur ulti date zaroor test karo.

### Yaad rakho
Har click = poori script dobara. Cache data ke liye, session_state yaad ke liye, AppTest bharose ke liye.

### Practice
Q30.1 In mein `cache_data`, `cache_resource` ya `session_state`: (a) CSV padhna, (b) database connection, (c) user ne kitne sawaal sahi kiye, (d) 5 minute purana bhaav.
Q30.2 Dikhao ki cache kaam kar rahi hai: selectbox 4 baar badlo aur gino ki bhaari function kitni baar chala.
Q30.3 `st.form` banao: do number, ek button. "Kam se kam" zyada ho to error dikhao. AppTest se jaancho.
Q30.4 Ek analyst ne `if st.button("Load"): df = padho()` likha, aur filter badalte hi table gayab. Kyun?
Q30.5 Dashboard asli grahak data ke saath public ho gaya. Pehle 3 kadam?

## 31. Power BI 1: data laana aur taara banana

### Kahani
Mohalle ki shaadi mein ek bada register hai: kaun aaya, kab, kitna shagun. Har line mein poora pata likhna pagalpan hota. Isliye alag chhoti diary: mehmaan ka naam-pata, rishte ki list, tareekh. Register beech mein, diary chaaron taraf. Upar se dekho to **taara**. Power BI ko data aise hi pasand hai.

### Matlab kya hai
**Dhyan:** Power BI Desktop sirf **Windows** par chalta hai, is book ke computer par nahi. Isliye M aur DAX ke code yahan sirf **dikhaye** gaye hain, unka output nahi. Wahi kaam pandas mein chala kar number diye hain, taaki tum apne Power BI se mila sako.

- **Power BI Desktop** = computer par report banane ka software, muft.
- **Power BI Service** = `app.powerbi.com`, jahan report publish, share aur refresh hoti hai.
- **Get data** = Excel, CSV, folder, SQL Server, web, sab yahan se.
- **Power Query** = safai ka hissa. Har click ek kadam banta hai, peeche ki bhasha **M** hai. Excel mein bhi yahi hai.
- **Query folding** = Power Query apne kadam ko SQL bana kar database se hi karwa le. Tez. Isliye filter jaldi lagao.
- **Semantic model** = tables, rishte, measure, sab mila kar (pehle iska naam "dataset" tha).
- **Star schema** = beech mein **fact** (ghatna: order ki line), chaaron taraf **dimension** (kaun, kya, kab). Dimension se filter aur group, fact se jod.
- **Relationship** = dimension ki unique key se fact ki key, **1 se kai (1:\*)**. Filter 1 wali taraf se kai ki taraf behta hai.
- **Date table** = har din ki ek row, bina gap.

| | **Import** | **DirectQuery** | **Direct Lake** |
|---|---|---|---|
| Data | Power BI ke andar copy | database mein hi | Fabric ki lake mein |
| Speed | sabse tez | har click par query | tez |
| Taaza | refresh jitna | turant | lake jitna |
| Kab | zyada tar, yahin se shuru | bahut bada ya bilkul taaza data | company Fabric use karti ho |

### Code
**Power Query (M).** `riyamart.py` ki gandi `orders.csv` ki safai. Sirf dikhaya hua, chalaya nahi:

```text
let
    Source = Csv.Document(File.Contents("C:\\RiyaMart\\orders.csv"),
        [Delimiter = ",", Encoding = 65001]),
    Headers = Table.PromoteHeaders(Source),
    // " Order ID" jaise naam ke kinare ki space hatao
    SaafNaam = Table.TransformColumnNames(Headers, Text.Trim),
    SaafPayment = Table.TransformColumns(SaafNaam,
        {{"Payment", each Text.Upper(Text.Trim(_)), type text}}),
    // do tarah ki tareekh: 2026-10-05 aur 05/10/2026
    Tareekh = Table.TransformColumns(SaafPayment, {{"Tareekh", each
        if Text.Contains(_, "/")
        then Date.FromText(_, [Format = "dd/MM/yyyy", Culture = "en-IN"])
        else Date.FromText(_, [Format = "yyyy-MM-dd", Culture = "en-IN"]),
        type date}}),
    Chhoot = Table.TransformColumns(Tareekh,
        {{"Chhoot", each Number.FromText(Text.Replace(_, "%", "")),
          Int64.Type}}),
    BinaDohraav = Table.Distinct(Chhoot, {"Order ID"})
in
    BinaDohraav
```

Wahi kadam pandas mein, chala kar:

```ml
import pandas as pd
from riyamart import ganda, saaf

o = pd.read_csv(ganda() / "orders.csv")
print("aayi rows:", len(o))
o.columns = o.columns.str.strip()                         # Text.Trim
o["Payment"] = o["Payment"].str.strip().str.upper()       # Text.Upper
t = o["Tareekh"]
o["Tareekh"] = pd.to_datetime(t, format="%d/%m/%Y", errors="coerce").fillna(
    pd.to_datetime(t, format="%Y-%m-%d", errors="coerce"))
o["Chhoot"] = o["Chhoot"].str.replace("%", "").astype(int)
o = o.drop_duplicates("Order ID")                         # Table.Distinct
print("bachi rows:", len(o), "| khaali tareekh:", o["Tareekh"].isna().sum())
print("payment:", sorted(o["Payment"].dropna().unique()))
asli = saaf()["orders"].set_index("order_id")["tareekh"]
print("saari tareekh sahi:",
      (o.set_index("Order ID")["Tareekh"].sort_index() == asli).all())
```

**Star schema.** Wahi 4 table jo Power BI ke Model view mein hongi:

```python lib=tara.py
import pandas as pd
from riyamart import saaf


def tara():
    """Star schema: 1 fact, 3 dimension."""
    d = saaf()
    fact = d["items"].merge(d["orders"], on="order_id", validate="m:1")
    fact = fact.merge(d["saaman"][["saaman_id", "laagat"]], on="saaman_id")
    fact["rakam"] = fact["kitne"] * fact["daam"] * (1 - fact["chhoot"] / 100)
    fact["munafa"] = fact["rakam"] - fact["kitne"] * fact["laagat"]
    din = pd.date_range("2025-01-01", "2026-12-31", name="Date")
    dim_date = din.to_frame(index=False)
    dim_date["Saal"] = din.year
    dim_date["MahinaNo"] = din.month
    dim_date["SaalMahina"] = din.strftime("%Y-%m")
    dim_date["VittVarsh"] = [f"FY{y + (m > 3)}" for y, m in
                             zip(din.year, din.month)]
    return {"Bikri": fact.drop(columns="laagat"),
            "Grahak": d["grahak"].drop(columns="naam"),
            "Saaman": d["saaman"], "Date": dim_date}
```

```ml
from tara import tara

s = tara()
for k, v in s.items():
    print(f"{k:<7}{len(v):>6} rows  {list(v.columns)[:4]} ...")
f = s["Bikri"]
print("\nrishte ki jaanch")
for dim, dk, fk in (("Grahak", "grahak_id", "grahak_id"),
                    ("Saaman", "saaman_id", "saaman_id"),
                    ("Date", "Date", "tareekh")):
    d = s[dim][dk]
    print(f"  {dim:<7} key unique: {d.is_unique}, fact mein anjaan: "
          f"{(~f[fk].isin(d)).sum()}")
x = s["Date"]["Date"]
print("date table bina gap:", (x.diff().dropna().dt.days == 1).all(),
      "|", x.iloc[0].date(), "se", x.iloc[-1].date())
```

```text
            Date (1)
              |
              *
Grahak (1)--* Bikri *--(1) Saaman
```

**Do fact ka jaal.** Orders aur targets ko seedhe jodna:

```ml
import pandas as pd

orders = pd.DataFrame({"grahak_id": [1, 1, 2], "bikri": [100, 200, 300]})
target = pd.DataFrame({"grahak_id": [1, 1, 2], "target": [250, 250, 400]})
galat = orders.merge(target, on="grahak_id")
print("asli bikri:", orders["bikri"].sum(),
      "| do fact jodne ke baad:", galat["bikri"].sum())
dim = pd.DataFrame({"grahak_id": [1, 2]})
b = orders.groupby("grahak_id")["bikri"].sum()
g = target.groupby("grahak_id")["target"].sum()
print(dim.join(b, on="grahak_id").join(g, on="grahak_id")
      .to_string(index=False))
```

### Line by line
- M mein `let` ke andar har line ek kadam, aur har kadam pichhle ka naam leta hai. `in` ke baad jawab. M mein bade-chhote akshar ka farak hota hai: `text.trim` nahi chalega.
- `each ... _` = "har value ke liye". `_` woh value hai.
- `Format` aur `Culture` zaroor do. Bina bataye `05/10/2026` ek computer par 5 October aur doosre par 10 May ban sakta hai. Pandas wali jaanch ki aakhri line yahi pakdti hai: sab tareekh asli se mili.
- 4860 rows aayi, 4800 bachi: 60 dohraav gaye. Power Query mein bhi neeche row ki ginti dekho aur likho.
- Star ki jaanch: har dimension ki key unique, fact mein koi anjaan key nahi. Power BI mein key unique na ho to rishta "many to many" ban jaata hai aur number phool sakte hain. Fact mein anjaan key ho to visual mein **(Blank)** naam ki row dikhti hai.
- Do fact seedhe jode to 600 ki bikri 900 ho gayi. Beech mein dimension rakho aur har fact ko alag gino: 600 wapas (300 + 300).
- `VittVarsh`: bharat ka saal April se March. FY2027 = April 2026 se March 2027. Company "FY27" se kya matlab leti hai, poochna.

**Date table ke niyam** (Microsoft docs): tareekh unique, khaali nahi, pehli se aakhri tak lagataar. Classic time intelligence ke liye "Mark as date table" karo. Auto date/time band rakho bade model mein, woh har date column ke liye chhupi table banata hai.

### Galti mat karna
- Excel jaisi ek chaudi table import karke seedhe chart. Chhote kaam mein chalta hai, par do fact aate hi tootta hai aur model bada hota hai.
- Rishta "Both" direction kar dena, kyunki number aa nahi raha tha. Pehle model theek karo.
- DirectQuery isliye lena ki "live" sunne mein achha hai. Pehle poocho: kya ghante bhar purana data chalega? DirectQuery mein ek query ka jawab 10 lakh row se bada ho to fail ho sakta hai.

**Interview mein:** "Star aur snowflake schema mein farak?" Snowflake mein dimension aage aur table mein toota hota hai (Saaman, phir Category alag). Power BI mein aam taur par star rakho: kam rishte, saaf field list.

### Yaad rakho
Fact beech mein, dimension chaaron taraf. Key unique, date table bina gap, safai Power Query mein.

### Practice
Q31.1 Hospital ke data ke liye fact aur dimension socho: appointment, doctor, patient, department, tareekh, fees.
Q31.2 Excel mein har mahina alag column hai. Power Query ka kaunsa kadam? Wahi pandas mein karo.
Q31.3 Import ya DirectQuery: (a) roz subah 9 baje ki report, 20 lakh row, (b) factory ki machine ka abhi ka temperature.
Q31.4 Tareekh se bharat ka vitt varsh aur quarter nikaalo: 31 March 2026, 1 April 2026, 15 January 2027.
Q31.5 Visual mein "(Blank)" naam ka sheher dikh raha hai, Rs 12,000 ke saath. Matlab? Kaise theek karoge?

## 32. Power BI 2, DAX: sawaal ke hisaab se badalta jawab

### Kahani
Dadi se poocho "kitne laddoo bane?" Rasoi mein poocho to woh aaj ke ginegi. Shaadi ke pandal mein poocho to shaadi ke. Sawaal wahi, **jagah** badli, jawab badla. Us jagah ka naam DAX mein **filter context** hai. Yeh ek cheez samajh aa gayi to DAX ka sabse mushkil hissa nikal gaya.

### Matlab kya hai
- **Calculated column** = har row par ek baar nikla, save hua. "Is order ka size chhota ya bada". Slicer aur group ke liye.
- **Measure** = visual ke har khaane mein **us waqt** nikalta hai. Jod, %, average. Zyada tar kaam measure ka.
- **Filter context** = is khaane par kaunse filter lage hain: row ka sheher, slicer ka saal, page filter.
- **Row context** = "abhi is ek row par hoon". Column aur `SUMX` jaise function mein.
- **CALCULATE** = "yeh hisaab karo, par filter **badal kar**".
- **Variable** (`VAR ... RETURN`) = beech ka jawab naam se rakho. Ek baar nikalta hai, padhna aasaan.
- **Time intelligence** = `SAMEPERIODLASTYEAR`, `TOTALYTD`, `DATEADD`. Date table chahiye.

### Code
Chaar buniyaadi measure. DAX sirf dikhaya hai:

```dax norun
Bikri =
CALCULATE ( SUM ( Bikri[rakam] ), Bikri[haal] = "pahuncha" )

Order =
CALCULATE (
    DISTINCTCOUNT ( Bikri[order_id] ),
    Bikri[haal] = "pahuncha"
)

AOV = DIVIDE ( [Bikri], [Order] )

Hissa % =
DIVIDE ( [Bikri], CALCULATE ( [Bikri], REMOVEFILTERS ( Grahak[shehar] ) ) )
```

Table visual: row mein `Grahak[shehar]`, slicer mein 2026. **Wahi number pandas mein**, apne Power BI se milao:

```python lib=naap.py
import pandas as pd
from tara import tara

S = tara()
F = S["Bikri"].merge(S["Saaman"][["saaman_id", "category", "saaman"]],
                     on="saaman_id").merge(S["Grahak"], on="grahak_id")
F = F.merge(S["Date"], left_on="tareekh", right_on="Date")


def bikri(f):
    return f.loc[f["haal"] == "pahuncha", "rakam"].sum()


def order(f):
    return f.loc[f["haal"] == "pahuncha", "order_id"].nunique()


def bhaag(a, b):
    """DAX ka DIVIDE: zero se bhaag par khaali."""
    return a / b if b else float("nan")
```

```ml
from naap import F, bhaag, bikri, order

x = F[F["Saal"] == 2026]                          # slicer: Saal = 2026
print(f"{'shehar':<9}{'Bikri':>9}{'Order':>7}{'AOV':>6}{'Hissa':>7}")
for s, f in x.groupby("shehar"):                  # visual ki har row
    print(f"{s:<9}{bikri(f):>9,.0f}{order(f):>7}"
          f"{bhaag(bikri(f), order(f)):>6.0f}"
          f"{bhaag(bikri(f), bikri(x)):>7.1%}")
print(f"{'Total':<9}{bikri(x):>9,.0f}{order(x):>7}"
      f"{bhaag(bikri(x), order(x)):>6.0f}{1:>7.1%}")
```

**Time intelligence:**

```dax norun
Bikri LY = CALCULATE ( [Bikri], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )

YoY % =
VAR Pehle = [Bikri LY]
RETURN
    DIVIDE ( [Bikri] - Pehle, Pehle )

Bikri YTD = TOTALYTD ( [Bikri], 'Date'[Date] )

Bikri FYTD = TOTALYTD ( [Bikri], 'Date'[Date], "3/31" )

Aakhri 28 din =
CALCULATE (
    [Bikri],
    DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -28, DAY )
)
```

```ml
import pandas as pd
from naap import F, bhaag, bikri

rows = []
for m in pd.period_range("2026-07", "2026-11", freq="M"):
    def khidki(a, b):
        return bikri(F[F["Date"].between(a, b)])
    ab = khidki(m.start_time, m.end_time)
    p = m - 12
    ly = khidki(p.start_time, p.end_time)
    ytd = khidki("2026-01-01", m.end_time)
    fy = khidki("2026-04-01", m.end_time)
    rows.append((str(m), ab, ly, bhaag(ab - ly, ly), ytd, fy))
print(pd.DataFrame(rows, columns=["mahina", "Bikri", "Bikri LY", "YoY",
                                  "YTD", "FYTD"])
      .to_string(index=False, float_format=lambda v:
                 f"{v:,.0f}" if abs(v) > 50 else f"{v:.0%}"))
```

**CALCULATE filter ko badalta hai**, jodta nahi. Yeh interview ka pakka sawaal hai:

```dax norun
Anaaj Bikri = CALCULATE ( [Bikri], Saaman[category] = "Anaaj" )

Anaaj Bikri 2 =
CALCULATE ( [Bikri], KEEPFILTERS ( Saaman[category] = "Anaaj" ) )
```

```ml
from naap import F, bikri

oct_ = F[F["SaalMahina"] == "2026-10"]
anaaj = bikri(F[(F["SaalMahina"] == "2026-10")
                & (F["category"] == "Anaaj")])
print("row = Tyohaar, measure = Bikri         :",
      f"{bikri(oct_[oct_['category'] == 'Tyohaar']):,.0f}")
print("row = Tyohaar, Anaaj Bikri (CALCULATE) :", f"{anaaj:,.0f}")
dono = (oct_["category"] == "Tyohaar") & (oct_["category"] == "Anaaj")
print("row = Tyohaar, KEEPFILTERS wala        :",
      f"{bikri(oct_[dono]):,.0f} (Power BI mein khaali dikhega)")
```

**Row-level security (RLS)**: kaun kaunsi row dekhe. Role mein ek DAX filter:

```dax norun
-- static role, Grahak table par
[shehar] = "Pune"

-- dynamic role, alag table Pahunch(email, shehar) par
[email] = USERPRINCIPALNAME ()
```

```ml
from naap import F, bikri

kaun = {"pune.manager@riyamart.example": ["Pune"],
        "north@riyamart.example": ["Delhi", "Jaipur"]}

def jaisa(email):
    return F[F["shehar"].isin(kaun.get(email, []))]

sab = bikri(F)
for e in [*kaun, "ajnabi@riyamart.example"]:
    print(f"{e:<32} Rs {bikri(jaisa(e)):>9,.0f}  "
          f"({bikri(jaisa(e)) / sab:.0%})")
```

### Line by line
- `[Bikri]` har row mein alag jawab deta hai, kyunki har row ka filter context alag hai. Pandas mein humne wahi `for shehar, f in groupby` se kiya: `f` = filter context.
- Total row dekho: AOV 563 hai. Yeh upar ke 5 AOV ka jod ya average **nahi**. Measure total par dobara nikalta hai: kul bikri / kul order. Order ka total yahan jod jaisa hai (3182), par alag **grahak** ginte to aksar jod se kam aata.
- `Hissa %` mein `REMOVEFILTERS` sirf sheher ka filter hataata hai, saal ka nahi. Isliye 2026 ke total se bhaag hua.
- `DIVIDE` zero se bhaag par khaali deta hai, error nahi.
- `"3/31"` vitt varsh ka aakhri din hai. Docs kehte hain ise month/day mein likho. FYTD July: 6.82 lakh (April se), YTD: 10.55 lakh (January se). Report mein dono ka naam saaf likho.
- YoY 317% se 40% tak aaya. Growth hai, par dheemi ho rahi hai.
- `Anaaj Bikri` ko Tyohaar wali row mein rakha to bhi 37,510 aaya, kyunki CALCULATE ne category ka filter **badal** diya. `KEEPFILTERS` dono filter rakhta hai: Tyohaar **aur** Anaaj, yaani kuch nahi.
- RLS: anjaan email ko 0 mila, galti se "sab" nahi. Apni jaanch mein yeh zaroor dekho. Docs ke hisaab se RLS sirf workspace ke **Viewer** par lagta hai, Admin, Member, Contributor par nahi. Aur dynamic role mein `Pahunch` ka filter `Grahak` tak pahunchne ke liye rishta sahi banana padta hai.

**Publish, refresh, licence, Copilot** (Microsoft docs, December 2026 mein dekha):

| Baat | Kya |
|---|---|
| Publish | Desktop se workspace mein. Log **app** ya share se dekhte hain |
| Refresh | Pro (shared capacity): din mein 8 baar. PPU ya capacity: 48 tak |
| Gateway | data office ke computer/server par ho to beech ka pul |
| So jaana | 2 mahine koi report na dekhe to scheduled refresh ruk jaata hai |
| Free licence | apne liye banao. Share karne ke liye Pro |
| Pro | banao aur doosre Pro walon se share karo |
| Capacity (F64 ya upar, ya Premium P) | free user bhi dekh sakte hain |
| Copilot | paid Fabric capacity (F2 ya upar) ya Premium P1+. Sirf Pro/PPU licence kaafi nahi |

Copilot DAX likhne aur page banane mein madad karta hai, par docs khud kehte hain ki model taiyaar na ho to jawab galat ya aam sa aa sakta hai. Report ke andar wala Copilot chal raha hai; alag full-screen wala (standalone) band kiya ja raha hai. Time intelligence ka ek naya **calendar** wala tareeka bhi aaya hai (abhi preview mein), jisme hafte ke hisaab aasaan hain.

### Galti mat karna
- % ko calculated column banana aur phir average lena (Q32.2). Ratio hamesha measure.
- `FILTER ( Bikri, ... )` poori fact table par, jab ek column ki shart kaafi hai. Dheema.
- Measure bina naam-definition ke 80 bana dena. Description bharo, folder mein rakho.
- RLS ko chhupaya hua page samajhna. Page chhupana suraksha nahi hai.

**Interview mein:** measure vs column, CALCULATE kya karta hai, total row kyun jod nahi hota, SUM vs SUMX. `SUMX ( Bikri, Bikri[kitne] * Bikri[daam] )` har row par guna karke jodta hai. `SUM` sirf ek column leta hai.

### Yaad rakho
Measure = sawaal, filter context = jagah. CALCULATE jagah badalta hai. Ratio kabhi column mein nahi.

### Practice
Q32.1 Measure ya column: (a) margin %, (b) "bada/chhota order" ka slicer, (c) pichhle mahine ki bikri, (d) grahak ki umar ka dabba.
Q32.2 2026 ka margin % do tarah nikaalo: jod/jod, aur har line ke % ka average. Kitna farak? Kaunsa sahi?
Q32.3 DAX measure `Tyohaar %` likho (kul bikri ka hissa), aur pandas se August-November 2026 ka jawab nikaalo.
Q32.4 `Order` ko `COUNTROWS(Bikri)` se banaya to number bahut bada aaya. Kyun?
Q32.5 Pune manager ko Delhi ka data dikh raha hai, RLS lagi hui hai. Teen wajah socho.

## 33. Tableau, Looker Studio aur Metabase: auzaar alag, dimaag wahi

### Kahani
Papa ne teen gaadi chalayi hain: scooter, auto, jeep. Horn aur brake alag jagah hain, par sadak ke niyam wahi. Jise ek chalani aa gayi, use doosri seekhne mein do din lagte hain. BI tool bhi aise hi hain: Power BI seekha to Tableau mein sirf button dhoondhne hain.

### Matlab kya hai
Naam ki ek baat pehle: **Looker Studio** ka naam April 2026 mein Google ne wapas **Data Studio** kar diya. Job post mein teeno naam milenge: Data Studio, Looker Studio, aur **Looker** (yeh alag, bada enterprise tool hai).

| | Power BI | Tableau | Data Studio (Looker Studio) | Metabase |
|---|---|---|---|---|
| Taakat | Excel/Microsoft duniya, DAX model | khoobsurat, khojne mein tez | Google Ads/Sheets/BigQuery, link se share | SQL team, khud ke server par |
| Hisaab ki bhasha | DAX, M | calculated field, LOD, table calc | calculated field | SQL aur click wale sawaal |
| Computer | Desktop sirf Windows | Windows, Mac | browser | browser/server |
| Seekhne ke liye | Desktop muft | Desktop Public Edition muft | muft | open source muft |

**Licence, seedhi bhasha mein:**

- **Tableau**: **Creator** (data jodo, naya banao), **Explorer** (publish hue data se banao, badlo), **Viewer** (dekho, filter chalao). Muft Public Edition se file apne computer par bhi save hoti hai. Tableau Public par daali cheez sabko dikhti hai: company data kabhi nahi.
- **Data Studio**: muft. Team aur admin ki suvidha ke liye Data Studio Pro.
- **Metabase**: open source version AGPL licence par, apne server par muft. Extra suvidha paid. Apne product mein jod kar bechna ho to licence vakeel ko dikhao.

Daam badalte rehte hain, isliye yahan nahi likhe. Kharidne ke din official page dekho.

**Tableau ke shabd:**

- **Dimension** (neela aksar) = kis se baantein. **Measure** = kya ginein.
- **Calculated field** = apna formula. `SUM([Munafa]) / SUM([Rakam])`.
- **LOD** (Level of Detail) = chart ka star chhod kar **apne star** par hisaab: **FIXED** (sirf bataye star), **INCLUDE** (chart ka star + aur bareek), **EXCLUDE** (chart ke star se ek hatao).
- **Table calculation** = chart mein dikh rahi table par hisaab: running total, % of total.

**Semantic layer** = metric ki definition **ek jagah**, har tool wahin se le. Warna Power BI mein bikri 111, Tableau mein 121, aur meeting mein ladai. Power BI ka semantic model, Looker ki LookML, dbt ka semantic layer, Metabase ke metrics, sab isi soch ke hain.

### Code
Tableau ka code yahan nahi chalta, sirf dikhaya hai:

```text
// har grahak ka kul kharcha, chart kuch bhi ho
{ FIXED [Grahak Id] : SUM([Rakam]) }

// sheher ka chart, par pehle grahak ke star par jodo, phir average
AVG( { INCLUDE [Grahak Id] : SUM([Rakam]) } )

// category x mahina ke chart mein sirf mahine ka total
{ EXCLUDE [Category] : SUM([Rakam]) }

// naya grahak: uski pehli tareekh wala mahina
{ FIXED [Grahak Id] : MIN([Tareekh]) }
```

Wahi soch pandas mein. FIXED = `transform`, INCLUDE = do baar groupby:

```ml
from martkit import order_table

o = order_table()
o = o[o["tareekh"].dt.year == 2026]
g = o.groupby("grahak_id").agg(kul=("rakam", "sum"),
                               pehla=("tareekh", "min"))
o["grahak_kul"] = o.groupby("grahak_id")["rakam"].transform("sum")  # FIXED
print("har grahak ka average kharcha:", round(g["kul"].mean()))
print("GALAT, order row par average  :", round(o["grahak_kul"].mean()))
s = (o.groupby(["shehar", "grahak_id"])["rakam"].sum()              # INCLUDE
     .groupby("shehar").mean().round(0).astype(int))
print("\nshehar mein per grahak kharcha:")
print(s.to_string())
```

**Chhota semantic layer** khud banao. Ek file, ek definition:

```yaml file=metrics.yml
version: "1.2"
metrics:
  bikri:
    matlab: pahunche hue order ki rakam, chhoot ke baad
    malik: finance
    sql: SUM(kitne * daam * (1 - chhoot / 100.0))
  aov:
    matlab: bikri bhaag alag order
    malik: growth
    sql: SUM(kitne * daam * (1 - chhoot / 100.0)) / COUNT(DISTINCT order_id)
```

```ml
import re
from pathlib import Path
import duckdb
from riyamart import saaf

d = saaf()
con = duckdb.connect()
for k, v in d.items():
    con.register(k, v)
text = Path("metrics.yml").read_text()
metric = dict(re.findall(r"^  (\w+):\n(?:.*\n)*?    sql: (.+)$", text, re.M))
frm = ("orders JOIN items USING (order_id) JOIN grahak USING (grahak_id)")

def poocho(naam, group):
    return con.sql(f"SELECT {group}, {metric[naam]} AS {naam} FROM {frm} "
                   f"WHERE haal = 'pahuncha' GROUP BY 1 ORDER BY 2 DESC").df()

print("metric:", list(metric))
print(poocho("aov", "shehar").round(0).to_string(index=False))
print(poocho("bikri", "payment").round(0).to_string(index=False))
```

### Line by line
- LOD ka asli kaam: do star ka sawaal. "Average grahak kitna kharch karta hai" mein pehle grahak ke star par jod, phir average. 3490 sahi hai.
- 7167 kyun aaya? `transform` ne grahak ka total uske **har order** par chipka diya. 60 order wala grahak 60 baar gina gaya. Tableau mein FIXED field ka seedha AVG lene par yahi galti hoti hai, jab data order ke star par ho.
- Tableau mein filter ka kram: FIXED **dimension filter se pehle** nikalta hai. Isliye filter lagane par bhi FIXED ka number nahi hilta. Hilaana ho to filter ko **context filter** banao. INCLUDE aur EXCLUDE filter ke baad nikalte hain.
- `poocho("aov", "shehar")` aur `poocho("bikri", "payment")`: definition ek jagah se aayi, group koi bhi. Yahi semantic layer hai, chhote roop mein. Asli kaam mein group ka naam user se seedha SQL mein mat daalo, ek pakki list se milao.
- Dono metric mein filter `haal = 'pahuncha'` ek hi jagah laga. Koi bhoolega nahi.

**Kaise chunein?** (1) company ke paas pehle se kya hai, (2) data kahan hai, (3) kaun dekhega, kitne log, (4) kaun sambhalega, (5) daam. "Sabse sundar" list mein nahi hai.

### Galti mat karna
- Tool ki ladai. Interview mein "Tableau bekaar hai" bolna khud ka nuksaan. Bolo: "Power BI mein kaam kiya hai, soch same hai, Tableau mein yeh dashboard bana kar dekha."
- Ek hi metric teen tool mein teen baar likhna.
- Public Edition par office ka data.

**Interview mein:** "FIXED LOD kab?" Ek line: "jab hisaab ka star chart ke star se alag ho, jaise sheher ke chart mein per-grahak average."

### Yaad rakho
Tool badalta hai, star, filter aur definition ki soch nahi. Metric ek jagah likho.

### Practice
Q33.1 Har mahine ki bikri ko naye aur purane grahak mein baanto (Tableau mein FIXED MIN tareekh). Pandas mein August-November 2026.
Q33.2 EXCLUDE se kaunsa sawaal hal hota hai? Pandas mein uske barabar kya likhoge (shabdon mein)?
Q33.3 Chhoti NGO, 5 log, data Google Sheets mein, paise nahi. Kaunsa tool aur kyun?
Q33.4 Tableau mein sheher ka filter lagaya, par "kul company ka %" nahi badla. Bug hai ya sahi?
Q33.5 `metrics.yml` mein `margin` metric jodna hai. Definition, maalik aur SQL likho. Kaunsa table aur jodna padega?

## Revision Test 7

R7.1 Dashboard banane se pehle ke 4 sawaal.
R7.2 Streamlit mein button dabane par upar ka variable zero kyun ho gaya?
R7.3 Star schema mein yeh kahan jaayenge: `kitne`, `category`, `chhoot`, `kab_juda`, `SaalMahina`?
R7.4 Table visual ka total row 5 row ke AOV ka jod kyun nahi hai?
R7.5 DAX likho: Delhi ki bikri, chahe row mein koi bhi sheher ho.
R7.6 FIXED, INCLUDE, EXCLUDE ek-ek line mein.
R7.7 Import se DirectQuery par kab jaoge? Do nuksaan batao.
R7.8 Dashboard ka number galat nikla, 40 log dekh chuke. Agle 1 ghante mein kya karoge?

## Project 7: Subah ka dashboard

**Goal:** Riya Mart ki manager roz subah 9 baje 30 second deti hai. Streamlit mein ek page banao: kya sab theek hai, aur nahi to farak kahan se aaya? Maan lo aaj 28 November 2026 hai.

**Kaise dikhega:**

```text
Subah ka dashboard            Data 28 Nov 2026 tak
[7 | 28 | 90 din]   [shehar]
! Dhyan do: bikri ...% pichhle 28 din ke mukable
Bikri      Order      AOV      Margin
...        ...        ...      ...
Farak kahan se aaya  (category ka badlaav, chhota se bada)
```

**Niyam:**

- Hisaab `hisaab.py` mein, dikhana `app.py` mein. Hisaab wali file bina Streamlit ke test ho.
- Pichhli khidki theek utni hi lambi ho.
- Data ki tareekh aur bikri ki definition page par likhi ho.
- 15% se zyada girawat par laal patti. Had ek jagah likhi ho.
- Kam se kam 4 test: khidki, khaali data, alarm ki had, aur card ka number.

**Steps:**

1. Kaagaz par wireframe. Manager ke 3 sawaal likho.
2. `hisaab.py`: data, ginti, do khidki, alarm.
3. Test likho, phir `app.py`.
4. Browser mein kholo, khaali filter aur ek hi sheher aazmao.
5. Kisi ko 30 second do, poocho: "theek hai ya nahi?"
6. README mein screenshot aur definition.

**Extra challenge:** Tyohaar ka jhatka alarm ko bekaar bana deta hai. Ek toggle jodo: "pichhle saal ke same dino se tolo". Pichhle saal ka data kam ho to kya dikhaoge?
