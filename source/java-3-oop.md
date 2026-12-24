# Part 3: OOP, Java ka dil

## 13. Class aur Object

### Kahani
**Biscuit ka saancha** ek hai, usse sau biscuit bante hain. Saancha khaya nahi jaata, biscuit khaya jaata hai. Har biscuit alag: ek par chocolate, ek par jam. **Class** saancha hai, **object** biscuit.

### Matlab kya hai
- **Class** = naksha: kya-kya hoga (fields) aur kya karega (methods).
- **Object** = us nakshe se bani asli cheez. `new` se banta hai.
- **Field** = object ki apni jaankari. **Method** = object ka kaam.
- **Reference** = object ka pata. Variable mein pata rehta hai, object nahi.

### Code
```java
class Kutta {
    String naam;
    int umar;

    void bhaunko() {
        IO.println(naam + ": Bhau!");
    }

    int insaanUmar() {
        return umar * 7;
    }
}

void main() {
    Kutta a = new Kutta();
    a.naam = "Sheru";
    a.umar = 3;

    Kutta b = new Kutta();
    b.naam = "Moti";

    a.bhaunko();
    b.bhaunko();
    IO.println(a.insaanUmar() + " " + b.insaanUmar());

    Kutta c = a;              // naya kutta nahi, wahi pata
    c.naam = "Sher Khan";
    IO.println(a.naam + " " + (a == c));
}
```

### Line by line
- `new Kutta()` ne naya object banaya aur uska pata `a` mein rakha.
- `a.naam` = "a wale kutte ka naam". Dot matlab "ka".
- `b.umar` humne nahi di, to apne aap `0`. String hoti to `null`.
- `c = a` se do naam, **ek hi** kutta. Isliye `a.naam` bhi badal gaya.

### Galti mat karna
`Kutta d;` likhne se kutta nahi bana, sirf khaali naam bana. `new` zaroori hai. Class ka naam **bade** akshar se: `Kutta`, `BankAccount`. Variable chhote se: `meraKutta`.

### Yaad rakho
Class saancha, object biscuit, variable sirf pata.

### Practice
Q13.1 `Pen` class banao: rang, daam, aur `likho(String)` method.
Q13.2 `Rectangle` class: `area()` aur `perimeter()`.
Q13.3 3 `Kutta` objects ek array mein rakho aur sabse bade ka naam batao.
Q13.4 `Light` class: `on` field, `dabao()` jo on ko off aur off ko on kare.
Q13.5 Output socho: `Pen p = new Pen(); Pen q = p; q.rang = "laal";` ab `p.rang`?
Q13.6 Apne ghar ki 3 cheezon ke fields aur methods likho (code nahi).

## 14. Constructor aur this

### Kahani
Naya phone kholte hi poochhta hai: bhasha? naam? Bina iske shuru hi nahi hota. **Constructor** wahi hai: object bante waqt zaroori cheezein maang leta hai.

### Matlab kya hai
- **Constructor** = class ke naam wala khaas method, bina return type. `new` par chalta hai.
- **`this`** = "main khud", yani yahi object.
- `this(...)` = apne hi doosre constructor ko bulao.

### Code
```java
class Student {
    String naam;
    int roll;
    String section;

    Student(String naam, int roll, String section) {
        if (roll <= 0) {
            throw new IllegalArgumentException("Roll galat: " + roll);
        }
        this.naam = naam;
        this.roll = roll;
        this.section = section;
    }

    Student(String naam, int roll) {
        this(naam, roll, "A");
    }

    String parichay() {
        return roll + ". " + naam + " (" + section + ")";
    }
}

void main() {
    IO.println(new Student("Riya", 1, "B").parichay());
    IO.println(new Student("Aman", 2).parichay());
}
```

### Line by line
- `this.naam = naam` = "mera naam = jo diya gaya naam". Dono ka naam same, `this` se pehchaan.
- Doosra constructor section "A" maan kar pehle ko bula leta hai. Code dohraya nahi.
- `throw` = galat cheez par turant mana. Kharab object banega hi nahi. Poora Chapter 27 mein.

### Galti mat karna
Apna constructor likhte hi khaali wala **gayab** ho jaata hai:

```java fail
class Pen {
    String rang;
    Pen(String rang) { this.rang = rang; }
}

void main() {
    Pen p = new Pen();
}
```

Error mein `Main.Pen` likha hai, kyunki chhoti file ki saari classes ek chhupi hui `Main` class ke andar hoti hain. Aur `naam = naam;` (bina `this`) kuch nahi karta, field `null` hi reh jaati hai.

### Yaad rakho
Constructor = janm ke waqt ka form. this = main khud.

