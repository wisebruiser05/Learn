# Part 4: Errors, Generics, Collections aur Files

## 27. Exceptions: gadbad sambhalo

### Kahani
Cycle chalate waqt girne ka dar hai, to **helmet** pehente ho. Girna band nahi hota, par sir bach jaata hai. `try/catch` program ka helmet hai.

### Matlab kya hai
- **Exception** = chalte waqt ki gadbad, ek object ki tarah.
- `try` = khatre wala kaam. `catch` = gir gaye to. `finally` = har haal mein.
- `throw` = khud gadbad batao. `throws` = "mere yahan yeh ho sakti hai".

| Tarah | Example | Java zabardasti sambhalwata hai? |
|---|---|---|
| **Checked** | `IOException` | Haan |
| **Unchecked** (`RuntimeException`) | `NullPointerException` | Nahi, code theek karo |
| **Error** | `OutOfMemoryError` | Nahi, pakadna bhi mat |

### Code
```java
int padho(String s) {
    try {
        int n = Integer.parseInt(s);
        return 100 / n;
    } catch (NumberFormatException e) {
        IO.println("Number nahi: " + e.getMessage());
        return -1;
    } catch (ArithmeticException e) {
        IO.println("Zero se bhaag nahi");
        return -2;
    } finally {
        IO.println("(check poora)");
    }
}

String file(String naam) throws IOException {
    return Files.readString(Path.of(naam));
}

void main() {
    IO.println(padho("5"));
    IO.println(padho("chai"));
    IO.println(padho("0"));
    try {
        file("nahi.txt");
    } catch (IOException e) {
        IO.println(e.getClass().getSimpleName() + ": " + e.getMessage());
    }
}
```

### Line by line
- Error aate hi `try` ka baaki code chhoot jaata hai, seedha sahi `catch`.
- `finally` `return` ke **baad bhi** chala.
- `file` ne `throws IOException` likha, to bulane wale ko `try` lagana ya aage `throws` likhna pada.
- Dono ka kaam ek ho to `catch (A | B e)`.

### Galti mat karna
Khaali catch sabse buri aadat: `catch (Exception e) {}`. Gadbad hui, kisi ko pata nahi! Kam se kam log karo. Aur `catch (Exception e)` pehle likhoge to neeche wale kabhi nahi chalenge (compile error).

### Yaad rakho
Wahi pakdo jise theek kar sakte ho. Baaki upar jaane do.

### Practice
Q27.1 User ka text number banao. Galat ho to 0 maan lo.
Q27.2 Array se index lene wala `lao(int[] a, int i)`: galat index par saaf sandesh.
Q27.3 `try` mein `return 1`, `finally` mein print. Kram socho, phir chalao.
Q27.4 Checked ya unchecked: file nahi mili, null, galat umar, internet band?
Q27.5 User jab tak sahi number na de, poochhte raho (3 koshish).

## 28. Apni exception aur try-with-resources

### Kahani
Darwaza khola to band bhi karna hai. Bhool jaate ho? **Khud band hone wala** darwaza lagao. `try (...)` wahi hai.

### Matlab kya hai
- Apni exception = `class X extends RuntimeException`. Naam se hi pata chale kya hua.
- **Cause** = asli wajah ko andar rakhna, taaki kho na jaye.
- **try-with-resources** = `AutoCloseable` cheez apne aap `close()`.

