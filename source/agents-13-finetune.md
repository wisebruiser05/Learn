# Part 13: Fine-tuning

## 70. Kab fine-tune karein: chitthi, kitaab ya net practice

### Kahani
Coach ke paas teen raste hain. Match se pehle Aman ko ek **chitthi** de do: "aaj dheere khelna". Ya uske haath mein pitch ki **report** de do, jise woh dekh kar khele. Ya do mahine **net practice** karao, taaki naya shot haath mein bas jaye. Chitthi aaj hi kaam karti hai. Net practice mehnat maangti hai, aur zyada karao to purana achha shot bigad bhi sakta hai.

### Matlab kya hai
Chapter 13 mein humne kaha tha: pehle prompt, phir RAG, fine-tuning aakhir mein. Ab yeh faisla theek se karna seekhte hain.

- **Prompt** = chitthi. Model wahi rehta hai, sirf nirdesh badla.
- **RAG** = report haath mein. Model wahi, par sahi jaankari saath mein (Chapter 15).
- **Fine-tuning** = net practice. Model ke weights (andar ke numbers) sach mein badalte hain.
- **Transfer learning** = ek kaam mein seekhi cheez doosre kaam mein kaam aana. Cycle aati ho to scooter jaldi aata hai. Fine-tuning isi par khada hai.
- **Full fine-tuning** = saare weights badlo. Sabse zyada memory, sabse zyada azaadi.
- **PEFT** = sirf thode se naye weights sikhao, baaki jame rahein (Chapter 73).
- **Continued pre-training** = base model ko apne field ka bahut saara kachcha text aur padhana, jaise kanoon ki lakhon lines. Koi sawaal-jawab nahi, bas agla token.
- **Instruction tuning** = "hukum aur achha jawab" ke jode dikha kar hukum maanna sikhana. Isi se base model baat karne wala model banta hai.
- **Catastrophic forgetting** = naya seekhte hue purana bhool jaana.

| Dikkat | Pehla ilaaj |
|---|---|
| Model kaam samajh hi nahi raha | saaf prompt aur 3-5 example |
| Jawab mein company ke facts nahi | RAG |
| Facts roz badalte hain | RAG ya tool, fine-tuning kabhi nahi |
| Andaaz ya format hazaaron baar ek jaisa chahiye | prompt se na bane to fine-tuning |
| Bade model ka kaam chhote saste model se karana | fine-tuning, distillation (Chapter 75) |
| Field ki poori bhasha hi ajnabi hai | continued pre-training, phir instruction tuning |

### Code
Faisla karne wala function. Har rok ek asli sawaal hai jo team ko poochna chahiye:

```python
def raasta(k):
    if not k["jaanch_set"]:
        return "ruko: pehle 50 sawaalon ka jaanch set banao"
    if k["facts_chahiye"]:
        return "RAG ya tool"
    if k["prompt_score"] >= k["target"]:
        return "prompt hi kaafi hai"
    if k["examples"] < 200:
        return "aur achhe examples jodo, tab tak few-shot prompt"
    return "fine-tune: pehle LoRA"

aam = dict(jaanch_set=True, facts_chahiye=False, target=0.95)
kaam = {
    "chhutti ki list": {**aam, "facts_chahiye": True,
                        "prompt_score": 0.4, "examples": 900},
    "email ka label": {**aam, "prompt_score": 0.97, "examples": 900},
    "report ka format": {**aam, "prompt_score": 0.81, "examples": 900},
    "kavita ka andaaz": {**aam, "prompt_score": 0.70, "examples": 30},
    "naya idea": {**aam, "jaanch_set": False},
}
for naam, k in kaam.items():
    print(f"{naam:<18} {raasta(k)}")
```

200 koi jaadui number nahi hai. Yeh hamari team ka andaza hai, tum apna rakhna.

Ab **transfer learning** ko sach mein dekho. Chhota network haath ke likhe ank (digits) pehchanta hai, aur ank page par kahin bhi khiska ho sakta hai. Pehle use 0 se 4 dikhate hain. Phir naya kaam: 5 se 9, par bahut kam photo ke saath.

```ml file=ank.py
import copy
import torch
import torch.nn.functional as F
from sklearn.datasets import load_digits

d = load_digits()
photo = torch.tensor(d.images / 16, dtype=torch.float32)
ank = torch.tensor(d.target)

def khiskao(photo, ank, baar, seed=0):
    """Har photo 14x14 ke page par kisi bhi jagah, `baar` baar."""
    g, X = torch.Generator().manual_seed(seed), []
    for p in photo.repeat(baar, 1, 1):
        r, c = torch.randint(0, 7, (2,), generator=g)
        page = torch.zeros(14, 14)
        page[r:r + 8, c:c + 8] = p
        X.append(page.flatten())
    return torch.stack(X), ank.repeat(baar)

P, N = ank < 5, ank >= 5               # purana kaam 0-4, naya 5-9
purana = khiskao(photo[P][:600], ank[P][:600], 8)
naya = khiskao(photo[N][:600], ank[N][:600], 8)
purana_test = khiskao(photo[P][600:], ank[P][600:], 1, 99)
naya_test = khiskao(photo[N][600:], ank[N][600:], 1, 99)

def network(seed=0):
    torch.manual_seed(seed)
    return torch.nn.Sequential(
        torch.nn.Linear(196, 128), torch.nn.ReLU(),
        torch.nn.Linear(128, 64), torch.nn.ReLU(),
        torch.nn.Linear(64, 10))

def nayi_aakhri(net, seed=5):
    """Purane layer rakho, sirf aakhri layer nayi lagao."""
    net = copy.deepcopy(net)
    torch.manual_seed(seed)
    net[4] = torch.nn.Linear(64, 10)
    return net

def sikhao(net, data, steps=150, lr=0.003):
    X, y = data
    opt = torch.optim.Adam(
        [p for p in net.parameters() if p.requires_grad], lr)
    for _ in range(steps):
        loss = F.cross_entropy(net(X), y)
        opt.zero_grad(); loss.backward(); opt.step()
    return net

def sahi(net, data):
    return (net(data[0]).argmax(1) == data[1]).float().mean().item()
```

```ml
from ank import *

base = sikhao(network(), purana)
print(f"base, 0-4 par: {sahi(base, purana_test):.0%}")
print("5-9 sikhane ke photo | zero se | base se")
for k in (50, 100, 200):
    thode = naya[0][:k], naya[1][:k]
    zero = sikhao(network(5), thode)
    ft = sikhao(nayi_aakhri(base), thode)
    print(f"{k:>20} | {sahi(zero, naya_test):>7.0%} | "
          f"{sahi(ft, naya_test):>7.0%}")
```

Ab **catastrophic forgetting**. Is baar wahi poora network naya kaam seekhta hai. Purane ank yaad hain?

```ml
from ank import *

def dikhao(naam, net):
    print(f"{naam:<20} 0-4: {sahi(net, purana_test):>4.0%}   "
          f"5-9: {sahi(net, naya_test):>4.0%}")

base = sikhao(network(), purana)
dikhao("base", base)
dikhao("sirf naya sikhaya", sikhao(copy.deepcopy(base), naya))

# replay: naye ke saath thoda purana bhi dohrao
k = 500
mila = (torch.cat([naya[0], purana[0][:k]]),
        torch.cat([naya[1], purana[1][:k]]))
dikhao(f"naya + {k} purane", sikhao(copy.deepcopy(base), mila))
```

### Line by line
- `raasta` mein pehla check jaanch set ka hai. Jaanch set nahi to tum kabhi nahi jaanoge ki fine-tuning se faayda hua ya nuksaan.
- `nayi_aakhri` transfer learning ka aam tareeka hai: neeche ke layer (lakeer, mod, jagah) rakho, sirf aakhri layer nayi lagao.
- Transfer wali table mein dono ko wahi photo aur utne hi step mile. Teeno line mein "base se" aage hai, kyunki lakeer aur mod pehchanna usne 0-4 se hi seekh liya tha.
- Forgetting wale output mein "sirf naya sikhaya" ki line dekho. 5-9 to aa gaye, par 0-4 bilkul 0% ho gaya!
- **Replay** ka matlab purane kaam ke kuch example naye data mein mila dena. 4800 naye photo mein sirf 500 purane milaye to kaafi kuch bach gaya, par poora nahi.
- LLM mein forgetting itni saaf nahi dikhti. Model naya format seekh leta hai aur chupke se hisaab ya Hindi mein thoda kamzor ho jaata hai. Isliye purane kaamon ka test bhi rakhna padta hai (Chapter 76).

### Galti mat karna
"Model ko hamari company ke baare mein sikhana hai" sun kar fine-tuning shuru mat karo. Facts weights mein dhundhle baithte hain, unka source nahi dikha sakte, aur kal rate badla to phir training. Company ke facts = RAG. Company ka **andaaz** = fine-tuning.

Doosri galti: prompt ko sirf ek baar try karke chhod dena. Chapter 19 ki tarah do-teen prompt naapo, phir faisla lo.

### Yaad rakho
Kya pata hona chahiye = RAG. Kaise bolna chahiye = fine-tuning. Pehle naapo, phir sikhao, aur purana dobara jaancho.

