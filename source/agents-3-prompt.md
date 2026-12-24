# Part 3: Prompt likhna seekho

## 16. Prompt engineering kya hai

### Kahani
Naye rasoiye ko bolo "kuch bana do". Kya milega, bhagwan jaane. Ab bolo "2 logon ke liye, kam mirch, 20 minute mein poha". Rasoiya wahi, khaana behtar. **Prompt engineering** = model ko achhe se samjhana.

### Matlab kya hai
- **Prompt** = jo kuch model ko bheja.
- **System message** = pakke niyam: tum kaun ho, kya karna hai, kya nahi.
- **User message** = abhi ka sawaal.
- Achhe prompt ke hisse: **kaam, jaankari, niyam, dhaancha (format), example**.

### Code
Pehle hamara **nakli model**. Ise `nakli.py` naam se rakh lo. Poori book mein kaam aayega:

```python lib=nakli.py
class NakliModel:
    """Asli LLM ki jagah. Likhe hue jawab ek-ek karke deta hai."""
    def __init__(self, *jawab):
        self.jawab = list(jawab)
        self.dekha = []              # model ko kya-kya bheja gaya

    def __call__(self, messages, tools=()):
        self.dekha.append(list(messages))
        j = self.jawab.pop(0)
        if callable(j):              # jawab messages dekh kar bane
            j = j(messages)
        return {"text": j} if isinstance(j, str) else j

def tool(naam, /, **args):
    """Model ka yeh kehna: 'mere liye yeh tool chalao'."""
    return {"tool": naam, "args": args}
```

Ab prompt ko hisson se banate hain:

```python
from nakli import NakliModel

def prompt(kaam, jaankari="", niyam=(), dhaancha=""):
    hisse = [f"Kaam: {kaam}"]
    if jaankari:
        hisse.append(f"Jaankari: {jaankari}")
    if niyam:
        hisse.append("Niyam:\n" + "\n".join(f"- {n}" for n in niyam))
    if dhaancha:
        hisse.append(f"Dhaancha: {dhaancha}")
    return "\n".join(hisse)

messages = [
    {"role": "system", "content": "Tum bachchon ke teacher ho."},
    {"role": "user", "content": prompt(
        "Barish kaise hoti hai, samjhao",
        niyam=["3 vaakya", "mushkil shabd nahi"],
        dhaancha="aakhir mein ek sawaal")},
]
model = NakliModel("Suraj paani ko bhaap banata hai...")
print(messages[1]["content"])
print("---")
print(model(messages)["text"])
```

### Line by line
- `NakliModel` ko jo jawab diye, wahi baari-baari lautata hai. `dekha` se hum check kar sakte hain ki kya bheja.
- `tool(...)` ka kaam Part 4 mein aayega. Uske `/` ka matlab: pehli cheez bina naam ke do. Isse `args` mein bhi `naam` rakh sakte hain.
- `prompt` khaali hisse chhod deta hai.
- System mein **kaun**, user mein **kya**.

### Galti mat karna
System message ko taala mat samjho. Model kabhi-kabhi use tod sakta hai. Paisa, password aur delete jaise niyam **code** mein check karo.

### Yaad rakho
Kaam, jaankari, niyam, dhaancha, example. Paanchon socho.

### Practice
Q16.1 "Email likho" ko achhe prompt mein badlo.
Q16.2 System aur user message mein kya-kya jayega: "Hindi mein bolo", "aaj ka mausam batao", "tum doctor nahi ho".
Q16.3 `prompt` mein `example` hissa jodo.

## 17. Saaf bolo, poori baat bolo

### Kahani
Papa bole: "Woh cheez le aana." Kaunsi cheez? Kitni? Kahan se? Ab bole: "Sharma ji ki dukaan se 1 kilo basmati chawal." Ab galti kaise hogi!

### Matlab kya hai
- **Saaf raho (specific)** = kya chahiye, kitna, kiske liye.
- **Jaankari do (context)** = model ko tumhari duniya nahi pata. Batao.
- **Sahi shabd (technical terms)** = "code tez karo" nahi, "is SQL query mein index lagao".

