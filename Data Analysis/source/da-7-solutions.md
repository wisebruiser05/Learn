### Q29.1
Haaziri % (aaye bachche / naam likhe bachche, aaj); fees baaki (Rs, due date nikal chuki); average parinaam (pichhli pariksha, 100 mein); teacher ki khaali class (aaj bina teacher ke period). Har ek ke saath pichhla hafta ya pichhli pariksha.
### Q29.2
Log dekho kaunse filter chalte hain (usage), baaki "aur filter" mein chhupao. Jo hamesha saath badalte hain unhe jodo. Alag audience ke liye alag page. Sahi default do.
### Q29.3
```ml
import numpy as np

def rang(badlaav, bada_achha=True, had=.05):
    """+/- 5% ke andar shor maano."""
    if badlaav is None or np.isnan(badlaav):
        return "sleti (pehle ka data nahi)"
    if abs(badlaav) < had:
        return "sleti (lagbhag same)"
    return "neela" if (badlaav > 0) == bada_achha else "narangi"

print("bikri -50%   :", rang(-.5))
print("cancel% +20% :", rang(.2, bada_achha=False))
print("order +2%    :", rang(.02))
print("naya sheher  :", rang(float("nan")))
```
5% ki had shor rokne ke liye hai. Apne data mein dekho ki aam hafte mein number kitna hilta hai, wahi had rakho.
### Q29.4
Poocho: "subah kholte hi pehla sawaal kya hota hai? Pichhle mahine is data se kaunsa faisla liya?" Phir do: pehle page par top 5 jawab, baaki drill-down page. Dono dikhao, 1 hafta chalne do, phir usage dekho.
### Q29.5
Definition (cancel/wapas shaamil? chhoot pehle ya baad? GST?), tareekh (order ki ya delivery ki, UTC ya IST), data kab tak ka, filter. Yahan pata: agar cancel aur wapas bhi gin lo to November 1.21 lakh hi aata hai. Yaani finance ki file mein `haal` ka filter nahi laga.
### Q30.1
(a) `cache_data`. (b) `cache_resource`. (c) `session_state`. (d) `cache_data(ttl=300)`.
### Q30.2
```ml
from pathlib import Path
from streamlit.testing.v1 import AppTest

Path("app.py").write_text('''
import streamlit as st

@st.cache_data
def bhaari(shehar):
    st.session_state["chala"] = st.session_state.get("chala", 0) + 1
    return len(shehar)

s = st.selectbox("Shehar", ["Pune", "Delhi"])
st.write(bhaari(s))
''')
at = AppTest.from_file("app.py").run()
for s in ("Delhi", "Pune", "Delhi", "Pune"):
    at.selectbox[0].select(s).run()
print("5 baar page chala, function chala:", at.session_state["chala"])
```
Page 5 baar chala (pehli baar + 4 badlaav), par alag sheher do hi the, to function 2 baar. (Yahan ginti ke liye cache ke andar `session_state` chhua hai; asli code mein cached function sirf jawab lautaye.)
### Q30.3
```ml
from pathlib import Path
from streamlit.testing.v1 import AppTest

Path("app.py").write_text('''
import streamlit as st

with st.form("khoj"):
    a = st.number_input("Kam se kam Rs", 0, 5000, 0, step=100)
    b = st.number_input("Zyada se zyada Rs", 0, 5000, 5000, step=100)
    ok = st.form_submit_button("Dikhao")
if ok and a > b:
    st.error("Kam wala number zyada se bada hai.")
elif ok:
    st.success(f"Rs {a} se Rs {b}")
''')
at = AppTest.from_file("app.py").run()
at.number_input[0].set_value(900)
at.number_input[1].set_value(300)
at.button[0].click().run()
print("error  :", [e.value for e in at.error])
at.number_input[1].set_value(1200)
at.button[0].click().run()
print("success:", [e.value for e in at.success])
```
Form ke bina har number badalte hi script chalti. Form mein sirf button par.
### Q30.4
Button sirf **us ek** rerun mein True hota hai. Filter badla to naya rerun, button False, `df` bana hi nahi. Ilaaj: `padho()` ko cache karo aur bina button chalao, ya `session_state` mein rakho.
### Q30.5
(1) App band karo ya private karo, turant. (2) Apne manager aur suraksha/privacy wale ko batao, chhupao mat. Kaunsa data, kab se, kisne dekha. (3) Secrets badlo, repo ki history dekho. Kanoon ke hisaab se logon ko batana pad sakta hai (Chapter 38), yeh faisla company karegi.
### Q31.1
Fact: appointment (ek row = ek appointment; fees, minute, `doctor_id`, `patient_id`, tareekh). Dimension: Doctor (department uske andar), Patient, Date. Department ko doctor ke andar rakho: star saaf rehta hai.
### Q31.2
"Unpivot Other Columns" (`Table.UnpivotOtherColumns`): sheher chuno, baaki sab unpivot. Naya mahina apne aap aa jaata hai. Pandas mein `melt`:
```ml
import pandas as pd

chauda = pd.DataFrame({"shehar": ["Pune", "Delhi"], "2026-10": [61, 39],
                       "2026-11": [24, 19]})
print(chauda.melt(id_vars="shehar", var_name="mahina", value_name="bikri")
      .to_string(index=False))
```
### Q31.3
(a) Import, subah 8 baje refresh. 20 lakh row Import ke liye aam baat hai. (b) DirectQuery ya real-time wala tareeka.
### Q31.4
```ml
import pandas as pd

d = pd.Series(pd.to_datetime(["2026-03-31", "2026-04-01", "2027-01-15"]))
vitt = d.dt.year + (d.dt.month > 3)
q = (d.dt.month - 4) % 12 // 3 + 1
print([f"FY{y} Q{k}" for y, k in zip(vitt, q)])
```
### Q31.5
Fact mein aisa `grahak_id` hai jo Grahak table mein nahi (ya Grahak mein sheher khaali hai). Fact ki key ko dimension se milao (chapter wali "anjaan" jaanch), file dobara laao, ya dimension mein "Pata nahi" ki row jodo. Filter lagakar chhupana ilaaj nahi: Rs 12,000 phir bhi asli hai.
### Q32.1
(a) Measure. (b) Column, slicer mein column hi lagta hai. (c) Measure. (d) Column.
### Q32.2
```ml
from naap import F

f = F[(F["haal"] == "pahuncha") & (F["Saal"] == 2026)]
g = f.groupby("category")[["munafa", "rakam"]].sum()
sahi = g["munafa"].sum() / g["rakam"].sum()
line = (f["munafa"] / f["rakam"]).mean()
print(f"measure (jod/jod): {sahi:.1%}")
print(f"column ka average: {line:.1%}")
```
19.2% sahi. Doosra Rs 20 ke chips aur Rs 1200 ke chawal ko barabar vote deta hai.
### Q32.3
```dax norun
Tyohaar % =
DIVIDE (
    CALCULATE ( [Bikri], Saaman[category] = "Tyohaar" ),
    [Bikri]
)
```
```ml
from naap import F, bikri

for m, f in F[F["Date"].between("2026-08-01", "2026-11-30")].groupby(
        "SaalMahina"):
    a, t = bikri(f[f["category"] == "Tyohaar"]), bikri(f)
    print(m, f"Tyohaar % = {a / t:.0%}")
```
### Q32.4
`Bikri` table mein ek row = order ki ek **line**, order nahi. 4 cheez wala order 4 baar gina gaya. Aur cancel wale bhi. `DISTINCTCOUNT(order_id)` aur `haal` ka filter.
### Q32.5
(1) Manager workspace mein Member/Contributor hai: RLS sirf Viewer par lagta hai. (2) Woh do role mein hai, aur role **judte** hain. (3) Rishta toota hai, filter fact tak nahi pahunchta. Service mein "Test as role" se dekho.
### Q33.1
```ml
from martkit import order_table

o = order_table()
o["pehla"] = o.groupby("grahak_id")["tareekh"].transform("min")
o["naya"] = o["pehla"].dt.to_period("M") == o["tareekh"].dt.to_period("M")
x = o[o["tareekh"].between("2026-08-01", "2026-11-30")]
g = x.groupby([x["tareekh"].dt.strftime("%Y-%m"), "naya"])["rakam"].sum()
print(g.unstack().rename(columns={False: "purane", True: "naye"})
      .round(0).astype(int).to_string())
```
Naye grahak ki bikri August ke 12 hazaar se November mein 2 hazaar. Naye log aana lagbhag band. Yeh Chapter 35 ka sabse bada suraag hai.
### Q33.2
"Is category ka hissa mahine ke total mein kitna?" Chart mahina x category ka hai, par total sirf mahine ka chahiye. Pandas: sirf mahine par groupby, `transform` se jod wapas har row par.
### Q33.3
Data Studio: Sheets se seedha judta hai, muft, link se share. Grahak/daan-daata ke naam ho to link "sabke liye khula" mat rakho.
### Q33.4
Agar total FIXED se bana hai to sahi: FIXED dimension filter se pehle nikalta hai. "Company ka total" hi chahiye tha to theek. "Filter ke andar ka total" chahiye to filter ko context banao ya INCLUDE/table calc lo.
### Q33.5
`margin`: (bikri - laagat) / bikri, pahunche order par. Maalik: finance. `laagat` column `saaman` table mein hai, to `JOIN saaman USING (saaman_id)`. Dhyan: `daam` ab `items` aur `saaman` dono mein hai, to SQL mein `items.daam` likhna padega, warna "ambiguous" error.
### R7.1
Kaun dekhega, dekh kar kya karega, top 3-5 sawaal, har number ki definition aur maalik.
### R7.2
Har click par poori script dobara chalti hai. Yaad `session_state` mein rakho.
### R7.3
`kitne`, `chhoot`: fact. `category`: Saaman. `kab_juda`: Grahak. `SaalMahina`: Date.
### R7.4
Measure har khaane mein apne filter context par dobara nikalta hai. Total par sab sheher ek saath: kul bikri / kul order.
### R7.5
```dax norun
Delhi Bikri = CALCULATE ( [Bikri], Grahak[shehar] = "Delhi" )
```
### R7.6
FIXED: sirf bataye star par. INCLUDE: chart ke star ke saath aur bareek. EXCLUDE: chart ke star se ek hata kar.
### R7.7
Data itna bada ki import na ho, ya bilkul taaza chahiye. Nuksaan: har click database par bojh aur dheema; kuch hisaab par rok; ek query mein 10 lakh row ki had.
### R7.8
Page par upar patti: "is number mein galti hai, theek kar rahe hain". Kitna aur kab se galat, nikaalo. Jinhone dekha unhe sahi number aur asar bhejo. Theek karo, test jodo jo isse agli baar pakde. Phir chhota postmortem.
### P7
Hisaab alag file mein:

```ml file=hisaab.py
import pandas as pd
from martkit import pahunchi


def aaj_ka_data(aaj="2026-11-28"):
    """Nakli 'aaj' tak ka data. Asli kaam mein yahan SQL hoga."""
    t = pahunchi()
    return t[t["tareekh"] <= pd.Timestamp(aaj)]


def ginti(t):
    n = t["order_id"].nunique()
    r = t["rakam"].sum()
    return {"bikri": r, "order": n, "aov": r / n if n else 0.0,
            "margin": t["munafa"].sum() / r if r else 0.0}


def do_khidki(t, din):
    """Aakhri `din` din, aur usse pehle ke utne hi."""
    ant = t["tareekh"].max()
    k = pd.Timedelta(days=din)
    return t[t["tareekh"] > ant - k], t[t["tareekh"].between(
        ant - 2 * k, ant - k, inclusive="right")]


def alarm(ab, pehle, had=-.15):
    return [f"{k} {ab[k] / pehle[k] - 1:+.0%}" for k in ("bikri", "order")
            if pehle[k] and ab[k] / pehle[k] - 1 < had]
```

```ml file=app.py
import plotly.express as px
import streamlit as st
from hisaab import aaj_ka_data, alarm, do_khidki, ginti

st.set_page_config(page_title="Subah ka dashboard", layout="wide")
t = st.cache_data(ttl=3600)(aaj_ka_data)()
st.title("Subah ka dashboard")
st.caption(f"Data {t['tareekh'].max():%d %b %Y} tak. Bikri = pahuncha hua "
           "order, chhoot ke baad.")

a, b = st.columns(2)
din = a.segmented_control("Khidki (din)", [7, 28, 90], default=28) or 28
shehar = b.multiselect("Shehar (khaali = sab)", sorted(t["shehar"].unique()))
if shehar:
    t = t[t["shehar"].isin(shehar)]
ab_t, pehle_t = do_khidki(t, din)
ab, pehle = ginti(ab_t), ginti(pehle_t)

if m := alarm(ab, pehle):
    st.error(f"Dhyan do: {', '.join(m)} (pichhle {din} din ke mukable)")

for col, (k, naam, f) in zip(st.columns(4), [
        ("bikri", "Bikri", "Rs {:,.0f}"), ("order", "Order", "{:,}"),
        ("aov", "AOV", "Rs {:,.0f}"), ("margin", "Margin", "{:.1%}")]):
    if k == "margin":              # % ka farak point mein
        badla = f"{100 * (ab[k] - pehle[k]):+.1f} point"
    else:
        badla = f"{ab[k] / pehle[k] - 1:+.0%}" if pehle[k] else None
    col.metric(naam, f.format(ab[k]), badla)

g = ab_t.groupby("category")["rakam"].sum() - pehle_t.groupby(
    "category")["rakam"].sum()
g = g.dropna().sort_values().reset_index()
g["kya"] = g["rakam"].gt(0).map({True: "badha", False: "ghata"})
fig = px.bar(g, x="rakam", y="category", color="kya", height=250,
             color_discrete_map={"badha": "#0072B2", "ghata": "#D55E00"},
             labels={"rakam": "badlaav (Rs)", "category": "", "kya": ""},
             title="Farak kahan se aaya")
fig.update_yaxes(categoryorder="array", categoryarray=g["category"])
fig.update_layout(margin=dict(t=40, b=10))
st.plotly_chart(fig)
```

