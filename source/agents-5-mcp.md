# Part 5: MCP (Model Context Protocol)

## 31. MCP kyun chahiye

### Kahani
Pehle har phone ka charger alag tha. Ghar mein 5 phone, 5 charger. Phir **USB-C** aaya: ek taar, sab ke liye. AI apps aur tools ke beech bhi yahi dikkat thi. **MCP** AI ki duniya ka USB-C hai.

### Matlab kya hai
- **MCP** = ek khula niyam (open standard) ki AI app aur tools aapas mein kaise baat karein.
- **Host** = AI app jise tum use karte ho, jaise chat app ya code editor. Woh sab sambhalta hai.
- **Client** = host ke andar ka hissa jo **ek server** se judta hai. 3 server, 3 client.
- **Server** = program jo tools aur data deta hai.

Server teen cheezein de sakta hai:

| Cheez | Matlab | Kaun chunta hai |
|---|---|---|
| **Tools** | kaam karo | model |
| **Resources** | padhne ka data | app |
| **Prompts** | taiyaar prompt | user |

**Roadmap se alag:** Roadmap likhta hai ki MCP client model ki API se baat karta hai aur MCP server baatcheet ka data rakhta hai. Official docs ke hisaab se client **server se** judta hai. Model se baat **host** karta hai. Aur server tools aur data deta hai, yaaddasht rakhna uska zaroori kaam nahi hai.

### Code
MCP ke bina 3 apps aur 4 tools ke liye kitne taar?

```python
def bina_mcp(apps, tools):
    return apps * tools          # har app har tool ke liye alag code

def mcp_ke_saath(apps, tools):
    return apps + tools          # har app ek baar, har tool ek baar

for a, t in [(3, 4), (10, 50)]:
    print(f"{a} apps, {t} tools: bina MCP {bina_mcp(a, t)}, "
          f"MCP ke saath {mcp_ke_saath(a, t)}")
```

Andar se MCP **JSON-RPC** message bhejta hai. Tool chalane ki maang aisi dikhti hai:

```python
import json

maang = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
         "params": {"name": "jodo", "arguments": {"a": 2, "b": 3}}}
print(json.dumps(maang, indent=2))
```

### Line by line
- Guna ki jagah jod! 500 ki jagah 60 taar.
- `method` batata hai kya karna hai: `tools/list` (kya-kya hai?) ya `tools/call` (yeh chalao).
- `id` se pata chalta hai ki kaunsa jawab kis maang ka hai.
- Yeh JSON tum khud nahi likhoge. SDK likhega.

### Galti mat karna
Apni hi app ke andar ke 2 chhote functions ke liye MCP mat lagao. Seedha tool kaafi hai. MCP tab jab wahi tool **kai apps** use karein.

### Yaad rakho
Host = app. Client = taar. Server = tools ki dukaan.

### Practice
Q31.1 Code editor, uske andar ka connector, aur GitHub ke tools dene wala program: host, client, server kaun?
Q31.2 5 apps aur 20 tools: dono tareekon ki ginti karo.
Q31.3 Tool, resource ya prompt? (a) email bhejo, (b) company ke niyam ki file, (c) "code review karo" ka taiyaar template.
Q31.4 Kab MCP nahi lagaoge?

## 32. Pehla MCP server

### Kahani
Ab hum apni **dukaan** kholenge. Board par likhenge kya milta hai (tools), ek register padhne ke liye rakhenge (resource), aur ek taiyaar form (prompt).

### Matlab kya hai
- `MCPServer("naam")` = dukaan kholi.
- `@mcp.tool()` = function ko tool banao. Label docstring aur type hints se khud banta hai, jaise Chapter 25.
- `@mcp.resource("notes://...")` = padhne ka data, apne pate ke saath.
- `@mcp.prompt()` = taiyaar prompt.

### Code
```python file=dukaan.py
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("Dukaan")
STOCK = {"pen": 10, "copy": 40}

@mcp.tool()
def daam(cheez: str) -> int:
    """Ek cheez ka daam rupaye mein. Example: cheez='pen'"""
    if cheez not in STOCK:
        raise ToolError(f"{cheez} nahi hai. Yeh hain: {list(STOCK)}")
    return STOCK[cheez]

@mcp.resource("dukaan://samay")
def samay() -> str:
    """Dukaan ka time."""
    return "9 se 9, Ravivar band"

@mcp.prompt()
def bill(naam: str) -> str:
    """Bill banane ka prompt."""
    return f"{naam} ke liye saaf bill banao. Kul jod aakhir mein."

if __name__ == "__main__":
    mcp.run()
```

Ab ek client se dukaan dekhte hain:

```python
import asyncio
from mcp import Client
from dukaan import mcp

async def main():
    async with Client(mcp) as c:         # test ke liye seedha server do
        for t in (await c.list_tools()).tools:
            print("Tool:", t.name, "|", t.description)
        r = await c.call_tool("daam", {"cheez": "pen"})
        print("Jawab:", r.structured_content)
        r = await c.call_tool("daam", {"cheez": "ghoda"})
        print("Error?", r.is_error, "|", r.content[0].text)
        r = await c.read_resource("dukaan://samay")
        print("Resource:", r.contents[0].text)
        p = await c.get_prompt("bill", {"naam": "Riya"})
        print("Prompt:", p.messages[0].content.text)

asyncio.run(main())
```

### Line by line
- `Client(mcp)` mein server seedha diya. Test ke liye yeh sabse aasaan hai.
- `async with` aur `await`: Python book ka async chapter yaad karo.
- Galat cheez par program nahi toota. `is_error` `True` aaya aur sandesh mila. Model ise padh kar sudhar sakta hai.
- Yeh sandesh `ToolError` ki wajah se pahuncha. Doosre errors (jaise `ValueError`) ka text server chhupa leta hai, taaki andar ki baat bahar na jaye. Model ko sirf "Error executing tool" dikhta hai.
- `mcp.run()` tab chalega jab koi is file ko asli server ki tarah chalaye (Chapter 34).

### Galti mat karna
Server file mein `print` mat likho agar woh local (stdio) server hai. Wahi raasta baatcheet ka hai, aur tumhara `print` use bigaad sakta hai. `logging` use karo, woh alag raaste jaata hai.

### Yaad rakho
Type hints aur docstring likho, baaki MCPServer kar dega.

### Practice
Q32.1 `kul(cheezein: list[str])` tool jodo jo sab ka jod de.
Q32.2 Har cheez ke liye resource banao: `dukaan://cheez/{naam}`.
Q32.3 Docstring hata do aur `list_tools` dekho. Model ko kya dikkat hogi?
Q32.4 `daam` ke liye pytest likho jo client se test kare.

## 33. MCP client aur agent ko jodna

### Kahani
Agent ke paas apne haath the. Ab woh **bazaar** se haath kiraye par le sakta hai. Dukaan mein jao, board padho, jo chahiye maango.

### Matlab kya hai
Teen kadam:

1. `list_tools` se tools lo.
2. Unke labels **model** ko do.
3. Model jo maange, `call_tool` se server ko bhejo.

### Code
```python file=server.py
from mcp.server import MCPServer

mcp = MCPServer("Mausam")

@mcp.tool()
def mausam(sheher: str) -> str:
    """Sheher ka aaj ka mausam."""
    return {"delhi": "31 C, dhoop"}.get(sheher, "pata nahi")
```

```python
import asyncio
from mcp import Client
from nakli import NakliModel, tool
from server import mcp

async def agent(model, client, sawaal, max_chakkar=5):
    sab = (await client.list_tools()).tools
    schemas = [{"name": t.name, "description": t.description,
                "input_schema": t.input_schema} for t in sab]
    messages = [{"role": "user", "content": sawaal}]
    for _ in range(max_chakkar):
        j = model(messages, schemas)
        if "text" in j:
            return j["text"]
        r = await client.call_tool(j["tool"], j["args"])
        text = "\n".join(c.text for c in r.content if c.type == "text")
        print(f"[MCP {j['tool']}] {j['args']} -> {text}")
        messages.append({"role": "assistant", "content": str(j)})
        messages.append({"role": "tool", "content": text})

async def main():
    model = NakliModel(tool("mausam", sheher="delhi"),
                       lambda m: f"Delhi mein {m[-1]['content']}.")
    async with Client(mcp) as c:
        print(await agent(model, c, "Delhi ka mausam?"))

asyncio.run(main())
```

### Line by line
- Loop wahi Chapter 23 wala hai! Sirf tool chalane ki jagah `call_tool` aa gaya.
- `content` ek list hai kyunki server text ke saath photo jaisi cheezein bhi de sakta hai. Humne sirf text liya.
- Agent ko `mausam` ka code dikhta hi nahi. Sirf label.

### Galti mat karna
Har milne wala MCP server mat jodo. Server ke tool ka **label** bhi model padhta hai, aur bura server us label mein chaal chhupa sakta hai. Sirf bharose wale server jodo.

### Yaad rakho
List lo, model ko dikhao, maang server ko bhejo.

### Practice
Q33.1 Do servers se tools lekar ek hi agent ko do.
Q33.2 Dono servers mein `search` naam ka tool hai. Takkar kaise rokoge?
Q33.3 Agent ko sirf kuch chune hue tools dikhao (allow list).
Q33.4 Host, client, server upar ke code mein kaunsi lines hain?

