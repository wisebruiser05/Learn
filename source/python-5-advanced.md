# Part 7: Advanced Python

## 37. Iterators: ek-ek karke lao

### Kahani
Toffee ki machine mein button dabao, ek toffee aati hai. Phir dabao, agli. Khatam hone par laal batti. **Iterator** wahi machine hai.

### Matlab kya hai
- **Iterable** = jis par `for` chal sake: list, text, dictionary.
- **Iterator** = jo `next()` par agli cheez de.
- `iter(list)` = list se machine banao.
- Khatam hone par `StopIteration` aata hai. `for` loop use khud sambhal leta hai.

### Code
```python
machine = iter(["aam", "kela"])
print(next(machine))
print(next(machine))

class Ulti_Ginti:
    def __init__(self, n):
        self.n = n

    def __iter__(self):
        return self

    def __next__(self):
        if self.n == 0:
            raise StopIteration
        self.n -= 1
        return self.n + 1

for x in Ulti_Ginti(3):
    print(x)
```

### Line by line
- `for` loop andar se `iter()` aur phir baar-baar `next()` hi chalata hai.
- `__iter__` machine deta hai. `__next__` agli cheez deta hai.
- `raise StopIteration` laal batti hai: "bas, khatam".

### Galti mat karna
Iterator ek baar khatam to khatam. Dobara chahiye to naya banao.

```python
machine = iter([1, 2])
print(list(machine))
print(list(machine))
```

### Yaad rakho
`iter` = machine banao, `next` = agli cheez do.

### Practice
Q37.1 `"abc"` se iterator banao aur `next` se teeno akshar nikalo.
Q37.2 `Even(n)` iterator class banao jo 2, 4, 6... n tak de.
Q37.3 `next(machine, "Khatam")` mein doosri value kya karti hai? Karke dekho.

## 38. Generators: yield

### Kahani
Halwai se 1000 jalebi maango. Ek tareeka: sab bana kar dher laga do, poori table bhar gayi. Doosra: jab maango tab ek garam jalebi do. **Generator** doosra tareeka hai.

### Matlab kya hai
- **Generator** = iterator banane ka aasaan tareeka.
- `return` ki jagah `yield` likhte hain.
- `yield` cheez deta hai aur wahin **ruk** jaata hai. Agli baar wahin se aage chalta hai.
- Fayda: bahut saara data bhi kam memory mein.

### Code
```python
def jalebi(n):
    for i in range(1, n + 1):
        print("  (bana raha hoon)")
        yield f"Jalebi {i}"

for j in jalebi(2):
    print("Khaya:", j)

def ginti():
    n = 1
    while True:
        yield n
        n += 1

g = ginti()
print(next(g), next(g), next(g))

print(sum(n * n for n in range(1, 4)))
```

### Line by line
- Output dekho: ek bani, ek khayi, phir doosri bani. Sab ek saath nahi bani.
- `ginti` kabhi khatam nahi hota, phir bhi program nahi atka. Hum jitna maangte hain utna hi chalta hai.
- `(n * n for n in ...)` **generator expression** hai: comprehension jaisa, par list banaye bina.

### Galti mat karna
`jalebi(2)` likhne se kuch nahi chalta. Sirf machine banti hai. Chalane ke liye `for` ya `next` chahiye.

### Yaad rakho
`return` = do aur khatam. `yield` = do aur ruko.

### Practice
Q38.1 `countdown(n)` generator banao: n se 1 tak.
Q38.2 Generator banao jo list mein se sirf even numbers de.
Q38.3 Fibonacci (1, 1, 2, 3, 5, 8...) generator banao aur pehle 8 number dikhao.
Q38.4 File ki sirf woh lines dene wala generator banao jinme `ERROR` ho.

## 39. Context managers: with

### Kahani
Fridge kholo, cheez nikalo, **band karo**. Band karna sab bhool jaate hain! `with` aisa fridge hai jo khud band hota hai, chahe beech mein kuch gir jaye.

### Matlab kya hai
- **Context manager** = shuru aur end ka kaam khud sambhale.
- `__enter__` = shuru mein chalta hai.
- `__exit__` = end mein chalta hai, error aaye tab bhi.
- `@contextmanager` = generator se banane ka chhota tareeka.

### Code
```python
class Fridge:
    def __enter__(self):
        print("Fridge khula")
        return self

    def __exit__(self, error_type, error, tb):
        print("Fridge band")

    def nikalo(self, cheez):
        print(cheez, "nikala")

with Fridge() as f:
    f.nikalo("Doodh")

from contextlib import contextmanager

@contextmanager
def light():
    print("Light on")
    try:
        yield
    finally:
        print("Light off")

with light():
    print("Padh raha hoon")
```

