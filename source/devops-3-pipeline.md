# Part 3: CI/CD Pipeline

## 13. CI: har push par jaanch

### Kahani
School ke gate par ek didi khadi hai. Har subah har bachche ka wahi check: ID card, bottle, homework. Bachcha principal ka beta ho tab bhi. Didi thakti nahi, bhoolti nahi, kisi ka lihaaz nahi karti. **CI** code ke gate ki wahi didi hai.

### Matlab kya hai
- **CI** (Continuous Integration) = har chhota badlaav turant main ke saath jod kar, apne aap jaanchna.
- **CD** = Continuous **Delivery**: main hamesha deploy layak, button insaan dabata hai. Continuous **Deployment**: button bhi nahi, jaanch hari to live.
- **GitHub Actions** = GitHub ka apna robot. Uski files `.github/workflows/` mein.

| Shabd | Didi wali kahani | Matlab |
|---|---|---|
| **Workflow** | poori subah ki drill | ek YAML file |
| **Event** (`on`) | gate khulna | kab chale: push, PR, ghadi, haath se |
| **Job** | ek line | ek alag computer par, jobs ek saath chalte hain |
| **Step** | ek check | job ke andar, ek ke baad ek |
| **Runner** | didi khud | woh computer. GitHub ka, ya tumhara (**self-hosted**) |
| **Action** (`uses`) | taiyaar kit | kisi aur ka likha step, jaise checkout |

GitHub ka runner har job ke liye **naya, khaali computer** hai. Pichhle job ki file agle mein nahi milti.

### Code
Chhoti app, test ke saath:

```python file=dukaan/bill.py
def bill(items: list[tuple[str, int]], gst: int = 5) -> int:
    """Kul rupaye, GST ke saath, gol kiya hua."""
    if any(daam < 0 for _, daam in items):
        raise ValueError("daam minus nahi ho sakta")
    return round(sum(daam for _, daam in items) * (100 + gst) / 100)
```

```python file=tests/test_bill.py
import pytest

from dukaan.bill import bill


def test_gst_judta_hai():
    assert bill([("dosa", 80), ("chai", 20)]) == 105


def test_minus_daam():
    with pytest.raises(ValueError):
        bill([("dosa", -1)])
```

```text file=requirements-dev.txt
pytest==9.2.0
ruff==0.17.8
```

Ab CI file:

```yaml file=.github/workflows/ci.yml
name: ci
on:
  push:
    branches: [main]
  pull_request:
  merge_group:
permissions:
  contents: read
jobs:
  jaanch:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      # v7.0.1
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
        with:
          persist-credentials: false
      # v7.1.0
      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0
        with:
          python-version: "3.14"
          cache: pip
          cache-dependency-path: requirements-dev.txt
      - run: pip install -r requirements-dev.txt
      - run: ruff check .
      - run: python -m pytest -q
```

GitHub par bhejne se pehle do kaam: file ko `actionlint` se jaancho, aur wahi commands apne computer par chalao:

```vsh
git init -q
actionlint && echo "workflow: koi galti nahi"
ruff check -q . && echo "ruff: saaf"
python -m pytest -q -p no:cacheprovider | tail -1 | cut -d' ' -f1,2
```

Ab jaan-boojh kar galat file. Chaar aam galtiyan:

```yaml file=galat.yml
name: galat
on:
  push:
    branch: main
jobs:
  test:
    runs-on: ubuntu-letest
    steps:
      - run: echo "commit ${{ github.sha1 }}"
  deploy:
    needs: [tests]
    runs-on: ubuntu-latest
    steps:
      - run: echo deploy
```

```vsh fail
actionlint -oneline galat.yml | cut -d: -f2,4- | cut -c1-72
```

GitHub par dekhna aur dobara chalana:

```sh norun
gh run list --limit 5
gh run watch                       # chalta hua dekho
gh run view --log-failed           # sirf fail hue step ka log
gh run rerun --failed
gh workflow run ci.yml             # workflow_dispatch wale event par
```

### Line by line
- `pull_request`: branch **aur main ko jod kar** jo bana, us par chalta hai. Isliye tumhare computer par hara aur CI mein laal ho sakta hai.
- `merge_group`: merge queue ke liye. Queue nahi hai to koi nuksaan nahi.
- `permissions: contents: read`: is workflow ka token sirf code padh sakta hai. Har file mein likho.
- `timeout-minutes: 10`: test atak gaya to 10 minute mein band. Bina iske GitHub runner par had **6 ghante** hai, aur minute ka paisa lagta hai.
- `actionlint` folder ke git repo hone par khud saari workflow files dhoondta hai, isliye pehle `git init`.
- `"3.14"` quotes mein. Chapter 5 yaad hai?
- `persist-credentials: false`: checkout ke baad token repo ki setting mein na pada rahe.
- actionlint ne pakda: `branch` nahi `branches`, `ubuntu-letest` naam ka runner nahi, `github.sha1` hota hi nahi, aur `tests` naam ka job nahi. Bina iske yeh sab push karke, 2 minute ruk kar pata chalta. GitHub galat naam wali `github.sha1` par error bhi nahi deta, chupchap khaali text de deta hai.
- `ubuntu-latest` samay ke saath badalta hai. December 2026 mein woh Ubuntu 26.04 hai. Pakka chahiye to `ubuntu-24.04` jaisa likho.

**Kya-kya jaanchein, kis kram mein?** Sasta aur tez pehle:

```text
format -> lint -> type check -> unit test -> build -> bhaari test
 (sec)    (sec)     (sec)        (1-3 min)          (5+ min, alag job)
```

Poora CI 10 minute se kam rakho. Zyada hua to log ruk kar chai peene jaate hain, aur wapas aakar bhool jaate hain kya kar rahe the.

**Ghadi se chalna:** `on: schedule: - cron: "30 1 * * *"`. Bina bataye yeh **UTC** hai, yaani India mein subah 7 baje. Docs ke hisaab se ab saath mein `timezone: "Asia/Kolkata"` bhi likh sakte ho.

### Galti mat karna
- "Mere computer par chalta hai." CI mein wahi commands likho jo tum chalate ho. CI ke liye alag jaadu mat banao.
- Test fail ho to `continue-on-error: true` laga dena. Ab didi gate par so rahi hai.
- `main` laal chhod kar ghar jaana. Main laal hai to poori team ruki hai. Pehla kaam: ulta karo ya theek karo.
- Ek 500 line ka step. Alag-alag step ho to log mein turant dikhta hai kya toota.

### Yaad rakho
Har push, wahi jaanch, bina lihaaz. Push se pehle `actionlint`.

### Practice
Q13.1 `ci.yml` mein `workflow_dispatch` jodo jisme `shabd` naam ka input ho, aur ek step use **surakshit tareeke se** chhape. actionlint se jaancho.
Q13.2 Workflow, job, step: inme se kaun ek saath chalte hain, kaun ek ke baad ek? File kiske beech baanti ja sakti hai?
Q13.3 `on: push` aur `on: pull_request` dono par bina `branches` ke CI lagaya. Kya dikkat hogi?
Q13.4 Node project ke liye yahi CI likho (`npm ci`, `npm test`). actionlint se jaancho.
Q13.5 CI 25 minute le raha hai. Pehle kya naapoge, phir kya badloge?

## 14. Tez aur pakki pipeline

