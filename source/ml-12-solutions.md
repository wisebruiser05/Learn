### Q67.1
Kholunga nahi (`pickle.load` ya `joblib.load` nahi). Dost se skops file ya training code maangunga. Zaroori hi ho to band dabbe (alag machine ya container, bina internet, bina apni files) mein kholunga.
### Q67.2
```ml
def had_jaancho(card, row):
    p = [f"{c} nahi mila" for c in card["columns"] if c not in row]
    for c, (a, b) in card["columns"].items():
        if c in row and not a <= row[c] <= b:
            p.append(f"{c}={row[c]}, training mein {a} se {b} tha")
    return p

card = {"columns": {"umar": [18, 70], "kamai": [5, 300]}}
print(had_jaancho(card, {"umar": 40, "kamai": 50}))
print(had_jaancho(card, {"umar": 130}))
```
Had ke bahar hamesha error dena zaroori nahi. Kabhi sirf log karo aur insaan ko bhejo.
### Q67.3
```ml
import os
import joblib
from sklearn.datasets import load_digits
from sklearn.ensemble import RandomForestClassifier

X, y = load_digits(return_X_y=True)
m = RandomForestClassifier(100, random_state=0).fit(X, y)
joblib.dump(m, "a.joblib")
joblib.dump(m, "b.joblib", compress=3)
a, b = os.path.getsize("a.joblib"), os.path.getsize("b.joblib")
print(f"compress wala {b / a:.0%} size ka")
```
Chhota hai, par load mein thoda zyada samay lagta hai. Aur security mein koi farak nahi: joblib bhi pickle hi hai.
### Q67.4
Namoona: "Naam: cycle-daam v3. Kaam: purani cycle ka andaza dikhana. Data: 600 banayi hui cycle, 0-10 saal. Number: test MAE aur 90% had likho. Kamzor: 10 saal se purani. **Mat lagao**: loan ya insurance ki rakam tay karne mein."
### Q67.5
Tab `kholo` ko kuch pata nahi chalega. Mohar alag jagah rakho jahan chor na pahunche: registry ya database. Ya card par **signature** karo apni private key se, aur load par public key se jaancho.
### Q68.1
(a) Online, par kuch minute bhi chalenge. (b) Batch: raat ko list bana lo. (c) Streaming. (d) Online, bahut kam samay mein.
### Q68.2
Client ko lagega sab ka jawab mil gaya, jabki 1,001 se aage wale gum. Chupchaap galti sabse mehngi hoti hai.
```ml
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()

@app.post("/predict/batch")
def batch(gs: list[int]):
    if len(gs) > 1000:
        raise HTTPException(413, "ek baar mein 1000 tak bhejo")
    return [g * 2 for g in gs]

c = TestClient(app)
print(len(c.post("/predict/batch", json=[1] * 1000).json()))
r = c.post("/predict/batch", json=[1] * 1001)
print(r.status_code, r.json())
```
### Q68.3
```ml
import numpy as np

t = np.array([40] * 95 + [900] * 5)
print("average", t.mean(), {f"p{q}": round(float(np.percentile(t, q)), 1)
                            for q in (50, 95, 99)})
```
Average 83 kisi bhi asli user ka samay nahi hai. p50 kehta hai sab theek, p99 kehta hai kuch log 900 ms ruke. p95 bilkul kinare par hai, isliye p99 bhi dekho.
### Q68.4
(1) App shuru hi na ho: turant pata chalega, aur naya kharab version live nahi hoga. (2) App chale, `/health` 503 bole: tab doosre raaste, jaise niyam wala fallback, chal sakte hain. Aam taur par pehla. Jo bilkul mat karna: model na ho aur `/health` "ok" bole.
### Q68.5
Docker har line ko parat (layer) ki tarah yaad rakhta hai. Code roz badalta hai, libraries kabhi-kabhi. Requirements pehle ho to code badalne par library dobara install nahi hoti.
### Q69.1
Prediction ka id aur samay, model ka version, input ke features (ya unka nishaan), jawab, threshold. Model version se registry mein run, run se code ka commit aur data ka hash mil jaata hai. Niji data log mein mat daalo.
### Q69.2
```ml
import subprocess

def commit():
    try:
        r = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                           capture_output=True, text=True, check=True)
        return r.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "git nahi"

print({"depth": 3, "code": commit()})
```
Aur ek baat: commit likhne se pehle dekho ki koi badlaav bina commit ka to nahi (`git status --porcelain` khaali ho). Warna commit sach nahi batata.
### Q69.3
```ml
def badla(a, b):
    return {k: (a.get(k), b.get(k)) for k in sorted(a.keys() | b.keys())
            if a.get(k) != b.get(k)}

print(badla({"depth": 3, "lr": 0.1, "data": "25e2"},
            {"depth": 8, "lr": 0.1, "data": "0492", "seed": 1}))
```
Yahan data bhi badal gaya hai. Isliye number ka farak depth ki wajah se hai, yeh nahi keh sakte.
### Q69.4
`get_model_version_by_alias("gaanth", "champion")` se dekho abhi kaunsa hai, phir `set_registered_model_alias("gaanth", "champion", purana_version)`. Code ya server nahi badla. Bas dhyan: chalta hua server model memory mein rakhe hai, use dobara load karwana padega.
### Q69.5
Git har version ki poori copy rakhta hai, clone bhaari ho jaata hai, aur niji data hamesha ke liye itihaas mein. DVC Git mein sirf hash rakhta hai, asli file alag storage mein, jahan se mitayi bhi ja sakti hai.
### Q70.1
(a) Invariance. (b) Directional. (c) Minimum functionality.
### Q70.2
```ml
def rows_jaancho(aaj, pichhle):
    if not pichhle:
        return ["itihaas nahi, haath se dekho"]
    avg = sum(pichhle) / len(pichhle)
    return [f"aaj {aaj} rows, aam din {avg:.0f}"] if aaj < avg / 2 else []

print(rows_jaancho(980, [1000, 1100, 900]))
print(rows_jaancho(120, [1000, 1100, 900]))
```
Yeh chhoti jaanch bahut kaam ki hai: aadha data gum hone par baaki saare number theek dikhte hain.
### Q70.3
```ml pytest
import pandas as pd
import pytest

COLS = ["mahine", "plan"]
PLAN = {"basic": 0, "gold": 1}

def feature(d):
    f = d[COLS].assign(plan=d.plan.map(PLAN))
    if f.plan.isna().any():
        raise ValueError("anjaan plan")
    return f

def test_kram_hamesha_same():
    d = pd.DataFrame({"plan": ["gold"], "faltu": [1], "mahine": [3]})
    assert list(feature(d).columns) == COLS

def test_anjaan_plan_par_shor():
    with pytest.raises(ValueError, match="anjaan plan"):
        feature(pd.DataFrame({"plan": ["platinum"], "mahine": [3]}))
```
Chapter wala `feature` anjaan plan ko chupchaap `NaN` bana deta tha. Boosting use nigal leta, aur kisi ko pata na chalta.
### Q70.4
(1) Seed tay nahi (data, model, split). (2) Had aaj ke number se bilkul chipki hui. (3) Test bahar ki cheez par tika: network, aaj ki tareekh, kai thread ka kram. Ilaaj: seed, thodi dheeli had, chhota tay data.
### Q70.5
"Gold hamare sabse zyada paisa dene wale grahak hain, aur unke liye model bigda. Average basic walon ki ginti se badha." Raasta: gold ka data ya vazan badhao, ya gold ke liye purana model chalne do. CI ko haath se band mat karo.
### Q71.1
(a) Data drift, aur shayad concept bhi: gaon mein rishta alag ho sakta hai. (b) Concept drift. (c) Data drift: photo ka rang aur size badla, cheez wahi.
### Q71.2
(0.8 - 0.5) x ln(1.6) + (0.2 - 0.5) x ln(0.4) = 0.141 + 0.275 = **0.416**. 0.25 se upar, dekhna padega.
### Q71.3
```ml
import numpy as np
from collections import Counter

def psi_cat(p, n, eps=1e-3):
    a, b = Counter(p), Counter(n)
    kul = 0
    for k in sorted(a.keys() | b.keys()):
        x, y = a[k] / len(p) + eps, b[k] / len(n) + eps
        kul += (y - x) * np.log(y / x)
    return round(float(kul), 3)

p = ["basic"] * 80 + ["gold"] * 20
print("same       ", psi_cat(p, p))
print("naya plan  ", psi_cat(p, ["basic"] * 70 + ["gold"] * 15
                                + ["platinum"] * 15))
```
Bina `eps` ke naye plan par `ln(0.15 / 0)` anant ho jaata. PSI bada aaya, theek. Par nayi category ke liye alag, seedha alert bhi rakho: model ne use kabhi dekha hi nahi.
### Q71.4
Roz: rows, khaali khaane, nayi category. Har hafte: 5 bade feature ka PSI aur andaze ka average. Har hafte: 50 kismat se chune case haath se jaancho, jaldi wala label. Har mahine: 60 din purane andaze ka asli number, group ke saath.
### Q71.5
Nahi. Rows bahut hain, isliye chhota sa farak bhi "pakka" dikh raha hai. PSI kehta hai farak itna chhota hai ki asar nahi padega. Log mein likho, alarm nahi.
### Q72.1
(1) Offline metric aur business ka number alag cheez naapte hain. (2) Live mein feature alag ban rahe hain (skew) ya jawab der se aata hai. (3) Test mein log kam the, 2% ka asar pakda hi nahi ja sakta tha. Aur bhi: purana data purane model ke faislon se bana tha.
### Q72.2
```ml
import numpy as np
from scipy.stats import norm

def kitne_log(p, badhat, alpha=0.05, power=0.8):
    z = norm.ppf(1 - alpha / 2) + norm.ppf(power)
    q = p + badhat
    return int(np.ceil(z ** 2 * (p * (1 - p) + q * (1 - q)) / badhat ** 2))

n = kitne_log(0.03, 0.003)
print(f"har taraf {n:,} log, {int(np.ceil(2 * n / 5000))} din")
```
Poore hafte mein gol karo (22 ki jagah 28 din), kyunki Sunday aur Monday ke log alag hote hain.
### Q72.3
```ml
def kya_badlein(champ, chall, had=0.005, girawat=0.02):
    if chall["kul"] - champ["kul"] < had:
        return False, "average mein itna behtar nahi"
    for g in champ["group"]:
        g2 = chall["group"].get(g)
        if g2 is None or champ["group"][g] - g2 > girawat:
            return False, f"group {g} mein gira"
    return True, "badlo"

c = {"kul": 0.80, "group": {"basic": 0.80, "gold": 0.75}}
print(kya_badlein(c, {"kul": 0.83, "group": {"basic": 0.85, "gold": 0.70}}))
print(kya_badlein(c, {"kul": 0.83, "group": {"basic": 0.83, "gold": 0.76}}))
```
### Q72.4
Uske vyavhaar par dono ka asar hai, to kaunse ne kya kiya pata nahi. User bhi uljhega: subah kuch dikha, shaam ko kuch aur. Hash se baanto, taaki ek user ek hi taraf rahe.
### Q72.5
Jinhe offer mila aur ruke, unka label "nahi gaya" ban gaya. Naya model seekhega ki aise log khatre mein nahi hain, aur agli baar offer nahi dega. Model ne apna hi data badal diya. Ilaaj: chhote hisse ko kismat se offer **mat** do (control), aur training mein likho kisko offer mila tha.
### Q73.1
College ka naam: ilaaka, paisa aur jaati ka ishaara ho sakta hai. Cricket club: gender ya sheher ka. Python ke saal: kaam se seedha juda hai, par umar ka bhi thoda ishaara. Har ek ke liye poochho: kaam ke liye zaroori hai? group ka pata deta hai?
### Q73.2
```ml
import numpy as np
import pandas as pd

def group_report(y, haan, group, kam=30):
    d = pd.DataFrame({"y": y, "haan": haan, "g": group})
    out = {}
    for g, k in d.groupby("g"):
        laayak = k[k.y == 1]
        out[g] = {"log": len(k), "chune": round(k.haan.mean(), 2),
                  "recall": (round(laayak.haan.mean(), 2)
                             if len(laayak) >= kam else "kam data")}
    return pd.DataFrame(out).T

r = np.random.default_rng(0)
g = r.choice(["A", "B", "C"], 1000, p=[.6, .37, .03])
y = r.random(1000) < 0.4
print(group_report(y, r.random(1000) < np.where(y, .8, .2), g))
```
"Kam data" likhna imaandaari hai. 8 logon par nikla recall kisi ko dikhana galat faisla karwata hai.
### Q73.3
"Laayak logon mein se A ke 78% aur B ke 47% ko loan mila (sirf kamai par, had 0.6). Wajah: B ki nakad kamai data mein kam likhi hai. Isliye B ke mana hue logon ko insaan dobara dekhega. Har mahine yeh dono number naape jaayenge, farak 10 point se zyada ho to model rukega." Aakhri had tumhari team ka faisla hai.
### Q73.4
Average se shor kat jaata hai aur asli number nikal aata hai. Har jawab thoda raaz kharch karta hai: 10 sawaal = kul epsilon 10. Ilaaj: kul **privacy budget** tay karo, khatam to jawab band. Ya wahi sawaal dobara aaye to wahi purana jawab do.
### Q73.5
(1) Agli tay training mein uski row nahi hogi. Raw data aur features dono se mitao, aur likho kis tareekh ke model se bahar hua. (2) Model ne kisi ek ko yaad to nahi rakha? Bade model aur bahut kam rows mein yeh ho sakta hai, tab jaldi dobara sikhao. Kitni jaldi zaroori hai, yeh vakeel se poochho.
### Q74.1
Kaam: app mein "35 min" dikhana. Number: MAE minute mein, aur 10 min se zyada der kitni baar. Had: 200 ms, dinner ka peak. Label: asli pahunchne ka samay, usi din. Feature: doori, restaurant ka abhi ka bojh, mausam, ghanta. Baseline: doori ka seedha niyam, phir boosting quantile ke saath. Jaanch: samay se baanto, sheher ke hisaab se. Serving: online, model band ho to niyam. Nazar: baarish aur tyohaar ke din, MAE roz.
### Q74.2
```ml
import numpy as np

rng = np.random.default_rng(0)
n = 200_000
fraud = rng.random(n) < 0.002
rakam = rng.lognormal(6.5, 1.1, n)
score = np.where(fraud, rng.beta(4, 2.5, n), rng.beta(1.2, 9, n))
hadein = np.arange(0.2, 0.95, 0.05)
for galat in (25, 200):
    k = [(rakam * (fraud & (score <= h))).sum()
         + galat * (~fraud & (score > h)).sum() for h in hadein]
    print(f"galat rokna Rs {galat}: had {hadein[np.argmin(k)]:.2f}, "
          f"kharcha Rs {min(k):,.0f}")
```
Upar jaati hai: galat rokna mehnga ho to sirf pakke shak par roko.
### Q74.3
Precision-recall ka graph, har had par: kitne fraud pakde, kitne seedhe grahak roke, aur kul kharcha rupaye mein. "95% recall par roz itne seedhe log rukenge. Chahiye?" Faisla unka, number hamare. Beech ka raasta: rokne ki jagah OTP maangna.
### Q74.4
Log upar wali cheez zyada click karte hain, kyunki dikhi pehle, zaroori nahi ki pasand zyada thi. Training mein model seekhega "jo pehle upar tha woh achha hai", aur use upar hi rakhega. Ilaaj: jagah ko training mein feature banao aur live mein sabko ek hi jagah do, aur thodi jagah kismat se bharo.
### Q74.5
(1) Sawaal aur kisko chahiye. (2) Data: kahan se, banaya hua ho to saaf likho. (3) Baseline aur mera number, usi test par. (4) Kaise chalayein, ek command. (5) Faisle aur wajah. (6) Kya nahi chala. (7) Kahan fail hota hai, kahan mat lagao.
### R12.1
pickle/joblib: apni team, wahi version, bharose ki file. skops: scikit-learn ka model jo kahin aata-jaata hai. ONNX: bina Python ya doosri bhasha mein sirf jawab chahiye.
### R12.2
(1) Feature banane ka code dono jagah ek hi hai? Ek row dono raaste se chala kar milao. (2) Library ka version aur model ka version same? (3) Column ka kram, unit aur khaali khaane: API `null` ko 0 to nahi bana rahi?
### R12.3
Code ka commit, data ka version (hash), settings aur seed, library ke version, aur nateeja saath mein model file.
### R12.4
Data drift: input ki shakal badli. Concept drift: wahi input, jawab alag. Bina label sirf data drift aur andaze ki shakal. Concept ke liye label chahiye.
### R12.5
```ml
import math

def psi_haath(p, q, eps=1e-6):
    if len(p) != len(q):
        raise ValueError("dabbe barabar hone chahiye")
    return sum((b - a) * math.log((b + eps) / (a + eps))
               for a, b in zip(p, q))

print(round(psi_haath([0.2, 0.8], [0.2, 0.8]), 3),
      round(psi_haath([0.2, 0.8], [0.5, 0.5]), 3))
```
### R12.6
Shadow: "tootta to nahi, aur jawab kitne alag?" Canary: "thode logon par koi bada nuksaan?" A/B: "business ka number sach mein badha?"
### R12.7
"Har group ka recall aur galat alarm alag-alag kitna hai?" aur "kis group ka data kam hai, aur label khud kisi purane jhukaav se to nahi bana?"
### R12.8
Churn: aaj ka offer kal ki list se, ya sirf shikayat wale niyam par. Fraud: niyam aur OTP, payment band nahi. Recommendation: popular list, jo pehle se bani rakhi ho.
### P12
Aath file. Har ek chhoti, aur feature banane ka code sirf **ek** jagah. Pehle data:
```ml file=churn_data.py
"""Banaya hua data. Asli company ka nahi."""
import numpy as np
import pandas as pd

SHURU = pd.Timestamp("2025-01-01")

def banao(n=7000, seed=0, din=330):
    r = np.random.default_rng(seed)
    grahak, ghatna = [], []
    for g in range(n):
        gold = r.random() < 0.25
        t = join = int(r.integers(-400, din))
        rakam = 399 if gold else 199
        kab = kaaran = None
        while t < din:
            ghatna.append((g, t, "recharge", rakam))
            sh = r.poisson(0.35)               # is mahine ki shikayat
            ghatna += [(g, t + int(r.integers(1, 20)), "shikayat", 0)
                       for _ in range(sh)]
            z = -3.8 + 2.0 * sh - 0.6 * gold - 0.002 * (t - join)
            if r.random() < 1 / (1 + np.exp(-z)):
                kab, kaaran = t + 24, str(r.choice(["mehnga", "network"]))
                break
            t += int(np.clip(r.normal(24, 3), 15, 30))
        grahak.append((g, join, "gold" if gold else "basic", kab, kaaran))
    G = pd.DataFrame(grahak, columns=["id", "shuru", "plan", "band_din",
                                      "band_karne_ka_kaaran"])
    E = pd.DataFrame(ghatna, columns=["id", "tareekh", "kism", "rakam"])
    G["shuru"] = SHURU + pd.to_timedelta(G.shuru, unit="D")
    E["tareekh"] = SHURU + pd.to_timedelta(E.tareekh, unit="D")
    return G.drop(columns="band_din"), E[E.tareekh < SHURU +
                                         pd.Timedelta(days=din)]

def jaancho(G, E):
    p = []
    if G.id.duplicated().any():
        p.append("grahak id dohraye")
    if not E.id.isin(G.id).all():
        p.append("ghatna mein anjaan grahak")
    if not set(E.kism) <= {"recharge", "shikayat"}:
        p.append("nayi kism ki ghatna")
    if not set(G.plan) <= {"basic", "gold"}:
        p.append("naya plan")
    if E[["id", "tareekh", "kism"]].isna().any().any():
        p.append("khaali khaane")
    if not E[E.kism == "recharge"].rakam.between(10, 5000).all():
        p.append("rakam had ke bahar")
    return p
```
Feature aur label. Snapshot se pehle ka hi data chhune diya jaata hai, pehli line mein:
```ml file=churn_features.py
import pandas as pd

COLS = ["mahine", "gold", "din_se_recharge", "recharge_90",
        "avg_gap", "shikayat_30", "shikayat_90"]
DIN = lambda k: pd.Timedelta(days=k)

def features(G, E, tareekh):
    s = pd.Timestamp(tareekh)
    E = E[E.tareekh < s]                       # bhavishya yahin kat gaya
    R, S = E[E.kism == "recharge"], E[E.kism == "shikayat"]
    G = G[G.shuru < s].set_index("id")
    f = pd.DataFrame(index=G.index)
    f["mahine"] = (s - G.shuru).dt.days / 30
    f["gold"] = (G.plan == "gold").astype(int)
    f["din_se_recharge"] = (s - R.groupby("id").tareekh.max()).dt.days
    ginti = lambda d, k: d[d.tareekh >= s - DIN(k)].groupby("id").size()
    f["recharge_90"] = ginti(R, 90)
    f["avg_gap"] = R.sort_values("tareekh").groupby("id").tareekh.agg(
        lambda x: x.diff().dt.days.mean())
    f["shikayat_30"], f["shikayat_90"] = ginti(S, 30), ginti(S, 90)
    f = f[f.din_se_recharge <= 30]             # sirf abhi chalu grahak
    kaam = ["recharge_90", "shikayat_30", "shikayat_90"]
    return f.fillna({c: 0 for c in kaam})[COLS].astype(float)

def label(E, ids, tareekh):                    # 30 din mein recharge nahi
    s = pd.Timestamp(tareekh)
    R = E[(E.kism == "recharge") & (E.tareekh >= s)
          & (E.tareekh < s + DIN(30))]
    return (~ids.isin(R.id)).astype(int)
```
`avg_gap` naye grahak ka khaali reh jaata hai. Boosting ise khud sambhalta hai, logistic ke liye bharenge.

