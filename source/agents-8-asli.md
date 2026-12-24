# Part 8: Asli agent banana

## 42. Shuru se: seedha LLM API

### Kahani
Ab tak nakli rasoiya tha. Ab **asli** hotel ko phone karna hai. Phone busy ho sakta hai, order galat sun sakte hain, line kat sakti hai. Asli duniya ke liye taiyaar raho.

### Matlab kya hai
Khud se (framework ke bina) agent ke 4 kaam:

1. **Direct API call** = HTTP request, key header mein.
2. **Agent loop** = Part 4 wala.
3. **Parsing** = jawab ke tukde pehchanna: text hai ya tool ki maang.
4. **Errors aur rate limits** = `429` (dheere bhejo), `500+` (server thaka hai).

**Rate limit** = ek minute mein itni hi requests ya tokens.

### Code
Ek nakli LLM **server** banate hain jo asli jaisa bartaav kare: pehli baar `429` de:

```python
import random, time
import httpx
from fastapi import FastAPI, Header, HTTPException
from server_helper import chalao

app, calls = FastAPI(), []

@app.post("/v1/chat")
def chat(body: dict, x_api_key: str = Header()):
    if x_api_key != "test-key":
        raise HTTPException(401, "Key galat")
    calls.append(body)
    if len(calls) == 1:
        raise HTTPException(429, "Dheere", {"retry-after": "0.1"})
    if len(body["messages"]) == 1:
        return {"stop": "tool", "content": [
            {"type": "text", "text": "Dekhta hoon."},
            {"type": "tool", "id": "t1", "name": "daam",
             "args": {"cheez": "pen"}}]}
    return {"stop": "end", "content": [
        {"type": "text", "text": "Pen 10 rupaye ka hai."}]}

url = chalao(app, 8142)

def llm(messages, key="test-key", koshish=4):
    for n in range(koshish):
        r = httpx.post(f"{url}/v1/chat", json={"messages": messages},
                       headers={"X-Api-Key": key}, timeout=30)
        if r.status_code == 200:
            return r.json()
        if r.status_code not in (429, 500, 502, 503, 529):
            raise RuntimeError(f"{r.status_code}: {r.text}")
        ruko = float(r.headers.get("retry-after", 2 ** n))
        print(f"  {r.status_code} mila, {ruko} second ruka")
        time.sleep(ruko + random.random() * 0.05)
    raise RuntimeError("Server bahut busy hai")

TOOLS = {"daam": lambda cheez: {"pen": 10}[cheez]}

def agent(sawaal):
    messages = [{"role": "user", "content": sawaal}]
    for _ in range(5):
        r = llm(messages)
        messages.append({"role": "assistant", "content": r["content"]})
        maang = [c for c in r["content"] if c["type"] == "tool"]
        if r["stop"] != "tool":
            return "".join(c["text"] for c in r["content"]
                           if c["type"] == "text")
        messages.append({"role": "user", "content": [
            {"type": "tool_result", "id": m["id"],
             "content": str(TOOLS[m["name"]](**m["args"]))}
            for m in maang]})

print(agent("Pen kitne ka hai?"))
try:
    llm([], key="chor")
except RuntimeError as e:
    print(e)
```

### Line by line
- Jawab ek **list** hai: text aur tool dono saath aa sakte hain.
- Har tool maang ka `id` hai. Nateeje mein wahi `id` wapas dena zaroori hai.
- `retry-after` header batata hai kitna rukna hai. Na ho to 1, 2, 4 second.
- Thoda `random` joda, taaki 100 programs ek hi pal mein dobara na bhejein. Ise **jitter** kehte hain.
- `401` par dobara try nahi kiya, seedha error.

### Galti mat karna
Asli company ki SDK (`openai`, `anthropic`, `google-genai`) yeh retry khud karti hai. Uske upar apna retry loop mat lagao, nahi to 2 guna 4 = 8 baar try hoga.

### Yaad rakho
Bhejo, status dekho, tukde pehchano, id wapas do.

### Practice
Q42.1 Yeh codes kya bolte hain aur kya karoge: 400, 401, 429, 529?
Q42.2 `llm` mein kul tokens gino aur ek had ke baad ruk jao.
Q42.3 Jitter kyun chahiye? 3 programs ki kahani se batao.
Q42.4 Client side rate limit banao: ek second mein zyada se zyada 2 calls.
Q42.5 `stop` agar `length` ho (jawab kat gaya) to `agent` kya kare?