### Line by line
- `as f` mein woh aata hai jo `__enter__` ne return kiya.
- `__exit__` ko error ki jaankari milti hai. Error nahi aayi to teeno `None`.
- `yield` se pehle = shuru ka kaam. `yield` ke baad = end ka kaam.
- `finally` se error aane par bhi light band hogi.

### Galti mat karna
`@contextmanager` mein `try / finally` mat bhoolo, nahi to error aane par end wala kaam nahi hoga.

### Yaad rakho
`with` = kholo, kaam karo, apne aap band.

### Practice
Q39.1 `Darwaza` class banao jo khulne aur band hone par message de.
Q39.2 `@contextmanager` se `timer()` banao jo andar ke kaam ka time bataye.
Q39.3 `with` ke andar error aane par bhi `__exit__` chalta hai, yeh dikhao.

## 40. Type hints

### Kahani
Dabbe par label laga do: "Cheeni". Ab koi galti se namak nahi daalega. **Type hint** variable aur function ka label hai.

### Matlab kya hai
- `naam: str` = yahan text aana chahiye.
- `-> int` = function number dega.
- `list[int]` = numbers ki list. `dict[str, int]` = text se number.
- `str | None` = text ya kuch nahi.
- Python inhe **zabardasti nahi** karta. Yeh insaan, editor aur FastAPI jaise tools ke liye hain.

### Code
```python
def jodo(a: int, b: int = 0) -> int:
    return a + b

def topper(marks: dict[str, int]) -> str | None:
    if not marks:
        return None
    return max(marks, key=marks.get)

print(jodo(2, 3))
print(topper({"Aman": 80, "Riya": 95}))
print(topper({}))
print(jodo("a", "b"))
```

### Line by line
- `b: int = 0` mein type bhi hai aur default bhi.
- `not marks` khaali dictionary par sach hota hai.
- Aakhri line galat type bhejti hai, phir bhi chal gayi! Hint sirf label hai.

### Galti mat karna
Yeh mat socho ki hint galat data ko rok dega. Rokne ke liye check likho, ya Pydantic use karo (FastAPI book mein). Program chalane se pehle galti dhoondne ke liye `mypy` naam ka tool hota hai.

### Yaad rakho
Type hint = label, taala nahi.

### Practice
Q40.1 `area(l, b)` function mein type hints lagao.
Q40.2 `average(marks)` mein hints lagao: numbers ki list leta hai, float deta hai.
Q40.3 `dhoondo(naam, phone_book)` banao jo number ya `None` de. Hints ke saath.

## 41. Regex: text mein pattern dhoondo

### Kahani
Police wale ko bola "laal topi, neeli shirt wala dhoondo". Naam nahi pata, par **hulia** pata hai. **Regex** text ka hulia batata hai.

### Matlab kya hai
**Regex** = text ka pattern. `import re` se aata hai.

| Nishaan | Matlab |
|---|---|
| `\d` | ek digit (0-9) |
| `\w` | akshar, digit ya `_` |
| `\s` | space |
| `.` | koi bhi ek akshar |
| `+` | ek ya zyada |
| `*` | zero ya zyada |
| `{10}` | poore 10 baar |
| `[aeiou]` | in mein se koi ek |

### Code
```python
import re

text = "Aman ka phone 9876543210 aur Riya ka 9123456780 hai"
print(re.findall(r"\d{10}", text))
print(re.sub(r"\d{10}", "XXXXX", text))

print(bool(re.fullmatch(r"\d{6}", "302001")))
print(bool(re.fullmatch(r"\d{6}", "3020")))

m = re.search(r"(\d+)-(\d+)-(\d+)", "Janm: 15-08-2015")
print(m.group(3))
```

### Line by line
- `r"..."` raw text hai, taaki `\d` waisa hi rahe.
- `findall` sab dhoondta hai. `sub` badal deta hai.
- `fullmatch` poora text check karta hai.
- `( )` se hisse bante hain. `group(3)` teesra hissa hai.

### Galti mat karna
`search` ko kuch na mile to `None` deta hai. Seedha `.group()` lagaoge to error aayegi. Pehle `if m:` check karo.

### Yaad rakho
Regex = text ka hulia. `findall`, `search`, `fullmatch`, `sub`.

### Practice
Q41.1 `"3 aam, 12 kele, 5 seb"` se saare numbers nikalo.
Q41.2 Check karo phone number 10 digit ka hai aur 6-9 se shuru hota hai.
Q41.3 `"a@b.com, hello, om@school.in"` se emails nikalo (simple pattern chalega).
Q41.4 `"bahut    zyada   space"` mein har jagah sirf ek space rakho.

## 42. Threads aur Processes

### Kahani
- **Thread:** ek cook. Chawal chadha kar khaali nahi baithta, tab tak sabzi kaat leta hai.
- **Process:** do alag cooks, do alag kitchen. Dono sach mein ek saath kaam karte hain.

