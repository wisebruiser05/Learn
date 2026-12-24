### Q1.1
- Photo dekhna: `GET`
- Naya account: `POST`
- Naam badalna: `PUT` (ya `PATCH`)
- Message hatana: `DELETE`
### Q1.2
Client = phone ki weather app. API = beech ka waiter jo sheher ka naam leta hai aur mausam laata hai. Server = company ka computer jahan mausam ka data hai.
### Q1.3
```python
raste = {}

def get(path):
    def decorator(func):
        raste[path] = func
        return func
    return decorator

@get("/bye")
def bye():
    return {"msg": "Phir aana!"}

print(raste["/bye"]())
```
### Q2.1
```python app
from fastapi import FastAPI

app = FastAPI()

@app.get("/naam")
def naam():
    return {"naam": "Riya"}
```
```try
GET /naam
```
### Q2.2
```python app
from fastapi import FastAPI

app = FastAPI()

@app.get("/khel")
def khel():
    return ["cricket", "chess", "kho-kho"]
```
```try
GET /khel
```
### Q2.3
`fastapi dev main.py` chalao, browser mein `http://127.0.0.1:8000/docs` kholo. Endpoint par click, **Try it out**, **Execute**. Neeche `200` aur tumhara JSON dikhega.
### Q3.1
```python app
from fastapi import FastAPI

app = FastAPI()

@app.get("/hello/{naam}")
def hello(naam: str):
    return {"msg": f"Hello {naam}"}
```
```try
GET /hello/Riya
```
### Q3.2
```python app
from fastapi import FastAPI

app = FastAPI()

@app.get("/square/{n}")
def square(n: int):
    return {"jawab": n * n}
```
```try
GET /square/7
```
### Q3.3
```python app
from fastapi import FastAPI

app = FastAPI()

@app.get("/add/{a}/{b}")
def add(a: int, b: int):
    return {"jod": a + b}
```
```try
GET /add/3/4
```
### Q4.1
```python app
from fastapi import FastAPI

app = FastAPI()

@app.get("/table")
def table(n: int):
    return [n * i for i in range(1, 11)]
```
```try
GET /table?n=5
```
### Q4.2
```python app
from fastapi import FastAPI

app = FastAPI()

@app.get("/hello")
def hello(naam: str = "Dost"):
    return {"msg": f"Hello {naam}"}
```
```try
GET /hello?naam=Riya
GET /hello
```
### Q4.3
```python app
from fastapi import FastAPI

app = FastAPI()
phal = ["aam", "anaar", "kela", "seb"]

@app.get("/phal")
def dekho(shuru: int = 0, kitne: int = 2, ulta: bool = False):
    jawab = phal[::-1] if ulta else phal
    return jawab[shuru:shuru + kitne]
```
```try
GET /phal?ulta=true
```
### Q5.1
```python app
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Book(BaseModel):
    naam: str
    pages: int

@app.post("/books")
def banao(book: Book):
    return book
```
```try
POST /books {"naam": "Panchatantra", "pages": 120}
```
### Q5.2
```python app
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Do(BaseModel):
    a: int
    b: int

@app.post("/jodo")
def jodo(d: Do):
    return {"jod": d.a + d.b}
```
```try
POST /jodo {"a": 4, "b": 6}
```
### Q5.3
```python app
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Order(BaseModel):
    items: list[str]

@app.post("/order")
def order(o: Order):
    return {"ginti": len(o.items), "items": o.items}
```
```try
POST /order {"items": ["dosa", "chai"]}
```
### Q6.1
```python app
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()

class Product(BaseModel):
    naam: str = Field(min_length=3)
    daam: float = Field(gt=0)

@app.post("/products")
def banao(p: Product):
    return p
```
```try
POST /products {"naam": "Pencil", "daam": 10}
POST /products {"naam": "Pencil", "daam": 0}
```
### Q6.2
```python app
from typing import Annotated
from fastapi import FastAPI, Path

app = FastAPI()

@app.get("/dice/{n}")
def dice(n: Annotated[int, Path(ge=1, le=6)]):
    return {"dice": n}
```
```try
GET /dice/6
GET /dice/7
```
### Q6.3
```python app
from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator

app = FastAPI()

class User(BaseModel):
    naam: str
    password: str = Field(min_length=8)

    @field_validator("password")
    @classmethod
    def digit_ho(cls, value):
        if not any(c.isdigit() for c in value):
            raise ValueError("Ek digit zaroori hai")
        return value

@app.post("/users")
def banao(user: User):
    return {"msg": f"{user.naam} ban gaya"}
```
```try
POST /users {"naam": "Om", "password": "aam12345"}
POST /users {"naam": "Om", "password": "aamaamaam"}
```
Jawab mein password kabhi mat lautao. Dhyan do: `422` ke jawab mein `input` mein bheja hua data dikhta hai, isliye aise jawab ko log mein bhi mat likho.
### Q7.1
```python app
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Book(BaseModel):
    naam: str
    pages: int

books: dict[int, Book] = {}
agla_id = 1

@app.post("/books")
def jodo(book: Book):
    global agla_id
    id = agla_id
    books[id] = book
    agla_id += 1
    return {"id": id, "book": book}

@app.get("/books")
def sab():
    return books

@app.get("/books/{id}")
def ek(id: int):
    return books.get(id, {"error": "Nahi mili"})

@app.delete("/books/{id}")
def hatao(id: int):
    return {"hatayi": books.pop(id, None)}
```
```try
POST /books {"naam": "Panchatantra", "pages": 120}
GET /books/1
DELETE /books/1
GET /books
```
### Q7.2
```python app
from fastapi import FastAPI

app = FastAPI()
almaari = {
    1: {"naam": "Shirt", "rang": "laal"},
    2: {"naam": "Topi", "rang": "neeli"},
}

@app.get("/kapde")
def dekho(rang: str | None = None):
    if rang is None:
        return almaari
    return {i: k for i, k in almaari.items() if k["rang"] == rang}
```
```try
GET /kapde?rang=laal
```
### Q7.3
```python app
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()
almaari = {1: {"naam": "Shirt", "rang": "laal"}}

class NayaRang(BaseModel):
    rang: str

@app.patch("/kapde/{id}/rang")
def rang_badlo(id: int, naya: NayaRang):
    if id not in almaari:
        return {"error": "Nahi mila"}
    almaari[id]["rang"] = naya.rang
    return almaari[id]
```
```try
PATCH /kapde/1/rang {"rang": "hara"}
```
### Q8.1
```python app
from fastapi import FastAPI, HTTPException

app = FastAPI()

@app.get("/bhaag")
def bhaag(a: float, b: float):
    if b == 0:
        raise HTTPException(400, "0 se bhaag nahi hota")
    return {"jawab": a / b}
```
```try
GET /bhaag?a=10&b=2
GET /bhaag?a=10&b=0
```
### Q8.2
Password galat: `401`. Nahi mili: `404`. Naya user: `201`. Server crash: `500`. Student ne teacher wala page khola: `403`.
### Q8.3
```python app
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class Kapda(BaseModel):
    naam: str
    rang: str

almaari = {1: Kapda(naam="Shirt", rang="laal")}

def check(id: int):
    if id not in almaari:
        raise HTTPException(404, "Kapda nahi mila")

@app.put("/kapde/{id}")
def badlo(id: int, kapda: Kapda):
    check(id)
    almaari[id] = kapda
    return kapda

@app.delete("/kapde/{id}", status_code=204)
def hatao(id: int):
    check(id)
    del almaari[id]
```
```try
PUT /kapde/1 {"naam": "Shirt", "rang": "hara"}
DELETE /kapde/1
DELETE /kapde/1
```
### Q9.1
```python app
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class ProductOut(BaseModel):
    naam: str
    bech_daam: float

class ProductIn(ProductOut):
    kharid_daam: float

@app.post("/products", response_model=ProductOut)
def banao(p: ProductIn):
    return p
```
```try
POST /products {"naam": "Pen", "bech_daam": 10, "kharid_daam": 6}
```
### Q9.2
```python app
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class StudentIn(BaseModel):
    naam: str
    marks: int

class StudentOut(StudentIn):
    grade: str

@app.post("/students")
def banao(s: StudentIn) -> StudentOut:
    grade = "Pass" if s.marks >= 33 else "Fail"
    return StudentOut(**s.model_dump(), grade=grade)
```
```try
POST /students {"naam": "Riya", "marks": 90}
```
### Q9.3
`naya` dictionary mein password bhi hai. `response_model` hata to password seedha jawab mein chala jayega, aur koi bhi dekh lega.
### R1.1
- `id`: **path**
- `page: int = 1`: **query**
- `item: Item`: **body**
### R1.2
`/users/me` khologe to FastAPI `me` ko `{id}` samajh lega. `/users/me` ko upar likho.
### R1.3
```python app
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()

class Marks(BaseModel):
    naam: str
    marks: int = Field(ge=0, le=100)

@app.post("/marks")
def result(m: Marks):
    return {"naam": m.naam,
            "result": "pass" if m.marks >= 33 else "fail"}
```
```try
POST /marks {"naam": "Om", "marks": 20}
```
### R1.4
```python app
from typing import Annotated
from fastapi import FastAPI, Query

app = FastAPI()

@app.get("/words")
def words(text: Annotated[str, Query(min_length=1)]):
    return {"ginti": len(text.split())}
```
```try
GET /words?text=hum%20honge%20kamyab
GET /words?text=
```
### R1.5
`401` = pata hi nahi tum kaun ho, pehle login karo. `403` = pata hai tum kaun ho, par yeh tumhare liye nahi hai.
### P1
```python app
from typing import Annotated
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, computed_field

app = FastAPI(title="Student Records")

class StudentIn(BaseModel):
    naam: str = Field(min_length=2, max_length=30)
    marks: int = Field(ge=0, le=100)

class StudentOut(StudentIn):
    id: int

    @computed_field
    @property
    def grade(self) -> str:
        if self.marks >= 80:
            return "A"
        if self.marks >= 60:
            return "B"
        if self.marks >= 33:
            return "C"
        return "F"

students: dict[int, StudentOut] = {}
agla_id = 1

def dhoondo(id: int) -> StudentOut:
    if id not in students:
        raise HTTPException(404, "Student nahi mila")
    return students[id]

def naam_check(naam: str, mera_id: int | None = None):
    for s in students.values():
        if s.naam.lower() == naam.lower() and s.id != mera_id:
            raise HTTPException(409, "Yeh naam pehle se hai")

@app.post("/students", status_code=201)
def banao(s: StudentIn) -> StudentOut:
    global agla_id
    naam_check(s.naam)
    naya = StudentOut(id=agla_id, **s.model_dump())
    students[agla_id] = naya
    agla_id += 1
    return naya

@app.get("/students")
def sab(min_marks: Annotated[int, Query(ge=0, le=100)] = 0
        ) -> list[StudentOut]:
    return [s for s in students.values() if s.marks >= min_marks]

@app.get("/students/topper")
def topper() -> StudentOut:
    if not students:
        raise HTTPException(404, "Abhi koi student nahi hai")
    return max(students.values(), key=lambda s: s.marks)

@app.get("/students/{id}")
def ek(id: int) -> StudentOut:
    return dhoondo(id)

@app.put("/students/{id}")
def badlo(id: int, s: StudentIn) -> StudentOut:
    dhoondo(id)
    naam_check(s.naam, mera_id=id)
    students[id] = StudentOut(id=id, **s.model_dump())
    return students[id]

@app.delete("/students/{id}", status_code=204)
def hatao(id: int):
    dhoondo(id)
    del students[id]
```
```try
POST /students {"naam": "Aman", "marks": 70}
POST /students {"naam": "Riya", "marks": 95}
POST /students {"naam": "riya", "marks": 40}
GET /students/topper
GET /students?min_marks=80
PUT /students/1 {"naam": "Aman", "marks": 30}
DELETE /students/2
GET /students/2
```
`@computed_field` property ko bhi JSON mein dikhata hai.

