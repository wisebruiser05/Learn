# Part 2: LLM ka dimaag

## 5. LLM aur Transformer: agla shabd batao

### Kahani
Dost bolta hai "Chaanda mama door ..." aur tum turant bolte ho "ke!" Tumne yeh itni baar suna hai ki agla shabd khud aa jaata hai. **LLM** bhi yahi khel khelta hai, bas usne karodon pages padhe hain.

### Matlab kya hai
- **LLM** (Large Language Model) = program jo text dekh kar **agla tukda** batata hai. Phir usse agla, phir usse agla.
- **Training** = bahut saara text padh kar pattern seekhna.
- **Transformer** = LLM ke andar ki banawat.
- **Attention** = har shabd doosre shabdon ko dekhta hai aur tay karta hai ki kaun zaroori hai.

"Riya ne **seb** khaya kyunki **woh** meetha tha." Yahan "woh" kaun hai? Attention "woh" ko "seb" se jodta hai, Riya se nahi.

### Code
Ek bahut chhota "agla shabd" model banate hain. Yeh sirf pichhla ek shabd dekhta hai:

```python
from collections import Counter, defaultdict

kitaab = """billi doodh peeti hai . billi so rahi hai .
kutta doodh peeta hai . billi doodh peeti hai ."""

agla = defaultdict(Counter)
shabd = kitaab.split()
for a, b in zip(shabd, shabd[1:]):
    agla[a][b] += 1

print("billi ke baad:", dict(agla["billi"]))

def likho(shuru, kitne):
    text = [shuru]
    for _ in range(kitne):
        text.append(agla[text[-1]].most_common(1)[0][0])
    return " ".join(text)

print(likho("billi", 4))
print(likho("kutta", 4))
```

Ab attention ka chhota hisaab. "woh" kis shabd par dhyan de?

```python
import numpy as np

shabd = ["Riya", "seb", "khaya"]
# har shabd ke 2 number: [insaan jaisa, khaane jaisa]
chaabi = np.array([[1.0, 0.0], [0.0, 1.0], [0.2, 0.4]])
woh = np.array([0.1, 2.0])        # "woh meetha tha": khaana dhoondo

score = chaabi @ woh
dhyan = np.exp(score) / np.exp(score).sum()
for s, d in zip(shabd, dhyan):
    print(f"{s:<6} {d:.0%}")
```

### Line by line
- Pehle model ne gina ki kis shabd ke baad kya aata hai. Yahi uski training thi.
- `likho` baar-baar agla shabd jodta hai. Asli LLM bhi ek-ek tukda karke likhta hai.
- Dekho: "kutta doodh **peeti** hai"! Galat hai, kyunki model ne sirf `doodh` dekha, `kutta` bhool gaya.
- Attention isi ka ilaaj hai: sabhi purane shabd dekho aur zaroori ko zyada number do.
- `@` har shabd ka score nikalta hai. Agli line score ko percent mein badalti hai. Ise **softmax** kehte hain.
- Yeh numbers humne haath se diye. Asli model inhe training mein khud seekhta hai.

### Galti mat karna
LLM koi sach ki kitaab nahi hai. Woh **sambhav** agla tukda batata hai. Isliye kabhi-kabhi poore bharose se galat bolta hai. Ise **hallucination** kehte hain.

### Yaad rakho
LLM = agla tukda batane ki machine. Attention = kis par dhyan dena hai.

### Practice
Q5.1 `kitaab` mein ek nayi line jodo aur dekho ki `likho` ka jawab kaise badalta hai.
Q5.2 Model ne "kutta peeti" kyun likha? Apne shabdon mein batao.
Q5.3 Model ko pichhle **do** shabd dekhna sikhao, taaki "kutta doodh peeta" sahi aaye.
Q5.4 "Paani garam tha isliye Aman ne use chhoda." Yahan "use" ka dhyan kis shabd par hona chahiye?

## 6. Tokens: text ke tukde

### Kahani
Maa roti ke chhote tukde karke bachche ko khilati hai. LLM bhi poora text ek saath nahi khaata. Pehle text ke tukde hote hain. Har tukda ek **token** hai.

