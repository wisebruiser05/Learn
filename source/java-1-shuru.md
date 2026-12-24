# Is book ko kaise padhein

Yeh book bilkul zero se shuru hoti hai. Python aati hai to aur aasaan lagegi, par zaroori nahi.

1. **Kahani** padho, phir **Code** khud type karo. Copy mat karo.
2. Output pehle **khud socho**, phir chalao.
3. **Practice** karo. Atko to hint dekho. Phir bhi atko to Solutions PDF.
4. Har Part ke baad **Revision Test** aur **Project** zaroor karo.

Sabse zyada time **Part 3 (OOP)** ko do. Java ki jaan wahi hai.

## Study Plan: tick lagate jao

Roz 1 chapter. Lagbhag 2 mahine mein Java pakki.

{{TICKS}}

# Part 1: Shuruaat

## 1. Java kya hai aur pehla program

### Kahani
Tum Hindi mein chitthi likhte ho. Japan, France, Russia, har jagah ek **anuvaadak (translator)** baitha hai jo use wahan ki bhasha mein padh deta hai. Chitthi ek, padhne wale sab. Java aisi hi hai: **ek baar likho, kahin bhi chalao**.

### Matlab kya hai
- **`.java` file** = tumhari chitthi (source code).
- **`javac`** = compiler, jo use **bytecode** (`.class`) banata hai.
- **JVM** = har computer par baitha anuvaadak, jo bytecode chalata hai.
- **JDK** = poora auzaar box: compiler + JVM + taiyaar code. Ise install karna hai.

Java kahan chalti hai? Banks, badi companies ke servers, Android apps, Minecraft.

**Install:** `adoptium.net` se naya **LTS** JDK lo (LTS = lambe time tak support). Terminal mein `java -version` likho. Version dikhe to taiyaar!

### Code
File `Main.java` banao:

```java
void main() {
    IO.println("Namaste Java!");
    IO.println(5 + 3);
}
```

Terminal mein `java Main.java` likho. Bas!

Purani aur badi projects mein yahi program aise dikhta hai:

```java
public class Namaste {
    public static void main(String[] args) {
        System.out.println("Namaste Java!");
    }
}
```

### Line by line
- `void main()` = program yahan se shuru hota hai.
- `{ }` = shuru aur khatam. Python mein yeh kaam space karte hain.
- `;` = line khatam, jaise vaakya mein poorn viraam.
- `IO.println` = print karo aur nayi line par jao.
- Doosra wala purana (classic) tareeka hai. Har shabd ka matlab Part 3 mein samjhoge. Chhota wala Java 25 se pakka aaya.

### Galti mat karna
`;` bhoolna sabse aam galti hai:

```java fail
void main() {
    IO.println("Hi")
}
```

Java ne **chalane se pehle** hi pakad liya. Yeh **compile error** hai. Aur dhyan do: `Main` aur `main` alag hain, bada-chhota akshar farak karta hai.

### Yaad rakho
Likho `.java`, compiler bytecode banaye, JVM chalaye.

### Practice
Q1.1 Apna naam aur class do alag lines mein print karo.
Q1.2 JDK, JVM aur bytecode ko khaane ki kahani se samjhao.
Q1.3 `IO.print` aur `IO.println` mein kya farak hai? Chala kar dekho.
Q1.4 Is program mein 4 galtiyan dhoondo: `void Main() { IO.println('Hello') `

## 2. Variables aur types

### Kahani
Rasoi mein dabbe hain: ek par "chini", ek par "daal". Chini ke dabbe mein daal nahi daalte. Java mein bhi har dabbe par likhna padta hai ki **andar kis tarah ki cheez** aayegi.

### Matlab kya hai
**Variable** = naam wala dabba. **Type** = dabbe mein kya aa sakta hai.

| Type | Kya | Example |
|---|---|---|
| `int` | poora number | `25` |
| `long` | bahut bada number | `9_000_000_000L` |
| `double` | dashamlav wala | `99.5` |
| `boolean` | haan ya nahi | `true` |
| `char` | ek akshar | `'A'` |
| `String` | text | `"Riya"` |

Pehle 5 **primitive** hain (chhote, seedhe). `String` ek **object** hai (Part 3).

### Code
```java
void main() {
    int umar = 11;
    double wazan = 32.5;
    boolean dost = true;
    char grade = 'A';
    String naam = "Riya";
    long tare = 9_000_000_000L;

    umar = umar + 1;                 // badal sakte ho
    var sheher = "Pune";             // Java khud samjha: String
    final int DIN = 7;               // kabhi nahi badlega

    IO.println(naam + " " + umar + " " + wazan);
    IO.println(dost + " " + grade + " " + tare);
    IO.println(sheher + " " + DIN);
}
```

