### Q19.1
`run` = image se **naya** container banao aur chalao. `start` = pehle se bana, ruka hua container phir chalao, uski patli parat ke saath. `exec` = **chalte hue** container ke andar ek aur command. Debug mein `exec`, roz ke deploy mein `run` (ya Compose), `start` bahut kam.
### Q19.2
```python
from parat import Container

image = [{"/bin/sh": "..."}, {"/app/.env": "KEY=nakli"}]
c = Container(image)
c.mitao("/app/.env")
print("container ko:", c.padho("/app/.env"))
print("image mein  :", image[1]["/app/.env"])
```
Mitana sirf upar ki parat ka nishaan hai. Isliye Dockerfile mein `COPY .env` aur baad mein `RUN rm .env` se raaz nahi jaata. Chapter 22 mein asli `tar` par yahi dikhta hai.
### Q19.3
1. Do server par alag waqt par pull hua, dono `latest`, dono mein alag code. 2. Rollback kis par? Purana `latest` ab naya ho chuka hai. Aur log mein `latest` padh kar pata nahi chalta kya chal raha tha. Digest ya commit SHA wala tag lo.
### Q19.4
(a) container. (b) VM (ya khaas alag-thalag sandbox): kernel saanjha hona anjaan code ke liye khatra. (c) Windows ka VM. (d) container.
### Q19.5
Data container ki patli parat mein tha, ya ek bina naam wale volume mein jo naye container se nahi juda. Sahi:
```sh norun
docker run -d --name db -v dbdata:/var/lib/postgresql \
  -e POSTGRES_PASSWORD=nakli postgres:18
```
Naam wala volume `dbdata` agli baar bhi wahi milega. Aur volume backup nahi hai, backup alag lo.
### Q20.1
```dockerfile norun
FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ app/
RUN groupadd -g 10001 app && useradd -u 10001 -g app -M app
USER 10001
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```
1. `latest` -> pakka version. 2. `COPY . .` pip se pehle: cache har baar toota. 3. `API_KEY` image mein, use turant badlo bhi. 4. root se chal rahi thi. 5. shell form CMD. 6. `--host 0.0.0.0` nahi tha. `WORKDIR` bhi nahi tha.
### Q20.2
```python
import hashlib

def build(kadam, files, cache):
    chaabi, haal = "", []
    for naam, padhta in kadam:
        saamaan = "".join(files[f] for f in padhta)
        chaabi = hashlib.sha256(
            (chaabi + naam + saamaan).encode()).hexdigest()
        haal.append("cache" if chaabi in cache else "BANAO")
        cache.add(chaabi)
    return haal

achha = [("COPY requirements.txt", ["req"]), ("RUN pip install", []),
         ("COPY app", ["code"])]
cache, files = set(), {"req": "fastapi", "code": "v1"}
build(achha, files, cache)
files["req"] = "fastapi redis"
print(build(achha, files, cache))
```
Teeno. Upar ka kadam badla to neeche sab dobara, chahe code wahi ho.
### Q20.3
```dockerfile norun
# syntax=docker/dockerfile:1
FROM node:24-slim AS build
WORKDIR /src
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm ci
COPY . .
RUN npm run build

FROM nginxinc/nginx-unprivileged:1.30
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /src/dist /usr/share/nginx/html
EXPOSE 8080
```
`nginx-unprivileged` pehle se aam user se chalta hai aur 8080 par sunta hai. Aakhri image mein Node hai hi nahi. Dhyan: Vite ke `VITE_...` variable build ke waqt JS mein chhap jaate hain, unme raaz mat daalo.
### Q20.4
```dockerfile norun
RUN --mount=type=secret,id=pip_token \
    PIP_INDEX_URL="https://x:$(cat /run/secrets/pip_token)@pkg.example/simple" \
    pip install -r requirements.txt
```
```sh norun
docker build --secret id=pip_token,src=./pip_token.txt .
```
Secret sirf us ek `RUN` ke waqt file ki tarah dikhta hai, kisi parat mein nahi likha jata. `ARG` aur `ENV` dono bach jaate hain.
### Q20.5
Pehle `docker history image:tag`: kaunsi parat kitni badi. Aam kaaran: bada base (slim nahi), banane ke auzaar aakhri image mein (multi-stage nahi), `.dockerignore` nahi to `.git` aur `node_modules` andar, apt ya pip ka cache parat mein chhoot gaya.
### Q21.1
```yaml file=compose.worker.yaml
services:
  worker:
    image: ${IMAGE:-dukaan-api:dev}
    command: ["python", "-m", "app.worker"]
    environment:
      REDIS_URL: redis://cache:6379/0
    networks: [andar]
    depends_on:
      cache: {condition: service_healthy}
    healthcheck: {disable: true}
    restart: unless-stopped
```
```vsh
yamllint -d relaxed compose.worker.yaml && echo "YAML theek"
```
Image ka `HEALTHCHECK` port 8000 dekhta hai, worker wahan sunta nahi. Isliye band kiya, warna hamesha `unhealthy`. `docker compose -f compose.yaml -f compose.worker.yaml up` se chalao.
### Q21.2
Container ke andar `localhost` woh khud hai. Database doosre container mein hai, uska naam `db`. `DB_HOST=db` karo. Aur container se container baat mein andar wala port (5432) lagta hai, `ports:` mein likha bahar wala nahi.
### Q21.3
```python
from graphlib import CycleError, TopologicalSorter

def kram(services):
    try:
        return list(TopologicalSorter(services).static_order())
    except CycleError as e:
        return "gol chakkar: " + " - ".join(e.args[1])

print(kram({"api": ["db"], "web": ["api"], "db": []}))
print(kram({"a": ["b"], "b": ["a"]}))
```
Compose khud bhi aisa chakkar mana kar deta hai. Asli ilaaj: do service ek doosre ka intezaar kar rahi hain to shayad woh ek hi service hai, ya beech mein queue chahiye.
### Q21.4