### Matlab kya hai
- **Token** = text ka chhota tukda. Poora shabd, aadha shabd ya sirf ek nishaan.
- **Tokenizer** = tukde karne wala program.
- Har token ka ek number hota hai. Model sirf number dekhta hai.
- Alag model ka tokenizer alag hota hai, isliye ginti bhi alag aati hai.

### Code
`tiktoken` OpenAI ka tokenizer hai. Pehli baar yeh internet se ek file laata hai:

```python
import tiktoken

t = tiktoken.get_encoding("o200k_base")

for text in ["Hello world", "Namaste duniya", "नमस्ते दुनिया"]:
    numbers = t.encode(text)
    print(f"{len(text)} akshar, {len(numbers)} tokens", numbers)

tukde = [t.decode([n]) for n in t.encode("Namaste duniya")]
print(tukde)
print(t.decode(t.encode("wapas wahi text")))
```

### Line by line
- `encode` text ko numbers mein badalta hai, `decode` wapas text mein.
- English ke aam shabd aksar ek hi token hote hain. Doosri bhashaon mein tukde zyada ho sakte hain.
- Tukdon mein space bhi shamil hota hai.

### Galti mat karna
"1 shabd = 1 token" mat maano. English mein ek andaza hai: 1 token lagbhag 4 akshar. Sahi ginti ke liye usi model ka tokenizer ya uski API use karo.

### Yaad rakho
Model shabd nahi, tokens padhta hai. Paisa aur jagah bhi tokens mein gini jaati hai.

### Practice
Q6.1 Apna naam, "strawberry" aur "123456789" ke tokens dekho.
Q6.2 LLM se poocho "strawberry mein kitne r hain" to kabhi galti kyun hoti hai?
Q6.3 `ginti(text)` banao jo tokens aur "akshar per token" dono de.
Q6.4 Ek hi baat English aur Hinglish mein likho. Kiske tokens zyada hain?

## 7. Context window: model ki mez

### Kahani
Tumhari padhai ki mez chhoti hai. Us par 5 kitaabein hi aati hain. Chhathi rakhni ho to ek hatani padegi. Model ki mez ko **context window** kehte hain.

### Matlab kya hai
- **Context window** = ek request mein model zyada se zyada kitne tokens sambhal sakta hai.
- Isme sab aata hai: tumhare niyam, purani baatein, tools ke jawab **aur** model ka jawab.
- Model ko pichhli request yaad nahi rehti. Har baar poori baatcheet dobara bhejni padti hai.
- Badi mez hamesha behtar nahi. Bahut saamaan mein zaroori cheez chhup bhi sakti hai.

### Code
Purani baatein hata kar mez saaf rakhte hain, par niyam (system message) kabhi nahi hatate:

```python
def ginti(m):
    return len(m["content"].split())     # aasaani ke liye 1 shabd = 1

def mez_saaf(messages, had):
    niyam, baatein = messages[0], messages[1:]
    bacha = had - ginti(niyam)
    rakho = []
    for m in reversed(baatein):          # nayi se purani
        if ginti(m) > bacha:
            break
        rakho.insert(0, m)
        bacha -= ginti(m)
    return [niyam] + rakho

chat = [
    {"role": "system", "content": "Tum madadgar ho"},
    {"role": "user", "content": "Mera naam Riya hai"},
    {"role": "assistant", "content": "Namaste Riya"},
    {"role": "user", "content": "Mujhe ek kahani sunao"},
    {"role": "assistant", "content": "Ek tha raja"},
    {"role": "user", "content": "Mera naam kya hai"},
]
for m in mez_saaf(chat, had=12):
    print(m["role"], "|", m["content"])
```

### Line by line
- Har message mein `role` hai: `system` (niyam), `user` (tum), `assistant` (model).
- Hum aakhir se shuru karte hain, kyunki nayi baat zyada zaroori hoti hai.
- Jagah khatam to ruk jao.
- Ab dekho: "Mera naam Riya hai" hat gaya! Model naam nahi bata payega. Part 6 (yaaddasht) isi ko theek karega.