### Line by line
- `int umar = 11;` = type, naam, value.
- `9_000_000_000L` mein `_` sirf padhne ke liye. `L` matlab `long`.
- `var` = type Java khud dekh le. Par baad mein type **badal nahi sakta**.
- `final` = pakka. Badloge to error.
- `//` ke baad likha sirf insaan ke liye hai (comment).

### Galti mat karna
Galat dabbe mein galat cheez:

```java fail
void main() {
    int umar = 11;
    umar = "gyarah";
}
```

`'A'` (char) aur `"A"` (String) alag hain. Aur bina value diye variable padhoge to bhi compile error.

### Yaad rakho
Type, naam, value. Type kabhi nahi badalta.

### Practice
Q2.1 Apne school ke 5 variables banao: naam, bachche, fees, khula hai ya nahi, section.
Q2.2 Do variables `a = 5` aur `b = 9` ki values aapas mein badlo.
Q2.3 `var x = 10; x = 2.5;` chalega? Kyun?
Q2.4 Kaunsa type loge: phone number, taapmaan, desh ki aabaadi, paas/fail? Kaaran do.

## 3. Hisaab aur operators

### Kahani
7 laddoo, 2 bachche. Har ek ko 3 mile, 1 bacha. Java ka `int` **laddoo todta nahi**: `7 / 2` ka jawab `3` hai!

### Matlab kya hai
- `+ - * /` = jod, ghatao, guna, bhaag. `%` = bacha hua (remainder).
- `+=`, `-=`, `++`, `--` = chhote raaste.
- `== != < > <= >=` = tulna, jawab `true` ya `false`.
- **Casting** = type badalna: `(int) 3.9` se `3`.
- **Overflow** = dabba chhota, cheez badi. Chupchaap galat jawab!

### Code
```java
void main() {
    IO.println(7 / 2);
    IO.println(7 / 2.0);
    IO.println(7 % 2);
    IO.println((int) 3.9);
    IO.println(Math.round(3.9));

    int score = 10;
    score += 5;
    score++;
    IO.println(score);

    IO.println(Math.max(4, 9) + " " + Math.pow(2, 10)
               + " " + Math.sqrt(49));

    int bada = Integer.MAX_VALUE;
    IO.println(bada + " + 1 = " + (bada + 1));
    IO.println(0.1 + 0.2);
    IO.println(new BigDecimal("0.1").add(new BigDecimal("0.2")));
}
```

### Line by line
- Dono `int` to jawab bhi `int`. Ek bhi `double` ho to jawab `double`.
- `(int) 3.9` kaat deta hai, `Math.round` sahi se gol karta hai.
- `int` ki had 2147483647 hai. Uske aage ghoom kar **minus** mein chala gaya!
- `0.1 + 0.2` thoda ajeeb. Paise ke liye `BigDecimal` lo, text se banakar.

### Galti mat karna
`int / 0` par program toot jaata hai:

```java fail
void main() {
    IO.println(10 / 0);
}
```

Paise `double` mein mat rakho. `long` mein paise (1 rupaya = 100) ya `BigDecimal`. Aur overflow ka dar ho to `Math.addExact` lo, woh chupchaap galat jawab dene ki jagah error deta hai.

### Yaad rakho
int / int = int. Badi ginti = long. Paisa = BigDecimal.

### Practice
Q3.1 135 minute ko ghante aur minute mein badlo.
Q3.2 Number `n = 48` even hai ya odd, `true`/`false` print karo.
Q3.3 3 marks `80, 91, 76` ka average dashamlav ke saath nikaalo.
Q3.4 `5 + 3 * 2` aur `(5 + 3) * 2` ka jawab socho, phir chalao.
Q3.5 Teen digit ke number `372` ke digits ka jod nikaalo.

## 4. String: text ka khel

### Kahani
String moti ki maala hai. Har moti ka number hai, **0 se shuru**. Aur yeh maala pakki hai: badalni ho to nayi maala banti hai.

### Matlab kya hai
- **String** = akshar ki line.
- **Index** = kis jagah, 0 se.
- **Immutable** = badal nahi sakti. Har method nayi String deta hai.

### Code
```java
void main() {
    String s = "  Namaste Duniya  ";
    String t = s.strip();
    IO.println(t.length() + " " + t.charAt(0) + " " + t.indexOf("Dun"));
    IO.println(t.substring(0, 7) + "|" + t.toUpperCase());
    IO.println(t.replace("Duniya", "Java") + " " + t.contains("ste"));
    IO.println("a,b,c".split(",").length + " "
               + String.join("-", "x", "y", "z") + " " + "ha".repeat(3));

    String a = "chai";
    String b = new String("chai");
    IO.println((a == b) + " " + a.equals(b));
    IO.println("Chai".equalsIgnoreCase(a) + " " + "".isEmpty()
               + " " + "  ".isBlank());
}
```

