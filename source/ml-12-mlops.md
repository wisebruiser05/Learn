# Part 12: MLOps, model ko asli duniya mein zinda rakhna

## 67. Model ko sambhal kar rakho: achaar ki barni

### Kahani
Dadi aam ka achaar barni mein bharti hain aur upar parchi lagati hain: kab bana, kaunse aam, kitna namak, kab tak chalega. Bina parchi ki barni koi nahi kholta. Ek baar padosi ne bina naam ki barni bheji. Dadi ne kholne se mana kar diya: "pata nahi andar kya hai". Model ki file bhi barni hai. Parchi lagao, aur anjaan barni mat kholo.

### Matlab kya hai
- **Serialize** = memory wale model ko file mein likhna. Load = wapas zinda karna.
- **pickle / joblib** = Python ki cheez ko waise ka waisa file mein. joblib bade array par tez hai, andar pickle hi hai.
- **Pickle ka khatra**: load karte waqt file ke andar likha **code chal sakta hai**. Anjaan file kabhi mat kholo.
- **skops** = scikit-learn ke liye safe format. Ajeeb type mile to pehle naam batata hai, chupchaap nahi chalata.
- **ONNX** = sirf hisaab ka naksha, Python object nahi. Doosri bhasha ya doosre server par bhi chalta hai. Har model ya apna banaya transformer nahi badalta.
- **Version** = kis scikit-learn se bana. Doosre version mein load karna scikit-learn support nahi karta: chal bhi jaye to jawab galat ho sakta hai.
- **Signature** = model kya khaata hai, kya deta hai: column ke naam, type, had.
- **Model card** = parichay: kis kaam ka, kis kaam ka nahi, kis data par, kitna sahi, kahan kamzor.

| Kya chahiye | Kya lo |
|---|---|
| Apni hi team, wahi version | joblib |
| File kahin bahar se aa sakti hai | skops |
| Java ya phone par chalana, bina Python | ONNX |
| Neural network | `state_dict` (Chapter 61) ya safetensors |

### Code
Pehle dekho pickle kyun khatarnaak hai. Yahan code sirf ek line chhaapta hai, chor kuch bhi kar sakta tha:

```ml
import pickle

class Barni:
    def __reduce__(self):                      # load par yeh chalega
        return print, ("tumhare computer par mera code chal gaya!",)

file = pickle.dumps(Barni())
print("file bani,", len(file), "bytes. Ab kholte hain:")
pickle.loads(file)
```

Ab model ko poori parchi ke saath rakho aur kholte waqt parchi jaancho:

```ml file=barni.py
import hashlib
import json
from pathlib import Path

import sklearn
import skops.io as sio

def rakho(model, folder, card):
    d = Path(folder); d.mkdir(parents=True, exist_ok=True)
    sio.dump(model, d / "model.skops")
    nishaan = hashlib.sha256((d / "model.skops").read_bytes()).hexdigest()
    card = {**card, "sklearn": sklearn.__version__, "sha256": nishaan}
    (d / "card.json").write_text(json.dumps(card, indent=2))

def kholo(folder, bharosa=()):
    d = Path(folder)
    card = json.loads((d / "card.json").read_text())
    file = d / "model.skops"
    if hashlib.sha256(file.read_bytes()).hexdigest() != card["sha256"]:
        raise ValueError("file badal gayi hai, mat kholo")
    if card["sklearn"] != sklearn.__version__:
        raise ValueError(f"model {card['sklearn']} par bana tha")
    ajeeb = set(sio.get_untrusted_types(file=file)) - set(bharosa)
    if ajeeb:
        raise ValueError(f"anjaan type: {sorted(ajeeb)}")
    return sio.load(file, trusted=list(bharosa)), card
```

```ml
from pprint import pformat
from barni import kholo, rakho
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_breast_cancer(return_X_y=True, as_frame=True)
X = X[["mean radius", "mean texture", "mean smoothness"]]
Xtr, Xte, ytr, yte = train_test_split(X, y, stratify=y, random_state=0)
m = make_pipeline(StandardScaler(), LogisticRegression()).fit(Xtr, ytr)
rakho(m, "v1", {
    "naam": "gaanth-jaanch", "version": "v1",
    "kaam": "padhai ke liye. Ilaaj ka faisla isse mat lo",
    "data": "scikit-learn ka breast cancer data, 426 train rows",
    "test_accuracy": round(m.score(Xte, yte), 3),
    "columns": {c: [round(float(Xtr[c].min()), 3),
                    round(float(Xtr[c].max()), 3)] for c in X}})
naya, card = kholo("v1")
print(pformat({k: v for k, v in card.items() if k != "sha256"},
              width=72, sort_dicts=False))
print("mohar kitni lambi:", len(card["sha256"]))
print("same jawab:", bool((naya.predict(Xte) == m.predict(Xte)).all()))

b = HistGradientBoostingClassifier(max_iter=5).fit(Xtr, ytr)
rakho(b, "v2", card)
try:
    kholo("v2")
except ValueError as e:
    print("ruka:", e)
with open("v1/model.skops", "ab") as f:        # kisi ne file chhedi
    f.write(b"x")
try:
    kholo("v1")
except ValueError as e:
    print("ruka:", e)
```

ONNX mein badalna aisa dikhta hai. `skl2onnx` yahan install nahi, isliye yeh sirf dikhaya hai, chalaya nahi:

```ml norun
import numpy as np
from onnxruntime import InferenceSession
from skl2onnx import to_onnx

onx = to_onnx(m, Xtr[:1].to_numpy().astype(np.float32))
with open("model.onnx", "wb") as f:
    f.write(onx.SerializeToString())
s = InferenceSession("model.onnx", providers=["CPUExecutionProvider"])
label = s.run(None, {"X": Xte.to_numpy().astype(np.float32)})[0]
```

Badalne ke baad hamesha 1,000 rows par dono ke jawab milao: `float32` se chhota farak aa sakta hai.

### Line by line
- Pickle wale ne koi model nahi diya, bas kholte hi code chala diya. Isliye antivirus ya "dost ne bheja" kaafi nahi: sirf apni banayi, apni jagah rakhi file.
- `mohar` (sha256) file ka ungli ka nishaan hai. Ek byte badla aur `kholo` ne mana kar diya. Poori mohar chhaapi nahi, bas lambai, kyunki file ke andar likhe samay se woh har baar badalti hai.
- Boosting wale model mein skops ne ek type ko "anjaan" bola. Yeh virus nahi hai, bas skops ki pakki list mein nahi tha. Naam padho, bharosa ho to `bharosa=[...]` mein do. Poori list aankh band karke `trusted` mein mat daalo, warna jaanch ka matlab hi khatam.
- `columns` mein training ki had bhi likhi hai. API usi se jaanch sakti hai ki naya input us duniya ka hai ya nahi.
- "kaam" wali line sabse zaroori hai: model kahan **nahi** lagana.

### Galti mat karna
Sirf model mat bachao, scaler aur encoder alag file mein. Ek din koi purana scaler naye model ke saath laga dega, aur koi error nahi aayega, bas jawab galat. **Poori pipeline ek file mein** rakho (Chapter 27). Aur `model_final_v2_asli.pkl` jaisa naam nahi: version number, aur card mein sab kuch.

### Yaad rakho
Barni + parchi + mohar. Anjaan pickle kabhi mat kholo.

### Practice
Q67.1 Dost ne WhatsApp par `model.pkl` bheja. Teen kaam jo karoge ya nahi karoge.
Q67.2 `barni.py` mein `had_jaancho(card, row)` jodo: column kam ho ya value training ki had ke bahar ho to problem ki list de.
Q67.3 joblib se model bachao aur `compress=3` ke saath bhi. Kaunsa chhota?
Q67.4 Apne kisi model ka card likho: 6 line, jisme "kahan mat lagao" zaroor ho.
Q67.5 sha256 ka nishaan `card.json` mein hi rakha hai. Chor dono badal de to? Kya karoge?

## 68. Model ki API: khidki par jawab

### Kahani
Railway station par "poochh-taachh" ki khidki hai. Log aate hain, tay form mein sawaal poochte hain, turant jawab milta hai. Form adhoora ho to khidki wala wapas kar deta hai, andaza nahi lagata. Aur jo roz raat ko poore din ki list chhapti hai, uske liye khidki ki zaroorat hi nahi. Model bhi do tarah se kaam karta hai.

### Matlab kya hai

| Tareeka | Kab | Example |
|---|---|---|
| **Batch** | jawab kal subah bhi chalega | roz raat sab grahakon ka churn score table mein |
| **Online** (API) | jawab abhi chahiye | payment rokna hai ya nahi |
| **Streaming** | lagataar ghatna, second bhar mein | Kafka se har click, sensor |
| **Phone par** (edge) | net na ho, ya data bahar na jaye | keyboard, camera |

Pehla sawaal hamesha: **batch se kaam chalega?** Batch sasta hai, tootna mushkil, dobara chalana aasaan.

- **Latency** = ek jawab mein kitna samay. Average nahi, **p95** dekho: 100 mein se 95 sawaal itne mein.
- **Throughput** = ek second mein kitne jawab.
- **Validation** = galat input ko model tak pahunchne hi mat do.
- **Health check** = `/health`. Load balancer yahi poochta hai: zinda ho?
- **Model version jawab mein** = taaki baad mein pata chale kis model ne kya bola.

### Code
Pehle ek chhota model training file se. Data banaya hua: grahak app chhodega ya nahi:

```ml file=train.py
import json
import numpy as np
import pandas as pd
import skops.io as sio
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

COLS = ["mahine", "shikayat", "din_se_nahi_aaya"]

def data(n=3000, seed=0):
    r = np.random.default_rng(seed)
    X = pd.DataFrame({"mahine": r.integers(1, 48, n),
                      "shikayat": r.poisson(0.6, n),
                      "din_se_nahi_aaya": r.integers(0, 60, n)})
    z = (-2.5 - 0.03 * X.mahine + 0.7 * X.shikayat
         + 0.06 * X.din_se_nahi_aaya)
    return X, (r.random(n) < 1 / (1 + np.exp(-z))).astype(int)

if __name__ == "__main__":
    X, y = data()
    m = make_pipeline(StandardScaler(), LogisticRegression()).fit(X, y)
    sio.dump(m, "model.skops")
    with open("card.json", "w") as f:
        json.dump({"version": "churn-1", "had": 0.4}, f)
    print("model bacha liya, sahi:", round(m.score(*data(seed=1)), 3))
```

