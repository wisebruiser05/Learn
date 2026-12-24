# Part 8: Asli Project ki Java

## 50. Logging: SLF4J aur Logback

### Kahani
Aspatal mein raat ki nurse ek **diary** likhti hai: kitne baje, kaunsa bed, kya hua. "Bed 7 ko dawa di" aam baat hai. "Bed 3 ki saans tez" par laal pen chalta hai. Subah doctor soya hua tha, phir bhi diary padh kar sab jaan leta hai. Tumhara server raat 3 baje toota to tum bhi soye the. Diary hi batayegi.

### Matlab kya hai
- **Log** = program ki diary. `System.out.println` mein na samay hai, na level, na band karne ka button.
- **SLF4J** = sirf vaada (interface): `log.info(...)`. Tumhara code isi se baat karta hai.
- **Logback** = asli likhne wala. SLF4J ke peeche baithta hai. Kal **Log4j 2** lagao to code nahi badlega.
- **Logger** = ek class ki apni kalam. Naam class ka hi rakhte hain.
- **Appender** = diary kahan likhni hai: screen, file.
- **Level** = kitna zaroori. Jo level set kiya, usse **neeche** wale chup rehte hain.
- **Parameterized log** = `log.info("order {}", id)`. `{}` ki jagah value aati hai.
- **MDC** (Mapped Diagnostic Context) = diary ke panne ke upar likha bed number. Ek baar rakho, har line mein khud aata hai.

| Level | Kab | Misaal |
|---|---|---|
| `ERROR` | kaam nahi hua, koi dekhe | payment save nahi hui |
| `WARN` | kaam hua, par khatra | teesri koshish mein chala |
| `INFO` | dhande ki badi baat | order bana |
| `DEBUG` | jasoosi ke liye | query mein kya gaya |
| `TRACE` | har chhota kadam | bahut kam log use karte |

### Code
Maven mein ek hi dependency chahiye: `ch.qos.logback:logback-classic`. SLF4J uske saath khud aata hai. Config file:

```xml file=logback.xml
<configuration>
  <appender name="SCREEN"
            class="ch.qos.logback.core.ConsoleAppender">
    <encoder>
      <pattern>%-5level %logger{0} [%X{order:--}] %msg%n%ex{short}</pattern>
    </encoder>
  </appender>

  <root level="${LOG_LEVEL:-INFO}">
    <appender-ref ref="SCREEN"/>
  </root>
</configuration>
```

Asli project mein pattern `%d{ISO8601}` (samay) aur `[%thread]` se shuru hota hai. Yahan hata diya, taaki kitaab ka output har baar same rahe.

```java file=OrderService.java
import org.slf4j.*;

class OrderService {
    private static final Logger log =
        LoggerFactory.getLogger(OrderService.class);

    void lo(String id, String cheez, int kitne) {
        try (var x = MDC.putCloseable("order", id)) {
            log.debug("andar aaya: {} x {}", cheez, kitne);
            log.info("order mila: {} x {}", cheez, kitne);
            if (kitne > 50) log.warn("bahut bada order: {}", kitne);
            try {
                godaam(cheez);
            } catch (IllegalStateException e) {
                log.error("order ruka, cheez: {}", cheez, e);
            }
        }
    }

    private void godaam(String cheez) {
        if (cheez.equals("ghoda"))
            throw new IllegalStateException("godaam mein nahi");
    }
}
```

```java
import ch.qos.logback.classic.Level;
import org.slf4j.LoggerFactory;

void main() {
    // sirf is chhote program ke liye: config file ka pata
    System.setProperty("logback.configurationFile", "logback.xml");
    var s = new OrderService();
    s.lo("o7", "pen", 60);
    s.lo("o8", "ghoda", 1);

    IO.println("--- ab DEBUG chalu ---");
    var kalam = (ch.qos.logback.classic.Logger)
        LoggerFactory.getLogger("OrderService");
    kalam.setLevel(Level.DEBUG);
    s.lo("o9", "copy", 2);
}
```

Maven project mein pata dene wali line nahi chahiye. `src/main/resources/logback.xml` rakho, Logback khud dhoondh leta hai.

**Production wali config:** screen par ek line = ek JSON (machine padhegi), aur file jo khud katti rahe:

```xml file=prod.xml
<configuration>
  <appender name="JSON" class="ch.qos.logback.core.ConsoleAppender">
    <encoder class="ch.qos.logback.classic.encoder.JsonEncoder">
      <withFormattedMessage>true</withFormattedMessage>
      <withMessage>false</withMessage>
      <withArguments>false</withArguments>
      <withContext>false</withContext>
      <!-- neeche wale sirf kitaab ke liye band hain, tum mat karna -->
      <withLoggerName>false</withLoggerName>
      <withThrowable>false</withThrowable>
      <withTimestamp>false</withTimestamp>
      <withNanoseconds>false</withNanoseconds>
      <withSequenceNumber>false</withSequenceNumber>
      <withThreadName>false</withThreadName>
    </encoder>
  </appender>

  <appender name="FILE"
      class="ch.qos.logback.core.rolling.RollingFileAppender">
    <file>logs/app.log</file>
    <rollingPolicy class=
        "ch.qos.logback.core.rolling.SizeAndTimeBasedRollingPolicy">
      <fileNamePattern>logs/app.%d{yyyy-MM-dd}.%i.gz</fileNamePattern>
      <maxFileSize>10MB</maxFileSize>
      <maxHistory>14</maxHistory>
      <totalSizeCap>1GB</totalSizeCap>
    </rollingPolicy>
    <encoder>
      <pattern>%-5level %replace(%msg){'[\r\n]+',' / '}%n</pattern>
    </encoder>
  </appender>

  <logger name="org.shor" level="WARN"/>
  <root level="INFO">
    <appender-ref ref="JSON"/>
    <appender-ref ref="FILE"/>
  </root>
</configuration>
```

```java
import org.slf4j.*;

void main() throws IOException {
    System.setProperty("logback.configurationFile", "prod.xml");
    var log = LoggerFactory.getLogger("Bikri");
    try (var x = MDC.putCloseable("order", "o7")) {
        log.atInfo().addKeyValue("rs", 80).log("order poora");
    }
    LoggerFactory.getLogger("org.shor").info("main bahut bolta hoon");
    log.info("naam mila: {}", "Aman\nERROR server hack ho gaya");
    IO.println("--- logs/app.log ---");
    IO.print(Files.readString(Path.of("logs/app.log")));
}
```

**MDC aur threads.** Panna thread ka hota hai. Doosre thread ke paas khaali panna hai:

```java
import org.slf4j.MDC;        // logback ke saath

void main() throws Exception {
    MDC.put("order", "o7");
    try (var pool = Executors.newFixedThreadPool(1)) {
        pool.submit(() -> IO.println("pool: " + MDC.get("order"))).get();
        var panna = MDC.getCopyOfContextMap();
        pool.submit(() -> {
            MDC.setContextMap(panna);
            try { IO.println("copy: " + MDC.get("order")); }
            finally { MDC.clear(); }
        }).get();
        pool.submit(() -> IO.println("baad: " + MDC.get("order"))).get();
    }
}
```

### Line by line
- `o7` aur `o8` har line mein khud aaye. `putCloseable` ne kaam khatam hote hi panna saaf kiya. `%X{order:--}` = na ho to `-` likho.
- Pehle do orders mein `DEBUG` wali line nahi dikhi, root `INFO` par hai. Teesre mein ek hi class ka level khola, baaki app chup rahi.
- `log.error("... {}", cheez, e)`: exception **sabse aakhir** mein, uske liye `{}` nahi. Tabhi poori wajah aur line number aata hai. `%ex{short}` ne stack trace ki pehli line hi dikhayi.
- `org.shor` jaisi bak-bak karne wali library ko `WARN` par rakha, uski line gayab.
- JSON mein `kvpList` ke andar `rs` alag khaana hai. Ab log tool mein "rs 50 se zyada" dhoondh sakte ho.
- Aman ne naam mein nayi line daal kar nakli `ERROR` likhna chaha. Ise **log injection** kehte hain. JSON ne `\n` ko andar hi rakha, file mein `%replace` ne use `/` bana diya.
- Naya thread, `null`. Panna copy karke diya to mila. `clear` na karte to agle grahak ki line par purana order chipak jaata.

