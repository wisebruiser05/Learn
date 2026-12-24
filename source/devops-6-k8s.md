# Part 6: Kubernetes aur Terraform

## 29. Kubernetes kya hai: bhandare ka mukhiya

### Kahani
Bade bhandare mein mukhiya ke paas ek kaagaz hai: "roti par 3 log, sabzi par 2". Woh din bhar bas ek kaam karta hai: ginta hai, kaagaz se milata hai, farak theek karta hai. Roti wala ek ladka thak kar chala gaya? Turant doosra khada. Kisi ne mukhiya ko hukum nahi diya "ek aur lao". Kaagaz par 3 likha tha, bas. Kaagaz badal do, baaki uska kaam. **Kubernetes** yahi mukhiya hai.

### Matlab kya hai
Docker ek computer par container chalata hai. Tumhare paas 5 computer aur 40 container hon to sawaal badalte hain: kaunsa kahan chale? Gir jaye to kaun uthaye? Naya version bina ruke kaise aaye? **Kubernetes** (chhota naam **k8s**) in sawaalon ka jawab hai.

- **Desired state** = kaagaz: "mujhe yeh chahiye". **Actual state** = abhi asal mein kya hai.
- **Reconcile loop** = dono ko milate raho, farak theek karo, phir se. Poora Kubernetes isi soch ke kai loop hain. Ek loop chalane wale ko **controller** kehte hain.
- **Cluster** = saare computer milkar. **Node** = ek computer.
- **Pod** = sabse chhota tukda: ek (kabhi do) container jo saath rehte hain, ek hi IP ke saath. Pod marta hai to wahi wapas nahi aata, **naya** banta hai, naye IP ke saath.
- **Deployment** = "is image ke 3 pod hamesha". Woh **ReplicaSet** banata hai, aur ReplicaSet pod banata hai.
- **Service** = pods ke aage pakka naam aur pata. Pod badalte rahein, `http://menu` wahi rahe.
- **Label** = pod par chipki parchi `app: menu`. Service aur Deployment isi parchi se apne pod pehchaante hain.

```text
          CONTROL PLANE (mukhiya ka daftar)
  kubectl -> API server <-> etcd (kaagaz ki almaari)
                 ^  ^
        scheduler   controller manager
      (kaun kahan)  (milate raho)
                 |
   +-------------+-------------+
   |                           |
 NODE 1                      NODE 2
 kubelet (node ka munshi)    kubelet
 pod  pod                    pod
```

| Hissa | Kaam |
|---|---|
| **API server** | sab baat isi se hoti hai |
| **etcd** | saari likhi hui baatein yahin |
| **scheduler** | naye pod ke liye node chunta hai |
| **controller manager** | reconcile loop chalata hai |
| **kubelet** | node par pod sach mein chalata hai |

### Code
Kubernetes ka cluster yahan nahi hai. Isliye uska **dimaag** khud banate hain, 60 line mein. Node par jagah (cpu), chahat, scheduler aur reconcile:

```python file=chhota_k8s.py
from itertools import count

class Cluster:
    def __init__(self, nodes):
        self.nodes = dict(nodes)          # naam -> kitna cpu (milli)
        self.pods = {}                    # naam -> {app, image, node, cpu}
        self.chahat = {}                  # app -> {image, replicas, cpu}
        self.number = count(1)

    def apply(self, app, image, replicas, cpu=500):
        """kubectl apply: sirf kaagaz badalta hai, kaam nahi karta."""
        self.chahat[app] = dict(image=image, replicas=replicas, cpu=cpu)

    def khaali(self, node):
        return self.nodes[node] - sum(
            p["cpu"] for p in self.pods.values() if p["node"] == node)

    def scheduler(self):
        for naam, p in self.pods.items():
            if p["node"] is None:
                jagah = [n for n in self.nodes if self.khaali(n) >= p["cpu"]]
                if jagah:
                    p["node"] = max(jagah, key=self.khaali)
                    yield f"{naam} -> {p['node']}"

    def controller(self):
        for app, c in self.chahat.items():
            mere = [n for n, p in self.pods.items() if p["app"] == app]
            for _ in range(c["replicas"] - len(mere)):
                naam = f"{app}-{next(self.number)}"
                self.pods[naam] = dict(app=app, image=c["image"],
                                       node=None, cpu=c["cpu"])
                yield f"{naam} banaya"
            for naam in mere[c["replicas"]:]:
                del self.pods[naam]
                yield f"{naam} hataya"

    def reconcile(self):
        """Farak khatam hone tak ghoomo."""
        baatein = []
        while naya := [*self.controller(), *self.scheduler()]:
            baatein += naya
        return baatein

    def node_gira(self, node):
        del self.nodes[node]
        self.pods = {n: p for n, p in self.pods.items()
                     if p["node"] != node}

    def service(self, app):
        """Sirf chalte pod ka pata."""
        return [n for n, p in self.pods.items()
                if p["app"] == app and p["node"]]
```

```python
from chhota_k8s import Cluster

c = Cluster({"node-1": 1000, "node-2": 1000})
c.apply("menu", "menu:1", replicas=3)
print("apply ke turant baad:", c.service("menu"))
print(*c.reconcile(), sep="\n")
print("dobara:", c.reconcile())

del c.pods["menu-2"]                          # container phat gaya
print("\nek pod mara:", *c.reconcile(), sep="\n  ")
c.node_gira("node-1")
print("node gira:", *c.reconcile(), sep="\n  ")
print("service:", c.service("menu"))
print("jagah nahi mili:",
      [n for n, p in c.pods.items() if p["node"] is None])

c.nodes["node-3"] = 1000                      # naya computer aaya
print("\nnaya node:", c.reconcile())
c.apply("menu", "menu:1", replicas=1)
print("kaagaz par 1:", c.reconcile())
```

Ab asli **manifest**, yaani kaagaz ka asli roop. `kubectl` bina cluster ke bhi ise likh kar de sakta hai (`--dry-run=client` = kahin bhejo mat, bas dikhao):

```sh
export KUBECONFIG=/dev/null
kubectl create deployment menu --image=registry.example/menu:1.0.0 \
  --replicas=3 --port=8000 --dry-run=client -o yaml
```

Cluster ho to roz ki commands yeh hain. **Yahan nahi chalayi:**

```sh norun
kubectl apply -f menu.yaml          # kaagaz do
kubectl get pods -o wide            # kaun kahan chal raha
kubectl describe pod menu-abc       # kahani: kya-kya hua
kubectl logs menu-abc -f            # screen par kya likha
kubectl port-forward svc/menu 8000:80   # apne laptop se jhaanko
kubectl diff -f menu.yaml           # apply se pehle farak dekho
kubectl delete -f menu.yaml
```

Seekhne ke liye laptop par chhota cluster: `kind` ya `minikube` (dono ko Docker jaisa kuch chahiye).