```ml
import runpy
runpy.run_path("train.py", run_name="__main__")
```

Ab khidki. FastAPI ki buniyaad FastAPI book mein hai, yahan sirf model wali baatein:

```ml file=api.py
import json
import logging
from contextlib import asynccontextmanager

import pandas as pd
import skops.io as sio
from fastapi import FastAPI, Request
from pydantic import BaseModel, ConfigDict, Field

log = logging.getLogger("churn")

class Grahak(BaseModel):
    model_config = ConfigDict(extra="forbid")   # anjaan column mana
    mahine: int = Field(ge=0, le=240)
    shikayat: int = Field(ge=0, le=50)
    din_se_nahi_aaya: int = Field(ge=0, le=365)

class Jawab(BaseModel):
    chance: float
    khatra: bool
    version: str

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.model = sio.load("model.skops")  # ek baar, shuru mein
    with open("card.json") as f:
        app.state.card = json.load(f)
    yield

app = FastAPI(lifespan=lifespan)

def score(request, grahak):
    s = request.app.state
    X = pd.DataFrame([g.model_dump() for g in grahak])
    p = s.model.predict_proba(X)[:, 1]
    log.info("n=%d avg=%.3f v=%s", len(p), p.mean(), s.card["version"])
    return [Jawab(chance=round(float(v), 3), khatra=v >= s.card["had"],
                  version=s.card["version"]) for v in p]

@app.get("/health")
def health(request: Request):
    return {"ok": True, "version": request.app.state.card["version"]}

@app.post("/predict")
def predict(g: Grahak, request: Request) -> Jawab:
    return score(request, [g])[0]

@app.post("/predict/batch")
def batch(gs: list[Grahak], request: Request) -> list[Jawab]:
    return score(request, gs[:1000]) if gs else []
```

```ml
from api import app
from fastapi.testclient import TestClient

with TestClient(app) as c:
    print(c.get("/health").json())
    pakka = {"mahine": 30, "shikayat": 0, "din_se_nahi_aaya": 2}
    jaane_wala = {"mahine": 2, "shikayat": 4, "din_se_nahi_aaya": 50}
    for g in (pakka, jaane_wala):
        print(c.post("/predict", json=g).json())
    print("batch:", len(c.post("/predict/batch",
                               json=[pakka, jaane_wala]).json()), "jawab")
    for bura in ({**pakka, "shikayat": -3}, {**pakka, "naam": "Riya"},
                 {"mahine": 3}):
        r = c.post("/predict", json=bura)
        e = r.json()["detail"][0]
        print(r.status_code, e["loc"][-1], "->", e["msg"])
```

Test, taaki yeh vaada kal bhi bana rahe:

```ml pytest
import pytest
from api import app
from fastapi.testclient import TestClient
from train import data

@pytest.fixture(scope="module")
def c():
    with TestClient(app) as client:
        yield client

def test_health(c):
    assert c.get("/health").json()["ok"]

def test_api_aur_model_ek_jawab(c):            # serving skew pakdo
    X, _ = data(5, seed=3)
    seedha = app.state.model.predict_proba(X)[:, 1]
    rows = X.to_dict("records")
    api = [c.post("/predict", json=r).json()["chance"] for r in rows]
    assert api == pytest.approx(seedha, abs=0.001)

@pytest.mark.parametrize("k", ["mahine", "shikayat"])
def test_minus_mana(c, k):
    g = {"mahine": 5, "shikayat": 1, "din_se_nahi_aaya": 3, k: -1}
    assert c.post("/predict", json=g).status_code == 422
```

Ek-ek row bhejna ya batch? Samay har computer par alag hoga, isliye sirf jawab chhaapa:

```ml
import time
import skops.io as sio
from train import data

m = sio.load("model.skops")
X, _ = data(500)
t = time.perf_counter()
for k in range(500):
    m.predict_proba(X.iloc[[k]])
ek_ek = time.perf_counter() - t
t = time.perf_counter()
m.predict_proba(X)
saath = time.perf_counter() - t
print("500 rows saath bhejna 20 guna se zyada tez:", ek_ek > 20 * saath)
```

Dabbe mein band karne ke liye Dockerfile. Is computer par Docker band hai, isliye yeh chalaya nahi. Docker poora DevOps book mein hai:

```dockerfile norun
FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY api.py model.skops card.json ./
RUN useradd --create-home chalak
USER chalak
EXPOSE 8000
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

`requirements.txt` mein version pakke likho: `scikit-learn==...`, wahi jisse training hui.

### Line by line
- `lifespan` mein model ek baar load hua, har request par nahi.
- Pydantic ne teen galat form model tak pahunchne hi nahi diye: minus shikayat, anjaan `naam` column, aur adhoora form. 422 matlab "form theek bharo".
- `extra="forbid"` zaroori hai. Warna koi `shikayat` ki jagah `shikayatt` bheje aur tumhe pata hi na chale.
- `score` ek hi function hai, `/predict` aur `/predict/batch` dono usi se. Do jagah code = do alag jawab, kabhi na kabhi.
- `had` card se aati hai, code mein likhi nahi. Naya model, nayi had, code wahi.
- Test `test_api_aur_model_ek_jawab` sabse keemti hai: API ka raasta aur seedha model, dono ka jawab milna chahiye.
- `predict` ko `def` rakha, `async def` nahi: model CPU ka kaam hai. `async def` mein likhte to ek lamba hisaab baaki sab requests ko rok deta. `def` ko FastAPI alag thread mein chalata hai.
- 500 rows saath bhejna bahut tez: har call ka apna taam-jhaam (DataFrame banana, jaanch) hai. Isliye batch endpoint bhi diya.
- Dockerfile mein `USER chalak`: root ban kar mat chalao.

### Galti mat karna
Model ko har request par file se load mat karo, dheema ho jayega. Aur API mein feature dobara haath se mat banao ("training mein pandas, API mein alag code"). Dono jagah **ek hi function** ho, warna **training-serving skew** (Chapter 27) aata hai: offline 0.90, live 0.75, aur koi error nahi. Teesri: `chance` ko grahak ko mat dikhao, usse faisla karo.

### Yaad rakho
Pehle batch socho. API ho to: validate, ek baar load, version ke saath jawab, aur wahi feature code.

### Practice
Q68.1 Batch, online ya streaming: (a) loan ki manzoori, (b) Sunday ka offer SMS, (c) train ke pahiye ka sensor, (d) UPI fraud.
Q68.2 `/predict/batch` 1,000 se zyada par chupchaap kaat deta hai. Yeh bura kyun hai? 413 dekar theek karo.
Q68.3 100 latency: 95 baar 40 ms, 5 baar 900 ms. Average, p50, p95 aur p99 nikaalo. Kya seekha?
Q68.4 Model file na mile to `/health` kya bole? Do tareeke ke fayde-nuksaan.
Q68.5 Dockerfile mein `COPY requirements.txt` pehle aur code baad mein kyun?

## 69. Experiment ka register: kaunsa namak kitna tha?

### Kahani
Riya ne 15 baar cake banaya. Sabse achha kaunsa tha? "Shayad woh jisme... 2 ande the?" Kisi ko yaad nahi. Dadi ne copy di: har baar tareekh, kya daala, kitna, aur nateeja likho. Ab Riya sabse achhe cake ko dobara bana sakti hai. Data scientist ki bhi sabse badi dikkat yahi hoti hai: "woh 0.87 wala model kaunsa tha?"

### Matlab kya hai
- **Experiment tracking** = har training ka: settings (params), nateeja (metrics), file (artifacts), code ka version, data ka version.
- **Run** = ek training. **Experiment** = ek sawaal ke saare runs.
- **MLflow** = isi kaam ka mashhoor khula tool. Apne computer par bhi chalta hai.
- **Model registry** = dukaan ki almaari: naam, version 1, 2, 3, aur kis version par **champion** ka tag (**alias**) laga hai.
- **Data version** = kis data par sikhaya. **DVC** bade data ki file ko Git ke bahar rakhta hai aur Git mein sirf uska nishaan (hash).
- **Lineage** = poori vanshavali: yeh jawab -> is model se -> is run se -> is code aur is data se.

### Code
Pehle samjho andar hota kya hai. Ek register 15 line mein:

```ml
import hashlib
import json
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import cross_val_score
from sklearn.tree import DecisionTreeClassifier

X, y = load_breast_cancer(return_X_y=True)
data_nishaan = hashlib.sha256(X.tobytes() + y.tobytes()).hexdigest()[:10]

with open("register.jsonl", "w") as f:         # ek line = ek run
    for depth in (1, 3, 8):
        m = DecisionTreeClassifier(max_depth=depth, random_state=0)
        s = cross_val_score(m, X, y, cv=5)
        run = {"depth": depth, "acc": round(s.mean(), 3),
               "std": round(s.std(), 3), "data": data_nishaan}
        f.write(json.dumps(run) + "\n")

runs = [json.loads(l) for l in open("register.jsonl")]
for r in sorted(runs, key=lambda r: -r["acc"]):
    print(r)
X[0, 0] += 0.001                               # ek number badla
print("naya nishaan:", hashlib.sha256(X.tobytes() + y.tobytes())
      .hexdigest()[:10])
```

Wahi kaam MLflow se, registry ke saath. Sab ek local SQLite file mein:

```ml
import logging
import mlflow
import pandas as pd
from mlflow.models import infer_signature
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

logging.getLogger("mlflow").setLevel(logging.ERROR)
mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("gaanth-jaanch")

X, y = load_breast_cancer(return_X_y=True, as_frame=True)
X = X[["mean radius", "mean texture", "mean smoothness"]]
Xtr, Xva, ytr, yva = train_test_split(X, y, stratify=y, random_state=0)
for alpha in (0.1, 1, 100):
    with mlflow.start_run(run_name=f"alpha-{alpha}"):
        m = make_pipeline(StandardScaler(), LogisticRegression(alpha=alpha))
        m.fit(Xtr, ytr)
        mlflow.log_param("alpha", alpha)
        mlflow.set_tag("data", "breast-cancer, 3 column")
        mlflow.log_metric("log_loss", log_loss(yva, m.predict_proba(Xva)))
        mlflow.log_metric("acc", m.score(Xva, yva))
        mlflow.sklearn.log_model(
            m, name="model", registered_model_name="gaanth",
            signature=infer_signature(Xtr, m.predict(Xtr)))

runs = mlflow.search_runs(order_by=["metrics.log_loss"])
print(runs[["tags.mlflow.runName", "metrics.log_loss", "metrics.acc"]]
      .round(3).to_string(index=False))

