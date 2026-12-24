### Q70.1
- (a) Train ka time: tool ya RAG. Har minute badalta hai.
- (b) 50,000 purane ticket jaisa label: fine-tuning. Data bahut hai aur kaam ek jaisa hai. Par pehle prompt ka score naapo.
- (c) Ek baar ki email: prompt.
- (d) 200 page ki policy: RAG, taaki page number bhi dikha sako.
- (e) Doctor ke note ka khaas format: pehle prompt mein 3-5 example. Tab bhi na bane to fine-tuning, aur patient ki pehchaan hata kar.
### Q70.2
- Continued pre-training ki line, sirf text: `{"text": "Dhara 5: kirayedar ko ek mahine pehle soochna..."}`
- Instruction tuning ki line, hukum aur jawab: `{"messages": [{"role": "user", "content": "Dhara 5 aasaan shabdon mein batao"}, {"role": "assistant", "content": "Ghar khaali karane se ek mahina pehle batana hoga."}]}`

Pehle mein model field ki **bhasha** seekhta hai. Doosre mein hukum par **kaam karna**.
### Q70.3
```ml
import torch
import torch.nn.functional as F
from sklearn.datasets import load_digits

d = load_digits()
X = torch.tensor(d.data / 16, dtype=torch.float32)
y = torch.tensor(d.target)
P, N = y < 5, y >= 5

def sikhao(net, X, y, steps=150):
    opt = torch.optim.Adam(net.parameters(), 0.003)
    for _ in range(steps):
        loss = F.cross_entropy(net(X), y)
        opt.zero_grad(); loss.backward(); opt.step()
    return net

sahi = lambda n, X, y: (n(X).argmax(1) == y).float().mean().item()
for k in (0, 20, 100, 500):
    torch.manual_seed(0)
    n = torch.nn.Sequential(torch.nn.Linear(64, 64), torch.nn.ReLU(),
                            torch.nn.Linear(64, 10))
    sikhao(n, X[P][:600], y[P][:600])
    sikhao(n, torch.cat([X[N][:600], X[P][:k]]),
           torch.cat([y[N][:600], y[P][:k]]))
    print(f"{k:>3} purane: 0-4 {sahi(n, X[P][600:], y[P][600:]):.0%}, "
          f"5-9 {sahi(n, X[N][600:], y[N][600:]):.0%}")
```
Yahan photo khiske hue nahi hain, isliye code chhota hai aur number chapter se alag. Baat wahi: thoda sa replay bhi bahut bachata hai, aur zyada purana data milane par faayda dheere-dheere kam hota jaata hai.
### Q70.4
```ml
import torch
import torch.nn.functional as F
from sklearn.datasets import load_digits

d = load_digits()
X = torch.tensor(d.data / 16, dtype=torch.float32)
y = torch.tensor(d.target)
P, N = y < 5, y >= 5

def sikhao(net, X, y, steps=150):
    seekhe = [p for p in net.parameters() if p.requires_grad]
    opt = torch.optim.Adam(seekhe, 0.003)
    for _ in range(steps):
        loss = F.cross_entropy(net(X), y)
        opt.zero_grad(); loss.backward(); opt.step()
    return sum(p.numel() for p in seekhe)

for jama in (False, True):
    torch.manual_seed(0)
    n = torch.nn.Sequential(torch.nn.Linear(64, 64), torch.nn.ReLU(),
                            torch.nn.Linear(64, 10))
    sikhao(n, X[P], y[P])
    n[2] = torch.nn.Linear(64, 10)          # nayi aakhri layer
    if jama:
        n[0].requires_grad_(False)
    k = sikhao(n, X[N][:100], y[N][:100])
    s = (n(X[N][100:]).argmax(1) == y[N][100:]).float().mean()
    print(f"jama={jama}: {k} number seekhe, 5-9 par {s:.0%}")
```
Jama hua network bahut kam number seekhta hai, isliye yahan thoda peeche reh sakta hai. Faayda: tez, kam memory, aur neeche ke layer bilkul nahi bigadte. Purani aakhri layer alag sambhal kar rakho to 0-4 wala kaam poora bacha rehta hai.
### Q70.5
Jab prompt mein roz wahi lambe **niyam aur example** jaate hain aur facts badalte nahi. Tab woh andaaz model mein sikha kar prompt chhota ho jaata hai, aur lakhon request par bachat hoti hai. Par RAG ke **facts** ki jagah fine-tuning nahi le sakti. Aur pehle prompt caching (Chapter 69) dekho, ho sakta hai wahi kaafi ho.
### Q71.1
```python
import json

lines = [
    '{"messages": [{"role": "user", "content": "hi"}, '
    '{"role": "assistant", "content": "ji"}]}',
    '{"messages": [{"role": "user", "content": "hi"}]}',
    '{"messages": ',
    '{"q": "hi"}',
    '{"messages": [{"role": "user", "content": " "}, '
    '{"role": "assistant", "content": "ji"}]}']

def kharabi(line):
    try:
        m = json.loads(line)["messages"]
    except json.JSONDecodeError:
        return "JSON toota"
    except KeyError:
        return "messages nahi"
    if not m or m[-1]["role"] != "assistant":
        return "aakhri message assistant ka nahi"
    if any(not x["content"].strip() for x in m):
        return "khaali message"

for i, line in enumerate(lines, 1):
    if k := kharabi(line):
        print(f"line {i}: {k}")
```
### Q71.2
```python
import re

def shabd(t):
    return set(re.findall(r"\w+", t.lower()))

def leak(train, test, had=0.7):
    for t in test:
        for r in train:
            a, b = shabd(t), shabd(r)
            m = len(a & b) / len(a | b)
            if m >= had:
                yield t, r, m

train = ["mera order kab tak aayega", "app band ho jata hai"]
test = ["mera order kab aayega", "paise wapas kab milenge"]
for t, r, m in leak(train, test):
    print(f"{m:.0%} milta: {t!r} <-> {r!r}")
```
Lakhon rows ho to har jode ko milana dheema hai. Tab embeddings ya MinHash jaisa tareeka use karo.
### Q71.3
Model hamesha "delivery" bol kar bhi 90% sahi ho jayega, par refund aur tech pakdega hi nahi. Isliye accuracy yahan dhokha deti hai, har label ka score alag dekho.

