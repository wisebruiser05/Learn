# Part 6: Decorators

## 30. Function bhi ek cheez hai

### Kahani
Recipe ki parchi socho. Tum parchi kisi ko **de** sakte ho, jeb mein **rakh** sakte ho, ya usse khaana **bana** sakte ho. Parchi dena aur khaana banana alag baatein hain. Function bhi aisi parchi hai.

### Matlab kya hai
- Function ko variable mein rakh sakte hain.
- Function ko doosre function mein bhej sakte hain.
- `hello` = parchi (function khud). `hello()` = khaana banao (function chalao).

Decorators poori tarah isi ek baat par bane hain. Isliye ise dhyan se samjho.

### Code
```python
def hello():
    print("Hello!")

parchi = hello        # bracket nahi: sirf parchi di
parchi()              # ab chalaya

def do_baar(kaam):
    kaam()
    kaam()

do_baar(hello)

def upar(text):
    return text.upper()

def neeche(text):
    return text.lower()

machines = {"bada": upar, "chhota": neeche}
print(machines["bada"]("Aman"))
```

### Line by line
- `parchi = hello` ke baad dono naam ek hi function ke hain.
- `do_baar(hello)` ne function ko value ki tarah bheja. Andar uska naam `kaam` hai.
- `kaam()` ne use chalaya, do baar.
- Dictionary mein bhi functions rakh sakte hain.

### Galti mat karna
`do_baar(hello())` mat likho. Yeh pehle `hello` chala dega, aur uska jawab (`None`) bhejega.

```python fail
def hello():
    print("Hello!")

def do_baar(kaam):
    kaam()
    kaam()

do_baar(hello())
```

### Yaad rakho
Bina `()` = parchi do. `()` ke saath = abhi chalao.

### Practice
Q30.1 `bye` function banao, use `x` variable mein rakho aur `x` se chalao.
Q30.2 `teen_baar(kaam)` banao jo diye gaye function ko 3 baar chalaye.
Q30.3 `lagao(kaam, number)` banao jo `kaam(number)` ka jawab return kare. `double` aur `square` ke saath chalao.
Q30.4 Calculator banao: dictionary mein `"+"`, `"-"`, `"*"` ke saath functions rakho.
Q30.5 `print(hello)` aur `hello()` mein kya fark hai?
Q30.6 Functions ki list banao aur loop se sab chalao.

## 31. Function ke andar function (Closure)

### Kahani
Trip par jaate waqt mummy ne bag mein tiffin rakh diya. Ghar peeche chhoot gaya, par tiffin tumhare saath hai. Andar wala function bhi bahar wale ki cheezein apne bag mein le jaata hai. Isse **closure** kehte hain.

### Matlab kya hai
- Function ke andar function bana sakte hain.
- Bahar wala function, andar wale ko **return** kar sakta hai.
- **Closure** = andar wala function bahar wale ke variables yaad rakhta hai, bahar wala khatam hone ke baad bhi.

### Code
```python
def namaste_machine(shabd):
    def bolo(naam):
        print(shabd, naam)
    return bolo

hindi = namaste_machine("Namaste")
english = namaste_machine("Hello")

hindi("Aman")
english("Riya")

def counter():
    ginti = 0
    def badhao():
        nonlocal ginti
        ginti += 1
        return ginti
    return badhao

c = counter()
c()
c()
print(c())
```

### Line by line
- `return bolo` ne parchi di. `return bolo()` nahi likha!
- `hindi` ab `bolo` function hai, jise `shabd = "Namaste"` yaad hai.
- `english` ko `"Hello"` yaad hai. Dono ke bag alag hain.
- `nonlocal ginti` matlab "bahar wali ginti badlo, nayi mat banao".

### Galti mat karna
Bahar wala variable badalna ho aur `nonlocal` bhool gaye, to error aayegi.

```python fail
def counter():
    ginti = 0
    def badhao():
        ginti += 1
        return ginti
    return badhao

counter()()
```