### Kahani
Shaadi ki rasoi. Pyaaz har baar naye sire se kaatna bewakoofi hai, kat kar fridge mein rakh lo (**cache**). Teen bhatti ho to dal, chawal, sabzi ek saath (**matrix**). Par roti tabhi jab aata gundh jaye (**needs**). Aur jis din sirf mithai banni hai, us din dal wali bhatti kyun jalao (**path filter**)?

### Matlab kya hai
- **Cache** = agli baar ke liye bachaya saamaan (pip, npm). Kho jaye to bhi sab chalna chahiye, bas dheere.
- **Artifact** = is run ki banayi cheez (build, report), jo agle job ya insaan ko chahiye.
- **Matrix** = wahi job kai rang mein: Python 3.13 aur 3.14.
- **needs** = "pehle woh, phir yeh".
- **Concurrency** = ek naam ki ek hi gaadi. Naya push aaya to purana run band karo.
- **Service container** = job ke saath chalta PostgreSQL ya Redis.
- **Reusable workflow** = poora workflow jise doosra workflow bulaye. **Composite action** = kuch steps ka ek naam.
- **Flaky test** = kabhi pass kabhi fail, bina code badle.

| | Cache | Artifact |
|---|---|---|
| Kisliye | raftaar | nateeja |
| Kab tak | 7 din koi use na kare to mit jata hai | jitne din tum bolo |
| Bharosa | kho sakta hai | isi run ki pakki cheez |

### Code
Ek bada CI jisme sab kuch hai. Pehle do dobara kaam aane wale tukde. **Composite action**:

```yaml file=.github/actions/taiyaar/action.yml
name: taiyaar
description: Python aur packages lagao
inputs:
  python:
    description: Python ka version
    default: "3.14"
runs:
  using: composite
  steps:
    # v7.1.0
    - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0
      with:
        python-version: ${{ inputs.python }}
        cache: pip
        cache-dependency-path: requirements-dev.txt
    - run: pip install -r requirements-dev.txt
      shell: bash
```

**Reusable workflow**, jisme asli database aur Redis hain:

```yaml file=.github/workflows/test.yml
name: test
on:
  workflow_call:
    inputs:
      python:
        type: string
        required: true
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    services:
      postgres:
        image: postgres:18
        env:
          POSTGRES_PASSWORD: sirf-ci
        ports: ["5432:5432"]
        options: >-
          --health-cmd pg_isready --health-interval 5s
          --health-timeout 5s --health-retries 10
      redis:
        image: redis:8
        ports: ["6379:6379"]
        options: >-
          --health-cmd "redis-cli ping" --health-interval 5s
          --health-timeout 5s --health-retries 10
    env:
      DATABASE_URL: postgresql://postgres:sirf-ci@localhost:5432/postgres
      REDIS_URL: redis://localhost:6379/0
    steps:
      # v7.0.1
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
        with:
          persist-credentials: false
      - uses: ./.github/actions/taiyaar
        with:
          python: ${{ inputs.python }}
      - run: python -m pytest -q --junitxml=report.xml
      # v7.0.2
      - uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9
        if: ${{ !cancelled() }}
        with:
          name: report-${{ inputs.python }}
          path: report.xml
          retention-days: 7
```

Ab malik workflow, jo sabko bulata hai:

```yaml file=.github/workflows/ci.yml
name: ci
on:
  push:
    branches: [main]
  pull_request:
  merge_group:
permissions:
  contents: read
concurrency:
  group: ci-${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}
jobs:
  badla:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    outputs:
      api: ${{ steps.dekho.outputs.api }}
    steps:
      # v7.0.1
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
        with:
          fetch-depth: 0
          persist-credentials: false
      - id: dekho
        env:
          BASE: ${{ github.event.pull_request.base.sha }}
        run: |
          api=true
          if [ -n "$BASE" ] &&
             ! git diff --name-only "$BASE...HEAD" | grep -qv '^docs/'
          then api=false; fi
          echo "api=$api" >> "$GITHUB_OUTPUT"
  test:
    needs: badla
    if: ${{ needs.badla.outputs.api == 'true' }}
    strategy:
      fail-fast: false
      matrix:
        python: ["3.13", "3.14"]
    uses: ./.github/workflows/test.yml
    with:
      python: ${{ matrix.python }}
  jaanch:
    needs: [badla, test]
    if: ${{ always() }}
    runs-on: ubuntu-latest
    timeout-minutes: 2
    steps:
      - env:
          BADLA: ${{ needs.badla.result }}
          TEST: ${{ needs.test.result }}
        run: |
          echo "badla=$BADLA test=$TEST"
          [ "$BADLA" = success ]
          [ "$TEST" = success ] || [ "$TEST" = skipped ]
```

```vsh
git init -q
actionlint && echo "teeno file theek"
```

Cache ki chaabi kaise banti hai? Lock file ka hash. File badli to chaabi badli:

```python
import hashlib

store = {}                                   # nakli cache

def key(lock):
    return "pip-linux-" + hashlib.sha256(lock.encode()).hexdigest()[:8]

def job(lock):
    k = key(lock)
    if k in store:
        return f"{k}: poora mila"
    purani = [x for x in store if x.startswith("pip-linux-")]
    store[k] = lock
    return f"{k}: " + ("purani se shuru" if purani else "khaali, sab download")

print(job("fastapi==1"))
print(job("fastapi==1"))
print(job("fastapi==1\nredis==8"))
```

Flaky test ka ganit. 1% bhi chhota nahi hota:

```python
for tests in (1, 50, 200):
    hara = 0.99 ** tests
    print(f"{tests:>3} test, har ek 1% flaky: CI {hara:.0%} baar hara")
```

Flaky ko pakdo: wahi test baar-baar, phir asli wajah theek:

```python file=test_kram.py
import random

def sabse_naye(orders):
    return sorted(orders, key=lambda o: o["din"], reverse=True)

def data(seed):
    o = [{"id": 1, "din": 5}, {"id": 2, "din": 5}, {"id": 3, "din": 1}]
    random.Random(seed).shuffle(o)         # database ka kram tay nahi
    return o

def flaky(seed):
    return [o["id"] for o in sabse_naye(data(seed))] == [1, 2, 3]

def pakka(seed):
    s = sorted(data(seed), key=lambda o: (-o["din"], o["id"]))
    return [o["id"] for o in s] == [1, 2, 3]
```

```python
from test_kram import flaky, pakka

for t in (flaky, pakka):
    print(t.__name__, sum(t(s) for s in range(50)), "/ 50 pass")
```

### Line by line
- `cancel-in-progress` sirf PR par `true`. Main par nahi: wahan har commit ki jaanch chahiye.
- `badla` job dekhta hai: PR mein `docs/` ke alawa kuch badla? Nahi to test chhodo. Yeh workflow ke `paths:` se behtar hai, kyunki **poora workflow** chhoot jaye to zaroori check hamesha "Pending" rehta hai aur PR atak jata hai.
- Isliye ant mein `jaanch` naam ka ek chhota job hai, jo hamesha chalta hai. Ruleset mein sirf isi ka naam likho. Matrix badle to ruleset nahi badalna padega.
- `if: always()` ke baad khud dekhna padta hai ki pehle wale pass hue. Bina un do lines ke `jaanch` hamesha hara hota.
- `fail-fast: false`: 3.13 toota to 3.14 ko mat roko, dono ka haal chahiye.
- `--health-cmd` ke bina test database se pehle daudta aur kabhi-kabhi fail hota. Yahi flaky ka bada kaaran hai.
- `!cancelled()`: test fail ho tab bhi report chahiye, tabhi to zyada chahiye.
- Cache key: lock same to poora mila, badla to purane se shuru (`restore-keys` yahi karta hai).
- 200 test, har ek 1% flaky, to CI sirf 13% baar hara. Log "rerun kar do" ke aadi ho jaate hain, aur asli bug bhi rerun mein nikal jata hai.
- `flaky` 50 mein se 24 baar pass hua, kyunki `din` barabar hone par kram kismat par tha. `pakka` ne `id` se tie toda.