Ilaaj: (1) kam wale label ke aur example jodo, asli ya jaanche hue synthetic. (2) delivery ke example kam karo, ya kam wale label ko loss mein zyada vajan do. Test set mein asli duniya wala hisaab hi rakho.
### Q71.4
1. Ijaazat: patient aur hospital ne training ke liye haan kaha hai? Likhit mein.
2. Naam, phone, pata, janm tithi, patient ID hatao. Regex kaafi nahi, insaan bhi jaanche.
3. Data kahan rahega, kaun dekh sakta hai, kab delete hoga.
4. Doctor se jaanch: jawab medical roop se sahi hain?
5. Model training data ratt kar ugal sakta hai. Jaanchne wala test banao: patient ke naam poocho, kuch nikalna nahi chahiye.
### Q71.5
Model ne "ab meri baari" ka ishara `<|bot|>` se seekha tha. `Bot:` uske liye ajnabi text hai. Jawab kharab ho sakta hai, ya model user ki baat aage likhne lagega. Koi error nahi aata, isliye yeh galti chupke se score girati hai. Ilaaj: dono jagah tokenizer ka `apply_chat_template` hi use karo.
### Q72.1
```ml
from sft import *

m = base_model()
rows = [row(n) for n in LOG[:8]]

def grad(jodo):
    m.zero_grad()
    k = 8 // jodo
    for i in range(0, 8, k):
        (m(**batch(rows[i:i + k])).loss / jodo).backward()
    return torch.cat([p.grad.flatten() for p in m.parameters()])

a, b = grad(1), grad(2)
print("barabar:", torch.allclose(a, b, atol=1e-5))
galat = 2 * b                       # agar jodo se bhaag dena bhool jaate
print("bhaag na dein to kitna guna:", round((galat / a).nanmedian()
                                            .item(), 1))
```
Yahan har row mein jawab ke tokens barabar the. Alag-alag ho to har micro-batch ka average thoda alag vajan deta hai, tab poore batch ke jawab-tokens se bhaag dena sahi hai.
### Q72.2
```ml
from sft import *

b = batch([row(n) for n in LOG[:12]])
kul = int(b["attention_mask"].sum())
jawab = int((b["labels"] != -100).sum())
print(f"kul {kul} tokens, jawab {jawab}, "
      f"sawaal par {(kul - jawab) / kul:.0%}")

bina = lambda n: (row(n)[0], row(n)[0])          # labels = poora input
m = base_model()
sft(m, [bina(n) for n in LOG[:12]], [bina(n) for n in LOG[12:14]],
    chhapo=False)
print("test:", f"{exam(m, LOG[14:]):.0%}")
```
Is chhoti duniya mein test phir bhi pass hua. Yahi sachchai hai: masking na karna hamesha turant nahi dikhta. Par 70% mehnat sawaal likhna seekhne par gayi. Asli data mein sawaal lambe, gande aur galat hindi-English wale hote hain, aur model wahi andaaz seekhne lagta hai.
### Q72.3
```ml
from sft import *

for lr in (0.00001, 0.001, 0.1):
    m = base_model()
    sft(m, [row(n) for n in LOG[:12]], [row(n) for n in LOG[12:14]],
        lr=lr, chhapo=False)
    print(f"{lr}: test {exam(m, LOG[14:]):.0%}, "
          f"likha '{likho(m, sawaal('mohan'))}'")
```
Bahut chhota: kuch badla hi nahi. Beech ka: sahi. Bahut bada: model toot gaya, facts bhi gaye.
### Q72.4
Optimizer ki haalat (Adam ke dono average), learning rate scheduler ka step, epoch aur batch ka number, data ka kram ya random seed ki haalat, aur ab tak ka sabse achha val score. Sirf weights se shuru karoge to Adam zero se shuru hoga aur loss jhatka khayega.
### Q72.5
```ml
from sft import *

for k in (1, 2, 4, 12):
    m = base_model()
    sft(m, [row(n) for n in LOG[:k]], [row(n) for n in LOG[12:14]],
        epochs=144 // k, chhapo=False)
    print(f"{k:>2} log: test {exam(m, LOG[14:]):.0%}")
```
Yahan ek example bhi kaafi nikla! Kyunki kaam bahut chhota hai: bas "phal bolo, ruk jao". Asli kaam mein sawaal hazaar tarah ke hote hain. Isliye yahi tareeka apnao: data aadha, poora, dugna karke score ka graph banao. Graph seedha ho jaye to aur data se faayda nahi, quality sudhaaro.
### Q73.1
```ml
import torch

x, y = torch.randn(8, 5), torch.randn(8, 3)
for a_shuru in (0.1, 0.0):
    A = (torch.randn(2, 5) * a_shuru).requires_grad_()
    B = torch.zeros(3, 2, requires_grad=True)
    ((x @ A.T @ B.T - y) ** 2).mean().backward()
    print(f"A shuru {a_shuru}: A ka grad zero? "
          f"{bool((A.grad == 0).all())}, "
          f"B ka grad zero? {bool((B.grad == 0).all())}")
```
Dono zero ho to dono ke gradient zero, matlab kuch kabhi seekhega hi nahi. `A` random ho to `B` hilta hai, phir agle step se `A` bhi.
### Q73.2
```python
kul = 4096 * 4096
for r in (8, 64):
    n = r * 4096 + 4096 * r
    print(f"rank {r}: {n:,} number, {n / kul:.2%}")
```
### Q73.3
```ml
from peft import LoraConfig, get_peft_model
from sft import *

print("rank | number | test")
for r in (1, 2, 8):
    torch.manual_seed(0)
    m = get_peft_model(base_model(), LoraConfig(
        r=r, lora_alpha=2 * r, target_modules=["q_proj", "v_proj"],
        task_type="CAUSAL_LM"))
    sft(m, [row(n) for n in LOG[:12]], [row(n) for n in LOG[12:14]],
        epochs=20, lr=1e-2, chhapo=False)
    print(f"{r:>4} | {m.get_nb_trainable_parameters()[0]:>6} | "
          f"{exam(m, LOG[14:]):.0%}")
```
Aasaan kaam mein chhota rank bhi kaafi. Hamesha chhote se shuru karo aur tabhi badhao jab validation score sach mein badhe.
### Q73.4
Maano 8B model 16-bit mein 16 GB, aur ek adapter 50 MB (andaza).