## 43. Function calling: OpenAI, Gemini, Anthropic

### Kahani
Teen hotel. Khaana wahi, par order form alag. Ek mein "dish", ek mein "item" likhna hai. Andar ki baat ek hai: **naam, args, id, nateeja**.

### Matlab kya hai
- **Native function calling** = model khud pakke dhaanche mein tool maangta hai. Regex nahi chahiye.

| | OpenAI (Responses) | Gemini (Interactions) | Anthropic (Messages) |
|---|---|---|---|
| Schema ka naam | `parameters` | `parameters` | `input_schema` |
| Maang | `function_call` | `function_call` step | `tool_use` block |
| Args | JSON **text** | dictionary | dictionary |
| Pehchaan | `call_id` | `id` | `id` |
| Nateeja | `function_call_output` | `function_result` | `tool_result` |

Yeh December 2026 ke docs se hai. APIs badalti hain, isliye likhne se pehle docs dekho.

### Code
Hamara schema teeno ke form mein badalta hai:

```python
import json
from tools_kit import schema

def mausam(sheher: str) -> str:
    """Sheher ka mausam."""

s = schema(mausam)
openai_form = {"type": "function", "name": s["name"],
               "description": s["description"],
               "parameters": s["input_schema"]}
gemini_form = dict(openai_form)
anthropic_form = s
for naam, f in [("OpenAI", openai_form), ("Gemini", gemini_form),
                ("Anthropic", anthropic_form)]:
    print(f"{naam:<10}", list(f))
```

Neeche ke teen code **sirf dikhane ke liye** hain. Chalane ke liye API key aur paise chahiye.

**OpenAI:**

```python norun
import json
from openai import OpenAI

client = OpenAI()                      # OPENAI_API_KEY se key
MODEL = "gpt-6.3-astra"                # docs se naya naam dekho
items = [{"role": "user", "content": "Delhi ka mausam?"}]

for _ in range(8):
    r = client.responses.create(model=MODEL, input=items,
                                tools=[openai_form])
    items += r.output
    maang = [i for i in r.output if i.type == "function_call"]
    if not maang:
        print(r.output_text)
        break
    for m in maang:
        nateeja = mausam(**json.loads(m.arguments))
        items.append({"type": "function_call_output",
                      "call_id": m.call_id, "output": nateeja})
```

**Gemini:**

```python norun
from google import genai

client = genai.Client()                # GEMINI_API_KEY se key
MODEL = "gemini-helium"                # docs se naya naam dekho
r = client.interactions.create(model=MODEL, input="Delhi ka mausam?",
                               tools=[gemini_form])
for _ in range(8):
    maang = [s for s in r.steps if s.type == "function_call"]
    if not maang:
        print(r.output_text)
        break
    r = client.interactions.create(
        model=MODEL, tools=[gemini_form],
        previous_interaction_id=r.id,
        input=[{"type": "function_result", "name": m.name,
                "call_id": m.id,
                "result": [{"type": "text",
                            "text": mausam(**m.arguments)}]}
               for m in maang])
```

**Anthropic (Claude):**

```python norun
import anthropic

client = anthropic.Anthropic()         # ANTHROPIC_API_KEY se key
MODEL = "claude-opus-5-6"              # docs se naya naam dekho
messages = [{"role": "user", "content": "Delhi ka mausam?"}]

for _ in range(8):
    r = client.messages.create(model=MODEL, max_tokens=16000,
                               tools=[anthropic_form],
                               messages=messages)
    messages.append({"role": "assistant", "content": r.content})
    if r.stop_reason == "end_turn":
        print("".join(b.text for b in r.content if b.type == "text"))
        break
    if r.stop_reason != "tool_use":
        raise RuntimeError(f"Beech mein ruka: {r.stop_reason}")
    messages.append({"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": b.id,
         "content": mausam(**b.input)}
        for b in r.content if b.type == "tool_use"]})
```

**Roadmap se alag: OpenAI Assistants API band ho chuki hai.** Roadmap ise sikhata hai, par OpenAI ne ise **26 August 2026** ko band kar diya. Uski jagah **Responses API** aur **Conversations API** hain. Purane tutorials mein `client.beta.assistants` dikhe to samajh jao ki purana hai.

