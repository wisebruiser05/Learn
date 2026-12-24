# Part 7: Agent ke design

## 39. ReAct aur RAG agent

### Kahani
Jasoos kaise kaam karta hai? **Sochta** hai: "Khidki khuli thi, matlab...". **Karta** hai: khidki dekhta hai. **Dekhta** hai: mitti ke nishaan! Phir sochta hai. Soch aur kaam saath-saath. Yeh **ReAct** hai: **Re**ason + **Act**.

### Matlab kya hai
- **ReAct** = Thought (soch), Action (kaam), Observation (nateeja), phir dobara.
- Naye models mein tool calling ke andar yahi hota hai. Pehle log yeh text se karate the.
- **RAG agent** = RAG jisme agent **khud** tay karta hai: dhoondna hai ya nahi, kya dhoondna hai, dobara dhoondna hai ya nahi.
- Normal RAG hamesha ek baar dhoondta hai.

### Code
Text wala purana ReAct, taaki andar ki baat dikhe:

```python
import re
from nakli import NakliModel

TOOLS = {"umar": lambda n: {"riya": 11, "aman": 14}[n.lower()],
         "ghatao": lambda s: eval_ghatao(s)}

def eval_ghatao(s):
    a, b = s.split("-")
    return int(a) - int(b)

def react(model, sawaal, max_chakkar=6):
    kagaz = f"Sawaal: {sawaal}\n"
    for _ in range(max_chakkar):
        text = model([{"role": "user", "content": kagaz}])["text"]
        kagaz += text + "\n"
        m = re.search(r"Action: (\w+)\[(.*?)\]", text)
        if not m:
            return kagaz
        kagaz += f"Observation: {TOOLS[m[1]](m[2])}\n"
    return kagaz + "Had aa gayi"

print(react(NakliModel(
    "Thought: Pehle Aman ki umar chahiye.\nAction: umar[Aman]",
    "Thought: Ab Riya ki.\nAction: umar[Riya]",
    "Thought: Ab farak.\nAction: ghatao[14 - 11]",
    "Thought: Mil gaya.\nJawab: Aman 3 saal bada hai."),
    "Aman Riya se kitna bada hai?"))
```

RAG agent: pehli search se kaam na bane to sawaal badal kar dobara:

```python
import numpy as np
from fastembed import TextEmbedding
from chota_agent import Agent
from nakli import NakliModel, tool

DOCS = ["Leave policy: 20 paid days each year.",
        "Travel policy: hotel up to 3000 rupees per night.",
        "Laptops are replaced every four years."]
emb = TextEmbedding("BAAI/bge-small-en-v1.5")
vec = np.array(list(emb.embed(DOCS)))

def niyam_dhoondo(q: str) -> str:
    """Company ke niyam mein dhoondta hai. English mein poochho."""
    s = vec @ next(iter(emb.query_embed([q])))
    i = int(s.argmax())
    if s[i] < 0.6:
        return "Kuch pakka nahi mila. Doosre shabdon se poochho."
    return f"[{i}] {DOCS[i]}"

model = NakliModel(
    tool("niyam_dhoondo", q="stay money"),
    tool("niyam_dhoondo", q="hotel limit for travel"),
    lambda m: "3000 rupaye raat tak. Source: "
              + m[-1]["content"][:3])
print(Agent(model, [niyam_dhoondo])("Hotel ka kitna milega?"))
```

### Line by line
- `kagaz` hi poori history hai. Model baar-baar usi ko padhta hai.
- `Action: naam[args]` ko regex ne pakda. Tool calling API yeh kaam pakke tareeke se karti hai.
- RAG agent ko pehli baar **chhutti** ka niyam mila, jo kaam ka nahi tha. Usne nateeja dekha, sawaal badla aur dobara dhoonda. Normal RAG galat page se hi jawab de deta.

### Galti mat karna
Naye project mein text wala ReAct mat likho. Model likhne mein thoda idhar-udhar hua to regex toot jayega. Native tool calling use karo.

### Yaad rakho
ReAct = socho, karo, dekho, dobara. RAG agent = dhoondna bhi ek tool hai.

### Practice
Q39.1 "Kal Delhi mein chhata chahiye?" ke Thought, Action, Observation likho.
Q39.2 `react` mein galat tool naam ko sambhalo.
Q39.3 Normal RAG kab RAG agent se behtar hai?
Q39.4 RAG agent ko zyada se zyada 3 search ki had do.
Q39.5 Do alag document sets (HR aur IT) ke liye agent kaise banaoge?

## 40. Planner-Executor aur DAG