### Galti mat karna
- `log.debug("data " + bada.toString())`: level band ho tab bhi text banta hai. `{}` lo. Value banana hi mehnga ho to `if (log.isDebugEnabled())` ya `log.atDebug().addArgument(() -> mehnga())`.
- Password, token, OTP, card number, poora request body: **kabhi log mat karo**. Log bahut log padhte hain aur saalon rehte hain.
- `catch` mein log bhi kiya aur dobara `throw` bhi. Ek hi galti chaar baar chhapti hai. Ya sambhalo aur log karo, ya aage phenko.
- `e.printStackTrace()` ya `log.error(e.getMessage())`: pehla log tool tak nahi jaata, doosra stack trace kho deta hai.
- Docker container ke andar file mat likho. Screen (stdout) par likho, platform khud uthata hai. Container mita to file bhi gayi.

### Yaad rakho
SLF4J se bolo, Logback likhe. `{}` lagao, exception aakhir mein, raaz kabhi nahi.

### Practice
Q50.1 In char baaton ka level batao: order bana; database nahi mila; retry ke baad chal gaya; SQL mein kaunsi value gayi.
Q50.2 `Khaata.nikalo` mein sahi logs lagao: kamyab, kam balance aur galat rakam. Balance log karoge?
Q50.3 `log.error("fail: " + e)` mein teen dikkatein batao aur sahi line likho.
Q50.4 Test likho jo pakke se kahe ki bada order aane par `WARN` likha gaya. (`ListAppender`)
Q50.5 `CompletableFuture` ke kaam mein MDC apne aap pahuncha do: `lapeto(Runnable)` method likho.

## 51. Big-O aur sahi collection

### Kahani
Shaadi mein 500 jodi chappal ek dher mein hain. Apni dhoondne ke liye ek-ek ulto: kabhi pehli, kabhi 500vi. Doosri shaadi mein token milta hai: number 212, seedha khaana 212 se nikaal lo. Mehmaan 500 se 5000 ho jayein to dher wala das guna der lagata hai, token wala utni hi. **Big-O** yahi sawaal hai: bheed badhe to kaam kitna badhega?

### Matlab kya hai
- **n** = kitni cheezein hain.
- **O(1)** = n se farak nahi. **O(log n)** = har kadam mein aadha chhoota. **O(n)** = sab dekho. **O(n log n)** = achha sort. **O(n²)** = har cheez ke liye sab dekho.
- Big-O second nahi batata, **badhne ka tareeka** batata hai. n doguna: O(n) doguna, O(n²) chaar guna.
- **Amortized** = kabhi-kabhi mehnga, average sasta. `ArrayList` bhar jaye to badi tray mein sab copy karta hai, par aisa kam hota hai.

| Kaam | `ArrayList` | `ArrayDeque` | `HashMap` / `HashSet` | `TreeMap` / `TreeSet` | `PriorityQueue` |
|---|---|---|---|---|---|
| ant mein jodo | O(1)* | O(1)* | O(1)* | O(log n) | O(log n) |
| shuru se nikaalo | O(n) | O(1) | - | O(log n) | O(log n), sabse chhota |
| index se lo | O(1) | - | - | - | - |
| dhoondo (`contains`) | O(n) | O(n) | O(1) | O(log n) | O(n) |
| kram | daalne ka | daalne ka | koi nahi | sorted | sirf sabse chhota aage |

\* amortized. `HashMap` ka O(1) tab, jab `hashCode` achha ho.

### Code
Time ki jagah **kadam ginte** hain: `equals` ya `compareTo` kitni baar chala?

```java file=Naam.java
class Naam implements Comparable<Naam> {
    static long kadam = 0;
    private final int id;
    Naam(int id) { this.id = id; }

    @Override public boolean equals(Object o) {
        kadam++;
        return o instanceof Naam n && n.id == id;
    }
    @Override public int hashCode() { return Integer.hashCode(id); }
    @Override public int compareTo(Naam o) {
        kadam++;
        return Integer.compare(id, o.id);
    }
}
```

```java
long gino(Collection<Naam> c, int n) {
    for (int i = 0; i < n; i++) c.add(new Naam(i));
    Naam.kadam = 0;
    c.contains(new Naam(n - 1));           // sabse aakhri ko dhoondo
    return Naam.kadam;
}

long dedupe(Collection<Naam> dekhe, int n) {
    Naam.kadam = 0;
    for (int i = 0; i < n; i++) {
        var x = new Naam(i);
        if (!dekhe.contains(x)) dekhe.add(x);
    }
    return Naam.kadam;
}

void main() {
    IO.println("     n  ArrayList  TreeSet  HashSet | dedupe list / set");
    for (int n : new int[]{1000, 2000, 4000}) {
        IO.println("%6d %10d %8d %8d | %11d / %d".formatted(n,
            gino(new ArrayList<>(), n), gino(new TreeSet<>(), n),
            gino(new HashSet<>(), n),
            dedupe(new ArrayList<>(), n), dedupe(new HashSet<>(), n)));
    }
}
```

Ab **naapo**. Ghadi har baar alag bolti hai, isliye sirf farak dekho:

```java
long ms(Runnable r) {
    long best = Long.MAX_VALUE;
    for (int i = 0; i < 3; i++) {
        long t = System.nanoTime();
        r.run();
        best = Math.min(best, System.nanoTime() - t);
    }
    return best / 1000 + 1;                // microsecond
}

void main() {
    var ids = new ArrayList<Integer>();
    for (int i = 0; i < 20_000; i++) ids.add(i);
    var pakki = List.copyOf(ids);

    long a = ms(() -> pakki.stream().filter(pakki::contains).count());
    var set = new HashSet<>(pakki);
    long b = ms(() -> pakki.stream().filter(set::contains).count());
    IO.println("Set 10 guna se zyada tez: " + (a > 10 * b));

    long c = ms(() -> {
        var l = new ArrayList<>(pakki);
        while (!l.isEmpty()) l.remove(0);
    });
    long d = ms(() -> {
        var q = new ArrayDeque<>(pakki);
        while (!q.isEmpty()) q.poll();
    });
    IO.println("Line ke aage se: ArrayDeque tez: " + (c > d));
}
```

**Do lists jodna**, sabse aam dheema code. 3 orders hain, soch 3 lakh ki rakho:

```java
record Grahak(int id, String naam) {}
record Order(int grahakId, int rs) {}

void main() {
    var grahak = List.of(new Grahak(1, "Riya"), new Grahak(2, "Aman"));
    var orders = List.of(new Order(2, 50), new Order(1, 20),
                         new Order(2, 30));

    // dheema: har order ke liye poori grahak list. O(n x m)
    for (var o : orders)
        for (var g : grahak)
            if (g.id() == o.grahakId())
                IO.print(g.naam() + o.rs() + " ");
    IO.println("");

    // tez: pehle phone book banao, phir seedha dekho. O(n + m)
    var byId = grahak.stream()
        .collect(Collectors.toMap(Grahak::id, Function.identity()));
    for (var o : orders)
        IO.print(byId.get(o.grahakId()).naam() + o.rs() + " ");
    IO.println("");
}
```

### Line by line
- n doguna hua to `ArrayList` ke kadam doguna, `HashSet` ka 1 hi raha. `TreeSet` mein har doguna par thode se hi badhe.
- `dedupe` list ke saath O(n²): 1000 par lagbhag 5 lakh, 4000 par lagbhag 80 lakh. 4 guna data, 16 guna kaam.
- `dedupe` set mein `0` kyun? Har naam ka khaana khaali mila, to `equals` ki zaroorat hi nahi padi. Kaam zero nahi hai: hash nikaalna aur khaana dekhna is ginti mein nahi aata.
- `ms` mein 3 baar chala kar sabse chhota liya: pehli baar JVM garam ho rahi hoti hai. Yeh andaaza hai, pakka naap Chapter 55 ke JMH se.
- `remove(0)` ke baad saari list ek kadam khisakti hai. Line ke liye `ArrayDeque`.