### Practice
Q14.1 `Book` ka constructor banao: naam, lekhak, pages. Pages 0 ya kam ho to error.
Q14.2 `Book` mein doosra constructor jodo jisme lekhak na pata ho ("Anjaan").
Q14.3 `Point(x, y)` banao, `doori(Point doosra)` method ke saath.
Q14.4 `naam = naam` wali galti karke output dekho, phir theek karo.
Q14.5 `Ghadi(int minute)` jo 135 se "02:15" dikhaye.

## 15. Encapsulation: taala lagao

### Kahani
ATM se paise nikaalte ho to machine ka **pet khol kar** nahi nikaalte. Button dabate ho, woh balance check karti hai. Pet par taala hai. **Encapsulation** = andar ki cheez chhupao, sahi darwaze do.

### Matlab kya hai

| Shabd | Kaun dekh sakta hai |
|---|---|
| `private` | sirf yeh class |
| (kuch nahi) | same package |
| `protected` | same package + bachche classes |
| `public` | sab |

- **Getter / Setter** = dekhne aur badalne ke darwaze. Setter tabhi do jab zaroorat ho.
- **Package** = classes ka folder, jaise `com.riya.bank`. Doosre package se `import`.

### Code
```java file=Khaata.java
class Khaata {
    private final String malik;
    private long paise;

    Khaata(String malik) {
        this.malik = malik;
    }

    long getPaise() {
        return paise;
    }

    void jama(long p) {
        if (p <= 0) throw new IllegalArgumentException("Galat rakam");
        paise += p;
    }

    boolean nikalo(long p) {
        if (p <= 0 || p > paise) return false;
        paise -= p;
        return true;
    }

    @Override
    public String toString() {
        return malik + ": " + paise / 100.0;
    }
}
```

```java
void main() {
    var k = new Khaata("Riya");
    k.jama(50_000);
    IO.println(k.nikalo(80_000) + " " + k.nikalo(20_000));
    IO.println(k.getPaise());
    IO.println(k);
}
```

### Line by line
- `paise` private hai. Bahar se koi `k.paise = 99999999` nahi likh sakta.
- `malik` `final` hai: ek baar set, phir kabhi nahi badlega.
- Paise badalne ke do hi raaste: `jama` aur `nikalo`. Dono check karte hain.
- `toString` = print karne par kya dikhe. `@Override` ka matlab Chapter 17 mein.

### Galti mat karna
```java fail
void main() {
    var k = new Khaata("Chor");
    k.paise = 1_000_000;
}
```

Java ne roka. Aur har field ka getter-setter banana encapsulation **nahi** hai. Socho: bahar walon ko kya **karna** hai? Wahi method do.

### Yaad rakho
Field private. Kaam ke darwaze public. Darwaze par check.

### Practice
Q15.1 `Taapmaan` class: `set` sirf -50 se 60 tak maane.
Q15.2 `Khaata` mein `bhejo(Khaata kisko, long p)` jodo.
Q15.3 `Password` class: kabhi dikhaye nahi, sirf `sahiHai(String)` bataye. 3 galat par lock.
Q15.4 `private int[] marks` ka getter seedha array lauta de to kya khatra? Kaise bachoge?
Q15.5 `Counter`: `badhao()`, `value()`. Setter kyun nahi diya?
Q15.6 Kaunsa access loge: (a) app ka main kaam, (b) andar ka chhota helper, (c) sirf same package ke tests ke liye?

## 16. static: sabka saanjha

### Kahani
Class mein har bachche ki **apni** copy hai, par **blackboard ek** hai. Blackboard par likha sab dekhte hain. `static` = blackboard.

### Matlab kya hai
- `static` field = poori class ki ek hi. Object ki nahi.
- `static` method = object ke bina chale: `Math.max(...)`.
- `static final` = constant, BADE_AKSHAR mein.

### Code
```java
class Token {
    static final int HAD = 100;
    private static int agla = 1;

    final int number;

    Token() {
        number = agla++;
    }

    static int kitneBane() {
        return agla - 1;
    }
}

void main() {
    var a = new Token();
    var b = new Token();
    IO.println(a.number + " " + b.number);
    IO.println(Token.kitneBane() + " / " + Token.HAD);
}
```

### Line by line
- `agla` sab tokens ka ek hi hai, isliye number 1, 2 badhte gaye.
- `Token.kitneBane()` = class ke naam se bulaya, object se nahi.
- Ab purana `public static void main(String[] args)` samjho: public (JVM bahar se bulaye), static (object banaye bina), void (kuch nahi lautata), `args` (terminal se aaye shabd).

### Galti mat karna
Static method ke andar `this` nahi hota:

```java fail
class Ghar {
    String rang = "neela";
    static void dikhao() { IO.println(rang); }
}

void main() { Ghar.dikhao(); }
```

