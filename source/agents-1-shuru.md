## Is book ko kaise padhein

Yeh book **AI Agents Roadmap** ke har topic ko sikhati hai. Pehle **Python book** aur **FastAPI book** padh lo. Functions, dictionary, class, decorators aur API aani chahiye.

**Har chapter ka tareeka wahi hai:** kahani, matlab, code, line by line, galti, practice.

**Hints:** har sawaal ke neeche hint hai. Pehle khud socho, phir hint padho, solution sabse aakhir mein.

**Kya paise lagenge?** Nahi. Asli AI model ko bulane ke paise lagte hain aur har baar jawab alag aata hai. Isliye hum aksar ek **nakli model** use karenge jo pehle se likhe jawab deta hai. Agent ka baaki saara code bilkul asli hai. Jahan nakli model hai, wahan likha hoga. Part 8 mein asli model jodna seekhenge.

**Do hisse:** Parts 1-9 agent banana sikhate hain. Parts 10-16 AI ko andar se kholte hain (tokenizer, inference, fine-tuning, RAG) aur phir use production tak le jaate hain. "AI kya hai" se shuru karna ho to pehle Part 10 padh lo, phir Part 1 par aao.

**Install karo:**

```sh norun
python -m venv venv
source venv/bin/activate
pip install "fastapi[standard]" numpy tiktoken fastembed mcp pytest
```

Parts 10-16 mein kuch aur libraries lagti hain. Inhe Part 10 shuru karte waqt install karna, kyunki PyTorch bada download hai:

```sh norun
pip install torch transformers datasets tokenizers peft trl
pip install scikit-learn matplotlib pillow pymupdf networkx
pip install redis pyjwt pyyaml opentelemetry-sdk httpx
```

Kuch examples mein alag frameworks ya database ka driver bhi aata hai (jaise LiteLLM, psycopg). Woh tabhi install karo jab us chapter par pahuncho.

**Roadmap ke saath kaise padhein?** Book ke aakhir mein **Topic Map** hai. Usme likha hai ki roadmap ka kaunsa topic kis chapter mein hai. Chapter khatam karo, phir roadmap page par us topic ko tick karo.

Kuch jagah **Roadmap se alag** likha milega. Wahan roadmap ki baat purani ya adhoori thi, isliye humne official docs dekh kar sahi baat likhi hai.

## Study Plan: tick lagate jao

{{TICKS}}

# Part 1: Taiyaari

## 1. Backend: parde ke peeche ka kaam

### Kahani
Natak mein stage par hero dikhta hai. Parde ke peeche log light, awaaz aur kapde sambhalte hain. App mein bhi do hisse hote hain. Jo dikhta hai woh **frontend**. Jo parde ke peeche kaam karta hai woh **backend**. AI agent zyada tar parde ke peeche rehta hai.

### Matlab kya hai
- **Backend** = server par chalne wala code.
- Uske teen kaam: request lena, data rakhna, niyam check karna.
- **Database** = jahan data hamesha ke liye rehta hai.
- Agent ko bhi yahi chahiye: koi kaam bheje, agent data dekhe, jawab de.

| Hissa | Natak mein | Agent mein |
|---|---|---|
| Frontend | stage | chat screen |
| API | parda uthane wala | agent ko message dena |
| Database | saamaan ka kamra | agent ki yaaddasht |

### Code
Ek chhota backend bina kisi server ke. Teeno kaam dekho:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("create table kaam (id integer primary key, text text)")

def naya_kaam(text):
    if not text.strip():
        return 422, "Khaali kaam nahi chalega"
    db.execute("insert into kaam (text) values (?)", (text,))
    return 201, "Likh liya"

def sab_kaam():
    rows = db.execute("select id, text from kaam").fetchall()
    return 200, rows

