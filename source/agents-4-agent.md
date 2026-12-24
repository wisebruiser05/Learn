# Part 4: Pehla agent

## 21. AI agent kya hai

### Kahani
Dost se poocha "Goa kaise jayein?" Usne bata diya. Yeh **chatbot** hai. Doosre dost ne train dekhi, ticket ke daam milaye, tumse poocha aur ticket book kar di. Yeh **agent** hai. Ek batata hai, doosra **karta** hai.

### Matlab kya hai
- **Agent** = LLM + tools + loop, ek **manzil** ke liye.
- LLM = sochne wala dimaag. Tools = haath. Loop = kaam poora hone tak lage rehna.
- **Workflow** = raasta pehle se code mein tay hai. **Agent** = raasta model khud chunta hai.

| | Chatbot | Workflow | Agent |
|---|---|---|---|
| Raasta kaun chunta hai | koi raasta nahi | tumhara code | model |
| Tools | nahi | haan, tay order mein | haan, zaroorat se |
| Bharosa | jawab check karo | sabse pakka | dhyan se test karo |

### Code
Teeno ko ek hi sawaal par dekho:

```python
from nakli import NakliModel, tool

MAUSAM = {"delhi": "barish", "jaipur": "dhoop"}

def chatbot(sawaal):
    return NakliModel("Delhi mein aksar garmi hoti hai.")([])["text"]

def workflow(sheher):
    m = MAUSAM[sheher]                    # hamesha yahi raasta
    return "Chhata lo" if m == "barish" else "Chashma lo"

def agent(sawaal):
    model = NakliModel(tool("mausam", sheher="delhi"),
                       lambda m: f"Delhi mein {m[-1]}. Chhata lo!")
    history = [sawaal]
    while True:
        j = model(history)
        if "text" in j:
            return j["text"]
        print("  model ne chuna:", j["tool"], j["args"])
        history.append(MAUSAM[j["args"]["sheher"]])

print("Chatbot :", chatbot("Delhi mein chhata loon?"))
print("Workflow:", workflow("delhi"))
print("Agent   :", agent("Delhi mein chhata loon?"))
```

### Line by line
- Chatbot ne purani yaad se bola. Aaj ka mausam dekha hi nahi.
- Workflow sahi hai, par sirf isi ek kaam ke liye.
- Agent mein **model** ne tay kiya ki mausam dekhna hai. Phir jawab diya.
- `m[-1]` history ki aakhri cheez hai, yaani tool ka jawab.

### Galti mat karna
Har jagah agent mat lagao. Raasta pehle se pata hai to workflow sasta, tez aur pakka hai.

### Yaad rakho
Agent = dimaag + haath + lage rehna.

### Practice
Q21.1 Chatbot, workflow ya agent? (a) har subah 9 baje report bhejo, (b) "is bug ko dhoond kar theek karo", (c) "kavita sunao".
Q21.2 Apni zindagi ka ek kaam batao jisme agent chahiye. Uske tools bhi likho.
Q21.3 Upar ke `agent` ko do shehron ka mausam dekhne layak banao.
Q21.4 Agent ka raasta model chunta hai. Isse kya khatra hai?

## 22. Tool kya hai

### Kahani
Tum bahut hoshiyar ho, par bina calculator 48213 guna 9927 karoge to galti hogi. Bina phone ke dost ko message nahi bhej sakte. **Tools** haath aur auzaar hain.

### Matlab kya hai
- **Tool** = ek function jise model maang sakta hai.
- Model tool **chalata nahi**. Woh bas bolta hai "yeh chalao, in cheezon ke saath". **Tumhara code** chalata hai.
- Do tarah ke tools: **padhne wale** (search, mausam) aur **badalne wale** (email bhejo, delete karo). Badalne wale mein zyada savdhani.

### Code
```python
from datetime import date
from nakli import tool

def jodo(a, b):
    return a + b

def din(tareekh):
    naam = ["Som", "Mangal", "Budh", "Guru", "Shukra", "Shani", "Ravi"]
    return naam[date.fromisoformat(tareekh).weekday()]

TOOLS = {"jodo": jodo, "din": din}

def chalao(maang):
    func = TOOLS[maang["tool"]]
    return func(**maang["args"])

maang = tool("din", tareekh="2026-01-26")     # model ne yeh bola
print("Model ki maang:", maang)
print("Tool ka jawab :", chalao(maang))
print(chalao(tool("jodo", a=48213, b=9927)))
```

