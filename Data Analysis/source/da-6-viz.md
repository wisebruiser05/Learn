# Part 6: Data dikhana

## 25. Sahi chart chuno: har sawaal ki apni tasveer

### Kahani
Shaadi mein kaun kitna khaana banega, yeh batane ke liye halwai ke paas ek bada kadhai, ek chhoti kadhai aur ek tawa hai. Dal tawe par nahi banti. Riya ne report mein har cheez ka pie chart bana diya, kyunki woh rangeen lagta tha. Manager ne 10 second dekha aur poocha: "to kaunsa zyada hai?" Chart ka kaam sundar dikhna nahi, **ek sawaal ka turant jawab** dena hai.

### Matlab kya hai
Pehle sawaal pehchano, phir chart:

| Sawaal | English naam | Chart | Kab nahi |
|---|---|---|---|
| kaun bada? | comparison | **bar** (naam lambe ho to leta hua) | 15 se zyada bar |
| samay ke saath? | trend | **line** | category ke beech line mat kheencho |
| pure mein se kitna? | share | bar % ke saath, **100% stacked bar** | 6 tukdon ka pie |
| do number saath chalte? | relation | **scatter** | sirf 5 point |
| kaise phaila hai? | distribution | **histogram**, **box** | average ka akela bar |
| do category ka jaal | | **heatmap** | jab pakka number padhna ho |

**Pie kab nahi:** hamari aankh **lambai** ko kone (angle) se behtar tolti hai. Pie tab chalta hai jab 2-3 tukde hon aur baat "aadhe se zyada" jaisi ho.

**Colour** ke teen kaam:

- **Highlight**: sab sleti, ek rang. zyada tar kaam isi se ho jaata hai.
- **Alag category** (categorical): 5 se zyada rang mat rakho.
- **Kam se zyada** (sequential): ek hi rang, halka se gehra. Beech ka zero ho (nuksaan, faayda) to do rang (diverging).

**Accessibility** = har insaan padh sake:

- Laal aur hara ka joda kai logon ko ek jaisa dikhta hai (colour blindness). Neela aur narangi lo.
- Sirf rang par mat tiko: naam seedhe line par likho, ya alag marker do.
- **Contrast**: WCAG 2 ke hisaab se chhote text ka kam se kam 4.5:1, aur chart ke hisson ka 3:1.
- Text chhota na ho, aur chart ke neeche ek line mein matlab likho (alt text).

### Code
Chaar sawaal, chaar chart:

```ml fig
import matplotlib.pyplot as plt
from martkit import HARA, NARANGI, NEELA, SLETI, pahunchi, saja

t = pahunchi()
t = t[t["tareekh"].between("2026-01-01", "2026-11-30")]
fig, axs = plt.subplots(2, 2, figsize=(9.5, 6.6))
a, b, c, d = axs.flat

s = t.groupby("shehar")["rakam"].sum().div(1e5).sort_values()
a.barh(s.index, s, color=[SLETI] * 4 + [NEELA])
saja(a, "TULNA: Jaipur sabse aage", "bikri (lakh Rs)")

m = t.groupby(t["tareekh"].dt.month)["rakam"].sum().div(1e5)
b.plot(m.index, m, color=NEELA, marker="o")
b.set_ylim(0)
saja(b, "SAMAY: October ke baad girawat", "mahina 2026", "lakh Rs")

p = t.groupby("category")["rakam"].sum()
p = (100 * p / p.sum()).sort_values()
c.barh(p.index, p, color=[SLETI] * 5 + [NEELA])
saja(c, "HISSA: har 4 mein 1 rupaya se zyada Anaaj", "bikri ka %")

o = t.groupby("order_id").agg(r=("rakam", "sum"), m=("munafa", "sum"))
d.scatter(o["r"], o["m"], s=6, alpha=.3, color=HARA)
d.axhline(0, color=NARANGI, lw=1)
saja(d, "RISHTA: bada order, bada munafa", "rakam (Rs)", "munafa (Rs)")
fig.tight_layout()
```

Wahi data, pie aur bar:

```ml fig
import matplotlib.pyplot as plt
from martkit import NEELA, SLETI, pahunchi, saja

p = pahunchi().groupby("category")["rakam"].sum().sort_values()
fig, (a, b) = plt.subplots(1, 2, figsize=(9, 3.6))
a.pie(p, labels=p.index, startangle=90)
a.set_title("Pehle: Tyohaar bada ya Dairy?", loc="left", fontsize=11)
h = 100 * p / p.sum()
b.barh(h.index, h, color=[NEELA if k in ("Tyohaar", "Dairy") else SLETI
                          for k in h.index])
for i, v in enumerate(h):
    b.text(v + .6, i, f"{v:.1f}%", va="center")
b.set_xlim(0, 45)
b.set_xticks([])
b.spines["bottom"].set_visible(False)
saja(b, "Baad mein: ek nazar mein jawab")
fig.tight_layout()
```

