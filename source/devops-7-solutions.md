### Q33.1
```python
import math
n = sorted([50] * 18 + [400, 5000])
p = lambda q: n[math.ceil(q * len(n)) - 1]
print("p50", p(.5), "p95", p(.95), "average", sum(n) / len(n))
```
Boss ko: "Zyada tar log 50 ms mein nibte hain, par har 20 mein ek ko 400 ms ya zyada lagta hai, ek ko to 5 second lage." Average 315 kisi asli user ka anubhav nahi hai.
### Q33.2
(a) RED: order per second, fail %, p95. (b) USE: kitne connection lage hue %, kitne line mein, timeout ki ginti. (c) USE: kitni bhari / kitni busy, IO line, disk error. (d) RED: login per second, fail % (galat password alag gino), p95.
### Q33.3
```python
import json, logging, re, sys

EMAIL = re.compile(r"\b(\w)[\w.+-]*(@[\w-]+\.[\w.]+)")

class JsonLine(logging.Formatter):
    def format(self, r):
        line = json.dumps({"level": r.levelname, "msg": r.getMessage(),
                           **getattr(r, "data", {})})
        return EMAIL.sub(r"\1***\2", line)

h = logging.StreamHandler(sys.stdout)
h.setFormatter(JsonLine())
log = logging.getLogger("x"); log.addHandler(h); log.setLevel("INFO")
log.info("mail bheja riya@example.com ko", extra={
    "data": {"cc": "aman.k@example.com"}})
```
Poori line banne ke baad chhupaya, isliye koi khaana chhoota nahi. Phir bhi sabse achha: email log karo hi mat, `user_id` likho.
### Q33.4
Un 660 ms ke liye koi span hi nahi hai. Ho sakta hai: connection pool ka intezaar, bada JSON banana, ek loop, ya aisi service jiska header/instrumentation nahi hai. Un hisson par haath se span lagao (`pool se connection liya`, `bill banaya`). Khaali jagah bhi trace mein jaankari hai.
### Q33.5
```python
import random

def rakho(traces, rng, dar=0.10):
    return [t for t in traces
            if t["error"] or t["ms"] > 1000 or rng.random() < dar]

rng = random.Random(4)
sab = [{"error": i % 50 == 0, "ms": 2000 if i % 40 == 1 else 80}
       for i in range(1000)]
r = rakho(sab, rng)
print("rakhe", len(r), "mein se error", sum(t["error"] for t in r),
      "dheemi", sum(t["ms"] > 1000 for t in r))
```
20 ke 20 error aur 25 ki 25 dheemi bachi. Dhyan: rakhe hue traces se error % mat nikaalna, woh jaan-boojh kar tedha sample hai. Percent metric se.
### Q34.1
Queue ki lambai: gauge. Kul ticket: counter. Query ka time: histogram. Khaali connection: gauge. Login fail: counter.
### Q34.2
```python
from prometheus_client import (CollectorRegistry, Counter, Histogram,
                               generate_latest)
r = CollectorRegistry()
n = Counter("orders_total", "Kul order", ["payment"], registry=r)
rs = Histogram("order_rupees", "Order kitne ka", registry=r,
               buckets=[100, 300, 1000])
for tareeka, daam in (("upi", 80), ("upi", 250), ("cash", 90),
                      ("upi", 1500)):
    n.labels(tareeka).inc()
    rs.observe(daam)
print("\n".join(l for l in generate_latest(r).decode().splitlines()
                if l[0] != "#" and "_created" not in l))
```
Baltiyan **jodti** jaati hain: `le="300"` mein 100 tak wale bhi hain. 1500 sirf `+Inf` mein.
### Q34.3
```text
1 - (
  sum(rate(http_request_duration_seconds_bucket{route="/pay",le="1.0"}[5m]))
  /
  sum(rate(http_request_duration_seconds_count{route="/pay"}[5m]))
)
```
Yeh tabhi chalega jab `1` ek balti ki seema ho. Isliye SLO ka number baltiyon mein zaroor rakho. `le` ka likha roop (`1` ya `1.0`) apne `/metrics` mein dekh lo.
### Q34.4
Balti 10 + `+Inf` + `_sum` + `_count` = 13. `40 x 5 x 8 x 13 x 12 = 249,600` series tak. Histogram se `status` hatao (woh counter mein hai), aur status ko `2xx/4xx/5xx` bana do. `method` route ke naam mein mila do. 12 pod wala guna to rahega: `40 x 13 x 12 = 6,240`.
### Q34.5
1. Naap server ke andar se hai: user ka network, CDN, ya load balancer par hi request gir rahi hai, server tak pahunchi nahi.
2. Average dikh raha hai, ya sab route mile hue. Ek `/pay` toota, `/menu` ki bheed ne chhupa diya.
3. 200 mil raha hai par andar galat: khaali list, purana data. Kaam ka naap lagao: `orders_total` achanak 0?
### Q35.1
```python
print(round(28 * 24 * 60 * 0.005, 1), "minute |",
      round(500_000 * 0.005), "request")
```
### Q35.2
CPU > 80%: kuch nahi (dashboard par rakho), user ko dard ho to SLO alarm bajega hi. Disk 4 ghante mein bharegi: page. Ek pod restart: kuch nahi, baar-baar ho to ticket. Checkout 5% fail: page. Certificate 10 din: ticket (2 din bache to page).
### Q35.3
```python
def baje(fail, kul, budget=0.001, had=14.4, kam_se_kam=20):
    if fail < kam_se_kam:
        return False
    return fail / kul / budget > had

print("10 mein 1 fail  :", baje(1, 10))
print("60000 mein 1200 :", baje(1200, 60_000))
```
Bahut hi kam traffic ho (raat mein 5 order) to asli users ka intezaar mat karo: har minute ek **nakli order** khud bhejo (synthetic check) aur us par alarm lagao.
### Q35.4
Theek: sahi password par 1 second ke andar login, aur galat password par saaf "galat hai" (401). Kharab: 5xx, timeout, 1 second se zyada, ya sahi password par mana. 401 ko kharab gina to koi bot galat password bhej kar tumhara budget jala dega. Par 401 achanak 10 guna ho to alag alarm: hamla ya hamari galti. Naapo load balancer se.
### Q35.5
```text
# disk-bhar-rahi
1. Kahan?       df -h ; phir du -xh /var | sort -h | tail
2. Kitna time?  graph mein raftaar dekho. 1 ghante se kam: page level
3. Turant jagah: purane log rotate/compress, purani images hatao.
   Database ke folder se kuch bhi haath se MAT mitao.
4. Phir bhi nahi: disk badi karo (cloud mein chalte-chalte hoti hai)
5. Jad: kaunsa log badla? Kal ka deploy? Ticket banao, maalik likho.
```
### Q36.1
(a) SEV3. (b) SEV1 ya SEV2, paisa ruk raha hai, company ke niyam se. (c) SEV1: data leak, turant raasta band karo, legal/security ko bulao. (d) Incident nahi, ticket (deploy atka ho to jaldi). (e) SEV3.
### Q36.2
```text
Andar : Incident khola: site band, sab users. SEV1. Main IC hoon.
        Aman = Ops, Riya = grahak message. 14:02 ka deploy wapas kar
        rahe hain. Baaki koi production ko na chhue. Agla update 14:25.

Bahar : Abhi hamari site nahi khul rahi. Humne wajah par kaam shuru
        kar diya hai. Kata hua paisa surakshit hai. Agli jaankari
        15 minute mein yahin.
```
"Kata hua paisa surakshit" tabhi likho jab pakka pata ho. Nahi pata to mat likho.
### Q36.3
```python
import re
from datetime import datetime

def number(text):
    t = {m[2]: datetime.strptime(m[1], "%H:%M") for m in
         re.finditer(r"(\d\d:\d\d) \[(\w+)\]", text)}
    m = lambda a, b: int((t[b] - t[a]).total_seconds() // 60)
    return {"pata": m("shuru", "pata"), "IC bana": m("pata", "ic"),
            "ruka": m("ic", "ruka")}

print(number("""14:04 [shuru] 500
14:19 [pata] page
14:21 [ic] Riya
14:28 [ruka] theek"""))
```
Raat 12 paar ho to yeh toot jata hai (23:58 se 00:05). Asli mein poori tareekh aur UTC rakho.
### Q36.4
"Ek command, jo dev ke liye thi, production ke database par chali aur `orders` table hat gayi. Terminal mein dono ek jaise dikhte the, aur roz ke kaam wale user ke paas `DROP` ki ijazat thi."

