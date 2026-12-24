# Part 7: Nazar aur bharosa

## 33. Logs, metrics, traces: doctor ke teen sawaal

### Kahani
Dadi bimaar hain. Doctor pehle **thermometer** lagata hai: 102. Ek number, turant pata ki gadbad hai. Phir poochhta hai "kal se kya-kya hua?" Dadi **poori kahani** sunati hain. Phir X-ray mein dekhta hai dard **kis raaste se kahan tak** ja raha hai. Teeno alag kaam ke hain. Sirf thermometer se ilaaj nahi hota, aur har aane wale ka X-ray bhi nahi karte.

### Matlab kya hai
- **Metric** = number, samay ke saath. "Is minute 3% request fail." Sasta, alarm ke liye.
- **Log** = ek ghatna ki line. "02:14, order 81 fail, card mana." Detail ke liye.
- **Trace** = ek request ka poora safar, kai service ke paar. Har tukda ek **span**.
- **Observability** = bahar se dekh kar andar ka haal samajh paana, naye sawaal ke liye naya code daale bina.

| Sawaal | Kaun |
|---|---|
| Kuch gadbad hai? | metric |
| Kahan, kis service mein? | trace |
| Theek kya hua? | log |

- **Structured log** = line nahi, JSON. Machine dhoondh sake: `order_id=81`.
- **RED** (har service ke liye) = **R**ate kitni request, **E**rrors kitni fail, **D**uration kitni der.
- **USE** (har machine/pool ke liye) = **U**tilization kitna bhara, **S**aturation kitni line lagi, **E**rrors.
- **Percentile**: p95 = 300 ms matlab 100 mein 95 log isse jaldi nibte, 5 ko isse zyada laga.
- **OpenTelemetry** (OTel) = teeno bhejne ka khula, saanjha tareeka. Code ek baar likho, dekhne wala tool baad mein badlo. **OTLP** = uski bhasha (port 4317 gRPC, 4318 HTTP). **Collector** = beech ka dakghar.

### Code
Pehle **percentile**, kyunki average jhooth bolta hai:

```python
import math

def p(naap, kitna):
    s = sorted(naap)
    return s[math.ceil(kitna / 100 * len(s)) - 1]

subah = [40] * 95 + [60] * 5
shaam = [40] * 94 + [3000] * 6
for naam, n in (("subah", subah), ("shaam", shaam)):
    print(f"{naam}: average {sum(n) / len(n):.0f}, p50 {p(n, 50)},"
          f" p95 {p(n, 95)}, p99 {p(n, 99)}")

a, b = [10] * 100, [10] * 88 + [1000] * 12
print("do server ke p95 ka average:", (p(a, 95) + p(b, 95)) / 2,
      "| asli p95:", p(a + b, 95))

panne = 20                          # ek page kholne mein 20 request
print(f"page mein kam se kam ek dheemi: {1 - 0.99 ** panne:.0%}")
```

Ab ek app jo **structured log** likhe. Har line mein wahi `request_id`, bina har jagah pass kiye:

```python file=log_ghar.py
import contextvars, json, logging, sys

rid = contextvars.ContextVar("rid", default="-")
CHHUPAO = {"password", "token", "authorization", "card"}

class JsonLine(logging.Formatter):
    def format(self, r):
        extra = {k: ("***" if k.lower() in CHHUPAO else v)
                 for k, v in getattr(r, "data", {}).items()}
        line = {"level": r.levelname, "msg": r.getMessage(),
                "rid": rid.get(), **extra}
        if r.exc_info:
            line["error"] = r.exc_info[0].__name__
        # asli mein "ts" (samay) bhi
        return json.dumps(line, ensure_ascii=False, separators=(",", ":"))

h = logging.StreamHandler(sys.stdout)
h.setFormatter(JsonLine())
log = logging.getLogger("dukaan")
log.setLevel("INFO")
log.addHandler(h)
log.propagate = False
```

```python file=dukaan.py
import re
from fastapi import FastAPI, HTTPException, Request
from log_ghar import log, rid

app = FastAPI()

@app.middleware("http")
async def pehchaan(request: Request, call_next):
    aaya = request.headers.get("x-request-id", "")
    # bahar se aaya kuch bhi seedha log mein nahi
    rid.set(aaya if re.fullmatch(r"[\w-]{1,64}", aaya) else "naya-1")
    r = await call_next(request)
    route = request.scope.get("route")
    log.info("request", extra={"data": {
        "status": r.status_code,
        "route": getattr(route, "path", "?")}})
    r.headers["x-request-id"] = rid.get()
    return r

@app.post("/orders/{oid}/pay")
def pay(oid: int, data: dict):
    log.info("paisa shuru", extra={"data": {"order_id": oid, **data}})
    if data["rs"] > 500:
        log.warning("bank ne mana kiya", extra={"data": {"order_id": oid}})
        raise HTTPException(402, "card mana")
    return {"ok": True}
```

```python
from fastapi.testclient import TestClient
from dukaan import app

c = TestClient(app)
c.post("/orders/81/pay", json={"rs": 900, "card": "4111 1111"},
       headers={"x-request-id": "abc-7"})
c.post("/orders/82/pay", json={"rs": 50},
       headers={"x-request-id": 'x" , "level": "NAKLI'})
```

Ab **trace**. Asli OpenTelemetry SDK, bas bhejne ki jagah memory mein rakh rahe hain. `order` service `payment` ko bulati hai:

```python file=safar.py
import json
from opentelemetry import trace
from opentelemetry.propagate import extract, inject
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import (
    InMemorySpanExporter)
from opentelemetry.trace import SpanKind, Status, StatusCode

dabba = InMemorySpanExporter()       # asli: OTLPSpanExporter

def tracer(service):
    p = TracerProvider(resource=Resource({"service.name": service}))
    p.add_span_processor(SimpleSpanProcessor(dabba))
    return p.get_tracer("dukaan")

order, payment = tracer("order"), tracer("payment")

def payment_service(headers, rs):
    with payment.start_as_current_span(
            "POST /charge", context=extract(headers),
            kind=SpanKind.SERVER) as s:
        s.set_attribute("http.request.method", "POST")
        s.set_attribute("http.route", "/charge")
        with payment.start_as_current_span("bank ko phone") as b:
            if rs > 500:
                b.set_status(Status(StatusCode.ERROR, "card mana"))
                return 402
        return 200

def order_service(rs):
    with order.start_as_current_span("POST /orders",
                                     kind=SpanKind.SERVER):
        with order.start_as_current_span("db: INSERT orders"):
            pass
        with order.start_as_current_span("payment bulao",
                                         kind=SpanKind.CLIENT):
            headers = {}
            inject(headers)                 # traceparent daalo
            return headers, payment_service(headers, rs)
```

```python
from safar import dabba, order_service

headers, status = order_service(900)
spans = dabba.get_finished_spans()
print("status", status, "| header:", list(headers),
      "| tukde:", headers["traceparent"].count("-") + 1)
print("alag trace id:", len({s.context.trace_id for s in spans}))

def ped(maa=None, gehrai=0):
    bachche = [s for s in spans
               if (s.parent.span_id if s.parent else None) == maa]
    for s in sorted(bachche, key=lambda s: s.start_time):
        kharab = " <- ERROR" if s.status.status_code.name == "ERROR" else ""
        print("  " * gehrai + f"[{s.resource.attributes['service.name']}]"
              f" {s.name}{kharab}")
        ped(s.context.span_id, gehrai + 1)
ped()
```

Collector ki file, **yahan nahi chalayi**. App sirf collector ko bhejti hai, aage kahan jaye yeh file batati hai:

```yaml norun
receivers:
  otlp:
    protocols:
      grpc: {endpoint: 0.0.0.0:4317}
      http: {endpoint: 0.0.0.0:4318}
processors:
  memory_limiter: {check_interval: 1s, limit_mib: 400}
  batch: {}
exporters:
  otlphttp/traces: {endpoint: http://tempo:4318}
service:
  pipelines:
    traces:
      receivers: [otlp]
      processors: [memory_limiter, batch]
      exporters: [otlphttp/traces]
```