Training: baseline, do model, chhoti tuning, had, test, card:
```ml file=churn_train.py
import json
import numpy as np
import pandas as pd
import skops.io as sio
from churn_data import banao, jaancho
from churn_features import COLS, features, label
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score as pr_auc
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

OFFER, NUKSAAN, ROKTA = 50, 600, 0.4
TRAIN = ["2025-05-01", "2025-05-31", "2025-06-30", "2025-07-30"]
VAL, TEST = "2025-08-29", "2025-09-28"         # label khatam, tab agla

def snapshot(G, E, s):
    X = features(G, E, s)
    return X, label(E, X.index, s)

def bachat(y, haan):                           # Rs, 1,000 grahak par
    return (NUKSAAN * ROKTA * (haan & (y == 1)).sum()
            - OFFER * haan.sum()) / len(y) * 1000

def boost(leaf, lr):
    return HGB(max_iter=120, max_leaf_nodes=leaf, learning_rate=lr,
               min_samples_leaf=40, random_state=0,
               monotonic_cst={"shikayat_30": 1})

def main(n=7000):
    G, E = banao(n)
    dikkat = jaancho(G, E)
    if dikkat:
        raise SystemExit(f"data kharab: {dikkat}")
    print(f"data theek: {len(G):,} grahak, {len(E):,} ghatna (banaya hua)")
    tukde = [snapshot(G, E, s) for s in TRAIN]
    X = pd.concat([x for x, _ in tukde], ignore_index=True)
    y = np.concatenate([t for _, t in tukde])
    (Xv, yv), (Xt, yt) = snapshot(G, E, VAL), snapshot(G, E, TEST)
    print(f"train {len(X):,} | validation {len(Xv):,} | test {len(Xt):,}"
          f" | churn {y.mean():.1%}, {yv.mean():.1%}, {yt.mean():.1%}")

    models = {"logistic": make_pipeline(
        SimpleImputer(strategy="median"), StandardScaler(),
        LogisticRegression())}
    for leaf in (4, 8, 16):
        for lr in (0.03, 0.1):
            models[f"boosting leaf={leaf} lr={lr}"] = boost(leaf, lr)
    print(f"{'baseline din_se_recharge':<27} PR-AUC "
          f"{pr_auc(yv, Xv.din_se_recharge):.3f}")
    num = {k: pr_auc(yv, m.fit(X, y).predict_proba(Xv)[:, 1])
           for k, m in models.items()}
    for k, v in sorted(num.items(), key=lambda a: -a[1])[:3]:
        print(f"{k:<27} PR-AUC {v:.3f}")
    print(f"{'logistic':<27} PR-AUC {num['logistic']:.3f}")
    naam = max(num, key=num.get)
    m = models[naam]

    pv, pt = m.predict_proba(Xv)[:, 1], m.predict_proba(Xt)[:, 1]
    hadein = np.arange(0.02, 0.9, 0.01)
    had = round(float(max(hadein, key=lambda h: bachat(yv, pv >= h))), 2)
    print(f"chuna: {naam}, had {had} "
          f"(kaagaz par {OFFER / (NUKSAAN * ROKTA):.2f})")
    print(f"test: PR-AUC {pr_auc(yt, pt):.3f}, tukka {yt.mean():.3f}")
    for k, h in (("sabko offer", pt >= 0), ("sirf shikayat wale",
                 (Xt.shikayat_30 > 0).to_numpy()), ("model", pt >= had)):
        print(f"  {k:<19} offer {h.mean():4.0%}, bachat per 1,000: "
              f"Rs {bachat(yt, h):>7,.0f}")
    for g in (0, 1):
        k = (Xt.gold == g).to_numpy()
        print(f"  {'gold' if g else 'basic':<6} PR-AUC "
              f"{pr_auc(yt[k], pt[k]):.3f}, tukka {yt[k].mean():.3f}")

    sio.dump(m, "churn.skops")
    X.to_csv("train_features.csv", index=False)     # drift ke liye
    with open("card.json", "w") as f:
        json.dump({"version": "churn-1", "had": had, "model": naam,
                   "data": "banaya hua, 4 snapshot, May-July 2025",
                   "test_pr_auc": round(float(pr_auc(yt, pt)), 3),
                   "kaam": "offer kisko dein",
                   "mat_lagao": "daam badhane ya service rokne mein",
                   "columns": COLS}, f, indent=2)
    return m, Xt, yt

if __name__ == "__main__":
    main()
```
```ml
import runpy
runpy.run_path("churn_train.py", run_name="__main__")
```
Padho kya nikla:

- Churn sirf 6% hai, isliye accuracy nahi, **PR-AUC**. Tukka 0.060, baseline 0.178, logistic 0.310, boosting 0.357. Test par 0.360: validation se mel khaata hai, matlab chunne mein ratta nahi hua.
- Boosting ki teeno setting lagbhag barabar (0.354 se 0.357). Tuning se zyada kaam features ne kiya. Isliye 6 setting par ruk gaye.
- Had validation se 0.22 aayi, kaagaz ka hisaab 50 / 240 = 0.21. Dono paas hain, to model ke chance theek calibrated hain.
- "Sabko offer" aur "sirf shikayat wale ko offer", dono mein company ko **nuksaan**. Model sirf 4% ko offer deta hai aur har 1,000 grahak par kareeb Rs 2,758 bachata hai. README mein yahi line sabse upar likho. `ROKTA = 0.4` humne maana hai, naapa nahi: neeche A/B test dekho.
- `gold` ka number basic se thoda kam hai, par unka tukka bhi kam (0.042). Har group ko uske tukke se tolo.

API. Woh bane-banaye feature nahi maangti, kachchi ghatna maangti hai, aur wahi `features()` chalati hai:
```ml file=churn_api.py
import json
from contextlib import asynccontextmanager
from datetime import date
from typing import Literal

import pandas as pd
import skops.io as sio
from churn_features import features
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

# yeh type humne khud padh kar pakka kiya hai
BHAROSA = ["sklearn.ensemble._hist_gradient_boosting.predictor."
           "TreePredictor"]

class Ghatna(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tareekh: date
    kism: Literal["recharge", "shikayat"]
    rakam: int = Field(0, ge=0, le=5000)

class Sawaal(BaseModel):
    model_config = ConfigDict(extra="forbid")
    aaj: date
    shuru: date
    plan: Literal["basic", "gold"]
    ghatna: list[Ghatna] = Field(min_length=1, max_length=500)

@asynccontextmanager
async def lifespan(app):
    app.state.model = sio.load("churn.skops", trusted=BHAROSA)
    with open("card.json") as f:
        app.state.card = json.load(f)
    yield

app = FastAPI(lifespan=lifespan)

@app.get("/health")
def health(request: Request):
    return {"ok": True, "version": request.app.state.card["version"]}

@app.post("/predict")
def predict(q: Sawaal, request: Request):
    G = pd.DataFrame([{"id": 0, "shuru": pd.Timestamp(q.shuru),
                       "plan": q.plan}])
    E = pd.DataFrame([{"id": 0, **g.model_dump()} for g in q.ghatna])
    E["tareekh"] = pd.to_datetime(E.tareekh)
    X = features(G, E, q.aaj)
    if X.empty:
        raise HTTPException(409, "30 din se recharge nahi, chalu nahi hai")
    s = request.app.state
    p = float(s.model.predict_proba(X)[0, 1])
    return {"chance": round(p, 3), "offer_do": p >= s.card["had"],
            "version": s.card["version"]}
```
```ml
from churn_api import app
from fastapi.testclient import TestClient

r = lambda d: {"tareekh": d, "kism": "recharge", "rakam": 199}
s = lambda d: {"tareekh": d, "kism": "shikayat"}
khush = {"aaj": "2025-10-01", "shuru": "2024-12-01", "plan": "gold",
         "ghatna": [r("2025-08-03"), r("2025-08-27"), r("2025-09-20")]}
naraaz = {"aaj": "2025-10-01", "shuru": "2025-08-10", "plan": "basic",
          "ghatna": [r("2025-08-10"), r("2025-09-04"),
                     s("2025-09-10"), s("2025-09-12"), s("2025-09-15")]}
with TestClient(app) as c:
    print(c.get("/health").json())
    for q in (khush, naraaz):
        print(c.post("/predict", json=q).json())
    for bura in ({**khush, "plan": "platinum"}, {**khush, "ghatna": []},
                 {**khush, "aaj": "2026-03-01"}):
        a = c.post("/predict", json=bura)
        print(a.status_code, str(a.json()["detail"])[:60])
```
Test file. Pehla test sabse zaroori hai:
```ml pytest
import numpy as np
import pandas as pd
import pytest
import skops.io as sio
from churn_api import BHAROSA, app
from churn_data import banao, jaancho
from churn_features import COLS, features, label
from fastapi.testclient import TestClient
from sklearn.metrics import average_precision_score as pr_auc

S = "2025-09-28"

@pytest.fixture(scope="module")
def d():
    return banao(1500, seed=7)                 # naye grahak

@pytest.fixture(scope="module")
def m():
    return sio.load("churn.skops", trusted=BHAROSA)

def test_bhavishya_nahi_dikhta(d):             # leakage
    G, E = d
    pehle = features(G, E, S)
    E2 = E[E.tareekh < S]                      # aage ka sab mita do
    pd.testing.assert_frame_equal(pehle, features(G, E2, S))
    aage = pd.DataFrame({"id": G.id, "tareekh": pd.Timestamp(S),
                         "kism": "shikayat", "rakam": 0})
    pd.testing.assert_frame_equal(
        pehle, features(G, pd.concat([E, aage]), S))

def test_jaal_wala_column_nahi(d):
    G, E = d
    assert "band_karne_ka_kaaran" not in COLS
    G2 = G.assign(band_karne_ka_kaaran="mehnga")
    pd.testing.assert_frame_equal(features(G, E, S), features(G2, E, S))

def test_data_jaanch(d):
    G, E = d
    assert jaancho(G, E) == []
    assert jaancho(pd.concat([G, G[:1]]), E) == ["grahak id dohraye"]
    assert jaancho(G, E.assign(kism="xyz")) != []

def test_kam_se_kam_number(d, m):
    G, E = d
    X = features(G, E, S)
    y = label(E, X.index, S)
    assert pr_auc(y, m.predict_proba(X)[:, 1]) > 1.5 * y.mean()

def test_shikayat_badhe_to_khatra_na_ghate(d, m):
    X = features(*d, S)
    p = m.predict_proba(X)[:, 1]
    q = m.predict_proba(X.assign(shikayat_30=X.shikayat_30 + 1))[:, 1]
    assert (q >= p - 1e-9).all()

def test_api_aur_training_ek_jawab(d, m):      # skew
    G, E = d
    X = features(G, E, S)
    with TestClient(app) as c:
        for g in X.index[:5]:
            k, e = G.set_index("id").loc[g], E[(E.id == g) & (E.tareekh < S)]
            q = {"aaj": S, "shuru": str(k.shuru.date()), "plan": k.plan,
                 "ghatna": [{"tareekh": str(t.date()), "kism": a,
                             "rakam": int(b)} for t, a, b in
                            zip(e.tareekh, e.kism, e.rakam)]}
            seedha = m.predict_proba(X.loc[[g]])[0, 1]
            api = c.post("/predict", json=q).json()["chance"]
            assert api == pytest.approx(seedha, abs=0.001)
```
Drift report. Aam mahina, aur ek mahina jisme app ne aadhi recharge likhi hi nahi:
```ml file=drift.py
import numpy as np
import pandas as pd

def psi(p, n, dabbe=8):
    p, n = p.dropna(), n.dropna()
    k = np.unique(np.quantile(p, np.linspace(0, 1, dabbe + 1)[1:-1]))
    h = lambda x: np.bincount(np.searchsorted(k, x),
                              minlength=len(k) + 1) / len(x) + 1e-3
    return float(((h(n) - h(p)) * np.log(h(n) / h(p))).sum())

def report(purana, naya, had=0.25):
    d = pd.DataFrame({
        "PSI": {c: psi(purana[c], naya[c]) for c in purana},
        "khaali_pehle": purana.isna().mean(), "khaali_ab": naya.isna().mean()})
    d["haal"] = np.where(d.PSI > had, "DEKHO", "theek")
    return d.round(2)
```
```ml
import pandas as pd
from churn_data import banao
from churn_features import features
from drift import report

purana = pd.read_csv("train_features.csv")
G, E = banao(seed=5)
S = "2025-10-28"
print("aam mahina")
print(report(purana, features(G, E, S)))
gum = (E.tareekh > "2025-08-15") & (E.kism == "recharge")
toota = E.drop(E[gum].sample(frac=0.5, random_state=0).index)
print("\naadhi recharge gum")
print(report(purana, features(G, toota, S)))
```
Aam mahine mein sab "theek". Toote mahine mein `recharge_90` aur `avg_gap` turant pakde gaye. Yahan grahak nahi badle, **data toota**. Aise mein dobara training galat hoti: model seekh leta ki sab log kam recharge karte hain. Pehla phone data team ko. Aur `din_se_recharge` ka PSI kam raha, kyunki features sirf unhe rakhte hain jinka recharge 30 din ke andar dikha. Isliye "aaj kitne chalu grahak mile" ki ginti bhi roz dekho.

