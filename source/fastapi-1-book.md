## Shuru karne se pehle

Yeh book **Python book ke baad** padho. Yeh cheezein aani chahiye: functions, dictionary, class, **decorators**, type hints.

**Har chapter ka tareeka wahi hai:** kahani, matlab, code, line by line, galti, practice.

**Hints:** har sawaal ke neeche hint hai. Pehle khud socho, phir hint padho, solution sabse aakhir mein.

**Code kaise dikhega?** Pehle `main.py` ka code hoga. Phir ek hara box hoga jisme request aur jawab dikhenge, aise:

```text
>>> GET /hello
200 {"msg": "Hello"}
```

`>>>` wali line humne bheji. Neeche number (status code) aur jawab aaya. Tum yahi kaam browser mein `/docs` page se karoge. Chapter 2 mein dekhenge.

Har hare box se pehle app nayi shuru hoti hai, isliye memory mein rakha data bhi naya hota hai.

## Study Plan: tick lagate jao

{{TICKS}}

# Part 1: API banana seekho

## 1. API kya hai

### Kahani
Restaurant mein tum kitchen mein nahi jaate. **Waiter** ko order dete ho. Woh kitchen se khaana laata hai. Tumhe nahi pata kitchen mein kya hua.

- Tum = **Client** (mobile app, website)
- Waiter = **API**
- Kitchen = **Server** (jahan data aur code hai)

### Matlab kya hai
- **API** = do programs ke baat karne ka tareeka.
- **Request** = order. **Response** = jo wapas aaya.
- **URL / path** = kis cheez ka order, jaise `/menu`.
- **JSON** = jis bhasha mein data aata-jaata hai. Python dictionary jaisa dikhta hai.
- **FastAPI** = Python mein API banane ka tool.

| Method | Matlab | Restaurant mein |
|---|---|---|
| `GET` | dikhao | menu dikhao |
| `POST` | naya banao | naya order |
| `PUT` | badlo | order badlo |
| `DELETE` | hatao | order cancel |

### Code
FastAPI se pehle, ek nakli API sirf Python se banate hain. Isse andar ka raaz dikhega:

```python
raste = {}

def get(path):
    def decorator(func):
        raste[path] = func
        return func
    return decorator

@get("/menu")
def menu():
    return {"khaana": ["Dosa", "Idli"]}

@get("/time")
def time():
    return {"khula": "9 se 9"}

def request(path):
    if path not in raste:
        return 404, {"detail": "Nahi mila"}
    return 200, raste[path]()

print(request("/menu"))
print(request("/pizza"))
```

### Line by line
- `raste` ek register hai: kaunsa path, kaunsa function.
- `@get("/menu")` function ko register mein likh deta hai. Yeh Python book ka setting wala decorator hai!
- `request` path dhoondkar function chalata hai.
- `200` matlab sab theek. `404` matlab nahi mila.
- FastAPI bhi andar se kuch aisa hi karta hai, bas bahut zyada taakat ke saath.

### Galti mat karna
API aur website ek nahi hain. Website insaan ke dekhne ke liye hai. API program ke liye data deti hai.

### Yaad rakho
API = waiter. Request jaati hai, response aata hai.

### Practice
Q1.1 Batao kaunsa method: photo dekhna, naya account banana, naam badalna, message hatana.
Q1.2 Weather app mein client, API aur server kaun hai?
Q1.3 Upar ke nakli API mein `/bye` path jodo.

## 2. Pehli FastAPI app aur /docs

### Kahani
Ab asli restaurant khol rahe hain. Mazedaar baat: FastAPI menu card khud chhaap deta hai. Us menu card ka naam hai `/docs`.

### Matlab kya hai
- `app = FastAPI()` = restaurant khola.
- `@app.get("/")` = "is path par GET aaye to yeh function chalao".
- **Endpoint** = ek path aur uska function.
- `/docs` = apne aap bana page jahan API try kar sakte ho.

### Code
**Step 1:** Naya folder, venv aur install:

```text
python -m venv venv
source venv/bin/activate        (Windows: venv\Scripts\activate)
pip install "fastapi[standard]"
```

**Step 2:** `main.py` banao:

```python app
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"msg": "Namaste duniya!"}

@app.get("/hello")
def hello():
    return {"msg": "Hello dost"}
```

**Step 3:** Chalao:

```text
fastapi dev main.py
```

**Step 4:** Browser mein kholo: `http://127.0.0.1:8000/docs`. Endpoint par click karo, **Try it out**, phir **Execute**.

```try
GET /
GET /hello
GET /pizza
```

### Line by line
- Function ne dictionary di, FastAPI ne JSON bana diya.
- `/pizza` humne nahi banaya, to `404` aaya.
- `fastapi dev` code badalne par khud dobara chalta hai.
- `127.0.0.1` matlab tumhara apna computer. `8000` darwaze ka number (port) hai.
- Band karne ke liye terminal mein `Ctrl + C`.

