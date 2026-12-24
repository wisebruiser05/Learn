# Part 2: Faisle, dohraana aur methods

## 6. if aur else: faisla

### Kahani
Subah khidki dekho. Baarish hai to chhata. Dhoop hai to topi. Kuch nahi to seedha bhaago! Program bhi aise faisle karta hai.

### Matlab kya hai
- `if (shart)` = shart `true` ho to karo. `else if`, `else` = warna.
- `&&` = dono sach. `||` = ek bhi sach. `!` = ulta.
- **Ternary** `shart ? a : b` = ek line ka faisla.

### Code
```java
void main() {
    int marks = 72;
    boolean haazir = true;

    if (marks >= 90 && haazir) {
        IO.println("Shaandaar");
    } else if (marks >= 40 && haazir) {
        IO.println("Paas");
    } else {
        IO.println("Phir koshish karo");
    }

    String nateeja = marks % 2 == 0 ? "even" : "odd";
    IO.println(nateeja);

    String naam = null;
    IO.println(naam != null && naam.length() > 3);
}
```

### Line by line
- Upar se neeche check hota hai. Pehla sach mila, baaki chhod diya.
- `null` = dabbe mein **kuch bhi nahi**.
- `&&` mein pehla hi `false` ho to doosra dekha hi nahi jaata. Isliye `naam.length()` par program toota nahi.

### Galti mat karna
`null` par method bulana Java ki sabse mashhoor error hai:

```java fail
void main() {
    String naam = null;
    IO.println(naam.length());
}
```

Ek aur: `if (x = 5)` nahi, `if (x == 5)`. Ek `=` rakhna hai, do `==` poochhna.

### Yaad rakho
Upar se neeche, pehla sach jeeta. null se pehle check.

### Practice
Q6.1 Umar se batao: 5 se kam "chhota", 13 se kam "bachcha", 20 se kam "teen", baaki "bada".
Q6.2 Teen numbers mein sabse bada nikaalo, bina `Math.max` ke.
Q6.3 Leap year check: 4 se bhaag ho, par 100 se nahi, ya 400 se ho. 2024, 1900, 2000 par chalao.
Q6.4 Movie ticket: 5 se kam muft, 60 ya zyada aadha, baaki 200 rupaye. Ternary se bhi likho.

## 7. switch: bahut saare raaste

### Kahani
Lift mein button dabao: 1 dabaya to pehli manzil, 2 to doosri. Har button ka apna raasta. 10 baar `if else` likhne se achha ek **switch**.

### Matlab kya hai
- `switch (cheez)` = value dekho, sahi raaste jao.
- `case A, B ->` = in values par yeh karo.
- `default ->` = koi na mile to.
- Naya switch **jawab lauta** sakta hai. `yield` = lamba kaam karke jawab do.

### Code
```java
void main() {
    String din = "sat";
    int ghante = switch (din) {
        case "sat", "sun" -> 0;
        case "wed" -> 4;
        default -> {
            IO.println("Aam din");
            yield 6;
        }
    };
    IO.println("School " + ghante + " ghante");

    int signal = 2;
    switch (signal) {
        case 1 -> IO.println("Ruko");
        case 2 -> IO.println("Taiyaar");
        case 3 -> IO.println("Jao");
        default -> IO.println("Signal kharab");
    }
}
```

### Line by line
- `case "sat", "sun"` = dono par ek hi jawab.
- Jawab wala switch hai, isliye aakhir mein `;` aur **har value ka jawab** zaroori. `default` nahi likhoge to compile error.

### Galti mat karna
Purane code mein `case 1:` aur `break;` dikhega. `break` bhool gaye to agla case bhi chal jaata hai:

```java
void main() {
    switch (1) {
        case 1: IO.println("Ruko");
        case 2: IO.println("Taiyaar");
    }
}
```

Ek par do line! `->` wala likho, yeh galti hogi hi nahi.

### Yaad rakho
Kai fixed raaste ho to switch. Hamesha `->`.

### Practice
Q7.1 Mahine ke number se uske din batao (Feb = 28).
Q7.2 Calculator: `a`, `b` aur `char op` (`+ - * /`) se jawab nikaalo.
Q7.3 Grade 'A', 'B', 'C' se sandesh do. Anjaan grade par "Galat grade".
Q7.4 Upar wala `break` ke bina ka code theek karo, do tareeke se.