client = mlflow.MlflowClient()
best = client.search_model_versions(f"run_id='{runs.run_id[0]}'")[0]
client.set_registered_model_alias("gaanth", "champion", best.version)

model = mlflow.pyfunc.load_model("models:/gaanth@champion")
print("champion version:", best.version,
      "| jawab:", model.predict(Xva[:4]).tolist())
print("signature:", model.metadata.signature.inputs.input_names())
try:
    model.predict(Xva[["mean radius"]][:1])
except mlflow.MlflowException as e:
    print("ruka:", str(e).split(" of data")[0].strip())
```

Screen par dekhne ke liye `mlflow ui --backend-store-uri sqlite:///mlflow.db`. Data ke version ke liye DVC. Yeh yahan install nahi, isliye sirf commands:

```sh norun
dvc init
dvc add data/churn.csv                 # data/churn.csv.dvc banta hai
git add data/churn.csv.dvc data/.gitignore
git commit -m "churn data, January"
dvc remote add -d godown s3://meri-balti/dvc
dvc push                               # asli data godown mein

git checkout purana-commit             # purana nishaan
dvc checkout                           # uske saath ka purana data
```

### Line by line
- Haath ke register mein depth 3 aur 8 ka farak 0.001 hai, jabki std 0.013 se 0.022. Yeh farak shor hai. Aise mein chhota model (depth 3) chuno.
- Data mein ek number 0.001 badla aur nishaan poora badal gaya. Ab koi "same data tha" jhooth nahi bol sakta.
- MLflow ke teen run mein log loss alpha 0.1 par sabse kam, par accuracy alpha 1 par zyada. Kaunsa number tay karega, **pehle** se likho. Humne log loss likha tha.
- Registry mein naam `gaanth` aur teen version bane. `champion` ek chalta-phirta tag hai. Live code `models:/gaanth@champion` maangta hai, isliye naya model lagane ke liye code nahi chhedna padta, sirf tag khiskana.
- Signature ne adhoora input rok diya, bina ek line validation likhe.
- Is version ka MLflow scikit-learn model ko andar **skops** mein rakhta hai, pickle mein nahi. Chapter 67 wali wajah se.
- DVC mein Git ke paas sirf chhoti `.dvc` file jaati hai, asli data alag godown mein.

### Galti mat karna
Sirf achhe runs likhna. Jo nahi chala woh bhi likho, warna agle mahine wahi galti dobara karoge. Aur 200 run ke baad sabse achha number uthana khud ek overfitting hai (Chapter 46): validation par 200 baar try kiya to ek run kismat se bhi jeet jaata hai. Test set se ek baar pakka karo.

### Yaad rakho
Params, metric, code, data, file. Paanch likhe hain to run dobara ban sakta hai.

### Practice
Q69.1 "Yeh jawab kis data se aaya?" Is sawaal ka jawab dene ke liye har prediction ke saath kya-kya likhoge?
Q69.2 Register wale code mein `git rev-parse` ka commit bhi kaise jodoge? Git na ho to?
Q69.3 `badla(run_a, run_b)` likho jo sirf alag settings dikhaye.
Q69.4 Champion ka alias kharab version par laga diya. Rollback kaise? MLflow ke kaunse do function?
Q69.5 Data ki file Git mein daal dein to kya dikkat? DVC kya alag karta hai?

## 70. ML ki testing aur CI: dawai ka asar aur nuksaan dono

### Kahani
Nayi dawai aati hai to sirf "bukhaar utra?" nahi poochte. Bachche par kya asar? Zyada le li to? Purani dawai ke saath li to? Model bhi aisa hi hai. "Accuracy 0.91" sirf bukhaar wala sawaal hai. Aur yeh jaanch har naye batch ki honi chahiye, sirf pehle din nahi.

### Matlab kya hai
Aam code mein ek hi tarah ke test kaafi hain: input do, tay jawab milao. ML mein chaar tarah:

| Test | Poochta kya hai |
|---|---|
| **Data test** | column, type, had, khaali khaane, dohraav, class ka hissa |
| **Code test** | feature banane wala function sahi hai? (aam pytest) |
| **Model test** | kam se kam number, aur vyavhaar |
| **Poori pipeline ka test** | chhote data par shuru se ant tak chalta hai? |

Model test ke teen bade tareeke:

- **Invariance** = jo badalne se jawab nahi badalna chahiye, badal kar dekho. Naam ya ID badlo.
- **Directional** = jo badhne se jawab ek hi taraf jaana chahiye. Shikayat badhi to khatra kam nahi hona chahiye.
- **Minimum functionality** = kuch aasaan example jo galat hone hi nahi chahiye. Aur **slice**: har group par kam se kam number, sirf average nahi.

- **CI** (Continuous Integration) = har push par yeh saare test apne aap chalein.
- **Reproducible training** = same code + same data + same seed = same model.

### Code
Chhota sa package: data, jaanch, training. Data banaya hua:

```ml file=churn.py
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

COLS = ["mahine", "shikayat", "chhutti_din", "plan"]
PLAN = {"basic": 0, "gold": 1}

def banao(n=4000, seed=0):
    r = np.random.default_rng(seed)
    d = pd.DataFrame({"id": np.arange(n), "mahine": r.integers(1, 48, n),
                      "shikayat": r.poisson(0.7, n),
                      "chhutti_din": r.integers(0, 60, n),
                      "plan": r.choice(list(PLAN), n, p=[0.8, 0.2])})
    z = (-3 - 0.03 * d.mahine + 0.6 * d.shikayat + 0.07 * d.chhutti_din
         - 0.5 * (d.plan == "gold"))
    return d.assign(gaya=(r.random(n) < 1 / (1 + np.exp(-z))).astype(int))

def data_jaancho(d):
    """khaali list = sab theek"""
    p = []
    kami = {"id", *COLS} - set(d.columns)
    if kami:
        return [f"column gayab: {sorted(kami)}"]
    if d.id.duplicated().any():
        p.append(f"{d.id.duplicated().sum()} id dohraye")
    if d[COLS].isna().any().any():
        p.append("khaali khaane")
    for c, (a, b) in {"mahine": (0, 600), "shikayat": (0, 100),
                      "chhutti_din": (0, 366)}.items():
        bahar = (~d[c].dropna().between(a, b)).sum()
        if bahar:
            p.append(f"{c}: {bahar} value had ke bahar")
    naye = set(d.plan.dropna()) - set(PLAN)
    if naye:
        p.append(f"naya plan: {sorted(naye)}")
    if "gaya" in d and not 0.05 < d.gaya.mean() < 0.6:
        p.append(f"gaya ka hissa ajeeb: {d.gaya.mean():.2f}")
    return p

def feature(d):
    return d[COLS].assign(plan=d.plan.map(PLAN))

def sikhao(d, seed=0, niyam=True):
    m = HistGradientBoostingClassifier(
        max_iter=60, max_leaf_nodes=8, learning_rate=0.1, random_state=seed,
        monotonic_cst={"shikayat": 1, "chhutti_din": 1} if niyam else None)
    return m.fit(feature(d), d.gaya)

def chance(m, d):
    return m.predict_proba(feature(d))[:, 1]
```

Data ki jaanch kya pakadti hai:

```ml
import numpy as np
from churn import banao, data_jaancho

d = banao()
print("aam data:", data_jaancho(d))
k = d.copy()
k.loc[5, "mahine"] = -4
k["chhutti_din"] = k.chhutti_din.astype(float)
k.loc[:9, "chhutti_din"] = np.nan
k.loc[7, "plan"] = "platinum"
k.loc[1, "id"] = 0
print("kharab data:")
for p in data_jaancho(k):
    print("  -", p)
print("column gayab:", data_jaancho(d.drop(columns="plan")))
```

Bina niyam ka model kahan ulta bolta hai? Shikayat ek badhao aur dekho kitne logon ka khatra **ghata**:

```ml
from churn import banao, chance, sikhao
from sklearn.metrics import roc_auc_score

tr, te = banao(seed=0), banao(seed=1)
for niyam in (False, True):
    m = sikhao(tr, niyam=niyam)
    a = chance(m, te)
    b = chance(m, te.assign(shikayat=te.shikayat + 1))
    ulta = (b < a - 1e-9)
    print(f"niyam={niyam!s:<5} AUC {roc_auc_score(te.gaya, a):.3f} | "
          f"shikayat badhi par khatra ghata: {ulta.mean():.1%} log")
```

Ab asli test file, jo CI mein chalegi:

```ml pytest
import numpy as np
import pytest
from churn import banao, chance, data_jaancho, sikhao
from sklearn.metrics import roc_auc_score

@pytest.fixture(scope="module")
def m():
    return sikhao(banao(seed=0))

@pytest.fixture(scope="module")
def te():
    return banao(seed=1)

def test_data_saaf(te):
    assert data_jaancho(te) == []

def test_kam_se_kam_number(m, te):
    assert roc_auc_score(te.gaya, chance(m, te)) > 0.75

@pytest.mark.parametrize("plan", ["basic", "gold"])
def test_har_group(m, te, plan):               # slice
    g = te[te.plan == plan]
    assert roc_auc_score(g.gaya, chance(m, g)) > 0.70

def test_id_se_farak_nahi(m, te):              # invariance
    badla = te.assign(id=te.id + 999_999)
    assert np.array_equal(chance(m, te), chance(m, badla))

def test_kram_se_farak_nahi(m, te):
    ulta = te.iloc[::-1]
    assert np.allclose(chance(m, ulta)[::-1], chance(m, te))

@pytest.mark.parametrize("c", ["shikayat", "chhutti_din"])
def test_badhe_to_khatra_na_ghate(m, te, c):   # directional
    badha = te.assign(**{c: te[c] + 1})
    assert (chance(m, badha) >= chance(m, te) - 1e-9).all()

def test_aasaan_example(m, te):                # minimum functionality
    e = te[:2].assign(mahine=[40, 1], shikayat=[0, 5], chhutti_din=[0, 55])
    pakka, jaane_wala = chance(m, e)
    assert pakka < 0.1 < 0.7 < jaane_wala

def test_dobara_sikhao_same(te):               # reproducible
    a, b = (chance(sikhao(banao(seed=0)), te) for _ in range(2))
    assert np.array_equal(a, b)
```

CI ki file. GitHub par rakhoge to har push par chalegi. Yahan sirf `actionlint` se jaancha, GitHub par chalaya nahi:

