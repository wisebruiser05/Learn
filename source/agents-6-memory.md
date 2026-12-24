# Part 6: Agent ki yaaddasht

## 35. Memory kya hai, aur chhoti yaaddasht

### Kahani
Ek film mein hero har 10 minute mein sab bhool jaata hai. Isliye woh **parchi** likhta hai. LLM bhi waisa hi hero hai: har request ke baad sab saaf. Memory uski parchi hai.

### Matlab kya hai
- **Agent memory** = pichhli baatein bachana aur sahi waqt par wapas dikhana.
- **Short term memory (chhoti)** = abhi ki baatcheet. Prompt ke andar rehti hai (context window).
- **Long term memory (lambi)** = kal bhi yaad rahe. File, database ya vector DB mein.

| | Chhoti | Lambi |
|---|---|---|
| Kahan | prompt mein | database mein |
| Kab tak | is baatcheet tak | jab tak hatao nahi |
| Had | context window | lagbhag nahi |

### Code
Har baatcheet ki alag chhoti memory, taaki logon ki baat mix na ho:

```python
class ChhotiMemory:
    def __init__(self, aakhri=4):
        self.aakhri = aakhri
        self.baatein = {}                    # session_id -> messages

    def jodo(self, session, role, content):
        self.baatein.setdefault(session, []).append(
            {"role": role, "content": content})

    def prompt(self, session, system):
        purani = self.baatein.get(session, [])[-self.aakhri:]
        return [{"role": "system", "content": system}] + purani

m = ChhotiMemory(aakhri=2)
m.jodo("riya", "user", "Main Riya hoon")
m.jodo("riya", "assistant", "Namaste Riya!")
m.jodo("aman", "user", "Main Aman hoon")
m.jodo("riya", "user", "Mera naam?")

for x in m.prompt("riya", "Dost bano"):
    print(x["role"], "|", x["content"])
print("Aman ke messages:", len(m.prompt("aman", "Dost bano")) - 1)
```

### Line by line
- `session` har baatcheet ka number hai. Riya ko Aman ki baat kabhi nahi dikhni chahiye.
- `[-self.aakhri:]` sirf aakhri kuch messages. Ise **sliding window** (khisakti khidki) kehte hain.
- Khidki 2 ki thi, to "Main Riya hoon" nikal gaya. "Namaste Riya!" bacha, isliye yahan naam mil jayega. Ek baat aur hui to woh bhi gaya!

### Galti mat karna
Sabki memory ek hi list mein mat rakho. Ek user ka raaz doosre ko dikh jayega. Yeh sirf bug nahi, bada suraksha hadsa hai.

### Yaad rakho
Model bhulakkad hai. Yaad rakhna tumhare code ka kaam hai.

### Practice
Q35.1 Chhoti ya lambi memory? (a) abhi poocha gaya sawaal, (b) user ki janmdin ki tareekh, (c) kal ki shikayat.
Q35.2 `aakhri` ko messages ki jagah shabdon ki had se chalao.
Q35.3 `saaf(session)` method banao. Yeh kab bulaoge?
Q35.4 Server band hua to `baatein` ka kya hoga? Kya karoge?

## 36. Lambi yaaddasht aur User profile

### Kahani
Purane dukaandaar ko tumhara naam, pasand aur udhaar sab yaad hai, kyunki uske paas **bahi-khaata** hai. Agent ka bahi-khaata database hai.

### Matlab kya hai
- **Long term memory** = facts jo baatcheet ke baad bhi rehte hain.
- **User profile** = har user ke pakke facts: naam, bhasha, pasand, manzil.
- Do kaam: **likhna** (kab, kya) aur **padhna** (kab, kitna).