## 8. Loops: baar-baar

### Kahani
Teacher ne kaha: "100 baar likho: main shor nahi karunga." Haath dukh jayega! Computer ko bolo, woh thakta nahi.

### Matlab kya hai
- `for (shuru; shart; aage)` = pata ho kitni baar.
- `while (shart)` = jab tak sach.
- `do { } while (shart)` = kam se kam ek baar zaroor.
- `break` = loop chhodo. `continue` = yeh wala chhodo, agla lo.

### Code
```java
void main() {
    for (int i = 1; i <= 5; i++) {
        if (i == 3) continue;
        IO.print(i + " ");
    }
    IO.println("");

    int paise = 100, din = 0;
    while (paise < 1000) {
        paise *= 2;
        din++;
    }
    IO.println(din + " din mein " + paise);

    for (int line = 1; line <= 3; line++) {
        IO.println(" ".repeat(3 - line) + "* ".repeat(line));
    }

    bahar:
    for (int a = 1; a < 10; a++) {
        for (int b = 1; b < 10; b++) {
            if (a * b == 42) {
                IO.println(a + " x " + b);
                break bahar;
            }
        }
    }
}
```

### Line by line
- `int i = 1` ek baar, `i <= 5` har baar pehle check, `i++` har baar baad mein.
- `bahar:` ek naam (label) hai. `break bahar` dono loops se nikal gaya. Bina naam ke sirf andar wala tootta.

### Galti mat karna
Aage badhna bhool gaye to loop **kabhi nahi rukta**. `while (i < 5) { IO.println(i); }` mein `i++` nahi hai. Terminal mein `Ctrl + C` se roko.

Aur `for (...);` ke peeche `;` mat lagao. Loop khaali ghoomega.

### Yaad rakho
Ginti pata = for. Shart pata = while. Aage badhna mat bhoolo.

### Practice
Q8.1 7 ka table print karo.
Q8.2 1 se 100 ka jod loop se nikaalo.
Q8.3 FizzBuzz 1 se 15: 3 par Fizz, 5 par Buzz, dono par FizzBuzz.
Q8.4 97 prime hai? Loop se batao.
Q8.5 2 se 30 ke saare prime numbers ek line mein print karo.
Q8.6 `12345` ko ulta karke `54321` banao, String use kiye bina.

## 9. Array: ek line mein kai dabbe

### Kahani
Ande ki tray mein 6 jagah. Jagah **pehle se tay**, har jagah ka number. Saatva anda nahi aayega. **Array** wahi tray hai.

### Matlab kya hai
- `int[]` = int ki tray. `{10, 20}` = bhari hui. `new int[5]` = khaali, sab `0`.
- `.length` = kitni jagah (bracket nahi!).
- **for-each** `for (int x : tray)` = ek-ek karke sab.
- Size baad mein **nahi badalta**. Badalna ho to `ArrayList` (Chapter 31).

### Code
```java
void main() {
    int[] marks = {72, 95, 60, 88};
    marks[2] = 65;
    IO.println(marks.length + " " + marks[0] + " "
               + marks[marks.length - 1]);

    int jod = 0, bada = marks[0];
    for (int m : marks) {
        jod += m;
        if (m > bada) bada = m;
    }
    IO.println("Jod " + jod + ", sabse bada " + bada);

    String[] naam = new String[2];
    IO.println(naam[0]);

    Arrays.sort(marks);
    IO.println(Arrays.toString(marks));
    IO.println(marks);
}
```

### Line by line
- `new String[2]` mein `null` bhare hain, `int` mein `0` hote.
- `Arrays.toString` se andar dikhta hai. Seedha `IO.println(marks)` ajeeb text deta hai: type aur ek code. Yeh aakhri line har baar alag ho sakti hai.

### Galti mat karna
```java fail
void main() {
    int[] tray = {1, 2, 3};
    IO.println(tray[3]);
}
```

3 cheezein hain to index 0, 1, 2. Aakhri hamesha `length - 1`.

### Yaad rakho
Size fixed, index 0 se, dikhana `Arrays.toString` se.

### Practice
Q9.1 5 taapmaan ka average aur sabse kam nikaalo.
Q9.2 Array ko ulta karo, naya array banaye bina.
Q9.3 `{3, 8, 3, 1, 8, 3}` mein 3 kitni baar hai?
Q9.4 Doosra sabse bada number nikaalo.
Q9.5 `int[] b = a;` ke baad `b[0] = 99` karo. `a` mein kya hua? Kyun?

