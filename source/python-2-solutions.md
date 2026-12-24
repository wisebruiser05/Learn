### Q13.1
```python
def square(n):
    return n * n

print(square(6))
```
### Q13.2
```python
def bada(a, b):
    if a > b:
        return a
    return b

print(bada(4, 9))
```
### Q13.3
```python
def is_even(n):
    return n % 2 == 0

print(is_even(4), is_even(7))
```
### Q13.4
```python
def vowels(text):
    ginti = 0
    for akshar in text.lower():
        if akshar in "aeiou":
            ginti += 1
    return ginti

print(vowels("Education"))
```
### Q14.1
```python
def power(n, p=2):
    return n ** p

print(power(5), power(2, 3))
```
### Q14.2
```python
def sabse_bada(*args):
    bada = args[0]
    for n in args:
        if n > bada:
            bada = n
    return bada

print(sabse_bada(4, 19, 7))
```
### Q14.3
```python
def student(**kwargs):
    for key, value in kwargs.items():
        print(f"{key}: {value}")

student(naam="Aman", umar=10, shehar="Jaipur")
```
### Q14.4
```python
def jodo(cheez, bag=None):
    if bag is None:
        bag = []
    bag.append(cheez)
    return bag

print(jodo("copy"))
print(jodo("pencil"))
```
Ab har baar nayi list banti hai.
### Q15.1
```python
jod = lambda a, b: a + b
print(jod(3, 4))
```
### Q15.2
```python
phal = ["kela", "aam", "angoor"]
phal.sort(key=lambda p: len(p))
print(phal)
```
`key=len` likhne se bhi yahi hota hai.
### Q15.3
```python
x = 1

def f():
    x = 2

f()
print(x)
```
Andar wala `x` alag hai. Bahar wala waisa hi raha.
### R3.1
`print` sirf screen par dikhata hai. `return` value wapas deta hai, jise aage use kar sakte hain.
```python
def jodo(a, b):
    return a + b

print(jodo(2, 3) * 10)
```
Agar andar `print` hota, to `* 10` nahi ho pata.
### R3.2
```python
def average(*args):
    if len(args) == 0:
        return 0
    return sum(args) / len(args)

print(average(10, 20, 30))
print(average())
```
### R3.3
`None` dikhega, kyunki `return` nahi likha. Sahi:
```python
def add(a, b):
    return a + b

print(add(2, 3))
```
### R3.4
```python
def ulta(text):
    return text[::-1]

print(ulta("python"))
print(ulta("madam") == "madam")
```
Aise shabd ko **palindrome** kehte hain.
### R3.5
```python
def even_jod(numbers):
    return sum([n for n in numbers if n % 2 == 0])

print(even_jod([1, 2, 3, 4, 5, 6]))
```
### P3
```python
data = {
    "Aman": [70, 65, 75],
    "Riya": [95, 85, 90],
    "Om": [30, 25, 35],
}

def average(marks):
    return round(sum(marks) / len(marks), 1)

def grade(avg):
    if avg >= 80:
        return "A"
    if avg >= 60:
        return "B"
    if avg >= 33:
        return "C"
    return "F"

def report(data):
    line = sorted(data.items(), key=lambda x: average(x[1]), reverse=True)
    for naam, marks in line:
        avg = average(marks)
        print(f"{naam:<10} Total: {sum(marks):<4} "
              f"Average: {avg}  Grade: {grade(avg)}")
    print("Topper:", line[0][0])
    sab = [average(m) for m in data.values()]
    print("Class average:", average(sab))

report(data)
```
**Extra challenge:** `for i in range(3):` chalao aur `max(data, key=lambda n: data[n][i])` se har subject ka topper nikalo.
### Q16.1
`ValueError` aati hai.
```python
try:
    n = int("abc")
except ValueError:
    print("Number likho!")
```
### Q16.2
```python
numbers = [1, 2, 3]
try:
    print(numbers[10])
except IndexError:
    print("Itni cheezein nahi hain")
```
### Q16.3
```python input=abc|12
while True:
    try:
        n = int(input("Number? "))
        break
    except ValueError:
        print("Galat! Phir se likho.")
print("Tumne diya:", n)
```
### Q16.4
```python
def nikalo(balance, paise):
    if paise > balance:
        raise ValueError("Itne paise nahi hain")
    return balance - paise

print(nikalo(100, 30))
try:
    nikalo(100, 500)
except ValueError as e:
    print(e)
```
### Q17.1
```python
with open("dost.txt", "w") as f:
    for naam in ["Aman", "Riya", "Om"]:
        f.write(naam + "\n")

with open("dost.txt") as f:
    print(f.read())
```
### Q17.2
Q17.1 wali file ke saath chalao. Yahan pehle file bana rahe hain:
```python
with open("dost.txt", "w") as f:
    f.write("Aman\nRiya\nOm\n")

with open("dost.txt") as f:
    print(len(f.readlines()))
```
### Q17.3
```python
import json

with open("phal.json", "w") as f:
    json.dump({"aam": 50}, f)

with open("phal.json") as f:
    phal = json.load(f)

phal["kela"] = 20
with open("phal.json", "w") as f:
    json.dump(phal, f)
print(phal)
```
### Q17.4
```python
try:
    with open("gayab.txt") as f:
        print(f.read())
except FileNotFoundError:
    print("File nahi mili")
```
### Q18.1
```python
import math
print(math.sqrt(144))
```
### Q18.2
Yeh random hai, isliye tumhare numbers alag honge.
```python norun
import random

for i in range(5):
    print(random.randint(1, 6))
```
### Q18.3
```python file=ganit.py
def jod(a, b):
    return a + b

def guna(a, b):
    return a * b
```
```python
import ganit

print(ganit.jod(2, 3))
print(ganit.guna(2, 3))
```
### R4.1
`"w"` purana sab mita kar naya likhta hai. `"a"` purane ke end mein jodta hai.
### R4.2
```python
def bhaag(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return None

print(bhaag(10, 4), bhaag(10, 0))
```
### R4.3
Module ka naam `math` hai, `maths` nahi. `maths` likhne par `ModuleNotFoundError` aata hai.
```python
import math
print(math.sqrt(4))
```
### R4.4
```python
total = 0
for t in "10,20,abc,30".split(","):
    try:
        total += int(t)
    except ValueError:
        print("Chhoda:", t)
print(total)
```
### R4.5
```python
import json

with open("n.json", "w") as f:
    json.dump([4, 88, 15], f)
with open("n.json") as f:
    print(max(json.load(f)))
```
### P4
```python input=1|Samosa|20|1|Juice|abc|2|3
import json

FILE = "kharche.json"

def load():
    try:
        with open(FILE) as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def save(kharche):
    with open(FILE, "w") as f:
        json.dump(kharche, f)

def dekho(kharche):
    for k in kharche:
        print(f"{k['cheez']:<15} Rs {k['rupaye']}")
    total = sum([k["rupaye"] for k in kharche])
    print(f"{'Total':<15} Rs {total}")

kharche = load()
print("1 = Jodo, 2 = Dekho, 3 = Band karo")
while True:
    kaam = input("Kya karna hai? ")
    if kaam == "1":
        cheez = input("Kis cheez par? ")
        try:
            rupaye = float(input("Kitne rupaye? "))
        except ValueError:
            print("Rupaye number mein likho!")
            continue
        kharche.append({"cheez": cheez, "rupaye": rupaye})
        save(kharche)
        print("Save ho gaya!")
    elif kaam == "2":
        dekho(kharche)
    elif kaam == "3":
        print("Bye!")
        break
    else:
        print("1, 2 ya 3 likho")
```
**Extra challenge:** `enumerate` se number dikhao, phir `kharche.pop(number - 1)` aur `save(kharche)`.