### Code
```python
import sqlite3
from chota_agent import Agent
from nakli import NakliModel, tool

class Profile:
    ALLOWED = {"naam", "bhasha", "pasand", "class"}

    def __init__(self, file):
        self.db = sqlite3.connect(file)
        self.db.execute("""create table if not exists profile
            (user text, kya text, value text, primary key (user, kya))""")

    def likho(self, user, kya, value):
        if kya not in self.ALLOWED:
            raise ValueError(f"Sirf yeh yaad rakhte hain: "
                             f"{sorted(self.ALLOWED)}")
        with self.db:
            self.db.execute("insert or replace into profile "
                            "values (?, ?, ?)", (user, kya, value))

    def text(self, user):
        rows = self.db.execute("select kya, value from profile "
                               "where user = ? order by kya", (user,))
        return "; ".join(f"{k}: {v}" for k, v in rows) or "kuch nahi"

def naya_agent(user, model):
    p = Profile("yaad.db")

    def yaad_rakho(kya: str, value: str) -> str:
        """User ka pakka fact yaad rakhta hai. kya: naam, pasand..."""
        p.likho(user, kya, value)
        return "yaad rakh liya"

    system = f"User ke baare mein: {p.text(user)}"
    return Agent(model, [yaad_rakho], system)

somvaar = naya_agent("u1", NakliModel(
    tool("yaad_rakho", kya="naam", value="Riya"),
    tool("yaad_rakho", kya="pasand", value="cricket"),
    "Yaad rakhungi, Riya!"))
print(somvaar("Main Riya hoon, cricket pasand hai"))

mangalvaar = naya_agent("u1", NakliModel(
    lambda m: "Mujhe pata hai -> " + m[0]["content"]))
print(mangalvaar("Mere baare mein kya pata hai?"))
```

### Line by line
- Mangalvaar ko **naya agent** bana. Phir bhi yaad hai, kyunki database wahi hai.
- `user` tool ke args mein nahi hai. Model kisi aur ka profile badal hi nahi sakta.
- `ALLOWED` list se password jaisi cheez memory mein nahi jaati.
- Profile chhota hai, isliye poora `system` mein daal diya. Badi memory ke liye agla chapter.

### Galti mat karna
Har baat yaad mat rakho. "Aaj bhook lagi hai" kal bekaar hai. Aur user ko apni memory **dekhne aur mitane** ka haq do.

### Yaad rakho
Pakke facts database mein, user ka id login se.

### Practice
Q36.1 In mein se kya yaad rakhoge: "main 5th class mein hoon", "aaj barish hai", "mera card number...", "Hinglish mein baat karo"?
Q36.2 `bhool_jao(kya)` tool jodo.
Q36.3 User ne pehle "cricket" bola, phir "ab football pasand hai". Code kya karega?
Q36.4 Har fact ke saath likhne ki tareekh bhi rakho.
Q36.5 Baatcheet ke baad **khud** facts nikalne wala kadam kaise banaoge? Dhaancha likho.

## 37. Kahaniyan aur Facts: Vector memory

### Kahani
Tumhare dimaag mein do dabbe hain. Ek mein **kisse**: "pichhli Diwali par mama aaye the". Doosre mein **gyaan**: "Diwali par deep jalate hain". Agent ke bhi do dabbe hain.

### Matlab kya hai
- **Episodic memory** = kya **hua tha**, kab. Kisse aur anubhav.
- **Semantic memory** = kya **sach hai**. Facts.
- **RAG aur vector database** = yaadon ko embedding bana kar rakho, aur milti-julti yaad nikalo.
- Vector database ke naam: pgvector (PostgreSQL), Qdrant, Chroma, Pinecone.

**Roadmap se alag:** Roadmap kehta hai episodic memory baatcheet ke baad kho sakti hai. Asal mein farak **kitni der** ka nahi, **kis tarah ki** yaad ka hai. Episodic memory bhi database mein lambe samay tak rakhi jaati hai.