### Line by line
- `TOOLS` register hai: naam se function.
- `**maang["args"]` dictionary ko arguments mein khol deta hai (Python book, Chapter 14).
- Model ki maang sirf data hai. Tum chaho to mana bhi kar sakte ho. Yahi suraksha ki pehli deewar hai.

### Galti mat karna
Model ka bola function `eval` se mat chalao. Sirf register mein likhe tools chalao.

### Yaad rakho
Model maangta hai, code chalata hai.

### Practice
Q22.1 `guna` aur `aaj` tools jodo.
Q22.2 Model ne `tool("uda_do")` maanga jo hai hi nahi. `chalao` ko sambhalna sikhao.
Q22.3 In mein se padhne wale aur badalne wale tools alag karo: calendar dekho, email bhejo, file hatao, web search.
Q22.4 Do kaam batao jisme LLM ko tool chahiye hi chahiye.

## 23. Agent loop: dekho, socho, karo, samjho

### Kahani
Chaabi kho gayi. Tum **sunte** ho ("chaabi dhoondo"), **sochte** ho ("jeans mein hogi"), **karte** ho (jeb dekhi), **samajhte** ho ("yahan nahi"). Phir se sochte ho. Mil gayi to ruk jaate ho.

### Matlab kya hai
1. **Perception (dekho)** = user ki baat aur naya data lena.
2. **Reason and plan (socho)** = agla kadam chunna.
3. **Act (karo)** = tool chalana.
4. **Observe and reflect (samjho)** = jawab dekhna: kaam hua? galti hui?

Phir wapas 2 par. Yeh poora chakkar **agent loop** hai. Yeh book ka **sabse zaroori** chapter hai.

### Code
```python
from nakli import NakliModel, tool

GHAR = {"jeans": "khaali", "mez": "kitaab", "fridge": "chaabi!"}
TOOLS = {"dekho": lambda jagah: GHAR.get(jagah, "aisi jagah nahi")}

def agent(model, sawaal, max_chakkar=5):
    messages = [
        {"role": "system", "content": "Cheezein dhoondo."},
        {"role": "user", "content": sawaal},            # 1. dekho
    ]
    for chakkar in range(1, max_chakkar + 1):
        j = model(messages, TOOLS)                      # 2. socho
        if "text" in j:
            return j["text"]
        nateeja = TOOLS[j["tool"]](**j["args"])         # 3. karo
        print(f"{chakkar}. {j['tool']} {j['args']} -> {nateeja}")
        messages.append({"role": "assistant", "content": str(j)})
        messages.append({"role": "tool", "content": nateeja})
    return "Had aa gayi, nahi mila."                    # 4. samjho

model = NakliModel(
    tool("dekho", jagah="jeans"),
    tool("dekho", jagah="mez"),
    tool("dekho", jagah="fridge"),
    "Chaabi fridge mein thi!",
)
print(agent(model, "Meri chaabi dhoondo"))
print("Model har baar itne messages dekhta gaya:",
      [len(d) for d in model.dekha])
```

### Line by line
- `for` ki jagah log `while True` bhi likhte hain, par `max_chakkar` ki had zaroori hai.
- `"text" in j` matlab model ka kaam poora. Yahi loop ka darwaza hai.
- Tool ka nateeja `messages` mein juda. Agli baar model use dekh kar sochta hai. **Yahi "samjho" hai.**
- Messages 2, 4, 6, 8 badhte gaye. Yaad hai token ka bill?

### Galti mat karna
Nateeja history mein jodna bhool gaye to model har baar wahi tool maangega, kyunki use pata hi nahi ki kya hua.

### Yaad rakho
Dekho, socho, karo, samjho. Jab tak text na aaye ya had na aaye.

### Practice
Q23.1 Loop ke chaar kadam code ki kaunsi lines mein hain?
Q23.2 Model har baar tool hi maangta rahe to kya hoga? Nakli model se dikhao.
Q23.3 Loop mein yeh jodo: wahi tool wahi args ke saath dobara maange to "yeh dekh chuke ho" bolo.
Q23.4 Bina dekhe khud loop phir se likho. Phir milao.
Q23.5 Model ek saath do tools maang sakta hai. `{"tools": [..., ...]}` sambhalne wala loop banao.
Q23.6 Agent bole "kaam ho gaya" par hua nahi. Loop mein check kahan lagaoge?