### Code
```java
class PaiseKamException extends RuntimeException {
    final int kitneKam;

    PaiseKamException(int kitneKam) {
        super(kitneKam + " rupaye kam hain");
        this.kitneKam = kitneKam;
    }
}

class Nal implements AutoCloseable {
    final String naam;
    Nal(String naam) {
        this.naam = naam;
        IO.println(naam + " khula");
    }
    @Override public void close() { IO.println(naam + " band"); }
}

void khareedo(int jeb, int daam) {
    if (jeb < daam) throw new PaiseKamException(daam - jeb);
}

void main() {
    try (var a = new Nal("Nal 1"); var b = new Nal("Nal 2")) {
        khareedo(30, 50);
    } catch (PaiseKamException e) {
        IO.println(e.getMessage() + " -> " + e.kitneKam);
    }

    try {
        try {
            Integer.parseInt("x");
        } catch (NumberFormatException e) {
            throw new IllegalStateException("Config kharab", e);
        }
    } catch (IllegalStateException e) {
        IO.println(e.getMessage() + ", wajah: "
                   + e.getCause().getClass().getSimpleName());
    }
}
```

### Line by line
- Dono nal **ulte kram** mein band hue, aur `catch` se **pehle**.
- `kitneKam` field se bulane wala faisla le sakta hai, text todna nahi padta.
- `new IllegalStateException("...", e)` ne asli wajah saath rakhi.

### Galti mat karna
`throw new MeriException("Galat hua")` mein purani `e` nahi di to asli wajah hamesha ke liye gayab. Aur exception ko `if` ki jagah roz ke kaam mein mat lo, dheema aur uljha hua hota hai.

### Yaad rakho
Naam se samajh aaye, wajah saath jaye, khula to band ho.

### Practice
Q28.1 `UmarGalatException` banao aur `vote(int umar)` mein use karo.
Q28.2 `Timer implements AutoCloseable` jo band hone par bataye ki kaam hua.
Q28.3 Checked wali apni exception banao. Bulane wale ke code mein kya farak pada?
Q28.4 `catch (Exception e) { throw new RuntimeException("Error"); }` mein kya galat hai? Theek karo.

## 29. Generics: kisi bhi cheez ka dabba

### Kahani
Tiffin dabba khaana koi bhi rakh le, par label laga do: "sirf roti". Label ho to nikaalte waqt **pata hai** andar kya hai. `<String>` wahi label hai.

### Matlab kya hai
- **Generic** = type baad mein tay karo. `class Dabba<T>`: `T` khaali jagah hai.
- `Dabba<String>` = ab T matlab String.
- Fayda: galat cheez **compile** ke waqt hi pakdi jaati hai.
- Primitive nahi chalta: `int` ki jagah `Integer`. Java khud badalta hai (**autoboxing**).

### Code
```java
class Dabba<T> {
    private T cheez;
    void rakho(T c) { cheez = c; }
    T nikalo() { return cheez; }
}

record Jodi<A, B>(A pehla, B doosra) {
    Jodi<B, A> ulta() { return new Jodi<>(doosra, pehla); }
}

<T> T aakhri(List<T> list) {
    return list.get(list.size() - 1);
}

void main() {
    var d = new Dabba<String>();
    d.rakho("roti");
    IO.println(d.nikalo().toUpperCase());

    var j = new Jodi<>("Riya", 11);
    IO.println(j + " " + j.ulta());
    IO.println(aakhri(List.of(1, 2, 3)) + aakhri(List.of("a", "b")));

    Integer a = 1000, b = 1000;
    IO.println((a == b) + " " + a.equals(b));
}
```

### Line by line
- `d.nikalo()` seedha String deta hai, casting nahi chahiye.
- `<T> T aakhri(...)` = generic method. Pehla `<T>` batata hai ki T khaali jagah hai.
- `new Jodi<>` mein `<>` khaali: Java khud samajh leta hai.
- `Integer` bhi object hai! `==` par `false`. Hamesha `equals`.

### Galti mat karna
```java fail
void main() {
    var list = new ArrayList<String>();
    list.add(5);
}
```

Aur `null` wale `Integer` ko `int` mein daaloge to `NullPointerException`.

### Yaad rakho
`<T>` = label. Galti pehle hi pakdo.