### Line by line
- `apply` ke turant baad service khaali thi. Kaagaz likhna aur kaam hona alag baatein hain. Isliye asli pipeline `apply` ke baad **intezaar** karti hai: `kubectl rollout status`.
- `dobara: []`. Farak nahi, to kaam nahi. Reconcile **idempotent** hai, kitni bhi baar chalao.
- Pod mara to `menu-4` bana. Naam naya hai, `menu-2` wapas nahi aaya. Isliye pod ke andar koi zaroori file mat rakho, aur pod ka IP kahin mat likho.
- Node gira to us par ke pod gaye, naye bane, par ek ko **jagah nahi mili**. Asli k8s mein iska haal `Pending` dikhta hai. Naya node aate hi woh khud baith gaya. Kisi ne command nahi di.
- Service sirf chalte pod dikhati hai. Asli mein pod ka **ready** hona bhi zaroori hai (agla chapter).
- Asli manifest mein do baar `app: menu` hai: `selector` (kaunse pod mere) aur `template.labels` (naye pod par yeh parchi). Dono alag hue to API server mana kar dega.

**Yahan kya chhupaya:** asli scheduler memory, disk, "in dono ko alag node par rakho" jaise niyam bhi dekhta hai. Asli rolling update ek-ek karke hota hai, humara loop image badalna dekhta hi nahi. Chapter 31 mein.

**Kab NAHI chahiye?** Kubernetes khud ek kaam hai: upgrade (saal mein kai version), network, permissions, monitoring.

| Haalat | Lo |
|---|---|
| ek app, thode users | ek server + Compose, ya Render/Railway/Fly jaisi jagah |
| AWS par kuch containers | ECS + Fargate (AWS book Chapter 18) |
| kabhi-kabhi chalne wala kaam | serverless (AWS book Chapter 13) |
| kai teams, dasiyon service, koi sambhalne wala | Kubernetes, aur managed: EKS, GKE, AKS |

"Badi companies karti hain" achha kaaran nahi hai. "Hamari 15 service hain aur har team apna tareeka bana rahi hai" achha kaaran hai.

### Galti mat karna
- Akela Pod mat banao. Woh gira to koi nahi uthayega. Hamesha Deployment (ya Job, StatefulSet).
- Chalte cluster par `kubectl edit` se theek karna. Git mein kuch aur, cluster mein kuch aur. Agla deploy tumhara ilaaj mita dega.
- Galat cluster par command. `kubectl config current-context` pehle dekho. Log isi se production mita dete hain.
- Database ko pehle hi din Kubernetes mein daalna. Managed database lo.

### Yaad rakho
Hukum nahi, chahat likho. Mukhiya ginta rahega aur farak theek karta rahega.

### Practice
Q29.1 `Cluster` mein `image` badalna sambhalo: `apply("menu", "menu:2", 3)` par purane image ke pod ek-ek karke badlein.
Q29.2 Batao kiska kaam: (a) naye pod ke liye node chunna, (b) node par container shuru karna, (c) "3 chahiye, 2 hain" pakadna, (d) saari chahat yaad rakhna.
Q29.3 Pod ka IP `10.1.2.3` tumne doosri app ki settings mein likh diya. Kal kya hoga? Sahi kya hai?
Q29.4 Tumhari app: 1 backend, 1 database, din ke 500 users. Dost kehta hai Kubernetes lagao. Teen line mein jawab do.
Q29.5 `Cluster` mein node ko "band karne ki taiyaari" (`drain`) do: naye pod wahan na jaayein, purane doosri jagah chale jayein.

## 30. App ko Kubernetes par: kiraye ke kamre ka form

### Kahani
Naye sheher mein kamra lena hai. Form mein sab likhna padta hai: kaunsa aadmi (image), kitni jagah kam se kam (request), kitni se zyada nahi (limit), chaabi kahan (Secret), notice board par kya (ConfigMap), aur "zinda ho?" poochhne ka tareeka. Form adhoora ho to kamra mil to jayega, par pehli dikkat mein maalik bina poochhe nikaal dega.

### Matlab kya hai
- **Namespace** = cluster ke andar alag mohalla: `dukaan-prod`, `dukaan-dev`. Naam, ijazat, had alag.
- **ConfigMap** = khuli settings. **Secret** = chhupi settings. Dhyan: Secret sirf **base64** hai, taala nahi. etcd mein bhi default se bina encryption ke.
- **Probe** = kubelet ka sawaal pod se:

| Probe | Sawaal | "Nahi" par |
|---|---|---|
| **startup** | khul gaye? | intezaar; had paar to restart |
| **readiness** | grahak bhejun? | Service se hatao, maaro mat |
| **liveness** | atak to nahi gaye? | container restart |

- **requests** = kam se kam itna chahiye. Scheduler isi se node chunta hai. **limits** = isse zyada nahi. CPU had par **dheema** hota hai, memory had par container **maara** jata hai (`OOMKilled`).
- `500m` cpu = aadha core. `256Mi` = 256 mebibyte.
- **Ingress** = bahar ke HTTP ka darwaza, purana tareeka. **Gateway API** = naya tareeka: **Gateway** (darwaza, platform team ka) aur **HTTPRoute** (kaunsa raasta kahan, app team ka).

Kubernetes ka project khud ab Gateway API ki salah deta hai. Ingress API hategi nahi, par usme naya kuch nahi aayega. Aur mashhoor `ingress-nginx` controller March 2026 mein band ho gaya: suraksha ke patch bhi nahi. Purane cluster mein dikhe to badalne ka plan banao.

### Code
Pehle app khud taiyaar ho. Do alag raaste aur band hone ka sahi tareeka:

```python file=menu_app.py
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Response

haal = {"db": False}

@asynccontextmanager
async def lifespan(app):
    haal["db"] = True           # asli: pool kholo, ek SELECT 1
    yield
    haal["db"] = False          # asli: pool band. uvicorn pehle chalti
                                # requests poori hone deta hai
app = FastAPI(lifespan=lifespan)

@app.get("/livez")
def livez():                    # sirf: process jawab de raha hai
    return {"ok": True}

@app.get("/readyz")
def readyz(res: Response):      # kya main kaam kar sakta hoon
    if not haal["db"]:
        res.status_code = 503
    return haal

@app.get("/")
def home():
    return {"dukaan": os.environ.get("DUKAAN_NAAM", "?")}
```

```python
from fastapi.testclient import TestClient
from menu_app import app, haal

with TestClient(app) as c:
    print("shuru  :", c.get("/livez").status_code,
          c.get("/readyz").status_code)
    haal["db"] = False                          # database gaya
    print("db gaya:", c.get("/livez").status_code,
          c.get("/readyz").status_code)
```

Ab poora form:

```yaml file=menu.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: dukaan
  labels:
    pod-security.kubernetes.io/enforce: restricted
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: menu
  namespace: dukaan
data:
  DUKAAN_NAAM: "Riya Store"
  LOG_LEVEL: "info"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: menu
  namespace: dukaan
  labels: {app.kubernetes.io/name: menu}
spec:
  replicas: 3
  selector:
    matchLabels: {app.kubernetes.io/name: menu}
  template:
    metadata:
      labels: {app.kubernetes.io/name: menu}
    spec:
      automountServiceAccountToken: false
      terminationGracePeriodSeconds: 30
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        seccompProfile: {type: RuntimeDefault}
      containers:
        - name: menu
          image: registry.example/menu:1.0.0
          ports:
            - {name: http, containerPort: 8000}
          envFrom:
            - configMapRef: {name: menu}
          env:
            - name: DATABASE_URL
              valueFrom:
                secretKeyRef: {name: menu-db, key: url}
          startupProbe:                      # 30 x 2 = 60 s tak ka mauka
            httpGet: {path: /livez, port: http}
            periodSeconds: 2
            failureThreshold: 30
          readinessProbe:
            httpGet: {path: /readyz, port: http}
            periodSeconds: 5
          livenessProbe:
            httpGet: {path: /livez, port: http}
            periodSeconds: 10
            timeoutSeconds: 2
            failureThreshold: 3
          resources:
            requests: {cpu: 100m, memory: 128Mi}
            limits: {memory: 256Mi}
          lifecycle:
            preStop:
              sleep: {seconds: 5}
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities: {drop: [ALL]}
          volumeMounts:
            - {name: tmp, mountPath: /tmp}
      volumes:
        - name: tmp
          emptyDir: {}
---
apiVersion: v1
kind: Service
metadata:
  name: menu
  namespace: dukaan
spec:
  selector: {app.kubernetes.io/name: menu}
  ports:
    - {name: http, port: 80, targetPort: http}
```

Aur bahar ka darwaza, naye tareeke se:

```yaml file=raasta.yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: bahar
  namespace: dukaan
spec:
  gatewayClassName: example       # tumhare cluster ka controller
  listeners:
    - name: https
      port: 443
      protocol: HTTPS
      hostname: dukaan.example
      tls:
        certificateRefs:
          - name: dukaan-cert
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: menu
  namespace: dukaan
spec:
  parentRefs:
    - name: bahar
  hostnames: [dukaan.example]
  rules:
    - matches:
        - path: {type: PathPrefix, value: /menu}
      backendRefs:
        - {name: menu, port: 80, weight: 100}
```

Purane cluster mein yahi baat **Ingress** se:

```yaml file=purana.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: menu
  namespace: dukaan
spec:
  ingressClassName: example
  tls:
    - {hosts: [dukaan.example], secretName: dukaan-cert}
  rules:
    - host: dukaan.example
      http:
        paths:
          - path: /menu
            pathType: Prefix
            backend:
              service: {name: menu, port: {name: http}}
```

Cluster nahi hai, phir bhi galti pakadni hai. `kubectl` ki kuch commands `--local` ke saath bina cluster ke file ko **asli Kubernetes ke dhaanche** mein padhti hain. Anjaan khaana chupchaap gir jata hai. Hum wahi pakdenge: jo daala aur wapas nahi aaya, woh spelling ki galti hai:

```python file=k8s_jaanch.py
import json, os, subprocess, sys
import yaml

def raste(x, kahan=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield f"{kahan}.{k}", v
            yield from raste(v, f"{kahan}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from raste(v, f"{kahan}[{i}]")

def jaancho(doc):
    p = subprocess.run(
        ["kubectl", "set", "env", "--local", "-f", "-", "JAANCH=1",
         "-o", "json"], input=json.dumps(doc), capture_output=True,
        text=True, env=os.environ | {"KUBECONFIG": os.devnull})
    if "no kind" in p.stderr:
        return "?     ", ["yeh kind kubectl ke andar nahi (CRD)"]
    if "unable to decode" in p.stderr:
        return "GALAT ", [p.stderr.split("field ")[-1].strip()]
    if p.returncode:                        # ConfigMap, Service...
        return "theek*", []
    aaya = {r for r, _ in raste(json.loads(p.stdout))}
    gaya = [r for r, v in raste(doc) if r not in aaya and v]
    return ("GALAT " if gaya else "theek "), gaya

kharab = False
for f in sys.argv[1:]:
    for doc in yaml.safe_load_all(open(f)):
        haal, baatein = jaancho(doc)
        kharab |= haal == "GALAT "
        print(haal, doc["kind"], *baatein[:1])
sys.exit(kharab)
```

```vsh
python k8s_jaanch.py menu.yaml raasta.yaml purana.yaml
echo "* = type theek, naam ki spelling nahi jaanchi"
```

Ab do aam galtiyan:

```vsh fail
sed 's/readinessProbe/readynessProbe/' menu.yaml > g1.yaml
python k8s_jaanch.py g1.yaml
sed 's/replicas: 3/replicas: "3"/' menu.yaml > g2.yaml
python k8s_jaanch.py g2.yaml
```

Secret taala nahi hai, khud dekho:

```sh
export KUBECONFIG=/dev/null
kubectl create secret generic menu-db --dry-run=client -o yaml \
  --from-literal=url=postgresql://nakli | grep url
echo "cG9zdGdyZXNxbDovL25ha2xp" | base64 -d; echo
```

### Line by line
- Database gaya to `/readyz` 503, par `/livez` 200. **Yahi sabse zaroori baat hai.** Liveness mein database jaanchte to database ke ek jhatke mein teeno pod restart hote, aur wapas aane par sab ek saath database par tootte.
- `startupProbe` jab tak haan na bole, baaki do shuru nahi hote. Java jaisi dheemi app ke liye isi ko badhao.
- `limits` mein cpu nahi likha. CPU ki had par app bina wajah dheemi hoti hai jabki node khaali ho. Kai teams isliye sirf request likhti hain, kuch cpu limit bhi maangti hain (saanjha cluster). Memory limit hamesha.
- `preStop: sleep 5`: pod hatane ka sandesh sab jagah pahunchne mein thodi der lagti hai. In 5 second mein purane raaste se aaye grahak bhi nibat jaate hain. Phir `SIGTERM`, phir 30 second (yeh 5 bhi usi mein) ke andar band, warna `SIGKILL` (Chapter 2).
- `readOnlyRootFilesystem: true` ke saath `/tmp` ke liye `emptyDir` dena pada. Namespace ka `restricted` label bina in suraksha lines wale pod ko andar hi nahi aane deta.
- Service `port: 80` par sunti hai aur pod ke `http` (8000) par bhejti hai. Cluster ke andar naam: `http://menu`, doosre namespace se `http://menu.dukaan`.
- `readynessProbe` ki galti asli mein khatarnak hai: probe na ho to pod khulte hi "ready" maana jata hai. `kubectl apply` ab aisi galti par rok deta hai, par `--validate=false` ya kuch purane tools chup rehte hain.
- `"3"` string hai, number nahi. YAML ke jaal, Chapter 5.
- `?` wali do Gateway API ki hain. Woh **CRD** (baad mein joda gaya kind) hai, isliye `kubectl` ke andar nahi. Is chapter ki saari files hum ne likhte waqt Kubernetes 1.38 aur Gateway API 1.7 ke official schema se alag se jaanchi hain. **Cluster par chalayi nahi.** CI mein iske liye `kubeconform` jaisa tool lagao.

