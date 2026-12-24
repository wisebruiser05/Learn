# Part 3: Functions

## 13. Functions: apni machine banao

### Kahani
Juice machine socho. Phal daalo, juice nikalta hai. Machine ek baar banti hai, par roz kaam aati hai. **Function** aisi hi machine hai.

### Matlab kya hai
- **Function** = kaam ka ek naam wala packet.
- `def` se banate hain. Naam ke aage `()` lagakar chalate hain. Chalane ko **call** kehte hain.
- **Parameter** = machine mein kya jayega.
- `return` = machine se kya bahar aayega.

### Code
```python
def namaste(naam):
    print(f"Namaste {naam}!")

namaste("Aman")
namaste("Riya")

def jodo(a, b):
    return a + b

jawab = jodo(5, 7)
print(jawab)
print(jodo(1, 2) * 10)
```

### Line by line
- `def namaste(naam):` machine banayi. Abhi chali nahi.
- `namaste("Aman")` ab chali, `naam` mein `"Aman"` gaya.
- `return a + b` jawab **wapas deta hai**. Use variable mein rakh sakte hain.
- `return` ke baad function wahin khatam ho jaata hai.

### Galti mat karna
`print` aur `return` ek nahi hain. `print` sirf dikhata hai. `return` value haath mein deta hai.

```python
def jodo(a, b):
    print(a + b)      # return nahi kiya

x = jodo(2, 3)
print(x)
```

`return` nahi likha to function `None` deta hai. `None` matlab "kuch nahi".

### Yaad rakho
`def` = banao, `()` = chalao, `return` = jawab wapas do.

### Practice
Q13.1 `square(n)` function banao jo `n * n` return kare.
Q13.2 `bada(a, b)` function banao jo dono mein se bada number return kare.
Q13.3 `is_even(n)` banao jo `True` ya `False` return kare.
Q13.4 `vowels(text)` banao jo batae text mein kitne a, e, i, o, u hain.

## 14. Default values, *args aur **kwargs

### Kahani
Chai wala: "Chai mein cheeni?" Tum kuch na bolo to woh 1 chammach daal deta hai. Yeh **default** hai. Aur school trip ki bus mein kabhi 5 bachche, kabhi 50. Bus sabko le leti hai. Yeh `*args` hai.

### Matlab kya hai
- **Default value** = kuch na do to yeh maan lo.
- **Keyword argument** = naam likhkar value dena, `cheeni=2`.
- `*args` = kitni bhi values le lo. Andar **tuple** banta hai.
- `**kwargs` = kitni bhi naam wali values le lo. Andar **dictionary** banti hai.

### Code
```python
def chai(naam, cheeni=1):
    print(f"{naam}: {cheeni} chammach cheeni")

chai("Aman")
chai("Riya", cheeni=2)

def total(*args):
    print(args)
    return sum(args)

print(total(10, 20))
print(total(1, 2, 3, 4))

def profile(**kwargs):
    for key, value in kwargs.items():
        print(key, "=", value)

profile(naam="Om", umar=10)

numbers = [5, 6]
print(total(*numbers))
```

### Line by line
- `cheeni=1` default hai. Riya ne 2 bola, to 2 liya.
- `*args` ne saari values ek tuple mein bhar li.
- `**kwargs` ne naam aur value ki dictionary bana li.
- `total(*numbers)` ulta kaam: list ko khol kar alag-alag values bhej di.
- Asli jaadu `*` aur `**` mein hai. `args` aur `kwargs` sirf naam hain.

### Galti mat karna
Default mein khaali list `[]` mat rakho. Woh har call mein **wahi purani** list rehti hai.

```python
def jodo(cheez, bag=[]):
    bag.append(cheez)
    return bag

print(jodo("copy"))
print(jodo("pencil"))
```

Doosre bag mein bhi `copy` aa gayi! Sahi tareeka: `bag=None` rakho, aur andar `if bag is None: bag = []` likho.

### Yaad rakho
`*args` = kitni bhi values. `**kwargs` = kitni bhi naam wali values. Yeh decorators mein bahut kaam aayenge!

