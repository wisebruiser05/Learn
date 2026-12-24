# Part 5: OOP (Object Oriented Programming)

## 19. Class aur Object

### Kahani
Cookie cutter dekha hai? Cutter ek hota hai, usse kai cookies banti hain. Kisi cookie par chocolate lagao, kisi par cherry. Cutter ko kha nahi sakte, cookie ko kha sakte ho.

- Cutter = **Class**
- Cookie = **Object**

### Matlab kya hai
- **Class** = naksha (design). Batata hai cheez kaisi hogi.
- **Object** = us nakshe se bani asli cheez.
- **Attribute** = object ki jaankari, jaise naam, rang.
- **Method** = object ka kaam, jaise bhaukna, chalna.
- **OOP** = program ko objects mein baant kar likhna.

### Code
```python
class Dog:
    def bhauko(self):
        print("Bhau bhau!")

tommy = Dog()
moti = Dog()

tommy.naam = "Tommy"
moti.naam = "Moti"

print(tommy.naam)
print(moti.naam)
tommy.bhauko()
print(type(tommy).__name__)
print(tommy is moti)
```

### Line by line
- `class Dog:` naksha banaya. Class ka naam **bade akshar** se shuru karte hain.
- `def bhauko(self):` class ke andar ka function, yaani method. `self` agle chapter mein samjhenge.
- `Dog()` naksha se ek asli dog banaya. `()` lagana zaroori hai.
- `tommy.naam = "Tommy"` is dog ko naam diya. `.` ka matlab "iska".
- `tommy is moti` poochhta hai "kya yeh ek hi cheez hai?" Nahi, dono alag hain.

### Galti mat karna
`Dog` aur `Dog()` alag hain. `Dog` naksha hai, `Dog()` asli dog. Bracket bhoole to object nahi banega.

```python fail
class Dog:
    def bhauko(self):
        print("Bhau bhau!")

tommy = Dog        # () bhool gaye
tommy.bhauko()
```

### Yaad rakho
Class = cookie cutter. Object = cookie. Ek class se kitne bhi objects.

### Practice
Q19.1 In mein class kaunsi aur object kaunsa: `Car`, `meri laal Maruti`, `Student`, `Riya`?
Q19.2 `Cat` class banao jisme `bolo` method `Meow!` dikhaye. Do cats banao aur dono se bulwao.
Q19.3 `Phone` class banao. Ek object ko `brand` aur `rang` attributes do aur dikhao.
Q19.4 `Fan` class banao jisme `on` aur `off` do methods hon.
Q19.5 Ek class se 3 objects banakar list mein rakho aur loop se sabka method chalao.
Q19.6 Apne ghar ki koi 3 cheezein socho. Har ek ke 2 attributes aur 2 methods likho (code nahi, sirf copy mein).

## 20. __init__ aur self

### Kahani
Naye bachche ka admission hota hai to form bharte hain: naam, class, roll number. Bina form ke admission nahi. **`__init__`** wahi admission form hai. Object bante hi apne aap chalta hai.

Aur **`self`**? Teacher kehti hain "**apna** naam likho." Aman apna naam likhta hai, Riya apna. `self` matlab "apna", yaani jis object ki baat ho rahi hai.

### Matlab kya hai
- `__init__` = object bante hi chalne wala method. Isme shuru ki values set karte hain.
- `self` = yeh wala object.
- `self.naam` = is object ka apna naam.
- `__init__` mein dono taraf do-do underscore hain.

### Code
```python
class Student:
    def __init__(self, naam, marks):
        self.naam = naam
        self.marks = marks

    def batao(self):
        print(f"Main {self.naam} hoon, marks {self.marks}")

    def pass_hua(self):
        return self.marks >= 33

aman = Student("Aman", 80)
om = Student("Om", 20)

aman.batao()
om.batao()
print(aman.pass_hua(), om.pass_hua())

Student.batao(aman)
```

### Line by line
- `Student("Aman", 80)` likhte hi `__init__` chala. `naam` mein `"Aman"`, `marks` mein `80`.
- `self.naam = naam`: **right** wala form se aaya. **Left** wala object mein save hua.
- `aman.batao()` mein `self` hai `aman`. `om.batao()` mein `self` hai `om`.
- Aakhri line raaz kholti hai: `aman.batao()` asal mein `Student.batao(aman)` hai. Isliye `self` hum khud nahi dete, Python deta hai.