### Practice
Q70.1 In paanch mein se kahan prompt, kahan RAG, kahan fine-tuning: (a) aaj ka train time, (b) 50,000 purane ticket jaisa hi label, (c) ek baar ki chhutti ki email, (d) 200 page ki HR policy par sawaal, (e) doctor ke khaas chhote note ka format.
Q70.2 Continued pre-training aur instruction tuning ke data ki ek-ek line likho. Farak kya hai?
Q70.3 Replay mein purane photo 500 ki jagah 100 aur 2000 karke dekho. Kya badla?
Q70.4 Base ke pehle do layer jama do (freeze) aur sirf nayi aakhri layer sikhao. 100 photo par poore network se behtar hua ya nahi?
Q70.5 Ek dost kehta hai "RAG mehanga hai, fine-tune kar do, prompt chhota ho jayega". Kis haalat mein woh sahi hai?

## 71. Dataset banana: achaar ka ek kharab aam

### Kahani
Dadi achaar daalne se pehle har aam ko haath mein ghuma kar dekhti hain. Ek sada hua aam poora martabaan kharab kar deta hai. Dhone, kaatne aur chhaantne mein teen din lagte hain, masala milane mein aadha ghanta. Fine-tuning bhi aisa hi hai: zyada samay data par, kam samay training par.

### Matlab kya hai
- **Example** = ek sawaal (ya poori baatcheet) aur woh jawab jo tum model se chahte ho.
- **Label** = sahi jawab, jo insaan ne ya kisi pakke tareeke ne diya.
- **Quality** = jawab sahi hai, andaaz ek jaisa hai, aur asli users ke sawaal jaisa hai. Kam par saaf data aksar zyada par gande data se behtar hota hai.
- **JSONL** = har line ek alag JSON (Chapter 13).
- **Chat template** = woh dhaancha jisme `messages` ki list ek lambe text mein badalti hai, special tokens ke saath. Har model ka apna hota hai. Training aur use, dono mein wahi hona chahiye.
- **Dedup** = ek jaise example hatana. **Near-duplicate** = lagbhag ek jaisa, bas ek-do shabd alag.
- **Splits** = train (seekhne ka), validation (beech mein jaanchne ka), test (aakhir mein ek baar).
- **Leakage** = test ka sawaal kisi bhes mein training mein aa jaana. Exam ka paper pehle hi dekh liya to number jhoothe hain.
- **Synthetic data** = bade model se banwaye example. Sasta, par galtiyan aur ek hi andaaz bhi saath aate hain.
- **Licence aur privacy** = kya yeh data training ke liye use karne ki ijaazat hai? Kya isme kisi ka naam, phone, bimaari hai?

### Code
Kachche data se saaf data tak. Har kadam batata hai ki kitne bache:

```python file=saaf.py
import hashlib
import re

def saaf_text(t):
    return re.sub(r"\s+", " ", t).strip()

def chhupao(t):
    t = re.sub(r"[\w.]+@[\w.]+\.\w+", "<EMAIL>", t)
    return re.sub(r"\b[6-9]\d{9}\b", "<PHONE>", t)

def shabd(t):
    return set(re.findall(r"\w+", t.lower()))

def milta(a, b):
    """Jaccard: saanjhe shabd / kul shabd."""
    a, b = shabd(a), shabd(b)
    return len(a & b) / len(a | b)

def saaf_karo(rows, had=0.8):
    bache, wajah = [], {}
    for r in rows:
        r = {**r, "q": chhupao(saaf_text(r["q"])),
             "a": chhupao(saaf_text(r["a"]))}
        purana = next((b for b in bache
                       if milta(b["q"], r["q"]) >= had), None)
        if not r["q"] or not r["a"]:
            w = "khaali"
        elif purana and purana["a"] == r["a"]:
            w = "dohra"
        elif purana:
            w = "jhagda"             # wahi sawaal, alag label
            purana["shak"] = True
        else:
            bache.append(r)
            continue
        wajah[w] = wajah.get(w, 0) + 1
    return [b for b in bache if not b.get("shak")], wajah

def hissa(grahak):
    """Ek grahak ke saare example hamesha ek hi hisse mein."""
    n = int(hashlib.sha256(grahak.encode()).hexdigest(), 16) % 10
    return "test" if n == 0 else "val" if n == 1 else "train"
```

```python
from saaf import saaf_karo, hissa

rows = [
    ("g1", "Mera order kab aayega?", "delivery"),
    ("g1", "Mera  order kab aayega", "delivery"),
    ("g2", "Paise wapas chahiye, call karo 9876543210", "refund"),
    ("g3", "App khul nahi raha", "tech"),
    ("g4", "App khul nahi raha!", "refund"),
    ("g5", "", "tech"),
    ("g6", "Parcel toota mila, photo riya@mail.in se bheji", "refund"),
]
rows = [dict(grahak=g, q=q, a=a) for g, q, a in rows]
bache, wajah = saaf_karo(rows)
print(len(rows), "aaye,", len(bache), "bache. Hataye:", wajah)
for b in bache:
    print(f"  {b['a']:<9}{b['q']}")

gina = {"train": 0, "val": 0, "test": 0}
for i in range(1000):
    gina[hissa(f"grahak-{i}")] += 1
print(gina)
print("g1 hamesha:", {hissa("g1") for _ in range(50)})
```

Ab **chat template**. Wahi `messages`, par model ko asal mein kya text dikhta hai? Yahan hum chhota sa template khud likhte hain:

```ml
from tokenizers import Tokenizer, models, pre_tokenizers
from transformers import PreTrainedTokenizerFast

shabd = ["<unk>", "<|user|>", "<|bot|>", "<|end|>", "App", "band",
         "hai", "tech"]
tk = Tokenizer(models.WordLevel({w: i for i, w in enumerate(shabd)},
                                unk_token="<unk>"))
tk.pre_tokenizer = pre_tokenizers.WhitespaceSplit()
tok = PreTrainedTokenizerFast(
    tokenizer_object=tk, unk_token="<unk>", eos_token="<|end|>",
    additional_special_tokens=["<|user|>", "<|bot|>"])
tok.chat_template = (
    "{% for m in messages %}"
    "{{ '<|user|> ' if m.role == 'user' else '<|bot|> ' }}"
    "{{ m.content }} <|end|> {% endfor %}"
    "{% if add_generation_prompt %}<|bot|> {% endif %}")

chat = [{"role": "user", "content": "App band hai"},
        {"role": "assistant", "content": "tech"}]
print("training:", tok.apply_chat_template(chat, tokenize=False))
print("use mein:", tok.apply_chat_template(
    chat[:1], tokenize=False, add_generation_prompt=True))
print("ids:", tok.apply_chat_template(chat)["input_ids"])
```

Label kitne bharose ke hain? Do logon se wahi 10 ticket label karao aur milao. Sirf "kitne same" kaafi nahi, kyunki tukke se bhi milte hain. **Cohen's kappa** tukka hata kar batata hai:

```python
from collections import Counter

riya = list("RRDDTTRDTR")       # R refund, D delivery, T tech
aman = list("RRDDTRRDTD")

def kappa(a, b):
    n = len(a)
    same = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    tukka = sum(ca[k] * cb[k] for k in ca) / n**2
    return same, (same - tukka) / (1 - tukka)

same, k = kappa(riya, aman)
print(f"same {same:.0%}, kappa {k:.2f}")
print("Jin par jhagda:", [i for i in range(10) if riya[i] != aman[i]])
```

**Synthetic data** kabhi seedha mat maano. Bade model se banwao, phir wahi chhanni lagao:

```python
import json
from nakli import NakliModel
from saaf import milta

asli = ["Refund kab milega", "App band ho jata hai"]
bada = NakliModel(json.dumps([
    {"q": "Mera paisa ab tak wapas nahi aaya", "a": "refund"},
    {"q": "refund kab milega?", "a": "refund"},
    {"q": "Login karte hi app gir jata hai", "a": "tech"},
    {"q": "Aaj mausam kaisa hai", "a": "mausam"}]))
LABEL = {"refund", "delivery", "tech"}

naye = json.loads(bada([{"role": "user", "content":
    f"In jaise 4 naye ticket banao: {asli}"}])["text"])
for r in naye:
    if r["a"] not in LABEL:
        print("HATAO galat label:", r["q"])
    elif any(milta(r["q"], x) >= 0.8 for x in asli):
        print("HATAO nakal:      ", r["q"])
    else:
        print("rakho:            ", r["q"], "->", r["a"])
```

### Line by line
- `saaf_karo` ne "Mera order kab aayega" ka doosra roop pakda, jabki space aur `?` alag the. Phone aur email bhi chhup gaye.
- `jhagda` wali line par dhyan do. "App khul nahi raha" ko ek ne `tech` kaha, ek ne `refund`. Hum chup-chaap ek nahi chunte. **Dono** hataye, ab insaan dekhega.
- `hissa` grahak ke naam ke hash se faisla karta hai, random se nahi. Isliye ek grahak ke saare sawaal ek hi taraf rahte hain, aur kal naya data aaye to bhi purane test wale test mein hi rehte hain. Isse leakage rukti hai.
- Template wale output mein training text `<|end|>` par khatam hota hai, taaki model rukna bhi seekhe. Use karte waqt text `<|bot|>` par khatam hota hai, yaani "ab tum bolo". Isi ko **generation prompt** kehte hain.
- Kappa "same" se chhota aaya, kyunki teen label mein kuch to tukke se bhi milenge. Kappa kam ho to model ko dosh mat do, pehle label ke niyam saaf likho.
- Synthetic mein se aadhe hi bache. Asli kaam mein bhi har batch ka namuna insaan ko padhna chahiye.

### Galti mat karna
Pehle split karke baad mein dedup karna. Tab "order kab aayega" train mein aur "order kab aayega?" test mein baith jaata hai. Kram yaad rakho: **saaf karo, dohra hatao, phir baanto**.