### Practice
Q29.1 `Dabba<T>` mein `khaali()` aur `badlo(T naya)` (purana lautaye) jodo.
Q29.2 Generic `<T> void ulta(T[] a)` likho.
Q29.3 `Stack<T>` khud banao: `daalo`, `nikalo`, `khaali`. `ArrayList` andar rakho.
Q29.4 `Nateeja<T>` record: ya to `data` ya `error`. `sahi(T)` aur `galat(String)` static.
Q29.5 `Dabba<Object> d = new Dabba<String>();` chalega? Kyun?

## 30. Generics aage: had aur wildcard

### Kahani
Label par likha hai: "koi bhi **phal**". Aam, seb chalega, joota nahi. Yeh **had (bound)** hai.

### Matlab kya hai
- `<T extends Number>` = T sirf number wala.
- `<T extends Comparable<T>>` = jise compare kar sakein.
- `List<? extends Number>` = kisi bhi number ki list, **sirf padho**.
- `List<? super Integer>` = jisme Integer daal sakein, **sirf daalo**.
- Yaad ka tareeka: **PECS** = Producer Extends, Consumer Super.

### Code
```java
<T extends Comparable<T>> T sabseBada(List<T> list) {
    T bada = list.get(0);
    for (T x : list) if (x.compareTo(bada) > 0) bada = x;
    return bada;
}

double jod(List<? extends Number> list) {
    double k = 0;
    for (Number n : list) k += n.doubleValue();
    return k;
}

void bharo(List<? super Integer> list) {
    for (int i = 1; i <= 3; i++) list.add(i);
}

void main() {
    IO.println(sabseBada(List.of(4, 9, 2)) + " "
               + sabseBada(List.of("aam", "seb", "ber")));
    IO.println(jod(List.of(1, 2.5, 3L)));

    var sab = new ArrayList<Object>();
    sab.add("pehle se");
    bharo(sab);
    IO.println(sab);

    var a = new ArrayList<String>();
    var b = new ArrayList<Integer>();
    IO.println(a.getClass() == b.getClass());
}
```

### Line by line
- `compareTo` tabhi bula paaye jab had lagayi.
- `jod` ko `List<Integer>` aur `List<Double>` dono de sakte ho.
- Aakhri `true`: chalte waqt `<String>` **mit** jaata hai. Ise **type erasure** kehte hain. Isliye `new T()` nahi chalta.

### Galti mat karna
```java fail
void main() {
    List<Integer> i = new ArrayList<>();
    List<Number> n = i;
}
```

Agar yeh chalta to koi `n.add(2.5)` kar deta aur Integer ki list mein dashamlav aa jaata. Isliye `? extends` bana.

### Yaad rakho
Padhna = extends. Daalna = super.

### Practice
Q30.1 `sabseChhota` likho.
Q30.2 `copy(List<? extends T> se, List<? super T> mein)` likho.
Q30.3 `average(Collection<? extends Number>)` banao, khaali par 0.
Q30.4 `List<? extends Number>` mein `add(5)` kyun nahi chalta?

## 31. List: badhne wali line

### Kahani
Array ande ki tray thi, size fixed. **ArrayList** rubber ki line hai: jitne log aayein, utni lambi.

### Matlab kya hai
- `List` = vaada (interface). `ArrayList` = sabse zyada use hone wala.
- `List.of(1, 2)` = pakki list, badal nahi sakti.
- `LinkedList` naam ka bhi hai, par `ArrayList` lagbhag hamesha tez.

| Kaam | Method |
|---|---|
| jodo | `add(x)`, `add(0, x)`, `addAll` |
| dekho | `get(i)`, `getFirst()`, `getLast()`, `size()` |
| badlo | `set(i, x)` |
| hatao | `remove(i)`, `remove(obj)`, `removeIf(...)` |
| dhoondo | `contains`, `indexOf` |

