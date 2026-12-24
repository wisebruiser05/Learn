### Q1.1
```java
void main() {
    IO.println("Riya");
    IO.println("Class 5");
}
```
### Q1.2
Bytecode = taiyaar aata. JVM = har ghar ka tawa jis par roti banti hai. JDK = poori rasoi: chakki (compiler), tawa (JVM) aur masale (taiyaar code).
### Q1.3
```java
void main() {
    IO.print("ek ");
    IO.print("do ");
    IO.println("teen");
    IO.println("char");
}
```
`print` usi line par rukta hai, `println` nayi line par jaata hai.
### Q1.4
`Main` ki jagah `main`. Text ke liye `'` nahi `"`. Aakhir mein `;` nahi hai. Aur band karne wala `}` gayab hai.
```java
void main() {
    IO.println("Hello");
}
```
### Q2.1
```java
void main() {
    String naam = "Sunrise School";
    int bachche = 850;
    double fees = 1499.50;
    boolean khula = true;
    char section = 'B';
    IO.println(naam + " " + bachche + " " + fees + " " + khula
               + " " + section);
}
```
### Q2.2
```java
void main() {
    int a = 5, b = 9;
    int gilaas = a;      // khaali gilaas mein a rakho
    a = b;
    b = gilaas;
    IO.println(a + " " + b);
}
```
### Q2.3
```java fail
void main() {
    var x = 10;
    x = 2.5;
}
```
Nahi. `var` ne pehli value se `int` tay kar diya. Ab dashamlav nahi aa sakta.
### Q2.4
Phone: `String` (hisaab nahi karte, aur shuru ka 0 ya + kho jayega). Taapmaan: `double`. Aabaadi: `long` (India ki `int` mein aa jaati hai, par duniya ki nahi). Paas/fail: `boolean`.
### Q3.1
```java
void main() {
    int m = 135;
    IO.println(m / 60 + " ghante " + m % 60 + " minute");
}
```
### Q3.2
```java
void main() {
    int n = 48;
    IO.println(n % 2 == 0);
}
```
### Q3.3
```java
void main() {
    int jod = 80 + 91 + 76;
    IO.println(jod / 3.0);
}
```
`3.0` likha, `3` nahi. Warna dashamlav kat jaata.
### Q3.4
```java
void main() {
    IO.println(5 + 3 * 2);
    IO.println((5 + 3) * 2);
}
```
Guna pehle hota hai. Bracket sabse pehle.
### Q3.5
```java
void main() {
    int n = 372;
    IO.println(n % 10 + n / 10 % 10 + n / 100);
}
```
2 + 7 + 3 = 12.
### Q4.1
```java
void main() {
    String naam = "riya sharma".split(" ")[0];
    IO.println(naam.substring(0, 1).toUpperCase() + naam.substring(1));
}
```
### Q4.2
```java
void main() {
    String email = "riya@mail.com";
    IO.println(email.substring(email.indexOf("@") + 1));
}
```
### Q4.3
```java
void main() {
    String s = "level";
    String ulta = new StringBuilder(s).reverse().toString();
    IO.println(s.equals(ulta));
}
```
### Q4.4
```java
void main() {
    String s = "java is fun, java is fast";
    int kam = s.length() - s.replace("java", "").length();
    IO.println(kam / "java".length());
}
```
"java" hatane se 8 akshar kam hue. 8 / 4 = 2 baar.
### Q5.1
```java input=12|30
void main() {
    int a = Integer.parseInt(IO.readln("Pehla? "));
    int b = Integer.parseInt(IO.readln("Doosra? "));
    IO.println("Jod: " + (a + b));
}
```
Bracket zaroori hai. `"Jod: " + a + b` se `1230` ban jaata.
### Q5.2
```java input=37
void main() {
    double c = Double.parseDouble(IO.readln("Celsius? "));
    IO.println("%.1f F".formatted(c * 9 / 5 + 32));
}
```
### Q5.3
```java
void main() {
    String line = "%-10s %7.2f";
    IO.println(line.formatted("Pen", 10.0));
    IO.println(line.formatted("Notebook", 45.5));
    IO.println(line.formatted("Bag", 1200.0));
}
```
### Q5.4
```java
void main() {
    IO.print("""
        +----------------+
        | Riya           |
        | Gali 4, Pune   |
        +----------------+
        """);
}
```
### R1.1
`int`: class mein 40 bachche. `double`: 98.6 bukhar. `String`: "Riya". `boolean`: light jal rahi hai ya nahi.
### R1.2
`2`, `1`, `2.25`.
### R1.3
Do bachchon ke paas ek jaisi copy hai. `equals`: andar likha same hai? Haan. `==`: kya yeh **ek hi** copy hai? Nahi.
### R1.4
Compile error chalne se pehle aata hai, jaise `;` bhoolna. Chalte waqt ki error (runtime) tab aati hai jab program chal raha ho, jaise `10 / 0`.
### R1.5
```java
void main() {
    int s = 3675;
    int gh = s / 3600, min = s % 3600 / 60, sec = s % 60;
    IO.println("%02d:%02d:%02d".formatted(gh, min, sec));
}
```
`%02d` = 2 digit, khaali jagah mein 0.
### P1
```java input=Riya|2|3
void main() {
    final double CHAI = 10, SAMOSA = 15, TAX = 0.05;
    String naam = IO.readln("Naam? ");
    int c = Integer.parseInt(IO.readln("Chai? "));
    int s = Integer.parseInt(IO.readln("Samosa? "));

    double jod = c * CHAI + s * SAMOSA;
    double tax = jod * TAX;
    double kul = jod + tax;

    String cheez = "%-10s %3d %8.2f";
    String line = "%-14s %8.2f";
    IO.println("\n===== CHAI POINT =====");
    IO.println(cheez.formatted("Chai", c, c * CHAI));
    IO.println(cheez.formatted("Samosa", s, s * SAMOSA));
    IO.println(line.formatted("Jod", jod));
    IO.println(line.formatted("Tax 5%", tax));
    IO.println(line.formatted("Kul", kul));
    IO.println(naam + ", phir aana!");
    IO.println(line.formatted("5 mein baanto", kul / 5));
}
```
`"Tax 5%"` bharne wali cheez hai, isliye `%` se dikkat nahi. Agar `formatted` wale text ke andar `%` likhna ho to `%%` likho.
