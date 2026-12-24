### Q39.1
```text
Thought: Kal ka mausam dekhna hoga.
Action: mausam[Delhi, kal]
Observation: barish 80%
Thought: Barish ka chance zyada hai.
Jawab: Haan, chhata le jao.
```
### Q39.2
```python
TOOLS = {"umar": lambda n: 11}

def chalao(naam, args):
    if naam not in TOOLS:
        return f"{naam} nahi hai. Yeh hain: {', '.join(TOOLS)}"
    try:
        return TOOLS[naam](args)
    except Exception as e:
        return f"Error: {e}"

print(chalao("uamr", "Riya"))
print(chalao("umar", "Riya"))
```
`react` mein `TOOLS[m[1]](m[2])` ki jagah `chalao(m[1], m[2])`.
### Q39.3
Jab har sawaal ka jawab ek hi search se mil jaata hai, jaise FAQ. Normal RAG mein ek hi model call lagti hai, isliye sasta, tez aur aasaan hai.
### Q39.4
```python
def had_lagao(func, had):
    baar = 0
    def lapeta(*a, **k):
        nonlocal baar
        baar += 1
        if baar > had:
            return "Search ki had khatam. Jo mila usi se jawab do."
        return func(*a, **k)
    return lapeta

search = had_lagao(lambda q: f"{q}: result", 2)
print([search("a"), search("b"), search("c")])
```
Yeh ek decorator hi hai (Python book, Part 6).
### Q39.5
Do tools banao: `hr_dhoondo` aur `it_dhoondo`, label mein saaf likho ki kaunsa kab. Ya ek tool `dhoondo(q, kahan: Literal["hr", "it"])`. Dono theek hain.
### Q40.1
```python
from graphlib import TopologicalSorter

chai = {"ubaalna": {"paani", "patti", "doodh"}, "chhaanna": {"ubaalna"}}
order = list(TopologicalSorter(chai).static_order())
print(sorted(order[:3]), order[3:])
```
### Q40.2
```python
from graphlib import CycleError, TopologicalSorter

try:
    TopologicalSorter({"a": {"b"}, "b": {"a"}}).prepare()
except CycleError as e:
    print("Gol chakkar:", e.args[1])
```
### Q40.3
```python
def chalao(plan, tools, replan):
    ho_gaya = []
    while plan:
        kaam = plan.pop(0)
        for koshish in (1, 2):
            try:
                ho_gaya.append(tools[kaam]())
                break
            except Exception as e:
                print(f"{kaam} fail ({koshish}): {e}")
        else:                              # dono baar fail
            plan = replan(kaam, plan)
            print("Naya plan:", plan)
    return ho_gaya

def band():
    raise RuntimeError("dukaan band")

tools = {"dukaan": band, "online": lambda: "online mangaya",
         "pakao": lambda: "pakaya"}
print(chalao(["dukaan", "pakao"], tools,
             lambda fail, baaki: ["online"] + baaki))
```
Asli mein `replan` planner model ko bulayega. Re-plan ki bhi had rakhna.
### Q40.4
Behtar: kaam lamba ho, kadam pehle se samajh aate hon, kuch saath ho sakte hon. Nahi: jab har kadam ka nateeja agla kadam badal de, jaise bug dhoondna. Wahan ReAct.
### Q40.5
```python
def check(plan, tools):
    galti = []
    for naam, k in plan.items():
        if k["tool"] not in tools:
            galti.append(f"{naam}: tool {k['tool']} nahi hai")
        galti += [f"{naam}: {p} plan mein nahi" for p in k["pehle"]
                  if p not in plan]
    return galti

print(check({"a": {"tool": "udo", "pehle": ["z"]}}, {"pakao"}))
```
Galti planner ko wapas bhejo.
### Q41.1
**Menu agent** (`menu_dhoondo`, `allergy_check`), **Order agent** (`order_draft`, `order_haalat`), **Shikayat agent** (`refund_draft`, `insaan_ko_bulao`). Ek supervisor sunta hai aur sahi agent ko deta hai.
### Q41.2
```python
import asyncio

async def khoji(sawaal):
    await asyncio.sleep(0.05)
    return f"{sawaal}: mil gaya"

async def main():
    print(await asyncio.gather(*map(khoji, ["rang", "wazan", "umar"])))

asyncio.run(main())
```
### Q41.3
Woh aksar apni hi galti nahi dekh paata aur khud ko zyada number deta hai. Behtar: code ke niyam, asli test, alag model, ya saaf checklist ke saath nayi baatcheet.
### Q41.4
Handoff ki had (jaise 5), ek supervisor jo hi faisla kare, aur har handoff mein kaaran likhna. Wahi kaam dobara usi agent ke paas aaye to insaan ko bulao.
### Q41.5
```python
def jaancho(text):
    galti = []
    if "school" not in text.lower():
        galti.append("school shabd nahi hai")
    if len(text.split()) > 8:
        galti.append("lamba hai")
    return galti

print(jaancho("Mela dekho!"), jaancho("School ka mela!"))
```
### Q41.6