### Code
```java
void main() {
    List<String> line = new ArrayList<>(List.of("Riya", "Aman"));
    line.add("Zoya");
    line.add(1, "Kabir");
    line.set(0, "Ria");
    line.remove("Aman");
    IO.println(line + " " + line.size() + " " + line.getLast());

    List<Integer> n = new ArrayList<>(List.of(5, 2, 9, 2));
    n.removeIf(x -> x == 2);
    Collections.sort(n);
    IO.println(n + " " + n.reversed() + " " + n.contains(9));

    var nums = new ArrayList<>(List.of(10, 20, 30));
    nums.remove(1);
    nums.remove(Integer.valueOf(30));
    IO.println(nums);
}
```

### Line by line
- `x -> x == 2` = "x do ho to hatao". Lambda, Chapter 35.
- `remove(1)` = **index** 1 hatao. `remove(Integer.valueOf(30))` = **cheez** 30 hatao. Dhyan!

### Galti mat karna
Loop chalate hue list se hatana:

```java fail
void main() {
    var l = new ArrayList<>(List.of(1, 2, 3, 4));
    for (Integer x : l) if (x == 2) l.remove(x);
}
```

`removeIf` lo. Aur `List.of` mein `add` karoge to `UnsupportedOperationException`.

### Yaad rakho
Type `List`, asli `ArrayList`. Hatana ho to `removeIf`.

### Practice
Q31.1 Shopping list: jodo, hatao, dikhao.
Q31.2 List se duplicate hatao, kram wahi rahe.
Q31.3 Do lists ke saanjhe naam nikaalo.
Q31.4 `List.of`, `Arrays.asList`, `new ArrayList<>` mein se kaunsi badal sakte ho? Chala kar dekho.
Q31.5 List ko 3-3 ke tukdon mein baanto (`subList`).

## 32. Set aur Map

### Kahani
**Set** = invitation list, ek naam ek hi baar. **Map** = phone book: naam se number turant.

### Matlab kya hai

| | Kram | Kab |
|---|---|---|
| `HashSet` / `HashMap` | koi nahi | sabse tez |
| `LinkedHashSet` / `LinkedHashMap` | daalne ka kram | kram chahiye |
| `TreeSet` / `TreeMap` | sorted | chhota-bada kram |

- `put`, `get`, `getOrDefault`, `containsKey`, `remove`.
- `merge(k, 1, Integer::sum)` = ginti ka jaadu.
- `computeIfAbsent(k, ...)` = na ho to banao.

### Code
```java
void main() {
    var phone = new LinkedHashMap<String, String>();
    phone.put("Riya", "111");
    phone.put("Aman", "222");
    phone.put("Riya", "999");
    IO.println(phone + " " + phone.get("Zoya") + " "
               + phone.getOrDefault("Zoya", "nahi"));

    var ginti = new TreeMap<String, Integer>();
    for (String w : "chai pani chai doodh chai pani".split(" ")) {
        ginti.merge(w, 1, Integer::sum);
    }
    for (var e : ginti.entrySet()) {
        IO.print(e.getKey() + "=" + e.getValue() + " ");
    }
    IO.println("");

    var group = new TreeMap<Integer, List<String>>();
    for (String w : List.of("aam", "kela", "ber", "seb")) {
        group.computeIfAbsent(w.length(), k -> new ArrayList<>()).add(w);
    }
    IO.println(group);

    var a = new TreeSet<>(Set.of(1, 2, 3));
    var b = Set.of(2, 3, 4);
    a.retainAll(b);
    IO.println(a + " " + a.add(2) + " " + a.first());
}
```

### Line by line
- Ek chaabi ek hi baar. Dobara `put` se purana badal gaya.
- `merge`: na ho to 1 rakho, ho to purane mein 1 jodo.
- `retainAll` = sirf saanjhe rakho. `add(2)` ne `false` diya: pehle se hai.
- HashMap andar `hashCode` se almari chunta hai. Isliye dhoondna lagbhag turant.

### Galti mat karna
Chaabi aisi mat rakho jo baad mein badle. Hash badla to cheez kho gayi. String, Integer, record, enum achhi chaabi hain. Aur `HashMap` ke kram par kabhi bharosa mat karo.