### Galti mat karna
Method mein `self` likhna mat bhoolo.

```python fail
class Student:
    def batao():
        print("Hi")

Student().batao()
```

Error kehta hai "1 value aayi par jagah 0 ki hai". Woh 1 value `self` thi!

### Yaad rakho
`__init__` = admission form. `self` = "apna".

### Practice
Q20.1 `Book` class banao: `naam` aur `pages`. Ek object banakar dono dikhao.
Q20.2 `Rectangle` class banao: `lambai`, `chaudai`. `area()` method jawab return kare.
Q20.3 `Student` mein `shehar` jodo jiska default `"Jaipur"` ho.
Q20.4 `Circle` class banao: `radius`. `area()` nikalo. Pi ke liye `3.14` lo.
Q20.5 Galti dhoondo: `__init__(self, naam)` ke andar sirf `naam = naam` likha hai. `print(obj.naam)` par kya hoga?
Q20.6 `Mobile` class banao: `battery` 100 se shuru. `game_khelo()` 20 kam kare, `charge()` wapas 100 kare.
Q20.7 3 `Student` objects ki list mein se sabse zyada marks wale ka naam dikhao.

## 21. Class variable aur instance variable

### Kahani
Class ke har bachche ki apni pencil hai. Par blackboard sabka ek hi hai. Blackboard par kuch likho to sabko dikhega.

### Matlab kya hai
- **Instance variable** = har object ka apna. `self.naam` (pencil).
- **Class variable** = sab objects ka common. Class ke andar, method ke bahar likhte hain (blackboard).
- **Instance** object ka hi doosra naam hai.

### Code
```python
class Student:
    school = "Sunrise"
    ginti = 0

    def __init__(self, naam):
        self.naam = naam
        Student.ginti += 1

a = Student("Aman")
b = Student("Riya")

print(a.naam, a.school)
print(b.naam, b.school)
print("Kul bachche:", Student.ginti)

Student.school = "Moonlight"
print(a.school, b.school)
```

### Line by line
- `school` ek hi baar bana, dono use kar rahe hain.
- Har naye object par `ginti` 1 badhti hai.
- `Student.school` badla to dono ka school badal gaya.

### Galti mat karna
`a.school = "..."` likhne se blackboard nahi badalta. Sirf `a` ki apni nayi copy banti hai.

```python
class Student:
    school = "Sunrise"

a = Student()
b = Student()
a.school = "Star"
print(a.school, b.school)
```

Aur class variable mein list mat rakho, jab tak sach mein sabke liye common list na chahiye.

### Yaad rakho
`self.x` = meri pencil. `ClassName.x` = sabka blackboard.

### Practice
Q21.1 `Car` class banao jisme sab cars ke `wheels = 4` common hon aur `rang` alag-alag ho.
Q21.2 `Dog` class banao jo ginti rakhe ki kitne dogs bane.
Q21.3 `Player` class mein `team = "India"` common rakho. Team ka naam badalkar dikhao ki sabka badla.
Q21.4 Output batao: `class A: x = 1`, phir `p = A()`, `q = A()`, `p.x = 5`. `print(p.x, q.x, A.x)` kya dega?
Q21.5 `Bag` class mein `cheezein = []` class variable hai. Do bags mein cheezein daalo to kya gadbad hogi? Theek karo.
Q21.6 `Ticket` class banao jo har naye ticket ko apne aap number de: 1, 2, 3...

## 22. Encapsulation: andar ki cheez andar

### Kahani
Gullak (piggy bank) mein paise daalne ka ek chhota chhed hai. Haath daal kar paise nahi nikaal sakte. Isse paise safe rehte hain. **Encapsulation** wahi gullak hai.

### Matlab kya hai
- **Encapsulation** = data aur uske kaam ek saath rakhna, aur data ko seedha chhedne se bachana.
- `_naam` (ek underscore) = "andar ki cheez hai, please mat chhedo". Yeh sirf ek ishaara hai.
- `__naam` (do underscore) = Python naam badal deta hai, to galti se chhedna mushkil ho jaata hai.
- Data badalne ke liye **methods** do, jinme check laga ho.

