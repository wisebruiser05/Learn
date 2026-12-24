# Part 8: Asli Project ki Python

## 45. Files aur folder: pathlib, CSV

### Kahani
Dadi ke ghar mein har cheez ka pata hai: "almaari, doosra khaana, laal dabba". Pata sahi ho to koi bhi cheez mil jaati hai. Computer mein bhi har file ka pata hota hai, use **path** kehte hain. Aur dukaan ka hisaab jis kaapi mein khaane bana kar likha hai, waisi hi file **CSV** hai.

### Matlab kya hai
- **Path** = file ya folder ka pata, jaise `data/bikri.csv`.
- **pathlib** = Python ka toolbox jisme pata ek object hai, sirf text nahi. `/` se hisse jodte hain.
- **CSV** = table wali text file. Har line ek row, khaane comma se alag. Excel bhi ise kholta hai.
- **Encoding** = akshar ko bytes (0-255 ke number) mein likhne ka niyam. Aaj ka aam niyam **UTF-8** hai.
- **Temp file** = kuch der ki file, jo kaam ke baad mit jaati hai.

| Kaam | pathlib |
|---|---|
| hai ya nahi | `p.exists()` |
| folder banao | `p.mkdir(parents=True, exist_ok=True)` |
| poora text padho, likho | `p.read_text(...)`, `p.write_text(...)` |
| naam ke hisse | `p.name`, `p.stem`, `p.suffix`, `p.parent` |
| files dhoondo | `p.glob("*.csv")`, andar tak: `p.rglob("*.csv")` |

### Code
Pehle pata aur folder:

```python
from pathlib import Path

ghar = Path("dukaan")
file = ghar / "data" / "jan.csv"
file.parent.mkdir(parents=True, exist_ok=True)
file.write_text("naam,daam\nपेन,10\nkaapi,40\n", encoding="utf-8")
(ghar / "data" / "feb.csv").write_text("naam,daam\n", encoding="utf-8")

print(file.name, "|", file.stem, "|", file.suffix, "|", file.exists())
for p in sorted(ghar.rglob("*.csv")):
    print(p.as_posix(), p.stat().st_size, "bytes")
print(file.with_suffix(".json").name)
```

Ab CSV. Comma wala naam dekho, khud `split(",")` karte to toot jaata:

```python
import csv
from pathlib import Path

rows = [
    {"naam": "Pen, neela", "daam": 10, "kitne": 3},
    {"naam": "Kaapi", "daam": 40, "kitne": 2},
]
file = Path("bikri.csv")
with file.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["naam", "daam", "kitne"])
    w.writeheader()
    w.writerows(rows)

print(file.read_text(encoding="utf-8"))

with file.open(newline="", encoding="utf-8") as f:
    kul = 0
    for row in csv.DictReader(f):
        print(row)
        kul += int(row["daam"]) * int(row["kitne"])
print("Kul:", kul)
```

Badi file ko poora mat uthao, line by line padho:

```python
import tempfile, tracemalloc
from pathlib import Path

def sabse_zyada_memory(kaam):
    tracemalloc.start()
    jawab = kaam()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return jawab, peak

def poori(p):
    return len(p.read_text(encoding="utf-8").splitlines())

def ek_ek(p):
    with p.open(encoding="utf-8") as f:
        return sum(1 for line in f)

with tempfile.TemporaryDirectory() as folder:
    p = Path(folder) / "badi.csv"
    p.write_text("pen,10\n" * 200_000, encoding="utf-8")
    a, m1 = sabse_zyada_memory(lambda: poori(p))
    b, m2 = sabse_zyada_memory(lambda: ek_ek(p))
    print(a, b, "lines")
    print("Poori file ne 50 guna se zyada memory li:", m1 > 50 * m2)
print("Temp folder bacha?", p.exists())
```

Zaroori file ko badalte waqt bijli chali jaye to aadhi file bachegi. Isliye naya likho, phir **ek jhatke mein badlo**:

```python
import json
from pathlib import Path

def pakka_likho(file: Path, data) -> None:
    temp = file.with_name(file.name + ".tmp")
    temp.write_text(json.dumps(data), encoding="utf-8")
    temp.replace(file)          # yahan purani ki jagah nayi aa gayi

f = Path("settings.json")
pakka_likho(f, {"rang": "neela"})
pakka_likho(f, {"rang": "hara"})
print(f.read_text(encoding="utf-8"), list(Path(".").glob("*.tmp")))
```

### Line by line
- `ghar / "data" / "jan.csv"` Windows par bhi sahi chalta hai. Khud `"\\"` ya `"/"` jodne ki zaroorat nahi.
- Hindi ke akshar ek se zyada byte lete hain, isliye bytes ki ginti akshar se zyada hai.
- CSV writer ne `"Pen, neela"` par khud quotes lagaye. Reader ne khud hataye.
- Reader har cheez **text** deta hai. Isliye `int(...)` hum lagate hain.
- `newline=""` csv module ke liye zaroori hai. Nahi diya to Windows par har line ke baad khaali line aa sakti hai.
- `for line in f` ek waqt mein ek line uthata hai. 200 GB ki file bhi isi tarah padhi ja sakti hai.
- `replace` usi disk par file ko ek hi kadam mein badalta hai. Padhne wale ko ya purani file milegi ya nayi, aadhi kabhi nahi.

### Galti mat karna
Encoding mat bhoolo. File kisi aur niyam se likhi ho to padhna tootta hai:

```python fail
from pathlib import Path
Path("purani.txt").write_bytes("café".encode("latin-1"))
print(Path("purani.txt").read_text(encoding="utf-8"))
```

`errors="ignore"` laga kar chup mat karao, data chupke se gayab hoga. Pata karo file kis encoding mein hai. Excel se aayi CSV mein pehla naam `\ufeffnaam` jaisa dikhe to `encoding="utf-8-sig"` se padho.

Doosri galti: user ke diye naam se seedha path banana. `../../secret.txt` bhejkar woh tumhare folder se bahar ja sakta hai. `p.resolve().is_relative_to(folder.resolve())` se jaancho.

### Yaad rakho
Pata `Path` se, table `csv` se, encoding hamesha likho, badi file line by line.

### Practice
Q45.1 `photos` folder mein 3 `.jpg` aur 1 `.txt` file banao, phir sirf `.jpg` ke naam bina suffix ke dikhao.
Q45.2 Ek CSV padho jisme kuch rows mein `daam` khaali ya `abc` hai. Sahi rows ka jod do aur kharab rows ki line number batao.
Q45.3 `andar_hai(folder, naam)` banao jo `../secret.txt` ko mana kare aur `jan.csv` ko haan kahe.
Q45.4 Badi CSV se sirf woh rows nayi file mein likho jinka `daam` 100 se zyada ho. Poori file memory mein mat laana.
Q45.5 `pakka_likho` ke bina `write_text` se settings badalna kab khatarnak hai?

## 46. Tareekh aur samay

### Kahani
Riya Jaipur se video call lagati hai: "10 baje milte hain!" London wala dost 10 baje baitha, par **apne** 10 baje. Dono sahi the, bas ghadi alag thi. Jab tak yeh na bolo ki kahan ke 10 baje, samay adhoora hai.

### Matlab kya hai
- **datetime** = tareekh aur samay ek saath. **date** = sirf tareekh.
- **timedelta** = do samay ke beech ka fark, jaise 3 din ya 90 minute.
- **Time zone** = kahan ki ghadi. Naam aise hote hain: `Asia/Kolkata`.
- **UTC** = duniya ki ek saanjhi ghadi. India us se 5:30 ghante aage hai.
- **Naive** datetime = jisme zone nahi likha. **Aware** = jisme zone likha hai.
- **ISO format** = samay likhne ka saaf tareeka: `2026-01-05T10:00:00+05:30`.
- **zoneinfo** = Python ka toolbox jise duniya ke zones ka pata hai.

**UTC rule:** andar (database, API, logs) hamesha aware UTC. Sirf dikhate waqt user ki ghadi mein badlo.

