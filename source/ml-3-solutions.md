### Q11.1
```ml
import numpy as np

b = np.random.default_rng(0).integers(100, 501, (7, 3))
print("dukaan ka kul:", b.sum(axis=0))
print("din ka kul   :", b.sum(axis=1))
print("sabse achha din:", b.sum(axis=1).argmax())
```
`integers(100, 501)` mein 501 shaamil nahi hota, isliye 500 tak.
### Q11.2
```ml
import numpy as np
a = np.arange(1, 101)
m = (a % 3 == 0) | (a % 5 == 0)
print(a[m][:8], "... jod", a[m].sum())
```
### Q11.3
```ml
import numpy as np
X = np.random.default_rng(0).normal(50, 10, (100, 3))
Z = (X - X.mean(axis=0)) / X.std(axis=0)
print("mean 0:", np.allclose(Z.mean(axis=0), 0),
      "| std 1:", np.allclose(Z.std(axis=0), 1))
```
Theek 0 nahi, `1e-16` jaisa kuch aata hai, isliye `allclose` se jaancho.
### Q11.4
```ml
import numpy as np
a = np.arange(6); b = a[2:5]; b[0] = 99
print("slice    :", a)
a = np.arange(6); b = a[[2, 3, 4]]; b[0] = 99
print("list se  :", a)
```
Slice view hai, isliye asli badla. List se chunna (**fancy indexing**) copy deta hai.
### Q11.5
```ml
import numpy as np
P = np.random.default_rng(0).random((10, 2))
farak = P[:, None, :] - P[None, :, :]        # (10, 10, 2)
D = np.sqrt((farak ** 2).sum(axis=2))
print(D.shape, "| khud se doori 0:", np.allclose(np.diag(D), 0),
      "| dono taraf same:", np.allclose(D, D.T))
```
KNN (Chapter 36) mein yahi table kaam aati hai. Points lakhon hon to yeh table RAM kha jaayegi.
### Q12.1
```ml
import io
import pandas as pd

csv = """roll,naam,class,janam
1,Riya,5A,2015-03-10
2,Aman,5B,2014-11-02
3,Chhotu,5A,2015-07-21"""
d = pd.read_csv(io.StringIO(csv), parse_dates=["janam"])
print(d.loc[d["class"] == "5A", ["naam", "janam"]]
      .assign(mahina=lambda t: t.janam.dt.month))
```
`io.StringIO` text ko file jaisa bana deta hai, chhote test ke liye badhiya.
### Q12.2
```ml
import pandas as pd
a = pd.Series([1, 2, 3], index=[0, 1, 2])
b = pd.Series([10, 20, 30], index=[1, 2, 3])
print((a + b).to_dict())
print("jagah se:", (a.to_numpy() + b.to_numpy()).tolist())
```
0 aur 3 sirf ek taraf hain, isliye `NaN`. 1 aur 2 naam se mile.
### Q12.3
```ml
import numpy as np
import pandas as pd

rng = np.random.default_rng(0)
d = pd.DataFrame({"status": rng.choice(["naya", "purana", "band"], 100_000),
                  "umar": rng.integers(0, 101, 100_000),
                  "daam": rng.uniform(0, 1000, 100_000)})
c = d.astype({"status": "category", "umar": "int8", "daam": "float32"})
a, b = (t.memory_usage(deep=True).sum() / 1e6 for t in (d, c))
print(f"{a:.2f} MB -> {b:.2f} MB")
```
`float32` mein lagbhag 7 ank tak hi sahi rehte hain. Paise ke pakke hisaab mein mat lagana.
### Q12.4
```ml
import pandas as pd

def pehli_nazar(d):
    return pd.DataFrame({"dtype": d.dtypes.astype("str"),
                         "khaali %": (100 * d.isna().mean()).round(1),
                         "alag": d.nunique()})

d = pd.DataFrame({"naam": ["Riya", "Aman", None], "umar": [10, 11, 11]})
print(pehli_nazar(d))
```
### Q12.5
```ml
import pandas as pd
f = pd.Series(["1,200", "Rs 900", "khaali", "450.50"])
saaf = pd.to_numeric(f.str.replace(r"[^\d.]", "", regex=True),
                     errors="coerce")
print(saaf.tolist())
print("jo nahi bane:", f[saaf.isna()].tolist())
```
Hamesha dekho kya-kya `NaN` bana. Warna "12 hazaar" chup-chaap 12 ban jaayega.
### Q13.1
```ml
import pandas as pd

b = pd.DataFrame({
    "tareekh": pd.to_datetime(["2026-01-03", "2026-01-03", "2026-01-04",
                               "2026-01-10", "2026-02-01", "2026-02-02"]),
    "grahak": [1, 2, 1, 3, 9, 2], "rupaye": [60, 50, 80, 40, 50, 30]})
print(b.groupby("grahak").agg(kul=("rupaye", "sum"),
                              parchi=("rupaye", "size"),
                              aakhri=("tareekh", "max")))
```
Yeh **RFM** (kab aaya, kitni baar, kitna kharch) ka shuruaati roop hai. Grahak wale models mein bahut chalta hai.
### Q13.2
```ml
import pandas as pd
b = pd.DataFrame({"grahak": [1, 2, 1, 3, 9, 2],
                  "rupaye": [60, 50, 80, 40, 50, 30]})
g = pd.DataFrame({"grahak": [1, 2, 3, 4],
                  "sheher": ["Delhi", "Agra", "Delhi", "Pune"]})
for how in ("inner", "left", "outer"):
    print(how, len(b.merge(g, on="grahak", how=how)))
```
Inner 5: grahak 9 gaya. Left 6: sab bikri. Outer 7: grahak 9 bhi, aur grahak 4 bhi jisne kuch nahi khareeda.
### Q13.3
```ml
import pandas as pd
b = pd.DataFrame({
    "stall": ["chaat", "jhoola", "chaat", "chaat", "jhoola", "kulfi"],
    "grahak": [1, 2, 1, 3, 9, 2], "rupaye": [60, 50, 80, 40, 50, 30]})
print(b.loc[b.groupby("stall").rupaye.idxmax()])
```
Jhoola mein dono 50 the. `idxmax` pehla deta hai. Barabari mein dono chahiye to `transform("max")` se milao.
### Q13.4
```ml
import numpy as np
import pandas as pd

rng = np.random.default_rng(0)
d = pd.DataFrame({"bikri": rng.integers(80, 120, 30)},
                 index=pd.date_range("2026-01-01", periods=30))
d["hafte ka avg"] = d.bikri.rolling(7).mean().round(1)
d["pichhla hafta"] = d.bikri.shift(7)
print(d.iloc[[0, 6, 7, 29]])
```
`shift(7)` tabhi "pichhle hafte isi din" hai jab koi tareekh gayab na ho. Pehle `resample("D")` ya `asfreq("D")` karo.
### Q13.5
```ml
import pandas as pd
b = pd.DataFrame({
    "tareekh": pd.to_datetime(["2026-01-03", "2026-01-03", "2026-01-04",
                               "2026-01-10", "2026-02-01", "2026-02-02"]),
    "grahak": [1, 2, 1, 3, 9, 2]})
pehli = b.groupby("grahak").tareekh.min()
print(pehli.dt.strftime("%Y-%m").value_counts().sort_index().to_dict())
```
Grahak 2 February mein bhi aaya, par woh January ka naya grahak tha.
### Q14.1
(a) line, (b) bar, (c) hist, (d) scatter, (e) box.
### Q14.2
```ml fig
import matplotlib.pyplot as plt
from sklearn.datasets import load_wine

d = load_wine(as_frame=True)
fig, ax = plt.subplots(figsize=(5.5, 3))
for k in range(3):
    ax.hist(d.data.alcohol[d.target == k], bins=15, alpha=0.6,
            label=f"kism {k}")
ax.set(title="Kism 0 mein alcohol zyada, kism 1 mein kam",
       xlabel="alcohol %", ylabel="kitni wine")
ax.legend()
```
### Q14.3
```ml fig
import matplotlib.pyplot as plt
from sklearn.datasets import load_wine

c = load_wine(as_frame=True).data.iloc[:, :6].corr()
fig, ax = plt.subplots(figsize=(5.5, 4.6))
im = ax.imshow(c, cmap="coolwarm", vmin=-1, vmax=1)
naam = [n[:10] for n in c.columns]
ax.set_xticks(range(6), naam, rotation=45, ha="right")
ax.set_yticks(range(6), naam)
for i in range(6):
    for j in range(6):
        ax.text(j, i, f"{c.iloc[i, j]:.1f}", ha="center", va="center")
fig.colorbar(im)
```
`vmin=-1, vmax=1` zaroori hai, warna 0 ka rang beech mein nahi rahega.
### Q14.4
```ml fig
import matplotlib.pyplot as plt

x, y = [2021, 2022, 2023, 2024, 2025, 2026], [50, 62, 75, 71, 66, 60]
fig, (a, b) = plt.subplots(1, 2, figsize=(7.5, 2.8))
a.plot(x[:3], y[:3], marker="o"); a.set_title("dhokha: 'lagatar badh rahe!'")
b.plot(x, y, marker="o"); b.set_title("poora sach: 2023 ke baad gire")
for ax in (a, b):
    ax.set_xticks(ax.lines[0].get_xdata())
fig.tight_layout()
```
Yahan axis nahi, **samay kaatna** dhokha hai. Report padhte waqt poochho: "iske pehle aur baad mein kya tha?"
### Q14.5
```ml fig
import matplotlib.pyplot as plt
import numpy as np

rng = np.random.default_rng(0)
x = rng.normal(0, 1, 100_000); y = x + rng.normal(0, 1, 100_000)
fig, (a, b, c) = plt.subplots(1, 3, figsize=(9.5, 3))
a.scatter(x, y, s=5); a.set_title("dhabba")
b.scatter(x, y, s=5, alpha=0.02, lw=0); b.set_title("alpha=0.02")
c.hexbin(x, y, gridsize=35, cmap="Blues"); c.set_title("hexbin")
fig.tight_layout()
```
Teesra ilaaj: random 2000 points dikhao.
### Q15.1
Doosri baar `KeyError`, kyunki `x` ab hai hi nahi. Usse bura woh cell hai jo doosri baar error **nahi** deti, jaise `df["daam"] *= 1.18`. Theek: raw ko `raw` naam se rakho aur ek hi cell mein `df = raw.drop(columns=["x"]).assign(...)`. Kitni baar bhi chalao, nateeja wahi.
### Q15.2
```ml
import numpy as np

CONFIG = {"n": 100, "hissa": 0.7, "seed": 0}

def do_average(n, hissa, seed):
    x = np.random.default_rng(seed).random(n)
    kaat = round(n * hissa)
    return round(float(x[:kaat].mean()), 4), round(float(x[kaat:].mean()), 4)

print(do_average(**CONFIG) == do_average(**CONFIG), do_average(**CONFIG))
```
### Q15.3
1. Yeh project kya karta hai, ek line. 2. Data kahan se milega, aur kis ki ijaazat chahiye. 3. Install ka command. 4. Chalane ka command. 5. Abhi ka nateeja aur baseline. 6. Kisse poochna hai, aur kya kaam nahi karta.
### Q15.4
```ml
import hashlib
from pathlib import Path

def hash_nikalo(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while tukda := f.read(1 << 20):       # 1 MB ek baar mein
            h.update(tukda)
    return h.hexdigest()[:12]

Path("a.csv").write_text("x\n1\n"); pehle = hash_nikalo("a.csv")
Path("a.csv").write_text("x\n2\n")
print(pehle, "->", hash_nikalo("a.csv"))
```
Nateeje ke saath data ka hash bhi likho. Number badle aur hash bhi badla ho to data badla hai, code nahi.
### Q15.5
Git mein: `src/`, `config.toml`, `tests/`, `requirements.lock.txt`. Nahi: `data/raw/` (bada, aur shayad niji; Chapter 69 ka DVC ya cloud storage), `.env` (password), `.venv/` (dobara ban jaata hai), `models/model.joblib` (model registry mein, Chapter 69).
### R3.1
`(4,)`, ek seedhi line jitne bhi 0 se bade hon, `(6,)`, `(12, 2)`.
### R3.2
`df[df.x > 1]` ek naya table deta hai jo copy jaisa hai. Tumne use badla aur woh turant phenk diya gaya. Sahi: `df.loc[df.x > 1, "y"] = 0`.
### R3.3
Doosri table mein key dohrayi hui hai, isliye kuch bikri ki rows do-do baar aa gayi. Pakdo: `d.key.duplicated().sum()`, merge mein `validate="many_to_one"`, aur jod pehle-baad milao.
### R3.4
100 bikri, 3 dukaan. `agg("sum")` se 3 rows: har dukaan ka kul. `transform("sum")` se 100 rows: har bikri ke saamne uski dukaan ka kul. Hissa nikaalna ho to transform.
### R3.5
```ml
import pandas as pd

def top_n(d, group, value, n=2):
    return (d.sort_values(value, ascending=False)
            .groupby(group).head(n)
            .sort_values([group, value], ascending=[True, False]))

d = pd.DataFrame({"class": ["A", "A", "A", "B", "B"],
                  "naam": ["Riya", "Aman", "Sana", "Kabir", "Chhotu"],
                  "number": [90, 70, 80, 60, 95]})
print(top_n(d, "class", "number").to_string(index=False))
```
### R3.6
"Yeh farak bahut bada dikh raha hai, kyunki axis 90 se shuru hai. 0 se dekhein to dono lagbhag barabar hain. Asli farak kitne percent hai?"
### R3.7
Ek, koi cell mita di ya baad mein likhi, par variable tumhare kernel ko yaad tha. Do, cells ulte kram mein chalayi thi. "Restart and Run All" se dono pakad mein aate hain.
### P3
```ml fig
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

def data_banao(seed=11, n=3000):
    rng = np.random.default_rng(seed)
    cust = pd.DataFrame({
        "cust": np.arange(400),
        "sheher": rng.choice(["Delhi", "delhi ", "Pune", "Agra"], 400)})
    orders = pd.DataFrame({
        "order": np.arange(n),
        "cust": rng.integers(0, 410, n),
        "din": pd.Timestamp("2026-01-01")
        + pd.to_timedelta(rng.integers(0, 120, n), unit="D")})
    orders = pd.concat([orders, orders.sample(40, random_state=1)])
    items = pd.DataFrame({
        "order": np.repeat(np.arange(n), 2),
        "cheez": rng.choice(["chai", "biscuit", "sabun", "chawal"], 2 * n,
                            p=[0.4, 0.3, 0.2, 0.1]),
        "ginti": rng.integers(1, 5, 2 * n)})
    daam = {"chai": 120, "biscuit": 30, "sabun": 45, "chawal": 400}
    items["rupaye"] = items.cheez.map(daam) * items.ginti
    return orders, items, cust

def saaf(orders, cust):
    return (orders.drop_duplicates(),
            cust.assign(sheher=cust.sheher.str.strip().str.title()))

def jodo(orders, items, cust):
    d = (items.merge(orders, on="order", how="left", validate="many_to_one")
         .merge(cust, on="cust", how="left", validate="many_to_one")
         .assign(sheher=lambda t: t.sheher.fillna("pata nahi")))
    assert len(d) == len(items) and d.rupaye.sum() == items.rupaye.sum()
    return d

def report(d):
    m = d.groupby(d.din.dt.strftime("%b"), sort=False).rupaye.sum()
    m = m.reindex(["Jan", "Feb", "Mar", "Apr"])
    print("1. Mahine ki bikri:",
          "  ".join(f"{k} {v:,}" for k, v in m.items()))
    top = d.groupby("cheez").rupaye.sum().nlargest(3)
    print("2. Top 3:", ", ".join(f"{k} Rs {v:,}" for k, v in top.items()))
    s = d.groupby("sheher").rupaye.sum().sort_values(ascending=False)
    print("3. Sheher:", ", ".join(f"{k} {v / s.sum():.0%}"
                                  for k, v in s.items()))
    b = d.groupby("cust").order.nunique()
    print(f"4. Dobara aaye: {(b > 1).mean():.1%} (average {b.mean():.1f} "
          "order)")
    din = d.drop_duplicates("order").din.dt.day_name().value_counts()
    print("5. Vyast din:", din.index[0], din.iloc[0],
          "| sabse khaali:", din.index[-1], din.iloc[-1])

def cohort(d):
    o = d.drop_duplicates("order")[["cust", "din"]].copy()
    o["mahina"] = o.din.dt.month                  # ek hi saal ka data hai
    o["pehla"] = o.groupby("cust").mahina.transform("min")
    o["baad"] = o.mahina - o.pehla
    t = o.pivot_table(index="pehla", columns="baad", values="cust",
                      aggfunc="nunique")
    return (100 * t.div(t[0], axis=0)).round(0)

def graph(d):
    h = d.resample("W", on="din").rupaye.sum().iloc[1:-1] / 1000
    fig, ax = plt.subplots(figsize=(7, 3))
    ax.plot(h.index, h, marker="o"); ax.set_ylim(0)
    ax.set_title("Hafte ki bikri lagbhag ek jaisi rahi", loc="left")
    ax.set_ylabel("hazaar Rs"); fig.autofmt_xdate()

orders, items, cust = data_banao()
o, c = saaf(orders, cust)
print(f"jaanch: orders {len(o)}, dohraye {len(orders) - len(o)}, "
      f"bina grahak {(~o.cust.isin(c.cust)).sum()}")
d = jodo(o, items, c)
report(d)
print("\ncohort: pehle mahine wale grahak kitne % wapas aaye")
print(cohort(d).to_string(na_rep="-"))
graph(d)
```
Sheher mein "pata nahi" bhi dikhta hai, yeh jaan-boojh kar hai: data team ko batana hai ki kuch grahak master table mein nahi hain. Graph mein pehla aur aakhri hafta hataya, kyunki woh adhoore the aur line jhoothi giravat dikhati. "Vyast din" Thursday nikla, par ruko: 120 din mein Thursday 18 baar aaya, baaki din 17 baar, aur data random bana hai. Yani yeh farak zyada tar kismat hai. Asli report mein kul ki jagah "ek din ka average" do, aur yeh baat likho (Chapter 10).
