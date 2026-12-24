### Q50.1
- Order bana: `INFO`. Dhande ki baat.
- Database nahi mila: `ERROR`. Kaam nahi hua, koi dekhe.
- Retry ke baad chal gaya: `WARN`. Kaam hua, par roz ho to kuch sadne wala hai.
- SQL ki value: `DEBUG`. Aur usme phone ya password ho to kabhi nahi.
### Q50.2
```xml file=logback.xml
<configuration>
  <appender name="S" class="ch.qos.logback.core.ConsoleAppender">
    <encoder><pattern>%-5level %msg%n</pattern></encoder>
  </appender>
  <root level="INFO"><appender-ref ref="S"/></root>
</configuration>
```
```java file=Khaata.java
import org.slf4j.*;

class Khaata {
    private static final Logger log =
        LoggerFactory.getLogger(Khaata.class);
    private final String id;
    private int rs;
    Khaata(String id, int rs) { this.id = id; this.rs = rs; }

    boolean nikalo(int x) {
        if (x <= 0) {
            log.warn("galat rakam, khaata {}: {}", id, x);
            throw new IllegalArgumentException("rakam");
        }
        if (x > rs) {
            log.info("balance kam, khaata {}, maanga {}", id, x);
            return false;
        }
        rs -= x;
        log.info("nikala, khaata {}, rs {}", id, x);
        return true;
    }
}
```
```java
void main() {
    System.setProperty("logback.configurationFile", "logback.xml");
    var k = new Khaata("K-12", 100);
    k.nikalo(30);
    k.nikalo(500);
    try { k.nikalo(-5); } catch (IllegalArgumentException e) { }
}
```
Balance log **mat** karo, woh grahak ka raaz hai. Khaate ki id kaafi hai. Balance kam hona `ERROR` nahi hai: program theek chala, grahak ke paas paise nahi the.
### Q50.3
(1) Stack trace kho gaya, sirf naam aur message aaya. (2) Text jodna, level band ho tab bhi. (3) "fail" se kuch pata nahi chalta: kya fail hua, kiska?
```java norun
log.error("payment save nahi hui, order {}", orderId, e);
```
### Q50.4
```java file=Dukaan.java
import org.slf4j.*;

class Dukaan {
    private static final Logger log =
        LoggerFactory.getLogger(Dukaan.class);
    void order(int kitne) {
        log.info("order {}", kitne);
        if (kitne > 50) log.warn("bada order {}", kitne);
    }
}
```
```java junit
import static org.junit.jupiter.api.Assertions.*;
import ch.qos.logback.classic.*;
import ch.qos.logback.classic.spi.ILoggingEvent;
import ch.qos.logback.core.read.ListAppender;
import org.junit.jupiter.api.*;
import org.slf4j.LoggerFactory;

class DukaanTest {
    ListAppender<ILoggingEvent> diary = new ListAppender<>();
    Logger log = (Logger) LoggerFactory.getLogger(Dukaan.class);

    @BeforeEach void lagao() {
        diary.start();
        log.setAdditive(false);          // screen par mat chhapo
        log.addAppender(diary);
    }
    @AfterEach void hatao() { log.detachAppender(diary); }

    long warnings() {
        return diary.list.stream()
            .filter(e -> e.getLevel() == Level.WARN).count();
    }
    @Test void badeOrderParWarn() {
        new Dukaan().order(60);
        assertEquals(1, warnings());
        assertEquals("bada order 60",
                     diary.list.getLast().getFormattedMessage());
    }
    @Test void kinareParNahi() {
        new Dukaan().order(50);
        assertEquals(0, warnings());
    }
}
```
Har log ka test mat likho. Sirf unka jinpar koi alarm ya hisaab tika hai.
### Q50.5
```java
import org.slf4j.MDC;          // logback ke saath

Runnable lapeto(Runnable kaam) {
    var panna = MDC.getCopyOfContextMap();          // bulane wale ka
    return () -> {
        var purana = MDC.getCopyOfContextMap();     // pool wale ka
        if (panna == null) MDC.clear(); else MDC.setContextMap(panna);
        try { kaam.run(); }
        finally {
            if (purana == null) MDC.clear();
            else MDC.setContextMap(purana);
        }
    };
}

void main() {
    MDC.put("order", "o7");
    CompletableFuture.runAsync(lapeto(
        () -> IO.println("andar: " + MDC.get("order")))).join();
    CompletableFuture.runAsync(
        () -> IO.println("bina lapete: " + MDC.get("order"))).join();
}
```
`copy` lapete waqt banti hai, chalte waqt nahi. Chalte waqt to doosra thread hoga.
### Q51.1
(a) O(1). (b) O(n²). (c) n baar O(1), yaani O(n). (d) Sort O(n log n) aur loop O(n): bada wala jeeta, O(n log n).
### Q51.2
```java
void main() {
    var a = List.of("riya@x.in", "aman@x.in", "zoya@x.in");
    var b = List.of("zoya@x.in", "dadi@x.in", "riya@x.in");
    var set = new HashSet<>(b);              // O(m)
    IO.println(a.stream().filter(set::contains).toList());   // O(n)
}
```
`b.contains` sidha likhte to O(n x m). 1 lakh aur 1 lakh par 1000 crore tulna tak.
### Q51.3
```java
static long kadam = 0;

record Kharab(int id) {
    @Override public int hashCode() { return 1; }
    @Override public boolean equals(Object o) {
        kadam++;
        return o instanceof Kharab k && k.id == id;
    }
}

void main() {
    var s = new HashSet<Kharab>();
    for (int i = 0; i < 1000; i++) s.add(new Kharab(i));
    kadam = 0;
    IO.println(s.contains(new Kharab(-1)) + ", kadam " + kadam);
}
```
Sab ek hi khaane mein gir gaye, to "nahi hai" kehne ke liye sabko dekhna pada. Achhe hash par 0 ya 1 hota.
### Q51.4
```java
void main() {
    var top = new PriorityQueue<Integer>();       // sabse chhota aage
    var r = new Random(7);
    int asli = 0;
    for (int i = 0; i < 1_000_000; i++) {
        int x = r.nextInt(1_000_000_000);
        asli = Math.max(asli, x);
        top.add(x);
        if (top.size() > 3) top.poll();           // sabse chhota nikaalo
    }
    var teen = top.stream().sorted(Comparator.reverseOrder()).toList();
    IO.println(teen.size() + " bache, sabse bada sahi: "
               + (teen.getFirst() == asli));
}
```
Yaad mein kabhi 4 se zyada nahi. O(n log 3), yaani lagbhag O(n). Poora sort karte to sab yaad rakhna padta.
### Q51.5
String badal nahi sakti, isliye `+=` har baar **poora purana text copy** karta hai. n shabd par O(n²).
```java
void main() {
    var shabd = List.of("aam", "kela", "seb");
    var sb = new StringBuilder();
    for (var w : shabd) sb.append(w).append(",");
    IO.println(sb);
    IO.println(String.join(",", shabd));      // aakhri comma bhi nahi
}
```
### Q52.1
| Purana | Naya |
|---|---|
| `int d` | `dinBache` |
| `list1` | `grahakNaam` |
| `flag` | `deliveryChahiye` |
| `process()` | `billBhejo()` |
| `DataManager` | `OrderRepo` |