### Yaad rakho
Andar wala function apna tiffin (bahar ke variables) saath le jaata hai.

### Practice
Q31.1 `guna_machine(n)` banao. `double = guna_machine(2)` ke baad `double(7)` se 14 aaye.
Q31.2 `swagat(shehar)` banao jo aisa function de jo `Riya, Jaipur mein swagat hai` dikhaye.
Q31.3 `countdown(n)` banao: har call par ek kam number mile.
Q31.4 Do alag counters banao aur dikhao ki dono ki ginti alag chalti hai.
Q31.5 `gullak()` banao jiska andar wala function paise jodta jaye aur total return kare.
Q31.6 Batao `return bolo` aur `return bolo()` mein kya fark hai.

## 32. Pehla Decorator aur @ ka nishaan

### Kahani
Tumne dost ke liye pen khareeda. Pen wahi hai, bas upar **gift wrap** laga diya. Ab pehle wrap khulega, phir pen milega. **Decorator** gift wrap hai. Function andar wahi rehta hai, aage-peeche kuch naya jud jaata hai.

### Matlab kya hai
- **Decorator** = function jo ek function leta hai, uske aage-peeche kuch jodta hai, aur naya function deta hai.
- Purane function ka code badalna nahi padta.
- `@wrap` likhna chhota tareeka hai `hello = wrap(hello)` ka.

### Code
Pehle **bina `@`** ke dekho:

```python
def gift_wrap(func):
    def wrapper():
        print("--- wrap khola ---")
        func()
        print("--- khatam ---")
    return wrapper

def pen():
    print("Neela pen mila!")

pen = gift_wrap(pen)
pen()
```

Ab wahi kaam **`@` ke saath**:

```python
def gift_wrap(func):
    def wrapper():
        print("--- wrap khola ---")
        func()
        print("--- khatam ---")
    return wrapper

@gift_wrap
def pen():
    print("Neela pen mila!")

@gift_wrap
def kitaab():
    print("Kahani ki kitaab mili!")

pen()
kitaab()
```

### Line by line
1. `gift_wrap(func)` ek function leta hai.
2. Andar `wrapper` banta hai. Yeh naya packet hai.
3. `func()` asli function chalata hai. Uske aage-peeche humari lines hain.
4. `return wrapper` packet wapas deta hai, **bina `()`** ke.
5. `@gift_wrap` ne `pen = gift_wrap(pen)` khud kar diya.
6. Ab `pen()` likhne par asal mein `wrapper()` chalta hai.

Teen purani baatein yahan mili: function bhejna (Ch 30), function return karna (Ch 31), closure se `func` yaad rakhna (Ch 31).

### Galti mat karna
`return wrapper` bhool gaye to function `None` ban jaata hai.

```python fail
def gift_wrap(func):
    def wrapper():
        func()
    # return wrapper bhool gaye

@gift_wrap
def pen():
    print("Pen")

pen()
```

### Yaad rakho
Decorator = function lo, wrap karo, naya function do. `@wrap` = `f = wrap(f)`.

### Practice
Q32.1 `line_lagao` decorator banao jo function ke pehle aur baad `==========` dikhaye.
Q32.2 `namaste` decorator banao jo function se pehle `Namaste!` bole.
Q32.3 `do_baar` decorator banao jo function ko 2 baar chalaye.
Q32.4 `@do_baar` ko hata kar bina `@` ke wahi kaam karo.
Q32.5 Output ka order batao: wrapper mein `A` print, phir `func()`, phir `C` print. Function `B` print karta hai.
Q32.6 `band` decorator banao jo function ko chalne hi na de aur `Yeh band hai` dikhaye.
Q32.7 Bina dekhe decorator ka dhaancha (4 lines) copy mein likho. Phir check karo.

## 33. Arguments, return aur functools.wraps