### Galti mat karna
Apni file ka naam `fastapi.py` mat rakhna. Python asli FastAPI ki jagah tumhari file kholega aur import fail hoga.

### Yaad rakho
`@app.get(path)` = path ko function se jodo. `/docs` = free menu card.

### Practice
Q2.1 `/naam` endpoint banao jo tumhara naam de.
Q2.2 `/khel` endpoint banao jo 3 khelon ki list de.
Q2.3 `/docs` kholo aur apne dono endpoints wahan se chalao.

## 3. Path parameters: /items/5

### Kahani
Hotel mein room number bolte ho: "Room **5**". Har room ke liye alag waiter nahi hota. Number badalta hai, tareeka wahi rehta hai.

### Matlab kya hai
- **Path parameter** = path ka badalne wala hissa, `{ }` mein.
- Function mein usi naam ka parameter likho.
- Type hint do to FastAPI **sach mein check** karta hai.

### Code
```python app
from fastapi import FastAPI

app = FastAPI()

@app.get("/rooms/khaali")
def khaali():
    return {"khaali": [3, 7]}

@app.get("/rooms/{number}")
def room(number: int):
    return {"room": number, "agla": number + 1}
```

```try
GET /rooms/5
GET /rooms/khaali
GET /rooms/abc
```

### Line by line
- `{number}` mein `5` aaya. `int` hint ki wajah se text number ban gaya, tabhi `+ 1` chala.
- `abc` number nahi hai, to `422` aaya: "data galat hai". Humne check likha hi nahi tha!
- `loc` batata hai galti kahan hai, `msg` batata hai kya hai.

### Galti mat karna
`/rooms/khaali` ko `/rooms/{number}` se **upar** likho. FastAPI upar se neeche dekhta hai. Neeche likhoge to `khaali` ko number samajh kar error dega.

### Yaad rakho
`{naam}` path mein, `naam: int` function mein. Pakka path upar.

### Practice
Q3.1 `/hello/{naam}` banao jo `Hello Riya` jaisa jawab de.
Q3.2 `/square/{n}` banao jo n ka square de.
Q3.3 `/add/{a}/{b}` banao jo dono ka jod de.

## 4. Query parameters: ?page=2

### Kahani
"Mujhe shirt dikhao" (path). "Laal rang ki, sirf 5" (query). Query matlab extra pasand. Na batao to bhi kaam chal jaata hai.

### Matlab kya hai
- **Query parameter** = URL mein `?` ke baad, `naam=value`. Do ho to beech mein `&`.
- Function ka jo parameter path mein **nahi** hai, woh query ban jaata hai.
- Default diya to zaroori nahi. Default nahi diya to zaroori.

### Code
```python app
from fastapi import FastAPI

app = FastAPI()

phal = ["aam", "anaar", "kela", "seb"]

@app.get("/phal")
def dekho(shuru: int = 0, kitne: int = 2, dhoondo: str | None = None):
    jawab = phal
    if dhoondo:
        jawab = [p for p in jawab if dhoondo in p]
    return jawab[shuru:shuru + kitne]
```

```try
GET /phal
GET /phal?shuru=2&kitne=1
GET /phal?dhoondo=an
```

### Line by line
- Kuch na diya to `shuru=0`, `kitne=2`.
- `str | None = None` matlab "text ya kuch nahi".
- `shuru` aur `kitne` se thoda-thoda data dete hain. Isse **pagination** kehte hain.

### Galti mat karna
Password jaisi chhupi cheez query mein mat bhejo. URL history aur logs mein likha rah jaata hai.

### Yaad rakho
Path = kaunsi cheez. Query = kaise chahiye.

### Practice
Q4.1 `/table?n=5` banao jo 5 ka table (10 tak) list mein de.
Q4.2 `/hello?naam=Riya` banao. Naam na do to `Dost` aaye.
Q4.3 Phal wale example mein `ulta: bool = False` jodo jo list ulti kar de.

## 5. Request body aur Pydantic

### Kahani
Admission form mein likha hota hai: naam (zaroori), umar (number), phone (marzi). Clerk form check karta hai. Galat bhara to wapas! **Pydantic** wahi clerk hai.

### Matlab kya hai
- **Body** = request ke andar bheja data, JSON mein.
- **Pydantic model** = `BaseModel` se bani class jo batati hai data kaisa ho.
- Data galat ho to function chalta hi nahi, `422` chala jaata hai.

### Code
```python app
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Student(BaseModel):
    naam: str
    umar: int
    phone: str | None = None

@app.post("/students")
def banao(student: Student):
    print(student.naam)
    return {"msg": f"{student.naam} ka admission ho gaya",
            "data": student}
```

```try
POST /students {"naam": "Riya", "umar": 10}
POST /students {"naam": "Riya", "umar": "das"}
```

### Line by line
- `class Student(BaseModel)`: inheritance! Checking ki taakat `BaseModel` se mili.
- `student: Student` dekhkar FastAPI samajh gaya ki data body se aayega.
- `student.naam` normal object jaisa chalta hai.
- `"das"` number nahi hai, to clerk ne form lauta diya.