### Galti mat karna
Jawab ke liye jagah chhodna mat bhoolo. Mez poori bhar di to model ka jawab beech mein kat sakta hai.

### Yaad rakho
Model ko sirf wahi pata hai jo abhi mez par rakha hai.

### Practice
Q7.1 `had=20` karke chalao. Kaunse messages bache?
Q7.2 Model ko tumhara naam kal yaad kyun nahi rahega?
Q7.3 `mez_saaf` mein jawab ke liye 5 shabd ki jagah alag rakho.
Q7.4 100 page ki PDF ke ek sawaal ke liye poori PDF bhejna kyun achha nahi hai? Do kaaran.

## 8. Token ka bill

### Kahani
Auto mein meter chalta hai. Jitna door, utna paisa. LLM ka meter tokens par chalta hai. Aur jaate waqt ka rate alag, laute waqt ka alag!

### Matlab kya hai
- **Input tokens** = jo tumne bheja. **Output tokens** = jo model ne likha.
- Rate aksar **10 lakh (1 million) tokens** par likha hota hai.
- Output ka rate aam taur par input se zyada hota hai.
- Bade model mehange, chhote model saste.
- **Prompt caching** = har baar wahi lamba hissa bhejo to kai companies us par kam paisa leti hain.

Rate badalte rehte hain. Isliye yahan **nakli rate** hain. Asli rate har company ke pricing page par dekho.

### Code
```python
RATE = {   # nakli rate: (input, output) rupaye per 10 lakh tokens
    "chhota": (100, 400),
    "bada": (500, 2500),
}

def bill(model, inp, out):
    r_in, r_out = RATE[model]
    return (inp * r_in + out * r_out) / 1_000_000

for model in RATE:
    ek = bill(model, 2_000, 500)
    print(f"{model:<7} ek sawaal {ek:.2f}, 10,000 sawaal {ek*10000:.0f}")

# baatcheet lambi hoti hai to purani baatein bhi dobara jaati hain
kul, history = 0, 0
for chakkar in range(1, 6):
    history += 200                      # naya sawaal
    kul += bill("bada", history, 300)
    history += 300                      # model ka jawab
    print(f"chakkar {chakkar}: input {history - 300}, kul {kul:.2f}")
```

### Line by line
- Formula seedha hai: tokens guna rate, phir 10 lakh se bhaag.
- Neeche wala loop asli khatra dikhata hai: har chakkar mein **poori history** dobara jaati hai, isliye input badhta jaata hai.
- Agent mein kai chakkar hote hain, isliye uska bill jaldi badhta hai.

### Galti mat karna
Sirf "sabse sasta model" mat chuno. Sasta model teen baar galat kare to mehanga pad jaata hai. **Sahi jawab ka kharcha** dekho.

### Yaad rakho
Kharcha = input + output. Chakkar badhe, bill badha.

### Practice
Q8.1 "bada" model par 5,000 input aur 1,000 output ka bill nikalo.
Q8.2 100 rupaye mein "chhota" model se (2,000 in, 500 out) kitne sawaal ho sakte hain?
Q8.3 `sasta(inp, out)` banao jo sabse kam bill wala model bataye.
Q8.4 Agent ka bill kam karne ke 3 tareeke likho.
Q8.5 Do companies ke pricing page kholo aur unke chhote model ke input-output rate ek table mein likho.

## 9. Temperature aur Top-p: kitna masti

### Kahani
Roz tiffin mein kya le jaoge? **Seedha** bachcha har baar paratha. **Masti wala** kabhi noodles, kabhi pasta, kabhi kuch ajeeb. Temperature model ki masti ka button hai.

### Matlab kya hai
- Model har agle token ko ek **chance** deta hai, jaise paratha 60%, idli 30%.
- **Temperature** kam (0 ke paas) = lagbhag hamesha sabse upar wala. Zyada = kam chance walon ko bhi mauka.
- **Top-p** = upar se chunte jao jab tak chance ka jod `p` na ho jaye. Baaki sab bahar.

