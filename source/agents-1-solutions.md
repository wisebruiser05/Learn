### Q1.1
Frontend: khaane ki photo aur button dikhana. API: "yeh order lagao" wali request server tak le jaana. Database: orders, address aur restaurant ka data yaad rakhna.
### Q1.2
```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("create table kaam (id integer primary key, text text)")
db.execute("insert into kaam (text) values ('Doodh lana')")

def hatao(id):
    cur = db.execute("delete from kaam where id = ?", (id,))
    if cur.rowcount == 0:
        return 404, "Nahi mila"
    return 204, None

print(hatao(1))
print(hatao(1))
```
`rowcount` batata hai kitni lines hati. Doosri baar kuch bacha hi nahi tha.
### Q1.3
1. Purani baatein yaad rakhne ke liye. Program band hone par variables mit jaate hain, database nahi.
2. Sach jaanne ke liye. "Mera order kahan hai?" ka jawab model ko nahi pata, database ko pata hai.
### Q2.1
```sh
mkdir school
cd school
echo "Riya" > naam.txt
cat naam.txt
```
### Q2.2
`>` purana mita kar likhta hai. `>>` neeche jodta hai.
```sh
echo "ek" > a.txt
echo "do" > a.txt
cat a.txt
echo "teen" >> a.txt
cat a.txt
```
### Q2.3
```sh
printf "aam\nkela\naadoo\nseb\n" > phal.txt
grep "aa" phal.txt
```
### Q3.1
Tum trip ke liye bag pack kar rahe ho. `add` = kapde bag mein rakhna. `commit` = bag band karke us par parchi lagana. Jo bag mein nahi rakha, woh trip par nahi jayega.
### Q3.2
```sh
git init -q -b main
git config user.name "Riya"
git config user.email "riya@example.com"
echo "ek" > a.txt
git add a.txt
git commit -q -m "a.txt banayi"
echo "do" >> a.txt
git diff
```
### Q3.3
```sh
git init -q -b main
echo "KEY=chhupi-hui" > .env
echo ".env" > .gitignore
git status --short
```
List mein `.env` nahi dikhi. Git use dekh hi nahi raha.
### Q3.4
Agent galti kare to `main` surakshit rehta hai. `git diff` se har badlaav dikhta hai. Pasand na aaye to branch hata do, kuch nahi bigda.
### Q4.1
```python
import httpx
from fastapi import FastAPI
from pydantic import BaseModel
from server_helper import chalao

app = FastAPI()

class Do(BaseModel):
    a: int
    b: int

@app.post("/jodo")
def jodo(d: Do):
    return {"jod": d.a + d.b}

url = chalao(app, 8141)
r = httpx.post(f"{url}/jodo", json={"a": 4, "b": 5})
print(r.status_code, r.json())
```
### Q4.2
```python
def phir_try(func, baar):
    for i in range(1, baar + 1):
        try:
            return func()
        except Exception as e:
            print(f"Koshish {i} fail: {e}")
    raise RuntimeError("Sab koshish khatam")

ginti = 0
def kabhi_kabhi():
    global ginti
    ginti += 1
    if ginti < 3:
        raise ValueError("so raha tha")
    return "jag gaya"

print(phir_try(kabhi_kabhi, 5))
```
### Q4.3
Sirf `429` aur `503`. `200` to safal hai. `401` mein key badalni padegi. `404` mein cheez hai hi nahi.
### Q4.4
```python
import os

os.environ["MAUSAM_KEY"] = "test-key"   # asal mein terminal se aata hai

key = os.environ.get("MAUSAM_KEY")
if key is None:
    raise SystemExit("Pehle MAUSAM_KEY set karo")
print("Key mil gayi, lambai", len(key))
```
Terminal mein `export MAUSAM_KEY=...` likhte hain. Poori key kabhi print mat karo.
### R1.1
Git kahega ki commit karne ke liye kuch chuna nahi gaya. Naya save point nahi banega. Pehle `git add` karo.
### R1.2
Kaunsi file ya folder hatega, hum kis folder mein hain (`pwd`), wahan kya hai (`ls`), aur kya uski copy Git mein hai. Shak ho to mat chalao.
### R1.3
```python
def theek_hai(code):
    return 200 <= code < 300

print(theek_hai(200), theek_hai(204), theek_hai(404))
```
### R1.4
Koi frontend ko chhod kar seedha API ko request bhej sakta hai, jaise `httpx` se. Tab frontend ka check chalega hi nahi.
### R1.5
```sh
printf "ok\nERROR disk\nok\nERROR net\n" > log.txt
grep -c "ERROR" log.txt
```
`-c` lines gin kar deta hai.
### P1
```python
import time
import httpx
from fastapi import FastAPI, HTTPException
from server_helper import chalao

app = FastAPI()
TEMP = {"delhi": 31, "shimla": 12, "puri": 29}
puri_baar = 0

@app.get("/mausam/{sheher}")
def mausam(sheher: str):
    global puri_baar
    if sheher not in TEMP:
        raise HTTPException(404, "Nahi mila")
    if sheher == "puri":
        puri_baar += 1
        if puri_baar == 1:
            raise HTTPException(503, "Server thak gaya")
    return {"temp": TEMP[sheher]}

url = chalao(app, 8191)

def laao(sheher, max_koshish=3):
    ruko = 0.1
    for koshish in range(1, max_koshish + 1):
        r = httpx.get(f"{url}/mausam/{sheher}", timeout=5)
        if r.status_code == 200:
            return r.json()["temp"], koshish
        if r.status_code != 503:
            return None, koshish
        time.sleep(ruko)
        ruko *= 2          # extra challenge: intezaar dugna
    return None, max_koshish

def report(shehar):
    for s in shehar:
        temp, koshish = laao(s)
        if temp is None:
            print(f"{s:<8} nahi mila")
            continue
        kaisa = "garam" if temp > 25 else "thanda"
        extra = f"  ({koshish} koshish)" if koshish > 1 else ""
        print(f"{s:<8} {temp} C  {kaisa}{extra}")

report(["delhi", "shimla", "mars", "puri"])
```
`laao` ek saaf function hai: andar naam, bahar jawab. Agent ka tool bilkul aisa hi hota hai.