### Galti mat karna
Browser ke address bar se `POST` nahi hota, woh sirf `GET` karta hai. `POST` ke liye `/docs` use karo.

### Yaad rakho
Body chahiye to `BaseModel` ki class banao aur use type hint mein lagao.

### Practice
Q5.1 `Book` model banao (naam, pages) aur `POST /books` banao.
Q5.2 `POST /jodo` banao jo body mein `a` aur `b` le aur jod de.
Q5.3 `Order` model banao jisme `items: list[str]` ho. Jawab mein items ki ginti do.

## 6. Validation: niyam lagao

### Kahani
Jhoole par likha hai: "Height 100 se 150 cm". Sirf number hona kaafi nahi, **sahi** number hona chahiye.

### Matlab kya hai
- `Field(...)` = model ke andar niyam.
- `Query(...)`, `Path(...)` = URL ki cheezon ke niyam.
- `Annotated[int, Query(ge=1)]` = "int hai, aur yeh niyam bhi".

| Niyam | Matlab |
|---|---|
| `gt`, `ge` | se bada, bada ya barabar |
| `lt`, `le` | se chhota, chhota ya barabar |
| `min_length`, `max_length` | text ki lambai |
| `pattern` | regex |

### Code
```python app
from typing import Annotated
from fastapi import FastAPI, Query
from pydantic import BaseModel, Field, field_validator

app = FastAPI()

class Student(BaseModel):
    naam: str = Field(min_length=2, max_length=30)
    umar: int = Field(ge=3, le=20)
    phone: str = Field(pattern=r"^[6-9]\d{9}$")

    @field_validator("naam")
    @classmethod
    def naam_saaf(cls, value):
        if any(c.isdigit() for c in value):
            raise ValueError("Naam mein number nahi hota")
        return value.title()

@app.post("/students")
def banao(student: Student):
    return student

@app.get("/list")
def dekho(kitne: Annotated[int, Query(ge=1, le=50)] = 10):
    return {"kitne": kitne}
```

```try
POST /students {"naam": "riya sen", "umar": 10, "phone": "9876543210"}
POST /students {"naam": "Riya", "umar": 50, "phone": "9876543210"}
GET /list?kitne=20
GET /list?kitne=500
```

### Line by line
- `Field(ge=3, le=20)` matlab umar 3 se 20.
- `@field_validator` apna niyam likhne ke liye hai. `any(...)` poochhta hai "kya ek bhi digit hai?"
- `value.title()` ne `riya sen` ko `Riya Sen` bana diya.
- 50 saal ka student mana ho gaya, function chala hi nahi.

### Galti mat karna
Validator mein `return value` bhool gaye to naam `None` ban jayega.

### Yaad rakho
Type batata hai "kya hai". Field batata hai "kitna aur kaisa hai".

### Practice
Q6.1 `Product` banao: naam kam se kam 3 akshar, daam 0 se bada.
Q6.2 `/dice/{n}` banao jisme n sirf 1 se 6 ho. `Path` use karo.
Q6.3 `User` banao jisme password kam se kam 8 akshar ka ho aur usme ek digit zaroor ho.

## 7. CRUD: banao, dekho, badlo, hatao

### Kahani
Almaari mein kapde rakhte ho, dekhte ho, badalte ho, hataate ho. Lagbhag har app yahi 4 kaam karti hai.

### Matlab kya hai
**CRUD** = Create, Read, Update, Delete. Yeh `POST`, `GET`, `PUT`, `DELETE` se hote hain.

Abhi data dictionary mein rakhenge. App band to data gayab. Database Chapter 11 mein.

### Code
```python app
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Kapda(BaseModel):
    naam: str
    rang: str

almaari: dict[int, Kapda] = {}
agla_id = 1

@app.post("/kapde")
def banao(kapda: Kapda):
    global agla_id
    almaari[agla_id] = kapda
    agla_id += 1
    return {"id": agla_id - 1, "kapda": kapda}

@app.get("/kapde")
def sab_dekho():
    return almaari

@app.put("/kapde/{id}")
def badlo(id: int, kapda: Kapda):
    if id not in almaari:
        return {"error": "Nahi mila"}
    almaari[id] = kapda
    return kapda

@app.delete("/kapde/{id}")
def hatao(id: int):
    if id not in almaari:
        return {"error": "Nahi mila"}
    return {"hataya": almaari.pop(id)}
```

```try
POST /kapde {"naam": "Shirt", "rang": "laal"}
POST /kapde {"naam": "Topi", "rang": "neeli"}
PUT /kapde/1 {"naam": "Shirt", "rang": "hara"}
DELETE /kapde/2
GET /kapde
DELETE /kapde/99
```

### Line by line
- Har kapde ko apna `id` mila.
- Ek hi path `/kapde` par `GET` aur `POST` dono hain. Method alag, kaam alag.
- `badlo` mein `id` path se aaya, `kapda` body se.
- Aakhri jawab dekho: cheez nahi mili, phir bhi `200` aaya! Yeh galat hai. Agle chapter mein theek karenge.