### Code
```python
class Gullak:
    def __init__(self):
        self.__paise = 0

    def daalo(self, kitne):
        if kitne <= 0:
            print("Galat rakam!")
            return
        self.__paise += kitne

    def kitne_hain(self):
        return self.__paise

g = Gullak()
g.daalo(50)
g.daalo(-10)
g.daalo(20)
print(g.kitne_hain())
```

### Line by line
- `self.__paise` andar ki cheez hai.
- `daalo` pehle check karta hai, phir jodta hai. `-10` ko mana kar diya.
- `kitne_hain` sirf dikhata hai, badalne nahi deta.

### Galti mat karna
Bahar se `__paise` seedha nahi milta.

```python fail
class Gullak:
    def __init__(self):
        self.__paise = 0

g = Gullak()
print(g.__paise)
```

Yeh pakka taala nahi hai. Python ne naam `_Gullak__paise` kar diya hai, jaan-boojhkar koi pahunch sakta hai. Yeh galti se bachata hai, chor se nahi.

### Yaad rakho
Data andar rakho, badalne ka darwaza (method) check ke saath do.

### Practice
Q22.1 `Umar` class banao jisme `set_umar` sirf 0 se 120 tak ki umar maane.
Q22.2 `Tank` class banao: paani 0 se 100 ke beech hi rahe. `bharo` aur `nikalo` methods do.
Q22.3 `Password` class banao: password andar chhupa ho, `check(p)` sirf `True`/`False` bataye.
Q22.4 `_naam` aur `__naam` mein kya fark hai?
Q22.5 `Score` class banao jisme score sirf badh sakta ho, kam nahi.
Q22.6 `Gullak` mein `todo()` method jodo jo saare paise return kare aur gullak khaali kar de.

## 23. Inheritance aur super()

### Kahani
Papa se tumhe aankhon ka rang mila, dance tumne khud seekha. Kuch cheezein **virasat** mein milti hain, kuch apni hoti hain. **Inheritance** yahi hai.

### Matlab kya hai
- **Inheritance** = ek class doosri class ki cheezein le leti hai.
- **Parent class** = jisse milta hai. **Child class** = jisko milta hai.
- Likhte hain: `class Child(Parent):`
- **Overriding** = child parent ka method apne tareeke se dobara likhta hai.
- `super()` = "parent wala chalao".

### Code
```python
class Animal:
    def __init__(self, naam):
        self.naam = naam

    def khao(self):
        print(f"{self.naam} khaana kha raha hai")

    def bolo(self):
        print("...")

class Dog(Animal):
    def __init__(self, naam, nasl):
        super().__init__(naam)
        self.nasl = nasl

    def bolo(self):
        print(f"{self.naam}: Bhau!")

d = Dog("Tommy", "Labrador")
d.khao()
d.bolo()
print(d.nasl)
print(isinstance(d, Animal))
```

### Line by line
- `class Dog(Animal):` Dog ko Animal ki sab cheezein mil gayi.
- `khao` Dog mein likha hi nahi, phir bhi chala. Parent se mila.
- `bolo` Dog ne apna likha, to apna chala. Yeh overriding hai.
- `super().__init__(naam)` ne parent ka form bharwaya, naam dobara set nahi karna pada.
- `isinstance(d, Animal)` poochhta hai "kya d ek Animal hai?" Haan, har dog ek animal hai.

### Galti mat karna
Child mein `__init__` likha aur `super().__init__` bhool gaye, to parent ki cheezein set nahi hongi.

```python fail
class Animal:
    def __init__(self, naam):
        self.naam = naam

class Dog(Animal):
    def __init__(self, naam, nasl):
        self.nasl = nasl

print(Dog("Tommy", "Lab").naam)
```

### Yaad rakho
"**Hai**" wala rishta ho to inheritance: Dog ek Animal **hai**. Car mein Engine **hota hai**, isliye wahan Engine ko Car ke andar attribute banao.

### Practice
Q23.1 `Gaadi` parent (`chalo` method) aur `Car` child (`horn` method) banao. Car se dono chalao.
Q23.2 `Bird` mein `udo` method `Ud raha hoon` dikhaye. `Penguin` child mein override karke `Main tair sakta hoon` dikhao.
Q23.3 `Person(naam)` aur `Teacher(naam, subject)` banao. `super()` use karo.
Q23.4 `Student` ka `batao` method parent ka `batao` bhi chalaye aur apni ek line bhi jode.
Q23.5 `Dada`, `Papa`, `Beta` ki 3 level ki inheritance banao. Beta mein teeno ke methods chalao.
Q23.6 Batao inheritance theek hai ya nahi: Cat-Animal, Ghar-Kamra, Truck-Gaadi, Phone-Battery.
Q23.7 `Employee(naam, salary)` aur `Manager` banao. Manager ka `bonus()` salary ka 20% ho, Employee ka 10%.