Rang ka contrast khud naapo:

```ml
def chamak(hexa):
    """WCAG relative luminance."""
    c = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4
         for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]

def contrast(a, b):
    a, b = sorted((chamak(a), chamak(b)), reverse=True)
    return (a + .05) / (b + .05)

rang = {"neela": "#0072B2", "narangi": "#D55E00", "hara": "#009E73",
        "peela": "#F0E442", "sleti": "#9AA3AF"}
for k, v in rang.items():
    c = contrast(v, "#FFFFFF")
    print(f"{k:<8} {c:.1f}:1  bar {'theek' if c >= 3 else 'kam  '}  "
          f"chhota text {'theek' if c >= 4.5 else 'kam'}")
```

Aur ek chhota sahayak, jab dimaag thak jaaye:

```ml
def chart_chuno(sawaal, kitne=1, samay=False):
    """sawaal: tulna, hissa, rishta, phailaav, dono_category"""
    if samay:
        return "line" if kitne <= 5 else "chhote-chhote line (facets)"
    return {
        "tulna": "bar" if kitne <= 15 else "bar, sirf top 10 + baaki",
        "hissa": "100% bar" if kitne > 1 else "bar, % ke saath",
        "rishta": "scatter" if kitne <= 5000 else "scatter alpha / hexbin",
        "phailaav": "histogram" if kitne == 1 else "box plot",
        "dono_category": "heatmap"}[sawaal]

print(chart_chuno("tulna", 5))
print(chart_chuno("tulna", samay=True, kitne=12))
print(chart_chuno("rishta", 40_000))
print(chart_chuno("phailaav", 4))
```

### Line by line
- Pehle chart mein sirf Jaipur neela hai. Aankh seedha wahin gayi. Yahi highlight hai.
- Samay wale chart mein November saaf neeche dikhta hai. December nahi rakha, kyunki data 29 December tak ka hai aur woh mahina adhoora hai (Chapter 22).
- Scatter mein kuch point laal-narangi line ke **neeche** hain: ghaate wale order. Yeh baat kisi average se nahi dikhti.
- Pie mein Tyohaar aur Dairy ko tolna lagbhag namumkin hai. Bar ke saath: 12.6% aur 12.5%. Yani barabar, aur yeh bhi ek jawab hai.
- Peela (`#F0E442`) safed par 1.3:1, dikhega hi nahi. Hamara sleti 2.6:1 hai, yani 3 se kam. Isliye sleti bar par hamesha number ya naam likho, sirf rang ke bharose mat chhodo.

### Galti mat karna
- **Dual axis**: baayein bikri, daayein order, do paimaane. Axis khiska kar tum koi bhi "rishta" bana sakte ho. Do chart upar-neeche rakho (Chapter 26).
- 3D bar, chhaya, gradient. Peeche wala bar chhota dikhta hai.
- 12 line ek chart mein (**spaghetti**). Ek highlight karo ya chhote-chhote chart (facets) banao (Q25.3).
- Bar ko ABC kram mein lagana. Bade se chhota lagao. Sirf mahina, umar jaise apne kram wale column ko kram mein rakho.

**Interview mein:** "Pie ya bar?" Sirf "bar" mat bolo. Bolo: "Sawaal kya hai? Do tukde aur 'aadhe se zyada' wali baat ho to pie bhi chalega. Tolna ho to bar, kyunki lambai padhna aasaan hai."

### Yaad rakho
Sawaal, phir chart, phir ek rang. Rang hata do to bhi samajh aana chahiye.

### Practice
Q25.1 Chart chuno: (a) 5 saal ka monthly temperature, (b) 3 dukaan ka rating, (c) 2000 logon ki umar, (d) umar aur kharcha, (e) hafte ke din x ghanta par order.
Q25.2 Har sheher mein Anaaj, Drinks aur baaki ka hissa 100% stacked bar mein dikhao (Tyohaar hata kar).
Q25.3 6 category ki 2026 ki monthly line 6 chhote chart mein banao, baaki category peeche halki dikhein.
Q25.4 Ek dashboard mein "target pura" hara aur "target adhoora" laal hai. Colour-blind user ke liye do sudhaar.
Q25.5 Manager ko dual-axis chart hi chahiye (bikri aur order). Kya karoge?

## 26. Matplotlib aur Seaborn: apni marzi ka chart

### Kahani
Drawing ki class mein teacher pehle ek safed sheet deti hai, us par pencil se dabba, phir dabbe ke andar tasveer. Sheet badlo to sab badla, dabba badlo to sirf andar wala. Matplotlib theek aisa hai: **figure** sheet hai, **axes** dabba. Yeh ek baat samajh aa gayi to aadhi uljhan khatam.