**Kaunsa loon?**

| Sawaal | Lo |
|---|---|
| bas list, index, ghoomna | `ArrayList` |
| "hai ya nahi?" baar-baar | `HashSet` |
| id se cheez | `HashMap` |
| sorted chahiye, ya "10 se 20 ke beech" | `TreeMap` |
| line ya undo ka dher | `ArrayDeque` |
| hamesha sabse zaroori pehle | `PriorityQueue` |
| kai threads saath | `ConcurrentHashMap` |
| enum chaabi | `EnumMap` |

### Galti mat karna
- Loop ke andar chhupa hua loop: `list.contains`, `list.remove(0)`, `list.indexOf`, `str += x`. Dikhta ek line hai, chalta n baar hai.
- Loop ke andar **database query** ya HTTP call. Yeh Big-O se bhi mehnga hai: ek baar mein `where id in (...)` se sab lao.
- `text.matches("...")` ya `split` lambe loop mein: regex har baar dobara banta hai. `static final Pattern` rakho.
- Har cheez ka `hashCode` same ho to `HashMap` bhi dheemi list jaisa ho jaata hai (Q51.3).
- 20 cheezon ki list ko Set banane ki zid mat karo. Chhote n par saaf code jeetta hai. **Pehle naapo.**
- Memory bhi kharcha hai: `HashSet<Integer>` ek `int[]` se kai guna jagah leta hai. Tezi aksar memory dekar khareedi jaati hai.

### Yaad rakho
Loop ke andar "dhoondo" dikhe to Set ya Map socho. n doguna karke dekho kaam kitna badha.

### Practice
Q51.1 Big-O batao: (a) `list.get(i)`, (b) do for loop, dono n tak, ek ke andar ek, (c) `map.get(k)` n baar, (d) sort, phir ek loop.
Q51.2 Do badi lists mein kaunse email dono mein hain? O(n + m) mein nikaalo.
Q51.3 `hashCode` hamesha `1` lautaye to 1000 cheezon ke Set mein `contains` kitne kadam leta hai? Ginkar dekho.
Q51.4 10 lakh numbers aa rahe hain, sabse bade 3 chahiye, sab yaad rakhe bina. (`PriorityQueue`)
Q51.5 Yeh code dheema kyun hai, aur sudhaaro: `String s = ""; for (var w : shabd) s += w + ",";`

## 52. Saaf code: SOLID aur refactoring

### Kahani
Dadi ki rasoi mein har dabbe par naam likha hai: haldi, jeera, ajwain. Koi bhi aakar daal bana le. Chacha ki rasoi mein sab ek jaise kaale dabbe hain, aur ek dabbe mein cheeni bhi hai, sabun bhi. Chacha khud ko pata hai, par woh gaon gaye to khaana band. Code likha ek baar jaata hai, padha sau baar. Dabbon par naam likho.

### Matlab kya hai
- **Refactoring** = kaam wahi rakho, andar ka dhaancha sudhaaro. Nayi khoobi us waqt mat jodo.
- **Code smell** = badbu, jo kehti hai "yahan sadne wala hai". Error nahi, ishaara.
- **Immutability** = object banne ke baad nahi badalta. Kisi ne chupke se badla kya, yeh sawaal hi khatam.
- **SOLID** = paanch niyam, chapter 49 mein naam sune the, ab code mein:

| | Niyam | Seedhi baat |
|---|---|---|
| **S** | Single Responsibility | ek class badalne ki ek hi wajah |
| **O** | Open/Closed | naya jodo, purana mat chhedo |
| **L** | Liskov Substitution | bachcha papa ki jagah bina dhokhe chale |
| **I** | Interface Segregation | chhote vaade, jo chahiye wahi |
| **D** | Dependency Inversion | vaade par tiko, class par nahi. Bahar se lo |

### Code
**Pehle.** Yeh asli dukaanon mein roz milta hai:

```java file=Purana.java
class Purana {
    String p(String t, int a, int q, boolean f) {
        String r;
        if (t != null) {
            if (q > 0) {
                int x = a * q;
                if (t.equals("student")) {
                    x = x - x * 10 / 100;
                } else if (t.equals("teacher")) {
                    x = x - x * 20 / 100;
                } else if (t.equals("dost")) {
                    if (x > 500) x = x - 50;
                }
                if (f) x = x + 40;
                r = "Kul " + x;
            } else { r = "galat"; }
        } else { r = "galat"; }
        return r;
    }
}
```

**Baad mein.** Naam bolte hain, shuru mein jaanch, chhoot ek Map mein:

```java file=Bill.java
import java.util.Map;
import java.util.function.IntUnaryOperator;

record Order(String grahakType, int daam, int kitne, boolean gharTak) {
    Order {
        if (grahakType == null || kitne <= 0)
            throw new IllegalArgumentException("galat");
    }
}

class Bill {
    private static final int DELIVERY = 40;

    private final Map<String, IntUnaryOperator> chhoot;
    Bill(Map<String, IntUnaryOperator> chhoot) {
        this.chhoot = Map.copyOf(chhoot);
    }

    int kul(Order o) {
        int saaman = o.daam() * o.kitne();
        int katKar = chhoot
            .getOrDefault(o.grahakType(), rs -> rs)
            .applyAsInt(saaman);
        return katKar + (o.gharTak() ? DELIVERY : 0);
    }

    static IntUnaryOperator pratishat(int p) {
        return rs -> rs - rs * p / 100;
    }
}
```

Dono same kaam karte hain? **Sabhi mel** chala kar dekho. Yeh **characterization test** hai: purana code jo karta hai, sahi ya galat, use pakad lo:

```java
String naya(Bill b, String t, int a, int q, boolean f) {
    try { return "Kul " + b.kul(new Order(t, a, q, f)); }
    catch (IllegalArgumentException e) { return e.getMessage(); }
}

void main() {
    var bill = new Bill(Map.of(
        "student", Bill.pratishat(10),
        "teacher", Bill.pratishat(20),
        "dost", rs -> rs > 500 ? rs - 50 : rs));
    int same = 0, alag = 0;
    for (String t : Arrays.asList("student", "teacher", "dost", "x", null))
        for (int a : new int[]{0, 7, 99, 250})
            for (int q : new int[]{-1, 0, 1, 2, 3})
                for (boolean f : new boolean[]{true, false}) {
                    var p = new Purana().p(t, a, q, f);
                    if (p.equals(naya(bill, t, a, q, f))) same++;
                    else alag++;
                }
    IO.println("same " + same + ", alag " + alag);
    IO.println(naya(bill, "dost", 250, 3, true));
}
```

**L: bachche ne papa ka vaada toda.**

```java fail
class Khaata {
    int rs = 100;
    void nikalo(int x) { rs -= x; }
}
class FixedDeposit extends Khaata {
    @Override void nikalo(int x) {
        throw new UnsupportedOperationException("FD hai, ruko");
    }
}
void main() {
    for (Khaata k : List.of(new Khaata(), new FixedDeposit()))
        k.nikalo(10);
}
```

Compiler khush tha, chalte waqt toota. Hal: jo nikaal nahi sakta, woh "nikaalne wala" kahe hi mat. Isi se **I** bhi samajh aata hai, chhote vaade:

```java
interface Khaata { int balance(); }
interface Nikaasi { void nikalo(int x); }

class Bachat implements Khaata, Nikaasi {
    private int rs = 100;
    public int balance() { return rs; }
    public void nikalo(int x) { rs -= x; }
}
record FixedDeposit(int balance) implements Khaata {}

void main() {
    var b = new Bachat();
    List<Nikaasi> nikaalneWale = List.of(b);   // FD yahan aa hi nahi sakta
    nikaalneWale.forEach(n -> n.nikalo(10));
    List<Khaata> sab = List.of(b, new FixedDeposit(500));
    IO.println(sab.stream().mapToInt(Khaata::balance).sum());
}
```

**D: ghadi bahar se lo.** Andar `LocalTime.now()` likha to test raat ko alag chalega, din mein alag:

```java
class Dukaan {
    private final Clock ghadi;
    Dukaan(Clock ghadi) { this.ghadi = ghadi; }
    boolean khuli() {
        int h = LocalTime.now(ghadi).getHour();
        return h >= 9 && h < 21;
    }
}

record Tokri(String kiski, List<String> cheezein) {
    Tokri { cheezein = List.copyOf(cheezein); }      // apni copy
}

void main() {
    for (String t : List.of("08:59", "09:00", "21:00")) {
        var pal = Instant.parse("2026-01-05T" + t + ":00Z");
        IO.print(t + " " + new Dukaan(Clock.fixed(pal, ZoneOffset.UTC))
            .khuli() + "  ");
    }
    IO.println("");

    var bahar = new ArrayList<>(List.of("pen"));
    var tokri = new Tokri("Riya", bahar);
    bahar.add("ghoda");
    IO.println(tokri);
}
```

### Line by line
- `p(t, a, q, f)` ko samajhne ke liye poora padhna pada. `kul(order)` ko nahi.
- **Guard**: galat cheez darwaze (record ke constructor) par ruki. Andar ke do `else` gayab.
- Naya grahak type = Map mein ek line. `Bill` class khuli hi nahi. Yeh **O** hai.
- 200 mel, 0 alag. Ab himmat se purana hata sakte ho.
- `nikaalneWale` list mein `FixedDeposit` daaloge to **compile** hi nahi hoga. Galti raat ko nahi, abhi pakdi.
- 08:59 band, 09:00 khuli, 21:00 band: kinare jaanche, kal subah ka intezaar nahi kiya.
- `List.copyOf` ki wajah se bahar wala `ghoda` tokri mein nahi ghusa. Record akela kaafi nahi, andar ki list badal sakti hai.

**Badbu ki table:**

| Badbu | Hal |
|---|---|
| 60 line ka method | hisse nikaalo, har hisse ka naam |
| 5+ parameters | record bana do |
| `true, false, true` wale arguments | enum ya do alag method |
| wahi 5 line teen jagah | ek method |
| `if (type.equals(...))` kai jagah | Map, enum ya `sealed` + `switch` |
| `// yahan x badhao kyunki...` lambi safai | naam sudhaaro; comment sirf **kyun** ke liye |
| `Utils`, `Manager`, `Helper` class mein sab kuch | kaam ke hisaab se baanto |
| `null` lautana | `Optional` ya khaali list |

**Refactoring ke kadam:** (1) test ho, na ho to pehle likho; (2) ek chhota badlaav; (3) test chalao; (4) commit; (5) phir se. Refactoring aur nayi khoobi **alag commit** mein, warna reviewer dono ko nahi samjhega.

### Galti mat karna
- SOLID ko dharm mat banao. Ek hi implementation wala interface har class ke liye, 3 line ke 40 class: yeh bhi badbu hai. Dard dikhe tab todo.
- Do cheezein aaj same dikhti hain, par alag wajah se badlengi (school ki fees, hostel ki fees). Unhe zabardasti ek mat karo. Galat jod todna, copy-paste se mehnga hai.
- "Poora dobara likhte hain" aksar mahine kha jaata hai. Jis file ko chhoo rahe ho, use thoda saaf chhod do.
- Purane code ka ajeeb vyavahar bhi kisi ke kaam ka ho sakta hai. Badalne se pehle poochho.

### Yaad rakho
Naam bole, method chhota, galat cheez darwaze par ruke. Pehle test, phir safai.

### Practice
Q52.1 Naam sudhaaro: `int d; List<String> list1; boolean flag; void process(); class DataManager`.
Q52.2 Teen level gehra `if` ko guard se seedha karo: user null na ho, active ho, balance kaafi ho, tab hi `"ok"`.
Q52.3 `SmsSender` ko andar `new` karne wali `OrderService` ko sudhaaro, aur bina SMS bheje test karo.
Q52.4 `area(String shape, ...)` ke `if/else` ko `sealed` aur `switch` se likho. Naya shape bhool gaye to kaun batayega?
Q52.5 Kis class ne kaunsa niyam toda? (a) `Penguin extends Bird` jiska `udo()` error deta hai, (b) `Report` jo SQL bhi chalaye aur PDF bhi banaye, (c) `Worker` interface jisme `khaao()` bhi hai aur Robot use lagata hai.

## 53. Gradle, Maven aage, quality tools

### Kahani
Kapde ki factory mein silaai ke baad kameez seedha dukaan nahi jaati. Ek jaanchne wala **button seedhe hain** dekhta hai. Doosra kheench kar dekhta hai ki **silaai khulegi** to nahi. Teesra ginta hai ki sau mein se **kitni kameez dekhi** gayin. Teeno belt par khade hain, kisi ko yaad dilane ki zaroorat nahi. Build tool wahi belt hai.

### Matlab kya hai
- **Multi-module** = ek project, kai chhote jar. `core` (niyam), `app` (chalane wala). `app` ko `core` pata hai, ulta nahi.
- **Parent pom** = saanjhi parchi: versions ek jagah.
- **Transitive dependency** = dost ka dost. Tumne A manga, A ke saath B khud aaya.
- **Dependency conflict** = do raaste se ek hi library ke do version aaye. Jar ek hi lagega.
- **Gradle** = Maven jaisa hi, par parchi XML ki jagah Kotlin ya Groovy code. Purana kaam yaad rakhta hai, isliye bade projects mein tez.
- **Wrapper** (`./mvnw`, `./gradlew`) = tool ka version project ke saath. Sabke computer par wahi.
- **Checkstyle** = button: naam, lambai, brackets ka andaaz.
- **SpotBugs** = silaai: bytecode mein chhupi galtiyan, jaise `==` se String ki tulna.
- **JaCoCo** = ginti: tests ne kitni lines aur raaste chalaye. Ise **coverage** kehte hain.

### Code
```xml file=pom.xml
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <groupId>com.riya</groupId>
  <artifactId>dukaan</artifactId>
  <version>1.0</version>
  <packaging>pom</packaging>
  <modules>
    <module>core</module>
    <module>app</module>
  </modules>
  <properties>
    <maven.compiler.release>25</maven.compiler.release>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
  </properties>
  <build>
    <pluginManagement><plugins>
      <plugin>
        <artifactId>maven-compiler-plugin</artifactId>
        <version>3.16.0</version>
      </plugin>
      <plugin>
        <artifactId>maven-surefire-plugin</artifactId>
        <version>3.7.0</version>
      </plugin>
      <plugin>
        <artifactId>maven-dependency-plugin</artifactId>
        <version>3.11.0</version>
      </plugin>
      <plugin>
        <artifactId>maven-jar-plugin</artifactId>
        <version>3.5.1</version>
      </plugin>
    </plugins></pluginManagement>
  </build>
</project>
```

```xml file=core/pom.xml
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <parent>
    <groupId>com.riya</groupId>
    <artifactId>dukaan</artifactId>
    <version>1.0</version>
  </parent>
  <artifactId>core</artifactId>
  <dependencies>
    <dependency>
      <groupId>org.slf4j</groupId>
      <artifactId>slf4j-api</artifactId>
      <version>1.7.36</version>
    </dependency>
  </dependencies>
</project>
```

```xml file=app/pom.xml
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <parent>
    <groupId>com.riya</groupId>
    <artifactId>dukaan</artifactId>
    <version>1.0</version>
  </parent>
  <artifactId>app</artifactId>
  <dependencies>
    <dependency>
      <groupId>com.riya</groupId>
      <artifactId>core</artifactId>
      <version>${project.version}</version>
    </dependency>
    <dependency>
      <groupId>ch.qos.logback</groupId>
      <artifactId>logback-classic</artifactId>
      <version>1.6.8</version>
    </dependency>
  </dependencies>
</project>
```

```java file=core/src/main/java/com/riya/core/Bill.java
package com.riya.core;

public class Bill {
    public static int kul(int daam, int kitne) { return daam * kitne; }
}
```

```java file=app/src/main/java/com/riya/app/App.java
package com.riya.app;

import com.riya.core.Bill;
import org.slf4j.LoggerFactory;

public class App {
    public static void main(String[] args) {
        System.out.println("Kul " + Bill.kul(10, 3));
        LoggerFactory.getLogger(App.class).error("diary chal rahi hai");
    }
}
```