## 24. Polymorphism: ek naam, alag kaam

### Kahani
Teacher ne kaha "Khelo!" Aman cricket khelne laga, Riya chess. Hukum ek, kaam sabka alag. **Polymorphism** yahi hai.

### Matlab kya hai
- **Polymorphism** = ek hi method ka naam, har object apne tareeke se kare.
- Poly = kai, morph = roop.
- Isse lamba `if type hai Dog... elif type hai Cat...` nahi likhna padta.

### Code
```python
class Circle:
    def __init__(self, r):
        self.r = r

    def area(self):
        return 3.14 * self.r * self.r

class Square:
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side * self.side

shapes = [Circle(2), Square(3)]
for s in shapes:
    print(type(s).__name__, s.area())

print(len("hello"), len([1, 2, 3]))
```

### Line by line
- Dono classes mein `area` hai, par formula alag.
- Loop ko fark nahi padta kaunsa shape hai. Woh bas bolta hai `s.area()`.
- `len` bhi aisa hi hai: text par akshar ginta hai, list par cheezein.
- Dono ka parent common nahi tha, phir bhi chala. Python sirf dekhta hai ki method hai ya nahi. Isse **duck typing** kehte hain: "Quack kare to duck maan lo."

### Galti mat karna
Method ka naam har class mein same rakho. Ek mein `area`, doosre mein `get_area` likhoge to loop toot jayega.

### Yaad rakho
Hukum ek, har object ka jawab apna.

### Practice
Q24.1 `Dog`, `Cat`, `Cow` banao, sabme `bolo` ho. Loop se sabko bulwao.
Q24.2 `Triangle(base, height)` banao aur use upar wali `shapes` list mein jodo. Area = 0.5 x base x height.
Q24.3 `Card` aur `Cash` classes banao, dono mein `pay(rupaye)`. Ek function `bill_do(tareeka, rupaye)` dono ke saath chale.
Q24.4 `shapes` ke sab areas ka jod nikalo.
Q24.5 `Email`, `SMS` classes mein `bhejo(msg)` banao. Ek message sabse bhejo. Phir `WhatsApp` jodo. Kya loop badalna pada?
Q24.6 Polymorphism ka ek example apni zindagi se likho.

## 25. Abstraction: button dabao, andar mat dekho

### Kahani
TV remote ka button dabate ho, channel badal jaata hai. Andar ki wire tumhe nahi dekhni. **Abstraction** matlab zaroori cheez dikhao, mushkil cheez chhupao.

Principal ne niyam banaya: "Har teacher ko attendance **leni hi hai**." Kaise leni hai, teacher jaane. **Abstract class** aise niyam banati hai.

### Matlab kya hai
- **Abstraction** = simple button do, andar ka kaam chhupao.
- **Abstract class** = sirf niyam batati hai. Iska object nahi banta.
- `@abstractmethod` = har child ko yeh method likhna hi padega.
- `ABC` = Python ka tool abstract class banane ke liye (Abstract Base Class).

`@` wali line ko **decorator** kehte hain. Abhi bas aise hi likho. Part 6 mein isi ka raaz khulega.

### Code
```python
from abc import ABC, abstractmethod

class Payment(ABC):
    @abstractmethod
    def pay(self, rupaye):
        pass

    def receipt(self, rupaye):
        print(f"Receipt: Rs {rupaye}")

class UPI(Payment):
    def pay(self, rupaye):
        print(f"UPI se Rs {rupaye} diye")
        self.receipt(rupaye)

UPI().pay(100)
```

### Line by line
- `Payment(ABC)` niyam wali class hai.
- `@abstractmethod` ne kaha "pay likhna zaroori hai".
- `pass` matlab "yahan abhi kuch nahi".
- `receipt` normal method hai, child ko bana-banaya mila.
- `UPI` ne `pay` likha, isliye uska object ban gaya.

### Galti mat karna
Niyam nahi maana to object nahi banega.