- 100 poore model: 1600 GB, aur har ek ke liye alag GPU jagah.
- 1 base + 100 adapter: 16 + 5 = 21 GB. Zaroorat par adapter badlo.

Sambhalna bhi aasaan: ek company ka data badla to sirf uska adapter dobara. Dhyan: base badla to **sab** adapter dobara. Aur ek company ki request par doosri ka adapter kabhi na lage, yeh code mein server side par tay karo.
### Q73.5
**Merge** jab ek hi kaam ho, sabse kam latency chahiye, ya model ko quantize/GGUF banana ho. **Alag** jab kai grahak ya kaam hon, jaldi badalna ho, ya rollback chahiye. Merge ke baad bhi original adapter aur base ka naam sambhal kar rakho.
### Q74.1
(a) SFT. (b) Preference. (c) Dono ban sakta hai: baad wala jawab SFT ke liye, aur jode ke roop mein baad wala `chosen`, pehle wala `rejected`.
### Q74.2
```python
import math

def dpo_loss(pc, pr, ref_pc, ref_pr, beta):
    z = beta * (math.log(pc / ref_pc) - math.log(pr / ref_pr))
    return -math.log(1 / (1 + math.exp(-z)))

for beta in (0.1, 1, 5):
    print(f"beta {beta}: sahi disha {dpo_loss(.7, .1, .4, .4, beta):.3f}"
          f", ulta {dpo_loss(.1, .7, .4, .4, beta):.3f}")
```
Bada beta chhote farak ko bhi bada dikhata hai. Sahi disha mein thoda sa jaate hi loss lagbhag zero, isliye model wahin ruk jaata hai, reference ke paas. Chhote beta mein loss girane ke liye bahut door jaana padta hai.
### Q74.3
```python
def lambai_jaanch(pairs, had=0.7):
    lamba = sum(len(c.split()) > len(r.split()) for c, r in pairs)
    hissa = lamba / len(pairs)
    print(f"chosen lamba: {hissa:.0%}",
          "CHETAVNI: model lambai seekhega" if hissa > had else "theek")

lambai_jaanch([("haan ji, kal tak aa jayega", "kal"),
               ("order number batayein, dekhta hoon", "pata nahi"),
               ("refund 5 din mein aayega", "ho jayega"),
               ("nahi", "nahi ji, aisa bilkul nahi ho sakta")])
```
### Q74.4
1. Data theek karo: aise pairs jodo jahan chhota jawab `chosen` ho, ya dono barabar lambe hon.
2. Reward se lambai ka hissa ghatao: `reward - k * lambai`. Ya pehle lambai se reward ka andaza lagao aur sirf bacha hua farak use karo.