### Kahani
Courier wala packet pahunchata hai. Use yeh nahi pata ki andar kya hai, par woh **sab kuch** pahunchata hai, aur jo raseed mile woh **wapas** laata hai. Achha wrapper bhi aisa hi hai: sab arguments andar pahunchao, jawab wapas lao.

### Matlab kya hai
- `*args, **kwargs` = jo bhi aaye, sab lo aur aage bhej do (Chapter 14).
- `return` = asli function ka jawab wapas do.
- `@wraps(func)` = asli function ka naam aur jaankari bachao.

### Code
**Yeh dhaancha yaad kar lo. Lagbhag har decorator aisa hi hota hai:**

```python
from functools import wraps

def khabar(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print("Chal raha hai:", func.__name__, args, kwargs)
        jawab = func(*args, **kwargs)
        print("Jawab:", jawab)
        return jawab
    return wrapper

@khabar
def jodo(a, b):
    return a + b

@khabar
def namaste(naam, shabd="Hello"):
    return f"{shabd} {naam}"

x = jodo(2, 3)
print(x * 10)
namaste("Riya", shabd="Namaste")
print(jodo.__name__)
```

### Line by line
- `wrapper(*args, **kwargs)` har tarah ke arguments le leta hai.
- `func(*args, **kwargs)` wahi arguments asli function ko deta hai.
- `return jawab` se `x` mein 5 aaya. Isliye `x * 10` chala.
- `func.__name__` function ka naam deta hai.
- `@wraps(func)` na hota to `jodo.__name__` mein `wrapper` aata. Tab error dhoondna mushkil ho jaata.

### Galti mat karna
Wrapper mein `return` bhool gaye to jawab gayab!

```python
def khabar(func):
    def wrapper(*args, **kwargs):
        func(*args, **kwargs)      # return nahi kiya
    return wrapper

@khabar
def jodo(a, b):
    return a + b

print(jodo(2, 3))
print(jodo.__name__)
```

Do gadbad hui: jawab `None`, aur naam `wrapper`.

### Yaad rakho
Sab andar bhejo (`*args, **kwargs`), jawab wapas lao (`return`), naam bachao (`@wraps`).

### Practice
Q33.1 `upar_karo` decorator banao jo function ke text jawab ko bade aksharon mein kar de.
Q33.2 `double_jawab` decorator banao jo number wale jawab ko double kare.
Q33.3 `timer` decorator banao jo bataye function ko kitna time laga.
Q33.4 `sirf_positive` decorator banao: koi bhi argument 0 se kam ho to `ValueError`.
Q33.5 `ginti` decorator banao jo bataye function kitni baar chala.
Q33.6 `safe` decorator banao jo error aane par program band na kare, error dikhaye aur `None` de.
Q33.7 `yaad_rakho` decorator banao jo purane jawab dictionary mein rakhe aur dobara wahi sawaal aaye to turant de. (Isse **caching** kehte hain.)

## 34. Decorator ko settings dena

### Kahani
Gift shop mein tum kehte ho "**Laal** paper mein wrap karo." Dukaan wala pehle tumhari pasand sunta hai, phir wrap karta hai. Matlab ek kadam aur badh gaya.

### Matlab kya hai
- `@repeat(3)` jaisa decorator setting leta hai.
- Iske liye **teen** functions chahiye:
    1. Bahar wala: setting leta hai.
    2. Beech wala: function leta hai (asli decorator).
    3. Andar wala: wrapper, jo kaam karta hai.

### Code
```python
from functools import wraps

def repeat(kitni_baar):                    # 1. setting
    def decorator(func):                   # 2. function
        @wraps(func)
        def wrapper(*args, **kwargs):      # 3. kaam
            for i in range(kitni_baar):
                jawab = func(*args, **kwargs)
            return jawab
        return wrapper
    return decorator

@repeat(3)
def taali(naam):
    print("Taali", naam)

taali("Riya")
```

### Line by line
- Python pehle `repeat(3)` chalata hai. Woh `decorator` deta hai.
- Phir `decorator(taali)` chalta hai. Woh `wrapper` deta hai.
- To `@repeat(3)` ka matlab hai `taali = repeat(3)(taali)`.
- `wrapper` ko `kitni_baar` closure se yaad hai.