### Matlab kya hai
| Kaam | Kya use karein |
|---|---|
| **Intezaar** wala (internet, file) | Threads |
| **Dimaag** wala (bhaari ganit) | Processes |

Aam Python mein **GIL** naam ka niyam hai: ek waqt mein ek hi thread Python code chalata hai. Isliye bhaari ganit threads se tez nahi hota. Intezaar ke waqt doosra thread chal sakta hai.

### Code
```python
import time
from concurrent.futures import ThreadPoolExecutor

def download(naam):
    time.sleep(0.5)          # internet ka intezaar
    return f"{naam} aa gaya"

files = ["gaana", "photo", "video"]

shuru = time.time()
for f in files:
    download(f)
print(f"Ek-ek karke: {time.time() - shuru:.1f} second")

shuru = time.time()
with ThreadPoolExecutor() as pool:
    for jawab in pool.map(download, files):
        print(jawab)
print(f"Threads se: {time.time() - shuru:.1f} second")
```

Bhaari ganit ke liye processes:

```python
from concurrent.futures import ProcessPoolExecutor

def bhaari(n):
    return sum(i * i for i in range(n))

if __name__ == "__main__":
    with ProcessPoolExecutor(2) as pool:
        print(list(pool.map(bhaari, [1000, 2000])))
```

### Line by line
- Ek-ek karke 0.5 x 3 = 1.5 second lage.
- Threads mein teeno ka intezaar ek saath hua, to sirf 0.5 second.
- `pool.map(kaam, list)` har cheez par kaam chalata hai aur jawab usi order mein deta hai.

### Galti mat karna
Processes ke saath `if __name__ == "__main__":` zaroor likho. Aur do threads ek hi variable ek saath badlein to gadbad ho sakti hai. Tab `threading.Lock()` lagao: "ek baar mein ek".

### Yaad rakho
Intezaar = threads. Bhaari ganit = processes.

### Practice
Q42.1 5 kaam jo 0.2 second rukte hain, threads se chalao aur time dikhao.
Q42.2 Batao thread ya process: 100 website kholna, 1 crore numbers ka ganit, 50 files download karna.
Q42.3 `Lock` use karke 2 threads se ek counter ko 1000-1000 baar badhao.

## 43. async / await

### Kahani
Restaurant mein ek hi waiter hai. Table 1 ka order kitchen mein diya. Khaana banne tak khada nahi rehta, table 2 ka order le leta hai. Ek hi insaan, par kisi ka intezaar bekaar nahi. Yeh **async** hai.

### Matlab kya hai
- `async def` = aisa function jo beech mein ruk kar doosron ko mauka de sake. Isse **coroutine** kehte hain.
- `await` = "yahan intezaar hai, tab tak doosra kaam karo".
- `asyncio.run()` = sab shuru karo.
- `asyncio.gather()` = kai kaam ek saath chalao.

### Code
```python
import asyncio
import time

async def order(khaana, second):
    print(khaana, "ka order diya")
    await asyncio.sleep(second)
    print(khaana, "taiyaar")
    return khaana

async def main():
    shuru = time.time()
    sab = await asyncio.gather(order("Dosa", 0.4), order("Chai", 0.2))
    print(sab)
    print(f"{time.time() - shuru:.1f} second")

asyncio.run(main())
```

### Line by line
- Dono order pehle hi chale gaye. Chai jaldi bani, to pehle aayi.
- Total 0.4 second laga, 0.6 nahi.
- `gather` jawab usi order mein deta hai jisme humne diya tha.

### Galti mat karna
`async` ke andar `time.sleep()` mat likho. Usse waiter hi so jaata hai aur sab ruk jaata hai. `await asyncio.sleep()` likho. `await` likhna bhi mat bhoolo, nahi to kaam chalega hi nahi.

### Yaad rakho
`async` = ruk sakne wala function. `await` = intezaar ke waqt doosron ko mauka.

### Practice
Q43.1 `async def hello()` banao jo 0.1 second ruk kar `Hello` bole. Chalao.
Q43.2 3 kaam `gather` se chalao aur total time dikhao.
Q43.3 Wahi 3 kaam ek-ek karke `await` karo. Time mein kya fark aaya?
Q43.4 `order()` ko bina `await` ke likhne par kya milta hai?

## 44. Testing: pytest

### Kahani
Exam dene se pehle teacher copy check karti hain. Code ka bhi exam hota hai. **Test** wahi check hai. Computer khud check karta hai, har baar.

### Matlab kya hai
- **Test** = code jo doosre code ko check kare.
- `assert` = "yeh sach hona chahiye, nahi to roko".
- **pytest** = sab tests dhoondkar chalane wala tool. Install: `pip install pytest`
- File ka naam `test_` se shuru, function ka naam bhi `test_` se.

