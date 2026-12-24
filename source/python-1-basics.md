## Is book ko kaise padhein

Namaste! Yeh book bilkul zero se shuru hoti hai. Tumhe pehle se kuch aana zaroori nahi hai.

**Har chapter mein yeh 4 kaam karo:**

1. **Seekho:** kahani padho, phir code padho.
2. **Khud likho:** code ko copy-paste mat karo. Apne haath se type karo.
3. **Practice:** chapter ke end ke sawaal karo.
4. **Check:** ab Solutions wali book kholo. Pehle nahi!

**Hints:** har sawaal ke neeche ek hint hai. Pehle hint ko haath se dhak kar 5 minute khud socho. Phir hint padho. Hint raasta batata hai, code nahi deta.

Har part ke end mein ek **Revision Test** aur ek **Project** hai. Project mein sirf wahi cheezein lagti hain jo tab tak seekh li hain.

**Kitna padhein?** Roz 1 chapter kaafi hai. OOP (Part 5) aur decorators (Part 6) sabse important hain, unhe 2-2 din do.

**Atak gaye?** Error aana normal hai. Error ki **aakhri line** padho, wahi asli wajah batati hai.

## Study Plan: tick lagate jao

{{TICKS}}

# Part 1: Shuruaat

## 1. Python kya hai

### Kahani
Tumhare ghar mein ek robot hai. Woh bahut tez hai, par khud kuch nahi sochta. Tum bologe "paani lao", tabhi laayega. Robot ko samjhane ke liye ek bhasha chahiye. Computer ke liye aisi hi ek bhasha hai **Python**.

### Matlab kya hai
- **Program** = computer ke liye likhe hue kaamon ki list.
- **Code** = program mein likhi hui lines.
- **Python** = woh bhasha jisme hum code likhte hain.
- Computer code ko **upar se neeche**, ek-ek line karke chalata hai.

### Code
**Step 1:** `python.org` se Python download karke install karo. Windows par "Add Python to PATH" par tick lagana.

**Step 2:** Terminal kholo (Windows: Command Prompt) aur check karo. Mac par `python` ki jagah `python3` likho.

```text
python --version
```

**Step 3:** Ek file banao `hello.py`. Usme yeh likho:

```python
print("Namaste duniya!")
print("Main Python seekh raha hoon")
```

**Step 4:** Terminal mein usi folder mein jaakar chalao:

```text
python hello.py
```

### Line by line
- `print(...)` matlab "screen par dikhao".
- Quotes `" "` ke andar ka text waise ka waisa dikhta hai.
- Pehli line pehle chali, doosri baad mein.
- `.py` batata hai ki yeh Python ki file hai.

### Galti mat karna
Python mein chhota-bada akshar alag hota hai. `Print` aur `print` ek nahi hain.

```python fail
Print("Hello")
```

Error keh raha hai: "Mujhe `Print` naam ki koi cheez nahi pata." Sahi hai `print`.

### Yaad rakho
Python file `.py` par khatam hoti hai, aur code upar se neeche chalta hai.

### Practice
Q1.1 Apna naam screen par dikhao.
Q1.2 Teen lines mein apna naam, class aur school ka naam dikhao.
Q1.3 Is code mein galti dhoondo: `print("Hello)`

## 2. print aur comments

### Kahani
Teacher board par likhti hain, woh sabko dikhta hai. Par apni copy ke kone mein woh pencil se note likhti hain, jo sirf unke liye hai. `print` board hai. **Comment** pencil ka note hai.

### Matlab kya hai
- `print` screen par cheezein dikhata hai.
- **Comment** `#` se shuru hota hai. Computer use chhod deta hai.
- Comment insaanon ke liye hota hai, taaki code samajh aaye.

### Code
```python
# Yeh comment hai, screen par nahi dikhega
print("Aam", "Kela", "Seb")
print("Aam", "Kela", "Seb", sep=" - ")
print("Hello", end=" ")
print("Dost")
print("Line 1\nLine 2")
```

### Line by line
- Comma se kai cheezein ek saath print hoti hain. Beech mein space apne aap aata hai.
- `sep=" - "` matlab cheezon ke beech mein kya aaye.
- `end=" "` matlab line ke end mein nayi line ki jagah space do.
- `\n` matlab "yahan se nayi line".

### Galti mat karna
Text ko quotes ke bina mat likho.

```python fail
print(Aam)
```