```yaml file=.github/workflows/ml.yml
name: ml-ci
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
      - name: data, code aur model ke test
        run: pytest -q
      - name: chhote data par poori training
        run: python train.py --rows 500
      - uses: actions/upload-artifact@v7
        with:
          name: model
          path: artifacts/
```

```vsh
actionlint .github/workflows/ml.yml && echo "ml.yml sahi hai"
```

### Line by line
- `data_jaancho` pehli galti par rukta nahi, poori list deta hai. Subah 9 baje ek saath sab dikhe, yeh behtar hai.
- Bina niyam ke model ka AUC 0.804 tha, theek-thaak. Par 3.8% logon par ek shikayat **badhne** se khatra ghat gaya. Grahak ya auditor ko yeh samjhana namumkin hai.
- `monotonic_cst` ne yeh galti 0.0% kar di aur AUC gira bhi nahi (0.807). Jab duniya ka niyam pata ho, model ko bata do.
- `test_har_group` average ke peeche chhupe group ko pakadta hai. `gold` sirf 20% hain, average mein unki kharabi dab jaati.
- `test_id_se_farak_nahi` tootega to matlab kisi ne `id` ko feature mein daal diya. Yeh asli projects mein baar-baar hota hai.
- CI mein `permissions: contents: read`: CI ko utni hi taakat do jitni chahiye. `actionlint` file ki likhawat jaanchta hai, yeh nahi ki GitHub par sab paas hoga.

### Galti mat karna
Model test ki had aaj ke number ke bilkul paas mat rakho (aaj 0.812, had 0.81). Chhote data badlaav par test tootega, log use ignore karne lagenge. Had wahan rakho jahan sach mein live nahi karna chahoge. Doosri: CI mein poore data par 3 ghante ki training. CI chhote data par **chalta hai ya nahi** jaanche, badi training alag samay par.

### Yaad rakho
Data, code, vyavhaar, number. Live mein mili har galti ek naya test ban jaye.

### Practice
Q70.1 Invariance, directional ya minimum: (a) naam Aman se Ayesha kiya, loan ka jawab same, (b) kamai badhi, risk na badhe, (c) "bahut bekaar" review negative hi ho.
Q70.2 `data_jaancho` ek nayi jaanch mango: aaj ki rows pichhle hafte ke average se aadhi se kam hon to problem.
Q70.3 `feature()` ke liye do pytest likho: column ka kram, aur anjaan plan.
Q70.4 Ek test kabhi pass, kabhi fail hota hai (**flaky**). ML mein teen aam wajah batao.
Q70.5 Naya model average mein behtar hai, par `gold` par 0.70 se 0.66. CI fail karta hai. Boss kehta hai "average to badha". Jawab?

## 71. Model budha hota hai: Drift

### Kahani
Lassi wale ne June mein menu banaya: thandi lassi upar, garam doodh neeche. December mein bikri gir gayi. Lassi kharab nahi hui thi, duniya badal gayi thi. Model bhi doodh ki tarah hai, achaar ki tarah nahi: rakhe-rakhe kharab hota hai, jabki file ka ek bhi akshar nahi badla.

### Matlab kya hai
- **Data drift** = input ki shakal badli. Pehle grahak 25 saal ke, ab 45 ke.
- **Concept drift** = rishta badla. Wahi input, par sahi jawab ab alag. Lockdown mein "roz bahar khana" ka matlab badal gaya.
- **Label drift** = jawab ka hissa badla. Fraud 1% se 3%.
- **PSI** (Population Stability Index) = purani aur nayi shakal ka farak ek number mein: har dabbe mein `(naya - purana) * ln(naya / purana)`, sabka jod.
- **KS test** = do cumulative graph ke beech sabse badi doori, aur ek p-value. Sirf number wale column ke liye. Category ke liye chi-square (Chapter 10).
- **Delayed label** = sach der se pata chalta hai. Loan duba ya nahi, 6 mahine baad. Tab tak input aur andaze par nazar rakhte hain (**proxy**).

PSI ka aam ishaara: 0.1 se kam theek, 0.1 se 0.25 nazar rakho, 0.25 se upar dekho kya hua. Yeh industry ki aadat hai, kanoon nahi.

| Kya dekhna | Kitni jaldi pata chalta hai |
|---|---|
| Server: error, latency | turant |
| Data: khaali khaane, had, naye category | usi din |
| Andaze ki shakal: average chance, kitne "haan" | usi din |
| Input drift: PSI, KS | hafta |
| Asli metric: AUC, precision, paisa | label aane par |

### Code
PSI haath se, aur teen haalat: kuch nahi badla, thoda, bahut:

```ml
import numpy as np
from scipy.stats import ks_2samp

def psi(purana, naya, dabbe=10):
    kinare = np.quantile(purana, np.linspace(0, 1, dabbe + 1)[1:-1])
    hissa = lambda x: np.bincount(np.searchsorted(kinare, x),
                                  minlength=dabbe) / len(x) + 1e-4
    p, n = hissa(purana), hissa(naya)
    return ((n - p) * np.log(n / p)).sum()

rng = np.random.default_rng(0)
purana = rng.normal(30, 8, 20_000)             # training wali umar
print("haalat         rows     PSI   KS doori  KS p")
for naam, avg, std in (("same", 30, 8), ("thoda badla", 31, 8),
                       ("bahut badla", 38, 8), ("phailaav badla", 30, 14)):
    for n in (300, 20_000):
        naya = rng.normal(avg, std, n)
        ks = ks_2samp(purana, naya)
        print(f"{naam:<15}{n:>5}{psi(purana, naya):>8.3f}"
              f"{ks.statistic:>9.3f}  {ks.pvalue:.3f}")
```

Data drift aur concept drift ek saath dekho. 12 hafte ka banaya hua live data, hafta 5 se umar badalti hai, hafta 9 se niyam:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

def hafta(w, n=3000):
    r = np.random.default_rng(100 + w)
    umar = r.normal(30 + (7 if w >= 5 else 0), 8, n)
    shikayat = r.poisson(1.0, n)
    asar = -0.3 if w >= 9 else 0.9             # niyam hi palat gaya
    z = -3 + 0.03 * umar + asar * shikayat
    return np.c_[umar, shikayat], r.random(n) < 1 / (1 + np.exp(-z))

def psi(p, n, dabbe=10):
    k = np.unique(np.quantile(p, np.linspace(0, 1, dabbe + 1)[1:-1]))
    h = lambda x: np.bincount(np.searchsorted(k, x),
                              minlength=len(k) + 1) / len(x) + 1e-4
    return ((h(n) - h(p)) * np.log(h(n) / h(p))).sum()

X0, y0 = hafta(0, 10_000)
m = LogisticRegression().fit(X0, y0)
print("hafta  PSI umar  PSI shikayat  avg andaza  asli hissa   AUC")
umar_psi, auc = [], []
for w in range(1, 13):
    X, y = hafta(w)
    p = m.predict_proba(X)[:, 1]
    umar_psi.append(psi(X0[:, 0], X[:, 0])); auc.append(roc_auc_score(y, p))
    if w in (1, 4, 5, 8, 9, 12):
        print(f"{w:>5}{umar_psi[-1]:>10.2f}{psi(X0[:, 1], X[:, 1]):>14.2f}"
              f"{p.mean():>12.2f}{y.mean():>12.2f}{auc[-1]:>6.2f}")

fig, ax = plt.subplots(2, 1, figsize=(6, 3.6), sharex=True)
ax[0].plot(range(1, 13), umar_psi, "o-"); ax[0].set_ylabel("PSI, umar")
ax[0].axhline(0.25, color="gray", ls="--")
ax[1].plot(range(1, 13), auc, "o-"); ax[1].set_ylabel("AUC (label ke baad)")
ax[1].set_xlabel("hafta")
```

Alert jo roz jhooth na bole: 2 hafte lagataar ho tab bolo, aur saath mein kya karna hai bhi:

```ml
def alert(psi_list, had=0.25, lagataar=2):
    ginti = 0
    for hafta, v in enumerate(psi_list, 1):
        ginti = ginti + 1 if v > had else 0
        if ginti == lagataar:
            yield f"hafta {hafta}: umar badli. Kadam: data ka source dekho"

print(list(alert([0.02, 0.31, 0.04, 0.03, 0.40, 0.52, 0.61])))
```

### Line by line
- "same" wali line dekho: kuch nahi badla, phir bhi 300 rows par PSI 0.026. Chhote namoone mein shor bhi PSI ban jaata hai.
- "thoda badla", 20,000 rows: PSI 0.014 (theek), par KS ka p 0.000 (pakka badla!). Dono sach hain. p-value bataata hai farak **hai**, PSI bataata hai **kitna bada**. Bahut data ho to p-value har chhoti baat par chillata hai, isliye alarm size par lagao.
- "phailaav badla" mein average wahi tha, phir bhi PSI 0.3 se upar. Sirf average dekhte to chhoot jaata.
- Ab graph, is chapter ki sabse badi baat. Hafta 5 par umar badli, PSI 0.70 par kood gaya, par AUC wahi 0.72 ke aas-paas. Data badla, model theek raha.
- Hafta 9 par niyam palta. PSI bilkul waise ka waisa, par AUC 0.43: tukke se bhi kharab. **Concept drift input dekh kar nahi dikhta.** Table mein ek ishaara hai: avg andaza 0.30, asli hissa 0.10. Uske liye label chahiye.
- Isliye label jaldi laane ka raasta banao: thode se cases har hafte haath se jaancho.
- `alert` ne hafta 2 ka akela uchhaal chhod diya, hafta 5 aur 6 lagataar the to bola. Aur bola to kaam bhi bataya.

### Galti mat karna
Drift dikha to turant dobara training mat chalao. Pehle poochho **kyun**: app ka naya version umar mahine mein bhej raha hai? Ek source band ho gaya? Zyada tar "drift" asal mein data ka tootna hota hai. Toote data par dobara sikhaya to galti model ke andar chali jayegi. Doosri: 80 column, sab par alarm. Roz 4 bajenge aur log email band kar denge. 5 zaroori column aur andaze ka average, bas.

### Yaad rakho
Input dekho, andaza dekho, label aaye to number dekho. PSI bataata hai "badla", yeh nahi ki "bigda".

### Practice
Q71.1 Data drift ya concept drift: (a) app ab gaon mein bhi chalta hai, (b) naye tax ke baad log wahi kamai par kam kharch karte hain, (c) camera badla.
Q71.2 PSI haath se: purana hissa `[0.5, 0.5]`, naya `[0.8, 0.2]`.
Q71.3 Category ke liye PSI likho. Naya plan aaye jo training mein nahi tha, to kya hoga?
Q71.4 Label 60 din baad aate hain. Hafte ke haisab se nazar rakhne ka plan 4 line mein likho.
Q71.5 KS p-value 0.0001, par PSI 0.01. Alarm bajaoge? Kyun?

## 72. Dobara training aur A/B test: naya champion kaun?

### Kahani
Gully cricket team ka opener Aman hai. Riya naya khiladi laayi: "yeh behtar hai". Captain seedha nahi badalta. Pehle net mein dono ko wahi ball khilata hai (**shadow**). Phir ek chhote match mein mauka (**canary**). Phir dono ko barabar match, aur run ginta hai (**A/B test**). Aman tab tak champion hai jab tak naya use sach mein hara na de.

### Matlab kya hai
**Dobara training kab?**

- **Tay samay par**: har mahine. Seedha, aur aksar kaafi.
- **Number girne par**: AUC 0.78 se neeche, ya drift alert.
- **Naya data ya naya feature** aane par.

**Live karne ka kram:**

| Kadam | User ko kya dikhta hai | Kya pata chalta hai |
|---|---|---|
| Offline test | kuch nahi | naya purane se behtar, usi test par |
| **Shadow** | purane ka jawab, naya chupchaap likha jaata hai | crash, latency, kitne jawab alag |
| **Canary** | 5% ko naya | koi bada nuksaan? |
| **A/B test** | 50-50, kismat se | business ka number sach mein badha? |
| Poora | sabko naya | purana ek button par wapas (**rollback**) |

- **Champion** = abhi live. **Challenger** = naya.
- **Guardrail** = jo number girna nahi chahiye: refund, shikayat, latency.
- **Orchestration** = kaam ka manager: kaun kab, kiske baad, fail ho to dobara, phir bhi fail ho to khabar. **Airflow**, **Prefect**, Dagster iske naam. Kaam ke naksha ko **DAG** kehte hain: teer wale dabbe, bina chakkar ke.

### Code
Champion banaam challenger. Dono ko **wahi naya** test do, aur jeet ko bootstrap (Chapter 10) se pakka karo:

```ml
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