```python fail
from abc import ABC, abstractmethod

class Payment(ABC):
    @abstractmethod
    def pay(self, rupaye):
        pass

class Card(Payment):
    def hello(self):
        print("Hi")

Card()
```

### Yaad rakho
Abstract class = niyam ki list. Child ne niyam poora kiya, tabhi object banega.

### Practice
Q25.1 Abstract `Shape` banao jisme `area` zaroori ho. `Square` se use poora karo.
Q25.2 `Shape()` ka seedha object banane ki koshish karo aur error pakdo.
Q25.3 Abstract `Khiladi` mein `khelo` zaroori ho aur `aaram` normal method ho. Do khiladi banao.
Q25.4 `CoffeeMachine` banao: bahar sirf `banao()` ho, andar `_paani_garam()`, `_coffee_daalo()` chhupe hon.
Q25.5 Abstraction aur encapsulation mein kya fark hai? Do lines mein likho.
Q25.6 Abstract `Report` mein `data()` zaroori ho aur `dikhao()` us data ko print kare. Do reports banao.

## 26. Special methods: __str__ aur dost

### Kahani
Jab tum `+` dabate ho, calculator jodta hai. Kya do gullak ko bhi `+` se jod sakte hain? Haan, agar tum Python ko sikha do kaise.

### Matlab kya hai
- **Special methods** ke dono taraf `__` hota hai. Inhe **dunder** (double underscore) bhi kehte hain.
- Inhe tum seedha nahi bulate. Python khud sahi waqt par bulata hai.

| Tum likhte ho | Python chalata hai |
|---|---|
| `print(obj)` | `obj.__str__()` |
| list ke andar dikhana | `obj.__repr__()` |
| `a + b` | `a.__add__(b)` |
| `a == b` | `a.__eq__(b)` |
| `a < b` | `a.__lt__(b)` |
| `len(obj)` | `obj.__len__()` |
| `obj()` | `obj.__call__()` |

### Code
```python
class Gullak:
    def __init__(self, paise):
        self.paise = paise

    def __str__(self):
        return f"Gullak mein Rs {self.paise}"

    def __repr__(self):
        return f"Gullak({self.paise})"

    def __add__(self, other):
        return Gullak(self.paise + other.paise)

    def __eq__(self, other):
        return self.paise == other.paise

a = Gullak(50)
b = Gullak(30)
print(a)
print([a, b])
print(a + b)
print(a == Gullak(50))

class Ghanti:
    def __call__(self):
        print("Tring tring!")

g = Ghanti()
g()
```

### Line by line
- `__str__` insaan ke padhne ke liye sundar text deta hai.
- `__repr__` programmer ke liye saaf text deta hai.
- `__add__` mein `self` left wala hai, `other` right wala.
- `__call__` se object ko function ki tarah `()` lagakar chala sakte hain. Yeh Chapter 36 mein kaam aayega.

### Galti mat karna
`__str__` ko text **return** karna hota hai, `print` nahi.

```python fail
class Pen:
    def __str__(self):
        print("Neela pen")

print(Pen())
```

### Yaad rakho
Dunder method = Python ke nishaan (`+`, `==`, `print`) ko apni class sikhana.

### Practice
Q26.1 `Book` mein `__str__` jodo taaki `print(book)` se `Panchatantra (120 pages)` aaye.
Q26.2 `Team` class mein `__len__` jodo jo players ki ginti de.
Q26.3 `Point(x, y)` banao. `+` se do points jud jaayein.
Q26.4 `Student` mein `__eq__` jodo: roll number same to student same.
Q26.5 `Student` mein `__lt__` jodo taaki `sorted(students)` marks ke hisaab se lagaye.
Q26.6 `Jodne_wala(5)` object banao. `obj(10)` karne par 15 mile.

## 27. @property: method jo attribute jaisa dikhe

### Kahani
Ghar ke gate par guard hai. Mehmaan ko lagta hai woh seedha andar gaya, par guard ne check kiya tha. **`@property`** wahi guard hai.

### Matlab kya hai
- `@property` se method ko **bina `()`** ke chala sakte hain.
- `@naam.setter` value rakhte waqt check karta hai.
- Bahar se simple dikhta hai, andar check chalta hai.