Python ne socha `Aam` kisi cheez ka naam hai. Text hai to `"Aam"` likho.

### Yaad rakho
`print` sabke liye, `#` comment sirf padhne walon ke liye.

### Practice
Q2.1 Ek hi `print` se `Lal * Neela * Hara` dikhao (`sep` use karo).
Q2.2 Do `print` use karke ek hi line mein `Good Morning` dikhao.
Q2.3 Ek hi `print` se teen lines mein 1, 2, 3 dikhao.

## 3. Variables aur data types

### Kahani
Kitchen mein dabbe hote hain. Ek par likha hai "Cheeni", ek par "Namak". Dabbe ka naam padhkar hum cheez nikaal lete hain. **Variable** bhi ek naam wala dabba hai, jisme value rakhte hain.

### Matlab kya hai
- **Variable** = value ka naam.
- **Data type** = value kis tarah ki hai.
- `int` = poora number, jaise `10`
- `float` = point wala number, jaise `4.5`
- `str` = text (string), jaise `"Aman"`
- `bool` = sirf `True` (sach) ya `False` (jhooth)

### Code
```python
naam = "Aman"
umar = 10
lambai = 4.5
student_hai = True

print(naam, umar)
print(type(naam))
print(type(lambai))
print(f"{naam} ki umar {umar} saal hai")

umar = 11
print(f"Ab umar {umar} hai")
```

### Line by line
- `naam = "Aman"` matlab `naam` dabbe mein `"Aman"` rakho. `=` ka matlab yahan "rakho" hai.
- `type(...)` batata hai ki value kis type ki hai.
- `f"..."` ko **f-string** kehte hain. Isme `{naam}` ki jagah asli value aa jaati hai.
- `umar = 11` ne purani value hata kar nayi rakh di.

### Galti mat karna
Variable ka naam number se shuru nahi ho sakta, aur usme space nahi hota.

```python fail
2naam = "Aman"
```

Sahi naam: `naam2`, `mera_naam`.

### Yaad rakho
Variable = naam wala dabba. `=` matlab "is dabbe mein rakho".

### Practice
Q3.1 Apne naam, umar aur shehar ke 3 variables banao aur f-string se ek line mein dikhao.
Q3.2 Batao type kya hai: `7`, `7.0`, `"7"`, `False`. Phir `type()` se check karo.
Q3.3 `a = 5` aur `b = 9` hai. Dono ki values aapas mein badlo (a mein 9, b mein 5).

## 4. input: user se poochho

### Kahani
Dukaan wala poochhta hai "Kitne kele chahiye?" Tum jawab dete ho, tab woh kele deta hai. Program bhi `input` se poochh sakta hai.

### Matlab kya hai
- `input()` user ke likhne ka wait karta hai.
- Jo bhi likha jaata hai, woh **hamesha text (str)** banke aata hai.
- Number chahiye to `int()` ya `float()` se badlo.

### Code
```python input=Riya|10
naam = input("Tumhara naam? ")
umar = int(input("Tumhari umar? "))

print(f"Hello {naam}!")
print(f"Agle saal tum {umar + 1} saal ke hoge")
```

### Line by line
- `input("Tumhara naam? ")` sawaal dikhata hai aur jawab leta hai.
- `int(...)` text `"10"` ko number `10` banata hai.
- `umar + 1` ab chalta hai, kyunki `umar` number hai.

### Galti mat karna
Text mein number nahi jud sakta.

```python fail
umar = "10"
print(umar + 1)
```

Pehle `int(umar)` karo, phir 1 jodo.

### Yaad rakho
`input` hamesha text deta hai. Ganit karna hai to `int()` ya `float()` lagao.

### Practice
Q4.1 User se uska favourite rang poochho aur `Mujhe bhi ... pasand hai` dikhao.
Q4.2 Do number poochho aur unka jod dikhao.
Q4.3 User se uske janm ka saal poochho aur batao ki 2030 mein woh kitne saal ka hoga.

## 5. Operators: ganit aur tulna

### Kahani
Tumhare paas 17 toffee hain aur 5 dost. Har dost ko kitni milengi? 3. Kitni bachengi? 2. Python yeh dono jawab alag-alag de sakta hai.

### Matlab kya hai
**Operator** = kaam karne wala nishaan.