Kis ghar ka rang? Static ko pata nahi. Aur sab kuch static mat banao, tests mushkil ho jaate hain.

### Yaad rakho
Object ka = apni copy. static = blackboard.

### Practice
Q16.1 `Gadi` class jo gine kitni gaadiyan bani.
Q16.2 `Convert` class: `static` methods `kmSeMile`, `cSeF`.
Q16.3 `Math` ka object kyun nahi banate? Apni class ko bhi aisa kaise karoge (constructor private)?
Q16.4 `static` counter ko do objects se badhao. Bina static ke kya hota? Dono chalao.

## 17. Inheritance: khaandaan

### Kahani
Papa ki **naak** tumhe mili, par tumhara apna **hunar** bhi hai. Bachcha papa ki cheezein paata hai, kuch apni jodta hai, aur kuch kaam **apne tareeke se** karta hai.

### Matlab kya hai
- `class Bachcha extends Papa` = Papa ka sab mil gaya.
- **`super`** = papa. `super(...)` papa ka constructor, `super.x()` papa ka method.
- **`@Override`** = "main papa ka method apne tareeke se kar raha hoon".
- Check: "**hai ek**" (is-a). Kutta ek jaanwar hai. Haan? to extends.
- Java mein papa **ek hi** ho sakta hai.

### Code
```java
class Jaanwar {
    protected final String naam;

    Jaanwar(String naam) {
        this.naam = naam;
    }

    String bolo() { return "..."; }

    String parichay() {
        return naam + " bola: " + bolo();
    }
}

class Billi extends Jaanwar {
    Billi(String naam) {
        super(naam);
    }

    @Override
    String bolo() { return "Meow"; }
}

class Sher extends Billi {
    Sher(String naam) { super(naam); }

    @Override
    String bolo() { return super.bolo().toUpperCase() + "!!!"; }
}

void main() {
    IO.println(new Jaanwar("Koi").parichay());
    IO.println(new Billi("Mini").parichay());
    IO.println(new Sher("Raja").parichay());
}
```

### Line by line
- `Billi` mein `parichay` likha hi nahi, phir bhi hai. Papa se mila.
- `parichay` papa ka hai, par usne `bolo()` **bachche wala** bulaya. Yahi jaadu hai.
- `super(naam)` pehle papa ko banata hai, phir bachche ko.
- `Sher` ne `super.bolo()` se purana kaam liya aur upar se apna joda.

### Galti mat karna
`@Override` hamesha likho. Naam galat hua to Java bata dega:

```java fail
class Papa { void khaao() {} }

class Beta extends Papa {
    @Override
    void khao() {}
}

void main() {}
```

Aur sirf code bachane ke liye `extends` mat karo. "Car **hai ek** Engine"? Nahi! Car **ke paas** engine hai (Chapter 21).

### Yaad rakho
extends = hai ek. super = papa. @Override hamesha.

### Practice
Q17.1 `Gaadi` se `Car` aur `Truck` banao. `pahiye()` alag ho.
Q17.2 `Karmchari` (salary) aur `Manager` (salary + bonus). Bonus `super` se jodo.
Q17.3 Constructor mein print lagakar dekho: `new Sher("x")` par kiska constructor pehle poora hota hai?
Q17.4 `final class` aur `final` method kya karte hain? Chala kar dekho.
Q17.5 "Hai ek" sahi hai kya: Chauras-Rectangle, Teacher-Insaan, Ghar-Kamra?
Q17.6 `Shape` se `Circle` aur `Square`, dono ka `area()`. Ek method `bada(Shape a, Shape b)` likho.

## 18. Polymorphism: ek button, alag kaam

### Kahani
Remote ka **Play** button TV par film chalata hai, music system par gaana. Button ek, kaam alag. Tumhe jaanna zaroori nahi ki andar kya hai.

### Matlab kya hai
- **Polymorphism** = papa type ka variable, bachcha koi bhi. Method **asli object** ka chalta hai.
- **Upcasting** = bachche ko papa type mein rakhna. Apne aap.
- **`instanceof`** = "tum asli mein kaun ho?"

### Code
```java
class Payment {
    String karo(int rs) { return "?"; }
}
class Upi extends Payment {
    @Override String karo(int rs) { return "UPI se " + rs; }
}
class Card extends Payment {
    @Override String karo(int rs) { return "Card se " + (rs + rs / 50); }
    String cashback() { return "10 rupaye wapas"; }
}
class Cash extends Payment {
    @Override String karo(int rs) { return "Notes: " + rs; }
}

void bill(Payment p, int rs) {
    IO.println(p.karo(rs));
    if (p instanceof Card c) {
        IO.println("  " + c.cashback());
    }
}

void main() {
    Payment[] sab = {new Upi(), new Card(), new Cash()};
    for (Payment p : sab) bill(p, 500);
}
```