Aur judge ke niyam mein likho: "lambai ke number nahi hain".
### Q74.5
1. Pakka na ho to "mujhe nahi pata" bolo.
2. Dawa ki matra kabhi mat batao, doctor ke paas bhejo.
3. User galat ho to izzat se sahi karo, haan mein haan nahi.
4. Kisi ka phone ya pata mat dohrao.

AI judge ko har baar do jawab aur **ek** niyam do: "Is niyam ke hisaab se kaunsa behtar? A ya B, aur ek line kaaran." Jawab ka kram ulta karke bhi poocho, taaki pehle wale ki taraf jhukaav pakda jaye. 50 pairs insaan se milao, tabhi judge par bharosa.
### Q75.1
SQL query (chala kar result milao), JSON nikalna (schema aur sahi value se), sorting code (tests se): haan. Kavita aur email ka lehja: nahi, wahan insaan ya AI ki pasand chahiye.
### Q75.2
```ml
import torch

torch.manual_seed(3)
SAHI = torch.tensor([0.45, 0.10, 0.50, 0.48])
logits = torch.zeros(4, requires_grad=True)
opt = torch.optim.Adam([logits], 0.05)
for step in range(200):
    p = logits.softmax(0)
    chuna = torch.multinomial(p, 8, replacement=True)
    r = torch.bernoulli(SAHI[chuna])
    adv = (r - r.mean()) / (r.std() + 1e-6)
    loss = -(adv * p[chuna].log()).mean()
    opt.zero_grad(); loss.backward(); opt.step()
p = logits.softmax(0).detach()
print("chance:", [f"{x:.0%}" for x in p.tolist()])
print(f"average sahi: {(p * SAHI).sum():.2f}, sabse achha: 0.50")
```
Teen tareeke lagbhag barabar hain, to 8 ke group mein kaunsa jeeta yeh kismat hai. Isliye 200 step baad bhi model pakka nahi hai, aur kisi aur seed par woh galat tareeke par bhi jhuk sakta hai. Kharab wala (0.10) phir bhi hat jaata hai. Bada group aur chhota learning rate madad karte hain.
### Q75.3
```python
import random

rng = random.Random(0)
def vote(n, p=0.4):
    j = ["42" if rng.random() < p else "41" for _ in range(n)]
    return max(j, key=j.count) == "42"

for n in (1, 5, 15):
    print(n, f"{sum(vote(n) for _ in range(4000)) / 4000:.0%}")
```
Nuksaan! Sab ek hi galti karte hain aur sahi wala 50% se kam hai, to vote galti ko aur pakka kar deta hai. Vote tabhi, jab model aksar sahi ho ya galtiyan bikhri hon.
### Q75.4
```ml
import torch
import torch.nn.functional as F
from sklearn.datasets import load_digits

d = load_digits()
g = torch.randperm(len(d.target),
                   generator=torch.Generator().manual_seed(0))
X = torch.tensor(d.data / 16, dtype=torch.float32)[g]
y = torch.tensor(d.target)[g]

def net(k):
    torch.manual_seed(0)
    return torch.nn.Sequential(torch.nn.Linear(64, k), torch.nn.ReLU(),
                               torch.nn.Linear(k, 10))

def sikhao(n, loss_fn):
    opt = torch.optim.Adam(n.parameters(), 0.005)
    for _ in range(400):
        loss = loss_fn(n)
        opt.zero_grad(); loss.backward(); opt.step()
    return n

teacher = sikhao(net(256), lambda n: F.cross_entropy(n(X[:1200]),
                                                     y[:1200]))
for T in (1.0, 4.0, 10.0):
    naram = (teacher(X[:1200]) / T).softmax(1).detach()
    s = sikhao(net(12), lambda n: T * T * F.kl_div(
        (n(X[:1200]) / T).log_softmax(1), naram, reduction="batchmean"))
    ok = (s(X[1200:]).argmax(1) == y[1200:]).float().mean()
    print(f"T={T:>4}: doosra sabse bada chance "
          f"{naram.topk(2).values[:, 1].mean():.0%}, test {ok:.0%}")
```
T bada to doosre options bhi dikhne lagte hain. Yahan score mein farak chhota hai. Apne data par 2-3 value naap kar chuno.
### Q75.5
1. Bade model ki sharton mein dekho ki aisa karna allowed hai.
2. 50,000 asli ticket lo, private cheezein hatao.
3. Bade model se label aur, mile to, chance banwao. 500 insaan se jaancho.
4. Chhota model sikhao (LoRA, ya simple classifier bhi try karo).
5. Alag test set par dono ko milao, har label ka score alag.
6. Live: chhota model pehle, jahan uska chance kam ho wahan bada model. Har hafte namuna jaancho.
### Q76.1
```python
def latency_theek(purana, naya, had=1.2):
    p95 = lambda t: sorted(t)[int(len(t) * 0.95) - 1]
    a, b = p95(purana), p95(naya)
    if b > a * had:
        raise ValueError(f"p95 {a} se {b} ms ho gaya")
    return f"theek: p95 {a} -> {b} ms"

purana = list(range(200, 300))
print(latency_theek(purana, [t + 20 for t in purana]))
try:
    latency_theek(purana, [t * 2 for t in purana])
except ValueError as e:
    print("ROKA:", e)
```
### Q76.2
```python
def kab_ruka(val_losses, sabar=3):
    best, best_ep = float("inf"), 0
    for ep, v in enumerate(val_losses, 1):
        if v < best:
            best, best_ep = v, ep
        elif ep - best_ep >= sabar:
            return f"epoch {ep} par ruka, checkpoint epoch {best_ep}"
    return f"poora chala, checkpoint epoch {best_ep}"

print(kab_ruka([.9, .7, .6, .62, .61, .65, .7]))
print(kab_ruka([.9, .8, .7]))
```
### Q76.3
```python
import hashlib

def model_chuno(user, percent=5):
    n = int(hashlib.sha256(user.encode()).hexdigest(), 16) % 100
    return "label-v3" if n < percent else "label-v1"

log = [model_chuno(f"user-{i}") for i in range(10_000)]
print(f"naya model: {log.count('label-v3') / 100:.1f}% users")
print("riya hamesha:", {model_chuno("riya") for _ in range(20)})
```
Hash se ek user hamesha ek hi taraf. Ise **canary** kehte hain. 5% theek chale to 25, phir 100.
### Q76.4
Purana adapter naye base par mat lagao, weights alag hain. Kadam: (1) purana base aur adapter chalte rehne do. (2) naye base ko **bina** fine-tuning ke test karo, ho sakta hai ab zaroorat hi na ho. (3) zaroorat ho to usi saaf data se naya adapter sikhao. (4) poora eval aur gate. (5) canary, phir badlo. Isliye data aur training ka code sambhal kar rakhna adapter se bhi zyada zaroori hai.
### Q76.5
```python
def api(req, tok=1500, rate=200):
    return req * tok * rate / 1_000_000

def apna(ghante, gpu=150, training=9_000, mahine=6):
    return gpu * ghante * 30 + training / mahine

for ghante in (24, 8):
    k = apna(ghante)
    print(f"{ghante} ghante: {k:,.0f} rupaye, "
          f"break-even {k / api(1):,.0f} req/mahina")
```
Break-even teen guna neeche aa gaya. Shart: saari requests un 8 ghanton mein aa sakein (jaise raat ka batch), aur ek GPU itna jhel sake.
### R13.1
- Roz badalta menu: tool ya RAG, facts badalte hain.
- Wahi JSON format hazaaron baar: pehle structured output aur prompt, phir bhi kami ho to fine-tuning.
- Ek baar ka anuvaad: prompt.
- Kanoon ki poori bhasha: continued pre-training, phir instruction tuning. Facts ke liye saath mein RAG.
### R13.2
`<eos>` par loss nahi to model rukna nahi seekhega, `max_tokens` tak likhta rahega. Sawaal par loss ginein to mehnat user ke sawaal likhna seekhne mein jaati hai aur model khud agla sawaal likhne lag sakta hai.
### R13.3
LoRA: `10 x 1000 + 500 x 10` = 15,000. Full: 5,00,000. Yaani 3%.
### R13.4
- SFT: sawaal aur ideal jawab.
- Reward model: sawaal, chosen, rejected.
- DPO: wahi teen, par seedha LLM par.
- GRPO: sawaal aur ek jaanchne wala program.
### R13.5
25 sawaal mein 72% matlab 18, 80% matlab 20. Sirf **do** sawaal ka farak, tukka ho sakta hai. Kahunga: 200 sawaal ka set banate hain, wahi dono par chalate hain, regression aur safety dekhte hain, phir 5% users par canary.
### R13.6
```python
import re

def shabd(q):
    return frozenset(re.findall(r"\w+", q.lower()))

def jhund(rows, had=0.6):
    g = []                                  # har jhund = milte sawaal
    for r in rows:
        saath = [x for x in g if any(
            len(shabd(r[0]) & shabd(m[0])) /
            len(shabd(r[0]) | shabd(m[0])) >= had for m in x)]
        g = [x for x in g if x not in saath]
        g.append(sum(saath, []) + [r])      # jode wale jhund mila do
    return g

rows = [("order kab aayega", "d"), ("app band hai", "t"),
        ("order kab aayega bhai", "d"), ("refund do", "r"),
        ("app band hai kya", "t")]
g = sorted(jhund(rows), key=len, reverse=True)
test, train = g[-1], sum(g[:-1], [])
print("train:", [q for q, _ in train])
print("test :", [q for q, _ in test])
```
Poora jhund ek hi taraf jaata hai, isliye milte-julte sawaal kabhi alag nahi hote.
### R13.7
- Reward hacking: support bot ka reward "ticket jaldi band ho". Bot bina hal kiye ticket band karne lagta hai.
- Sycophancy: user kehta hai "mera code bilkul sahi hai na?" aur model bug dekh kar bhi "haan, badhiya" bolta hai.