| Nishaan | Kaam | Example | Jawab |
|---|---|---|---|
| `+` `-` `*` | jod, ghata, guna | `4 * 3` | `12` |
| `/` | bhaag | `7 / 2` | `3.5` |
| `//` | bhaag, sirf poora hissa | `17 // 5` | `3` |
| `%` | bacha hua (remainder) | `17 % 5` | `2` |
| `**` | power | `2 ** 3` | `8` |

**Tulna** ka jawab `True` ya `False` hota hai: `==` (barabar), `!=` (barabar nahi), `>`, `<`, `>=`, `<=`.

### Code
```python
toffee = 17
dost = 5
print("Har dost ko:", toffee // dost)
print("Bachi:", toffee % dost)

print(5 > 3)
print(5 == 3)

umar = 12
print(umar > 10 and umar < 15)
print(umar < 10 or umar == 12)
print(not True)

toffee += 3
print(toffee)
```

### Line by line
- `//` ne poora hissa diya, `%` ne bacha hua diya.
- `and` = dono baatein sach honi chahiye.
- `or` = ek bhi sach ho to chalega.
- `not` = ulta kar do.
- `toffee += 3` chhota tareeka hai `toffee = toffee + 3` ka.

### Galti mat karna
`=` aur `==` alag hain. `=` value rakhta hai. `==` poochhta hai "kya barabar hain?"

```python
a = 5
print(a == 5)
```

### Yaad rakho
`//` = poora hissa, `%` = bacha hua, `==` = kya barabar hai?

### Practice
Q5.1 Ek kamre ki lambai 6 aur chaudai 4 hai. Area nikalo.
Q5.2 100 minute mein kitne ghante aur kitne minute hote hain? `//` aur `%` use karo.
Q5.3 `n = 8` hai. `%` use karke `True`/`False` dikhao ki `n` even (2 se poora bantne wala) hai ya nahi.
Q5.4 Bina chalaye batao: `2 + 3 * 4` aur `(2 + 3) * 4` ka jawab kya hai?

## 6. Strings: text ka khel

### Kahani
Moti ki maala socho. Har moti ek akshar hai: P-Y-T-H-O-N. Har moti ka number hai, par ginti **0 se** shuru hoti hai.

### Matlab kya hai
- **String** = aksharon ki maala.
- **Index** = akshar ka number. Pehla akshar index `0` par hai.
- **Slicing** = maala ka ek tukda kaatna.
- **Method** = string ke paas pehle se bana kaam, jaise `.upper()`.

### Code
```python
s = "PYTHON"
print(s[0])
print(s[-1])
print(s[0:3])
print(s[0:6:2])
print(len(s))

t = "  main school jaata hoon  "
t = t.strip()
print(t)
print(t.upper())
print(t.replace("school", "park"))
print(t.split())
print("park" in t)
print("ha" * 3)
```

### Line by line
- `s[0]` pehla akshar, `s[-1]` aakhri akshar.
- `s[0:3]` index 0, 1, 2 deta hai. **3 shamil nahi hota.**
- `s[0:6:2]` mein teesra number **kadam** hai: har baar 2 aage. Shuru aur end khaali bhi chhod sakte hain, aur kadam minus bhi ho sakta hai (ulta chalna).
- `len(s)` lambai batata hai.
- `.strip()` aage-peeche ki khaali jagah hatata hai.
- `.replace(a, b)` a ki jagah b rakhta hai.
- `.split()` shabdon ko alag karke list deta hai. List hum Chapter 9 mein padhenge.
- `"park" in t` poochhta hai "kya yeh andar hai?"

### Galti mat karna
String ka ek akshar seedha nahi badal sakte.

```python fail
s = "Cat"
s[0] = "B"
```

Nayi string banao: `s = "B" + s[1:]`. Yahan `s[1:]` matlab index 1 se aakhir tak.

### Yaad rakho
Ginti 0 se shuru hoti hai, aur slice mein aakhri number shamil nahi hota.

### Practice
Q6.1 `"INDIA"` ka pehla, aakhri aur beech ka akshar dikhao.
Q6.2 `"python"` ko ulta karke dikhao.
Q6.3 `"I love cricket"` mein `cricket` ki jagah `football` karo, phir sab bade aksharon mein dikhao.
Q6.4 `"banana"` mein `a` kitni baar hai?

## Revision Test 1
R1.1 Output batao: `print(10 // 3, 10 % 3)`
R1.2 Galti dhoondo aur theek karo: `umar = input("Umar? ")` ke baad `print(umar + 5)`
R1.3 `"COMPUTER"` se slicing karke `"PUT"` nikalo.
R1.4 User se celsius poochho aur fahrenheit dikhao. Formula: `c * 9 / 5 + 32`
R1.5 Output batao: `print("5" * 3, 5 * 3)`