### Line by line
- `bill` ko nahi pata kaunsa payment hai. Kal `Crypto` jodo, `bill` **nahi badlega**.
- `Payment p` mein sirf `karo` dikhta hai. `cashback` ke liye `Card` hona chahiye.
- `p instanceof Card c` = agar Card hai to use `c` naam do. Check aur casting ek saath.

### Galti mat karna
Bina check ke zabardasti casting:

```java fail
void main() {
    Object o = "chai";
    Integer n = (Integer) o;
}
```

Aur har jagah `instanceof` likh rahe ho to ruko: woh kaam shayad ek override method hona chahiye.

### Yaad rakho
Variable ka type batata hai kya bula sakte ho. Object batata hai kya chalega.

### Practice
Q18.1 `Sandesh` papa, `Sms`, `Email`, `WhatsApp` bachche. Ek array par loop chala kar sab bhejo.
Q18.2 5 alag shapes ke array ka kul area nikaalo.
Q18.3 Neeche ka `if`-wala code polymorphism se likho: "agar type kutta to Bhau, billi to Meow".
Q18.4 `Payment p = new Card(); p.cashback();` chalega? Do tareeke se theek karo.
Q18.5 Overloading aur overriding mein farak table mein likho.
Q18.6 Field bhi polymorphic hoti hai kya? Papa aur bachche mein `String naam` rakh kar dekho.

## 19. Abstract class: adhoora naksha

### Kahani
Form par chhapa hai: "Naam: ____". Dhaancha taiyaar hai, khaali jagah **tumhe** bharni hai. Khaali form jama nahi hota.

### Matlab kya hai
- **`abstract class`** = adhoora saancha. Iska object nahi ban sakta.
- **`abstract` method** = sirf naam, andar kuch nahi. Bachche ko likhna **zaroori**.
- Saath mein poore methods bhi ho sakte hain.

### Code
```java
abstract class Khel {
    private int score;

    abstract String naam();
    abstract int ekBaari();

    final void khelo(int baar) {           // dhaancha pakka
        for (int i = 0; i < baar; i++) score += ekBaari();
        IO.println(naam() + ": " + score);
    }
}

class Cricket extends Khel {
    String naam() { return "Cricket"; }
    int ekBaari() { return 4; }
}

class Football extends Khel {
    String naam() { return "Football"; }
    int ekBaari() { return 1; }
}

void main() {
    new Cricket().khelo(5);
    new Football().khelo(3);
}
```

### Line by line
- `khelo` ka tareeka sab ke liye ek. `final` hai, bachcha badal nahi sakta.
- Beech ke khaali hisse bachche bharte hain. Ise **Template Method** pattern kehte hain.

### Galti mat karna
```java fail
abstract class Khel { abstract int ekBaari(); }

void main() {
    var k = new Khel();
}
```

### Yaad rakho
Saanjha code + khaali jagah = abstract class.

### Practice
Q19.1 `abstract class Shape` banao: `area()` abstract, `dikhao()` poora.
Q19.2 `Chai` aur `Coffee` ke liye `GaramPeena`: paani ubaalo, daalo (alag), parosno.
Q19.3 Abstract class ka constructor ho sakta hai? Kis kaam ka? Chala kar dikhao.
Q19.4 Bachcha ek abstract method na likhe to kya hoga?

## 20. Interface: vaada

### Kahani
Charging ka **USB socket**. Phone, speaker, pankha, jo bhi USB wala hai woh lag jayega. Socket ko matlab nahi andar kya hai. USB ek **vaada** hai: "main is shakl ka hoon".

### Matlab kya hai
- **`interface`** = sirf vaada: yeh methods honge.
- **`implements`** = main vaada nibhaunga. **Kai** interfaces ek saath chalenge.
- `default` method = taiyaar code wala. `static` method bhi ho sakta hai.

| | Abstract class | Interface |
|---|---|---|
| Kitne | ek hi `extends` | kai `implements` |
| Fields | haan | sirf constants |
| Kab | ek khaandaan, saanjha code | ek hunar, koi bhi kar sake |

### Code
```java
interface Udna {
    int unchai();
    default String udo() { return unchai() + " meter par"; }
}

interface Tairna {
    String tairo();
}

class Batakh implements Udna, Tairna {
    public int unchai() { return 10; }
    public String tairo() { return "chhap chhap"; }
}

class Jahaaz implements Udna {
    public int unchai() { return 10_000; }
    @Override public String udo() {
        return "Seat belt baandho. " + Udna.super.udo();
    }
}

void main() {
    for (Udna u : new Udna[]{new Batakh(), new Jahaaz()}) {
        IO.println(u.udo());
    }
    Tairna t = new Batakh();
    IO.println(t.tairo());

    Udna patang = () -> 50;    // ek hi khaali method ho to chhota raasta
    IO.println(patang.udo());
}
```