print(naya_kaam("Doodh lana"))
print(naya_kaam("  "))
print(sab_kaam())
```

### Line by line
- `create table` ne saamaan ka kamra banaya.
- `naya_kaam` pehle niyam check karta hai, phir data rakhta hai.
- `?` wali jagah value baad mein jaati hai. Isse koi SQL chupke se nahi ghusa sakta.
- `201`, `422`, `200` wahi status codes hain jo FastAPI book mein padhe the.

### Galti mat karna
Niyam sirf frontend mein mat lagao. Koi seedha backend ko request bhej sakta hai. Asli check hamesha backend mein ho.

### Yaad rakho
Backend = request lo, check karo, data rakho, jawab do.

### Practice
Q1.1 Food delivery app mein frontend, API aur database ka ek-ek kaam batao.
Q1.2 Upar ke code mein `hatao(id)` function jodo. Id na mile to `404` do.
Q1.3 Socho: agent ko database kyun chahiye? Do kaaran likho.

## 2. Terminal: likh kar kaam karao

### Kahani
Hotel mein do tareeke hain. Menu mein photo par ungli rakho, ya seedha bolo "do plate idli". Mouse photo wala tareeka hai. **Terminal** seedha bolne wala tareeka hai. Agent bhi terminal hi use karte hain, kyunki unke paas mouse wala haath nahi hota.

### Matlab kya hai
- **Terminal** = window jahan command likhte hain.
- **Command** = ek chhota hukum, jaise `ls`.
- **Folder ka raasta (path)** = file kahan rakhi hai.

| Command | Matlab |
|---|---|
| `pwd` | main kahan hoon |
| `ls` | yahan kya-kya hai |
| `mkdir` | naya folder |
| `cd` | folder ke andar jao |
| `cat` | file padh kar dikhao |
| `cp`, `mv`, `rm` | copy, sarkao, hatao |
| `grep` | text dhoondo |

### Code
```sh
pwd
mkdir agent
cd agent
echo "Namaste agent" > note.txt
echo "Kal test hai" >> note.txt
ls
cat note.txt
grep "test" note.txt
cat note.txt | wc -l
```

### Line by line
- `$` ke baad wala hissa humne likha. Baaki terminal ka jawab hai.
- `>` file mein likhta hai aur purana mita deta hai. `>>` neeche jodta hai.
- `|` ko **pipe** kehte hain. Pehli command ka jawab doosri ko milta hai. `wc -l` ne lines gini.
- Windows par yeh commands **Git Bash** ya **WSL** mein chalti hain.

### Galti mat karna
`rm` se hati file Trash mein nahi jaati, seedha gayab hoti hai. `rm` se pehle `ls` karke dekho ki sahi folder mein ho.

### Yaad rakho
`pwd` se pata karo kahan ho, `ls` se dekho kya hai, phir kaam karo.

### Practice
Q2.1 Commands likho: `school` folder banao, usme jao, `naam.txt` mein apna naam likho, phir file dikhao.
Q2.2 `>` aur `>>` mein kya farak hai? Ek example do.
Q2.3 `phal.txt` mein 4 phal likho aur `grep` se woh dikhao jinme `aa` hai.

## 3. Git: code ki time machine

### Kahani
Game mein tum **save point** banate ho. Haar gaye to wahin se shuru. **Git** code ka save point hai. Kuch bigad jaye to purane save par wapas jao. Agent code badal de to bhi tum dekh sakte ho ki usne kya badla.

### Matlab kya hai
- **Repository (repo)** = folder jiska Git dhyan rakhta hai.
- **Commit** = ek save point, ek chhote note ke saath.
- **Staging** (`git add`) = agle save mein kya jayega, woh chunna.
- **Branch** = code ki alag copy jahan darr ke bina prayog karo.
- **GitHub** = website jahan repo online rakhte hain.

### Code
Pehli baar sirf ek dafa apna naam batao:

```sh
git init -q -b main
git config user.name "Riya"
git config user.email "riya@example.com"
echo "print('Namaste')" > agent.py
git add agent.py
git commit -q -m "Pehla agent"
git log --oneline
```

Ab nayi branch mein badlaav karte hain:

```sh
git switch -q -c naya-jawab
echo "print('Kaise ho?')" >> agent.py
git diff
git commit -q -am "Doosri line jodi"
git switch -q main
cat agent.py
git merge -q naya-jawab
cat agent.py
```

### Line by line
- `git init` se folder repo ban gaya.
- `git add` ne chuna, `git commit` ne save kiya.
- `git diff` mein `+` wali line nayi hai.
- `main` par wapas aaye to nayi line gayab thi! Woh doosri branch mein surakshit thi.
- `git merge` ne dono ko mila diya.

### Galti mat karna
Password ya API key kabhi commit mat karo. Baad mein hatane par bhi woh purane save mein rehti hai. Aisi file ka naam `.gitignore` mein likho.

### Yaad rakho
Badlo, `add` karo, `commit` karo. Prayog hamesha branch mein.

### Practice
Q3.1 `add` aur `commit` ka farak ek kahani se samjhao.
Q3.2 Commands likho: repo banao, `a.txt` save karo, file badlo aur `git diff` dekho.
Q3.3 `.env` file mein tumhari key hai. Use Git se kaise bachaoge? Karke dikhao.
Q3.4 Agent se code badalwane se pehle nayi branch banana kyun achha hai?

## 4. REST API ko Python se bulana

### Kahani
FastAPI book mein tum hotel ke maalik the, menu tumne banaya tha. Ab tum **customer** ho. Agent bhi customer hai: mausam, search, email, sab ke liye woh doosron ki API ko phone karta hai.

### Matlab kya hai
- **REST** = API banane ka aam tareeka: cheez ka naam URL mein, kaam ka naam method mein.
- **httpx** = Python mein request bhejne ka tool. FastAPI ke saath aa jaata hai.
- **Header** = request ke saath chipki parchi, jaise "meri key yeh hai".
- **Timeout** = kitni der intezaar karna hai.

### Code
Practice ke liye apna chhota server chahiye. Yeh helper use peeche chala deta hai. Ise `server_helper.py` naam se rakh lo:

```python lib=server_helper.py
import threading, time
import uvicorn