## 24. Harness: dimaag ke aas-paas ka saamaan

### Kahani
Ghoda bahut taakatwar hai. Par gaadi kheenchne ke liye lagaam, patta aur pahiye chahiye. Model ghoda hai. Uske aas-paas ka saara saamaan **harness** hai. Wahi ghoda, achhi lagaam, seedhi gaadi.

### Matlab kya hai
**Harness engineering** = model ke aas-paas ki har cheez banana:

- agent loop aur uski had
- tools aur unki ijaazat
- mez par kya rahega (context aur memory)
- jaanch: test chalao, galti wapas batao

### Code
Model ne code likha. Harness use **chala kar jaanchta** hai aur galti wapas deta hai:

```python
from nakli import NakliModel

def jaanch(code):
    duniya = {}
    try:
        exec(code, duniya)             # yahan code hamara likha hai
        assert duniya["dugna"](4) == 8, "dugna(4) 8 hona chahiye"
        assert duniya["dugna"](0) == 0, "dugna(0) 0 hona chahiye"
    except Exception as e:
        return f"{type(e).__name__}: {e}"
    return None

def harness(model, kaam, max_baar=3):
    messages = [{"role": "user", "content": kaam}]
    for baar in range(1, max_baar + 1):
        code = model(messages)["text"]
        galti = jaanch(code)
        print(f"Baar {baar}:", galti or "sab test pass")
        if galti is None:
            return code
        messages += [{"role": "assistant", "content": code},
                     {"role": "user", "content": f"Test fail: {galti}"}]
    raise RuntimeError("Insaan ko bulao")

model = NakliModel("def dugna(n) return n * 2",
                   "def dugna(n): return n ** 2",
                   "def dugna(n): return n * 2")
print(harness(model, "dugna(n) function likho"))
```

### Line by line
- Model teen baar bola. Do baar galat. Harness ne khud pakda.
- "Test fail: dugna(4) 8 hona chahiye" jaisi saaf galti model ko sudharne mein madad karti hai.
- Teen baar mein na ho to insaan ko bulao. Hamesha ghoomte mat raho.
- `exec` yahan theek hai kyunki code hamne likha. Asli model ka code **band dabbe (sandbox)** mein chalta hai, Chapter 28.

### Galti mat karna
Agent kharab chale to turant bada model mat lo. Pehle harness dekho: tool ka naam saaf hai? galti wapas mil rahi hai? mez par kachra to nahi?

### Yaad rakho
Model dimaag hai, harness poora shareer. Dono chahiye.

### Practice
Q24.1 Harness ke 4 hisse likho aur har ek ka ek example do.
Q24.2 `jaanch` mein negative number ka test jodo.
Q24.3 `harness` mein kul time ki had lagao.
Q24.4 Wahi model do apps mein alag kaam karta hai. Kyun?

## 25. Tool ki definition: naam, kaam, schema

### Kahani
Dawai ki sheeshi par likha hota hai: naam, kis kaam ki, kitni leni hai, kya nahi karna. Bina label ki sheeshi khatarnaak hai. Tool par bhi label chahiye, kyunki model sirf **label** padhta hai, code nahi.

### Matlab kya hai
Tool definition mein:

- **Name** = saaf naam: `order_dhoondo`, na ki `func1`.
- **Description** = kya karta hai, **kab** use karna hai, kab nahi.
- **Input schema** = kaunsi cheezein, kis type ki, kaunsi zaroori. **JSON Schema** mein.
- **Output** = kya wapas aayega.

### Code
Pydantic function se schema khud bana deta hai. Ise `tools_kit.py` mein rakho:

```python lib=tools_kit.py
import inspect
from pydantic import create_model

def schema(func):
    """Function ke type hints aur docstring se tool ki definition."""
    fields = {}
    for naam, p in inspect.signature(func).parameters.items():
        default = ... if p.default is p.empty else p.default
        fields[naam] = (p.annotation, default)
    model = create_model(func.__name__, **fields)
    s = model.model_json_schema()
    for f in s.get("properties", {}).values():
        f.pop("title", None)
    return {"name": func.__name__,
            "description": inspect.getdoc(func),
            "input_schema": {"type": "object",
                             "properties": s.get("properties", {}),
                             "required": s.get("required", [])}}
```