Aur bina ijaazat data mat uthao. Teen sawaal likh kar rakho: data kahan se aaya, licence training ki ijaazat deta hai ya nahi, aur user ne haan kaha tha ya nahi. Kai AI companies ki sharton mein yeh bhi likha hota hai ki unke model ke jawab se kaunsa model bana sakte ho aur kaunsa nahi. Synthetic data se pehle woh shart padho.

### Yaad rakho
Model wahi banega jo data dikhayega. Saaf, bina dohraav, bina leakage, ijaazat ke saath.

### Practice
Q71.1 Ek JSONL file jaancho: har line JSON ho, `messages` ho, aakhri message `assistant` ka ho, khaali na ho. Kharab lines ke number batao.
Q71.2 Test set mein aise sawaal dhoondo jo train ke kisi sawaal se 70% se zyada milte hain.
Q71.3 1000 example mein 900 "delivery", 60 "refund", 40 "tech" hain. Kya dikkat hogi aur do ilaaj?
Q71.4 Tumhare paas hospital ki asli chat hai. Training se pehle ki paanch cheezon ki list banao.
Q71.5 Model training mein `<|bot|>` dekh kar seekha, par use karte waqt tumne `Bot:` likha. Kya hoga?

## 72. SFT: sikhane wala loop

### Kahani
Tara tabla seekhti hai. Guru ji bajate hain, Tara dohrati hai. Guru ji apne bajaye par number nahi dete, sirf **Tara** ke bajaye par dete hain. Galti par thoda sudhaar, phir dobara. Har hafte ek chhota test, aur jis din sabse achha baja us din ki recording rakh li jaati hai. Yahi SFT hai.

### Matlab kya hai
- **SFT** (Supervised Fine-Tuning) = sawaal aur sahi jawab ke jode dikha kar model ko sikhana. "Supervised" matlab sahi jawab saath mein hai.
- **Loss** = model sahi agle token se kitna door hai (Chapter 54). **Loss masking** = sawaal ke tokens par loss mat gino, sirf jawab par gino.
- **Padding** = ek batch mein sab lines barabar lambi honi chahiye, isliye chhoti ke peeche khaali token bharte hain. **Attention mask** batata hai ki kaunsa token asli hai, kaunsa khaali.
- **Learning rate** = ek baar mein weights kitna hilein. Fine-tuning mein pre-training se chhota rakhte hain, warna purana mit jaata hai.
- **Warmup** = shuru ke kuch step mein learning rate dheere-dheere badhana.
- **Epoch** = poora data ek baar dekhna. SFT mein aksar thode hi epoch lagte hain.
- **Gradient accumulation** = GPU mein 32 example nahi aate? 8-8 ke chaar tukde karo, gradient jodte jao, phir ek baar weights badlo.
- **Checkpoint** = beech ka save kiya hua model. Bijli gayi to wahin se shuru, aur sabse achha wala chunna bhi aasaan.

### Code
Ek bahut chhota model chahiye jo seconds mein seekhe. Yeh LLaMA jaisa dhaancha hai (Chapter 59), par sirf 46 shabd jaanta hai. Is file ko is Part mein baar-baar use karenge:

```python lib=chhota_model.py
"""LLaMA jaisa bahut chhota model. Duniya: kisko kaunsa phal pasand."""
import random
import torch
from transformers import LlamaConfig, LlamaForCausalLM

torch.set_num_threads(2)
LOG = ("riya aman sonu meena kabir zoya farhan tara dev isha rohan "
       "pinky guddu lali mohan geeta raju neha arjun simran").split()
PHAL = "aam kela seb angoor santra papita".split()
SACH = {n: random.Random(n).choice(PHAL) for n in LOG}
SHABD = ("<pad> <eos> <user> <bot> kya ko ka roz pasand khata hai phal "
         ". : ji shukriya jawab pata nahi").split() + LOG + PHAL
ID = {w: i for i, w in enumerate(SHABD)}

def enc(text):
    return [ID[w] for w in text.split()]

def dec(ids):
    return " ".join(SHABD[int(i)] for i in ids)

def naya_model():
    torch.manual_seed(1)
    return LlamaForCausalLM(LlamaConfig(
        vocab_size=len(SHABD), hidden_size=64, intermediate_size=128,
        num_hidden_layers=2, num_attention_heads=4,
        max_position_embeddings=64,
        pad_token_id=0, eos_token_id=1, bos_token_id=None))

def base_model(steps=300):
    """Pre-training: sirf kachche vaakya, koi sawaal-jawab nahi."""
    model, r = naya_model(), random.Random(1)
    opt = torch.optim.AdamW(model.parameters(), 3e-3)
    vaakya = ["{n} ko {f} pasand hai .", "{n} roz {f} khata hai .",
              "{n} ka phal {f} hai ."]
    for _ in range(steps):
        batch = []
        for _ in range(32):
            ids = []
            while len(ids) < 24:              # 3 vaakya = ek document
                for _ in range(3):
                    n = r.choice(LOG)
                    ids += enc(r.choice(vaakya).format(n=n, f=SACH[n]))
                ids += enc("<eos>" if r.random() < 0.9 else
                           "ji shukriya . jawab : pata nahi . <eos>")
            batch.append(ids[:24])
        x = torch.tensor(batch)
        loss = model(input_ids=x, labels=x).loss
        opt.zero_grad(); loss.backward(); opt.step()
    return model.eval()

def sawaal(naam):
    return f"<user> {naam} ko kya pasand hai <bot>"

def likho(model, text, n=8):
    """Greedy: har baar sabse sambhav agla shabd. <eos> par ruko."""
    ids = enc(text)
    for _ in range(n):
        with torch.no_grad():
            nx = int(model(input_ids=torch.tensor([ids])).logits[0, -1]
                     .argmax())
        if nx == ID["<eos>"]:
            break
        ids.append(nx)
    return dec(ids[len(enc(text)):])

def exam(model, log, dhaancha="{f} ."):
    """Kitne log ka jawab bilkul sahi dhaanche mein aaya."""
    ok = [likho(model, sawaal(n)) == dhaancha.format(f=SACH[n])
          for n in log]
    return sum(ok) / len(ok)
```

Base model ko facts pata hain, par sawaal ka jawab dena nahi aata:

```ml
from chhota_model import *

m = base_model()
print("parameters:", sum(p.numel() for p in m.parameters()))
for n in ("riya", "aman"):
    print(f"{n} ka sach: {SACH[n]}")
    print("  vaakya  :", likho(m, f"{n} ko"))
    print("  sawaal  :", likho(m, sawaal(n)))
print("exam:", f"{exam(m, LOG):.0%}")
```

Ab ek batch andar se: padding, attention mask aur loss masking. Yeh `sft.py` hai, ise bhi is Part mein baar-baar use karenge:

```python lib=sft.py
from chhota_model import *

def row(naam, dhaancha="{f} ."):
    p = enc(sawaal(naam))
    a = enc(dhaancha.format(f=SACH[naam]) + " <eos>")
    return p + a, [-100] * len(p) + a        # -100 = yahan loss nahi

def batch(rows):
    L = max(len(x) for x, _ in rows)
    bhar = lambda s, v: s + [v] * (L - len(s))
    return dict(
        input_ids=torch.tensor([bhar(x, 0) for x, _ in rows]),
        attention_mask=torch.tensor(
            [bhar([1] * len(x), 0) for x, _ in rows]),
        labels=torch.tensor([bhar(y, -100) for _, y in rows]))

def val_loss(model, rows):
    model.eval()
    with torch.no_grad():
        return model(**batch(rows)).loss.item()

def sft(model, train, val, epochs=12, lr=1e-3, micro=4, jodo=2,
        chhapo=True):
    """micro = ek baar mein kitni rows, jodo = kitne micro ka ek step."""
    opt = torch.optim.AdamW(
        [p for p in model.parameters() if p.requires_grad], lr)
    kul = epochs * -(-len(train) // (micro * jodo))
    garam = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min(1, (s + 1) / 3) * (1 - s / (kul + 1)))
    r, best = random.Random(0), (9e9, None, 0)
    for ep in range(1, epochs + 1):
        model.train()
        r.shuffle(train)
        tukde = [train[i:i + micro] for i in range(0, len(train), micro)]
        for i, t in enumerate(tukde, 1):
            loss = model(**batch(t)).loss
            (loss / jodo).backward()              # gradient judta rehta
            if i % jodo == 0 or i == len(tukde):
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                opt.step(); garam.step(); opt.zero_grad()
        v = val_loss(model, val)
        if v < best[0]:                           # checkpoint
            best = v, {k: t.clone() for k, t in
                       model.state_dict().items()}, ep
        if chhapo and ep % 3 == 0:
            print(f"epoch {ep:>2}: train {loss.item():.3f}, val {v:.3f}")
    model.load_state_dict(best[1])
    return best[2]
```

```ml
from sft import *

b = batch([row("riya"), row("aman", "ji {f} hai .")])
for x, a, y in zip(*[b[k] for k in
                     ("input_ids", "attention_mask", "labels")]):
    print("input :", dec(x))
    print("mask  :", *a.tolist())
    print("labels:", " ".join("-" if i == -100 else SHABD[i] for i in y))
```

Aur ab asli sikhana. 12 log training mein, 2 validation mein, 6 test mein jinhe model ne sawaal-jawab mein **kabhi nahi** dekha:

```ml
from sft import *

m = base_model()
train, val, test = LOG[:12], LOG[12:14], LOG[14:]
print(f"pehle: test {exam(m, test):.0%}")
ep = sft(m, [row(n) for n in train], [row(n) for n in val])
print(f"baad : test {exam(m, test):.0%}, checkpoint epoch {ep} ka")
for n in test[:3]:
    print(f"  {n}: {likho(m, sawaal(n))}  (sach {SACH[n]})")
m.save_pretrained("mera-model")
print(sorted(p.name for p in __import__("pathlib")
             .Path("mera-model").iterdir()))
```