### Galti mat karna
Path mein kaam ka naam mat likho, jaise `/kapde/delete/2`. Method khud batata hai kaam kya hai: `DELETE /kapde/2`.

### Yaad rakho
Path = cheez. Method = kaam.

### Practice
Q7.1 Books ka CRUD banao: jodo, sab dekho, ek dekho, hatao.
Q7.2 Upar ke example mein `GET /kapde?rang=laal` se rang ke hisaab se dekhna jodo.
Q7.3 `PATCH /kapde/{id}/rang` banao jo sirf rang badle. (`PATCH` = thoda sa badlo.)

## 8. Status codes aur HTTPException

### Kahani
Traffic light rang se bata deti hai: hara, peela, laal. Response ka **status code** bhi bina padhe bata deta hai ki kya hua.

### Matlab kya hai
| Code | Matlab |
|---|---|
| `200` | theek hai |
| `201` | naya ban gaya |
| `204` | ho gaya, dikhane ko kuch nahi |
| `400` | tumne galat maanga |
| `401` | pehle login karo |
| `403` | login hai, par ijazat nahi |
| `404` | nahi mila |
| `409` | takkar: pehle se hai |
| `422` | data ke niyam toote |
| `500` | server mein gadbad (hamari galti) |

4 se shuru = client ki galti. 5 se shuru = server ki galti.

### Code
```python app
from fastapi import FastAPI, HTTPException, status

app = FastAPI()

dost = {"aman": 10}

@app.get("/dost/{naam}")
def dekho(naam: str):
    if naam not in dost:
        raise HTTPException(status_code=404, detail="Dost nahi mila")
    return {"naam": naam, "umar": dost[naam]}

@app.post("/dost/{naam}", status_code=status.HTTP_201_CREATED)
def jodo(naam: str, umar: int):
    if naam in dost:
        raise HTTPException(409, "Yeh dost pehle se hai")
    dost[naam] = umar
    return {"naam": naam, "umar": umar}

@app.delete("/dost/{naam}", status_code=204)
def hatao(naam: str):
    if naam not in dost:
        raise HTTPException(404, "Dost nahi mila")
    del dost[naam]
```

```try
GET /dost/aman
GET /dost/om
POST /dost/om?umar=11
POST /dost/aman?umar=5
DELETE /dost/aman
```

### Line by line
- `raise HTTPException` function ko wahin rok deta hai aur code ke saath jawab bhejta hai.
- `status_code=201` decorator mein likha: sab theek raha to yeh code.
- `204` mein body khaali hoti hai.
- `status.HTTP_201_CREATED` bas `201` ka padhne wala naam hai.

### Galti mat karna
`return HTTPException(...)` mat likho. `raise` likho. `return` karoge to 404 nahi jayega.

### Yaad rakho
Gadbad ho to `raise HTTPException(code, "wajah")`.

### Practice
Q8.1 `/bhaag?a=10&b=2` banao. b 0 ho to `400` do.
Q8.2 Batao code: password galat, cheez nahi mili, naya user bana, server crash, student ne teacher wala page khola.
Q8.3 Chapter 7 ke `badlo` aur `hatao` ko sahi codes ke saath likho.

## 9. Response model: kya dikhana hai

### Kahani
Report card par marks dikhte hain, par teacher ke private notes nahi. Andar bahut kuch hota hai, bahar sirf zaroori jaata hai.

### Matlab kya hai
- `response_model` = bahar kaunsa data jayega.
- Aksar teen class banate hain: common, andar aane wali, bahar jaane wali.
- Isse password jaisi cheez galti se bahar nahi jaati.

### Code
```python app
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class UserBase(BaseModel):
    naam: str

class UserIn(UserBase):
    password: str

class UserOut(UserBase):
    id: int

users = []

@app.post("/users", response_model=UserOut, status_code=201)
def banao(user: UserIn):
    naya = {"id": len(users) + 1, **user.model_dump()}
    users.append(naya)
    return naya

@app.get("/users")
def sab() -> list[UserOut]:
    return users
```

```try
POST /users {"naam": "Riya", "password": "aam12345"}
GET /users
```

### Line by line
- `UserIn` aur `UserOut` dono ne `UserBase` se `naam` liya. Inheritance ka fayda!
- `user.model_dump()` model ko dictionary banata hai. `**` use khol deta hai.
- Humne `naya` mein password bhi lautaya, par `response_model` ne chhaan diya.
- `-> list[UserOut]` likhna bhi wahi kaam karta hai.

### Galti mat karna
Yahan password seedha save ho raha hai. Yeh sirf seekhne ke liye hai. Asli tareeka (hash) Chapter 12 mein.

### Yaad rakho
Andar aane ka model alag, bahar jaane ka alag.

