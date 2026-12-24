### Q21.1
(a) Workflow: raasta aur time tay hai. (b) Agent: pehle se nahi pata kaunsi file dekhni hogi. (c) Chatbot: sirf text chahiye.
### Q21.2
Example: "Mummy ke birthday ki taiyaari". Tools: calendar dekho, cake ki dukaan search karo, daam milao, order ka draft banao. Manzil: 500 rupaye ke andar cake order taiyaar.
### Q21.3
```python
from nakli import NakliModel, tool

MAUSAM = {"delhi": "barish", "jaipur": "dhoop"}

model = NakliModel(
    tool("mausam", sheher="delhi"),
    tool("mausam", sheher="jaipur"),
    lambda m: f"Delhi: {m[-2]}, Jaipur: {m[-1]}")
history = ["Delhi aur Jaipur ka mausam?"]
while True:
    j = model(history)
    if "text" in j:
        print(j["text"])
        break
    history.append(MAUSAM[j["args"]["sheher"]])
```
Loop ka code badla hi nahi! Sirf model ne do baar tool maanga. Yahi agent ki taakat hai.
### Q21.4
Woh galat raasta chun sakta hai: galat file hatana, zyada paise kharch karna, ya ghoomte rehna. Isliye had, ijaazat aur jaanch chahiye.
### Q22.1
```python
from datetime import date
from nakli import tool

TOOLS = {"guna": lambda a, b: a * b,
         "aaj": lambda: date(2026, 1, 26).isoformat()}
# asli mein: date.today().isoformat()

for maang in (tool("guna", a=6, b=7), tool("aaj")):
    print(TOOLS[maang["tool"]](**maang["args"]))
```
### Q22.2
```python
from nakli import tool

TOOLS = {"jodo": lambda a, b: a + b}

def chalao(maang):
    func = TOOLS.get(maang["tool"])
    if func is None:
        return f"{maang['tool']} nahi hai. Yeh hain: {list(TOOLS)}"
    return func(**maang["args"])

print(chalao(tool("uda_do")))
```
### Q22.3
Padhne wale: calendar dekho, web search. Badalne wale: email bhejo, file hatao.
### Q22.4
1. Aaj ka taaza data (mausam, order ki haalat). 2. Kuch asli mein karna (email bhejna, file banana). Bada hisaab bhi achha jawab hai.
### Q23.1
Dekho: `messages` mein user ki baat. Socho: `j = model(...)`. Karo: `TOOLS[...](...)`. Samjho: nateeja `messages.append(...)` se jodna aur agli baar model ka use padhna.
### Q23.2
```python
from nakli import NakliModel, tool

model = NakliModel(*[tool("dekho") for _ in range(100)])

def agent(model, max_chakkar=5):
    for i in range(max_chakkar):
        if "text" in model([]):
            return "ho gaya"
    return f"{max_chakkar} chakkar ke baad roka"

print(agent(model))
```
Had na hoti to paise jaate rehte.
### Q23.3
```python
import json
from nakli import NakliModel, tool

def agent(model, tools, sawaal):
    messages, dekha = [sawaal], set()
    for _ in range(6):
        j = model(messages)
        if "text" in j:
            return j["text"]
        nishaan = json.dumps(j, sort_keys=True)
        if nishaan in dekha:
            nateeja = "Yeh dekh chuke ho. Kuch aur karo."
        else:
            dekha.add(nishaan)
            nateeja = tools[j["tool"]](**j["args"])
        print(j["args"], "->", nateeja)
        messages.append(nateeja)

model = NakliModel(tool("dekho", jagah="mez"), tool("dekho", jagah="mez"),
                   "Theek hai, ruk gaya")
print(agent(model, {"dekho": lambda jagah: "khaali"}, "Chaabi?"))
```
Dhyan do: mausam ya "download kitna hua" jaise tools ko dobara chalana sahi ho sakta hai.
### Q23.4
Milaate waqt yeh 5 cheezein dekho: had, model ka call, text par rukna, tool chalana, **nateeja jodna**. Paanchon hain to loop sahi hai.
### Q23.5
```python
from nakli import NakliModel, tool

TOOLS = {"mausam": lambda s: {"delhi": 31, "puri": 29}[s]}

def agent(model, sawaal):
    messages = [sawaal]
    for _ in range(5):
        j = model(messages)
        if "text" in j:
            return j["text"]
        for maang in j.get("tools", [j]):        # ek ho ya kai
            messages.append(TOOLS[maang["tool"]](**maang["args"]))

model = NakliModel(
    {"tools": [tool("mausam", s="delhi"), tool("mausam", s="puri")]},
    lambda m: f"Delhi {m[-2]}, Puri {m[-1]}")
print(agent(model, "Dono ka mausam?"))
```
Do chakkar ki jagah ek chakkar mein kaam ho gaya.
### Q23.6
`if "text" in j:` ke andar, return se **pehle**. Jaise file bani ya nahi, test pass hue ya nahi. Fail ho to galti messages mein jodo aur loop chalne do. Chapter 24 yahi karta hai.
### Q24.1
Loop (max 8 chakkar), tools aur ijaazat (sirf read only SQL), context (sirf zaroori history), jaanch (test chala kar galti wapas).
### Q24.2
```python
def jaanch(code):
    duniya = {}
    exec(code, duniya)
    for andar, bahar in [(4, 8), (0, 0), (-3, -6)]:
        mila = duniya["dugna"](andar)
        if mila != bahar:
            return f"dugna({andar}) {bahar} chahiye, mila {mila}"
    return "pass"

print(jaanch("def dugna(n): return abs(n) * 2"))
print(jaanch("def dugna(n): return n * 2"))
```
### Q24.3
```python
import time

def harness(kadam, had_second):
    shuru = time.monotonic()
    n = 0
    while True:
        if time.monotonic() - shuru > had_second:
            return "Time khatam, insaan ko bulao"
        n += 1
        if kadam(n):
            return "Ho gaya"

print(harness(lambda n: time.sleep(0.05), 0.2))
print(harness(lambda n: n == 2, 0.2))
```
### Q24.4
Harness alag hai: alag tools, alag labels, alag jaanch, aur mez par alag jaankari. Dimaag same, saamaan alag.
### Q25.1
```python
from tools_kit import schema

def email_bhejo(kisko: str, vishay: str, text: str) -> str:
    """Ek email bhejta hai. Tab use karo jab user ne saaf bola ho.
    Sirf sochne ya draft ke liye use mat karo."""

s = schema(email_bhejo)
print(s["description"])
print(s["input_schema"]["required"])
```
### Q25.2
Kaam par nirbhar hai. Example: `do_it` -> `refund_karo`, `data` -> `bikri_ka_report`, `func2` -> `pin_check_karo`. Naam padh kar kaam samajh aaye.
### Q25.3
```python
from typing import Literal
from tools_kit import schema

def deewar(rang: Literal["laal", "neela"]) -> str:
    """Deewar rangta hai."""

print(schema(deewar)["input_schema"]["properties"])
```
`enum` ki wajah se model ke paas sirf do raaste hain.
### Q25.4
Label hi hazaaron tokens lenge, aur model galat tool chun sakta hai. Ilaaj: (1) kaam ke hisaab se 5-10 tools hi do. (2) Milte-julte tools ko ek mein jodo. (Pehle "tool dhoondne wala tool" dena bhi ek tareeka hai.)
### Q25.5
```python
from pydantic import TypeAdapter, ValidationError, validate_call

def jodo(a: int, b: int) -> int:
    return a + b

def sahi_hai(func, args):
    try:
        validate_call(func)(**args)
        return True, None
    except ValidationError as e:
        return False, f"{e.errors()[0]['loc'][0]}: {e.errors()[0]['msg']}"

print(sahi_hai(jodo, {"a": 1, "b": 2}))
print(sahi_hai(jodo, {"a": 1, "b": "do"}))
```
Dhyan do: sahi hone par `validate_call` function ko chala bhi deta hai. Isliye asal mein check aur chalana ek hi kadam mein rakho.
### Q26.1
"Failed" -> "Server ne jawab nahi diya. 1 minute baad try karo." "Invalid input" -> "tareekh `2026-01-26` jaisi likho, tumne `26 Jan` bheja." "None" -> "Is naam ka koi order nahi mila. Order number se dhoondo."
### Q26.2
```python
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError

pool = ThreadPoolExecutor()

def tool_chalao(func, args, had=0.2):
    try:
        return str(pool.submit(func, **args).result(timeout=had))
    except TimeoutError:
        return f"ERROR: {had} second mein jawab nahi aaya"

print(tool_chalao(lambda: "tez", {}))
print(tool_chalao(lambda: time.sleep(0.5), {}))
```
Dhyan do: thread peeche chalta rehta hai, hum bas intezaar chhod dete hain. Pakka band karna ho to alag process mein chalao.
### Q26.3
```python
from chota_agent import Agent
from nakli import NakliModel, tool

class SavdhanAgent(Agent):
    lagataar = 0

    def tool_chalao(self, naam, args):
        r = super().tool_chalao(naam, args)
        self.lagataar = self.lagataar + 1 if r.startswith("ERROR") else 0
        if self.lagataar == 3:
            raise RuntimeError("3 galtiyan lagataar, ruk gaya")
        return r

a = SavdhanAgent(NakliModel(*[tool("x") for _ in range(9)]), dikhao=False)
try:
    a("kuch karo")
except RuntimeError as e:
    print(e)
```
### Q26.4
```python
def chhota(text, had=200):
    if len(text) <= had:
        return text
    return text[:had] + f"\n[KATA: kul {len(text)} akshar the]"

r = chhota("a" * 100_000, had=10)
print(r)
```
### Q26.5
```python input=nahi
from chota_agent import Agent
from nakli import NakliModel, tool

def hatao(naam: str) -> str:
    """File hatata hai."""
    return f"{naam} hata di"

class PoochhoAgent(Agent):
    KHATRA = {"hatao"}

    def tool_chalao(self, naam, args):
        if naam in self.KHATRA:
            if input(f"{naam} {args} chalaun? ") != "haan":
                return "User ne mana kiya. Dobara mat maango."
        return super().tool_chalao(naam, args)

m = NakliModel(tool("hatao", naam="a.txt"), "Theek hai, nahi hataya.")
print(PoochhoAgent(m, [hatao])("a.txt hatao"))
```
### Q26.6
```python
PAISE, HO_GAYA = {"riya": 500}, {}

def nikalo(naam, rupaye, request_id):
    if request_id in HO_GAYA:
        return HO_GAYA[request_id]        # wahi purana jawab
    PAISE[naam] -= rupaye
    HO_GAYA[request_id] = f"bache {PAISE[naam]}"
    return HO_GAYA[request_id]

print(nikalo("riya", 100, "r1"))
print(nikalo("riya", 100, "r1"))
print(PAISE)
```
Aise tool ko **idempotent** kehte hain: do baar chalao, asar ek hi baar.
### Q27.1
```python
def search(q: str, kitne: int = 3) -> list:
    """Web par dhoondta hai. kitne: 1 se 10."""
    kitne = max(1, min(kitne, 10))
    sab = [f"{q} result {i}" for i in range(1, 21)]
    return sab[:kitne]

print(search("mela"))
print(len(search("mela", 999)))
```
Had tool mein lagayi, model ke bharose nahi.
### Q27.2
```python
MILE = set()

def search(q):
    results = ["/mela"]
    MILE.update(results)
    return results

def kholo(url):
    if url not in MILE:
        raise PermissionError("Pehle search karo, phir wahi link kholo")
    return "Mela 5 February se"

search("mela")
print(kholo("/mela"))
try:
    kholo("http://chor.example/data=raaz")
except PermissionError as e:
    print(e)
```
Isse model URL mein raaz chhupa kar bahar nahi bhej sakta.
### Q27.3
"0 results. Kam aur aam shabd se dhoondo, jaise 'pustak mela' ki jagah 'mela'." Sirf `[]` dene se model ko raasta nahi dikhta.
### Q27.4
Tool ke andar, environment variable se. Model ko di hui key history, logs aur kabhi jawab mein bhi aa sakti hai.
### Q28.1
```python
import subprocess, sys

try:
    subprocess.run([sys.executable, "-c", "while True: pass"], timeout=1)
except subprocess.TimeoutExpired as e:
    print("Roka gaya,", e.timeout, "second baad")
```
`subprocess.run` time khatam hone par process ko band bhi kar deta hai.
### Q28.2
```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("create table a(x); create table b(y);")

def tables() -> list:
    """Database ki saari tables ke naam."""
    q = "select name from sqlite_master where type = 'table'"
    return [r[0] for r in db.execute(q)]

print(tables())
```
### Q28.3
Kai tareeke hain use chakma dene ke: `WITH ... DELETE`, database ke khaas functions, ya bahut bhaari SELECT. `mode=ro` mein database khud likhne se mana karta hai. Asli server par iske liye **read only user** banao.
### Q28.4
```python
import ast, operator

OPS = {ast.Add: operator.add, ast.Sub: operator.sub,
       ast.Mult: operator.mul, ast.Div: operator.truediv}

def hisaab(text: str) -> float:
    """+ - * / ka hisaab. Example: '(2 + 3) * 4'"""
    def chalo(n):
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            return OPS[type(n.op)](chalo(n.left), chalo(n.right))
        raise ValueError("Sirf number aur + - * /")
    return chalo(ast.parse(text, mode="eval").body)

print(hisaab("(2 + 3) * 4"))
try:
    hisaab("__import__('os')")
except ValueError as e:
    print(e)
```
### Q28.5
1. Tool mein `fetchmany` ki had. 2. Query par time ki had. 3. Description mein likho ki `count` aur `group by` use karo. Jawab mein "aur rows hain" likhna bhi achha hai.
### Q29.1
```python
from pathlib import Path

KAMRA = Path("kamra").resolve()
KAMRA.mkdir(exist_ok=True)

def likho(naam: str, text: str, mitao: bool = False) -> str:
    """File likhta hai. File pehle se ho to mitao=True chahiye."""
    p = (KAMRA / naam).resolve()
    if not p.is_relative_to(KAMRA):
        raise PermissionError("Sirf kamra folder ke andar")
    if p.exists() and not mitao:
        raise FileExistsError(f"{naam} pehle se hai. User se poochho.")
    p.write_text(text)
    return f"{naam} likh di"

print(likho("a.txt", "ek"))
try:
    likho("a.txt", "do")
except FileExistsError as e:
    print(e)
```
### Q29.2
```python
from pathlib import Path

KAMRA = Path("kamra"); KAMRA.mkdir(exist_ok=True)
(KAMRA / "b.txt").touch(); (KAMRA / "a.txt").touch()

def files() -> list:
    """kamra folder ki files ke naam."""
    return sorted(p.name for p in KAMRA.iterdir() if p.is_file())

print(files())
```
### Q29.3
```python
import time

BHEJE = []

def bhejo(text, ab=None):
    ab = ab or time.time()
    BHEJE[:] = [t for t in BHEJE if ab - t < 3600]
    if len(BHEJE) >= 5:
        return "ERROR: ek ghante mein 5 hi. Baad mein bhejo."
    BHEJE.append(ab)
    return "bheja"

print([bhejo("hi", ab=1000 + i)[:5] for i in range(6)])
print(bhejo("hi", ab=1000 + 3601))
```
### Q29.4
Bina haan: khud ko reminder, team ke test channel par report. Haan chahiye: grahak ko email, bahut logon ko SMS.
### Q30.1
`calendar_dekho`: din ke kaam. `event_draft`: naya event kachcha. `reminder_lagao`: khud ke liye yaad. `email_dhoondo`: purani email. `email_draft`: jawab ka draft, bhejta nahi.
### Q30.2
```python
def socho(doori, taakat):
    if doori <= 1:
        return "pakdo" if taakat >= 5 else "bhaago"
    return "peecha" if doori <= 4 else "ghoomo"

print(socho(1, 9), socho(1, 2), socho(3, 2))
```
### Q30.3
1. Ginti hamesha SQL ya Python se karao, model se nahi. 2. Jawab ke saath query bhi dikhao aur kul jod se milao.
### Q30.4
Test chalane chahiye aur unka asli nateeja dekhna chahiye. Phir `git diff` dekh kar pakka karo ki sirf zaroori cheez badli.
### Q30.5
Example: **Paudhon ka mali**. Tools: nami sensor padho, mausam dekho, paani ka draft. Ruke: sab gamle dekh liye. Khatra: zyada paani, isliye din mein ek hi baar ki had.
### R4.1
Chatbot sirf bolta hai. Workflow tay raaste par kaam karta hai. Agent raasta khud chunta hai.
### R4.2
Dekho (perception), socho (reason and plan), karo (act), samjho (observe and reflect).
### R4.3
Model ko tool ka nateeja kabhi dikhega nahi, to woh wahi tool baar-baar maangega. Aur `while True` mein had nahi hai, isliye hamesha chalega.
### R4.4
`def grahak_dhoondo(phone: str)`: "10 digit phone number se grahak ka naam aur sheher deta hai. Order ki jaankari ke liye order_dhoondo use karo."
### R4.5
Chapter 26 se milao. Zaroori teen baatein: anjaan naam par list ke saath error, `try/except`, aur jawab hamesha text.
### R4.6
Terminal tool diya hi nahi (sabse pakki deewar). Diya ho to: sandbox, sirf allowed commands ki list, ek folder ki had, khatarnaak kaam par insaan ki haan, aur backup ya Git.
### R4.7
`payment_karo` aur `account_hatao`. `file_padho` ko folder ki had chahiye.
### P4
```python
import sqlite3
from pathlib import Path
from chota_agent import Agent
from nakli import NakliModel, tool

db = sqlite3.connect("ghar.db")
db.executescript("""create table saamaan (cheez text, kitna int);
insert into saamaan values ('doodh', 1), ('anda', 2);""")
db.close()
KAMRA = Path("ghar").resolve(); KAMRA.mkdir(exist_ok=True)
RECIPE = {"omelette": {"anda": 4, "pyaaz": 1}}
DRAFTS = []

def saamaan_dekho() -> list:
    """Ghar mein abhi kya kitna hai."""
    ro = sqlite3.connect("file:ghar.db?mode=ro", uri=True)
    try:
        return ro.execute("select cheez, kitna from saamaan").fetchall()
    finally:
        ro.close()

def chahiye(kaam: str) -> dict:
    """Recipe ka saamaan. Example: kaam='omelette'"""
    if kaam not in RECIPE:
        raise ValueError(f"{kaam} nahi pata. Yeh hai: {list(RECIPE)}")
    return RECIPE[kaam]

def ghatao(chahiye: dict, hai: dict) -> dict:
    """chahiye mein se hai ghata kar batata hai kya kharidna hai."""
    kam = {c: n - hai.get(c, 0) for c, n in chahiye.items()}
    return {c: n for c, n in kam.items() if n > 0}

def list_likho(naam: str, cheezein: dict) -> str:
    """Khareedne ki list ghar folder mein likhta hai."""
    p = (KAMRA / naam).resolve()
    if not p.is_relative_to(KAMRA):
        raise PermissionError("Sirf ghar folder ke andar")
    p.write_text("\n".join(f"{c}: {n}" for c, n in cheezein.items()))
    return f"{naam} likh di"

def draft(kisko: str, text: str) -> str:
    """Sandesh ka draft. Bhejta NAHI hai."""
    DRAFTS.append({"kisko": kisko, "text": text, "bheja": False})
    return f"Draft {len(DRAFTS)} taiyaar"

lao = {"anda": 2, "pyaaz": 1}
model = NakliModel(
    tool("saamaan_dekho"),
    tool("chahiye", kaam="omlet"),                # galat naam!
    tool("chahiye", kaam="omelette"),             # error padh kar sahi
    tool("ghatao", chahiye={"anda": 4, "pyaaz": 1},
         hai={"doodh": 1, "anda": 2}),
    tool("list_likho", naam="khareedna.txt", cheezein=lao),
    tool("draft", kisko="papa", text="2 ande, 1 pyaaz lana"),
    "2 ande aur 1 pyaaz lana hai. List aur papa ka draft taiyaar.")
agent = Agent(model, [saamaan_dekho, chahiye, ghatao, list_likho, draft])
print(agent("Omelette banana hai, kya lana padega?"))
print("Draft bheja?", DRAFTS[0]["bheja"])
print((KAMRA / "khareedna.txt").read_text())
```
Ghatane ka kaam model se nahi, `ghatao` tool se karaya. Ginti hamesha code kare.
