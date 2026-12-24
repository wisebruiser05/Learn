### Q13.1
```java
class Pen {
    String rang;
    int daam;
    void likho(String s) { IO.println("(" + rang + ") " + s); }
}

void main() {
    var p = new Pen();
    p.rang = "neela";
    p.daam = 10;
    p.likho("Namaste");
}
```
### Q13.2
```java
class Rectangle {
    double l, b;
    double area() { return l * b; }
    double perimeter() { return 2 * (l + b); }
}

void main() {
    var r = new Rectangle();
    r.l = 4;
    r.b = 2.5;
    IO.println(r.area() + " " + r.perimeter());
}
```
### Q13.3
```java
class Kutta { String naam; int umar; }

Kutta banao(String naam, int umar) {
    var k = new Kutta();
    k.naam = naam;
    k.umar = umar;
    return k;
}

void main() {
    Kutta[] sab = {banao("Sheru", 3), banao("Moti", 8), banao("Tom", 5)};
    Kutta bada = sab[0];
    for (Kutta k : sab) if (k.umar > bada.umar) bada = k;
    IO.println(bada.naam);
}
```
### Q13.4
```java
class Light {
    boolean on;
    void dabao() { on = !on; }
}

void main() {
    var l = new Light();
    l.dabao();
    IO.print(l.on + " ");
    l.dabao();
    IO.println(l.on);
}
```
### Q13.5
`laal`. `p` aur `q` dono ek hi pen ka pata hain.
### Q13.6
Jaise pankha: fields `speed`, `chalu`; methods `tez()`, `dheere()`, `band()`. Fridge: `taapmaan`, `cheezein`; `rakho()`, `nikalo()`. Ghadi: `ghanta`, `minute`; `aage()`, `alarm()`.
### Q14.1
```java
class Book {
    String naam, lekhak;
    int pages;

    Book(String naam, String lekhak, int pages) {
        if (pages <= 0) throw new IllegalArgumentException("Pages?");
        this.naam = naam;
        this.lekhak = lekhak;
        this.pages = pages;
    }
}

void main() {
    var b = new Book("Malgudi Days", "R. K. Narayan", 264);
    IO.println(b.naam + ", " + b.pages);
}
```
### Q14.2
```java
class Book {
    String naam, lekhak;

    Book(String naam, String lekhak) {
        this.naam = naam;
        this.lekhak = lekhak;
    }

    Book(String naam) { this(naam, "Anjaan"); }
}

void main() { IO.println(new Book("Lok Kathayein").lekhak); }
```
### Q14.3
```java
class Point {
    double x, y;
    Point(double x, double y) { this.x = x; this.y = y; }
    double doori(Point d) { return Math.hypot(x - d.x, y - d.y); }
}

void main() {
    IO.println(new Point(0, 0).doori(new Point(3, 4)));
}
```
### Q14.4
```java
class A {
    String naam;
    A(String naam) { naam = naam; }
}
class B {
    String naam;
    B(String naam) { this.naam = naam; }
}

void main() {
    IO.println(new A("Riya").naam + " " + new B("Riya").naam);
}
```
`A` mein parameter ne khud ko khud mein rakha. Field waise ki waisi `null`.
### Q14.5
```java
class Ghadi {
    int minute;
    Ghadi(int minute) { this.minute = minute; }
    String dikhao() {
        return "%02d:%02d".formatted(minute / 60 % 24, minute % 60);
    }
}

void main() { IO.println(new Ghadi(135).dikhao()); }
```
### Q15.1
```java
class Taapmaan {
    private double c;
    boolean set(double naya) {
        if (naya < -50 || naya > 60) return false;
        c = naya;
        return true;
    }
    double get() { return c; }
}

void main() {
    var t = new Taapmaan();
    IO.println(t.set(35) + " " + t.set(500) + " " + t.get());
}
```
### Q15.2
```java
class Khaata {
    private long paise;
    void jama(long p) { paise += p; }
    long paise() { return paise; }
    boolean nikalo(long p) {
        if (p <= 0 || p > paise) return false;
        paise -= p;
        return true;
    }
    boolean bhejo(Khaata kisko, long p) {
        if (kisko == this || !nikalo(p)) return false;
        kisko.jama(p);
        return true;
    }
}

void main() {
    var a = new Khaata();
    var b = new Khaata();
    a.jama(1000);
    IO.println(a.bhejo(b, 300) + " " + a.bhejo(b, 5000));
    IO.println(a.paise() + " " + b.paise());
}
```
Pehle nikalo, tabhi jama. Ulta kiya to paise hawa se ban jayenge.
### Q15.3
```java
class Password {
    private final String asli;
    private int galat = 0;

    Password(String asli) { this.asli = asli; }

    boolean sahiHai(String s) {
        if (galat >= 3) return false;
        if (asli.equals(s)) { galat = 0; return true; }
        galat++;
        return false;
    }
}

void main() {
    var p = new Password("aam123");
    IO.println(p.sahiHai("aam123"));
    for (int i = 0; i < 3; i++) p.sahiHai("x");
    IO.println(p.sahiHai("aam123"));
}
```
Asli app mein password seedha mat rakho, uska **hash** rakho (Spring Boot book).
### Q15.4
Array ka pata bahar chala jayega. Koi bhi `getMarks()[0] = 100` kar dega! Copy do: `return marks.clone();`
### Q15.5
```java
class Counter {
    private int n;
    void badhao() { n++; }
    int value() { return n; }
}

void main() {
    var c = new Counter();
    c.badhao();
    c.badhao();
    IO.println(c.value());
}
```
Setter hota to koi seedha 1000 kar deta. Counter ka kaam sirf badhna hai.
### Q15.6
(a) `public`. (b) `private`. (c) kuch mat likho (package-private).
### Q16.1
```java
class Gadi {
    private static int kul = 0;
    Gadi() { kul++; }
    static int kul() { return kul; }
}

void main() {
    new Gadi();
    new Gadi();
    IO.println(Gadi.kul());
}
```
### Q16.2
```java
class Convert {
    static double kmSeMile(double km) { return km * 0.621371; }
    static double cSeF(double c) { return c * 9 / 5 + 32; }
}

void main() {
    IO.println("%.2f %.1f".formatted(Convert.kmSeMile(10),
                                     Convert.cSeF(100)));
}
```
### Q16.3
`Math` ke paas apni koi haalat nahi, sirf kaam hain. Object ka fayda nahi. Apni class mein:
```java file=Auzaar.java
class Auzaar {
    private Auzaar() {}
    static int dugna(int x) { return x * 2; }
}
```
```java
void main() { IO.println(Auzaar.dugna(4)); }
```
```java fail
void main() { var a = new Auzaar(); }
```
Bahar se `new` par error aaya, yahi chahiye tha.
### Q16.4
```java
class A { static int n; void badhao() { n++; } int n() { return n; } }
class B { int n; void badhao() { n++; } int n() { return n; } }

void main() {
    A a1 = new A(), a2 = new A();
    a1.badhao(); a2.badhao();
    B b1 = new B(), b2 = new B();
    b1.badhao(); b2.badhao();
    IO.println(a1.n() + " " + b1.n());
}
```
### Q17.1
```java
class Gaadi { int pahiye() { return 0; } }
class Car extends Gaadi { @Override int pahiye() { return 4; } }
class Truck extends Gaadi { @Override int pahiye() { return 10; } }

void main() {
    IO.println(new Car().pahiye() + " " + new Truck().pahiye());
}
```
### Q17.2
```java
class Karmchari {
    private final int salary;
    Karmchari(int salary) { this.salary = salary; }
    int kamai() { return salary; }
}
class Manager extends Karmchari {
    private final int bonus;
    Manager(int salary, int bonus) {
        super(salary);
        this.bonus = bonus;
    }
    @Override int kamai() { return super.kamai() + bonus; }
}

void main() { IO.println(new Manager(50_000, 8_000).kamai()); }
```
`salary` private hai, bachcha bhi seedha nahi padh sakta. Isliye `super.kamai()`.
### Q17.3
```java
class Dada { Dada() { IO.println("Dada"); } }
class Papa extends Dada { Papa() { IO.println("Papa"); } }
class Beta extends Papa { Beta() { IO.println("Beta"); } }

void main() { new Beta(); }
```
Sabse bada pehle. Neenv ke bina ghar nahi banta.
### Q17.4
```java fail
final class Pakka {}
class Naya extends Pakka {}

void main() {}
```
`final class` ka koi bachcha nahi. `final` method ko bachcha badal nahi sakta. `String` bhi final class hai.
### Q17.5
Chauras-Rectangle: maths mein haan, par code mein dhokha! Agar Rectangle ki lambai akeli badal sakti hai to chauras chauras nahi rahega. Teacher-Insaan: haan. Ghar-Kamra: nahi, ghar **ke paas** kamra hai.
### Q17.6
```java
class Shape { double area() { return 0; } }
class Circle extends Shape {
    double r;
    Circle(double r) { this.r = r; }
    @Override double area() { return Math.PI * r * r; }
}
class Square extends Shape {
    double a;
    Square(double a) { this.a = a; }
    @Override double area() { return a * a; }
}

Shape bada(Shape a, Shape b) { return a.area() >= b.area() ? a : b; }

void main() {
    Shape s = bada(new Circle(1), new Square(2));
    IO.println(s.getClass().getSimpleName() + " " + s.area());
}
```
### Q18.1
```java
class Sandesh { void bhejo(String t) {} }
class Sms extends Sandesh {
    @Override void bhejo(String t) { IO.println("SMS: " + t); }
}
class Email extends Sandesh {
    @Override void bhejo(String t) { IO.println("Email: " + t); }
}
class WhatsApp extends Sandesh {
    @Override void bhejo(String t) { IO.println("WA: " + t); }
}

void main() {
    Sandesh[] sab = {new Sms(), new Email(), new WhatsApp()};
    for (Sandesh s : sab) s.bhejo("Kal chhutti");
}
```
### Q18.2
```java
class Shape { double area() { return 0; } }
class Sq extends Shape {
    double a;
    Sq(double a) { this.a = a; }
    @Override double area() { return a * a; }
}
class Rect extends Shape {
    double a, b;
    Rect(double a, double b) { this.a = a; this.b = b; }
    @Override double area() { return a * b; }
}

void main() {
    Shape[] s = {new Sq(1), new Sq(2), new Rect(2, 3), new Rect(1, 5),
                 new Sq(3)};
    double kul = 0;
    for (Shape x : s) kul += x.area();
    IO.println(kul);
}
```
### Q18.3
```java
class Jaanwar { String bolo() { return ""; } }
class Kutta extends Jaanwar { @Override String bolo() { return "Bhau"; } }
class Billi extends Jaanwar { @Override String bolo() { return "Meow"; } }

void main() {
    for (Jaanwar j : new Jaanwar[]{new Kutta(), new Billi()})
        IO.println(j.bolo());
}
```
`if` gayab! Naya jaanwar aaye to sirf nayi class.
### Q18.4
Nahi, compile error: `Payment` type mein `cashback` nahi hai. Theek karo: `Card p = new Card();` ya `if (p instanceof Card c) c.cashback();`
### Q18.5

