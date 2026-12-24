### Q31.1
Code editor = host. Uske andar ka connector = client. GitHub ke tools wala program = server.
### Q31.2
Bina MCP: 5 * 20 = 100. MCP ke saath: 5 + 20 = 25.
### Q31.3
(a) Tool, kyunki kuch karta hai. (b) Resource, padhne ka data. (c) Prompt, taiyaar template.
### Q31.4
Jab tool sirf ek hi app ke andar use hona hai, chhota sa kaam hai, ya bahut tez jawab chahiye. Tab seedha function hi achha.
### Q32.1
```python
import asyncio
from mcp import Client
from mcp.server import MCPServer

mcp = MCPServer("Dukaan")
STOCK = {"pen": 10, "copy": 40}

@mcp.tool()
def kul(cheezein: list[str]) -> int:
    """Kai cheezon ka kul daam."""
    return sum(STOCK[c] for c in cheezein)

async def main():
    async with Client(mcp) as c:
        r = await c.call_tool("kul", {"cheezein": ["pen", "pen", "copy"]})
        print(r.structured_content)

asyncio.run(main())
```
### Q32.2
```python
import asyncio
from mcp import Client
from mcp.server import MCPServer

mcp = MCPServer("Dukaan")
STOCK = {"pen": 10, "copy": 40}

@mcp.resource("dukaan://cheez/{naam}")
def cheez(naam: str) -> str:
    """Ek cheez ki jaankari."""
    return f"{naam}: {STOCK[naam]} rupaye"

async def main():
    async with Client(mcp) as c:
        r = await c.read_resource("dukaan://cheez/copy")
        print(r.contents[0].text)

asyncio.run(main())
```
### Q32.3
Description khaali aayega. Model ko sirf naam dikhega, to woh andaza lagayega ki kab use karna hai aur args kaise dene hain. Galat tool chunne ka khatra badhega.
### Q32.4
```python pytest
import asyncio
from mcp import Client
from mcp.server import MCPServer

mcp = MCPServer("Dukaan")

@mcp.tool()
def daam(cheez: str) -> int:
    """Daam."""
    if cheez != "pen":
        raise ValueError("nahi hai")
    return 10

def bulao(args):
    async def kaam():
        async with Client(mcp) as c:
            return await c.call_tool("daam", args)
    return asyncio.run(kaam())

def test_sahi():
    assert bulao({"cheez": "pen"}).structured_content == {"result": 10}

def test_galat():
    assert bulao({"cheez": "ghoda"}).is_error
```
### Q33.1
```python
import asyncio
from mcp import Client
from mcp.server import MCPServer

a, b = MCPServer("A"), MCPServer("B")

@a.tool()
def jodo(x: int, y: int) -> int:
    """Jod."""
    return x + y

@b.tool()
def ulta(text: str) -> str:
    """Ulta text."""
    return text[::-1]

async def main():
    async with Client(a) as ca, Client(b) as cb:
        ghar = {}                        # tool ka naam -> kaunsa client
        for c in (ca, cb):
            for t in (await c.list_tools()).tools:
                ghar[t.name] = c
        print(list(ghar))
        for naam, args in [("jodo", {"x": 1, "y": 2}),
                           ("ulta", {"text": "namaste"})]:
            r = await ghar[naam].call_tool(naam, args)
            print(naam, r.content[0].text)

asyncio.run(main())
```
Do servers, do clients, ek agent.
### Q33.2
Naam ke aage server ka naam lagao: `github_search` aur `drive_search`. Model ko yahi naam dikhao, aur server ko bhejte waqt aage ka hissa hata do.
### Q33.3
```python
ALLOW = {"mausam"}
sab = ["mausam", "file_hatao"]            # server ne yeh diye

print([t for t in sab if t in ALLOW])

def chalao(naam):
    if naam not in ALLOW:                 # yahan bhi check!
        return "ERROR: ijaazat nahi"
    return "chalaya"

print(chalao("file_hatao"))
```
Sirf chhupana kaafi nahi, chalate waqt bhi check karo.
### Q33.4
Host: poora program, jisme `agent` aur `model` hain. Client: `Client(mcp)`. Server: `server.py` ka `mcp`.
### Q34.1
(a) Local, kyunki photos laptop par hain. (b) Remote, kyunki 200 log ek hi server use karenge aur update ek jagah hoga.
### Q34.2
1. Login (OAuth). 2. HTTPS. 3. Har user ki request ki had. 4. Har tool mein "kya is user ko ijaazat hai" check, aur logs.
### Q34.3
```python file=server3.py
from mcp.server import MCPServer

mcp = MCPServer("Teen")

@mcp.tool()
def ginti(text: str) -> int:
    """Shabd ginta hai."""
    return len(text.split())

if __name__ == "__main__":
    mcp.run()
```
```python
import asyncio, sys
from mcp import Client, StdioServerParameters

async def main():
    p = StdioServerParameters(command=sys.executable, args=["server3.py"])
    async with Client(p) as c:
        r = await c.call_tool("ginti", {"text": "ek do teen"})
        print(r.content[0].text)

asyncio.run(main())
```
### Q34.4
Login se, hamesha. Model ke args mein `user="riya"` koi bhi likhwa sakta hai. To-Do API (FastAPI book) mein bhi user ka id token se liya tha.
### R5.1
Host: AI app jo sab sambhalti hai. Client: host ke andar ek server se jude rehne wala hissa. Server: tools, resources aur prompts dene wala program.
### R5.2
Tools model chunta hai, resources app, prompts user.
### R5.3
stdio mein client aur server ki baatcheet usi output se hoti hai. Beech mein "debug" aane se message kharab ho sakta hai aur connection toot sakta hai.
### R5.4
Woh kehta hai client language model ki API se baat karta hai. Asal mein client MCP **server** se judta hai. Model se baat host karta hai.
### R5.5
```python
import asyncio
from mcp import Client
from mcp.server import MCPServer

mcp = MCPServer("Ulta")

@mcp.tool()
def ulta(text: str) -> str:
    """Text ko ulta karta hai."""
    return text[::-1]

async def main():
    async with Client(mcp) as c:
        r = await c.call_tool("ulta", {"text": "mor"})
        print(r.content[0].text)

asyncio.run(main())
```
### P5
Server:
```python file=notes_server.py
import os, sqlite3
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("Notes")

def db():
    c = sqlite3.connect(os.environ.get("NOTES_DB", "notes.db"))
    c.execute("create table if not exists note "
              "(id integer primary key, text text)")
    return c

@mcp.tool()
def note_likho(text: str) -> str:
    """Naya note likhta hai."""
    if not text.strip():
        raise ToolError("Khaali note nahi. Kuch text do.")
    with db() as c:
        n = c.execute("insert into note (text) values (?)", (text,))
        return f"Note {n.lastrowid} likh liya"

@mcp.tool()
def note_dhoondo(shabd: str) -> str:
    """Notes mein shabd dhoondta hai. Ek hi shabd do."""
    with db() as c:
        rows = c.execute("select id, text from note where text like ?",
                         (f"%{shabd}%",)).fetchall()
    return "\n".join(f"{i}: {t}" for i, t in rows) or "Kuch nahi mila"

@mcp.resource("notes://sab")
def sab() -> str:
    """Saare notes."""
    with db() as c:
        return " / ".join(f"{i}: {t}" for i, t in
                          c.execute("select id, text from note"))

if __name__ == "__main__":
    mcp.run()
```
Agent (server alag process mein, extra challenge ke saath):
```python
import asyncio, sys
from mcp import Client, StdioServerParameters
from nakli import NakliModel, tool

async def agent(model, c, sawaal):
    tools = (await c.list_tools()).tools
    print("Tools:", sorted(t.name for t in tools))
    messages = [{"role": "user", "content": sawaal}]
    for _ in range(8):
        j = model(messages, tools)
        if "text" in j:
            return j["text"]
        r = await c.call_tool(j["tool"], j["args"])
        text = r.content[0].text
        print(f"[{j['tool']}] {text}")
        messages.append({"role": "tool", "content": text})

async def main():
    model = NakliModel(
        tool("note_likho", text="Doodh lana"),
        tool("note_likho", text="Kal science ka test hai"),
        tool("note_dhoondo", shabd="test"),
        lambda m: m[-1]["content"].split(": ")[1] + ".")
    server = StdioServerParameters(command=sys.executable,
                                   args=["notes_server.py"])
    async with Client(server) as c:
        print(await agent(model, c, "Do note likho, test wala batao"))
        r = await c.read_resource("notes://sab")
        print("Sab notes:", r.contents[0].text)

asyncio.run(main())
```
Tests:
```python pytest
import asyncio
from mcp import Client
from notes_server import mcp

def bulao(naam, **args):
    async def kaam():
        async with Client(mcp) as c:
            return await c.call_tool(naam, args)
    return asyncio.run(kaam())

def test_likho_aur_dhoondo(tmp_path, monkeypatch):
    monkeypatch.setenv("NOTES_DB", str(tmp_path / "t.db"))
    bulao("note_likho", text="Neela aasmaan")
    r = bulao("note_dhoondo", shabd="Neela")
    assert "Neela aasmaan" in r.content[0].text

def test_khaali(tmp_path, monkeypatch):
    monkeypatch.setenv("NOTES_DB", str(tmp_path / "t.db"))
    r = bulao("note_likho", text="  ")
    assert r.is_error and "Khaali" in r.content[0].text
```