| Dhundhla | Saaf |
|---|---|
| Achha likho | 80 shabd, dostana, grahak ke liye |
| Yeh theek karo | Line 12 par `KeyError` hai. Fix karo, baaki mat chhedo |
| Data dekho | Har mahine ki kul bikri ka table do |

### Code
Jo jaankari data hai use nishaan ke beech rakho, taaki model hukum aur data alag samjhe:

```python
def saaf_prompt(email):
    return f"""Grahak ki email ko ek label do.

Labels: refund, delivery, taareef
Kiske liye: support team, jo label dekh kar email baantti hai.
Agar do label lagein to jo zyada zaroori ho woh do.

<email>
{email}
</email>

Sirf label likho, aur kuch nahi."""

print(saaf_prompt("Do hafte ho gaye, parcel nahi aaya."))

DHUNDHLA = {"achha", "jaldi", "kuch", "thoda", "theek"}

def dhundhle_shabd(prompt):
    return sorted(DHUNDHLA & set(prompt.lower().split()))

print(dhundhle_shabd("Kuch achha sa likho aur thoda chhota"))
```

### Line by line
- `<email>` jaise nishaan data ki deewar hain. Shabd kuch bhi ho sakta hai.
- "Kiske liye" batane se model sahi faisla karta hai.
- "Do label lagein to" wali line **mushkil haalat** pehle se sambhalti hai.
- `dhundhle_shabd` ek chhota checker hai jo tumhare prompt mein kamzor shabd pakadta hai.

### Galti mat karna
Sirf "yeh mat karo" ki list mat do. Batao ki **kya karna hai**. "Lamba mat likho" se behtar "2 vaakya likho".

### Yaad rakho
Socho: naya insaan yeh padh kar sahi kaam kar payega? Nahi, to model bhi nahi.

### Practice
Q17.1 "Mera code dekho" ko saaf banao.
Q17.2 Prompt mein data ko nishaan ke beech rakhne ka faayda kya hai?
Q17.3 `saaf_prompt` ko badlo ki `labels` list bahar se aaye.
Q17.4 In mein sahi technical shabd kya hoga: "website dheere khulti hai", "program beech mein band ho gaya".

## 18. Example do, dhaancha batao

### Kahani
Rangoli banani ho to lambi baat se achha hai ek photo dikha do. "Aisi banao." Model ko bhi **namoona** dikhao.

### Matlab kya hai
- **Few-shot** = prompt mein 2-5 namoone dena. **Zero-shot** = bina namoona.
- **Length aur format** = kitna lamba, kis shakal mein: list, table, JSON.
- Program ko jawab padhna hai to **JSON** maango aur **check** karo.

### Code
```python
import json
from pydantic import BaseModel, ValidationError
from nakli import NakliModel

class Email(BaseModel):
    label: str
    jaldi: bool

NAMOONE = [
    ("Paise kab milenge?", {"label": "refund", "jaldi": True}),
    ("Bahut badhiya kapda!", {"label": "taareef", "jaldi": False}),
]

def messages_banao(email):
    m = [{"role": "system", "content": "Sirf JSON do: label, jaldi"}]
    for sawaal, jawab in NAMOONE:
        m.append({"role": "user", "content": sawaal})
        m.append({"role": "assistant", "content": json.dumps(jawab)})
    return m + [{"role": "user", "content": email}]

def label_do(model, email, baar=2):
    m = messages_banao(email)
    for _ in range(baar):
        text = model(m)["text"]
        try:
            return Email.model_validate_json(text)
        except ValidationError as e:
            galti = e.errors()[0]["msg"]
            print("Galat jawab:", text, "|", galti[:30])
            m += [{"role": "assistant", "content": text},
                  {"role": "user", "content": f"Galti: {galti}"}]
    raise ValueError("Model sahi JSON nahi de paya")

model = NakliModel("Label hai refund",
                   '{"label": "delivery", "jaldi": true}')
print(label_do(model, "Parcel kahan hai??"))
print("Doosri baar model ne", len(model.dekha[1]), "messages dekhe")
```