`core` purana SLF4J maangta hai, `logback` naya. Kaun jeetega?

```sh
mvn -q package dependency:copy-dependencies -DoutputDirectory=lib
ls app/lib
java -cp "app/target/app-1.0.jar:app/lib/*" com.riya.app.App
mvn dependency:tree -Dverbose | grep -A5 "app:jar"
```

Build pass, par log gayab! Ab parent mein ek jagah faisla karo:

```xml file=hal.xml
  <dependencyManagement>
    <dependencies>
      <dependency>
        <groupId>org.slf4j</groupId>
        <artifactId>slf4j-api</artifactId>
        <version>2.0.20</version>
      </dependency>
    </dependencies>
  </dependencyManagement>
```

```sh
sed -i '' '/<\/properties>/r hal.xml' pom.xml
rm -r app/lib
mvn -q package dependency:copy-dependencies -DoutputDirectory=lib
ls app/lib
java -cp "app/target/app-1.0.jar:app/lib/*" com.riya.app.App \
  | grep -oE "Kul.*|ERROR.*"
```

**Gradle mein `app` ki parchi** (Gradle is kitaab ke computer par nahi hai, isliye sirf dikhaya, output nahi):

```kotlin norun
// app/build.gradle.kts
plugins {
    application
}

repositories {
    mavenCentral()
}

dependencies {
    implementation(project(":core"))
    implementation("ch.qos.logback:logback-classic:1.6.8")
    testImplementation("org.junit.jupiter:junit-jupiter:6.1.3")
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
}

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(25)
    }
}

application {
    mainClass = "com.riya.app.App"
}

tasks.named<Test>("test") {
    useJUnitPlatform()
}
```

**Quality tools.** Pehla jaanchne wala to `javac` khud hai, bas use bolne do:

```java file=Bura.java
import java.util.*;

public class Bura {
    static String din(int n) {
        String s = "?";
        switch (n) {
            case 1: s = "Som";
            case 2: s = "Mangal";
        }
        return s;
    }

    public static void main(String[] args) {
        List naam = new ArrayList();
        naam.add(din(1));
        System.out.println(naam);
        try { Integer.parseInt("x"); } catch (NumberFormatException e) { }
    }
}
```

```sh
javac -Xlint:all -d out Bura.java 2>&1 | grep -E "warning"
java -cp out Bura
```

Checkstyle yahan install nahi hai. Uska **chhota bhai** 25 line mein, taaki dikhe ki andar jaadu nahi:

```java file=MiniCheck.java
import module java.base;

record Niyam(String naam, Pattern dhoondo) {}

void main(String[] args) throws IOException {
    var niyam = List.of(
        new Niyam("khaali catch", Pattern.compile("catch.*\\{\\s*\\}")),
        new Niyam("print ki jagah logger",
                  Pattern.compile("System\\.out")),
        new Niyam("80 se lambi line", Pattern.compile("^.{81,}")));
    int kitni = 0;
    for (String file : args) {
        var lines = Files.readAllLines(Path.of(file));
        for (int i = 0; i < lines.size(); i++)
            for (var n : niyam)
                if (n.dhoondo().matcher(lines.get(i)).find()) {
                    IO.println(file + ":" + (i + 1) + " " + n.naam());
                    kitni++;
                }
    }
    System.exit(kitni == 0 ? 0 : 1);
}
```

```sh
java MiniCheck.java Bura.java || echo "exit code $?, build ruka"
```

JaCoCo bhi aise hi sochta hai: har raaste par ek ghanti lagao, dekho kaunsi nahi baji:

```java
final Set<String> baji = new TreeSet<>();

String bill(int rs) {
    if (rs >= 1000) { baji.add("chhoot"); return "chhoot"; }
    baji.add("saada");
    return "saada";
}

void main() {
    var sabGhanti = Set.of("chhoot", "saada");
    bill(50);
    bill(60);
    IO.println("2 test: " + baji.size() * 100 / sabGhanti.size() + "%");
    bill(1000);
    IO.println("3 test: " + baji.size() * 100 / sabGhanti.size() + "%");
}
```

Asli tools `pom.xml` mein (sirf dikhaya, install nahi hain). `mvn verify` par teeno chalte hain:

```xml norun
<plugin>
  <groupId>com.github.spotbugs</groupId>
  <artifactId>spotbugs-maven-plugin</artifactId>
  <version>4.10.5.0</version>
  <executions>
    <execution><goals><goal>check</goal></goals></execution>
  </executions>
</plugin>
<plugin>
  <groupId>org.apache.maven.plugins</groupId>
  <artifactId>maven-checkstyle-plugin</artifactId>
  <version>3.6.0</version>
  <configuration>
    <configLocation>checkstyle.xml</configLocation>
    <consoleOutput>true</consoleOutput>
  </configuration>
  <executions>
    <execution><goals><goal>check</goal></goals></execution>
  </executions>
</plugin>
<plugin>
  <groupId>org.jacoco</groupId>
  <artifactId>jacoco-maven-plugin</artifactId>
  <version>0.8.16</version>
  <executions>
    <execution>
      <id>taiyaar</id>
      <goals><goal>prepare-agent</goal></goals>
    </execution>
    <execution>
      <id>had</id>
      <goals><goal>report</goal><goal>check</goal></goals>
      <configuration>
        <rules><rule>
          <element>BUNDLE</element>
          <limits><limit>
            <counter>LINE</counter>
            <value>COVEREDRATIO</value>
            <minimum>0.70</minimum>
          </limit></limits>
        </rule></rules>
      </configuration>
    </execution>
  </executions>
</plugin>
```

### Line by line
- Maven ka niyam: **sabse paas wala** jeetta hai, aur barabar doori par **pehle likha** wala. `core` pehle likha tha, isliye `1.7.36` jeeta aur naya `omitted for conflict` hua.
- Logback 1.6 SLF4J 2 maangta hai. Purane ke saath usne diary khuli hi nahi, sirf `StaticLoggerBinder` wali shikayat. Compile theek, chalte waqt chup. Yahi conflict ka sabse bura roop hai. Doosra roop: `NoSuchMethodError`.
- `dependencyManagement` = "yeh library jab bhi aaye, yahi version". Yeh library **jodta nahi**, sirf version tay karta hai.
- Doosri baar log dikhi. `grep` ne sirf line ke aage ka samay hataya.
- `javac` ne chaar warning di: teen `List` bina type ke, aur ek `fallthrough`: `switch` mein `break` bhoola, isliye Somwar ko Mangal chhapa! `MiniCheck` ne khaali `catch` aur print pakde.
- `exit code 1` = CI ruk gaya. Bina is ke tool sirf salah hai, jise koi nahi padhta.

| | Maven | Gradle |
|---|---|---|
| Parchi | XML, lambi par sab jagah same | Kotlin ya Groovy, chhoti |
| Conflict mein | sabse paas wala | sabse **bada** version |
| Tezi | theek | purana kaam yaad rakhta hai, bade project mein tez |
| Kahan | backend companies, Spring | Android, bade multi-module |
| Chalao | `./mvnw verify` | `./gradlew build` |

### Galti mat karna
- Coverage 100% ka peechha mat karo. Bina `assert` ka test bhi line chala deta hai. Coverage batata hai kya **nahi** jaancha, yeh nahi ki baaki sahi hai.
- Purane project mein sab niyam ek din mein chalu kiye to 9000 warning aayengi aur team tool band kar degi. Naye code se shuru karo.
- `core` se `app` ko mat bulao. Ghera ban jayega aur Maven build hi nahi karega.
- Library ka version `LATEST` ya `+` mat likho. Aaj chala, kal nahi.
- `mvn` ki jagah `./mvnw` chalao aur wrapper ki files git mein daalo.

### Yaad rakho
Build pass hona aur sahi jar hona alag baat hai. `dependency:tree` dekho, jaanch ko belt par lagao.