## Project 1: Bill Calculator

**Goal:** Ek dukaan ka bill banao. Program cheez ka naam, daam, kitni cheezein aur discount poochhega, phir bill dikhayega.

**Aisa dikhna chahiye:**

```text
Cheez ka naam? Pencil
Ek ka daam? 10
Kitne chahiye? 5
Discount kitne percent? 10
------ BILL ------
Pencil x 5
Total: 50.0
Discount: 5.0
Dena hai: 45.0
```

**Steps:**

1. `input` se 4 cheezein poochho. Numbers ko `float()` ya `int()` se badlo.
2. Total nikalo: ek ka daam guna kitni cheezein.
3. Total mein se discount kitna banta hai, nikalo.
4. Discount ghatao aur bill dikhao.

**Extra challenge:** 5% GST bhi jodo.

# Part 2: Faisle, loops aur collections

## 7. if / elif / else: faisla lena

### Kahani
Mummy kehti hain: "**Agar** baarish ho to chhata le jaana, **nahi to** topi pehen lena." Program bhi aise faisle leta hai.

### Matlab kya hai
- `if` = agar yeh sach hai to...
- `elif` = nahi to agar yeh sach hai to...
- `else` = kuch bhi sach nahi hua to...
- Andar ki lines ko **4 space aage** likhte hain. Isse **indentation** kehte hain.

### Code
```python
marks = 72

if marks >= 90:
    print("Grade A")
elif marks >= 60:
    print("Grade B")
elif marks >= 33:
    print("Grade C")
else:
    print("Phir se mehnat karo")

print("Result khatam")
```

### Line by line
- `marks >= 90` jhooth hai, to Python aage badha.
- `marks >= 60` sach hai, to `Grade B` chhapa.
- Ek sach mila to baaki `elif` aur `else` nahi dekhe jaate.
- Aakhri `print` aage khiska hua nahi hai, isliye hamesha chalega.

### Galti mat karna
`if` ki line ke end mein `:` mat bhoolo, aur andar 4 space do.

```python fail
if 5 > 3:
print("Bada hai")
```

### Yaad rakho
`:` lagao, 4 space do. Pehla sach mila, wahi chalega.

### Practice
Q7.1 User se number lo aur batao ki woh even hai ya odd.
Q7.2 Umar lo: 13 se kam `Bachcha`, 13 se 19 `Teenager`, baaki `Bada`.
Q7.3 Teen numbers mein se sabse bada dhoondo, `max()` ke bina.

## 8. Loops: baar-baar karna

### Kahani
Teacher ne kaha "Sorry 100 baar likho." Tum thak jaoge. Computer nahi thakta! Use **loop** de do.

### Matlab kya hai
- **Loop** = ek kaam ko baar-baar karna.
- `for` = jab pata ho kitni baar karna hai.
- `while` = jab tak baat sach hai, karte raho.
- `break` = loop turant band karo.
- `continue` = is baari ko chhodo, agli par jao.

### Code
```python
for i in range(1, 4):
    print("Ginti", i)

toffee = 3
while toffee > 0:
    print("Toffee bachi:", toffee)
    toffee -= 1

for n in range(1, 10):
    if n == 3:
        continue
    if n == 6:
        break
    print(n, end=" ")
```

### Line by line
- `range(1, 4)` deta hai 1, 2, 3. **4 shamil nahi hota.**
- `i` har baar nayi ginti leta hai.
- `while` tab tak chala jab tak `toffee > 0` tha.
- `toffee -= 1` har baar ek kam karta hai.
- 3 par `continue` ne chhod diya. 6 par `break` ne loop band kar diya.

### Galti mat karna
`while` mein value badalna bhool gaye to loop kabhi nahi rukega. Aisa ho jaye to `Ctrl + C` dabao.

```python norun
toffee = 3
while toffee > 0:
    print(toffee)     # toffee kabhi kam nahi hui!
```

### Yaad rakho
Ginti pata hai to `for`. Shart pata hai to `while`.