### Line by line
- Namoone aise likhe jaise pehle ki baatcheet ho.
- `model_validate_json` JSON kholta bhi hai aur niyam bhi check karta hai.
- Galat jawab aaya to **galti batakar** dobara poocha. Sirf dobara poochne se yeh behtar hai.
- Kai APIs mein **structured output** hota hai: tum schema dete ho aur model usi shakal mein jawab deta hai. Mile to wahi use karo, check phir bhi rakho.

### Galti mat karna
Saare namoone ek jaise mat do. Teeno "refund" ke hue to model har cheez ko refund bolega.

### Yaad rakho
Namoona dikhao, shakal batao, aur jawab ko hamesha check karo.

### Practice
Q18.1 Teesra namoona jodo jo mushkil ho: taareef bhi, shikayat bhi.
Q18.2 Model kabhi JSON ko ```` ``` ```` nishaan mein lapet deta hai. `saaf_json(text)` banao jo use khole.
Q18.3 `label` mein sirf teen shabd allowed karo. Pydantic se kaise?
Q18.4 "Chhota jawab do" ki jagah 3 behtar tareeke likho.

## 19. Prompt ko test karo

### Kahani
Chai banayi, chakhi, cheeni kam lagi, daali, phir chakhi. Pehli baar mein perfect chai kisi ki nahi banti. Prompt bhi chakhna padta hai. Aur ek nahi, **kai cup** chakho.

### Matlab kya hai
- **Iterate** = likho, chalao, galti dekho, ek cheez badlo, phir chalao.
- **Test set** = sawaal aur unke sahi jawab ki list.
- **Score** = kitne sahi aaye.

### Code
Yahan do "model" nakli hain. Woh dikhate hain ki kharab aur achhe prompt ka farak kaise **naapte** hain:

```python
TEST = [
    ("Paise wapas do", "refund"),
    ("Parcel nahi aaya", "delivery"),
    ("Kapda mast hai", "taareef"),
    ("Parcel toota hai, paise wapas do", "refund"),
]

def prompt_v1(email):            # maan lo prompt v1 se aisa jawab aaya
    return "delivery" if "parcel" in email.lower() else "refund"

def prompt_v2(email):            # niyam jode: "paise ki baat pehle"
    e = email.lower()
    if "paise" in e:
        return "refund"
    return "delivery" if "parcel" in e else "taareef"

def naapo(naam, func):
    galat = [(e, sahi, func(e)) for e, sahi in TEST if func(e) != sahi]
    print(f"{naam}: {len(TEST) - len(galat)}/{len(TEST)} sahi")
    for e, sahi, mila in galat:
        print(f"   {e!r}: chahiye {sahi}, mila {mila}")

naapo("v1", prompt_v1)
naapo("v2", prompt_v2)
```

### Line by line
- `TEST` mein aakhri example jaan-boojh kar mushkil hai.
- `naapo` sirf score nahi, **galat wale** bhi dikhata hai. Wahi batate hain ki prompt mein kya jodna hai.
- Asli kaam mein `prompt_v1` ke andar model ko call hoga.

### Galti mat karna
Ek hi baar chala kar "ho gaya" mat bolo. Model ka jawab har baar badal sakta hai. Har test 3-5 baar chalao.

### Yaad rakho
Ek badlaav, poora test, score likho. Phir agla badlaav.

### Practice
Q19.1 `TEST` mein 2 mushkil emails jodo.
Q19.2 Ek saath 4 cheezein badal di aur score badha. Isme dikkat kya hai?
Q19.3 `kai_baar(func, email, n)` banao jo bataye ki kaunsa jawab kitni baar aaya.
Q19.4 v2 ne naye test pass kiye par ek purana fail. Kya karoge?

## 20. Sochne ke tareeke: CoT aur ToT

### Kahani
Ganit ke teacher bolte hain "steps dikhao". Steps likhne se galti pakdi jaati hai. Yeh **Chain of Thought** hai. Aur bhool-bhulaiya mein tum kai raaste dekhte ho, galat raasta chhod dete ho. Yeh **Tree of Thought** hai.

### Matlab kya hai
- **Chain of Thought (CoT)** = jawab se pehle step by step sochna. Ek seedhi line.
- **Tree of Thought (ToT)** = har step par kai option, unhe number do, achhe wale aage badhao.
- ToT mein model ko bahut baar bulana padta hai, isliye mehanga hai.

### Code
CoT: sochna alag, jawab alag maango, taaki program jawab nikaal sake:

```python
import re
from nakli import NakliModel