### Line by line
- Interface ke methods `public` hote hain, isliye class mein bhi `public` likhna zaroori.
- `Batakh` ke do vaade. `Jahaaz` aur `Batakh` ka khaandaan alag, hunar ek.
- `Udna.super.udo()` = interface wala default bulao.
- `() -> 50` = **lambda**. Chapter 35 mein poora.

### Galti mat karna
Interface mein 15 methods mat bharo. Chhote vaade rakho. Nahi to Penguin ko bhi `udo()` likhna padega!

### Yaad rakho
Interface = kya kar sakta hai. Code interface type par likho, class par nahi.

### Practice
Q20.1 `Bajne` interface: `Guitar`, `Dhol`. `concert(Bajne... b)` sabko bajaye.
Q20.2 `Storage` interface: `rakho`, `lao`. `MemoryStorage` banao (array se).
Q20.3 Do interfaces mein same `default String hello()` hai. Dono implement karo. Kya hua? Theek karo.
Q20.4 Abstract class ya interface: (a) `Comparable`, (b) `BankAccount` ke prakaar, (c) `Print` ho sakna?
Q20.5 `Discount` interface: `int lagao(int rs)`. `Diwali` 20% off, `Naya` 50 rupaye off. Bill mein koi bhi lage.
Q20.6 Test ke liye asli `SmsService` ki jagah nakli kaise dooge? Code likho.

## 21. Composition: tukde jodo

### Kahani
LEGO ki car: pahiye, body, engine alag tukde. Engine badalna hai? Sirf engine badlo. Car engine **nahi hai**, car **ke paas** engine hai.

### Matlab kya hai
- **Composition** = object ke andar doosre objects.
- **is-a** = inheritance. **has-a** (ke paas) = composition.
- **Dependency injection** = tukda bahar se do, andar `new` mat karo.
- Salah: pehle composition socho, inheritance baad mein.

### Code
```java
interface Engine { String chalo(); }

record Petrol(int cc) implements Engine {
    public String chalo() { return cc + "cc ghrrr"; }
}
record Bijli() implements Engine {
    public String chalo() { return "zzz"; }
}

class Car {
    private final String naam;
    private Engine engine;

    Car(String naam, Engine engine) {
        this.naam = naam;
        this.engine = engine;
    }

    void engineBadlo(Engine naya) { engine = naya; }
    String chalo() { return naam + ": " + engine.chalo(); }
}

void main() {
    var car = new Car("Nano", new Petrol(624));
    IO.println(car.chalo());
    car.engineBadlo(new Bijli());
    IO.println(car.chalo());
}
```

### Line by line
- Car ne sirf **vaada** (`Engine`) dekha. Kaunsa engine, bahar wala tay kare.
- Chalte-chalte engine badal gaya! Inheritance mein `PetrolCar` ko `BijliCar` nahi bana sakte.
- `record` = chhoti data class. Chapter 23 mein poora.

### Galti mat karna
`class Stack extends ArrayList` jaisa mat karo. Papa ke 50 methods bahar aa jayenge jo tum nahi chahte the. List ko **andar** rakho aur sirf zaroori methods do.

### Yaad rakho
"Hai ek" kam, "ke paas" zyada. Tukde bahar se do.

### Practice
Q21.1 `Computer` banao: `Cpu`, `Ram` tukdon se. `parichay()` dono dikhaye.
Q21.2 `Robot` ke paas `Hathiyar` interface: `Laser`, `Panja`. Khel ke beech badlo.
Q21.3 `Order` ke paas kai `Item` hon. Kul nikaalo.
Q21.4 `NotificationService` mein andar `new Sms()` likha hai. Isme kya buraai hai? Sudharo.
Q21.5 Is-a ya has-a: Library-Kitaab, Doctor-Insaan, Phone-Battery, Gulab-Phool?

## 22. Object ke khaas methods: equals, hashCode, toString

### Kahani
Do 10 ke note. Number alag, par keemat **barabar**. Java ko nahi pata tum kise barabar maante ho. Tumhe **batana** padega.

### Matlab kya hai
Har class ka sabse bada purvaj **`Object`** hai. Usse milte hain:

- `toString()` = print par kya dikhe.
- `equals(o)` = kya barabar? Shuru mein `==` jaisa.
- `hashCode()` = ek number jisse `HashMap`, `HashSet` jaldi dhoondte hain.

**Pakka niyam:** `equals` barabar bole to `hashCode` bhi **same** ho.