### Matlab kya hai
- **Figure** = poora kaagaz: size, dpi, file mein save.
- **Axes** (`ax`) = ek chart ka dabba: title, line, bar, axis. Ek figure mein kai axes.
- **subplots(2, 3)** = 6 dabbe. `axs.flat` se ek-ek uthao. `sharey=True` se sabka paimaana same.
- **annotate** = teer aur baat chart ke andar.
- **Seaborn** = matplotlib ke upar bana, pandas ki table seedhe leta hai. Kam code mein group, rang, box, heatmap. Deta wahi matplotlib ka `ax` hai, isliye dono milte hain.
- **Style function** = company ka rang, font, format ek jagah. Har chart ek ghar ka lage.

| Chahiye | Kaun |
|---|---|
| poora control, report ka final chart | matplotlib |
| jaldi EDA, group, box, heatmap | seaborn |
| mouse le jaane par number | plotly (Chapter 27) |

`plt.bar()` jaisa seedha tareeka notebook mein theek, par script aur subplots mein hamesha `fig, ax = plt.subplots()`.

### Code
Ek chart, shuru se ant tak:

```ml fig
import matplotlib.pyplot as plt
from martkit import pahunchi

t = pahunchi()
m = t.groupby(t["tareekh"].dt.to_period("M"))["rakam"].sum()
m = m.loc["2026-01":"2026-11"] / 1000

fig, ax = plt.subplots(figsize=(8, 3.6))          # kaagaz, dabba
ax.bar(m.index.strftime("%b"), m, color="#9AA3AF")
ax.patches[9].set_facecolor("#D55E00")            # sirf October
ax.annotate("Tyohaar: Mithai Box", (9, m.iloc[9]), xytext=(5.2, 225),
            arrowprops={"arrowstyle": "->"}, va="center")
ax.axhline(m.mean(), color="black", lw=1, ls="--")
ax.text(-.4, m.mean() + 5, f"average {m.mean():.0f}")
ax.set_ylim(0, 250)
ax.set_ylabel("bikri (hazaar Rs)")
ax.set_title("October 2026 ki bikri sabse zyada", loc="left",
             fontweight="bold")
ax.spines[["top", "right"]].set_visible(False)
fig.savefig("oct.png", dpi=150, bbox_inches="tight")
```

**Subplots**: teen number upar-neeche. Dual axis ki jagah yahi karo:

```ml fig
import matplotlib.pyplot as plt
from martkit import NARANGI, NEELA, order_table, saja

o = order_table()
o = o[o["tareekh"].between("2026-01-01", "2026-11-30")]
g = o.groupby(o["tareekh"].dt.month).agg(
    order=("order_id", "size"), aov=("rakam", "mean"),
    grahak=("grahak_id", "nunique"))
fig, axs = plt.subplots(3, 1, figsize=(7, 5.4), sharex=True)
for ax, k, naam in zip(axs, g, ("Order", "AOV (Rs)", "Alag grahak")):
    ax.plot(g.index, g[k], color=NEELA, marker="o", ms=4)
    ax.plot(10, g.loc[10, k], "o", color=NARANGI, ms=9)
    ax.set_ylim(0, g[k].max() * 1.25)
    ax.text(10, g.loc[10, k] * 1.12, f"{g.loc[10, k]:.0f}",
            color=NARANGI, ha="center")
    saja(ax, naam)
axs[-1].set_xticks(range(1, 12))
axs[-1].set_xlabel("mahina 2026")
fig.tight_layout()
```

**Seaborn**: group ke saath box, aur **ECDF** ("itne se kam wale kitne %"):

```ml fig
import matplotlib.pyplot as plt
import seaborn as sns
from martkit import NARANGI, SLETI, order_table, pahunchi

sns.set_theme(style="whitegrid", rc={"axes.spines.top": False,
                                     "axes.spines.right": False})
o = order_table()
o["mausam"] = o["tareekh"].dt.month.map(
    lambda m: "October" if m == 10 else "baaki mahine")
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.8))
sns.boxplot(o, x="rakam", y="shehar", hue="mausam", ax=a, gap=.15,
            palette={"October": NARANGI, "baaki mahine": SLETI},
            showfliers=False)
a.set_title("October har sheher mein bada", loc="left", fontweight="bold")
a.legend(title="", loc="upper center", bbox_to_anchor=(.45, -.17), ncol=2,
         frameon=False)
a.set(xlabel="order ki rakam (Rs)", ylabel="")
sns.ecdfplot(o, x="rakam", hue="mausam", ax=b, stat="percent",
             palette={"October": NARANGI, "baaki mahine": SLETI}, lw=2.5)
b.axvline(500, color="black", lw=1, ls="--")
b.set_title("Rs 500 se kam wale order kitne %", loc="left",
            fontweight="bold")
b.set(xlabel="order ki rakam (Rs)", ylabel="% order isse kam")
b.get_legend().set_title("")
fig.tight_layout()
```

**Style function.** Ek file, poori team ke liye:

```ml file=dukan_style.py
import matplotlib.pyplot as plt
from cycler import cycler

RANG = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#9AA3AF"]


def style():
    """File ke upar ek baar bulao, phir har chart ek jaisa."""
    plt.rcParams.update({
        "axes.prop_cycle": cycler(color=RANG), "font.size": 10,
        "axes.titlelocation": "left", "axes.titleweight": "bold",
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "axes.grid.axis": "y", "grid.color": "#E5E8EE",
        "axes.axisbelow": True, "savefig.dpi": 150,
        "savefig.bbox": "tight"})


def rupaye(ax, axis="y"):
    """120000 -> 1.2 L, 45000 -> 45 K"""
    def f(v, _):
        if abs(v) >= 1e5:
            return f"{v / 1e5:.1f} L"
        return f"{v / 1e3:.0f} K" if abs(v) >= 1e3 else f"{v:.0f}"
    getattr(ax, axis + "axis").set_major_formatter(f)


def bar_label(ax, fmt="{:,.0f}"):
    for c in ax.containers:
        ax.bar_label(c, fmt=fmt, padding=3, fontsize=9)


def source(fig, text):
    fig.text(0.01, -0.03, text, fontsize=8, color="#667085")
```

```ml fig
import matplotlib.pyplot as plt
from dukan_style import bar_label, rupaye, source, style
from martkit import pahunchi

style()
t = pahunchi()
s = t[t["tareekh"].dt.year == 2026].groupby("shehar")["rakam"].sum()
s = s.sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(7, 3.2))
ax.bar(s.index, s)
ax.set_ylim(0, 7e5)
rupaye(ax)
bar_label(ax)
ax.set_title("2026: Jaipur ki bikri Indore se teen guna se zyada")
source(fig, "Riya Mart (nakli data), sirf pahuncha hua order, Jan-Dec 2026")
```

### Line by line
- `ax.patches[9]` das-va bar hai (ginti 0 se), yani October. Sirf wahi rang gaya.
- `annotate((x, y), xytext=(x2, y2))`: pehla point jahan teer ki nok, doosra jahan likha.
- `savefig(..., bbox_inches="tight")` na do to aksar label kat jaata hai. `dpi=150` slide ke liye theek. Chhapna ho to `.svg` ya `.pdf`, zoom par phat-ta nahi.
- Teen chart ne kahani khol di: October mein order (294) aur grahak (192) koi khaas zyada nahi the. **AOV** 757 par uchhla. Yani log zyada nahi aaye, har bill bada tha.
- ECDF padhna: Rs 500 ki line par sleti lagbhag 58%, narangi lagbhag 44%. October mein chhote order kam the.
- `showfliers=False` ne door ke point chhupaye, taaki dabbe saaf dikhein. Report mein likh dena ki chhupaye hain.
- `rupaye(ax)` 600000 ko `6.0 L` banata hai. Indian manager lakh mein sochta hai, "600K" ya `6e5` mein nahi.
- `source()` har chart ke neeche: data kahan ka, kaunsi definition, kab tak. Screenshot WhatsApp par ghoomega, tab yahi line bachayegi.

### Galti mat karna
- Loop mein 50 chart banana aur `plt.close(fig)` bhoolna. Memory bharti jaati hai (Q26.4).
- `ax.set_xticklabels([...])` haath se dena jab ticks kahin aur hon. Label galat bar ke neeche aa jaata hai. `set_xticks(jagah, naam)` dono saath do.
- `sns.barplot` seedhe raw rows par: woh **mean** dikhata hai, ginti ya jod nahi. Pehle khud groupby karo, phir banao.

**Interview mein:** take-home mein log chart ka code dekhte hain. Ek `style()` function aur har chart ka title jo khoj bataye, tumhe alag dikhata hai.

### Yaad rakho
`fig` kaagaz, `ax` dabba. Style ek function mein. Har chart ke neeche source.

### Practice
Q26.1 Har payment ka **median** order rakam wala leta hua bar banao, number bar par likho.
Q26.2 `fig, axs = plt.subplots(2, 2)` ke baad `axs.plot(...)` error kyun deta hai? Theek karo.
Q26.3 Seaborn `countplot` se hafte ke din ke order banao, Monday se Sunday, weekend highlight.
Q26.4 Har sheher ka 2026 ka monthly chart alag PNG mein save karo. Paimaana sabka same rakho. Kyun?
Q26.5 `sns.barplot(t, x="shehar", y="rakam")` ne Indore ko Jaipur ke barabar dikhaya. Bikri mein to bada farak hai. Kya hua?

## 27. Plotly, hilne wale chart: ungli rakho, number bole

### Kahani
Museum mein do tarah ke board hain. Ek par sab likha hai, chalte-chalte padh lo. Doosre par button hai: jis moorti par ungli rakho, uski kahani bolta hai. Report ki PDF pehla board hai. **Plotly** doosra: grahak khud ungli rakh kar poochta hai "yeh wala point kya hai?"

