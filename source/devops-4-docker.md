# Part 4: Docker

## 19. Container kya hai: tiffin, ghar nahi

### Kahani
Riya ko office mein ghar ka khana chahiye. Tareeka ek: poora kitchen office le jao, gas aur fridge samet. Tareeka do: tiffin. Khana, chammach, achaar, sab dabbe mein, par bijli-paani office ka. **Virtual machine** poora kitchen hai. **Container** tiffin hai. Aur "mere ghar par to achha bana tha" wali bahas khatam, kyunki dabba wahi hai.

### Matlab kya hai
- **Image** = band dabba, badalta nahi. App + uski library + chhota Linux ka saamaan.
- **Container** = us image se chalta hua ek process. Ek image se 10 container ban sakte hain.
- **Layer** = image parat-dar-parat banti hai. Har parat ek hash, same parat dobara download nahi hoti.
- **Registry** = image ka godaam: Docker Hub, GHCR, AWS ECR.
- **Tag** = naam ki parchi (`api:1.4`), khisak sakti hai. **Digest** = `sha256:...`, kabhi nahi badalta.
- **Volume** = container ke bahar rakha data. Container mita, data bacha.

| | VM | Container |
|---|---|---|
| Andar kya | poora OS, apna kernel | app aur uski files, **kernel host ka** |
| Shuru hone mein | aam taur par kuch der | aam taur par bahut jaldi |
| Size | GB | MB se kuch sau MB |
| Deewar | mazboot | patli, kernel saanjha |
| Kab | alag OS, anjaan log ka code | apni app |

Container jaadu nahi hai. Linux ke do purane auzaar hain: **namespace** (process ko sirf apni duniya dikhe: apni files, apna network, apne PID) aur **cgroup** (kitna CPU, kitni memory). Mac aur Windows par Docker chupke se ek chhota Linux VM chalata hai.

### Code
Docker is kitaab ke computer par band tha, isliye Docker ki commands ka output nahi dikhaya. Khud chalao. **Zindagi ka chakkar:**

```sh norun
docker pull nginx:1.30                 # image laao
docker run -d --name web -p 127.0.0.1:8080:80 nginx:1.30
docker ps                              # chalte hue
docker ps -a                           # ruke hue bhi
docker logs -f web                     # uski baatein
docker exec -it web sh                 # andar jao
docker stop web                        # TERM, 10 second, phir KILL
docker start web
docker rm web                          # mitao (volume bachta hai)
docker run --rm -it python:3.14-slim python     # kaam khatam, dabba gayab
```

Image aur safai:

```sh norun
docker build -t api:dev .
docker history api:dev                 # kaunsi parat kitni badi
docker image ls
docker tag api:dev ghcr.io/dukaan/api:1.4.0
docker push ghcr.io/dukaan/api:1.4.0
docker system df                       # disk kisne khayi
docker image prune                     # bina naam wali images hatao
docker volume create dbdata            # data ka ghar
```

Ab layer ka idea **khud banate hain**. Har parat ek dictionary, upar wali jeet jati hai:

```python lib=parat.py
import hashlib, json

def digest(parat):
    return hashlib.sha256(
        json.dumps(parat, sort_keys=True).encode()).hexdigest()[:8]

MITA = None                      # "yeh file hati hui dikhe" ka nishaan

class Container:
    def __init__(self, image):
        self.image = image       # neeche ki paratein, sirf padhne ko
        self.upar = {}           # patli likhne wali parat, sirf iski

    def padho(self, path):
        for parat in [self.upar, *reversed(self.image)]:
            if path in parat:
                return parat[path]
        return None

    def likho(self, path, text):
        self.upar[path] = text   # copy-on-write: neeche wala waisa hi

    def mitao(self, path):
        self.upar[path] = MITA
```

```python
from parat import Container, digest

debian = {"/etc/os": "debian", "/bin/sh": "..."}
python = {"/usr/bin/python": "3.14"}
api = [debian, python, {"/app/main.py": "api v1"}]
kaam = [debian, python, {"/app/main.py": "worker v1"}]
print("api   ", [digest(p) for p in api])
print("worker", [digest(p) for p in kaam])
godaam = {digest(p) for p in api + kaam}
print("godaam mein paratein:", len(godaam), "(6 nahi)")

a, b = Container(api), Container(api)
a.likho("/app/main.py", "HACKED")
a.likho("/data/order.txt", "50 dosa")
print("a:", a.padho("/app/main.py"), "| b:", b.padho("/app/main.py"))
a = Container(api)                       # docker rm, phir docker run
print("naya a:", a.padho("/app/main.py"), "| order:",
      a.padho("/data/order.txt"))
```

### Line by line
- `api` aur `worker` ki pehli do paratein same hain, hash same, isliye godaam mein 4 paratein, 6 nahi. Isiliye doosri app ka download chhota hota hai.
- `a` ne file badli to sirf uski apni patli parat badli. `b` aur image waise ke waise.
- Container dobara bana to order **gayab**. Isliye database ka data hamesha **volume** mein: `-v dbdata:/var/lib/postgresql`.
- `-p 127.0.0.1:8080:80` = mere computer ka 8080, container ke 80 par. `127.0.0.1` na likho to Docker **sab network** par khol deta hai, aur server par `ufw` jaisi firewall ke niyam ko aksar baipass kar jata hai.
- `docker stop` pehle TERM bhejta hai (Chapter 2). App 10 second mein safai kare.