### Line by line
- `substring(0, 7)` = 0 se 6 tak. 7 shaamil nahi.
- `==` poochhta hai "**same dabba** hai kya?", `equals` poochhta hai "andar **same likha** hai kya?".
- `isEmpty` = bilkul khaali. `isBlank` = sirf space bhi chalega.

### Galti mat karna
String ko kabhi `==` se mat milao. Kabhi `true`, kabhi `false` aayega aur bug dhoondte reh jaoge. Hamesha `equals`.

`s.toUpperCase();` akela likhne se `s` nahi badalta. Jawab pakdo: `s = s.toUpperCase();`

### Yaad rakho
Index 0 se. Tulna `equals` se. String badalti nahi, nayi banti hai.

### Practice
Q4.1 "riya sharma" se "Riya" banao (sirf pehla naam, pehla akshar bada).
Q4.2 Email `riya@mail.com` se `@` ke baad wala hissa nikaalo.
Q4.3 "level" ulta padhne par same hai? `new StringBuilder(s).reverse()` se check karo.
Q4.4 "java is fun, java is fast" mein "java" kitni baar hai? `split` ya `replace` se.

## 5. Poochho aur sundar dikhao

### Kahani
Dukaandaar poochhta hai: "Kya chahiye?" Tum bolte ho, woh **saaf bill** deta hai jisme sab ek line mein seedha likha ho. Program bhi pehle poochhe, phir sundar dikhaye.

### Matlab kya hai
- `IO.readln("...")` = sawaal dikhao, jawab **String** mein lo.
- `Integer.parseInt`, `Double.parseDouble` = text se number.
- `formatted` = text ke andar jagah chhodo aur bharo.

| Nishaan | Matlab |
|---|---|
| `%s` | koi bhi cheez, text ki tarah |
| `%d` | poora number |
| `%.2f` | dashamlav ke baad 2 digit |
| `%5d`, `%-10s` | chaudai: daayein ya baayein chipka |

### Code
```java input=Riya|3|12.5
void main() {
    String naam = IO.readln("Naam? ");
    int kitne = Integer.parseInt(IO.readln("Kitne pen? "));
    double daam = Double.parseDouble(IO.readln("Ek ka daam? "));

    IO.println("");
    IO.println("%-10s %5s %8s".formatted("Cheez", "Ginti", "Kul"));
    IO.println("%-10s %5d %8.2f".formatted("Pen", kitne, kitne * daam));

    String bill = """
        Shukriya %s!
          Phir aana.
        """.formatted(naam);
    IO.print(bill);
}
```

### Line by line
- Teeno sawaal ek line mein dikh rahe hain, kyunki yahan jawab file se aaye. Tumhare terminal mein har jawab ke baad Enter dabega.
- `%-10s` = 10 jagah, baayein chipka. Isse column seedhe bante hain.
- `"""` = **text block**, kai line ka text jaisa dikhe waisa.

### Galti mat karna
User "teen" likh de to?

```java fail
void main() {
    int n = Integer.parseInt("teen");
}
```

Ise sambhalna Chapter 27 mein seekhenge. Purane code mein `Scanner` dikhega: `new Scanner(System.in).nextInt()`. Kaam wahi hai.

### Yaad rakho
readln text deta hai, parseInt number banata hai, formatted sajata hai.

### Practice
Q5.1 Do number poochho aur jod batao.
Q5.2 Celsius poochho, Fahrenheit 1 digit dashamlav ke saath dikhao.
Q5.3 3 cheezon ki price list banao jisme daam ek column mein seedhe hon.
Q5.4 Text block se apna address card banao.

## Revision Test 1

R1.1 `int`, `double`, `String`, `boolean`: har ek ka ek asli example do.
R1.2 `9 / 4`, `9 % 4`, `9 / 4.0` ke jawab bina chalaye batao.
R1.3 `==` aur `equals` ka farak kahani se samjhao.
R1.4 Compile error aur chalte waqt ki error mein kya farak hai? Ek-ek example.
R1.5 3675 second ko ghanta, minute, second mein badal kar `01:01:15` dikhao.

## Project 1: Chai ki Dukaan ka Bill

**Goal:** Do cheezon ki ginti poochho aur saaf bill banao, tax ke saath.

**Kaise dikhega:**

```text
===== CHAI POINT =====
Chai         2    20.00
Samosa       3    45.00
Jod               65.00
Tax 5%             3.25
Kul               68.25
Riya, phir aana!
```

**Niyam:**

- Naam, chai ki ginti aur samosa ki ginti user se lo.
- Chai 10 rupaye, samosa 15 rupaye. Daam `final` ho.
- Saare number ek seedhe column mein.

**Steps:**

1. Teen cheezein poochho.
2. Hisaab karo aur variables mein rakho.
3. `formatted` se line banao. Pehle ek line sahi karo, phir baaki.

**Extra challenge:** 5 logon mein bill baanto aur har ek ka hissa dikhao.