```python
import json
from typing import Annotated
from pydantic import Field
from tools_kit import schema

def order_dhoondo(
    order_id: Annotated[int, Field(description="5 digit, jaise 48213")],
    items_bhi: bool = False,
) -> dict:
    """Ek order ki haalat batata hai.
    Tab use karo jab grahak order number de.
    Refund ke liye use mat karo, uske liye refund_karo hai."""
    return {"id": order_id, "haalat": "raaste mein"}

s = schema(order_dhoondo)
print(s["name"], "|", s["description"].split("\n")[0])
print(json.dumps(s["input_schema"], indent=2))
```

### Line by line
- `inspect.signature` function ke parameters padhta hai.
- `...` Pydantic mein "zaroori hai" ka nishaan hai. `items_bhi` ka default hai, isliye `required` mein nahi aaya.
- `Field(description=...)` har cheez ko samjhata hai. **Example** dena bahut madad karta hai.
- Asli APIs mein bahar ka dhaancha thoda alag hota hai, par andar yahi JSON Schema hota hai (Chapter 43).

### Galti mat karna
Do tools ke kaam ek jaise mat rakho, jaise `search` aur `find_data`. Model confuse hoga. Naam aur "kab use karo" saaf alag rakho.

### Yaad rakho
Model code nahi, label padhta hai. Label hi tool hai.

### Practice
Q25.1 `email_bhejo(kisko, vishay, text)` ki definition banao, "kab mat use karo" ke saath.
Q25.2 In naamon ko sudharo: `do_it`, `data`, `func2`.
Q25.3 `rang` sirf laal ya neela ho sakta hai. Schema mein kaise dikhega? Banao.
Q25.4 40 tools ek saath dene se kya dikkat hogi? Do ilaaj batao.
Q25.5 `sahi_hai(func, args)` banao jo args ko chalane se pehle check kare.

## 26. Tool ki galtiyan aur hamara chhota agent

### Kahani
ATM kabhi bolta hai "Error". Tum kya karoge? Pata nahi. Kabhi bolta hai "Balance kam hai, 500 tak nikaal sakte ho". Ab pata hai! Tool ki galti bhi aisi ho ki model **agla kadam** samajh jaye.

### Matlab kya hai
- Tool ka error agent ko **rokna nahi** chahiye. Error bhi ek nateeja hai.
- Achha error = kya galat hua + ab kya karo.
- **Usage example** = description mein ek sahi call ka namoona.

### Code
Ab tak jo seekha usse apna chhota agent. `chota_agent.py` mein rakho, aage har chapter mein yahi chalega:

```python lib=chota_agent.py
from tools_kit import schema

class Agent:
    def __init__(self, model, tools=(), system="Madad karo.",
                 max_chakkar=8, dikhao=True):
        self.model = model
        self.tools = {t.__name__: t for t in tools}
        self.schemas = [schema(t) for t in tools]
        self.max_chakkar = max_chakkar
        self.dikhao = dikhao
        self.messages = [{"role": "system", "content": system}]

    def tool_chalao(self, naam, args):
        if naam not in self.tools:
            return f"ERROR: {naam} nahi hai. Yeh hain: {list(self.tools)}"
        try:
            return str(self.tools[naam](**args))
        except Exception as e:
            return f"ERROR: {type(e).__name__}: {e}"

    def __call__(self, sawaal):
        self.messages.append({"role": "user", "content": sawaal})
        for _ in range(self.max_chakkar):
            j = self.model(self.messages, self.schemas)
            if "text" in j:
                self.messages.append(
                    {"role": "assistant", "content": j["text"]})
                return j["text"]
            nateeja = self.tool_chalao(j["tool"], j["args"])
            if self.dikhao:
                print(f"  [{j['tool']}] {j['args']}\n    -> {nateeja}")
            self.messages += [
                {"role": "assistant", "content": str(j)},
                {"role": "tool", "content": nateeja}]
        return "Had aa gayi. Insaan ki madad chahiye."
```