### Matlab kya hai
- **Plotly Express** (`px`) = ek line mein chart. Pandas ki table do, column ke naam do.
- **Hover** = mouse le jaane par dabba. `hover_data` se extra column.
- **Facet** = ek hi chart ke chhote-chhote hisse, har category ka alag.
- **Figure** = andar se sirf ek dictionary: `data` (kya banana hai) aur `layout` (kaisa dikhe).
- **HTML export** = ek file, browser mein khulti hai, bina Python ke.
- **Choropleth** = naksha jisme har ilaake ka rang uske number se.

Kab plotly, kab nahi: dashboard, web page, "khud dhoondo" wali report mein haan. PDF, slide, email mein **nahi**: hover wahan marta hai, isliye zaroori number chart par likha hona chahiye.

### Code
Is book mein chart tasveer ki tarah chhapte hain (`write_image`). Apne computer par `fig.show()` likho aur mouse ghumao:

```ml fig
import plotly.express as px
from martkit import pahunchi

t = pahunchi()
t = t[t["tareekh"].between("2026-01-01", "2026-11-30")]
m = (t.assign(mahina=t["tareekh"].dt.to_period("M").dt.to_timestamp())
     .groupby(["mahina", "shehar"], as_index=False)
     .agg(bikri=("rakam", "sum"), order=("order_id", "nunique")))
RANG = {"Jaipur": "#0072B2", "Delhi": "#9AA3AF", "Pune": "#D55E00",
        "Lucknow": "#C5CAD3", "Indore": "#667085"}
fig = px.line(m, x="mahina", y="bikri", color="shehar", markers=True,
              color_discrete_map=RANG, hover_data={"order": True},
              title="<b>October mein Pune ne chhalaang maari</b>",
              labels={"bikri": "bikri (Rs)", "mahina": "", "shehar": ""})
fig.update_layout(template="plotly_white", width=760, height=400,
                  hovermode="x unified")
fig.update_yaxes(rangemode="tozero")
fig.write_image("fig-01.png", scale=2)
```

Figure ke andar kya hai, aur hover ko saaf karna:

```ml
import plotly.express as px

fig = px.bar(x=["Jaipur", "Pune"], y=[613230, 384384])
d = fig.to_dict()
print("hisse:", list(d))
print("trace:", d["data"][0]["type"], "| title:", d["layout"].get("title"))
fig.update_traces(hovertemplate="<b>%{x}</b><br>Rs %{y:,.0f}<extra></extra>",
                  marker_color="#0072B2")
fig.update_layout(title="2026 ki bikri", yaxis_title="Rs")
print("hover:", fig.data[0].hovertemplate)
```

**Facets**, ek line mein:

```ml fig
import plotly.express as px
from martkit import pahunchi

t = pahunchi()
t = t[t["tareekh"].between("2026-01-01", "2026-11-30")]
g = (t.assign(mahina=t["tareekh"].dt.month)
     .groupby(["category", "mahina"], as_index=False)["rakam"].sum())
fig = px.area(g, x="mahina", y="rakam", facet_col="category",
              facet_col_wrap=3, height=430, width=780,
              title="<b>Tyohaar ek mahine ka khel, baaki saal bhar ka</b>",
              labels={"rakam": "Rs", "mahina": "mahina"})
fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[1]))
fig.update_layout(template="plotly_white")
fig.update_traces(line_color="#0072B2")
fig.write_image("fig-01.png", scale=2)
```

**HTML export**, teen tareeke:

```ml
from pathlib import Path
import plotly.express as px

fig = px.scatter(x=[1, 2, 3], y=[3, 1, 2], title="Report")
fig.write_html("poori.html")                          # sab andar
fig.write_html("halki.html", include_plotlyjs="cdn")  # internet chahiye
tukda = fig.to_html(full_html=False, include_plotlyjs=False)
for f in ("poori.html", "halki.html"):
    print(f, "->", round(Path(f).stat().st_size / 1000), "KB")
print("page mein chipkane wala tukda:", tukda[:4], "se shuru")
```

**Choropleth** ka idea, 4 ward ke nakli nakshe par:

```ml fig
import plotly.express as px

def dabba(naam, x, y):
    kone = [[x, y], [x, y + 1], [x + 1, y + 1], [x + 1, y], [x, y]]
    return {"type": "Feature", "id": naam, "properties": {},
            "geometry": {"type": "Polygon", "coordinates": [kone]}}

ward = ["Ward 1", "Ward 2", "Ward 3", "Ward 4"]       # nakli naksha
naksha = {"type": "FeatureCollection", "features": [
    dabba(w, i % 2, i // 2) for i, w in enumerate(ward)]}
order, log = [500, 420, 90, 260], [50000, 30000, 3000, 20000]
har_hazaar = [1000 * o / n for o, n in zip(order, log)]
fig = px.choropleth(geojson=naksha, locations=ward, color=har_hazaar,
                    color_continuous_scale="Blues", range_color=(0, 32),
                    title="<b>Ward 3 chhota hai, par sabse deewana</b>",
                    labels={"color": "order<br>har 1000 log"})
fig.update_geos(fitbounds="locations", visible=False)
fig.add_scattergeo(lon=[.5, 1.5, .5, 1.5], lat=[.5, .5, 1.5, 1.5],
                   text=[f"{w}: {h:.0f}" for w, h in zip(ward, har_hazaar)],
                   mode="text", showlegend=False,
                   textfont_color=["black", "black", "white", "black"])
fig.update_layout(width=560, height=380, margin=dict(l=10, r=10, b=10))
fig.write_image("fig-01.png", scale=2)
```