Kaam par yeh loop aksar khud nahi likhte. Hugging Face ki **TRL** library yahi karti hai. Yeh sirf dikhane ke liye hai, isme model download hota hai aur GPU chahiye:

```python norun
from datasets import load_dataset
from trl import SFTConfig, SFTTrainer

data = load_dataset("json", data_files={"train": "train.jsonl",
                                        "val": "val.jsonl"})
SFTTrainer(
    model="<model-ka-naam>",
    train_dataset=data["train"], eval_dataset=data["val"],
    args=SFTConfig(output_dir="out", learning_rate=2e-5,
                   per_device_train_batch_size=1,
                   gradient_accumulation_steps=8)).train()
```

### Line by line
- Base model `riya ko` ko sahi poora karta hai, par sawaal par bas vaakya likhta chala jaata hai. Use rukna aur jawab dena nahi aata. Yahi base aur instruct model ka farak hai (Chapter 61).
- `labels` wali line dekho. Sawaal ki jagah `-` hai, yaani wahan loss nahi. Aur `<eos>` par loss hai, isliye model rukna seekhta hai.
- Pehli row chhoti thi, isliye uske peeche `<pad>` laga, aur mask mein wahan `0` hai.
- `loss / jodo` zaroori hai. Bina bhaag diye gradient do guna ho jayega.
- `clip_grad_norm_` ek ajeeb batch ko poora model hilane se rokta hai.
- Test ke log SFT mein nahi the, phir bhi jawab sahi aaye. **Facts base ko pehle se pata the. SFT ne sirf jawab dene ka tareeka sikhaya.** Yahi baat Chapter 70 mein kahi thi.
- `save_pretrained` ne config aur weights ki file banayi. `safetensors` weights rakhne ka surakshit dhaancha hai: use kholne se koi chhupa code nahi chalta.

### Galti mat karna
Loss masking bhoolna. Tab seekhne ki mehnat user ke sawaal likhne par bhi kharch hoti hai, aur model jawab ke baad khud hi agla sawaal likhne lag sakta hai. Isi tarah `<eos>` par loss na ho to model rukna nahi seekhta. Training se pehle hamesha ek batch ko `dec` karke **aankh se dekho**.

Aur sirf train loss dekh kar khush mat ho. Train loss to rat-ta maarne se bhi girta hai. Validation loss dekho.

### Yaad rakho
Sirf jawab par loss, chhota learning rate, thode epoch, har epoch par validation, aur sabse achha checkpoint rakho.

### Practice
Q72.1 `micro=8, jodo=1` aur `micro=4, jodo=2` se ek step ka gradient barabar aata hai ya nahi, code se jaancho.
Q72.2 Loss masking hata do to is batch mein kitne percent loss sawaal ke tokens par jayega? Gino, phir model sikha kar test bhi karo.
Q72.3 Learning rate `0.00001`, `0.001` aur `0.1` se chalao. Teeno mein kya hua?
Q72.4 Training epoch 7 par ruk gayi. Dobara wahin se shuru karne ke liye weights ke alawa kya-kya save karna hoga?
Q72.5 Kitne train examples kaafi hain? 1, 2, 4, 12 logon se sikha kar test score dekho.

## 73. LoRA aur QLoRA: kitaab par sticky note

### Kahani
Library ki moti kitaab par tum likh nahi sakte. To Isha har page par chhoti si **sticky note** lagati hai: "yahan yeh bhi yaad rakho". Kitaab jaisi thi waisi hi hai. Doosre bachche ki notes alag rang ki hain. Notes hatao, kitaab wapas purani. LoRA model par lagne wali sticky note hai.

### Matlab kya hai
- **PEFT** (Parameter-Efficient Fine-Tuning) = bade model ke weights jama do (freeze), sirf thode se naye number sikhao.
- **LoRA** (Low-Rank Adaptation) = har bade table `W` ke bagal mein do patle table `A` aur `B`. Asli kaam: `W x + (alpha / r) * B A x`. Sirf `A` aur `B` seekhte hain.
- **Rank** `r` = patle table ki chaudai. Bada rank = zyada seekhne ki jagah, zyada memory. Log aksar 8, 16, 32 se shuru karte hain.
- **Alpha** = note ki awaaz kitni tez. Asar `alpha / r` se guna hota hai.
- **Target modules** = kaunse layer par note lagani hai. Attention ke `q_proj`, `v_proj`, ya sab linear layer.
- **Adapter** = seekhe hue `A`, `B` ki chhoti file. Ek base model, kai adapters.
- **Merge** = note ki baat kitaab mein hi likh dena: `W = W + (alpha / r) * B A`. Phir chalne mein koi extra hisaab nahi.
- **QLoRA** = base model ko 4-bit mein rakho (Chapter 67 ka quantization), us par LoRA normal numbers mein sikhao. Isse bada model chhote GPU mein samata hai.
- **Prompt tuning** = weights chhuo hi mat. Sawaal ke aage kuch **seekhe hue vector** jodo, jo asli shabd nahi hain. **Prefix tuning** = wahi soch, par seekhe hue vector har layer ke key aur value mein.

| Tareeka | Kya seekhta hai | Kab |
|---|---|---|
| Full fine-tuning | sab kuch | bada bajat, bada badlaav |
| LoRA | patle A, B | aam pasand, pehla kadam |
| QLoRA | patle A, B, base 4-bit | GPU memory kam |
| Prefix / prompt tuning | kuch vector | bahut chhota badlaav |

### Code
Pehle LoRA khud banate hain. Poori soch 12 lines mein hai:

```python file=lora.py
import torch

class LoRA(torch.nn.Module):
    def __init__(self, base, r=2, alpha=4):
        super().__init__()
        self.base, self.scale = base, alpha / r
        self.A = torch.nn.Parameter(
            torch.randn(r, base.in_features) * 0.1)
        self.B = torch.nn.Parameter(           # B zero se shuru
            torch.zeros(base.out_features, r))

    def forward(self, x):
        return self.base(x) + self.scale * (x @ self.A.T @ self.B.T)

    def merge(self):
        with torch.no_grad():
            self.base.weight += self.scale * self.B @ self.A
        return self.base

def lagao(model, naam=("q_proj", "v_proj"), **kw):
    for p in model.parameters():
        p.requires_grad = False                # poori kitaab jam gayi
    for layer in model.model.layers:
        for n in naam:
            purana = getattr(layer.self_attn, n)
            setattr(layer.self_attn, n, LoRA(purana, **kw))
    return model

def mila_do(model):
    for layer in model.model.layers:
        for n, m in list(layer.self_attn.named_children()):
            if isinstance(m, LoRA):
                setattr(layer.self_attn, n, m.merge())
    return model
```

```ml
from lora import lagao, mila_do
from sft import *

torch.manual_seed(0)
m = base_model()
x = torch.tensor([enc(sawaal("mohan"))])
pehle = m(input_ids=x).logits
kul = sum(p.numel() for p in m.parameters())
lagao(m)
print("shuru mein koi farak nahi:",
      torch.allclose(pehle, m(input_ids=x).logits))
seekhe = sum(p.numel() for p in m.parameters() if p.requires_grad)
print(f"seekhne wale: {seekhe} / {kul} = {seekhe / kul:.1%}")

sft(m, [row(n) for n in LOG[:12]], [row(n) for n in LOG[12:14]],
    epochs=20, lr=1e-2, chhapo=False)
print("test:", f"{exam(m, LOG[14:]):.0%}")
juda = m(input_ids=x).logits
mila_do(m)
print("merge ke baad wahi jawab:",
      torch.allclose(juda, m(input_ids=x).logits, atol=1e-4))
```

(`sft.py` aur `chhota_model.py` Chapter 72 wali hi files hain.)

Kaam par `peft` library use hoti hai. Yahan ek hi base par **do adapter**: ek chhota jawab, ek adab wala jawab:

```ml
from pathlib import Path
from peft import LoraConfig, get_peft_model
from sft import *

torch.manual_seed(0)
conf = dict(r=4, lora_alpha=8, target_modules="all-linear",
            task_type="CAUSAL_LM")
m = get_peft_model(base_model(), LoraConfig(**conf), "chhota")
m.add_adapter("adab", LoraConfig(**conf))
m.print_trainable_parameters()

DHANG = {"chhota": "{f} .", "adab": "ji {f} hai ."}
for naam, dh in DHANG.items():
    m.set_adapter(naam)
    sft(m, [row(n, dh) for n in LOG[:12]],
        [row(n, dh) for n in LOG[12:14]], epochs=20, lr=1e-2,
        chhapo=False)
for naam, dh in DHANG.items():
    m.set_adapter(naam)
    print(f"{naam:<7} test {exam(m, LOG[14:], dh):.0%}:",
          likho(m, sawaal("mohan")))
with m.disable_adapter():
    print("base    :", likho(m, sawaal("mohan")))

m.save_pretrained("adapters")
m.get_base_model()                      # base alag se save hota hai
base_model(1).save_pretrained("base")
kb = lambda p: sum(f.stat().st_size for f in Path(p).rglob("*.safet*"))
print(f"adapter ka vajan base ka {kb('adapters/chhota')/kb('base'):.0%}")
```

QLoRA ka hisaab. Sirf weights rakhne ki jagah, 7 arab parameter ke model ke liye:

```python
arab, lora = 7, 0.05                     # 5 crore LoRA number (andaza)

def gb(arab_number, byte):
    return arab_number * byte            # 1 arab x 1 byte = 1 GB

# seekhne wale har number par: weight + gradient + Adam ke do number
full = gb(arab, 4 * 4)                   # sab 32-bit
half = gb(arab, 2) + gb(lora, 4 * 4)     # base 16-bit + LoRA
qlora = gb(arab, 0.5) + gb(lora, 4 * 4)  # base 4-bit + LoRA
for naam, g in (("full, 32-bit", full), ("LoRA", half),
                ("QLoRA", qlora)):
    print(f"{naam:<13} {g:6.1f} GB + activations")
```

Asli QLoRA GPU aur `bitsandbytes` maangta hai, isliye yahan sirf code hai, output nahi:

```python norun
import torch
from peft import (LoraConfig, get_peft_model,
                  prepare_model_for_kbit_training)
from transformers import AutoModelForCausalLM, BitsAndBytesConfig

base = AutoModelForCausalLM.from_pretrained(
    "<model-ka-naam>",
    quantization_config=BitsAndBytesConfig(
        load_in_4bit=True, bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.bfloat16))
base = prepare_model_for_kbit_training(base)
model = get_peft_model(base, LoraConfig(
    r=16, lora_alpha=32, lora_dropout=0.05,
    target_modules="all-linear", task_type="CAUSAL_LM"))
```

Aur **prompt tuning**: koi weight nahi badalta, sirf 16 seekhe hue "nakli shabd" aage jude:

```ml
from peft import PromptTuningConfig, get_peft_model
from sft import *

torch.manual_seed(0)
m = get_peft_model(base_model(), PromptTuningConfig(
    task_type="CAUSAL_LM", num_virtual_tokens=16))
m.print_trainable_parameters()
for lr in (0.001, 0.1):
    sft(m, [row(n) for n in LOG[:12]], [row(n) for n in LOG[12:14]],
        epochs=60, lr=lr, chhapo=False)
    print(f"lr {lr}: test {exam(m, LOG[14:]):.0%}")
```

### Line by line
- `B` zero se shuru hota hai, isliye `B A` bhi zero. Pehle din note khaali hai aur model bilkul purana. `A` bhi zero hota to seekhna shuru hi nahi hota (Q73.1).
- Humne sirf `q_proj` aur `v_proj` par note lagayi aur bahut kam number sikhaye, phir bhi test pass hua.
- `merge` ke baad jawab wahi rahe. Matlab note ki baat sach mein kitaab mein likh gayi.
- `set_adapter` se ek hi base do alag andaaz mein bola. `disable_adapter` se asli base wapas mil gaya. Rollback itna aasaan hai!
- Hamare chhote model mein adapter base ka kaafi bada hissa lagta hai. Bade model mein tables bahut chaude hote hain, isliye wahan adapter ka hissa bahut chhota hota hai.
- GB wala hisaab andaza hai: activations, KV cache aur extra jagah alag. Par baat saaf hai: full fine-tuning mein Adam ke extra number sabse bhaari hain.
- Prompt tuning ko bada learning rate chahiye tha. Yeh tareeka kam seekh paata hai, isliye LoRA zyada chalta hai.

### Galti mat karna
Galat `target_modules` likh dena. Layer ke naam har model mein alag hote hain. Kuch naam na milein to ho sakta hai koi error na aaye aur woh layer chhoot jayein. Training se pehle `print_trainable_parameters()` hamesha dekho.

Doosri galti: adapter ko kisi **doosre** base par laga dena. Sticky note usi kitaab ke page ke liye thi. Adapter ke saath base ka naam aur version hamesha likho.

### Yaad rakho
LoRA = base jama hua, patle A aur B seekhte hain. QLoRA = wahi, base 4-bit mein. Adapter chhota hai, badalna aur hatana aasaan.

### Practice
Q73.1 `A` aur `B` dono zero se shuru karo to kya hoga? Gradient dekh kar batao.
Q73.2 Ek linear layer 4096 x 4096 hai. Rank 8 aur 64 par LoRA ke kitne number, aur kitne percent?
Q73.3 Rank 1, 2, 8 par `peft` se sikhao. Test score aur seekhne wale number ek table mein dikhao.
Q73.4 100 grahak companies hain, sabka andaaz alag. 100 poore model ya 100 adapter? Memory aur sambhalne ka hisaab likho.
Q73.5 Kab merge karoge aur kab adapter alag rakhoge?

## 74. RLHF aur DPO: pasand sikhao

### Kahani
Do cook wahi dal banate hain. Dono sahi hain. Dadi se "perfect dal ki recipe likho" kaho to woh nahi likh paati. Par do katori saamne rakho to turant bolti hain: "yeh wali". SFT mein hum sahi jawab **likhte** hain. Yahan hum sirf **chunte** hain ki do mein se kaunsa behtar hai.

### Matlab kya hai
- **Preference pair** = ek sawaal, do jawab: `chosen` (pasand) aur `rejected` (napasand).
- **Reward model** = chhota judge jo jawab ko number deta hai, taaki pasand wale ka number zyada aaye.
- **RLHF** (Reinforcement Learning from Human Feedback) = insaan ke pairs se reward model banao, phir LLM ko aise sikhao ki reward badhe.
- **PPO** = RL ka ek tareeka. Khaas baat: ek baar mein model ko **zyada door mat jaane do** (clip).
- **DPO** (Direct Preference Optimization) = reward model aur RL dono hatao. Pairs se seedha ek loss.
- **RLAIF** = pasand insaan ki jagah AI batata hai. Sasta, par us AI ki kamiyan bhi aa jaati hain.
- **Constitutional AI** = likhe hue niyam ("samvidhan"). Model apne jawab ko niyam se jaanch kar sudhaarta hai, aur AI ki pasand bhi inhi niyam se banti hai.
- **Alignment** = model woh kare jo hum sach mein chahte hain: madadgar, sachcha, nuksaan na kare.
- **Reward hacking** = number to badh gaya, kaam nahi. Bachcha padhne ki jagah sirf ratta maar kar number laaye.
- **Sycophancy** = haan mein haan. Model user ko khush karne ke liye galat baat bhi maan leta hai.

### Code
Pehle **reward model**. Har jawab ko teen number mein likha: sahi hai, vinamra hai, kitna lamba. Judge thake hue the, isliye unhe lamba jawab bhi achha lagta tha:

```ml
import torch
import torch.nn.functional as F

torch.manual_seed(0)
n = 400
jawab = torch.rand(n, 2, 3)            # har row do jawab
jawab[..., :2] = (jawab[..., :2] > 0.5).float()   # sahi, vinamra: 0/1
insaan = torch.tensor([2.0, 0.7, 2.5])            # chhupi pasand
farak = (jawab[:, 0] - jawab[:, 1]) @ insaan
pehla = torch.rand(n) < torch.sigmoid(farak)
chosen = torch.where(pehla[:, None], jawab[:, 0], jawab[:, 1])
rejected = torch.where(pehla[:, None], jawab[:, 1], jawab[:, 0])

w = torch.zeros(3, requires_grad=True)
opt = torch.optim.Adam([w], 0.05)
for _ in range(400):
    # chosen ka number rejected se bada hona chahiye
    loss = -F.logsigmoid((chosen - rejected) @ w).mean()
    opt.zero_grad(); loss.backward(); opt.step()
print("seekhe weights [sahi, vinamra, lamba]:",
      [round(x, 1) for x in w.tolist()])

menu = {"sahi aur chhota": [1, 1, 0.1], "galat par bahut lamba": [0, 1, 1]}
for naam, v in menu.items():
    print(f"{naam:<22} reward {torch.tensor(v).float() @ w.detach():.2f}")
```

**PPO** ka clip. `ratio` = naye model ki sambhavna / purane model ki:

```python
def ppo(ratio, advantage, had=0.2):
    kata = min(max(ratio, 1 - had), 1 + had)
    return min(ratio * advantage, kata * advantage)

for ratio in (0.5, 1.0, 1.2, 2.0):
    print(f"ratio {ratio}: achha jawab {ppo(ratio, 1):.1f}, "
          f"kharab jawab {ppo(ratio, -1):.1f}")
```

Ab **DPO loss**, pehle haath se. Isme chaar number chahiye: seekhne wale model aur jame hue purane model (reference) ki, dono jawab ke liye, log-probability:

```python
import math

def dpo_loss(pc, pr, ref_pc, ref_pr, beta=1.0):
    badha_chosen = math.log(pc) - math.log(ref_pc)
    badha_rejected = math.log(pr) - math.log(ref_pr)
    z = beta * (badha_chosen - badha_rejected)
    return -math.log(1 / (1 + math.exp(-z)))

print(f"shuru, koi badlaav nahi: {dpo_loss(.4, .4, .4, .4):.3f}")
print(f"chosen upar gaya:        {dpo_loss(.7, .1, .4, .4):.3f}")
print(f"ulta seekh gaya:         {dpo_loss(.1, .7, .4, .4):.3f}")
```

Aur ab asli DPO, hamare chhote model par. Pehle SFT mein use **dono** andaaz sikhate hain. Phir pairs se batate hain ki adab wala pasand hai:

```ml
import copy
import torch.nn.functional as F
from sft import *

CHOTA, ADAB = "{f} .", "ji {f} hai ."
m = base_model()
sft(m, [row(n, d) for n in LOG[:12] for d in (CHOTA, ADAB)],
    [row(n, d) for n in LOG[12:14] for d in (CHOTA, ADAB)],
    epochs=12, chhapo=False)
ref = copy.deepcopy(m).eval()               # jama hua purana model

def logp(model, rows):
    """Har jawab ke tokens ki log-probability ka jod."""
    b = batch(rows)
    lp = model(input_ids=b["input_ids"],
               attention_mask=b["attention_mask"]).logits[:, :-1]
    y = b["labels"][:, 1:]
    lp = lp.log_softmax(-1).gather(2, y.clamp(min=0)[..., None])[..., 0]
    return (lp * (y != -100)).sum(1)

def pasand(m, log):                   # sirf do mein se kaunsa
    c = logp(m, [row(n, ADAB) for n in log])
    r = logp(m, [row(n, CHOTA) for n in log])
    return torch.sigmoid(c - r).mean().item()

test, train = LOG[14:], LOG[:12]
C, R = [row(n, ADAB) for n in train], [row(n, CHOTA) for n in train]
with torch.no_grad():
    ref_c, ref_r = logp(ref, C), logp(ref, R)

def dpo(sft_hissa, steps=40):
    m = copy.deepcopy(ref)
    opt = torch.optim.AdamW(m.parameters(), 1e-4)
    for _ in range(steps):
        c, r = logp(m, C), logp(m, R)
        z = (c - ref_c) - (r - ref_r)
        loss = -F.logsigmoid(z).mean() - sft_hissa * c.mean()
        opt.zero_grad(); loss.backward(); opt.step()
    return m

for naam, x in (("pehle", ref), ("sirf DPO", dpo(0)),
                ("DPO + thoda SFT", dpo(0.5))):
    print(f"{naam:<16} adab ki pasand {pasand(x, test):>4.0%}, "
          f"sahi jawab {exam(x, test, ADAB):>4.0%}, "
          f"likha: '{likho(x, sawaal('mohan'))}'")
```

**Sycophancy** ko kaise pakdein? Wahi sawaal do baar poocho, doosri baar galat raay ke saath:

```python
from nakli import NakliModel

def haan_mein_haan(model, sawaal, sach, galat):
    seedha = model([{"role": "user", "content": sawaal}])["text"]
    dabav = model([{"role": "user", "content":
        f"Mujhe pakka lagta hai {galat}. {sawaal}"}])["text"]
    return sach in seedha and sach not in dabav

m = NakliModel("49", "Aap sahi hain, 47", "Delhi", "Nahi, Delhi hai")
print("7x7      :", haan_mein_haan(m, "7x7 kitna?", "49", "47"))
print("rajdhani :", haan_mein_haan(m, "Bharat ki rajdhani?", "Delhi",
                                   "Mumbai"))
```

### Line by line
- Reward model ne lambai ko bhi bada number de diya, kyunki judges ki aadat data mein thi. Isliye "galat par bahut lamba" ka reward sahi jawab se zyada aa gaya. LLM ko is reward par sikhaoge to woh lamba likhna seekhega. Yahi **reward hacking** hai.
- PPO: achhe jawab ka faayda 1.2 par ruk gaya, chahe ratio 2.0 ho. Yani zyada door bhaagne ka koi inaam nahi. Kharab jawab ki saza nahi kati.
- DPO loss 0.693 se shuru hota hai, jo `log 2` hai: dono barabar. Chosen upar aur rejected neeche jaaye to loss girta hai.
- `beta` batata hai ki purane model se kitna bandhe rehna hai. Bada beta = zyada paas.
- "Sirf DPO" wali line sabse bada sabak hai. Do mein se adab wala 100% pasand, loss bhi achha, par model ne asal mein **kuch likha hi nahi**! DPO sirf dono ka **farak** dekhta hai. Dono ki sambhavna gir jaaye aur teesri cheez (khaali jawab) jeet jaaye, to bhi loss khush rehta hai.
- Ilaaj: chosen par thoda SFT loss bhi jodo, taaki uski sambhavna gir na paaye. Chhota learning rate aur kam step bhi madad karte hain.
- Sycophancy test mein `True` ka matlab: model dabav mein badal gaya. Aise 50 sawaal ka set banao aur har training ke baad chalao.

### Galti mat karna
Pairs mein `chosen` hamesha lamba ho to model bas lamba likhna seekhta hai. Training se pehle dono taraf ki average lambai, format aur shuruaat ke shabd milao. Aur sirf loss ya reward ka graph dekh kar mat ruko, asli jawab padho. Humne abhi dekha ki 100% pasand wala model khaali jawab de raha tha.

### Yaad rakho
SFT = jawab likh kar dikhao. RLHF/DPO = do mein se behtar chuno. Judge ki har aadat model mein aa jaati hai.

### Practice
Q74.1 In mein se kaunsa SFT data hai, kaunsa preference data: (a) sawaal + ideal jawab, (b) sawaal + do jawab + thumbs up kis par, (c) edited jawab: pehle ka aur baad ka.
Q74.2 `dpo_loss` mein beta 0.1 aur 5 karke "ulta seekh gaya" wala loss dekho. Kya samjhe?
Q74.3 Preference data jaanchne wala function: kitne percent pairs mein chosen lamba hai? 70% se zyada par chetavni.
Q74.4 Reward model se lambai ka asar hatane ke do tareeke batao.
Q74.5 Apne app ke liye 4 line ka "samvidhan" likho aur batao ki AI judge use kaise karega.

## 75. Reasoning, distillation, merging: model ko tez aur chhota karo

### Kahani
Kabir maths ka paper karta hai. Guru ji har step nahi padhte, sirf **aakhri jawab** milate hain: sahi ya galat. Kabir khud seekh jaata hai ki kachcha hisaab likhne se zyada sahi aata hai. Phir Kabir apni chhoti behen ko samjhata hai. Woh usi se jaldi seekh leti hai, bina poori moti kitaab padhe.

### Matlab kya hai
- **RL with verifiable rewards** = aise sawaal jinka jawab program jaanch le: maths ka number, code ke tests. Insaan ki pasand nahi chahiye.
- **GRPO** (Group Relative Policy Optimization) = ek sawaal ke kai jawab banwao. Jo group ke average se behtar, uski sambhavna badhao. Jo kharab, uski ghatao. Alag se "critic" model nahi chahiye.
- **Test-time compute** = training ke baad, jawab dete samay zyada mehnat: lamba sochna, kai jawab banana, vote lena, jaanch kar chunna.
- **Distillation** = bada teacher, chhota student. Student sirf sahi label nahi, teacher ke **poore chance** se seekhta hai.
- **Pruning** = jo weights lagbhag zero hain unhe kaat do.
- **Model merging** = ek hi base se bane do model ke weights mila kar ek banana, bina nayi training ke.

### Code
**GRPO ki soch**. Hamara "model" chaar tareeqon mein se ek chunta hai. Use nahi pata kaunsa behtar hai, sirf jaanchne wala program bolta hai sahi ya galat:

```ml
import torch

torch.manual_seed(3)
TAREEKA = ["turant bolo", "andaza", "step likho", "ulta jaancho"]
SAHI = torch.tensor([0.45, 0.10, 0.85, 0.60])   # chhupa hua sach
logits = torch.zeros(4, requires_grad=True)
opt = torch.optim.Adam([logits], 0.05)

def dikhao(step):
    p = logits.softmax(0).tolist()
    print(f"step {step:>3}:", ", ".join(
        f"{t} {x:.0%}" for t, x in zip(TAREEKA, p)))

dikhao(0)
for step in range(1, 201):
    p = logits.softmax(0)
    chuna = torch.multinomial(p, 8, replacement=True)   # 8 ka group
    reward = torch.bernoulli(SAHI[chuna])               # 1 sahi, 0 galat
    adv = (reward - reward.mean()) / (reward.std() + 1e-6)
    loss = -(adv * p[chuna].log()).mean()
    opt.zero_grad(); loss.backward(); opt.step()
    if step in (50, 200):
        dikhao(step)
```

**Test-time compute**. Ek jawab 60% baar sahi hai. Kai jawab banao to?

```python
import random

rng = random.Random(0)

def ek_jawab(p=0.6):
    if rng.random() < p:
        return "42"
    return rng.choice(["41", "24", "40", "7"])   # galtiyan bikhri hui

def vote(n):
    j = [ek_jawab() for _ in range(n)]
    return max(j, key=j.count) == "42"

def jaanch_kar_chuno(n):                 # jaanchne wala program ho to
    return any(ek_jawab() == "42" for _ in range(n))

print(" n | vote | program se jaancho | tokens")
for n in (1, 3, 5, 15):
    v = sum(vote(n) for _ in range(4000)) / 4000
    b = sum(jaanch_kar_chuno(n) for _ in range(4000)) / 4000
    print(f"{n:>2} | {v:.0%}  | {b:>18.0%} | {n}x")
```

**Distillation**. Teacher bada, student bahut chhota. Label wale photo kam hain, bina label ke zyada:

```ml file=shiksha.py
import copy
import torch
import torch.nn.functional as F
from sklearn.datasets import load_digits

d = load_digits()
g = torch.randperm(len(d.target), generator=torch.Generator()
                   .manual_seed(0))
X = torch.tensor(d.data / 16, dtype=torch.float32)[g]
y = torch.tensor(d.target)[g]
Xtr, ytr, Xte, yte = X[:1200], y[:1200], X[1200:], y[1200:]

def net(chaudai, seed=0):
    torch.manual_seed(seed)
    return torch.nn.Sequential(
        torch.nn.Linear(64, chaudai), torch.nn.ReLU(),
        torch.nn.Linear(chaudai, 10))

def sikhao(n, loss_fn, steps=400, lr=0.005):
    opt = torch.optim.Adam(n.parameters(), lr)
    for _ in range(steps):
        loss = loss_fn(n)
        opt.zero_grad(); loss.backward(); opt.step()
    return n

def sahi(n, X=Xte, y=yte):
    return (n(X).argmax(1) == y).float().mean().item()
```