Naam mein type (`list`, `str`) nahi, **matlab** likho.
### Q52.2
```java
record User(boolean active, int balance) {}

String jaancho(User u, int rs) {
    if (u == null) return "user nahi";
    if (!u.active()) return "band hai";
    if (u.balance() < rs) return "paise kam";
    return "ok";
}

void main() {
    IO.println(jaancho(null, 1) + ", "
        + jaancho(new User(false, 9), 1) + ", "
        + jaancho(new User(true, 9), 10) + ", "
        + jaancho(new User(true, 10), 10));
}
```
Khush raasta sabse neeche, bina kisi khaanche ke. Har galti ki apni wajah bhi mil gayi.
### Q52.3
```java
interface Sender { void bhejo(String kisko, String msg); }

class OrderService {
    private final Sender sender;
    OrderService(Sender sender) { this.sender = sender; }
    void order(String kiska) { sender.bhejo(kiska, "order mila"); }
}

void main() {
    var bheje = new ArrayList<String>();
    var s = new OrderService((k, m) -> bheje.add(k + ": " + m));
    s.order("Riya");
    IO.println(bheje);
}
```
Ek hi method wala interface tha, isliye nakli `Sender` bas ek lambda. Asli app mein `new OrderService(new SmsSender(...))`.
### Q52.4
```java
sealed interface Shape permits Gol, Chaukor {}
record Gol(double r) implements Shape {}
record Chaukor(double l, double b) implements Shape {}

double area(Shape s) {
    return switch (s) {
        case Gol(double r) -> Math.PI * r * r;
        case Chaukor(double l, double b) -> l * b;
    };
}

void main() {
    IO.println("%.2f %.2f".formatted(area(new Gol(1)),
                                     area(new Chaukor(2, 3))));
}
```
`default` nahi likha. Naya shape joda aur `switch` bhoole to **compiler** rokega. String wale `if/else` mein chupchaap 0 milta.
### Q52.5
(a) **L**: Penguin papa ki jagah nahi chal sakta. `UdneWala` alag vaada banao. (b) **S**: SQL badle ya PDF ka rang, dono par wahi class khulegi. (c) **I**: `KaamWala` aur `KhaaneWala` do vaade, Robot sirf pehla le.
### Q53.1
1. Error mein class aur method ka naam padho. Woh kis library ki hai?
2. `mvn dependency:tree -Dverbose -Dincludes=group:artifact` se dekho kitne version aaye aur kaun jeeta.
3. Server ka jar kholo: `jar tf app.jar | grep naam`. Asli version wahi hai jo wahan hai.
4. `dependencyManagement` mein sahi version tay karo, dobara build, test.
IDE mein kaam karta tha kyunki classpath ka kram ya server ka apna saajha folder alag tha.
### Q53.2
`exclusions`: yeh saathi mujhe chahiye hi nahi (jaise `commons-logging`), ya uski jagah doosri library hai. `dependencyManagement`: chahiye, par **is version** mein. Pehle version sambhalo. Exclusion har raaste par alag se lagani padti hai aur koi naya raasta use wapas le aata hai.
### Q53.3
`core` (niyam, `Repo` interface), `sqlite` (`Repo` ka asli roop), `cli`, `web`. `sqlite`, `cli`, `web` teeno `core` ko jaante hain. `core` kisi ko nahi. `cli` aur `web` hi `sqlite` ko jodte hain. Kal PostgreSQL aaya to ek naya module, `core` khulega bhi nahi.
### Q53.4
```java file=Bura.java
class chhota {}
class Bada {}
record sikka(int rs) {}
```
```java
void main() throws IOException {
    var niyam = Pattern.compile(
        "\\b(class|record|enum|interface)\\s+([a-z]\\w*)");
    var lines = Files.readAllLines(Path.of("Bura.java"));
    for (int i = 0; i < lines.size(); i++) {
        var m = niyam.matcher(lines.get(i));
        if (m.find())
            IO.println("line " + (i + 1) + ": " + m.group(2)
                       + " bade akshar se shuru karo");
    }
}
```
Regex comment aur String ke andar bhi "class kuch" pakad lega. Asli Checkstyle code ko ped (syntax tree) bana kar dekhta hai, isliye dhokha nahi khaata.
### Q53.5
```java
int bhaag(int a, int b) { return a / b; }

void main() {
    IO.println(bhaag(10, 2) == 5);      // 100% coverage!
    try { bhaag(1, 0); }
    catch (ArithmeticException e) { IO.println("bug: " + e.getMessage()); }
}
```
Line chal gayi, par **har value** nahi. Coverage line ginta hai, soch nahi. Kinare khud sochne padte hain.
### Q54.1
| Cheez | Jagah |
|---|---|
| GST ki dar | config file, environment se badle |
| database password | environment ya secret file, git mein kabhi nahi |
| `--dry-run` | argument, is baar ke liye |
| log level | environment, bina naye jar ke badle |
| `MAX_NAAM = 50` | code mein constant, niyam hai |
### Q54.2
Chapter wali app ka chhota roop, wahi soch:
```java file=App.java
import java.util.*;

class App {
    static String aakhri = "";
    static int chalao(String[] args, Map<String, String> env) {
        if (args.length == 0) return 2;
        try {
            if (!args[0].equals("bill"))
                throw new IllegalArgumentException("anjaan command");
            int gst = Integer.parseInt(env.getOrDefault("GST", "5"));
            int rs = Integer.parseInt(args[1]);
            aakhri = "" + (rs + rs * gst / 100);
            return 0;
        } catch (IllegalArgumentException e) {
            aakhri = "galti: " + e.getMessage();
            return 2;
        }
    }
}
```
```java junit
import static org.junit.jupiter.api.Assertions.*;
import java.util.Map;
import org.junit.jupiter.api.Test;

class AppTest {
    int chalao(Map<String, String> env, String... args) {
        return App.chalao(args, env);
    }
    @Test void sahiBill() {
        assertEquals(0, chalao(Map.of(), "bill", "200"));
        assertEquals("210", App.aakhri);
    }
    @Test void envSeGst() {
        chalao(Map.of("GST", "12"), "bill", "200");
        assertEquals("224", App.aakhri);
    }
    @Test void galatCommand() {
        assertEquals(2, chalao(Map.of(), "udo"));
    }
    @Test void khaali() { assertEquals(2, chalao(Map.of())); }
}
```
`System.exit` ya `System.getenv` andar hote to yeh test likh hi nahi paate.
### Q54.3
```java
Duration samay(String s) {
    var m = Pattern.compile("(\\d+)(ms|s|m)").matcher(s);
    if (!m.matches())
        throw new IllegalArgumentException("aise likho: 2s, 500ms: " + s);
    long n = Long.parseLong(m.group(1));
    return switch (m.group(2)) {
        case "ms" -> Duration.ofMillis(n);
        case "s" -> Duration.ofSeconds(n);
        default -> Duration.ofMinutes(n);
    };
}

void main() {
    IO.println(samay("2s") + " " + samay("500ms") + " " + samay("3m"));
    try { samay("2"); }
    catch (IllegalArgumentException e) { IO.println(e.getMessage()); }
}
```
Bina unit ka `2` mana hai. "2 second ya 2 minute?" se hi raat ko gadbad hoti hai.
### Q54.4
```java
void main() {
    Runtime.getRuntime().addShutdownHook(
        Thread.ofPlatform().unstarted(() -> IO.println("file band ki")));
    IO.println("kaam chalu");
}
```
Hook normal khatam hone par, `Ctrl+C` par aur `kill` par chalta hai. `kill -9` ya bijli jaane par **nahi**. Isliye zaroori data hook ke bharose mat chhodo.
### Q54.5
```java file=Jod.java
void main() throws IOException {
    var in = new BufferedReader(new InputStreamReader(System.in));
    long jod = 0;
    for (String l; (l = in.readLine()) != null; )
        if (!l.isBlank()) jod += Long.parseLong(l.strip());
    System.out.println(jod);
}
```
```sh
printf '10\n20\n\n12\n' > n.txt
cat n.txt | java Jod.java
```
Ek-ek line padhi, isliye 10 GB ki file bhi chalegi.
### Q55.1
(a) CPU 100%: JFR, `hot-methods`. (b) CPU 0% par jawab nahi: thread dump, sab kisi taale ya jawab ka intezaar kar rahe hain. (c) Memory badhti hai: do baar class histogram, phir heap dump. (d) Har ghante jhatka: GC log (`-Xlog:gc`) ya JFR ka `gc-pauses`, aur dekho us waqt koi `@Scheduled` jaisa kaam to nahi.
### Q55.2
```java
static long kadam = 0;

record Naam(String s) {
    @Override public boolean equals(Object o) {
        kadam++;
        return o instanceof Naam n && n.s.equals(s);
    }
    @Override public int hashCode() { return s.hashCode(); }
}

int gino(Collection<Naam> dekhe, List<Naam> sab) {
    for (var n : sab) if (!dekhe.contains(n)) dekhe.add(n);
    return dekhe.size();
}

void main() {
    var sab = new ArrayList<Naam>();
    for (int i = 0; i < 2000; i++) sab.add(new Naam("g" + i % 1000));
    IO.println(gino(new ArrayList<>(), sab) + " grahak, kadam " + kadam);
    kadam = 0;
    var set = new HashSet<>(sab);
    IO.println(set.size() + " grahak, Set seedha");
    IO.println("Set ke kadam 2000 se kam: " + (kadam <= 2000));
}
```
### Q55.3
```java
class Cache<K, V> extends LinkedHashMap<K, V> {
    private final int had;
    Cache(int had) {
        super(16, 0.75f, true);          // true: jo abhi dekha, woh naya
        this.had = had;
    }
    @Override protected boolean removeEldestEntry(Map.Entry<K, V> e) {
        return size() > had;
    }
}

void main() {
    var c = new Cache<Integer, String>(100);
    for (int i = 0; i < 100; i++) c.put(i, "user" + i);
    c.get(0);                            // 0 ko abhi dekha
    c.put(100, "naya");                  // ab kaun jayega?
    IO.println(c.size() + " " + c.containsKey(0) + " "
               + c.containsKey(1));
}
```
`0` bach gaya kyunki abhi use hua, `1` gaya. Kai threads hon to yeh class surakshit nahi, tab **Caffeine** library lo.
### Q55.4
Dono thread taale **ek hi kram** mein lein. Yahan `id` chhota pehle:
```java
record Cheez(int id) {}

void pakdo(String kaun, Cheez a, Cheez b, AtomicInteger bane) {
    var pehla = a.id() < b.id() ? a : b;
    var doosra = pehla == a ? b : a;
    synchronized (pehla) {
        synchronized (doosra) { bane.incrementAndGet(); }
    }
}

void main() throws Exception {
    var chamach = new Cheez(1);
    var plate = new Cheez(2);
    var bane = new AtomicInteger();
    var log = List.of(
        Thread.ofPlatform().start(() -> {
            for (int i = 0; i < 1000; i++)
                pakdo("Riya", chamach, plate, bane);
        }),
        Thread.ofPlatform().start(() -> {
            for (int i = 0; i < 1000; i++)
                pakdo("Aman", plate, chamach, bane);
        }));
    for (var t : log) t.join();
    IO.println(bane + " baar khaana khaya, koi nahi atka");
}
```
Doosra raasta: `ReentrantLock.tryLock(1, SECONDS)`, na mile to pehla bhi chhod do.
### Q55.5
Ek hi baar chalaya aur woh bhi thandi JVM par: class load aur JIT ka samay bhi jud gaya. `hisaab()` ka jawab use nahi hua, JIT use hata sakta hai. Us waqt GC ya doosra program chala to number bigda. Kam se kam: pehle kai baar garam karo, kai naap lo, jawab use karo. Sach mein chahiye to JMH.
### Q55.6
```java
import jdk.jfr.*;
import jdk.jfr.consumer.RecordingFile;

@Name("riya.BillBana")
@Label("Bill bana")
@StackTrace(false)
static class BillBana extends Event {
    @Label("Rupaye") int rs;
}

void main() throws Exception {
    var file = Path.of("bill.jfr");
    try (var r = new Recording()) {
        r.enable("riya.BillBana");
        r.start();
        for (int rs : new int[]{50, 20, 30}) {
            var e = new BillBana();
            e.rs = rs;
            e.commit();
        }
        r.stop();
        r.dump(file);
    }
    IO.println(RecordingFile.readAllEvents(file).stream()
        .filter(e -> e.getEventType().getName().equals("riya.BillBana"))
        .mapToInt(e -> e.getInt("rs")).sum());
}
```
Ab "us pal kaunsa bill ban raha tha" aur "us pal GC chala" ek hi file mein, ek hi ghadi par.
### R8.1
SLF4J vaada (interface) hai jisse code baat karta hai, Logback asli likhne wala. MDC thread se juda hai: doosre thread (pool, `@Async`, `CompletableFuture`) mein khaali milta hai, aur saaf na karo to agle kaam par purana chipka rehta hai.
### R8.2
`ArrayList`: index se lena aur ghoomna. `HashSet`: "hai ya nahi" O(1). `ArrayDeque`: line, dono taraf se jodna-nikaalna. `TreeMap`: sorted, "10 se 20 ke beech", sabse paas wali chaabi.
### R8.3
Test, ek chhota badlaav, test chalao, commit, dobara. Pehle test isliye ki refactoring ka vaada hai "kaam wahi rahega". Bina test ke yeh vaada jaancha hi nahi ja sakta.
### R8.4
Maven: ped mein sabse paas wala, barabar ho to pehle likha. Gradle: sabse bada version. Main `dependency:tree` se dekhunga, `dependencyManagement` mein ek version tay karunga jo dono ko chale, aur test chalaunga.
### R8.5
Argument, environment, file, default. `System.exit` poori JVM band kar deta hai: test ke andar bulaya to test bhi mar jayega. Isliye andar ke methods number lautate hain, `main` hi exit karta hai.
### R8.6
(1) Library jar ke andar nahi aur manifest ke `Class-Path` mein bhi nahi, ya `lib/` folder saath nahi bheja. (2) `-cp lib/*` diya tha, par `-jar` ke saath woh anadekha hota hai. (jlink wali Java ho to teesri wajah: module hi nahi hai.)
### R8.7
(1) `jps` ya `jcmd` se pid. (2) `jcmd <pid> Thread.print`, 10 second ke farak se 3 baar: jo thread ek hi jagah khade hain wahi kahani hai. (3) "deadlock" dhoondho, aur dekho sab ek hi jagah (database pool, HTTP call) to nahi atke. (4) `jcmd <pid> GC.heap_info`, aur saboot bacha kar **tab** restart.
### R8.8
```java
boolean dohra(List<Integer> l) {
    var dekhe = new HashSet<Integer>();
    for (Integer x : l) if (!dekhe.add(x)) return true;
    return false;
}

void main() {
    IO.println(dohra(List.of(1, 2, 3)) + " " + dohra(List.of(1, 2, 1)));
}
```
`add` khud bata deta hai ki pehle se tha. Pehla dohra milte hi ruk jaata hai.
### P8
Sabse andar ki parat. Item apni jaanch khud karta hai, paisa paise mein:
```java file=GodaamError.java
/** User ki galti. Exit code 2, stack trace nahi. */
class GodaamError extends RuntimeException {
    GodaamError(String msg) { super(msg); }
}
```
```java file=Item.java
import java.math.BigDecimal;

record Item(String naam, int kitne, long paise) {
    Item {
        if (naam == null || !naam.matches("[a-z0-9 -]{1,30}"))
            throw new GodaamError("naam theek nahi: " + naam);
        if (kitne < 0) throw new GodaamError("kitne minus mein");
        if (paise <= 0) throw new GodaamError("daam 0 se zyada ho");
    }

    static Item csvSe(String line) {
        String[] t = line.split(",", -1);
        if (t.length != 3) throw new GodaamError("3 khaane chahiye");
        long paise;
        try {
            paise = new BigDecimal(t[2].strip()).movePointRight(2)
                .longValueExact();
        } catch (ArithmeticException | NumberFormatException e) {
            throw new GodaamError("daam theek nahi: " + t[2]);
        }
        return new Item(t[0].strip().toLowerCase(),
                        ginti(t[1].strip()), paise);
    }

    static int ginti(String s) {
        try { return Integer.parseInt(s); }
        catch (NumberFormatException e) {
            throw new GodaamError("kitne number nahi: " + s);
        }
    }

    String rupaye() {
        return "Rs %d.%02d".formatted(paise / 100, paise % 100);
    }
}
```
Vaada, aur uska SQLite wala bachcha. `ghatao` mein shart SQL ke andar hai:
```java file=Repo.java
import java.util.*;

interface Repo {
    void jodo(List<Item> items);              // sab ya kuch nahi
    boolean ghatao(String naam, int kitne);   // false: itna stock nahi
    Optional<Item> dhoondo(String naam);
    List<Item> sab();
    List<String> itihaas(String naam);
}
```
```java file=SqliteRepo.java
import java.sql.*;
import java.time.*;
import java.util.*;

class SqliteRepo implements Repo, AutoCloseable {
    private final Connection c;
    private final Clock ghadi;

    SqliteRepo(String file, Clock ghadi) throws SQLException {
        this.ghadi = ghadi;
        c = DriverManager.getConnection("jdbc:sqlite:" + file);
        try (var s = c.createStatement()) {
            s.execute("pragma busy_timeout = 3000");
            s.execute("""
                create table if not exists item (
                  naam text primary key,
                  kitne int not null check (kitne >= 0),
                  paise int not null check (paise > 0))""");
            s.execute("""
                create table if not exists itihaas (
                  id integer primary key, kab text not null,
                  naam text not null, badla int not null)""");
        }
        c.setAutoCommit(false);
    }

    private interface Kaam<T> { T karo() throws SQLException; }

    private <T> T ekSaath(Kaam<T> k) {
        try {
            try {
                T r = k.karo();
                c.commit();
                return r;
            } catch (SQLException | RuntimeException e) {
                c.rollback();
                throw e;
            }
        } catch (SQLException e) {
            throw new IllegalStateException("database", e);
        }
    }

    private int likho(String sql, Object... v) throws SQLException {
        try (var p = c.prepareStatement(sql)) {
            for (int i = 0; i < v.length; i++) p.setObject(i + 1, v[i]);
            return p.executeUpdate();
        }
    }

    private void yaad(String naam, int badla) throws SQLException {
        likho("insert into itihaas (kab, naam, badla) values (?, ?, ?)",
              Instant.now(ghadi).truncatedTo(
                  java.time.temporal.ChronoUnit.SECONDS).toString(),
              naam, badla);
    }

    @Override public void jodo(List<Item> items) {
        ekSaath(() -> {
            for (var i : items) {
                likho("""
                    insert into item values (?, ?, ?)
                    on conflict (naam) do update set
                      kitne = kitne + excluded.kitne,
                      paise = excluded.paise""",
                    i.naam(), i.kitne(), i.paise());
                yaad(i.naam(), i.kitne());
            }
            return null;
        });
    }

    @Override public boolean ghatao(String naam, int kitne) {
        return ekSaath(() -> {
            int n = likho("update item set kitne = kitne - ? "
                + "where naam = ? and kitne >= ?", kitne, naam, kitne);
            if (n == 1) yaad(naam, -kitne);
            return n == 1;
        });
    }

    private List<Item> items(String sql, Object... v) {
        return ekSaath(() -> {
            try (var p = c.prepareStatement(sql)) {
                for (int i = 0; i < v.length; i++)
                    p.setObject(i + 1, v[i]);
                var out = new ArrayList<Item>();
                try (var r = p.executeQuery()) {
                    while (r.next())
                        out.add(new Item(r.getString("naam"),
                            r.getInt("kitne"), r.getLong("paise")));
                }
                return out;
            }
        });
    }

    @Override public Optional<Item> dhoondo(String naam) {
        return items("select * from item where naam = ?", naam)
            .stream().findFirst();
    }

    @Override public List<Item> sab() {
        return items("select * from item order by rowid");
    }

    @Override public List<String> itihaas(String naam) {
        return ekSaath(() -> {
            try (var p = c.prepareStatement("select kab, badla from "
                    + "itihaas where naam = ? order by id")) {
                p.setString(1, naam);
                var out = new ArrayList<String>();
                try (var r = p.executeQuery()) {
                    while (r.next())
                        out.add("%s %+d".formatted(r.getString(1),
                                                   r.getInt(2)));
                }
                return out;
            }
        });
    }

    @Override public void close() throws SQLException { c.close(); }
}
```
Service: sirf niyam aur log. Na SQL, na `println`:
```java file=GodaamService.java
import java.util.*;
import org.slf4j.*;

record Bikri(Item bacha, boolean kam) {}
record ImportReport(int aaye, List<String> kharab) {}

class GodaamService {
    private static final Logger log =
        LoggerFactory.getLogger(GodaamService.class);
    private final Repo repo;
    private final int kamHad;

    GodaamService(Repo repo, int kamHad) {
        this.repo = repo;
        this.kamHad = kamHad;
    }

    ImportReport importKaro(List<String> lines) {
        var theek = new ArrayList<Item>();
        var kharab = new ArrayList<String>();
        for (int i = 1; i < lines.size(); i++) {        // 0 = naam ki line
            if (lines.get(i).isBlank()) continue;
            try { theek.add(Item.csvSe(lines.get(i))); }
            catch (GodaamError e) {
                kharab.add("line " + (i + 1) + ": " + e.getMessage());
            }
        }
        repo.jodo(theek);
        log.info("import: {} aaye, {} kharab", theek.size(),
                 kharab.size());
        return new ImportReport(theek.size(), List.copyOf(kharab));
    }

    Bikri becho(String naam, int kitne) {
        if (kitne <= 0) throw new GodaamError("kitne 1 se shuru");
        if (!repo.ghatao(naam, kitne)) {
            var item = repo.dhoondo(naam).orElseThrow(
                () -> new GodaamError(naam + " hai hi nahi"));
            throw new GodaamError(naam + " sirf " + item.kitne() + " hain");
        }
        var bacha = repo.dhoondo(naam).orElseThrow();
        boolean kam = bacha.kitne() < kamHad;
        log.info("bika: {} x {}, bache {}", naam, kitne, bacha.kitne());
        return new Bikri(bacha, kam);
    }

    List<Item> sab() { return repo.sab(); }
    List<String> itihaas(String naam) { return repo.itihaas(naam); }
}
```
Bahar ki parat: config aur command line.
```java file=Config.java
import java.util.Map;

record Config(String db, int kam) {
    static Config lao(Map<String, String> env) {
        int kam = Item.ginti(env.getOrDefault("GODAAM_KAM", "10"));
        if (kam < 0) throw new GodaamError("GODAAM_KAM minus mein");
        return new Config(env.getOrDefault("GODAAM_DB", "godaam.db"), kam);
    }
}
```
```java file=Cli.java
import java.io.*;
import java.nio.file.*;
import java.time.Clock;
import java.util.*;
import org.slf4j.*;

class Cli {
    private static final Logger log = LoggerFactory.getLogger(Cli.class);
    private final Map<String, String> env;
    private final PrintStream out, err;

    Cli(Map<String, String> env, PrintStream out, PrintStream err) {
        this.env = env;
        this.out = out;
        this.err = err;
    }

    int chalao(String... a) {
        var id = UUID.randomUUID().toString().substring(0, 8);
        try (var x = MDC.putCloseable("kaam", id)) {
            var config = Config.lao(env);
            try (var repo = new SqliteRepo(config.db(),
                                           Clock.systemUTC())) {
                kaam(new GodaamService(repo, config.kam()), a);
            }
            return 0;
        } catch (GodaamError e) {
            err.println("galti: " + e.getMessage());
            return 2;
        } catch (Exception e) {
            log.error("andar ki gadbad", e);
            err.println("kuch toot gaya, log dekho: " + id);
            return 1;
        }
    }

    private void kaam(GodaamService s, String[] a) throws IOException {
        switch (a.length == 0 ? "" : a[0] + a.length) {
            case "import2" -> {
                var file = Path.of(a[1]);
                if (!Files.isReadable(file))
                    throw new GodaamError("file nahi mili: " + a[1]);
                var r = s.importKaro(Files.readAllLines(file));
                out.println(r.aaye() + " aaye, " + r.kharab().size()
                            + " kharab");
                r.kharab().forEach(out::println);
            }
            case "bech3" -> {
                var b = s.becho(a[1], Item.ginti(a[2]));
                var i = b.bacha();
                out.println(i.naam() + ": " + i.kitne() + " bache");
                if (b.kam())
                    out.println("KAM STOCK: " + i.naam() + " ("
                                + i.kitne() + ")");
            }
            case "list1" -> s.sab().forEach(i -> out.println(
                "%-8s %3d  %s".formatted(i.naam(), i.kitne(),
                                         i.rupaye())));
            case "itihaas2" -> s.itihaas(a[1]).forEach(out::println);
            default -> throw new GodaamError("aise: import <csv> | "
                + "bech <naam> <kitne> | list | itihaas <naam>");
        }
    }

    public static void main(String[] args) {
        System.exit(new Cli(System.getenv(), System.out, System.err)
            .chalao(args));
    }
}
```
```xml file=logback.xml
<configuration>
  <appender name="ERR" class="ch.qos.logback.core.ConsoleAppender">
    <target>System.err</target>
    <encoder>
      <pattern>%d{ISO8601} %-5level [%X{kaam}] %logger{0} %msg%n</pattern>
    </encoder>
  </appender>
  <root level="${LOG_LEVEL:-WARN}"><appender-ref ref="ERR"/></root>
</configuration>
```
CLI mein default `WARN` hai. Aam user ko diary nahi dekhni, `LOG_LEVEL=INFO` se khulti hai.

