### Q43.1
`int x` (method ke andar): stack. `new Kutta()`: heap. `Kutta k` variable: stack par **pata**, kutta heap par. Array: heap, chahe `int[]` ho.
### Q43.2
`OutOfMemoryError`: godaam bhar gaya, bahut objects zinda hain. `StackOverflowError`: ek thread ki mez bhar gayi, aam taur par recursion nahi ruka.
### Q43.3
`static` list hamesha zinda. Har user ka pata usme, to GC kisi ko nahi hata sakta. Had wala cache lo ya database.
### Q43.4
Dono jayenge. GC ginti nahi karta, **jadon** (chalte threads, static fields) se raasta dhoondta hai. Raasta nahi to safai, chahe aapas mein jude hon.
### Q43.5
1. `-Xlog:gc` se dekho GC kitna chal raha. 2. Heap dump lo (`jcmd <pid> GC.heap_dump file`). 3. Analyzer (jaise Eclipse MAT) mein dekho sabse zyada jagah kisne li aur use kaun pakde hai.
### Q44.1
```java
@Retention(RetentionPolicy.RUNTIME) @interface Jaanch {}

static class MeriTests {
    @Jaanch public void jod() {
        if (2 + 2 != 4) throw new AssertionError();
    }
    @Jaanch public void toota() { throw new AssertionError("5 chahiye"); }
}

void main() throws Exception {
    var o = new MeriTests();
    var ms = Arrays.stream(MeriTests.class.getDeclaredMethods())
        .filter(m -> m.isAnnotationPresent(Jaanch.class))
        .sorted(Comparator.comparing(Method::getName)).toList();
    for (Method m : ms) {
        try {
            m.invoke(o);
            IO.println("PASS " + m.getName());
        } catch (InvocationTargetException e) {
            IO.println("FAIL " + m.getName() + ": "
                       + e.getCause().getMessage());
        }
    }
}
```
### Q44.2
```java
@Retention(RetentionPolicy.RUNTIME) @interface Zaroori {}

static class Form {
    @Zaroori String naam;
    String shauk;
}

void check(Object o) throws IllegalAccessException {
    for (Field f : o.getClass().getDeclaredFields()) {
        f.setAccessible(true);
        if (f.isAnnotationPresent(Zaroori.class) && f.get(o) == null)
            throw new IllegalArgumentException(f.getName() + " chahiye");
    }
}

void main() throws Exception {
    try { check(new Form()); }
    catch (IllegalArgumentException e) { IO.println(e.getMessage()); }
}
```
Spring ka `@NotNull` bilkul aise hi kaam karta hai.
### Q44.3
```java
record Phal(String naam, int daam) {}

Map<String, Object> map(Record r) throws Exception {
    var m = new LinkedHashMap<String, Object>();
    for (var c : r.getClass().getRecordComponents()) {
        c.getAccessor().setAccessible(true);
        m.put(c.getName(), c.getAccessor().invoke(r));
    }
    return m;
}

void main() throws Exception { IO.println(map(new Phal("aam", 80))); }
```
### Q44.4
`false`. Sticker compile ke baad phenk diya gaya, chalte waqt hai hi nahi.
### Q45.1
```java file=Madad.java
class Madad { static String hi() { return "Namaste"; } }
```
```java file=App.java
class App {
    public static void main(String[] a) {
        System.out.println(Madad.hi());
    }
}
```
```sh
javac -d out Madad.java App.java
ls out
java -cp out App
```
### Q45.2
```xml norun
<dependency>
  <groupId>tools.jackson.core</groupId>
  <artifactId>jackson-databind</artifactId>
  <version>3.3.1</version>
</dependency>
```
Naya version `central.sonatype.com` par dekho.
### Q45.3
`compile`: har jagah (default). `test`: sirf tests mein. `provided`: compile mein chahiye, chalte waqt server dega. `runtime`: sirf chalte waqt, jaise database driver.
### Q45.4
1 = major: purana code toot sakta hai. 4 = minor: naya joda, purana chalega. 2 = patch: sirf bug theek.
### Q45.5
```java norun
module com.riya.dukaan {
    requires java.sql;
    exports com.riya.dukaan;
}
```
### Q46.1
```java file=Ganit.java
class Ganit {
    static boolean prime(int n) {
        if (n < 2) return false;
        for (int i = 2; i * i <= n; i++) if (n % i == 0) return false;
        return true;
    }
}
```
```java junit
import static org.junit.jupiter.api.Assertions.assertEquals;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

class GanitTest {
    @ParameterizedTest
    @CsvSource({"0,false", "1,false", "2,true", "9,false", "97,true"})
    void prime(int n, boolean chahiye) {
        assertEquals(chahiye, Ganit.prime(n));
    }
}
```
### Q46.2
```java file=Khaata.java
class Khaata {
    private int rs = 100;
    boolean nikalo(int x) {
        if (x <= 0 || x > rs) return false;
        rs -= x;
        return true;
    }
    int rs() { return rs; }
}
```
```java junit
import static org.junit.jupiter.api.Assertions.*;
import org.junit.jupiter.api.Test;

class KhaataTest {
    Khaata k = new Khaata();

    @Test void pooraNikalSakta() {
        assertTrue(k.nikalo(100));
        assertEquals(0, k.rs());
    }
    @Test void zyadaNahi() {
        assertFalse(k.nikalo(101));
        assertEquals(100, k.rs());
    }
    @Test void minusNahi() { assertFalse(k.nikalo(-5)); }
}
```
### Q46.3
```java file=Dukaan.java
interface Bank { boolean kaato(int rs); }

class Dukaan {
    private final Bank bank;
    Dukaan(Bank b) { bank = b; }
    String becho(int rs) {
        try { return bank.kaato(rs) ? "Le jao" : "Paise nahi"; }
        catch (IllegalStateException e) { return "Bank band, baad mein"; }
    }
}
```
```java junit
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.Mockito.*;
import org.junit.jupiter.api.Test;

class DukaanTest {
    @Test void bankBand() {
        Bank b = mock(Bank.class);
        when(b.kaato(anyInt())).thenThrow(new IllegalStateException());
        assertEquals("Bank band, baad mein", new Dukaan(b).becho(50));
    }
}
```
### Q46.4
```java file=Roman.java
import java.util.Map;

class Roman {
    static final Map<Character, Integer> V = Map.of('I', 1, 'V', 5,
        'X', 10, 'L', 50, 'C', 100, 'D', 500, 'M', 1000);
    static int romanSe(String s) {
        int kul = 0;
        for (int i = 0; i < s.length(); i++) {
            int v = V.get(s.charAt(i));
            boolean aageBada = i + 1 < s.length()
                && V.get(s.charAt(i + 1)) > v;
            kul += aageBada ? -v : v;
        }
        return kul;
    }
}
```
```java junit
import static org.junit.jupiter.api.Assertions.assertEquals;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

class RomanTest {
    @ParameterizedTest
    @CsvSource({"I,1", "IV,4", "XIV,14", "MCMXCIX,1999"})
    void badlo(String r, int n) { assertEquals(n, Roman.romanSe(r)); }
}
```
### Q46.5
`assertTrue(true)` kabhi fail nahi hoga, kuch jaancha hi nahi. 10 cheezein ek test mein: pehli fail hui to baaki 9 ka pata nahi chalega.
### Q47.1
```java
import java.sql.*;

record Student(int id, String naam) {}

List<Student> sab(Connection c) throws SQLException {
    var l = new ArrayList<Student>();
    try (var s = c.createStatement();
         var r = s.executeQuery(
             "select id, naam from student order by id")) {
        while (r.next()) l.add(new Student(r.getInt(1), r.getString(2)));
    }
    return l;
}

void main() throws SQLException {
    try (var c = DriverManager.getConnection("jdbc:sqlite::memory:");
         var s = c.createStatement()) {
        s.execute("create table student (id integer, naam text)");
        s.execute("insert into student values (1, 'Riya'), (2, 'Aman')");
        IO.println(sab(c));
    }
}
```
### Q47.2
```java
import java.sql.*;

record Student(int id, String naam) {}

Optional<Student> dhoondo(Connection c, int id) throws SQLException {
    try (var p = c.prepareStatement(
            "select id, naam from student where id = ?")) {
        p.setInt(1, id);
        try (var r = p.executeQuery()) {
            return r.next() ? Optional.of(
                new Student(r.getInt(1), r.getString(2)))
                : Optional.empty();
        }
    }
}

void main() throws SQLException {
    try (var c = DriverManager.getConnection("jdbc:sqlite::memory:");
         var s = c.createStatement()) {
        s.execute("create table student (id integer, naam text)");
        s.execute("insert into student values (1, 'Riya')");
        IO.println(dhoondo(c, 1) + " " + dhoondo(c, 9));
    }
}
```
### Q47.3
```java
import java.sql.*;

void main() throws SQLException {
    String chor = "x' or '1'='1";
    try (var c = DriverManager.getConnection("jdbc:sqlite::memory:");
         var s = c.createStatement()) {
        s.execute("create table u (naam text)");
        s.execute("insert into u values ('Riya'), ('Aman')");
        var r = s.executeQuery(
            "select count(*) from u where naam = '" + chor + "'");
        r.next();
        IO.println("Jodne wala: " + r.getInt(1) + " log mil gaye!");
        try (var p = c.prepareStatement(
                "select count(*) from u where naam = ?")) {
            p.setString(1, chor);
            var r2 = p.executeQuery();
            r2.next();
            IO.println("? wala: " + r2.getInt(1));
        }
    }
}
```
### Q47.4
```java norun
interface StudentRepo {
    Optional<Student> dhoondo(int id);
    void save(Student s);
}

class JdbcStudentRepo implements StudentRepo { /* upar wala code */ }
class MemoryStudentRepo implements StudentRepo { /* andar Map */ }
```
App ko sirf vaada pata hai. Test mein Memory wala do, asli mein Jdbc wala. Database badlo to app nahi badlegi.
### Q47.5
Nayi line jodna dheema hai (kai chakkar, password check). Har request par naya khologe to app dheemi aur database thak jayega. Pool 10 lines taiyaar rakhta hai, udhaar deta hai, wapas leta hai.
### Q48.1
```java
import com.sun.net.httpserver.HttpServer;
import java.net.http.*;

void main() throws Exception {
    var s = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
    s.createContext("/", x -> {
        byte[] b = x.getRequestBody().readAllBytes();
        x.sendResponseHeaders(200, b.length);
        try (var o = x.getResponseBody()) { o.write(b); }
    });
    s.start();
    try (var c = HttpClient.newHttpClient()) {
        var req = HttpRequest.newBuilder(URI.create(
                "http://127.0.0.1:" + s.getAddress().getPort()))
            .timeout(Duration.ofSeconds(2))
            .header("Content-Type", "application/json")
            .POST(HttpRequest.BodyPublishers.ofString("{\"a\":1}"))
            .build();
        IO.println(c.send(req, HttpResponse.BodyHandlers.ofString())
            .body());
    } finally { s.stop(0); }
}
```
### Q48.2
```java
import tools.jackson.databind.json.JsonMapper;

record Item(String naam, int rs) {}
record Order(List<Item> items) {}

void main() {
    var o = JsonMapper.shared().readValue("""
        {"items":[{"naam":"pen","rs":10},{"naam":"bag","rs":500}]}
        """, Order.class);
    IO.println(o.items().stream().mapToInt(Item::rs).sum());
}
```
### Q48.3
```java
import com.sun.net.httpserver.HttpServer;
import java.net.http.*;

void main() throws Exception {
    var s = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
    s.createContext("/", x -> {
        byte[] b = x.getRequestURI().getPath().getBytes();
        x.sendResponseHeaders(200, b.length);
        try (var o = x.getResponseBody()) { o.write(b); }
    });
    s.start();
    String ghar = "http://127.0.0.1:" + s.getAddress().getPort();
    try (var c = HttpClient.newHttpClient()) {
        var sab = Stream.of("/a", "/b", "/c").map(p -> c.sendAsync(
            HttpRequest.newBuilder(URI.create(ghar + p)).build(),
            HttpResponse.BodyHandlers.ofString())
            .thenApply(HttpResponse::body)).toList();
        IO.println(sab.stream().map(CompletableFuture::join).toList());
    } finally { s.stop(0); }
}
```
Pehla `toList()` zaroori hai: sab request pehle nikal jayein, phir intezaar.
### Q48.4
```java
Optional<String> samjho(int status, String body) {
    return switch (status) {
        case 200 -> Optional.of(body);
        case 404 -> Optional.empty();
        default -> throw new IllegalStateException("Status " + status);
    };
}

void main() {
    IO.println(samjho(200, "hi") + " " + samjho(404, ""));
    try { samjho(503, ""); }
    catch (IllegalStateException e) { IO.println(e.getMessage()); }
}
```
`lao(url)` mein `send` ke baad `return samjho(r.statusCode(), r.body());`. Faisla alag method mein rakha to bina server ke test ho gaya.
### Q48.5
```java
import com.fasterxml.jackson.annotation.JsonProperty;
import tools.jackson.databind.json.JsonMapper;

record User(@JsonProperty("user_name") String userName) {}

void main() {
    var m = JsonMapper.shared();
    var u = m.readValue("{\"user_name\":\"riya\"}", User.class);
    IO.println(u + " " + m.writeValueAsString(u));
}
```
Dhyan do: annotations ka package Jackson 3 mein bhi purana wala hi hai.
### Q49.1
```java
interface Chai { int daam(); String naam(); }
record Saadi() implements Chai {
    public int daam() { return 10; }
    public String naam() { return "chai"; }
}
record Elaichi(Chai andar) implements Chai {
    public int daam() { return andar.daam() + 7; }
    public String naam() { return "elaichi " + andar.naam(); }
}

void main() {
    var c = new Elaichi(new Saadi());
    IO.println(c.naam() + " " + c.daam());
}
```
### Q49.2
```java
enum Config {
    EK;
    private final Map<String, String> m = new ConcurrentHashMap<>();
    void set(String k, String v) { m.put(k, v); }
    String get(String k) { return m.get(k); }
}

void main() {
    Config.EK.set("rang", "neela");
    IO.println(Config.EK.get("rang"));
}
```
Singleton chhupi hui global cheez hai: tests ek doosre ko bigaadte hain aur badalna mushkil. Behtar: ek object banao aur constructor se do.
### Q49.3
```java
class OldPrinter {
    void printText(String[] l) { IO.println(String.join("|", l)); }
}
interface Printer { void chhapo(String s); }
class PuranaAdapter implements Printer {
    private final OldPrinter p = new OldPrinter();
    public void chhapo(String s) { p.printText(s.split("\n")); }
}

void main() { new PuranaAdapter().chhapo("ek\ndo"); }
```
### Q49.4
```java
interface Command { void karo(); void ulta(); }

class Tv { int awaaz = 5; }

record Badhao(Tv tv) implements Command {
    public void karo() { tv.awaaz++; }
    public void ulta() { tv.awaaz--; }
}

void main() {
    var tv = new Tv();
    var kiya = new ArrayDeque<Command>();
    for (int i = 0; i < 3; i++) {
        var c = new Badhao(tv);
        c.karo();
        kiya.push(c);
    }
    kiya.pop().ulta();
    IO.println(tv.awaaz);
}
```
### Q49.5
(a) Strategy. (b) Decorator. (c) Observer.
### Q49.6
Teen class: `DataSource` (interface), `HtmlReport`, `EmailSender` (interface). `ReportService` teeno ko constructor se le. Ab HTML badle to email wali class nahi khulti, aur test mein nakli email chalta hai.
### R7.1
Stack: har thread ki mez, method calls. Heap: saanjha godaam, objects. GC: jis object tak koi raasta nahi, use hatata hai.
### R7.2
Nahi, sirf sticker hai. JUnit reflection se `@Test` wale methods dhoondta hai aur `invoke` karta hai.
### R7.3
Libraries laana, `src/main` compile, `src/test` compile, tests chalana, phir jar banana. Beech mein kuch fail hua to wahin ruk jaata hai.
### R7.4
SQL injection se bachata hai (data kabhi hukum nahi banta), aur wahi sawaal baar-baar tez chalta hai.
### R7.5
Mock: bahar ki, dheemi ya khatarnaak cheezein (bank, email). Nahi: records, lists, apni saadi classes. Unhe asli hi use karo.
### R7.6
```java
<A, B> Function<A, B> logWala(String naam, Function<A, B> f) {
    return a -> {
        B b = f.apply(a);
        IO.println(naam + "(" + a + ") = " + b);
        return b;
    };
}

void main() {
    Function<Integer, Integer> sq = x -> x * x;
    logWala("square", sq).andThen(logWala("lambai",
        x -> String.valueOf(x).length())).apply(12);
}
```
### P7
Pehle vaade. Har badi cheez apni file mein:
```java file=Jawab.java
import java.util.Map;

sealed interface Jawab {
    record Bolo(String text) implements Jawab {}
    record Chalao(String tool, Map<String, String> args)
        implements Jawab {}
}
```
```java file=Model.java
import java.util.List;

interface Model { Jawab poochho(List<String> messages); }
```
```java file=Tool.java
import java.lang.annotation.*;

@Retention(RetentionPolicy.RUNTIME)
@Target(ElementType.METHOD)
@interface Tool { String value(); }
```
```java file=Tools.java
import module java.base;

class Tools {
    private final Map<String, Method> methods = new TreeMap<>();
    private final Object malik;

    Tools(Object malik) {
        this.malik = malik;
        for (Method m : malik.getClass().getDeclaredMethods())
            if (m.isAnnotationPresent(Tool.class)) {
                m.setAccessible(true);
                methods.put(m.getName(), m);
            }
    }

    String chalao(String naam, Map<String, String> args) {
        Method m = methods.get(naam);
        if (m == null)
            return "ERROR: " + naam + " tool nahi. Yeh hain: "
                + methods.keySet();
        try {
            var v = List.copyOf(args.values());
            var t = m.getParameterTypes();
            if (v.size() != t.length)
                return "ERROR: " + t.length + " args chahiye";
            var asli = new Object[t.length];
            for (int i = 0; i < t.length; i++)
                asli[i] = badlo(t[i], v.get(i));
            return String.valueOf(m.invoke(malik, asli));
        } catch (InvocationTargetException e) {
            return "ERROR: " + e.getCause().getMessage();
        } catch (IllegalAccessException | IllegalArgumentException e) {
            return "ERROR: galat args";
        }
    }

    private static Object badlo(Class<?> t, String s) {
        return t == int.class ? (Object) Integer.parseInt(s) : s;
    }

    @Override public String toString() {
        return methods.values().stream().map(m -> m.getName()
            + Arrays.stream(m.getParameterTypes())
                .map(Class::getSimpleName)
                .collect(Collectors.joining(", ", "(", ")")))
            .toList().toString();
    }
}
```
```java file=Agent.java
import module java.base;

class Agent {
    private final Model model;
    private final Tools tools;
    private final List<String> messages = new ArrayList<>();

    Agent(Model model, Tools tools) {
        this.model = model;
        this.tools = tools;
    }

    String poochho(String sawaal) {
        messages.add("user: " + sawaal);
        for (int i = 0; i < 6; i++) {
            switch (model.poochho(List.copyOf(messages))) {
                case Jawab.Bolo(String text) -> {
                    messages.add("agent: " + text);
                    return text;
                }
                case Jawab.Chalao(String naam, var args) -> {
                    String r = tools.chalao(naam, args);
                    IO.println("  " + naam + "("
                        + String.join(", ", args.values()) + ") -> " + r);
                    messages.add("tool " + naam + ": " + r);
                }
            }
        }
        return "Had aa gayi. Insaan ko bulao.";
    }
}
```
```java file=Yaad.java
import java.sql.*;
import java.util.*;

class Yaad implements AutoCloseable {
    private final Connection c;

    Yaad(String file) throws SQLException {
        c = DriverManager.getConnection("jdbc:sqlite:" + file);
        try (var s = c.createStatement()) {
            s.execute("create table if not exists yaad "
                      + "(kya text primary key, value text)");
        }
    }

    void rakho(String kya, String value) throws SQLException {
        try (var p = c.prepareStatement(
                "insert or replace into yaad values (?, ?)")) {
            p.setString(1, kya);
            p.setString(2, value);
            p.executeUpdate();
        }
    }

    Map<String, String> sab() throws SQLException {
        var m = new TreeMap<String, String>();
        try (var s = c.createStatement();
             var r = s.executeQuery("select kya, value from yaad")) {
            while (r.next()) m.put(r.getString(1), r.getString(2));
        }
        return m;
    }

    @Override public void close() throws SQLException { c.close(); }
}
```
```java file=DukaanTools.java
import java.util.Map;

class DukaanTools {
    private final Yaad yaad;
    DukaanTools(Yaad yaad) { this.yaad = yaad; }

    @Tool("Cheez ka daam")
    int daam(String cheez) {
        Integer d = Map.of("pen", 10, "copy", 40).get(cheez);
        if (d == null)
            throw new IllegalArgumentException(cheez + " nahi bikta");
        return d;
    }

    @Tool("Do number guna karo")
    int guna(int a, int b) { return Math.multiplyExact(a, b); }

    @Tool("User ki baat yaad rakho")
    String yaad_rakho(String kya, String value) throws Exception {
        yaad.rakho(kya, value);
        return "ok";
    }
}
```
```java file=NakliModel.java
import java.util.*;

class NakliModel implements Model {
    private final Queue<Jawab> jawab;
    NakliModel(Jawab... j) { jawab = new ArrayDeque<>(List.of(j)); }
    public Jawab poochho(List<String> messages) { return jawab.remove(); }

    static Jawab bolo(String s) { return new Jawab.Bolo(s); }
    static Jawab tool(String naam, String... kv) {
        var m = new LinkedHashMap<String, String>();
        for (int i = 0; i < kv.length; i += 2) m.put(kv[i], kv[i + 1]);
        return new Jawab.Chalao(naam, m);
    }
}
```
Chalao:
```java
void main() throws Exception {
    try (var yaad = new Yaad("agent.db")) {
        var tools = new Tools(new DukaanTools(yaad));
        IO.println("Tools: " + tools);
        var agent = new Agent(new NakliModel(
            NakliModel.tool("daam", "cheez", "pen"),
            NakliModel.tool("guna", "a", "10", "b", "3"),
            NakliModel.bolo("3 pen 30 rupaye ke hain."),
            NakliModel.tool("daam", "cheez", "ghoda"),
            NakliModel.bolo("Ghoda hum nahi bechte."),
            NakliModel.tool("yaad_rakho", "kya", "naam", "value", "Riya"),
            NakliModel.bolo("Yaad rakh liya!")), tools);
        for (String q : List.of("3 pen kitne ke?", "Ghoda hai?",
                                "Main Riya hoon"))
            IO.println("Agent: " + agent.poochho(q));
    }
    try (var yaad = new Yaad("agent.db")) {
        IO.println("Dobara khola, yaad hai: " + yaad.sab());
    }
}
```
Args yahan **kram** se jaate hain. Asli model kram badal sakta hai, isliye wahan parameter ke naam se milao (`javac -parameters` se naam chalte waqt bhi milte hain).

