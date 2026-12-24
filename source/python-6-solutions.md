### Q45.1
```python
from pathlib import Path

photos = Path("photos")
photos.mkdir(exist_ok=True)
for naam in ["mela.jpg", "aam.jpg", "ghar.jpg", "note.txt"]:
    (photos / naam).touch()

print(sorted(p.stem for p in photos.glob("*.jpg")))
```
`touch()` khaali file banata hai. `glob` ka order pakka nahi hota, isliye `sorted`.
### Q45.2
```python
import csv, io

f = io.StringIO("naam,daam\npen,10\nbag,\nkaapi,abc\nscale,5\n")
kul, kharab = 0, []
reader = csv.DictReader(f)
for row in reader:
    try:
        kul += int(row["daam"])
    except ValueError:
        kharab.append(reader.line_num)
print("Kul:", kul, "| kharab lines:", kharab)
```
`io.StringIO` memory mein bani nakli file hai. `line_num` file ki asli line batata hai, header ko gin kar.
### Q45.3
```python
from pathlib import Path

def andar_hai(folder: Path, naam: str) -> bool:
    poora = (folder / naam).resolve()
    return poora.is_relative_to(folder.resolve())

data = Path("data")
for naam in ["jan.csv", "../secret.txt", "a/../b.csv", "/etc/passwd"]:
    print(naam, andar_hai(data, naam))
```
`resolve()` pehle `..` ko suljhata hai, tab jaanch hoti hai. `/etc/passwd` jaisa poora pata `/` ke baad folder ko hi bhula deta hai, woh bhi pakda gaya.
### Q45.4
```python
import csv
from pathlib import Path

Path("sab.csv").write_text(
    "naam,daam\npen,10\nbag,900\ntiffin,250\n", encoding="utf-8")

with (open("sab.csv", newline="", encoding="utf-8") as andar,
      open("mehenge.csv", "w", newline="", encoding="utf-8") as bahar):
    r = csv.DictReader(andar)
    w = csv.DictWriter(bahar, fieldnames=r.fieldnames)
    w.writeheader()
    for row in r:                      # ek waqt mein ek hi row
        if int(row["daam"]) > 100:
            w.writerow(row)

print(Path("mehenge.csv").read_text(encoding="utf-8"))
```
### Q45.5
`write_text` pehle file ko khaali karta hai, phir likhta hai. Beech mein program band ho, disk bhar jaye, ya koi doosra program usi pal padh le, to use aadhi ya khaali file milegi. `pakka_likho` mein asli file tab tak nahi chhedi jaati jab tak nayi poori taiyaar na ho.
### Q46.1
```python
from datetime import datetime
from zoneinfo import ZoneInfo

t = datetime(2026, 1, 5, 18, 0, tzinfo=ZoneInfo("Asia/Kolkata"))
for z in ["Asia/Tokyo", "America/New_York"]:
    print(z, t.astimezone(ZoneInfo(z)).strftime("%d %b %H:%M"))
```
### Q46.2
```python
from datetime import date

def umar(janm: date, aaj: date) -> int:
    abhi_nahi_aaya = (aaj.month, aaj.day) < (janm.month, janm.day)
    return aaj.year - janm.year - abhi_nahi_aaya

janm = date(2015, 8, 15)
print(umar(janm, date(2026, 8, 14)), umar(janm, date(2026, 8, 15)))
```
`True` ganit mein 1 hota hai, isliye birthday se pehle ek saal kam hua. `days / 365` se mat nikaalo, leap saal gadbad karega.
### Q46.3
```python
from datetime import datetime, UTC

likhe = ["2026-01-05T10:00:00+05:30", "2026-01-05T04:00:00Z",
         "2026-01-05T01:00:00-05:00"]
utc = sorted(datetime.fromisoformat(x).astimezone(UTC) for x in likhe)
for t in utc:
    print(t.isoformat())
print("Sabse purana:", utc[0].strftime("%H:%M UTC"))
```
Sirf text ko sort karte to galat jawab aata, kyunki `01:00` wala asal mein sabse baad ka hai.
### Q46.4
Teen sawaal: pehla number din hai ya mahina? `26` ka matlab 2026 hi hai na? Samay bhi hai kya, aur kis zone ka? Phir CSV banane wale se kaho ki aage se `2026-06-05` (ISO) likhe.
### Q46.5
```python
from datetime import datetime, timedelta, UTC

def kitna_pehle(tab: datetime, abhi: datetime) -> str:
    minute = int((abhi - tab).total_seconds() // 60)
    if minute < 1:
        return "abhi abhi"
    if minute < 60:
        return f"{minute} minute pehle"
    if minute < 24 * 60:
        return f"{minute // 60} ghante pehle"
    return f"{minute // (24 * 60)} din pehle"

abhi = datetime(2026, 1, 5, 12, 0, tzinfo=UTC)
for d in [timedelta(seconds=20), timedelta(minutes=5),
          timedelta(hours=3), timedelta(days=2, hours=5)]:
    print(kitna_pehle(abhi - d, abhi))
```
`.seconds` nahi, `total_seconds()` lo. `.seconds` mein din shamil nahi hote.
### Q47.1
```python
import re
from collections import Counter

text = """Aam meetha hai. Kela bhi meetha hai.
Aam garmi mein aata hai, kela hamesha."""
shabd = re.findall(r"\w+", text.lower())
print(Counter(shabd).most_common(3))
```
### Q47.2
```python
from collections import deque

pichhle = deque(maxlen=3)
for m in [50, 70, 90, 80, 60]:
    pichhle.append(m)
    if len(pichhle) == 3:
        print(list(pichhle), sum(pichhle) / 3)
```
### Q47.3
```python
from enum import StrEnum

class Rang(StrEnum):
    LAAL = "laal"
    HARA = "hara"

def rang_lo(text):
    try:
        return Rang(text.strip().lower())
    except ValueError:
        sahi = ", ".join(Rang)
        return f"{text!r} nahi chalega. Inme se chuno: {sahi}"

print(rang_lo(" Laal "))
print(rang_lo("neela"))
```
### Q47.4
```python
from itertools import islice

def tukde(cheezein, n):
    it = iter(cheezein)
    while tukda := tuple(islice(it, n)):
        yield tukda

print(list(tukde(range(7), 3)))
```
`:=` ek saath naam bhi rakhta hai aur value bhi deta hai. Khaali tuple jhooth hai, isliye loop ruk gaya. Python 3.12 se yahi kaam `itertools.batched` bhi karta hai.
### Q47.5
```python
import heapq
from itertools import count

line, number = [], count()

def aao(kitna_zaroori, naam):
    heapq.heappush(line, (kitna_zaroori, next(number), naam))

for z, n in [(1, "saans"), (3, "khaansi"), (2, "chot"), (1, "dard")]:
    aao(z, n)
while line:
    print(heapq.heappop(line)[2])
```
Beech wala number aane ka kram hai. Barabar zaroori ho to jo pehle aaya woh pehle. Isse yeh bhi hota hai ki Python ko kabhi naam ya object ki tulna nahi karni padti.
### Q48.1
- server shuru hua: `INFO`
- disk 90% bhari: `WARNING` (kaam chal raha hai, par dhyan do)
- payment save nahi hui: `ERROR`
- loop ka chakkar 5: `DEBUG`
### Q48.2
```python
import csv, io, logging, sys

logging.basicConfig(level="INFO", stream=sys.stdout,
                    format="%(levelname)s %(message)s")
log = logging.getLogger("csv")

def padho(f):
    sahi = kharab = 0
    r = csv.DictReader(f)
    for row in r:
        try:
            int(row["daam"])
            sahi += 1
        except ValueError:
            kharab += 1
            log.warning("line %d chhodi: daam=%r", r.line_num, row["daam"])
    log.info("sahi=%d kharab=%d", sahi, kharab)

padho(io.StringIO("naam,daam\npen,10\nbag,abc\nscale,5\n"))
```
### Q48.3
```python
import logging, re, sys

class PhoneChhupao(logging.Filter):
    def filter(self, record):
        text = record.getMessage()
        record.msg = re.sub(r"\b\d{10}\b", "XXXXXXXXXX", text)
        record.args = ()
        return True               # False dete to line hi gayab ho jaati

h = logging.StreamHandler(sys.stdout)
h.addFilter(PhoneChhupao())
logging.basicConfig(level="INFO", handlers=[h])
logging.info("OTP bheja %s par, order %d", "9876543210", 51)
```
Filter **handler** par lagaya. Logger par lagate to uske bachche loggers ke messages us filter se nahi guzarte.
### Q48.4
```python
import json, logging, sys

class JsonFormatter(logging.Formatter):
    def format(self, r):
        data = {"level": r.levelname, "msg": r.getMessage()}
        if r.exc_info:
            data["error"] = self.formatException(r.exc_info)
        return json.dumps(data)

r = logging.LogRecord("x", logging.ERROR, "x.py", 1, "hisaab ruka",
                      None, None)
try:
    1 / 0
except ZeroDivisionError:
    r.exc_info = sys.exc_info()

data = json.loads(JsonFormatter().format(r))
print(list(data), "|", data["error"].splitlines()[-1])
```
Asli code mein `log.exception(...)` yeh record khud banata hai.
### Q48.5
Apna akela server (VM) hai: ghoomti file (`RotatingFileHandler`) ya system ka log service. Docker, Kubernetes ya cloud: **stdout**. Wahan dabba kabhi bhi mitaya ja sakta hai aur file uske saath jaati hai. Platform stdout ko khud ikattha karta hai.
### Q49.1
```python file=namaste.py
import argparse

p = argparse.ArgumentParser(prog="namaste")
p.add_argument("naam")
p.add_argument("--baar", type=int, default=1)
args = p.parse_args()
for _ in range(args.baar):
    print("Namaste", args.naam)
```
```vsh
python namaste.py Riya --baar 2
```
### Q49.2
```python
import argparse

p = argparse.ArgumentParser(prog="todo")
sub = p.add_subparsers(dest="kaam", required=True)

jodo = sub.add_parser("jodo", help="naya kaam")
jodo.add_argument("text")
dikhao = sub.add_parser("dikhao", help="list dekho")
dikhao.add_argument("--sab", action="store_true")

print(p.parse_args(["jodo", "doodh"]))
print(p.parse_args(["dikhao", "--sab"]))
```
`action="store_true"`: flag likha to `True`, nahi likha to `False`. `git add`, `git log` bhi aise hi sub-command hain.
### Q49.3
```python file=jod.py
import sys

def main() -> int:
    kul = 0
    for n, line in enumerate(sys.stdin, start=1):
        try:
            kul += int(line)
        except ValueError:
            print(f"line {n} number nahi: {line.strip()!r}",
                  file=sys.stderr)
            return 1
    print(kul)
    return 0

sys.exit(main())
```
```vsh
printf '5\n7\n' | python jod.py
printf '5\nsaat\n' | python jod.py || echo "exit code: $?"
```
### Q49.4
```python
def setting(naam, cli, env, default):
    if cli is not None:
        return cli
    if naam in env:
        return int(env[naam])
    return default

env = {"TOP": "3"}
print(setting("TOP", 5, env, 2), setting("TOP", None, env, 2),
      setting("TOP", None, {}, 2), setting("TOP", 0, env, 2))
```
`cli or env...` likhte to `0` jhooth samajh kar chhoot jaata. Isliye `is not None`.
### Q49.5
```python file=bikri.py
import sys

def main(argv):
    try:
        with open(argv[0], encoding="utf-8") as f:
            print("lines:", len(f.readlines()))
        return 0
    except FileNotFoundError:
        print("file nahi mili", file=sys.stderr)
        return 1
```
```python pytest
from bikri import main

def test_sahi(tmp_path, capsys):
    p = tmp_path / "a.csv"
    p.write_text("x\ny\n")
    assert main([str(p)]) == 0
    assert capsys.readouterr().out == "lines: 2\n"

def test_gayab(capsys):
    assert main(["gayab.csv"]) == 1
    likha = capsys.readouterr()
    assert likha.out == "" and "nahi mili" in likha.err
```
`capsys` print pakadta hai. Error par stdout khaali hona bhi jaancha.
### Q50.1
Spelling: `2.3.2` (PATCH). Naya option: `2.4.0` (MINOR, PATCH wapas 0). Function ka naam badla: `3.0.0` (MAJOR), kyunki purana naam bulane wale ka code tootega.
### Q50.2
`dependencies` = chalane wale ko chahiye. `dev` = sirf banane wale ko, install karne wale ko nahi milta. `httpx2` aur `python-dotenv` pehle mein, `pytest` aur `ruff` dev mein.
### Q50.3
```python
def saaf_galat(x, bhoolo=[]):
    bhoolo.append(x)
    return bhoolo

print(saaf_galat("a"), saaf_galat("b"))

def saaf(x, bhoolo=None):
    bhoolo = [] if bhoolo is None else bhoolo
    bhoolo.append(x)
    return bhoolo

print(saaf("a"), saaf("b"))
```
Default list function bante waqt **ek hi baar** banti hai. Har call wahi purani list use karti hai. (Pehli line mein dono baar same list chhapi.)
### Q50.4
`pyproject.toml` kehta hai "httpx2 2.0 ya upar". Aaj uska matlab ek version, agle mahine doosra. Lock file likhti hai ki theek kaunse version the, un packages ke bhi jo tumne naam se maange nahi the. Isliye tumhare laptop, dost ke laptop aur server par same cheez lagti hai.
### Q50.5
```text
ganit/
  pyproject.toml      [project.scripts] ganit = "ganit.cli:main"
  uv.lock
  README.md
  .gitignore
  src/
    ganit/
      __init__.py
      jod.py
      cli.py
  tests/
    test_jod.py
    test_cli.py
```
### Q51.1
- 401: nahi. Chaabi galat hai, dohrane se sahi nahi hogi.
- Timeout par GET: haan. GET kuch badalta nahi.
- 503: haan, backoff ke saath.
- 422: nahi. Data theek karo.
- "Paise bhejo" POST: andha nahi. Pehle poochho ki pichhla hua ya nahi, ya idempotency key ke saath bhejo.
### Q51.2
```python
import time

def koshish(kaam, kitni=3, ruko=time.sleep):
    for n in range(kitni):
        try:
            return kaam()
        except ConnectionError:
            if n == kitni - 1:
                raise
            ruko(2 ** n)

ruka = []
jawab = iter([ConnectionError(), ConnectionError(), "mil gaya"])

def kaam():
    x = next(jawab)
    if isinstance(x, Exception):
        raise x
    return x

print(koshish(kaam, ruko=ruka.append), ruka)
```
`ruko=ruka.append` se test turant khatam hua, aur hume pata bhi chala ki 1 phir 2 second rukta.
### Q51.3
```python
def kitna_ruko(headers, default=1.0, max_=60.0):
    try:
        second = float(headers.get("Retry-After", ""))
    except ValueError:
        return default
    return min(max(second, 0.0), max_)

print(kitna_ruko({"Retry-After": "7"}), kitna_ruko({}),
      kitna_ruko({"Retry-After": "kal"}),
      kitna_ruko({"Retry-After": "99999"}))
```
Had zaroori hai, nahi to server ki ek galti se program din bhar soya rahega. Yeh header kabhi-kabhi poori tareekh bhi hota hai, tab yahan default lagega.
### Q51.4
```python pytest
import httpx2

def mausam(c: httpx2.Client, shehar: str) -> str:
    r = c.get("/mausam", params={"shehar": shehar})
    r.raise_for_status()
    return f"{r.json()['temp']} degree"

def test_mausam():
    def nakli(req: httpx2.Request) -> httpx2.Response:
        assert req.url.params["shehar"] == "Jaipur"
        return httpx2.Response(200, json={"temp": 31})

    c = httpx2.Client(transport=httpx2.MockTransport(nakli),
                      base_url="https://nakli.test")
    assert mausam(c, "Jaipur") == "31 degree"
```
### Q51.5
```python
import asyncio
import httpx2

chal_rahe = sabse_zyada = 0

async def nakli(req):
    global chal_rahe, sabse_zyada
    chal_rahe += 1
    sabse_zyada = max(sabse_zyada, chal_rahe)
    await asyncio.sleep(0.02)
    chal_rahe -= 1
    return httpx2.Response(200, json={"daam": len(req.url.path) * 10})

async def main():
    had = asyncio.Semaphore(2)
    async with httpx2.AsyncClient(
            transport=httpx2.MockTransport(nakli),
            base_url="https://nakli.test") as c:
        async def daam(naam):
            async with had:
                return (await c.get(f"/{naam}")).json()["daam"]
        naam = ["pen", "bag", "kaapi", "scale", "rubber"]
        print(dict(zip(naam, await asyncio.gather(*map(daam, naam)))))
    print("Ek saath zyada se zyada:", sabse_zyada)

asyncio.run(main())
```
`Semaphore(2)` = do hi token wala darwaza. Doosre ke server ko 5000 requests ek saath mat maaro.
### Q52.1
`(1000, 100)` wale se. `> 1000` hota to 1000 par chhoot 0 aati. Yahi had ka test hai.
### Q52.2
```python file=diary.py
import os

def likho(text):
    with open(os.environ["DIARY"], "a", encoding="utf-8") as f:
        f.write(text + "\n")
```
```python pytest
from diary import likho

def test_likho(tmp_path, monkeypatch):
    p = tmp_path / "d.txt"
    monkeypatch.setenv("DIARY", str(p))
    likho("pehla")
    likho("doosra")
    assert p.read_text(encoding="utf-8") == "pehla\ndoosra\n"
```
### Q52.3
```python file=khel.py
import random

def paasa():
    return "Jeet gaye" if random.randint(1, 6) == 6 else "Phir se"
```
```python pytest
import pytest
import khel

@pytest.mark.parametrize("n, jawab", [(6, "Jeet gaye"), (5, "Phir se")])
def test_paasa(monkeypatch, n, jawab):
    monkeypatch.setattr(khel.random, "randint", lambda a, b: n)
    assert khel.paasa() == jawab
```
### Q52.4
```python pytest
from hypothesis import given, strategies as st

@given(st.lists(st.integers()))
def test_sort(x):
    y = sorted(x)
    assert len(y) == len(x)
    assert all(a <= b for a, b in zip(y, y[1:]))
```
### Q52.5
```python file=dabba.py
from itertools import groupby

def dabao(s: str) -> list[tuple[int, str]]:
    return [(len(list(g)), k) for k, g in groupby(s)]

def kholo(tukde: list[tuple[int, str]]) -> str:
    return "".join(k * n for n, k in tukde)
```
```python pytest
from dabba import dabao, kholo
from hypothesis import given, strategies as st

@given(st.text())
def test_wapas(s):
    assert kholo(dabao(s)) == s
```
Ginti aur akshar ko ek text mein mila dena hi galti thi. Alag rakha to koi bhi akshar chalega.
### Q53.1
```python
import pandas as pd

df = pd.DataFrame({"din": ["som", "som", "mangal", "mangal"],
                   "daam": [10, 40, 10, 900], "kitne": [5, 2, 8, 0]})
df["kul"] = df["daam"] * df["kitne"]
print(df.groupby("din", sort=False)["kul"].sum())
```
### Q53.2
```python
def alag_naam(naamon):
    dekhe, mile = set(), []
    for n in naamon:
        n = n.strip().lower()
        if n not in dekhe:
            dekhe.add(n)
            mile.append(n)
    return mile

print(alag_naam([" Riya", "aman", "riya ", "Om"]))
```
`set` jaldi batata hai "dekha ya nahi", `list` order yaad rakhti hai. Chhota tareeka: `list(dict.fromkeys(...))`.
### Q53.3
```python
import timeit

shabd = "main mele mein jalebi aur kachori khaunga".split() * 100

def loop():
    out = []
    for s in shabd:
        if len(s) > 5:
            out.append(s)
    return out

def comp():
    return [s for s in shabd if len(s) > 5]

print(loop() == comp(), len(comp()))
t1 = min(timeit.repeat(loop, number=200, repeat=5))
t2 = min(timeit.repeat(comp, number=200, repeat=5))
print("dono naape gaye:", t1 > 0 and t2 > 0)
```
`repeat` 5 baar naapta hai. Sabse **chhota** number lo, kyunki baaki mein computer ke doosre kaam ka shor hai. Apne computer par `t1` aur `t2` print karke dekho.
### Q53.4
```python
from dataclasses import dataclass

@dataclass(slots=True)
class Point:
    x: int
    y: int

p = Point(1, 2)
print(p)
try:
    p.z = 1
except AttributeError as e:
    print(type(e).__name__)
```
Memory bachi, aur spelling ki galti (`p.yy = 5`) bhi pakdi jayegi.
### Q53.5
C++ se sirf 0.1 second wala hissa tez hoga. 0.9 second ka intezaar wahi rahega. Pehle database query theek karo (index, kam queries), cache lagao. Naapo, phir faisla karo.
### R8.1
`Counter`; `deque(maxlen=10)`; `heapq`; `Enum` (ya `StrEnum`).
### R8.2
Pehli: password log mein chala gaya. Use hatao, sirf `user_id` likho. Doosri: error chup-chaap kha li, kabhi pata nahi chalega. Sahi error pakdo aur `log.exception(...)` likho, ya error ko upar jaane do.
### R8.3
```python
from datetime import datetime, UTC

t = datetime.fromisoformat("2026-03-31T23:30:00+05:30")
print(t.astimezone(UTC).isoformat())
t = datetime.fromisoformat("2026-04-01T02:00:00+05:30")
print(t.astimezone(UTC).isoformat())
```
Pehla dono jagah March hi hai. Doosra India mein 1 April hai par UTC mein 31 March. UTC ke hisaab se mahina kaatoge to 1 April subah ki bikri March mein chali jayegi. Isliye report ka mahina dukaan ke zone mein kaato: India ke mahine ki shuruaat aur ant nikaalo, phir unhe UTC mein badal kar dhoondo.
### R8.4
Exit code (0 ke alawa kuch) aur stderr par saaf message. Robot exit code dekh kar tumhe khabar karega.
### R8.5
Server chup ho gaya to program hamesha latka rahega, aur dheere-dheere saare workers aise hi atak jayenge. `POST` ka andha retry ek hi order ya payment do baar bana sakta hai.
### R8.6
SMS bhejne wali cheez bahar se do:
```python
from unittest.mock import Mock

def jaldi(data, sms):
    sms.bhejo(f"{len(data)} cheezein aayi")

sms = Mock(spec=["bhejo"])
jaldi([1, 2], sms)
print(sms.bhejo.call_args)
```
### R8.7
Git mein: `src/`, `tests/`, `pyproject.toml`, `uv.lock`. Nahi: `.env` (chaabi hai) aur `.venv` (dobara ban jaata hai, bhaari hai). `.env` ki jagah `.env.example`.
### R8.8
`groupby` sirf **saath khadi** cheezein jodta hai. Ilaaj: pehle usi key se `sort` karo, ya `defaultdict(list)` mein daalte jao.
### P9
Dhaancha:
```toml file=pyproject.toml
[project]
name = "bikri"
version = "0.1.0"
description = "Bikri ki CSV se report"
requires-python = ">=3.12"
dependencies = ["httpx2>=2.0", "tenacity>=9.2"]

[project.scripts]
bikri = "bikri.cli:run"

[dependency-groups]
dev = ["coverage", "mypy", "pytest", "ruff"]

[build-system]
requires = ["uv_build>=0.13,<0.15"]
build-backend = "uv_build"

[tool.ruff]
line-length = 80

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "S"]
per-file-ignores = { "tests/*" = ["S101"] }

[tool.mypy]
strict = true
files = ["src"]

[tool.pytest]
testpaths = ["tests"]
pythonpath = ["src"]

[tool.coverage.run]
branch = true
source = ["bikri"]
```
```python file=src/bikri/__init__.py
"""bikri: CSV aur daam ki API se report banata hai."""
```
```python file=src/bikri/settings.py
import os
from collections.abc import Mapping
from dataclasses import dataclass, field


class SettingError(Exception):
    pass


@dataclass(frozen=True, slots=True)
class Settings:
    api_url: str
    api_key: str = field(repr=False)  # print mein chaabi na dikhe
    timeout: float = 5.0


def settings_lo(env: Mapping[str, str] = os.environ) -> Settings:
    url = env.get("BIKRI_API_URL", "")
    if not url:
        raise SettingError("BIKRI_API_URL set karo")
    try:
        timeout = float(env.get("BIKRI_TIMEOUT", "5"))
    except ValueError:
        raise SettingError("BIKRI_TIMEOUT number hona chahiye") from None
    return Settings(url, env.get("BIKRI_API_KEY", ""), timeout)
```
```python file=src/bikri/data.py
import csv
import logging
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

log = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class Bikri:
    cheez: str
    kitne: int


def padho(path: Path) -> Iterator[Bikri]:
    """Sahi rows ek-ek karke deta hai, kharab ko log karke chhodta hai."""
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            naam = (row.get("cheez") or "").strip().lower()
            text = (row.get("kitne") or "").strip()
            if not naam:
                log.warning("line %d chhodi: naam nahi", reader.line_num)
            elif not (text.isascii() and text.isdigit()):
                log.warning(
                    "line %d chhodi: kitne galat hai: %r",
                    reader.line_num,
                    text,
                )
            else:
                yield Bikri(naam, int(text))
```
```python file=src/bikri/api.py
import logging
from decimal import Decimal
from types import TracebackType
from typing import Self
from urllib.parse import quote

import httpx2
from tenacity import (
    RetryCallState,
    retry,
    retry_if_exception,
    stop_after_attempt,
    wait_exponential_jitter,
)

from bikri.settings import Settings

log = logging.getLogger(__name__)
PHIR_SE = {429, 502, 503, 504}


def _phir_se(e: BaseException) -> bool:
    if isinstance(e, httpx2.HTTPStatusError):
        return e.response.status_code in PHIR_SE
    return isinstance(e, httpx2.TransportError)


def _batao(s: RetryCallState) -> None:
    log.info("API koshish %d fail, phir se", s.attempt_number)


class DaamAPI:
    def __init__(
        self, s: Settings, transport: httpx2.BaseTransport | None = None
    ) -> None:
        self._c = httpx2.Client(
            base_url=s.api_url,
            timeout=s.timeout,
            headers={"Authorization": f"Bearer {s.api_key}"},
            transport=transport,
        )

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        t: type[BaseException] | None,
        e: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self._c.close()

    @retry(
        retry=retry_if_exception(_phir_se),
        stop=stop_after_attempt(4),
        wait=wait_exponential_jitter(multiplier=0.2, max=5, jitter=0.2),
        before_sleep=_batao,
        reraise=True,
    )
    def daam(self, cheez: str) -> Decimal | None:
        r = self._c.get(f"/daam/{quote(cheez, safe='')}")
        if r.status_code == 404:
            return None
        r.raise_for_status()
        return Decimal(r.json()["daam"])
```
```python file=src/bikri/report.py
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from decimal import Decimal

from bikri.data import Bikri


@dataclass(frozen=True, slots=True)
class Line:
    cheez: str
    kitne: int
    rupaye: Decimal


def hisaab(
    bikri: Iterable[Bikri], daam: Callable[[str], Decimal | None]
) -> tuple[list[Line], list[str]]:
    """(paise ke hisaab se lines, jinka daam nahi mila)"""
    ginti: Counter[str] = Counter()
    for b in bikri:
        ginti[b.cheez] += b.kitne
    lines, gayab = [], []
    for cheez, n in ginti.items():
        d = daam(cheez)
        if d is None:
            gayab.append(cheez)
        else:
            lines.append(Line(cheez, n, d * n))
    lines.sort(key=lambda x: (-x.rupaye, x.cheez))
    return lines, gayab


def text(lines: list[Line], top: int) -> str:
    kul = sum((x.rupaye for x in lines), Decimal(0))
    out = [f"{'cheez':<12}{'kitne':>10}{'rupaye':>12}"]
    for x in lines[:top]:
        out.append(f"{x.cheez:<12}{x.kitne:>10}{x.rupaye:>12.2f}")
    out.append(f"{'KUL':<22}{kul:>12.2f}")
    return "\n".join(out)
```
```python file=src/bikri/cli.py
import argparse
import logging
import sys
from pathlib import Path

import httpx2

from bikri.api import DaamAPI
from bikri.data import padho
from bikri.report import hisaab, text
from bikri.settings import SettingError, settings_lo

log = logging.getLogger("bikri")


def ek_ya_zyada(s: str) -> int:
    n = int(s)
    if n < 1:
        raise ValueError
    return n


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="bikri", description="Bikri ki report")
    p.add_argument("file", type=Path)
    p.add_argument("--top", type=ek_ya_zyada, default=10)
    p.add_argument("-v", "--verbose", action="store_true")
    args = p.parse_args(argv)
    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(levelname)s %(message)s",
        stream=sys.stderr,
        force=True,
    )
    logging.getLogger("httpx2").setLevel(logging.WARNING)
    try:
        s = settings_lo()
    except SettingError as e:
        log.error("%s", e)
        return 2
    try:
        with DaamAPI(s) as api:
            lines, gayab = hisaab(padho(args.file), api.daam)
    except FileNotFoundError:
        log.error("file nahi mili: %s", args.file)
        return 1
    except httpx2.HTTPError as e:
        log.error("API se daam nahi mile: %s", type(e).__name__)
        return 1
    for cheez in gayab:
        log.warning("daam nahi mila: %s", cheez)
    print(text(lines, args.top))
    return 0


def run() -> None:
    sys.exit(main())
```
Tests. Koi internet nahi, koi asli rukna nahi:
```python file=tests/test_bikri.py
from decimal import Decimal

import httpx2
import pytest

from bikri import cli
from bikri.api import DaamAPI
from bikri.data import Bikri, padho
from bikri.report import hisaab, text
from bikri.settings import SettingError, Settings, settings_lo

S = Settings("https://nakli.test", "k")


@pytest.fixture(autouse=True)
def turant(monkeypatch):
    monkeypatch.setattr(DaamAPI.daam.retry, "sleep", lambda s: None)


def api(*jawab):
    baaki = iter(jawab)
    return DaamAPI(S, httpx2.MockTransport(lambda req: next(baaki)))


def test_csv(tmp_path, caplog):
    p = tmp_path / "a.csv"
    p.write_text("cheez,kitne\n Pen ,3\n,1\nbag,do\nbag,\n")
    assert list(padho(p)) == [Bikri("pen", 3)]
    assert [r.args[0] for r in caplog.records if r.args] == [3, 4, 5]


def test_retry_ke_baad_mila():
    a = api(httpx2.Response(503), httpx2.Response(200, json={"daam": "9.5"}))
    assert a.daam("pen") == Decimal("9.5")


def test_404_par_ek_hi_koshish():
    assert api(httpx2.Response(404)).daam("jaadu") is None


def test_chaar_ke_baad_haar():
    with pytest.raises(httpx2.HTTPStatusError):
        api(*[httpx2.Response(503)] * 4).daam("pen")


def test_chaabi_header_mein():
    def dekho(req):
        assert req.headers["Authorization"] == "Bearer k"
        assert req.url.raw_path == b"/daam/a%2Fb"
        return httpx2.Response(200, json={"daam": "1"})

    assert DaamAPI(S, httpx2.MockTransport(dekho)).daam("a/b") == 1


def test_hisaab_paise_mein_sahi():
    daam = {"pen": Decimal("0.10"), "bag": Decimal("0.20")}
    lines, gayab = hisaab(
        [Bikri("pen", 1), Bikri("bag", 1), Bikri("x", 1)], daam.get
    )
    assert gayab == ["x"]
    assert sum(x.rupaye for x in lines) == Decimal("0.30")
    assert text(lines, top=1).splitlines()[1].startswith("bag")


def test_settings():
    assert settings_lo({"BIKRI_API_URL": "http://x"}).timeout == 5
    assert "chaabi" not in repr(Settings("http://x", "chaabi"))
    for kharab in [{}, {"BIKRI_API_URL": "u", "BIKRI_TIMEOUT": "x"}]:
        with pytest.raises(SettingError):
            settings_lo(kharab)


def test_cli_exit_codes(monkeypatch, tmp_path, capsys):
    monkeypatch.delenv("BIKRI_API_URL", raising=False)
    assert cli.main(["x.csv"]) == 2
    monkeypatch.setenv("BIKRI_API_URL", "https://nakli.test")
    assert cli.main([str(tmp_path / "gayab.csv")]) == 1
    assert capsys.readouterr().out == ""


def test_cli_poora(monkeypatch, tmp_path, capsys):
    p = tmp_path / "a.csv"
    p.write_text("cheez,kitne\npen,2\n")
    monkeypatch.setenv("BIKRI_API_URL", "https://nakli.test")
    monkeypatch.setattr(DaamAPI, "daam", lambda self, c: Decimal(5))
    assert cli.main([str(p), "--top", "1"]) == 0
    assert "10.00" in capsys.readouterr().out
```
Nakli server jo khud command bhi chala deta hai. Pehli baar `503` deta hai, taaki retry dikhe:
```python file=server_ke_saath.py
"""python server_ke_saath.py <command>: nakli API chalu karke command chalao"""
import json, os, subprocess, sys, threading
from http.server import BaseHTTPRequestHandler, HTTPServer

DAAM = {"pen": "10.00", "kaapi": "40.00", "bag": "900.00"}
baar = 0

class API(BaseHTTPRequestHandler):
    def do_GET(self):
        global baar
        baar += 1
        daam = DAAM.get(self.path.removeprefix("/daam/"))
        code = 503 if baar == 1 else 200 if daam else 404
        body = json.dumps({"daam": daam}).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass

s = HTTPServer(("127.0.0.1", 0), API)
threading.Thread(target=s.serve_forever, daemon=True).start()
env = {**os.environ, "BIKRI_API_URL": f"http://127.0.0.1:{s.server_port}",
       "BIKRI_API_KEY": "nakli"}
sys.exit(subprocess.run(sys.argv[1:], env=env).returncode)
```
```text file=jan.csv
cheez,kitne
Pen,3
kaapi,2
bag,1
pen,do
jaadu,1
pen,4
```
Ab sab jaanch:
```vsh
ruff check src tests
ruff format --check src tests
mypy
coverage run -m pytest -q | cut -c 1-10
coverage report
```
Aur asli command. `uv build` se wheel bani, phir usi wheel se chalaya (wheel ek zip hai, Python use seedha padh leta hai). Apne computer par `uv sync` ke baad bas `uv run bikri jan.csv` likhoge.
```vsh
uv build --quiet
ls dist
export PYTHONPATH=dist/bikri-0.1.0-py3-none-any.whl
echo 'from bikri.cli import run; run()' > bikri_cmd.py
python server_ke_saath.py python bikri_cmd.py jan.csv --top 2 -v
python bikri_cmd.py jan.csv || echo "exit code: $?"
```
**Kya kahan laga:** pathlib aur csv (45), Counter (47), logging stderr par (48), argparse aur exit code (49), src layout, ruff, mypy, wheel (50), timeout, retry, chaabi header mein (51), MockTransport, tmp_path, capsys, coverage (52), generator aur slots (53).

Ek nazar `Decimal` par: API ne daam **text** mein bheja (`"10.00"`). Number bhejti to JSON padhte hi woh float ban jaata aur galti wahin aa jaati.