### Code
```python
from datetime import date, datetime, timedelta, UTC
from zoneinfo import ZoneInfo

india = ZoneInfo("Asia/Kolkata")
call = datetime(2026, 1, 5, 10, 0, tzinfo=india)

print(call.isoformat())
print(call.astimezone(UTC).isoformat())
print(call.astimezone(ZoneInfo("Europe/London")).strftime("%d %b, %H:%M"))

agla = call + timedelta(days=7, minutes=30)
print(agla.strftime("%A %d-%m-%Y %I:%M %p"))
print((date(2026, 3, 1) - date(2026, 2, 1)).days, "din ki February")
```

Text se samay banana:

```python
from datetime import datetime

a = datetime.fromisoformat("2026-01-05T04:30:00Z")
b = datetime.fromisoformat("2026-01-05T10:00:00+05:30")
print(a == b)

likha = "03/04/2026"
print(datetime.strptime(likha, "%d/%m/%Y").strftime("%d %B"))
print(datetime.strptime(likha, "%m/%d/%Y").strftime("%d %B"))
```

Kuch deshon mein garmi mein ghadi ek ghanta aage karte hain. Ise **DST** kehte hain. Us raat "24 ghante baad" aur "kal isi waqt" alag cheezein hain:

```python
from datetime import datetime, timedelta, UTC
from zoneinfo import ZoneInfo

ny = ZoneInfo("America/New_York")
dopahar = datetime(2026, 3, 7, 12, 0, tzinfo=ny)

kal = dopahar + timedelta(days=1)                      # deewar ki ghadi
utc_mein = dopahar.astimezone(UTC) + timedelta(hours=24)
asli = utc_mein.astimezone(ny)
print("Kal isi waqt :", kal.isoformat())
print("24 ghante baad:", asli.isoformat())
```

"Abhi" wale code ko test karna mushkil hai. Isliye abhi ka samay bahar se lo:

```python
from datetime import datetime, timedelta, UTC

def khatam_ho_gaya(bana: datetime, din: int,
                   abhi: datetime | None = None) -> bool:
    abhi = abhi or datetime.now(UTC)
    return abhi >= bana + timedelta(days=din)

bana = datetime(2026, 1, 1, tzinfo=UTC)
print(khatam_ho_gaya(bana, 7, abhi=datetime(2026, 1, 7, tzinfo=UTC)))
print(khatam_ho_gaya(bana, 7, abhi=datetime(2026, 1, 8, tzinfo=UTC)))
```

### Line by line
- Jaipur ke 10:00 = UTC ke 04:30 = London ke 04:30 (sardi mein London aur UTC ek hain).
- `Z` ka matlab UTC hai. `a == b` sach nikla: likha alag, pal ek hi.
- `03/04/2026` ek jagah 3 April hai, doosri jagah 4 March. **Parsing trap** yahi hai: format likhne wale se poochho, andaza mat lagao.
- `strftime` samay se text, `strptime` text se samay. `%d` din, `%m` mahina, `%Y` saal, `%H` ghanta, `%M` minute.
- New York mein us raat ghadi aage hui, isliye 24 asli ghante baad 13:00 baj rahe the.
- `abhi` parameter ki wajah se test mein koi bhi "aaj" de sakte ho.

### Galti mat karna
Naive aur aware ko milaoge to Python rok dega:

```python fail
from datetime import datetime, UTC
print(datetime(2026, 1, 5) < datetime(2026, 1, 5, tzinfo=UTC))
```

Yeh error achhi hai. Asli khatra `datetime.now()` (bina zone) ko save karna hai: tumhare laptop par IST, server par UTC, aur data 5:30 ghante galat. Hamesha `datetime.now(UTC)` likho. Purana `datetime.utcnow()` naive samay deta hai aur ab **deprecated** hai, yaani use hataya jayega.

Kitna time laga naapne ke liye `time.perf_counter()` lo, `datetime.now()` nahi. Computer ki ghadi beech mein theek ki ja sakti hai.

Windows par zone na mile to `tzdata` package install karo.

### Yaad rakho
Andar UTC, bahar user ki ghadi. Zone ke bina samay adhoora hai.

### Practice
Q46.1 5 January 2026 shaam 6 baje (India) Tokyo aur New York mein kitne baje honge?
Q46.2 `umar(janm, aaj)` banao jo poore saal de. Birthday se ek din pehle aur birthday wale din dono jaancho.
Q46.3 In teen ko padho aur ek hi UTC list mein laga kar sabse purana dikhao: `2026-01-05T10:00:00+05:30`, `2026-01-05T04:00:00Z`, `2026-01-05T01:00:00-05:00`.
Q46.4 Dost ke CSV mein tareekh `05/06/26` likhi hai. Padhne se pehle tum kya poochhoge?
Q46.5 `kitna_pehle(tab, abhi)` banao jo `5 minute pehle`, `3 ghante pehle` ya `2 din pehle` de.

## 47. collections, itertools, functools

### Kahani
Mele ke khaane ke stall par sab kuch chaaku se bhi kat jaata hai. Par halwai ke paas aalu ke liye peeler hai, aate ke liye chhanni, jalebi ke liye kapda. Kaam wahi, haath kam. Python ke saath bhi aise khaas auzaar pehle se aate hain, bas dabba kholna hai.

### Matlab kya hai
| Auzaar | Kis dabbe mein | Kaam |
|---|---|---|
| `Counter` | collections | cheezein ginna |
| `defaultdict` | collections | dict jisme nayi chaabi khud ban jaye |
| `deque` | collections | line jisme dono taraf se jaldi jodo, hatao |
| `namedtuple` | collections | tuple jiske khaanon ke naam hon |
| `groupby` | itertools | saath khadi ek jaisi cheezein ek group mein |
| `chain` | itertools | kai lists ek ke baad ek |
| `islice` | itertools | iterator se pehle kuch hi lo |
| `lru_cache` | functools | function ka purana jawab yaad rakho |
| `partial` | functools | function ke kuch arguments pehle se bhar do |
| `heapq` | apna module | hamesha sabse chhota pehle nikaalo |
| `Enum` | enum | gine-chune naamon ka set |

### Code
```python
from collections import Counter, defaultdict, deque, namedtuple

bikri = ["pen", "kaapi", "pen", "rubber", "pen", "kaapi"]
c = Counter(bikri)
print(c.most_common(2), c["scale"])
print(c + Counter(["scale"]))

Order = namedtuple("Order", ["grahak", "cheez"])
orders = [Order("Riya", "pen"), Order("Aman", "scale"),
          Order("Riya", "kaapi")]
kiske = defaultdict(list)
for o in orders:
    kiske[o.grahak].append(o.cheez)
print(dict(kiske))

pichhle = deque(maxlen=3)
for n in range(1, 6):
    pichhle.append(n)
print(list(pichhle), pichhle.popleft(), list(pichhle))
```

Ab iterators ke auzaar. Yeh generator par bhi chalte hain, poori list nahi banate:

```python
from itertools import chain, count, groupby, islice

subah, shaam = ["Riya", "Om"], ["Aman"]
print(list(chain(subah, shaam)))
print(list(islice(count(10, 5), 4)))

log = [("INFO", 1), ("INFO", 2), ("ERROR", 3), ("INFO", 4)]
for level, group in groupby(log, key=lambda x: x[0]):
    print(level, [n for _, n in group])

log.sort(key=lambda x: x[0])
print({k: len(list(g)) for k, g in groupby(log, key=lambda x: x[0])})
```

Aur functions ke auzaar:

```python
import heapq
from enum import Enum, StrEnum
from functools import lru_cache, partial

@lru_cache(maxsize=128)
def raaste(seedhi):
    return 1 if seedhi <= 1 else raaste(seedhi - 1) + raaste(seedhi - 2)

print(raaste(60), raaste.cache_info())

gst = lambda daam, rate: round(daam * (1 + rate / 100), 2)
gst18 = partial(gst, rate=18)
print(gst18(100), gst18(50))

kaam = []
heapq.heappush(kaam, (2, "homework"))
heapq.heappush(kaam, (1, "dawai"))
heapq.heappush(kaam, (3, "game"))
print(heapq.heappop(kaam), heapq.heappop(kaam))
print(heapq.nlargest(2, [40, 95, 70, 88]))

class Halat(StrEnum):
    NAYA = "naya"
    BHEJA = "bheja"

print(Halat("naya") is Halat.NAYA, Halat.BHEJA == "bheja")
print([h.value for h in Halat])
```