| | Container | Network | Naam wala volume |
|---|---|---|---|
| `stop` | rukta hai, bachta hai | bachta hai | bachta hai |
| `down` | gaya | gaya | bachta hai |
| `down -v` | gaya | gaya | **gaya** |
### Q21.5
```text
1. Docker lagao (Compose saath aata hai)
2. mkdir -p secrets && openssl rand -hex 16 > secrets/db_password.txt
3. docker compose up -d --build --wait
4. http://127.0.0.1:8000/health kholo
5. Sab saaf karna: docker compose down -v (data bhi jayega)
```
Kisi se password maangna pade to README adhoori hai. Dev ka password har koi apna bana le.
### Q22.1
1. `docker inspect -f '{{.State.OOMKilled}}'`. 2. `true` hai to `docker stats` se dekho memory seedhi chadh rahi hai (leak) ya ek jhatke mein (bada kaam). 3. Limit thodi badhao taaki grahak bache, **saath mein** wajah dhoondo: bina had ka cache, poori file memory mein, bahut worker. 4. `false` hai to dekho kaun KILL bhej raha hai: `docker events`, ya stop ke 10 second.
### Q22.2
```python
import signal

def samjhao(code):
    khaas = {0: "kaam poora", 1: "app khud giri, log dekho",
             126: "file mili, chala nahi (chmod +x?)",
             127: "command mili hi nahi"}
    if code in khaas:
        return khaas[code]
    if code > 128:
        try:
            return f"signal {signal.Signals(code - 128).name} se mara"
        except ValueError:
            pass
    return "app ka apna code, uski docs dekho"

for c in (0, 127, 137, 139, 143, 3):
    print(c, samjhao(c))
```
139 = SIGSEGV: kisi C library ne galat memory chhui.
### Q22.3
App apne dabbe ke `127.0.0.1` par sun rahi hai, jahan sirf dabba khud pahunchta hai. `-p` bahar se container ke network card par aata hai. App ko `--host 0.0.0.0` do.
### Q22.4
```python file=raaz.py
import re, sys, tarfile

BURA = re.compile(r"(^|/)(\.env(\..*)?|id_rsa|.*\.pem|.*\.key)$")

def dhoondo(path):
    with tarfile.open(path) as t:
        return [m.name for m in t if m.isfile() and BURA.search(m.name)]

if __name__ == "__main__":
    bura = 0
    for p in sys.argv[1:]:
        for naam in dhoondo(p):
            print(f"{p}: {naam}"); bura = 1
    sys.exit(bura)
```
```sh fail
mkdir -p a b && echo "KEY=nakli" > a/.env && echo hi > a/main.py
touch b/.wh..env
tar -cf parat1.tar -C a .env main.py
tar -cf parat2.tar -C b .wh..env
python3 raaz.py parat1.tar parat2.tar; echo "exit $?"
```
Asli image par: `docker save api:dev -o api.tar`, use kholo, phir andar ki har parat par chalao.
### Q22.5
1. Script ki pehli line (`#!/bin/bash`) jis program ko bulati hai woh image mein nahi, jaise alpine mein bash. 2. File Windows ki line ending (CRLF) ke saath hai, to woh `bash\r` dhoond raha hai. Ilaaj: `#!/bin/sh`, aur `.gitattributes` mein `*.sh text eol=lf`. Teesra kaaran bhi milta hai: program doosre CPU (arm/amd) ya doosri libc ke liye bana hai.
### Q23.1
```python
def chalao(tareeka, n=60):
    line = [0.0, 0.0]            # kitna kaam baaki, second mein
    raftaar = [1.0, 3.0]         # ek request kitne second leti hai
    lambi = 0
    for i in range(n):           # har second ek nayi request
        ginti = [w / r for w, r in zip(line, raftaar)]
        k = i % 2 if tareeka == "round robin" else ginti.index(min(ginti))
        line[k] += raftaar[k]
        lambi = max(lambi, line[k] / raftaar[k])
        line = [max(0, w - 1) for w in line]
    return round(lambi, 1)

for t in ("round robin", "least_conn"):
    print(t, "sabse lambi line:", chalao(t), "request")
```
Round robin andha hai: dheeme ko bhi aadha kaam deta hai, uski line badhti jaati hai. Sab server ek jaise aur request ek jaisi ho to round robin bhi theek hai.
### Q23.2
- 502: app zinda hai? `docker compose ps`, app ka log, port aur naam sahi?
- 503: app ya proxy ne khud mana kiya: rate limit (Nginx ka default 503), health fail, sab copy band.
- 504: app dheemi: slow query, bahar ki API. `proxy_read_timeout` badhana aakhri kadam.
- 413: file badi: `client_max_body_size`.
### Q23.3
```nginx norun
location /admin/ {
    allow 203.0.113.10;
    deny all;
    proxy_pass http://api;
}
```
Aage CDN ya load balancer hai to Nginx ko uska IP dikhega, grahak ka nahi. Pehle `real_ip` sahi karo. Aur IP ki rok login ke **saath** lagti hai, uski jagah nahi.
### Q23.4
```bash file=cert_din.sh
#!/usr/bin/env bash
# cert_din.sh <cert.pem> [kam se kam din]
set -euo pipefail
din="${2:-10}"
if openssl x509 -in "$1" -noout -checkend $((din * 86400)) >/dev/null; then
  echo "theek: $din din se zyada bache"
else
  echo "ALARM: $din din ke andar khatam"; exit 1
fi
```
```sh fail
for d in 5 60; do openssl req -x509 -newkey rsa:2048 -nodes \
  -days $d -subj /CN=nakli -keyout k.pem -out c$d.pem 2>/dev/null; done
bash cert_din.sh c60.pem
bash cert_din.sh c5.pem; echo "exit $?"
```
Asli site par file nahi, bahar se dekho (`openssl s_client`). Renew hua par reload bhool gaye, yeh tabhi pakda jayega.
### Q23.5
App ko har request proxy ke IP se aati dikhti hai, to sab ek hi grahak lagte hain. App ko `X-Forwarded-For` padhna sikhao, par **sirf** jab request apne proxy se aaye (uvicorn mein `--forwarded-allow-ips`). Har kisi ka header maana to hamlavar har baar naya IP likh dega.
### R4.1
Image: band tiffin. Container: khula, khaya ja raha tiffin. Layer: tiffin ke dabbe, ek ke upar ek. Volume: ghar ka fridge, tiffin dhula to bhi khana bacha. Registry: woh dukaan jahan se band tiffin milta hai.
### R4.2
Code roz badalta hai, requirements kabhi-kabhi. Kam badalne wala upar ho to `pip install` cache se aata hai. Ulta kiya to har ek line ke badlaav par sab dobara.
### R4.3
Exec form: app khud PID 1, TERM seedha milta hai, safai karti hai. Shell form: beech mein shell, app ko TERM na mile to 10 second baad KILL, exit 137, aadha kaam kho gaya.
### R4.4
Service ke naam se, `db:5432`. `localhost` har container ka apna alag hai.
### R4.5
137: `OOMKilled` dekho. 127: CMD mein naam aur image ke andar program. 1: `docker logs`.
### R4.6
1. Chaabi turant badlo (sabse pehle). 2. `.dockerignore` mein daalo, dobara build. 3. Purane tag registry se hatao, par maan lo ki kisi ne pull kar li. 4. Chaabi ke use ka log dekho, aur CI mein jaanch jodo (`raaz.py` ya Trivy ka secret scan).
### R4.7
Browser -> DNS -> server ka 443 -> Nginx: TLS yahin khula, yahin tay hua kaunsi `api` copy -> `bahar` network -> `api:8000` -> `andar` network -> `db:5432`. Nginx aur db ek network mein nahi, isliye seedha raasta nahi.
### P4
App. `/health` halka, `/ready` asli jaanch:
```python file=achha/app/main.py
import os
import socket
from contextlib import asynccontextmanager

from fastapi import FastAPI, Response


@asynccontextmanager
async def lifespan(app):
    print("chalu", flush=True)
    yield
    print("safai se band", flush=True)

app = FastAPI(lifespan=lifespan)


def pahunch(naam, port):
    try:
        socket.create_connection((os.getenv(naam, "127.0.0.1"), port),
                                 timeout=1).close()
        return True
    except OSError:
        return False


@app.get("/health")
def health():
    return {"zinda": True}


@app.get("/ready")
def ready(response: Response):
    haal = {"db": pahunch("DB_HOST", int(os.getenv("DB_PORT", "5432"))),
            "cache": pahunch("CACHE_HOST",
                             int(os.getenv("CACHE_PORT", "6379")))}
    if not all(haal.values()):
        response.status_code = 503
    return haal
```
```text file=achha/requirements.txt
fastapi==0.168.4
uvicorn==0.58.0
```
```dockerfile file=achha/Dockerfile
# syntax=docker/dockerfile:1
FROM python:3.14-slim AS build
RUN python -m venv /venv
COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip \
    /venv/bin/pip install -r requirements.txt

FROM python:3.14-slim
ENV PATH=/venv/bin:$PATH PYTHONUNBUFFERED=1
RUN groupadd -g 10001 app && useradd -u 10001 -g app -M app
WORKDIR /app
COPY --from=build /venv /venv
COPY app/ app/
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=15s \
  CMD ["python", "-c", "import urllib.request as u; \
u.urlopen('http://127.0.0.1:8000/health', timeout=2)"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```
```text file=achha/.dockerignore
.git
.env*
secrets
.venv
__pycache__
*.md
```
```yaml file=achha/compose.yaml
name: dukaan
services:
  db:
    image: postgres:18
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    secrets: [db_password]
    volumes: ["dbdata:/var/lib/postgresql"]
    networks: [andar]
    mem_limit: 512m
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "postgres"]
      interval: 5s
      retries: 10
  cache:
    image: redis:8
    networks: [andar]
    mem_limit: 128m
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      retries: 10
  api:
    build: .
    environment: {DB_HOST: db, CACHE_HOST: cache}
    networks: [andar, bahar]
    mem_limit: 256m
    read_only: true
    tmpfs: [/tmp]
    cap_drop: [ALL]
    depends_on:
      db: {condition: service_healthy}
      cache: {condition: service_healthy}
  web:
    image: nginx:1.30
    ports: ["127.0.0.1:8080:80"]
    volumes: ["./nginx.conf:/etc/nginx/conf.d/default.conf:ro"]
    networks: [bahar]
    mem_limit: 64m
    depends_on:
      api: {condition: service_healthy}
networks:
  andar: {internal: true}
  bahar: {}
volumes:
  dbdata: {}
secrets:
  db_password: {file: ./secrets/db_password.txt}
```
```nginx file=achha/nginx.conf
server {
    listen 80;
    location = /ready { return 404; }
    location / {
        proxy_pass http://api:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```
