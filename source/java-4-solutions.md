### Q27.1
```java
int number(String s) {
    try { return Integer.parseInt(s.strip()); }
    catch (NumberFormatException e) { return 0; }
}

void main() { IO.println(number(" 42 ") + " " + number("abc")); }
```
### Q27.2
```java
int lao(int[] a, int i) {
    if (i < 0 || i >= a.length)
        throw new IndexOutOfBoundsException(
            i + " nahi hai. 0 se " + (a.length - 1) + " tak do");
    return a[i];
}

void main() {
    try { lao(new int[]{1, 2}, 5); }
    catch (IndexOutOfBoundsException e) { IO.println(e.getMessage()); }
}
```
### Q27.3
```java
int f() {
    try { return 1; }
    finally { IO.println("finally"); }
}

void main() { IO.println(f()); }
```
`return` ki value taiyaar hui, phir `finally` chala, phir value bahar gayi. `finally` mein `return` kabhi mat likho, asli jawab dab jayega.
### Q27.4
File nahi mili: checked. Null: unchecked. Galat umar: unchecked (`IllegalArgumentException`). Internet band: checked (`IOException`).
### Q27.5
```java input=teen|5x|7
void main() {
    for (int i = 1; i <= 3; i++) {
        try {
            int n = Integer.parseInt(IO.readln("Number? "));
            IO.println("Shabash " + n);
            return;
        } catch (NumberFormatException e) {
            IO.println("Yeh number nahi. Koshish " + i);
        }
    }
    IO.println("Bas ho gaya");
}
```
### Q28.1
```java
class UmarGalatException extends RuntimeException {
    UmarGalatException(int umar) {
        super(umar + " saal: 18 chahiye");
    }
}

void vote(int umar) {
    if (umar < 18) throw new UmarGalatException(umar);
    IO.println("Vote pada");
}

void main() {
    vote(20);
    try { vote(11); }
    catch (UmarGalatException e) { IO.println(e.getMessage()); }
}
```
### Q28.2
```java
class Timer implements AutoCloseable {
    private final long shuru = System.nanoTime();
    @Override public void close() {
        long ms = (System.nanoTime() - shuru) / 1_000_000;
        IO.println(ms >= 50 ? "50 ms ya zyada laga" : "jhatpat");
    }
}

void main() throws InterruptedException {
    try (var t = new Timer()) { Thread.sleep(60); }
}
```
### Q28.3
`extends Exception` (RuntimeException nahi). Ab bulane wale ko `try/catch` ya `throws` likhna **zaroori** hai, warna compile error. Jahan bulane wala sach mein kuch kar sakta ho wahin checked lo.
### Q28.4
Teen dikkat: sab kuch pakda, asli wajah `e` kho di, sandesh bekaar. Theek: `catch (IOException e) { throw new ReportException("report.csv nahi padhi", e); }`
### Q29.1
```java
class Dabba<T> {
    private T cheez;
    boolean khaali() { return cheez == null; }
    T badlo(T naya) {
        T purana = cheez;
        cheez = naya;
        return purana;
    }
}

void main() {
    var d = new Dabba<Integer>();
    IO.print(d.khaali() + " ");
    d.badlo(5);
    IO.println(d.badlo(9) + " " + d.khaali());
}
```
### Q29.2
```java
<T> void ulta(T[] a) {
    for (int i = 0, j = a.length - 1; i < j; i++, j--) {
        T g = a[i];
        a[i] = a[j];
        a[j] = g;
    }
}

void main() {
    Integer[] n = {1, 2, 3};
    ulta(n);
    IO.println(Arrays.toString(n));
}
```
`int[]` nahi chalega, `Integer[]` chahiye.
### Q29.3
```java
class Dher<T> {
    private final List<T> l = new ArrayList<>();
    void daalo(T x) { l.add(x); }
    T nikalo() {
        if (khaali()) throw new NoSuchElementException("Dher khaali");
        return l.removeLast();
    }
    boolean khaali() { return l.isEmpty(); }
}

void main() {
    var d = new Dher<String>();
    d.daalo("a");
    d.daalo("b");
    IO.println(d.nikalo() + d.nikalo() + " " + d.khaali());
}
```
### Q29.4
```java
record Nateeja<T>(T data, String error) {
    static <T> Nateeja<T> sahi(T d) { return new Nateeja<>(d, null); }
    static <T> Nateeja<T> galat(String e) {
        return new Nateeja<>(null, e);
    }
    boolean ok() { return error == null; }
}

void main() {
    var a = Nateeja.sahi(5);
    Nateeja<Integer> b = Nateeja.galat("net band");
    IO.println(a.ok() + " " + a.data() + " " + b.error());
}
```
### Q29.5
Nahi. Chalta to koi `d.rakho(5)` kar deta aur String wale dabbe mein number aa jaata. Chapter 30 mein iska hal: `Dabba<?>`.
### Q30.1
```java
<T extends Comparable<T>> T sabseChhota(List<T> l) {
    T c = l.getFirst();
    for (T x : l) if (x.compareTo(c) < 0) c = x;
    return c;
}

void main() { IO.println(sabseChhota(List.of(4, 1, 8))); }
```
### Q30.2
```java
<T> void copy(List<? extends T> se, List<? super T> mein) {
    for (T x : se) mein.add(x);
}

void main() {
    var mein = new ArrayList<Number>();
    copy(List.of(1, 2), mein);
    copy(List.of(2.5), mein);
    IO.println(mein);
}
```
### Q30.3
```java
double average(Collection<? extends Number> c) {
    if (c.isEmpty()) return 0;
    double k = 0;
    for (Number n : c) k += n.doubleValue();
    return k / c.size();
}

void main() {
    IO.println(average(Set.of(1, 2)) + " " + average(List.of()));
}
```
### Q30.4
Java ko sirf itna pata hai ki yeh **kisi** number ki list hai. Ho sakta hai `List<Double>` ho. Usme 5 (Integer) daalna galat hota.
### Q31.1
```java
void main() {
    var l = new ArrayList<String>();
    l.add("doodh");
    l.add("ande");
    l.add("bread");
    l.remove("ande");
    for (int i = 0; i < l.size(); i++)
        IO.println((i + 1) + ". " + l.get(i));
}
```
### Q31.2
```java
void main() {
    var l = List.of(3, 1, 3, 2, 1);
    IO.println(new ArrayList<>(new LinkedHashSet<>(l)));
}
```
### Q31.3
```java
void main() {
    var a = new ArrayList<>(List.of("Riya", "Aman", "Zoya"));
    a.retainAll(List.of("Zoya", "Om", "Riya"));
    IO.println(a);
}
```
### Q31.4
```java
void koshish(String naam, List<Integer> l) {
    String s = naam + ":";
    try { l.set(0, 9); s += " set ok"; }
    catch (UnsupportedOperationException e) { s += " set nahi"; }
    try { l.add(5); s += ", add ok"; }
    catch (UnsupportedOperationException e) { s += ", add nahi"; }
    IO.println(s);
}

void main() {
    koshish("List.of", List.of(1));
    koshish("asList", Arrays.asList(1));
    koshish("ArrayList", new ArrayList<>(List.of(1)));
}
```
### Q31.5
```java
void main() {
    var l = List.of(1, 2, 3, 4, 5, 6, 7);
    var tukde = new ArrayList<List<Integer>>();
    for (int i = 0; i < l.size(); i += 3)
        tukde.add(l.subList(i, Math.min(i + 3, l.size())));
    IO.println(tukde);
}
```
### Q32.1
```java
void main() {
    var m = new TreeMap<Character, Integer>();
    for (char c : "banana".toCharArray()) m.merge(c, 1, Integer::sum);
    IO.println(m);
}
```
### Q32.2
```java
Map<Character, Integer> ginti(String s) {
    var m = new HashMap<Character, Integer>();
    for (char c : s.toCharArray()) m.merge(c, 1, Integer::sum);
    return m;
}

void main() {
    IO.println(ginti("listen").equals(ginti("silent")));
    IO.println(ginti("aab").equals(ginti("abb")));
}
```
### Q32.3
```java
void main() {
    var m = Map.of("chai", 5, "pani", 9, "doodh", 2);
    String best = null;
    for (var e : m.entrySet())
        if (best == null || e.getValue() > m.get(best)) best = e.getKey();
    IO.println(best);
}
```
### Q32.4
```java
void main() {
    var m = new LinkedHashMap<Character, Integer>();
    for (char c : "swiss".toCharArray()) m.merge(c, 1, Integer::sum);
    for (var e : m.entrySet())
        if (e.getValue() == 1) { IO.println(e.getKey()); break; }
}
```
### Q32.5
```java
void main() {
    var m = new TreeMap<>(Map.of("a", 1, "b", 2, "c", 1));
    var u = new TreeMap<Integer, List<String>>();
    for (var e : m.entrySet())
        u.computeIfAbsent(e.getValue(), k -> new ArrayList<>())
         .add(e.getKey());
    IO.println(u);
}
```
Value same ho to ek chaabi kho jaati. Isliye List rakhi.
### Q32.6
```java
void main() {
    int[] a = {2, 7, 11, 15};
    var dekha = new HashMap<Integer, Integer>();
    for (int i = 0; i < a.length; i++) {
        Integer j = dekha.get(9 - a[i]);
        if (j != null) { IO.println(j + " aur " + i); break; }
        dekha.put(a[i], i);
    }
}
```
### Q33.1
```java
boolean sahi(String s) {
    var st = new ArrayDeque<Character>();
    for (char c : s.toCharArray()) {
        switch (c) {
            case '(' -> st.push(')');
            case '[' -> st.push(']');
            case '{' -> st.push('}');
            default -> {
                if (st.isEmpty() || st.pop() != c) return false;
            }
        }
    }
    return st.isEmpty();
}

void main() {
    IO.println(sahi("([]{})") + " " + sahi("([)]") + " " + sahi("(("));
}
```
Khulne par uska **band wala** rakh diya. Band aaya to upar wahi hona chahiye.
### Q33.2
```java
class Editor {
    private String text = "";
    private final Deque<String> undo = new ArrayDeque<>();
    private final Deque<String> redo = new ArrayDeque<>();

    void likho(String s) {
        undo.push(text);
        text += s;
        redo.clear();
    }
    void undo() {
        if (undo.isEmpty()) return;
        redo.push(text);
        text = undo.pop();
    }
    void redo() {
        if (redo.isEmpty()) return;
        undo.push(text);
        text = redo.pop();
    }
    @Override public String toString() { return "'" + text + "'"; }
}

void main() {
    var e = new Editor();
    e.likho("a");
    e.likho("b");
    e.undo();
    IO.print(e + " ");
    e.redo();
    IO.println(e);
}
```
### Q33.3
```java
record S(String naam, int marks) {}

void main() {
    var l = new ArrayList<>(List.of(new S("Zoya", 90), new S("Om", 70),
                                    new S("Aman", 90)));
    l.sort(Comparator.comparingInt(S::marks).reversed()
                     .thenComparing(S::naam));
    for (S s : l) IO.print(s.naam() + " ");
    IO.println("");
}
```
### Q33.4
```java
void main() {
    var pq = new PriorityQueue<Integer>();
    for (int x : new int[]{5, 1, 9, 7, 3, 8}) {
        pq.offer(x);
        if (pq.size() > 3) pq.poll();     // sabse chhota bahar
    }
    var top = new ArrayList<>(pq);
    top.sort(Comparator.reverseOrder());
    IO.println(top);
}
```
Sirf 3 cheezein yaad rakhi, list chahe 1 crore ki ho.
### Q33.5
```java
record Kitaab(String naam, int saal) implements Comparable<Kitaab> {
    public int compareTo(Kitaab k) {
        return Integer.compare(saal, k.saal);
    }
}

void main() {
    IO.println(new TreeSet<>(List.of(new Kitaab("B", 2001),
        new Kitaab("A", 1943))).first());
}
```
`TreeSet` do same saal wali kitaabon ko ek maan lega! Isliye `compareTo` mein naam bhi jodna behtar.
### Q34.1
```java
void main() throws IOException {
    Path p = Path.of("a.txt");
    Files.writeString(p, "main ghar\ngaya kal\n");
    String s = Files.readString(p);
    IO.println(s.lines().count() + " " + s.strip().split("\\s+").length
               + " " + s.length());
}
```
### Q34.2
```java
void log(String s) throws IOException {
    Path p = Path.of("app.log");
    int n = Files.exists(p) ? Files.readAllLines(p).size() : 0;
    Files.writeString(p, (n + 1) + ": " + s + "\n",
        StandardOpenOption.CREATE, StandardOpenOption.APPEND);
}

void main() throws IOException {
    log("shuru");
    log("khatam");
    IO.print(Files.readString(Path.of("app.log")));
}
```
### Q34.3
```java
void main() throws IOException {
    Path d = Files.createDirectories(Path.of("kaagaz"));
    Files.writeString(d.resolve("b.txt"), "hello");
    Files.writeString(d.resolve("a.txt"), "hi");
    Files.writeString(d.resolve("c.png"), "x");
    try (var s = Files.list(d)) {
        for (Path p : s.sorted().toList())
            if (p.toString().endsWith(".txt"))
                IO.println(p.getFileName() + " " + Files.size(p));
    }
}
```
### Q34.4
```java
Path kholo(Path ghar, String naam) {
    Path g = ghar.toAbsolutePath().normalize();
    Path p = g.resolve(naam).normalize();
    if (!p.startsWith(g)) throw new SecurityException("Bahar mana hai");
    return p;
}

void main() {
    Path ghar = Path.of("files");
    IO.println(kholo(ghar, "a.txt").getFileName());
    try { kholo(ghar, "../../password.txt"); }
    catch (SecurityException e) { IO.println(e.getMessage()); }
}
```
### R4.1
Checked: `IOException`, Java zabardasti sambhalwata hai. Unchecked: `NullPointerException`, code ki galti.
### R4.2
List: gaane ki playlist. Set: event mein aaye log. Map: roll number se student. Queue: print hone wale kaagaz.
### R4.3
`AutoCloseable` cheezon ke saath. Error aaye ya na aaye, `close()` zaroor chalega, ulte kram mein.
### R4.4
`equals` aur `hashCode` dono, aur chaabi badle nahi. record mein dono muft.
### R4.5
`[1, 3]`. `remove(1)` index 1 hatata hai, yaani 2.
### R4.6
```java
class Lru<K, V> extends LinkedHashMap<K, V> {
    private final int had;
    Lru(int had) {
        super(16, 0.75f, true);      // true = use ke kram se
        this.had = had;
    }
    @Override protected boolean removeEldestEntry(Map.Entry<K, V> e) {
        return size() > had;
    }
}

void main() {
    var c = new Lru<String, Integer>(3);
    c.put("a", 1);
    c.put("b", 2);
    c.put("c", 3);
    c.get("a");
    c.put("d", 4);
    IO.println(c.keySet());
}
```
"a" abhi use hua, isliye bacha. "b" sabse purana tha, nikal gaya.
### P4
Har class apni file mein. `import module java.base;` se List, Map, Path sab ek line mein aa gaye:
```java file=Kitaab.java
record Kitaab(int id, String naam, String lekhak) {}
```
```java file=LibraryException.java
class LibraryException extends RuntimeException {
    LibraryException(String m) { super(m); }
}
```
```java file=Library.java
import module java.base;

class Library {
    private final Map<Integer, Kitaab> kitaabein = new TreeMap<>();
    private final Map<Integer, String> bahar = new TreeMap<>();
    private final Map<Integer, Queue<String>> intezaar = new HashMap<>();

    void jodo(Kitaab k) {
        if (kitaabein.putIfAbsent(k.id(), k) != null)
            throw new LibraryException("Id " + k.id() + " pehle se hai");
    }

    List<Kitaab> dhoondo(String text) {
        var mile = new ArrayList<Kitaab>();
        for (Kitaab k : kitaabein.values())
            if ((k.naam() + " " + k.lekhak()).toLowerCase()
                    .contains(text.toLowerCase())) mile.add(k);
        return mile;
    }

    private Kitaab lao(int id) {
        var k = kitaabein.get(id);
        if (k == null)
            throw new LibraryException("Kitaab " + id + " nahi hai");
        return k;
    }

    Kitaab do_(int id, String kisko) {
        var k = lao(id);
        if (bahar.containsKey(id))
            throw new LibraryException(k.naam() + " abhi "
                + bahar.get(id) + " ke paas hai");
        bahar.put(id, kisko);
        return k;
    }

    void intezaar(int id, String kaun) {
        lao(id);
        intezaar.computeIfAbsent(id, x -> new ArrayDeque<>()).offer(kaun);
    }

    Optional<String> wapas(int id) {
        if (bahar.remove(id) == null)
            throw new LibraryException(lao(id).naam()
                                       + " bahar nahi thi");
        var q = intezaar.get(id);
        if (q == null || q.isEmpty()) return Optional.empty();
        String agla = q.poll();
        bahar.put(id, agla);
        return Optional.of(agla);
    }

    void save(Path p) throws IOException {
        var lines = new ArrayList<String>();
        for (Kitaab k : kitaabein.values()) {
            var line = intezaar.getOrDefault(k.id(), new ArrayDeque<>());
            lines.add(String.join(";", "" + k.id(), k.naam(), k.lekhak(),
                bahar.getOrDefault(k.id(), "-"), String.join(",", line)));
        }
        Files.write(p, lines);
    }

    static Library khol(Path p) throws IOException {
        var l = new Library();
        for (String line : Files.readAllLines(p)) {
            String[] t = line.split(";", -1);
            int id = Integer.parseInt(t[0]);
            l.jodo(new Kitaab(id, t[1], t[2]));
            if (!t[3].equals("-")) l.bahar.put(id, t[3]);
            if (!t[4].isEmpty())
                for (String n : t[4].split(",")) l.intezaar(id, n);
        }
        return l;
    }

    String haalat() {
        return kitaabein.size() + " kitaab, " + bahar.size() + " bahar";
    }

    Map<String, Integer> lekhakGinti() {
        var m = new TreeMap<String, Integer>();
        for (Kitaab k : kitaabein.values())
            m.merge(k.lekhak(), 1, Integer::sum);
        return m;
    }
}
```
```java
void main() throws IOException {
    var l = new Library();
    l.jodo(new Kitaab(1, "Malgudi Days", "Narayan"));
    l.jodo(new Kitaab(2, "Godan", "Premchand"));
    for (Kitaab k : l.dhoondo("malgudi")) IO.println("Mili: " + k);
    IO.println("Riya ko di: " + l.do_(1, "Riya").naam());
    for (int id : new int[]{1, 99}) {
        try { l.do_(id, "Aman"); }
        catch (LibraryException e) {
            IO.println("Error: " + e.getMessage());
        }
    }
    l.intezaar(1, "Aman");
    IO.println("Intezaar: Aman");
    l.wapas(1).ifPresent(n -> IO.println("Wapas. Ab " + n + " ko di"));

    Path p = Path.of("library.csv");
    l.save(p);
    IO.println("Save ke baad dobara khola: " + Library.khol(p).haalat());
    IO.println(l.lekhakGinti());
}
```
`do` Java ka apna shabd hai, isliye method ka naam `do_`. Naam mein `;` aaye to file bigdegi. Asli app mein database lo.
