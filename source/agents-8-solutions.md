### Q42.1
`400`: meri request galat hai, theek karo. `401`: key galat hai, key badlo. `429`: dheere, ruk kar phir. `529` (Anthropic mein "overloaded"): server bhara hai, ruk kar phir.
### Q42.2
```python
class Bill:
    def __init__(self, had):
        self.had, self.kul = had, 0

    def jodo(self, usage):
        self.kul += usage["input"] + usage["output"]
        if self.kul > self.had:
            raise RuntimeError(f"Token had paar: {self.kul}/{self.had}")

b = Bill(1000)
b.jodo({"input": 500, "output": 100})
print(b.kul)
try:
    b.jodo({"input": 600, "output": 100})
except RuntimeError as e:
    print(e)
```
`llm` mein har jawab ke baad `b.jodo(r["usage"])` bulao. Asli APIs jawab ke saath usage deti hain.
### Q42.3
3 programs ko ek saath 429 mila. Teeno theek 1 second ruke, teeno ek saath phir gaye, phir 429! Jitter se koi 1.1, koi 1.4 second rukta hai, bheed bant jaati hai.
### Q42.4
```python
import time

class Dheere:
    def __init__(self, kitne, second):
        self.kitne, self.second, self.samay = kitne, second, []

    def ruko(self):
        ab = time.monotonic()
        self.samay = [t for t in self.samay if ab - t < self.second]
        if len(self.samay) >= self.kitne:
            time.sleep(self.second - (ab - self.samay[0]))
        self.samay.append(time.monotonic())

d, shuru = Dheere(2, 0.3), time.monotonic()
for i in range(4):
    d.ruko()
    tukda = int((time.monotonic() - shuru) / 0.3)
    print("call", i, "-> 0.3 second wala tukda", tukda)
```
### Q42.5
Jawab adhoora hai. Us mein aayi tool maang mat chalao, args bhi aadhe ho sakte hain. Output ki had badhao ya chhota jawab maango, aur 1-2 baar mein na bane to error do.
### Q43.1
OpenAI: `call_id`. Gemini: `call_id` mein step ka `id`. Anthropic: `tool_use_id` mein block ka `id`.
### Q43.2
```python norun
class ClaudeModel:
    def __init__(self, client, model):
        self.client, self.model = client, model

    def __call__(self, messages, tools=()):
        r = self.client.messages.create(
            model=self.model, max_tokens=16000,
            tools=list(tools), messages=self.badlo(messages))
        for b in r.content:
            if b.type == "tool_use" and r.stop_reason == "tool_use":
                return {"tool": b.name, "args": b.input, "id": b.id}
        return {"text": "".join(b.text for b in r.content
                                if b.type == "text")}
```
`badlo` hamare messages ko Claude ke dhaanche mein likhta hai. Poora kaam Project 8 mein hai.
### Q43.3
```python
import json

def args_padho(text):
    try:
        args = json.loads(text)
    except json.JSONDecodeError as e:
        return None, f"ERROR: args JSON nahi hai ({e.msg}). Dobara do."
    if not isinstance(args, dict):
        return None, "ERROR: args dictionary honi chahiye"
    return args, None

print(args_padho('{"sheher": "delhi"}'))
print(args_padho('{"sheher": '))
```
Error ko tool ke nateeje ki tarah wapas bhejo, wahi `call_id` ke saath.
### Q43.4
Yeh Assistants API hai jo 26 August 2026 ko band ho chuki. OpenAI ki migration guide kholo, `responses.create` par jao, thread ki jagah conversation ya `previous_response_id`, aur tests chala kar dekho.
### Q43.5
Beech mein ek apna dhaancha rakho. Agent sirf use jaane. Har company ke liye ek adapter jo dono taraf badle. Yahi Project 8 hai.
### Q44.1
`poochho` ke baad shart `END` par bhej degi. `text` "Kal chhutti chahiye" hi rahega, `BHEJ DIYA` nahi aayega.
### Q44.2
```python fw
from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import (
    GenericFakeChatModel)
from langchain_core.messages import AIMessage

class Nakli(GenericFakeChatModel):
    def bind_tools(self, tools, **kw):
        return self

def mausam(sheher: str) -> str:
    """Mausam."""
    return "barish"

def yaad(text: str) -> str:
    """Reminder lagata hai."""
    return f"yaad: {text}"

def maang(i, naam, **args):
    return AIMessage("", tool_calls=[{"name": naam, "id": i,
                                      "args": args}])

model = Nakli(messages=iter([maang("1", "mausam", sheher="delhi"),
                             maang("2", "yaad", text="chhata"),
                             AIMessage("Barish hai, chhata le jana")]))
r = create_agent(model, tools=[mausam, yaad]).invoke(
    {"messages": [("user", "Kal kya le jaun?")]})
print([m.content for m in r["messages"] if m.content])
```
### Q44.3
```python fw
from typing import TypedDict
from langgraph.graph import END, START, StateGraph

class S(TypedDict):
    text: str
    baar: int

def likho(s):
    return {"text": "a" * (10 - 3 * s["baar"]), "baar": s["baar"] + 1}

def jaancho(s):
    if len(s["text"]) <= 5 or s["baar"] >= 5:
        return END
    return "likho"

g = StateGraph(S)
g.add_node("likho", likho)
g.add_edge(START, "likho")
g.add_conditional_edges("likho", jaancho)
print(g.compile().invoke({"text": "", "baar": 0}))
```
`baar >= 5` wali had mat bhoolna.
### Q44.4
Framework: ruk kar aage badhna, kai log, traces jaisi cheezein chahiye. Khud: chhota agent, seekhna, ya poora control chahiye.
### Q45.1
(a) LlamaIndex ya Haystack. (b) LangGraph, kyunki woh ruk kar insaan ka intezaar kar sakta hai. (c) CrewAI.
### Q45.2
Dono documents prompt mein aa gaye. "Delivery free hai" ka is sawaal se rishta nahi, to bekaar tokens gaye. `top_k` naap kar chuno.
### Q45.3
1. Purane agent ke liye tests likho (sawaal aur sahi jawab). 2. Microsoft ki migration guide se ek-ek agent Agent Framework mein lao. 3. Dono ko same tests par milao, phir purana hatao.
### Q45.4
Pichhla release kab hua? Docs saaf hain? Mera model chalta hai? Licence theek hai? Traces aur tests aasaan hain? Aur: chhodna pada to kitna mushkil?
### Q45.5
```python fw
from llama_index.core import Document, VectorStoreIndex
from llama_index.core.embeddings import BaseEmbedding

class Chhoti(BaseEmbedding):
    def ginti(self, t):
        return [t.lower().count(s) + 0.01
                for s in ("refund", "free", "khula")]
    def _get_text_embedding(self, text):
        return self.ginti(text)
    def _get_query_embedding(self, query):
        return self.ginti(query)
    async def _aget_query_embedding(self, query):
        return self.ginti(query)

docs = [Document(text=t) for t in
        ("Refund 7 din mein", "Delivery free hai", "Dukaan 9 baje khula")]
index = VectorStoreIndex.from_documents(docs, embed_model=Chhoti())
mile = index.as_retriever(similarity_top_k=1).retrieve("free kya hai")
print(mile[0].text)
```
### R8.1
Seedhi API call, agent loop, jawab ko padhna (parsing), errors aur rate limit sambhalna.
### R8.2
`429`: ruko aur dobara bhejo. `401`: mat bhejo, key theek karo.
### R8.3
Model ek saath kai tools maang sakta hai. Id se use pata chalta hai ki kaunsa nateeja kis maang ka hai.
### R8.4
Assistants API 26 August 2026 ko band hui, uski jagah Responses aur Conversations. AutoGen November 2026 mein archive hua, uski jagah Microsoft Agent Framework.
### R8.5
Har kadam ke baad haalat save karta hai, taaki rukne, insaan se poochhne ya crash ke baad wahin se chal sake.
### R8.6
```python
def intezaar(n, retry_after=None):
    if retry_after is not None:
        return float(retry_after)
    return min(2 ** n, 30)

print([intezaar(n) for n in range(7)], intezaar(0, "12"))
```
### P8
```python
import json
from types import SimpleNamespace as Obj
from tools_kit import schema

def mausam(sheher: str) -> str:
    """Sheher ka mausam."""
    return "31 C"

# ---------- agent: kisi company ko nahi jaanta ----------
def agent(model, tools, sawaal, had=6):
    register = {t.__name__: t for t in tools}
    messages = [{"role": "user", "text": sawaal}]
    for _ in range(had):
        j = model.chalao(messages, [schema(t) for t in tools])
        messages.append({"role": "assistant", **j})
        if "text" in j:
            return j["text"]
        try:
            nateeja = str(register[j["tool"]](**j["args"]))
        except Exception as e:
            nateeja = f"ERROR: {type(e).__name__}: {e}"
        messages.append({"role": "tool", "id": j["id"], "text": nateeja})
    return "Had aa gayi"

# ---------- adapters ----------
class OpenAIAdapter:
    def __init__(self, client, model):
        self.client, self.model = client, model

    def chalao(self, messages, tools):
        items = []
        for m in messages:
            if m["role"] == "tool":
                items.append({"type": "function_call_output",
                              "call_id": m["id"], "output": m["text"]})
            elif "tool" in m:
                items.append({"type": "function_call", "name": m["tool"],
                              "call_id": m["id"],
                              "arguments": json.dumps(m["args"])})
            else:
                items.append({"role": m["role"], "content": m["text"]})
        r = self.client.responses.create(
            model=self.model, input=items, tools=[
                {"type": "function", "name": t["name"],
                 "description": t["description"],
                 "parameters": t["input_schema"]} for t in tools])
        for i in r.output:
            if i.type == "function_call":
                try:
                    args = json.loads(i.arguments)
                except json.JSONDecodeError:
                    args = {}      # tool error dega, model sudhrega
                return {"tool": i.name, "args": args, "id": i.call_id}
        return {"text": r.output_text}

class ClaudeAdapter:
    def __init__(self, client, model):
        self.client, self.model = client, model

    def chalao(self, messages, tools):
        out = []
        for m in messages:
            if m["role"] == "tool":
                out.append({"role": "user", "content": [
                    {"type": "tool_result", "tool_use_id": m["id"],
                     "content": m["text"]}]})
            elif "tool" in m:
                out.append({"role": "assistant", "content": m["kachcha"]})
            else:
                out.append({"role": m["role"], "content": m["text"]})
        r = self.client.messages.create(
            model=self.model, max_tokens=16000, messages=out,
            tools=tools, tool_choice={"type": "auto",
                                      "disable_parallel_tool_use": True})
        if r.stop_reason == "tool_use":
            b = next(b for b in r.content if b.type == "tool_use")
            return {"tool": b.name, "args": b.input, "id": b.id,
                    "kachcha": r.content}
        if r.stop_reason != "end_turn":
            raise RuntimeError(f"Beech mein ruka: {r.stop_reason}")
        return {"text": "".join(b.text for b in r.content
                                if b.type == "text")}

class Fallback:                            # extra challenge
    def __init__(self, *models):
        self.models = models

    def chalao(self, messages, tools):
        for m in self.models:
            try:
                return m.chalao(messages, tools)
            except Exception as e:
                print("  model fail:", e)
        raise RuntimeError("Sab model fail")

# ---------- nakli clients: asli jaisa object lautate hain ----------
JAWAB = "Delhi mein 31 C hai."

def nakli_openai(model, input, tools):
    if input[-1].get("type") == "function_call_output":
        assert input[-1]["call_id"] == "c1"
        return Obj(output=[], output_text=JAWAB)
    return Obj(output=[Obj(type="function_call", call_id="c1",
                           name="mausam",
                           arguments='{"sheher": "delhi"}')])

def nakli_claude(model, max_tokens, messages, tools, tool_choice):
    last = messages[-1]["content"]
    if isinstance(last, list):
        assert last[0]["tool_use_id"] == "u1"
        return Obj(stop_reason="end_turn",
                   content=[Obj(type="text", text=JAWAB)])
    return Obj(stop_reason="tool_use", content=[
        Obj(type="tool_use", name="mausam", input={"sheher": "delhi"},
            id="u1")])

o = OpenAIAdapter(Obj(responses=Obj(create=nakli_openai)), "x")
c = ClaudeAdapter(Obj(messages=Obj(create=nakli_claude)), "y")
for naam, m in [("openai-jaisa", o), ("claude-jaisa", c)]:
    print(f"{naam:<14} ->", agent(m, [mausam], "Delhi ka mausam?"))
print("Agent ka code dono baar same tha.")

def toota(**k):
    raise ConnectionError("net band")
f = Fallback(OpenAIAdapter(Obj(responses=Obj(create=toota)), "x"), c)
print(agent(f, [mausam], "Delhi ka mausam?"))
```
`kachcha` mein Claude ka poora content rakha, taaki use bina badle wapas bhej sakein. Beech baatcheet mein model badalna mushkil hai: ek company ke khaas blocks doosri nahi samajhti. Isliye fallback nayi baatcheet ki shuruaat mein sabse aasaan hai.
