### Q16.1
"Tum school ke parent ho. Class teacher ko email likho ki Riya kal (mangalwar) bukhar ke kaaran nahi aayegi. 60 shabd tak, izzat se. Aakhir mein homework poochho. Subject line bhi do."
### Q16.2
System: "Hindi mein bolo" aur "tum doctor nahi ho", kyunki yeh pakke niyam hain. User: "aaj ka mausam batao", kyunki yeh abhi ka sawaal hai.
### Q16.3
```python
def prompt(kaam, niyam=(), example=None):
    hisse = [f"Kaam: {kaam}"]
    hisse += [f"- {n}" for n in niyam]
    if example:
        andar, bahar = example
        hisse.append(f"Example:\nInput: {andar}\nOutput: {bahar}")
    return "\n".join(hisse)

print(prompt("Ulta shabd do", ["2 shabd se kam"], ("garam", "thanda")))
```
### Q17.1
"Yeh Python function list ka average nikalta hai. Khaali list par `ZeroDivisionError` aata hai. Fix karo: khaali list par `None` do. Function ka naam mat badlo. Sirf badla hua function do." Aur neeche code.
### Q17.2
Model ko pata chalta hai ki yeh padhne ka data hai, hukum nahi. Email mein "sab delete karo" likha ho to uske hukum samajhne ka khatra kam hota hai. Par poora khatam nahi hota (Chapter 49).
### Q17.3
```python
def saaf_prompt(email, labels):
    return (f"Email ko ek label do.\nLabels: {', '.join(labels)}\n"
            f"<email>\n{email}\n</email>\nSirf label likho.")

print(saaf_prompt("Bill galat hai", ["bill", "doosra"]))
```
### Q17.4
"Page load time zyada hai", ya aur saaf: "Largest Contentful Paint 6 second hai". Doosra: "program crash hua" ya "exception aaya", saath mein error ka text.
### Q18.1
`("Kapda sundar hai par parcel 5 din late tha", {"label": "delivery", "jaldi": False})`. Isse model seekhta hai ki shikayat ho to taareef se pehle use dekho.
### Q18.2
```python
import json

NISHAAN = "`" * 3

def saaf_json(text):
    text = text.strip()
    if text.startswith(NISHAAN):
        text = text.split("\n", 1)[1]          # pehli line hatao
        text = text.rsplit(NISHAAN, 1)[0]      # aakhri nishaan hatao
    return json.loads(text)

print(saaf_json(NISHAAN + 'json\n{"a": 1}\n' + NISHAAN))
print(saaf_json('{"a": 2}'))
```
### Q18.3
```python
from typing import Literal
from pydantic import BaseModel, ValidationError

class Email(BaseModel):
    label: Literal["refund", "delivery", "taareef"]

print(Email(label="refund"))
try:
    Email(label="gussa")
except ValidationError as e:
    print(e.errors()[0]["msg"])
```
### Q18.4
"2 vaakya mein do." "Zyada se zyada 5 bullet, har ek 10 shabd tak." "Sirf haan ya na likho."
### Q19.1
`("Parcel mast time par aaya", "taareef")` aur `("Refund mil gaya, shukriya!", "taareef")`. Dono mein shabd dhokha dete hain, isliye achhe test hain.
### Q19.2
Pata nahi chalega ki kis badlaav se faayda hua. Ho sakta hai ek ne nuksaan bhi kiya ho. Ek-ek badlo.
### Q19.3
```python
import random
from collections import Counter

random.seed(3)

def model(email):
    return random.choice(["refund", "refund", "delivery"])

def kai_baar(func, email, n):
    return Counter(func(email) for _ in range(n))

print(kai_baar(model, "Paise do", 10))
```
Ek hi jawab baar-baar aaye to prompt pakka hai. Yahan aadha-aadha hai, yaani prompt kachcha hai.
### Q19.4
Purana fail hona **regression** hai. Dekho kaunsa zyada zaroori hai, prompt mein us haalat ka niyam ya namoona jodo, aur poora test phir chalao. Dono test hamesha list mein rakho.
### Q20.1
```python
import re
from nakli import NakliModel

def cot(model, sawaal, baar=2):
    m = [{"role": "user", "content": sawaal}]
    for _ in range(baar):
        text = model(m)["text"]
        mila = re.search(r"JAWAB:\s*(-?\d+)", text)
        if mila:
            return int(mila[1])
        m += [{"role": "assistant", "content": text},
              {"role": "user", "content": "Aakhri line mein JAWAB: do"}]
    return None