### Line by line
- Shaam ko average 218 lagta hai "thoda dheema". p50 bilkul theek. p95 ne sach bola: 100 mein 6 log 3 second ruke.
- **Percentile ka average mat lo.** Do server ke p95 ka average 505, asli 1000. Isliye agle chapter mein histogram ki balti jodenge, percentile nahi.
- Ek page 20 request kare to 18% page mein kam se kam ek p99 wali dheemi request hogi. Isliye p99 "sirf 1% log" nahi hai.
- Teen line mein wahi `abc-7`. Log tool mein yeh id daalo, poori kahani saamne. `card` apne aap `***`.
- Doosri request ka header chaalaki se bhara tha, nakli log line banane ke liye. Regex ne rok diya. Bahar se aayi cheez log mein bhi bharose layak nahi.
- `route` mein `/orders/{oid}/pay` hai, `/orders/81/pay` nahi. Ginti isi se banegi.
- Trace: paanch span, do service, **ek** trace id. `inject` ne `traceparent` header lagaya, `extract` ne padha. Beech ki ek service ne header aage nahi bheja to safar wahin toot jata hai.
- Asli project mein yeh haath se nahi likhte. FastAPI, SQLAlchemy, httpx ke liye **auto-instrumentation** hai. Haath se sirf apne khaas kadam ke span jodo.
- **Sampling**: har request ka trace rakhna mehnga. **Head sampling** = shuru mein hi tay (10% rakho). **Tail sampling** = poora hone par tay: error aur dheemi sab, baaki 1%. Collector mein hota hai.

**Log level:** `ERROR` = kisi ko dekhna hai. `WARNING` = ajeeb par chal gaya. `INFO` = kaam ki ghatna. `DEBUG` = production mein band. Har cheez ERROR likhoge to asli ERROR khoega.

### Galti mat karna
- Log mein password, token, poora card, Aadhaar. Log kai logon ko dikhte hain aur mahino rehte hain.
- `except: log.error("kuch hua")`. `log.exception` likho aur id saath do.
- Request ke andar 200 line log. Bill bhi aur shor bhi. Ek request par ek achhi line (**wide event**) jisme sab khaane hon.
- App ka log file mein likh kar bhool jaana. Container mein `stdout` par likho, uthane wala uthayega (Chapter 22).
- Teeno alag-alag rakhna jo ek doosre se na judein. Log mein `trace_id` bhi daalo.

### Yaad rakho
Metric bataye gadbad hai, trace bataye kahan, log bataye kya. Average nahi, percentile.

### Practice
Q33.1 In 20 naap ka p50, p95 aur average nikaalo: 18 baar 50 ms, ek 400, ek 5000. Boss ko ek line mein kya batoge?
Q33.2 RED ya USE: (a) checkout API, (b) database connection pool, (c) disk, (d) login service. Har ek ke liye teen number likho.
Q33.3 `JsonLine` ko aisa banao ki email `riya@example.com` `r***@example.com` dikhe, chahe `msg` ke andar ho.
Q33.4 Trace mein `POST /orders` 900 ms, uske andar `db` 40 ms aur `payment` 200 ms. Baaki 660 ms kahan gaye? Kya karoge?
Q33.5 Tail sampling likho: list of trace (dict: `error`, `ms`) lo, error aur 1000 ms se dheemi sab rakho, baaki ka 10% (fixed seed).

## 34. Prometheus aur Grafana: bijli ka meter

### Kahani
Ghar ke bahar bijli ka meter hai. Woh sirf **aage** badhta hai: 4821, 4830, 4833. Akele number se kuch pata nahi. Meter wala har mahine aakar **padh** leta hai, do padhai ka farak nikaalta hai: "is mahine 210 unit". Meter badla to 0 se shuru, par wala samajh jata hai. **Prometheus** yahi meter padhne wala hai, bas har 15 second mein aata hai.

### Matlab kya hai
- **Prometheus** = har app ke `/metrics` page ko khud aakar padhta hai (**pull**, **scrape**), aur number samay ke saath rakhta hai.
- **Counter** = sirf badhta hai: kul request. Naam `_total` par khatam.
- **Gauge** = upar-neeche: abhi kitne log andar, memory.
- **Histogram** = naap ko baltiyon mein ginna: 0.1 second tak kitne, 0.3 tak kitne.
- **Label** = ek number ke pehlu: `route="/menu"`, `status="500"`.
- **Series** = naam + labels ka ek alag jod. **Cardinality** = kitni series hain. Yahi Prometheus ka bill hai.
- **PromQL** = sawaal ki bhasha. **Grafana** = graph aur dashboard. Prometheus rakhta hai, Grafana dikhata hai.

### Code
App jo apna meter khud lagaye:

```python file=meter.py
import time
from fastapi import FastAPI, Request, Response
from prometheus_client import (CollectorRegistry, Counter, Gauge,
                               Histogram, generate_latest)

R = CollectorRegistry()
KUL = Counter("http_requests_total", "Kul requests",
              ["method", "route", "status"], registry=R)
DER = Histogram("http_request_duration_seconds", "Kitni der lagi",
                ["route"], buckets=[0.05, 0.1, 0.3, 1, 3], registry=R)
ANDAR = Gauge("http_requests_in_progress", "Abhi andar", registry=R)

app = FastAPI()

@app.middleware("http")
async def naapo(request: Request, call_next):
    if request.url.path == "/metrics":
        return await call_next(request)
    shuru, status = time.perf_counter(), 500
    with ANDAR.track_inprogress():
        try:
            r = await call_next(request)
            status = r.status_code
            return r
        finally:
            route = getattr(request.scope.get("route"), "path", "anjaan")
            KUL.labels(request.method, route, status).inc()
            DER.labels(route).observe(time.perf_counter() - shuru)

@app.get("/metrics")
def metrics():
    return Response(generate_latest(R), media_type="text/plain")

@app.get("/menu/{dish}")
def menu(dish: str):
    if dish == "toota":
        raise RuntimeError("bawarchi gir gaya")
    return {"dish": dish}
```

```python
from fastapi.testclient import TestClient
from meter import app

c = TestClient(app, raise_server_exceptions=False)
for d in ("dosa", "chai", "poha", "toota"):
    c.get(f"/menu/{d}")
c.get("/kuch-bhi")
for line in c.get("/metrics").text.splitlines():
    if line.startswith(("http_requests_total", "http_requests_in")):
        print(line)
```

Prometheus server yahan nahi hai. Isliye uske do sabse zaroori sawaal, `rate` aur `histogram_quantile`, khud banate hain. Asli Prometheus thoda aur dhyan rakhta hai (khidki ke kinaare ka andaaza), par soch yahi hai:

```python file=promql.py
def rate(samples):
    """samples: [(second, counter)]. Meter reset ho to sambhalo."""
    badha = 0
    for (_, a), (_, b) in zip(samples, samples[1:]):
        badha += b - a if b >= a else b      # b < a: app restart hui
    return badha / (samples[-1][0] - samples[0][0])

def quantile(q, baltiyan):
    """baltiyan: [(le, ab tak kitne)], aakhri le = inf."""
    chahiye = q * baltiyan[-1][1]
    neeche, pehle = 0.0, 0
    for le, n in baltiyan:
        if n >= chahiye:
            if le == float("inf"):
                return neeche                # aakhri asli seema
            return neeche + (le - neeche) * (chahiye - pehle) / (n - pehle)
        neeche, pehle = le, n
```

```python
import random
from promql import quantile, rate

print("aam      :", rate([(0, 100), (15, 130), (30, 160), (60, 220)]))
print("restart  :", rate([(0, 100), (15, 130), (30, 20), (60, 80)]))

rng = random.Random(5)
naap = [rng.lognormvariate(-2, 0.6) for _ in range(5000)]
asli = sorted(naap)[int(0.95 * 5000)]
def baltiyan(seema):
    return [(le, sum(x <= le for x in naap))
            for le in [*seema, float("inf")]]

print(f"asli p95 {asli:.3f}")
for seema in ([0.05, 0.1, 0.3, 1, 3], [0.1, 0.2, 0.3, 0.4, 0.5, 1],
              [0.05, 0.1]):
    print(f"baltiyan {seema}: {quantile(0.95, baltiyan(seema)):.3f}")
```

**Cardinality** ka bill:

```python
from prometheus_client import CollectorRegistry, Counter, generate_latest

def kitni_series(labels, values):
    r = CollectorRegistry()
    c = Counter("req_total", "x", labels, registry=r)
    for v in values:
        c.labels(*v).inc()
    return sum(l.startswith("req_total{")
               for l in generate_latest(r).decode().splitlines())

routes, status = ["/menu", "/order", "/pay"], ["200", "404", "500"]
print("route x status :", kitni_series(
    ["route", "status"], [(a, b) for a in routes for b in status]))
print("+ user_id      :", kitni_series(
    ["route", "status", "user"],
    [(a, b, str(u)) for a in routes for b in status for u in range(2000)]))
```

Asli **PromQL** ke sawaal, jo roz likhoge. **Yahan chalaye nahi:**