Jaanch script:
```python file=jaanch.py
import json, re, sys
from pathlib import Path

import yaml

RAAZ = re.compile(r"(PASSWORD|SECRET|TOKEN|API_KEY)$", re.I)


def dockerfile(text):
    text = re.sub(r"\\\n", "", text)
    lines = [l.split(None, 1) for l in text.splitlines()
             if l.strip() and not l.startswith("#")]
    stages, base = set(), []
    for k, v in lines:
        if k == "FROM":
            naam = v.split()
            if naam[0] not in stages:
                base.append(naam[0])
            if len(naam) == 3:
                stages.add(naam[2])
    for b in base:
        tag = b.rpartition("/")[2].partition(":")[2]
        if not tag or tag.startswith("latest"):
            yield f"base {b!r} ka version pakka nahi"
    aakhri = max(i for i, (k, _) in enumerate(lines) if k == "FROM")
    hai = {k: v for k, v in lines[aakhri:]}
    if hai.get("USER", "root") in ("root", "0"):
        yield "USER nahi hai, app root se chalegi"
    if "HEALTHCHECK" not in hai:
        yield "HEALTHCHECK nahi hai"
    try:
        json.loads(hai.get("CMD") or hai.get("ENTRYPOINT", "x"))
    except json.JSONDecodeError:
        yield "CMD exec form mein nahi, TERM app tak nahi pahunchega"
    for k, v in lines:
        naam = v.split("=")[0].split()[0]
        if k in ("ENV", "ARG") and RAAZ.search(naam):
            yield f"{k} {naam}: raaz image mein chala jayega"


def compose(text):
    d = yaml.safe_load(text)
    for naam, s in d["services"].items():
        img = s.get("image", "")
        if img and (":" not in img or img.endswith(":latest")):
            yield f"{naam}: image {img!r} ka version pakka nahi"
        if "mem_limit" not in s:
            yield f"{naam}: memory ki had nahi"
        if re.match(r"(postgres|redis|mysql)\b", img):
            if s.get("ports"):
                yield f"{naam}: database ka port bahar khula"
        if re.match(r"(postgres|mysql)\b", img) and not s.get("volumes"):
            yield f"{naam}: volume nahi, data ud jayega"
        if isinstance(s.get("depends_on"), list):
            yield f"{naam}: depends_on tayyar hone ka intezaar nahi karta"
        env = s.get("environment", {})
        if isinstance(env, list):
            env = dict((e + "=").split("=", 1) for e in env)
        for k, v in env.items():
            if RAAZ.search(k) and v and not str(v).startswith("${"):
                yield f"{naam}: {k} seedha likha hai"


def jaancho(folder):
    f = Path(folder)
    for naam, fn in (("Dockerfile", dockerfile), ("compose.yaml", compose)):
        for g in fn((f / naam).read_text()):
            yield f"{naam}: {g}"
    ig = f / ".dockerignore"
    shabd = ig.read_text().split() if ig.exists() else []
    for zaroori in (".git", ".env*"):
        if zaroori not in shabd:
            yield f".dockerignore: {zaroori} nahi hai"


if __name__ == "__main__":
    galti = list(jaancho(sys.argv[1]))
    print("\n".join(galti)
          or "Dockerfile, compose.yaml, .dockerignore: sab theek")
    sys.exit(bool(galti))
```
Bura folder:
```dockerfile file=bura/Dockerfile
FROM python:latest
ENV API_KEY=nakli-abc
COPY . .
RUN pip install -r requirements.txt
CMD uvicorn app.main:app
```
```yaml file=bura/compose.yaml
services:
  db:
    image: postgres
    ports: ["5432:5432"]
    environment: [POSTGRES_PASSWORD=nakli123]
  api:
    build: .
    mem_limit: 256m
    depends_on: [db]
```
```vsh fail
python jaanch.py achha
python jaanch.py bura; echo "exit $?"
```
Jaanch ki jaanch:
```python pytest
import pytest
from jaanch import compose, dockerfile, jaancho

ACHHA = 'FROM a:1\nUSER 5\nHEALTHCHECK CMD x\nCMD ["x"]\n'

def test_folders():
    assert list(jaancho("achha")) == []
    assert len(list(jaancho("bura"))) == 13

@pytest.mark.parametrize("purana, naya, shabd", [
    ("a:1", "a", "version"),
    ("a:1", "localhost:5000/a", "version"),    # port, tag nahi
    ("USER 5\n", "", "USER"),
    ("USER 5", "USER root", "USER"),
    ('["x"]', "x", "exec form"),
])
def test_ek_galti(purana, naya, shabd):
    galti = list(dockerfile(ACHHA.replace(purana, naya)))
    assert len(galti) == 1 and shabd in galti[0]

def test_theek():
    assert list(dockerfile(ACHHA)) == []

def test_env_se_aaya_password():
    y = "services: {a: {build: ., mem_limit: 1g, environment: %s}}"
    assert list(compose(y % '{DB_PASSWORD: "${DB_PASSWORD}"}')) == []
    assert len(list(compose(y % "{DB_PASSWORD: abc}"))) == 1
```
App bina Docker ke, asli uvicorn par:
```vsh fail
cd achha
export DB_PORT=1 CACHE_PORT=1          # wahan koi nahi sunta
uvicorn app.main:app --port 18641 --log-level warning & P=$!
until curl -s -o /dev/null http://127.0.0.1:18641/health; do sleep 0.2; done
curl -s -w ' %{http_code}\n' http://127.0.0.1:18641/health
curl -s -w ' %{http_code}\n' http://127.0.0.1:18641/ready
{ kill -TERM $P; wait $P; } 2>/dev/null; echo "exit $?"
```
Uvicorn ne TERM par pehle `lifespan` ki safai chalayi, phir usi signal se band hua, isliye 143. Yeh aaram wala band hai, 137 nahi.

