### Q29.1
```python
from itertools import count

class Cluster:
    def __init__(self):
        self.pods, self.chahat, self.n = {}, {}, count(1)

    def apply(self, app, image, replicas):
        self.chahat[app] = (image, replicas)

    def ek_kadam(self, app):
        image, chahiye = self.chahat[app]
        naye = [n for n, i in self.pods.items() if i == image]
        purane = [n for n, i in self.pods.items() if i != image]
        if len(naye) + len(purane) > chahiye and purane:
            del self.pods[purane[0]]
            return f"- {purane[0]}"
        if len(naye) < chahiye:
            naam = f"{app}-{next(self.n)}"
            self.pods[naam] = image
            return f"+ {naam} ({image})"

c = Cluster()
for image in ("menu:1", "menu:2"):
    c.apply("menu", image, 3)
    while k := c.ek_kadam("menu"):
        print(k, "| chalte:", len(c.pods))
```
Doosri baar 3 se 4, phir 3, phir 4: kabhi 3 se kam nahi. Yahi `maxSurge: 1, maxUnavailable: 0` hai. Asli mein naye ke **ready** hone ka bhi intezaar hota hai.
### Q29.2
(a) scheduler, (b) kubelet (container runtime se karwata hai), (c) controller manager ka ReplicaSet controller, (d) etcd, jisme sirf API server likhta hai.
### Q29.3
Kal pod badla to IP kisi aur ka ho sakta hai: request fail, ya galat app ko chali jaye. **Service** banao aur naam likho: `http://menu` ya `http://menu.dukaan`. Pod aate-jaate rahenge, naam wahi.
### Q29.4
"Hamare paas ek app hai, ek server aur ek Compose file se chal jayega, aur main use 10 minute mein dobara khada kar sakta hoon. Kubernetes ke upgrade, network, permission sambhalne wala koi nahi hai. Jab 5-6 service ya kai teams hongi tab dobara baat karenge." Image to waise bhi container mein hai, isliye baad mein jaana mushkil nahi hoga.
### Q29.5
```python
class Cluster:
    def __init__(self, nodes):
        self.nodes = {n: True for n in nodes}     # True = naye pod aa sakte
        self.pods = {}
        self.i = 0

    def reconcile(self, chahiye):
        while len(self.pods) < chahiye:
            khule = [n for n, ok in self.nodes.items() if ok]
            if not khule:
                return "Pending"
            self.i += 1
            node = min(khule, key=lambda n: list(self.pods.values()).count(n))
            self.pods[f"menu-{self.i}"] = node
        return dict(self.pods)

    def drain(self, node):
        self.nodes[node] = False                  # cordon
        self.pods = {p: n for p, n in self.pods.items() if n != node}

c = Cluster(["n1", "n2", "n3"])
print(c.reconcile(3))
c.drain("n1")
print(c.reconcile(3))
```
Asli command: `kubectl drain n1 --ignore-daemonsets`, aur kaam ke baad `kubectl uncordon n1`. Asli drain ek-ek pod hatate waqt PDB se ijazat leta hai.
### Q30.1
```yaml file=canary.yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata: {name: menu, namespace: dukaan}
spec:
  parentRefs: [{name: bahar}]
  rules:
    - matches: [{path: {type: PathPrefix, value: /menu}}]
      backendRefs:
        - {name: menu, port: 80, weight: 90}
        - {name: menu-naya, port: 80, weight: 10}
```
Yeh **canary** hai (Chapter 17). Cluster par chalaya nahi, schema se jaancha hai. 10 se 50 se 100 badhane ka faisla error rate dekh kar lo, ya Argo Rollouts / Flagger jaisa tool khud karta hai.
### Q30.2
Liveness probe jaldi poochhne lagta hai: 90 second se pehle hi 3 baar fail, restart, phir se shuru. Ilaaj: `startupProbe` do jiska `periodSeconds x failureThreshold` 90 se kaafi zyada ho, jaise 5 x 36 = 180 second. Liveness ko waise hi tez rehne do. Aur 90 second kyun lagte hain, yeh bhi dekho: migration ya bada download startup mein to nahi?
### Q30.3
```python file=niyam.py
import sys, yaml

def galtiyan(d):
    spec = d["spec"]["template"]["spec"]
    pod_nr = spec.get("securityContext", {}).get("runAsNonRoot")
    for c in spec["containers"]:
        image = c["image"]
        tag = image.rsplit("/", 1)[-1].partition(":")[2]
        if "@sha256:" not in image and tag in ("", "latest"):
            yield f"{c['name']}: pakka tag nahi ({image})"
        if not c.get("resources", {}).get("limits", {}).get("memory"):
            yield f"{c['name']}: memory limit nahi"
        if "readinessProbe" not in c:
            yield f"{c['name']}: readiness nahi"
        if not c.get("securityContext", {}).get("runAsNonRoot", pod_nr):
            yield f"{c['name']}: root se chal sakta hai"

mile = [g for d in yaml.safe_load_all(open(sys.argv[1]))
        if d["kind"] == "Deployment" for g in galtiyan(d)]
print("\n".join(mile) or "sab theek")
sys.exit(bool(mile))
```
```yaml file=kharab.yaml
kind: Deployment
spec:
  template:
    spec:
      containers:
        - {name: menu, image: "localhost:5000/menu"}
```
```vsh fail
python niyam.py kharab.yaml
```
`localhost:5000/menu` mein colon port ka hai, tag ka nahi. Isliye pehle `/` ke baad ka hissa liya. Asli team mein yahi kaam **Kyverno** ya **OPA Gatekeeper** cluster ke darwaze par bhi karte hain.
### Q30.4
ConfigMap: LOG_LEVEL, public URL, feature flag. Secret: DB password, JWT ki private chaabi. Feature flag jo baar-baar badalna ho woh ConfigMap mein bhi nahi, flag tool mein (Chapter 41).
### Q30.5
Scheduler sirf **request** dekhta hai: `2000 // 300 = 6` pod. Sab ek saath 1000m maangein to 6000m chahiye, hain 2000m. Koi marega nahi, sabko request ke hisaab se baant kar milega, sab **dheeme**. Memory hoti to baat alag thi: wahan pod maare jaate.
### Q31.1
```python
import math

def hpa(pods, naap, chahat):
    r = naap / chahat
    return pods if abs(r - 1) <= 0.1 else math.ceil(pods * r)

print(hpa(4, 90, 50), hpa(4, 53, 50))
```
`4 * 90/50 = 7.2`, upar gol 8. 53 par farak 6% hai, 10% ki dheel ke andar, isliye 4 hi.
### Q31.2
Ek hataya, bacha 1. Yaani aadhi taakat. 100% bojh hai to woh ek bhi baith jayega. Lo: `maxSurge: 1, maxUnavailable: 0`, aur 100% bojh par waise bhi 3 pod chahiye, kyunki ek kabhi bhi mar sakta hai.
### Q31.3
```yaml file=base/deploy.yaml
apiVersion: apps/v1
kind: Deployment
metadata: {name: menu}
spec:
  selector: {matchLabels: {app: menu}}
  template:
    metadata: {labels: {app: menu}}
    spec:
      containers:
        - name: menu
          image: registry.example/menu
          envFrom: [{configMapRef: {name: menu}}]
```
```yaml file=base/kustomization.yaml
resources: [deploy.yaml]
configMapGenerator:
  - {name: menu, literals: [LOG_LEVEL=info]}
```
```yaml file=dev/kustomization.yaml
namespace: dukaan-dev
resources: [../base]
images: [{name: registry.example/menu, newTag: dev}]
replicas: [{name: menu, count: 1}]
configMapGenerator:
  - {name: menu, behavior: merge, literals: [LOG_LEVEL=debug]}
```
```sh
kubectl kustomize dev | grep -E "LOG_LEVEL|namespace|replicas|image:"
```
### Q31.4
1. `kubectl describe pod X`: Events aur "Last State". Exit code 137 to memory, 1 to app ki galti.
2. `kubectl logs X --previous`: marne se pehle aakhri baat. Zyada tar jawab yahin.
3. `kubectl get pod X -o yaml`: env, ConfigMap/Secret ka naam sahi hai?
4. `kubectl rollout history deploy/menu`: abhi kuch badla? Haan to `rollout undo` pehle, jaanch baad mein.
### Q31.5
(a) DaemonSet, (b) Deployment, (c) Job (pipeline mein deploy se pehle, uske pass hone par hi aage), (d) CronJob, (e) StatefulSet, ya behtar: us software ka operator, ya managed Kafka.
### Q32.1
```hcl file=main.tf
variable "replicas" {
  type    = number
  default = 2
  validation {
    condition     = var.replicas >= 1 && var.replicas <= 5
    error_message = "replicas 1 se 5 ke beech do."
  }
}
output "replicas" {
  value = var.replicas
}
```
```sh
export CHECKPOINT_DISABLE=1
terraform init -no-color > /dev/null
terraform plan -no-color -var replicas=3 | grep "replicas ="
terraform plan -no-color -var replicas=9 2>&1 | grep -E "Error|beech"
```
### Q32.2
1. **Apply mat karo.** Plan mein dhoondo kis khaane ke aage `# forces replacement` likha hai.
2. Woh badlaav hatao, ya raasta badlo: naya database banao, data le jao, phir purana hatao. Sirf naam badla ho to `moved`.
3. Taaza backup lo aur restore karke dekho. Resource par `prevent_destroy = true` aur cloud ki "deletion protection" chalu karo, taaki agli baar machine khud roke.
### Q32.3
```hcl file=count.tf
variable "log" {
  type    = list(string)
  default = ["a", "b", "c"]
}
resource "terraform_data" "ginti" {
  count = length(var.log)
  input = var.log[count.index]
}
resource "terraform_data" "naam" {
  for_each = toset(var.log)
  input    = each.key
}
```
```sh
export CHECKPOINT_DISABLE=1
terraform init -no-color > /dev/null
terraform apply -no-color -auto-approve > /dev/null
terraform plan -no-color -var 'log=["b","c"]' | grep -E "^  # t|~ input|^Plan"
```
`count` mein `a` hatane par number 0 `a` se `b` ho gaya, 1 `b` se `c`, aur 2 gaya: teeno ko chheda. `for_each` mein sirf `naam["a"]` gaya. Asli server hote to bina wajah do aur badalte.
### Q32.4
Dono ke paas alag diary. Doosre ko pata nahi pehle ne kya banaya: dobara banayega, ya mitayega. Ilaaj: remote state (S3 + `use_lockfile`, versioning chalu), aur apply sirf CI se, laptop se nahi.
### Q32.5
1. PR khula: `fmt -check`, `validate`, `terraform test`, phir `plan`. Cloud role: **sirf padhne** wala, OIDC se (Chapter 15), koi rakhi hui chaabi nahi. Plan PR par comment.
2. Insaan plan padhe, khaas kar `destroy`.
3. Merge: `prod` environment ki manzoori, phir **likhne** wala role, naya `plan -out` aur usi ka `apply`.
4. `concurrency` ek hi, taaki do apply ek saath nahi. State par taala.
5. Roz raat `plan -detailed-exitcode`: 2 aaya to drift ka ticket.