### Practice
Q14.1 `power(n, p=2)` banao. `power(5)` se 25 aur `power(2, 3)` se 8 aana chahiye.
Q14.2 `sabse_bada(*args)` banao jo sabse bada number return kare, `max` ke bina.
Q14.3 `student(**kwargs)` banao jo sab details `naam: Aman` jaise dikhaye.
Q14.4 `jodo` function ki list wali galti theek karke dikhao.

## 15. Scope aur lambda

### Kahani
Ghar ke andar tumhe "Chhotu" kehte hain. School mein koi yeh naam nahi jaanta. Function ke andar bana variable bhi bahar koi nahi jaanta. Isse **scope** kehte hain.

### Matlab kya hai
- **Scope** = variable kahan tak pehchana jaata hai.
- **Local** = function ke andar bana, wahin tak.
- **Global** = sabse bahar bana, sab dekh sakte hain.
- **Lambda** = ek line ka chhota function, bina naam ke.

### Code
```python
school = "Sunrise"            # global

def dikhao():
    naam = "Aman"             # local
    print(naam, "padhta hai", school, "mein")

dikhao()

double = lambda x: x * 2
print(double(5))

bachche = [("Aman", 80), ("Riya", 95), ("Om", 60)]
bachche.sort(key=lambda b: b[1], reverse=True)
print(bachche)
```

### Line by line
- `dikhao` andar se `school` ko dekh sakta hai.
- `lambda x: x * 2` matlab "x lo, x * 2 do". `return` likhna nahi padta.
- `key=lambda b: b[1]` matlab "marks dekhkar line lagao".
- `reverse=True` matlab bada pehle.

### Galti mat karna
Local variable bahar mat maango.

```python fail
def f():
    andar = 5

f()
print(andar)
```

Bahar chahiye to `return andar` karo.

### Yaad rakho
Andar ka naam andar hi rehta hai. Bahar bhejna hai to `return`.

### Practice
Q15.1 Ek lambda banao jo do numbers ka jod de.
Q15.2 `["kela", "aam", "angoor"]` ko lambai ke hisaab se lagao.
Q15.3 Output batao: bahar `x = 1` hai, function `f` ke andar `x = 2` hai. `f()` chalane ke baad `print(x)` kya dega?

## Revision Test 3
R3.1 `return` aur `print` mein kya fark hai? Ek example do.
R3.2 `average(*args)` banao. Koi number na diya jaye to 0 return kare.
R3.3 Galti dhoondo: `def add(a, b): a + b` ke baad `print(add(2, 3))` kya dikhayega aur kyun?
R3.4 `ulta(text)` banao jo text ko ulta return kare. Phir check karo ki `"madam"` ulta karne par wahi rehta hai.
R3.5 `[1, 2, 3, 4, 5, 6]` mein se even numbers ka jod dene wala function banao.

## Project 3: Marks Report Card

**Goal:** Bachchon ke marks se poora report card banao. Har kaam ke liye alag function ho.

**Aisa dikhna chahiye:**

```text
Riya       Total: 270  Average: 90.0  Grade: A
Aman       Total: 210  Average: 70.0  Grade: B
Om         Total: 90   Average: 30.0  Grade: F
Topper: Riya
Class average: 63.3
```

**Steps:**

1. Dictionary banao: `{"Aman": [70, 65, 75], ...}`
2. `average(marks)` function banao.
3. `grade(avg)` function banao: 80+ `A`, 60+ `B`, 33+ `C`, baaki `F`.
4. `report(data)` function banao jo average ke hisaab se line lagakar sab dikhaye.
5. Topper aur class average dikhao.

**Extra challenge:** Har subject ka topper bhi dikhao.

# Part 4: Roz ke tools

## 16. Errors aur try / except

### Kahani
Cycle chalate waqt helmet pehente ho. Girna zaroori nahi, par gir gaye to bachaav hai. `try / except` program ka helmet hai.