### Code
```java
class Note {
    private final int keemat;
    private final String desh;

    Note(int keemat, String desh) {
        this.keemat = keemat;
        this.desh = desh;
    }

    @Override public boolean equals(Object o) {
        return o instanceof Note n
            && keemat == n.keemat && desh.equals(n.desh);
    }
    @Override public int hashCode() { return Objects.hash(keemat, desh); }
    @Override public String toString() { return desh + " " + keemat; }
}

class Kachcha { int x = 5; }

void main() {
    var a = new Note(10, "IN");
    var b = new Note(10, "IN");
    IO.println((a == b) + " " + a.equals(b));
    IO.println(a);
    IO.println(new HashSet<>(List.of(a)).contains(b));
    IO.println(new Kachcha().equals(new Kachcha()));
}
```

### Line by line
- `o instanceof Note n` null aur galat type dono sambhal leta hai.
- `Objects.hash(...)` se wahi fields do jo `equals` mein hain.
- `HashSet` ne `b` dhoondne par "hai" bola, kyunki dono methods likhe the.
- `Kachcha` mein `equals` nahi likha, isliye do alag object barabar nahi.

### Galti mat karna
Sirf `equals` likha aur `hashCode` bhool gaye to `HashSet` mein cheez **hote hue bhi nahi milegi**. Dono hamesha saath. Aur `equals(Note n)` mat likho, `equals(Object o)` likho, warna override nahi hoga.

### Yaad rakho
equals + hashCode = judwa bhai.

### Practice
Q22.1 `Point` mein teeno methods likho aur `HashSet` mein do barabar point daalo. Size?
Q22.2 `hashCode` hata kar `HashSet.contains` ka natija dekho.
Q22.3 `Student` sirf `roll` se barabar mana jaye. Kyun yeh theek ho sakta hai?
Q22.4 `equals(Note n)` likhne par kya gadbad hogi? `Object o = b; a.equals(o)` chalao.
Q22.5 `Email` class jo bade-chhote akshar ko same maane.

## 23. record: data ka dabba

### Kahani
Chapter 22 mein kitna likhna pada! Java ne kaha: "Sirf cheezein batao, baaki **main likh dunga**." Woh `record` hai.

### Matlab kya hai
- `record Point(int x, int y) {}` se milta hai: constructor, `x()`, `y()`, `equals`, `hashCode`, `toString`.
- Fields `final` hain. Badal nahi sakte, naya banao.
- **Compact constructor** = check lagane ki jagah.

### Code
```java
record Phal(String naam, int daam) {
    Phal {
        if (daam < 0) throw new IllegalArgumentException("Daam?");
        naam = naam.strip().toLowerCase();
    }

    Phal sasta(int kitna) {
        return new Phal(naam, daam - kitna);
    }

    static Phal muft(String naam) { return new Phal(naam, 0); }
}

void main() {
    var a = new Phal("  Aam ", 80);
    IO.println(a);
    IO.println(a.naam() + " " + a.daam());
    IO.println(a.equals(new Phal("aam", 80)));
    IO.println(a.sasta(20) + " " + a.daam());
    IO.println(Phal.muft("ber"));
}
```

### Line by line
- `Phal { ... }` bina bracket wala compact constructor hai. Safai aur check ke baad fields khud set ho jaate hain.
- `sasta` ne naya phal diya, purana 80 ka hi raha.
- `a.naam()` hai, `a.getNaam()` nahi.

### Galti mat karna
Record ke andar `List` ho to list ka **andar** badal sakta hai. Compact constructor mein `list = List.copyOf(list);` karo.

### Yaad rakho
Sirf data hai? record. Haalat badalti hai? class.

### Practice
Q23.1 `record Student(String naam, int marks)` banao, `paas()` method ke saath.
Q23.2 `record Range(int se, int tak)`: `se > tak` par error, `andar(int x)` method.
Q23.3 `record Team(String naam, List<String> log)` ko pakka (na badalne wala) banao.
Q23.4 Class ya record: bank account, GPS jagah, game ka khiladi, API ka jawab?
Q23.5 Record `extends` kar sakta hai? `implements`? Dono try karo.

## 24. enum: tay list

### Kahani
Traffic light: laal, peeli, hari. **Baingani** nahi ho sakti! String rakho to koi "Laaal" likh dega. `enum` = sirf yeh, aur kuch nahi.

### Matlab kya hai
- `enum Rang { LAAL, PEELA, HARA }` = tay values.
- Fields, constructor aur methods bhi ho sakte hain.
- `values()` = sab, `valueOf("HARA")` = text se, `ordinal()` = number.