Assistants ka idea phir bhi samajh lo: assistant (kaun), thread (baatcheet), run (ek baar chalana). Company thread sambhalti thi, tumhe history nahi bhejni padti thi. Naye APIs mein yeh suvidha `previous_response_id` aur conversations se milti hai.

### Line by line
- Teeno mein wahi loop hai jo Chapter 23 mein tha.
- OpenAI mein `arguments` **text** hai, isliye `json.loads`. Baaki do mein dictionary milti hai.
- Claude mein rukne ka kaaran `stop_reason` hai. Anjaan kaaran par tool mat chalao.
- Model ek saath kai tools maang sakta hai, isliye har jagah list par loop hai.

### Galti mat karna
Key ko code mein mat likho. SDK use environment variable se khud leti hai. Aur Temperature jaise button har model mein nahi chalte, kuch naye models unhe dekh kar `400` error dete hain.

### Yaad rakho
Naam alag, baat ek: schema do, maang lo, id ke saath nateeja do.

### Practice
Q43.1 Har company mein nateeje ke saath kaunsi pehchaan wapas jaati hai?
Q43.2 `NakliModel` jaisa dikhne wala `ClaudeModel` lapeta (adapter) kaise likhoge? Dhaancha likho.
Q43.3 OpenAI ke `arguments` kharab JSON hon to kya karoge? Function likho.
Q43.4 Purane code mein `client.beta.assistants.create` mila. Kya karoge?
Q43.5 Ek hi app teeno models se chale, iske liye code ko kaise baantoge?

## 44. Frameworks 1: LangChain aur LangGraph

### Kahani
Ghar banane ke liye eent khud bana sakte ho, ya **taiyaar eent** kharid sakte ho. Framework taiyaar eent hai. Par jisne khud ek baar banayi hai, woh behtar jaanta hai ki kaunsi eent achhi hai. Tumne khud bana liya hai!

### Matlab kya hai
- **LangChain** = alag models, tools aur data ko ek hi tareeke se jodna.
- **LangGraph** = agent ko **graph** ki tarah banana: dabbe (nodes) aur teer (edges), aur beech mein **state**.
- LangGraph ki khaas baat: ruk kar insaan se poochhna, aur wahin se aage badhna.

```sh norun
pip install langchain langgraph
```

### Code
LangChain ka agent. Model nakli hai, LangChain asli:

```python fw
from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import (
    GenericFakeChatModel)
from langchain_core.messages import AIMessage

class Nakli(GenericFakeChatModel):
    def bind_tools(self, tools, **kw):
        return self

def mausam(sheher: str) -> str:
    """Sheher ka mausam."""
    return "31 C"

model = Nakli(messages=iter([
    AIMessage("", tool_calls=[{"name": "mausam", "id": "1",
                               "args": {"sheher": "delhi"}}]),
    AIMessage("Delhi mein 31 C hai.")]))

agent = create_agent(model, tools=[mausam],
                     system_prompt="Madad karo")
r = agent.invoke({"messages": [("user", "Delhi ka mausam?")]})
for m in r["messages"]:
    print(f"{type(m).__name__:<13}", m.content or m.tool_calls[0]["name"])
```

LangGraph: draft banao, **insaan se poochho**, phir bhejo:

```python fw
from typing import TypedDict
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

class State(TypedDict):
    text: str
    haan: str

def likho(s):
    return {"text": "Kal chhutti chahiye"}

def poochho(s):
    return {"haan": interrupt(f"Bhejun? {s['text']!r}")}

def bhejo(s):
    return {"text": "BHEJ DIYA: " + s["text"]}

g = StateGraph(State)
for f in (likho, poochho, bhejo):
    g.add_node(f.__name__, f)
g.add_edge(START, "likho")
g.add_edge("likho", "poochho")
g.add_conditional_edges(
    "poochho", lambda s: "bhejo" if s["haan"] == "haan" else END)
g.add_edge("bhejo", END)

app = g.compile(checkpointer=InMemorySaver())
thread = {"configurable": {"thread_id": "riya-1"}}
r = app.invoke({"text": "", "haan": ""}, thread)
print("Ruka hua hai:", r["__interrupt__"][0].value)
print(app.invoke(Command(resume="haan"), thread)["text"])
```

