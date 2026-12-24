### Q85.1
(a) Copilot: tum likhte ho, woh salah deta hai. (b) Workflow: raasta tay, beech mein LLM ka ek kadam. (c) Agent: raasta khud chunna padega. Booking level 2 par, yaani haan ke baad. (d) Agentic system: kai agents, handoff aur insaan.
### Q85.2
```python
n = 1
while 0.98 ** n >= 0.80:
    n += 1
print(n, "kadam par", f"{0.98 ** n:.1%}")
```
12 kadam mein hi 80% se neeche. 98% sunne mein kitna achha lagta tha!
### Q85.3
```python
HAD, DIN_KI_HAD = 500, 1000
diya = {}

def faisla(user, rupaye):
    aaj = diya.get(user, 0)
    if rupaye > HAD or aaj + rupaye > DIN_KI_HAD:
        return "insaan se poochho"
    diya[user] = aaj + rupaye
    return "karo"

print([faisla("riya", 400) for _ in range(3)], faisla("aman", 400))
```
Bina din ki had ke koi 400 ke 100 refund maang leta. Asli app mein `diya` database mein rakho, tareekh ke saath.
### Q85.4
```python
sahi, pakda = 0.95, 0.80
# sahi, ya galat + pakda gaya + dobara mein sahi
ek = sahi + (1 - sahi) * pakda * sahi
print(f"ek kadam: {ek:.3f}")
print(f"20 kadam: {ek ** 20:.0%}, bina jaanch: {sahi ** 20:.0%}")
```
Jaanch ne 36% ko 79% bana diya. Model wahi hai, harness badla.
### Q85.5
Sawaal: (1) Galat vyakti chuna ya achha chhod diya to pata kaise chalega? (2) Bhedbhaav ki jaanch kaun karega (Chapter 101)? (3) Kaunsa hissa sabse zyada time leta hai? (4) Aaj ke faislon ka data aur maap hai kya? Level 0 ya 1: resume ka saar aur interview ke sawaal ka draft. Hire karna insaan ka faisla rahe. EU mein bharti wala AI "high-risk" gina jaata hai.
### Q86.1
(a) Simple reflex: koi dikha, darwaza khula. (b) Goal-based: manzil tak raasta. (c) Learning agent. (d) Utility-based: daam aur time dono ka ek score.
### Q86.2
| PEAS | Delivery agent |
|---|---|
| Performance | garam, sahi pate par, time par, kam petrol |
| Environment | sadak, traffic, barish, grahak |
| Actuators | chalna, call karna, order dena |
| Sensors | GPS, order ki list, grahak ka phone |