```dash 900
shot 28 din: laal patti, card aur farak
click =7
wait 1500
shot 7 din ki khidki
```

Teen khidki ke number, app ke bina:

```ml
from hisaab import aaj_ka_data, alarm, do_khidki, ginti

for din in (7, 28, 90):
    ab, pehle = map(ginti, do_khidki(aaj_ka_data(), din))
    print(f"{din:>2} din: Rs {ab['bikri']:,.0f}, order {ab['order']}, "
          f"margin {ab['margin']:.1%} | alarm {alarm(ab, pehle)}")
```

Test:

```ml pytest
from hisaab import aaj_ka_data, alarm, do_khidki, ginti
from streamlit.testing.v1 import AppTest


def test_khidki_barabar_aur_alag():
    ab, pehle = do_khidki(aaj_ka_data(), 28)
    assert (ab["tareekh"].max() - ab["tareekh"].min()).days <= 27
    assert pehle["tareekh"].max() < ab["tareekh"].min()


def test_khaali_data_par_nahi_tootta():
    t = aaj_ka_data()
    assert ginti(t.iloc[0:0])["aov"] == 0


def test_alarm_ki_had():
    p = {"bikri": 100, "order": 100}
    assert alarm({"bikri": 80, "order": 90}, p) == ["bikri -20%"]


def test_card_wahi_number_dikhata_hai():
    at = AppTest.from_file("app.py", default_timeout=30).run()
    assert not at.exception
    ab, _ = do_khidki(aaj_ka_data(), 28)
    assert at.metric[1].value == f"{ginti(ab)['order']:,}"
```

Margin card dekho: 25.3% se 19.0% ko "-25%" nahi, **-6.3 point** likha. % ka farak hamesha point mein.

28 din ki patti "bikri giri" bolti hai, aur neeche ka chart batata hai ki sabse badi girawat Tyohaar ki hai: mausam ka asar, aafat nahi. Isiliye patti ke theek neeche **farak kahan se** hona zaroori hai. 90 din ki khidki tyohaar ko andar le leti hai, isliye use tol kar hi bolo.