CI aur Dockerfile. CI ko `actionlint` se jaancha. Docker is computer par band hai, isliye Dockerfile chalayi nahi:
```yaml file=.github/workflows/churn.yml
name: churn-ci
on:
  push:
    branches: [main]
  pull_request:
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.14"
          cache: pip
      - run: pip install -r requirements.txt
      - name: training shuru se ant tak
        run: python churn_train.py
      - name: test
        run: pytest -q
```
```vsh
actionlint .github/workflows/churn.yml && echo "churn.yml sahi hai"
```
```dockerfile norun
FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY churn_api.py churn_features.py churn.skops card.json ./
RUN useradd --create-home chalak
USER chalak
EXPOSE 8000
CMD ["uvicorn", "churn_api:app", "--host", "0.0.0.0", "--port", "8000"]
```
Extra challenge: offer ne sach mein kitne roke? Banayi hui duniya, jisme kuch log offer se rukte hain, kuch waise bhi rukte, aur kuch kabhi nahi:
```ml
import numpy as np

rng = np.random.default_rng(0)
n = 20_000                                     # model ne khatra bola
kism = rng.choice(["rukega", "offer se", "jayega"], n, p=[.55, .15, .30])
offer = rng.random(n) < 0.5                    # sikka: aadhe ko
ruka = (kism == "rukega") | ((kism == "offer se") & offer)
a, b = ruka[offer].mean(), ruka[~offer].mean()
se = np.sqrt(a * (1 - a) / offer.sum() + b * (1 - b) / (~offer).sum())
print(f"offer wale ruke {a:.1%}, bina offer {b:.1%}")
print(f"offer ka asli asar {a - b:.1%} "
      f"(had {a - b - 1.96 * se:.1%} se {a - b + 1.96 * se:.1%})")
print(f"Rs per grahak: {600 * (a - b) - 50:.0f} "
      f"(galat hisaab, 'offer liya aur ruka': {600 * a - 50:.0f})")
```
Bina control group ke hum bolte "offer walon mein 69.5% ruke, wah!" Par 55.1% to bina offer bhi ruk rahe the. Asli asar 14.4%. Isliye `ROKTA` ko andaze se nahi, aise test se bharo, phir had dobara nikaalo. Yahi number batata hai ki offer un par lagao jo **offer se** badalte hain. Model churn ka chance batata hai, offer ka asar nahi: dono alag sawaal hain.

README mein yeh bhi likho: data banaya hua hai, asli company par number alag honge, aur model daam badhane ya service rokne ke liye nahi hai.