### Line by line
- `create_agent` ke andar wahi loop hai jo tumne likha tha. Output mein charon kadam dikh rahe hain.
- Asli model ke liye `model="company:model-naam"` jaisa text de sakte ho.
- Har node state ka badla hua hissa lautata hai.
- `interrupt` ne graph rok diya. `checkpointer` ne haalat save ki. `Command(resume=...)` se wahin se chala.
- `thread_id` = kaunsi baatcheet.

### Galti mat karna
`InMemorySaver` sirf seekhne ke liye hai. Server band to sab gaya. Asli app mein database wala checkpointer lagao. Aur `interrupt` wala node jaagne par **shuru se** chalta hai, isliye usse pehle koi email mat bhejo.

### Yaad rakho
LangChain = taiyaar tukde. LangGraph = naksha, state, aur rukna.

### Practice
Q44.1 `Command(resume="nahi")` do. Kya hoga?
Q44.2 LangChain agent mein doosra tool jodo aur nakli model se dono chalwao.
Q44.3 LangGraph mein loop banao: `likho` -> `jaancho` -> galat ho to wapas `likho`.
Q44.4 Kab framework loge aur kab khud likhoge?

## 45. Frameworks 2: LlamaIndex, Haystack, CrewAI, Agno aur baaki

### Kahani
Auzaar ki dukaan mein har hathoda alag kaam ka. Sab kharidna zaroori nahi. Bas pata ho ki **kaunsa kis kaam ka** hai.

### Matlab kya hai

| Framework | Khaas kaam |
|---|---|
| **LlamaIndex** | apne documents ko model se jodna (RAG) |
| **Haystack** | search aur RAG ki pipeline, dabbe jod kar |
| **CrewAI** | role wale agents ki team |
| **Agno** | chhote code mein agent, memory aur tools ke saath |
| **Microsoft Agent Framework** | AutoGen ka naya roop |
| **smolagents** | Hugging Face ka chhota agent tool |

**Roadmap se alag:**

- **AutoGen** ab band hai. Microsoft ne iska GitHub project **20 November 2026** ko archive kar diya. Naya kaam **Microsoft Agent Framework** mein karo.
- **Smol Depot** naam ka agent framework humein official roop se nahi mila. Roadmap ka link **smol.ai** par jaata hai, jo model fine-tuning ki alag cheez hai. Chhota framework chahiye to Hugging Face ka **smolagents** dekho.

### Code
**LlamaIndex**: document dhoondna. Embedding yahan chhoti haath se bani hai, taaki bina key chale:

```python fw
from llama_index.core import Document, VectorStoreIndex
from llama_index.core.embeddings import BaseEmbedding

SHABD = ["refund", "din", "delivery", "free", "khula"]

class Chhoti(BaseEmbedding):
    def ginti(self, t):
        return [t.lower().count(s) + 0.01 for s in SHABD]
    def _get_text_embedding(self, text):
        return self.ginti(text)
    def _get_query_embedding(self, query):
        return self.ginti(query)
    async def _aget_query_embedding(self, query):
        return self.ginti(query)

docs = [Document(text="Refund 7 din mein milta hai."),
        Document(text="Delivery free hai.")]
index = VectorStoreIndex.from_documents(docs, embed_model=Chhoti())
for n in index.as_retriever(similarity_top_k=1).retrieve("refund kab?"):
    print(round(n.score, 2), n.text)
```

**Haystack**: dabbe jodo, pipeline chalao:

```python fw
from haystack import Document, Pipeline
from haystack.components.builders import PromptBuilder
from haystack.components.retrievers.in_memory import (
    InMemoryBM25Retriever)
from haystack.document_stores.in_memory import InMemoryDocumentStore

store = InMemoryDocumentStore()
store.write_documents([Document(content="Refund 7 din mein milta hai"),
                       Document(content="Delivery free hai")])
p = Pipeline()
p.add_component("dhoondo", InMemoryBM25Retriever(store, top_k=1))
p.add_component("prompt", PromptBuilder(
    "{% for d in docs %}{{ d.content }}{% endfor %}\nSawaal: {{ q }}",
    required_variables=["docs", "q"]))
p.connect("dhoondo.documents", "prompt.docs")
q = "refund kab"
r = p.run({"dhoondo": {"query": q}, "prompt": {"q": q}})
print(r["prompt"]["prompt"])
```