print(cot(NakliModel("Saat bache", "JAWAB: 7"), "Kitne bache?"))
```
### Q20.2
```python
KADAM = {"+3": lambda n: n + 3, "x2": lambda n: n * 2,
         "-1": lambda n: n - 1}

def tree(shuru, manzil, gehrai, rakho):
    raaste = [(shuru, [])]
    for _ in range(gehrai):
        naye = [(f(n), r + [k]) for n, r in raaste
                for k, f in KADAM.items()]
        naye.sort(key=lambda x: abs(manzil - x[0]))
        raaste = naye[:rakho]
        if raaste[0][0] == manzil:
            return raaste[0][1]
    return None

print("rakho=3:", tree(1, 14, 3, 3))
print("rakho=1:", tree(1, 14, 3, 1))
```
Doosre step par 8 manzil ke zyada paas lagta hai, 7 thoda door. `rakho=1` ne 7 ko chhod diya. Par 7 ka double 14 hota hai! Jo abhi achha lage woh aage bhi achha ho, zaroori nahi.
### Q20.3
```python
import re
from collections import Counter
from nakli import NakliModel

model = NakliModel("JAWAB: 7", "JAWAB: 7", "JAWAB: 12",
                   "JAWAB: 7", "pata nahi")
jawab = []
for _ in range(5):
    m = re.search(r"JAWAB:\s*(\d+)", model([])["text"])
    if m:
        jawab.append(int(m[1]))
print(jawab, "->", Counter(jawab).most_common(1)[0][0])
```
### Q20.4
Yahan raaste hai hi nahi, ek seedha fact hai. ToT mein 10-20 baar model bulana paise aur time ki barbaadi hai.
### R3.1
Kaam, jaankari, niyam, dhaancha, example.
### R3.2
Kaunsa data? "Achha" matlab kya? Lambai aur dhaancha nahi bataya. Kiske liye hai, yeh bhi nahi.
### R3.3
Karo jab shakal ya andaaz samjhana mushkil ho, ya labels milte-julte hon. Mat karo jab kaam aasaan ho, kyunki namoone har baar tokens lete hain.
### R3.4
1. Test set mein mushkil aur asli examples hain kya, aur kitne hain? 2. Jo 5% galat hue woh kitne khatarnaak hain? "Refund" ko "taareef" samajhna mehanga pad sakta hai.
### R3.5
```python
import re

def nikalo(text):
    m = re.search(r"RATING:\s*(\d)/5", text)
    return int(m[1]) if m else None

print(nikalo("Badhiya. RATING: 4/5"), nikalo("Badhiya"))
```
### P3
```python
import json
from nakli import NakliModel

TEST = [("Paise wapas do", "refund"), ("Parcel nahi aaya", "delivery"),
        ("Kapda mast hai", "taareef"), ("Paisa kata, refund?", "refund")]

def prompt_v1(e):
    return f"Label do: {e}"

def prompt_v2(e):
    return (f'Email: {e}\nLabels: refund, delivery, taareef.\n'
            'Sirf JSON do: {"label": "..."}')

def chalao(model, prompt, test):
    sahi, format_galat, tokens = {}, 0, 0
    for email, chahiye in test:
        p = prompt(email)
        tokens += len(p) // 4                 # andaza
        text = model([{"role": "user", "content": p}])["text"]
        try:
            mila = json.loads(text)["label"]
        except (json.JSONDecodeError, KeyError):
            format_galat += 1
            mila = None
        sahi[email] = mila == chahiye
    return {"sahi": sahi, "format": format_galat, "tokens": tokens}

def tulna(a, b):
    for naam, r in (("v1", a), ("v2", b)):
        print(f"{naam}: {sum(r['sahi'].values())}/{len(r['sahi'])} sahi, "
              f"format galat {r['format']}")
    # zyada sahi jeete; barabar ho to kam tokens wala
    number = lambda r: (sum(r["sahi"].values()), -r["tokens"])
    print("Jeeta:", "v2" if number(b) > number(a) else "v1")
    print("v2 mein theek hue:",
          [e for e in a["sahi"] if b["sahi"][e] and not a["sahi"][e]])
    print("v2 mein bigde:",
          [e for e in a["sahi"] if a["sahi"][e] and not b["sahi"][e]])

J = lambda label: json.dumps({"label": label})
m1 = NakliModel(J("refund"), "delivery hai", J("refund"), J("refund"))
m2 = NakliModel(J("refund"), J("delivery"), J("taareef"), J("refund"))
tulna(chalao(m1, prompt_v1, TEST), chalao(m2, prompt_v2, TEST))
```