### Yaad rakho
Alag-alag cheezein = Set. Naam se cheez = Map.

### Practice
Q32.1 "banana" mein har akshar kitni baar?
Q32.2 Do shabd anagram hain? ("listen", "silent")
Q32.3 Map se sabse zyada value wali chaabi nikaalo.
Q32.4 Pehla akshar jo dohraya nahi gaya: "swiss" mein "w".
Q32.5 Map ko ulto: `{a=1, b=2}` se `{1=a, 2=b}`. Do chaabi ki value same ho to?
Q32.6 `{2, 7, 11, 15}` mein do number jinka jod 9 ho. Map se, ek hi loop mein.

## 33. Queue, Deque, PriorityQueue aur sort ke niyam

### Kahani
Ticket ki line: jo pehle aaya woh pehle (**Queue**). Thaali ka dher: jo aakhir mein rakha woh pehle uthao (**Stack**). Hospital: jo **sabse beemar** woh pehle (**PriorityQueue**).

### Matlab kya hai
- `ArrayDeque` = queue aur stack dono ke liye.
- Queue: `offer`, `poll`, `peek`. Stack: `push`, `pop`, `peek`.
- **`Comparable`** = class ka apna kram (`compareTo`). **`Comparator`** = bahar se diya kram.

### Code
```java
record Mareez(String naam, int khatra, int umar) {}

void main() {
    Queue<String> line = new ArrayDeque<>();
    line.offer("Riya");
    line.offer("Aman");
    IO.println(line.poll() + " " + line.peek());

    Deque<String> thaali = new ArrayDeque<>();
    thaali.push("neeche");
    thaali.push("upar");
    IO.println(thaali.pop());

    var hospital = new PriorityQueue<Mareez>(
        Comparator.comparingInt(Mareez::khatra).reversed()
                  .thenComparing(Mareez::umar));
    hospital.add(new Mareez("Khaansi", 1, 30));
    hospital.add(new Mareez("Dil", 9, 60));
    hospital.add(new Mareez("Haddi", 5, 12));
    while (!hospital.isEmpty()) IO.print(hospital.poll().naam() + " ");
    IO.println("");

    var naam = new ArrayList<>(List.of("Zoya", "om", "Aman"));
    naam.sort(Comparator.naturalOrder());
    IO.print(naam + " ");
    naam.sort(String.CASE_INSENSITIVE_ORDER);
    IO.println(naam);
}
```

### Line by line
- `comparingInt(...).reversed()` = zyada khatra pehle. Barabar ho to `thenComparing` umar.
- `naturalOrder` mein bade akshar pehle aate hain, isliye "om" aakhir mein.
- `Mareez::khatra` = "Mareez ka khatra poochho" (method reference).

### Galti mat karna
PriorityQueue ko print karke kram mat dekho, andar poora sorted nahi hota. `poll` se hi sahi kram. Aur compare ke liye `a - b` mat likho, bade numbers par overflow hota hai. `Integer.compare(a, b)` lo.

### Yaad rakho
Pehle aao = Queue. Dher = Stack. Zaroori pehle = PriorityQueue.

### Practice
Q33.1 Bracket check: `"([]{})"` sahi, `"([)]"` galat. Stack se.
Q33.2 Undo/redo banao, do stack se.
Q33.3 Students ko marks (zyada pehle) phir naam se sort karo.
Q33.4 Top 3 number nikaalo badi list mein se, PriorityQueue se.
Q33.5 `Kitaab implements Comparable<Kitaab>`: saal ke hisaab se.

## 34. Files: likho aur padho

### Kahani
Dimaag mein yaad rakha, so gaye, bhool gaye. **Diary** mein likha to subah bhi hai. File program ki diary hai.