**Flaky ke chaar aam kaaran:** kram, samay (`sleep(1)`, aaj ki tareekh), ek test ka bacha data doosre mein, aur asli internet. Ilaaj na ho paaye to use alag list mein rakho (**quarantine**), issue banao, tareekh do. Chupchap 3 baar retry mat lagao.

**Reusable workflow ya composite?** Poore job (runner, services, secrets) dohrane hain: reusable. Job ke andar 3-4 step: composite. Reusable workflow 10 level tak ek doosre ko bula sakte hain, par 2 se zyada mein koi samajh nahi paata.

### Galti mat karna
- Cache mein build ka nateeja ya secret rakhna. Cache par bharosa nahi, aur use doosre run bhi padhte hain.
- Matrix 3 OS x 4 version x 2 database = 24 job, jabki grahak sirf ek par hai. Utna hi jitna sach mein sambhalna hai.
- `needs` ki lambi zanjeer. Jo ek saath chal sakta hai use ek saath chalao.
- Services ko `latest` par rakhna. Ek din database ka naya version aayega aur bina tumhare badlaav ke CI laal.

### Yaad rakho
Cache raftaar ke liye, artifact nateeje ke liye. Ek naam ka aakhri check. Flaky test bug hai.

### Practice
Q14.1 Matrix mein se sirf `python 3.13 + redis:7` jodi hatao, aur `3.15` ko "fail hua to bhi chalega" banao. actionlint se jaancho.
Q14.2 `git diff | grep -v` wale hisse ka shell function banao aur teen haalat mein jaancho: sirf docs, sirf code, dono.
Q14.3 Cache aur artifact: (a) `node_modules`, (b) test ka report, (c) bana hua website folder jo deploy hoga, (d) pip downloads.
Q14.4 Test `datetime.now()` par tika hai aur mahine ki 31 ko fail hota hai. Code theek karo aur test likho.
Q14.5 Teen job hain: lint 1 min, test 6 min, build 3 min. Ek ke baad ek kitna, ek saath kitna? Build ko test ke `needs` mein rakhna kab sahi?

## 15. Pipeline ki suraksha: chaabi ka guchha kiske haath

### Kahani
Society ka guard har ghar ki chaabi rakhta hai. Chor ko har ghar mein ghusne ki zaroorat nahi, bas guard ko behlana kaafi hai: "main plumber hoon, chaabi do". Tumhari pipeline wahi guard hai. Uske paas production, registry aur cloud ki chaabi hai, aur woh doosron ka likha code chalati hai.

### Matlab kya hai
- **Secret** (Actions mein) = `${{ secrets.NAAM }}`. Log mein `***` dikhta hai.
- **GITHUB_TOKEN** = har job ka apna chhota token, job khatam to token khatam. `permissions` se tay hota hai kya kar sakta hai.
- **OIDC** = pipeline cloud ko apna GitHub ka pehchaan patra dikhati hai, cloud kuch minute ki chaabi deta hai. Koi rakhi hui key nahi.
- **Supply chain** = tumhara code + sab packages + sab actions + base image. Kahin bhi zeher mil sakta hai.
- **SBOM** (Software Bill of Materials) = dabbe par likhi samagri ki list.
- **Image scan** = us list ko jaani-pehchani kamzoriyon (**CVE**) se milana.
- **Provenance / attestation** = saboot: "yeh image isi repo ke is commit se, is workflow ne banayi", dastakhat ke saath.

### Code
**Khatra 1: script injection.** PR ka title bhi doosre ka likha hai. Yeh sach mein chala kar dekho:

```bash file=kharab.sh
# GitHub title ko seedha script ke andar chipka deta hai, aise:
echo "PR: x"; echo "HACK: SECRET=$SECRET"; echo ""
```

```sh
TITLE='x"; echo "HACK: SECRET=$SECRET"; echo "'
export SECRET=nakli-raaz TITLE
sed -n '2p' kharab.sh
bash kharab.sh
bash -c 'echo "PR: $TITLE"'
```

actionlint ise bhi pakadta hai:

```yaml file=khatra.yml
name: khatra
on: pull_request
permissions: {}
jobs:
  a:
    runs-on: ubuntu-latest
    steps:
      - run: echo "PR ${{ github.event.pull_request.title }}"
      - env:
          TITLE: ${{ github.event.pull_request.title }}
        run: echo "PR $TITLE"
```

```vsh fail
actionlint -oneline khatra.yml | cut -d: -f2,4- | cut -c1-64
```

**Khatra 2: tag khisak jaana.** March 2025 mein `tj-actions/changed-files` naam ka mashhoor action hack hua. Hamlavar ne purane version ke **tags** ko apne code par khiska diya. Jisne `@v35` likha tha usne bina kuch badle zeher chalaya. Jisne poora commit SHA likha tha, uske liye code nahi badla. Yeh jaanch khud likhte hain:

```python file=sha_jaanch.py
import re, sys
from pathlib import Path

def jaancho(text):
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        m = re.match(r"\s*-?\s*uses:\s*(\S+)", line)
        if not m or m[1].startswith("./"):
            continue
        naam, _, ref = m[1].partition("@")
        if not re.fullmatch(r"[0-9a-f]{40}", ref):
            out.append(f"line {n}: {naam} @{ref} pin nahi hai")
    return out

if __name__ == "__main__":
    bura = 0
    for f in sorted(Path(sys.argv[1]).rglob("*.yml")):
        for g in jaancho(f.read_text()):
            print(f.name, g); bura = 1
    sys.exit(bura)
```

```sh fail
mkdir -p wf
printf 'steps:\n  - uses: actions/checkout@v7\n' > wf/a.yml
python3 sha_jaanch.py wf; echo "exit $?"
```

**Khatra 3: `pull_request_target`.** `pull_request` mein bahar wale (fork) ka code bina secrets ke chalta hai. `pull_request_target` mein **secrets aur likhne wala token** milta hai. Usme PR ka code checkout karke chalaya, to anjaan aadmi tumhari chaabi le gaya. Ise "pwn request" kehte hain.

```yaml norun
# KABHI NAHI
on: pull_request_target
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          ref: ${{ github.event.pull_request.head.sha }}   # bahar ka code
      - run: npm install && npm test       # ab woh kuch bhi chala sakta hai
```

GitHub ne isi khatre par do taale lagaye hain: naya `actions/checkout` aise fork code ko mana karta hai, aur 2 December 2026 se public repos mein yeh event **pehle se band** hai, jab tak policy mein khud na kholo.