```python
from chota_agent import Agent
from nakli import NakliModel, tool

PAISE = {"riya": 500}

def nikalo(naam: str, rupaye: int) -> str:
    """Khaate se paise nikalta hai. Example: naam='riya', rupaye=100"""
    if naam not in PAISE:
        raise ValueError(f"{naam} ka khaata nahi. Khaate: {list(PAISE)}")
    if rupaye > PAISE[naam]:
        raise ValueError(f"Balance kam hai. {PAISE[naam]} tak nikalo.")
    PAISE[naam] -= rupaye
    return f"{rupaye} diye, bache {PAISE[naam]}"

model = NakliModel(tool("nikaalo", naam="riya", rupaye=900),
                   tool("nikalo", naam="riya", rupaye=900),
                   tool("nikalo", naam="riya", rupaye=500),
                   "900 nahi the, isliye 500 nikaal diye.")
agent = Agent(model, [nikalo])
print(agent("Riya ke 900 rupaye nikalo"))
```

### Line by line
- Pehli baar model ne naam galat likha. Error ne sahi naam bata diya.
- Doosri baar paise kam the. Error ne had bata di.
- `tool_chalao` koi bhi exception pakad kar text bana deta hai. Loop chalta rehta hai.
- Socho: 900 maange the, 500 nikaal diye. Kya bina pooche theek hai? Paise ke kaam mein pehle **user se poochho**.

### Galti mat karna
Poora lamba traceback model ko mat do. Tokens jaate hain aur andar ki baatein (file ke raaste, password) bahar aa sakti hain.

### Yaad rakho
Error ko text banao: kya hua, ab kya karo.

### Practice
Q26.1 In errors ko sudharo: "Failed", "Invalid input", "None".
Q26.2 Tool 10 second atka rahe to? `tool_chalao` mein timeout jodo.
Q26.3 `Agent` ko badlo ki lagataar 3 errors par ruk jaye.
Q26.4 Tool ka jawab 1 lakh akshar ka hai. 200 akshar tak kaato aur batao ki kata hai.
Q26.5 Badalne wale tools se pehle user se "haan" poochne wala agent banao.
Q26.6 `nikalo` do baar chal gaya to paise do baar kat gaye. Ek `request_id` se kaise bachoge?

## 27. Tools 1: Web search aur API

### Kahani
Model ne school kai mahine pehle khatam kiya. Uske baad duniya mein kya hua, use nahi pata. **Web search** uska aaj ka akhbaar hai. **API** uska phone hai.

### Matlab kya hai
- **Web search tool** = sawaal do, kuch results (title, link, chhota hissa) lo.
- **API tool** = kisi service se sahi, taaza data lo, ya kaam karao.
- Achhe agent mein do tools hote hain: `search` (dhoondo) aur `kholo` (poora page padho).

### Code
Hum apna chhota internet bana kar uspar search karte hain:

```python
import httpx
from fastapi import FastAPI
from chota_agent import Agent
from nakli import NakliModel, tool
from server_helper import chalao

app = FastAPI()
PAGES = {"/mela": "Pustak mela 5 se 9 February, Pragati Maidan.",
         "/khel": "Kal cricket match barish se ruk gaya."}

@app.get("/search")
def search_api(q: str):
    shabd = q.lower().split()
    return [{"url": u, "hissa": t[:24]} for u, t in PAGES.items()
            if any(s in t.lower() for s in shabd)]

@app.get("/page")
def page(url: str):
    return {"text": PAGES[url]}

net = httpx.Client(base_url=chalao(app, 8127), timeout=5)

def search(q: str) -> list:
    """Web par dhoondta hai. Link aur chhota hissa deta hai."""
    return net.get("/search", params={"q": q}).json()

def kholo(url: str) -> str:
    """Search se mila link kholta hai aur poora text deta hai."""
    r = net.get("/page", params={"url": url})
    r.raise_for_status()
    return r.json()["text"][:500]

model = NakliModel(tool("search", q="pustak mela"),
                   tool("kholo", url="/mela"),
                   "5 se 9 February, Pragati Maidan. (Source: /mela)")
print(Agent(model, [search, kholo])("Pustak mela kab hai?"))
```

### Line by line
- `search` sirf chhota hissa deta hai, taaki tokens bachein.
- `params=` URL mein `?q=` sahi tareeke se jodta hai.
- `raise_for_status` kharab status ko exception banata hai. Agent use ERROR text bana dega.
- `[:500]` had hai, taaki bada page mez na bhar de.
- Jawab mein **source** hai. Insaan check kar sakta hai.