### Kahani
Shaadi ki taiyaari. **Mausi** list banati hai (planner). **Bhai-behen** kaam karte hain (executor). Aur kuch kaam **saath** ho sakte hain: phool aur mithai. Par khaana tab banega jab sabzi aa jaye. Kaamon ka yeh naksha **DAG** hai.

### Matlab kya hai
- **Planner** = poora plan ek baar mein banata hai. **Executor** = ek-ek kadam karta hai.
- Fayda: bada model sirf plan banaye, chhota model kaam kare.
- Kuch bigde to **re-plan** karo.
- **DAG** (Directed Acyclic Graph) = kaam aur teer. Teer wapas nahi ghoomta, isliye kabhi atakta nahi.

### Code
Plan JSON mein, DAG ki tarah chalao. Jo saath ho sakta hai woh saath:

```python
import asyncio, json
from graphlib import TopologicalSorter
from nakli import NakliModel

planner = NakliModel(json.dumps({
    "sabzi": {"tool": "khareedo", "pehle": []},
    "phool": {"tool": "khareedo", "pehle": []},
    "khaana": {"tool": "pakao", "pehle": ["sabzi"]},
    "parosna": {"tool": "sajao", "pehle": ["khaana", "phool"]},
}))

async def khareedo(kaam, purane):
    await asyncio.sleep(0.05)
    return f"{kaam} aa gaya"

async def pakao(kaam, purane):
    return f"{kaam} bana ({', '.join(purane)})"

async def sajao(kaam, purane):
    return f"{kaam} ho gaya ({', '.join(purane)})"

TOOLS = {"khareedo": khareedo, "pakao": pakao, "sajao": sajao}

async def chalao(plan):
    g = TopologicalSorter({k: v["pehle"] for k, v in plan.items()})
    g.prepare()                           # gol chakkar ho to error
    nateeje, lahar = {}, 1
    while g.is_active():
        taiyaar = sorted(g.get_ready())
        out = await asyncio.gather(*[
            TOOLS[plan[k]["tool"]](
                k, [nateeje[p] for p in plan[k]["pehle"]])
            for k in taiyaar])
        for k, o in zip(taiyaar, out):
            nateeje[k] = o
            g.done(k)
        print(f"Lahar {lahar}: {taiyaar}")
        lahar += 1
    return nateeje

plan = json.loads(planner([])["text"])
print(asyncio.run(chalao(plan))["parosna"])
```

### Line by line
- `pehle` batata hai kaunse kaam pehle hone chahiye.
- `graphlib` Python ke saath aata hai. `get_ready` woh kaam deta hai jinke pehle wale ho chuke.
- `asyncio.gather` ne sabzi aur phool **saath** mangaye.
- `prepare()` gol chakkar pakad leta hai: A ko B chahiye aur B ko A.

### Galti mat karna
Plan ko patthar ki lakeer mat samjho. Dukaan band mili to purana plan chalate rehna bekaar hai. Har kadam ke baad check karo, bigde to planner ko batao aur naya plan lo.

### Yaad rakho
Planner sochta hai, executor karta hai, DAG batata hai kaun kiske baad.

### Practice
Q40.1 Chai banane ka DAG banao: paani, doodh, patti, ubaalna, chhaanna.
Q40.2 `plan` mein gol chakkar banao aur dekho kya error aata hai.
Q40.3 Executor mein ek kadam fail ho to 1 baar dobara, phir re-plan. Banao.
Q40.4 Planner-executor ReAct se kab behtar hai, kab nahi?
Q40.5 Plan chalane se pehle check karo ki saare tools asli hain.

## 41. Multi-agent aur Self-critique

### Kahani
Akhbaar mein ek reporter likhta hai, ek **sampaadak (editor)** galti pakadta hai, ek photo lagata hai. Sab apne kaam mein maahir. **Multi-agent** wahi team hai. Aur likh kar khud dobara padhna **self-critique** hai.

### Matlab kya hai
- **Multi-agent** = kai agents, har ek ka apna kaam, apne tools, apni mez.
- **Supervisor (orchestrator)** = ek agent jo kaam baantta aur jodta hai.
- **Handoff** = "ab yeh baat us agent se karo".
- **Self-critique** = jawab banao, jaancho, sudharo.

### Code
Supervisor ke liye doosre agents bhi **tools** hain:

```python
from chota_agent import Agent
from nakli import NakliModel, tool

def khoji(sawaal: str) -> str:
    """Jaankari dhoondta hai. Sirf facts deta hai."""
    return Agent(NakliModel("Haathi 24 ghante mein 100+ litre paani pee "
                            "sakta hai."), dikhao=False)(sawaal)

def lekhak(facts: str) -> str:
    """Facts se bachchon ke liye 1 line likhta hai."""
    return Agent(NakliModel("Haathi ek din mein 100 balti paani pee "
                            "jaata hai!"), dikhao=False)(facts)

def jaanchi(facts: str, text: str) -> str:
    """Text ko facts se milata hai."""
    if "balti" in text and "balti" not in facts:
        return "GALAT: facts mein litre hai, balti nahi"
    return "SAHI"

boss = Agent(NakliModel(
    tool("khoji", sawaal="Haathi kitna paani peeta hai?"),
    tool("lekhak", facts="100+ litre"),
    tool("jaanchi", facts="100+ litre", text="100 balti paani"),
    "Haathi ek din mein 100 litre se zyada paani pee sakta hai!"),
    [khoji, lekhak, jaanchi])
print(boss("Haathi par ek line likho"))
```

Self-critique loop, jaanch ke **pakke niyam** ke saath:

```python
from nakli import NakliModel

def jaancho(text):
    galti = []
    if len(text.split()) > 8:
        galti.append(f"{len(text.split())} shabd hain, 8 tak chahiye")
    if "!" not in text:
        galti.append("josh wala ! nahi hai")
    return galti

def sudharo(model, kaam, max_baar=3):
    messages = [{"role": "user", "content": kaam}]
    for baar in range(1, max_baar + 1):
        text = model(messages)["text"]
        galti = jaancho(text)
        print(f"{baar}. {text}\n   -> {galti or 'pass'}")
        if not galti:
            return text
        messages += [{"role": "assistant", "content": text},
                     {"role": "user", "content": "; ".join(galti)}]
    return text

sudharo(NakliModel("Hamare school ka mela bahut achha hai aap sab aana",
                   "School ka mela, sab aana",
                   "School ka mela, sab aana!"), "Mela ka slogan")
```

### Line by line
- `khoji` aur `lekhak` ki **mez alag** hai. Boss ko sirf nateeja milta hai, poori lambi soch nahi. Tokens bachte hain.
- `jaanchi` ne "balti" wali galti pakdi. Lekhak khud nahi pakad paya.
- `jaancho` code hai, model nahi. Jahan niyam code mein likh sakte ho, wahan code se jaancho.

### Galti mat karna
Shuru mein hi 10 agents mat banao. Har agent ke saath kharcha, der aur galatfehmi badhti hai. Pehle **ek** agent achhe tools ke saath. Tab baanto jab kaam sach mein alag hon ya ek mez par na samayein.

### Yaad rakho
Team tab jab ek se na ho. Jaanch hamesha, ho sake to code se.

### Practice
Q41.1 Restaurant app ke liye 3 agents socho: kaam aur tools likho.
Q41.2 `khoji` ko 3 sawaalon par **saath** chalao (async).
Q41.3 Jis model ne likha usi se jaanch karane mein kya kami hai?
Q41.4 Do agents ek doosre ko baat pass karte ja rahe hain, khatam nahi hota. Kaise rokoge?
Q41.5 `jaancho` mein niyam jodo: "school" shabd zaroori hai.
Q41.6 Table banao: ReAct, planner-executor, DAG, multi-agent, self-critique, RAG agent. Har ek kab?

## Revision Test 7

R7.1 ReAct ke teen shabd aur unka matlab.
R7.2 DAG mein "acyclic" kyun zaroori hai?
R7.3 Kaunsa design? (a) 200 page ke niyam se jawab, (b) roz ek hi 5 kadam ki report, (c) code likho jab tak test pass na ho.
R7.4 Ek agent ki jagah 5 agents lene ke 2 nuksaan.
R7.5 `saath(funcs)` likho jo kai async functions ko saath chala kar jawab de.

## Project 7: Report Team

**Goal:** Agents ki team jo kisi topic par chhoti report banaye: plan, khoj (saath-saath), likhna, jaanch, sudhaar.

**Kaise dikhega:**

```text
Plan: ['ghar', 'khaana', 'khatra']
Khoj saath mein: 3 facts
Draft 1: jaanch -> source nahi: khatra
Draft 2: jaanch -> pass
- Baagh jungle mein rehta hai. [ghar]
- Baagh maans khaata hai. [khaana]
- Shikaar se baagh kam hue. [khatra]
```

**Niyam:**

- Planner 3 se zyada hisse na banaye.
- Khoj async ho.
- Jaanch code se: har line mein source ho aur source asli ho.
- Zyada se zyada 3 draft.

**Steps:**

1. Planner ka JSON padho aur check karo.
2. `khoj(hissa)` async banao, `gather` se chalao.
3. Likhne aur jaanchne ka loop banao.

**Extra challenge:** Ek khoj fail ho jaye to report baaki se bane aur likhe ki kya nahi mila.