1. Roz ka user sirf padhe. Badlaav pipeline se, `DROP` alag role se, thodi der ke liye.
2. Production ka terminal laal, aur khatarnak command se pehle database ka naam type karwao.
3. Restore drill mahine mein ek baar, taaki wapas laana 4 ghante nahi, 20 minute ka ho.
### Q36.5
```text
Anumaan : Redis 5 minute band ho to menu dheema hoga par khulega,
          5xx 1% se kam rahenge.
Kya     : staging mein Redis tak ka network band
Kitna   : pehle staging. Phir prod mein 1 pod, mangalwar 11 baje.
Naap    : 5xx %, p95, database ke connection
Rukna   : 5xx 2% paar, ya database pool 80%. Button: flag wapas.
```
Aksar pehla nateeja yahi hota hai ki `timeout` likha hi nahi tha.
### Q37.1
(a) A01 (default setting se khula reh gaya ho to A02 bhi). (b) A05. (c) A03. (d) A04. (e) A10, aur asar A07 jaisa.
### Q37.2
```python app
from fastapi import FastAPI, Header, HTTPException

app = FastAPI()
users = {1: "riya", 2: "aman"}

@app.get("/users/{uid}")
def user(uid: int, x_user: str = Header()):
    if users.get(uid) != x_user:
        raise HTTPException(404, "nahi mila")
    return {"naam": users[uid]}
```
```python pytest
import pytest
from fastapi.testclient import TestClient
from main import app

c = TestClient(app)

@pytest.mark.parametrize("raasta, chahiye", [
    ("/users/1", 200),        # apna
    ("/users/2", 404),        # doosre ka
    ("/users/99", 404),       # hai hi nahi: jawab wahi
    ("/users/abc", 422),
])
def test_riya(raasta, chahiye):
    r = c.get(raasta, headers={"x-user": "riya"})
    assert r.status_code == chahiye
    assert "aman" not in r.text
```
### Q37.3
```python
import os
import psycopg

with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as db:
    db.execute("""CREATE TABLE orders (id int, rs int);
    INSERT INTO orders VALUES (1, 80);
    DROP ROLE IF EXISTS report_padho; CREATE ROLE report_padho;
    GRANT SELECT ON orders TO report_padho; SET ROLE report_padho""")
    print(db.execute("SELECT sum(rs) FROM orders").fetchone())
    try:
        db.execute("UPDATE orders SET rs = 0")
    except psycopg.errors.InsufficientPrivilege as e:
        print(e.diag.message_primary)
    db.execute("RESET ROLE; DROP OWNED BY report_padho; "
               "DROP ROLE report_padho")
```
Asli mein `LOGIN` aur password (ya cloud ka IAM login) bhi, aur ho sake to read replica par.
### Q37.4
RPO lagbhag 24 ghante: raat 1:59 par tabahi to poore din ka data gaya. PITR lagao to minton mein aa jayega. 3-2-1 mein kam: "1 bahar". Account chori hua ya band hua to dono gaye. Doosre account mein copy, aur uspar aisa taala ki mitayi na ja sake. Aur drill ka zikr hi nahi hai.
### Q37.5
1. SSO se us bande ke saare session band, password aur 2FA dobara.
2. Us laptop ki GitHub, cloud, SSH chaabiyan aur token radd.
3. Jo secret uske `.env` mein ho sakte hain, unhe badlo, prod wale pehle.
4. Device ko door se lock ya saaf karo. Disk encrypted thi?
5. Us khaate ke pichhle kuch ghanton ke log dekho: GitHub, cloud.
6. Timeline likhna shuru karo, security/legal ko batao.