### Matlab kya hai
- **Exception** = program chalte waqt aane wali error.
- `try` = yeh karke dekho.
- `except` = gadbad ho to yeh karo.
- `else` = gadbad nahi hui to yeh karo.
- `finally` = chahe kuch bhi ho, yeh zaroor karo.
- `raise` = khud error uthana.

### Code
```python
def baanto(toffee, dost):
    try:
        har_ek = toffee / dost
    except ZeroDivisionError:
        print("Koi dost hi nahi hai!")
    else:
        print("Har ek ko", har_ek)
    finally:
        print("Kaam khatam")

baanto(10, 2)
baanto(10, 0)

def umar_set(umar):
    if umar < 0:
        raise ValueError("Umar minus mein nahi hoti")
    return umar

try:
    umar_set(-5)
except ValueError as e:
    print("Error mili:", e)
```

### Line by line
- `10 / 0` nahi ho sakta, isliye `ZeroDivisionError` aaya. `except` ne pakad liya.
- Program band nahi hua, aage chalta raha.
- `raise ValueError(...)` ne humari apni error uthayi.
- `as e` error ka message `e` mein rakhta hai.

### Galti mat karna
Khaali `except:` mat likho. Woh har error chhupa deta hai, tumhari spelling ki galti bhi! Hamesha error ka naam likho.

### Yaad rakho
`try` mein risky kaam, `except` mein bachaav, `raise` se khud error.

### Practice
Q16.1 `int("abc")` kaunsi error deta hai? Use pakadkar `Number likho!` dikhao.
Q16.2 List `[1, 2, 3]` se index 10 maango aur error pakdo.
Q16.3 User se number poochho. Galat likhe to dobara poochho, jab tak sahi number na de.
Q16.4 `nikalo(balance, paise)` banao. Paise balance se zyada ho to `ValueError` uthao.

## 17. Files aur JSON

### Kahani
Program band hote hi variables gayab ho jaate hain, jaise board mitane par sab mit jaata hai. Yaad rakhna hai to diary mein likho. **File** computer ki diary hai.

### Matlab kya hai
- `open(naam, mode)` file kholta hai.
- `"w"` = naya likho (purana mit jayega), `"a"` = end mein jodo, `"r"` = padho.
- `with` kaam ke baad file apne aap band karta hai.
- **JSON** = data ko text mein save karne ka tareeka. List aur dictionary dono save hoti hain.
- `import json` = Python ka bana-banaya `json` tool le aao.

### Code
```python
with open("diary.txt", "w", encoding="utf-8") as f:
    f.write("Aaj maine Python padhi\n")

with open("diary.txt", "a", encoding="utf-8") as f:
    f.write("Bahut mazaa aaya\n")

with open("diary.txt", encoding="utf-8") as f:
    for line in f:
        print(line.strip())

import json

student = {"naam": "Riya", "marks": [90, 85]}
with open("student.json", "w") as f:
    json.dump(student, f)

with open("student.json") as f:
    wapas = json.load(f)
print(wapas["naam"], wapas["marks"][0])
```

### Line by line
- `"w"` ne nayi file banayi. `"a"` ne end mein line jodi.
- `encoding="utf-8"` se Hindi akshar bhi sahi save hote hain.
- `line.strip()` line ke end ka `\n` hatata hai.
- `f.read()` poori file ek text mein deta hai, `f.readlines()` saari lines ki list deta hai.
- `json.dump` save karta hai, `json.load` wapas laata hai.

### Galti mat karna
Jo file hai hi nahi, use padhoge to error aayegi.

```python fail
with open("gayab.txt") as f:
    print(f.read())
```

Bachne ke liye `try / except FileNotFoundError` lagao.

### Yaad rakho
`"w"` purana mitata hai, `"a"` jodta hai. List ya dict save karni ho to JSON.

### Practice
Q17.1 `dost.txt` mein 3 doston ke naam likho, phir padhkar dikhao.
Q17.2 Batao `dost.txt` mein kitni lines hain.
Q17.3 `{"aam": 50}` ko JSON mein save karo, wapas load karo, `"kela": 20` jodo aur phir save karo.
Q17.4 File na mile to `File nahi mili` dikhao, program band na ho.