## 34. Local aur Remote server

### Kahani
Kitchen **ghar** mein ho to sirf ghar wale kha sakte hain, par ingredients tumhare. **Restaurant** ho to sab aa sakte hain, par guard, bill aur safai chahiye. MCP server ke bhi yahi do ghar hain.

### Matlab kya hai

| | Local (stdio) | Remote (Streamable HTTP) |
|---|---|---|
| Kahan | tumhare computer par | cloud server par |
| Baat kaise | program ke input-output se | HTTP se |
| Kaun use kare | sirf tum | bahut log |
| Achha kisme | files, terminal | company ke tools |
| Zaroori | bharose ka code | login, HTTPS, limits |

### Code
Pehle server file:

```python file=server.py
import os
from mcp.server import MCPServer

mcp = MCPServer("Do-ghar")

@mcp.tool()
def kahan() -> str:
    """Batata hai server kis process mein hai."""
    return "alag process" if os.environ.get("ALAG") else "HTTP par"

if __name__ == "__main__":
    mcp.run()          # default: stdio (local)
```

Client dono tareekon se judta hai:

```python
import asyncio, sys
from mcp import Client, StdioServerParameters
from server import mcp
from server_helper import chalao

async def poochho(target):
    async with Client(target) as c:
        r = await c.call_tool("kahan", {})
        return r.content[0].text

local = StdioServerParameters(command=sys.executable,
                              args=["server.py"], env={"ALAG": "1"})
print("Local :", asyncio.run(poochho(local)))

url = chalao(mcp.streamable_http_app(), 8134)
print("Remote:", asyncio.run(poochho(f"{url}/mcp")))
```

Kisi host app mein local server jodne ke liye aksar aisi settings hoti hain (har app ke docs dekho):

```text
{
  "mcpServers": {
    "do-ghar": {
      "command": "python",
      "args": ["/poora/raasta/server.py"]
    }
  }
}
```

Remote server ko cloud par bhejne ke kadam:

1. App ko container (Docker) mein band karo.
2. Kisi cloud service par chalao (AWS book mein seekhenge).
3. HTTPS aur login (OAuth) lagao.
4. Har user ki had aur logs rakho.

### Line by line
- `StdioServerParameters` client se kehta hai: "yeh command chala kar usse baat karo".
- `streamable_http_app()` ek normal web app deta hai. Isliye `chalao` se chal gaya.
- Dono mein `poochho` ka code **same** hai. Yahi standard ka faayda hai.

### Galti mat karna
Remote server ko bina login ke internet par mat kholo. Koi bhi tumhare tools chala lega. Aur local server bhi tumhari files dekh sakta hai, isliye anjaan server install mat karo.

### Yaad rakho
Apne liye = stdio. Sab ke liye = HTTP + login.

### Practice
Q34.1 Local ya remote? (a) mere laptop ki photos dhoondo, (b) company ke 200 logon ke liye chhutti ka tool.
Q34.2 Remote server ke 4 suraksha niyam likho.
Q34.3 `server.py` mein ek aur tool jodo aur stdio se bulao.
Q34.4 Tool mein kaunsa user hai, yeh kahan se pata chalna chahiye: model ke args se ya login se?

## Revision Test 5

R5.1 Host, client, server ek-ek line mein.
R5.2 Tools, resources, prompts: kaun kise chunta hai?
R5.3 stdio server mein `print("debug")` likhne se kya ho sakta hai?
R5.4 Roadmap MCP client ke baare mein kya galat batata hai?
R5.5 Ek MCP server likho jisme `ulta(text)` tool ho, aur client se bulao.

## Project 5: Notes MCP Server

**Goal:** Ek MCP server jo tumhare notes sambhale, aur ek agent jo use chalaye. Yeh kisi bhi MCP wali app mein chal sakega.

**Kaise dikhega:**

```text
Tools: ['note_dhoondo', 'note_likho']
[note_likho] Note 1 likh liya
[note_likho] Note 2 likh liya
[note_dhoondo] 2: Kal science ka test hai
Kal science ka test hai.
Sab notes: 1: Doodh lana / 2: Kal science ka test hai
```

**Niyam:**

- Notes SQLite file mein rahein.
- Do tools: likho aur dhoondo. Ek resource: `notes://sab`.
- Khaali note par saaf error.
- Kam se kam 2 pytest.

**Steps:**

1. `notes_server.py` banao, pehle bina MCP ke functions.
2. Decorators lagao aur `Client` se test karo.
3. Chapter 33 ka agent jodo.

**Extra challenge:** Server ko stdio se alag process mein chalao.
