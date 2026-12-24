### Q19.1
`Car` aur `Student` class hain (naksha). `meri laal Maruti` aur `Riya` objects hain (asli cheez).
### Q19.2
```python
class Cat:
    def bolo(self):
        print("Meow!")

kitty = Cat()
mano = Cat()
kitty.bolo()
mano.bolo()
```
### Q19.3
```python
class Phone:
    pass

p = Phone()
p.brand = "Nokia"
p.rang = "kaala"
print(p.brand, p.rang)
```
`pass` matlab "abhi andar kuch nahi likhna".
### Q19.4
```python
class Fan:
    def on(self):
        print("Fan chal gaya")

    def off(self):
        print("Fan band ho gaya")

f = Fan()
f.on()
f.off()
```
### Q19.5
```python
class Dog:
    def bhauko(self):
        print("Bhau!")

dogs = [Dog(), Dog(), Dog()]
for d in dogs:
    d.bhauko()
```
### Q19.6
Ek udaharan:

| Cheez | Attributes | Methods |
|---|---|---|
| Fan | rang, speed | chalu, band |
| Fridge | brand, temperature | thanda karo, light jalao |
| Cycle | rang, gear | chalo, ruko |
### Q20.1
```python
class Book:
    def __init__(self, naam, pages):
        self.naam = naam
        self.pages = pages

b = Book("Panchatantra", 120)
print(b.naam, b.pages)
```
### Q20.2
```python
class Rectangle:
    def __init__(self, lambai, chaudai):
        self.lambai = lambai
        self.chaudai = chaudai

    def area(self):
        return self.lambai * self.chaudai

print(Rectangle(5, 3).area())
```
### Q20.3
```python
class Student:
    def __init__(self, naam, marks, shehar="Jaipur"):
        self.naam = naam
        self.marks = marks
        self.shehar = shehar

print(Student("Aman", 80).shehar)
print(Student("Riya", 90, "Delhi").shehar)
```
### Q20.4
```python
class Circle:
    def __init__(self, radius):
        self.radius = radius

    def area(self):
        return 3.14 * self.radius ** 2

print(Circle(10).area())
```
### Q20.5
`naam = naam` sirf local variable hai, object mein kuch save nahi hua. Isliye `AttributeError` aayega. Sahi hai `self.naam = naam`.
```python
class Student:
    def __init__(self, naam):
        self.naam = naam

print(Student("Aman").naam)
```
### Q20.6
```python
class Mobile:
    def __init__(self):
        self.battery = 100

    def game_khelo(self):
        if self.battery < 20:
            print("Battery kam hai!")
            return
        self.battery -= 20

    def charge(self):
        self.battery = 100

m = Mobile()
m.game_khelo()
m.game_khelo()
print(m.battery)
m.charge()
print(m.battery)
```
### Q20.7
```python
class Student:
    def __init__(self, naam, marks):
        self.naam = naam
        self.marks = marks

bachche = [Student("Aman", 80), Student("Riya", 95), Student("Om", 60)]
topper = bachche[0]
for b in bachche:
    if b.marks > topper.marks:
        topper = b
print(topper.naam)
```
Chhota tareeka: `max(bachche, key=lambda b: b.marks).naam`
### Q21.1
```python
class Car:
    wheels = 4

    def __init__(self, rang):
        self.rang = rang

a = Car("laal")
b = Car("neeli")
print(a.rang, a.wheels)
print(b.rang, b.wheels)
```
### Q21.2
```python
class Dog:
    ginti = 0

    def __init__(self):
        Dog.ginti += 1

Dog()
Dog()
Dog()
print(Dog.ginti)
```
### Q21.3
```python
class Player:
    team = "India"

a = Player()
b = Player()
Player.team = "India A"
print(a.team, "|", b.team)
```
### Q21.4
```python
class A:
    x = 1

p = A()
q = A()
p.x = 5
print(p.x, q.x, A.x)
```
`p.x = 5` ne sirf `p` ki apni copy banayi.
### Q21.5
Dono bags ek hi list use karenge, to ek ki cheez doosre mein dikhegi. List ko `__init__` mein banao:
```python
class Bag:
    def __init__(self):
        self.cheezein = []

a = Bag()
b = Bag()
a.cheezein.append("copy")
print(a.cheezein, b.cheezein)
```
### Q21.6
```python
class Ticket:
    agla = 1

    def __init__(self):
        self.number = Ticket.agla
        Ticket.agla += 1

print(Ticket().number, Ticket().number, Ticket().number)
```
### Q22.1
```python
class Umar:
    def __init__(self):
        self.__umar = 0

    def set_umar(self, umar):
        if 0 <= umar <= 120:
            self.__umar = umar
        else:
            print("Galat umar!")

    def get_umar(self):
        return self.__umar

u = Umar()
u.set_umar(10)
u.set_umar(500)
print(u.get_umar())
```
### Q22.2
```python
class Tank:
    def __init__(self):
        self.__paani = 0

    def bharo(self, litre):
        self.__paani = min(100, self.__paani + litre)

    def nikalo(self, litre):
        self.__paani = max(0, self.__paani - litre)

    def kitna(self):
        return self.__paani

t = Tank()
t.bharo(150)
print(t.kitna())
t.nikalo(30)
print(t.kitna())
```
`min(100, ...)` 100 se upar nahi jaane deta. `max(0, ...)` 0 se neeche nahi.
### Q22.3
```python
class Password:
    def __init__(self, p):
        self.__p = p

    def check(self, p):
        return p == self.__p

x = Password("aam123")
print(x.check("kela"), x.check("aam123"))
```
Asli websites password ko seedha save nahi karti, hash karke karti hain. FastAPI book mein dekhenge.
### Q22.4
`_naam` sirf ishaara hai, Python rokta nahi. `__naam` ka naam Python badal deta hai (`_Class__naam`), isliye bahar se seedha nahi milta.
### Q22.5
```python
class Score:
    def __init__(self):
        self.__score = 0

    def badhao(self, n):
        if n > 0:
            self.__score += n

    def dekho(self):
        return self.__score

s = Score()
s.badhao(10)
s.badhao(-5)
print(s.dekho())
```
### Q22.6
```python
class Gullak:
    def __init__(self):
        self.__paise = 0

    def daalo(self, kitne):
        if kitne > 0:
            self.__paise += kitne

    def todo(self):
        sab = self.__paise
        self.__paise = 0
        return sab

g = Gullak()
g.daalo(70)
print(g.todo(), g.todo())
```
### Q23.1
```python
class Gaadi:
    def chalo(self):
        print("Chal padi")

class Car(Gaadi):
    def horn(self):
        print("Pom pom!")

c = Car()
c.chalo()
c.horn()
```
### Q23.2
```python
class Bird:
    def udo(self):
        print("Ud raha hoon")

class Penguin(Bird):
    def udo(self):
        print("Main tair sakta hoon")

Bird().udo()
Penguin().udo()
```
### Q23.3
```python
class Person:
    def __init__(self, naam):
        self.naam = naam

class Teacher(Person):
    def __init__(self, naam, subject):
        super().__init__(naam)
        self.subject = subject

t = Teacher("Meena", "Maths")
print(t.naam, t.subject)
```
### Q23.4
```python
class Person:
    def batao(self):
        print("Main insaan hoon")

class Student(Person):
    def batao(self):
        super().batao()
        print("Aur student bhi hoon")

Student().batao()
```
### Q23.5
```python
class Dada:
    def kahani(self):
        print("Ek tha raja")

class Papa(Dada):
    def gaadi(self):
        print("Gaadi chalata hoon")

class Beta(Papa):
    def game(self):
        print("Game khelta hoon")

b = Beta()
b.kahani()
b.gaadi()
b.game()
```
### Q23.6
- Cat-Animal: theek. Cat ek animal **hai**.
- Ghar-Kamra: nahi. Ghar **mein** kamra hota hai.
- Truck-Gaadi: theek.
- Phone-Battery: nahi. Phone **mein** battery hoti hai.
### Q23.7
```python
class Employee:
    percent = 10

    def __init__(self, naam, salary):
        self.naam = naam
        self.salary = salary

    def bonus(self):
        return self.salary * self.percent / 100

class Manager(Employee):
    percent = 20

print(Employee("Om", 1000).bonus())
print(Manager("Riya", 1000).bonus())
```
Manager ne sirf `percent` badla. `bonus` parent se mila.
### Q24.1
```python
class Dog:
    def bolo(self):
        print("Bhau")

class Cat:
    def bolo(self):
        print("Meow")

class Cow:
    def bolo(self):
        print("Moo")

for a in [Dog(), Cat(), Cow()]:
    a.bolo()
```
### Q24.2
```python
class Square:
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side * self.side

class Triangle:
    def __init__(self, base, height):
        self.base = base
        self.height = height

    def area(self):
        return 0.5 * self.base * self.height

shapes = [Square(3), Triangle(4, 5)]
for s in shapes:
    print(type(s).__name__, s.area())
```
### Q24.3
```python
class Card:
    def pay(self, rupaye):
        print("Card se", rupaye)

class Cash:
    def pay(self, rupaye):
        print("Cash se", rupaye)

def bill_do(tareeka, rupaye):
    tareeka.pay(rupaye)

bill_do(Card(), 100)
bill_do(Cash(), 50)
```
### Q24.4
```python
class Square:
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side * self.side

shapes = [Square(2), Square(3)]
print(sum([s.area() for s in shapes]))
```
### Q24.5
```python
class Email:
    def bhejo(self, msg):
        print("Email:", msg)

class SMS:
    def bhejo(self, msg):
        print("SMS:", msg)

class WhatsApp:
    def bhejo(self, msg):
        print("WhatsApp:", msg)

for t in [Email(), SMS(), WhatsApp()]:
    t.bhejo("Kal chhutti hai")
```
Loop nahi badla. Sirf nayi class banayi aur list mein jodi. Yahi polymorphism ka fayda hai.
### Q24.6
Udaharan: "Chalo" bolo to cycle pedal se chalti hai, car petrol se, naav paani par. Hukum ek, tareeka alag.
### Q25.1
```python
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self):
        pass

class Square(Shape):
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side ** 2

print(Square(4).area())
```
### Q25.2
```python
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self):
        pass

try:
    Shape()
except TypeError:
    print("Abstract class ka object nahi banta")
```
### Q25.3
```python
from abc import ABC, abstractmethod

class Khiladi(ABC):
    @abstractmethod
    def khelo(self):
        pass

    def aaram(self):
        print("Aaram kar raha hoon")

class Bowler(Khiladi):
    def khelo(self):
        print("Ball daali")

class Batter(Khiladi):
    def khelo(self):
        print("Chhakka maara")

for k in [Bowler(), Batter()]:
    k.khelo()
    k.aaram()
```
### Q25.4
```python
class CoffeeMachine:
    def banao(self):
        self._paani_garam()
        self._coffee_daalo()
        print("Coffee taiyaar!")

    def _paani_garam(self):
        print("(paani garam)")

    def _coffee_daalo(self):
        print("(coffee daali)")

CoffeeMachine().banao()
```
### Q25.5
- **Abstraction:** mushkil kaam chhupao, simple button do (remote).
- **Encapsulation:** data ko andar safe rakho, check ke saath badalne do (gullak).
### Q25.6
```python
from abc import ABC, abstractmethod

class Report(ABC):
    @abstractmethod
    def data(self):
        pass

    def dikhao(self):
        for d in self.data():
            print("-", d)

class Marks(Report):
    def data(self):
        return ["Maths 90", "Hindi 85"]

class Khel(Report):
    def data(self):
        return ["Cricket", "Chess"]

Marks().dikhao()
Khel().dikhao()
```
### Q26.1
```python
class Book:
    def __init__(self, naam, pages):
        self.naam = naam
        self.pages = pages

    def __str__(self):
        return f"{self.naam} ({self.pages} pages)"

print(Book("Panchatantra", 120))
```
### Q26.2
```python
class Team:
    def __init__(self, players):
        self.players = players

    def __len__(self):
        return len(self.players)

print(len(Team(["Aman", "Riya", "Om"])))
```
### Q26.3
```python
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __add__(self, other):
        return Point(self.x + other.x, self.y + other.y)

    def __str__(self):
        return f"({self.x}, {self.y})"

print(Point(1, 2) + Point(3, 4))
```
### Q26.4
```python
class Student:
    def __init__(self, roll, naam):
        self.roll = roll
        self.naam = naam

    def __eq__(self, other):
        return self.roll == other.roll

print(Student(1, "Aman") == Student(1, "Aman Kumar"))
print(Student(1, "Aman") == Student(2, "Aman"))
```
### Q26.5
```python
class Student:
    def __init__(self, naam, marks):
        self.naam = naam
        self.marks = marks

    def __lt__(self, other):
        return self.marks < other.marks

    def __repr__(self):
        return f"{self.naam}:{self.marks}"

print(sorted([Student("Aman", 80), Student("Om", 60)]))
```
### Q26.6
```python
class Jodne_wala:
    def __init__(self, n):
        self.n = n

    def __call__(self, x):
        return self.n + x

paanch = Jodne_wala(5)
print(paanch(10))
```
### Q27.1
```python
class Circle:
    def __init__(self, radius):
        self.radius = radius

    @property
    def area(self):
        return 3.14 * self.radius ** 2

print(Circle(10).area)
```
### Q27.2
```python
class Person:
    def __init__(self, pehla, aakhri):
        self.pehla = pehla
        self.aakhri = aakhri

    @property
    def poora_naam(self):
        return f"{self.pehla} {self.aakhri}"

print(Person("Riya", "Sen").poora_naam)
```
### Q27.3
```python
class Product:
    def __init__(self, daam):
        self.daam = daam

    @property
    def daam(self):
        return self._daam

    @daam.setter
    def daam(self, value):
        if value < 0:
            raise ValueError("Daam minus mein nahi hota")
        self._daam = value

p = Product(50)
try:
    p.daam = -10
except ValueError as e:
    print(e)
print(p.daam)
```
### Q27.4
```python
class Temperature:
    def __init__(self, celsius):
        self.celsius = celsius

    @property
    def fahrenheit(self):
        return self.celsius * 9 / 5 + 32

print(Temperature(100).fahrenheit)
```
### Q27.5
`AttributeError` aati hai.
```python fail
class A:
    @property
    def x(self):
        return 5

A().x = 10
```
### Q27.6
```python
class Temperature:
    def __init__(self, celsius):
        self.celsius = celsius

    @property
    def fahrenheit(self):
        return self.celsius * 9 / 5 + 32

    @fahrenheit.setter
    def fahrenheit(self, f):
        self.celsius = (f - 32) * 5 / 9

t = Temperature(0)
t.fahrenheit = 212
print(t.celsius)
```
### Q28.1
```python
class Ganit:
    @staticmethod
    def jodo(a, b):
        return a + b

print(Ganit.jodo(3, 4))
```
### Q28.2
```python
class Pizza:
    def __init__(self, toppings):
        self.toppings = toppings

    @classmethod
    def margherita(cls):
        return cls(["cheese", "tamatar"])

print(Pizza.margherita().toppings)
```
### Q28.3
```python
class Date:
    def __init__(self, din, mahina, saal):
        self.din = din
        self.mahina = mahina
        self.saal = saal

    @classmethod
    def text_se(cls, text):
        din, mahina, saal = text.split("-")
        return cls(int(din), int(mahina), int(saal))

d = Date.text_se("15-08-2015")
print(d.din, d.mahina, d.saal)
```
### Q28.4
```python
class Car:
    wheels = 4

    @classmethod
    def wheels_badlo(cls, n):
        cls.wheels = n

a = Car()
b = Car()
Car.wheels_badlo(6)
print(a.wheels, b.wheels)
```
### Q28.5
- (a) normal method, `self` chahiye
- (b) `@staticmethod`, sirf helper
- (c) `@classmethod`, poori class ki baat
### Q28.6
`Monitor` ka object milta hai, kyunki `cls` wahi class hai jisse bulaya.
```python
class Student:
    def __init__(self, naam, umar):
        self.naam = naam
        self.umar = umar

    @classmethod
    def text_se(cls, text):
        naam, umar = text.split("-")
        return cls(naam, int(umar))

class Monitor(Student):
    pass

print(type(Monitor.text_se("Om-10")).__name__)
```
### Q29.1
```python
from dataclasses import dataclass

@dataclass
class Book:
    naam: str
    pages: int

print(Book("Panchatantra", 120))
```
### Q29.2
```python
from dataclasses import dataclass

@dataclass
class Point:
    x: int
    y: int

print(Point(1, 2) == Point(1, 2))
```
### Q29.3
```python
from dataclasses import dataclass

@dataclass
class Item:
    naam: str
    daam: float
    kitne: int = 1

    def total(self):
        return self.daam * self.kitne

print(Item("Pen", 10, 3).total())
print(Item("Copy", 40).total())
```
### Q29.4
Object pakka ho jaata hai, tuple jaisa. Badalne par error aata hai.
```python fail
from dataclasses import dataclass

@dataclass(frozen=True)
class Point:
    x: int

p = Point(1)
p.x = 5
```
### Q29.5
```python
from dataclasses import dataclass, field

@dataclass
class Cart:
    items: list = field(default_factory=list)

a = Cart()
b = Cart()
a.items.append("Pen")
print(a, b)
```
### Q29.6
```python
from dataclasses import dataclass

@dataclass(order=True)
class Player:
    score: int
    naam: str

print(sorted([Player(50, "Aman"), Player(20, "Om")]))
```
`order=True` pehle `score` dekhta hai, kyunki woh pehle likha hai.
### R5.1
- **Class:** naksha.
- **Object:** nakshe se bani asli cheez.
- **Encapsulation:** data andar safe, methods se badlo.
- **Inheritance:** parent ki cheezein child ko.
- **Polymorphism:** ek hukum, sabka apna tareeka.
- **Abstraction:** simple button, andar ka kaam chhupa hua.
### R5.2
```python
class A:
    def hi(self):
        print("A")

class B(A):
    def hi(self):
        super().hi()
        print("B")

B().hi()
```
### R5.3
`self.rang = rang` hona chahiye. Abhi `AttributeError` aayega.
```python
class Pen:
    def __init__(self, rang):
        self.rang = rang

print(Pen("neela").rang)
```
### R5.4
```python
class Playlist:
    def __init__(self):
        self.gaane = []

    def jodo(self, gaana):
        self.gaane.append(gaana)

    def __len__(self):
        return len(self.gaane)

    def __str__(self):
        return "Gaane: " + ", ".join(self.gaane)

p = Playlist()
p.jodo("Vande Mataram")
p.jodo("Lakdi ki Kathi")
print(len(p))
print(p)
```
`", ".join(list)` list ko comma se jodkar ek text banata hai.
### R5.5
```python
from abc import ABC, abstractmethod

class Animal(ABC):
    @abstractmethod
    def bolo(self):
        pass

class Dog(Animal):
    def bolo(self):
        print("Bhau")

class Cat(Animal):
    def bolo(self):
        print("Meow")

for a in [Dog(), Cat()]:
    a.bolo()
```
Teen baatein: abstraction (niyam), inheritance (Animal se bana), polymorphism (`bolo` sabka alag).
### R5.6
```python
class Rectangle:
    def __init__(self, lambai, chaudai):
        self.lambai = lambai
        self.chaudai = chaudai

    @staticmethod
    def _check(value):
        if value <= 0:
            raise ValueError("0 se bada hona chahiye")
        return value

    @property
    def lambai(self):
        return self._lambai

    @lambai.setter
    def lambai(self, value):
        self._lambai = self._check(value)

    @property
    def chaudai(self):
        return self._chaudai

    @chaudai.setter
    def chaudai(self, value):
        self._chaudai = self._check(value)

    @property
    def area(self):
        return self.lambai * self.chaudai

    @classmethod
    def square(cls, side):
        return cls(side, side)

print(Rectangle(5, 3).area)
print(Rectangle.square(4).area)
try:
    Rectangle(5, -1)
except ValueError as e:
    print(e)
```
### P5
```python
from abc import ABC, abstractmethod

class Account(ABC):
    prakar = "Account"
    agla_number = 1

    def __init__(self, naam, balance=0):
        self.naam = naam
        self._balance = balance
        self.number = Account.agla_number
        Account.agla_number += 1

    @property
    def balance(self):
        return self._balance

    @staticmethod
    def _check(rakam):
        if rakam <= 0:
            raise ValueError("Rakam 0 se badi honi chahiye")

    def jama(self, rakam):
        self._check(rakam)
        self._balance += rakam

    @abstractmethod
    def nikalo(self, rakam):
        pass

    def __str__(self):
        return (f"{self.prakar}[{self.number}] "
                f"{self.naam}: Rs {self.balance}")

class SavingAccount(Account):
    prakar = "Saving"

    def nikalo(self, rakam):
        self._check(rakam)
        if rakam > self._balance:
            raise ValueError("Itne paise nahi hain")
        self._balance -= rakam

    def byaaj(self):
        self._balance += self._balance * 5 / 100

class CurrentAccount(Account):
    prakar = "Current"
    limit = 1000

    def nikalo(self, rakam):
        self._check(rakam)
        if self._balance - rakam < -self.limit:
            raise ValueError("Limit khatam")
        self._balance -= rakam

class Bank:
    def __init__(self):
        self.accounts = []

    def jodo(self, account):
        self.accounts.append(account)
        return account

    def kul(self):
        return sum([a.balance for a in self.accounts])

bank = Bank()
aman = bank.jodo(SavingAccount("Aman", 1000))
riya = bank.jodo(CurrentAccount("Riya", 500))
print(aman)
print(riya)

aman.byaaj()
print(aman)
riya.nikalo(800)
print("Riya ne Rs 800 nikale")
print(riya)

for kaam in [lambda: aman.nikalo(5000), lambda: aman.jama(-5)]:
    try:
        kaam()
    except ValueError as e:
        print("Mana:", e)

print("Bank mein kul paise: Rs", bank.kul())
```
**Extra challenge:** Pehle `nikalo`, phir `jama`. Dono mein se `nikalo` hi mana kar sakta hai, aur woh pehle hai. Isliye mana hone par `jama` chalta hi nahi:
```python norun
def transfer(kisse, kisko, rakam):
    kisse.nikalo(rakam)     # yahan error aaya to agli line nahi chalegi
    kisko.jama(rakam)
```