### Practice
Q53.1 `NoSuchMethodError` sirf server par aata hai, IDE mein nahi. Kadam batao.
Q53.2 `<exclusions>` aur `dependencyManagement` mein kab kaunsa?
Q53.3 Is project ko modules mein baanto: niyam, SQLite, command line, web. Kaun kisko jaanta hai?
Q53.4 `MiniCheck` mein niyam jodo: class ka naam bade akshar se shuru ho. Chala kar dikhao.
Q53.5 Coverage 90% hai par bug phir bhi aaya. Kaise? Chhota code dikhao.

## 54. Config, CLI aur jar

### Kahani
Halwai shaadi mein sirf mithai nahi lata. Apna chulha, kadhai, karchhi sab truck mein lata hai. Tumhare ghar chulha hai ya nahi, use farak nahi padta. Bas ek parchi maangta hai: kitne log, kitna meetha. Program ko bhi aise bhejo: saamaan andar, parchi (**config**) bahar se.

### Matlab kya hai
- **Config** = jo cheez jagah badalne par badle: port, database ka pata, had. Code mein mat likho.
- **Kram**: argument > environment variable > file > default. Sabse paas wala jeetta hai.
- **CLI** (command line app) = `java -jar godaam.jar bill --kitne 3`. Kaam ke baad **exit code**: 0 theek, baaki gadbad.
- **Runnable jar** = jar ke andar **manifest** batata hai `main` kahan hai.
- **Fat jar** (uber jar) = saari libraries ek hi jar mein.
- **jlink** = JDK mein se sirf zaroori modules nikaal kar chhoti Java banao.
- **jpackage** = `.dmg`, `.msi`, `.deb` jaisa installer. User ko Java dikhegi hi nahi.
- **GraalVM native image** = Java ko pehle se machine code. Turant shuru, par build dheemi aur reflection ke liye alag se batana padta hai.

### Code
```text file=src/main/resources/app.properties
dukaan.naam=Riya Store
dukaan.gst=5
```

```java file=src/main/java/com/riya/Config.java
package com.riya;

import java.io.*;
import java.util.*;

record Config(String naam, int gst, String apiKey) {
    Config {
        if (gst < 0 || gst > 40)
            throw new IllegalArgumentException("gst 0 se 40: " + gst);
    }

    static Config lao(Map<String, String> args, Map<String, String> env)
            throws IOException {
        var file = new Properties();
        try (var in = Config.class.getResourceAsStream(
                "/app.properties")) {
            file.load(in);
        }
        return new Config(
            pehla("naam", args, env, file),
            Integer.parseInt(pehla("gst", args, env, file)),
            env.getOrDefault("DUKAAN_API_KEY", ""));
    }

    private static String pehla(String k, Map<String, String> args,
            Map<String, String> env, Properties file) {
        if (args.containsKey(k)) return args.get(k);
        return env.getOrDefault("DUKAAN_" + k.toUpperCase(Locale.ROOT),
                                file.getProperty("dukaan." + k));
    }

    @Override public String toString() {
        return naam + ", gst " + gst + "%, key "
            + (apiKey.isEmpty() ? "nahi hai" : "***");
    }
}
```

```java file=src/main/java/com/riya/App.java
package com.riya;

import java.io.IOException;
import java.util.*;

public class App {
    static final String MADAD = """
        dukaan config
        dukaan bill <daam> <kitne> [--gst=N] [--naam=X]""";

    static int chalao(String[] args, Map<String, String> env)
            throws IOException {
        var flags = new HashMap<String, String>();
        var baaki = new ArrayList<String>();
        for (String a : args) {
            if (a.startsWith("--")) {
                String[] kv = a.substring(2).split("=", 2);
                flags.put(kv[0], kv.length == 2 ? kv[1] : "true");
            } else baaki.add(a);
        }
        if (baaki.isEmpty() || flags.containsKey("help")) {
            System.out.println(MADAD);
            return flags.containsKey("help") ? 0 : 2;
        }
        try {
            var c = Config.lao(flags, env);
            switch (baaki.getFirst()) {
                case "config" -> System.out.println(c);
                case "bill" -> {
                    if (baaki.size() != 3)
                        throw new IllegalArgumentException(
                            "bill ko daam aur kitne chahiye");
                    int rs = Integer.parseInt(baaki.get(1))
                           * Integer.parseInt(baaki.get(2));
                    System.out.println(c.naam() + ": "
                        + (rs + rs * c.gst() / 100));
                }
                default -> throw new IllegalArgumentException(
                    "anjaan command " + baaki.getFirst());
            }
            return 0;
        } catch (IllegalArgumentException e) {
            System.err.println("galti: " + e.getMessage());
            return 2;
        }
    }

    public static void main(String[] args) throws IOException {
        System.exit(chalao(args, System.getenv()));
    }
}
```

```xml file=pom.xml
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <groupId>com.riya</groupId>
  <artifactId>dukaan</artifactId>
  <version>1.0</version>
  <properties>
    <maven.compiler.release>25</maven.compiler.release>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
  </properties>
  <build>
    <finalName>dukaan</finalName>
    <plugins>
      <plugin>
        <artifactId>maven-compiler-plugin</artifactId>
        <version>3.16.0</version>
      </plugin>
      <plugin>
        <artifactId>maven-surefire-plugin</artifactId>
        <version>3.7.0</version>
      </plugin>
      <plugin>
        <artifactId>maven-jar-plugin</artifactId>
        <version>3.5.1</version>
        <configuration><archive><manifest>
          <mainClass>com.riya.App</mainClass>
          <addClasspath>true</addClasspath>
          <classpathPrefix>lib/</classpathPrefix>
        </manifest></archive></configuration>
      </plugin>
    </plugins>
  </build>
</project>
```

```sh
mvn -q package
unzip -p target/dukaan.jar META-INF/MANIFEST.MF | grep Main
java -jar target/dukaan.jar bill 100 2
DUKAAN_GST=12 java -jar target/dukaan.jar bill 100 2
DUKAAN_GST=12 java -jar target/dukaan.jar bill 100 2 --gst=18
DUKAAN_API_KEY=raaz123 java -jar target/dukaan.jar config
java -jar target/dukaan.jar bill sau 2 || echo "exit code $?"
java -jar target/dukaan.jar config --gst=90 || echo "exit code $?"
```

Ab **chhoti Java** banao aur app ko pack karo:

```sh
jdeps --print-module-deps target/dukaan.jar
jlink --add-modules java.base --strip-debug --output chhoti
chhoti/bin/java --list-modules | cut -d@ -f1
chhoti/bin/java -jar target/dukaan.jar bill 10 3
mkdir dabba && cp target/dukaan.jar dabba/
jpackage --type app-image --name Dukaan --input dabba \
  --main-jar dukaan.jar --runtime-image chhoti --dest bana
bana/Dukaan.app/Contents/MacOS/Dukaan bill 10 4
```

### Line by line
- File mein GST 5, isliye 210. Environment ne 12 kiya to 224. Argument ne 18 kiya to 236. Kram saaf dikha.
- `Config` ek hi baar bani, jaanch wahin hui. `gst=90` par app **shuru mein hi** ruki, bill banate waqt nahi.
- `toString` ne chaabi ki jagah `***` diya. Record ka apna `toString` chaabi chhaap deta!
- `chalao` number lautata hai, `System.exit` sirf `main` mein. Isliye test `chalao(...)` ko seedha bula sakta hai, aur `env` nakli Map de sakta hai.
- Jaankari `System.out` par, galti `System.err` par. Koi output ko file mein bheje to galti beech mein nahi ghusti.
- `addClasspath` tab kaam aata hai jab libraries hon: manifest mein likh deta hai "mere saathi `lib/` mein hain". `mvn dependency:copy-dependencies` unhe wahan rakhta hai.
- `jdeps` ne bataya sirf `java.base` chahiye. `jlink` ne wahi module liya. `jpackage` ne us Java ke saath poora app bana diya. Yeh Mac par chala, isliye `.app` bana. Installer usi system par banta hai jiske liye chahiye.

**Kaise bhejun?**

| Kahan | Kya |
|---|---|
| server, Docker | jar + JRE image |
| doosre Java wale developer | fat jar |
| aam user ka laptop | jpackage |
| CLI jo pal mein shuru ho, Lambda | GraalVM native image |