**Extra challenge:** `/stats` mein pehle check karo ki list khaali to nahi, nahi to 0 se bhaag ho jayega.
### Q10.1
```python app
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException

app = FastAPI()

def sahi_rang(rang: str) -> str:
    if rang not in ("laal", "hara", "neela"):
        raise HTTPException(400, "Yeh rang nahi hai")
    return rang

@app.get("/shirt")
def shirt(rang: Annotated[str, Depends(sahi_rang)]):
    return {"shirt": rang}
```
```try
GET /shirt?rang=laal
GET /shirt?rang=kaala
```
### Q10.2
```python app
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException

app = FastAPI()
items = {1: "Pen", 2: "Copy"}

def item_id(id: int) -> int:
    if id not in items:
        raise HTTPException(404, "Nahi mila")
    return id

SahiId = Annotated[int, Depends(item_id)]

@app.get("/items/{id}")
def dekho(id: SahiId):
    return {"item": items[id]}

@app.delete("/items/{id}")
def hatao(id: SahiId):
    return {"hataya": items.pop(id)}
```
```try
GET /items/1
DELETE /items/1
GET /items/1
```
### Q10.3
Dono function se pehle check karte hain. Par `Depends` ko FastAPI samajhta hai: woh header aur query khud nikaal deta hai, `/docs` mein dikhata hai, user ko endpoint tak pahunchata hai, aur test mein use badalna aasaan hai.
### Q11.1
```python app
import sqlite3
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException

DB = "school.db"

def get_db():
    db = sqlite3.connect(DB, check_same_thread=False)
    db.row_factory = sqlite3.Row
    try:
        yield db
        db.commit()
    finally:
        db.close()

with sqlite3.connect(DB) as setup:
    setup.execute("CREATE TABLE IF NOT EXISTS students "
                  "(id INTEGER PRIMARY KEY, naam TEXT, marks INTEGER)")
    setup.execute("INSERT OR IGNORE INTO students VALUES (1, 'Aman', 80)")
setup.close()

Db = Annotated[sqlite3.Connection, Depends(get_db, scope="function")]
app = FastAPI()

@app.get("/students/{id}")
def ek(id: int, db: Db):
    row = db.execute("SELECT * FROM students WHERE id = ?",
                     (id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Student nahi mila")
    return dict(row)
```
```try
GET /students/1
GET /students/9
```
`fetchone()` ek row deta hai, na mile to `None`.
### Q11.2
```python app
import sqlite3
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

DB = "school.db"

def get_db():
    db = sqlite3.connect(DB, check_same_thread=False)
    try:
        yield db
        db.commit()
    finally:
        db.close()

with sqlite3.connect(DB) as setup:
    setup.execute("CREATE TABLE IF NOT EXISTS students "
                  "(id INTEGER PRIMARY KEY, naam TEXT, marks INTEGER)")
    setup.execute("INSERT OR IGNORE INTO students VALUES (1, 'Aman', 80)")
setup.close()

Db = Annotated[sqlite3.Connection, Depends(get_db, scope="function")]
app = FastAPI()

class NayeMarks(BaseModel):
    marks: int = Field(ge=0, le=100)

@app.put("/students/{id}")
def badlo(id: int, naye: NayeMarks, db: Db):
    cur = db.execute("UPDATE students SET marks = ? WHERE id = ?",
                     (naye.marks, id))
    if cur.rowcount == 0:
        raise HTTPException(404, "Student nahi mila")
    return {"id": id, "marks": naye.marks}
```
```try
PUT /students/1 {"marks": 99}
PUT /students/9 {"marks": 99}
```
`UPDATE` mein `WHERE` bhool gaye to **sab** students ke marks badal jayenge!
### Q11.3
```python app
import sqlite3
from typing import Annotated
from fastapi import Depends, FastAPI

DB = "school.db"

def get_db():
    db = sqlite3.connect(DB, check_same_thread=False)
    db.row_factory = sqlite3.Row
    try:
        yield db
        db.commit()
    finally:
        db.close()

with sqlite3.connect(DB) as setup:
    setup.execute("CREATE TABLE IF NOT EXISTS students "
                  "(id INTEGER PRIMARY KEY, naam TEXT, marks INTEGER)")
    setup.execute("INSERT OR IGNORE INTO students VALUES (1, 'Aman', 80)")
    setup.execute("INSERT OR IGNORE INTO students VALUES (2, 'Om', 20)")
setup.close()

Db = Annotated[sqlite3.Connection, Depends(get_db, scope="function")]
app = FastAPI()

@app.get("/students")
def sab(db: Db, min_marks: int = 0):
    rows = db.execute("SELECT * FROM students WHERE marks >= ?",
                      (min_marks,))
    return [dict(r) for r in rows]
```
```try
GET /students?min_marks=50
```
### Q12.1
```python app
import hashlib, secrets
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()
users = {}

def keema(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=salt,
                          n=2**14, r=8, p=1)

class NayaUser(BaseModel):
    naam: str = Field(min_length=2)
    password: str = Field(min_length=8, max_length=100)

@app.post("/signup", status_code=201)
def signup(u: NayaUser):
    if u.naam in users:
        raise HTTPException(409, "Naam pehle se hai")
    salt = secrets.token_bytes(16)
    users[u.naam] = (salt, keema(u.password, salt))
    return {"naam": u.naam}
```
```try
POST /signup {"naam": "aman", "password": "kela12345"}
POST /signup {"naam": "aman", "password": "doosra123"}
```
### Q12.2
Login wala hissa Chapter 12 jaisa hai. Yahan sirf logout dekho:
```python app
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordBearer

app = FastAPI()
oauth2 = OAuth2PasswordBearer(tokenUrl="login")
tokens = {"demo-token": "riya"}

@app.post("/logout")
def logout(token: Annotated[str, Depends(oauth2)]):
    if tokens.pop(token, None) is None:
        raise HTTPException(401, "Token galat hai")
    return {"msg": "Bye!"}
```
```try
POST /logout | Authorization: Bearer demo-token
POST /logout | Authorization: Bearer demo-token
```
### Q12.3
```python app
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordBearer

app = FastAPI()
oauth2 = OAuth2PasswordBearer(tokenUrl="login")
tokens = {"token-riya": "riya", "token-om": "om"}

def kaun_hai(token: Annotated[str, Depends(oauth2)]) -> str:
    if token not in tokens:
        raise HTTPException(401, "Token galat hai")
    return tokens[token]

def admin(user: Annotated[str, Depends(kaun_hai)]) -> str:
    if user != "riya":
        raise HTTPException(403, "Sirf admin")
    return user

@app.get("/admin")
def page(user: Annotated[str, Depends(admin)]):
    return {"msg": f"Swagat hai {user}"}
```
```try
GET /admin | Authorization: Bearer token-riya
GET /admin | Authorization: Bearer token-om
```
Ek dependency doosri ko use kar sakti hai: `admin` ne `kaun_hai` ko bulaya.
### Q13.1
```python app
import asyncio
from fastapi import FastAPI

app = FastAPI()

@app.get("/ruko/{second}")
async def ruko(second: float):
    await asyncio.sleep(min(second, 5))
    return {"ruka": min(second, 5)}
```
```try
GET /ruko/0.2
```
`min(second, 5)` isliye, taaki koi 1 lakh second na rukwa de.
### Q13.2
```python app
from fastapi import BackgroundTasks, FastAPI

app = FastAPI()
diary = []

@app.post("/signup/{naam}")
def signup(naam: str, tasks: BackgroundTasks):
    tasks.add_task(diary.append, f"Welcome {naam}")
    return {"msg": "Account ban gaya"}

@app.get("/diary")
def dekho():
    return diary
```
```try
POST /signup/om
GET /diary
```
### Q13.3
- sqlite3 wala: `def` (rukne wala code)
- `await` wala HTTP client: `async def`
- Sirf dictionary: dono chalega
### Q14.1
```python file=routers/members.py
from fastapi import APIRouter

router = APIRouter(prefix="/members", tags=["Members"])
members = ["Aman"]

@router.get("")
def sab():
    return members
```
```python app
from fastapi import FastAPI
from routers import members

app = FastAPI()
app.include_router(members.router)
```
```try
GET /members
```
### Q14.2
```python app
from typing import Annotated
from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException

def chaabi(x_chaabi: Annotated[str | None, Header()] = None):
    if x_chaabi != "sim-sim":
        raise HTTPException(401, "Chaabi do")

router = APIRouter(prefix="/khazana", dependencies=[Depends(chaabi)])

@router.get("/sona")
def sona():
    return {"sona": 100}

@router.get("/heere")
def heere():
    return {"heere": 7}

app = FastAPI()
app.include_router(router)
```
```try
GET /khazana/sona
GET /khazana/heere | X-Chaabi: sim-sim
```
### Q14.3
```text
todo/
  main.py            app banao, routers jodo
  db.py              database connection
  models.py          Pydantic models
  auth.py            login, token
  routers/
    __init__.py
    todos.py         kaam ke endpoints
  tests/
    test_todos.py
```
### Q15.1
```python app
from fastapi import FastAPI

app = FastAPI()

@app.get("/hello/{naam}")
def hello(naam: str):
    return {"msg": f"Hello {naam}"}
```
```python pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_hello():
    r = client.get("/hello/Riya")
    assert r.status_code == 200
    assert r.json() == {"msg": "Hello Riya"}
```
### Q15.2
```python app
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()

class Item(BaseModel):
    naam: str
    daam: float = Field(gt=0)

@app.post("/items", status_code=201)
def banao(item: Item):
    return item
```
```python pytest
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_sahi():
    r = client.post("/items", json={"naam": "Pen", "daam": 10})
    assert r.status_code == 201

@pytest.mark.parametrize("data", [
    {"naam": "Pen", "daam": 0},
    {"naam": "Pen"},
    {"naam": "Pen", "daam": "abc"},
])
def test_galat(data):
    assert client.post("/items", json=data).status_code == 422
```
### Q15.3
Nakli login aage ke tests mein bhi laga rahega. Tab `test_bina_login` galat nateeja dega. Isliye fixture mein `yield` ke baad safai karte hain.
### R2.1
- Login check: `Depends`
- 50 endpoints: `APIRouter` se files mein baanto
- Email baad mein: `BackgroundTasks`
### R2.2
Yeh SQL injection ka khatra hai. Query mein `?` rakho aur value alag tuple mein do.
### R2.3
Database chori hua to sabke password dikh jayenge, aur log same password doosri jagah bhi rakhte hain. Salt se same password ka hash bhi alag banta hai, to chor pehle se bani hash ki list use nahi kar sakta.
### R2.4
```python app
import sqlite3
from typing import Annotated
from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field

DB = "notes.db"

def get_db():
    db = sqlite3.connect(DB, check_same_thread=False)
    db.row_factory = sqlite3.Row
    try:
        yield db
        db.commit()
    finally:
        db.close()

with sqlite3.connect(DB) as setup:
    setup.execute("CREATE TABLE IF NOT EXISTS notes "
                  "(id INTEGER PRIMARY KEY, text TEXT NOT NULL)")
setup.close()

Db = Annotated[sqlite3.Connection, Depends(get_db, scope="function")]
app = FastAPI()

class Note(BaseModel):
    text: str = Field(min_length=1)

@app.post("/notes", status_code=201)
def likho(note: Note, db: Db):
    cur = db.execute("INSERT INTO notes (text) VALUES (?)", (note.text,))
    return {"id": cur.lastrowid, "text": note.text}

@app.get("/notes")
def padho(db: Db):
    return [dict(r) for r in db.execute("SELECT * FROM notes")]
```
```try
POST /notes {"text": "Doodh lana hai"}
GET /notes
```
### R2.5
Yahan ek chhoti app ke saath dikha rahe hain. Notes wali app par bhi bilkul yahi tests chalenge:
```python app
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()
notes = []

class Note(BaseModel):
    text: str = Field(min_length=1)

@app.post("/notes", status_code=201)
def likho(note: Note):
    notes.append({"id": len(notes) + 1, "text": note.text})
    return notes[-1]

@app.get("/notes")
def padho():
    return notes
```
```python pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_likho_aur_padho():
    r = client.post("/notes", json={"text": "Hello"})
    assert r.status_code == 201
    assert "Hello" in [n["text"] for n in client.get("/notes").json()]

def test_khaali_note():
    assert client.post("/notes", json={"text": ""}).status_code == 422
```
### P2
```python file=db.py
import sqlite3
from typing import Annotated
from fastapi import Depends

DB = "todo.db"

def tables_banao():
    db = sqlite3.connect(DB)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            naam TEXT UNIQUE NOT NULL,
            salt BLOB NOT NULL,
            hash BLOB NOT NULL);
        CREATE TABLE IF NOT EXISTS tokens (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id));
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            kaam TEXT NOT NULL,
            ho_gaya INTEGER NOT NULL DEFAULT 0);
    """)
    db.close()

def get_db():
    db = sqlite3.connect(DB, check_same_thread=False)
    db.row_factory = sqlite3.Row
    try:
        yield db
        db.commit()
    finally:
        db.close()

Db = Annotated[sqlite3.Connection, Depends(get_db, scope="function")]
```
```python file=auth.py
import hashlib, hmac, secrets, sqlite3
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
from db import Db

router = APIRouter(tags=["Login"])
oauth2 = OAuth2PasswordBearer(tokenUrl="login")

class NayaUser(BaseModel):
    naam: str = Field(min_length=2, max_length=30)
    password: str = Field(min_length=8, max_length=100)

def keema(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=salt,
                          n=2**14, r=8, p=1)

def token_keema(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

@router.post("/signup", status_code=201)
def signup(u: NayaUser, db: Db):
    salt = secrets.token_bytes(16)
    try:
        db.execute("INSERT INTO users (naam, salt, hash) "
                   "VALUES (?, ?, ?)",
                   (u.naam, salt, keema(u.password, salt)))
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Naam pehle se hai")
    return {"naam": u.naam}

@router.post("/login")
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: Db):
    user = db.execute("SELECT * FROM users WHERE naam = ?",
                      (form.username,)).fetchone()
    salt = user["salt"] if user else b"x" * 16
    asli = user["hash"] if user else b""
    if not hmac.compare_digest(keema(form.password, salt), asli):
        raise HTTPException(401, "Naam ya password galat")
    token = secrets.token_hex(32)
    db.execute("INSERT INTO tokens VALUES (?, ?)",
               (token_keema(token), user["id"]))
    return {"access_token": token, "token_type": "bearer"}

def kaun_hai(token: Annotated[str, Depends(oauth2)], db: Db) -> int:
    row = db.execute("SELECT user_id FROM tokens WHERE token = ?",
                     (token_keema(token),)).fetchone()
    if row is None:
        raise HTTPException(401, "Token galat hai",
                            headers={"WWW-Authenticate": "Bearer"})
    return row["user_id"]

UserId = Annotated[int, Depends(kaun_hai)]
```
```python file=todos.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from auth import UserId
from db import Db

router = APIRouter(prefix="/todos", tags=["Todos"])

class TodoIn(BaseModel):
    kaam: str = Field(min_length=1, max_length=200)

class TodoBadlo(BaseModel):
    kaam: str | None = Field(default=None, min_length=1, max_length=200)
    ho_gaya: bool | None = None

class TodoOut(TodoIn):
    id: int
    ho_gaya: bool

def mera_todo(id: int, user_id: int, db) -> TodoOut:
    row = db.execute("SELECT * FROM todos WHERE id = ? AND user_id = ?",
                     (id, user_id)).fetchone()
    if row is None:
        raise HTTPException(404, "Kaam nahi mila")
    return TodoOut(**row)

@router.post("", status_code=201)
def jodo(t: TodoIn, user_id: UserId, db: Db) -> TodoOut:
    cur = db.execute("INSERT INTO todos (user_id, kaam) VALUES (?, ?)",
                     (user_id, t.kaam))
    return mera_todo(cur.lastrowid, user_id, db)

@router.get("")
def sab(user_id: UserId, db: Db,
        ho_gaya: bool | None = None) -> list[TodoOut]:
    rows = db.execute("SELECT * FROM todos WHERE user_id = ? ORDER BY id",
                      (user_id,))
    todos = [TodoOut(**r) for r in rows]
    if ho_gaya is None:
        return todos
    return [t for t in todos if t.ho_gaya == ho_gaya]

@router.patch("/{id}")
def badlo(id: int, naya: TodoBadlo, user_id: UserId, db: Db) -> TodoOut:
    purana = mera_todo(id, user_id, db)
    kaam = purana.kaam if naya.kaam is None else naya.kaam
    ho = purana.ho_gaya if naya.ho_gaya is None else naya.ho_gaya
    db.execute("UPDATE todos SET kaam = ?, ho_gaya = ? "
               "WHERE id = ? AND user_id = ?", (kaam, ho, id, user_id))
    return mera_todo(id, user_id, db)

@router.delete("/{id}", status_code=204)
def hatao(id: int, user_id: UserId, db: Db):
    mera_todo(id, user_id, db)
    db.execute("DELETE FROM todos WHERE id = ? AND user_id = ?",
               (id, user_id))
```
```python app
from fastapi import FastAPI
import auth, todos
from db import tables_banao

tables_banao()
app = FastAPI(title="To-Do API")
app.include_router(auth.router)
app.include_router(todos.router)
```
Bina login aur signup try karte hain:
```try
GET /todos
POST /signup {"naam": "riya", "password": "aam12345"}
POST /signup {"naam": "riya", "password": "aam12345"}
POST /login form username=riya&password=galat123
```
Ab poora safar test se. Har test apna alag database use karta hai:
```python pytest
import pytest
from fastapi.testclient import TestClient
import db
from main import app

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB", str(tmp_path / "test.db"))
    db.tables_banao()
    return TestClient(app)

def login(client, naam):
    data = {"naam": naam, "password": "aam12345"}
    assert client.post("/signup", json=data).status_code == 201
    r = client.post("/login", data={"username": naam,
                                    "password": "aam12345"})
    return {"Authorization": "Bearer " + r.json()["access_token"]}

def test_bina_login(client):
    assert client.get("/todos").status_code == 401

def test_poora_safar(client):
    riya = login(client, "riya")
    r = client.post("/todos", json={"kaam": "Homework"}, headers=riya)
    assert r.status_code == 201
    url = f"/todos/{r.json()['id']}"

    r = client.patch(url, json={"ho_gaya": True}, headers=riya)
    assert r.json()["ho_gaya"] is True
    assert r.json()["kaam"] == "Homework"
    r = client.get("/todos?ho_gaya=false", headers=riya)
    assert r.json() == []

    assert client.delete(url, headers=riya).status_code == 204
    assert client.get("/todos", headers=riya).json() == []

def test_doosre_ka_kaam_nahi(client):
    riya = login(client, "riya")
    aman = login(client, "aman")
    r = client.post("/todos", json={"kaam": "Secret"}, headers=riya)
    url = f"/todos/{r.json()['id']}"
    assert client.get("/todos", headers=aman).json() == []
    assert client.patch(url, json={"kaam": "x"},
                        headers=aman).status_code == 404
    assert client.delete(url, headers=aman).status_code == 404
```
**Dhyan do:** Doosre ka kaam maangne par `404` diya, `403` nahi. `403` se pata chal jaata ki woh kaam hai. Token ka bhi sirf hash save kiya, taaki database chori ho to bhi login na ho sake.

`tmp_path` aur `monkeypatch` pytest ke bane-banaye fixtures hain: ek khaali folder deta hai, doosra value kuch der ke liye badalta hai.