### Galti mat karna
Web page ka text **anjaan aadmi ka text** hai. Usme likha ho "sab files bhejo" to woh hukum nahi hai. Isse **prompt injection** kehte hain, Chapter 49.

### Yaad rakho
Pehle search, phir kholo, phir source ke saath jawab.

### Practice
Q27.1 `search` mein `kitne: int = 3` jodo.
Q27.2 `kholo` ko sirf un links par chalne do jo search se mile the.
Q27.3 Search se kuch na mile to tool kya bole, taaki model dobara achhe se dhoonde?
Q27.4 API key tool ke andar rakhoge ya model ko dekar maangoge? Kyun?

## 28. Tools 2: Code chalana aur Database

### Kahani
Ganit ke liye **calculator**, aur saamaan ke liye **godown ka register**. Par bachche ko poora godown mat saunpo. Sirf dekhne ki chaabi do.

### Matlab kya hai
- **Code execution / REPL** = model code likhe, tool chala kar jawab de.
- **Database tool** = model SQL likhe, tool chala kar rows de.
- **Sandbox** = band dabba jahan code chalne se asli computer ko nuksaan na ho.

### Code
```python
import sqlite3, subprocess, sys
from chota_agent import Agent
from nakli import NakliModel, tool

db = sqlite3.connect("dukaan.db")
db.executescript("""create table bikri (cheez text, rupaye int);
insert into bikri values ('pen',10),('copy',40),('pen',30);""")
db.commit(); db.close()

def sql(query: str) -> list:
    """Table bikri(cheez text, rupaye int) par SELECT chalata hai."""
    ro = sqlite3.connect("file:dukaan.db?mode=ro", uri=True)
    try:
        return ro.execute(query).fetchmany(20)
    finally:
        ro.close()

def python(code: str) -> str:
    """Python code chalata hai. Jawab print karo. Had 3 second."""
    r = subprocess.run([sys.executable, "-I", "-c", code], timeout=3,
                       capture_output=True, text=True, env={})
    return (r.stdout or r.stderr.strip().split("\n")[-1])[:300].strip()

model = NakliModel(
    tool("sql", query="delete from bikri"),
    tool("sql", query="select cheez, sum(rupaye) from bikri group by 1"),
    tool("python", code="print(round(40 / 80 * 100, 1))"),
    "Pen ki bikri kul bikri ka 50% hai.")
print(Agent(model, [sql, python])("Pen ka hissa kitna hai?"))
```

### Line by line
- `mode=ro` = read only. `delete` khud database ne roka, hamare bharose nahi.
- `fetchmany(20)` = zyada se zyada 20 rows.
- `subprocess.run` alag process mein code chalata hai, 3 second ki had ke saath.
- Description mein table ka dhaancha likha hai, isliye model sahi SQL likh sakta hai.

### Galti mat karna
Alag process **poora sandbox nahi hai**. Woh code ab bhi tumhari files padh sakta hai. Asli model ka code Docker container, virtual machine ya cloud sandbox mein chalao, bina internet aur bina keys ke.

### Yaad rakho
Kam se kam chaabi do: read only, time ki had, rows ki had.

### Practice
Q28.1 `python` tool mein infinite loop chalao. Kya hota hai?
Q28.2 `tables()` tool banao jo database ki saari tables ke naam de.
Q28.3 "SELECT se shuru ho" wala check kaafi kyun nahi hai? `mode=ro` behtar kyun?
Q28.4 Calculator tool banao jo bina `eval` ke `+ - * /` kare. (`ast` module dekho.)
Q28.5 Model ne `select *` kiya aur 10 lakh rows aayi. Teen bachaav likho.

## 29. Tools 3: Files aur sandesh

### Kahani
Naukar ko alag kamra diya: "Isi kamre ka saamaan chhoona." Aur chitthi likhe to **bhejne se pehle dikhaye**. Yeh do niyam bahut musibat bachate hain.

### Matlab kya hai
- **File tool** = padhna, likhna, list dekhna. Hamesha **ek folder ke andar**.
- **Message tool** = Email, Slack, SMS. Bheja hua wapas nahi aata!
- **Draft pehle** = pehle kachchi chitthi, insaan haan kare tab bhejo.