| | Overloading | Overriding |
|---|---|---|
| Kahan | ek hi class mein | papa aur bachche mein |
| Parameters | alag | same |
| Kab tay | compile ke waqt | chalte waqt |
| Example | `jodo(int)`, `jodo(double)` | `bolo()` |

### Q18.6
```java
class Papa { String naam = "papa"; String n() { return naam; } }
class Beta extends Papa {
    String naam = "beta";
    @Override String n() { return naam; }
}

void main() {
    Papa p = new Beta();
    IO.println(p.naam + " " + p.n());
}
```
Field **nahi**, sirf method polymorphic hai. Isliye same naam ki field dobara mat banao.
### Q19.1
```java
abstract class Shape {
    abstract double area();
    void dikhao() { IO.println("Area " + area()); }
}
class Square extends Shape {
    double area() { return 9; }
}

void main() { new Square().dikhao(); }
```
### Q19.2
```java
abstract class GaramPeena {
    final void banao() {
        IO.println("Paani ubaalo");
        daalo();
        IO.println("Parosno");
    }
    protected abstract void daalo();
}
class Chai extends GaramPeena {
    protected void daalo() { IO.println("Patti, adrak, doodh"); }
}
class Coffee extends GaramPeena {
    protected void daalo() { IO.println("Coffee powder"); }
}

void main() {
    new Chai().banao();
    new Coffee().banao();
}
```
### Q19.3
```java
abstract class A {
    final String naam;
    A(String naam) { this.naam = naam; }
}
class B extends A { B() { super("bachcha"); } }

void main() { IO.println(new B().naam); }
```
Haan. Bachche `super(...)` se papa wale fields bharte hain.
### Q19.4
Compile error: "B is not abstract and does not override abstract method". Ya to method likho, ya bachche ko bhi `abstract` banao.
### Q20.1
```java
interface Bajne { String bajo(); }
class Guitar implements Bajne { public String bajo() { return "ting"; } }
class Dhol implements Bajne { public String bajo() { return "dham"; } }

void concert(Bajne... b) {
    for (Bajne x : b) IO.print(x.bajo() + " ");
    IO.println("");
}

void main() { concert(new Guitar(), new Dhol(), new Dhol()); }
```
### Q20.2
```java
interface Storage {
    void rakho(String chaabi, String cheez);
    String lao(String chaabi);
}
class MemoryStorage implements Storage {
    private final String[][] data = new String[100][];
    private int n = 0;
    public void rakho(String k, String v) {
        for (int i = 0; i < n; i++)
            if (data[i][0].equals(k)) { data[i][1] = v; return; }
        data[n++] = new String[]{k, v};
    }
    public String lao(String k) {
        for (int i = 0; i < n; i++)
            if (data[i][0].equals(k)) return data[i][1];
        return null;
    }
}

void main() {
    Storage s = new MemoryStorage();
    s.rakho("rang", "neela");
    s.rakho("rang", "hara");
    IO.println(s.lao("rang") + " " + s.lao("umar"));
}
```
Yahi kaam `HashMap` bahut tez karta hai (Chapter 32).
### Q20.3
```java
interface A { default String hello() { return "A"; } }
interface B { default String hello() { return "B"; } }
class C implements A, B {
    public String hello() { return A.super.hello() + B.super.hello(); }
}

void main() { IO.println(new C().hello()); }
```
`hello` na likho to compile error: Java nahi jaanta kaunsa le. Tumhe tay karna hoga.
### Q20.4
(a) Interface, koi bhi cheez compare ho sakti hai. (b) Abstract class, balance ka code saanjha hai. (c) Interface, hunar hai.
### Q20.5
```java
interface Discount { int lagao(int rs); }
class Diwali implements Discount {
    public int lagao(int rs) { return rs * 80 / 100; }
}
class Naya implements Discount {
    public int lagao(int rs) { return Math.max(0, rs - 50); }
}

int bill(int rs, Discount d) { return d.lagao(rs); }

void main() {
    IO.println(bill(1000, new Diwali()) + " " + bill(30, new Naya()));
}
```
### Q20.6
```java
interface SmsService { void bhejo(String kisko, String text); }

class NakliSms implements SmsService {
    String aakhri;
    public void bhejo(String kisko, String text) {
        aakhri = kisko + ": " + text;
    }
}

class Order {
    private final SmsService sms;
    Order(SmsService sms) { this.sms = sms; }
    void pakka() { sms.bhejo("Riya", "Order pakka"); }
}

void main() {
    var nakli = new NakliSms();
    new Order(nakli).pakka();
    IO.println(nakli.aakhri);
}
```
Asli SMS nahi gaya, paisa nahi laga, par pata chal gaya ki sahi sandesh jaata.
### Q21.1
```java
record Cpu(String naam) {}
record Ram(int gb) {}

class Computer {
    private final Cpu cpu;
    private final Ram ram;
    Computer(Cpu cpu, Ram ram) { this.cpu = cpu; this.ram = ram; }
    String parichay() { return cpu.naam() + ", " + ram.gb() + " GB"; }
}

void main() {
    IO.println(new Computer(new Cpu("M3"), new Ram(8)).parichay());
}
```
### Q21.2
```java
interface Hathiyar { String chalao(); }
class Laser implements Hathiyar {
    public String chalao() { return "zap"; }
}
class Panja implements Hathiyar {
    public String chalao() { return "dhum"; }
}

class Robot {
    private Hathiyar h;
    Robot(Hathiyar h) { this.h = h; }
    void badlo(Hathiyar h) { this.h = h; }
    String lado() { return h.chalao(); }
}

void main() {
    var r = new Robot(new Laser());
    IO.print(r.lado() + " ");
    r.badlo(new Panja());
    IO.println(r.lado());
}
```
Ise **Strategy pattern** kehte hain.
### Q21.3
```java
record Item(String naam, int daam, int kitne) {
    int kul() { return daam * kitne; }
}

class Order {
    private final Item[] items;
    Order(Item... items) { this.items = items; }
    int kul() {
        int k = 0;
        for (Item i : items) k += i.kul();
        return k;
    }
}

void main() {
    IO.println(new Order(new Item("Pen", 10, 3),
                         new Item("Bag", 500, 1)).kul());
}
```
### Q21.4
Test mein bhi asli SMS jayega, aur Email par badalne ke liye class kholni padegi. `NotificationService(Sandesh s)` constructor se lo, jahan `Sandesh` interface ho. Poora code Q20.6 jaisa.
### Q21.5
Library-Kitaab: has-a. Doctor-Insaan: is-a. Phone-Battery: has-a. Gulab-Phool: is-a.
### Q22.1
```java
class Point {
    final int x, y;
    Point(int x, int y) { this.x = x; this.y = y; }
    @Override public boolean equals(Object o) {
        return o instanceof Point p && x == p.x && y == p.y;
    }
    @Override public int hashCode() { return Objects.hash(x, y); }
    @Override public String toString() { return "(" + x + "," + y + ")"; }
}

void main() {
    var s = new HashSet<Point>();
    s.add(new Point(1, 2));
    s.add(new Point(1, 2));
    IO.println(s.size() + " " + s);
}
```
### Q22.2
```java
class Point {
    final int x;
    Point(int x) { this.x = x; }
    @Override public boolean equals(Object o) {
        return o instanceof Point p && x == p.x;
    }
}

void main() {
    var s = new HashSet<Point>();
    s.add(new Point(1));
    IO.println(new Point(1).equals(new Point(1)));
    IO.println(s.contains(new Point(1)));
}
```
Barabar hain, phir bhi set ko nahi mila. HashSet galat almari mein dhoond raha tha.
### Q22.3
Roll number hi pehchaan hai. Naam ki spelling sudhri to bhi bachcha wahi hai. Database mein bhi aisa hi hota hai (id se).
### Q22.4
```java
class Note {
    int k;
    Note(int k) { this.k = k; }
    public boolean equals(Note n) { return k == n.k; }   // galat
}

void main() {
    var a = new Note(10);
    var b = new Note(10);
    Object o = b;
    IO.println(a.equals(b) + " " + a.equals(o));
}
```
Yeh override nahi, **overload** hai. `List`, `Set` hamesha `Object` wala bulate hain, to galat jawab.
### Q22.5
```java
class Email {
    private final String e;
    Email(String e) { this.e = e.strip().toLowerCase(); }
    @Override public boolean equals(Object o) {
        return o instanceof Email x && e.equals(x.e);
    }
    @Override public int hashCode() { return e.hashCode(); }
}

void main() {
    var a = new Email("Riya@Mail.com");
    IO.println(a.equals(new Email("riya@mail.com")));
}
```
Constructor mein hi saaf kar do, phir har jagah aasaan.
### Q23.1
```java
record Student(String naam, int marks) {
    boolean paas() { return marks >= 40; }
}

void main() {
    var s = new Student("Riya", 82);
    IO.println(s + " " + s.paas());
}
```
### Q23.2
```java
record Range(int se, int tak) {
    Range {
        if (se > tak)
            throw new IllegalArgumentException(se + " > " + tak);
    }
    boolean andar(int x) { return x >= se && x <= tak; }
}

void main() {
    IO.println(new Range(1, 5).andar(5) + " " + new Range(1, 5).andar(6));
    try { new Range(9, 1); }
    catch (IllegalArgumentException e) { IO.println(e.getMessage()); }
}
```
### Q23.3
```java
record Team(String naam, List<String> log) {
    Team { log = List.copyOf(log); }
}

void main() {
    var asli = new ArrayList<>(List.of("Riya"));
    var t = new Team("A", asli);
    asli.add("Chor");
    IO.println(t);
}
```
### Q23.4
Bank account: class (balance badalta hai). GPS jagah: record. Khiladi: class (health badalti hai). API ka jawab: record.
### Q23.5
```java
interface Naam { String naam(); }
record Dost(String naam) implements Naam {}

void main() {
    Naam n = new Dost("Aman");
    IO.println(n.naam());
}
```
`implements` haan. `extends` nahi, compile error aata hai. Har record pehle se `Record` ka bachcha hai.
### Q24.1
```java
enum Din {
    MON, TUE, WED, THU, FRI, SAT, SUN;
    boolean chhutti() { return this == SAT || this == SUN; }
}

void main() {
    IO.println(Din.FRI.chhutti() + " " + Din.SUN.chhutti());
}
```
### Q24.2
```java
enum Size {
    S(199), M(249), L(299);
    final int daam;
    Size(int daam) { this.daam = daam; }
}

void main() {
    for (Size s : Size.values()) IO.println(s + " " + s.daam);
}
```
### Q24.3
```java
enum Op {
    JOD { int karo(int a, int b) { return a + b; } },
    GUNA { int karo(int a, int b) { return a * b; } };
    abstract int karo(int a, int b);
}

void main() {
    for (Op o : Op.values()) IO.println(o + " " + o.karo(3, 4));
}
```
### Q24.4
```java
enum OrderHaalat {
    NAYA, BHEJA, PAHUNCHA, RADD;
    boolean jaSakta(OrderHaalat agla) {
        return switch (this) {
            case NAYA -> agla == BHEJA || agla == RADD;
            case BHEJA -> agla == PAHUNCHA;
            case PAHUNCHA, RADD -> false;
        };
    }
}

void main() {
    IO.println(OrderHaalat.NAYA.jaSakta(OrderHaalat.RADD));
    IO.println(OrderHaalat.PAHUNCHA.jaSakta(OrderHaalat.RADD));
}
```
Ise **state machine** kehte hain.
### Q24.5
```java
enum Signal {
    LAAL, HARA;
    static Signal padho(String s) {
        for (Signal x : values())
            if (x.name().equalsIgnoreCase(s)) return x;
        return LAAL;
    }
}

void main() {
    IO.println(Signal.padho("hara") + " " + Signal.padho("neela"));
}
```
Shak ho to laal: surakshit default.
### Q25.1
```java
sealed interface Nateeja {
    record Sahi(String data) implements Nateeja {}
    record Galat(String error) implements Nateeja {}
}

String dikhao(Nateeja n) {
    return switch (n) {
        case Nateeja.Sahi(String d) -> "Mila: " + d;
        case Nateeja.Galat(String e) -> "Dikkat: " + e;
    };
}

void main() {
    IO.println(dikhao(new Nateeja.Sahi("chai")));
    IO.println(dikhao(new Nateeja.Galat("net band")));
}
```
Bachche andar hi likhe hon to `permits` likhna zaroori nahi.
### Q25.2
```java
sealed interface Payment permits Upi, Card, Cash {}
record Upi(String id) implements Payment {}
record Card(String number) implements Payment {}
record Cash() implements Payment {}

String dikhao(Payment p) {
    return switch (p) {
        case Upi(String id) -> "UPI " + id;
        case Card(String n) -> "Card ****" + n.substring(n.length() - 4);
        case Cash() -> "Cash";
    };
}

void main() {
    IO.println(dikhao(new Card("4111111111111234")));
    IO.println(dikhao(new Cash()));
}
```
### Q25.3
```java
String batao(Object o) {
    return switch (o) {
        case String s when s.isBlank() -> "khaali";
        case String s when s.length() < 5 -> "chhoti";
        case String _ -> "lambi";
        case null, default -> "kuch aur";
    };
}

void main() {
    for (Object o : new Object[]{" ", "chai", "samosa", 5, null})
        IO.print(batao(o) + " ");
    IO.println("");
}
```
### Q25.4
```java
sealed interface Expr permits Num, Jod, Guna {}
record Num(int n) implements Expr {}
record Jod(Expr a, Expr b) implements Expr {}
record Guna(Expr a, Expr b) implements Expr {}

int hisaab(Expr e) {
    return switch (e) {
        case Num(int n) -> n;
        case Jod(Expr a, Expr b) -> hisaab(a) + hisaab(b);
        case Guna(Expr a, Expr b) -> hisaab(a) * hisaab(b);
    };
}

void main() {
    // 2 + 3 * 4
    IO.println(hisaab(new Jod(new Num(2),
                              new Guna(new Num(3), new Num(4)))));
}
```
### Q25.5
Naye **prakaar** aksar aate hain to polymorphism: bas nayi class. Naye **kaam** aksar aate hain aur prakaar tay hain to sealed + switch: bas naya method.
### Q26.1
```java file=Pizza.java
class Pizza {
    private final String size, toppings;
    private final boolean cheese;

    private Pizza(Builder b) {
        size = b.size;
        cheese = b.cheese;
        toppings = b.toppings;
    }

    static class Builder {
        private String size = "M", toppings = "";
        private boolean cheese;
        Builder size(String s) { size = s; return this; }
        Builder cheese() { cheese = true; return this; }
        Builder topping(String t) { toppings += " " + t; return this; }
        Pizza banao() { return new Pizza(this); }
    }

    @Override public String toString() {
        return size + (cheese ? " cheese" : "") + toppings;
    }
}
```
```java
void main() {
    IO.println(new Pizza.Builder().size("L").cheese()
        .topping("mirch").topping("pyaaz").banao());
}
```
### Q26.2
```java
class Kadi {
    private static class Node {
        final int v;
        Node agla;
        Node(int v) { this.v = v; }
    }
    private Node pehla, aakhri;

    void jodo(int v) {
        var n = new Node(v);
        if (pehla == null) pehla = n;
        else aakhri.agla = n;
        aakhri = n;
    }

    @Override public String toString() {
        var sb = new StringBuilder();
        for (Node n = pehla; n != null; n = n.agla)
            sb.append(n.v).append(" -> ");
        return sb.append("ant").toString();
    }
}

void main() {
    var k = new Kadi();
    k.jodo(1);
    k.jodo(2);
    k.jodo(3);
    IO.println(k);
}
```
### Q26.3
```java
void main() {
    Runnable r = () -> IO.println("Ek baar ka kaam");
    r.run();
}
```
### Q26.4
`Player` bina static ka hai, use ek asli `Playlist` chahiye. Kis playlist ke gaane bajaye? Isliye `p.new Player()`.
### R3.1
Encapsulation: andar chhupao (bank balance private). Inheritance: papa se pao (`Car extends Gaadi`). Polymorphism: ek button alag kaam (`p.karo()`). Abstraction: sirf zaroori dikhao (`interface Engine`).
### R3.2
`private`: sirf class. Khaali: same package. `protected`: same package aur bachche. `public`: sab.
### R3.3
Bachche wala `b()` chalega. Method hamesha asli object ka chalta hai, chahe bulaya papa ke code ne ho.
### R3.4
1. `extends` ek, `implements` kai. 2. Abstract class mein badalne wale fields ho sakte hain, interface mein sirf constants. 3. Abstract class ka constructor hota hai, interface ka nahi.
### R3.5
`HashSet`/`HashMap` pehle `hashCode` se almari chunte hain, phir `equals`. Hash alag to galat almari, cheez nahi milegi.
### R3.6
record: sirf data. enum: tay values. sealed: tay **prakaar**, har ek ka alag data.
### R3.7
```java
abstract class Vehicle {
    private static int kul = 0;
    private final int id;
    Vehicle() { id = ++kul; }
    abstract int kiraya(int km);
    static int kul() { return kul; }
    @Override public String toString() {
        return getClass().getSimpleName() + " #" + id;
    }
}
class Bus extends Vehicle {
    int kiraya(int km) { return 5 + km; }
}
class Auto extends Vehicle {
    int kiraya(int km) { return Math.max(25, km * 12); }
}

void main() {
    for (Vehicle v : new Vehicle[]{new Bus(), new Auto()})
        IO.println(v + " " + v.kiraya(10));
    IO.println(Vehicle.kul());
}
```
### R3.8
1. `password` public hai. 2. `equals(User u)` override nahi, `Object o` chahiye, aur `hashCode` bhi nahi hai. 3. Admin ek Database **nahi hai**. Uske paas database hona chahiye.
### P3
```java
enum Nateeja { OK, PAISE_KAM, GALAT_RAKAM }

sealed interface Lenden permits Jama, Bheja, Nikala {}
record Jama(long paise) implements Lenden {}
record Bheja(long paise, int kisko) implements Lenden {}
record Nikala(long paise) implements Lenden {}

abstract class Khaata {
    private static int agla = 1;
    private final int id = agla++;
    private final String malik;
    private long paise;
    private final ArrayList<Lenden> itihaas = new ArrayList<>();

    Khaata(String malik) { this.malik = malik; }

    protected abstract boolean nikaalSakta(long p);

    long paise() { return paise; }
    String malik() { return malik; }
    List<Lenden> itihaas() { return List.copyOf(itihaas); }

    Nateeja jama(long p) {
        if (p <= 0) return Nateeja.GALAT_RAKAM;
        paise += p;
        itihaas.add(new Jama(p));
        return Nateeja.OK;
    }

    Nateeja nikalo(long p) {
        var n = check(p);
        if (n == Nateeja.OK) ghatao(p, new Nikala(p));
        return n;
    }

    Nateeja bhejo(Khaata kisko, long p) {
        var n = kisko == this ? Nateeja.GALAT_RAKAM : check(p);
        if (n == Nateeja.OK) {
            ghatao(p, new Bheja(p, kisko.id));
            kisko.jama(p);
        }
        return n;
    }

    private Nateeja check(long p) {
        if (p <= 0) return Nateeja.GALAT_RAKAM;
        return nikaalSakta(p) ? Nateeja.OK : Nateeja.PAISE_KAM;
    }

    private void ghatao(long p, Lenden l) {
        paise -= p;
        itihaas.add(l);
    }

    long itihaasSe() {                      // extra challenge
        long k = 0;
        for (Lenden l : itihaas) k += switch (l) {
            case Jama(long p) -> p;
            case Bheja(long p, int _) -> -p;
            case Nikala(long p) -> -p;
        };
        return k;
    }

    @Override public String toString() {
        return "%s %d (%s) %.2f".formatted(getClass().getSimpleName(),
            id, malik, paise / 100.0);
    }
}

class Bachat extends Khaata {
    Bachat(String m) { super(m); }
    protected boolean nikaalSakta(long p) { return p <= paise(); }
    void byaaj() { jama(paise() * 4 / 100); }
}

class Chaalu extends Khaata {
    private static final long UDHAAR = 50_000;
    Chaalu(String m) { super(m); }
    protected boolean nikaalSakta(long p) {
        return p <= paise() + UDHAAR;
    }
}

void bhejo(Khaata a, Khaata b, long p) {
    IO.println("Bheja: %s -> %s %.2f: %s".formatted(a.malik(), b.malik(),
        p / 100.0, a.bhejo(b, p).name().replace('_', ' ')));
}

void main() {
    var riya = new Bachat("Riya");
    var aman = new Chaalu("Aman");
    riya.jama(150_000);
    aman.nikalo(30_000);
    IO.println(riya);
    IO.println(aman);
    bhejo(riya, aman, 50_000);
    bhejo(riya, aman, 900_000);
    riya.byaaj();
    IO.println("Byaaj ke baad: " + riya);
    IO.println("Itihaas:\n" + riya.itihaas());
    IO.println(riya.itihaasSe() == riya.paise()
               && aman.itihaasSe() == aman.paise());
}
```
`paise` private hai, isliye bachche bhi sirf `paise()` se dekhte hain aur `jama` se badalte hain. Galat hisaab ka raasta hi band hai.