**Asli project mein secret:** YAML mein likh kar git mein mat daalo. Teen aam raaste: **External Secrets Operator** (secret manager se khud lata hai), **Sealed Secrets / SOPS** (git mein taala laga kar), ya cloud ka CSI driver. Kaun Secret padh sakta hai, yeh **RBAC** se roko.

**ConfigMap badla, pod ko pata chala?** Env se liya hai to **nahi**, pod restart chahiye. File ki tarah mount kiya to thodi der mein badalta hai (`subPath` ke bina).

### Galti mat karna
- Image `:latest`. Kaunsa version chal raha hai koi nahi bata sakta, rollback bhi nahi. Pakka tag, aur best: digest.
- Requests na likhna. Scheduler samjhega "yeh kuch nahi khata" aur ek node par 40 pod thoons dega.
- Readiness mein doosri service ko poochhna. `menu` `order` se poochhe, `order` `menu` se: ek girti hai to sab "not ready", poori site gayab.
- `kubectl apply` ke baad "ho gaya" bol dena. `kubectl rollout status deploy/menu --timeout=120s` ka jawab dekho.
- Python/Node app ka naam badal kar `runAsNonRoot` bhoolna. Image mein `USER` number se do (Chapter 20).

### Yaad rakho
Ready = grahak bhejo. Live = atka to nahi. Request = jagah pakki, memory limit = had pakki.

### Practice
Q30.1 `menu` ko do raaste do: `/menu` ka 90% `menu` par, 10% `menu-naya` par. HTTPRoute likho aur batao yeh kaunsa deploy tareeka hai.
Q30.2 App ko khulne mein 90 second lagte hain aur pod baar-baar restart hota hai. Kya likha hoga galat, aur kaise theek karoge?
Q30.3 `python niyam.py menu.yaml` likho jo Deployment mein yeh jaanche: tag `latest` na ho, memory limit ho, readiness ho, non-root ho.
Q30.4 Batao ConfigMap ya Secret: LOG_LEVEL, DB password, API ka public URL, JWT ki private chaabi, feature flag.
Q30.5 Node mein 2000m cpu bacha hai. Pod ka request 300m, limit 1000m. Kitne pod baithenge? Sab ek saath 1000m maangein to kya hoga?

## 31. Badhna aur sambhalna: shaadi ka season

### Kahani
Band-baaje wale ke 4 ladke hain. Season aaya to 12 rakhe, khatam hua to phir 4. Naye ladke ko pehle din akela nahi bhejta: ek naya jaata hai, theek baja to agla. Aur Diwali par kitne bhi chhutti maangein, ek shart: "kam se kam 3 hamesha rahenge". Baraat kabhi bina dhol ke nahi jaati.

### Matlab kya hai
- **HPA** (Horizontal Pod Autoscaler) = bojh dekh kar pod ki ginti badhana-ghatana.
- **Rolling update** = purane pod thode-thode karke naye se badalna. `maxSurge` = kitne extra, `maxUnavailable` = kitne kam chalenge.
- **PDB** (PodDisruptionBudget) = "node khaali karte waqt kam se kam itne chalte rahein".
- **StatefulSet** = pod jinka naam (`db-0`, `db-1`) aur disk pakki ho. Database, Kafka.
- **DaemonSet** = har node par ek pod. Log uthane wala.
- **Job** = ek baar chalo, khatam ho jao. **CronJob** = ghadi se Job.
- **Helm** = manifests ka package, khaali jagah ke saath (`{{ .Values.x }}`). **Kustomize** = ek base, upar chhote badlaav, bina template ke. `kubectl` ke andar hi hai.

### Code
**HPA ka ganit** docs wala: `ceil(abhi * (naap / chahat))`. 10% ke andar farak ho to kuch nahi. Ghatane mein pichhle 5 minute ki sabse badi salah maani jaati hai:

```python file=hpa.py
import math
from collections import deque

class HPA:
    def __init__(self, chahat, kam, zyada, khidki=20, dheel=0.1):
        self.chahat, self.kam, self.zyada = chahat, kam, zyada
        self.dheel = dheel
        self.salah = deque(maxlen=khidki)      # 20 x 15 s = 5 minute

    def tay(self, pods, naap):
        r = naap / self.chahat
        n = pods if abs(r - 1) <= self.dheel else math.ceil(pods * r)
        n = min(self.zyada, max(self.kam, n))
        self.salah.append(n)
        return n if n >= pods else min(pods, max(self.salah))
```

```python
from hpa import HPA

h, pods = HPA(chahat=70, kam=2, zyada=10), 2
bojh = [80] * 2 + [500] * 4 + [100] * 22       # kul cpu %, sab pods ka
pichhla = None
for i, b in enumerate(bojh):
    naya = h.tay(pods, b / pods)
    if naya != pichhla:
        print(f"{i * 15:>3}s  bojh {b}%  har pod {b / pods:>4.0f}%"
              f"  pods {pods} -> {naya}")
    pichhla = pods = naya
```

**Rolling update.** 4 pod, version 1 se 2. Phir kharab version:

```python file=rolling.py
def rolling(n, surge, unavail, naya_theek=True, chakkar=12):
    purane, naye, taiyaar = n, 0, 0      # taiyaar = ready naye
    yield purane, naye, taiyaar
    for _ in range(chakkar):
        if naya_theek:
            taiyaar = naye               # pichhle chakkar wale ready
        # jitne kam ho sakte hain, utne purane hatao
        hatao = max(0, purane + taiyaar - (n - unavail))
        purane -= min(purane, hatao)
        # jitne extra ho sakte hain, utne naye banao
        naye += max(0, min(n - naye, n + surge - (purane + naye)))
        yield purane, naye, taiyaar
        if purane == 0 and taiyaar == n:
            return

def dikhao(naam, **k):
    chalte = []
    kadam = []
    for p, y, t in rolling(4, **k):
        chalte.append(p + t)
        kadam.append(f"{p}+{y}")
    print(f"{naam}: {' '.join(kadam[:9])}")
    print(f"   sabse kam chalte: {min(chalte)}")
```

```python
from rolling import dikhao

dikhao("surge 1, unavail 0", surge=1, unavail=0)
dikhao("surge 0, unavail 1", surge=0, unavail=1)
dikhao("naya kharab       ", surge=1, unavail=0, naya_theek=False)
```

Ab manifests:

```yaml file=badhna.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata: {name: menu}
spec:
  scaleTargetRef: {apiVersion: apps/v1, kind: Deployment, name: menu}
  minReplicas: 3
  maxReplicas: 12
  metrics:
    - type: Resource
      resource:
        name: cpu
        target: {type: Utilization, averageUtilization: 70}
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata: {name: menu}
spec:
  maxUnavailable: 1
  selector:
    matchLabels: {app.kubernetes.io/name: menu}
---
apiVersion: batch/v1
kind: CronJob
metadata: {name: raat-ka-hisaab}
spec:
  schedule: "30 1 * * *"
  timeZone: Asia/Kolkata
  concurrencyPolicy: Forbid            # pichhla chal raha ho to ruko
  startingDeadlineSeconds: 600
  jobTemplate:
    spec:
      backoffLimit: 2
      activeDeadlineSeconds: 1800
      ttlSecondsAfterFinished: 86400
      template:
        spec:
          restartPolicy: Never
          containers:
            - name: hisaab
              image: registry.example/menu:1.0.0
              command: [python, -m, hisaab]
              resources:
                requests: {cpu: 200m, memory: 256Mi}
                limits: {memory: 512Mi}
---
apiVersion: apps/v1
kind: StatefulSet
metadata: {name: redis}
spec:
  serviceName: redis                   # redis-0.redis jaisa pakka naam
  replicas: 1
  selector:
    matchLabels: {app.kubernetes.io/name: redis}
  template:
    metadata:
      labels: {app.kubernetes.io/name: redis}
    spec:
      containers:
        - name: redis
          image: redis:8
          args: [redis-server, --appendonly, "yes"]
          volumeMounts:
            - {name: data, mountPath: /data}
          resources:
            requests: {cpu: 100m, memory: 256Mi}
            limits: {memory: 512Mi}
  volumeClaimTemplates:
    - metadata: {name: data}
      spec:
        accessModes: [ReadWriteOnce]
        resources: {requests: {storage: 5Gi}}
```

**Kustomize** `kubectl` ke andar hai aur bina cluster ke chalta hai. Ek base, do ghar:

```yaml file=base/deploy.yaml
apiVersion: apps/v1
kind: Deployment
metadata: {name: menu}
spec:
  replicas: 1
  selector:
    matchLabels: {app: menu}
  template:
    metadata:
      labels: {app: menu}
    spec:
      containers:
        - name: menu
          image: registry.example/menu
          envFrom: [{configMapRef: {name: menu}}]
```

```yaml file=base/kustomization.yaml
resources: [deploy.yaml]
configMapGenerator:
  - name: menu
    literals: [LOG_LEVEL=debug]
```

```yaml file=prod/kustomization.yaml
namespace: dukaan-prod
resources: [../base]
images:
  - {name: registry.example/menu, newTag: 1.4.2}
replicas:
  - {name: menu, count: 4}
configMapGenerator:
  - name: menu
    behavior: merge
    literals: [LOG_LEVEL=warning]
```

```sh
kubectl kustomize prod > kal.yaml
grep -E "LOG_LEVEL|replicas|image:|menu-|namespace" kal.yaml
cd prod && sed 's/warning/error/' kustomization.yaml > k
mv k kustomization.yaml && cd ..
kubectl kustomize prod | diff kal.yaml - || true
```

**Helm** mein wahi baat template se. **Helm yahan nahi hai, isliye chalaya nahi:**

```yaml norun
# templates/deployment.yaml ka ek tukda
spec:
  replicas: {{ .Values.replicas }}
  template:
    spec:
      containers:
        - name: menu
          image: "{{ .Values.image.repo }}:{{ .Values.image.tag }}"
          resources:
            {{- toYaml .Values.resources | nindent 12 }}
```

```sh norun
helm lint ./menu
helm template menu ./menu -f prod.yaml        # sirf banao, dekho
helm upgrade --install menu ./menu -f prod.yaml \
  --wait --rollback-on-failure                # Helm 3 mein: --atomic
helm history menu && helm rollback menu 3
```

### Line by line
- HPA: 500% bojh 2 pod par yaani 250% har ek, `2 * 250/70 = 7.1`, to 8 pod. Bojh ghatne par turant nahi ghata. 5 minute tak purani badi salah yaad rahi. Yeh jaan-boojh kar hai, warna pod dikhte-chhupte rahenge (**flapping**).
- HPA ka percent **request** ka hota hai. Request 100m aur pod 70m kha raha hai to 70%. Request likhi hi nahi to HPA chalega hi nahi. Naapne ke liye cluster mein `metrics-server` chahiye.
- `4+0` ka matlab 4 purane, 0 naye. `surge 1, unavail 0`: kabhi 4 se kam nahi chale. `surge 0, unavail 1`: 3 tak gaye, par extra machine nahi chahiye.
- **Naya kharab**: `4+1` par ruk gaya. Naya kabhi ready nahi hua, to purane 4 chalte rahe. Yahi readiness probe ka asli inaam hai. 10 minute (default `progressDeadlineSeconds`) baad Deployment "fail" bolta hai, par **khud wapas nahi jata**. `kubectl rollout undo deploy/menu` tumhe ya pipeline ko chalana hai.
- PDB sirf **marzi wali** cheezon par lagta hai: node upgrade, drain. Computer jal gaya to PDB kuch nahi kar sakta. `minAvailable: 3` aur replicas bhi 3? Tab node kabhi khaali nahi hoga, cluster upgrade atak jayega.
- CronJob: `Forbid` se do hisaab ek saath nahi. Phir bhi kabhi do baar chal sakta hai, isliye kaam idempotent rakho.
- Kustomize ne ConfigMap ke naam mein **hash** joda: `menu-...`. Setting badli to naam badla, Deployment mein bhi badla, to pod khud naye bane. Pichhle chapter ki "env wala ConfigMap badla par pod ko pata nahi" dikkat khatam.
- Kaunsa lo? Apni app, thode environment: Kustomize. Doosron ka software lagana ho (Prometheus, Redis): Helm chart taiyaar milta hai.

**Debugging table.** Pehle hamesha `kubectl get pods`, phir `describe` (neeche **Events** padho), phir `logs --previous`:

| Dikha | Matlab | Dekho |
|---|---|---|
| **Pending** | jagah nahi mili | requests zyada? disk nahi judi? node kam? |
| **ImagePullBackOff** | image nahi aayi | naam/tag galat, private registry ki chaabi, network |
| **CrashLoopBackOff** | chalta hai, girta hai, phir | `logs --previous`: env gayab? database ka pata? |
| **OOMKilled** (137) | memory had paar | leak ya had chhoti? |
| **CreateContainerConfigError** | ConfigMap ya Secret nahi mila | naam aur namespace |
| Running par **0/1** | readiness fail | `describe`, `/readyz` khud bulao |
| Sab theek, par site band | Service ko pod nahi mila | `kubectl get endpointslices`, label milao |
| **Terminating** atka | band nahi ho raha | app `SIGTERM` sunti hai? |

Container mein shell hi nahi? `kubectl debug -it pod/menu-abc --image=busybox --target=menu` ek madadgaar container jod deta hai.

**Pod kahan baithe?** Teen aur niyam:

- **Taint** = node par board: "sirf VIP". **Toleration** = pod ka pass: "mujhe chalega". GPU wale mehnge node par aise hi aam pod nahi baithte. Pass hone se pod wahan **ja sakta** hai, jayega hi yeh pakka nahi. Uske liye saath mein node affinity.
- **Topology spread** = "teeno pod ek hi zone mein mat rakho". Zone gaya to bhi do bache.
- **ResourceQuota** = poore namespace ki had. **LimitRange** = jisne request nahi likhi use default do.

```yaml file=jagah.yaml
apiVersion: v1
kind: ResourceQuota
metadata: {name: had, namespace: dukaan-dev}
spec:
  hard: {requests.cpu: "4", requests.memory: 8Gi, pods: "20"}
---
apiVersion: v1
kind: Pod
metadata:
  name: gpu-kaam
  namespace: dukaan-dev
  labels: {app: gpu-kaam}
spec:
  tolerations:
    - {key: gpu, operator: Equal, value: "haan", effect: NoSchedule}
  topologySpreadConstraints:
    - maxSkew: 1
      topologyKey: topology.kubernetes.io/zone
      whenUnsatisfiable: ScheduleAnyway
      labelSelector:
        matchLabels: {app: gpu-kaam}
  containers:
    - name: kaam
      image: registry.example/kaam:1.0
      resources:
        requests: {cpu: 500m, memory: 512Mi}
        limits: {memory: 512Mi}
```

Cluster par nahi chalayi, sirf dikhane ke liye. Node par board lagana: `kubectl taint nodes gpu-1 gpu=haan:NoSchedule`.

**VPA** (Vertical Pod Autoscaler) = pod **badhata nahi, bada karta** hai: "tumne 1 GB maanga, use 200 MB ho raha". HPA ki tarah Kubernetes ke andar nahi aata, alag se lagana padta hai. `updateMode: "Off"` se shuru karo: sirf salah deta hai, kuch badalta nahi. HPA aur VPA ko ek hi cpu number par saath mat lagao, dono ladenge.

### Galti mat karna
- HPA laga kar Deployment YAML mein `replicas: 3` bhi rakhna. Har deploy ginti ko 3 par patak dega, bheed ke beech. HPA ho to `replicas` file se hata do.
- HPA se pod 3 se 30 kiye, har pod ke 10 database connection. Database gir gaya. Bottleneck pehle dhoondo (Chapter 38).
- Queue worker ko CPU par scale karna. Queue ki lambai par karo (KEDA jaisa tool, ya HPA ka external metric).
- Database StatefulSet mein daal kar samajhna ki backup ho gaya. StatefulSet sirf naam aur disk deta hai, backup nahi.
- `kubectl delete pod` ko "theek karna" maan lena. Wajah padhe bina wahi phir hoga.

### Yaad rakho
Naya pod ready ho tabhi purana hate. Badhna jaldi, ghatna dheere. Gadbad mein pehle Events padho.

### Practice
Q31.1 `HPA(chahat=50)` mein 4 pod, har ek 90%. Kitne pod? 4 pod 53% par ho to? Haath se nikaalo, phir code se.
Q31.2 Do pod wali app, `maxUnavailable: 1`, `maxSurge: 0`. Update ke beech kitne chalte hain? 100% bojh wali dukaan ke liye kya loge?
Q31.3 `dev/kustomization.yaml` banao: namespace `dukaan-dev`, 1 pod, tag `dev`, LOG_LEVEL debug. `kubectl kustomize` se dikhao.
Q31.4 `kubectl get pods` mein `CrashLoopBackOff` dikha. Pehli 4 commands kram se, aur har ek se kya jaanna hai.
Q31.5 Kya loge: Deployment, StatefulSet, DaemonSet, Job, CronJob: (a) har node se log uthana, (b) API, (c) database migration deploy se pehle, (d) roz ka backup, (e) 3 node ka Kafka.

## 32. Terraform: server code se

### Kahani
Mummy ki rasoi ki poori list diary mein hai: 6 dabbe, 2 kadhai, 1 cooker. Naye ghar mein shift hue. Nayi rasoi mein diary kholi: "yeh hai, yeh nahi hai, yeh do lao". Lane se pehle **list padh kar sunayi**: "2 cheezein aayengi, 1 badlegi, theek?" Papa ne haan bola, tab gaye bazaar. Cloud ki rasoi ki diary **Terraform** hai.

### Matlab kya hai
Console mein click karke server banaya: 6 mahine baad kisi ko yaad nahi kya set kiya tha. **Infrastructure as Code** (IaC) = server, database, network file mein likho, git mein rakho, PR se badlo.

- **Provider** = kisi service se baat karne wala plugin: AWS, Cloudflare, GitHub.
- **Resource** = ek cheez jo chahiye: ek bucket, ek server.
- **State** = Terraform ki yaaddasht: "file ka `menu` = cloud ka `i-0abc`".
- **Plan** = farak dikhao, kuch karo mat. **Apply** = kar do.
- **Variable** = bahar se aane wali value. **Output** = baad mein batane layak value.
- **Module** = resources ka dabba jise baar-baar use karo.
- **Remote state** = state saanjhi jagah, taale ke saath, taaki do log ek saath na badlein.
- **Drift** = kisi ne console se haath se badla, ab file aur sach alag.
- **Import** = pehle se bani cheez ko Terraform ki diary mein likhna.

**Licence.** Terraform 1.6 se BSL licence mein hai: apna infra chalane ke liye use kar sakte ho, uski paid service se muqabla karne wala product nahi bana sakte. **OpenTofu** usi se nikla khula project hai (Linux Foundation), commands lagbhag wahi: `tofu plan`.

### Code
Seekhne ke liye cloud ki zaroorat nahi. `terraform_data` ek andar hi bana resource hai, koi provider nahi chahiye. Hum use **nakli server** maan lenge. Baaki sab, plan, state, module, bilkul asli hai:

```hcl file=modules/server/main.tf
variable "naam" {
  type = string
}

variable "cpu" {
  type    = number
  default = 1
  validation {
    condition     = contains([1, 2, 4], var.cpu)
    error_message = "cpu 1, 2 ya 4 hi ho sakta hai."
  }
}

resource "terraform_data" "server" { # asli: aws_instance
  input = { naam = var.naam, cpu = var.cpu }
}

output "pata" {
  value = "${var.naam}.dukaan.example"
}
```

```hcl file=main.tf
terraform {
  required_version = ">= 1.7"
}

variable "env" {
  type = string
}

variable "servers" {
  type = map(number) # naam -> cpu
  default = {
    menu  = 1
    order = 2
  }
}

variable "db_password" {
  type      = string
  sensitive = true
  default   = "nakli-password"
}

module "server" {
  source   = "./modules/server"
  for_each = var.servers
  naam     = "${var.env}-${each.key}"
  cpu      = each.value
}

resource "terraform_data" "db" {
  input            = { naam = "${var.env}-db", password = var.db_password }
  triggers_replace = "postgres-18" # version badla to naya bane
}

output "pate" {
  value = [for s in module.server : s.pata]
}
```