def data(seed, asar, n=4000):                  # banaya hua
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, 3))
    z = -1 + X @ [asar, 0.8, 0.0]
    return X, (r.random(n) < 1 / (1 + np.exp(-z))).astype(int)

champion = LogisticRegression().fit(*data(0, 1.0))
challenger = LogisticRegression().fit(*data(1, -0.2))   # naya data
X, y = data(2, -0.2, 1500)                     # sabse taaza, dono ke liye
a, b = [m.predict_proba(X)[:, 1] for m in (champion, challenger)]

rng = np.random.default_rng(0)
farak = []
for _ in range(500):
    j = rng.integers(0, len(y), len(y))
    farak.append(roc_auc_score(y[j], b[j]) - roc_auc_score(y[j], a[j]))
neeche, upar = np.quantile(farak, [0.025, 0.975])
print(f"champion {roc_auc_score(y, a):.3f}, "
      f"challenger {roc_auc_score(y, b):.3f}")
print(f"farak ki had: {neeche:+.3f} se {upar:+.3f}")
print("faisla:", "shadow mein bhejo" if neeche > 0.005 else "champion rahe")
```

Shadow aur canary. User ko hamesha ek hi model mile, isliye kismat nahi, naam ka hash:

```ml
import hashlib

def dabba(user, test="churn-v2"):
    h = hashlib.sha256(f"{test}:{user}".encode()).hexdigest()
    return int(h[:8], 16) % 100                # 0-99, hamesha same

def jawab(user, x, champion, challenger, canary=5, log=None):
    purana = champion(x)
    try:
        naya = challenger(x)
    except Exception as e:                     # shadow kabhi na toode
        log.append((user, "error", type(e).__name__))
        return purana
    log.append((user, purana, naya))
    return naya if dabba(user) < canary else purana

log = []
champ = lambda x: x > 5
chall = lambda x: x > 6 if x != 9 else 1 / 0
for u in range(2000):
    jawab(u, u % 10, champ, chall, log=log)
error = sum(l[1] == "error" for l in log)
alag = sum(l[1] != "error" and l[1] != l[2] for l in log)
print(f"error {error / 2000:.0%}, alag jawab {alag / 2000:.0%}")
print("canary mein:", sum(dabba(u) < 5 for u in range(2000)), "/ 2000")
print("Riya hamesha usi dabbe mein:", dabba("riya") == dabba("riya"))
```

A/B test. Pehle ginti: kitne log chahiye? Phir test. Phir dekho beech mein jhaankne se kya hota hai:

```ml
import numpy as np
from scipy.stats import norm

def kitne_log(p, badhat, alpha=0.05, power=0.8):
    z = norm.ppf(1 - alpha / 2) + norm.ppf(power)
    q = p + badhat
    return int(np.ceil(z ** 2 * (p * (1 - p) + q * (1 - q)) / badhat ** 2))

def z_test(ka, na, kb, nb):
    p = (ka + kb) / (na + nb)
    z = (kb / nb - ka / na) / np.sqrt(p * (1 - p) * (1 / na + 1 / nb))
    return 2 * norm.sf(abs(z))

for b in (0.02, 0.01, 0.005):
    print(f"10% se {10 + 100 * b:.1f}% pakadne ko har taraf "
          f"{kitne_log(0.10, b):,} log")

rng = np.random.default_rng(0)
n = kitne_log(0.10, 0.02)
ka, kb = rng.binomial(n, 0.10), rng.binomial(n, 0.12)
print(f"A {ka / n:.1%}, B {kb / n:.1%}, p = {z_test(ka, n, kb, n):.4f}")

jhoothi = [0, 0]                               # A aur B bilkul same
for _ in range(1000):
    a, b = rng.random((2, 4000)) < 0.10
    ps = [z_test(a[:k].sum(), k, b[:k].sum(), k)
          for k in range(400, 4001, 400)]
    jhoothi[0] += ps[-1] < 0.05                # sirf ant mein dekha
    jhoothi[1] += min(ps) < 0.05               # 10 baar jhaanka
print(f"jhoothi jeet: ant mein dekha {jhoothi[0] / 1000:.1%}, "
      f"10 baar jhaanka {jhoothi[1] / 1000:.1%}")
```

Orchestrator ka dil: kram, dobara koshish, aur aage ka kaam rok dena:

```ml
from graphlib import TopologicalSorter

def chalao(kaam, pehle, retry=2):
    haal = {}
    for naam in TopologicalSorter(pehle).static_order():
        if any(haal[p] != "ok" for p in pehle.get(naam, ())):
            haal[naam] = "roka"                # upar wala fail tha
            continue
        for koshish in range(1, retry + 2):
            try:
                kaam[naam](); haal[naam] = "ok"
                break
            except Exception as e:
                haal[naam] = f"fail ({e})"
        print(f"{naam:<8} {haal[naam]}, {koshish} koshish")
    return haal

ginti = {"data": 0}
def data():
    ginti["data"] += 1
    if ginti["data"] < 2:
        raise OSError("database so raha tha")
def jaanch():
    raise ValueError("30% khaali khaane")

h = chalao({"data": data, "jaanch": jaanch, "train": print, "deploy": print},
           {"jaanch": ["data"], "train": ["jaanch"], "deploy": ["train"]})
print(h)
```

Wahi baat Airflow mein aise likhte hain. Airflow yahan install nahi, isliye sirf dikhaya hai:

```ml norun
import pendulum
from airflow.sdk import dag, task

@dag(schedule="0 2 1 * *", catchup=False,      # har mahine, raat 2 baje
     start_date=pendulum.datetime(2026, 1, 1, tz="Asia/Kolkata"))
def churn_training():
    @task(retries=2)
    def data():
        return "s3://balti/churn/latest.parquet"

    @task
    def jaancho(raasta):
        return raasta                          # kharab ho to raise

    @task
    def sikhao(raasta):
        return "churn-7"

    sikhao(jaancho(data()))