### Practice
Q8.1 5 ka table (5 x 1 se 5 x 10) dikhao.
Q8.2 1 se 100 tak ke sab numbers ka jod nikalo.
Q8.3 Loop ke andar loop use karke 4 lines ka star triangle banao (1 star, 2 star, 3 star, 4 star).
Q8.4 1 se 20 tak: 3 se bante to `Fizz`, 5 se bante to `Buzz`, dono se bante to `FizzBuzz`, nahi to number dikhao.

## 9. Lists: cheezon ki line

### Kahani
School bag mein kai cheezein hain: copy, pencil, tiffin. Har cheez ka alag variable banane ki jagah ek bag banao. **List** wahi bag hai.

### Matlab kya hai
- **List** = kai values ek saath, `[ ]` mein.
- Order yaad rehta hai. Ginti 0 se shuru hoti hai.
- List ko **badal** sakte hain: jodo, hatao, badlo.

### Code
```python
bag = ["copy", "pencil", "tiffin"]
print(bag[0])

bag.append("bottle")
bag.remove("pencil")
bag[0] = "kitaab"
print(bag)
print(len(bag))

for cheez in bag:
    print("-", cheez)

for number, cheez in enumerate(bag, start=1):
    print(number, cheez)

marks = [40, 90, 65]
marks.sort()
print(marks)
print(sum(marks), max(marks), min(marks))
```

### Line by line
- `.append(x)` end mein jodta hai. `.remove(x)` hatata hai.
- `bag[0] = "kitaab"` pehli cheez badalta hai.
- `for cheez in bag` ek-ek cheez nikaalta hai.
- `enumerate` cheez ke saath uska number bhi deta hai.
- `.sort()` chhote se bada lagata hai.

### Galti mat karna
Jo index hai hi nahi, use mat maango.

```python fail
bag = ["copy", "pencil"]
print(bag[2])
```

2 cheezein hain, to index sirf 0 aur 1 hai.

### Yaad rakho
List = badalne wala bag. `append` jodo, `remove` hatao.

### Practice
Q9.1 5 phalon ki list banao aur ek-ek line mein dikhao.
Q9.2 `[3, 8, 1, 9, 4]` mein se sirf 3 se bade numbers nayi list mein daalo.
Q9.3 `[10, 20, 30]` ka average (jod / ginti) nikalo.
Q9.4 `b = a` karke `b.append(4)` karo. `a` bhi badal gaya? Kyun? Phir `a.copy()` se theek karo.

## 10. Tuples aur sets

### Kahani
Tumhari janm ki tareekh kabhi nahi badalti. Woh **tuple** hai: pakki. Aur sticker album mein ek sticker ek hi baar lagta hai, double nahi. Woh **set** hai.

### Matlab kya hai
- **Tuple** `( )` = list jaisa, par badal nahi sakte.
- **Set** `{ }` = har cheez sirf ek baar. Order pakka nahi hota.

### Code
```python
janm = (15, "August", 2015)
din, mahina, saal = janm
print(mahina)

stickers = {"sher", "hathi", "sher", "sher"}
print(len(stickers))

aman = {"cricket", "chess"}
riya = {"chess", "dance"}
print(aman & riya)
print(sorted(aman | riya))
print(aman - riya)
```

### Line by line
- `din, mahina, saal = janm` ne teeno values alag dabbon mein daal di. Isse **unpacking** kehte hain.
- `"sher"` teen baar likha, par set ne ek hi rakha.
- `&` = dono mein common. `|` = sab milakar. `-` = pehle mein hai par doosre mein nahi.
- `sorted(...)` line se lagi hui list deta hai.

### Galti mat karna
Tuple ko badalne ki koshish mat karo.

```python fail
janm = (15, "August")
janm[0] = 16
```

### Yaad rakho
Badalna hai: list. Nahi badalna: tuple. Double nahi chahiye: set.

### Practice
Q10.1 Tuple `(28, 77)` ko `x` aur `y` mein alag karo.
Q10.2 `[1, 2, 2, 3, 3, 3]` mein kitne alag-alag numbers hain?
Q10.3 Do doston ke khelon ke set banao aur common khel dikhao.

## 11. Dictionary: naam se dhoondo

### Kahani
Phone mein "Mummy" dhoondte ho, number mil jaata hai. Naam **key** hai, number **value** hai. Dictionary aisi hi phone book hai.

### Matlab kya hai
- **Dictionary** (`dict`) = key aur value ke jode, `{key: value}`.
- Key se value turant mil jaati hai.
- Ek key ek hi baar aati hai.

