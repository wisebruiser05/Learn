### Q25.1
(a) Line. (b) Bar. (c) Histogram. (d) Scatter. (e) Heatmap.
### Q25.2
```ml fig
import matplotlib.pyplot as plt
import pandas as pd
from martkit import HARA, NARANGI, NEELA, SLETI, pahunchi, saja

t = pahunchi()
t = t[t["category"] != "Tyohaar"]
t["bada"] = t["category"].where(t["category"].isin(["Anaaj", "Drinks"]),
                                "baaki")
p = pd.crosstab(t["shehar"], t["bada"], values=t["rakam"], aggfunc="sum",
                normalize="index")[["Anaaj", "Drinks", "baaki"]] * 100
ax = p.plot.barh(stacked=True, color=[NEELA, NARANGI, SLETI],
                 figsize=(7, 3), width=.7)
ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(.5, -.4),
          frameon=False)
saja(ax, "Anaaj ka hissa har sheher mein lagbhag same", "bikri ka %")
```
Pehla aur aakhri hissa padhna aasaan (dono ki ek seedhi deewar hai). Beech wale (Drinks) ko tolna mushkil: woh har baar alag jagah se shuru hota hai. Isliye sabse zaroori hissa sabse baayein.
### Q25.3
```ml fig
import matplotlib.pyplot as plt
from martkit import NEELA, pahunchi

t = pahunchi()
t = t[t["tareekh"].between("2026-01-01", "2026-11-30")]
p = t.pivot_table(index=t["tareekh"].dt.month, columns="category",
                  values="rakam", aggfunc="sum").div(1000)
fig, axs = plt.subplots(2, 3, figsize=(9, 4.2), sharex=True, sharey=True)
for ax, k in zip(axs.flat, p):
    ax.plot(p.index, p.drop(columns=k), color="#D5D9E0", lw=1)
    ax.plot(p.index, p[k], color=NEELA, lw=2.5)
    ax.set_title(k, loc="left", fontsize=10, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
fig.supylabel("bikri (hazaar Rs)")
fig.supxlabel("mahina 2026")
fig.tight_layout()
```
Har dabbe mein ek neeli line, baaki halki. Tyohaar ki October wali choti baaki sab dabbon mein bhi peeche dikhti hai, to tulna bani rehti hai.
### Q25.4
Neela aur narangi rang lo. Aur rang ke saath nishaan aur shabd bhi: "pura" ke saath tick, "adhoora" ke saath teer neeche. Black and white print mein bhi samajh aana chahiye.
### Q25.5
Pehle poocho kyun chahiye: "dono saath dikhein". Do chart upar-neeche do, ek hi x-axis (Chapter 26 wala). Ya dono ko January = 100 bana kar ek hi axis par (**index**). Phir bhi zid ho to dual axis banao, dono axis zero se, rang axis ke naam se match.
### Q26.1
```ml fig
import matplotlib.pyplot as plt
from martkit import NEELA, SLETI, order_table, saja

o = order_table()
g = o.groupby("payment")["rakam"].median().sort_values()
fig, ax = plt.subplots(figsize=(6, 2.4))
ax.barh(g.index, g, color=NEELA)
ax.bar_label(ax.containers[0], fmt="Rs {:.0f}", padding=4)
ax.set_xlim(0, 550)
saja(ax, "Payment ka tareeka badle, aam order wahi", "median rakam (Rs)")
```
Teeno 432 se 448 ke beech. "Farak nahi hai" bhi title ban sakta hai.
### Q26.2
`axs` ek 2x2 ka array hai, chart nahi. `axs[0, 0].plot(...)` ya `for ax in axs.flat:`.
### Q26.3
```ml fig
import matplotlib.pyplot as plt
import seaborn as sns
from martkit import NEELA, SLETI, order_table, saja

o = order_table()
o["din"] = o["tareekh"].dt.day_name().str[:3]
kram = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
fig, ax = plt.subplots(figsize=(7, 3))
sns.countplot(o, x="din", order=kram, hue="din", hue_order=kram, legend=False,
              palette=[SLETI] * 5 + [NEELA] * 2, ax=ax)
saja(ax, "Weekend par order thode zyada", "", "kul order (2 saal)")
```
`order=kram` na do to din usi kram mein aate jismein data mein pehli baar dikhe.
### Q26.4
```ml
import matplotlib.pyplot as plt
import pandas as pd
from martkit import pahunchi, saja

t = pahunchi()
t = t[t["tareekh"].dt.year == 2026]
for shehar, d in t.groupby("shehar"):
    m = d.groupby(d["tareekh"].dt.month)["rakam"].sum() / 1000
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.plot(m.index, m, marker="o")
    ax.set_ylim(0, 85)
    saja(ax, f"{shehar} 2026", "mahina", "hazaar Rs")
    fig.savefig(f"shehar_{shehar.lower()}.png", dpi=120,
                bbox_inches="tight")
    plt.close(fig)
    print(f"shehar_{shehar.lower()}.png  sabse upar: {m.max():.0f}")
```
Paimaana alag hota to Indore ka 25 aur Jaipur ka 68 dono "poore upar" dikhte. Same `ylim` se tulna imaandaar. Yahan print hai, tasveer dikhayi nahi, kyunki `plt.close(fig)` ne band kar di; files folder mein hain.
### Q26.5
`barplot` har group ka **mean** banata hai: ek line ki average rakam, jo har sheher mein lagbhag same hai. Kul bikri chahiye to pehle `groupby("shehar")["rakam"].sum()`, ya `estimator="sum"`.
### Q27.1
```ml fig
import plotly.express as px
from martkit import order_table

o = order_table()
o = o[o["tareekh"].between("2026-10-01", "2026-10-31")]
fig = px.scatter(o, x="cheezein", y="rakam", color="payment",
                 hover_data=["order_id", "shehar", "chhoot"], opacity=.6,
                 color_discrete_sequence=["#0072B2", "#D55E00", "#009E73"],
                 title="<b>October: ek hi ginti, bill mein bada farak</b>",
                 labels={"rakam": "rakam (Rs)"})
fig.update_layout(template="plotly_white", width=700, height=380)
fig.write_image("fig-01.png", scale=2)
```
Tasveer mein hover nahi dikhta, par `fig.show()` mein har point apna order_id bolega. 5 cheezon wale order 200 se kam bhi hain aur 1900 bhi: ginti nahi, **kaunsa** saaman hai woh tay karta hai.
### Q27.2
```ml fig
import plotly.express as px
from martkit import pahunchi

t = pahunchi()
g = t.groupby(["category", "saaman"], as_index=False)["rakam"].sum()
fig = px.treemap(g, path=["category", "saaman"], values="rakam",
                 color_discrete_sequence=["#0072B2", "#D55E00", "#009E73",
                                          "#7A5195", "#667085", "#8A5A00"],
                 title="<b>Chawal aur Atta sabse bade dabbe</b>")
fig.update_traces(textinfo="label+percent root")
fig.update_layout(width=760, height=420, margin=dict(l=5, r=5, b=5))
fig.write_image("fig-01.png", scale=2)
```
Do star (category ke andar saaman) ek saath dikhane hon tab. Sirf ek star ho to seedha bar behtar.
### Q27.3
```ml
from pathlib import Path
import plotly.express as px
from martkit import pahunchi

t = pahunchi()
t = t[t["tareekh"].dt.year == 2026]
hisse = []
for i, k in enumerate(["shehar", "category", "payment"]):
    g = t.groupby(k, as_index=False)["rakam"].sum().sort_values("rakam")
    f = px.bar(g, x="rakam", y=k, title=f"Bikri: {k}")
    hisse.append(f.to_html(full_html=False,
                           include_plotlyjs="cdn" if i == 0 else False))
page = ("<!doctype html><meta charset='utf-8'><title>Riya Mart</title>"
        "<h1>2026 ki report</h1>" + "".join(hisse))
Path("report.html").write_text(page)
print("chart:", page.count("Plotly.newPlot"),
      "| size:", round(len(page) / 1000), "KB")
```
Pehle chart ke saath cdn ka link, baaki do ke saath kuch nahi. Page 24 KB ka.
### Q27.4
Wajah: har chart mein library dobara, aur raw rows (lakhon point) andar. Ilaaj: library ek baar, aur chart se pehle groupby.
### Q27.5
Naam match nahi hue: "Gurgaon" vs "Gurugram", aage-peeche space, ya id number vs text ("07" aur 7). Dono list ka `set` farak nikaalo. Naam ki jagah official code se jodna behtar.
### Q28.1
```ml fig
import matplotlib.pyplot as plt
from martkit import NARANGI, SLETI, pahunchi, saja

t = pahunchi()
t = t[t["tareekh"].dt.year == 2026]
g = t.groupby("category")[["rakam", "munafa"]].sum()
m = (100 * g["munafa"] / g["rakam"]).sort_values()
fig, ax = plt.subplots(figsize=(7, 3))
ax.barh(m.index, m, color=[NARANGI] + [SLETI] * 5)
ax.bar_label(ax.containers[0], fmt="%.0f%%", padding=3)
ax.set_xticks([])
ax.spines["bottom"].set_visible(False)
saja(ax, "Sabse bikne wala Anaaj sabse patle margin par: 12%")
```
### Q28.2
"Upar ke 20% grahak 54% order dete hain." "Har 5 mein 3 order UPI se, COD sirf 25%." "October 2026 saal ka sabse bada mahina, November mein bikri aadhi reh gayi."
### Q28.3
Line mein nahi, agar axis saaf likha ho. 99.9 aur 99.0 ka farak uptime mein bahut bada hai, zero se shuru karte to woh gayab ho jaata. Sawaal yeh hai: padhne wala farak ko **sahi size** ka samjhega?
### Q28.4
Pehle poocho kyun: shayad CEO wahi chart kahin aur dekh chuke hain. Agar wajah "buri khabar" hai to vinamrata se: "isse unka faisla badal sakta hai, main ek line mein wajah aur agla kadam saath likh deti hoon." Likhit mein apna number bhej do. Number badalna ya chhupana nahi.
### Q28.5
"October mein AOV 42% badha (532 se 757), aur iski wajah Mithai Box thi. Mithai ke bina bikri 28% giri. November ka target October se tay na karein." Python aur outlier appendix mein.
### R6.1
Line; 100% bar ya bar (% likh kar); histogram; scatter.
### R6.2
Asli badlaav 80/60 - 1 = 33%. Dikhne wala (80-50)/(60-50) - 1 = 200%. Lie factor 6.
### R6.3
`fig` poora kaagaz: `savefig`, `figsize`. `ax` ek chart: title, xlabel.
### R6.4
Contrast 1.3:1, to kam roshni aur projector par gayab. Ilaaj: gehra rang (`#0072B2`) ya kaala text; peele ko sirf bade hisse mein, kaali border ke saath.
### R6.5
"Per 1000 log kitne?" Badi abaadi wale rajya mein order zyada honge hi. Phir: app kis-kis rajya mein chalu hai?
### R6.6
Jawab, sabse bade 2-3 saboot number ke saath, kya pakka nahi, sifarish (kaun, kab), data ki definition aur tareekh.
### R6.7
Poori library wala `write_html` (file kai MB). Dhyan: hover ke data mein koi private column na ho, aur mail ki size limit.
### R6.8
Do chart upar-neeche, x-axis saanjha: `fig, axs = plt.subplots(2, 1, sharex=True)`.
### P6
```ml file=mera_style.py
import matplotlib.pyplot as plt

HEAD, SAATH, TEXT = "#D55E00", "#9AA3AF", "#1D2433"


def taiyaar(ax, title, note=""):
    ax.set_title(title, loc="left", fontweight="bold", fontsize=11,
                 color=TEXT)
    ax.spines[["top", "right"]].set_visible(False)
    if note:
        ax.text(0, -.24, note, transform=ax.transAxes, fontsize=8,
                color="#667085")
```