### Code
```python pytest
import pytest

def bhaag(a, b):
    if b == 0:
        raise ValueError("0 se bhaag nahi")
    return a / b

def test_normal():
    assert bhaag(10, 2) == 5

def test_zero():
    with pytest.raises(ValueError):
        bhaag(10, 0)

@pytest.mark.parametrize("a, b, jawab", [
    (4, 2, 2),
    (9, 3, 3),
    (-6, 2, -3),
])
def test_kai(a, b, jawab):
    assert bhaag(a, b) == jawab

@pytest.fixture
def marks():
    return [40, 60]

def test_average(marks):
    assert sum(marks) / len(marks) == 50
```

Terminal mein chalao:

```text
pytest
```

### Line by line
- `assert ... == 5` sahi nikla to test pass.
- `pytest.raises` check karta hai ki error **aani hi chahiye**.
- `parametrize` ek test ko 3 alag data par chalata hai.
- `fixture` tests ke liye taiyaar data deta hai. Naam likhte hi mil jaata hai.
- `parametrize` aur `fixture` bhi decorators hain!

### Galti mat karna
Sirf aasaan cheez test mat karo. Khaali list, 0, minus number bhi test karo. Galtiyan wahin chhupti hain.

### Yaad rakho
Naya function likha? Ek test bhi likho.

### Practice
Q44.1 `is_even(n)` ke liye 2 tests likho.
Q44.2 `parametrize` se `square` ko 4 numbers par test karo.
Q44.3 Test karo ki `int("abc")` se `ValueError` aati hai.

## Revision Test 7
R7.1 `yield` aur `return` mein kya fark hai?
R7.2 Generator banao jo list ko 2-2 ke tukdon mein de: `[1,2,3,4,5]` se `[1,2]`, `[3,4]`, `[5]`.
R7.3 `@contextmanager` se `tag("b")` banao jo `<b>` aur `</b>` print kare.
R7.4 Batao kya use karoge: 10,000 photo ko chhota karna, 200 API se data laana.
R7.5 Regex se `"Rs 50, Rs 120, 30"` mein se sirf `Rs` wale numbers nikalo.

## Project 7: Log File Analyser

**Goal:** Website ki log file padho aur batao kitni errors aayi, sabse zyada kaunsa page khula. File kitni bhi badi ho, memory kam lage. Aur sab ke tests bhi hon.

**Log aisi hai:**

```text
2026-01-05 10:00 INFO /home
2026-01-05 10:01 ERROR /login
2026-01-05 10:02 INFO /home
kharab line
2026-01-05 10:03 ERROR /pay
```

**Aisa dikhna chahiye:**

```text
Kul sahi lines: 4
INFO: 2
ERROR: 2
Sabse zyada khula: /home (2 baar)
```

**Steps:**

1. Regex likho jo date, time, level aur page nikaale.
2. `padho(file)` generator banao jo ek-ek line de.
3. `samjho(lines)` generator banao jo sahi lines ko dictionary bana kar de, kharab ko chhod de.
4. `ginti(entries)` levels aur pages gine.
5. Type hints lagao.
6. pytest se kam se kam 3 tests likho.

**Extra challenge:** Kis ghante mein sabse zyada errors aayi, yeh bhi batao.

## Project 8: Library Management

**Goal:** Poori book ki parakh. OOP + decorators + files, sab ek saath.

**Kya-kya ho:**

- Books jodna, member jodna.
- Book issue karna aur wapas lena.
- Normal member 1 book, premium member 3 books le sake.
- Galat kaam par apni error aaye.
- Har issue/return ka record rahe.
- Sab kuch JSON file mein save ho aur wapas load ho.

**Aisa dikhna chahiye:**

```text
[record] issue ('Aman', 'Panchatantra')
[record] issue ('Aman', 'Tenali Raman')
Mana: Aman ki limit 1 hai
[record] issue ('Riya', 'Panchatantra')
Mana: Panchatantra abhi kisi ke paas hai
[record] wapas ('Panchatantra',)
[record] issue ('Riya', 'Panchatantra')
Panchatantra -> Riya
Tenali Raman -> library mein
File se load: Panchatantra -> Riya
```

**Steps:**

1. `LibraryError(Exception)` apni error class banao.
2. `Book` dataclass: naam, lekhak, aur kiske paas hai (shuru mein kisi ke paas nahi).
3. `Member` class (limit 1) aur uski child `PremiumMember` (limit 3).
4. `record` decorator banao jo method ka naam aur arguments dikhaye.
5. `Library` class: `issue`, `wapas`, `save`, aur classmethod `load`.
6. Pehle ek kaam banao, chalao, phir agla. Sab ek saath mat likho.

**Extra challenge:** Late fee, book search, aur pytest ke 5 tests jodo.