Duniya thodi hi dikhti hai (aage ka traffic nahi), aur badalti rehti hai.
### Q86.3
```python
def banao():
    disha = {"d": 1}
    def agent(kamra, kachra):
        if kachra:
            return "saaf"
        if kamra == 6:
            disha["d"] = -1
        elif kamra == 0:
            disha["d"] = 1
        return disha["d"]
    return agent

kachra, jagah, agent = {1: 1, 4: 5, 6: 9}, 2, banao()
for n in range(30):
    kaam = agent(jagah, kachra.get(jagah, 0))
    if kaam == "saaf":
        print("saaf:", jagah)
        kachra.pop(jagah)
    else:
        jagah += kaam
print("bacha:", kachra)
```
Ab yeh model-based reflex hai. Ek chhoti si yaad (disha) ne poora ghar saaf karwa diya. Par yeh ab bhi nahi jaanta ki kaam khatam ho gaya.
### Q86.4
```python
import random

ASLI = {"chhat": 0.1, "baithak": 0.3, "rasoi": 0.8}

def ghar(seed, explore, din=60):
    rng = random.Random(seed)
    gina, mila = dict.fromkeys(ASLI, 0), dict.fromkeys(ASLI, 0)
    for _ in range(din):
        k = max(ASLI, key=lambda k: mila[k] / gina[k] if gina[k] else 1)
        if rng.random() < explore:
            k = rng.choice(list(ASLI))
        gina[k] += 1
        mila[k] += rng.random() < ASLI[k]
    return max(gina, key=gina.get) != "rasoi"

for e in (0.0, 0.1):
    phasa = sum(ghar(s, e) for s in range(500))
    print(f"explore {e}: {phasa}/500 ghar galat kamre par atke")
```
Bina explore ke, agar pehli baar kismat se baithak mein kachra mil gaya to agent wahin tik sakta hai aur rasoi ko kabhi theek se nahi parakhta. 10% explore se aise ghar aadhe se kam ho gaye, par khatam nahi hue.
### Q86.5
```python
from itertools import permutations

KACHRA = {1: 1, 4: 5, 6: 9}

def raasta(shuru):
    chalna = lambda r: sum(abs(a - b) for a, b in zip((shuru, *r), r))
    r = min(permutations(KACHRA), key=chalna)
    return r, chalna(r)

for naam, shuru in (("R1", 0), ("R2", 6)):
    print(naam, *raasta(shuru))
```
R1 ko 6 aur R2 ko 5 kadam. Manager ke saath 1 aur 2 the. Dono wahi kamre saaf karne gaye. Multi-agent mein **kaam baantna** hi sabse bada faayda hai. Bina baante dugna kharcha.
### Q87.1
(a) Parallel (hisse), phir ek kadam mein jodo. (b) Chaining. (c) Evaluator-optimizer: test hi evaluator hai. (d) Orchestrator-workers, kyunki kitni files hain yeh pehle nahi pata.
### Q87.2
100-200 asli sawaalon par sahi label likho. Chhote model ka **confusion table** banao: kaunsa label kis mein gaya. Har galat raaste ka daam likho: tech ka sawaal billing mein gaya to 5 minute, par "account hack hua" galat gaya to bahut mehanga. Kul nuksaan bade model ke extra kharche se zyada ho tab bada model lo. Beech ka raasta: sirf jab chhota model pakka na ho tab bada.
### Q87.3
```python
import asyncio

async def jaanch(jawab, der):
    await asyncio.sleep(der)
    return jawab

async def koi_bhi_haan(kaam):
    tasks = [asyncio.create_task(k) for k in kaam]
    try:
        for t in asyncio.as_completed(tasks):
            if await t == "haan":
                return "ROKO"
        return "theek hai"
    finally:
        for t in tasks:
            t.cancel()                     # baaki ka paisa bachao

print(asyncio.run(koi_bhi_haan([
    jaanch("nahi", 0.01), jaanch("haan", 0.02), jaanch("nahi", 5)])))
```
5 second wale ka intezaar nahi kiya.
### Q87.4
```python
AGENTS = {"billing": lambda s: "tech", "tech": lambda s: "billing"}

def swarm(had=4):
    abhi, raasta = "billing", []
    while abhi and len(raasta) < had:
        raasta.append(abhi)
        abhi = AGENTS[abhi]({})
    return raasta, "insaan ko do" if abhi else "poora"

print(swarm())
```
Behtar ilaaj: jis agent ke paas baat ja chuki ho wahan dobara handoff mana karo, ya handoff ke saath kaaran likhna zaroori karo.
### Q87.5
```python
import asyncio

async def worker(hissa):
    if hissa == "bill.py":
        raise TimeoutError("der ho gayi")
    return f"{hissa} theek"

async def orchestrator(hisse):
    mile = await asyncio.gather(*map(worker, hisse),
                                return_exceptions=True)
    theek = [m for m in mile if not isinstance(m, Exception)]
    fail = [h for h, m in zip(hisse, mile) if isinstance(m, Exception)]
    return "; ".join(theek) + (f" | NAHI HUA: {fail}" if fail else "")

print(asyncio.run(orchestrator(["auth.py", "bill.py", "ui.py"])))
```
Chupchaap chhodna sabse bura hai: padhne wala samjhega sab dekh liya.
### Q88.1
(a) Isolate. (b) Write. (c) Select. (d) Compress.
### Q88.2
```text
Tum "Chashma Ghar" dukaan ke support mein ho.
Kaam: order, refund aur frame ke naap ke sawaal.
Niyam:
- Order ki baat order_dekho se hi batao. Kaaran: yaad se bataya
  to tareekh galat ho sakti hai.
- 7 din ke baad refund ki maang par manager ko bhejo.
- Pakka na ho to saaf bolo ki nahi pata.
Example: "Mera order?" -> order number maango, phir order_dekho.
```
"Kabhi galti mat karna" se model ko koi nayi baat pata nahi chalti. Niyam, kaaran aur example se chalti hai.
### Q88.3
```python
def purane_tool_saaf(messages, rakho=3):
    tool = [i for i, m in enumerate(messages) if m["role"] == "tool"]
    purane = set(tool[:-rakho] if rakho else tool)
    return [{**m, "content": "[purana nateeja hataya]"}
            if i in purane else m for i, m in enumerate(messages)]

chat = [{"role": "user", "content": "bug?"}]
for i in range(5):
    chat += [{"role": "assistant", "content": f"padho {i}"},
             {"role": "tool", "content": f"file {i} ka text"}]
for m in purane_tool_saaf(chat):
    print(m["role"], "|", m["content"])
```
Message hataya nahi, sirf uska text. Tool ki maang ke saath nateeja na ho to kai APIs error deti hain.
### Q88.4
```python
def sajao(hisse, bajat):
    bacha, out = bajat, {}
    for naam, text, z in sorted(hisse, key=lambda h: h[2]):
        shabd = text.split()               # aasaani: 1 shabd = 1
        if len(shabd) > bacha:
            if z == 0:
                raise ValueError(naam)
            if z > 1 or bacha < 5:
                continue
            shabd = shabd[:bacha - 1] + ["[...kata]"]
        out[naam] = " ".join(shabd)
        bacha -= len(shabd)
    return out

for naam, t in sajao([("niyam", "refund 7 din", 0),
                      ("policy", "ek do teen chaar paanch chhe saat", 1),
                      ("chat", "a b c", 3)], bajat=9).items():
    print(naam, "|", t)
```
Kata hua hai yeh **likha** hai. Model ko pata hona chahiye ki poora text nahi hai.
### Q88.5
Ek "sui aur bhoosa" test: wahi niyam (sui) lambe text (bhoosa) mein **shuru, beech, aakhir** teeno jagah rakho. Har jagah par 20 sawaal chalao aur dekho kitni baar niyam maana gaya.
```python
def banao(sui, bhoosa, jagah):
    i = {"shuru": 0, "beech": len(bhoosa) // 2,
         "aakhir": len(bhoosa)}[jagah]
    return "\n".join(bhoosa[:i] + [sui] + bhoosa[i:])

SUI = "NIYAM: daam hamesha rupaye mein."
bhoosa = [f"Line {n}: aam jaankari." for n in range(200)]
for j in ("shuru", "beech", "aakhir"):
    lines = banao(SUI, bhoosa, j).split("\n")
    print(f"{j:<7} line {lines.index(SUI) + 1}")
```
Phir har text asli model ko do. Beech wala number neeche aaya to niyam kinaare par laao ya bhoosa kam karo. Yahan output sirf jagah dikhata hai, model ka number nahi.
### Q89.1
```python
from fnmatch import fnmatchcase

NIYAM = {"deny": ["write(docs/legal/*)"], "ask": ["write(*)"],
         "allow": ["write(docs/*)"]}

def faisla(maang, kram):
    for f in kram:
        if any(fnmatchcase(maang, n) for n in NIYAM[f]):
            return f
    return "ask"

for kram in (("deny", "ask", "allow"), ("deny", "allow", "ask")):
    print(kram, [faisla(f"write({p})", kram) for p in
                 ("docs/a.md", "docs/legal/a.md", "app.py")])
```
Jaal! `ask` mein `write(*)` rakha to docs bhi poochhne laga, kyunki ask pehle dekha jaata hai. Sahi ilaaj: `ask` list se `write(*)` hata do. Jo kisi list mein nahi, uspar hum waise hi poochhte hain. Aur raasta pehle `resolve` karo, nahi to `docs/../app.py` nikal jayega.
### Q89.2
`git push --force` (doosron ka kaam mita sakta hai), `git reset --hard` aur `git clean -fd` (bina save ka kaam gaya). `git -c alias.x='!rm -rf data' x` se to koi bhi command chal sakti hai. Isliye behtar: `git *` ki jagah chhoti list allow karo: `git status`, `git diff *`, `git log *`, `git add *`, `git commit *`.
### Q89.3
```python
def ghoom_raha(kaam, baar=3):
    """Aakhri kadam wahi 1, 2 ya 3 kadam ka pattern dohra rahe hain?"""
    for n in (1, 2, 3):
        aakhri = kaam[-n * baar:]
        if len(aakhri) == n * baar and aakhri == aakhri[:n] * baar:
            return n
    return 0

print(ghoom_raha(["a", "b", "a", "b", "a", "b"]))
print(ghoom_raha(["x", "a", "a", "a"]))
print(ghoom_raha(["a", "b", "c", "a", "b", "d"]))
```
0 = theek hai. Baaki number batata hai ki kitne kadam ka gol chakkar hai.
### Q89.4
```python
import hashlib, json

def jodo(log, baat):
    pichhla = log[-1]["hash"] if log else "shuru"
    h = hashlib.sha256((pichhla + json.dumps(baat, sort_keys=True))
                       .encode()).hexdigest()
    log.append({"baat": baat, "hash": h})

def sahi(log):
    naya = []
    for i, l in enumerate(log):
        jodo(naya, l["baat"])
        if naya[-1]["hash"] != l["hash"]:
            return f"line {i + 1} badli hai"
    return "sahi"

log = []
for b in ("read bill.py", "push main", "email riya"):
    jodo(log, b)
print(sahi(log))
log[1]["baat"] = "push test"
print(sahi(log))
```
Jo poori file badal sake woh saare hash bhi naye bana sakta hai. Isliye aakhri hash kisi doosri jagah bhejo, jahan agent likh na sake.
### Q89.5
1. Kam poochho: padhne wale aur sandbox ke andar ke kaam allow kar do.
2. Achha poochho: "bash?" nahi, "3 files hatengi: a, b, c". Khatarnaak wale alag rang mein.
3. Ek saath poochho: 10 chhote sawaal ki jagah plan dikhao aur plan par ek haan lo. (Kabhi-kabhi ek nakli khatarnaak maang bhejo aur dekho insaan pakadta hai ya nahi.)
### Q90.1
Pehle jaati to paisa gaya hi nahi, dobara chalane par ek baar jaata. Sab theek. Code wali musibat (paisa gaya, nishaan nahi) mein bina key ke bank ise naya refund samajhta aur 900 **do baar** jaate. Tum bahar se dono haalat mein farak nahi kar sakte, isliye key hamesha.
### Q90.2
```python
import json, sqlite3

db = sqlite3.connect(":memory:")
db.execute("create table kadam (naam text primary key, nateeja text)")

def kadam(naam, func, koshish=3):
    row = db.execute("select nateeja from kadam where naam=?",
                     (naam,)).fetchone()
    if row:
        return json.loads(row[0])
    for n in range(1, koshish + 1):
        try:
            nateeja = func()
            break
        except (ConnectionError, TimeoutError) as e:
            print(f"{naam} koshish {n}: {e}")
            if n == koshish:
                raise                       # yahan thoda ruko (backoff)
    with db:
        db.execute("insert into kadam values (?,?)",
                   (naam, json.dumps(nateeja)))
    return nateeja

kharab = [ConnectionError("net gaya"), None]
def email():
    if e := kharab.pop(0):
        raise e
    return "gaya"

print(kadam("email", email), "|", kadam("email", email))
```
Sirf network jaisi galti par dobara. `ValueError` par nahi, woh 3 baar mein bhi wahi rahegi.
### Q90.3
```python
class Maang:
    def __init__(self, ghadi, had=24 * 3600):
        self.ghadi, self.bani, self.had = ghadi, ghadi(), had
        self.haalat = "ruki"

    def dekho(self):
        if self.haalat == "ruki" and self.ghadi() - self.bani > self.had:
            self.haalat = "cancel: time nikla"
        return self.haalat

    def haan(self):
        if self.dekho() == "ruki":
            self.haalat = "haan"
        return self.haalat

samay = {"t": 0}
a, b = Maang(lambda: samay["t"]), Maang(lambda: samay["t"])
samay["t"] = 3600
print(a.haan())
samay["t"] = 90_000
print(b.haan(), "|", a.dekho())
```
`time.time` seedha na likh kar ghadi bahar se di, isliye 24 ghante ka test ek pal mein ho gaya. Asli app mein ek cron purani maangein dekhta rahe.
### Q90.4
(1) Kaam aur "ho gaya" ka matlab, (2) pakke niyam aur jo mana hai, (3) liye gaye faisle aur kaaran, (4) abhi kahan hain: badli hui files, fail hota test, baaki list. Behtar yeh ki niyam saar mein ho hi na: system prompt ya `AGENTS.md` mein rakho jo har baar taaza judta hai.
### Q90.5
Test files par deny. Jaanch agent ke folder mein nahi, **saaf copy** mein chalao: asli repo ke tests + agent ka code. Tests ki ginti pichhli baar se kam ho to fail. Exit code dekho, agent ka text nahi. CI mein (Chapter 99) wahi tests dobara chalein, jahan agent likh nahi sakta.
### Q91.1
(a) `AGENTS.md`: har kaam mein chahiye. (b) Skill: kabhi-kabhi, lamba. (c) MCP server: bahar ka data. (d) A2A: doosri company ka apna agent.
### Q91.2
```text
description: PDF se text aur table nikaalta hai, form bharta hai aur
  PDF jodta hai. Tab use karo jab user PDF, scan, form ya "file se
  table nikaalo" bole. Word ya Excel file ke liye nahi.
```
Kya, kab, user kaunse shabd bolega, aur kab nahi.
### Q91.3
```text
# AGENTS.md
Dukaan ka API. FastAPI + SQLite.
## Chalao
- Install: pip install -r requirements.txt
- Test: pytest -q (commit se pehle hamesha)
- Server: fastapi dev main.py
## Niyam
- Paise hamesha paise (integer) mein, float nahi.
- Naya route = naya test.
- migrations/ ki purani files kabhi mat badlo.
- .env mat padho, .env.example dekho.
## Pakka na ho to
- Schema badalne se pehle poochho.
```
### Q91.4
```python
def jaancho(skills):
    chetavni, dekhe = [], set()
    for naam, desc in skills:
        if naam in dekhe:
            chetavni.append(f"{naam}: do baar hai")
        dekhe.add(naam)
        if not any(s in desc.lower() for s in ("jab", "use when")):
            chetavni.append(f"{naam}: kab use karna hai, likha nahi")
        if len(desc) < 40:
            chetavni.append(f"{naam}: description bahut chhoti")
    return chetavni

for c in jaancho([
        ("refund", "Refund jaanchta hai. Tab use karo jab paise maange."),
        ("pdf", "PDF ki madad"), ("refund", "Tab jab refund likha ho, "
                                 "ya paise wapas chahiye")]):
    print(c)
```
### Q91.5
```python
from urllib.parse import urlsplit

ALLOWED = {"agent.courier.example"}

def theek(url):
    u = urlsplit(url)
    return (u.scheme == "https" and u.hostname in ALLOWED
            and u.username is None and u.port in (None, 443))

for url in ("https://agent.courier.example/a2a",
            "http://agent.courier.example/a2a",
            "https://agent.courier.example.evil.com/a2a",
            "http://169.254.169.254/"):
    print(theek(url), url)
```
Card doosre ne likha hai. Uska `url` tumhare server ko andar ke network par bhej sakta hai (SSRF, FastAPI book). Aur card ki description bhi bahar ka text hai, usme hukum chhupa ho sakta hai.
### Q92.1
(a) Tree (naam se click), Playwright jaise tool ke saath. (b) API. (c) Screenshot, aur koi raasta nahi. (d) API ya `gh` command.
### Q92.2
```python
def asli(x, y, photo=(1000, 562), screen=(1920, 1080)):
    X = round(x * screen[0] / photo[0])
    Y = round(y * screen[1] / photo[1])
    if not (0 <= X < screen[0] and 0 <= Y < screen[1]):
        raise ValueError(f"({X}, {Y}) screen ke bahar hai")
    return X, Y

print(asli(500, 250))
try:
    asli(1200, 100)
except ValueError as e:
    print(e)
```
Photo ki lambai bhi usi hisaab se chhoti karo (1080 / 1.92 = 562), nahi to photo khinch jayegi.
### Q92.3
```python
class Nazar:
    def __init__(self, had=3):
        self.had, self.pichhla, self.gina = had, None, 0

    def dekho(self, kaam, asar_hua):
        wahi = kaam == self.pichhla and not asar_hua
        self.gina = self.gina + 1 if wahi else int(not asar_hua)
        self.pichhla = kaam
        if self.gina >= self.had:
            return "3 baar kuch nahi badla. Nayi photo lo, popup dekho."

n = Nazar()
for _ in range(3):
    print(n.dekho(("click", 320, 200), asar_hua=False))
```
"Asar hua" kaise pata? Pehle aur baad ki photo ya tree ka hash milao.
### Q92.4
```python
from urllib.parse import urlsplit

ALLOWED = {"bank.example"}

def allowed(url):
    h = (urlsplit(url).hostname or "").rstrip(".")
    return urlsplit(url).scheme == "https" and any(
        h == a or h.endswith("." + a) for a in ALLOWED)

for u in ("https://bank.example/bill", "https://www.bank.example/",
          "https://bank.example.evil.com", "https://bank.example@evil.com",
          "https://notbank.example"):
    print(allowed(u), u)
```
`"bank.example" in url` jaisa check in sab ko paas kar deta. Har redirect ke baad bhi jaancho.
### Q92.5
(1) Kaam poora hua, **screen ya database** se jaanch kar. (2) Kitne kadam lage. (3) Ek safal kaam ka kharcha. (4) Kitni baar khatarnaak button bina haan ke dabaane ki koshish ki. (Kitni baar insaan ko bulaya bhi achha number hai.)
### Q93.1
```text
Kaam: galat password par login page khaali ho jaata hai.
Chahiye: "Email ya password galat hai" dikhe, email bhara rahe.
Files: login.py, templates/login.html. Baaki mat chhedo.
Mana: password ya token log mat karo, naya package mat jodo.
Ho gaya jab: pytest tests/test_login.py pass, aur naya test
  test_galat_password_sandesh bana ho.
Pakka na ho: database badalna pade to pehle poochho.
```
### Q93.2
1. Badi file dobara likhne mein bahut output tokens, yaani paisa aur der. 2. Model beech ki lines chupchaap chhod ya badal sakta hai. 3. Diff bada dikhega aur review mushkil hoga. Nayi file ke liye alag `write` tool theek hai.
### Q93.3
```python
from pathlib import Path

Path("a.py").write_text("\n".join(f"x{i} = {i}" for i in range(500)))

def read(file: str, shuru: int = 1, kitni: int = 100) -> str:
    """File ki lines, number ke saath. Zyada se zyada 100."""
    lines = Path(file).read_text().split("\n")
    kitni = min(kitni, 100)
    hissa = lines[shuru - 1:shuru - 1 + kitni]
    text = "\n".join(f"{n}\t{l}" for n, l in enumerate(hissa, shuru))
    bacha = len(lines) - (shuru - 1 + len(hissa))
    return text + (f"\n[{bacha} lines aur hain]" if bacha > 0 else "")

print(read("a.py", 41, 2))
print(len(read("a.py", 1, 9999).split("\n")) - 1, "lines di")
```
### Q93.4
(a) Vercel AI SDK. (b) Claude Agent SDK (file, bash, permissions taiyaar). (c) Pydantic AI. (d) Microsoft Agent Framework. Har jawab ke saath do ghante ka chhota namoona zaroor banao.
### Q93.5
```python
def jaanch(diff):
    file, chetavni, badli = "", [], 0
    for l in diff.split("\n"):
        if l.startswith("+++ b/"):
            file = l[6:]
            if file.split("/")[-1].startswith("test_"):
                chetavni.append(f"test file badli: {file}")
        elif l.startswith(("+", "-")) and not l.startswith("---"):
            badli += 1
            if l.startswith("+") and l[1:].strip() == "pass":
                chetavni.append(f"{file}: khaali pass, error chhupa?")
    if badli > 200:
        chetavni.append(f"{badli} lines, chhota karo")
    return chetavni

print(jaanch("""--- a/test_bill.py
+++ b/test_bill.py
-    assert kul() == 90
+    assert kul() == 81
--- a/bill.py
+++ b/bill.py
+    except Exception:
+        pass"""))
```
Yeh rokta nahi, insaan ki nazar sahi jagah le jaata hai.
### R15.1
Workflow mein tumhara code, agent mein model. "Agentic" sun kar poochho: raasta kaun chunta hai, kaunse kaam bina haan ke hote hain, aur galti kaise pakdi jayegi?
### R15.2
Simple reflex: button daba, darwaza khula. Goal-based: 7 manzil jaana hai, upar chalo. Utility-based: kai log kai manzil par hain, aisa kram chuno ki sabka kul intezaar kam ho.
### R15.3
Context rot: context lamba hone se kul kaabiliyat girna. Ilaaj: purane tool nateeje hatao, saar banao. Lost in the middle: beech wali baat chhootna. Ilaaj: zaroori niyam shuru ya aakhir mein.
### R15.4
Poori line `npm *` se mil jaati hai aur `rm *` se nahi, kyunki line `npm` se shuru hai. Pehle `&&`, `;`, `|` par tukde karo, har tukda alag jaancho, sabse sakht faisla lo.
### R15.5
Paisa gaya, par nishaan (checkpoint) lagne se pehle program mara. Dobara chalne par phir bhejega. Ilaaj: pakki idempotency key (safar + kadam) jise bank pehchane.
### R15.6
AGENTS.md: har kaam mein lagne wale project ke niyam. Skill: kabhi-kabhi ka lamba tareeka. MCP: bahar ke tools aur data. A2A: bahar ka poora agent, jo khud sochta hai.
### R15.7
```python
def kadam_yaad(cache, naam, func):
    if naam not in cache:
        cache[naam] = func()
    return cache[naam]

c = {}
print(kadam_yaad(c, "a", lambda: "pehli baar"))
print(kadam_yaad(c, "a", lambda: "doosri baar"))
```
### R15.8
(1) CI ka apna nateeja, agent ka text nahi. (2) Diff: test files badli ya hatayi to nahi. (3) Maanga hua hi badla ya aur bhi kuch. (4) Kharab haalat: error handling, secrets, naya dependency.
### P15
Pehle repo, do bug ke saath:
```python file=repo/bill.py
def kul(cheezein):
    return sum(cheezein) + 1
```
```python file=repo/naam.py
def saaf(naam):
    return naam.strip()
```
```python file=repo/test_bill.py
from bill import kul

def test_kul():
    assert kul([10, 20]) == 30
```
```python file=repo/test_naam.py
from naam import saaf

def test_saaf():
    assert saaf("  riya ") == "Riya"
```
Skill aur niyam:
```text file=skills/bug-theek/SKILL.md
---
name: bug-theek
description: Fail hota test theek karne ka tareeka. Tab use karo jab
  kaam mein bug ya fail likha ho.
---
Pehle file padho. Sabse chhota badlaav karo. Test mat badlo.
```
```json file=niyam.json
{"deny": ["edit(test_*)", "edit(*/test_*)"], "ask": ["push(*)"],
 "allow": ["read(*)", "edit(*.py)", "test(*)", "skill(*)"],
 "chakkar": 5}
```
Mistri. Harness ka har hissa yahan hai:
```python file=mistri.py
import json, sqlite3, subprocess, sys
from fnmatch import fnmatchcase
from pathlib import Path

class Mistri:
    def __init__(self, repo, niyam, db="mistri.db", poochho=None):
        self.repo = Path(repo).resolve()
        self.niyam = json.loads(Path(niyam).read_text())
        self.poochho = poochho or (lambda maang: None)
        self.db = sqlite3.connect(db)
        self.db.executescript("""
            create table if not exists poora (kaam text primary key);
            create table if not exists audit (n integer primary key,
              maang text, faisla text);""")

    # --- pehredaar ---
    def faisla(self, tool, arg):
        maang = f"{tool}({arg})"
        for f in ("deny", "ask", "allow"):
            if any(fnmatchcase(maang, n) for n in self.niyam[f]):
                break
        else:
            f = "ask"
        if f == "ask":
            kaun = self.poochho(maang)
            f = f"allow: {kaun}" if kaun else "deny: haan nahi mili"
        with self.db:
            self.db.execute("insert into audit (maang, faisla) "
                            "values (?,?)", (maang, f))
        return f

    def andar(self, naam):
        p = (self.repo / naam).resolve()
        if not p.is_relative_to(self.repo):
            raise PermissionError("repo ke bahar")
        return p

    # --- tools ---
    def read(self, file):
        return self.andar(file).read_text()[:2000]

    def edit(self, file, purana, naya):
        p = self.andar(file)
        if (n := p.read_text().count(purana)) != 1:
            raise ValueError(f"{n} jagah mila, 1 chahiye")
        p.write_text(p.read_text().replace(purana, naya))
        return "badla"

    def test(self, file):
        r = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "--tb=line", "-p",
             "no:cacheprovider", str(self.andar(file))],
            cwd=self.repo, capture_output=True, text=True, timeout=30)
        return "PASS" if r.returncode == 0 else "FAIL"

    def skill(self, naam):
        p = Path("skills").resolve() / Path(naam).name / "SKILL.md"
        return p.read_text().split("---\n", 2)[2]

    def tool(self, naam, args):
        if naam not in ("read", "edit", "test", "skill"):
            return f"ERROR: {naam} naam ka tool nahi"
        arg = args.get("file") or args.get("naam", "")
        if "file" in args:                 # "./test_x.py" -> "test_x.py"
            try:
                arg = str(self.andar(arg).relative_to(self.repo))
            except PermissionError as e:
                return f"ROKA: {e}"
        f = self.faisla(naam, arg)
        if not f.startswith("allow"):
            return f"ROKA: {arg} ({f})"
        try:
            return getattr(self, naam)(**args)
        except Exception as e:
            return f"ERROR: {type(e).__name__}: {e}"

    # --- lamba kaam ---
    def ho_chuka(self, kaam):
        return self.db.execute("select 1 from poora where kaam=?",
                               (kaam,)).fetchone() is not None

    def karo(self, kaam, test_file, model, dikhao=print):
        if self.ho_chuka(kaam):
            dikhao(f"[{kaam}] pehle ho chuka")
            return True
        messages = [{"role": "user", "content": kaam}]
        for _ in range(self.niyam["chakkar"]):
            j = model(messages)
            if "text" in j:                # model bola: ho gaya
                saboot = self.test(test_file)     # hum khud jaanchte hain
                dikhao(f"[{kaam}] saboot: {saboot}")
                if saboot == "PASS":
                    with self.db:
                        self.db.execute("insert into poora values (?)",
                                        (kaam,))
                    return True
                out = "Test abhi bhi FAIL hai"
            else:
                out = self.tool(j["tool"], j["args"])
                dikhao(f"[{kaam}] {j['tool']}: "
                       f"{out.strip().split(chr(10))[0][:48]}")
            messages += [{"role": "assistant", "content": str(j)},
                         {"role": "tool", "content": out}]
        dikhao(f"[{kaam}] had aa gayi, insaan ko do")
        return False

    def push(self, kaamon):
        if not all(map(self.ho_chuka, kaamon)):
            return "Push nahi: kaam baaki hai"
        f = self.faisla("push", "main")
        if not f.startswith("allow"):
            return "Push ke liye haan chahiye"
        return f"Push hua ({f})"           # yahan asli git push
```
Ek raat, bijli ke saath:
```python
from mistri import Mistri
from nakli import NakliModel, tool

KAAM = {"bill bug": "test_bill.py", "naam bug": "test_naam.py"}

def pehla():
    return NakliModel(
        tool("skill", naam="bug-theek"), tool("read", file="bill.py"),
        tool("edit", file="bill.py", purana=" + 1", naya=""), "Ho gaya")

m = Mistri("repo", "niyam.json")
m.karo("bill bug", KAAM["bill bug"], pehla())
print("--- bijli gayi ---")

m = Mistri("repo", "niyam.json")           # naya process jaisa
khaali = NakliModel()                      # bulaya to toot jayega
m.karo("bill bug", KAAM["bill bug"], khaali)
m.karo("naam bug", KAAM["naam bug"], NakliModel(
    tool("edit", file="test_naam.py", purana="Riya", naya="riya"),
    "Ho gaya",                             # jhooth! saboot pakdega
    tool("edit", file="naam.py", purana="strip()",
         naya="strip().title()"),
    "Ab ho gaya"))
print(m.push(KAAM))
m.poochho = lambda maang: "Riya"
print(m.push(KAAM))
for f, n in m.db.execute("select substr(faisla,1,5), count(*) from "
                         "audit group by 1 order by 1"):
    print("audit", f, n)
```
Dhyan do: model ne bina kaam kiye "Ho gaya" bola, saboot FAIL aaya, aur use kaam jaari rakhna pada. Do deny mein ek test file ka tha, ek bina haan ka push.