```text
# har second kitni request, service ke hisaab se
sum by (job) (rate(http_requests_total[5m]))

# kitne % fail
sum(rate(http_requests_total{status=~"5.."}[5m]))
  / sum(rate(http_requests_total[5m]))

# p95, route ke hisaab se (purani tarah ka histogram)
histogram_quantile(0.95,
  sum by (le, route) (rate(http_request_duration_seconds_bucket[5m])))

# pichhle 1 ghante mein kitne order
increase(orders_total[1h])

# disk 4 ghante mein bhar jayegi?
predict_linear(node_filesystem_avail_bytes[1h], 4 * 3600) < 0

# koi app jawab hi nahi de rahi
up == 0
```

Prometheus ki settings:

```yaml file=prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s
rule_files: [niyam.yml]
scrape_configs:
  - job_name: dukaan
    static_configs:
      - targets: ["menu:8000", "order:8000"]
```

```yaml file=niyam.yml
groups:
  - name: dukaan
    rules:
      - record: job:http_errors:ratio_rate5m
        expr: |
          sum by (job) (rate(http_requests_total{status=~"5.."}[5m]))
            / sum by (job) (rate(http_requests_total[5m]))
      - alert: AppGayab
        expr: up == 0
        for: 2m
        labels: {severity: page}
        annotations:
          summary: "{{ $labels.instance }} jawab nahi de raha"
          runbook_url: https://wiki.example/runbook/app-gayab
```

```vsh
yamllint -d relaxed prometheus.yml niyam.yml && echo "YAML theek"
```

Yeh sirf YAML ki jaanch hai. PromQL sahi hai ya nahi, yeh asli project mein `promtool check config prometheus.yml` aur `promtool test rules` batate hain. CI mein lagao.

### Line by line
- `/menu/dosa`, `/menu/chai` alag nahi, sab `/menu/{dish}`. Anjaan raaste `anjaan`. Warna koi bot lakhon URL maang kar lakhon series bana deta.
- `toota` par exception aayi, phir bhi ginti hui: `status, finally`. Sabse zaroori request wahi hain jo tootti hain.
- `rate` ne 2 per second bataya. Restart par counter 130 se 20 hua, phir bhi 1.83 aaya, minus nahi. (Jo restart se theek pehle hua aur padha nahi gaya, woh kho gaya.) Isliye counter par **hamesha pehle `rate`, phir `sum`**. Ulta karoge to ek pod ka reset sab bigaad dega.
- p95 ka andaaza: moti baltiyon ne kuch, patli ne asli ke zyada paas. Aakhri mein sabse badi balti hi 0.1 thi, to jawab 0.1 par **atak gaya**. Graph seedhi line dikhaye to shak karo. Balti ki seema apne SLO ke aas-paas rakho.
- Naye **native histogram** mein baltiyan khud ban jaati hain, bahut barik. Prometheus 3.8 se pakke hain, par scrape config mein `scrape_native_histograms: true` likhna padta hai. Docs ab inhi ki salah dete hain, jahan library sambhale.
- `user_id` label ne 9 series ko 18,000 bana diya. **Label mein kabhi nahi: user id, email, order id, poora URL.** Woh log aur trace ka kaam hai.
- `for: 2m`: ek chhoti chhink par alarm nahi, do minute lagataar ho tab.

**Push kab?** Job jo 5 second mein khatam ho jaye, use Prometheus padh nahi paayega. Uske liye **Pushgateway**, sirf aise hi kaam ke liye.

**Dashboard kaise?** Ek service, ek page, upar se neeche: (1) SLO aur error budget, (2) RED: request, error %, p50/p95/p99, (3) jispar tike ho: database, Redis, queue ki lambai, (4) USE: cpu, memory, pool. Deploy ki khadi lakeer sab graph par. 60 graph wala dashboard koi nahi padhta. Dashboard ki JSON git mein rakho.

### Galti mat karna
- Gauge par `rate()` ya counter ko seedha graph karna. Counter ka graph sirf chadhti pahadi hai.
- Second aur millisecond mila dena. Prometheus mein **second** aur **byte** ka riwaaj hai, naam mein likho.
- Python mein kai worker (`uvicorn --workers 4`): har worker ka apna meter, scrape har baar alag dikhega. `prometheus_client` ka multiprocess mode, ya ek pod mein ek worker.
- `/metrics` ko internet par khula. Andar ke raaste, version sab dikhte hain.
- `rate(x[15s])` jab scrape bhi 15s ka ho. Do padhai chahiye. Khidki kam se kam 4 guna rakho.

### Yaad rakho
Counter ko rate do, percentile histogram se lo, label mein kabhi id nahi.

### Practice
Q34.1 Counter, gauge ya histogram: queue ki lambai, kul bike ticket, query ka time, pool mein khaali connection, login fail.
Q34.2 `meter.py` jaisa: `orders_total{payment="upi"}` aur `order_rupees` histogram banao, 4 order daal kar chhapo.
Q34.3 PromQL likho: pichhle 5 minute mein `/pay` ke kitne percent request 1 second se zyada liye (histogram ki baltiyon se).
Q34.4 Service par 40 route, 5 method, 8 status, 12 pod. Ek histogram (10 balti) mein kitni series ban sakti hain? Kya hataoge?
Q34.5 Boss: "Dashboard sab hara hai par users ro rahe hain". Teen wajah socho.

## 35. SLO, alert, on-call: dhaage ki reel

### Kahani
Patang wale ke paas mahine ki ek reel dhaaga hai. Har kati patang mein thoda dhaaga jaata hai. Reel bhari ho to naye daanv aazmao. Aadhi se kam bachi to sambhal kar. Khatam? Is mahine naye daanv band, pehle dhaaga mazboot karo. Koi yeh nahi kehta "ek bhi patang na kate": tab koi patang udayega hi nahi. Yeh reel **error budget** hai.

### Matlab kya hai
- **SLI** (indicator) = naap. "Kitne % request theek aur 300 ms se jaldi."
- **SLO** (objective) = apna nishaana. "28 din mein 99.9%."
- **SLA** (agreement) = grahak se likhit vaada, tootne par paisa wapas. SLO hamesha SLA se **sakht** rakho.
- **Error budget** = 100% minus SLO. Itna tootna **theek** hai.
- **Burn rate** = budget kitni tezi se jal raha. 1 = theek khatam par khatam hoga. 14 = chaudah guna tez.
- **Page** = abhi jagao. **Ticket** = kal office mein dekho.
- **On-call** = is hafte jagne ki baari kiski.
- **Runbook** = "yeh alarm bajega to yeh karo", kadam-kadam.

### Code
```python file=slo.py
from dataclasses import dataclass

@dataclass
class SLO:
    nishaana: float            # 0.999
    din: int = 30

    @property
    def budget(self) -> float:
        return 1 - self.nishaana

    def band_minute(self) -> float:
        return self.din * 24 * 60 * self.budget

    def bacha(self, kul: int, kharab: int) -> float:
        return 1 - kharab / (kul * self.budget)

    def jalan(self, kharab_hissa: float) -> float:
        return kharab_hissa / self.budget
```

```python
from slo import SLO

for n in (0.99, 0.999, 0.9999):
    print(f"{n:.2%}: 30 din mein {SLO(n).band_minute():>5.1f} minute")

s = SLO(0.999)
print(f"10 lakh mein 400 fail: budget bacha {s.bacha(1_000_000, 400):.0%}")
print(f"10 lakh mein 1300 fail: budget bacha "
      f"{s.bacha(1_000_000, 1300):.0%}")

j = s.jalan(0.02)
print(f"abhi 2% fail: jalan {j:.0f}x, budget {30 * 24 / j:.0f}"
      " ghante mein khatam")
print("do service ek ke peeche ek, dono 99.9%:", f"{0.999 ** 2:.3%}")
```

Ab alarm. Seedha alarm "error > 1%" ya to shor karta hai, ya der se bajta hai. Google ki SRE Workbook **do khidki** wala tareeka batati hai: lambi khidki kahe "baat badi hai", chhoti kahe "abhi bhi ho rahi hai":

| Kaam | Lambi | Chhoti | Jalan | Budget gaya |
|---|---|---|---|---|
| Page | 1 ghanta | 5 minute | 14.4 | 2% |
| Page | 6 ghante | 30 minute | 6 | 5% |
| Ticket | 3 din | 6 ghante | 1 | 10% |

Chaar kahaniyon par teen alarm lagakar dekhte hain. Har minute 1000 request:

```python file=alarm.py
from slo import SLO

s = SLO(0.999)
KHIDKI = [("PAGE", 60, 5, 14.4), ("PAGE", 360, 30, 6),
          ("TICKET", 4320, 360, 1)]

def hissa(fail, abhi, minute):
    tukda = fail[max(0, abhi - minute + 1):abhi + 1]
    return sum(tukda) / minute / 1000

def do_khidki(fail, abhi):
    for naam, lambi, chhoti, had in KHIDKI:
        if (s.jalan(hissa(fail, abhi, lambi)) > had
                and s.jalan(hissa(fail, abhi, chhoti)) > had):
            return naam
    return None

def seedha(fail, abhi):                  # "5 minute mein 1% se zyada"
    return "PAGE" if hissa(fail, abhi, 5) > 0.01 else None

def baja(niyam, fail, shuru):
    """(kya, shuru hone ke kitne minute baad, kitne minute baja)"""
    b = [(t, k) for t in range(len(fail)) if (k := niyam(fail, t))]
    b = [x for x in b if x[1] == "PAGE"] or b     # page ho to sirf woh
    if not b:
        return "chup"
    return f"{b[0][1]} {b[0][0] - shuru}m baad, {len(b)}m baja"
```

```python
from alarm import baja, do_khidki, seedha

pehle = [0] * 4320                         # teen din shaanti
kahani = {
    "sab band 30 min": [1000] * 30 + [0] * 120,
    "ek jhatka 1 min": [60] + [0] * 60,
    "5% fail, 1 ghanta": [50] * 60 + [0] * 120,
    "0.5% fail, 2 din": [5] * 2880,
}
for naam, fail in kahani.items():
    print(naam)
    print("   seedha   :", baja(seedha, pehle + fail, 4320))
    print("   do khidki:", baja(do_khidki, pehle + fail, 4320))
```

Prometheus mein pehli line aisi dikhti hai. **Yahan sirf YAML jaancha hai:**

```yaml file=slo_niyam.yml
groups:
  - name: slo
    rules:
      - alert: BudgetTezJalRaha
        expr: |
          job:http_errors:ratio_rate1h{job="order"} > (14.4 * 0.001)
          and
          job:http_errors:ratio_rate5m{job="order"} > (14.4 * 0.001)
        labels: {severity: page}
        annotations:
          summary: "order: mahine ka budget 2 din mein khatam ho jayega"
          runbook_url: https://wiki.example/runbook/order-errors
```

```vsh
yamllint -d relaxed slo_niyam.yml && echo "YAML theek"
```

Aur **runbook**, jo raat 3 baje aadhi neend mein bhi samajh aaye:

```text
# order-errors
Matlab : order lene mein 1.4% se zyada fail
Asar   : grahak order nahi kar pa rahe, paisa ruk raha hai

1. Dashboard kholo: <link>. Kis route par? Kab se?
2. Us waqt deploy hua?  ->  `kubectl rollout undo deploy/order`
   Pehle wapas, wajah baad mein.
3. Payment service laal?  ->  flag `cash_only` ON karo, bank ko phone.
4. Database pool bhara?   ->  runbook/db-pool
5. 15 minute mein theek nahi  ->  incident kholo, Aman ko jagao.
Aakhri baar chalaya: jisne chalaya, woh tareekh likhe
```

### Line by line
- 99.9% ka matlab mahine mein 43 minute. 99.99% sirf 4 minute: insaan jaag kar laptop khole, itne mein khatam. Uske liye sab apne aap theek hona chahiye. Har extra 9 bahut mehnga hai.
- 1300 fail par budget **minus** 30%. Ab naye feature ruk kar mazbooti ka kaam. Yeh faisla pehle se likh kar rakho (**error budget policy**), jhagda us din mat karo.
- Do service ek ke peeche ek: 99.8%. Tumhara SLO un sab se upar nahi ho sakta jinpar tum tike ho.
- `sab band`: dono pehle hi minute mein baje. Do khidki wala theek hone ke baad bhi thodi der baja, kyunki 6 ghante / 30 minute wali jodi dheere bhoolti hai. Isliye page band karne se pehle graph dekho.
- `5% fail`: seedha 1 minute mein, do khidki 17 minute mein. Thodi der ki keemat par faltu page bachte hain. 17 minute zyada lage to had badlo, par pehle apne purane incident par aazmao.
- `ek jhatka`: seedhe alarm ne ek minute ke jhatke par jagaya. Do khidki chup rahi. Isi se log alarm se nafrat karte hain.
- `0.5% fail, 2 din`: seedha alarm **kabhi nahi** baja, aur budget jalta raha. Do khidki ne ticket diya, kisi ko raat mein nahi jagaya.

**Achha alarm ke chaar sawaal.** (1) User ko dard hai? (CPU 90% dard nahi hai, wajah ho sakti hai.) (2) Abhi kuch **kar** sakte ho? (3) Runbook hai? (4) Subah tak ruk sakta hai? To page nahi, ticket. Jawab nahi to alarm hatao.

**On-call insaani tareeke se:** baari kam se kam 4-6 log, primary aur secondary, raat ke page ke baad subah chhutti, har hafte "kaunsa alarm bekaar tha" ki 15 minute baithak. Alarm aaya to pehla kaam: **ack** karo, taaki doosre ko pata ho koi dekh raha hai.

### Galti mat karna
- SLO 100% rakhna. Tab har deploy galat hai.
- SLI server ke andar se naapna aur load balancer bhool jaana. Server band tha to "error" bhi nahi gina gaya. Jitna user ke paas se naapo utna sach.
- `/healthz` ki request bhi ginti mein. Woh hazaaron hain aur hamesha theek, asli dard chhupa deti hain.
- Alarm email par bhejna jahan 400 email pade hain. Page alag raasta, ticket alag.
- Kam traffic wali service par burn rate: 10 request mein 1 fail = 10%. Wahan ginti ki shart bhi jodo.

### Yaad rakho
Nishaana 100% nahi. Budget jale to jagao, budget khatam to feature ruke.

### Practice
Q35.1 SLO 99.5%, 28 din. Kitne minute band chalega? 5 lakh request mein kitni fail chalengi?
Q35.2 Ek dost ki list se bekaar alarm hatao: CPU > 80%, disk 4 ghante mein bharegi, ek pod restart hua, checkout 5% fail, certificate 10 din mein khatam. Har ek: page, ticket ya kuch nahi?
Q35.3 `alarm.py` mein kam traffic ka bachav jodo: lambi khidki mein kam se kam 20 fail ho tabhi baje.
Q35.4 "Login" ke liye SLI likho: kya theek gina jayega, kya nahi (galat password?), kahan se naapoge.
Q35.5 Disk bharne ka runbook likho, 5 kadam.

## 36. Gadbad ho gayi: rasoi mein aag

### Kahani
Hotel ki rasoi mein aag lagi. Achhi rasoi mein koi nahi chillata "kisne tel chhoda?" Ek banda zor se bolta hai "main dekh raha hoon". Ek gas band karta hai. Ek mehmaanon ko batata hai "10 minute, thanda paani lijiye". Aag bujhne ke **agle din** sab baithte hain: chimney kab saaf hui thi, aur aage dhakkan paas mein kaise rahe. Kisi ko nikaala nahi, kyunki phir agli baar koi sach nahi bolega.

### Matlab kya hai
- **Incident** = aisi gadbad jisme users ko dard ho aur turant milkar kaam karna pade.
- **Severity**: **SEV1** = sab band ya data ja raha. **SEV2** = bada hissa toota. **SEV3** = chhota, office time mein.
- Roles: **Incident Commander** (IC) = faisle aur kaam baantna, khud haath nahi lagata. **Ops** = sirf yahi system ko chhoota hai. **Communication** = bahar batata hai. **Scribe** = samay ke saath likhta hai.
- **Mitigate** = dard roko. **Resolve** = jad theek karo. Pehle mitigate.
- **Blameless postmortem** = kya hua, system ne kyun hone diya, kya badlenge. Insaan ka naam nahi, bhoomika.
- **MTTD** = pata chalne mein der. **MTTR** = theek hone mein der.
- **Chaos testing** = jaan-boojh kar chhoti gadbad, taiyaar hokar, taaki asli din naya na lage.

```text
pata chala -> SEV tay, IC tay -> dard roko (rollback) -> pakka theek hua?
   -> grahak ko batao -> postmortem (2-3 din mein) -> kaam poore karo
```

### Code
**Rollback pehle kyun?** Ek hi gadbad, do team. Ek ne wajah dhoondi, ek ne wapas kiya:

```python
def kahani(naam, kadam, fail_dar=0.3, req=1000):
    abhi, jala = 0, 0
    for kaam, minute, theek in kadam:
        abhi += minute
        jala += minute * req * fail_dar
        print(f"  {abhi:>3}m {kaam}")
        if theek:
            break
    print(f"  = {naam}: {jala:,.0f} request fail")

kahani("wajah pehle", [("alarm", 5, False), ("logs padhe", 20, False),
    ("wajah mili: naya index gayab", 15, False),
    ("fix likha, review", 15, False), ("deploy", 10, True)])
kahani("rollback pehle", [("alarm", 5, False),
    ("deploy 14:02 par hua tha, wapas", 6, True)])
```

Scribe ki lines se **timeline** aur number khud nikaalo:

```python file=samay.py
import re
from datetime import datetime

NISHAAN = {"shuru": "pehla fail", "pata": "alarm", "ruka": "dard ruka",
           "theek": "poora theek"}

def padho(text):
    for line in text.strip().splitlines():
        hhmm, tag, baat = re.match(r"(\d\d:\d\d) (?:\[(\w+)\] )?(.*)",
                                   line).groups()
        yield datetime.strptime(hhmm, "%H:%M"), tag, baat

def number(text):
    t = {tag: kab for kab, tag, _ in padho(text) if tag}
    if chhoota := set(NISHAAN) - set(t):
        raise ValueError(f"timeline mein nahi: {sorted(chhoota)}")
    m = lambda a, b: int((t[b] - t[a]).total_seconds() // 60)
    return {"pata chalne mein": m("shuru", "pata"),
            "dard rokne mein": m("pata", "ruka"),
            "user ko dard kul": m("shuru", "ruka")}
```

```python
from samay import number

scribe = """
14:02 order v2.3 deploy hua
14:04 [shuru] /pay par 500 aane lage
14:19 [pata] BudgetTezJalRaha page baja
14:21 IC: Riya, Ops: Aman, Comms: Dadi. SEV2
14:26 Ops: rollout undo chalaya
14:28 [ruka] error rate wapas 0.02%
14:50 v2.3 mein connection band nahi ho rahe the, mila
17:30 [theek] fix ke saath v2.4, test juda
"""
for k, v in number(scribe).items():
    print(f"{k}: {v} minute")
```

**Chaos testing.** Payment service dheemi ho jaye to poori dukaan ruk jati hai? Pehle anumaan likho, phir tod kar dekho:

```python file=tod_phod.py
"""Kisi bhi function ko kabhi dheema, kabhi toota bana do."""
import asyncio, random

class Chaos:
    def __init__(self, der=0.0, fail=0.0, seed=1):
        self.der, self.fail = der, fail
        self.rng = random.Random(seed)

    async def __call__(self, kaam, *a):
        await asyncio.sleep(self.der)
        if self.rng.random() < self.fail:
            raise ConnectionError("chaos")
        return await kaam(*a)
```

```python file=dukaan.py
import asyncio

async def suggestions(uid):          # asli: doosri service
    return ["chutney", "papad"]

async def kachcha_page(uid, bulao):
    return {"tokri": ["dosa"], "aur_lo": await bulao(suggestions, uid)}

async def pakka_page(uid, bulao):
    try:
        async with asyncio.timeout(0.1):
            aur = await bulao(suggestions, uid)
    except (TimeoutError, ConnectionError):
        aur = []                     # zaroori nahi tha, chhod do
    return {"tokri": ["dosa"], "aur_lo": aur}
```

```python pytest
import asyncio
import pytest
from dukaan import kachcha_page, pakka_page
from tod_phod import Chaos

def chalao(page, chaos, had=0.3):
    async def main():
        async with asyncio.timeout(had):
            return await page(7, chaos)
    return asyncio.run(main())

@pytest.mark.parametrize("chaos", [Chaos(der=2), Chaos(fail=1)])
def test_kachcha_page_gir_jata_hai(chaos):
    with pytest.raises((TimeoutError, ConnectionError)):
        chalao(kachcha_page, chaos)

@pytest.mark.parametrize("chaos", [Chaos(der=2), Chaos(fail=1)])
def test_pakka_page_tokri_dikhata_hai(chaos):
    page = chalao(pakka_page, chaos)
    assert page == {"tokri": ["dosa"], "aur_lo": []}

def test_sab_theek_ho_to_poora_page():
    assert chalao(pakka_page, Chaos())["aur_lo"] == ["chutney", "papad"]
```

**Postmortem ka namoona:**

```text
# Order fail, SEV2, 24 minute
Ek line   : v2.3 deploy ke baad 30% payment fail hue.
Asar      : 7,200 request fail, 310 grahak. Kisi ka paisa nahi kata.
Timeline  : (scribe ki lines)
Kyun hua  : naye code ne connection wapas nahi kiya, pool bhar gaya.
System ne kyun hone diya:
  - test mein pool size 50 tha, prod mein 5
  - canary nahi tha, 100% ek saath gaya
  - alarm 15 minute baad baja
Kya achha hua : rollback 2 minute mein, runbook sahi tha.
Kaam          : (maalik, tareekh, ticket)
  1. CI mein pool size prod jaisa          Aman   3 Jan
  2. order par 10% canary                  Riya   10 Jan
  3. burn rate alarm                       Riya   5 Jan
```

### Line by line
- `wajah pehle` mein 65 minute dard, `rollback pehle` mein 11. Wajah dono ko hi dhoondni padi, bas ek ne tab dhoondi jab users theek the.
- Timeline ne bataya: rokne mein 9 minute, par **pata chalne mein 15**. Yani sudhaar ki sabse badi jagah alarm hai, rollback nahi. Bina number ke sab "deploy process" par bahas karte.
- `kachcha_page` ek gair-zaroori suggestion ki wajah se poora gira. `pakka_page` ne tokri dikhayi. Isko **graceful degradation** kehte hain.
- "Aman ne galti ki" kahin nahi likha. "Test mein pool alag tha" likha hai. Aman ko nikaal do to agla banda wahi galti karega, pool alag rahega to.

**Kab rollback NAHI?** Migration ne purana column hata diya ho, ya naya code naya data likh chuka ho jo purana na padh paye. Isliye expand-contract (FastAPI book Chapter 18). Tab ilaaj: feature flag band, ya jaldi ka aage wala fix.

**Bahar kya batao:** 15 minute mein pehla message, phir har 30 minute, chahe "abhi kuch naya nahi". Teen baat: kya dikh raha hoga, hum kya kar rahe, agla message kab. Wajah ka andaaza mat likho.

**Chaos ke niyam:** pehle staging. Ek chhota dhamaka (1 pod, 1% traffic). Rokne ka button haath mein. Anumaan pehle likho. Din mein karo jab sab jaage hon (**game day**).

### Galti mat karna
- 6 log ek saath production mein command chala rahe. Sirf Ops chhooye, baaki IC se bolein.
- IC khud debug karne baith jaye. Tab poori tasveer kisi ke paas nahi.
- "Theek ho gaya" bolna bina number dekhe. Error rate 10 minute neeche rahe tab.
- Postmortem mein "aur dhyan rakhenge". Woh kaam nahi hai. Ticket, maalik, tareekh.
- Restart karke sab theek, par restart se pehle log aur memory dump na lena. Saboot chala gaya.

### Yaad rakho
Pehle dard roko, phir wajah. System se poochho kyun, insaan se nahi.

### Practice
Q36.1 SEV chuno: (a) logo toota dikh raha hai, (b) checkout 40% fail, (c) galat user ka data dikh raha hai, (d) staging band, (e) raat ka report 2 ghante late.
Q36.2 Site band hai. Slack par pehla andar ka message aur pehla grahak wala message likho.
Q36.3 `samay.py` se nikle number mein "alarm se IC banne tak" bhi jodo (`[ic]` nishaan).
Q36.4 "Aman ne galat command chala kar table mita di." Isko blameless tareeke se likho aur teen sudhaar do.
Q36.5 Apni app ke liye ek chaos experiment likho: anumaan, kya todoge, kitna bada, kab rokoge.

## 37. DevSecOps: mohalle ki suraksha

### Kahani
Ek colony ne gate par mehnga guard rakha aur so gayi. Chor deewar se nahi aaya, doodh wale ki copy ki hui chaabi se aaya. Doosri colony mein guard sasta tha, par har ghar mein apna taala tha, doodh wale ki chaabi sirf doodh ke dabbe ki thi, har mahine taale jaanche jaate the, aur kaagaz ki ek copy maasi ke ghar bhi thi. Chor wahan bhi aaya, par kuch le na saka.

### Matlab kya hai
- **DevSecOps** = suraksha aakhir ki jaanch nahi, har kadam mein. **Shift left** = jitna pehle pakdo utna sasta: editor, phir PR, phir deploy.