### Line by line
- `c["scale"]` ne 0 diya, `KeyError` nahi. Do Counter jod bhi sakte ho.
- `defaultdict(list)` mein nayi chaabi maangte hi khaali list ban jaati hai.
- `deque(maxlen=3)` mein chautha aaya to sabse purana khud gir gaya. "Pichhle 100 logs" jaisi cheez ke liye badhiya.
- Pehle `groupby` ne INFO ke **do** group banaye, kyunki beech mein ERROR tha. Sort karne ke baad ek hi bana.
- `raaste(60)` bina cache ke lagbhag 5 lakh crore baar chalta. Cache ke saath sirf 61 baar (`misses=61`).
- Heap mein `(number, kaam)` rakha, isliye chhota number pehle nikla. Yahi **priority queue** hai.
- `Halat("naya")` text se Enum banata hai. Galat text par `ValueError` aata hai, yaani galti jaldi pakdi jaati hai.
- `StrEnum` text jaisa bhi chalta hai. Normal `Enum` text ke barabar nahi hota.

### Galti mat karna
Aisa `lru_cache` mat lagao jiska jawab waqt ke saath badalta hai (database, "abhi ka daam"). Purana jawab milta rahega. Method par lagaoge to cache `self` ko bhi pakad kar rakhega aur memory nahi chhutegi. Aur list, dict jaise arguments nahi chalte:

```python fail
from functools import lru_cache

@lru_cache
def jod(numbers):
    return sum(numbers)

jod([1, 2, 3])
```

Tuple do, to chal jayega.

### Yaad rakho
Khud loop likhne se pehle socho: ginna, group, line, yaad rakhna? Auzaar bana hua hai.

### Practice
Q47.1 Ek paragraph ke 3 sabse zyada aaye shabd nikaalo. Bade-chhote akshar ek maano.
Q47.2 `deque` se pichhle 3 marks ka chalta average nikaalo: `[50, 70, 90, 80, 60]`.
Q47.3 `Rang` Enum banao (laal, hara). User `neela` likhe to saaf message do, program na toote.
Q47.4 `tukde(cheezein, n)` generator banao jo kisi bhi iterator ko n-n ke tuple mein de. `islice` use karo.
Q47.5 Hospital ki line: `(1, "saans")`, `(3, "khaansi")`, `(2, "chot")`. Sabse zaroori pehle bulao. Do logon ka number barabar ho to jo pehle aaya woh pehle jaye.

## 48. Logging: print se aage

### Kahani
Hawai jahaz mein ek kaala dabba hota hai. Udaan mein kya-kya hua, sab usme likha jaata hai. Gadbad ho to usi se pata chalta hai. Raat ke 2 baje tumhara program server par toota aur tum so rahe the. Subah kisse poochhoge? **Log** se.

### Matlab kya hai
- **Logging** = program ki diary: kab, kahan, kitni badi baat hui.
- **Logger** = diary likhne wala. Har file ka apna: `logging.getLogger(__name__)`.
- **Handler** = diary kahan jaye: screen, file, dono.
- **Formatter** = ek line kaisi dikhe.
- **Level** = baat kitni badi hai:

| Level | Kab |
|---|---|
| `DEBUG` | chhoti jaankari, sirf galti dhoondte waqt |
| `INFO` | sab theek, kaam hua |
| `WARNING` | kuch ajeeb, par kaam chal raha hai |
| `ERROR` | yeh kaam nahi hua |
| `CRITICAL` | poora program khatre mein |

### Code
Is kitaab mein log screen par bhej rahe hain aur samay nahi dikha rahe, taaki output har baar same rahe. Asli project mein format mein `%(asctime)s` zaroor rakho.

```python
import logging, sys

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)-8s %(name)s: %(message)s",
    stream=sys.stdout,
)
log = logging.getLogger("dukaan")

def bhaag(kul, log_kitne):
    try:
        return kul / log_kitne
    except ZeroDivisionError:
        log.exception("Hisaab nahi hua kul=%s", kul)
        return None

log.debug("yeh nahi dikhega")
log.info("Dukaan khuli, %d cheezein", 12)
log.warning("Pen kam bache: %d", 2)
bhaag(100, 0)
```

Ek logger, do handler: screen par sirf badi baatein, file mein sab. File badi ho to khud nayi ban jaye:

```python
import logging, sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

log = logging.getLogger("bikri")
log.setLevel(logging.DEBUG)

screen = logging.StreamHandler(sys.stdout)
screen.setLevel(logging.WARNING)
screen.setFormatter(logging.Formatter("SCREEN %(levelname)s %(message)s"))

file = RotatingFileHandler("bikri.log", maxBytes=200, backupCount=2,
                           encoding="utf-8")
file.setFormatter(logging.Formatter("%(levelname)s %(message)s"))

log.addHandler(screen)
log.addHandler(file)

for n in range(1, 31):
    log.debug("order number %d likha", n)
log.warning("stock khatam")

for p in sorted(Path(".").glob("bikri.log*")):
    lines = p.read_text(encoding="utf-8").splitlines()
    print(p.name, len(lines), "lines, aakhri:", lines[-1])
```

Server par logs machine padhti hai. Isliye har line ek JSON. Aur secret kabhi andar na jaye:

```python
import json, logging, sys

SECRET = {"password", "token", "api_key", "otp"}

class JsonFormatter(logging.Formatter):
    def format(self, r: logging.LogRecord) -> str:
        # asli project mein "time" aur r.name bhi rakho
        data = {"level": r.levelname, "msg": r.getMessage()}
        for k, v in getattr(r, "data", {}).items():
            data[k] = "***" if k in SECRET else v
        if r.exc_info:
            data["error"] = self.formatException(r.exc_info)
        return json.dumps(data, ensure_ascii=False)

h = logging.StreamHandler(sys.stdout)
h.setFormatter(JsonFormatter())
logging.basicConfig(level="INFO", handlers=[h])

log = logging.getLogger("login")
log.info("login hua", extra={"data": {"user_id": 7, "token": "abc123"}})
log.error("payment ruki", extra={"data": {"order": 51, "rupaye": 499}})
```

### Line by line
- Level `INFO` rakha to `DEBUG` chhup gaya. Production mein `INFO`, galti dhoondte waqt `DEBUG`.
- `log.exception` sirf `except` ke andar use karo. Woh `ERROR` ke saath poora **traceback** (error ka raasta) bhi likhta hai.
- `log.info("... %d", 12)`: value alag di. Level band ho to text banane ki mehnat bhi nahi hoti.
- `maxBytes=200` hone par file ka naam `bikri.log.1` ho gaya aur nayi shuru hui. `backupCount=2` se purani sirf do bachi: order 1 se 14 ke log ja chuke hain. Isse disk kabhi nahi bharti.
- JSON wale mein `extra={"data": ...}` alag khaanon mein gaya. Ab "order 51 ke saare logs" dhoondna aasaan hai.
- `basicConfig` sirf ek baar, program ki shuruaat (`main`) mein. Baaki files sirf `getLogger(__name__)` likhti hain.

### Galti mat karna
- **Password, token, OTP, card number, poora Aadhaar log mein kabhi nahi.** Log kai logon aur services tak jaate hain. Upar wala parda sirf naam dekhta hai: secret message ke text mein likh diya to nikal jayega. Pehla bachaav hai ki likho hi mat.
- `except: pass` mat karo, aur sirf `log.error(e)` se traceback kho jaata hai. `log.exception(...)` likho.
- Ek hi error ko har function mein log karke aage mat uthao. Ek hi galti paanch baar dikhegi. Jahan sambhalo, wahin likho.
- User ka text seedha log mein daalna: usme nayi line ho to nakli log ban sakta hai. JSON format is se bachata hai.