**OIDC ka andar.** Cloud token ke `sub` ko milata hai. Milaan dheela ho to darwaza khula:

```python
from fnmatch import fnmatchcase

def token(**k):          # asli mein GitHub ke dastakhat ke saath JWT
    return {"aud": "sts.amazonaws.com", **k}

R = "repo:dukaan@101/api@202"
requests = {
    "main se deploy": token(sub=f"{R}:environment:production"),
    "kisi branch se": token(sub=f"{R}:ref:refs/heads/mazak"),
    "PR se": token(sub=f"{R}:pull_request"),
    "doosri repo": token(sub="repo:chor@9/api@8:environment:production"),
}
for naam, pattern in [("dheela", "repo:*/api@*"), ("theek", f"{R}:*"),
                      ("sakht", f"{R}:environment:production")]:
    mile = [k for k, t in requests.items()
            if fnmatchcase(t["sub"], pattern)
            and t["aud"] == "sts.amazonaws.com"]
    print(f"{naam:<7} {mile}")
```

**Surakshit image pipeline.** Banao, samagri likho, jaancho, dastakhat karo:

```yaml file=.github/workflows/image.yml
name: image
on:
  push:
    branches: [main]
permissions: {}
env:
  IMAGE: ghcr.io/${{ github.repository }}
jobs:
  image:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    permissions:
      contents: read
      packages: write
      id-token: write
      attestations: write
    steps:
    # checkout v7.0.1
    - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
      with:
        persist-credentials: false
    # login v4.8.0
    - uses: docker/login-action@8aa5831fb8d48d8f76594c7ddde61ae58019f550
      with:
        registry: ghcr.io
        username: ${{ github.actor }}
        password: ${{ secrets.GITHUB_TOKEN }}
    # buildx v4.4.1
    - uses: docker/setup-buildx-action@f87e5991a6d7451dcb8d9637bfbc97413f497069
    # build v7.4.0
    - uses: docker/build-push-action@c3c9e263c25d99ce0380d002d59b67737d91b0dc
      id: build
      with:
        context: .
        push: true
        tags: ${{ env.IMAGE }}:${{ github.sha }}
        cache-from: type=gha
        cache-to: type=gha,mode=max
    # sbom v0.24.4
    - uses: anchore/sbom-action@dfcb83b97731532d72be422cbc51ee64adb6fd56
      with:
        image: ${{ env.IMAGE }}@${{ steps.build.outputs.digest }}
        format: spdx-json
        output-file: sbom.json
    # scan v7.4.3
    - uses: anchore/scan-action@11983a512817154c80a9db660c1a184be7513ed6
      with:
        sbom: sbom.json
        fail-build: true
        severity-cutoff: high
        only-fixed: true
    # attest v4.2.2
    - uses: actions/attest@1e69f48acb82d1966a394da916b4c1698aa569d6
      with:
        subject-name: ${{ env.IMAGE }}
        subject-digest: ${{ steps.build.outputs.digest }}
        push-to-registry: true
```

```vsh
actionlint .github/workflows/image.yml && echo "image.yml: theek"
python sha_jaanch.py .github/workflows && echo "sab pin hain"
```

Deploy se pehle saboot maango:

```sh norun
gh attestation verify oci://ghcr.io/dukaan/api@sha256:... -R dukaan/api
```

### Line by line
- `kharab.sh` ki doosri line title chipakne ke **baad** ki haalat hai: title ke `"` ne text band kiya aur naya command shuru ho gaya. Env variable wale tareeke mein title sirf text raha.
- Niyam yaad rakho: `${{ }}` mein doosre ka likha text `run:` ke andar kabhi nahi. `env:` mein lo, `"$NAAM"` se padho. Branch ka naam, commit message, issue ka text, sab doosre ka likha hai.
- actionlint ne sirf line 8 pakdi, `env` wale par chup raha.
- SHA ke upar comment mein version likha, taaki insaan samjhe. Dependabot SHA aur comment dono naye karta hai. `./` wale apne hi repo ke hain, unhe pin nahi karte.
- GitHub ke docs ab SHA se bhi aage ek **lockfile** (`.github/workflows/actions.lock`) sujhaate hain, jo action ke andar ke actions ko bhi pakka karta hai. `gh actions-lock` use banata hai. Nayi cheez hai, team ke saath aazma kar lo.
- OIDC ka "dheela" pattern chor ki repo ko bhi andar aane deta hai. "theek" bhi har PR ko deploy ki chaabi de deta hai. Sirf "sakht" sahi hai. `@101` aur `@202` maalik aur repo ke number hain: 15 July 2026 ke baad bani repo mein `sub` aisa hota hai, purani mein bina number ke. Purana AWS role naya repo na maane to pehle yahi dekho.
- `permissions: {}` upar, phir job ko utna hi jitna chahiye. `id-token: write` OIDC ke liye, `packages: write` image daalne ko.
- `digest` (`sha256:...`) image ka hash hai. Tag khisak sakta hai, digest nahi. Scan, dastakhat, deploy: teeno digest par.
- `only-fixed: true`: jis kamzori ka ilaaj aaya hi nahi uspar rok nahi, warna har build laal rahega aur log scan band kar denge.

### Galti mat karna
- Secret ko `echo` karke "dekhna". GitHub poora secret chhupata hai, par ulta karke ya tukdon mein chhapo to nahi chhupta.
- AWS ki key ko GitHub secret mein saal bhar rakhna. OIDC lo.
- Public repo par self-hosted runner. Koi bhi PR khol kar **tumhare** computer par code chala sakta hai.
- Har job ko `write-all`. Test chalane wale job ko likhne ki kya zaroorat?
- Pakki dosti mein naya action turant lagana. Pehle dekho kisne likha, kya karta hai. 5 line ka kaam ho to khud shell mein likh do.

### Yaad rakho
Doosre ka text env mein, doosre ka code bina secret ke, doosre ka action SHA par. Chaabi rakho mat, OIDC se maango.

### Practice
Q15.1 `echo "branch ${{ github.head_ref }}" ` wale step ko theek karo aur batao hamlavar branch ka naam kya rakhega.
Q15.2 `sha_jaanch.py` ko pytest se jaancho: SHA wala, tag wala, `./` wala, aur bina `@` wala.
Q15.3 In chaar jobs ko kitni `permissions` chahiye: lint, release banana, PR par comment, AWS par deploy (OIDC)?
Q15.4 AWS ki trust policy likho (JSON) jo sirf `production` environment ko role de. Python se jaancho ki `PR` wala `sub` fail hota hai.
Q15.5 Scan mein 3 `critical` nikle: ek tumhare package mein (fix hai), ek base image mein (fix hai), ek jiska fix nahi. Teeno ka kya karoge?

## 16. CD: apne aap deploy

### Kahani
Mithai ka ek hi dabba dukaan mein bana, seal laga. Pehle ghar walon ne chakha (staging), phir **wahi** dabba mehmaan ko gaya. Koi aisa nahi karta ki chakhne ka dabba alag aur mehmaan ke liye naya banaye. Aur agar mehmaan ka pet kharab hua to kal wala dabba fridge mein rakha hai. Yahi teen baatein: ek dabba, pehle chakho, purana sambhalo.