Tests. Database asli SQLite hai, har test ka apna folder:
```java junit
import static org.junit.jupiter.api.Assertions.*;
import java.io.*;
import java.nio.file.*;
import java.time.Clock;
import java.util.*;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

class GodaamTest {
    @TempDir Path dir;
    SqliteRepo repo;
    GodaamService s;

    @BeforeEach void taiyaari() throws Exception {
        repo = new SqliteRepo(dir.resolve("t.db").toString(),
                              Clock.systemUTC());
        s = new GodaamService(repo, 10);
        repo.jodo(List.of(new Item("pen", 20, 1000)));
    }
    @AfterEach void safai() throws Exception { repo.close(); }

    @Test void kamStockSirfHadSeNeeche() {
        assertFalse(s.becho("pen", 10).kam());      // 10 bache
        assertTrue(s.becho("pen", 1).kam());        // 9 bache
    }
    @Test void zyadaBechaToStockWahi() {
        var e = assertThrows(GodaamError.class, () -> s.becho("pen", 21));
        assertEquals("pen sirf 20 hain", e.getMessage());
        assertEquals(20, repo.dhoondo("pen").orElseThrow().kitne());
    }
    @Test void kharabLineBaakiKoNahiRokti() {
        var r = s.importKaro(List.of("naam,kitne,daam", "kela,das,5",
                                     "copy,40,45.50", "aam,1,1.005"));
        assertEquals(1, r.aaye());
        assertEquals(2, r.kharab().size());
        assertEquals(4550, repo.dhoondo("copy").orElseThrow().paise());
    }
    @Test void dobaraAayaToJuda() {
        s.importKaro(List.of("x", "pen,5,12"));
        assertEquals(new Item("pen", 25, 1200),
                     repo.dhoondo("pen").orElseThrow());
    }
    @Test void doCounterEkStock() throws Exception {
        var ek = new SqliteRepo(dir.resolve("t.db").toString(),
                                Clock.systemUTC());
        try (ek) {
            assertTrue(repo.ghatao("pen", 15));
            assertFalse(ek.ghatao("pen", 15));
        }
    }
    @Test void injectionBasNaamHai() {
        assertThrows(GodaamError.class,
                     () -> s.becho("x' or '1'='1", 1));
        assertEquals(20, repo.dhoondo("pen").orElseThrow().kitne());
    }
    @Test void exitCode() {
        var out = new ByteArrayOutputStream();
        var p = new PrintStream(out);
        var env = Map.of("GODAAM_DB", dir.resolve("c.db").toString());
        assertEquals(0, new Cli(env, p, p).chalao("list"));
        assertEquals(2, new Cli(env, p, p).chalao("bech", "pen", "das"));
        assertEquals(2, new Cli(Map.of("GODAAM_KAM", "x"), p, p)
            .chalao("list"));
        assertEquals(1, new Cli(Map.of("GODAAM_DB", "/nahi/hai/x.db"),
                                p, p).chalao("list"));
        assertTrue(out.toString().contains("kitne number nahi: das"));
    }
}
```
Jar ke liye libraries `lib/` mein chahiye. Maven mein yeh `mvn dependency:copy-dependencies` karta hai. Is kitaab ke offline Maven mein SQLite nahi hai, isliye yeh chhota program classpath se copy karta hai:
```java
void main() throws IOException {
    Files.createDirectories(Path.of("lib"));
    for (String j : System.getProperty("java.class.path").split(":")) {
        var p = Path.of(j);
        if (p.getFileName().toString().matches(
                "(slf4j|logback|sqlite).*"))
            Files.copy(p, Path.of("lib").resolve(p.getFileName()));
    }
    try (var s = Files.list(Path.of("lib"))) {
        s.sorted().forEach(IO::println);
    }
}
```
```text file=manifest.txt
Main-Class: Cli
Class-Path: lib/slf4j-api-2.0.20.jar lib/logback-classic-1.6.8.jar
  lib/logback-core-1.6.8.jar lib/sqlite-jdbc-3.55.0.0.jar
Enable-Native-Access: ALL-UNNAMED
```
```text file=saaman.csv
naam,kitne,daam
pen,100,10
kela,das,5
copy,40,45.50
```
```sh
javac -d app -cp "lib/*" $(ls *.java | grep -vE "Test|Main")
jar cfm godaam.jar manifest.txt -C app . logback.xml
java -jar godaam.jar import saaman.csv
java -jar godaam.jar bech pen 95
java -jar godaam.jar bech pen 50 || echo "exit code $?"
java -jar godaam.jar list
java -jar godaam.jar itihaas pen | cut -d' ' -f2
LOG_LEVEL=INFO java -jar godaam.jar bech copy 1 2>&1 | grep -o "Godaam.*"
```
Extra: chhoti Java ke saath, taaki doosre computer par Java na ho tab bhi chale:
```sh
jlink --add-modules java.base,java.sql,java.naming --output chhoti
chhoti/bin/java -jar godaam.jar list
```
- `Enable-Native-Access` isliye ki SQLite ka driver C ka code chalata hai. Naye Java mein iske bina warning aati hai.
- `doCounterEkStock` do alag connection se bechta hai. Shart SQL ke `where` mein hai, isliye doosra counter `false` paata hai. Pehle `select`, phir `update` likhte to dono bech dete.
- Kal web chahiye to `Cli` ki jagah controller. Service aur repo ko haath nahi lagega. Yahi parat ka fayda hai.