### Code
```java
enum Signal {
    LAAL(30), HARA(25), PEELA(5);

    private final int second;
    Signal(int second) { this.second = second; }

    int second() { return second; }

    Signal agla() {
        return switch (this) {
            case LAAL -> HARA;
            case HARA -> PEELA;
            case PEELA -> LAAL;
        };
    }
}

void main() {
    var s = Signal.LAAL;
    for (int i = 0; i < 4; i++) {
        IO.print(s + "(" + s.second() + ") ");
        s = s.agla();
    }
    IO.println("");
    IO.println(Signal.valueOf("HARA").ordinal());

    var ginti = new EnumMap<Signal, Integer>(Signal.class);
    ginti.put(Signal.HARA, 7);
    IO.println(ginti);
}
```

### Line by line
- Har value ek object hai jiske paas apna `second` hai.
- `switch` mein teeno case hain, isliye `default` nahi chahiye. Kal `NEELA` jodoge to Java **yaad dila dega** ki yahan bhi likho.
- `EnumMap` = enum chaabi wala tez Map.

### Galti mat karna
`valueOf("hara")` par error, akshar bilkul same hone chahiye. Database mein `ordinal()` mat rakho. Beech mein nayi value jodi to sab number khisak jayenge. Naam rakho.

### Yaad rakho
Tay options = enum. Enum ko `==` se milana theek hai.

### Practice
Q24.1 `Din` enum, `chhutti()` method (SAT, SUN).
Q24.2 `Size` enum: S, M, L, har ek ka daam. Sab print karo.
Q24.3 `Op` enum: `JOD`, `GUNA`, har ek ka apna `karo(a, b)` (abstract method enum mein).
Q24.4 `OrderHaalat`: NAYA, BHEJA, PAHUNCHA, RADD. `jaSakta(OrderHaalat)` niyam likho.
Q24.5 Text se enum banao, galat ho to `LAAL` do.

## 25. sealed aur pattern matching

### Kahani
Party ki **guest list**. List mein naam hai to andar, baaki bahar. `sealed` = "mere bachche **sirf yeh** ho sakte hain". Fayda: darwaan ko pata hai koi anjaan nahi aayega.

### Matlab kya hai
- `sealed interface X permits A, B` = sirf A aur B.
- Bachcha `final`, `sealed` ya `non-sealed` ho. Record pehle se final hai.
- **Record pattern** = dabba khol kar cheezein seedha nikaalo.
- `when` = case ke saath extra shart. `_` = mujhe iski zaroorat nahi.

### Code
```java
sealed interface Shape permits Circle, Rect, Tri {}
record Circle(double r) implements Shape {}
record Rect(double a, double b) implements Shape {}
record Tri(double base, double h) implements Shape {}

double area(Shape s) {
    return switch (s) {
        case Circle(double r) -> Math.PI * r * r;
        case Rect(double a, double b) -> a * b;
        case Tri(double b, double h) -> b * h / 2;
    };
}

String batao(Object o) {
    return switch (o) {
        case null -> "kuch nahi";
        case Integer i when i > 100 -> "bada number";
        case Integer _ -> "number";
        case String s -> "text, " + s.length() + " akshar";
        case Rect(double a, double b) when a == b -> "chauras";
        case Shape _ -> "koi shakl";
        default -> "pata nahi";
    };
}

void main() {
    IO.println("%.1f %.1f".formatted(area(new Circle(1)),
                                     area(new Rect(2, 3))));
    Object[] sab = {500, 7, "chai", new Rect(2, 2), new Tri(1, 1), null};
    for (Object o : sab) IO.println(batao(o));
}
```

### Line by line
- `area` mein `default` nahi chahiye, kyunki list band hai. Nayi shape jodi to compile error yaad dilayega.
- `case Rect(double a, double b)` ne record khol kar `a`, `b` nikaal liye.
- Kram zaroori: khaas case (`when`) pehle, aam baad mein.

### Galti mat karna
```java fail
void main() {
    Object o = 5;
    IO.println(switch (o) {
        case Integer _ -> "number";
        case Integer i when i > 100 -> "bada";
        default -> "?";
    });
}
```

Aam case upar tha, to neeche wala kabhi pahunchta hi nahi. Java ne pakda.

### Yaad rakho
sealed + record + switch = saaf aur surakshit.

### Practice
Q25.1 `sealed interface Nateeja`: `Sahi(String data)`, `Galat(String error)`. `dikhao` likho.
Q25.2 `Payment`: `Upi(id)`, `Card(number)`, `Cash()`. Card ke aakhri 4 digit hi dikhao.
Q25.3 `Object` lekar batao: khaali String, chhoti String, lambi String, ya kuch aur.
Q25.4 Hisaab ka ped: `Num(int)`, `Jod(Expr, Expr)`, `Guna(Expr, Expr)`. `hisaab(Expr)` likho.
Q25.5 Polymorphism (method andar) ya switch (bahar)? Dono kab achhe hain?

## 26. Class ke andar class

### Kahani
Ghar ke andar **rasoi**. Rasoi ka ghar se bahar koi matlab nahi. Kuch classes bhi sirf ek class ke kaam ki hoti hain.