churn_training()
```

### Line by line
- Champion purane niyam par sikha tha, naye mahine par 0.563. Challenger 0.725. Farak ki had 0.129 se 0.194, poori zero se upar, isliye aage bhejo. Sirf "bada number" par nahi.
- Shadow mein challenger 10% baar toot gaya (x = 9), par user ko kabhi pata nahi chala. Yahi shadow ka kaam hai. 10% jawab alag bhi the: unhe aankh se dekho.
- `dabba` hash se banta hai, isliye Riya ko har baar wahi model. 2,000 mein 108, yaani 5.4%, 5 ke paas.
- 10% se 10.5% pakadne ko har taraf 57,760 log chahiye. Farak aadha, log kareeb chaar guna.
- Ab dhyan se: A aur B mein **sach mein** 2% ka farak tha, sahi ginti ke log bhi liye, phir bhi p = 0.0519, had ke zara upar. Power 80% ka matlab hai 5 mein 1 baar asli jeet chhoot jayegi. "p 0.05 se upar" ka matlab "farak nahi hai" nahi, "pakka nahi keh sakte" hai.
- Bilkul same A aur B par, ant mein ek baar dekha to 4.4% jhoothi jeet. 10 baar jhaanka aur pehli jeet par ruke to 22.0%. Isliye beech mein jhaank kar faisla mana.
- Orchestrator ne data wala kaam doosri koshish mein nipta diya. `jaanch` teen baar fail hui, to training aur deploy ruk gaye. Kharab data par naya model live nahi gaya. Yahi is saare dhaanche ka matlab hai.

### Galti mat karna
Teen baatein roz bigadti hain. (1) Purana model purane test number se, naya naye test number se: dono ko **wahi** taaza data do. (2) A/B test mein jeet dikhte hi rok dena. Kitne din aur kitne log, **pehle likho**. (3) Rollback ka button kabhi dabaya hi nahi. Shaanti ke din ek baar dabakar dekho.

### Yaad rakho
Offline ishaara, A/B faisla. Kram: shadow, canary, A/B, poora. Rollback hamesha taiyaar.

### Practice
Q72.1 Naya model offline 2% behtar, A/B mein koi farak nahi. Teen wajah socho.
Q72.2 `kitne_log(0.03, 0.003)` kitna hai? Roz 5,000 log aate hain, aadhe-aadhe. Kitne din?
Q72.3 `kya_badlein(champion, challenger, had)` likho: AUC kam se kam `had` behtar ho **aur** kisi group par 0.02 se zyada na gire.
Q72.4 A/B test mein ek user ko kabhi A kabhi B dikhaya. Dikkat kya hai?
Q72.5 Bhoot wala case: model "chhod kar jaane wale" ko offer deta hai, offer se log ruk gaye. Agle mahine ki training ka label kaise bigad gaya?

## 73. Insaaf, privacy, zimmedari

### Kahani
Mohalle ke dukaandaar ka tarazu ek taraf se halka tha. Usne jaan-boojh kar nahi kiya tha, tarazu purana tha. Par nuksaan hamesha ek hi gali ke logon ka hota tha. Kisi ne average dekha to bola "tarazu theek hai". Kisi ne gali ke hisaab se dekha, tab pakda gaya. Model ka insaaf bhi average mein nahi dikhta.

### Matlab kya hai
- **Bias kahan se aata hai**: data mein kuch log kam, purane insaani faisle hi label, ya label hi galat cheez naapta ho (giraftaari ko apradh maan lena).
- **Proxy** = chhupa hua ishaara. Dharm ya jaati ka column hataya, par pin code, naam ya school wahi baat bata dete hain.

| Naap | Poochta hai |
|---|---|
| **Selection rate** (demographic parity) | har group se kitne % chune? |
| **Equal opportunity** | jo sach mein laayak the, unme se kitne chune? (recall har group ka) |
| **Equalized odds** | recall aur galat alarm, dono barabar? |
| **Calibration by group** | 70% bola to har group mein 70% hi nikla? |

Sach yeh hai: jab group ke asli hisse alag hon, to yeh sab **ek saath** poore nahi ho sakte (sirf perfect model ko chhod kar). Isliye chunna padta hai, aur kyun chuna likhna padta hai. Yeh sirf engineer ka faisla nahi hai.

**Privacy:**

- **Kam lo** (data minimisation), kaam batao, waqt par mitao.
- Naam hatana kaafi nahi: janm tareekh + pin code + gender milkar aksar ek hi insaan bachta hai.
- **Differential privacy** = jawab mein naap kar shor milao, taaki ek insaan ke hone ya na hone se jawab lagbhag na badle. **Epsilon** chhota = zyada privacy, zyada shor.

**Kanoon** (December 2026 tak official pages se dekha. Seekhne ke liye hai, kanooni salah nahi):

- **EU AI Act**: insaan ki **creditworthiness** ya credit score, aur naukri ke liye chunna, **high-risk** hai. Paise ka fraud pakadne wale system ko credit wale point se alag rakha hai. High-risk ke niyam ab **2 December 2027** se, aur product ke andar lage AI ke liye **2 August 2028** se. Tareekh 2026 ke badlaav (Regulation 2026/1744) se aage gayi.
- **GDPR, Article 22**: sirf machine ke bade faisle par rok ka haq, aur kai haalat mein insaan se dikhwane ka haq.
- **India, DPDP Act 2023**: Rules 14 November 2025 ko notify hue, 18 mahine ke daur mein. Saaf notice aur haan, data dekhne-sudharne ka haq, jawab 90 din mein, suraksha mein chook par 250 crore rupaye tak ka jurmana.

Zyada detail AI Agents book ke Chapter 101 mein. Apne kaam ke liye company ke vakeel se poochho.

### Code
Loan ka banaya hua data. Group B ke logon ki asli laayaki same hai, par unki "kamai" ka number kam dikhta hai (nakad kamai likhi nahi jaati). Group ka column model ko **diya hi nahi**:

```ml
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

rng = np.random.default_rng(0)
n = 20_000
B = rng.random(n) < 0.3
laayak = rng.normal(0, 1, n)                   # asli taakat, chhupi hui
chukaya = rng.random(n) < 1 / (1 + np.exp(-(0.5 + 1.5 * laayak)))
kamai = laayak - 0.8 * B + rng.normal(0, 0.5, n)   # B ki kam likhi
pin = B * 1.0 + rng.normal(0, 0.4, n)          # pin code = proxy
X = np.c_[kamai, pin]
tr, te = slice(0, 10_000), slice(10_000, n)

def report(p, had, naam):
    print(naam)
    haan = p >= np.where(B[te], had[1], had[0])
    for g, k in (("A", ~B[te]), ("B", B[te])):
        y, h = chukaya[te][k], haan[k]
        print(f"  {g}: chune {h.mean():.0%} | laayak mein se mile "
              f"{h[y].mean():.0%} | na-laayak ko mile {h[~y].mean():.0%}")

m1 = LogisticRegression().fit(X[tr][:, :1], chukaya[tr])
p1 = m1.predict_proba(X[te][:, :1])[:, 1]
report(p1, (0.6, 0.6), "sirf kamai, ek hi had")
m2 = LogisticRegression().fit(X[tr], chukaya[tr])
p2 = m2.predict_proba(X[te])[:, 1]
report(p2, (0.6, 0.6), "kamai + pin code, ek hi had")

print("pin code se group ka pata chalta hai? AUC",
      round(roc_auc_score(B[te], pin[te]), 2))
```

Kya "same recall" ke liye had alag kar sakte hain? Haan, par keemat dekho:

```ml
import numpy as np

rng = np.random.default_rng(1)
n = 20_000
def group(shift):                              # score aur sach
    s = rng.normal(shift, 1, n)
    return s, rng.random(n) < 1 / (1 + np.exp(-1.5 * s))
(sa, ya), (sb, yb) = group(0.5), group(-0.3)   # asli hissa bhi alag

def naap(s, y, had):
    h = s >= had
    return h.mean(), h[y].mean(), y[h].mean()

had_b = np.quantile(sb[yb], 1 - naap(sa, ya, 0.5)[1])
for naam, hb in (("ek had", 0.5), ("recall barabar", had_b),
                 ("chunaav barabar",
                  np.quantile(sb, 1 - naap(sa, ya, 0.5)[0]))):
    print(naam)
    for g, v in (("A", naap(sa, ya, 0.5)), ("B", naap(sb, yb, hb))):
        print(f"  {g}: chune {v[0]:.0%}, recall {v[1]:.0%}, "
              f"precision {v[2]:.0%}")
```

Differential privacy haath se. Sawaal: "class mein kitno ko bimari hai?" Aman ke aane se pehle aur baad ka jawab dekh kar uska raaz mat khulne do:

```ml
import numpy as np

rng = np.random.default_rng(0)
bina_aman, aman_ke_saath = 41, 42

def shor_wala(ginti, eps):                     # Laplace mechanism
    return ginti + rng.laplace(0, 1 / eps)

print("seedha jawab:", bina_aman, "->", aman_ke_saath, "(raaz khul gaya)")
for eps in (0.1, 1.0, 5.0):
    a = [shor_wala(bina_aman, eps) for _ in range(20_000)]
    b = [shor_wala(aman_ke_saath, eps) for _ in range(20_000)]
    pehchaan = (np.mean(np.array(b) > 41.5) + np.mean(np.array(a) < 41.5)) / 2
    galti = np.abs(np.array(a) - bina_aman).mean()
    print(f"eps {eps}: aam galti {galti:4.1f}, "
          f"chor sahi bola {pehchaan:.0%} baar")
```

### Line by line
- Pehle code mein group ka column model ko nahi diya, phir bhi laayak logon mein se A ke 78% ko loan mila, B ke sirf 47% ko. Wajah: B ki kamai kam likhi jaati hai. **Naap hi tedha tha.**
- Pin code jodne par B ka 60% ho gaya. Model ne khud seekha ki B ki kamai mein kuch jodna hai. Yahan proxy ne farak ghataya, doosre data mein badha bhi sakta hai. Isliye "proxy hata do" ya "rakh lo" ka tay jawab nahi: naapo. Aur pin code se group 0.96 AUC se pata chal jaata hai, to "humne group use nahi kiya" kehna sach nahi.
- Group ke hisaab se alag had lagana khud kanoon ke khilaaf ho sakta hai. Vakeel se poochhe bina mat karo. Asli ilaaj aksar data ka hai: B ki nakad kamai ko naapne ka behtar tareeka.
- Doosra code: "recall barabar" karne par B ki precision 80 se 69% hui. "Chunaav barabar" par 64%, aur recall ulta B ka zyada (77 banaam 67). Teeno ek saath barabar nahi hue. Yahi woh takraav hai.
- Seedha jawab 41 se 42 hua to sab jaan gaye ki Aman ko bimari hai. eps 0.1 par chor 52% baar sahi, yaani lagbhag sikka uchhalna, par jawab mein aam galti 10. eps 5 par jawab sateek, aur chor 96% baar sahi. Muft kuch nahi milta.

### Galti mat karna
"Humne gender ka column hata diya, ab model neutral hai." Nahi. Aur column hata dene se tum **naap** bhi nahi paoge. Jahan kanoon ijazat de, group ka column **jaanch ke liye** alag surakshit rakho, model ko mat do. Aur fairness ki jaanch ek baar ki cheez nahi: drift (Chapter 71) ek group mein pehle aata hai. Group ka number bhi dashboard par ho.

### Yaad rakho
Average chhupata hai, group dikhata hai. Naam hatana privacy nahi. Kaunsa insaaf chuna aur kyun, likho.

### Practice
Q73.1 Proxy pehchano: naukri ke model mein "college ka naam", "cricket club ka member", "Python ke saal". Kaunsa kisko chhupa sakta hai?
Q73.2 `group_report(y, haan, group)` likho: har group ki ginti, selection rate, recall. 30 se kam laayak log ho to recall ki jagah `kam data`.
Q73.3 Model card mein insaaf wala hissa likho, 4 line, pehle code ke number ke saath.
Q73.4 10 baar wahi sawaal poocha, har baar eps = 1 ka shor. Average lene se chor ko kya milega? Ilaaj?
Q73.5 Grahak bolta hai "mera data mita do". Table se to mita diya. Model ka kya? Do soch likho.

## 74. ML system design: naksha pehle

### Kahani
Do mistri aaye. Pehla bola "marble lagayenge, ekdum mast". Doosre ne poocha "kitne log rahenge? barish mein paani kahan se aata hai? kitna kharcha?" Riya ki mummy ne doosre ko rakha. ML ke interview mein bhi, aur kaam par bhi, "deep learning lagayenge" bolne wala pehla mistri hai.

### Matlab kya hai
**Naksha, 9 sawaal.** Isi kram mein:

1. **Kaam**: kaun faisla lega, is number se kya badlega? ML chahiye bhi?
2. **Number**: business ka (paisa, waqt) aur ML ka (recall@k, MAE). Guardrail bhi.
3. **Had**: kitne sawaal, kitni der mein jawab, kitna paisa, kaunsa kanoon.
4. **Label**: kahan se, kitni der se, kitna sahi?
5. **Feature**: faisle ke waqt haath mein honge? Train aur live mein same code?
6. **Baseline, phir model**: niyam, logistic, boosting, uske baad deep.
7. **Jaanch**: time split, group ka number, keemat wala threshold.
8. **Serving**: batch ya online, model band ho to kya (fallback)?
9. **Nazar**: drift, label aane par number, dobara training, rollback.

### Code
**Example 1: UPI jaisa payment fraud.** Pehle paisa, phir model. Saare number nakli:

```ml
import numpy as np
from sklearn.linear_model import LogisticRegression