**Teen tarah ki jagah:** *volume* (Docker sambhale, database ke liye), *bind mount* (`-v ./src:/app/src`, tumhara folder, development ke liye), *tmpfs* (memory mein, restart par saaf).

### Galti mat karna
- Container ke andar jaakar haath se cheez badalna. Agli baar naya dabba aayega, tumhara badlaav gayab. Dockerfile badlo.
- Ek container mein database, app, nginx sab. Ek container, ek kaam.
- `docker system prune -a --volumes` bina padhe. Isme data bhi ja sakta hai.
- `latest` ko "sabse naya" samajhna. Woh bas ek naam hai, jo default mein lagta hai.

### Yaad rakho
Image band dabba, container chalta dabba, data volume mein. Kernel sabka ek.

### Practice
Q19.1 `docker run`, `start`, `exec` mein kya farak hai? Har ek kab?
Q19.2 `parat.py` mein ek file neeche ki parat se `mitao` karo. Dikhao ki container ko nahi dikhti par image mein abhi bhi hai. Iska suraksha wala matlab?
Q19.3 Tag aur digest: production mein `api:latest` likhne se kaunsi do musibatein?
Q19.4 VM ya container: (a) apni 5 Python app, (b) anjaan students ka bheja code chalana, (c) Windows ki purani app, (d) ek raat ka job.
Q19.5 Postgres container ko `docker rm` kiya, naya chalaya, data gayab. Kyun? Sahi command likho.

## 20. Achhi Dockerfile

### Kahani
Dadi ladoo ka parcel bhejti hain. Pehli baar kadhai, chulha, besan ka khaali packet, sab dabbe mein daal diya: 12 kilo. Doosri baar kitchen mein banaya, sirf ladoo dabbe mein: 1 kilo. Yahi **multi-stage build** hai: banane ka saamaan alag, bhejne ka saamaan alag.

### Matlab kya hai
- **Dockerfile** = dabba banane ki recipe. Har line ek kadam.
- **Layer cache** = jo kadam aur uska saamaan nahi badla, woh dobara nahi banta. Ek kadam badla to **uske neeche sab** dobara.
- **Multi-stage** = `FROM` do baar. Pehla banata hai, doosra sirf nateeja uthata hai.
- **.dockerignore** = kaunsi files builder ko bhejni hi nahi.
- **Non-root** = app aam user se chale, root se nahi.
- **HEALTHCHECK** = Docker khud poochhta rahe "theek ho?".

### Code
**Python (FastAPI):**

```dockerfile file=Dockerfile
# syntax=docker/dockerfile:1
FROM python:3.14-slim AS build
RUN python -m venv /venv
COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip \
    /venv/bin/pip install -r requirements.txt

FROM python:3.14-slim
ENV PATH=/venv/bin:$PATH PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN groupadd -g 10001 app && useradd -u 10001 -g app -M app
WORKDIR /app
COPY --from=build /venv /venv
COPY app/ app/
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=20s \
  CMD ["python", "-c", "import urllib.request as u; \
u.urlopen('http://127.0.0.1:8000/health', timeout=2)"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```text file=.dockerignore
.git
.env*
.venv
node_modules
__pycache__
tests
*.md
```

**Node (TypeScript):**

```dockerfile norun
# syntax=docker/dockerfile:1
FROM node:24-slim AS build
WORKDIR /src
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm ci
COPY . .
RUN npm run build && npm prune --omit=dev

FROM node:24-slim
ENV NODE_ENV=production
WORKDIR /app
COPY --from=build /src/node_modules node_modules
COPY --from=build /src/dist dist
COPY package.json .
USER node
EXPOSE 3000
CMD ["node", "dist/server.js"]
```

**Java (Spring Boot):** banane ko JDK chahiye, chalane ko sirf JRE:

```dockerfile norun
# syntax=docker/dockerfile:1
FROM eclipse-temurin:25-jdk-noble AS build
WORKDIR /src
COPY mvnw pom.xml ./
COPY .mvn .mvn
RUN --mount=type=cache,target=/root/.m2 ./mvnw -q dependency:resolve
COPY src src
RUN --mount=type=cache,target=/root/.m2 ./mvnw -q package -DskipTests

