### Q37.1
```python
m = iter("abc")
print(next(m), next(m), next(m))
```
### Q37.2
```python
class Even:
    def __init__(self, n):
        self.n = n
        self.abhi = 0

    def __iter__(self):
        return self

    def __next__(self):
        self.abhi += 2
        if self.abhi > self.n:
            raise StopIteration
        return self.abhi

print(list(Even(10)))
```
### Q37.3
Khatam hone par error ki jagah woh value milti hai.
```python
m = iter([1])
print(next(m, "Khatam"))
print(next(m, "Khatam"))
```
### Q38.1
```python
def countdown(n):
    while n > 0:
        yield n
        n -= 1

print(list(countdown(5)))
```
### Q38.2
```python
def even(numbers):
    for n in numbers:
        if n % 2 == 0:
            yield n

print(list(even([1, 2, 3, 4])))
```
### Q38.3
```python
def fibonacci():
    a, b = 1, 1
    while True:
        yield a
        a, b = b, a + b

f = fibonacci()
print([next(f) for i in range(8)])
```
### Q38.4
```python
def errors(file):
    with open(file) as f:
        for line in f:
            if "ERROR" in line:
                yield line.strip()

with open("log.txt", "w") as f:
    f.write("INFO ok\nERROR login fail\nINFO ok\n")

for e in errors("log.txt"):
    print(e)
```
### Q39.1
```python
class Darwaza:
    def __enter__(self):
        print("Darwaza khula")
        return self

    def __exit__(self, error_type, error, tb):
        print("Darwaza band")

with Darwaza():
    print("Andar aaye")
```
### Q39.2
```python
import time
from contextlib import contextmanager

@contextmanager
def timer():
    shuru = time.time()
    try:
        yield
    finally:
        print(f"{time.time() - shuru:.1f} second")

with timer():
    time.sleep(0.2)
```
### Q39.3
```python
class Darwaza:
    def __enter__(self):
        return self

    def __exit__(self, error_type, error, tb):
        print("Band kiya. Error:", error)

try:
    with Darwaza():
        raise ValueError("gir gaya")
except ValueError:
    print("Error bahar pakdi")
```
`__exit__` agar `True` return kare to error wahin dab jaati hai. Aam taur par aisa mat karo.
### Q40.1
```python
def area(l: float, b: float) -> float:
    return l * b

print(area(2.5, 4))
```
### Q40.2
```python
def average(marks: list[int]) -> float:
    return sum(marks) / len(marks)

print(average([40, 60]))
```
### Q40.3
```python
def dhoondo(naam: str, phone_book: dict[str, str]) -> str | None:
    return phone_book.get(naam)

book = {"Aman": "98765"}
print(dhoondo("Aman", book), dhoondo("Om", book))
```
### Q41.1
```python
import re
print(re.findall(r"\d+", "3 aam, 12 kele, 5 seb"))
```
### Q41.2
```python
import re

def sahi_phone(p):
    return bool(re.fullmatch(r"[6-9]\d{9}", p))

print(sahi_phone("9876543210"), sahi_phone("1234567890"))
```
### Q41.3
```python
import re
text = "a@b.com, hello, om@school.in"
print(re.findall(r"[\w.]+@[\w.]+\.\w+", text))
```
### Q41.4
```python
import re
print(re.sub(r"\s+", " ", "bahut    zyada   space"))
```
### Q42.1
```python
import time
from concurrent.futures import ThreadPoolExecutor

def kaam(n):
    time.sleep(0.2)
    return n * n

shuru = time.time()
with ThreadPoolExecutor(5) as pool:
    print(list(pool.map(kaam, range(5))))
print(f"{time.time() - shuru:.1f} second")
```
### Q42.2
- 100 website: **thread** (intezaar)
- 1 crore ka ganit: **process** (dimaag)
- 50 files download: **thread** (intezaar)
### Q42.3
```python
import threading

ginti = 0
lock = threading.Lock()

def badhao():
    global ginti
    for i in range(1000):
        with lock:
            ginti += 1

threads = [threading.Thread(target=badhao) for i in range(2)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(ginti)
```
`start()` shuru karta hai, `join()` khatam hone ka wait karta hai. `global ginti` matlab bahar wali `ginti` badlo.
### Q43.1
```python
import asyncio

async def hello():
    await asyncio.sleep(0.1)
    print("Hello")

asyncio.run(hello())
```
### Q43.2
```python
import asyncio, time

async def kaam(n):
    await asyncio.sleep(0.2)
    return n

async def main():
    shuru = time.time()
    print(await asyncio.gather(kaam(1), kaam(2), kaam(3)))
    print(f"{time.time() - shuru:.1f} second")

asyncio.run(main())
```
### Q43.3
```python
import asyncio, time

async def kaam(n):
    await asyncio.sleep(0.2)
    return n

async def main():
    shuru = time.time()
    for n in [1, 2, 3]:
        await kaam(n)
    print(f"{time.time() - shuru:.1f} second")

asyncio.run(main())
```
Ab 0.6 second, kyunki agla kaam pichhle ke khatam hone par shuru hua.
### Q43.4
Kaam nahi chalta. Sirf ek coroutine object milta hai, aur Python warning deta hai: `coroutine 'order' was never awaited`.
### Q44.1
```python pytest
def is_even(n):
    return n % 2 == 0

def test_even():
    assert is_even(4) is True

def test_odd():
    assert is_even(7) is False
```
### Q44.2
```python pytest
import pytest

def square(n):
    return n * n

@pytest.mark.parametrize("n, jawab", [(2, 4), (0, 0), (-3, 9), (10, 100)])
def test_square(n, jawab):
    assert square(n) == jawab
```
### Q44.3
```python pytest
import pytest

def test_int():
    with pytest.raises(ValueError):
        int("abc")
```
### R7.1
`return` jawab deta hai aur function khatam. `yield` cheez deta hai, rukta hai, aur `next` par wahin se aage chalta hai.
### R7.2
```python
def tukde(cheezein, n):
    for i in range(0, len(cheezein), n):
        yield cheezein[i:i + n]

print(list(tukde([1, 2, 3, 4, 5], 2)))
```
`range(0, 5, 2)` 2-2 ke kadam se chalta hai.
### R7.3
```python
from contextlib import contextmanager

@contextmanager
def tag(naam):
    print(f"<{naam}>")
    try:
        yield
    finally:
        print(f"</{naam}>")

with tag("b"):
    print("Hello")
```
### R7.4
- Photo chhota karna: **processes** (dimaag wala kaam)
- 200 API: **threads** ya **async** (intezaar wala kaam)
### R7.5
```python
import re
print(re.findall(r"Rs (\d+)", "Rs 50, Rs 120, 30"))
```
`( )` lagane par `findall` sirf wahi hissa deta hai.
### P7
Yeh file `analyser.py` hai:
```python file=analyser.py
import re
from collections import Counter
from collections.abc import Iterable, Iterator

PATTERN = re.compile(r"(\S+) (\d\d):\d\d (INFO|ERROR) (\S+)")

def padho(file: str) -> Iterator[str]:
    with open(file) as f:
        for line in f:
            yield line.strip()

def samjho(lines: Iterable[str]) -> Iterator[dict[str, str]]:
    for line in lines:
        m = PATTERN.fullmatch(line)
        if m:
            yield {"date": m[1], "ghanta": m[2],
                   "level": m[3], "page": m[4]}

def ginti(entries: Iterable[dict]) -> tuple[Counter, Counter]:
    levels: Counter = Counter()
    pages: Counter = Counter()
    for e in entries:
        levels[e["level"]] += 1
        pages[e["page"]] += 1
    return levels, pages
```
Ab ise chalao:
```python
from analyser import padho, samjho, ginti

with open("web.log", "w") as f:
    f.write("""2026-01-05 10:00 INFO /home
2026-01-05 10:01 ERROR /login
2026-01-05 10:02 INFO /home
kharab line
2026-01-05 10:03 ERROR /pay
""")

levels, pages = ginti(samjho(padho("web.log")))
print("Kul sahi lines:", sum(levels.values()))
for level, n in levels.items():
    print(f"{level}: {n}")
page, n = pages.most_common(1)[0]
print(f"Sabse zyada khula: {page} ({n} baar)")
```
Tests:
```python pytest
from analyser import samjho, ginti

ACHHI = "2026-01-05 10:01 ERROR /login"

def test_achhi_line():
    e = list(samjho([ACHHI]))[0]
    assert e["level"] == "ERROR"
    assert e["page"] == "/login"

def test_kharab_line_chhodo():
    assert list(samjho(["kharab line", ""])) == []

def test_ginti():
    levels, pages = ginti(samjho([ACHHI, ACHHI]))
    assert levels["ERROR"] == 2
    assert pages["/login"] == 2
```
**Extra challenge:** `ghanta` ko bhi `Counter` mein gino, sirf `ERROR` wali entries ke liye.
### P8
```python
import json
from dataclasses import asdict, dataclass
from functools import wraps

class LibraryError(Exception):
    pass

def record(func):
    @wraps(func)
    def wrapper(self, *args):
        print(f"[record] {func.__name__} {args}")
        return func(self, *args)
    return wrapper

@dataclass
class Book:
    naam: str
    lekhak: str
    kiske_paas: str | None = None

    def __str__(self):
        return f"{self.naam} -> {self.kiske_paas or 'library mein'}"

class Member:
    prakar = "normal"
    limit = 1

    def __init__(self, naam):
        self.naam = naam

class PremiumMember(Member):
    prakar = "premium"
    limit = 3

PRAKAR = {"normal": Member, "premium": PremiumMember}

class Library:
    def __init__(self):
        self.books = {}
        self.members = {}

    def book_jodo(self, book):
        self.books[book.naam] = book

    def member_jodo(self, member):
        self.members[member.naam] = member

    def _dhoondo(self, kahan, naam):
        if naam not in kahan:
            raise LibraryError(f"{naam} nahi mila")
        return kahan[naam]

    @record
    def issue(self, member_naam, book_naam):
        member = self._dhoondo(self.members, member_naam)
        book = self._dhoondo(self.books, book_naam)
        if book.kiske_paas:
            raise LibraryError(f"{book_naam} abhi kisi ke paas hai")
        kitni = len([b for b in self.books.values()
                     if b.kiske_paas == member_naam])
        if kitni >= member.limit:
            raise LibraryError(
                f"{member_naam} ki limit {member.limit} hai")
        book.kiske_paas = member_naam

    @record
    def wapas(self, book_naam):
        book = self._dhoondo(self.books, book_naam)
        if not book.kiske_paas:
            raise LibraryError(f"{book_naam} pehle se library mein hai")
        book.kiske_paas = None

    def save(self, file):
        data = {
            "books": [asdict(b) for b in self.books.values()],
            "members": [{"naam": m.naam, "prakar": m.prakar}
                        for m in self.members.values()],
        }
        with open(file, "w") as f:
            json.dump(data, f, indent=2)

    @classmethod
    def load(cls, file):
        with open(file) as f:
            data = json.load(f)
        lib = cls()
        for b in data["books"]:
            lib.book_jodo(Book(**b))
        for m in data["members"]:
            lib.member_jodo(PRAKAR[m["prakar"]](m["naam"]))
        return lib

def koshish(kaam, *args):
    try:
        kaam(*args)
    except LibraryError as e:
        print("Mana:", e)

lib = Library()
lib.book_jodo(Book("Panchatantra", "Vishnu Sharma"))
lib.book_jodo(Book("Tenali Raman", "Lok katha"))
lib.member_jodo(Member("Aman"))
lib.member_jodo(PremiumMember("Riya"))

koshish(lib.issue, "Aman", "Panchatantra")
koshish(lib.issue, "Aman", "Tenali Raman")
koshish(lib.issue, "Riya", "Panchatantra")
koshish(lib.wapas, "Panchatantra")
koshish(lib.issue, "Riya", "Panchatantra")

for book in lib.books.values():
    print(book)

lib.save("library.json")
wapas_mili = Library.load("library.json")
print("File se load:", wapas_mili.books["Panchatantra"])
```
**Kya kahan laga:** dataclass (`Book`), inheritance (`PremiumMember`), polymorphism (`limit`), encapsulation (`_dhoondo`), classmethod (`load`), decorator (`record`), files (`save`).