### Matlab kya hai
- **Build once, promote many** = image ek baar bano, wahi staging aur production mein jaye. Badalti hai sirf config.
- **Environment** (GitHub mein) = `staging`, `production`. Apne secrets, apne niyam.
- **Approval** = insaan ki haan. **Wait timer** = itni der ruko.
- **Migration step** = database ka dhaancha badalna, app se **pehle**, alag kadam.
- **Smoke test** = deploy ke baad 3-4 zaroori sawaal: khul raha hai? login hota hai? sahi version hai?
- **Rollback** = pichhle achhe dabbe par wapas. Dobara build nahi.

### Code
Workflow. `deploy.sh` tumhare server ke hisaab se kuch bhi ho sakta hai: Kubernetes, ECS, ya SSH:

```yaml file=.github/workflows/deploy.yml
name: deploy
on:
  push:
    branches: [main]
  workflow_dispatch:
    inputs:
      version:
        description: Purana commit SHA (rollback ke liye)
        required: true
permissions: {}
jobs:
  build:
    if: ${{ github.event_name == 'push' }}
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      contents: read
    steps:
      # v7.0.1
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
        with:
          persist-credentials: false
      - run: ./scripts/build.sh "$GITHUB_SHA"
  staging:
    needs: build
    uses: ./.github/workflows/ek-deploy.yml
    permissions:
      contents: read
      id-token: write
    with:
      environment: staging
      version: ${{ github.sha }}
  production:
    needs: staging
    uses: ./.github/workflows/ek-deploy.yml
    permissions:
      contents: read
      id-token: write
    with:
      environment: production
      version: ${{ github.sha }}
  rollback:
    if: ${{ github.event_name == 'workflow_dispatch' }}
    uses: ./.github/workflows/ek-deploy.yml
    permissions:
      contents: read
      id-token: write
    with:
      environment: production
      version: ${{ inputs.version }}
      migrate: false
```

```yaml file=.github/workflows/ek-deploy.yml
name: ek-deploy
on:
  workflow_call:
    inputs:
      environment: {type: string, required: true}
      version: {type: string, required: true}
      migrate: {type: boolean, default: true}
permissions:
  contents: read
  id-token: write
jobs:
  deploy:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    environment:
      name: ${{ inputs.environment }}
      url: ${{ vars.APP_URL }}
    concurrency:
      group: deploy-${{ inputs.environment }}
      cancel-in-progress: false
    env:
      VERSION: ${{ inputs.version }}
      APP_URL: ${{ vars.APP_URL }}
    steps:
      # v7.0.1
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
        with:
          persist-credentials: false
      - name: Database pehle
        if: ${{ inputs.migrate }}
        run: ./scripts/migrate.sh "$VERSION"
      - name: App
        id: app
        run: ./scripts/deploy.sh "$VERSION"
      - name: Smoke test
        run: ./scripts/smoke.sh "$APP_URL" "$VERSION"
      - name: Bigda to wapas
        if: ${{ failure() && steps.app.outcome != 'skipped' }}
        run: ./scripts/rollback.sh
```

```vsh
git init -q
actionlint && echo "deploy.yml, ek-deploy.yml: theek"
```

Ab yeh sach mein chalate hain, chhote roop mein. "Server" ek folder hai, `current` ek parchi (**symlink**) hai jo chalu version par ungli rakhti hai:

```bash file=deploy.sh
#!/usr/bin/env bash
# deploy.sh <version>     dabba: dabbe/<version>/
set -euo pipefail
v="$1"
[ -d "dabbe/$v" ] || { echo "dabba $v nahi hai"; exit 2; }
mkdir -p server/releases
cp -R "dabbe/$v" "server/releases/$v"
purana="$(readlink server/current 2>/dev/null || true)"

lagao() { ln -sfn "$1" server/current; }
lagao "releases/$v"

for i in 1 2 3; do
  mila="$(curl -fsS --max-time 2 "$URL/health" 2>/dev/null || true)"
  [ "$mila" = "ok $v" ] && { echo "live: $v"; exit 0; }
  sleep 0.2
done
echo "smoke fail: '$mila' mila, 'ok $v' chahiye tha"
if [ -n "$purana" ]; then lagao "$purana"; echo "wapas: $purana"; fi
exit 1
```

```sh fail
mkdir -p server dabbe/v1 dabbe/v2 dabbe/v3
echo "ok v1" > dabbe/v1/health
echo "error: DB_URL nahi hai" > dabbe/v2/health
echo "ok v3" > dabbe/v3/health
python3 -m http.server 18516 --bind 127.0.0.1 -d server >/dev/null 2>&1 &
until curl -s -o /dev/null http://127.0.0.1:18516/; do sleep 0.2; done
export URL=http://127.0.0.1:18516/current
bash deploy.sh v1
bash deploy.sh v2; echo "exit $?"
curl -s $URL/health
bash deploy.sh v3
kill $!
```

**Database wala jaal.** Rolling deploy mein kuch der purana aur naya code **dono** chalte hain. Column ka naam seedha badla to purana code toot jata hai:

```python
import sqlite3

def purana_code(db):
    return db.execute("SELECT naam FROM users").fetchall()

def naya_code(db):
    return db.execute("SELECT poora_naam FROM users").fetchall()

def dekho(kadam, db):
    haal = []
    for f in (purana_code, naya_code):
        try:
            f(db); haal.append("chala")
        except sqlite3.OperationalError:
            haal.append("TOOTA")
    print(f"{kadam:<26} purana {haal[0]:<6} naya {haal[1]}")

def nayi_db():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE users (id INTEGER, naam TEXT)")
    db.execute("INSERT INTO users VALUES (1, 'Riya')")
    return db

db = nayi_db()
db.execute("ALTER TABLE users RENAME COLUMN naam TO poora_naam")
dekho("seedha naam badla", db)

db = nayi_db()
db.execute("ALTER TABLE users ADD COLUMN poora_naam TEXT")
db.execute("UPDATE users SET poora_naam = naam")
dekho("1. expand: naya jodo", db)
# yahan naya code deploy hota hai aur dono column mein likhta hai
db.execute("ALTER TABLE users DROP COLUMN naam")
dekho("2. contract: agle hafte", db)
```

### Line by line
- `production` job `staging` ke baad hi chalega. `production` environment mein "Required reviewers" lagao to yahan **rukega**, reviewer ko message jayega. Zyada se zyada 6 log ya team rakh sakte ho, ek ki haan kaafi hai. Environment ke secrets bhi haan ke baad hi khulte hain.
- Dono jagah `version: github.sha`: **wahi dabba**. Production ke liye dobara build kahin nahi hai.
- `cancel-in-progress: false`: aadhe deploy ko kabhi mat kaato. Ek waqt mein ek hi deploy. Line mein default mein ek hi run rukta hai, naya aaya to beech wala hat jata hai. Deploy ke liye yeh theek hai: sabse naya hi chahiye.
- `workflow_dispatch` wala input rollback ka button hai: purana SHA do, bina build, bina migration.
- "Bigda to wapas" tab chalta hai jab app wala step shuru hua ho aur uske baad kuch fail ho. Migration hi fail hui to app chhedi hi nahi, wapas laane ko kuch nahi.
- `until curl ...; do sleep` = server uthne tak ruko. Andaaze wala `sleep 1` dheeme computer par flaky hota hai (Chapter 14).
- Local wale mein `v2` ka health galat aaya, script ne parchi wapas `v1` par kar di. Grahak ko kuch second hi dikkat hui. Smoke test ne **version** bhi milaya. "200 aaya" kaafi nahi, purana version bhi 200 deta hai.
- Migration: seedha badla to purana code toota. Expand mein dono chale. Contract tab jab purana code kahin nahi bacha, agle deploy mein. Isiliye rollback mein migration ulti nahi chalate: purana code naye dhaanche par chalna chahiye.