### Galti mat karna
Setting wale decorator mein bracket mat bhoolo. `@repeat` likhne par `taali` khud `kitni_baar` ban jayega!

```python fail
def repeat(kitni_baar):
    def decorator(func):
        def wrapper():
            for i in range(kitni_baar):
                func()
        return wrapper
    return decorator

@repeat          # (3) bhool gaye
def taali():
    print("Taali")

taali()
```

### Yaad rakho
Setting chahiye to ek function aur upar: **setting, function, kaam**.

### Practice
Q34.1 `shabd(text)` decorator banao jo function se pehle diya gaya text dikhaye: `@shabd("Shuru!")`
Q34.2 `tag(naam)` banao: `@tag("b")` se jawab `<b>...</b>` ban jaye.
Q34.3 `max_calls(n)` banao: n baar ke baad function `Bas! Limit khatam` bole.
Q34.4 `retry(n)` banao: error aaye to n baar tak dobara koshish kare.
Q34.5 `role_chahiye("admin")` banao. Function ka pehla argument user dictionary ho. Role galat ho to `Mana hai`.
Q34.6 `@repeat(3)` ko bina `@` ke likho.
Q34.7 `repeat` mein default `kitni_baar=2` do. Ab use `@repeat()` se chalao. Bracket kyun zaroori hai?

## 35. Ek se zyada decorators

### Kahani
Gift par pehle paper lagaya, phir upar ribbon. Kholte waqt pehle ribbon khulega, phir paper. Jo **sabse upar** hai, woh sabse pehle khulta hai.

### Matlab kya hai
- Ek function par kai decorators laga sakte hain.
- **Lagte** hain neeche se upar.
- **Chalte** hain upar se neeche.

### Code
```python
from functools import wraps

def ribbon(func):
    @wraps(func)
    def wrapper():
        print("ribbon khola")
        func()
        print("ribbon rakha")
    return wrapper

def paper(func):
    @wraps(func)
    def wrapper():
        print("  paper khola")
        func()
        print("  paper rakha")
    return wrapper

@ribbon
@paper
def gift():
    print("    Pen mila!")

gift()
```

### Line by line
- `gift` ke sabse paas `@paper` hai, to woh pehle laga.
- Phir `@ribbon` uske upar laga.
- Yeh `gift = ribbon(paper(gift))` ke barabar hai.
- Chalate waqt pehle ribbon, phir paper, phir gift. Wapas aate waqt ulta.

### Galti mat karna
Order badloge to kaam badal sakta hai. Socho `@login_check` aur `@paise_bhejo_log`. Pehle login check hona chahiye, isliye woh **upar** likha jaata hai.

### Yaad rakho
Upar wala sabse pehle chalta hai.

### Practice
Q35.1 `bold` aur `italic` decorators banao jo text ke aage-peeche `*` aur `_` lagayein. Dono ek saath lagao.
Q35.2 Q35.1 mein order badlo. Jawab kaise badla?
Q35.3 `@a @b @c` wale function ko bina `@` ke likho.
Q35.4 `double` (jawab x 2) aur `plus_one` (jawab + 1) banao. 5 dene wale function par dono order mein lagao.
Q35.5 `timer` aur `khabar` jaise do decorators ek function par lagao aur output padho.
Q35.6 Kaunsa upar hona chahiye aur kyun: `@login_check` ya `@cache`?

## 36. Class se decorator

### Kahani
Gate par ek guard hai jiske paas register hai. Woh har aane wale ko likhta hai. Function ke paas register rakhne ki jagah kam hoti hai. Object ke paas hoti hai: `self`.

### Matlab kya hai
- Chapter 26 yaad hai? `__call__` se object ko `()` lagakar chala sakte hain.
- Isliye class bhi decorator ban sakti hai.
- Jab decorator ko cheezein **yaad** rakhni hon, class saaf dikhti hai.