### Yaad rakho
`print` user ke liye, log tumhare liye. Level sahi chuno, secret kabhi nahi.

### Practice
Q48.1 Batao level: "server shuru hua", "disk 90% bhari", "payment save nahi hui", "loop ka chakkar 5".
Q48.2 Ek function likho jo CSV ki kharab row par `WARNING` de (line number ke saath) aur end mein `INFO` mein ginti.
Q48.3 Ek `logging.Filter` banao jo message mein 10 digit ka phone number `XXXXXXXXXX` kar de.
Q48.4 `JsonFormatter` mein ek error (`1/0`) log karo aur dikhao ki `error` khaana aaya. Poora traceback mat chhaapo.
Q48.5 Server par tumhari app log file mein likhe ya screen (stdout) par? Do tarah ke server socho.

## 49. Command line app

### Kahani
Chai wale ko tum bolte ho: "ek chai, **cheeni kam**, **bada cup**". Kaam ek, pasand alag. Command line app bhi aisi hi hai: `bikri jan.csv --top 3`. Ek baar banao, phir script, server ya raat ka robot bhi use chala sakta hai.

### Matlab kya hai
- **CLI** (Command Line Interface) = terminal se chalne wala program.
- **Argument** = zaroori cheez (`jan.csv`). **Option / flag** = marzi (`--top 3`).
- **argparse** = Python ka auzaar jo inhe padhta hai aur `--help` khud banata hai.
- **stdin, stdout, stderr** = teen paip: andar aane wala, jawab wala, aur shikayat wala.
- **Exit code** = band hote waqt ka number. `0` = theek, baaki = gadbad. Doosre programs yahi dekhte hain.
- **Environment variable** = program ke bahar rakhi setting, jaise `API_KEY`.
- **.env file** = apne computer ke liye wahi settings ek file mein. Git mein kabhi nahi.

### Code
```python file=bikri.py
import argparse, csv, os, sys
from collections import Counter

def parser_banao() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="bikri", description="Bikri ki CSV ka hisaab")
    p.add_argument("file", help="CSV file, ya - matlab stdin")
    p.add_argument("-t", "--top", type=int, default=None,
                   help="kitni cheezein dikhani hain")
    p.add_argument("--version", action="version", version="bikri 0.1.0")
    return p

def ginti(f) -> Counter:
    c = Counter()
    for row in csv.DictReader(f):
        c[row["naam"]] += int(row["kitne"])
    return c

def main(argv: list[str] | None = None) -> int:
    args = parser_banao().parse_args(argv)
    top = args.top
    if top is None:
        top = int(os.environ.get("BIKRI_TOP", "2"))
    try:
        if args.file == "-":
            c = ginti(sys.stdin)
        else:
            with open(args.file, newline="", encoding="utf-8") as f:
                c = ginti(f)
    except FileNotFoundError:
        print(f"bikri: file nahi mili: {args.file}", file=sys.stderr)
        return 1
    for naam, n in c.most_common(top):
        print(f"{naam}\t{n}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
```

```text file=jan.csv
naam,kitne
pen,3
kaapi,2
pen,4
scale,1
```

Ab terminal mein:

```vsh
python bikri.py jan.csv
python bikri.py jan.csv --top 1
cat jan.csv | python bikri.py -
BIKRI_TOP=3 python bikri.py jan.csv | wc -l
python bikri.py gayab.csv || echo "exit code: $?"
python bikri.py jan.csv --top teen || echo "exit code: $?"
python bikri.py gayab.csv 2> shikayat.txt || cat shikayat.txt
python bikri.py --help
```

**Config order:** ek setting char jagah se aa sakti hai. Jo user ke zyada paas hai, woh jeetegi:

```text
1. command line    --top 5          sabse taakatwar
2. environment     BIKRI_TOP=3
3. .env file       BIKRI_TOP=3      apne computer par
4. code ka default 2                sabse kamzor
```

```text file=.env
BIKRI_TOP=3
BIKRI_API_KEY=sirf-mere-computer-ki-chaabi
```

```python
import os
from dotenv import load_dotenv

os.environ["BIKRI_TOP"] = "9"        # maan lo terminal se aaya
load_dotenv(".env")                  # pip install python-dotenv
print("TOP:", os.environ["BIKRI_TOP"])

key = os.environ.get("BIKRI_API_KEY")
if not key:
    raise SystemExit("BIKRI_API_KEY nahi mili. .env.example dekho.")
print("KEY mili, lambai", len(key))
```

### Line by line
- `type=int` ki wajah se `teen` par argparse ne khud mana kiya, exit code `2`. Yeh "command galat likhi" ka number hai.
- File na mili to humne `1` lautaya aur message **stderr** par bheja. Isliye `2>` se woh alag file mein gaya.
- Jawab stdout par hai, to `| wc -l` jaise doosre program seedha use kar sakte hain. Shikayat usme milti to hisaab kharab hota.
- `main(argv)` number lautata hai aur `sys.exit` use exit code banata hai. Test mein `main(["jan.csv"])` seedha bula sakte ho.
- `load_dotenv` ne `9` ko nahi badla. Asli environment `.env` se bada hai.
- `raise SystemExit("text")` message stderr par likhta hai aur exit code `1` deta hai.

### Galti mat karna
- API key ko option mat banao (`--key abc`). Terminal ki history aur chalte programs ki list mein dikh jaati hai. Environment se lo.
- `.env` ko `.gitignore` mein daalo, aur `.env.example` rakho jisme sirf naam hon, value nahi. Galti se chaabi git mein chali gayi to file hatana kaafi nahi: chaabi turant badlo.
- `print("error")` karke exit code 0 mat do. Raat wala robot samjhega sab theek hai.

### Yaad rakho
Jawab stdout, shikayat stderr, nateeja exit code. Command line > environment > .env > default.

### Practice
Q49.1 `namaste.py` banao: `python namaste.py Riya --baar 2` do baar namaste bole.
Q49.2 `todo` app ka parser banao jisme do sub-command hon: `jodo "doodh"` aur `dikhao --sab`.
Q49.3 Script stdin se numbers padhe (har line ek) aur jod de. Kharab line par exit code 1 aur stderr par line number.
Q49.4 `setting(naam, cli, env, default)` banao jo sahi order mein value chune. Dhyan: CLI par `0` bhi asli value hai.
Q49.5 `main(argv)` ke liye 2 tests likho: sahi file aur gayab file.

## 50. Project ka dhaancha

### Kahani
School ki library mein har kitaab ka khaana tay hai. Naya bachcha bhi aakar dhoond leta hai. Ab socho sab kitaabein farsh par pheli hon: jo laya wahi dhoond paye. Tumhara project kal kisi aur ke haath jayega. Khaane tay honge to woh pehle din se kaam karega.

### Matlab kya hai
- **src layout** = asli code `src/<naam>/` ke andar, tests alag `tests/` mein.
- **pyproject.toml** = project ka pehchaan patra: naam, version, kya-kya chahiye, tools ki settings. Sab ek file mein.
- **uv** = tez auzaar jo venv, install aur build sab karta hai. `pip` + `venv` ka kaam ek saath.
- **Lock file** (`uv.lock`) = har package ka pakka version. Sabke computer par bilkul wahi cheez lagti hai.
- **ruff** = code ki galtiyan aur format dekhta hai (linter + formatter). **mypy** = type hints ka milaan karta hai.
- **pre-commit** = git commit se theek pehle yeh jaanch khud chalaye.
- **Entry point** = package install hote hi terminal mein nayi command ban jaye.
- **README** = kya hai, kaise lagaye, kaise chalaye. Pehla panna.
- **Semantic version** = `MAJOR.MINOR.PATCH`, jaise `1.4.2`:

| Kya badla | Kaunsa number | Udaharan |
|---|---|---|
| purana code toot sakta hai | MAJOR | 1.4.2 se 2.0.0 |
| nayi cheez, purana chalta hai | MINOR | 1.4.2 se 1.5.0 |
| sirf galti theek ki | PATCH | 1.4.2 se 1.4.3 |