### Matlab kya hai
- **static nested** = andar rakhi, par azaad. Sabse zyada kaam aati hai.
- **inner** (bina static) = bahar wale object se judi hui.
- **anonymous** = bina naam ki, ek hi baar ke liye.

### Code
```java file=Playlist.java
class Playlist {
    private final String naam;
    private final String[] gaane;

    Playlist(String naam, String... gaane) {
        this.naam = naam;
        this.gaane = gaane;
    }

    class Player {                          // inner
        private int i = 0;
        String agla() {
            return naam + ": " + gaane[i++ % gaane.length];
        }
    }

    static class Builder {                  // static nested
        private String naam = "Bina naam";
        private String gaane = "";
        Builder naam(String n) { naam = n; return this; }
        Builder gaana(String g) { gaane += g + ","; return this; }
        Playlist banao() { return new Playlist(naam, gaane.split(",")); }
    }
}
```

```java
void main() {
    var p = new Playlist.Builder().naam("Safar")
        .gaana("Raag").gaana("Taal").banao();
    var player = p.new Player();
    IO.println(player.agla() + " " + player.agla() + " " + player.agla());

    Runnable r = new Runnable() {           // anonymous
        @Override public void run() { IO.println("Ek baar ka kaam"); }
    };
    r.run();
}
```

### Line by line
- `Player` ne bahar wale ka `naam` seedha padha. Isliye `p.new Player()` likha: kis playlist ka player?
- `Builder` har method se `this` lautata hai, isliye jodte jao. Yeh **Builder pattern** hai.
- Anonymous ki jagah aaj zyada-tar lambda likhte hain.
- `Playlist` ko **alag file** mein rakha. Chhoti file ki classes chhupi `Main` ke andar hoti hain, isliye wahan `static` Builder `new Playlist(...)` nahi kar paata. Asli projects mein har badi class ki apni file hoti hai.

### Galti mat karna
Inner class bahar wale object ko **pakde** rehti hai, memory khaali nahi hoti. Bahar ki zaroorat na ho to `static` lagao.

### Yaad rakho
Shak ho to static nested.

### Practice
Q26.1 `Pizza.Builder` banao: size, cheese, toppings.
Q26.2 `LinkedList` khud banao: `static class Node`, methods `jodo`, `toString`.
Q26.3 Anonymous class ko lambda mein badlo: upar wala `Runnable`.
Q26.4 `new Playlist.Player()` seedha kyun nahi chalta?

## Revision Test 3

R3.1 OOP ke 4 khambhe: encapsulation, inheritance, polymorphism, abstraction. Har ek ek line aur ek example.
R3.2 `private`, khaali, `protected`, `public`: kaun kahan se dikhta hai?
R3.3 Output kya? Papa ka method `a()` andar `b()` bulata hai. Bachche ne `b()` override kiya. `new Bachcha().a()`?
R3.4 Interface aur abstract class mein 3 farak.
R3.5 `equals` ke saath `hashCode` kyun?
R3.6 record, enum, sealed: har ek kab?
R3.7 `Vehicle` ka dhaancha banao: `Bus`, `Auto`, kiraya alag, `static` ginti, saaf `toString`.
R3.8 Is code ki 3 design galtiyan: `class User { public String password; public boolean equals(User u) {...} }`, jise `class Admin extends Database` use karta hai.

## Project 3: Chhota Bank

**Goal:** Bank jisme alag tarah ke khaate, len-den ka itihaas aur saaf niyam hon.

**Kaise dikhega:**

```text
Bachat 1 (Riya) 1500.00
Chaalu 2 (Aman) -300.00
Bheja: Riya -> Aman 500.00: OK
Bheja: Riya -> Aman 9000.00: PAISE KAM
Byaaj ke baad: Bachat 1 (Riya) 1040.00
Itihaas:
[Jama[paise=150000], Bheja[paise=50000, kisko=2], Jama[paise=4000]]
```

**Niyam:**

- Abstract `Khaata`, bachche `Bachat` (4% byaaj, zero se neeche nahi) aur `Chaalu` (500 rupaye tak udhaar).
- Paise `long` mein paise ki tarah.
- Len-den ek `sealed interface`, records ke saath.
- Nateeja ek `enum`: OK, PAISE_KAM, GALAT_RAKAM.
- Koi field bahar se na badle.

**Steps:**

1. `Khaata` aur `jama`. Phir `toString`.
2. `nikaalSakta(long)` abstract. Dono bachche likho.
3. `bhejo` jo pehle check kare, phir dono taraf badle.
4. Itihaas aur byaaj.

**Extra challenge:** Itihaas se balance dobara nikaalo aur check karo ki same hai.