### Code
```python
student = {"naam": "Riya", "umar": 10}
print(student["naam"])

student["class"] = 5
student["umar"] = 11
print(student)

print(student.get("phone", "Nahi pata"))

for key, value in student.items():
    print(key, "->", value)

ginti = {}
for akshar in "banana":
    ginti[akshar] = ginti.get(akshar, 0) + 1
print(ginti)
```

### Line by line
- `student["naam"]` key se value nikaalta hai.
- `student["class"] = 5` naya joda daalta hai.
- `.get("phone", "Nahi pata")` key na mile to doosri value deta hai.
- `.items()` key aur value dono deta hai.
- Aakhri loop har akshar ki ginti karta hai: purani ginti (ya 0) mein 1 jodo.

### Galti mat karna
Jo key nahi hai use `[ ]` se mat maango.

```python fail
student = {"naam": "Riya"}
print(student["phone"])
```

Pakka nahi ho to `.get()` use karo.

### Yaad rakho
List mein number se dhoondte hain, dictionary mein naam se.

### Practice
Q11.1 3 doston ke naam aur unke favourite khel ki dictionary banao aur sab dikhao.
Q11.2 `{"aam": 50, "kela": 20, "seb": 80}` mein sabse mehnga phal dhoondo.
Q11.3 `"hum honge kamyab hum honge kamyab"` mein har shabd kitni baar aaya?

## 12. Comprehensions: ek line mein list

### Kahani
"Dabbe mein se saare laal kanche nikalo aur nayi dibbi mein rakho." Lamba kaam ek hi vaakya mein bol diya. **Comprehension** bhi yahi hai.

### Matlab kya hai
- **Comprehension** = ek line mein loop chalakar nayi list banana.
- Shakal: `[kya_chahiye for cheez in list if shart]`
- Yeh naya jaadu nahi hai, bas `for` loop ka chhota roop hai.

### Code
```python
# Lamba tareeka
squares = []
for n in range(1, 6):
    squares.append(n * n)
print(squares)

# Chhota tareeka
print([n * n for n in range(1, 6)])

# Shart ke saath
print([n for n in range(1, 11) if n % 2 == 0])

# Dictionary bhi ban sakti hai
print({naam: len(naam) for naam in ["Aman", "Riya", "Om"]})
```

### Line by line
- `n * n` = list mein kya jayega.
- `for n in range(1, 6)` = kahan se aayega.
- `if n % 2 == 0` = sirf even rakho.
- `{ key: value for ... }` se dictionary banti hai.

### Galti mat karna
Bahut lamba comprehension mat likho. Padhne mein mushkil ho to simple `for` loop behtar hai.

### Yaad rakho
`[kya for kahan-se if shart]`

### Practice
Q12.1 1 se 10 tak ke cubes (`n ** 3`) ki list ek line mein banao.
Q12.2 `["aman", "riya"]` ko `["AMAN", "RIYA"]` banao.
Q12.3 `[5, -2, 8, -7]` mein se sirf positive (0 se bade) numbers rakho.

## Revision Test 2
R2.1 Output batao: `print([x * 2 for x in [1, 2, 3] if x != 2])`
R2.2 Galti dhoondo: `for i in range(5)` ke baad agli line `print(i)`
R2.3 Batao kaunsa use karoge (list, tuple, set ya dict): roll number se naam dhoondna, saal ke mahine, badalti shopping list, bina double ke email.
R2.4 `[4, 7, 4, 9, 7]` se double hatao aur chhote se bada lagao.
R2.5 `{"Aman": 80, "Riya": 95, "Om": 30}` mein se sirf pass (33 ya zyada) bachchon ke naam ki list banao.

## Project 2: Quiz Game

**Goal:** Program sawaal poochhega, jawab check karega aur end mein score batayega.

**Aisa dikhna chahiye:**

```text
Q1. India ki capital? Delhi
Sahi!
Q2. 5 x 6 = ? 35
Galat! Sahi jawab: 30
Q3. Titli ke kitne pair? 6
Sahi!
Score: 2 / 3
Achha khela!
```

**Steps:**

1. Sawaal-jawab ki list banao. Har sawaal ek dictionary ho.
2. Score ka dabba 0 se shuru karo.
3. `enumerate` ke saath loop chalao aur `input` se jawab lo.
4. Jawab sahi ho to score 1 badhao.
5. End mein score aur ek message dikhao.

**Extra challenge:** Har sawaal par 2 mauke do.