def chalao(app, port):
    """App ko peeche chalata hai, taaki yahin se request bhejein."""
    config = uvicorn.Config(app, port=port, log_level="error")
    server = uvicorn.Server(config)
    threading.Thread(target=server.run, daemon=True).start()
    while not server.started:
        time.sleep(0.05)
    return f"http://127.0.0.1:{port}"
```

Ab server aur customer dono:

```python
import httpx
from fastapi import FastAPI, Header, HTTPException
from server_helper import chalao

app = FastAPI()
MAUSAM = {"delhi": 31, "shimla": 12}

@app.get("/mausam/{sheher}")
def mausam(sheher: str, x_key: str = Header()):
    if x_key != "meri-key":
        raise HTTPException(401, "Key galat hai")
    if sheher not in MAUSAM:
        raise HTTPException(404, "Sheher nahi mila")
    return {"sheher": sheher, "temp": MAUSAM[sheher]}

url = chalao(app, 8104)

def poochho(sheher, key="meri-key"):
    r = httpx.get(f"{url}/mausam/{sheher}",
                  headers={"X-Key": key}, timeout=5)
    if r.status_code == 200:
        return r.json()["temp"]
    return f"Gadbad {r.status_code}: {r.json()['detail']}"

print(poochho("shimla"))
print(poochho("mars"))
print(poochho("delhi", key="chor"))
```

### Line by line
- `httpx.get` ne request bheji. `headers` mein key gayi.
- `r.status_code` dekhe bina `r.json()` par bharosa mat karo.
- `401` = key galat, `404` = cheez nahi hai.
- `timeout=5` se program hamesha ke liye atakta nahi.

### Galti mat karna
Har gadbad par dobara try mat karo. `401` aur `404` dobara bhejne se theek nahi honge. Sirf `429` (bahut zyada requests) aur `500` wale errors par thoda ruk kar phir bhejo.

### Yaad rakho
Request bhejo, status dekho, phir data use karo.

### Practice
Q4.1 `httpx.post` se JSON kaise bhejte hain? `POST /jodo` wala chhota server banao aur use bulao.
Q4.2 `phir_try(func, baar)` likho jo error aane par `baar` dafa koshish kare.
Q4.3 Kin status codes par dobara try karna chahiye: 200, 401, 404, 429, 503?
Q4.4 Key ko code mein likhne ki jagah environment variable se padho.

## Revision Test 1

R1.1 `git add` bhool gaye aur seedha `git commit` kiya. Kya hoga?
R1.2 Agent ne `rm` command chalane ko kaha. Tum pehle kya check karoge?
R1.3 Ek function `theek_hai(code)` likho jo 200 se 299 par `True` de.
R1.4 Frontend mein check hai ki umar 0 se badi ho. Backend mein bhi kyun chahiye?
R1.5 `log.txt` mein kitni lines mein `ERROR` hai, yeh ek line ki command se batao.

## Project 1: Mausam Reporter

**Goal:** Ek program jo mausam API se kai shehron ka data laaye, gadbad sambhale aur report chhaape. Agent ke tools aage isi tarah banenge.

**Kaise dikhega:**

```text
delhi    31 C  garam
shimla   12 C  thanda
mars     nahi mila
puri     29 C  garam  (2 koshish)
```

**Niyam:**

- Server mein `puri` pehli baar `503` de, doosri baar sahi jawab.
- `503` par thoda ruk kar phir koshish karo, zyada se zyada 3 baar.
- `404` par turant ruk jao.
- 25 se zyada = garam, warna thanda.

**Steps:**

1. FastAPI server banao aur `server_helper` se chalao.
2. `laao(sheher)` banao jo temperature aur koshish ki ginti de.
3. `report` banao jo har sheher ki ek line chhaape.

**Extra challenge:** Har koshish ke baad intezaar dugna karo. Ise **exponential backoff** kehte hain.