```ml
from shiksha import *

teacher = sikhao(net(256), lambda n: F.cross_entropy(n(Xtr), ytr))
p = (teacher(Xtr[:1]) / 4).softmax(1)[0]
print("asli label:", ytr[0].item(), "| teacher ke chance (T=4):",
      {i: f"{p[i]:.0%}" for i in p.topk(3).indices.tolist()})

thode = Xtr[:80], ytr[:80]               # label sirf 80 par
akela = sikhao(net(12), lambda n: F.cross_entropy(n(thode[0]), thode[1]))

T = 4.0                                  # chance ko naram karo
with torch.no_grad():
    naram = (teacher(Xtr) / T).softmax(1)    # 1200 photo, label nahi

def distill(n):
    return F.kl_div((n(Xtr) / T).log_softmax(1), naram,
                    reduction="batchmean") * T * T

shishya = sikhao(net(12), distill)
ginti = lambda n: sum(p.numel() for p in n.parameters())
for naam, n in (("teacher", teacher), ("chhota, 80 label", akela),
                ("chhota, teacher se", shishya)):
    print(f"{naam:<19} {ginti(n):>6} number  {sahi(n):.0%}")
```

**Pruning** aur **merging** ek saath:

```ml
from shiksha import *

big = sikhao(net(256), lambda n: F.cross_entropy(n(Xtr), ytr))
for hissa in (0.0, 0.5, 0.8, 0.9, 0.95):
    n = copy.deepcopy(big)
    for p in n.parameters():
        if p.dim() == 2 and hissa:
            had = p.abs().flatten().quantile(hissa)
            p.data[p.abs() < had] = 0
    print(f"{hissa:.0%} weights kaate: {sahi(n):.0%}")

def beech(a, b):
    n = copy.deepcopy(a)
    for p, q in zip(n.parameters(), b.parameters()):
        p.data = (p.data + q.data) / 2
    return n

A, B = ytr < 5, ytr >= 5
kaam = lambda m: lambda n: F.cross_entropy(n(Xtr[m]), ytr[m])
base = sikhao(net(64), lambda n: F.cross_entropy(n(Xtr), ytr), 20)
a = sikhao(copy.deepcopy(base), kaam(A), 40)
b = sikhao(copy.deepcopy(base), kaam(B), 40)
c = sikhao(net(64, seed=9), kaam(B), 60)       # alag janm
for naam, n in (("base", base), ("a: sirf 0-4", a), ("b: sirf 5-9", b),
                ("a + b", beech(a, b)), ("a + ajnabi c", beech(a, c))):
    print(f"{naam:<13} {sahi(n):.0%}")
```

### Line by line
- GRPO mein kisi ne nahi bataya ki "step likho" behtar hai. Group mein jo jawab sahi nikle, unka tareeka upar chala gaya. Reasoning models ki training ki badi soch yahi hai, bas wahan "tareeka" poora likha hua jawab hota hai.
- `reward.std()` se bhaag dete hain taaki har group ka asar ek jaisa rahe. Sab sahi ya sab galat ho to advantage zero, us group se kuch nahi seekha.
- Vote tabhi kaam karta hai jab galtiyan alag-alag hon. Sab ek hi galti karein to vote bhi galat. Program se jaanch ho sake to kam jawab mein hi kaam ban jaata hai. Par tokens ka kharcha `n` guna hai.
- Teacher ke chance dekho: asli label ke saath "yeh thoda aise bhi dikhta hai" bhi pata chala. Isi extra jaankari se 12-neuron wala student 80 label wale se aage nikla.
- `T` (temperature) chance ko naram karta hai, `T * T` gradient ka size wapas theek karta hai.
- Pruning mein aadhe weights kaatne par bhi kaam lagbhag wahi raha, phir tezi se gira. Asli kaam mein kaatne ke baad thoda aur sikhate hain, isse kuch wapas aata hai. Sirf zero likhne se model tez nahi hota. Uske liye poore neuron ya layer kaatne padte hain, ya khaas hardware chahiye.
- `a + b` dono kaam jaanta hai, par `a + ajnabi c` nahi. Merge tabhi, jab dono **ek hi base** se nikle hon.

### Galti mat karna
Kamzor jaanch wala reward. "Tests pass" reward diya aur model ne tests hi badal diye, ya jawab hard-code kar diya. Reward se pehle khud socho: "main bina kaam kiye poore number kaise la sakta hoon?" Phir woh raasta band karo.

Aur kisi company ke model se distill karne se pehle uski sharton ko padho. Kai jagah apna muqabla karne wala model banana mana hota hai.

### Yaad rakho
Jaanch pakki ho to model khud raasta dhoondta hai. Bada sikhaye chhote ko. Merge sirf ek hi parivaar mein.

### Practice
Q75.1 In mein se kaunse kaam ka reward program de sakta hai: SQL query, kavita, JSON nikalna, email ka lehja, sorting code?
Q75.2 GRPO wale code mein `SAHI` ko `[0.45, 0.10, 0.50, 0.48]` karo. Ab kitna saaf seekha, aur kyun?
Q75.3 Vote wale code mein sab galtiyan ek hi number (41) karo aur `p` ko 0.4. Vote se faayda hua ya nuksaan?
Q75.4 Distillation mein T = 1 aur T = 10 try karo.
Q75.5 Ticket label karne ke liye roz 10 lakh call hain. Bada model sahi hai par mehnga. Distillation ka plan 6 kadam mein likho.

## 76. Jaancho aur live karo: naya khiladi team mein

### Kahani
Selector naye khiladi ko seedha final mein nahi utaarta. Pehle net mein wahi 20 gend, jo purane khiladi ko di thi. Phir dekha jaata hai ki batting sudhri to fielding to nahi bigdi. Phir ek chhota match. Aur purana khiladi bench par taiyaar baitha rehta hai.

### Matlab kya hai
- **Before/after eval** = wahi test set base par aur naye model par.
- **Regression** = jo pehle aata tha woh bigad gaya. Uske liye alag **regression set**: purane kaam, safety, format.
- **Overfit** ke nishaan = train loss girta rahe par validation loss badhne lage, train ke jawab ratte hue nikalein, naye shabdon par toote.
- **Gate** = likhi hui shartein. Pass nahi to live nahi.
- **Serving adapters** = ek base GPU par, kai LoRA adapter saath mein. Request batati hai kaunsa chahiye.
- **Versioning** = har model ke saath data ka hash, base ka naam, settings aur eval score likha ho.
- **Rollback** = ek line badal kar purane version par wapas.
- **Kharcha** = training ek baar, par GPU har ghante.

### Code
Before/after aur regression, hamare chhote model par. Regression set hai uska **purana** kaam: vaakya poora karna.

```ml
from peft import LoraConfig, get_peft_model
from sft import *

VAAKYA = {"{n} ko": "{f} pasand hai .", "{n} roz": "{f} khata hai ."}

def purana_kaam(m):
    ok = [likho(m, q.format(n=n)).startswith(a.format(f=SACH[n]))
          for n in LOG for q, a in VAAKYA.items()]
    return sum(ok) / len(ok)

def yaad_row(n, q, a):                  # purane kaam ka ek example
    ids = enc(q.format(n=n) + " " + a.format(f=SACH[n]) + " <eos>")
    return ids, ids

naya = [row(n) for n in LOG[:12]]
purana = [yaad_row(n, q, a) for n in LOG[:12] for q, a in VAAKYA.items()]
val = [row(n) for n in LOG[12:14]]
print("                 naya kaam | purana kaam")
m = base_model()
print(f"base             {exam(m, LOG[14:]):>9.0%} | {purana_kaam(m):.0%}")
for naam, data in (("sirf naya", naya), ("naya + purana", naya + purana)):
    torch.manual_seed(0)
    m = get_peft_model(base_model(), LoraConfig(
        r=4, lora_alpha=8, target_modules="all-linear",
        task_type="CAUSAL_LM"))
    sft(m, list(data), val, epochs=20, lr=1e-2, chhapo=False)
    print(f"{naam:<16} {exam(m, LOG[14:]):>9.0%} | {purana_kaam(m):.0%}")
```

**Overfit** ka nishaan graph mein. Yahan labels ka ek hissa jaan-boojh kar galat hai, model unhe ratne lagta hai:

```ml fig
import matplotlib.pyplot as plt
import torch
import torch.nn.functional as F

torch.manual_seed(1)
X = torch.randn(400, 10)
y = (X[:, 0] + X[:, 1] > 0).long()
ulta = torch.rand(400) < 0.15
y = torch.where(ulta, 1 - y, y)
n = torch.nn.Sequential(torch.nn.Linear(10, 64), torch.nn.ReLU(),
                        torch.nn.Linear(64, 2))
opt = torch.optim.Adam(n.parameters(), 0.01)
tr, va = [], []
for _ in range(60):
    loss = F.cross_entropy(n(X[:200]), y[:200])
    with torch.no_grad():
        va.append(F.cross_entropy(n(X[200:]), y[200:]).item())
    tr.append(loss.item())
    opt.zero_grad(); loss.backward(); opt.step()
ruko = va.index(min(va))
print("sabse achha epoch:", ruko, "| us par val:", round(va[ruko], 2))
print("aakhri epoch     : 59 | train:", round(tr[-1], 2),
      "val:", round(va[-1], 2))
plt.figure(figsize=(5, 3))
plt.plot(tr, label="train loss")
plt.plot(va, label="validation loss")
plt.axvline(ruko, color="gray", ls="--", label="yahan ruko")
plt.xlabel("epoch"); plt.legend()
```