Baad mein: aise secret laptop par the hi kyun?
### Q38.1
`30 x 0.4 = 12` log andar. Pool 10 ka hai, had `10 / 0.4 = 25` per second. Aa rahe hain 30, yaani line badhti jayegi, kabhi khatam nahi hogi. Ya to pool 20, ya behtar: order ko 400 se 200 ms karo.
### Q38.2
```python
import heapq, math, random

def p99(rps, pool=10, kaam=0.05, second=30):
    rng = random.Random(1)
    khaali, t, der = [0.0] * pool, 0.0, []
    while t < second:
        t += rng.expovariate(rps)
        ant = max(t, heapq.heappop(khaali)) + kaam * rng.uniform(0.6, 1.4)
        heapq.heappush(khaali, ant)
        der.append(ant - t)
    return sorted(der)[math.ceil(.99 * len(der)) - 1] * 1000

for naam, k in (("pool 10", {}), ("pool 20", {"pool": 20}),
                ("kaam aadha", {"kaam": 0.025})):
    print(f"{naam:<11} p99 {p99(195, **k):.0f} ms")
```
Dono ne had 400 kar di, par kaam aadha karna sabse achha: khud ka time bhi aadha, aur database par bojh bhi kam. Pool badhana kabhi-kabhi line ko bas database ke andar khiska deta hai.
### Q38.3
(a) spike, (b) soak, (c) load (pichhli Diwali ka 1.5 guna), (d) stress.
### Q38.4
```python
import heapq, math, random

def p95(rps, pool=10, kaam=0.05, second=20):
    rng = random.Random(1)
    khaali, t, der = [0.0] * pool, 0.0, []
    while t < second:
        t += rng.expovariate(rps)
        ant = max(t, heapq.heappop(khaali)) + kaam * rng.uniform(0.6, 1.4)
        heapq.heappush(khaali, ant)
        der.append(ant - t)
    return sorted(der)[math.ceil(.95 * len(der)) - 1] * 1000

def had_dhoondo(slo_ms, kam=1, zyada=400):
    while zyada - kam > 1:
        beech = (kam + zyada) // 2
        kam, zyada = (beech, zyada) if p95(beech) <= slo_ms \
            else (kam, beech)
    return kam

for slo in (80, 150):
    print(f"p95 {slo} ms chahiye: {had_dhoondo(slo)} rps tak")
```
Ganit ki had 200 thi. SLO ke saath asli had usse neeche hai. Yahi number capacity plan mein jaata hai, 200 nahi.
### Q38.5
CPU khaali hai, yaani kaam nahi, **intezaar** ho raha hai. (1) Connection pool: kitne line mein? (2) Database: dheemi query ya lock. (3) Bahar ki API ya Redis bina timeout ke. Trace kholo, sabse lamba span dekho.
### R7.1
Metric: `/pay` ka p95 300 ms se 4 second, 14:04 se. Trace: 3.8 second "bank ko phone" wale span mein. Log: us trace id par "bank timeout, 3 retry".
### R7.2
95% isse jaldi nibte. Average karne se yeh pata nahi rehta ki kis server par kitne log the aur unka bikhraav kya tha. Baltiyan jodo, phir percentile nikaalo.
### R7.3
Counter sirf badhta hai aur restart par 0 ho jata hai. `rate` raftaar deta hai aur reset sambhalta hai. Pehle `rate`, phir `sum`: jodne ke baad reset pakda nahi ja sakta.
### R7.4
`1% / 0.1% = 10x`. `720 / 10 = 72` ghante, yaani 3 din.
### R7.5
User ko dard ho, abhi kuch kar sakte ho, runbook ho, subah tak ruk na sakta ho.
### R7.6
Poori tasveer rakhta hai, kaam baantta hai, faisla leta hai, samay dekhta hai. Khud command nahi chalata, debug mein nahi ghusta.
### R7.7
"Doosre ka order khul gaya" (access control) aur galat business niyam. Har id wale raaste par doosre user se test, aur review mein yahi sawaal.
### R7.8
`200 x 0.15 = 30` kam se kam. 60-70% par chalana hai to lagbhag 45-50. Par pehle dekho database itne sambhal bhi paayega.
### P7
```python file=nazar.py
import json, random
from prometheus_client import CollectorRegistry, Counter

class App:
    DAR = {"v1": 0.005, "v2": 0.27}
    def __init__(self, seed=3):
        self.R = CollectorRegistry()
        self.kul = Counter("orders_total", "Order", ["status", "version"],
                           registry=self.R)
        self.version, self.rng, self.log = "v1", random.Random(seed), []

    def order(self, rid):
        ok = self.rng.random() >= self.DAR[self.version]
        self.kul.labels("200" if ok else "500", self.version).inc()
        if not ok:
            self.log.append(json.dumps({"level": "ERROR", "rid": rid,
                "msg": "payment fail", "version": self.version}))

class Nazar:
    """Scrape: registry padho. Do khidki ki jalan."""
    def __init__(self, app, slo=0.99, had=10):
        self.app, self.budget, self.had = app, 1 - slo, had
        self.padhai = [(0, 0)]                    # (kul, fail) har minute

    def scrape(self):
        kul = fail = 0
        for m in self.app.R.collect():
            for s in m.samples:
                if s.name == "orders_total":
                    kul += s.value
                    fail += s.value * (s.labels["status"] == "500")
        self.padhai.append((kul, fail))

    def jalan(self, minute):
        a, b = self.padhai[max(0, len(self.padhai) - 1 - minute)], \
            self.padhai[-1]
        kul = b[0] - a[0]
        return (b[1] - a[1]) / kul / self.budget if kul else 0.0

    def page(self):
        return self.jalan(10) > self.had and self.jalan(2) > self.had

class Operator:
    def __init__(self, app):
        self.app, self.deploy_kab, self.kiya = app, None, None

    def deploy(self, minute, version):
        self.app.version, self.deploy_kab = version, minute

    def page_aaya(self, minute):
        if self.kiya is not None:
            return None
        if self.deploy_kab is None or minute - self.deploy_kab > 30:
            return "insaan ko jagao: deploy nahi hua tha"
        self.app.version, self.kiya = "v1", minute
        return "rollback v1"
```
```python
from nazar import App, Nazar, Operator

app = App()
nazar, op = Nazar(app), Operator(app)
t, baj_raha = {}, False
for minute in range(1, 46):
    if minute == 20:
        op.deploy(minute, "v2")
        t["shuru"] = minute
        print("minute 20: v2 deploy")
    for i in range(200):
        app.order(f"r{minute}-{i}")
    nazar.scrape()
    page = nazar.page()
    if page and not baj_raha:
        print(f"minute {minute}: PAGE jalan {nazar.jalan(10):.0f}x")
        t.setdefault("pata", minute)
    if page and (k := op.page_aaya(minute)):
        print(f"minute {minute}: {k}")
        t["ruka"] = minute
    if baj_raha and not page:
        print(f"minute {minute}: alarm chup")
    baj_raha = page

print(f"postmortem: pata chala {t['pata'] - t['shuru']}m,"
      f" ruka {t['ruka'] - t['pata']}m baad")
v2 = app.R.get_sample_value(
    "orders_total", {"status": "500", "version": "v2"})
print(f"v2 ke fail: {v2:.0f}")
print(app.log[0])
print("bache jhatke v1 mein bhi:", app.R.get_sample_value(
    "orders_total", {"status": "500", "version": "v1"}))
```
```python pytest
from nazar import App, Nazar, Operator

def test_bina_deploy_rollback_nahi():
    app = App()
    app.version = "v2"                 # gadbad, par deploy hamara nahi
    n, op = Nazar(app), Operator(app)
    for m in range(1, 6):
        [app.order("x") for _ in range(200)]
        n.scrape()
    assert n.page()
    assert "insaan" in op.page_aaya(5)
    assert app.version == "v2"

def test_shaanti_mein_chup():
    app = App()
    n = Nazar(app)
    for _ in range(60):
        [app.order("x") for _ in range(200)]
        n.scrape()
        assert not n.page()

def test_koi_traffic_nahi():
    n = Nazar(App())
    n.scrape()
    assert not n.page()
```
`Nazar` ne app se seedha kuch nahi poochha, sirf metrics padhe, bilkul Prometheus ki tarah. Isliye app badle bina alarm badal sakte ho.

**Extra:** Canary mein `order` 10% baar v2 chune, aur jalan sirf `version="v2"` par nikle. Fail request lagbhag das guna kam hongi, par v2 par kam traffic hai, isliye kam se kam ginti wali shart (Q35.3) zaroori hai.