### Code
```python
class Student:
    def __init__(self, naam, marks):
        self.naam = naam
        self.marks = marks

    @property
    def marks(self):
        return self._marks

    @marks.setter
    def marks(self, value):
        if value < 0 or value > 100:
            raise ValueError("Marks 0 se 100 ke beech hon")
        self._marks = value

    @property
    def grade(self):
        return "Pass" if self.marks >= 33 else "Fail"

s = Student("Aman", 80)
print(s.marks, s.grade)
s.marks = 20
print(s.marks, s.grade)
try:
    s.marks = 500
except ValueError as e:
    print("Roka:", e)
```

### Line by line
- `s.marks` ne upar wala method chalaya, bina `()` ke.
- `s.marks = 20` ne setter chalaya. Check hua, phir save hua.
- `__init__` mein `self.marks = marks` bhi setter se guzarta hai.
- Asli value `_marks` mein rehti hai.
- `"Pass" if ... else "Fail"` ek line ka if-else hai.
- `grade` ka setter nahi hai, isliye use bahar se badal nahi sakte.

### Galti mat karna
Setter ke andar `self.marks = value` mat likho. Woh phir setter ko bulayega, phir setter ko... kabhi khatam nahi hoga (`RecursionError`). Underscore wala `self._marks` likho.

### Yaad rakho
`@property` = padhne ka guard. `@x.setter` = badalne ka guard.

### Practice
Q27.1 `Circle(radius)` mein `area` ko property banao.
Q27.2 `Person(pehla, aakhri)` mein `poora_naam` property banao.
Q27.3 `Product` ka `daam` kabhi minus mein na ja sake.
Q27.4 `Temperature` mein `celsius` rakho aur `fahrenheit` property banao.
Q27.5 Property jiska setter nahi hai, use badalne par kaunsi error aati hai? Karke dekho.
Q27.6 `Temperature` mein `fahrenheit` ka setter bhi jodo jo `celsius` badal de.

## 28. @classmethod aur @staticmethod

### Kahani
School mein teen tarah ke kaam hote hain:

- "Aman, **apna** naam batao": ek bachche ka kaam (normal method).
- "Is **school** mein kitne bachche hain?": poore school ka kaam (class method).
- "2 + 2 kitna?": kisi se bhi poochh lo, school se matlab nahi (static method).

### Matlab kya hai
| Tareeka | Pehli cheez | Kab |
|---|---|---|
| normal method | `self` (object) | object ki baat |
| `@classmethod` | `cls` (class) | poori class ki baat, ya naya object banane ka doosra tareeka |
| `@staticmethod` | kuch nahi | sirf madad wala function |

### Code
```python
class Student:
    ginti = 0

    def __init__(self, naam, umar):
        self.naam = naam
        self.umar = umar
        Student.ginti += 1

    @classmethod
    def text_se(cls, text):
        naam, umar = text.split("-")
        return cls(naam, int(umar))

    @classmethod
    def kitne(cls):
        return cls.ginti

    @staticmethod
    def sahi_umar(umar):
        return 3 <= umar <= 20

a = Student("Aman", 10)
b = Student.text_se("Riya-11")
print(b.naam, b.umar)
print(Student.kitne())
print(Student.sahi_umar(50))
```

### Line by line
- `cls` matlab "yeh class", jaise `self` matlab "yeh object".
- `Student.text_se("Riya-11")` text todkar naya object banata hai. `cls(...)` yahan `Student(...)` hai.
- `sahi_umar` ko na `self` chahiye, na `cls`.
- `3 <= umar <= 20` dono taraf ek saath check karta hai.

### Galti mat karna
`@staticmethod` ke andar `self` use nahi kar sakte. Object ki value chahiye to normal method banao.

### Yaad rakho
`self` = ek bachcha. `cls` = poora school. static = bas ek helper.

### Practice
Q28.1 `Ganit` class mein static method `jodo(a, b)` banao.
Q28.2 `Pizza(toppings)` mein classmethod `margherita()` banao jo bana-banaya pizza de.
Q28.3 `Date(din, mahina, saal)` mein classmethod `text_se("15-08-2015")` banao.
Q28.4 `Car` mein classmethod `wheels_badlo(n)` banao jo sab cars ke wheels badle.
Q28.5 Batao kaunsa method: (a) object ka naam dikhana, (b) email sahi hai ya nahi check karna, (c) kitne objects bane.
Q28.6 `Student` ki child `Monitor` banao. `Monitor.text_se("Om-10")` kis class ka object deta hai? Kyun?

## 29. Dataclass: kam likho

