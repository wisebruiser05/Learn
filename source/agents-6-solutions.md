### Q35.1
(a) Chhoti. (b) Lambi, profile mein. (c) Lambi, kissa (episodic) hai.
### Q35.2
```python
def khidki(messages, shabd_had):
    rakho, jod = [], 0
    for m in reversed(messages):
        n = len(m.split())
        if jod + n > shabd_had:
            break
        rakho.insert(0, m)
        jod += n
    return rakho

print(khidki(["ek do teen", "chaar paanch", "chhe"], 4))
```
### Q35.3
`self.baatein.pop(session, None)`. Tab bulao jab user "nayi baat shuru" dabaye, logout kare ya baatcheet bahut purani ho jaye.
### Q35.4
Sab mit jayega, kyunki woh RAM mein hai. Messages ko database mein rakho (`session`, `role`, `content`, `samay`).
### Q36.1
Haan: "5th class mein hoon" (par agle saal badlega, tareekh rakho) aur "Hinglish mein baat karo". Nahi: "aaj barish hai" (kal bekaar) aur card number (kabhi nahi).
### Q36.2
```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("create table profile (user text, kya text, value text)")
db.execute("insert into profile values ('u1', 'pasand', 'cricket')")

def bhool_jao(kya: str) -> str:
    """User ka ek fact mitata hai."""
    with db:
        n = db.execute("delete from profile where user = ? and kya = ?",
                       ("u1", kya)).rowcount
    return "mita diya" if n else f"{kya} yaad hi nahi tha"

print(bhool_jao("pasand"))
print(bhool_jao("pasand"))
```
### Q36.3
`insert or replace` aur `primary key (user, kya)` ki wajah se `pasand` ab sirf football hoga, cricket mit jayega. Agar dono pasand rakhni hain to alag table banao jisme ek user ki kai pasand ho.
### Q36.4
```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("""create table profile (user text, kya text, value text,
              likha text default current_date,
              primary key (user, kya))""")
db.execute("insert into profile (user, kya, value) "
           "values ('u1', 'class', '5')")
row = db.execute("select kya, value, likha is not null "
                 "from profile").fetchone()
print(row)
```
Tareekh se pata chalta hai ki fact kitna purana hai. "Class 5" do saal baad galat hoga.
### Q36.5
1. Baatcheet khatam hone par poori chat model ko do. 2. Bolo: "Sirf user ke pakke facts JSON mein do: `[{kya, value}]`. Na ho to khaali list." 3. Pydantic se check karo. 4. `ALLOWED` list se chhaanto. 5. Database mein likho. Tool ke andar aaye text se facts mat banao, sirf user ki baat se.
### Q37.1
(a) Semantic. (b) Episodic. (c) Episodic. Aise kai kisson se ek semantic fact ban sakta hai: "user ko chhote jawab pasand hain".
### Q37.2
```python
def chhaanto(mile, kam_se_kam=0.6):
    return [m for m in mile if m[0] >= kam_se_kam]

mile = [(0.71, "allergy"), (0.48, "Goa")]
print(chhaanto(mile))
print(chhaanto([(0.41, "Goa")]) or "Kuch yaad nahi")
```
### Q37.3
```python
import numpy as np
from fastembed import TextEmbedding

model = TextEmbedding("BAAI/bge-small-en-v1.5")
texts, vecs = [], []

def rakho(text):
    v = next(iter(model.embed([text])))
    if vecs and max(float(v @ w) for w in vecs) > 0.95:
        return "pehle se hai"
    texts.append(text); vecs.append(v)
    return "rakha"

print(rakho("Riya likes cricket"))
print(rakho("Riya likes cricket."))
print(rakho("Riya has a dog"))
```
### Q37.4
Barabar matlab wali yaadon mein nayi upar aayegi. Par number bada rakha to bekaar nayi yaad zaroori purani ko hara degi. Allergy din 1 ki hai! Isliye yeh jod chhota rakho aur test karo.
### Q37.5
Profile: chhote pakke facts jo hamesha chahiye (naam, allergy). SQL: exact cheez (order number, tareekh, ginti). Vector: "milti-julti baat" dhoondni ho.
### Q38.1
Chhoti memory, profile table, vector memory, summaries, logs aur backup. Files bhi. Isliye shuru se har jagah user id likho.
### Q38.2
```python
def lamba_hai(messages, shabd_had):
    return sum(len(m["content"].split()) for m in messages) > shabd_had

chat = [{"content": "ek do teen"}, {"content": "chaar paanch"}]
print(lamba_hai(chat, 10), lamba_hai(chat, 4))
```
`chhota_karo` ki pehli shart `if not lamba_hai(messages, had): return messages` kar do.
### Q38.3
```python
class TTL:
    def __init__(self):
        self.yaad = {}

    def rakho(self, text, aaj, din):
        self.yaad[text] = aaj + din

    def nikalo(self, aaj):
        self.yaad = {t: d for t, d in self.yaad.items() if d >= aaj}
        return list(self.yaad)

m = TTL()
m.rakho("OTP bheja", aaj=1, din=1)
m.rakho("Trip March mein", aaj=1, din=90)
print(m.nikalo(aaj=2))
print(m.nikalo(aaj=5))
```
### Q38.4
Yaadein jaldi dhundhli hongi: 7 din mein aadhi, 14 din mein chauthai. News wale agent ke liye achha, doctor wale ke liye khatarnaak.
```python
for aadha in (7, 30):
    print(aadha, [round(0.5 ** (d / aadha), 2) for d in (0, 7, 30)])
```
### Q38.5
Zaroori cheezon ki list banao (naam, tareekh, paise) aur code se check karo ki asli messages ke numbers summary mein hain ya nahi. Nahi hain to dobara summary maango. Asli messages bhi database mein rakho.
### R6.1
Chhoti prompt mein, lambi database mein. Chhoti baatcheet tak, lambi baad mein bhi. Chhoti ki had context window, lambi mein jagah bahut.
### R6.2
1. Database ya vector search mein user id se chhaantna bhool gaye. 2. Ek hi `Agent` object ya global list sab users ke liye use ho rahi hai.
### R6.3
Episodic: "Kal main cycle se gira." Semantic: "Cycle mein do pahiye hote hain."
### R6.4
Nahi. Yaad prompt mein jayegi, logs mein jayegi, model company ko jayegi. Card ke liye payment service ka token use hota hai, number nahi.
### R6.5
```python
def aakhri_n(messages, n):
    system = [m for m in messages[:1] if m["role"] == "system"]
    baaki = messages[len(system):]
    return system + (baaki[-n:] if n > 0 else [])

chat = [{"role": "system", "c": 0}] + [{"role": "user", "c": i}
                                       for i in range(1, 6)]
print([m["c"] for m in aakhri_n(chat, 2)])
```
`n = 0` ka dhyan: `baaki[-0:]` poori list de deta!
### R6.6
System message, user profile, purani baaton ki summary, sawaal se milti 2-3 yaadein, aur aakhri 5-10 messages poore.
### P6
```python file=yaad.py
import sqlite3
import numpy as np
from fastembed import TextEmbedding

MODEL = TextEmbedding("BAAI/bge-small-en-v1.5")

class Yaad:
    def __init__(self, file, aaj=1):
        self.db = sqlite3.connect(file)
        self.aaj = aaj
        self.db.executescript("""
          create table if not exists fact (user text, kya text,
            value text, primary key (user, kya));
          create table if not exists kissa (user text, text text,
            vec blob, din int);""")

    def fact(self, user, kya, value):
        with self.db:
            self.db.execute("insert or replace into fact values (?,?,?)",
                            (user, kya, value))

    def kissa(self, user, text):
        v = next(iter(MODEL.embed([text]))).astype(np.float32)
        with self.db:
            self.db.execute("insert into kissa values (?,?,?,?)",
                            (user, text, v.tobytes(), self.aaj))

    def dhoondo(self, user, sawaal, k=1, kam_se_kam=0.5):
        with self.db:                      # extra: 90 din baad hatao
            self.db.execute("delete from kissa where ? - din > 90",
                            (self.aaj,))
        q = next(iter(MODEL.query_embed([sawaal]))).astype(np.float32)
        rows = self.db.execute("select text, vec from kissa "
                               "where user = ?", (user,))
        s = sorted(((float(np.frombuffer(v, np.float32) @ q), t)
                    for t, v in rows), reverse=True)
        return [t for n, t in s[:k] if n >= kam_se_kam]

    def system_text(self, user, sawaal):
        f = self.db.execute("select kya, value from fact where user = ?",
                            (user,)).fetchall()
        facts = "; ".join(f"{k}: {v}" for k, v in f) or "kuch nahi"
        kisse = "; ".join(self.dhoondo(user, sawaal)) or "kuch nahi"
        return f"Profile: {facts} | Yaadein: {kisse}"

    def sab_bhoolo(self, user):
        with self.db:
            for table in ("fact", "kissa"):
                self.db.execute(f"delete from {table} where user = ?",
                                (user,))
```
```python
from chota_agent import Agent
from nakli import NakliModel, tool
from yaad import Yaad

def agent(yaad, user, sawaal, model):
    def fact_rakho(kya: str, value: str) -> str:
        """Pakka fact yaad rakho."""
        yaad.fact(user, kya, value)
        return "ok"

    def kissa_rakho(text: str) -> str:
        """Hui baat yaad rakho, English mein ek line."""
        yaad.kissa(user, text)
        return "ok"

    a = Agent(model, [fact_rakho, kissa_rakho],
              yaad.system_text(user, sawaal), dikhao=False)
    return a(sawaal), a.messages[0]["content"]

jawab, _ = agent(Yaad("dost.db", aaj=1), "u1",
    "I am Riya and I want to learn guitar", NakliModel(
        tool("fact_rakho", kya="naam", value="Riya"),
        tool("kissa_rakho", text="Riya wants to learn guitar"),
        "Yaad rakh liya, Riya!"))
print("Din 1:", jawab)

yaad = Yaad("dost.db", aaj=2)          # naya object, purani file
jawab, system = agent(yaad, "u1", "How is my music going?",
                      NakliModel("Guitar kaisa chal raha hai, Riya?"))
print("Din 2 system:", system)
print("Din 2:", jawab)

print("Doosra user:", yaad.system_text("u2", "music?"))
yaad.sab_bhoolo("u1")
print("Bhoolne ke baad:", yaad.system_text("u1", "music?"))
```
Table ka naam SQL mein `f"{table}"` se diya, kyunki table ke naam ke liye `?` nahi chalta. Yeh safe hai kyunki naam hamari apni list se hain, user se nahi.