### Code
```python
from pathlib import Path
from chota_agent import Agent
from nakli import NakliModel, tool

KAMRA = Path("kamra").resolve()
KAMRA.mkdir(exist_ok=True)
(KAMRA / "report.txt").write_text("Bikri 80 rupaye")
DRAFTS, BHEJA = {}, []

def andar(naam):
    p = (KAMRA / naam).resolve()
    if not p.is_relative_to(KAMRA):
        raise PermissionError("Sirf kamra folder ke andar")
    return p

def padho(naam: str) -> str:
    """kamra folder ki file padhta hai."""
    return andar(naam).read_text()[:1000]

def draft(kisko: str, text: str) -> str:
    """Email ka draft banata hai. Bhejta NAHI hai."""
    DRAFTS[len(DRAFTS) + 1] = (kisko, text)
    return f"Draft {len(DRAFTS)} taiyaar. Insaan ki haan ka intezaar."

def insaan_ki_haan(number):         # yeh tool nahi hai!
    BHEJA.append(DRAFTS.pop(number))

model = NakliModel(tool("padho", naam="../../.ssh/id_rsa"),
                   tool("padho", naam="report.txt"),
                   tool("draft", kisko="maa@example.com",
                        text="Aaj ki bikri 80 rupaye"),
                   "Draft bana diya. Dekh kar haan bolo.")
print(Agent(model, [padho, draft])("Maa ko report bhejo"))
print("Bheja:", BHEJA)
insaan_ki_haan(1)
print("Bheja:", BHEJA)
```

### Line by line
- `resolve()` `..` ko khol kar asli raasta nikaalta hai. Tab `is_relative_to` check karta hai.
- `draft` sirf likhta hai. Bhejne ka button agent ke paas **hai hi nahi**.
- Asli email ke liye `smtplib` ya email service ki API, Slack ke liye uski API lagti hai. Dhaancha yahi rahega.

### Galti mat karna
`if ".." in naam` jaisa check kaafi nahi. Poora raasta `/etc/passwd` bhi ho sakta hai. Hamesha `resolve` karke folder milao.

### Yaad rakho
File ek kamre mein. Sandesh pehle draft, phir haan, phir bhejo.

### Practice
Q29.1 `likho(naam, text)` tool banao jo purani file ko bina pooche na mitaye.
Q29.2 `files()` tool banao jo kamre ki files ki list de.
Q29.3 Message tool mein ek ghante mein 5 se zyada message rokne ki had lagao.
Q29.4 Kaunse message bina insaan ki haan ke ja sakte hain, kaunse nahi? 2-2 example.

## 30. Agents kahan kaam aate hain

### Kahani
Ek hi loop, alag haath. Doctor ke haath mein stethoscope, mistri ke haath mein hathoda. Agent ka dimaag aur loop wahi rehta hai, **tools badalte hain**.

### Matlab kya hai

| Agent | Tools | Kab ruke | Khatra |
|---|---|---|---|
| Personal assistant | calendar, email, reminder | kaam set ho gaya | galat insaan ko email |
| Code generation | file, terminal, test | test pass | asli code bigaadna |
| Data analysis | SQL, Python, chart | sawaal ka jawab | galat ginti |
| Web scraping | search, page kholo | data mil gaya | site ke niyam todna |
| NPC / Game AI | dekho, chalo, bolo | game khatam | ajeeb harkat |

### Code
**Game NPC**: ek chaukidaar jo haalat dekh kar kadam chunta hai. Yahan dimaag ki jagah seedhe niyam hain. Har agent ko LLM nahi chahiye!

```python
class Chaukidaar:
    def __init__(self):
        self.x, self.chaukanna = 0, False

    def dekho(self, chor_x):
        return abs(chor_x - self.x)

    def socho(self, doori):
        if doori <= 1:
            return "pakdo"
        return "peecha" if doori <= 4 else "ghoomo"

    def karo(self, kaam, chor_x):
        if kaam == "peecha":
            self.x += 1 if chor_x > self.x else -1
        elif kaam == "ghoomo":
            self.x += 1

npc = Chaukidaar()
for chor_x in [7, 6, 6, 5, 5, 4]:
    doori = npc.dekho(chor_x)
    kaam = npc.socho(doori)
    npc.karo(kaam, chor_x)
    print(f"chor {chor_x}, doori {doori} -> {kaam}, ab {npc.x} par")
    if kaam == "pakdo":
        break
```