### Practice
Q9.1 `Product` mein `kharid_daam` chhupao, sirf `naam` aur `bech_daam` dikhao.
Q9.2 `StudentIn` aur `StudentOut` banao. Out mein `grade` bhi ho jo marks se bane.
Q9.3 `response_model` hata do to upar ke example mein kya khatra hai?

## Revision Test 1
R1.1 Batao kahan se aayega (path, query ya body): `/items/{id}` ka `id`; function ka `page: int = 1`; `item: Item` jahan Item ek BaseModel hai.
R1.2 Galti dhoondo: `/users/{id}` pehle likha hai aur `/users/me` baad mein.
R1.3 `POST /marks` banao: `naam` aur `marks` (0-100). Jawab mein `pass` ya `fail` do.
R1.4 `GET /words?text=...` banao jo shabdon ki ginti de. Text khaali ho to `422` aaye.
R1.5 `401` aur `403` mein kya fark hai?

## Project 1: Student Records API

**Goal:** School ke students ki API banao. Data abhi memory (dictionary) mein rahega.

**Endpoints:**

| Method | Path | Kaam |
|---|---|---|
| `POST` | `/students` | naya student, `201` |
| `GET` | `/students` | sab dekho, `min_marks` se chhaanto |
| `GET` | `/students/topper` | sabse zyada marks |
| `GET` | `/students/{id}` | ek dekho |
| `PUT` | `/students/{id}` | badlo |
| `DELETE` | `/students/{id}` | hatao, `204` |

**Niyam:**

- Naam 2 se 30 akshar, marks 0 se 100.
- Jawab mein `id` aur `grade` bhi ho (`grade` khud bane).
- Na mile to `404`. Same naam dobara aaye to `409`.

**Steps:**

1. `StudentIn` aur `StudentOut` models banao.
2. Student dhoondne ka chhota helper function banao, jo na mile to `404` de.
3. Ek-ek endpoint banao aur har baar `/docs` se check karo.

**Extra challenge:** `GET /stats` banao: kul students, average, kitne pass.

# Part 2: Asli app jaisi API

## 10. Depends: helper khud aa jaye

### Kahani
Cook ko sabzi kati hui chahiye. Woh khud nahi kaatta, helper kaat kar rakh deta hai. Cook bas bolta hai "mujhe kati sabzi chahiye". **Depends** wahi helper bulata hai.

### Matlab kya hai
- **Dependency** = function jise FastAPI endpoint se **pehle** chalata hai.
- `Annotated[dict, Depends(helper)]` = "helper ka jawab mujhe de do".
- Fayda: ek hi code baar-baar nahi likhna padta.
- `yield` wali dependency kaam ke baad safai bhi karti hai.

### Code
```python app
from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException

app = FastAPI()

def pages(shuru: int = 0, kitne: int = 2):
    return {"shuru": shuru, "kitne": kitne}

def chaabi_check(x_chaabi: Annotated[str | None, Header()] = None):
    if x_chaabi != "khul-ja-sim-sim":
        raise HTTPException(401, "Chaabi galat hai")
    return "Alibaba"

Pages = Annotated[dict, Depends(pages)]
Dost = Annotated[str, Depends(chaabi_check)]

@app.get("/aam")
def aam(p: Pages):
    return p

@app.get("/khazana")
def khazana(kaun: Dost, p: Pages):
    return {"kaun": kaun, "sona": 100, "page": p}
```

```try
GET /aam?kitne=5
GET /khazana
GET /khazana | X-Chaabi: khul-ja-sim-sim
```

### Line by line
- `pages` ke parameters `/aam` ki query ban gaye. Dono endpoints use kar rahe hain.
- `chaabi_check` ne `HTTPException` uthaya, to `khazana` chala hi nahi.
- **Header** = request ke saath jaane wali chhoti chitthi. `x_chaabi` apne aap `X-Chaabi` header ban jaata hai.
- `Pages = Annotated[...]` ek chhota naam hai, taaki baar-baar lamba na likhna pade.

### Galti mat karna
`Depends(pages)` likho, `Depends(pages())` nahi. Parchi do, khaana mat banao! (Python book, Chapter 30.)

### Yaad rakho
Baar-baar wala kaam helper mein, aur `Depends` se maang lo.

### Practice
Q10.1 `rang` query lene wali dependency banao jo sirf `laal`, `hara`, `neela` maane, baaki par `400`.
Q10.2 Path ke `id` se cheez dhoondne wali dependency banao. Na mile to `404`. `GET` aur `DELETE` dono mein use karo.
Q10.3 Decorator aur `Depends` se login check mein kya farak hai?

## 11. Database: SQLite

### Kahani
Dictionary board par likha hai: band karo, mit gaya. **Database** pakki almaari hai jisme register rakhe hain. Bijli jaaye to bhi data rehta hai.

### Matlab kya hai
- **Database** = data ko pakka aur tareeke se rakhne ki jagah.
- **Table** = register. **Row** = ek line. **Column** = ek khaana.
- **SQL** = database se baat karne ki bhasha.
- **SQLite** = Python ke saath aane wala chhota database. Ek hi file mein rehta hai.