**Rollback ya roll forward?** Grahak ko dard ho raha hai: pehle rollback, wajah baad mein. Database ka data badal chuka hai aur purana code use nahi samajhta: tabhi jaldi se nayi fix aage bhejo.

**Deploy ke waqt likho:** kaun, kaunsa SHA, kab, kis environment mein. Alarm bajne par pehla sawaal hota hai "abhi kya badla?"

### Galti mat karna
- Staging aur prod ke liye alag build. "Staging par chala tha" ka matlab hi khatam.
- Migration ko app ke shuru hone par chalana. 4 copy ek saath uthengi aur chaaron migration chalayengi.
- Approval mohar ban jana. Dekhne wale ko link do: kya badla, staging ka smoke test, wapsi ka raasta.
- Rollback pehli baar asli incident mein aazmana. Mahine mein ek baar jaan-boojh kar chalao.
- Private repo aur Free plan: environment ke approval jaise niyam sirf public repo par milte hain. Pehle dekh lo.

### Yaad rakho
Ek dabba, pehle staging, database pehle, smoke test, aur wapsi ek button par.

### Practice
Q16.1 `smoke.sh <url> <version>` likho: `/health` 200 ho, version sahi ho, 5 baar tak koshish kare, warna exit 1.
Q16.2 `deploy.sh` mein purane release saaf karo: sirf aakhri 3 rakho, chalu wala kabhi mat hatao.
Q16.3 `phone` column ko `NOT NULL` banana hai, table mein 10 lakh rows hain aur app band nahi ho sakti. Kadam likho.
Q16.4 Staging par sab theek, prod par toota. 5 kaaran socho jo staging nahi dikhata.
Q16.5 Kis haalat mein bina insaan ki haan ke seedha production theek hai? Kya-kya hona chahiye?

## 17. Deploy ke tareeke: naya pul kaise kholein

### Kahani
Purane pul ki jagah naya pul banana hai. (1) Purana todo, 3 mahine sab ruke rahein. (2) Ek-ek lane badlo. (3) Bagal mein poora naya pul banao, ek raat trafik mod do. (4) Naye pul par pehle 5 gaadi bhejo, na hile to 50, phir sab. Deploy ke chaar tareeke yahi hain: **recreate, rolling, blue-green, canary**.

### Matlab kya hai

| Tareeka | Kaise | Band? | Wapsi | Kharcha |
|---|---|---|---|---|
| **Recreate** | sab band, phir naya | haan | dheere | 1x |
| **Rolling** | ek-ek karke badlo | nahi | dheere, ulta rolling | thoda zyada |
| **Blue-green** | poora naya set bagal mein, trafik ek baar mein mode | nahi | turant | 2x, kuch der |
| **Canary** | pehle 1-5% log naye par, number dekho, badhao | nahi | turant, kam log pareshan | thoda zyada + achhi nazar |

- **Feature flag** = deploy aur **release** alag: code live, par switch band (Chapter 9).
- **Dark launch** = naya code asli trafik par chupke se chalta hai, jawab purane ka hi jaata hai. Sirf milate hain.

### Code
Naye version `v2` mein bug hai: har 5 mein se 1 request fail. Har tareeka kitne logon ko dard deta hai? 4 server, har minute 100 log:

```python
def chalao(naam, plan):
    """plan: har minute (v1 par log, v2 par log, jawab hi nahi mila)"""
    toote = sum(v2 * 0.2 + band for v1, v2, band in plan)
    chhota = min(v1 + v2 for v1, v2, band in plan)
    print(f"{naam:<11} pareshan log {toote:>4.0f}  "
          f"sabse kam chalta hissa {chhota}%")

PATA = 3        # bug pakadne mein itne minute, phir wapas purane par
theek = [(100, 0, 0)]

chalao("recreate", [(0, 0, 100)] * 2 + [(0, 100, 0)] * PATA
       + [(0, 0, 100)] * 2)
chalao("rolling", [(75, 25, 0), (50, 50, 0), (25, 75, 0)]
       + [(50, 50, 0), (75, 25, 0)] + theek)
chalao("blue-green", [(0, 100, 0)] * PATA + theek)
chalao("canary 5%", [(95, 5, 0)] * PATA + theek)
```

Rolling ko andar se dekho. `max_unavailable` = ek waqt mein kitne band ho sakte hain:

```python
def rolling(n, max_unavailable, naya_theek=True):
    servers = ["v1"] * n
    print(" ".join(servers))
    for i in range(0, n, max_unavailable):
        tukda = range(i, min(i + max_unavailable, n))
        for j in tukda:
            servers[j] = "--"
        print(" ".join(servers), " <- band, naya uth raha hai")
        if not naya_theek:
            print("health fail: yahin ruk gaye, baaki v1 zinda")
            return
        for j in tukda:
            servers[j] = "v2"
    print(" ".join(servers))

rolling(4, 2)
print()
rolling(4, 1, naya_theek=False)
```

Canary ka faisla insaan nahi, number karein:

```python
import random

def faisla(purana, naya, kam_se_kam=200):
    (n1, e1), (n2, e2) = purana, naya
    if n2 < kam_se_kam:
        return "ruko: data kam"
    r1, r2 = e1 / n1, e2 / n2
    if r2 > 0.01 and r2 > 2 * r1:
        return f"WAPAS: {r1:.1%} -> {r2:.1%}"
    return "aage badho"

def ghoomao(asli_error, seed=1):
    rng = random.Random(seed)
    for percent in (1, 5, 25, 50, 100):
        kul = 4000
        n2 = kul * percent // 100
        n1 = max(kul - n2, 1)
        e1 = sum(rng.random() < 0.005 for _ in range(n1))
        e2 = sum(rng.random() < asli_error for _ in range(n2))
        f = faisla((n1, e1), (n2, e2)) if percent < 100 else "poora"
        print(f"  {percent:>3}%: naye par {n2} log, {f}")
        if f.startswith("WAPAS"):
            return

print("achha version"); ghoomao(0.005)
print("kharab version"); ghoomao(0.04)
```

Dark launch: naya hisaab chupke se milao:

```python
from decimal import ROUND_HALF_UP, Decimal

def purana(p):
    return round(p * 1.05)

def naya(p):
    return int((Decimal(p) * 105 / 100).quantize(0, ROUND_HALF_UP))

alag = []
def bill(p):
    jawab = purana(p)
    try:
        if naya(p) != jawab:          # sirf likho, grahak ko purana hi do
            alag.append((p, jawab, naya(p)))
    except Exception as e:            # naye ka toofaan grahak tak na jaye
        alag.append((p, jawab, repr(e)))
    return jawab

for p in range(1, 1001):
    bill(p)
print(len(alag), "jagah farak, jaise", alag[:3])
```