Fork se aaye PR ko cloud role kabhi mat do. `plan` bhi code chala sakta hai.
### R6.1
Chahat likho, asal dekho, farak theek karo, phir se. Kubernetes mein controllers, Terraform mein plan/apply. Bada farak: Kubernetes **lagataar** milata rehta hai, Terraform sirf jab tum chalao. Isliye Terraform mein drift chhupa reh sakta hai.
### R6.2
Startup: khul gaye? tab tak baaki do chup. Readiness: grahak bhejun? nahi to Service se hatao. Liveness: atka? to restart. Database sirf readiness mein, liveness mein kabhi nahi.
### R6.3
Request = scheduler itni jagah pakki maanta hai. Limit = had. CPU had par dheema (throttle), memory had par maara jata hai (OOMKilled, 137).
### R6.4
Grahak ko kuch nahi dikha: purane pod hate hi nahi. Ab `kubectl rollout undo` (ya git mein revert, GitOps ho to), phir `describe` aur `logs` se wajah. Kubernetes khud wapas nahi jata.
### R6.5
Pending: cpu/memory ki jagah nahi, ya disk (PVC) nahi mili. ImagePullBackOff: tag galat, ya private registry ki chaabi nahi. CrashLoopBackOff: env/secret gayab, ya app ka apna error (database ka pata galat).
### R6.6
File ka naam aur asli cheez ka jodna. Usme password khule ho sakte hain. Remote, encrypted, versioned, taale wali jagah. Git mein kabhi nahi.
### R6.7
Kisi ne haath se badla, file aur sach alag. Roz `terraform plan -detailed-exitcode` CI mein, exit `2` par alarm.
### R6.8
Gateway API. Ingress API jam chuki hai, naya kuch nahi aayega, aur ingress-nginx controller band ho gaya. Gateway API mein canary ka wazan, aur platform/app team ka kaam alag, dono andar hi hain.
### P6
```yaml file=base/app.yaml
apiVersion: apps/v1
kind: Deployment
metadata: {name: menu}
spec:
  selector: {matchLabels: {app: menu}}
  template:
    metadata: {labels: {app: menu}}
    spec:
      securityContext: {runAsNonRoot: true, runAsUser: 10001}
      containers:
        - name: menu
          image: registry.example/menu
          ports: [{name: http, containerPort: 8000}]
          envFrom: [{configMapRef: {name: menu}}]
          readinessProbe: {httpGet: {path: /readyz, port: http}}
          resources:
            requests: {cpu: 100m, memory: 128Mi}
            limits: {memory: 256Mi}
---
apiVersion: v1
kind: Service
metadata: {name: menu}
spec:
  selector: {app: menu}
  ports: [{port: 80, targetPort: http}]
```
```yaml file=base/kustomization.yaml
resources: [app.yaml]
configMapGenerator:
  - {name: menu, literals: [LOG_LEVEL=info]}
```
```yaml file=dev/kustomization.yaml
namespace: dukaan-dev
resources: [../base]
images: [{name: registry.example/menu, newTag: dev-41c9}]
replicas: [{name: menu, count: 1}]
```
```yaml file=prod/badhna.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata: {name: menu}
spec:
  scaleTargetRef: {apiVersion: apps/v1, kind: Deployment, name: menu}
  minReplicas: 3
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target: {type: Utilization, averageUtilization: 70}
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata: {name: menu}
spec:
  maxUnavailable: 1
  selector: {matchLabels: {app: menu}}
```
```yaml file=prod/kustomization.yaml
namespace: dukaan-prod
resources: [../base, badhna.yaml]
images: [{name: registry.example/menu, newTag: 1.4.2}]
```
```yaml file=kharab/kustomization.yaml
resources: [../base]
patches:
  - target: {kind: Deployment}
    patch: |-
      - {op: remove, path: /spec/template/spec/containers/0/resources/limits}
      - {op: remove, path: /spec/template/spec/containers/0/readinessProbe}
```
```python file=chowkidaar.py
import os, subprocess, sys
import yaml

def banao(ghar):
    p = subprocess.run(["kubectl", "kustomize", ghar], text=True,
                       capture_output=True, check=True,
                       env=os.environ | {"KUBECONFIG": os.devnull})
    return list(yaml.safe_load_all(p.stdout))

def container(docs):
    for d in docs:
        if d["kind"] != "Deployment":
            continue
        naam, spec = f"Deployment/{d['metadata']['name']}", \
            d["spec"]["template"]["spec"]
        if not spec.get("securityContext", {}).get("runAsNonRoot"):
            yield f"{naam}: non-root nahi"
        for c in spec["containers"]:
            tag = c["image"].rsplit("/", 1)[-1].partition(":")[2]
            res = c.get("resources", {})
            if tag in ("", "latest"):
                yield f"{naam}: image par pakka tag nahi"
            if "memory" not in res.get("limits", {}):
                yield f"{naam}: memory limit nahi"
            if "cpu" not in res.get("requests", {}):
                yield f"{naam}: cpu request nahi"
            if "readinessProbe" not in c:
                yield f"{naam}: readiness nahi"

def bada_ghar(docs):
    """Jo dev nahi hai usme HPA aur PDB chahiye, haath ki ginti nahi."""
    kinds = {d["kind"] for d in docs}
    for k in ("HorizontalPodAutoscaler", "PodDisruptionBudget"):
        if k not in kinds:
            yield f"{k} nahi hai"
    if "HorizontalPodAutoscaler" in kinds and any(
            d["kind"] == "Deployment" and "replicas" in d["spec"]
            for d in docs):
        yield "HPA hai to Deployment mein replicas mat likho"

kharab = False
for ghar in sys.argv[1:]:
    docs = banao(ghar)
    galti = [*container(docs), *(bada_ghar(docs) if ghar != "dev" else [])]
    for g in galti:
        print(f"{ghar}: {g}")
    if not galti:
        print(f"{ghar:<4}: {len(docs)} cheezein, sab theek")
    kharab |= bool(galti)
sys.exit(kharab)
```
```vsh
python chowkidaar.py dev prod
```
```vsh fail
python chowkidaar.py kharab
```
Ab Terraform:
```hcl file=infra/main.tf
variable "env" {
  type = string
  validation {
    condition     = contains(["dev", "prod"], var.env)
    error_message = "env sirf dev ya prod."
  }
}

locals {
  size = {
    dev  = { cpu = 1, copy = 0, backup_din = 1 }
    prod = { cpu = 4, copy = 1, backup_din = 30 }
  }[var.env]
}

resource "terraform_data" "db" { # asli: aws_db_instance
  input = merge(local.size, { naam = "${var.env}-menu-db" })
}

output "db" {
  value = local.size
}
```
```hcl file=infra/ghar.tftest.hcl
run "prod_bada_hai" {
  command = plan
  variables {
    env = "prod"
  }
  assert {
    condition     = output.db.copy >= 1 && output.db.backup_din >= 7
    error_message = "prod mein replica aur 7 din ka backup chahiye"
  }
}

run "galat_env" {
  command = plan
  variables {
    env = "production"
  }
  expect_failures = [var.env]
}
```
```bash file=jaanch.sh
set -euo pipefail
python chowkidaar.py dev prod
export CHECKPOINT_DISABLE=1
cd infra
terraform init -no-color > /dev/null
terraform fmt -check
terraform validate -no-color
terraform test -no-color | tail -1
```
```vsh
bash jaanch.sh
```
Manifests `kubectl` ne sach mein bana kar diye, par cluster par nahi chale. CI mein iske baad `kubeconform`, aur staging cluster par `kubectl apply --dry-run=server` bhi rakho: woh asli API server se poochhta hai.

**Extra:** NetworkPolicy mein `podSelector: {matchLabels: {app: menu}}`, `policyTypes: [Ingress]` aur `ingress.from` mein `gateway` label. Dhyan: network plugin ise support kare tabhi asar hota hai, warna chupchaap kuch nahi hota.