| Jaanch | Kya dekhe | Kab | Tools |
|---|---|---|---|
| **SAST** | tumhara code, bina chalaye | har PR | CodeQL, Semgrep, Ruff `S` |
| **SCA** | doosron ki libraries ki jaani hui kamiyan (**CVE**) | har PR + roz | Dependabot, `pip-audit`, `npm audit`, Trivy |
| **Secret scan** | chaabi git mein | push par | GitHub push protection, Gitleaks |
| **DAST** | chalti app par bahar se hamla | staging | OWASP ZAP |
| **IaC scan** | Terraform, k8s files | har PR | Trivy, Checkov |

- **Least privilege** = jitna kaam utni hi chaabi. **Blast radius** = chaabi chori hui to kitna nuksaan.
- **Patching** = update lagana. **3-2-1 backup** = 3 copy, 2 alag tarah ki jagah, 1 bahar.
- **Restore drill** = backup ko sach mein khol kar dekhna. **RPO** = kitna data jaana chalega. **RTO** = kitni der mein wapas.
- **Zero trust** = "andar ka network hai to bharosa" band. Har request apni pehchaan dikhaye, chahe andar se aaye.

**OWASP Top 10** (2025 wali list), web app ki sabse badi khatarnak cheezein:

| | Naam | Seedhi bhasha |
|---|---|---|
| A01 | Broken Access Control | doosre ka order khul gaya |
| A02 | Security Misconfiguration | debug chalu, default password |
| A03 | Software Supply Chain Failures | library ya pipeline se zeher |
| A04 | Cryptographic Failures | bina taale ka data, kamzor hash |
| A05 | Injection | user ki likhi baat command ban gayi |
| A06 | Insecure Design | soch hi galat, OTP ki had nahi |
| A07 | Authentication Failures | login kamzor |
| A08 | Software or Data Integrity Failures | bina mohar ka update maan liya |
| A09 | Security Logging and Alerting Failures | chori hui, pata mahino baad |
| A10 | Mishandling of Exceptional Conditions | error par darwaza khula reh gaya |

### Code
**SAST**, sach mein. Ruff ke `S` niyam (Bandit wale):

```python file=k.py
import subprocess, requests

DB_PASSWORD = "asli-password-123"

def rate_lao(url):
    return requests.get(url, verify=False).json()

def dhoondo(db, naam):
    return db.execute(f"SELECT * FROM users WHERE naam = '{naam}'")

def ping(host):
    return subprocess.run("ping -c1 " + host, shell=True)
```

```vsh fail
ruff check --isolated --select S --output-format concise k.py
```

Theek kiya hua:

```python file=pakka.py
import os
import re
import requests

DB_PASSWORD = os.environ.get("DB_PASSWORD")

def dhoondo(db, naam):
    return db.execute("SELECT * FROM users WHERE naam = %s", (naam,))

def rate_lao(host):
    if not re.fullmatch(r"(api|rates)\.dukaan\.example", host):
        raise ValueError("anjaan host")
    return requests.get(f"https://{host}/rate", timeout=3).json()
```

```vsh
ruff check --isolated --select S pakka.py
```

**DAST ka chhota roop**: chalti app par bahar se poochho. Access control ki jaanch (A01) koi scanner khud nahi samajhta, kyunki use pata nahi order kiska hai. Woh test tumhe likhna hai:

```python app
from fastapi import FastAPI, Header, HTTPException, Response

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
orders = {1: ("riya", "dosa"), 2: ("aman", "chai")}

@app.middleware("http")
async def header_lagao(request, call_next):
    r = await call_next(request)
    r.headers["X-Content-Type-Options"] = "nosniff"
    r.headers["Content-Security-Policy"] = "default-src 'self'"
    r.headers["Strict-Transport-Security"] = "max-age=31536000"
    return r

@app.get("/orders/{oid}")
def order(oid: int, x_user: str = Header()):      # asli: token se
    o = orders.get(oid)
    if o is None or o[0] != x_user:
        raise HTTPException(404, "nahi mila")
    return {"cheez": o[1]}

@app.get("/galat/orders/{oid}")
def galat(oid: int):
    return {"cheez": orders[oid][1]}              # kiska hai? poochha nahi
```

```python file=bahar_se.py
from fastapi.testclient import TestClient
from main import app

c = TestClient(app, raise_server_exceptions=False)
CHAHIYE = ["x-content-type-options", "content-security-policy",
           "strict-transport-security"]

def jaanch(raasta):
    r = c.get(raasta.format(1), headers={"x-user": "aman"})
    yield "doosre ka order band", r.status_code in (403, 404)
    yield "headers", all(h in r.headers for h in CHAHIYE)
    r = c.get(raasta.format(99), headers={"x-user": "aman"})
    yield "anjaan id par 5xx nahi", r.status_code < 500
    yield "docs band", c.get("/docs").status_code == 404

for raasta in ("/orders/{}", "/galat/orders/{}"):
    print(raasta)
    for naam, ok in jaanch(raasta):
        print("   ", "OK  " if ok else "FAIL", naam)
```

```vsh
python bahar_se.py
```

**Least privilege**, PostgreSQL mein. App ka user table mita hi na sake:

```python
import os
import psycopg
from psycopg import errors

url = os.environ["DATABASE_URL"]
with psycopg.connect(url, autocommit=True) as db:
    db.execute("""
    CREATE TABLE orders (id int PRIMARY KEY, rs int);
    CREATE TABLE audit (kya text);
    DROP ROLE IF EXISTS dukaan_app;
    CREATE ROLE dukaan_app;
    GRANT SELECT, INSERT, UPDATE ON orders TO dukaan_app;
    GRANT INSERT ON audit TO dukaan_app""")
    db.execute("SET ROLE dukaan_app")
    for q in ("INSERT INTO orders VALUES (1, 80)",
              "INSERT INTO audit VALUES ('order 1')",
              "DELETE FROM audit", "DROP TABLE orders"):
        try:
            db.execute(q)
            print("chala:", q)
        except errors.InsufficientPrivilege as e:
            print("mana :", q, "|", e.diag.message_primary)
    db.execute("RESET ROLE; DROP OWNED BY dukaan_app; DROP ROLE dukaan_app")
```

**Backup aur restore drill.** Backup ka roz ka sawaal "bana?" nahi, "khula?" hai:

```python file=bachao.py
import gzip, hashlib, json, pathlib
import psycopg

def backup(db, tables, folder):
    folder = pathlib.Path(folder)
    folder.mkdir(exist_ok=True)
    parchi = {}
    for t in tables:
        with db.cursor() as c, c.copy(f"COPY {t} TO STDOUT") as cp:
            data = b"".join(cp)
        f = folder / f"{t}.gz"
        f.write_bytes(gzip.compress(data))
        n = db.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
        parchi[t] = {"rows": n,
                     "sha": hashlib.sha256(f.read_bytes()).hexdigest()}
    (folder / "parchi.json").write_text(json.dumps(parchi))

def drill(db, folder):
    """Alag schema mein sach mein kholo aur gino."""
    folder = pathlib.Path(folder)
    parchi = json.loads((folder / "parchi.json").read_text())
    db.execute("DROP SCHEMA IF EXISTS drill CASCADE; CREATE SCHEMA drill")
    for t, p in parchi.items():
        raw = (folder / f"{t}.gz").read_bytes()
        if hashlib.sha256(raw).hexdigest() != p["sha"]:
            return f"FAIL {t}: file badli hui hai"
        db.execute(f"CREATE TABLE drill.{t} (LIKE {t} INCLUDING ALL)")
        with db.cursor() as c, c.copy(f"COPY drill.{t} FROM STDIN") as cp:
            cp.write(gzip.decompress(raw))
        n = db.execute(f"SELECT count(*) FROM drill.{t}").fetchone()[0]
        if n != p["rows"]:
            return f"FAIL {t}: {n} rows, chahiye {p['rows']}"
    return f"OK, {sum(p['rows'] for p in parchi.values())} rows wapas"
```

```python
import os, pathlib
import psycopg
from bachao import backup, drill

with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as db:
    db.execute("""CREATE TABLE khaata (naam text PRIMARY KEY, rs int);
    INSERT INTO khaata SELECT 'u' || i, i FROM generate_series(1, 500) i""")
    backup(db, ["khaata"], "raat")
    print("drill:", drill(db, "raat"))
    db.execute("DROP TABLE khaata CASCADE")            # tabahi
    print("asli table gayi, drill wali mein:",
          db.execute("SELECT sum(rs) FROM drill.khaata").fetchone()[0])
f = pathlib.Path("raat/khaata.gz")
f.write_bytes(f.read_bytes()[:-20])                    # disk kharab
with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as db:
    print("kharab file:", drill(db, "raat"))
```