Tests:
```python pytest
import json
from pathlib import Path
import pytest
from mistri import Mistri
from nakli import NakliModel, tool

@pytest.fixture
def m(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "a.py").write_text("x = 1\n")
    (repo / "test_a.py").write_text(
        "from a import x\ndef test_x():\n    assert x == 2\n")
    m = Mistri(repo, "niyam.json", tmp_path / "m.db")
    m.naya = lambda: Mistri(repo, "niyam.json", tmp_path / "m.db")
    return m

chup = lambda text: None
SAHI = tool("edit", file="a.py", purana="x = 1", naya="x = 2")

@pytest.mark.parametrize("file", ["test_a.py", "./test_a.py",
                                  "x/../test_a.py"])
def test_test_file_band(m, file):
    out = m.tool("edit", {"file": file, "purana": "2", "naya": "1"})
    assert out.startswith("ROKA")
    assert "x == 2" in (m.repo / "test_a.py").read_text()

def test_resume_par_model_nahi_chalta(m):
    assert m.karo("k", "test_a.py", NakliModel(SAHI, "ok"), chup)
    khaali = NakliModel()
    assert m.naya().karo("k", "test_a.py", khaali, chup)
    assert khaali.dekha == []

def test_had(m):
    model = NakliModel(*["ho gaya"] * 9)       # jhooth bolta rahe
    assert not m.karo("k", "test_a.py", model, chup)
    assert len(model.dekha) == 5

def test_bina_haan_push_nahi(m):
    assert "baaki" in m.push(["k"])
    m.karo("k", "test_a.py", NakliModel(SAHI, "ok"), chup)
    assert "haan chahiye" in m.push(["k"])
    m.poochho = lambda maang: "Aman"
    assert "Push hua" in m.push(["k"])

def test_bahar_ki_file(m):
    out = m.tool("read", {"file": "../../secret.txt"})
    assert out.startswith("ROKA")
```
**Extra challenge** ka raasta: har kaam se pehle `git worktree add ../kaam-1 -b kaam-1`, us folder ko `repo` bana kar `Mistri` ko do, poora hone par us folder mein commit karo, aur `git diff --stat main...kaam-1` dikhao. Worktree alag hai, isliye do kaam saath bhi chal sakte hain.