| SQL | Kaam |
|---|---|
| `INSERT INTO` | jodo |
| `SELECT` | dekho |
| `UPDATE` | badlo |
| `DELETE FROM` | hatao |

### Code
```python app
import sqlite3
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel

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
    setup.execute("""CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY,
        naam TEXT NOT NULL,
        marks INTEGER NOT NULL)""")
setup.close()

Db = Annotated[sqlite3.Connection, Depends(get_db, scope="function")]
app = FastAPI()

class StudentIn(BaseModel):
    naam: str
    marks: int

class StudentOut(StudentIn):
    id: int

@app.post("/students", status_code=201)
def banao(s: StudentIn, db: Db) -> StudentOut:
    cur = db.execute("INSERT INTO students (naam, marks) VALUES (?, ?)",
                     (s.naam, s.marks))
    return StudentOut(id=cur.lastrowid, **s.model_dump())

@app.get("/students")
def sab(db: Db) -> list[StudentOut]:
    rows = db.execute("SELECT * FROM students ORDER BY marks DESC")
    return [StudentOut(**row) for row in rows]

@app.delete("/students/{id}", status_code=204)
def hatao(id: int, db: Db):
    cur = db.execute("DELETE FROM students WHERE id = ?", (id,))
    if cur.rowcount == 0:
        raise HTTPException(404, "Student nahi mila")
```

```try
POST /students {"naam": "Aman", "marks": 80}
POST /students {"naam": "Riya", "marks": 95}
GET /students
```

App band karke dobara chalao. Data wahin hai:

```try
GET /students
DELETE /students/1
DELETE /students/50
```

### Line by line
- `get_db` har request ke liye connection kholta hai. `yield` ke baad `commit` (pakka save) aur `close`.
- Beech mein error aaye to `commit` nahi hota, par `close` zaroor hota hai.
- `scope="function"` matlab jawab bhejne se **pehle** save ho jaye.
- `PRIMARY KEY` = har row ka apna number, khud banta hai.
- `row_factory` se row ko dictionary jaisa use kar sakte hain.
- `(id,)` ek cheez wala tuple hai. Comma zaroori hai.
- `rowcount` batata hai kitni lines par asar hua.

### Galti mat karna
SQL mein f-string se value **kabhi** mat daalo. Koi `naam` mein apna SQL likhkar tumhara data uda sakta hai. Isse **SQL injection** kehte hain. Hamesha `?` lagao aur value alag do.

Badi apps mein aksar `SQLModel` ya `SQLAlchemy` use hota hai, jisme table bhi Python class hoti hai. Pehle yeh basic samajh lo.

### Yaad rakho
`?` se value do, `commit` se save, `close` se band.

### Practice
Q11.1 `GET /students/{id}` jodo. Na mile to `404`.
Q11.2 `PUT /students/{id}` jodo jo marks badle.
Q11.3 `GET /students?min_marks=50` banao. Chhaantna SQL se karo.

## 12. Login: password aur token

### Kahani
Mela dekhne gaye. Gate par ticket dikhaya, haath par **band** baandh diya. Ab har jhoole par ticket nahi, bas band dikhao. Password = ticket. **Token** = band.

### Matlab kya hai
- **Hash** = password ka keema. Keeme se wapas aloo nahi banta! Database mein hash rakhte hain, password nahi.
- **Salt** = har password mein thoda alag namak, taaki same password ka hash bhi alag ho.
- **Token** = lamba random text jo login ke baad milta hai.
- Har request mein header jaata hai: `Authorization: Bearer <token>`.

### Code
```python app
import hashlib, hmac, secrets
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordBearer
from fastapi.security import OAuth2PasswordRequestForm

app = FastAPI()
users = {}       # naam -> (salt, hash)
tokens = {}      # token -> naam

def keema(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=salt,
                          n=2**14, r=8, p=1)

def user_jodo(naam: str, password: str):
    salt = secrets.token_bytes(16)
    users[naam] = (salt, keema(password, salt))

user_jodo("riya", "aam12345")

oauth2 = OAuth2PasswordBearer(tokenUrl="login")

def kaun_hai(token: Annotated[str, Depends(oauth2)]) -> str:
    if token not in tokens:
        raise HTTPException(401, "Token galat hai",
                            headers={"WWW-Authenticate": "Bearer"})
    return tokens[token]

User = Annotated[str, Depends(kaun_hai)]

@app.post("/login")
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()]):
    salt, asli = users.get(form.username, (b"x" * 16, b""))
    if not hmac.compare_digest(keema(form.password, salt), asli):
        raise HTTPException(401, "Naam ya password galat")
    token = secrets.token_hex(16)
    tokens[token] = form.username
    return {"access_token": token, "token_type": "bearer"}

@app.get("/main")
def main(user: User):
    return {"msg": f"Hello {user}"}

tokens["demo-token"] = "riya"    # sirf is book ke demo ke liye
```