```sh
export TF_IN_AUTOMATION=1 CHECKPOINT_DISABLE=1
terraform init -no-color | grep -i "success"
terraform fmt -check -recursive && terraform validate -no-color
terraform plan -no-color -var env=dev -out=kal.plan | grep -E "^  #|^Plan"
terraform apply -no-color kal.plan | grep -A9 "Apply complete"
```

Doosri baar, phir ek badlaav:

```hcl file=dev.tfvars
env = "dev"
servers = {
  menu = 4
  sms  = 1
}
```

```sh
terraform plan -no-color -var env=dev | grep -E "No changes"
terraform plan -no-color -var-file=dev.tfvars -out=p2 \
  | grep -E "^  #|~ cpu|^Plan"
terraform apply -no-color p2 | tail -5
terraform state list
```

Galat value plan se pehle hi pakdi:

```sh
terraform plan -no-color -var env=dev -var 'servers={menu=3}' 2>&1 \
  | grep -E "Error|cpu 1"
```

State mein kya hai? Secret bhi, khula hua:

```sh
terraform state show -no-color terraform_data.db | grep password
grep -o "nakli-password" terraform.tfstate | sort -u
```

**Naam badalna.** File mein `db` ko `database` kiya. Terraform samjhega purana mitao, naya banao. Database ke saath yeh tabahi hai. `moved` bachata hai:

```sh
sed 's/"terraform_data" "db"/"terraform_data" "database"/' main.tf > m
mv m main.tf
terraform plan -no-color -var-file=dev.tfvars | grep -E "^  #|^Plan"
```

```hcl file=moved.tf
moved {
  from = terraform_data.db
  to   = terraform_data.database
}
```

```sh
terraform apply -no-color -auto-approve -var-file=dev.tfvars \
  | grep -E "has moved|^Plan|complete"
```

**Test.** Terraform ke andar hi test likh sakte ho:

```hcl file=dukaan.tftest.hcl
run "do_server_bante_hain" {
  command = plan
  variables {
    env     = "test"
    servers = { menu = 1, order = 2 }
  }
  assert {
    condition     = contains(output.pate, "test-menu.dukaan.example")
    error_message = "menu ka pata galat hai"
  }
}

run "galat_cpu_rukta_hai" {
  command = plan
  module {
    source = "./modules/server"
  }
  variables {
    naam = "x"
    cpu  = 7
  }
  expect_failures = [var.cpu]
}
```

```sh
terraform init -no-color > /dev/null
terraform test -no-color
```

**Drift aur import**, asli AWS provider ke saath. Par AWS nahi: `moto` naam ka nakli AWS, isi computer par. Koi account nahi, chaabiyan nakli:

```hcl file=aws/main.tf
terraform {
  required_providers {
    aws = { source = "hashicorp/aws" }
  }
}

variable "port" {
  type = string
}

provider "aws" {
  region                      = "ap-south-1"
  access_key                  = "nakli"
  secret_key                  = "nakli"
  skip_credentials_validation = true
  skip_requesting_account_id  = true
  skip_metadata_api_check     = true
  s3_use_path_style           = true
  endpoints {
    s3 = "http://127.0.0.1:${var.port}"
  }
}

import { # console se bani bucket ko apna lo
  to = aws_s3_bucket.photo
  id = "dukaan-photo"
}

resource "aws_s3_bucket" "photo" {
  bucket = "dukaan-photo"
  tags   = { team = "dukaan" }
}
```

```python file=haath.py
"""Aman console mein haath se badal raha hai (nakli AWS par)."""
import sys
import boto3

s3 = boto3.client("s3", endpoint_url=f"http://127.0.0.1:{sys.argv[1]}",
                  region_name="ap-south-1", aws_access_key_id="nakli",
                  aws_secret_access_key="nakli")
if sys.argv[2] == "banao":
    s3.create_bucket(Bucket="dukaan-photo", CreateBucketConfiguration={
        "LocationConstraint": "ap-south-1"})
s3.put_bucket_tagging(Bucket="dukaan-photo", Tagging={
    "TagSet": [{"Key": "team", "Value": sys.argv[3]}]})
```

```bash file=drift.sh
# kitaab ke computer par provider pehle se rakha hai, internet nahi.
# tumhare yahan yeh teen line hata do.
T="$(dirname "$(dirname "$(dirname "$(which moto_server)")")")"
echo "provider_installation { filesystem_mirror { path = \"$T/tfmirror\" } }" |
  sed 's/{ /{\n/g; s/ }/\n}/g' > tf.rc
export TF_CLI_CONFIG_FILE="$PWD/tf.rc" TF_PLUGIN_CACHE_DIR="$T/tfcache"

export AWS_CONFIG_FILE=/dev/null AWS_SHARED_CREDENTIALS_FILE=/dev/null
export CHECKPOINT_DISABLE=1 TF_VAR_port=$((20000 + RANDOM % 20000))
moto_server -p "$TF_VAR_port" > moto.log 2>&1 &
trap "kill $!" EXIT
for _ in $(seq 50); do
  curl -s -o /dev/null "127.0.0.1:$TF_VAR_port/moto-api/" && break
  sleep 0.2
done
python haath.py "$TF_VAR_port" banao dukaan
cd aws
terraform init -no-color > /dev/null
terraform apply -no-color -auto-approve | grep "complete"
python ../haath.py "$TF_VAR_port" badlo aman
echo "--- Aman ne tag badla, ab plan:"
terraform plan -no-color -detailed-exitcode > p.txt; echo "exit code $?"
grep -E 'will be|"team"|^Plan' p.txt | awk '!dekha[$0]++'
```

```vsh
bash drift.sh
```

Team ke liye **remote state**. Yeh asli bucket maangta hai, **isliye yahan sirf dikhaya:**

```hcl norun
terraform {
  backend "s3" {
    bucket       = "dukaan-tfstate" # versioning chalu rakho
    key          = "prod/network.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true # ek waqt mein ek hi badle
  }
}
```

### Line by line
- `plan -out` phir usi plan ka `apply`: jo padha wahi hoga. CI mein plan PR par dikhta hai, merge ke baad wahi chalta hai.
- Doosri baar `No changes`. Kubernetes wali hi soch: chahat aur sach milao.
- `servers` badla: `sms` naya, `order` jayega, `menu` ka cpu `1 -> 4`. `for_each` mein naam se pehchaan hoti hai. `count` lete to number se hoti, aur beech ka ek hatane par baaki sab khisak jaate.
- `sensitive` ne `input` ko chhupaya, par `output` mein wahi password **khula chhap gaya** (hum bhi chaunke), aur state file mein to hai hi. `sensitive` sirf screen par parda hai, taala nahi. **State ko secret maano**: git mein kabhi nahi, encrypted bucket, kam logon ko ijazat. Naye Terraform mein `ephemeral` variable (1.10) aur write-only arguments (1.11) state mein likhte hi nahi.
- `moved` ke bina: 1 add, 1 destroy. Uske saath 0. **Plan mein `destroy` aur `must be replaced` hamesha aankh se padho.**
- Test: pehla plan ke output ko jaanchta hai, doosra pakka karta hai ki galat cpu sach mein rukta hai.
- Import: bucket pehle se thi, Terraform ne banayi nahi, apni diary mein likhi: `1 imported`. Phir Aman ke badlaav par plan ne `aman -> dukaan` dikhaya. Exit code `2` = "farak hai". Roz raat ko CI mein yahi chalao: **drift alarm**.
- `use_lockfile` S3 ke andar hi taala banata hai. Purani tutorials mein DynamoDB table milegi, woh tareeka ab **deprecated** hai.