### Code
```python
from functools import update_wrapper

class Ginti:
    def __init__(self, func):
        self.func = func
        self.kitni = 0
        update_wrapper(self, func)

    def __call__(self, *args, **kwargs):
        self.kitni += 1
        print(f"{self.func.__name__}: call number {self.kitni}")
        return self.func(*args, **kwargs)

@Ginti
def jodo(a, b):
    return a + b

print(jodo(1, 2))
print(jodo(5, 5))
print("Kul calls:", jodo.kitni)
```

### Line by line
- `@Ginti` ne `jodo = Ginti(jodo)` kiya. Ab `jodo` ek **object** hai.
- `__init__` ne asli function save kiya.
- `jodo(1, 2)` ne `__call__` chalaya.
- `update_wrapper` wahi kaam karta hai jo `@wraps` karta hai.
- `jodo.kitni` se ginti bahar se dekh sakte hain.

Tumne pehle bhi decorators use kiye hain: `@property`, `@classmethod`, `@staticmethod`, `@dataclass`. Ab pata chala unka raaz! `@dataclass` poori **class** ko wrap karta hai.

### Galti mat karna
Aisa class-decorator kisi class ke **method** par seedha mat lagao. `self` theek se nahi pahunchega. Methods ke liye function wala decorator use karo.

### Yaad rakho
`__init__` function leta hai, `__call__` use chalata hai.

### Practice
Q36.1 `Namaste` class decorator banao jo har call se pehle `Namaste!` bole.
Q36.2 `History` class decorator banao jo sab purane jawab ek list mein rakhe.
Q36.3 `Cache` class decorator banao (Q33.7 ka class roop).
Q36.4 `Limit` class banao jo setting le: `@Limit(2)`.
Q36.5 Function wala decorator ek class ke method par lagao aur dikhao ki `self` bhi `args` mein aata hai.
Q36.6 `register` decorator banao jo function ko badle bina use ek dictionary mein daal de. (FastAPI ka `@app.get` aisa hi karta hai!)

## Revision Test 6
R6.1 Bina dekhe decorator ka poora dhaancha likho: `wraps`, `*args`, `**kwargs`, `return` sab ke saath.
R6.2 Galti dhoondo: decorator ke end mein `return wrapper()` likha hai. Kya hoga?
R6.3 Output batao: `@shor` ke wrapper mein `func()` ka jawab `+ "!"` ke saath return hota hai. Function `"Hi"` deta hai. `print(hi())` kya dega? Aur agar `@shor` do baar lagayein?
R6.4 `delay(second)` decorator banao jo function chalane se pehle utna ruke.
R6.5 `type_check(int)` decorator banao: saare arguments us type ke na hon to `TypeError`.
R6.6 Decorators ke 4 asli use likho jahan yeh kaam aate hain.

## Project 6: Timer aur Login Check

**Goal:** Ek chhoti app jisme sirf login wale log andar ja sakein, aur har kaam ka time aur record rakha jaye. Yeh sab decorators karenge. Asli functions saaf rahenge.

**Aisa dikhna chahiye:**

```text
Mana hai! Pehle login karo.
Aman aa gaya
Aman ke marks: 80
[timer] marks_dekho: 0.2 second
Mana hai! Sirf teacher ke liye.
Meena aa gaya
Aman ke marks ab 95
Record: ['marks_dekho', 'marks_badlo']
```

**Steps:**

1. Session naam ki dictionary rakho: abhi kaun login hai aur uska role.
2. `login(naam, role)` function banao.
3. `login_chahiye` decorator: user `None` ho to mana karo.
4. `role_chahiye(role)` decorator: setting wala.
5. `timer` decorator: `time.time()` se.
6. `record` decorator: function ka naam list mein jode.
7. `marks_dekho` aur `marks_badlo` par sahi order mein lagao.

**Extra challenge:** 3 baar mana hone par app `Block!` bole.