```try
POST /login form username=riya&password=galat
GET /main
GET /main | Authorization: Bearer nakli
GET /main | Authorization: Bearer demo-token
```

Sahi password par `/login` aisa jawab deta hai (token har baar alag):

```text
200 {"access_token": "9f1c...", "token_type": "bearer"}
```

### Line by line
- `scrypt` jaan-boojhkar dheema hai, taaki chor lakhon password jaldi try na kar sake.
- `secrets` module safe random banata hai. `random` module iske liye nahi hai.
- `compare_digest` dono hash ko safe tareeke se milata hai.
- Error mein yeh nahi bataya ki naam galat tha ya password. Chor ko madad kyun karein?
- `OAuth2PasswordBearer` header se token nikaalta hai, aur `/docs` mein **Authorize** button laata hai.
- `User` wala har endpoint apne aap safe ho gaya.

### Galti mat karna
- Password ko seedha save ya print mat karo.
- Demo token jaisi cheez asli app mein mat rakho.
- Asli app `https` par chalao, aur token ki expiry (khatam hone ka time) rakho. **JWT** ek mashhoor token type hai, use baad mein seekh sakte ho.

### Yaad rakho
Password ka hash rakho. Login par token do. Har request par token check karo.

### Practice
Q12.1 `POST /signup` banao. Naam pehle se ho to `409`.
Q12.2 `POST /logout` banao jo token ko bekaar kar de.
Q12.3 `/admin` banao jise sirf `riya` khol sake, baaki ko `403`.

## 13. async routes aur background kaam

### Kahani
Yaad hai ek waiter jo intezaar mein khada nahi rehta? FastAPI wahi waiter hai. Aur "khaana khao, bartan baad mein dhul jayenge": yeh **background task** hai.

### Matlab kya hai
- Endpoint `def` ya `async def` dono ho sakta hai.
- Andar `await` wala tool hai to `async def`.
- Normal, rukne wala code hai (jaise `sqlite3`) to `def`. FastAPI use alag thread mein chalata hai.
- `BackgroundTasks` = jawab pehle bhejo, kaam baad mein karo.

### Code
```python app
import asyncio
import time
from fastapi import BackgroundTasks, FastAPI

app = FastAPI()
diary = []

async def lao(cheez):
    await asyncio.sleep(0.3)       # doosre server ka intezaar
    return cheez

@app.get("/thali")
async def thali():
    shuru = time.time()
    sab = await asyncio.gather(lao("roti"), lao("dal"), lao("chawal"))
    return {"thali": sab, "second": round(time.time() - shuru, 1)}

def email_bhejo(kisko):
    diary.append(f"Email gaya: {kisko}")

@app.post("/order/{naam}")
def order(naam: str, tasks: BackgroundTasks):
    tasks.add_task(email_bhejo, naam)
    return {"msg": "Order mil gaya", "diary": len(diary)}

@app.get("/diary")
def dekho():
    return diary
```

```try
GET /thali
POST /order/riya
GET /diary
```

### Line by line
- Teen cheezein ek saath aayi, isliye 0.9 nahi, sirf 0.3 second.
- Order ke jawab mein diary 0 thi. Email **baad mein** gaya.
- `add_task(email_bhejo, naam)`: function bina `()` ke diya.

### Galti mat karna
`async def` ke andar `time.sleep()` ya koi aur rukne wala code mat likho. Poora server ruk jayega, sab users atak jayenge. Samajh na aaye to simple `def` likho.

### Yaad rakho
`await` chahiye to `async def`, nahi to `def`.

### Practice
Q13.1 `/ruko/{second}` banao jo utna ruke, par doosri requests ko na roke.
Q13.2 `POST /signup/{naam}` banao jo background mein `Welcome` message diary mein likhe.
Q13.3 Batao `def` ya `async def`: sqlite3 wala endpoint, `await` wala HTTP client, sirf dictionary lautane wala.

## 14. App ko files mein baanto

### Kahani
Ghar mein sab kuch ek kamre mein rakhoge to kuch nahi milega. Kitchen alag, bedroom alag. Badi app bhi alag files mein baantte hain.

### Matlab kya hai
- `APIRouter` = chhoti app, jise badi app mein jodte hain.
- `prefix` = sab paths ke aage kya lage.
- `tags` = `/docs` mein group ka naam.

### Code
Folder aisa hoga:

```text
project/
  main.py
  models.py
  routers/
    __init__.py      (khaali file)
    books.py
```

```python file=models.py
from pydantic import BaseModel

class Book(BaseModel):
    naam: str
    pages: int
```

```python file=routers/books.py
from fastapi import APIRouter
from models import Book

router = APIRouter(prefix="/books", tags=["Books"])
books: list[Book] = []

@router.get("")
def sab():
    return books

@router.post("", status_code=201)
def jodo(book: Book):
    books.append(book)
    return book
```

```python app
from fastapi import FastAPI
from routers import books

app = FastAPI(title="Meri Library")
app.include_router(books.router)

@app.get("/")
def home():
    return {"msg": "Library khuli hai"}
```