`/ready` ko nakli database ke saath aur bina:
```python pytest
import socket
from fastapi.testclient import TestClient
from achha.app.main import app

def test_ready(monkeypatch):
    with socket.create_server(("127.0.0.1", 0)) as s:
        khula = str(s.getsockname()[1])
        monkeypatch.setenv("DB_PORT", khula)
        monkeypatch.setenv("CACHE_PORT", khula)
        assert TestClient(app).get("/ready").status_code == 200
    r = TestClient(app).get("/ready")
    assert r.status_code == 503
    assert r.json() == {"db": False, "cache": False}
```
Docker ho to:
```sh norun
mkdir -p secrets && openssl rand -hex 16 > secrets/db_password.txt
docker build --check .
docker compose config -q
docker compose up -d --build --wait
curl -i http://127.0.0.1:8080/health
curl -i http://127.0.0.1:8080/ready         # 404: bahar se band
docker compose stop api                     # log mein "safai se band"
```
- Image yahan **build nahi hui**, kyunki Docker band tha. App, jaanch script aur uske test chale hain. Pehli baar build karo to `docker build --check` se shuru karo.
- `/health` halka rakha. Usme database jodte to database girne par sab `api` copy bhi `unhealthy` ho jaati aur dard badhta.
- `localhost:5000/a` wala test isliye: `:` dekh kar tag samajh lena aam bug hai.
- Yeh script chhoti hai. Bade kaam ke liye **hadolint** aur `docker build --check` hain. Par apni team ke khaas niyam ("har service par memory ki had") tumhari hi script pakdegi.