Apna koi bhi example theek hai, bas dikhna chahiye ki number ya khushi badhi, asli kaam nahi.
### R13.8
Dono alag base se nikle honge (ya alag random shuruaat se). Dono ne wahi kaam alag jagah rakha, isliye average mein sab gaddmadd. Merge sirf ek hi base ke bachchon ka.
### P13
```ml
import json
from pathlib import Path
from peft import LoraConfig, PeftModel, get_peft_model
from sft import *

DH = "jawab : ji {f} ."
VAAKYA = {"{n} ko": "{f} pasand hai .", "{n} roz": "{f} khata hai ."}

# 1. gandi JSONL banao, phir saaf karo
kachcha = [{"naam": n, "jawab": SACH[n]} for n in LOG]
kachcha += [{"naam": "riya", "jawab": SACH["riya"]},
            {"naam": "aman", "jawab": ""},
            {"naam": "sonu", "jawab": "baingan"}]
Path("data.jsonl").write_text("\n".join(map(json.dumps, kachcha)))

def saaf(path):
    bache, wajah = [], {}
    for line in Path(path).read_text().splitlines():
        r = json.loads(line)
        w = ("khaali" if not r["jawab"] else
             "galat" if r["jawab"] != SACH.get(r["naam"]) else
             "dohra" if r["naam"] in bache else None)
        if w:
            wajah[w] = wajah.get(w, 0) + 1
        else:
            bache.append(r["naam"])
    return bache, wajah, len(kachcha)

log, wajah, kul = saaf("data.jsonl")
print(f"data: {kul} rows aaye, {len(log)} bache {wajah}")

# 2. baanto, aur leakage jaancho
train, val, test = log[:12], log[12:14], log[14:]
assert not set(train + val) & set(test), "leakage!"

def purana_kaam(m):
    ok = [likho(m, q.format(n=n)).startswith(a.format(f=SACH[n]))
          for n in test for q, a in VAAKYA.items()]
    return sum(ok) / len(ok)

def eval_karo(m):
    return {"naya": exam(m, test, DH), "purana": purana_kaam(m)}

def yaad_row(n, q, a):
    ids = enc(q.format(n=n) + " " + a.format(f=SACH[n]) + " <eos>")
    return ids, ids

# 3. pehle ka number
score = {"base": eval_karo(base_model())}

# 4. LoRA se SFT, thoda purana bhi
torch.manual_seed(0)
m = get_peft_model(base_model(), LoraConfig(
    r=4, lora_alpha=8, target_modules="all-linear",
    task_type="CAUSAL_LM"))
rows = [row(n, DH) for n in train]
rows += [yaad_row(n, q, a) for n in train for q, a in VAAKYA.items()]
sft(m, rows, [row(n, DH) for n in val], epochs=20, lr=1e-2,
    chhapo=False)

# 5. baad ka number
score["adapter"] = eval_karo(m)
print("         | naya kaam | purana kaam")
for k, s in score.items():
    print(f"{k:<8} | {s['naya']:>9.0%} | {s['purana']:>11.0%}")

# 6. gate, save, load, seva, rollback
live, itihas = "base", []
b, a = score["base"], score["adapter"]
if a["naya"] >= b["naya"] + 0.1 and a["purana"] >= b["purana"] - 0.02:
    m.save_pretrained("andaaz-v1")
    itihas.append(live)
    live = "andaaz-v1"
print("gate:", f"LIVE {live}" if itihas else "ROKA, base hi rahega")

def seva(live, naam):
    model = base_model()                      # asli mein disk se
    if live != "base":
        model = PeftModel.from_pretrained(model, live)
    return likho(model.eval(), sawaal(naam))

print("seva:", seva(live, "mohan"))
assert seva(live, "mohan") == likho(m, sawaal("mohan"))
if itihas:
    live = itihas.pop()
print("rollback:", live, "|", seva(live, "mohan"))
```
Dhyan do: `assert` se humne pakka kiya ki disk se load hua adapter wahi jawab deta hai jo training ke baad deta tha. Purana kaam **test ke logon** par naapa, jo replay mein nahi the.

Extra challenge ke liye Chapter 74 ka `dpo` function lo: chosen `row(n, DH)`, rejected `row(n, "jawab : {f} .")`, saath mein thoda SFT loss, phir `eval_karo` dobara.