rng = np.random.default_rng(0)
n = 200_000                                    # ek din ke payment
def din():
    fraud = rng.random(n) < 0.002
    score = np.where(fraud, rng.beta(4, 2.5, n), rng.beta(1.2, 9, n))
    return fraud, rng.lognormal(6.5, 1.1, n), score
kal, (fraud, rakam, score) = din(), din()

def din_ka_kharcha(roko):
    chhoota = (rakam * (fraud & ~roko)).sum()  # paisa gaya
    pareshan = 25 * (~fraud & roko).sum()      # call, gussa grahak
    return chhoota + pareshan

print(f"kuch mat karo: Rs {din_ka_kharcha(np.zeros(n, bool)):,.0f}")
print("niyam (rakam > 10,000): Rs "
      f"{din_ka_kharcha(rakam > 10_000):,.0f}")
for had in (0.3, 0.5, 0.7):
    r = score > had
    print(f"had {had}: Rs {din_ka_kharcha(r):,.0f} | roke {r.sum():,} | "
          f"precision {fraud[r].mean():.0%}, recall {r[fraud].mean():.0%}")

# har payment ki apni had: chance x rakam > pareshani ka kharcha
L = lambda s: np.c_[np.log(s), np.log(1 - s)]
cal = LogisticRegression().fit(L(kal[2]), kal[0])   # kal ke label se
sahi_chance = cal.predict_proba(L(score))[:, 1]
for naam, c in (("score ko chance maan liya", score),
                ("calibrate karke", sahi_chance)):
    r = c * rakam > 25 * (1 - c)
    print(f"{naam}: Rs {din_ka_kharcha(r):,.0f} | roke {r.sum():,}")
print(f"peak: {n / 86400 * 6:.0f} payment/second, jawab 100 ms mein")
```

Naksha:

```text
 payment --> [API: 100 ms] --> [niyam: blacklist, had] --> haan / nahi
                  |                                          |
            [feature store: pichhle 1 ghante               [shak: OTP
             ki ginti, naya phone?]                         maango]
                  |                                          |
            [boosting model] ---- log: features, score, version
                                         |
      label 1-45 din baad (shikayat) --> [mahine ki training] --> shadow
      model band? sirf niyam chalein, payment mat roko
```

**Example 2: Recommendation, shopping app ka pehla page.** 1 crore user, 5 lakh item. Sabka sabse guna karna mumkin hai kya?

```ml
import numpy as np

user, item, dim = 10_000_000, 500_000, 64
print(f"har user x har item: {user * item:.0e} score, "
      f"{user * item * dim * 2:.0e} guna-jod")
print(f"item ke vector: {item * dim * 4 / 1e6:.0f} MB, memory mein aayega")

rng = np.random.default_rng(0)                 # chhota namoona: 2 kadam
items = rng.normal(size=(20_000, 32))
u = rng.normal(size=32)
asli = items @ u + 4 * rng.normal(size=20_000)   # mehnge model ka score
sasta = items @ u
top = lambda s, k: set(np.argsort(-s)[:k].tolist())
for k in (50, 200, 1000):
    c = top(sasta, k)
    print(f"retrieval {k:>4}: asli top 20 mein se {len(c & top(asli, 20))} "
          f"aaye, bada model {k / 20_000:.1%} item par")
```

```text
 5 lakh item -> [retrieval: two-tower + popular + naye] -> 500
     -> [ranking: boosting, 50 feature] -> 50
     -> [niyam: stock, dohraav, alag-alag brand] -> 10 -> user
 log: kya dikhaya, kis jagah, click, kharida --> roz ki training
 baseline: is hafte ke sabse zyada bike 10. Faisla: A/B, naap kharid
```

### Line by line
- Fraud: "rakam > 10,000 rok do" wala niyam kuch **na** karne se bhi mehnga nikla (4.84 lakh banaam 4.60 lakh). Baseline naapna isliye zaroori hai.
- Had 0.5 par kharcha sabse kam, jabki precision sirf 34% hai. 0.7 par precision 94%, par kharcha dhai guna. "Achhi precision" boss ka number nahi hai, paisa hai.
- Phir samajhdaari dikhayi, har payment ki apni had, aur kharcha 35 lakh ho gaya! Kyun? Score 0.12 ka matlab 12% chance **nahi** tha. Fraud to 0.2% hi hain. Calibrate (Chapter 35) karte hi 1.06 lakh, sabse sasta. **Score ko chance maan kar paisa mat jodo.**
- Peak 14 payment prati second: ek chhota server bhi kar lega. Mushkil hissa 100 ms mein feature laana hai.
- Recommendation: sab user x sab item = 6e+14 guna-jod. Isliye do kadam. Par retrieval mein 50 hi laaye to asli top 20 mein se 5 mile, 1,000 par sab 20. Ranking wala model kitna bhi achha ho, jo retrieval ne nahi diya use woh dikha nahi sakta. Isliye retrieval ka apna naap **recall@k**.

**Interview mein** sabse zyada chhoot-ta hai: sawaal poochna, baseline, label kahan se, leakage, aur nazar. 45 minute mein 5 minute sawaal, 5 number, 10 data aur feature, 10 model aur jaanch, 10 serving aur nazar, 5 "kya toot sakta hai". Yeh hamara baant hai, koi pakka niyam nahi.

| Kaggle | Asli kaam |
|---|---|
| Data aur metric mile hue | dono tumhe banane hain |
| 0.001 behtar = jeet | 0.001 ke liye 5 model ka jhund koi nahi sambhalega |
| Ek baar submit | saalon tak chalana |
| Test chhupa hai | test bhavishya hai |
| Seekhte ho: feature, CV, boosting | Seekhte ho: sawaal, data, logon ko samjhana |

Dono karo. Kaggle se haath tez hota hai, asli project se dimaag.

**Portfolio**: 10 notebook se behtar **ek poora project**. README mein: sawaal kya tha, baseline kitna, tumhara kitna, **kya nahi chala**, kahan fail hota hai, kaise chalayein (ek command), aur chalti hui API ya chhoti video.

**Data kahan rehta hai, bade ghar mein?**

| Naam | Kaisa | Kiske liye |
|---|---|---|
| **Data warehouse** | saaf, table mein, pehle se tay column | report, SQL |
| **Data lake** | sab kuch jaisa aaya: JSON, photo, log | ML, baad mein sochenge |
| **Lakehouse** | lake ki sasti jagah + table ke niyam (Iceberg, Delta) | dono |

Lake mein bina naam-pata ke daalte raho to **data swamp** (daldal) ban jata hai. Har file ka maalik aur matlab likho.

**Kubeflow** = Kubernetes par ML ka karkhana: pipeline ke kadam, bade training job, model serving. Kubernetes pehle se ho aur kai team ML karti hon, tab lo. Akele ya chhoti team ke liye cron + MLflow (Chapter 69) kaafi hai.

### Galti mat karna
Design mein sirf model ke dabbe banana. "Model band ho gaya to?" ka jawab har naksha mein ho. Fraud mein: niyam par wapas. Recommendation mein: popular list. Aur feature ke liye live check: "pichhle 1 ghante ki ginti" training mein aasaan hai, 100 ms mein live nikaalna alag system maangta hai. Pehle woh dekho, phir feature par itrao.

### Yaad rakho
Kaam, number, had, label, feature, baseline, jaanch, serving, nazar. Model beech ka ek dabba hai.

### Practice
Q74.1 "Khane ki delivery kitni der mein aayegi" ka 9 sawaal wala naksha, har sawaal ek line.
Q74.2 Fraud wale code mein galat rokne ka kharcha 25 se 200 karo. Sabse achhi had kis taraf jaati hai?
Q74.3 Fraud model ka recall 60% hai. Boss 95% maangta hai. Kya dikhaoge?
Q74.4 Recommendation mein position bias kya hai? Pehli jagah wali cheez par click zyada kyun, aur training par asar?
Q74.5 Tumhare Project 6, 8 ya 10 ka README ka dhaancha likho: 7 heading.

## Revision Test 12

R12.1 pickle, skops, ONNX: kab kaunsa? Ek-ek line.
R12.2 API ka jawab training ke jawab se alag aa raha hai, koi error nahi. Teen cheez jo dekhoge.
R12.3 Reproducible run ke liye paanch cheez.
R12.4 Data drift aur concept drift mein farak. Bina label ke kaunsa pakad sakte ho?
R12.5 `psi_haath(p, q)` likho jo hisson ki do list le. `[0.2, 0.8]` aur `[0.2, 0.8]`, phir `[0.2, 0.8]` aur `[0.5, 0.5]`.
R12.6 Shadow, canary, A/B: kram aur har ek ka ek sawaal.
R12.7 "Average accuracy 92%, insaaf ho gaya." Do sawaal poochho.
R12.8 Tumhare naye model ka naksha: model band hone par kya hoga, ek line har ek ke liye: churn, fraud, recommendation.

## Project 12 (Final): Churn, kachche data se zinda API tak

**Goal:** Mobile recharge company ke liye poora system: kaunsa grahak agle 30 din mein chhod dega? Kachche data se shuru, aur ant mein tested API, drift report, CI aur Dockerfile. Yeh poori book ek jagah hai.

**Kaise dikhega:**

```text
$ python churn_train.py
data theek: ... grahak, ... ghatna
baseline (din_se_recharge)  PR-AUC ...
logistic                    PR-AUC ...
boosting (tuned)            PR-AUC ...
chuna: ...   had: 0....   (offer Rs 50, grahak khoya Rs 600)
test (naya mahina): PR-AUC ..., bachat Rs ... per 1,000 grahak

