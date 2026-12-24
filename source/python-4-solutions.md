### Q30.1
```python
def bye():
    print("Bye!")

x = bye
x()
```
### Q30.2
```python
def teen_baar(kaam):
    for i in range(3):
        kaam()

def hello():
    print("Hello!")

teen_baar(hello)
```
### Q30.3
```python
def lagao(kaam, number):
    return kaam(number)

def double(n):
    return n * 2

def square(n):
    return n * n

print(lagao(double, 5), lagao(square, 5))
```
### Q30.4
```python
calc = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b,
}
print(calc["+"](6, 2), calc["-"](6, 2), calc["*"](6, 2))
```
### Q30.5
`print(hello)` parchi dikhata hai, kuch aisa: `<function hello at 0x10...>`. `hello()` function chalata hai.
### Q30.6
```python
def subah():
    print("Good morning")

def raat():
    print("Good night")

for f in [subah, raat]:
    f()
```
### Q31.1
```python
def guna_machine(n):
    def guna(x):
        return x * n
    return guna

double = guna_machine(2)
print(double(7))
```
### Q31.2
```python
def swagat(shehar):
    def bolo(naam):
        print(f"{naam}, {shehar} mein swagat hai")
    return bolo

jaipur = swagat("Jaipur")
jaipur("Riya")
```
### Q31.3
```python
def countdown(n):
    def agla():
        nonlocal n
        n -= 1
        return n
    return agla

c = countdown(5)
print(c(), c(), c())
```
### Q31.4
```python
def counter():
    ginti = 0
    def badhao():
        nonlocal ginti
        ginti += 1
        return ginti
    return badhao

a = counter()
b = counter()
a()
a()
print(a(), b())
```
### Q31.5
```python
def gullak():
    total = 0
    def daalo(paise):
        nonlocal total
        total += paise
        return total
    return daalo

g = gullak()
g(10)
print(g(25))
```
### Q31.6
`return bolo` function khud deta hai, use baad mein chala sakte hain. `return bolo()` use abhi chala kar uska jawab deta hai.
### Q32.1
```python
def line_lagao(func):
    def wrapper():
        print("==========")
        func()
        print("==========")
    return wrapper

@line_lagao
def hello():
    print("Hello")

hello()
```
### Q32.2
```python
def namaste(func):
    def wrapper():
        print("Namaste!")
        func()
    return wrapper

@namaste
def kaam():
    print("Main kaam hoon")

kaam()
```
### Q32.3
```python
def do_baar(func):
    def wrapper():
        func()
        func()
    return wrapper

@do_baar
def taali():
    print("Taali!")

taali()
```
### Q32.4
```python
def do_baar(func):
    def wrapper():
        func()
        func()
    return wrapper

def taali():
    print("Taali!")

taali = do_baar(taali)
taali()
```
### Q32.5
```python
def deco(func):
    def wrapper():
        print("A")
        func()
        print("C")
    return wrapper

@deco
def f():
    print("B")

f()
```
### Q32.6
```python
def band(func):
    def wrapper():
        print("Yeh band hai")
    return wrapper

@band
def jhoola():
    print("Jhoola chala")

jhoola()
```
Wrapper ne `func()` bulaya hi nahi. Decorator function ko rok bhi sakta hai!
### Q32.7
```python norun
def decorator(func):
    def wrapper():
        func()
    return wrapper
```
### Q33.1
```python
from functools import wraps

def upar_karo(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs).upper()
    return wrapper

@upar_karo
def hello(naam):
    return f"hello {naam}"

print(hello("aman"))
```
### Q33.2
```python
from functools import wraps

def double_jawab(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs) * 2
    return wrapper

@double_jawab
def jodo(a, b):
    return a + b

print(jodo(2, 3))
```
### Q33.3
```python
import time
from functools import wraps

def timer(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        shuru = time.time()
        jawab = func(*args, **kwargs)
        laga = time.time() - shuru
        print(f"{func.__name__}: {laga:.1f} second")
        return jawab
    return wrapper

@timer
def dheere():
    time.sleep(0.3)

dheere()
```
`time.sleep(0.3)` 0.3 second rukta hai. `:.1f` point ke baad ek number dikhata hai.
### Q33.4
```python
from functools import wraps

def sirf_positive(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        for a in args:
            if a < 0:
                raise ValueError("Minus number nahi chalega")
        return func(*args, **kwargs)
    return wrapper

@sirf_positive
def area(l, b):
    return l * b

print(area(2, 3))
try:
    area(2, -3)
except ValueError as e:
    print(e)
```
### Q33.5
```python
from functools import wraps

def ginti(func):
    kitni = 0
    @wraps(func)
    def wrapper(*args, **kwargs):
        nonlocal kitni
        kitni += 1
        print(f"{func.__name__} {kitni} baar chala")
        return func(*args, **kwargs)
    return wrapper

@ginti
def hello():
    return "Hello"

hello()
hello()
```
### Q33.6
```python
from functools import wraps

def safe(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            print("Gadbad:", e)
            return None
    return wrapper

@safe
def bhaag(a, b):
    return a / b

print(bhaag(10, 2))
print(bhaag(10, 0))
```
`Exception` lagbhag har error pakadta hai. Yahan theek hai kyunki hum use dikha rahe hain, chhupa nahi rahe.
### Q33.7
```python
from functools import wraps

def yaad_rakho(func):
    purane = {}
    @wraps(func)
    def wrapper(*args):
        if args not in purane:
            print("Nikaal raha hoon...")
            purane[args] = func(*args)
        return purane[args]
    return wrapper

@yaad_rakho
def square(n):
    return n * n

print(square(9))
print(square(9))
```
Python mein yeh pehle se hai: `functools.lru_cache`.
### Q34.1
```python
from functools import wraps

def shabd(text):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            print(text)
            return func(*args, **kwargs)
        return wrapper
    return decorator

@shabd("Shuru!")
def khel():
    print("Khel raha hoon")

khel()
```
### Q34.2
```python
from functools import wraps

def tag(naam):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            return f"<{naam}>{func(*args, **kwargs)}</{naam}>"
        return wrapper
    return decorator

@tag("b")
def hello():
    return "Hello"

print(hello())
```
### Q34.3
```python
from functools import wraps

def max_calls(n):
    def decorator(func):
        kitni = 0
        @wraps(func)
        def wrapper(*args, **kwargs):
            nonlocal kitni
            if kitni >= n:
                print("Bas! Limit khatam")
                return None
            kitni += 1
            return func(*args, **kwargs)
        return wrapper
    return decorator

@max_calls(2)
def toffee():
    print("Toffee mili")

toffee()
toffee()
toffee()
```
### Q34.4
```python
from functools import wraps

def retry(n):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for koshish in range(1, n + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    print(f"Koshish {koshish} fail: {e}")
                    if koshish == n:
                        raise
        return wrapper
    return decorator

mauke = [False, False, True]

@retry(3)
def net_se_lao():
    if not mauke.pop(0):
        raise ConnectionError("net nahi hai")
    return "Mil gaya!"

print(net_se_lao())
```
Khaali `raise` wahi error dobara uthata hai. Aakhri koshish bhi fail ho to error chhupni nahi chahiye.
### Q34.5
```python
from functools import wraps

def role_chahiye(role):
    def decorator(func):
        @wraps(func)
        def wrapper(user, *args, **kwargs):
            if user["role"] != role:
                print("Mana hai")
                return None
            return func(user, *args, **kwargs)
        return wrapper
    return decorator

@role_chahiye("admin")
def delete(user, cheez):
    print(user["naam"], "ne hataya:", cheez)

delete({"naam": "Om", "role": "student"}, "file")
delete({"naam": "Riya", "role": "admin"}, "file")
```
### Q34.6
```python
def repeat(n):
    def decorator(func):
        def wrapper():
            for i in range(n):
                func()
        return wrapper
    return decorator

def taali():
    print("Taali")

taali = repeat(3)(taali)
taali()
```
### Q34.7
`repeat()` chalne par hi asli decorator milta hai. Bracket nahi lagaya to `taali` khud setting ban jayega.
```python
def repeat(kitni_baar=2):
    def decorator(func):
        def wrapper():
            for i in range(kitni_baar):
                func()
        return wrapper
    return decorator

@repeat()
def taali():
    print("Taali")

taali()
```
### Q35.1
```python
def bold(func):
    def wrapper():
        return "*" + func() + "*"
    return wrapper

def italic(func):
    def wrapper():
        return "_" + func() + "_"
    return wrapper

@bold
@italic
def hello():
    return "Hello"

print(hello())
```
### Q35.2
```python
def bold(func):
    def wrapper():
        return "*" + func() + "*"
    return wrapper

def italic(func):
    def wrapper():
        return "_" + func() + "_"
    return wrapper

@italic
@bold
def hello():
    return "Hello"

print(hello())
```
Jo function ke paas hai woh pehle lagta hai, isliye woh andar dikhta hai.
### Q35.3
```python norun
f = a(b(c(f)))
```
### Q35.4
```python
def double(func):
    def wrapper():
        return func() * 2
    return wrapper

def plus_one(func):
    def wrapper():
        return func() + 1
    return wrapper

@double
@plus_one
def x():
    return 5

@plus_one
@double
def y():
    return 5

print(x(), y())
```
`x`: (5 + 1) x 2 = 12. `y`: (5 x 2) + 1 = 11.
### Q35.5
```python
import time
from functools import wraps

def timer(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        shuru = time.time()
        jawab = func(*args, **kwargs)
        print(f"{func.__name__}: {time.time() - shuru:.1f} second")
        return jawab
    return wrapper

def khabar(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print("Chala:", func.__name__)
        return func(*args, **kwargs)
    return wrapper

@timer
@khabar
def kaam():
    time.sleep(0.2)

kaam()
```
`timer` ko bhi sahi naam `kaam` mila, kyunki `khabar` mein `@wraps` hai.
### Q35.6
`@login_check` upar. Nahi to bina login wale ko cache se purana jawab mil sakta hai.
### Q36.1
```python
class Namaste:
    def __init__(self, func):
        self.func = func

    def __call__(self, *args, **kwargs):
        print("Namaste!")
        return self.func(*args, **kwargs)

@Namaste
def kaam():
    print("Kaam ho gaya")

kaam()
```
### Q36.2
```python
class History:
    def __init__(self, func):
        self.func = func
        self.jawab = []

    def __call__(self, *args, **kwargs):
        j = self.func(*args, **kwargs)
        self.jawab.append(j)
        return j

@History
def jodo(a, b):
    return a + b

jodo(1, 2)
jodo(5, 5)
print(jodo.jawab)
```
### Q36.3
```python
class Cache:
    def __init__(self, func):
        self.func = func
        self.purane = {}

    def __call__(self, *args):
        if args not in self.purane:
            print("Nikaal raha hoon...")
            self.purane[args] = self.func(*args)
        return self.purane[args]

@Cache
def square(n):
    return n * n

print(square(4))
print(square(4))
```
### Q36.4
```python
class Limit:
    def __init__(self, n):
        self.n = n

    def __call__(self, func):
        kitni = 0
        def wrapper(*args, **kwargs):
            nonlocal kitni
            if kitni >= self.n:
                print("Limit khatam")
                return None
            kitni += 1
            return func(*args, **kwargs)
        return wrapper

@Limit(2)
def toffee():
    print("Toffee mili")

toffee()
toffee()
toffee()
```
### Q36.5
```python
from functools import wraps

def khabar(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print("args ki ginti:", len(args))
        return func(*args, **kwargs)
    return wrapper

class Dog:
    @khabar
    def bhauko(self, kitni):
        print("Bhau! " * kitni)

Dog().bhauko(2)
```
Humne 1 value di thi, par `args` mein 2 hain. Pehli `self` hai.
### Q36.6
```python
raste = {}

def register(rasta):
    def decorator(func):
        raste[rasta] = func
        return func
    return decorator

@register("/hello")
def hello():
    return "Hello!"

@register("/bye")
def bye():
    return "Bye!"

print(raste["/bye"]())
print(list(raste))
```
Yahan wrapper nahi hai. Decorator function ko waisa hi lauta deta hai, bas uska pata likh leta hai.
### R6.1
```python norun
from functools import wraps

def decorator(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        # pehle ka kaam
        jawab = func(*args, **kwargs)
        # baad ka kaam
        return jawab
    return wrapper
```
### R6.2
`wrapper()` turant chal jayega, jab function ban raha hai. Phir function ki jagah uska jawab (aksar `None`) reh jayega. Baad mein call karne par `'NoneType' object is not callable` aayega. Sahi: `return wrapper`.
### R6.3
```python
def shor(func):
    def wrapper():
        return func() + "!"
    return wrapper

@shor
def hi():
    return "Hi"

@shor
@shor
def hi2():
    return "Hi"

print(hi(), hi2())
```
### R6.4
```python
import time
from functools import wraps

def delay(second):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            time.sleep(second)
            return func(*args, **kwargs)
        return wrapper
    return decorator

@delay(0.2)
def hello():
    print("Der se aaya!")

hello()
```
### R6.5
```python
from functools import wraps

def type_check(kis_type):
    def decorator(func):
        @wraps(func)
        def wrapper(*args):
            for a in args:
                if not isinstance(a, kis_type):
                    raise TypeError(f"{a!r} galat type ka hai")
            return func(*args)
        return wrapper
    return decorator

@type_check(int)
def jodo(a, b):
    return a + b

print(jodo(2, 3))
try:
    jodo(2, "3")
except TypeError as e:
    print(e)
```
`{a!r}` value ko quotes ke saath dikhata hai.
### R6.6
- Login check karna
- Time naapna
- Record (log) rakhna
- Purane jawab yaad rakhna (cache)
- FastAPI mein raste banana
### P6
```python
import time
from functools import wraps

session = {"user": None, "role": None}
kaam_record = []
marks = {"Aman": 80}

def login(naam, role):
    session["user"] = naam
    session["role"] = role
    print(naam, "aa gaya")

def login_chahiye(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if session["user"] is None:
            print("Mana hai! Pehle login karo.")
            return None
        return func(*args, **kwargs)
    return wrapper

def role_chahiye(role):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if session["role"] != role:
                print(f"Mana hai! Sirf {role} ke liye.")
                return None
            return func(*args, **kwargs)
        return wrapper
    return decorator

def timer(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        shuru = time.time()
        jawab = func(*args, **kwargs)
        laga = time.time() - shuru
        print(f"[timer] {func.__name__}: {laga:.1f} second")
        return jawab
    return wrapper

def record(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        kaam_record.append(func.__name__)
        return func(*args, **kwargs)
    return wrapper

@login_chahiye
@record
@timer
def marks_dekho(naam):
    time.sleep(0.2)
    print(f"{naam} ke marks: {marks[naam]}")

@login_chahiye
@role_chahiye("teacher")
@record
def marks_badlo(naam, naye):
    marks[naam] = naye
    print(f"{naam} ke marks ab {naye}")

marks_dekho("Aman")
login("Aman", "student")
marks_dekho("Aman")
marks_badlo("Aman", 100)
login("Meena", "teacher")
marks_badlo("Aman", 95)
print("Record:", kaam_record)
```
**Extra challenge:** `session` mein `"mana": 0` rakho. Mana karte waqt 1 badhao. 3 ho jaye to `Block!` dikhao aur sab kaam rok do.