Fat jar ke liye Maven mein `maven-shade-plugin` (is kitaab mein nahi chalaya). Spring Boot apna plugin laata hai. Bade CLI ke liye **picocli** library lo: `--help`, types aur subcommands muft.

### Galti mat karna
- `java -jar` par `NoClassDefFoundError`: library jar ke andar hai hi nahi, na `lib/` mein. `-jar` ke saath `-cp` **chupchaap anadekha** hota hai.
- `new File("src/main/resources/x")` IDE mein chalta hai, jar mein nahi. `getResourceAsStream` lo.
- Password argument mein mat lo. `ps` command se har koi dekh sakta hai. Environment ya secret file lo.
- `jlink` ke baad `ClassNotFoundException` ya `NoClassDefFoundError`: reflection se use hua module `jdeps` ko nahi dikhta. `--add-modules` mein jodo (SQLite ke liye `java.sql`).
- Error par bhi exit code 0 diya to script aur CI samjhenge sab theek hai.

### Yaad rakho
Parchi bahar, saamaan andar. Galat config par shuru mein hi ruko. Exit code sach bole.

### Practice
Q54.1 Batao kahan rakhoge: GST ki dar, database password, `--dry-run`, log level, `MAX_NAAM = 50`.
Q54.2 `App.chalao` ke 4 test likho: sahi bill, env se gst, galat command, bina args.
Q54.3 `Config` mein `timeout` jodo jo `2s` ya `500ms` samjhe. `Duration` lautao.
Q54.4 Program ke beech `Ctrl+C` aaye to "file band ki" chhape. (`addShutdownHook`)
Q54.5 Ek CLI stdin se numbers padhe aur jod de, taaki `cat n.txt | java Jod.java` chale.

## 55. Tezi aur gadbad dhoondna

### Kahani
Riya ke ghar ki tanki do ghante mein khaali ho jaati hai. Papa bole "nayi tanki lao". Plumber ne pehle saare nal band karwaye aur **meter** dekha: ab bhi ghoom raha tha. Phir ek-ek pipe par kaan lagaya. Bathroom ke peeche leak mila, 50 rupaye ka kaam. Dheema program bhi aise hi: nayi tanki (bada server) se pehle meter dekho.

### Matlab kya hai
- **Profiler** = pipe par lagaya kaan: samay kis method mein ja raha hai.
- **JFR** (Java Flight Recorder) = JVM ke andar ka black box. CPU, memory, GC, taale, file sab record. Bojh kam, production mein bhi chalta hai.
- **Thread dump** = us pal har thread kya kar raha hai, uski photo. "App atki hai" ka pehla auzaar.
- **Heap dump** = poore godaam ki photo. **Class histogram** = uski chhoti list: kis class ke kitne object.
- **Memory leak** = kaam khatam, par kisi ne pata pakad rakha hai, to GC hata nahi sakta.
- **Throughput** = kul kitna kaam. **Latency** = ek request ko kitni der. **GC pause** = safai ke liye sab ruke.
- **JMH** = chhote code ko sahi naapne ka auzaar.

### Code
Ek dheemi report. Shak kisi par bhi ho sakta hai, isliye poochhte hain:

```java file=Report.java
import java.util.*;

public class Report {
    record Order(int id, String grahak) {}

    static long kul(List<Order> orders) {
        long s = 0;
        for (Order o : orders) s += o.id() % 100;
        return s;
    }

    static int grahakGino(List<Order> orders) {
        var dekhe = new ArrayList<String>();
        for (Order o : orders)
            if (!dekhe.contains(o.grahak())) dekhe.add(o.grahak());
        return dekhe.size();
    }

    public static void main(String[] args) {
        var orders = new ArrayList<Order>();
        for (int i = 0; i < 40_000; i++)
            orders.add(new Order(i, "grahak-" + i % 20_000));
        System.out.println(kul(orders) + " rs, "
                           + grahakGino(orders) + " grahak");
    }
}
```

```sh
javac Report.java
java -Xlog:jfr*=off -Xlog:disable -Xlog:all=error:stderr \
  -XX:StartFlightRecording:filename=r.jfr,settings=profile Report
jfr view hot-methods r.jfr | sed -n '6s/(.*//p'
```

Sabse garam `ArrayList` ke andar ka dhoondna hai. Par use **kisne** bulaya? JFR file ko Java se bhi padh sakte ho:

```java
import jdk.jfr.consumer.RecordingFile;

void main() throws IOException {
    var kaun = new HashMap<String, Integer>();
    for (var e : RecordingFile.readAllEvents(Path.of("r.jfr"))) {
        if (!e.getEventType().getName().equals("jdk.ExecutionSample"))
            continue;
        e.getStackTrace().getFrames().stream()
            .map(f -> f.getMethod())
            .filter(m -> m.getType().getName().equals("Report"))
            .findFirst()
            .ifPresent(m -> kaun.merge(m.getName(), 1, Integer::sum));
    }
    int sab = kaun.values().stream().mapToInt(x -> x).sum();
    var top = Collections.max(kaun.entrySet(), Map.Entry.comparingByValue());
    IO.println("Sabse garam: " + top.getKey());
    IO.println("80% se zyada wahi: " + (top.getValue() > 0.8 * sab));
}
```

Ab **leak**. Server jaisa program jo har session yaad rakhta hai aur bhoolta nahi:

```java file=Leak.java
import java.util.*;

public class Leak {
    record Session(String naam, byte[] data) {}
    static final Map<Integer, Session> CACHE = new HashMap<>();

    public static void main(String[] args) throws Exception {
        for (int i = 0; i < 5000; i++)
            CACHE.put(i, new Session("user" + i, new byte[1000]));
        System.out.println("taiyaar");
        Thread.sleep(20_000);
    }
}
```

```sh
javac Leak.java
java -Xmx64m Leak > app.log & echo $! > pid
until grep -q taiyaar app.log; do sleep 0.1; done
jcmd $(cat pid) GC.class_histogram | grep Session | awk '{print $4, $2}'
jcmd $(cat pid) GC.heap_dump $PWD/godaam.hprof | grep -o "dump file created"
kill $(cat pid)
```

Aur "app atki hai". Do thread ek doosre ka taala maang rahe hain (**deadlock**):

```java
import java.lang.management.ManagementFactory;

void pakdo(Object pehla, Object doosra, CountDownLatch dono) {
    synchronized (pehla) {
        dono.countDown();
        try { dono.await(); } catch (InterruptedException e) { return; }
        synchronized (doosra) { IO.println("kabhi nahi"); }
    }
}

void main() throws Exception {
    var chamach = new Object();
    var plate = new Object();
    var dono = new CountDownLatch(2);
    Thread.ofPlatform().daemon().name("Riya")
        .start(() -> pakdo(chamach, plate, dono));
    Thread.ofPlatform().daemon().name("Aman")
        .start(() -> pakdo(plate, chamach, dono));

    var jasoos = ManagementFactory.getThreadMXBean();
    long[] ids;
    while ((ids = jasoos.findDeadlockedThreads()) == null) Thread.sleep(10);
    Arrays.stream(jasoos.getThreadInfo(ids))
        .map(i -> i.getThreadName() + " ruka hai, taala "
                  + i.getLockOwnerName() + " ke paas")
        .sorted().forEach(IO::println);
}
```

### Line by line
- JFR ne bataya: garmi `grahakGino` mein hai, `kul` mein nahi. Hal Chapter 51 wala: `ArrayList` ki jagah `HashSet`. Bina naape hum `kul` ko chamkate rehte.
- `jfr view hot-methods` ki asli table mein `Samples` aur `Percent` bhi hain. Woh har baar thode badalte hain, isliye yahan sirf naam liye.
- `jfr view` ke aur kaam ke naam: `gc-pauses`, `allocation-by-class`, `contention-by-site`, `memory-leaks-by-class`. **JDK Mission Control** yahi file graph mein dikhata hai.
- Lambi `-Xlog` line sirf JFR ki baatein chup karne ke liye hai.
- `5000` session zinda hain. 10 minute baad dobara dekho: ginti sirf badhti rahe to wahi leak hai.
- Heap dump ko **Eclipse MAT** ya VisualVM mein kholo aur "path to GC roots" dekho: pata kisne pakda hai? Yahan `Leak.CACHE`.
- Deadlock mein dono naam saaf aa gaye. Server par yahi `jcmd <pid> Thread.print` deta hai. Hal: taale hamesha **ek hi kram** mein lo.