POST /predict {...}  ->  {"chance": 0.41, "offer_do": true, "version": ...}
drift report: recharge_90 PSI 0.38  DEKHO
```

**Niyam:**

- Data khud banao, fixed seed: `grahak` table aur `ghatna` table (har recharge aur har shikayat, tareekh ke saath). Report mein likho ki banaya hua hai.
- **Snapshot**: ek tareekh par khade ho. Feature sirf us se **pehle** ke, label sirf us ke **baad** ke 30 din.
- Data mein ek jaal bhi rakho: `band_karne_ka_kaaran`, jo sirf jaane ke baad bharta hai. Use feature mein lene par test fail hona chahiye.
- Baanto samay se: purane mahine train, uske baad ka validation, sabse naya test. Test ek baar.
- Baseline pehle. Tuning sirf train aur validation par.
- Threshold keemat se: offer Rs 50, bachane layak grahak gaya to Rs 600 ka nuksaan, aur maan lo offer 40% ko rok leta hai.
- Model skops mein, card ke saath. API anjaan column aur had ke bahar ka input wapas kare.
- pytest: leakage, directional, group, API. CI file `actionlint` se paas.

**Steps:**

1. `churn_data.py`: data maker aur `jaancho()`.
2. `churn_features.py`: `features(grahak, ghatna, tareekh)`. Training aur API dono isi ko use karein.
3. `churn_train.py`: snapshots, baseline, do model, tuning, had, card, save.
4. `churn_api.py`: `/health`, `/predict`.
5. Test file. Pehle leakage wala test likho: snapshot ke baad ka data badlo, feature wahi rehne chahiye.
6. `drift.py`: PSI, ek kharab mahina banakar dikhao ki pakadta hai.
7. CI file, Dockerfile, README. README mein: baseline, tumhara number, kya nahi chala, kahan mat lagao.

**Extra challenge:** Score ke hisaab se sabko offer dene ki jagah kismat se aadhe ko do (A/B test), aur naapo ki offer ne sach mein kitne roke. Simulation se dikhao. Phir socho: jo **khud hi** rukne wale the unhe offer dena paisa barbaad hai. Is soch ko **uplift modeling** kehte hain.

## ML Dictionary

Ek line, ek shabd. Bhool jao to yahan dekho.

| Shabd | Seedha matlab |
|---|---|
| A/B test | do group, kismat se baant kar asli duniya mein tulna |
| Accuracy | 100 mein kitne sahi |
| Activation | network mein tedhapan laane wala mod |
| Active learning | insaan se sirf shak wale ka label maangna |
| Adam | har weight ka apna kadam rakhne wala optimizer |
| Anomaly detection | ajeeb cheez pakadna |
| ARIMA | purane din aur purani galtiyon se aage ka andaza |
| Attention | zaroori jagah par zyada nazar |
| AUC | kismat ka ek haan, ek na se upar aane ka chance |
| Augmentation | label badle bina data ko thoda badalna |
| Autoencoder | chhota karke wapas banane wala network |
| Autograd | gradient apne aap nikaalna |
| Backpropagation | galti ko peeche har weight tak bhejna |
| Backtest | guzre samay mein khade hokar jaanchna |
| Bagging | alag namoone par kai model, phir average |
| Bandit | kai button, sabse achha inaam dhoondna |
| Baseline | sabse sasta andaza, jise harana hai |
| Batch norm | batch ke hisaab se number sambhalna |
| Bayes theorem | naye saboot se chance badalna |
| Bias (galti) | hamesha ek taraf ki chook |
| Bias-variance | seedhapan aur ratte ka jhagda |
| Boosting | har naya ped pichhli galti sudhaare |
| Bootstrap | apne hi data se baar-baar namoona |
| Calibration | 70% bola to 70% hi nikle |
| Canary | pehle thode logon ko naya dena |
| Champion / challenger | live model aur use harane wala |
| Class imbalance | ek class bahut kam |
| Classification | kaunsa dabba |
| Clustering | bina label dher banana |
| CNN | chhota lens poori photo par chalane wala network |
| Coefficient | feature ka weight |
| Cold start | naye user ya item ka itihaas nahi |
| Collaborative filtering | milte-julte logon ki pasand |
| Concept drift | input aur jawab ka rishta badalna |
| Confidence interval | andaze ki had |
| Confusion matrix | kisko kya bola, ginti ki table |
| Correlation | do cheezein saath chalna |
| Cross-validation | baari-baari har hisse par jaanch |
| Data drift | input ki shakal badalna |
| Data leakage | jawab ka chori se feature mein aana |
| DBSCAN | bheed ke hisaab se dher |
| Decision tree | haan/nahi sawaalon ka ped |
| Differential privacy | naap ka shor, taaki ek insaan chhupa rahe |
| Dropout | seekhte waqt kuch neuron band |
| Early stopping | validation bigadte hi rukna |
| EDA | model se pehle data ko dekhna |
| Embedding | cheez ka matlab wala vector |
| Ensemble | kai model ki milkar raay |
| Epoch | poora data ek baar dekhna |
| Epsilon-greedy | zyada tar best, kabhi-kabhi naya |
| F1 | precision aur recall ka milan |
| Feature | jo hum dekh sakte hain |
| Feature engineering | kaam ka feature banana |
| Feature store | train aur live ke liye ek jagah feature |
| Federated learning | data ghar par, sirf weights bahar |
| Fine-tuning | sikhe hue model ko thoda aur sikhana |
| GAN | banane wala aur pakadne wala network |
| Gini | dabbe mein milawat ka naap |
| Gradient | sabse tez chadhai ki disha |
| Gradient clipping | bade kadam ko kaatna |
| Gradient descent | dhalaan par neeche utarna |
| Guardrail | jo number girna nahi chahiye |
| Hyperparameter | seekhne se pehle tay ki hui setting |
| Imputation | khaali khaana bharna |
| Inference | sikhe model se poochna |
| Isolation Forest | jo jaldi akela ho jaye woh ajeeb |
| K-Means | k beech ke point, sab apne paas wale mein |
| KNN | padosi se poochho |
| KS test | do shakal ke beech sabse badi doori |
| Label | sahi jawab |
| Lag | pichhli value |
| Learning rate | kadam ka size |
| Lineage | jawab se data tak ki vanshavali |
| Linear regression | sabse kam square wali line |
| Log loss | galat hone par pakke jawab ko zyada saza |
| Logistic regression | haan ka chance dene wali line |
| Loss | galti ka number |
| LSTM | darwaze wali lambi yaad ka network |
| MAE | galti ka average |
| MASE | sasti trick ke mukable galti |
| Matrix factorization | user aur item ke chhote vector |
| MLflow | runs aur model ka register |
| MLOps | model ko live mein zinda rakhna |
| Model card | model ka parichay patra |
| Monotonic constraint | feature badhe to jawab ek hi taraf |
| Naive Bayes | har shabd ka alag vote |
| One-hot | har category ka apna 0/1 column |
| ONNX | model ka har jagah chalne wala roop |
| Optimizer | gradient dekh kar weight badalne wala |
| Orchestration | kaam ka kram, retry aur khabar |
| Outlier | bheed se door wala number |
| Overfitting | ratta: train achha, naya kharab |
| p-value | sirf kismat se itna farak dikhne ka chance |
| PCA | kam number mein zyada phailaav |
| Permutation importance | column shuffle karo, kitna gira |
| Pipeline | taiyaari aur model ek dor mein |
| Pooling | tukde ka sabse bada number rakhna |
| Precision | jinhe haan bola unme kitne sach |
| Precision@k | dikhayi k mein kitni pasand |
| Proxy | chhupi baat batane wala doosra column |
| PSI | purani aur nayi shakal ka farak |
| Q-learning | har haalat mein har kaam ki keemat seekhna |
| Quantile | itne percent isse neeche |
| R2 | average se kitna behtar |
| Random Forest | alag-alag pedon ki panchayat |
| Recall | sach mein haan mein se kitne pakde |
| Regression | kitna, yaani number ka andaza |
| Regularization | bade weight par saza |
| Reinforcement learning | inaam se seekhna |
| Residual | asli minus andaza |
| RMSE | badi galti par zyada saza wala naap |
| Seasonality | tay samay par lautne wala pattern |
| Self-supervised | data khud sawaal bane |
| Shadow | naya chale par user ko na dikhe |
| SHAP | har feature ne jawab kitna hilaya |
| Skip connection | input ko seedha aage bhi bhejna |
| Softmax | sab chance ka jod 1 |
| Stationarity | samay ke saath shakal na badle |
| Stratify | har hisse mein class barabar |
| SVM | sabse chaudi sadak wali line |
| Tensor | gradient yaad rakhne wala array |
| TF-IDF | is text mein khaas shabd ka vazan |
| Threshold | haan bolne ki had |
| Training-serving skew | train aur live ka feature alag banna |
| Transfer learning | kisi aur kaam ka seekha lagana |
| Type 1 / type 2 error | jhootha alarm / chhooti hui baat |
| Underfitting | model zyada seedha |
| VAE | baadal se naya banane wala autoencoder |
| Validation set | chunne ke liye alag rakha data |
| Variance | data badla to jawab kitna hila |
| Weak supervision | kacche niyam ke vote se label |
| Weight decay | har kadam weight thoda chhota |
| XGBoost | tez aur mashhoor boosting |

## Aage kya?

Shabash! Aam ki narmi se shuru kiya tha, aur ab kachche data se tested API tak ka poora system bana liya. Aage:

1. **Project 12 ko apna banao.** Banaya hua data hatao, kisi asli khule data par lagao. README mein baseline, apna number, aur kya nahi chala, teeno likho.
2. **Kisi asli insaan ka ek kaam karo.** Mohalle ki dukaan ki bikri, coaching ke bachche jo beech mein chhodte hain. 100 rows ka asli data, 1 lakh rows ke saaf data se zyada sikhata hai. Pehle ijazat lo, naam hatao.
3. **Ek Kaggle competition poora karo.** Jeetne ke liye nahi, aakhri din doosron ka code padhne ke liye.
4. **Agli books:** AI Agents book (Transformer, LLM, fine-tuning, RAG), DevOps book (Docker, CI/CD, monitoring), AWS book (cloud par), Databases book (asli data yahin rehta hai), DSA book (interview).
5. **Roz ki aadat.** Naya tareeka padho to 3 sawaal: baseline se kitna behtar? kis data par? tootega kahan?
6. **Sikhao.** Dadi ko overfitting samjha do. Unhe samajh aa gaya, to tumhe bhi aa gaya.