## 18. Modules, pip aur virtual environment

### Kahani
Tumhe screwdriver chahiye. Khud nahi banate, toolbox se nikaal lete ho. **Module** bana-banaya toolbox hai. Jo tool ghar mein nahi, woh dukaan se laate ho. Python ki dukaan se laane wala hai **pip**.

### Matlab kya hai
- **Module** = Python ki file jisme bane-banaye functions hain.
- `import` = toolbox kholo.
- **pip** = internet se naye packages install karta hai.
- **Virtual environment** = har project ka apna alag toolbox, taaki tools aapas mein na ladein.

### Code
```python
import math
from datetime import date

print(math.sqrt(49))
print(math.pi)

janmdin = date(2015, 8, 15)
print(janmdin.year)
print((date(2015, 12, 25) - janmdin).days, "din baad Christmas")
```

`time` toolbox bhi aage bahut kaam aayega. `time.time()` ghadi dekhta hai (second mein), aur `time.sleep()` utne second rukta hai:

```python
import time

shuru = time.time()
time.sleep(0.5)
laga = time.time() - shuru
print(f"{laga:.1f} second lage")
```

`:.1f` matlab point ke baad sirf ek number dikhao.

Apna module bhi bana sakte ho. Yeh file banao:

```python file=mera_tool.py
def double(n):
    return n * 2

if __name__ == "__main__":
    print("Yeh sirf seedha chalane par dikhega")
```

Ab usi folder ki doosri file mein use karo:

```python
from mera_tool import double

print(double(21))
```

Virtual environment terminal mein banta hai:

```text
python -m venv venv
source venv/bin/activate        (Mac / Linux)
venv\Scripts\activate           (Windows)
pip install requests
pip freeze > requirements.txt
```

### Line by line
- `import math` poora toolbox laata hai: `math.sqrt`.
- `from datetime import date` sirf ek tool laata hai.
- `if __name__ == "__main__":` matlab "yeh file seedhi chali hai, import nahi hui".
- `activate` ke baad `pip install` sirf isi project mein jaata hai.
- `requirements.txt` mein sab packages ki list hoti hai.

### Galti mat karna
Apni file ka naam `math.py`, `random.py` ya `json.py` mat rakho. Python tumhari file aur asli toolbox mein confuse ho sakta hai.

### Yaad rakho
`import` = toolbox kholo. `pip` = naya tool lao. `venv` = har project ka alag toolbox.

### Practice
Q18.1 `math` se 144 ka square root nikalo.
Q18.2 `random` module ke `randint(1, 6)` se 5 baar dice phenko.
Q18.3 `ganit.py` module banao jisme `jod` aur `guna` functions hon. Doosri file mein use karo.

## Revision Test 4
R4.1 `"w"` aur `"a"` mode mein kya fark hai?
R4.2 `bhaag(a, b)` banao jo 0 se bhaag dene par `None` return kare.
R4.3 Galti dhoondo: `import maths` ke baad `print(maths.sqrt(4))`
R4.4 `"10,20,abc,30"` ko `,` se todo. Sirf sahi numbers ka jod nikalo, galat ko chhod do.
R4.5 Numbers ki list JSON file mein save karo, load karo aur sabse bada number dikhao.

## Project 4: Expense Tracker

**Goal:** Kharche likhne wala program. Program band karke phir kholo, to purane kharche yaad rahein.

**Aisa dikhna chahiye:**

```text
1 = Jodo, 2 = Dekho, 3 = Band karo
Kya karna hai? 1
Kis cheez par? Samosa
Kitne rupaye? 20
Save ho gaya!
Kya karna hai? 2
Samosa          Rs 20.0
Total           Rs 20.0
Kya karna hai? 3
Bye!
```

**Steps:**

1. `load()` banao: file ho to JSON padho, na ho to khaali list do.
2. `save(kharche)` banao.
3. `while True` se menu chalao.
4. Rupaye galat likhe jaayein to `ValueError` pakdo.
5. `3` par `break` karo.

**Extra challenge:** Kharcha hatane ka option jodo.