**GC kaunsa?** Pehle JVM ko khud chunne do.

| GC | Button | Kab |
|---|---|---|
| **Serial** | `-XX:+UseSerialGC` | chhota heap (100 MB tak), ek CPU |
| **Parallel** | `-XX:+UseParallelGC` | raat ka bhaari kaam, lamba pause chalega |
| **G1** | aam taur par default | web server, sabka santulan |
| **ZGC** | `-XX:+UseZGC` | bada heap, pause 1 ms se kam chahiye |

**JMH ki soch** (install nahi, sirf dikhaya). Ghadi se naapne mein teen dhokhe hain: JVM abhi thandi hai, JIT ne bekaar jawab wala code hi **uda diya**, ya usne jawab pehle se jod liya. JMH garam karta hai, alag JVM mein chalata hai aur jawab "kha" leta hai:

```java norun
@State(Scope.Benchmark)
@BenchmarkMode(Mode.AverageTime)
@OutputTimeUnit(TimeUnit.NANOSECONDS)
@Fork(2) @Warmup(iterations = 5) @Measurement(iterations = 5)
public class DhoondoBench {
    @Param({"10", "1000"}) int n;
    List<Integer> list;
    Set<Integer> set;

    @Setup public void taiyaari() {
        list = IntStream.range(0, n).boxed().toList();
        set = new HashSet<>(list);
    }
    @Benchmark public boolean list() { return list.contains(n - 1); }
    @Benchmark public boolean set() { return set.contains(n - 1); }
}
```

**Dheemi app ke kadam:** (1) lakshya likho: "95% request 200 ms mein"; (2) naapo, log aur metrics se dekho kaunsi request; (3) pehle bahar dekho: database query, HTTP call, taala, khaali pool; (4) JFR chalao; (5) **ek** cheez badlo; (6) dobara naapo.

### Galti mat karna
- Zyada `-Xmx` leak ka hal nahi, bas girne ka samay badhata hai.
- Heap dump mein users ka data aur **passwords** hote hain. JFR file mein environment variables bhi hote hain. Dono ko raaz ki tarah rakho, chat mein mat bhejo.
- Heap dump lete waqt app rukti hai. Bade heap par ek server ko pehle line se hatao.
- `-XX:+HeapDumpOnOutOfMemoryError` pehle se laga kar rakho. Girne ke baad photo nahi milti.
- 50 JVM flags internet se copy mat karo. Aadhe purane hain. Har flag ke saath naap hona chahiye.
- Container mein heap memory ka sirf hissa hai. Threads, metaspace bhi jagah lete hain, isliye `-Xmx` ko container ki had ke barabar mat rakho.

### Yaad rakho
Naapo, ek cheez badlo, phir naapo. Atka = thread dump. Memory = histogram. Dheema = JFR.

### Practice
Q55.1 Kaunsa auzaar: (a) CPU 100%, (b) CPU 0% par jawab nahi, (c) memory roz 1 GB badhti hai, (d) har ghante 3 second ka jhatka.
Q55.2 `Report.grahakGino` theek karo aur `kadam` ginkar farak dikhao.
Q55.3 `Leak.CACHE` ko 100 ki had do: sabse purana hate. (`LinkedHashMap`, `removeEldestEntry`)
Q55.4 Deadlock wale code ko bina `synchronized` hataye theek karo.
Q55.5 Is naap mein kya galat hai: `long t = System.nanoTime(); hisaab(); IO.println(System.nanoTime() - t);`
Q55.6 Apna JFR event banao: `BillBana`, jisme `rs` ho, aur use padh kar jod nikaalo.

## Revision Test 8

R8.1 SLF4J aur Logback ka farak. MDC kab dhokha deta hai?
R8.2 `ArrayList`, `HashSet`, `ArrayDeque`, `TreeMap`: ek-ek kaam jisme wahi sabse sahi hai.
R8.3 Refactoring ke paanch kadam. Pehla kadam test kyun hai?
R8.4 Do raaste se ek library ke do version aaye. Maven kaunsa lega, Gradle kaunsa? Tum kya karoge?
R8.5 Config ka kram likho. `System.exit` sirf `main` mein kyun?
R8.6 `java -jar app.jar` par `NoClassDefFoundError`. Do wajah.
R8.7 Production ki app atki hui hai. Pehle 4 command ya kadam.
R8.8 Yeh method O(n²) hai. O(n) banao: `boolean dohra(List<Integer> l)` jo har jodi ki tulna karta hai.

## Project 8 (Final): Godaam, ek asli inventory app

**Goal:** Dukaan ka stock sambhalne wali command line app: SQLite database, CSV se import, logs, config, tests, aur ek jar jo kahin bhi chale. Yahi dhaancha naukri mein bhi milega.

**Kaise dikhega:**

```text
$ java -jar godaam.jar import saaman.csv
2 aaye, 1 kharab
line 3: kitne number nahi: das
$ java -jar godaam.jar bech pen 95
pen: 5 bache
KAM STOCK: pen (5)
$ java -jar godaam.jar bech pen 50
galti: pen sirf 5 hain           (exit code 2)
$ java -jar godaam.jar list
pen        5  Rs 10.00
copy      40  Rs 45.50
```

**Niyam:**

- **Parat**: `Cli` -> `GodaamService` -> `Repo` (interface). Service mein na SQL ho, na `println`.
- Paisa **paise** mein (`long`), dikhate waqt rupaye. `double` nahi.
- Bechna ek hi SQL `update` se jisme stock ki shart ho, taaki do counter saath bechein to stock minus na ho.
- CSV ki kharab line poore import ko na roke. Achhi lines ek transaction mein.
- Config: `GODAAM_DB`, `GODAAM_KAM` (kitne par chetavni), `LOG_LEVEL`. Galat ho to shuru mein ruke.
- Log **stderr** par, jawab stdout par. Har command ko ek id, MDC mein.
- Exit code: 0 theek, 2 user ki galti, 1 andar ki gadbad.
- Kam se kam 6 test, SQLite asli par memory mein ya temp file mein.

**Steps:**

1. `Item` record (naam, kitne, daamPaise) apni jaanch ke saath. `GodaamError` = user ki galti.
2. `Repo` interface, phir `SqliteRepo`.
3. `GodaamService`: `aaya`, `becho`, `sab`, `importKaro`.
4. `Config` aur `Cli.chalao(args)` jo exit code lautaye.
5. `logback.xml`, stderr par.
6. Tests: service ka niyam, repo asli SQLite par, CLI ka exit code.
7. Jar banao, `lib/` ke saath `java -jar` se chalao.

**Extra challenge:** Har badlaav `itihaas` table mein (kab, kya, kitna), aur `itihaas pen` command. Phir `jlink` se chhoti Java ke saath pack karo.

## Aage kya?

Shabaash! Ab tum Java sirf likhte nahi, **samajhte, naapte aur bhejte** bhi ho.

1. **Spring Boot book**: isi Java se asli websites aur APIs. Yahan ke Chapter 44, 45 aur 47 wahan roz kaam aayenge.
2. **Databases book**: SQL, index, transactions andar tak.
3. **DSA book**: Chapter 51 yahan se aage badhta hai, interview ke sawaal ke saath.
4. **DevOps** aur **AWS** books: jar ko Docker, CI/CD aur cloud tak.
5. **AI Agents** aur **ML** books, pehle **Python** book: AI ki duniya wahan basti hai. Project 7 wala agent wahan bada hota hai.
6. Doosra raasta: **JavaScript + TypeScript**, phir **React** aur **Node**. Python ka backend dekhna ho to **FastAPI**.

Project 8 ko GitHub par daalo, README aur tests ke saath. Phir kisi achhi open source library ka code padho, doosron ka code padhna sabse tez school hai. Naya Java version har 6 mahine mein aata hai, "What's new in Java" padhte raho.