Extra challenge. `HttpModel` agent ka ek bhi line nahi badalta:
```java file=HttpModel.java
import module java.base;
import module java.net.http;
import tools.jackson.databind.json.JsonMapper;

class HttpModel implements Model {
    private final HttpClient c = HttpClient.newHttpClient();
    private final URI url;
    HttpModel(URI url) { this.url = url; }

    public Jawab poochho(List<String> messages) {
        var json = JsonMapper.shared();
        try {
            var r = c.send(HttpRequest.newBuilder(url)
                .timeout(Duration.ofSeconds(30))
                .POST(HttpRequest.BodyPublishers.ofString(
                    json.writeValueAsString(messages))).build(),
                HttpResponse.BodyHandlers.ofString());
            if (r.statusCode() != 200)
                throw new IllegalStateException("" + r.statusCode());
            var n = json.readTree(r.body());
            if (n.has("text"))
                return new Jawab.Bolo(n.get("text").asString());
            var args = new LinkedHashMap<String, String>();
            for (var e : n.get("args").properties())
                args.put(e.getKey(), e.getValue().asString());
            return new Jawab.Chalao(n.get("tool").asString(), args);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Roka gaya", e);
        }
    }
}
```
```java
import com.sun.net.httpserver.HttpServer;

void main() throws Exception {
    var s = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
    s.createContext("/", x -> {
        var in = new String(x.getRequestBody().readAllBytes());
        byte[] b = (in.contains("tool daam: 40")
            ? "{\"text\":\"Copy 40 ki hai\"}"
            : "{\"tool\":\"daam\",\"args\":{\"cheez\":\"copy\"}}")
            .getBytes();
        x.sendResponseHeaders(200, b.length);
        try (var o = x.getResponseBody()) { o.write(b); }
    });
    s.start();
    var url = URI.create("http://127.0.0.1:" + s.getAddress().getPort());
    try (var y = new Yaad(":memory:")) {
        IO.println(new Agent(new HttpModel(url),
            new Tools(new DukaanTools(y))).poochho("Copy?"));
    }
    s.stop(0);
}
```
Tests:
```java junit
import static org.junit.jupiter.api.Assertions.*;
import java.util.Map;
import org.junit.jupiter.api.*;

class AgentTest {
    Yaad yaad;
    Tools tools;

    @BeforeEach void taiyaari() throws Exception {
        yaad = new Yaad(":memory:");
        tools = new Tools(new DukaanTools(yaad));
    }
    @AfterEach void safai() throws Exception { yaad.close(); }

    @Test void anjaanToolSeNahiToota() {
        assertTrue(tools.chalao("udo", Map.of()).startsWith("ERROR"));
    }
    @Test void galatArgs() {
        assertTrue(tools.chalao("daam", Map.of()).contains("1 args"));
    }
    @Test void hadParRukta() {
        Model atka = m -> NakliModel.tool("daam", "cheez", "pen");
        assertTrue(new Agent(atka, tools).poochho("?").startsWith("Had"));
    }
}
```