### Kahani
Har baar admission form haath se banana thakaane wala hai. Chhapa hua form mil jaye to bas bharna hai. **Dataclass** chhapa hua form hai.

### Matlab kya hai
- `@dataclass` tumhare liye `__init__`, `__repr__` aur `__eq__` khud likh deta hai.
- Tum sirf naam aur type likhte ho: `naam: str`.
- `naam: str` ko **type hint** kehte hain: "yahan text aayega". Chapter 40 mein aur padhenge.

### Code
```python
from dataclasses import dataclass, field

@dataclass
class Student:
    naam: str
    marks: int = 0
    khel: list = field(default_factory=list)

    def pass_hua(self):
        return self.marks >= 33

a = Student("Aman", 80)
b = Student("Aman", 80)
print(a)
print(a == b)
print(a.pass_hua())
a.khel.append("cricket")
print(a.khel, b.khel)
```

### Line by line
- `__init__` nahi likha, phir bhi `Student("Aman", 80)` chala.
- `print(a)` sundar dikha, kyunki `__repr__` bana hua mila.
- `a == b` ne values compare ki.
- `field(default_factory=list)` har object ko **nayi** khaali list deta hai.

### Galti mat karna
Seedha `khel: list = []` nahi likh sakte. Python mana kar deta hai.

```python fail
from dataclasses import dataclass

@dataclass
class Student:
    khel: list = []
```

### Yaad rakho
Class mein zyada data aur kam kaam ho to `@dataclass`.

### Practice
Q29.1 `Book(naam, pages)` dataclass banao aur print karo.
Q29.2 `Point(x, y)` dataclass banao aur do barabar points compare karo.
Q29.3 `Item(naam, daam, kitne=1)` mein `total()` method banao.
Q29.4 `@dataclass(frozen=True)` lagao aur value badalne ki koshish karo. Kya hota hai?
Q29.5 `Cart` dataclass banao jisme `items` list ho. Do carts ki list alag rahe.
Q29.6 `@dataclass(order=True)` se `Player(score, naam)` ki list ko `sorted` karo.

## Revision Test 5
R5.1 Apne shabdon mein ek-ek line: class, object, encapsulation, inheritance, polymorphism, abstraction.
R5.2 Output batao: `class A:` mein `hi` method `A` print karta hai, `class B(A):` mein `hi` pehle `super().hi()` chalata hai phir `B` print karta hai. `B().hi()` kya dega?
R5.3 Galti dhoondo: `class Pen: def __init__(self, rang): rang = rang` ke baad `Pen("neela").rang`
R5.4 `Playlist` class banao: gaane jodna, `len(playlist)`, aur `print(playlist)` se gaane dikhna.
R5.5 Abstract `Animal` (zaroori `bolo`) se `Dog` aur `Cat` banao aur loop se bulwao. Isme OOP ki kaunsi teen baatein use hui?
R5.6 `Rectangle` banao: `lambai` aur `chaudai` hamesha 0 se bade hon (`property`), `area` property, aur classmethod `square(side)`.

## Project 5: Bank Account System

**Goal:** Ek chhota bank banao. Isme poore Part 5 ki baatein lagengi.

**Aisa dikhna chahiye:**

```text
Saving[1] Aman: Rs 1000
Current[2] Riya: Rs 500
Saving[1] Aman: Rs 1050.0
Riya ne Rs 800 nikale
Current[2] Riya: Rs -300
Mana: Itne paise nahi hain
Mana: Rakam 0 se badi honi chahiye
Bank mein kul paise: Rs 750.0
```

**Steps:**

1. Abstract class `Account`: `naam`, `_balance`, aur apne aap milne wala account number.
2. `balance` ko property banao, jise bahar se badal na sakein.
3. `jama(rakam)`: 0 ya kam ho to `ValueError`.
4. `nikalo(rakam)` ko abstract banao, kyunki har account ka niyam alag hai.
5. `SavingAccount`: balance se zyada nahi nikal sakta. `byaaj()` 5% jodta hai.
6. `CurrentAccount`: Rs 1000 tak minus mein ja sakta hai.
7. `Bank` class: accounts ki list rakhe aur kul paise bataye.
8. `__str__` se account sundar dikhao.

**Extra challenge:** Ek account se doosre mein paise bhejne ka `transfer` banao. Beech mein error aaye to paise gayab nahi hone chahiye.