`0.x` ka matlab: abhi bachpan hai, kuch bhi badal sakta hai.

### Code
uv ka install tareeka `docs.astral.sh/uv` par hai. Phir ek command se dhaancha:

```vsh
uv init --quiet --package bolo
find bolo -type f -not -path "*/.git/*" | sort
```

Hum isme apna code, test aur settings rakhte hain:

```python file=bolo/src/bolo/__init__.py
"""bolo: naam lekar namaste karne wala chhota package."""


def namaste(naam: str, baar: int = 1) -> str:
    return " ".join([f"Namaste {naam}!"] * baar)
```

```python file=bolo/src/bolo/cli.py
import argparse

from bolo import namaste


def main() -> int:
    p = argparse.ArgumentParser(prog="bolo")
    p.add_argument("naam")
    p.add_argument("--baar", type=int, default=1)
    args = p.parse_args()
    print(namaste(args.naam, args.baar))
    return 0
```

```python file=bolo/tests/test_bolo.py
from bolo import namaste


def test_do_baar():
    assert namaste("Riya", 2) == "Namaste Riya! Namaste Riya!"
```

```toml file=bolo/pyproject.toml
[project]
name = "bolo"
version = "0.1.0"
description = "Naam lekar namaste karta hai"
readme = "README.md"
requires-python = ">=3.12"
dependencies = []            # chalane ke liye kya chahiye

[project.scripts]
bolo = "bolo.cli:main"       # entry point: command = file:function

[dependency-groups]
dev = []                     # sirf banane walon ke liye: pytest, ruff...

[build-system]
requires = ["uv_build>=0.13,<0.15"]
build-backend = "uv_build"

[tool.ruff]
line-length = 80

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]

[tool.mypy]
strict = true
files = ["src"]

[tool.pytest]
testpaths = ["tests"]
pythonpath = ["src"]
```

```vsh
cd bolo
uv sync --quiet
uv run --quiet bolo Aman --baar 2
python -m pytest -q | cut -c 1-8
ruff check
ruff format --check
mypy
uv version --bump minor --quiet
uv version
uv build --quiet
ls dist
```

Ab jaan-boojhkar galat code, taaki auzaar bolein:

```python file=bolo/src/bolo/kharab.py
import os

def jod(a: int, b: int) -> int:
    return str(a + b)

def jodo(cheez, dabba=[]):
    dabba.append(cheez)
    return dabba
```

```vsh
cd bolo
ruff check --output-format concise || echo "exit code: $?"
mypy --no-error-summary --hide-error-codes || echo "exit code: $?"
ruff check --fix --quiet --output-format concise || echo "abhi bhi baaki"
```

Roz ki commands jinhe internet chahiye (yahan output nahi dikha rahe):

```sh norun
uv add httpx2                      # chalane ke liye zaroori package
uv add --dev pytest ruff mypy      # sirf banane walon ke liye
uv sync --locked                   # lock file jaisa hi install karo
uv lock --upgrade-package httpx2   # sirf ek package ka naya version
uv run pytest                      # project ke venv mein chalao
```

`.pre-commit-config.yaml`, jo commit se pehle jaanch karega:

```yaml file=.pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.17.8
    hooks:
      - id: ruff-check
        args: [--fix]
      - id: ruff-format
```

```sh norun
uv add --dev pre-commit
uv run pre-commit install          # ek baar: git se jodo
uv run pre-commit run --all-files  # abhi sab par chalao
```

README mein kam se kam yeh ho:

```text
# bolo
Naam lekar namaste karta hai.

Install :  uv sync
Chalao  :  uv run bolo Riya --baar 2
Test    :  uv run pytest
Setting :  .env.example dekho
```

### Line by line
- `uv sync` ne `.venv` banaya, lock file likhi aur hamara package usme laga diya. Isliye `uv run bolo` seedha chala.
- `bolo.cli:main` matlab `bolo/cli.py` ka `main`. Iska lautaya number exit code banta hai.
- `dist` mein do file bani. **Wheel** (`.whl`) seedha install hone wala packet hai, `.tar.gz` mein source hai. `uv publish` inhe PyPI par bhejta hai.
- `[tool.pytest]` ki `pythonpath` se test ko `src` ka pata mila.
- ruff ne teen baatein pakdi: import ki jagah, bekaar `os`, aur list wala default (`B006`). `--fix` ne pehli do khud theek ki. Teesri mein soch chahiye, isliye tumhare liye chhodi.
- mypy ne bataya ki `int` ka vaada karke `str` lauta rahe ho, aur `jodo` par hints hi nahi hain (`strict` ka asar).

### Galti mat karna
- `uv.lock` ko git mein **daalo**. `.venv` aur `.env` ko **mat daalo**. Lock nahi hoga to "mere computer par to chalta hai" shuru.
- `pyproject.toml` mein `httpx2>=2.0` jaisi khuli range theek hai, pakka version lock file rakhti hai. Library banao to zyada kasna mat, doosre packages se takrayegi.
- Package ka naam `test`, `email`, `json` jaisa mat rakho.
- Purane project mein mypy strict ek din mein mat lagao. Ek folder se shuru karo.

### Yaad rakho
`src/`, `tests/`, `pyproject.toml`, `uv.lock`, README. Naya banda 5 minute mein chala paye.

### Practice
Q50.1 Version 2.3.1 hai. Batao agla: spelling theek ki; naya option joda; ek function ka naam badla.
Q50.2 `dependencies` aur `dependency-groups` ke `dev` mein kya fark hai? `pytest`, `httpx2`, `ruff`, `python-dotenv` kahan jayenge?
Q50.3 `def saaf(x, bhoolo=[])` ko sahi karo aur batao B006 kyun chillata hai.
Q50.4 Lock file git mein kyun honi chahiye, jab `pyproject.toml` pehle se hai?
Q50.5 `ganit` naam ke package ka folder naksha banao jisme do modules, tests aur ek command ho.

## 51. Internet se baat

### Kahani
Dadi ko phone lagaya. Line busy: thodi der baad phir lagao. Ghanti bajti rahi: 10 ghanti ke baad rakh do, din bhar kaan se mat lagaye raho. "Galat number": dobara lagane se bhi galat hi rahega. Internet par program bhi bilkul aise hi samajhdari se baat karta hai.

### Matlab kya hai
- **HTTP client** = program ka browser. `requests` purana aur mashhoor hai. `httpx` naya, async bhi karta hai. **httpx2** usi `httpx` ko aage badhane wala package hai, FastAPI ki team bhi ab yahi batati hai. Teeno ka tareeka lagbhag ek hai. Hum `httpx2` lenge.
- **Timeout** = kitni der intezaar. Uske baad chhod do.
- **Status code** = jawab ka number: `2xx` theek, `4xx` tumhari galti, `5xx` server ki galti.
- **Retry** = dobara koshish. **Backoff** = har baar zyada ruk kar: 1, 2, 4 second.
- **Jitter** = rukne mein thoda random, taaki hazaar log ek saath dobara na aayein.
- **Pagination** = data page-page karke aana.
- **Session / Client** = ek hi connection baar-baar use karna. Tez hota hai.

| Hua kya | Dobara koshish? |
|---|---|
| timeout, connection toota | haan, agar kaam dohrana safe hai |
| `429` (bahut zyada requests) | haan, `Retry-After` jitna ruk kar |
| `502`, `503`, `504` | haan, backoff se |
| `400`, `401`, `403`, `404`, `422` | nahi, pehle apni galti theek karo |

### Code
Asli internet ki jagah apna chhota nakli server banate hain. Isse har cheez jaanch sakte hain, gadbad bhi:

```python file=nakli_server.py
"""Ek nakli API jo kabhi-kabhi jaan-boojhkar gadbad karti hai."""
import json, threading, time
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

CHEEZEIN = ["pen", "kaapi", "scale", "rubber", "bag"]
kitni_baar: dict[str, int] = {}

class Nakli(BaseHTTPRequestHandler):
    def jawab(self, code, data, headers=None):
        body = json.dumps(data).encode()
        self.send_response(code)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        n = kitni_baar[u.path] = kitni_baar.get(u.path, 0) + 1
        if u.path == "/cheezein":
            page = int(parse_qs(u.query).get("page", ["1"])[0])
            i = (page - 1) * 2
            agla = page + 1 if i + 2 < len(CHEEZEIN) else None
            self.jawab(200, {"cheezein": CHEEZEIN[i:i + 2], "agla": agla})
        elif u.path == "/thaka" and n < 3:      # do baar mana, phir haan
            self.jawab(503, {"error": "thoda ruko"}, {"Retry-After": "0"})
        elif u.path == "/thaka":
            self.jawab(200, {"msg": "ab theek hoon", "koshish": n})
        elif u.path == "/dheema":
            time.sleep(0.5)
            self.jawab(200, {"msg": "der ho gayi"})
        elif u.path == "/mera":
            ok = self.headers.get("Authorization") == "Bearer nakli-chaabi"
            self.jawab(200 if ok else 401, {"andar": ok})
        else:
            self.jawab(404, {"error": "nahi mila"})

    def log_message(self, *a):
        pass

@contextmanager
def chalao():
    s = ThreadingHTTPServer(("127.0.0.1", 0), Nakli)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{s.server_port}"
    finally:
        s.shutdown()
        s.server_close()
```

Pehle seedhi baat. `raise_for_status()` 4xx aur 5xx ko error banata hai:

```python
import httpx2
from nakli_server import chalao

with chalao() as url, httpx2.Client(base_url=url, timeout=0.2) as c:
    r = c.get("/cheezein", params={"page": 1})
    print(r.status_code, r.json())

    print(c.get("/gayab").status_code, "(khud error nahi aayi!)")
    try:
        c.get("/gayab").raise_for_status()
    except httpx2.HTTPStatusError as e:
        print("Status error:", e.response.status_code)
    try:
        c.get("/dheema")
    except httpx2.TimeoutException as e:
        print("Timeout:", type(e).__name__)
```

Retry khud bhi likh sakte ho, par `tenacity` yeh kaam saaf karta hai:

```python
import httpx2
from tenacity import (retry, retry_if_exception, stop_after_attempt,
                      wait_exponential_jitter)
from nakli_server import chalao

PHIR_SE = {429, 502, 503, 504}

def phir_se_karein(e: BaseException) -> bool:
    if isinstance(e, httpx2.HTTPStatusError):
        return e.response.status_code in PHIR_SE
    return isinstance(e, httpx2.TransportError)   # timeout, line tooti

@retry(
    retry=retry_if_exception(phir_se_karein),
    stop=stop_after_attempt(4),
    wait=wait_exponential_jitter(multiplier=0.01, max=0.1),  # asli: 1, 30
    before_sleep=lambda s: print("  koshish", s.attempt_number, "fail"),
    reraise=True,
)
def lao(c: httpx2.Client, path: str) -> dict:
    r = c.get(path)
    r.raise_for_status()
    return r.json()

with chalao() as url, httpx2.Client(base_url=url, timeout=2) as c:
    print(lao(c, "/thaka"))
    try:
        lao(c, "/gayab")
    except httpx2.HTTPStatusError as e:
        print(e.response.status_code, "par dobara koshish nahi ki")
```

Pagination ko generator mein lapeto, aur chaabi environment se lo:

```python
import os
import httpx2
from nakli_server import chalao

def sab_cheezein(c: httpx2.Client):
    page = 1
    while page is not None:
        r = c.get("/cheezein", params={"page": page})
        r.raise_for_status()
        data = r.json()
        yield from data["cheezein"]
        page = data["agla"]

os.environ.setdefault("DUKAAN_KEY", "nakli-chaabi")   # sirf demo ke liye
headers = {"Authorization": f"Bearer {os.environ['DUKAAN_KEY']}"}

with chalao() as url:
    with httpx2.Client(base_url=url, headers=headers, timeout=2) as c:
        print(list(sab_cheezein(c)))
        print(c.get("/mera").json())
```

### Line by line
- `404` par `c.get` ne khud koi error nahi di. `raise_for_status()` bhoologe to error wala jawab data samajh liya jayega.
- `httpx2` mein timeout pehle se 5 second hai. `requests` mein timeout **hota hi nahi**, wahan hamesha `timeout=` do, nahi to program hamesha ke liye latak sakta hai.
- `/thaka` do baar toota, teesri baar chala. `/gayab` par ek bhi dobara koshish nahi hui, kyunki `404` dohrane se nahi badlega.
- `reraise=True` se aakhir mein asli error milti hai, tenacity ki apni nahi.
- `Client` mein `base_url`, `headers` ek baar likhe, sab requests mein lage.
- `sab_cheezein` use karne wale ko pata bhi nahi ki andar teen page aaye.

### Galti mat karna
- **POST ko andha retry mat karo.** Timeout hua, par ho sakta hai server ne paisa kaat liya ho aur sirf jawab raste mein khoya ho. Dobara bhejoge to do baar katega. Server **idempotency key** de to wahi key ke saath retry karo (FastAPI book, Chapter 22).
- Bina had ke retry mat karo. Beemar server par aur bheed lagti hai.
- `verify=False` se certificate ki jaanch band mat karo. Beech mein baitha chor sab padh lega.
- Chaabi URL ke `?key=...` mein mat bhejo, logs mein likhi jaati hai. Header mein bhejo.

### Yaad rakho
Timeout hamesha. Status hamesha jaancho. Retry sirf jab faayda ho, had ke saath.

### Practice
Q51.1 Batao retry karoge ya nahi: 401, timeout par GET, 503, 422, timeout par "paise bhejo" POST.
Q51.2 Bina tenacity ke `koshish(kaam, kitni=3)` likho jo 1, 2, 4... ke hisaab se ruke. Rukne wala function bahar se lo, taaki test mein sach mein na rukna pade.
Q51.3 `Retry-After: 7` header se second nikaalne wala function likho. Header na ho ya text ho to default do.
Q51.4 `httpx2.MockTransport` se bina kisi server ke `/mausam` ka test likho.
Q51.5 5 alag cheezon ka daam 5 requests se aata hai. `AsyncClient` aur `gather` se ek saath lao, par ek waqt mein 2 se zyada nahi.

## 52. Testing pro

### Kahani
Naya pressure cooker bazaar mein aane se pehle factory mein khaali, aadha bhara, poora bhara, ulta, sab tarah se jaancha jaata hai. Aur asli gas ki jagah test wali machine lagti hai, taaki roz factory na jale. Chapter 44 mein tumne test likhna seekha. Ab factory banate hain.

### Matlab kya hai
- **Fixture** = test ka taiyaar saamaan. `yield` ke baad safai.
- **tmp_path** = pytest ka diya khaali folder, har test ka alag.
- **monkeypatch** = kuch der ke liye environment ya function badlo, test ke baad khud wapas.
- **Mock** = nakli cheez jo yaad rakhti hai ki use kaise bulaya gaya.
- **capsys** aur **caplog** = print aur log pakadne ke fixtures.
- **Coverage** = tests ne code ki kitni lines chalayi.
- **Property test** (hypothesis) = tum niyam likho, auzaar sau tarah ke input khud banaye.

### Code
Jis code ko jaanchna hai:

```python file=bill.py
import csv, os
from pathlib import Path

class SMSError(Exception):
    pass

def chhoot(kul: int) -> int:
    """1000 ya zyada par 10%, 5000 ya zyada par 20%. Paise mein nahi."""
    if kul < 0:
        raise ValueError("kul minus mein nahi ho sakta")
    if kul >= 5000:
        return kul * 20 // 100
    if kul >= 1000:
        return kul * 10 // 100
    return 0

def file_ka_kul(path: Path) -> int:
    with path.open(newline="", encoding="utf-8") as f:
        return sum(int(r["daam"]) * int(r["kitne"])
                   for r in csv.DictReader(f))

def bill_bhejo(path: Path, phone: str, sms) -> str:
    kul = file_ka_kul(path)
    dena = kul - chhoot(kul)
    dukaan = os.environ.get("DUKAAN_NAAM", "Dukaan")
    text = f"{dukaan}: Rs {dena}"
    try:
        sms.bhejo(phone, text)
    except SMSError:
        return "SMS nahi gaya, bill counter par lo"
    return text
```