```try
GET /
POST /books {"naam": "Panchatantra", "pages": 120}
GET /books
```

### Line by line
- `@router.get("")` ka poora path `/books` hai, kyunki prefix aage laga.
- `include_router` ne kamra ghar mein jod diya.
- `main.py` ab chhota aur saaf hai.
- `__init__.py` batati hai ki folder ek Python package hai.

### Galti mat karna
Do files ek doosre ko import karein to **circular import** error aata hai. Common cheez (jaise models, database) alag file mein rakho.

### Yaad rakho
Har topic ki apni router file. `main.py` sirf jodta hai.

### Practice
Q14.1 `routers/members.py` banao aur app mein jodo.
Q14.2 Router par dependency lagao taaki uske saare endpoints ko chaabi chahiye ho.
Q14.3 To-Do app ke liye folder ka naksha banao (code nahi).

## 15. API ki testing

### Kahani
Naya jhoola lagane ke baad pehle khud jhool kar dekhte hain, phir bachchon ko dete hain. API ko bhi pehle test karo.

### Matlab kya hai
- `TestClient` = nakli browser. Server chalaye bina request bhejta hai.
- pytest ke saath chalta hai (Python book, Chapter 44).
- `app.dependency_overrides` = test mein asli helper ki jagah nakli helper lagao.

### Code
```python app
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException

app = FastAPI()

def kaun_hai() -> str:
    raise HTTPException(401, "Pehle login karo")

@app.get("/square/{n}")
def square(n: int):
    return {"jawab": n * n}

@app.get("/main")
def main(user: Annotated[str, Depends(kaun_hai)]):
    return {"user": user}
```

```python pytest
import pytest
from fastapi.testclient import TestClient
from main import app, kaun_hai

client = TestClient(app)

@pytest.fixture
def login():
    app.dependency_overrides[kaun_hai] = lambda: "riya"
    yield
    app.dependency_overrides.clear()

def test_square():
    r = client.get("/square/5")
    assert r.status_code == 200
    assert r.json() == {"jawab": 25}

def test_galat_data():
    assert client.get("/square/abc").status_code == 422

def test_bina_login():
    assert client.get("/main").status_code == 401

def test_login_ke_saath(login):
    assert client.get("/main").json() == {"user": "riya"}
```

### Line by line
- `client.get(...)` request bhejta hai. `r.json()` jawab dictionary mein deta hai.
- `client.post("/x", json={...})` se body bhejte hain.
- `login` fixture ne `kaun_hai` ki jagah nakli function laga diya.
- `yield` ke baad safai hui, taaki doosre tests kharab na hon.

### Galti mat karna
Sirf sahi data test mat karo. `404`, `401`, `422` bhi test karo.

### Yaad rakho
Har endpoint ke liye kam se kam do tests: ek sahi, ek galat.

### Practice
Q15.1 `/hello/{naam}` banao aur uska test likho.
Q15.2 `POST /items` banao (daam 0 se bada). Sahi aur galat dono data test karo.
Q15.3 `dependency_overrides.clear()` bhool gaye to kya hoga?

## Revision Test 2
R2.1 Batao kya use karoge: har endpoint mein login check, ek file mein 50 endpoints, jawab ke baad email bhejna.
R2.2 Galti dhoondo: SQL query f-string se bani hai aur usme user ka diya naam seedha daala hai.
R2.3 Password seedha save karne mein kya khatra hai? Salt kyun chahiye?
R2.4 SQLite se `POST /notes` aur `GET /notes` banao.
R2.5 R2.4 ke liye 2 tests likho.

## Project 2: To-Do API

**Goal:** Poori asli jaisi API: signup, login, apne-apne kaam, database, aur tests.

**Endpoints:**

| Method | Path | Kaam |
|---|---|---|
| `POST` | `/signup` | naya user, `201` |
| `POST` | `/login` | token do |
| `POST` | `/todos` | naya kaam, `201` |
| `GET` | `/todos` | mere kaam, `ho_gaya` se chhaanto |
| `PATCH` | `/todos/{id}` | naam ya `ho_gaya` badlo |
| `DELETE` | `/todos/{id}` | hatao, `204` |

**Niyam:**

- Bina login `/todos` par `401`.
- Riya, Aman ke kaam na dekh sake, na badal sake. Aise mein `404` do.
- Password ka sirf hash save ho.
- Token bhi database mein ho, taaki app dobara chalne par login rahe.

**Tables:** `users` (naam, salt, hash), `tokens` (token, user_id), `todos` (user_id, kaam, ho_gaya)

**Steps:**

1. `db.py`: tables aur `get_db`.
2. `auth.py`: hash, signup, login, `kaun_hai`.
3. `todos.py`: router, sab par login zaroori.
4. `main.py`: dono router jodo.
5. `test_app.py`: signup se delete tak poora test.

**Extra challenge:** Token ki expiry, har kaam ki `aakhri_tareekh`, aur `kitne`/`shuru` se pagination.