### Line by line
- Wahi bug: recreate mein 460 log pareshan (jisme 400 ko to jawab hi nahi mila), rolling 45, blue-green 60, canary 3. Bug wahi hai, nuksaan tareeke ne tay kiya. Number is banaye hue misaal ke hain.
- Blue-green mein wapsi turant hai, par bug pakadne tak **sab** naye par the. Isliye switch se pehle green par smoke test, aur `PATA` chhota karne ke liye achhe alarm.
- Rolling mein health fail hote hi ruk gaye: 3 server v1 par zinda. Bina health check ke rolling chaaron ko tod deta.
- Canary ne 1% par "data kam" bola: 40 log se kuch saabit nahi hota. 5% par 200 log mile, tab faisla hua. Kam trafik wali site par canary kaam nahi karta, wahan flag aur pehle apni team ko dikhao.
- Dark launch ne bina kisi grahak ko chhede bataya ki naya gol karna kai daam par alag jawab deta hai. Ab poochho: sahi kaunsa hai?

**Kaise chunein:**

```text
Raat ko 2 minute band chalega?            -> recreate, sabse saral
Aam web app, Kubernetes ya ECS?           -> rolling (wahan default)
Turant wapsi zaroori, 2x kharcha chalega? -> blue-green
Bahut trafik aur achhe metrics?           -> canary
Naya feature, koi bhi tareeka?            -> upar se feature flag bhi
```

Teeno (rolling, blue-green, canary) mein purana aur naya saath zinda rehte hain. Isliye database expand-contract, API purani bhi samjhe, aur session kisi ek server ki memory mein na ho.

### Galti mat karna
- Blue-green mein database bhi do bana dena. Database aam taur par ek hi rehta hai, do hue to likha hua data bat jayega.
- Canary mein sirf error dekhna. Der (latency), order ki ginti, payment bhi dekho. "Buy button gayab" par koi error nahi aata.
- Dark launch mein naya code **likhne** wala kaam bhi kare: do SMS, do payment. Sirf padhne wale kaam ko chupke chalao.
- Purane green ko turant mita dena. Kuch ghante rakho, warna turant wapsi ka fayda gaya.

### Yaad rakho
Bug har tareeke mein aayega. Sawaal yeh hai ki kitne log use dekhenge aur kitni der.

### Practice
Q17.1 Pehle code mein `PATA` ko 30 karo (alarm nahi laga tha). Kaunsa tareeka sabse zyada bigda? Kya sikha?
Q17.2 Blue-green ka chhota class banao: `deploy(v)`, `switch()`, `wapas()`, aur switch sirf tab jab health theek ho.
Q17.3 `faisla()` mein dheemepan (p95) bhi jodo: naya 1.5 guna se dheema ho to wapas.
Q17.4 Tareeka chuno: (a) school ki andar ki attendance app, (b) bade bank ka payment, (c) naya search jo purane se alag jawab deta hai, (d) 20 server ki news site.
Q17.5 Rolling deploy ke beech ek user ka page v1 se aaya aur uska JS file v2 server se maanga gaya, 404. Kyun, aur ilaaj?

## 18. Doosre pipeline tools

### Kahani
Riya ne Activa chalana seekha. Nayi naukri mein bike mili. Pehle din ghabrahat, par brake, accelerator, light, rasta: sab wahi hai, bas jagah alag. GitHub Actions, GitLab CI, Jenkins bhi aise hi hain. Ek ka **idea** samajh liya to doosra ek hafte mein.

### Matlab kya hai

| Idea | GitHub Actions | GitLab CI | Jenkins |
|---|---|---|---|
| File | `.github/workflows/*.yml` | `.gitlab-ci.yml` | `Jenkinsfile` |
| Kaam karne wala | runner | runner | agent |
| Kram | `needs` | `stages`, `needs` | `stage` |
| Kab chale | `on:` | `rules:` | `triggers`, webhook |
| Dobara use | reusable workflow, action | `include`, component | shared library |
| Secret | `secrets.X` | CI/CD variable (masked) | credentials store |
| Manzoori | environment reviewer | `when: manual`, protected environment | `input` step |
| Server kaun sambhale | GitHub | GitLab, ya tum | **tum** |

- **GitLab CI** = repo, issue, CI, registry sab ek jagah. Company apne server par bhi laga sakti hai.
- **Jenkins** = sabse purana, sabse lacheela, plugins ka samundar. Purani companies mein bahut milega.
- **GitOps** = git mein jo likha hai wahi sach. Cluster ke **andar** baitha robot git dekhta rehta hai aur cluster ko waisa banata rehta hai.
- **Argo CD** = Kubernetes ke liye GitOps robot. **Flux** uska saathi.
- **Push deploy** = pipeline server mein ghus kar badalti hai. **Pull deploy** = server khud git se uthata hai. Pipeline ko cluster ki chaabi chahiye hi nahi.

GitOps ke chaar usool (OpenGitOps se): haalat likh kar batao, git jaisi jagah mein version ke saath rakho, robot khud uthaye, aur lagataar milata rahe.

### Code
Wahi CI, GitLab mein:

```yaml file=.gitlab-ci.yml
stages: [jaanch, build, deploy]

default:
  image: python:3.14-slim
  cache:
    key:
      files: [requirements-dev.txt]
    paths: [.pip-cache]

variables:
  PIP_CACHE_DIR: "$CI_PROJECT_DIR/.pip-cache"

test:
  stage: jaanch
  parallel:
    matrix:
      - PYTHON: ["3.13", "3.14"]
  image: python:${PYTHON}-slim
  services: ["postgres:18"]
  variables:
    POSTGRES_PASSWORD: sirf-ci
  script:
    - pip install -r requirements-dev.txt
    - python -m pytest -q --junitxml=report.xml
  artifacts:
    when: always
    reports:
      junit: report.xml
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH

production:
  stage: deploy
  script: ["./scripts/deploy.sh $CI_COMMIT_SHA"]
  environment:
    name: production
    url: https://dukaan.example
  resource_group: production
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
      when: manual
```

Jenkins mein:

```groovy file=Jenkinsfile
pipeline {
  agent { docker { image 'python:3.14-slim' } }
  options {
    timeout(time: 15, unit: 'MINUTES')
    disableConcurrentBuilds()
  }
  stages {
    stage('Jaanch') {
      steps {
        sh 'pip install -r requirements-dev.txt'
        sh 'python -m pytest -q --junitxml=report.xml'
      }
    }
    stage('Production') {
      when { branch 'main' }
      input { message 'Production par bhejein?' }
      steps {
        withCredentials([string(credentialsId: 'deploy-token',
                                variable: 'TOKEN')]) {
          sh './scripts/deploy.sh "$GIT_COMMIT"'
        }
      }
    }
  }
  post { always { junit 'report.xml' } }
}
```

Argo CD ko ek hi baar batate hain ki kahan dekhna hai:

```yaml file=argo-app.yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: dukaan
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/dukaan/deploy-config
    targetRevision: main
    path: production
  destination:
    server: https://kubernetes.default.svc
    namespace: dukaan
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
```

```vsh
yamllint -d relaxed .gitlab-ci.yml argo-app.yaml && echo "YAML theek"
```

Teeno file upar sirf dikhayi hain. GitLab, Jenkins, Argo CD yahan nahi chale. Par GitOps robot ka **dimaag** chhota hai, use khud banate hain:

```python
git = {"api": {"image": "api:1", "copies": 2}, "web": {"copies": 1}}
cluster = {}

def milao(prune=True):
    kaam = []
    for naam, chahiye in git.items():
        if cluster.get(naam) != chahiye:
            kaam.append(("banao" if naam not in cluster else "theek karo")
                        + " " + naam)
            cluster[naam] = dict(chahiye)
    for naam in list(cluster):
        if naam not in git and prune:
            del cluster[naam]
            kaam.append(f"hatao {naam}")
    return kaam or ["sab barabar"]

print("1.", milao())
print("2.", milao())
cluster["api"]["copies"] = 9            # kisi ne haath se badla
print("3.", milao(), "copies:", cluster["api"]["copies"])
git["api"] = {"image": "api:2", "copies": 2}      # PR merge hua
del git["web"]
print("4.", milao())
git["api"] = {"image": "api:1", "copies": 2}      # git revert = rollback
print("5.", milao())
```

### Line by line
- GitLab mein job ka naam hi upar ki chaabi hai, `stages` kram batata hai. `rules` pehli milne wali shart par chalta hai. `resource_group` = ek waqt mein ek deploy, GitHub ke `concurrency` jaisa.
- GitLab service container ka naam `postgres` hota hai (host), `localhost` nahi. Test ka `DATABASE_URL` us hisaab se.
- Jenkinsfile Groovy bhasha mein hai. `withCredentials` ke andar hi token dikhta hai. Shell mein `"$GIT_COMMIT"` single quote ke andar rakha, taaki Groovy use pehle na khole.
- Argo mein `prune: true` = git se hata to cluster se bhi hatao. `selfHeal: true` = kisi ne haath se badla to wapas. Dono bina likhe band rehte hain.
- Kadam 3: haath ka badlaav mit gaya. Yeh **drift** ka ilaaj hai. Emergency mein haath se badalna ho to pehle sync roko, phir git mein bhi likho.
- Kadam 5: rollback = `git revert`. Kaun, kab, kyun, sab git mein. Yahi GitOps ka sabse bada fayda.

GitOps mein CI ka aakhri kadam deploy nahi hota. CI image banati hai aur **config wali repo** mein image ka digest badalne ka PR kholti hai. App ka code aur deploy ki config aksar alag repo mein rakhte hain, warna har config badlaav naya build chala dega.

**Kaunsa chunein?**

- Code GitHub par: Actions. GitLab par: GitLab CI. Bina kaaran teesra mat lao.
- Jenkins: jab pehle se hai, ya bilkul ajeeb zaroorat hai. Naye project mein uske server, plugin aur suraksha ka kaam gin lo.
- Kubernetes par kai apps: CI + Argo CD. Ek chhoti app: seedha pipeline se deploy theek hai.

### Galti mat karna
- Saara logic YAML mein. Use `scripts/test.sh`, `scripts/deploy.sh` mein rakho. YAML sirf bulaye. Tab apne computer par bhi chalta hai aur tool badalna 2 din ka kaam hai, 2 mahine ka nahi.
- GitOps repo mein secret seedha likhna. Secret manager se laane wala tareeka lo (External Secrets jaise).
- Jenkins ke plugin saal bhar update na karna. Woh server har chaabi jaanta hai.
- "Hamara tool purana hai isliye deploy dheema hai." Aksar dheema test hai, tool nahi.

### Yaad rakho
Idea seekho, button nahi. Logic script mein, git mein likha hi sach.

### Practice
Q18.1 GitHub ke `if: github.ref == 'refs/heads/main'`, `needs: test`, `environment: production` ko GitLab ke shabdon mein likho.
Q18.2 `milao()` mein "dry run" jodo: kya karega sirf bataye, kare nahi.
Q18.3 Push deploy aur pull deploy: suraksha ke hisaab se kaunsa behtar aur kyun?
Q18.4 Tumhare CI ke 60 line shell YAML mein hain. Inhe script mein nikaalne ke kadam aur 3 fayde likho.
Q18.5 GitLab ki file mein galti dhoondo: `stage: tset` likha hai par `stages` mein `test` hai. Python se aisi galti pakadne wala chhota jaanch likho.

## Revision Test 3

R3.1 Event, workflow, job, step, runner, action: chhe shabd, chhe line.
R3.2 Cache aur artifact mein farak. Ek-ek example.
R3.3 Matrix badalne par ruleset ka required check kyun toot jata hai, aur `jaanch` job kaise bachata hai?
R3.4 `pull_request` aur `pull_request_target` ka farak, aur khatra kis kadam se shuru hota hai.
R3.5 "Build once, promote many" tootne ka ek asli nuksaan batao.
R3.6 Expand-contract ko 4 kadam mein likho, jab `price` column ko `price_paise` banana hai.
R3.7 Canary mein 40 log ke number par faisla kyun nahi lete?
R3.8 Ek workflow likho jo `v*` tag par chale, sirf padhne ki ijazat ho, aur tag ka naam surakshit tareeke se chhape. actionlint se jaancho.

## Project 3: Apna CI Runner aur Poori Pipeline

**Goal:** Do cheezein. (1) Python mein chhota **CI runner** jo GitHub ki workflow file padh kar uske `run:` steps tumhare computer par chalaye. Isse samajh aayega ki runner jaadu nahi hai. (2) Ek app ki poori pipeline: `ci.yml` aur `deploy.yml`, actionlint se jaanchi hui.

**Kaise dikhega:**

```text
$ python runner.py .github/workflows/ci.yml
== lint
   ok    Syntax
== test
   skip  actions/checkout (uses)
   ok    Tests
== jaanch
   ok    Sab theek?
lint: success, test: success, jaanch: success

(ek test todne par)
== test
   FAIL  Tests (exit 1)
== build: skipped
== jaanch
   FAIL  Sab theek? (exit 1)
```

**Niyam:**

- Runner `needs` ka kram samjhe. Zaroori job fail ho to agla `skipped`, sivaye `if: always()` ke.
- Step `bash -e` se chale, jaise GitHub par. Fail hua to us job ke baaki steps nahi.
- `env` (workflow, job, step) milna chahiye. `$GITHUB_OUTPUT` ki file mile, aur `${{ needs.x.result }}` samjhe.
- `uses:` wale steps chhod do aur saaf likho ki chhoda.
- Anjaan `${{ }}` par chup mat raho, error do.
- Dono workflow mein: `permissions`, `timeout-minutes`, SHA pin, aur koi doosre ka text `run:` mein seedha nahi.

**Steps:**

1. YAML padho. Dhyan: PyYAML `on:` ko kya bana deta hai?
2. Jobs ko `needs` ke hisaab se kram mein lagao. Gol chakkar mile to error.
3. `${{ }}` badalne wala function: `needs`, `env`, `matrix` kaafi hai.
4. Steps chalao, nateeja yaad rakho.
5. Chhoti app, `ci.yml` (lint, test, build, jaanch) aur `deploy.yml` (staging, production, rollback).
6. Hara run dikhao, phir ek test tod kar laal run.
7. `actionlint` aur `sha_jaanch.py` dono file par.

**Extra challenge:** `strategy.matrix` jodo, aur bina `needs` wale jobs `ThreadPoolExecutor` se ek saath chalao. Phir dono workflow apni asli public repo mein daalo aur GitHub ka log apne runner ke output se milao. Asli duniya mein aisa hi ek auzaar `act` naam ka hai, jo Docker se chalta hai.