### Line by line
- `color_discrete_map`: sheher ka rang tum tay karo. Warna filter badalte hi Pune ka rang badal jaata hai aur padhne wala uljhta hai.
- `hovermode="x unified"`: ek mahine par ungli, saare sheher ek dabbe mein.
- `hovertemplate` mein `%{y:,.0f}` matlab comma ke saath, bina decimal. `<extra></extra>` side wala faltu dabba hataata hai.
- Facet mein sabka y-axis same hai. Isliye Tyohaar ki October wali choti seedha Anaaj se toli ja sakti hai.
- `poori.html` kai MB ki hai, kyunki poori plotly library andar hai. Bina internet chalti hai, email mein bhej sakte ho. `cdn` wali kuch KB ki, par kholne wale ko internet chahiye. Kai chart ek page mein ho to library **ek hi baar** daalo (Q27.3).
- Naksha: Ward 1 ke order sabse zyada (500), par har 1000 log par sirf 10. Ward 3 ke 90 order, par har 1000 par 30. Naksha **ginti** ka banaoge to woh sirf abaadi ka naksha ban jaata hai. Hamesha "per 1000 log" ya % rang do.
- Asli kaam mein `geojson` file chahiye: zila ya pincode ki seema. `locations` ke naam us file ke `id` se bilkul match hone chahiye, warna ilaaka chupchaap khaali rehta hai. India ka naksha publish karo to official (Survey of India) seema wali file lo: galat seema dikhana kanooni jhanjhat ban sakta hai.

### Galti mat karna
- 1 lakh point ka scatter HTML mein: browser atak jaata hai. Pehle group karo ya sample lo.
- HTML mein poora data chala jaata hai. Hover mein phone number daala to file kholne wala har aadmi sabke number nikaal sakta hai.
- Naksha isliye banana ki achha lagta hai. "Kaun aage?" ke liye bar hi behtar. Naksha tab jab **padosi ilaake** ki baat ho.

**Interview mein:** portfolio mein ek HTML report ka link bahut kaam ka hai: interviewer bina kuch install kiye khol leta hai.

### Yaad rakho
Hover extra hai, zaroori number chart par. Naksha mein ginti nahi, rate.

### Practice
Q27.1 October 2026 ke orders ka scatter: cheezein vs rakam, payment ka rang, hover mein order_id, shehar, chhoot.
Q27.2 category ke andar saaman ka **treemap** banao, % ke saath. Yeh pie se behtar kab hai?
Q27.3 Ek function se 3 bar chart ek hi HTML page mein daalo. Library ek hi baar jaaye.
Q27.4 HTML report 40 MB ki ho gayi. Do wajah, do ilaaj.
Q27.5 Zilon ke nakshe par 3 zile safed dikh rahe hain, data table mein hai. Kahan dekhoge?

## 28. Kahani sunao: chart nahi, faisla

### Kahani
Dadi kahani "ek raja tha, uske 4 ghode the, ghode ka rang..." se nahi shuru karti. Woh bolti hai: "aaj raja ki jaan jaane wali thi." Sab chup. Riya ki report 14 chart se shuru hoti thi, aur manager teesre par phone dekhne lagta tha. Ab woh pehli line mein jawab likhti hai, baaki sab uska saboot.

### Matlab kya hai
- **Title = sandesh.** "Monthly sales by city" nahi. "October mein Pune ki bikri lagbhag dugni hui." Title mein kriya (verb) aur number ho.
- **Highlight** = jiski baat hai uska rang, baaki sleti.
- **Truncated axis** = axis zero se shuru nahi. **Bar** mein hamesha jhooth, kyunki bar ki lambai hi number hai. **Line** mein chal sakta hai, agar axis par saaf likha ho.
- **Report structure**: jawab, saboot, kaise naapa, kya karein. Ise **pyramid** ya "answer first" kehte hain.
- **Executive summary** = 5-6 line jo akeli padhi jaaye to bhi kaam chale.
- **SCQA**: Situation (haalat), Complication (dikkat), Question (sawaal), Answer (jawab). Shuruaat likhne ka dhaancha.

### Code
Pehle aur baad mein, wahi data:

```ml fig
import matplotlib.pyplot as plt
from martkit import NARANGI, SLETI, pahunchi, saja

t = pahunchi()
t = t[t["tareekh"].between("2026-01-01", "2026-11-30")]
p = t.pivot_table(index=t["tareekh"].dt.month, columns="shehar",
                  values="rakam", aggfunc="sum") / 1000
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.8))
for k in p:
    a.plot(p[k], marker="s", lw=2)
a.grid(True)
a.legend(p.columns, title="shehar")
a.set_title("Monthly sales by city")
for k in p:
    b.plot(p[k], color=NARANGI if k == "Pune" else SLETI,
           lw=3 if k == "Pune" else 1.2)
b.annotate(f"Rs {p.loc[10, 'Pune']:.0f} hazaar", (10, p.loc[10, "Pune"]),
           xytext=(9, 0), textcoords="offset points", color=NARANGI,
           fontweight="bold")
b.text(11.1, p.loc[11, "Pune"], "Pune", color=NARANGI, fontweight="bold")
b.text(1, 71, "baaki 4 sheher", color="#667085")
b.set_ylim(0, 75)
saja(b, "October mein Pune ki bikri lagbhag dugni hui", "mahina 2026",
     "hazaar Rs")
fig.tight_layout()
```

**Kata hua axis.** Asli badlaav 6%:

```ml fig
import matplotlib.pyplot as plt
from martkit import NARANGI, NEELA, saja

naam, v = ["June", "July"], [175.8, 186.9]
fig, (a, b) = plt.subplots(1, 2, figsize=(8, 3.2))
a.bar(naam, v, color=NARANGI, width=.6)
a.set_ylim(174, 188)
saja(a, "Dhokha: axis 174 se shuru", "", "hazaar Rs")
b.bar(naam, v, color=NEELA, width=.6)
b.set_ylim(0, 220)
b.bar_label(b.containers[0], fmt="%.0f", padding=3)
saja(b, "Sach: 6% badhi")
fig.tight_layout()
```

Jhooth ko number mein naapo (Tufte ka **lie factor**):

```ml
def lie_factor(v1, v2, neeche):
    """Dikhne wala badlaav / asli badlaav. 1 = imaandaar."""
    dikha = (v2 - neeche) / (v1 - neeche) - 1
    return dikha / (v2 / v1 - 1)

print("asli badlaav:", f"{186.9 / 175.8 - 1:.0%}")
for n in (0, 100, 174):
    print(f"axis {n:>3} se: danda {(186.9 - n) / (175.8 - n):.1f} guna, "
          f"lie factor {lie_factor(175.8, 186.9, n):.1f}")
```

Ab kahani ke number. "October mein bikri kyun badhi?":

```ml
from martkit import order_table, pahunchi

t, o = pahunchi(), order_table()
def m(d, k):
    return d[d["tareekh"].dt.to_period("M") == k]

s, n = m(o, "2026-09"), m(o, "2026-10")
ts, tn = m(t, "2026-09"), m(t, "2026-10")
kya = n["rakam"].sum() / s["rakam"].sum() - 1
mithai = tn.loc[tn["category"] == "Tyohaar", "rakam"].sum()
bina = (n["rakam"].sum() - mithai) / (
    s["rakam"].sum() - ts.loc[ts["category"] == "Tyohaar", "rakam"].sum()) - 1
print(f"bikri Sep se Oct: {kya:+.0%}")
print(f"order {len(s)} se {len(n)}, AOV {s['rakam'].mean():.0f} se "
      f"{n['rakam'].mean():.0f}")
print(f"Mithai Box: Rs {mithai / 1000:.0f} hazaar, "
      f"{mithai / n['rakam'].sum():.0%} of October")
print(f"Mithai ke bina bikri: {bina:+.0%}")
```

In numbers se executive summary:

```text
Title: October ki uchhaal Mithai Box ki thi, aam bikri giri

1. Bikri September se 48% badhi. Order lagbhag wahi (283 se 294),
   par har bill bada (AOV 532 se 757).
2. Mithai Box akela Rs 121 hazaar laaya, October ka 54%.
3. Mithai hata do to bikri 28% giri. Yeh chinta ki baat hai.
4. Pakka nahi: kya Mithai lene walon ne Anaaj kam kharida, ya aam
   grahak kam hue. Iski jaanch agle hafte.
Sifarish: November ka target October se nahi, August se tay karein.
Data: sirf pahuncha hua order, 1 Sep - 31 Oct 2026.
```

### Line by line
- Baayein wala chart galat nahi hai, bas **thakaane** wala hai: 5 rang, legend line ke upar, grid, aur title jo kuch nahi bolta. Daayein mein legend hata, naam line ke paas, ek rang.
- 174 se shuru axis: 6% ka farak 7.2 guna danda. Lie factor lagbhag 98. Zero se shuru ho to 1.
- `100` se shuru karo to bhi lie factor 2.3. "Thoda sa kaata" bhi do guna jhooth hai.
- Summary ki teesri line sabse kaam ki hai, aur wahi sabse aasaani se chhup jaati. "+48%" dekh kar sab taali baja dete.
- Chauthi line "pakka nahi" likhna kamzori nahi, bharosa hai. Aur sifarish mein **kaun, kya, kab** ho.