### Code
Yeh asli hisaab hai, wahi jo model ke andar hota hai:

```python
import numpy as np

khaana = ["paratha", "idli", "noodles", "karela"]
score = np.array([3.0, 2.2, 1.5, -1.0])      # model ke kachche number

def chance(score, temperature):
    x = np.exp(score / temperature)
    return x / x.sum()

def top_p(p, had):
    order = np.argsort(p)[::-1]
    jod = np.cumsum(p[order])
    rakho = order[: np.searchsorted(jod, had) + 1]
    naya = np.zeros_like(p)
    naya[rakho] = p[rakho]
    return naya / naya.sum()

for t in (0.2, 1.0, 2.0):
    print(f"temp {t}:", [f"{k} {c:.0%}" for k, c in
                         zip(khaana, chance(score, t))])

p = chance(score, 1.0)
print("top-p 0.8:", [f"{k} {c:.0%}" for k, c in
                     zip(khaana, top_p(p, 0.8))])
rng = np.random.default_rng(7)
print(rng.choice(khaana, 6, p=chance(score, 2.0)))
```

### Line by line
- `score / temperature`: chhote number se bhaag do to farak bada ho jaata hai. Isliye 0.2 par paratha hi jeetega.
- `cumsum` upar se jod lagata jaata hai. 0.8 poora hote hi baaki kat gaye.
- `rng.choice` chance ke hisaab se chitthi nikaalta hai.

| Kaam | Temperature |
|---|---|
| Data nikalna, code, tool chunna | kam |
| Kahani, naam sochna | zyada |

### Galti mat karna
Temperature 0 matlab "hamesha sach" nahi hai. Woh bas sabse sambhav jawab hai, aur sambhav bhi galat ho sakta hai. Kuch naye reasoning models yeh button dete hi nahi, isliye docs dekho.

### Yaad rakho
Temperature = masti kitni. Top-p = list kitni lambi. Ek waqt par ek hi ko badlo.

### Practice
Q9.1 `temperature=0.1` aur `5.0` par chance nikalo. Kya dikha?
Q9.2 Hisaab wale agent ke liye kaunsa temperature loge aur kyun?
Q9.3 `top_p(p, 0.5)` ka jawab pehle socho, phir chala kar dekho.
Q9.4 **Top-k** banao: sirf upar ke `k` option rakho.
Q9.5 `temperature=0` se yeh code tootega. Kyun, aur kaise bachoge?

## 10. Penalty, stop aur max length

### Kahani
Dada ji ek hi kissa baar-baar sunate hain. Dadi bolti hain "yeh suna chuke ho!" (**penalty**). Khaana lagte hi kissa band (**stop**). Aur 5 minute se zyada nahi (**max length**).

### Matlab kya hai
- **Frequency penalty** = token jitni baar aaya, utna zyada number kaato.
- **Presence penalty** = ek baar bhi aa gaya to ek tay number kaato.
- **Stop sequence** = yeh text aaye to likhna band.
- **Max tokens** = zyada se zyada itne tokens.

### Code
```python
from collections import Counter

score = {"aam": 3.0, "kela": 2.6, "seb": 2.0, "END": 1.0}

def likho(freq=0.0, pres=0.0, stop=None, max_tokens=6):
    likha = []
    while len(likha) < max_tokens:
        gina = Counter(likha)
        naya = {w: s - freq * gina[w] - pres * (gina[w] > 0)
                for w, s in score.items()}
        w = max(naya, key=naya.get)
        if w == stop:
            return likha, "stop"
        likha.append(w)
    return likha, "length"

print(likho())
print(likho(freq=0.5))
print(likho(pres=1.5))
print(likho(freq=1.0, stop="END", max_tokens=20))
```

### Line by line
- Bina penalty model "aam aam aam" par atak gaya.
- `freq` har baar thoda aur kaatta hai. `pres` sirf ek baar.
- Aakhri cheez batati hai model **kyun ruka**. Asli APIs bhi yeh batati hain. `length` matlab jawab beech mein kata hai.

