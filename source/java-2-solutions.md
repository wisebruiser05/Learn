### Q6.1
```java
void main() {
    int umar = 11;
    if (umar < 5) IO.println("chhota");
    else if (umar < 13) IO.println("bachcha");
    else if (umar < 20) IO.println("teen");
    else IO.println("bada");
}
```
### Q6.2
```java
void main() {
    int a = 4, b = 9, c = 7;
    int bada = a;
    if (b > bada) bada = b;
    if (c > bada) bada = c;
    IO.println(bada);
}
```
### Q6.3
```java
boolean leap(int y) {
    return y % 4 == 0 && y % 100 != 0 || y % 400 == 0;
}

void main() {
    IO.println(leap(2024) + " " + leap(1900) + " " + leap(2000));
}
```
### Q6.4
```java
void main() {
    int umar = 65;
    int ticket;
    if (umar < 5) ticket = 0;
    else if (umar >= 60) ticket = 100;
    else ticket = 200;
    int t2 = umar < 5 ? 0 : umar >= 60 ? 100 : 200;
    IO.println(ticket + " " + t2);
}
```
Do se zyada ternary jodna padhne mein mushkil hota hai. Wahan `if` behtar.
### Q7.1
```java
void main() {
    int m = 4;
    int din = switch (m) {
        case 2 -> 28;
        case 4, 6, 9, 11 -> 30;
        default -> 31;
    };
    IO.println(din);
}
```
### Q7.2
```java
void main() {
    double a = 12, b = 5;
    char op = '/';
    double r = switch (op) {
        case '+' -> a + b;
        case '-' -> a - b;
        case '*' -> a * b;
        case '/' -> a / b;
        default -> Double.NaN;        // NaN = number nahi
    };
    IO.println(r);
}
```
### Q7.3
```java
void main() {
    char g = 'D';
    IO.println(switch (g) {
        case 'A' -> "Shaandaar";
        case 'B' -> "Achha";
        case 'C' -> "Mehnat karo";
        default -> "Galat grade";
    });
}
```
### Q7.4
```java
void main() {
    switch (1) {
        case 1: IO.println("Ruko"); break;
        case 2: IO.println("Taiyaar"); break;
    }
    switch (1) {
        case 1 -> IO.println("Ruko");
        case 2 -> IO.println("Taiyaar");
    }
}
```
### Q8.1
```java
void main() {
    for (int i = 1; i <= 10; i++) {
        IO.println("7 x " + i + " = " + 7 * i);
    }
}
```
### Q8.2
```java
void main() {
    int jod = 0;
    for (int i = 1; i <= 100; i++) jod += i;
    IO.println(jod);
}
```
### Q8.3
```java
void main() {
    for (int i = 1; i <= 15; i++) {
        if (i % 15 == 0) IO.print("FizzBuzz ");
        else if (i % 3 == 0) IO.print("Fizz ");
        else if (i % 5 == 0) IO.print("Buzz ");
        else IO.print(i + " ");
    }
    IO.println("");
}
```
15 wali shart sabse upar. Neeche hoti to Fizz pehle jeet jaata.
### Q8.4
```java
void main() {
    int n = 97;
    boolean prime = n > 1;
    for (int i = 2; i * i <= n; i++) {
        if (n % i == 0) { prime = false; break; }
    }
    IO.println(prime);
}
```
`i * i <= n` tak kaafi hai. Usse bada hissedaar ho to uska chhota saathi pehle mil chuka hota.
### Q8.5
```java
void main() {
    agla:
    for (int n = 2; n <= 30; n++) {
        for (int i = 2; i * i <= n; i++) {
            if (n % i == 0) continue agla;
        }
        IO.print(n + " ");
    }
    IO.println("");
}
```
### Q8.6
```java
void main() {
    int n = 12345, ulta = 0;
    while (n > 0) {
        ulta = ulta * 10 + n % 10;
        n /= 10;
    }
    IO.println(ulta);
}
```
### Q9.1
```java
void main() {
    double[] t = {31.5, 28, 35, 30, 27.5};
    double jod = 0, kam = t[0];
    for (double x : t) {
        jod += x;
        kam = Math.min(kam, x);
    }
    IO.println(jod / t.length + " " + kam);
}
```
### Q9.2
```java
void main() {
    int[] a = {1, 2, 3, 4, 5};
    for (int i = 0, j = a.length - 1; i < j; i++, j--) {
        int g = a[i];
        a[i] = a[j];
        a[j] = g;
    }
    IO.println(Arrays.toString(a));
}
```
### Q9.3
```java
void main() {
    int n = 0;
    for (int x : new int[]{3, 8, 3, 1, 8, 3}) if (x == 3) n++;
    IO.println(n);
}
```
### Q9.4
```java
void main() {
    int[] a = {9, 4, 9, 7};
    int bada = Integer.MIN_VALUE, doosra = Integer.MIN_VALUE;
    for (int x : a) {
        if (x > bada) { doosra = bada; bada = x; }
        else if (x < bada && x > doosra) doosra = x;
    }
    IO.println(doosra);
}
```
### Q9.5
```java
void main() {
    int[] a = {1, 2};
    int[] b = a;
    b[0] = 99;
    IO.println(a[0]);
}
```
`a` bhi badal gaya! `b = a` ne tray copy nahi ki, sirf pata diya. Asli copy: `a.clone()` ya `Arrays.copyOf`.
### Q10.1
```java
void main() {
    int[][] t = {{1, 2, 3}, {4, 5, 6}, {7, 8, 9}};
    int jod = 0;
    for (int i = 0; i < 3; i++) jod += t[i][i];
    IO.println(jod);
}
```
### Q10.2
```java
void main() {
    int[][] a = {{1, 2, 3}, {4, 5, 6}};
    int[][] b = new int[3][2];
    for (int i = 0; i < 2; i++)
        for (int j = 0; j < 3; j++) b[j][i] = a[i][j];
    IO.println(Arrays.deepToString(b));
}
```
### Q10.3
```java
void main() {
    char[][] hall = {{'X', 'X'}, {'X', '.'}, {'.', 'X'}};
    int khaali = 0;
    String pehli = "nahi hai";
    for (int i = 0; i < hall.length; i++)
        for (int j = 0; j < hall[i].length; j++)
            if (hall[i][j] == '.' && khaali++ == 0)
                pehli = "line " + i + " kursi " + j;
    IO.println(khaali + ", pehli: " + pehli);
}
```
`khaali++ == 0` pehle purani value dekhta hai, phir badhata hai.
### Q10.4
```java
boolean jeeta(char[][] b, char p) {
    for (int i = 0; i < 3; i++) {
        if (b[i][0] == p && b[i][1] == p && b[i][2] == p) return true;
        if (b[0][i] == p && b[1][i] == p && b[2][i] == p) return true;
    }
    return b[1][1] == p && (b[0][0] == p && b[2][2] == p
                            || b[0][2] == p && b[2][0] == p);
}

void main() {
    char[][] b = {{'X', 'O', 'O'}, {' ', 'X', ' '}, {'O', ' ', 'X'}};
    IO.println(jeeta(b, 'X') + " " + jeeta(b, 'O'));
}
```
### Q11.1
```java
boolean prime(int n) {
    if (n < 2) return false;
    for (int i = 2; i * i <= n; i++) if (n % i == 0) return false;
    return true;
}

void main() {
    for (int i = 1; i <= 20; i++) if (prime(i)) IO.print(i + " ");
    IO.println("");
}
```
### Q11.2
```java
String naamSajao(String s) {
    if (s == null || s.isBlank()) return "";
    s = s.strip().toLowerCase();
    return Character.toUpperCase(s.charAt(0)) + s.substring(1);
}

void main() {
    IO.println(naamSajao("rIYA") + "|" + naamSajao(" "));
}
```
### Q11.3
```java
int max(int a, int b) { return a > b ? a : b; }
int max(int a, int b, int c) { return max(max(a, b), c); }
double max(double a, double b) { return a > b ? a : b; }

void main() {
    IO.println(max(2, 5) + " " + max(7, 1, 3) + " " + max(1.5, 0.2));
}
```
### Q11.4
```java
int jod(int n) { return n <= 0 ? 0 : n + jod(n - 1); }

void main() { IO.println(jod(10) + " " + jod(0)); }
```
0 par 0. Bahut bada n (jaise 100000) dene par `StackOverflowError` aa sakta hai, kyunki har call ek naya kagaz rakhta hai.
### Q11.5
```java
double average(int... n) {
    if (n.length == 0) return 0;
    double jod = 0;
    for (int x : n) jod += x;
    return jod / n.length;
}

void main() { IO.println(average(1, 2) + " " + average()); }
```
### Q11.6
```java
int fib(int n) { return n < 2 ? n : fib(n - 1) + fib(n - 2); }

void main() {
    int a = 0, b = 1;
    for (int i = 0; i < 10; i++) {
        IO.print(a + " ");
        int c = a + b;
        a = b;
        b = c;
    }
    IO.println("");
    for (int i = 0; i < 10; i++) IO.print(fib(i) + " ");
    IO.println("");
}
```
Recursion chhota dikhta hai par wahi hisaab baar-baar karta hai. `fib(45)` par bahut dheema.
### Q12.1
```java
void main() {
    var sb = new StringBuilder();
    for (int i = 1; i <= 5; i++) {
        if (i > 1) sb.append("-");
        sb.append(i);
    }
    IO.println(sb);
}
```
### Q12.2
```java
void main() {
    String[] w = "main ghar gaya".split(" ");
    var sb = new StringBuilder();
    for (int i = w.length - 1; i >= 0; i--) sb.append(w[i]).append(" ");
    IO.println(sb.toString().strip());
}
```
### Q12.3
```java
void main() {
    String s = "aaabbc";
    var sb = new StringBuilder();
    for (int i = 0; i < s.length(); ) {
        int j = i;
        while (j < s.length() && s.charAt(j) == s.charAt(i)) j++;
        sb.append(s.charAt(i)).append(j - i);
        i = j;
    }
    IO.println(sb);
}
```
### Q12.4
```java
void main() {
    var sb = new StringBuilder();
    for (char c : "Namaste Duniya".toCharArray())
        if ("aeiouAEIOU".indexOf(c) < 0) sb.append(c);
    IO.println(sb);
}
```
### R2.1
`for`: ginti pata ho (10 baar). `while`: shart pata ho (jab tak paise hain). `do while`: ek baar to karna hi hai (menu dikhao, phir poochho).
### R2.2
Compile ho jayega, par chalte hi `ArrayIndexOutOfBoundsException`. Index 0, 1, 2 hi hain.
### R2.3
Dono mein copy gayi. `int` ki copy alag number hai. Array ki copy **pate** ki copy hai, aur dono pate ek hi tray par jaate hain.
### R2.4
Jab switch jawab lauta raha ho aur saari values cover na hon.
### R2.5
```java
boolean palindrome(String s) {
    String t = s.replace(" ", "").toLowerCase();
    return new StringBuilder(t).reverse().toString().equals(t);
}

void main() {
    IO.println(palindrome("Naman") + " " + palindrome("chai"));
}
```
### R2.6
```java
void main() {
    int[] a = {1, 4, 7}, b = {2, 3, 9};
    int[] c = new int[a.length + b.length];
    int i = 0, j = 0;
    for (int k = 0; k < c.length; k++) {
        if (j == b.length || i < a.length && a[i] <= b[j]) c[k] = a[i++];
        else c[k] = b[j++];
    }
    IO.println(Arrays.toString(c));
}
```
### P2
```java
double average(int[] m) {
    double jod = 0;
    for (int x : m) jod += x;
    return jod / m.length;
}

char grade(double avg) {
    return avg >= 90 ? 'A' : avg >= 60 ? 'B' : 'C';
}

int topper(int[][] marks) {
    int best = 0;
    for (int i = 1; i < marks.length; i++)
        if (average(marks[i]) > average(marks[best])) best = i;
    return best;
}

void table(String[] naam, int[][] marks) {
    IO.println("Naam    Hin Eng Mat   Avg Grade");
    for (int i = 0; i < naam.length; i++) {
        double avg = average(marks[i]);
        IO.println("%-7s %3d %3d %3d %5.1f %c".formatted(naam[i],
            marks[i][0], marks[i][1], marks[i][2], avg, grade(avg)));
    }
}

void main() {
    String[] naam = {"Riya", "Aman", "Zoya"};
    int[][] marks = {{80, 92, 95}, {55, 48, 61}, {91, 97, 99}};
    table(naam, marks);
    IO.println("Topper: " + naam[topper(marks)]);
    int mat = 0;
    for (int i = 0; i < naam.length; i++) {
        IO.println("%-5s %s".formatted(naam[i],
            "*".repeat((int) average(marks[i]) / 10)));
        mat += marks[i][2];
    }
    IO.println("Mat ka average: %.1f".formatted(
        (double) mat / naam.length));

    // extra: average ke hisaab se kram. Dono array saath badlo.
    for (int i = 0; i < naam.length; i++)
        for (int j = i + 1; j < naam.length; j++)
            if (average(marks[j]) > average(marks[i])) {
                String n = naam[i]; naam[i] = naam[j]; naam[j] = n;
                int[] m = marks[i]; marks[i] = marks[j]; marks[j] = m;
            }
    IO.println("--- kram se");
    table(naam, marks);
}
```
Do alag arrays ko saath sambhalna mushkil laga na? Part 3 mein ek `Student` object mein naam aur marks saath rahenge.