### Matlab kya hai
- `Path.of("a.txt")` = file ka pata. `Files` = saare kaam.
- `readString`, `writeString`, `readAllLines`, `lines` (badi file ke liye).
- `StandardOpenOption.APPEND` = peeche jodo.

### Code
```java
void main() throws IOException {
    Path p = Path.of("data", "kharcha.csv");
    Files.createDirectories(p.getParent());
    Files.writeString(p, "chai,20\nauto,150\nchai,30\n");
    Files.writeString(p, "kitaab,400\n", StandardOpenOption.APPEND);

    var kul = new TreeMap<String, Integer>();
    for (String line : Files.readAllLines(p)) {
        String[] t = line.split(",");
        kul.merge(t[0], Integer.parseInt(t[1]), Integer::sum);
    }
    IO.println(kul);

    try (var lines = Files.lines(p)) {
        IO.println("Lines: " + lines.count());
    }
    IO.println(Files.exists(p) + " " + Files.size(p) + " bytes");

    try (var w = Files.newBufferedWriter(Path.of("report.txt"))) {
        for (var e : kul.entrySet()) w.write(e + System.lineSeparator());
    }
    IO.print(Files.readString(Path.of("report.txt")));
    Files.delete(p);
    IO.println(Files.exists(p));
}
```

### Line by line
- `writeString` purana mita kar likhta hai. `APPEND` peeche jodta hai.
- `Files.lines` ek-ek line laata hai, 10 GB file bhi chalegi. Isliye `try (...)` mein band karna.
- `split(",")` chhoti CSV ke liye theek. Jisme text ke andar comma ho uske liye library lo.

### Galti mat karna
User ke diye naam se seedha file mat kholo. `../../password.txt` likh de to? Hamesha apne folder ke andar hi rakho: `resolve(...).normalize()` karke `startsWith` se check.

### Yaad rakho
Path pata, Files kaam, try band kare.

### Practice
Q34.1 File mein kitni lines, shabd aur akshar hain, batao.
Q34.2 `log(String)` jo time ki jagah line number ke saath file mein jode.
Q34.3 Folder ki saari `.txt` files ke naam aur size dikhao.
Q34.4 Safe `kholo(Path ghar, String naam)` jo bahar ki file par mana kare.

## Revision Test 4

R4.1 Checked aur unchecked exception, ek-ek example.
R4.2 List, Set, Map, Queue: har ek ke liye asli duniya ka kaam.
R4.3 `try (…)` kis cheez ke saath chalta hai aur kya guarantee deta hai?
R4.4 `HashMap` mein object ko chaabi banane ke liye class mein kya hona chahiye?
R4.5 Bina chalaye: `new ArrayList<>(List.of(1,2,3)).remove(1)` ke baad list?
R4.6 LRU cache banao: 3 cheez ki jagah, sabse purani use hui nikle. (`LinkedHashMap` ki madad)

## Project 4: Library Manager

**Goal:** Library jo kitaabein de, wapas le, dhoonde aur sab file mein save kare.

**Kaise dikhega:**

```text
Mili: Kitaab[id=1, naam=Malgudi Days, lekhak=Narayan]
Riya ko di: Malgudi Days
Error: Malgudi Days abhi Riya ke paas hai
Error: Kitaab 99 nahi hai
Intezaar: Aman
Wapas. Ab Aman ko di
Save ke baad dobara khola: 2 kitaab, 1 bahar
```

**Niyam:**

- `Kitaab` record. `Map<Integer, Kitaab>` mein rakho.
- Apni exception `LibraryException`.
- Har kitaab ke intezaar ki `Queue`.
- File CSV mein. Dobara kholne par haalat wahi ho.

**Steps:**

1. `Library` class: `jodo`, `dhoondo(String)`.
2. `do_`, `wapas` aur exceptions.
3. Intezaar ki queue.
4. `save` aur `static khol`.

**Extra challenge:** Har lekhak ki kitaabon ki ginti kram se dikhao.