```python file=test_bill.py
from unittest.mock import Mock
import pytest
from bill import SMSError, bill_bhejo, chhoot, file_ka_kul

@pytest.fixture
def csv_file(tmp_path):
    p = tmp_path / "bill.csv"
    p.write_text("naam,daam,kitne\nbag,900,1\npen,10,20\n",
                 encoding="utf-8")
    return p

@pytest.fixture
def sms():
    return Mock(spec=["bhejo"])        # sirf yahi method hai

@pytest.mark.parametrize("kul, jawab", [
    (0, 0),
    (999, 0), (1000, 100),             # had ke dono taraf
    (4999, 499), (5000, 1000),
], ids=str)
def test_chhoot(kul, jawab):
    assert chhoot(kul) == jawab

def test_file(csv_file):
    assert file_ka_kul(csv_file) == 1100

def test_bill_jaata_hai(csv_file, sms, monkeypatch):
    monkeypatch.setenv("DUKAAN_NAAM", "Riya Store")
    assert bill_bhejo(csv_file, "98", sms) == "Riya Store: Rs 990"
    sms.bhejo.assert_called_once_with("98", "Riya Store: Rs 990")

def test_sms_band_ho_to_bhi_chale(csv_file, sms):
    sms.bhejo.side_effect = SMSError("network")
    assert "counter" in bill_bhejo(csv_file, "98", sms)
```

```vsh
coverage run --branch -m pytest -q | cut -c 1-9
coverage report -m --include=bill.py
```

Report ne ek chhooti line pakdi. Use bhi jaanchte hain:

```python pytest
import pytest
from bill import chhoot

def test_minus_mana_hai():
    with pytest.raises(ValueError, match="minus"):
        chhoot(-1)
```

Ab **hypothesis**. Yeh function `"aaab"` ko `"3a1b"` banata hai, aur doosra wapas kholta hai. Dekhne mein sahi lagta hai:

```python
import re
from itertools import groupby
from hypothesis import given, settings, strategies as st

def dabao(s: str) -> str:
    return "".join(f"{len(list(g))}{k}" for k, g in groupby(s))

def kholo(s: str) -> str:
    return "".join(k * int(n) for n, k in re.findall(r"(\d+)(\D)", s))

print(dabao("aaab"), kholo("3a1b"))

@settings(derandomize=True, database=None)
@given(st.text(alphabet="ab01"))
def test_wapas_wahi_mile(s):
    assert kholo(dabao(s)) == s

try:
    test_wapas_wahi_mile()
except AssertionError as e:
    print("Pakda gaya!")
    print(e.__notes__[0])
```

### Line by line
- Har had ke **dono taraf** test kiya: 999 aur 1000. `>` aur `>=` ki galti yahin chhupti hai.
- `Mock(spec=["bhejo"])` mein koi aur method bulaoge to error. Bina spec ke mock har cheez ko "haan" bolta hai, spelling ki galti ko bhi.
- `side_effect = SMSError(...)` se nakli SMS ne error uthayi. Asli mein network band karke yeh jaanchna mushkil tha.
- `monkeypatch.setenv` test ke baad khud hat gaya. Doosre test par asar nahi.
- `Missing` khaane mein likhi line kisi test ne nahi chalayi. `--branch` yeh bhi dekhta hai ki `if` ke dono raaste chale ya nahi.
- Hypothesis ne sabse **chhota** input dhoond kar diya jisse galti dikhti hai: ek digit. Humne sirf akshar socha tha.
- `derandomize=True` yahan isliye ki kitaab ka output same rahe. Apne project mein ise hata do.

### Galti mat karna
- 100% coverage ka matlab "sahi" nahi, sirf "chala". Bina `assert` ka test bhi coverage badhata hai.
- Sab kuch mock mat karo. Tab test sirf yeh batata hai ki mock mock hai. Sirf bahar ki cheezein mock karo: network, SMS, ghadi, paisa.
- `patch("bill.requests.get")` jaisa pata wahan ka do jahan cheez **use** hoti hai, wahan ka nahi jahan bani hai.
- Test ek doosre par nirbhar na hon. Kisi bhi order mein chalein.
- Kabhi paas kabhi fail wala test (**flaky**) turant theek karo, nahi to log laal nishaan dekhna chhod denge.

**Kya test karein?** Pehle paisa, login, data mitane wale kaam. Phir haden, khaali input, error ke raaste. Jo bug mila, uska test pehle likho, phir theek karo. Python ya library ke apne kaam ka test mat likho.

### Yaad rakho
Had ke dono taraf, error ka raasta, bahar ki duniya nakli. Coverage chhooti jagah dikhata hai, sachai nahi.

### Practice
Q52.1 `chhoot` ke kis test se pata chalta ki kisi ne `>= 1000` ki jagah `> 1000` likh diya?
Q52.2 `diary.py` ka `likho(text)` file ka naam `DIARY` environment se leta hai. `tmp_path` aur `monkeypatch` se test likho.
Q52.3 `paasa()` `random.randint` se dice phenkta hai. 6 aane par "Jeet gaye". Bina kismat ke dono raaste test karo.
Q52.4 Hypothesis se jaancho: list ko sort karne ke baad lambai wahi rahe, aur har agla number pichhle se chhota na ho.
Q52.5 `kholo` aur `dabao` ko digit ke liye theek karo aur hypothesis se pass karao.

## 53. Pandas se pehli mulaqat, aur Python tez kaise ho

### Kahani
Mele ka hisaab: 5000 parchiyan. Ek-ek parchi uthakar jodoge to raat ho jayegi. Munshi ji bade register mein poora column ek saath jod dete hain. **Pandas** wahi munshi hai. Aur jab kaam dheema ho, to pehle ghadi lekar dekho ki der **kahan** lag rahi hai, phir theek karo.

### Matlab kya hai
- **DataFrame** = register: rows aur columns wali table. **Series** = ek column.
- **Vectorized** = poore column par ek saath kaam, loop ke bina.
- **Profiling** = naapna ki waqt kahan ja raha hai.
- **timeit** = chhote code ko kai baar chala kar time naapna.
- **cProfile** = har function kitni baar chala aur kitna time liya.
- **`__slots__`** = object ko pehle se bata do kaunse khaane honge, to memory kam lagti hai.

### Code
```python
import io
import pandas as pd

csv_text = """din,cheez,daam,kitne
som,pen,10,5
som,kaapi,40,2
mangal,pen,10,8
mangal,bag,900,
"""
df = pd.read_csv(io.StringIO(csv_text))
print(df)
print("Khaali khaane:", int(df["kitne"].isna().sum()))

df["kitne"] = df["kitne"].fillna(0).astype(int)
df["kul"] = df["daam"] * df["kitne"]
print(df[df["kul"] >= 80][["cheez", "kul"]])
print(df.groupby("cheez")["kul"].sum().sort_values(ascending=False))
```

Yeh sirf darwaza hai. `merge`, `pivot`, graph aur bade data ki poori baat **ML book** ke Chapter 12 aur 13 mein hai.

Ab der kahan lag rahi hai? cProfile se poochho:

```python
import cProfile, pstats

def saaf(naam):
    return naam.strip().lower()

def pehle_se_hai(naam, list_):
    return naam in list_                 # list mein ek-ek dekhna

def alag_naam(naamon):
    mile = []
    for n in naamon:
        n = saaf(n)
        if not pehle_se_hai(n, mile):
            mile.append(n)
    return mile

naamon = [f" Naam{i} " for i in range(3000)]
with cProfile.Profile() as pr:
    alag_naam(naamon)

s = pstats.Stats(pr)
kaam = {k[2]: v for k, v in s.stats.items()}
print("saaf chala        :", kaam["saaf"][0], "baar")
print("pehle_se_hai chala:", kaam["pehle_se_hai"][0], "baar")
sabse = max(["saaf", "pehle_se_hai"], key=lambda n: kaam[n][2])
print("Zyada time kisne liya:", sabse)
```