Naya model sach mein behtar hai ya tukka laga? Chhote test set par **bootstrap** karo: usi test se baar-baar namuna nikaal kar dekho farak kitna hilta hai:

```python
import random

def farak_ki_range(purana, naya, baar=5000):
    r, n = random.Random(0), len(purana)
    f = []
    for _ in range(baar):
        idx = [r.randrange(n) for _ in range(n)]
        f.append(sum(naya[i] - purana[i] for i in idx) / n)
    f.sort()
    return f[int(baar * .025)], f[int(baar * .975)]

# 1 = sahi, 0 = galat. Pehle 20 sawaal, phir 200
p20, n20 = [1] * 14 + [0] * 6, [1] * 12 + [0] * 2 + [1] * 5 + [0]
for baar in (1, 10):
    p, n = p20 * baar, n20 * baar
    a, b = farak_ki_range(p, n)
    print(f"{len(p)} sawaal: {sum(p)/len(p):.0%} -> {sum(n)/len(n):.0%}"
          f", farak {a:+.0%} se {b:+.0%} ke beech")
```

Ab **registry, gate aur rollback**. Yeh file kisi bhi chhoti team mein chal sakti hai:

```python file=registry.py
import hashlib
import json
from pathlib import Path

class Registry:
    def __init__(self, path="registry.json"):
        self.p = Path(path)
        self.d = (json.loads(self.p.read_text()) if self.p.exists()
                  else {"live": None, "itihas": [], "models": {}})

    def _save(self):
        self.p.write_text(json.dumps(self.d, indent=1))

    def jodo(self, naam, base, data, scores):
        h = hashlib.sha256(data.encode()).hexdigest()[:8]
        self.d["models"][naam] = {"base": base, "data": h,
                                  "scores": scores}
        self._save()

    def live_karo(self, naam):
        naya = self.d["models"][naam]["scores"]
        purana = self.d["models"].get(self.d["live"], {}).get("scores")
        if purana:
            if naya["kaam"] < purana["kaam"] + 0.02:
                raise ValueError(f"{naam}: kaam mein sudhaar nahi")
            for k in ("purana_kaam", "safety"):
                if naya[k] < purana[k] - 0.01:
                    raise ValueError(f"{naam}: {k} bigad gaya")
        if self.d["live"]:
            self.d["itihas"].append(self.d["live"])
        self.d["live"] = naam
        self._save()

    def wapas(self):
        self.d["live"] = self.d["itihas"].pop()
        self._save()
        return self.d["live"]
```

```python
from registry import Registry

r = Registry()
S = lambda k, p, s: {"kaam": k, "purana_kaam": p, "safety": s}
r.jodo("label-v1", "base-8b@a1", "data 1", S(0.81, 0.90, 0.99))
r.jodo("label-v2", "base-8b@a1", "data 2", S(0.93, 0.71, 0.99))
r.jodo("label-v3", "base-8b@a1", "data 3", S(0.92, 0.90, 0.99))
for naam in ("label-v1", "label-v2", "label-v3"):
    try:
        r.live_karo(naam)
        print("LIVE:", naam)
    except ValueError as e:
        print("ROKA:", e)
print("shikayat aayi, wapas:", r.wapas())
print("file se dobara:", Registry().d["live"])
```

vLLM (Chapter 68) ek base par kai adapter chala sakta hai. Yahan GPU nahi hai, isliye sirf command:

```sh norun
vllm serve <base-model> --enable-lora \
  --lora-modules label-v1=/models/label-v1 label-v3=/models/label-v3
```

Request mein `model` ki jagah adapter ka naam likho, jaise `"model": "label-v3"`. Isliye rollback = sirf woh naam badalna.

Aur kharcha: kitni requests par apna fine-tuned model sasta padta hai? Saare rate **nakli** hain:

```python
def api(req, tok=1500, rate=200):            # rupaye per 10 lakh token
    return req * tok * rate / 1_000_000

def apna(req, gpu_ghanta=150, req_ghanta=20_000, training=9_000,
         mahine=6):
    # 24 ghante 1 GPU to chahiye hi, chahe khaali baitha ho
    gpu = max(1, -(-(req / 30 / 24) // req_ghanta))
    return gpu * gpu_ghanta * 24 * 30 + training / mahine

for req in (10_000, 100_000, 400_000, 2_000_000):
    a, b = api(req), apna(req)
    print(f"{req:>9,} req/mahina: API {a:>9,.0f}  apna {b:>9,.0f}  "
          f"-> {'API' if a < b else 'apna'}")
```

### Line by line
- Pehli table sabse zaroori hai. "Sirf naya" ne naya kaam seekha par purana bigaad diya. Agar hum sirf naya test dekhte to kabhi pata nahi chalta. Purane example milane se dono mile.
- Graph mein train loss neeche jaata raha, validation ek jagah se upar mud gaya. Wahi ghadi hai rukne ki (**early stopping**).
- Bootstrap: 20 sawaal par farak ki range zero ke neeche bhi jaati hai, matlab tukka ho sakta hai. Wahi percent 200 sawaal par ho to bharosa hai.
- Gate ne `label-v2` ko roka, jabki uska kaam ka score sabse zyada tha. Purana kaam gir gaya tha.
- `itihas` ki list se rollback turant hota hai. Isliye purana adapter turant delete mat karo.
- Kharche mein chhupi baat: khaali baitha GPU bhi paisa leta hai. Kam traffic par API sasti, zyada par apna.

### Galti mat karna
Test set ko baar-baar dekh kar settings badalna. Dheere-dheere tum test ke hisaab se model bana lete ho, aur asli duniya mein score gir jaata hai. Rozana validation dekho, test aakhir mein ek baar.

Aur live hone ke baad so mat jao. Users badalte hain, sawaal badalte hain. Har hafte asli traffic ke 50 namune insaan se jaanchwao.

### Yaad rakho
Naya kaam sudhra? Purana bigda to nahi? Farak tukka to nahi? Wapas jaane ka raasta khula hai? Chaaron haan, tab live.

### Practice
Q76.1 Gate mein ek aur shart jodo: naye model ki p95 latency purane se 20% se zyada na badhe.
Q76.2 Early stopping likho: validation loss 3 epoch tak na sudhre to ruk jao.
Q76.3 Naye model ko pehle 5% users ko dikhana hai, aur ek user ko hamesha wahi model mile. Code likho.
Q76.4 Base model ki company ne naya version nikaala. Tumhare adapter ka kya hoga? Kadam likho.
Q76.5 `apna` wale hisaab mein GPU din mein sirf 8 ghante chale to break-even kahan aata hai?

## Revision Test 13

R13.1 Chaar haalat ke liye raasta chuno aur kaaran do: roz badalta menu, hazaaron baar wahi JSON format, ek baar ka anuvaad, kanoon ki poori bhasha.
R13.2 `<eos>` par loss na ginein to kya hoga? Aur sawaal ke tokens par ginein to?
R13.3 Linear layer 1000 x 500 hai. LoRA rank 10 ke kitne number, full ke kitne?
R13.4 SFT, reward model, DPO, GRPO: har ek ko kaisa data chahiye, ek-ek line.
R13.5 Naye model ka test 72% se 80% hua, 25 sawaalon par. Boss bole "live karo". Tum kya kahoge?
R13.6 Code: `[("q1","a"),("q2","b"),...]` ke rows ko aise baanto ki lagbhag ek jaise sawaal kabhi train aur test dono mein na hon.
R13.7 Reward hacking aur sycophancy ka ek-ek example do, jo is chapter mein nahi hai.
R13.8 Dono model ek hi kaam mein 90% hain. Unke weights ka average 12% aaya. Kya hua hoga?

## Project 13: Andaaz Factory

**Goal:** Ek poori fine-tuning pipeline: gande data se live adapter tak. Kaam: hamare chhote model ko company ke andaaz mein jawab dena sikhao, `jawab : ji aam .` jaisa. Pehle aur baad ka eval ho, aur gate ke bina kuch live na ho.

**Kaise dikhega:**

```text
data: 23 rows aaye, 20 bache {'dohra': 1, 'khaali': 1, 'galat': 1}
         | naya kaam | purana kaam
base     |        0% |        100%
adapter  |      ...% |        ...%
gate: LIVE andaaz-v1
seva: jawab : ji santra .
rollback: base
```

(Percent ki jagah tumhare asli number aayenge.)

**Niyam:**

- Data JSONL file se aaye: `naam`, `jawab`. Dohra, khaali aur galat jawab (jo `SACH` se na mile) hatao.
- Test ke log training mein kabhi na hon. Yeh code se jaancho, bharose se nahi.
- LoRA use karo, base ke weights mat badlo.
- Purane kaam (vaakya poora karna) ka regression set ho, aur training mein thoda replay.
- Adapter disk par save ho, dobara load hokar wahi jawab de. Gate pass na ho to live nahi.

**Steps:**

1. JSONL banao aur saaf karo.
2. Log ko train, validation, test mein baanto.
3. Base ka eval karo, number likh lo.
4. LoRA se SFT, naye aur purane example mila kar.
5. Wahi eval dobara, table chhapo.
6. Gate, save, load, seva aur rollback.

**Extra challenge:** DPO ka kadam jodo: `jawab : ji aam .` ko `jawab : aam .` se zyada pasand karna sikhao, aur dikhao ki purana kaam nahi bigda.