### Galti mat karna
Rukne ka kaaran dekhe bina jawab use mat karo. `length` par ruka JSON aadha hoga aur `json.loads` error dega.

### Yaad rakho
Penalty = dohrana band. Stop = kahan rukna. Max = zyada se zyada kitna.

### Practice
Q10.1 Frequency aur presence penalty ka farak ek line mein batao.
Q10.2 `max_tokens=3` ke saath chalao. Rukne ka kaaran kya aaya?
Q10.3 Code likhwate waqt zyada frequency penalty kyun nuksaan kar sakti hai?
Q10.4 `jawab_poora(kaaran)` banao jo `length` par ValueError uthaye.

## 11. Open aur Closed models

### Kahani
Ek dukaan ki mithai ki **recipe tumhe mil jaati hai**. Ghar par bana lo, cheeni kam kar lo. Doosri dukaan sirf mithai bechti hai, recipe raaz hai. Dono achhi ho sakti hain.

### Matlab kya hai
- **Weights** = model ke seekhe hue karodon number.
- **Open weight** = weights download kar sakte ho, jaise Llama, Mistral, Qwen, Gemma.
- **Closed weight** = sirf API se use karo, jaise GPT, Claude, Gemini.
- **Licence** = kya karne ki ijaazat hai. Open weight ka matlab "sab kuch free" nahi hai.

| Baat | Open weight | Closed weight |
|---|---|---|
| Kahan chalta hai | tumhare computer par | company ke server par |
| Data | tumhare paas rehta hai | company ko jaata hai |
| Kharcha | machine aur bijli | har token |
| Badalna | fine-tune kar sakte ho | sirf jitna company de |
| Mehnat | tum sambhalo | company sambhale |

### Code
Model kitni memory lega? Hisaab: kitne number guna ek number ki jagah.

```python
def memory_gb(parameters_arab, bits):
    bytes_ = parameters_arab * 1_000_000_000 * bits / 8
    return bytes_ / 1_000_000_000

for naam, arab in [("chhota", 1), ("beech", 8), ("bada", 70)]:
    row = [f"{b}-bit {memory_gb(arab, b):.1f} GB" for b in (16, 8, 4)]
    print(f"{naam:<7}", " | ".join(row))

def chuno(data_raaz, ram_gb):
    if not data_raaz:
        return "closed API ya open, dono test karo"
    if memory_gb(8, 4) * 1.2 < ram_gb:
        return "apne computer par 8B open model"
    return "chhota open model, ya apna private server"

print(chuno(True, 16))
print(chuno(True, 4))
```

Apne computer par open model chalane ka aasaan tool **Ollama** hai:

```sh norun
ollama run <model-ka-naam>
```

### Line by line
- 1 arab = 1 billion (1B). "8B model" matlab 8 arab number.
- Kam bits mein rakhne ko **quantization** kehte hain. Jagah kam, samajh thodi kam.
- `* 1.2` thodi extra jagah hai, kyunki chalte waqt bhi memory lagti hai.

### Galti mat karna
"Open weight" aur "open source" ek nahi hain. Aksar training ka data aur code nahi diya jaata. Business mein use se pehle licence padho.

### Yaad rakho
Open = recipe haath mein, mehnat bhi haath mein. Closed = taiyaar mithai, har baar paisa.

### Practice
Q11.1 13B model 4-bit mein kitni memory lega?
Q11.2 Hospital ke patients ka data hai. Kaunsa rasta sochoge aur kyun?
Q11.3 Do open model ke licence page dhoondo. Business mein use allowed hai?
Q11.4 `chalega(arab, bits, ram)` banao jo `True` ya `False` de.

## 12. Streaming: jawab tapak-tapak kar

### Kahani
Pizza banne tak 20 minute khaali baitho, ya golgappe wala ek-ek karke deta jaye? Khaana wahi, par golgappe mein intezaar nahi lagta. **Streaming** golgappe wala tareeka hai.

### Matlab kya hai
- **Unstreamed** = poora jawab ban kar ek saath aaye.
- **Streamed** = tokens bante hi aate jayein.
- Streaming se kul time kam nahi hota, **pehla shabd** jaldi dikhta hai.