## 10. 2D array aur Arrays ke auzaar

### Kahani
Cinema hall: 3 line, har line mein 4 kursi. Kursi dhoondne ke liye do number chahiye: **line** aur **kursi**. Yeh 2D array hai: tray ke andar tray.

### Matlab kya hai
- `int[][] hall = new int[3][4]` = 3 line, 4 column.
- `hall[1][2]` = doosri line, teesri kursi.
- `Arrays` class: `sort`, `fill`, `copyOf`, `equals`, `binarySearch`, `deepToString`.

### Code
```java
void main() {
    char[][] hall = new char[3][4];
    for (char[] line : hall) Arrays.fill(line, '.');
    hall[1][2] = 'X';
    for (char[] line : hall) IO.println(new String(line));

    int[][] marks = {{80, 90}, {70, 60}};
    for (int i = 0; i < marks.length; i++) {
        int jod = 0;
        for (int m : marks[i]) jod += m;
        IO.println("Bachcha " + i + ": " + jod);
    }
    IO.println(Arrays.deepToString(marks));

    int[] a = {5, 2, 9};
    int[] b = Arrays.copyOf(a, 5);
    Arrays.sort(a);
    IO.println(Arrays.toString(b) + " " + Arrays.binarySearch(a, 9));
    IO.println(Arrays.equals(new int[]{1, 2}, new int[]{1, 2}));
}
```

### Line by line
- Bahar wala loop line par, andar wala kursi par.
- `copyOf(a, 5)` ne asli copy banayi aur baaki mein 0 bhara.
- `binarySearch` index deta hai, par array pehle **sorted** hona chahiye.

### Galti mat karna
Do array ko `==` se mat milao, `Arrays.equals` lo. 2D ke liye `Arrays.deepEquals`.

### Yaad rakho
Pehla number line, doosra column.

### Practice
Q10.1 3x3 table ke tirchhe (diagonal) numbers ka jod nikaalo.
Q10.2 2x3 matrix ko ghuma kar 3x2 banao (line ban jaye column).
Q10.3 Hall mein khaali kursi gino aur pehli khaali ka pata batao.
Q10.4 Tic-tac-toe board mein check karo ki 'X' kisi line mein jeeta ya nahi.

## 11. Methods: apni machine banao

### Kahani
Juicer mein phal daalo, juice milta hai. Baar-baar haath se nahi nichodna. **Method** bhi machine hai: kuch do, kaam kare, kuch wapas de.

### Matlab kya hai
- `int jodo(int a, int b)` = lautane ka type, naam, kya chahiye.
- `return` = jawab wapas. `void` = kuch wapas nahi.
- **Overloading** = ek naam, alag parameters.
- **Varargs** `int... n` = jitne chaho utne do.
- **Pass by value** = method ko hamesha **copy** milti hai.

### Code
```java
int jodo(int a, int b) { return a + b; }
double jodo(double a, double b) { return a + b; }

int sabJodo(int... n) {
    int jod = 0;
    for (int x : n) jod += x;
    return jod;
}

void badlo(int x, int[] tray) {
    x = 100;
    tray[0] = 100;
}

int ghatte(int n) {                 // recursion: khud ko bulana
    if (n <= 1) return 1;
    return n * ghatte(n - 1);
}

void main() {
    IO.println(jodo(2, 3) + " " + jodo(2.5, 3));
    IO.println(sabJodo(1, 2, 3, 4) + " " + sabJodo());

    int x = 1;
    int[] tray = {1};
    badlo(x, tray);
    IO.println(x + " " + tray[0]);
    IO.println(ghatte(5));
}
```

### Line by line
- Java ne parameters dekh kar sahi `jodo` chuna.
- `x` nahi badla, kyunki copy mili thi. `tray` ka andar badal gaya, kyunki **pate ki copy** mili, aur dono pate ek hi ghar ke hain.
- `ghatte(5)` = 5 x 4 x 3 x 2 x 1. Recursion mein rukne ki shart zaroori.

### Galti mat karna
Har raaste se `return` chahiye:

```java fail
int bada(int a, int b) {
    if (a > b) return a;
}
void main() { IO.println(bada(1, 2)); }
```

`a > b` na ho to kya lautaye? Java ne pakad liya.