### Code
```python
import numpy as np
from fastembed import TextEmbedding

class VectorMemory:
    def __init__(self):
        self.model = TextEmbedding("BAAI/bge-small-en-v1.5")
        self.yaadein, self.vec = [], []

    def rakho(self, user, prakaar, text, din):
        self.yaadein.append((user, prakaar, text, din))
        self.vec.append(next(iter(self.model.embed([text]))))

    def nikalo(self, user, sawaal, k=2, prakaar=None):
        q = next(iter(self.model.query_embed([sawaal])))
        mile = [(float(v @ q), text, din)
                for v, (u, p, text, din) in zip(self.vec, self.yaadein)
                if u == user and prakaar in (None, p)]
        return sorted(mile, reverse=True)[:k]

m = VectorMemory()
m.rakho("riya", "semantic", "Riya is allergic to peanuts", 1)
m.rakho("riya", "episodic", "Riya booked a train to Goa", 12)
m.rakho("riya", "episodic", "The cake order arrived late", 20)
m.rakho("aman", "semantic", "Aman loves peanuts", 3)

for s, text, din in m.nikalo("riya", "Which snacks are unsafe?", 1):
    print(f"{s:.2f} din {din}: {text}")
for s, text, din in m.nikalo("riya", "What went wrong last time?", 1,
                             prakaar="episodic"):
    print(f"{s:.2f} din {din}: {text}")
```

### Line by line
- Har yaad ke saath user, prakaar aur din rakha. Ise **metadata** kehte hain.
- **Pehle user se chhaanta**, phir milaya. Aman ki yaad Riya ko kabhi nahi milegi.
- "snacks unsafe" se "allergic to peanuts" mila, jabki ek bhi shabd same nahi tha.
- Yahan har yaad ko ek-ek karke dekha. Lakhon yaadon mein vector database **index** se yeh kaam jaldi karta hai.

### Galti mat karna
Vector search **hamesha** kuch na kuch deta hai, chahe bekaar ho. Kam score wali yaad mat dikhao. Aur allergy jaisi zaroori baat ko search ke bharose mat chhodo. Use profile mein rakho jo hamesha dikhe.

### Yaad rakho
Episodic = kya hua. Semantic = kya sach hai. Dono ko matlab se dhoondo.

### Practice
Q37.1 Episodic ya semantic? (a) "Riya vegetarian hai", (b) "3 March ko payment fail hua", (c) "Pichhli baar chhota jawab pasand aaya".
Q37.2 `nikalo` mein kam se kam score ki had jodo.
Q37.3 Wahi yaad do baar aaye to dobara mat rakho. Score 0.95 se zyada ho to purani rakho.
Q37.4 Nayi yaad ko thoda zyada number do: `score + 0.01 * din`. Kya farak padta hai?
Q37.5 Profile, SQL aur vector memory: kaunsi kab?

## 38. Chhota karna aur bhoolna

### Kahani
School bag mein saal bhar ki copies daalte jao to kandha toot jayega. Samajhdaar bachcha **notes** bana leta hai aur purani copy ghar par rakh deta hai. Kuch cheezein phenk bhi deta hai.

### Matlab kya hai
- **Summarization / compression** = purani baatein chhoti karke rakhna.
- **Forgetting / aging** = purani aur bekaar yaad ko hatana ya peeche karna.
- **TTL** (time to live) = itne din baad khud hat jaye.

### Code
Purani baatein summary mein, nayi jaisi ki taisi:

```python
from nakli import NakliModel

def chhota_karo(model, messages, had=6, taaza=2):
    if len(messages) <= had:
        return messages
    system, purani = messages[0], messages[1:-taaza]
    text = "\n".join(f"{m['role']}: {m['content']}" for m in purani)
    summary = model([{"role": "user", "content":
        "Naam, faisle aur baaki kaam bachate hue chhota karo:\n" + text
    }])["text"]
    return [system, {"role": "user", "content":
                     "Ab tak ki baat: " + summary}] + messages[-taaza:]

chat = [{"role": "system", "content": "Madad karo"}]
for u, a in [("Main Riya", "Namaste"), ("Goa jaana hai", "Kab?"),
             ("5 March", "Budget?"), ("10,000", "Theek hai")]:
    chat += [{"role": "user", "content": u},
             {"role": "assistant", "content": a}]
model = NakliModel("Riya, Goa trip, 5 March. Budget poocha gaya.")
naya = chhota_karo(model, chat)
print(len(chat), "->", len(naya), "messages")
for m in naya:
    print(" ", m["role"], "|", m["content"])
```