```ml fig
import matplotlib.pyplot as plt
from martkit import pahunchi
from mera_style import HEAD, SAATH, taiyaar

t = pahunchi()
t = t[t["tareekh"].between("2026-01-01", "2026-11-30")]
t["m"] = t["tareekh"].dt.month
note = "Riya Mart, sirf pahuncha hua order, Jan-Nov 2026"

fig, ax = plt.subplots(figsize=(7.5, 3.2))
tyo = t["category"] == "Tyohaar"
baaki = t[~tyo].groupby("m")["rakam"].sum() / 1000
mith = t[tyo].groupby("m")["rakam"].sum() / 1000
ax.bar(baaki.index, baaki, color=SAATH, label="baaki saaman")
ax.bar(mith.index, mith, bottom=baaki, color=HEAD, label="Mithai Box")
ax.legend(frameon=False, loc="upper left", ncol=2)
ax.set_ylim(0, 260)
ax.set_xticks(range(1, 12))
ax.set_ylabel("hazaar Rs")
taiyaar(ax, "October ki uchhaal sirf Mithai Box thi", note)

fig, ax = plt.subplots(figsize=(7.5, 3))
g = t[tyo & (t["m"] == 10)].groupby("shehar")["rakam"].sum() / 1000
g = g.sort_values()
ax.barh(g.index, g, color=[SAATH] * 3 + [HEAD] * 2)
ax.bar_label(ax.containers[0], fmt="%.0f", padding=3)
ax.set_xticks([])
ax.spines["bottom"].set_visible(False)
do = g.iloc[-2:]
taiyaar(ax, f"{do.index[1]} aur {do.index[0]} ne {do.sum() / g.sum():.0%} "
        "Mithai kharidi (hazaar Rs)", note)

fig, ax = plt.subplots(figsize=(7.5, 3))
x = t[~tyo].groupby("m")["order_id"].nunique()
ax.plot(x.index, x, color=SAATH, lw=2.5, marker="o")
ax.plot(x.index[-1], x.iloc[-1], "o", color=HEAD, ms=10)
ax.text(10.8, x.iloc[-1] - 45, f"{x.iloc[-1]}", color=HEAD, ha="center")
ax.set_ylim(0, 400)
ax.set_xticks(range(1, 12))
ax.set_ylabel("order")
taiyaar(ax, "Aam saaman ke order August ke baad ghat rahe hain", note)
```