**Folder kaise?** `env/dev` aur `env/prod` alag folder, alag state, dono wahi `modules/` use karein. Ek hi badi state mein sab mat rakho: network, database, app alag. Warna app ke chhote badlaav mein database bhi khatre mein.

Bade resource par yeh do line: `prevent_destroy = true` (mitne se roko), aur jahan naya pehle banna chahiye wahan `create_before_destroy = true`. Dono `lifecycle` block mein.

**Terraform ghar banata hai, Ansible andar ka saamaan lagata hai.** **Ansible** SSH se server mein jaakar packages, files aur services sahi haalat mein laata hai. Server par koi agent nahi chahiye:

```yaml norun
# server.yml   chalao: ansible-playbook -i hosts.ini server.yml --check
- name: Dukaan ka server
  hosts: web
  become: true
  tasks:
    - name: nginx ho
      ansible.builtin.package: {name: nginx, state: present}
    - name: config rakho
      ansible.builtin.copy: {src: dukaan.conf, dest: /etc/nginx/conf.d/}
      notify: nginx reload
  handlers:
    - name: nginx reload
      ansible.builtin.service: {name: nginx, state: reloaded}
```

Do baar chalao, doosri baar kuch nahi badlega (**idempotent**). `--check` = sirf batao kya badlega. Yahan Ansible install nahi hai, isliye output nahi. Container aur Kubernetes wali team ko iski kam zaroorat padti hai, VM wali ko roz.

Terraform ke andar bhi **provisioner** hota hai jo server par command chala deta hai. Usse bacho: woh `plan` mein nahi dikhta aur fail ho to state adhoori. Pehle image, cloud-init ya Ansible socho.

### Galti mat karna
- `terraform apply -auto-approve` prod par haath se. Plan padhe bina kabhi nahi.
- State file ko haath se edit karna, ya git mein daalna.
- `.terraform.lock.hcl` ko git se bahar rakhna. Ulta: ise git **mein** rakho, provider ka version sabka ek rahega.
- Aadha console se, aadha Terraform se. Raat ki emergency mein haath se badla to subah file mein bhi likho.
- App ki image har deploy par Terraform se badalna. Server ka dhaancha Terraform, app ka deploy pipeline. Dono ko mat uljhao.

### Yaad rakho
Diary mein likho, farak suno, phir haan bolo. State ek raaz hai. `destroy` shabd par ruko.

### Practice
Q32.1 Naya variable `replicas` jodo jo 1 se 5 ke beech ho. Galat value par kya message aata hai, dikhao.
Q32.2 Plan mein `-/+ must be replaced` dikha, resource production database hai. Kya karoge? Teen kadam.
Q32.3 `count` se 3 server banao `["a","b","c"]`, phir `a` hatao. `for_each` se bhi yahi karo. Plan mein farak dikhao.
Q32.4 Team ke do log ek saath `apply` karte hain, state laptop par hai. Kya bigdega? Ilaaj?
Q32.5 GitHub Actions mein PR par plan aur merge par apply ka raasta likho (sirf kadam aur kaunsi ijazat, YAML nahi).

## Revision Test 6

R6.1 Reconcile loop kya hai? Kubernetes aur Terraform dono mein yeh soch kahan dikhti hai, aur dono mein ek bada farak?
R6.2 Startup, readiness, liveness: kaun kya karta hai, aur database ki jaanch kisme?
R6.3 Request aur limit mein farak. CPU had par kya hota hai, memory had par kya?
R6.4 Naye version ka pod kabhi ready nahi hua. `maxUnavailable: 0` tha. Grahak ko kya dikha, aur ab kya karoge?
R6.5 `Pending`, `ImagePullBackOff`, `CrashLoopBackOff`: har ek ki do aam wajah.
R6.6 Terraform state kya hai, usme kya khatra hai, kahan rakhoge?
R6.7 Drift kya hai aur bina kisi ko bole kaise pakdoge?
R6.8 Ingress ki jagah aaj naye cluster mein kya loge, aur kyun?

## Project 6: Ek App, Do Ghar

**Goal:** `menu` app ke liye dev aur prod ka poora saamaan: Kustomize ke manifests, Terraform ka module, aur ek chowkidaar script jo galat manifest ko PR mein hi rok de.

**Kaise dikhega:**

```text
$ python chowkidaar.py dev prod
dev : 3 cheezein, sab theek
prod: 5 cheezein, sab theek
$ python chowkidaar.py kharab
kharab: Deployment/menu: image par pakka tag nahi
kharab: Deployment/menu: memory limit nahi
kharab: Deployment/menu: readiness nahi
kharab: HorizontalPodAutoscaler nahi hai
kharab: PodDisruptionBudget nahi hai
$ terraform test
Success! 2 passed, 0 failed.
```

**Niyam:**

- Ek `base`, upar `dev` aur `prod`. Koi copy-paste nahi.
- Prod: 3 se 10 pod HPA se (Deployment mein `replicas` nahi), PDB, pakka tag. Dev: 1 pod.
- Har container: memory limit, cpu request, readiness, non-root.
- Chowkidaar `kubectl kustomize` ka **bana hua** YAML jaanche, kachchi file nahi. Galti par exit code 1.
- Terraform module `ghar(env)`: dev chhota, prod bada database. Galat `env` ruk jaye.
- Koi cluster ya cloud nahi chhoona.

**Steps:**

1. `base/`: Deployment, Service, ConfigMap generator.
2. `dev/` aur `prod/` overlay. Prod mein HPA aur PDB, dev mein `replicas: 1`.
3. `chowkidaar.py`: niyam ek-ek chhota function.
4. `kharab/` overlay jaan-boojh kar tod kar saabit karo ki chowkidaar pakadta hai.
5. Terraform module, `validation`, aur do `terraform test`.
6. Sab ko ek `jaanch.sh` mein bandho, jo CI mein chale.

**Extra challenge:** Prod overlay mein `NetworkPolicy` jodo: `menu` tak sirf `gateway` label wale pod pahunchein. Aur chowkidaar mein niyam: prod ka HPA `minReplicas` PDB ke hisaab se kam se kam 2 ho.