### Code
Nakli model `yield` se tukde deta hai (Python book, generators):

```python
import time

def nakli_stream():
    for tukda in ["Ek ", "tha ", "raja. ", "Uski ", "ek ", "rani."]:
        time.sleep(0.05)
        yield tukda

shuru = time.perf_counter()
poora, pehla = "", None
for tukda in nakli_stream():
    if pehla is None:
        pehla = time.perf_counter() - shuru
    print(tukda, end="", flush=True)
    poora += tukda
kul = time.perf_counter() - shuru

print()
print("Pehla shabd kul time ke pehle aadhe mein aaya:", pehla < kul / 2)
print("Poora jawab:", len(poora.split()), "shabd")
```

FastAPI se stream bhejna:

```python app
from fastapi import FastAPI
from fastapi.responses import StreamingResponse

app = FastAPI()

def tukde():
    for t in ["Namaste ", "Riya, ", "kaise ho?"]:
        yield t

@app.get("/chat")
def chat():
    return StreamingResponse(tukde(), media_type="text/plain")
```

```try
GET /chat
```

### Line by line
- `flush=True` se shabd turant screen par aata hai.
- `poora += tukda` zaroori hai, kyunki history mein poora jawab rakhna hai.
- `StreamingResponse` generator ke tukde ek-ek karke bhejta hai.

### Galti mat karna
Streaming ke beech aadhe JSON ko `json.loads` mat karo. Poora aane do, phir kholo.

### Yaad rakho
Insaan padh raha hai to stream. Program padh raha hai to aksar poora jawab aasaan.

### Practice
Q12.1 Chatbot aur raat ko chalne wali report: kisme streaming chahiye?
Q12.2 `nakli_stream` ko badlo ki 3 tukdon ke baad ruk jaye, aur batao kitna mila.
Q12.3 Stream ke tukdon ko jod kar **poore vaakya** aane par hi print karo.
Q12.4 Beech mein net kat gaya. Aadhe jawab ka kya karoge?

## 13. Reasoning model aur Fine-tuning

### Kahani
Do bachche hain. Ek sawaal sunte hi jawab deta hai. Doosra pehle **kachche page** par hisaab karta hai. Aasaan sawaal par pehla theek hai. Mushkil sawaal par doosra.

Aur sikhane ke bhi do tareeke hain: har baar **samjhana**, ya mahine bhar **coaching**.

### Matlab kya hai
- **Standard model** = seedha jawab.
- **Reasoning model** = pehle andar steps sochta hai, phir jawab. Mushkil kaam mein behtar, par zyada tokens aur time.
- **Prompt engineering** = achhe se samjhana. Sasta aur turant.
- **Fine-tuning** = apne examples se model ko aur training dena.

| Zaroorat | Kya karo |
|---|---|
| Saaf kaam samjhana | prompt |
| Naye facts dena | RAG (Chapter 15) |
| Khaas andaaz har baar | bahut examples ho to fine-tuning |
| Lamba hisaab, planning | reasoning model |

### Code
Fine-tuning ke liye examples ki file banti hai. Har line ek JSON hai, ise **JSONL** kehte hain. (Sahi dhaancha company ke docs mein dekho.)

```python
import json

examples = [
    ("Order kab aayega?", "Namaste! Order number batayein."),
    ("Paise wapas chahiye", "Namaste! Order number batayein."),
    ("Order kab aayega?", "Kal."),
]

def taiyaar(examples):
    dekha, lines = set(), []
    for sawaal, jawab in examples:
        if sawaal in dekha:
            print("Do alag jawab, hataya:", sawaal, "->", jawab)
            continue
        dekha.add(sawaal)
        lines.append(json.dumps({"messages": [
            {"role": "user", "content": sawaal},
            {"role": "assistant", "content": jawab}]}))
    return lines

def model_chuno(kaam):
    mushkil = {"plan", "ganit", "debug"}
    return "reasoning" if kaam in mushkil else "standard"

print(len(taiyaar(examples)), "lines taiyaar")
print(model_chuno("debug"), model_chuno("anuvaad"))
```