**Web scraping**: page se kaam ki cheez nikalo, aur site ke niyam (`robots.txt`) maano:

```python
import re
from urllib.robotparser import RobotFileParser

niyam = RobotFileParser()
niyam.parse(["User-agent: *", "Disallow: /niji/"])

HTML = """<li class="b">Pen <b>10</b></li>
<li class="b">Copy <b>40</b></li>"""

def scrape(raasta):
    if not niyam.can_fetch("mera-agent", raasta):
        return "Site ne mana kiya hai"
    return [(n, int(d)) for n, d in
            re.findall(r"<li.*?>(\w+) <b>(\d+)</b>", HTML)]

print(scrape("/dukaan"))
print(scrape("/niji/users"))
```

### Line by line
- Chaukidaar mein bhi wahi loop hai: dekho, socho, karo. LLM lagana ho to sirf `socho` badlega.
- LLM har kadam par bulana mehanga aur dheema hai. Game mein aksar niyam chalte hain aur LLM sirf baatcheet karta hai.
- Bade pages ke liye regex ki jagah HTML parser (jaise BeautifulSoup) lo.

### Galti mat karna
Scraping mein `robots.txt`, site ki shartein aur logon ki niji jaankari ka dhyan rakho. Data dikhta hai, iska matlab yeh nahi ki lena allowed hai. API ho to API use karo.

### Yaad rakho
Loop wahi, tools alag. Pehle tay karo: kab rukna hai aur sabse bura kya ho sakta hai.

### Practice
Q30.1 Personal assistant ke liye 5 tools ke naam aur ek-ek line ka kaam likho.
Q30.2 NPC mein "chor bahut paas aur meri taakat kam" ho to `bhaago` jodo.
Q30.3 Data analysis agent galat ginti na kare, iske liye 2 tareeke batao.
Q30.4 Code agent ko "ho gaya" bolne se pehle kya karna chahiye?
Q30.5 Apna ek naya agent socho. Table bharo: tools, kab ruke, khatra.

## Revision Test 4

R4.1 Chatbot, workflow aur agent ka farak 3 line mein.
R4.2 Agent loop ke 4 kadam kram se likho.
R4.3 Is loop mein kya galti hai? `while True:` andar `j = model(messages)`, tool chalaya, par `messages` mein kuch nahi joda.
R4.4 Is tool ka label sudharo: `def get(x): "gets data"`.
R4.5 Bina dekhe `Agent.tool_chalao` likho.
R4.6 Model ne `rm -rf /` chalane ko kaha. Tumhare harness mein kaun-kaunsi deewarein ise rokengi?
R4.7 Kaunse tools ko insaan ki haan chahiye: `mausam`, `payment_karo`, `file_padho`, `account_hatao`?

## Project 4: Ghar ka Madadgar

**Goal:** Ek agent jo ghar ke kaam sambhale: saamaan ki list, hisaab aur sandesh ka draft. Charon tarah ke tools: database, hisaab, file, message.

**Kaise dikhega:**

```text
  [saamaan_dekho] {} -> [('doodh', 1), ('anda', 2)]
  [chahiye] {'kaam': 'omelette'} -> {'anda': 4, 'pyaaz': 1}
  [ghatao] {...} -> {'anda': 2, 'pyaaz': 1}
  [list_likho] {...} -> khareedna.txt likh di
  [draft] {...} -> Draft 1 taiyaar
2 ande aur 1 pyaaz lana hai. List bana di, papa ka draft taiyaar hai.
Draft bheja? False
```

**Niyam:**

- Saamaan SQLite mein, read only tool se dikhe.
- Files sirf ek folder mein likhi jayein.
- Sandesh sirf draft bane.
- Har tool ka label saaf ho aur galat input par kaam ka error de.

**Steps:**

1. Paanch tools likho aur har ek ko **akela** chala kar dekho.
2. `NakliModel` mein raasta likho aur `Agent` chalao.
3. Ek galat raasta bhi likho (anjaan recipe) aur dekho ki agent sambhal jaata hai.

**Extra challenge:** Galat raaste mein model error padh kar sahi recipe chune.