Report ka dhaancha, har baar:

1. **Title aur 5 line ka summary**
2. **Teen chart**, har ek ek khoj, title mein khoj
3. **Kaise naapa**: definition, tareekh, kya hataya
4. **Kya nahi pata**, aur kitna bharosa
5. **Agla kadam**: kaun, kab tak
6. **Appendix**: baaki saare chart, SQL ka link

**Present karna**, 10 minute mein: pehla minute jawab. Har chart par pehle axis batao ("yeh mahina, yeh rupaye"), phir ek cheez dikhao, phir ruk jaao. "Kya isse aapka faisla badalta hai?" poocho. Sawaal ka jawab nahi pata to: "pata nahi, kal 4 baje tak bata doongi." Aur sach mein bata do.

### Galti mat karna
- Jitna kaam kiya sab dikhana. Manager ko 40 ghante ki mehnat nahi, 1 faisla chahiye. Baaki appendix mein.
- "Interesting insight: Jaipur ki bikri sabse zyada". To kya? Har khoj ke baad "**isliye**" lagao. Na lage to hata do.
- Apni pasand ki kahani ke khilaaf wale number chhupana. Woh number koi aur dhoondh lega, aur tumhari agli 10 report par shak hoga.

**Interview mein:** "Apne ek project ke baare mein batao." SCQA mein 90 second: haalat, dikkat, tumne kya poocha, kya mila, **kya badla**. Aakhri hissa log bhool jaate hain.

### Yaad rakho
Jawab pehle. Title mein khoj. Bar zero se. Har khoj ke baad "isliye".

### Practice
Q28.1 2026 ka category margin % chart banao jiska title manager ko chaunka de (aur sach ho).
Q28.2 Yeh title sudhaaro: "Customer Analysis", "Payment method distribution", "Sales trend 2026". Riya Mart ke asli number lo.
Q28.3 Line chart ka axis 90 se 100% hai (server uptime). Kya yeh jhooth hai?
Q28.4 Manager bole: "yeh girne wala chart CEO ki slide se hata do." Kya karoge?
Q28.5 Yeh summary 3 line ki karo: "Humne 4800 order dekhe. Python use kiya. Outlier check kiye. Phir dekha October mein AOV badha. Phir category dekhi. Mithai zyada thi."

## Revision Test 6

R6.1 Har ek ke liye chart: mahine ka churn %, 4 plan ka hissa, delivery ke minute ka phailaav, ad kharcha vs bikri.
R6.2 Bar chart ka axis 50 se shuru hai, values 60 aur 80. Lie factor nikaalo.
R6.3 `fig` aur `ax` mein farak, aur in mein se kaunsa kiska kaam: title, savefig, xlabel, figsize.
R6.4 Safed par `#F0E442` se likha number. Do dikkat, do ilaaj.
R6.5 "Bihar mein sabse zyada order" wala naksha. Kaunsa sawaal poochoge?
R6.6 Executive summary ki 5 cheezein likho.
R6.7 Plotly HTML ko email mein bhejna hai, jahan internet band hai. Kaunsa export? Kis cheez ka dhyan?
R6.8 Dual axis chart ka behtar badal kya hai, code ki ek line ke saath?

## Project 6: Teen chart ki kahani

**Goal:** CEO ke paas 2 minute hain. Sawaal: "October itna achha tha, November se kya umeed rakhein?" Sirf **teen** chart aur 5 line ka summary do.

**Kaise dikhega:**

```text
Chart 1: October kyun uchhla
Chart 2: kisne uchhala
Chart 3: Mithai ke neeche kya chal raha hai
Summary: 5 line, ek sifarish
```

**Niyam:**

- Teeno chart ek hi style file se: ek highlight rang, baaki sleti.
- Har title mein khoj ho, naam nahi. Har chart ke neeche source aur definition.
- Koi pie, dual axis, ya kata hua bar axis nahi.
- Summary mein ek "pakka nahi" wali line zaroor.
- Title ke number code se nikalein ya code se milao, yaad se nahi.

**Steps:**

1. `mera_style.py` banao: rang aur ek `taiyaar()` function.
2. Bikri ko do hisson mein todo: Mithai aur baaki.
3. October ki Mithai kis sheher ne li?
4. Mithai hata kar mahine ke order dekho.
5. Kisi dost ko har chart 5 second dikhao, poocho kya samjha. Galat samjhe to chart badlo.
6. Summary likho.

**Extra challenge:** Wahi teen chart plotly mein bana kar ek HTML page banao, jisme summary sabse upar ho.