Ilaaj ek shabd ka hai: list ki jagah `set`. timeit se farak naapo:

```python
import timeit, tracemalloc

sab = list(range(20_000))
sab_set = set(sab)
t_list = timeit.timeit(lambda: 19_999 in sab, number=200)
t_set = timeit.timeit(lambda: 19_999 in sab_set, number=200)
print("set 100 guna se zyada tez:", t_list > 100 * t_set)

class Aam:
    def __init__(self, x, y):
        self.x, self.y = x, y

class Halka:
    __slots__ = ("x", "y")
    def __init__(self, x, y):
        self.x, self.y = x, y

def memory(banao):
    tracemalloc.start()
    rakho = banao()
    m = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    return m

normal = memory(lambda: [Aam(i, i) for i in range(20_000)])
halka = memory(lambda: [Halka(i, i) for i in range(20_000)])
gen = memory(lambda: (Aam(i, i) for i in range(20_000)))
print("slots se memory kam:", halka < normal)
print("generator lagbhag khaali:", gen < normal / 100)
```

### Line by line
- `kitne` mein ek khaana khaali tha, isliye poora column point wala (`5.0`) ban gaya. `fillna(0).astype(int)` ne theek kiya. Asli kaam mein pehle socho: khaali ka matlab 0 hai ya "pata nahi"?
- `df["daam"] * df["kitne"]` ne poora column ek saath guna kiya.
- `df[df["kul"] >= 80]` sirf sach wali rows rakhta hai.
- cProfile mein dono function 3000 baar chale, par time `pehle_se_hai` kha gaya, kyunki list lambi hoti gayi. Andaze se log aksar galat function theek karte hain.
- `cProfile` terminal se bhi: `python -m cProfile -s cumulative app.py`.
- Generator ne abhi ek bhi `Aam` nahi banaya, isliye memory lagbhag zero. Dataclass mein slots chahiye to `@dataclass(slots=True)`.

**Kab kya?**

| Haalat | Pehla ilaaj |
|---|---|
| dheema hai, pata nahi kyun | cProfile |
| "hai ya nahi" baar-baar poochhna | `set` ya `dict` |
| wahi hisaab baar-baar | `lru_cache` |
| bahut bada data, ek-ek chahiye | generator |
| lakhon chhote objects | `slots` |
| table, group, jod | Pandas |
| internet ka intezaar | threads ya async (Chapter 42, 43) |
| bhaari ganit | NumPy, phir processes |

### Galti mat karna
- Naapne se pehle tez mat karo. Saaf code pehle, tez code zaroorat par.
- DataFrame par `for` loop (`iterrows`) se jodna mat shuru karo. Column ka kaam column se.
- 20 lines ki CSV ke liye Pandas mat laao, `csv` kaafi hai. Pandas bhaari package hai.
- timeit ek baar chala kar faisla mat lo. Computer par doosra kaam bhi chal raha hota hai.

### Yaad rakho
Pehle naapo, phir badlo. Sahi dabba (set, dict) aksar sabse bada ilaaj hai.

### Practice
Q53.1 Upar ke `df` se har `din` ki kul bikri nikaalo.
Q53.2 `alag_naam` ko set ke saath likho. Order wahi rahe.
Q53.3 Text mein se lambe shabd chhaantne wala kaam loop aur comprehension dono se likho aur jaancho ki jawab same hai. timeit kaise lagaoge?
Q53.4 `Point` dataclass `slots=True` se banao aur dikhao ki naya khaana (`p.z = 1`) jodne par kya hota hai.
Q53.5 Dost bola "Python dheema hai, main C++ mein likhunga". Program 1 second mein se 0.9 second database ka intezaar karta hai. Kya kahoge?

## Revision Test 8
R8.1 Batao kya use karoge: har cheez ki ginti; pichhle 10 messages; sabse zaroori kaam pehle; `naya/bheja/pahuncha` halat.
R8.2 Galti dhoondo: `log.info(f"login {user} password={pw}")` aur `except Exception: pass`.
R8.3 `2026-03-31T23:30:00+05:30` UTC mein kaunsi tareekh hai? Code se dikhao. Mahine ki report mein isse kya gadbad ho sakti hai?
R8.4 Script raat ko robot chalata hai. File kharab ho to robot ko kaise pata chalega? Do cheezein batao.
R8.5 Timeout ke bina `requests.get(url)` production mein kya kar sakta hai? Aur `POST` par andha retry?
R8.6 `jaldi(data)` ke test mein asli SMS chala jaata hai. Kaise theek karoge? Do line ka code dikhao.
R8.7 `src/`, `tests/`, `pyproject.toml`, `uv.lock`, `.env`, `.venv`: kaun git mein jayega, kaun nahi?
R8.8 `groupby` se ek hi naam ke do group kyun aaye? Do ilaaj batao.

## Project 9: Bikri Report Tool

**Goal:** Ek asli command line tool jo dost bhi install kar sake. Woh bikri ki CSV padhta hai, har cheez ka daam ek API se laata hai, aur report deta hai. Poore Part 8 ka nichod.

**Kaise dikhega:**

```text
$ bikri jan.csv --top 2
WARNING line 5 chhodi: kitne galat hai: 'do'
WARNING daam nahi mila: jaadu
cheez            kitne      rupaye
bag                  1      900.00
kaapi                2       80.00
KUL                        1050.00
```

(Jo cheez `--top` mein nahi aayi, uska paisa bhi `KUL` mein hai.)

**Niyam:**

- `src/bikri/` layout, `pyproject.toml`, `bikri` naam ki entry point command.
- API ka pata aur chaabi environment se (`BIKRI_API_URL`, `BIKRI_API_KEY`). Pata na ho to exit code 2.
- Paise `Decimal` mein, float mein nahi. `0.1 + 0.2` float mein theek `0.3` nahi hota.
- CSV ki kharab row par program ruke nahi: `WARNING` line number ke saath.
- API par timeout, aur `503` jaisi gadbad par zyada se zyada 4 koshish. `404` par koi retry nahi.
- Report stdout par, logs stderr par. File gayab ya API band ho to exit code 1.
- Tests bina internet ke. Coverage 85% se zyada. `ruff check` aur `mypy --strict` saaf.

**Steps:**

1. `settings.py`: environment padho, ek frozen dataclass lautao.
2. `data.py`: CSV se `Bikri` objects ka generator.
3. `api.py`: `DaamAPI` class, andar `httpx2.Client` aur retry.
4. `report.py`: sirf hisaab aur text. Na file, na internet. Isliye test sabse aasaan.
5. `cli.py`: argparse, logging, exit code. Sab ko jodo.
6. `tests/`: `MockTransport` se API, `tmp_path` se file, `capsys` se output.
7. Ek nakli server banao aur asli command usi ke saath chalao.
8. ruff, mypy, coverage, phir `uv build`.

**Extra challenge:** `--format json` jodo, daam ko ek din ke liye file mein cache karo, aur GitHub par daal kar CI mein tests chalao.

## Aage kya?

Shabaash! Tumne Python zero se asli project tak seekh li. Ab apna raasta chuno:

1. **FastAPI book** (`3-FastAPI-Book.pdf`): apni API banao. Iske baad **Databases book**.
2. **AI Agents book** aur **ML book**: Python se AI aur Machine Learning.
3. **DSA book**: interview ke sawaal aur tez sochna.
4. **DevOps** aur **AWS** books: apna code duniya tak pahunchana.
5. Doosri bhasha ka mann ho: **JavaScript + TypeScript**, phir **React** aur **Node**. Ya **Java**, phir **Spring Boot**.

Project 9 ko apne asli kaam mein badlo: ghar ka kharcha, dukaan ka stock, cricket ka score. Purane chapters ke sawaal ek mahine baad dobara karo.

**Is book mein kya nahi hai:** metaclasses, C extensions aur Django. Inki zaroorat baad mein padegi.