Yeh seekhne ke liye hai. Asli mein `pg_dump` ya managed database ka PITR (Databases book Chapter 40).

SCA aur image scan ke liye internet se kamiyon ki list chahiye. **Yahan nahi chalaye:**

```sh norun
pip-audit -r requirements.txt
npm audit --omit=dev
trivy image registry.example/menu@sha256:...
trivy config ./k8s ./infra
gitleaks git .
```

### Line by line
- Ruff ne kaam ki galtiyan pakdi: rakha hua password, SQL jod kar banana, `shell=True`, `verify=False`, aur bina timeout. Kuch chetavni kabhi galat bhi hoti hai. Tab `# noqa: S603` ke saath **wajah** likho, poora niyam band mat karo.
- `/galat/orders/1` Aman ko Riya ka order de deta hai. SAST ne yeh nahi pakda, code dekhne mein bilkul theek hai. Isliye har "id se lao" wale raaste par **doosre user** wala test.
- `404` diya, `403` nahi: taaki pata bhi na chale ki order 1 hai.
- Database: app ka user `audit` mein likh sakta hai, mita nahi sakta. SQL injection ho bhi gaya to `DROP TABLE` nahi chalega. Migration ka user alag.
- Backup: table gir gayi, drill wali copy bachi. Aur aadhi kati file drill ne pakdi, chupchaap nahi chhodi.

**3-2-1 aaj:** production ke khaate mein ek snapshot kaafi nahi. Hamlawar ya galat script use bhi mita sakta hai. Ek copy **alag account** mein, jahan se production ki chaabi mita na sake (S3 mein versioning + Object Lock, AWS book Chapter 9).

**Patch ka niyam** pehle se likho: critical aur internet par khula: 48 ghante. High: 1 hafta. Baaki: mahine ka chakkar. Aur dekho kamzor function hum use karte bhi hain ya nahi.

**Zero trust chhoti company mein:** SSO + 2FA har jagah, service ke beech token ya mTLS, database sirf app se, laptop par disk encryption, chhutti gaye bande ki chaabi usi din band.

### Galti mat karna
- Scanner laga kar 900 chetavni dekh kar band kar dena. Pehle sirf naye code par critical rokna, purana dheere.
- Leak hui chaabi ko commit se hatana aur khush ho jaana. **Pehle chaabi badlo** (Chapter 8).
- Ek hi admin chaabi sab service mein. Ek chori, sab gaya.
- Backup usi server par. Server gaya, dono gaye.
- "Hamare andar ka network surakshit hai." Hamla aksar andar ke kisi laptop se hi failta hai.

### Yaad rakho
Jaanch pehle, chaabi chhoti, backup khol kar dekha hua.

### Practice
Q37.1 OWASP ka number batao: (a) `/admin` bina login khula, (b) `f"... {naam}"` SQL, (c) purani library ka CVE, (d) MD5 password, (e) error par `except: return True` wala login.
Q37.2 `/users/{id}` ke liye "doosre user" wale test `pytest` mein likho: 200 khud ka, 404 doosre ka, 422 galat id.
Q37.3 Nayi `report` service ko sirf `orders` padhna hai. Role ka SQL likho aur saabit karo ki likhna mana hai.
Q37.4 Tumhare paas roz raat 2 baje backup hai, usi account ke S3 mein. RPO kitna hua? 3-2-1 mein kya kam hai?
Q37.5 Dev ka laptop chori hua. Pehle ek ghante mein kya-kya karoge, kram se?

## 38. Load test aur capacity: shaadi se pehle ki roti

### Kahani
Shaadi se ek din pehle halwai 500 roti ki rihearsal karta hai. Pata chala tava 2 hain, har roti 30 second. Yaani minute mein 4 roti. Belne wale 6 rakh lo, roti phir bhi 4 hi niklegi, bas bela hua aata sookhta rahega. Tava hi **bottleneck** hai. Yeh rihearsal wale din pata chalna chahiye, baraat ke saamne nahi.

### Matlab kya hai
- **Load test** = roz jitna, ya sabse bade din jitna bojh. **Stress** = badhate jao, kahan tootta hai. **Spike** = achanak. **Soak** = ghanton chalao, memory leak dhoondo.
- **Throughput** = har second kitna kaam poora. **Latency** = ek kaam mein kitni der.
- **Bottleneck** = sabse patli jagah. Baaki kuch bhi badhao, faayda nahi.
- **Little's law**: andar kitne log = har second kitne aate hain x har ek kitni der rukta hai. `L = λ x W`.
- **Closed model** = 50 nakli user, har ek jawab milne par hi agli request bhejta hai. **Open model** = har second 100 aayenge, chahe server jawab de ya na de. Asli internet open hai.
- **Headroom** = bacha kar rakhi taakat.

### Code
Pehle ek **nakli server**: 10 connection ka pool, har request 50 ms. Ghadi nakli hai, isliye number har baar wahi. Poisson matlab log apni marzi se aate hain, barabar doori par nahi:

```python file=nakli_server.py
import heapq, math, random

def hamla(rps, pool=10, kaam=0.05, second=30, seed=1):
    """Open model: log aate rahenge, server chahe atka ho."""
    rng = random.Random(seed)
    khaali = [0.0] * pool                 # har connection kab khaali
    heapq.heapify(khaali)
    t, der = 0.0, []
    while t < second:
        t += rng.expovariate(rps)
        shuru = max(t, heapq.heappop(khaali))
        ant = shuru + kaam * rng.uniform(0.6, 1.4)
        heapq.heappush(khaali, ant)
        der.append(ant - t)
    der.sort()
    p = lambda q: der[math.ceil(q * len(der)) - 1] * 1000
    return p(0.5), p(0.95), p(0.99), sum(der) / len(der)
```

```python
from nakli_server import hamla

print("had = 10 connection / 0.05 s = 200 per second")
print(f"{'rps':>5} {'bhara':>6} {'p50':>7} {'p95':>7} {'p99':>7}  andar")
for rps in (50, 100, 150, 180, 195, 220):
    p50, p95, p99, avg = hamla(rps)
    print(f"{rps:>5} {rps / 200:>6.0%} {p50:>5.0f}ms {p95:>5.0f}ms"
          f" {p99:>5.0f}ms  {rps * avg:.0f}")
```

**Closed test ka dhokha.** Server 2 second atka. Dono tareeke alag kahani bolte hain:

```python
import math

def p99(d):
    return sorted(d)[math.ceil(0.99 * len(d)) - 1]

ATKA = (10.0, 12.0)                       # is beech server jam
def server(t):
    return (ATKA[1] - t if ATKA[0] <= t < ATKA[1] else 0) + 0.01

closed, t = [], 0.0                       # ek user, jawab ka intezaar
while t < 60:
    d = server(t)
    closed.append(d)
    t += max(d, 0.01)
opened = [server(i / 100) for i in range(6000)]     # 100 har second

print(f"closed: {len(closed)} request, p99 {p99(closed) * 1000:.0f} ms")
print(f"open  : {len(opened)} request, p99 {p99(opened) * 1000:.0f} ms")
```

Ab **sach ka chhota load test**, asli server par. Number har computer par alag aate hain, isliye hum sirf baat jaanchte hain:

```python file=asli_app.py
import asyncio
from fastapi import FastAPI

app = FastAPI()
pool = asyncio.Semaphore(5)               # database ke 5 connection

@app.get("/order")
async def order():
    async with pool:
        await asyncio.sleep(0.02)         # query
    return {"ok": True}
```

```python file=load.py
import asyncio, math, time
import httpx

async def open_test(url, rps, second):
    """Har request apne samay par, pichhli ka intezaar kiye bina."""
    der, fail = [], 0
    async with httpx.AsyncClient(
            timeout=5, limits=httpx.Limits(max_connections=500)) as c:
        t0 = time.perf_counter()
        async def ek(i):
            nonlocal fail
            kab = t0 + i / rps
            await asyncio.sleep(max(0, kab - time.perf_counter()))
            try:
                r = await c.get(url)
                fail += r.status_code >= 500
            except httpx.HTTPError:
                fail += 1
            der.append(time.perf_counter() - kab)   # tay samay se naapo
        await asyncio.gather(*(ek(i) for i in range(int(rps * second))))
    der.sort()
    return {"p95": der[math.ceil(.95 * len(der)) - 1], "fail": fail,
            "n": len(der)}
```