### Yaad rakho
Ek method, ek kaam, saaf naam. Copy jaati hai.

### Practice
Q11.1 `boolean prime(int n)` likho aur 1 se 20 tak chalao.
Q11.2 `String naamSajao(String)` jo "rIYA" ko "Riya" kare.
Q11.3 `max` ko 2 int, 3 int aur 2 double ke liye overload karo.
Q11.4 Recursion se 1 se n tak ka jod nikaalo. `n = 0` par kya?
Q11.5 `average(int... n)` banao jo khaali hone par bhi na toote.
Q11.6 Fibonacci ke pehle 10 number: loop se aur recursion se.

## 12. StringBuilder: text jodne ki machine

### Kahani
Diwaar banani hai. Har eent ke baad **poori diwaar phir se** banaoge? Nahi! Usi mein eent jodoge. String `+` har baar nayi diwaar banata hai. `StringBuilder` usi mein jodta hai.

### Matlab kya hai
- `append` = aakhir mein jodo. `insert` = beech mein. `reverse` = ulta. `setLength` = chhota karo.
- `toString()` = ab pakki String do.
- Do-teen cheez ke liye `+` theek hai. **Loop mein** `StringBuilder`.

### Code
```java
void main() {
    var sb = new StringBuilder();
    for (int i = 1; i <= 5; i++) {
        sb.append(i).append(", ");
    }
    sb.setLength(sb.length() - 2);        // aakhri ", " hatao
    sb.insert(0, "[").append("]");
    IO.println(sb);
    IO.println(new StringBuilder("chai").reverse());

    int n = 20_000;
    long t = System.nanoTime();
    String s = "";
    for (int i = 0; i < n; i++) s += "x";
    long plus = System.nanoTime() - t;

    t = System.nanoTime();
    var b = new StringBuilder();
    for (int i = 0; i < n; i++) b.append("x");
    long builder = System.nanoTime() - t;
    IO.println("Same text: " + s.contentEquals(b));
    IO.println("Builder 10 guna se tez: " + (plus > 10 * builder));
}
```

### Line by line
- `append` khud ko lautata hai, isliye `.append().append()` jod sakte ho (**chaining**).
- `System.nanoTime()` ghadi hai. Pehle aur baad ka farak = kitna time.

### Galti mat karna
`sb.equals(doosra)` andar ka text **nahi** milata. `sb.toString().equals(...)` ya `contentEquals` lo.

### Yaad rakho
Loop mein text jodna = StringBuilder.

### Practice
Q12.1 Loop se `1-2-3-4-5` banao, aakhir mein `-` na ho.
Q12.2 Vaakya ke shabdon ka kram ulto: "main ghar gaya" se "gaya ghar main".
Q12.3 "aaabbc" ko "a3b2c1" banao.
Q12.4 Ek String se saare vowels (a, e, i, o, u) hatao.

## Revision Test 2

R2.1 `for`, `while`, `do while`: har ek kab?
R2.2 `int[] a = new int[3]; a[3] = 5;` mein kya hoga?
R2.3 Method ke andar `int` badla, bahar nahi badla. Array ka andar badla, bahar bhi badla. Kyun?
R2.4 `switch` mein `default` kab zaroori hai?
R2.5 `boolean palindrome(String s)` likho jo space aur bade-chhote akshar na dekhe.
R2.6 Do sorted arrays `{1,4,7}` aur `{2,3,9}` ko ek sorted array mein milao, `sort` ke bina.

## Project 2: Class ka Marks Register

**Goal:** Bachchon ke marks ki table, average, topper aur stars wala graph.

**Kaise dikhega:**

```text
Naam    Hin Eng Mat   Avg Grade
Riya     80  92  95  89.0 B
Aman     55  48  61  54.7 C
Zoya     91  97  99  95.7 A
Topper: Zoya
Riya  ********
Aman  *****
Zoya  *********
Mat ka average: 85.0
```

**Niyam:**

- Naam `String[]` mein, marks `int[][]` mein.
- Alag methods: `average`, `grade`, `topper`.
- Grade: 90 ya upar A, 60 ya upar B, baaki C.
- Har star = 10 marks.

**Steps:**

1. Arrays banao aur ek bachche ki line print karo.
2. Methods banao aur baari-baari test karo.
3. Loop lagao, phir topper aur graph.

**Extra challenge:** Table average ke hisaab se bade se chhote mein dikhao.