**CrewAI** (sirf dikhane ke liye, key chahiye):

```python norun
from crewai import Agent, Crew, Process, Task

khoji = Agent(role="Khoji", goal="Sahi facts dhoondna",
              backstory="Har baat do baar check karta hai")
kaam = Task(description="{topic} par 3 facts do",
            expected_output="3 line, har line mein ek fact",
            agent=khoji)
crew = Crew(agents=[khoji], tasks=[kaam], process=Process.sequential)
print(crew.kickoff(inputs={"topic": "haathi"}))
```

**Agno** (sirf dikhane ke liye):

```python norun
from agno.agent import Agent

def mausam(sheher: str) -> str:
    """Sheher ka mausam."""
    return "31 C"

agent = Agent(model="openai:gpt-5.6", tools=[mausam])
agent.print_response("Delhi ka mausam?")
```

**Microsoft Agent Framework** (sirf dikhane ke liye):

```python norun
import asyncio
from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient
from azure.identity import AzureCliCredential

async def main():
    client = FoundryChatClient(project_endpoint="https://...",
                               model="tumhara-deployment",
                               credential=AzureCliCredential())
    agent = Agent(client=client, instructions="Chhota jawab do")
    print(await agent.run("Namaste"))

asyncio.run(main())
```

### Line by line
- LlamaIndex ne document ke tukde, vectors aur search khud sambhale. `0.71` milne ka score hai.
- Haystack mein `connect` ek dabbe ka output doosre ke input mein jodta hai. **BM25** shabd milane wali search hai, embeddings nahi.
- CrewAI mein `role`, `goal`, `backstory` milkar system prompt bante hain. `{topic}` baad mein bharta hai.
- Agno aur Microsoft wale mein bhi wahi teen cheezein: model, instructions, tools.

### Galti mat karna
Ek project mein 4 framework mat bharo. Ek chuno. Aur version likh kar rakho (`requirements.txt`), kyunki yeh libraries jaldi badalti hain.

### Yaad rakho
Documents = LlamaIndex ya Haystack. Naksha = LangGraph. Team = CrewAI. Seekhna = khud likho.

### Practice
Q45.1 Kaunsa chunoge: (a) 5000 PDF par sawaal-jawab, (b) approval wala lamba kaam, (c) lekhak-editor ki team?
Q45.2 Haystack pipeline mein `top_k=2` karo. Prompt mein kya badla?
Q45.3 Purana project AutoGen par hai. 3 kadam ka plan likho.
Q45.4 Naya framework chunne se pehle 5 cheezein check karne ki list banao.
Q45.5 LlamaIndex mein teesra document jodo aur "free kya hai" dhoondo.

## Revision Test 8

R8.1 Khud ke agent ke 4 kaam kaunse hain?
R8.2 `429` aur `401` mein kya alag karoge?
R8.3 Tool nateeje mein id kyun wapas bhejte hain?
R8.4 Assistants API, AutoGen: dono ki aaj ki haalat batao.
R8.5 LangGraph mein checkpointer kis kaam ka hai?
R8.6 `intezaar(n, retry_after=None)` likho: header ho to wahi, nahi to 1, 2, 4... par 30 se zyada nahi.

## Project 8: Kisi bhi Model Wala Agent

**Goal:** Ek agent jo model badalne par bhi na badle. Har company ke liye ek chhota **adapter** ho.

**Kaise dikhega:**

```text
openai-jaisa   -> Delhi mein 31 C hai.
claude-jaisa   -> Delhi mein 31 C hai.
Agent ka code dono baar same tha.
```

**Niyam:**

- Agent sirf hamara dhaancha samjhe: `{"text": ...}` ya `{"tool", "args", "id"}`.
- Adapter hamare messages ko company ke dhaanche mein badle, aur jawab ko wapas hamare mein.
- Company ke nakli clients banao jo asli jaisa object lautayein.
- Kharab JSON aur anjaan `stop_reason` sambhalo.

**Steps:**

1. Agent ka loop likho jo `model.chalao(messages, tools)` bulaye.
2. OpenAI adapter, uske nakli client ke saath.
3. Claude adapter, uske nakli client ke saath.
4. Ek hi test dono par chalao.

**Extra challenge:** Pehla model fail ho to doosre par jao (**fallback**).