### Line by line
- Ek hi sawaal ke do alag andaaz model ko confuse karte hain, isliye ek hataya.
- `model_chuno` ek chhota **router** hai: kaam dekh kar model chuno. Paisa bachta hai.

### Galti mat karna
Naye facts sikhane ke liye fine-tuning mat karo. Kal rate badla to phir training? Facts ke liye RAG use karo.

### Yaad rakho
Pehle prompt. Phir RAG. Fine-tuning sabse aakhir mein.

### Practice
Q13.1 Batao kya use karoge: (a) company ki chhutti ki list, (b) hamesha kavita jaisa andaaz, (c) shatranj ki chaal.
Q13.2 `model_chuno` mein teesra option jodo: bahut chhote kaam ke liye "chhota".
Q13.3 50 lines ki JSONL mein kaise check karoge ki har line sahi JSON hai?
Q13.4 Reasoning model har kaam ke liye kyun nahi?

## 14. Embeddings: matlab ka pata

### Kahani
Library mein ek jaisi kitaabein paas-paas rakhi hoti hain. Cricket ke paas football, door kahin khaana banane ki. **Embedding** har text ko aisi hi ek jagah de deta hai. Paas = matlab milta hai.

### Matlab kya hai
- **Embedding** = text ke matlab ko numbers ki list mein badalna.
- **Vector** = wahi numbers ki list.
- **Cosine similarity** = do vectors kitne ek disha mein hain. 1 ke paas = bahut milte-julte.
- **Vector search** = sawaal ke sabse paas wale text dhoondna.

### Code
Yeh asli chhota model hai, tumhare computer par chalta hai. Pehli baar download hota hai. Yeh English ka model hai, isliye text English mein:

```python
import numpy as np
from fastembed import TextEmbedding

model = TextEmbedding("BAAI/bge-small-en-v1.5")

texts = ["How do I reset my password?",
         "The recipe needs two eggs",
         "Our shop opens at nine"]
vectors = np.array(list(model.embed(texts)))
print("Kitne numbers:", vectors.shape)

def dhoondo(sawaal, k=2):
    q = np.array(list(model.embed([sawaal])))[0]
    score = vectors @ q
    order = np.argsort(score)[::-1][:k]
    return [(round(float(score[i]), 2), texts[i]) for i in order]

for s in dhoondo("I forgot my login code"):
    print(s)
```

### Line by line
- Har text ke 384 numbers bane.
- "forgot login code" aur "reset password" mein ek bhi bada shabd same nahi hai, phir bhi mil gaya!
- Is model ke vectors ki lambai 1 hoti hai, isliye `@` hi cosine similarity de deta hai.

### Galti mat karna
Do alag models ke vectors ko aapas mein mat naapo. Har model ki library ka naksha alag hai. Model badla to saare text dobara embed karo.

### Yaad rakho
Text ko numbers mein badlo, phir paas wale dhoondo.

### Practice
Q14.1 3 aur text jodo aur "What time do you close?" dhoondo.
Q14.2 `similarity(a, b)` banao jo kisi bhi do vectors ki cosine similarity de.
Q14.3 Shabd wali search (`in`) aur vector search mein farak ek example se dikhao.
Q14.4 "Order number 48213" dhoondne ke liye vector search kyun kamzor hai?

## 15. RAG: kitaab khol kar jawab

### Kahani
Do exam hain. Ek mein yaad se likhna hai. Doosre mein **kitaab khol sakte ho**. Sahi page dhoondo, padho, jawab likho. **RAG** model ko open-book exam deta hai.

### Matlab kya hai
- **RAG** = Retrieval Augmented Generation. Dhoondo, jodo, phir likho.
- **Chunk** = document ka chhota tukda.
- Steps: (1) document ke chunks, (2) embeddings, (3) sawaal ke paas wale chunks dhoondo, (4) prompt mein daalo, (5) model jawab de.

