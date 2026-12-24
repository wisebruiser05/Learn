### Q1.1
```python
print("Aman")
```
### Q1.2
```python
print("Aman")
print("Class 5")
print("Sunrise School")
```
### Q1.3
Text ke end ka quote `"` gayab hai. Sahi:
```python
print("Hello")
```
### Q2.1
```python
print("Lal", "Neela", "Hara", sep=" * ")
```
### Q2.2
```python
print("Good", end=" ")
print("Morning")
```
### Q2.3
```python
print("1\n2\n3")
```
### Q3.1
```python
naam = "Aman"
umar = 10
shehar = "Jaipur"
print(f"Main {naam} hoon, {umar} saal ka, {shehar} se")
```
### Q3.2
```python
print(type(7))
print(type(7.0))
print(type("7"))
print(type(False))
```
Quotes mein `"7"` number nahi, text hai.
### Q3.3
```python
a = 5
b = 9
a, b = b, a
print(a, b)
```
Teesre dabbe se bhi hota hai: `t = a`, phir `a = b`, phir `b = t`.
### Q4.1
```python input=neela
rang = input("Favourite rang? ")
print(f"Mujhe bhi {rang} pasand hai")
```
### Q4.2
```python input=12|30
a = int(input("Pehla number? "))
b = int(input("Doosra number? "))
print("Jod:", a + b)
```
### Q4.3
```python input=2015
saal = int(input("Janm ka saal? "))
print(f"2030 mein tum {2030 - saal} saal ke hoge")
```
### Q5.1
```python
lambai = 6
chaudai = 4
print("Area:", lambai * chaudai)
```
### Q5.2
```python
minute = 100
print(minute // 60, "ghanta", minute % 60, "minute")
```
### Q5.3
```python
n = 8
print(n % 2 == 0)
```
### Q5.4
```python
print(2 + 3 * 4)
print((2 + 3) * 4)
```
Guna pehle hota hai, jod baad mein. Bracket ho to bracket sabse pehle.
### Q6.1
```python
s = "INDIA"
print(s[0], s[-1], s[2])
```
### Q6.2
```python
s = "python"
print(s[::-1])
```
`[::-1]` matlab ulte kadam chalo.
### Q6.3
```python
s = "I love cricket"
s = s.replace("cricket", "football")
print(s.upper())
```
### Q6.4
```python
print("banana".count("a"))
```
### R1.1
```python
print(10 // 3, 10 % 3)
```
10 mein 3 teen baar aata hai, 1 bachta hai.
### R1.2
`input` text deta hai. `int()` lagao:
```python input=10
umar = int(input("Umar? "))
print(umar + 5)
```
### R1.3
```python
print("COMPUTER"[3:6])
```
C=0, O=1, M=2, P=3, U=4, T=5. 6 shamil nahi hota.
### R1.4
```python input=37
c = float(input("Celsius? "))
print("Fahrenheit:", round(c * 9 / 5 + 32, 1))
```
`round(x, 1)` point ke baad ek hi number rakhta hai.
### R1.5
```python
print("5" * 3, 5 * 3)
```
Text teen baar chipak gaya. Number guna ho gaya.
### P1
```python input=Pencil|10|5|10
cheez = input("Cheez ka naam? ")
daam = float(input("Ek ka daam? "))
kitne = int(input("Kitne chahiye? "))
percent = float(input("Discount kitne percent? "))

total = daam * kitne
discount = total * percent / 100
dena = total - discount

print("-" * 6, "BILL", "-" * 6)
print(f"{cheez} x {kitne}")
print(f"Total: {total}")
print(f"Discount: {discount}")
print(f"Dena hai: {dena}")
```
**Extra challenge:** `gst = dena * 5 / 100` nikalo aur `dena + gst` dikhao.
### Q7.1
```python input=7
n = int(input("Number? "))
if n % 2 == 0:
    print("Even")
else:
    print("Odd")
```
### Q7.2
```python input=15
umar = int(input("Umar? "))
if umar < 13:
    print("Bachcha")
elif umar <= 19:
    print("Teenager")
else:
    print("Bada")
```
### Q7.3
```python
a, b, c = 12, 45, 30
if a >= b and a >= c:
    print("Sabse bada:", a)
elif b >= c:
    print("Sabse bada:", b)
else:
    print("Sabse bada:", c)
```
### Q8.1
```python
for i in range(1, 11):
    print(f"5 x {i} = {5 * i}")
```
### Q8.2
```python
total = 0
for n in range(1, 101):
    total += n
print(total)
```
### Q8.3
```python
for line in range(1, 5):
    for star in range(line):
        print("*", end="")
    print()
```
Khaali `print()` nayi line deta hai. Chhota tareeka: `print("*" * line)`.
### Q8.4
```python
for n in range(1, 21):
    if n % 3 == 0 and n % 5 == 0:
        print("FizzBuzz")
    elif n % 3 == 0:
        print("Fizz")
    elif n % 5 == 0:
        print("Buzz")
    else:
        print(n)
```
Dono wali shart sabse pehle likhni hai, nahi to 15 par `Fizz` aa jayega.
### Q9.1
```python
phal = ["aam", "kela", "seb", "angoor", "anaar"]
for p in phal:
    print(p)
```
### Q9.2
```python
numbers = [3, 8, 1, 9, 4]
bade = []
for n in numbers:
    if n > 3:
        bade.append(n)
print(bade)
```
### Q9.3
```python
marks = [10, 20, 30]
print(sum(marks) / len(marks))
```
### Q9.4
```python
a = [1, 2, 3]
b = a
b.append(4)
print("a:", a)

a = [1, 2, 3]
c = a.copy()
c.append(4)
print("a:", a, "c:", c)
```
`b = a` nayi list nahi banata. Ek hi list ke do naam ho jaate hain. `.copy()` alag list banata hai.
### Q10.1
```python
x, y = (28, 77)
print(x)
print(y)
```
### Q10.2
```python
print(len(set([1, 2, 2, 3, 3, 3])))
```
### Q10.3
```python
aman = {"cricket", "chess"}
om = {"cricket", "kho-kho"}
print(aman & om)
```
### Q11.1
```python
khel = {"Aman": "cricket", "Riya": "chess", "Om": "kho-kho"}
for naam, k in khel.items():
    print(naam, "ko pasand hai", k)
```
### Q11.2
```python
phal = {"aam": 50, "kela": 20, "seb": 80}
mehnga = ""
sabse_zyada = 0
for naam, daam in phal.items():
    if daam > sabse_zyada:
        sabse_zyada = daam
        mehnga = naam
print(mehnga, sabse_zyada)
```
### Q11.3
```python
line = "hum honge kamyab hum honge kamyab"
ginti = {}
for shabd in line.split():
    ginti[shabd] = ginti.get(shabd, 0) + 1
print(ginti)
```
### Q12.1
```python
print([n ** 3 for n in range(1, 11)])
```
### Q12.2
```python
print([naam.upper() for naam in ["aman", "riya"]])
```
### Q12.3
```python
print([n for n in [5, -2, 8, -7] if n > 0])
```
### R2.1
```python
print([x * 2 for x in [1, 2, 3] if x != 2])
```
2 chhoot gaya. 1 aur 3 double ho gaye.
### R2.2
`for` line ke end mein `:` nahi hai, aur `print` ko 4 space aage hona chahiye.
```python
for i in range(5):
    print(i)
```
### R2.3
- Roll number se naam: **dict**
- Saal ke mahine: **tuple** (kabhi nahi badalte)
- Shopping list: **list**
- Bina double ke email: **set**
### R2.4
```python
print(sorted(set([4, 7, 4, 9, 7])))
```
### R2.5
```python
marks = {"Aman": 80, "Riya": 95, "Om": 30}
print([naam for naam, m in marks.items() if m >= 33])
```
### P2
```python input=Delhi|35|6
sawaal = [
    {"q": "India ki capital?", "a": "delhi"},
    {"q": "5 x 6 = ?", "a": "30"},
    {"q": "Titli ke kitne pair?", "a": "6"},
]

score = 0
for number, s in enumerate(sawaal, start=1):
    jawab = input(f"Q{number}. {s['q']} ")
    if jawab.strip().lower() == s["a"]:
        print("Sahi!")
        score += 1
    else:
        print("Galat! Sahi jawab:", s["a"])

print(f"Score: {score} / {len(sawaal)}")
if score == len(sawaal):
    print("Zabardast!")
elif score >= 2:
    print("Achha khela!")
else:
    print("Phir se koshish karo!")
```
**Extra challenge:** Har sawaal ke andar `for mauka in range(2):` chalao. Jawab sahi ho to `break` karo.