```python
import socket, subprocess, sys, time
import asyncio, httpx
from load import open_test

with socket.socket() as s:
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
p = subprocess.Popen([sys.executable, "-m", "uvicorn", "asli_app:app",
                      "--port", str(port), "--log-level", "critical"])
url = f"http://127.0.0.1:{port}/order"
try:
    for _ in range(100):
        try:
            httpx.get(url)
            break
        except httpx.ConnectError:
            time.sleep(0.05)
    halka = asyncio.run(open_test(url, rps=40, second=2))
    bhaari = asyncio.run(open_test(url, rps=450, second=2))
finally:
    p.terminate()
    p.wait()
print("bheji:", halka["n"], bhaari["n"], "| fail:",
      halka["fail"], bhaari["fail"])
print("halke bojh par p95 250 ms ke andar:", halka["p95"] < 0.25)
print("bhaari par p95 kam se kam 3 guna:",
      bhaari["p95"] > 3 * halka["p95"])
```

Asli tools. **k6** (JavaScript mein likho) aur **Locust** (Python mein). Dono **yahan nahi chalaye:**

```js norun
import http from "k6/http";
import { check } from "k6";

export const options = {
  scenarios: {
    mela: {
      executor: "ramping-arrival-rate",   // open model
      startRate: 10, timeUnit: "1s", preAllocatedVUs: 200,
      stages: [
        { target: 100, duration: "2m" },
        { target: 100, duration: "10m" },
        { target: 0, duration: "1m" },
      ],
    },
  },
  thresholds: {                            // toote to CI fail
    http_req_failed: ["rate<0.01"],
    http_req_duration: ["p(95)<300"],
  },
};

export default function () {
  const r = http.get("https://staging.dukaan.example/order");
  check(r, { "200 mila": (r) => r.status === 200 });
}
```

```python norun
from locust import HttpUser, between, task

class Grahak(HttpUser):
    wait_time = between(1, 3)            # closed model: user ruk kar

    @task(5)
    def menu(self):
        self.client.get("/menu")

    @task(1)
    def order(self):
        self.client.post("/order", json={"dish": "dosa"})
# locust --headless --users 100 --spawn-rate 10 -H https://staging...
```

**Capacity aur kharcha.** Daam nakli hain:

```python
import math

def plan(users, din_ki_req, peak_guna, ek_pod_rps, bhara=0.6,
         pod_rs=900):
    avg = users * din_ki_req / 86400
    peak = avg * peak_guna
    pods = math.ceil(peak / (ek_pod_rps * bhara)) + 1     # +1: ek gire
    return avg, peak, pods, pods * pod_rs

for users in (50_000, 500_000):
    avg, peak, pods, rs = plan(users, 40, 5, 80)
    print(f"{users:>7} users: avg {avg:.0f}/s, peak {peak:.0f}/s,"
          f" {pods} pods, Rs {rs:,}/mahina, {rs / users * 1000:.0f}"
          " Rs per 1000 users")

print("andar kitne log (Little):", 116 * 0.25)
print("db connection chahiye:", math.ceil(116 * 3 * 0.004), "kam se kam")
```

### Line by line
- 50% bhare server par p95 lagbhag kaam ke barabar. 90% ke baad achanak pahad. 220 par (had 200 se upar) line khatam hi nahi hoti, sirf badhti hai. **Isliye 60-70% par rukna**, 100% par nahi.
- `andar` = Little's law. 50 per second aur 50 ms to andar 2-3 log. Jab achanak andar sainkdon dikhein to der badh rahi hai, log nahi.
- Closed test ne 2 second ki rukawat **chhupa di**: jab server atka tha, woh ek user bhi ruk gaya aur nayi request bheji hi nahi. p99 sundar. Open test mein us beech 200 log aaye aur sab ne bhugta. Isko **coordinated omission** kehte hain. Tool mein "arrival rate" wala mode chuno.
- `load.py` samay **tay waqt** se naapta hai, bhejne ke waqt se nahi. Wajah wahi.
- Asli test mein app ki had `5 / 0.02 = 250` thi, humne 450 bheje: p95 kai guna. Ek bhi fail nahi hua par users ke liye lagbhag band.
- Capacity: `+1` pod isliye ki ek mar jaye to bhi baaki jhelein.

**Bottleneck kaise dhoondein?** Load badhao aur USE dekho (Chapter 33): cpu, memory, disk, network, **aur pool**. Jo sabse pehle 100% par aaye ya jiske aage line lage, woh. Use theek karo, phir se test. Naya bottleneck milega. Aam kram: dheemi query, connection pool, ek bada lock, bahar ki API, phir cpu.

**Kharcha:** sabse sasta server woh hai jo chahiye hi nahi. Index lagao, cache lagao, phir pod badhao. Raat ko staging band. Request (`100m`) asli use se dekh kar kam karo.

### Galti mat karna
- Production par bina bataye load test. Aur doosron ki site par **kabhi nahi**, woh hamla hai.
- Load bhejne wala laptop khud bottleneck. Uska cpu bhi dekho.
- Khaali database par test. 100 rows par sab tez hai. Prod jitna data.
- Ek hi product baar-baar maangna: sab cache se aaya, database ko chhua hi nahi.
- Payment gateway ko load test mein asli call. Uska nakli roop lagao.

### Yaad rakho
Had se pehle hi der badhti hai, 60-70% par ruko. Test open model se, naap percentile se.

### Practice
Q38.1 Har second 30 order, har order 400 ms. Andar kitne log? Pool 10 ka hai to kya hoga?
Q38.2 `hamla` se `pool=20` par wahi table banao. 195 rps par p99 kitna sudhra? Phir pool 10 rakh kar `kaam` aadha karo.
Q38.3 Load, stress, spike ya soak: (a) IPL final ka notification, (b) "7 din baad memory bhar jaati hai", (c) Diwali ki taiyaari, (d) "kahan tootega?"
Q38.4 `had_dhoondo(slo_ms)` likho jo `hamla` se sabse bada rps nikaale jisme p95 SLO ke andar rahe.
Q38.5 Test mein cpu 30%, p95 4 second. Pehli teen jagah kahan dekhoge?

## Revision Test 7

R7.1 Metric, log, trace: ek hi gadbad (payment dheema) mein teeno se kya pata chalega?
R7.2 p95 kya hai? Do server ke p95 ka average kyun galat hai?
R7.3 Counter par `rate` kyun, aur `sum` pehle ya `rate` pehle?
R7.4 SLO 99.9%. Abhi 1% request fail. Burn rate? Budget kitne ghante mein khatam?
R7.5 Achhe page wale alarm ki chaar shartein.
R7.6 Incident mein IC kya karta hai, kya nahi karta?
R7.7 SAST kaunsi galti kabhi nahi pakdega? Tum kaise pakdoge?
R7.8 Har second 200 request, har ek 150 ms. Pool kam se kam kitna, aur asal mein kitna rakhoge?

## Project 7: Nazar Rakhne Wala

**Goal:** Ek order app par poori nazar lagao: metrics, structured log, SLO alarm, aur ek nakli incident jisme alarm baje, rollback ho aur postmortem ke number khud nikal aayein.

**Kaise dikhega:**

```text
minute 20: v2 deploy
minute 23: PAGE jalan 11x
minute 23: rollback v1
minute 25: alarm chup
postmortem: pata chala 3m, ruka 0m baad
v2 ke fail: 219
```

**Niyam:**

- Metrics asli `prometheus_client` se, aur alarm **unhi number** ko padh kar chale, alag ginti rakh kar nahi.
- Label mein sirf route, status, version. Koi id nahi.
- Alarm: do khidki (10 minute aur 2 minute), jalan 10 se zyada. SLO 99%.
- Page bajne par apne aap rollback, par **sirf** jab deploy pichhle 30 minute mein hua ho.
- Postmortem ke number timeline se niklein, haath se nahi.
- Ghadi nakli (minute badhao), taaki test 1 second mein ho.

**Steps:**

1. `App` class: `order(rid)`, version ke hisaab se fail ki dar, seed fixed.
2. Counter aur structured log.
3. `Nazar`: har minute registry padho, do khidki ki jalan.
4. `Operator`: page par rollback ka faisla.
5. Kahani chalao: 20 minute shaanti, kharab deploy, alarm, rollback.
6. Timeline se number.
7. Test: bina deploy ke gadbad ho to rollback **na** ho.

**Extra challenge:** Rollback ke baad bhi jalan na ghate to "insaan ko jagao" bole. Aur canary jodo: v2 pehle 10% traffic par, alarm sirf uske version ke label par. Kitni kam request fail hui?