### Code
```python
import numpy as np
from fastembed import TextEmbedding

DOC = """Refunds are given within 7 days of buying.
Shipping is free for orders above 500 rupees.
Support is open Monday to Friday, 9 to 6.
Gift cards cannot be returned."""

chunks = DOC.split("\n")
model = TextEmbedding("BAAI/bge-small-en-v1.5")
vec = np.array(list(model.embed(chunks)))

def dhoondo(sawaal, k=2):
    q = np.array(list(model.query_embed([sawaal])))[0]
    return [int(i) for i in np.argsort(vec @ q)[::-1][:k]]

def prompt_banao(sawaal):
    mile = dhoondo(sawaal)
    context = "\n".join(f"[{i}] {chunks[i]}" for i in mile)
    return ("Sirf neeche ke context se jawab do. Number bhi likho.\n"
            "Jawab na ho to bolo: mujhe nahi pata.\n\n"
            f"Context:\n{context}\n\nSawaal: {sawaal}")

print(prompt_banao("Can I get my money back?"))
```

### Line by line
- Yahan ek line = ek chunk. Asli document mein kuch paragraph ka chunk hota hai.
- Sahi wala chunk doosre number par aaya, pehle par nahi! Isliye ek nahi, kuch chunks lete hain (`k=2`).
- `[0]` jaisa number **source** hai. Jawab check karna aasaan ho jaata hai.
- "Mujhe nahi pata" wali line hallucination kam karti hai.
- Ab yeh prompt model ko jayega. Woh kaam Part 3 se.

### Galti mat karna
Jawab galat aaye to turant model ko dosh mat do. Pehle dekho ki sahi chunk mila bhi tha ya nahi. Zyada tar RAG ki galti dhoondne mein hoti hai.

### Yaad rakho
RAG = sahi page dhoondo, prompt mein rakho, tab jawab maango.

### Practice
Q15.1 Upar ke code se "Is delivery free?" ka prompt banao.
Q15.2 `chunk_karo(text, size, overlap)` banao jo shabdon ke tukde kare aur kuch shabd dohraye.
Q15.3 Overlap (dohrana) kyun zaroori hai?
Q15.4 `dhoondo` ko badlo: score 0.6 se kam ho to chunk mat do.
Q15.5 RAG aur fine-tuning mein se "aaj ka menu" ke liye kaunsa aur kyun?

## Revision Test 2

R2.1 Yeh sab kiske button hain: temperature, stop, max tokens? Ek-ek line mein batao.
R2.2 10 chakkar ki chat mein input tokens kyun badhte jaate hain?
R2.3 `bill` aur `mez_saaf` ko dhyan mein rakh kar batao: history kaatne se kya faayda aur kya nuksaan?
R2.4 Teen sentences ke vectors do number ke hain: a=[1,0], b=[0.9,0.1], c=[0,1]. Code se batao `a` ke paas kaun hai.
R2.5 LLM bharose se galat jawab deta hai. Iska naam aur do ilaaj batao.
R2.6 Jawab `length` par ruka. Kya karoge?

## Project 2: Apni Kitaab se Poochho

**Goal:** Ek chhota search jo tumhare notes ki file se sahi tukde dhoond kar model ke liye prompt banaye, aur kharcha bhi bataye.

**Kaise dikhega:**

```text
Sawaal: How do plants make food?
Mila: [0] Photosynthesis lets plants make food from sunlight.
Prompt tokens: 36 | Andaza kharcha: 0.0036
Sawaal: Who won the match?
Mila: kuch nahi. Model ko bulaya hi nahi.
```

**Niyam:**

- Notes `notes.txt` file se aayein, har paragraph ek chunk.
- Score kam ho to model ko mat bulao, paise bachao.
- Prompt mein source number ho.
- Tokens `tiktoken` se gino aur nakli rate se kharcha nikalo.

**Steps:**

1. File padho aur khaali line par todo.
2. `Notes` class banao: `dhoondo` aur `prompt` methods.
3. Do sawaal chalao: ek jiska jawab hai, ek jiska nahi.

**Extra challenge:** Vectors ko `.npy` file mein save karo, taaki agli baar embed na karna pade.