FROM eclipse-temurin:25-jre-noble
RUN groupadd -g 10001 app && useradd -u 10001 -g app -M app
WORKDIR /app
COPY --from=build /src/target/*.jar app.jar
USER 10001
EXPOSE 8080
CMD ["java", "-XX:MaxRAMPercentage=75", "-jar", "app.jar"]
```

Teeno sirf padh kar aur docs se mila kar likhi hain, yahan build nahi hui. Tum `docker build --check .` se build kiye bina galti dhoondh sakte ho.

**Layer cache ka kram** kyun zaroori hai, yeh chala kar dekho:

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

bura = [("COPY . .", ["req", "code"]), ("RUN pip install", [])]
achha = [("COPY requirements.txt", ["req"]), ("RUN pip install", []),
         ("COPY app", ["code"])]
for naam, kadam in [("bura", bura), ("achha", achha)]:
    cache, files = set(), {"req": "fastapi", "code": "v1"}
    print(naam, "pehli baar", build(kadam, files, cache))
    files["code"] = "v2"                       # sirf code badla
    print(naam, "code badla", build(kadam, files, cache))
```

**Signal ka jaal.** `docker stop` TERM **pehle process** (PID 1) ko bhejta hai. Beech mein shell baitha ho to app ko khabar nahi milti:

```python file=app.py
import signal, sys, time

def band(*_):
    print("order save kiye, safai se band", flush=True)
    sys.exit(0)

signal.signal(signal.SIGTERM, band)
print("chalu", flush=True)
open("chalu.txt", "w").close()
time.sleep(3)
```

```sh fail
printf 'python3 app.py\necho khatam\n' > bura.sh
printf 'exec python3 app.py\n' > achha.sh
ruko() { until [ -f chalu.txt ]; do sleep 0.1; done; rm chalu.txt; }
band() { { kill -TERM $1; wait $1; } 2>/dev/null; echo "exit $?"; }
bash bura.sh & ruko; band $!
bash achha.sh & ruko; band $!
```

### Line by line
- `# syntax=docker/dockerfile:1`: Dockerfile ki bhasha ka naya version, `--mount` jaisi suvidha ke liye.
- `requirements.txt` pehle, code baad mein. Bure kram mein ek line badalne par `pip install` dobara. Achhe mein sirf aakhri kadam.
- `--mount=type=cache`: pip ka download folder build ke beech bacha rahe, par image mein na jaye.
- `USER 10001`: number likha, naam nahi, kyunki Kubernetes number se hi pakka karta hai ki root nahi hai.
- `0.0.0.0`: container ke bahar se pahunch ke liye. `127.0.0.1` likha to app sirf apne dabbe ke andar sunegi (Chapter 22).
- `EXPOSE` kuch kholta nahi, bas likh kar batata hai.
- `HEALTHCHECK`: 3 baar lagataar fail to `unhealthy`. Docker **akela** ise dekh kar restart nahi karta, Compose aur Swarm iska haal dekhte hain. Kubernetes ise dekhta hi nahi, uske apne probe hain (Chapter 30).
- `CMD [...]` list wala roop (**exec form**) seedha process chalata hai. `CMD uvicorn ...` (**shell form**) `sh -c` ke andar.
- Signal: `bura.sh` mein TERM shell ko laga, app ko pata hi nahi chala, "safai" wali line nahi chhapi. `exec` ne shell ko app se **badal** diya, to app ne khud safai ki. Container mein haal aur bura: PID 1 bani shell TERM ko aksar an-suna karti hai, Docker 10 second rukta hai, phir KILL (137).
- `MaxRAMPercentage=75`: Java container ki memory ka 75% heap ke liye le, baaki thread waghera ke liye chhode.

**Image chhoti kaise?** `slim` base, multi-stage, `.dockerignore`, aur `apt-get install --no-install-recommends ... && rm -rf /var/lib/apt/lists/*` **ek hi RUN** mein. `alpine` aur chhota hai, par uska libc alag (musl) hai, kuch Python package dikkat dete hain. Pehle `slim`. **Distroless** mein shell bhi nahi hota: surakshit, par debug mushkil.

**Base ko pakka karna:** `FROM python:3.14-slim@sha256:...`. Phir Dependabot use naya karta rahe. Digest pin kiya aur kabhi badla nahi, to purane chhed bhi pakke.

### Galti mat karna
- `COPY . .` bina `.dockerignore` ke. `.env` aur `.git` dabbe mein chale gaye.
- `RUN apt-get update` alag aur `install` alag. Purana cache mila to purani list se install.
- `ARG DB_PASSWORD`. Build argument `docker history` mein dikh jata hai. `--mount=type=secret` lo.
- Ek container mein `alembic upgrade && uvicorn`. Migration alag kadam hai (Chapter 16).

### Yaad rakho
Kam badalne wala upar, zyada badalne wala neeche. Banane ka saamaan pehle stage mein chhodo. Root mat bano.

### Practice
Q20.1 Yeh Dockerfile theek karo, 6 galtiyan: `FROM python:latest`, `COPY . .`, `RUN pip install -r requirements.txt`, `ENV API_KEY=abc123`, `EXPOSE 8000`, `CMD uvicorn app.main:app`.
Q20.2 Cache wale code mein `achha` recipe par `req` badlo. Kaunse kadam dobara? Pehle socho, phir chalao.
Q20.3 React ki site (Vite) ke liye multi-stage Dockerfile likho jo aakhir mein sirf Nginx aur `dist` rakhe, non-root.
Q20.4 Build ke waqt private package ke liye token chahiye. Image mein kahin na bache, aisa kaise?
Q20.5 Image 1.4 GB hai. Kaunsi command pehle, aur chaar sabse aam kaaran?

## 21. Compose: poora app ek command mein

### Kahani
Shaadi mein event manager ke paas ek kaagaz hota hai: tent pehle, phir halwai, halwai tayyar ho tab waiter, mehmaan sabse baad. Kaun kisse baat karega, saamaan kahan rahega, sab us par. **Compose** file wahi kaagaz hai, tumhare containers ke liye.

### Matlab kya hai
- **Service** = ek tarah ka container (api, db, cache).
- **Network** = service ek doosre ko **naam** se bulate hain: `db:5432`.
- **Volume** = data jo container ke baad bhi rahe.
- **depends_on** + **healthcheck** = "db shuru hua" nahi, "db **tayyar** hai" tab api chalao.
- **Override file** = dev ke liye alag, prod ke liye alag, common ek jagah.

### Code
Common file. `version:` likhna ab purana hai, mat likho:

```yaml file=compose.yaml
name: dukaan

services:
  db:
    image: postgres:18
    environment:
      POSTGRES_USER: dukaan
      POSTGRES_DB: dukaan
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    secrets: [db_password]
    volumes:
      - dbdata:/var/lib/postgresql
    networks: [andar]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER}"]
      interval: 5s
      timeout: 3s
      retries: 10
    restart: unless-stopped

  cache:
    image: redis:8
    networks: [andar]
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 3s
      retries: 10
    restart: unless-stopped

  migrate:
    image: ${IMAGE:-dukaan-api:dev}
    command: ["python", "-m", "app.migrate"]
    environment: &api_env
      DB_HOST: db
      DB_PASSWORD_FILE: /run/secrets/db_password
      REDIS_URL: redis://cache:6379/0
    secrets: [db_password]
    networks: [andar]
    depends_on:
      db: {condition: service_healthy}

  api:
    image: ${IMAGE:-dukaan-api:dev}
    environment: *api_env
    secrets: [db_password]
    networks: [andar, bahar]
    depends_on:
      db: {condition: service_healthy}
      cache: {condition: service_healthy}
      migrate: {condition: service_completed_successfully}
    restart: unless-stopped

networks:
  andar: {internal: true}
  bahar: {}

volumes:
  dbdata: {}

secrets:
  db_password:
    file: ./secrets/db_password.txt
```

Dev ke liye `compose.override.yaml`. Yeh naam ho to Compose ise **apne aap** jod leta hai:

```yaml file=compose.override.yaml
services:
  migrate:
    build: .
  api:
    build: .
    command: ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--reload"]
    ports: ["127.0.0.1:8000:8000"]
    develop:
      watch:
        - {action: sync, path: ./app, target: /app/app}
        - {action: rebuild, path: requirements.txt}
```

Prod ke liye alag:

```yaml file=compose.prod.yaml
services:
  api:
    image: ${IMAGE:?production mein IMAGE batao}
    read_only: true
    tmpfs: [/tmp]
    cap_drop: [ALL]
    mem_limit: 512m
    cpus: 1.0
    logging:
      driver: local
      options: {max-size: 10m, max-file: "3"}
  web:
    image: nginx:1.30
    ports: ["80:80", "443:443"]
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf:ro
      - ./tls:/etc/tls:ro
    networks: [bahar]
    depends_on:
      api: {condition: service_healthy}
    restart: unless-stopped
```

Roz ki commands:

```sh norun
docker compose up -d --build           # dev, override apne aap
docker compose watch                   # code badlo, container mein pahunche
docker compose ps
docker compose logs -f api
docker compose exec db psql -U dukaan
docker compose down                    # container hatao, data rahe
docker compose down -v                 # data bhi gaya! soch kar
docker compose config                  # sab jod kar aakhri file dikhao
# production:
docker compose -f compose.yaml -f compose.prod.yaml up -d --wait
```

Shuru hone ka **kram** file se khud nikaalte hain, aur dekhte hain kaun kisse baat kar sakta hai:

```vsh
yamllint -d relaxed compose.yaml && echo "YAML theek"
```

```python
from graphlib import TopologicalSorter
import yaml

s = {}
for f in ("compose.yaml", "compose.prod.yaml"):
    for naam, d in yaml.safe_load(open(f))["services"].items():
        s[naam] = {**s.get(naam, {}), **d}

ts = TopologicalSorter({n: d.get("depends_on", {}) for n, d in s.items()})
ts.prepare()
lehar = 1
while ts.is_active():
    ab = sorted(ts.get_ready())
    print(f"lehar {lehar}: {', '.join(ab)}")
    ts.done(*ab); lehar += 1

for a, b in [("web", "api"), ("api", "db"), ("web", "db")]:
    saanjha = set(s[a]["networks"]) & set(s[b]["networks"])
    print(f"{a} -> {b}:", "haan" if saanjha else "nahi, raasta hi nahi")
```

### Line by line
- `db:5432`: container ke andar `localhost` matlab **wahi container**. Doosri service ko uske naam se bulao. Yeh sabse aam galti hai.
- `$${POSTGRES_USER}`: do dollar, taaki Compose use na khole, container ka shell khole.
- `POSTGRES_PASSWORD_FILE`: password env mein nahi, `/run/secrets/` ki file mein. `secrets/` folder `.gitignore` aur `.dockerignore` mein daalo.
- Postgres 18 ki image mein volume `/var/lib/postgresql` par lagta hai. 17 aur pehle `/var/lib/postgresql/data` tha. Purani blog se copy kiya to data gadbad.
- `internal: true`: is network se bahar internet nahi. `web` seedha `db` tak pahunch hi nahi sakta, code ne dikhaya.
- `migrate` ek baar chalta hai aur khatam. `service_completed_successfully` uska intezaar karta hai. Fail hua to `api` uthta hi nahi.
- `api` ka healthcheck kahan hai? Image ke `HEALTHCHECK` mein (Chapter 20). Isliye `web` uska intezaar kar paaya.
- `${IMAGE:?...}`: production mein bataya nahi to ruk jao, chupchap `dev` mat chalao.
- `nginx.conf` aur `tls/` Chapter 23 mein banenge.
- Dev mein port `127.0.0.1` par, prod mein `api` ka port khula hi nahi, sirf `web` ka.

**Compose production mein?** Ek server ki chhoti app: haan, bilkul theek. Par ek hi server hai: woh gaya to sab gaya, aur deploy ke waqt kuch second ka jhatka. Do se zyada server, ya apne aap badhna-ghatna chahiye: Kubernetes ya ECS (Part 6, 7).

### Galti mat karna
- `depends_on: [db]` seedha. Woh "container shuru hua" dekhta hai, "database tayyar" nahi. Aur phir bhi app mein retry rakho, database baad mein bhi gir sakta hai.
- `down -v` aadat se. `-v` = data mitao.
- `.env` file git mein. Compose use apne aap padhta hai, isliye log bhool jaate hain.
- Dev mein database SQLite, prod mein Postgres. Compose se dono jagah Postgres rakhna 2 minute ka kaam hai.

### Yaad rakho
Naam se bulao, tayyar hone ka intezaar karo, data volume mein, prod ki file alag.

### Practice
Q21.1 Upar wali file mein `worker` service jodo jo wahi image chalaye, sirf andar ke network mein ho, aur Redis tayyar hone par chale.
Q21.2 App log mein aaya `connection refused localhost:5432`, jabki db chal raha hai. Kyun? Ilaaj?
Q21.3 `depends_on` ka gol chakkar (a -> b -> a) pakadne wala Python code likho.
Q21.4 `docker compose stop`, `down`, `down -v` mein kya bachta hai aur kya jaata hai? Table banao.
Q21.5 Naye saathi ne repo clone kiya. Use `docker compose up` tak kya-kya chahiye? Aisi README ki 5 line likho.

## 22. Container ki suraksha aur debugging

### Kahani
Chhotu ka tiffin nahi khula to usne patthar se toda. Aman ne pehle dabba hilaya, phir dekha dhakkan ulta laga hai. Debugging mein patthar mat uthao. Ek hi kram mein poochho: chala? kab ruka? kyun ruka? kya bola? andar kya dikhta hai?

### Matlab kya hai
- **Scan** = image ke packages ko jaani hui kamzoriyon (CVE) se milana. **Trivy**, **Grype**, **Docker Scout**.
- **Limits** = ek container kitni memory, CPU, kitne process le sakta hai.
- **OOMKilled** = memory ki had paar, kernel ne maar diya. Exit code **137**.
- **Exit code** = jaate-jaate bola hua aakhri shabd. Sabse pehle yahi dekho.

| Code | Matlab | Pehla shak |
|---|---|---|
| 0 | kaam poora | server ko khatam nahi hona tha: galat CMD? |
| 1 | app khud giri | logs padho, config ya env |
| 126 | mila, par chala nahi | `chmod +x` |
| 127 | command mili hi nahi | naam galat, image mein hai hi nahi |
| 137 | 128 + 9, KILL | memory, ya `stop` ke 10 second paar |
| 143 | 128 + 15, TERM | kisi ne aaram se band kiya |

### Code
Exit code asli hain, Docker ke bina bhi:

```sh fail
echo 'echo hi' > bina_x.sh
./bina_x.sh; echo "exit $?"
kuchbhi_nahi; echo "exit $?"
bash -c 'kill -9 $$'; echo "exit $?"
bash -c 'kill -15 $$'; echo "exit $?"
```

**Raaz parat mein reh jata hai.** `RUN rm .env` kaafi nahi. Image paratein asal mein `tar` file hoti hain, to wahi karke dekhte hain:

```sh
mkdir -p p1 p2
echo "API_KEY=nakli-raaz-123" > p1/.env
tar -cf parat1.tar -C p1 .env          # COPY . .
touch p2/.wh..env                      # RUN rm .env, bas ek nishaan
tar -cf parat2.tar -C p2 .wh..env
tar -tf parat2.tar
tar -xOf parat1.tar .env               # pehli parat mein raaz zinda
```

**Port ki do sabse aam galtiyan:**

```python
import socket

a = socket.socket()
a.bind(("127.0.0.1", 0)); a.listen()
port = a.getsockname()[1]
try:
    socket.socket().bind(("127.0.0.1", port))
except OSError as e:
    print("doosra:", e.strerror)

for pata in ("127.0.0.1", "0.0.0.0"):
    s = socket.socket(); s.bind((pata, 0)); s.listen()
    kaun = "sirf isi dabbe se" if pata.startswith("127") \
        else "har network card se, yaani bahar se bhi"
    print(f"{pata:<10} sun raha hai: {kaun}")
    s.close()
```

Production mein tala laga kar chalao:

```sh norun
docker run -d --name api \
  --memory 512m --cpus 1 --pids-limit 200 \
  --read-only --tmpfs /tmp \
  --cap-drop ALL --security-opt no-new-privileges \
  --log-driver local --log-opt max-size=10m \
  --restart unless-stopped \
  -p 127.0.0.1:8000:8000 ghcr.io/dukaan/api@sha256:...
```

Jaanch ka kram, upar se neeche:

```sh norun
docker ps -a --filter name=api                 # 1. haal aur exit code
docker logs --tail 50 --timestamps api         # 2. kya bola
docker inspect -f '{{.State.OOMKilled}} {{.State.ExitCode}}' api   # 3.
docker inspect -f '{{json .State.Health}}' api
docker stats --no-stream                       # 4. memory, CPU
docker exec -it api sh                         # 5. andar jao
docker run --rm -it --entrypoint sh api:dev    # turant girta hai? aise
docker run --rm -it --network container:api nicolaka/netshoot
docker events --since 10m                      # 6. kya-kya hua
trivy image --severity HIGH,CRITICAL --ignore-unfixed api:dev
```

### Line by line
- `bina_x.sh` 126: file hai, chalane ki ijazat nahi. Dockerfile mein `COPY --chmod=755` se theek.
- 137 hamesha memory nahi hota. `OOMKilled` dekho: `true` to memory. `false` to kisi ne KILL bheja, shayad `docker stop` jiska TERM app ne suna nahi.
- Secret doosri parat mein "mita", par pehli mein padha gaya. Jiske paas image hai uske paas raaz hai. Aise raaz ko **turant badlo**, sirf mitana kaafi nahi.
- Runtime ke raaz: `/run/secrets/` ki file ya cloud ka secret manager. Env variable `docker inspect` mein dikh jata hai.
- `Address already in use`: port par koi aur baitha hai. `lsof -i :8000` se dhoondo, ya baayan number badlo `-p 8001:8000`.
- `--read-only` + `--tmpfs /tmp`: hamlavar andar aa bhi jaye to file nahi likh sakta. `--cap-drop ALL`: root ki khaas taaqatein hatao.
- Default log driver (`json-file`) khud purane log nahi hatata. Disk bhar jayegi. `local` driver lo ya `max-size` do.
- `netshoot` = network ke auzaar wala dabba, jo doosre container ke network mein baith jata hai. Tumhari image chhoti rahe, auzaar bahar se.

**Permission denied, volume par:** host ka folder root ka hai, app 10001 user se chalti hai. Ilaaj: `chown 10001 folder` host par, ya naam wala volume jiska folder image mein pehle se 10001 ka ho. `chmod 777` ilaaj nahi, darwaza todna hai.

**Memory ki had kitni?** Aam din ka sabse uncha number naapo, us par 30-50% jodo. Node aur Java ko bhi batao ki had kitni hai, warna woh zyada maang kar maare jaate hain.

### Galti mat karna
- `--privileged` ya `/var/run/docker.sock` andar dena. Dono ka matlab poore server ki chaabi.
- Restart se "theek" karna aur log na dekhna. Pehle log aur `inspect` bachao, phir restart.
- Scanner ke 200 `LOW` mein doob jaana. Pehle: critical, jiska fix hai, jo bahar se pahunchta hai.
- App ka log file mein likhna container ke andar. Stdout par likho, baaki kaam Docker ka.

### Yaad rakho
Exit code, log, inspect, phir andar. Raaz image mein kabhi nahi. Had har container ki.

### Practice
Q22.1 Container har 40 second mein 137 se girta hai. 4 kadam likho, kram mein.
Q22.2 Python function `samjhao(code)` likho jo kisi bhi exit code ko shabdon mein bataye, 128 se upar wale signal ka naam bhi.
Q22.3 `docker run -p 8000:8000 api`, log mein "running on 127.0.0.1:8000", browser mein kuch nahi. Kyun?
Q22.4 Ek Python script likho jo `docker save` jaisi tar paraton mein `.env`, `.pem`, `id_rsa` dhoonde. Upar wale tar par chalao.
Q22.5 Log mein: `exec /app/start.sh: no such file or directory`, par file hai. Do kaaran batao.

## 23. Nginx, HTTPS, domain

### Kahani
Bade office mein reception hota hai. Mehmaan seedha kisi ke cabin mein nahi ghusta. Reception pehchaan dekhta hai, lifafa seal hai ya nahi dekhta hai, aur bolta hai "teesri manzil, counter 2 khaali hai". Chai-paani wahin se de deta hai, andar pareshan nahi karta. **Reverse proxy** wahi reception hai.

### Matlab kya hai
- **Reverse proxy** = bahar se sab request leta hai, andar sahi app ko deta hai. **Nginx**, **Caddy**, **Traefik**.
- **TLS termination** = tala yahan khulta hai, andar app ko HTTPS ki chinta nahi.
- **Load balancing** = kai copy mein baantna. Round robin (baari-baari) ya `least_conn` (jiske paas kam kaam).
- **ACME** = certificate apne aap lene ka tareeka. **Let's Encrypt** muft deta hai.
- **WebSocket** = khuli rehne wali baat-cheet. Proxy ko alag se batana padta hai.

**Domain ke kadam:** domain kharido, DNS mein `A` record (`dukaan.example` -> server ka IP), `www` ke liye `CNAME`, phir certificate. Server badalne se ek din pehle TTL 300 kar do, taaki badlaav jaldi phaile.

### Code
Poori `nginx.conf`. Yahan `api-1` aur `api-2` app ki do copy ke naam hain. Nginx is computer par nahi tha, isliye config chalayi nahi. Lagane se pehle `nginx -t` zaroor chalao:

```nginx file=nginx.conf
upstream api {
    least_conn;
    server api-1:8000 max_fails=3 fail_timeout=10s;
    server api-2:8000 max_fails=3 fail_timeout=10s;
}
map $http_upgrade $connection_upgrade {
    default upgrade;
    ''      close;
}
limit_req_zone $binary_remote_addr zone=login:10m rate=5r/m;
proxy_cache_path /var/cache/nginx/api keys_zone=apicache:10m max_size=1g;

server {
    listen 80;
    server_name dukaan.example;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    http2 on;
    server_name dukaan.example;
    ssl_certificate     /etc/tls/fullchain.pem;
    ssl_certificate_key /etc/tls/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    add_header Strict-Transport-Security "max-age=31536000" always;
    client_max_body_size 10m;

    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For $remote_addr;
    proxy_set_header X-Forwarded-Proto $scheme;

    location /assets/ {
        root /srv/www;
        expires 1y;
    }
    location /api/ {
        proxy_pass http://api;
        proxy_read_timeout 30s;
    }
    location = /api/menu {
        proxy_pass http://api;
        proxy_cache apicache;
        proxy_cache_valid 200 60s;
        proxy_cache_lock on;
    }
    location = /api/login {
        limit_req zone=login burst=5 nodelay;
        proxy_pass http://api;
    }
    location /ws/ {
        proxy_pass http://api;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection $connection_upgrade;
        proxy_set_header Host $host;
        proxy_read_timeout 1h;
    }
    location / {
        root /srv/www;
        try_files $uri /index.html;
    }
}
```

Reception andar se kaisa hai? 30 line mein **asli** reverse proxy, TLS ke saath:

```python file=proxy.py
import itertools, ssl, sys, urllib.error, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

andar = [f"http://127.0.0.1:{p}" for p in sys.argv[2:]]
baari = itertools.cycle(andar)

class Proxy(BaseHTTPRequestHandler):
    def do_GET(self):
        for _ in andar:                       # ek mara to agla
            pata = next(baari)
            r = urllib.request.Request(pata + self.path, headers={
                "X-Forwarded-For": self.client_address[0],
                "X-Forwarded-Proto": "https"})
            try:
                with urllib.request.urlopen(r, timeout=2) as j:
                    return self.do(j.status, j.read())
            except urllib.error.HTTPError as e:
                return self.do(e.code, e.read())
            except OSError:
                continue
        self.do(502, b"502: andar koi nahi\n")

    def do(self, code, body):
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a): pass

s = ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Proxy)
ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.load_cert_chain("cert.pem", "key.pem")
s.socket = ctx.wrap_socket(s.socket, server_side=True)
s.serve_forever()
```

```python file=api.py
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        h = self.headers
        body = (f"api {sys.argv[1]}: asli grahak {h['X-Forwarded-For']}, "
                f"{h['X-Forwarded-Proto']}\n").encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a): pass

HTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
```

```sh fail
openssl req -x509 -newkey rsa:2048 -nodes -days 2 -subj /CN=localhost \
  -addext subjectAltName=DNS:localhost -keyout key.pem -out cert.pem \
  2>/dev/null
python3 api.py 18631 & A=$!
python3 api.py 18632 & B=$!
python3 proxy.py 18630 18631 18632 & P=$!
U=https://localhost:18630/api/menu
ruko() { until curl -sk -o /dev/null $1; do sleep 0.2; done; }
ruko http://127.0.0.1:18631; ruko http://127.0.0.1:18632; ruko $U
curl -s $U; echo "exit $?"
curl -s --cacert cert.pem $U
curl -s --cacert cert.pem $U
{ kill $A; wait $A; } 2>/dev/null
curl -s --cacert cert.pem $U
curl -s --cacert cert.pem $U
{ kill $B; wait $B; } 2>/dev/null
curl -s --cacert cert.pem $U
kill $P
```

Certificate ke teen raaste:

```sh norun
certbot --nginx -d dukaan.example -d www.dukaan.example
certbot renew --dry-run              # naya hona aazma lo
openssl s_client -connect dukaan.example:443 </dev/null 2>/dev/null \
  | openssl x509 -noout -enddate     # kab khatam?
```

Ya **Caddy**, jo certificate khud leta aur naya karta hai. Yeh poori config hai:

```text file=Caddyfile
dukaan.example {
    handle /api/* {
        reverse_proxy api-1:8000 api-2:8000
    }
    handle {
        root * /srv/www
        try_files {path} /index.html
        file_server
    }
}
```

**Traefik** container ke labels padh kar raaste khud banata hai. Jahan container aate-jaate rehte hain wahan kaam aata hai:

```yaml norun
labels:
  - "traefik.http.routers.api.rule=Host(`dukaan.example`)"
```

### Line by line
- Pehla `curl` exit 60: certificate par kisi ne bharosa nahi kiya, kyunki khud banaya hai. `--cacert` se bataya ki ise maano. `-k` se jaanch **band** ho jati hai, use aadat mat banao.
- Do request, do alag api: round robin. Ek mari to doosri ne sambhala. Dono mari to **502**: proxy zinda, andar koi nahi.
- 502 = app tak pahunche hi nahi. 504 = pahunche, par jawab der se. 503 = abhi mana.
- `X-Forwarded-For $remote_addr`: grahak ka bheja header **mita kar** apna likha. `$proxy_add_x_forwarded_for` grahak ka jhooth bhi aage jod deta hai. Aage CDN ho to uski IP list `real_ip` se batao.
- `location` ke andar ek bhi `proxy_set_header` likha to upar wale **saare** us jagah ke liye gayab. Isliye `/ws/` mein `Host` dobara likha. Baaki do bhi chahiye to wahan likho.
- `Upgrade` aur `Connection`: bina inke WebSocket haath nahi milata. Baat 60 second chup rahi to proxy kaat deta hai, isliye `1h` aur app mein ping.
- `/api/menu` cache: sabke liye same hai. Login wale user ka jawab yahan cache kiya to Riya ko Aman ka order dikhega (Chapter 24).
- `/assets/` mein file naam mein hash hota hai, isliye 1 saal. `index.html` ko lamba cache mat do.
- `try_files ... /index.html`: React jaisi app ke raaste ke liye.

**Certificate ki umar ghat rahi hai:** Let's Encrypt abhi 90 din deta hai. Uske plan mein 10 February 2027 se default 64 din, aur 16 February 2028 se 45 din. Haath se badalna ab chalega hi nahi, renew apne aap hona chahiye, aur "10 din bache" par alarm. Naye Nginx mein apna ACME module bhi hai (`acme_issuer`, `acme_certificate`), certbot ke bina.

**Email spam mein kyun jaata hai?** Domain lene ke baad teen DNS record (teeno `TXT`) batate hain ki email sach mein tumhari hai:

| Record | Kya bolta hai |
|---|---|
| **SPF** | "mere naam se email sirf yeh server bhejte hain" |
| **DKIM** | email par dastakhat, chaabi DNS mein. Raaste mein badli to pakdi jaati hai |
| **DMARC** | "SPF aur DKIM dono fail hon to kya karna: kuch nahi, spam, ya mana" |

```text
dukaan.example         TXT  "v=spf1 include:_spf.mailwala.example -all"
s1._domainkey.dukaan.. TXT  "v=DKIM1; k=rsa; p=MIIB..."
_dmarc.dukaan.example  TXT  "v=DMARC1; p=none; rua=mailto:dmarc@..."
```

Gmail ko roz 5000 se zyada email bhejne walon ke liye teeno zaroori hain. `p=none` se shuru karo, report padho, phir `quarantine`, phir `reject`.

### Galti mat karna
- Asli Let's Encrypt par config aazmana. Ginti ki had hai. `--staging` ya `--dry-run` lo.
- Renew hua par nginx ne purana hi pakda hai. Reload chahiye: `nginx -s reload`.
- `privkey.pem` git mein ya image mein.
- HSTS pehle din saal bhar ka. HTTPS toota to grahak saal bhar andar nahi aa payenge. Pehle `max-age=300`.
- App ka port 8000 bhi bahar khula. Phir reception ka fayda kya?

### Yaad rakho
Ek darwaza, wahin tala, wahin baantna. `nginx -t` pehle, reload baad mein. Certificate apne aap.

### Practice
Q23.1 Python se dikhao: 2 server, ek 3 guna dheema. Round robin aur least_conn mein sabse lambi line kitni?
Q23.2 502, 503, 504, 413: har ek mein pehle kahan dekhoge?
Q23.3 Nginx mein `/admin/` sirf office ke IP `203.0.113.10` se khule. Config likho.
Q23.4 `cert.pem` kitne din mein khatam hoga, yeh batane wali script likho jo 10 din se kam par exit 1 de.
Q23.5 Login par sab grahakon ko "bahut koshish" aa raha hai, jabki log alag hain. App rate limit IP par karti hai. Kyun?

## Revision Test 4

R4.1 Image, container, layer, volume, registry: tiffin ki kahani se, ek-ek line.
R4.2 `COPY requirements.txt` pehle aur `COPY app` baad mein kyun?
R4.3 Exec form aur shell form ka farak `docker stop` ke waqt kaise dikhta hai?
R4.4 Compose mein ek service doosri ko kis pate par bulati hai, aur `localhost` kyun nahi?
R4.5 137, 127, 1: har ek par pehla kadam.
R4.6 `.env` galti se image mein gaya aur push ho gaya. 4 kadam.
R4.7 Browser se database tak ek request ka rasta likho is Part ke dabbon mein: kahan TLS khula, kahan bata, kahan network badla.

## Project 4: Dukaan ko Dabbe Mein Band Karo

**Goal:** Ek chhoti FastAPI app ko production jaisa pack karna: Dockerfile, `.dockerignore`, `compose.yaml` (app, Postgres, Redis, Nginx), aur ek Python **jaanch script** jo tumhari team ke niyam har PR par check kare.

**Kaise dikhega:**

```text
$ python jaanch.py achha
Dockerfile, compose.yaml, .dockerignore: sab theek

$ python jaanch.py bura
Dockerfile: base 'python:latest' ka version pakka nahi
Dockerfile: USER nahi hai, app root se chalegi
...
exit 1
```

**Niyam:**

- Image multi-stage, non-root, exec form, HEALTHCHECK ke saath. Tag pakka, `latest` nahi.
- Compose mein: database ka port bahar nahi, volume zaroor, `depends_on` haalat ke saath, har service par memory ki had.
- Koi password compose ya Dockerfile mein seedha nahi.
- `/health` sirf "zinda hoon" bole, `/ready` database aur Redis dekhe.
- App TERM par safai se band ho.
- `jaanch.py` khud test ho: achhe aur bure, dono folder par.

**Steps:**

1. App likho: `/health`, `/ready`. Docker ke bina test karo.
2. Dockerfile aur `.dockerignore`.
3. `compose.yaml`: network do, secret file se.
4. `nginx.conf`: proxy headers aur `/ready` bahar se band.
5. `jaanch.py`: Dockerfile ko line-line, compose ko YAML se padho.
6. Jaan-boojh kar bura folder banao aur dekho sab galti pakdi.
7. Docker ho to: `docker build --check .`, `docker compose config`, `docker compose up --wait`, `curl`.
8. `jaanch.py` ko `ci.yml` ke `lint` job mein lagao.

**Extra challenge:** Image ko GHCR par bhejne wala workflow (Chapter 15) jodo, `trivy` chalao, aur image ka size PR ke summary mein likho (`$GITHUB_STEP_SUMMARY`). Do `api` copy chala kar ek ko `docker kill` karo aur dekho grahak ko kya dikha.