Teesre chart ke title ko number se milao:

```ml
from martkit import pahunchi

t = pahunchi()
m = t["tareekh"].dt.strftime("%Y-%m")
tyo = t["category"] == "Tyohaar"
b = t[~tyo].groupby(m)["rakam"].sum()
o = t[~tyo].groupby(m)["order_id"].nunique()
print("Mithai ke bina:")
print((b / 1000).round(0).astype(int).to_frame("hazaar_rs").assign(order=o)
      .loc["2026-08":"2026-11"].T.to_string())
```

Summary:

```text
1. October Rs 2.23 lakh ka tha, saal ka sabse bada mahina. Uchhaal
   Mithai Box ki thi, jo zyada tar Jaipur aur Pune ne li (60%).
2. Mithai ke bina bikri August ke 175 hazaar se October mein 102 hui.
3. Aam saaman ke order: 337 (Aug), 274 (Oct), 201 (Nov).
4. Pakka nahi: grahak ja rahe hain, ya kam baar aa rahe hain.
Sifarish: November ka target 1.0-1.2 lakh rakhein, aur agle hafte
"kaun nahi laut raha" ki list banayein.
```

Target ka ghera kahan se aaya? Mithai ke bina October 102 hazaar tha, wahi neeche ki had. Yeh forecast nahi, imaandaar shuruaat hai.