| Design | Kab |
|---|---|
| ReAct | agla kadam pichhle nateeje par nirbhar ho |
| RAG agent | jawab documents mein ho, sawaal mushkil hon |
| Planner-executor | lamba kaam, kadam pehle se dikhte hon |
| DAG | kadam tay hon aur kuch saath ho sakein |
| Multi-agent | sach mein alag hunar ya bahut badi jaankari |
| Self-critique | jawab ko jaanchne ka saaf niyam ho |

### R7.1
Thought: agla kadam sochna. Action: tool chalana. Observation: nateeja dekhna.
### R7.2
Gol chakkar ho to A, B ka intezaar karega aur B, A ka. Dono hamesha atke rahenge.
### R7.3
(a) RAG agent. (b) Workflow ya DAG, kyunki raasta tay hai. (c) Self-critique, jaanch ke liye asli test ke saath.
### R7.4
Zyada kharcha aur der. Aur ek agent se doosre tak baat pahunchte hue jaankari kho sakti hai.
### R7.5
```python
import asyncio

async def saath(funcs):
    return await asyncio.gather(*(f() for f in funcs))

async def ek(): return 1
async def do(): return 2

print(asyncio.run(saath([ek, do])))
```
### P7
```python
import asyncio, json, re
from nakli import NakliModel

GYAAN = {"ghar": "Baagh jungle mein rehta hai.",
         "khaana": "Baagh maans khaata hai.",
         "khatra": "Shikaar se baagh kam hue."}

def plan_banao(model, topic, had=3):
    sawaal = f"{topic}: hisse JSON list mein"
    hisse = json.loads(model([{"role": "user",
                               "content": sawaal}])["text"])
    if not isinstance(hisse, list) or not hisse:
        raise ValueError("Plan khaali ya galat")
    return hisse[:had]

async def khoj(hissa):
    await asyncio.sleep(0.02)
    if hissa not in GYAAN:
        raise LookupError(hissa)
    return hissa, GYAAN[hissa]

async def sab_khoj(hisse):
    out = await asyncio.gather(*map(khoj, hisse), return_exceptions=True)
    mila = dict(o for o in out if not isinstance(o, Exception))
    return mila, [h for h in hisse if h not in mila]

def jaanch(draft, facts):
    galti, dikhe = [], set()
    for line in draft.split("\n"):
        m = re.search(r"\[(\w+)\]$", line)
        if m and m[1] in facts:
            dikhe.add(m[1])
        elif m:
            galti.append(f"nakli source: {m[1]}")
    galti += [f"source nahi: {f}" for f in facts if f not in dikhe]
    return galti

def report(topic, planner, lekhak):
    hisse = plan_banao(planner, topic)
    print("Plan:", hisse)
    facts, nahi = asyncio.run(sab_khoj(hisse))
    print(f"Khoj saath mein: {len(facts)} facts")
    messages = [{"role": "user", "content": json.dumps(facts)}]
    for n in range(1, 4):
        draft = lekhak(messages)["text"]
        galti = jaanch(draft, facts)
        print(f"Draft {n}: jaanch -> {'; '.join(galti) or 'pass'}")
        if not galti:
            break
        messages += [{"role": "assistant", "content": draft},
                     {"role": "user", "content": "; ".join(galti)}]
    else:
        draft = "Draft pass nahi hua. Insaan dekhe."
    return draft + (f"\n(Nahi mila: {', '.join(nahi)})" if nahi else "")

line = lambda h: f"- {GYAAN[h]} [{h}]"
print(report("Baagh", NakliModel('["ghar", "khaana", "khatra"]'),
    NakliModel(f"{line('ghar')}\n{line('khaana')}\n- Baagh kam hue.",
               "\n".join(map(line, GYAAN)))))
print("--- extra: ek khoj fail")
print(report("Baagh", NakliModel('["ghar", "gaana"]'),
             NakliModel(line("ghar"))))
```