Kaunsi yaad bhoolni hai? Har yaad ko number do:

```python
def zor(zaroori, din_purani, kitni_baar, aadha_din=30):
    taazgi = 0.5 ** (din_purani / aadha_din)
    return zaroori * taazgi + 0.1 * kitni_baar

YAADEIN = [("Aaj chai pi", 1, 40, 0), ("Allergy: moongphali", 10, 200, 6),
           ("Football dekha", 3, 5, 1), ("Purana pata", 4, 300, 0)]
PAKKI = {"Allergy: moongphali"}           # kabhi mat bhoolo

for text, z, din, baar in sorted(YAADEIN, key=lambda y: -zor(*y[1:])):
    n = zor(z, din, baar)
    rakho = text in PAKKI or n >= 0.5
    print(f"{n:5.2f} {'rakho' if rakho else 'BHOOLO':<6} {text}")
```

### Line by line
- Summary mein "naam, faisle, baaki kaam" bachane ko kaha. Bina bataye model zaroori baat bhi chhod sakta hai.
- `0.5 ** (din / 30)`: har 30 din mein taazgi aadhi. Dimaag bhi aise hi bhoolta hai.
- Jo yaad baar-baar kaam aayi uska number badha.
- `PAKKI` list: allergy kabhi nahi bhoolni, chahe number kuch bhi ho.

### Galti mat karna
Summary ki summary ki summary mat banate jao. Har baar thodi baat khoti hai. Asli messages database mein rakho, taaki zaroorat par wapas dekh sako.

### Yaad rakho
Nayi baat poori, purani chhoti, bekaar gayab, zaroori hamesha.

### Practice
Q38.1 User ne "meri saari yaadein mitao" bola. Kahan-kahan se mitana padega?
Q38.2 `chhota_karo` ko messages ki jagah shabdon ki had se chalao.
Q38.3 TTL wali memory banao: har yaad ke saath kitne din tak.
Q38.4 `aadha_din=7` karne se kya badlega? Socho, phir chalao.
Q38.5 Summary ne "budget 10,000" chhod diya. Kaise pakdoge?

## Revision Test 6

R6.1 Chhoti aur lambi memory mein 3 farak.
R6.2 Do users ki memory mix ho gayi. Do kaaran jo ho sakte hain?
R6.3 Episodic aur semantic ka ek-ek apna example.
R6.4 Kya vector memory se card number yaad rakhna theek hai? Kyun?
R6.5 `aakhri_n(messages, n)` likho jo system message hamesha bachaye.
R6.6 200 messages ki chat hai. Prompt mein kya-kya bhejoge?

## Project 6: Yaad Rakhne Wala Dost

**Goal:** Ek agent jo naam, pasand aur purani baatein **program band hone ke baad bhi** yaad rakhe, aur bolne par bhool jaye.

**Kaise dikhega:**

```text
Din 1: Yaad rakh liya, Riya!
Din 2 system: Profile: naam: Riya | Yaadein: Riya wants to learn guitar
Din 2: Guitar kaisa chal raha hai, Riya?
Bhoolne ke baad: Profile: kuch nahi | Yaadein: kuch nahi
```

**Niyam:**

- Profile SQLite mein, yaadein vector ke saath SQLite mein.
- Har cheez user id se alag.
- Prompt mein sirf sawaal se milti yaadein.
- `sab_bhoolo(user)` dono jagah se mitaye.

**Steps:**

1. `Yaad` class: `fact`, `kissa`, `system_text`, `sab_bhoolo`.
2. Vector ko `tobytes()` se database mein rakho aur `np.frombuffer` se wapas lao.
3. Do alag objects bana kar "Din 1" aur "Din 2" dikhao.

**Extra challenge:** 90 din purane kisse khud hat jayein.