model = NakliModel("""3 dabbe, har ek mein 4 laddu: 3 * 4 = 12.
5 kha liye: 12 - 5 = 7.
JAWAB: 7""")

def cot(model, sawaal):
    text = model([{"role": "user", "content":
        sawaal + "\nStep by step socho. Aakhri line: JAWAB: <number>"
    }])["text"]
    m = re.search(r"JAWAB:\s*(-?\d+)", text)
    return int(m[1]) if m else None

print(cot(model, "3 dabbe, har ek mein 4 laddu, 5 kha liye. Bache?"))
```

ToT: 1 se shuru, 3 kadam mein 11 tak pahuncho. Yahan option aur score code deta hai, asli mein model bhi de sakta hai:

```python
KADAM = {"+3": lambda n: n + 3, "x2": lambda n: n * 2,
         "-1": lambda n: n - 1}
MANZIL = 11

def tree(shuru, gehrai, rakho=3):
    raaste = [(shuru, [])]
    for g in range(gehrai):
        naye = [(f(n), r + [k]) for n, r in raaste
                for k, f in KADAM.items()]
        naye.sort(key=lambda x: abs(MANZIL - x[0]))
        raaste = naye[:rakho]
        print("step", g + 1, [(n, " ".join(r)) for n, r in raaste])
        if raaste[0][0] == MANZIL:
            return raaste[0][1]
    return None

print("Raasta:", tree(1, 3))
```

### Line by line
- `JAWAB:` wali line se regex ne number nikaal liya. Bina iske program kaise dhoondta?
- `naye` mein har raaste ke saare option aaye.
- `naye[:rakho]` ne sirf achhe 3 rakhe. Ise **beam search** kehte hain.

### Galti mat karna
Reasoning model ko "step by step socho" bolna aksar zaroori nahi, woh khud sochta hai. Aur likhe hue steps hamesha asli kaaran nahi hote. Jawab alag se check karo.

### Yaad rakho
CoT = ek raasta, steps ke saath. ToT = kai raaste, achha chuno.

### Practice
Q20.1 `cot` ko badlo ki `JAWAB` na mile to ek baar aur poochhe.
Q20.2 `MANZIL = 14` karo. Pehle `rakho=3`, phir `rakho=1` se chalao. Ek mein raasta nahi milta. Kyun?
Q20.3 **Self-consistency**: 5 baar CoT chalao aur sabse zyada aane wala jawab lo. Banao.
Q20.4 "Bharat ki rajdhani kya hai" ke liye ToT kyun bekaar hai?

## Revision Test 3

R3.1 Achhe prompt ke 5 hisse likho.
R3.2 Is prompt mein 3 kamiyan dhoondo: "Data dekh kar achha sa report jaldi bana do."
R3.3 Few-shot kab use karoge aur kab nahi?
R3.4 `naapo` ka score 95% hai. Kya prompt taiyaar hai? 2 baatein aur poochho.
R3.5 `nikalo(text)` banao jo `RATING: 4/5` se 4 nikale, na mile to `None`.

## Project 3: Prompt Jaanch Kit

**Goal:** Ek tool jo do prompts ko same test set par chala kar bataye ki kaunsa behtar hai, aur galtiyan dikhaye.

**Kaise dikhega:**

```text
v1: 2/4 sahi, format galat 1
v2: 4/4 sahi, format galat 0
Jeeta: v2
v2 mein theek hue: ['Parcel nahi aaya', 'Kapda mast hai']
v2 mein bigde: []
```

**Niyam:**

- Model JSON de: `{"label": "..."}`. JSON kharab ho to use **format galat** gino.
- Test set ek list mein ho, model aur prompt function bahar se aayein.
- Batao ki v2 mein kya theek hua aur kya **bigda**.

**Steps:**

1. Do nakli models banao jinke jawab pehle se likhe hon.
2. `chalao(model, prompt, test)` har test ka result de.
3. `tulna(a, b)` dono ka farak nikale.

**Extra challenge:** Har prompt ke andaze se tokens bhi dikhao. Same score ho to chhota prompt jeete.
