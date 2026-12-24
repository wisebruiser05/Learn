# Part 7: Andar ki machine aur bahar ki duniya

## 43. JVM ke andar: memory aur GC

### Kahani
**Mez** (stack): abhi ka kaam, haath ke paas, kaam khatam to saaf. **Godaam** (heap): badi cheezein. Godaam mein safai wala ghoomta hai: jis cheez ka **pata kisi ke paas nahi**, use phenk deta hai. Woh **Garbage Collector (GC)** hai.

### Matlab kya hai
- **Stack** = har thread ki apni mez: method calls, chhote variables, pate.
- **Heap** = sab objects. Sab threads ka saanjha.
- **GC** = bekaar objects khud hatata hai.
- **Young / Old** = naye objects jaldi marte hain, isliye unki safai alag aur tez. Jo bach gaye woh "old" mein.
- **JIT** = jo code baar-baar chalta hai use JVM chalte-chalte tez machine code bana deti hai.
- **Memory leak** Java mein bhi hota hai: list mein pata rakha, bhool gaye.

### Code
```java
int gehra = 0;
void ghuso() { gehra++; ghuso(); }

void main() {
    try { ghuso(); }
    catch (StackOverflowError e) {
        IO.println("Mez bhar gayi, 1000 se gehra: " + (gehra > 1000));
    }

    Object o = new Object();
    var nazar = new WeakReference<>(o);
    o = null;
    for (int i = 0; i < 50 && nazar.get() != null; i++) {
        System.gc();
        Thread.yield();
    }
    IO.println("Safai ho gayi: " + (nazar.get() == null));

    var rt = Runtime.getRuntime();
    IO.println("Heap ki had pata hai: " + (rt.maxMemory() > 0)
               + ", CPU: " + (rt.availableProcessors() > 0));
    IO.println("a" + "b" == "ab");
}
```

JVM ke buttons aur dekhne ke auzaar:

```sh norun
java -Xmx512m App.java            # heap zyada se zyada 512 MB
java -Xlog:gc App.java            # GC kab chala
java -XX:+HeapDumpOnOutOfMemoryError App.java
jps                               # kaunse Java program chal rahe
jcmd <pid> Thread.print           # har thread kya kar raha
jcmd <pid> GC.heap_info
```

### Line by line
- Khud ko bulata method kabhi nahi ruka, to mez bhar gayi: `StackOverflowError`.
- `WeakReference` kamzor dhaaga hai, GC ko nahi rokta. `o = null` ke baad kisi ke paas pakka pata nahi, to safai.
- `System.gc()` sirf **guzaarish** hai. Asli code mein mat likho.
- `"a" + "b" == "ab"` sach hai kyunki likhe hue text compile ke waqt jud kar ek hi "string pool" mein jaate hain. Phir bhi `equals` hi likho!

### Galti mat karna
`static` list ya cache jo sirf badhti hai, kabhi khaali nahi hoti = leak. Cache ki had rakho. Aur bina naape tuning mat karo.

### Yaad rakho
Mez = method. Godaam = object. Pata gaya to safai.

### Practice
Q43.1 Yeh kahan rehte hain, stack ya heap? `int x`, `new Kutta()`, `Kutta k` (variable), array.
Q43.2 `OutOfMemoryError` aur `StackOverflowError` ki wajah batao.
Q43.3 Is code mein leak kahan hai? `static List<User> sab` mein har request par `add`.
Q43.4 `a = b = null` ke baad kaunse objects jayenge: do objects ek doosre ka pata rakhte hain, bahar koi nahi?
Q43.5 App dheemi hai. Memory shak hai. Pehle 3 kadam?

## 44. Annotation aur Reflection

### Kahani
Dabbe par **sticker**: "Naazuk", "Upar rakho". Sticker khud kuch nahi karta, par **uthane wala padh kar** sambhalta hai. `@Override` sticker hai. **Reflection** = sticker padhne wali aankh.

### Matlab kya hai
- **Annotation** = code par sticker, `@Naam`.
- **Reflection** = chalte waqt class ke andar dekhna: kaunse methods, kaunse sticker.
- Spring, JUnit, Hibernate sab isi se chalte hain.

### Code
```java
@Retention(RetentionPolicy.RUNTIME)
@Target(ElementType.METHOD)
@interface Tool { String kaam(); }

static class Auzaar {
    @Tool(kaam = "Do number jodta hai")
    public int jodo(int a, int b) { return a + b; }

    @Tool(kaam = "Namaste bolta hai")
    public String namaste(String naam) { return "Namaste " + naam; }

    public void andarKa() {}
}

void main() throws Exception {
    var obj = new Auzaar();
    var methods = Arrays.stream(Auzaar.class.getDeclaredMethods())
        .filter(m -> m.isAnnotationPresent(Tool.class))
        .sorted(Comparator.comparing(Method::getName)).toList();
    for (Method m : methods) {
        IO.println(m.getName() + Arrays.stream(m.getParameterTypes())
            .map(Class::getSimpleName).toList()
            + " : " + m.getAnnotation(Tool.class).kaam());
    }
    IO.println(methods.get(0).invoke(obj, 2, 3));
    IO.println(methods.get(1).invoke(obj, "Riya"));
}
```

### Line by line
- `@interface Tool` = naya sticker banaya. `RUNTIME` = chalte waqt bhi dikhe.
- `getDeclaredMethods` ne saare methods diye, humne sticker wale chhaante.
- `m.invoke(obj, 2, 3)` = is object par yeh method chalao. Yeh AI agent ka **tool list** banane jaisa hi hai!

### Galti mat karna
Reflection dheemi hai aur compile ke waqt ki suraksha khatam kar deti hai. Naam galat hua to chalte waqt pata chalega. Library banate ho tab, roz ke code mein nahi. Method ke andar ki exception `InvocationTargetException` mein lipat kar aati hai, `getCause()` se nikaalo.

### Yaad rakho
Annotation = sticker. Reflection = padhne wala.

### Practice
Q44.1 `@Test` jaisa apna `@Jaanch` banao aur aise saare methods chala kar pass/fail batao.
Q44.2 `@Zaroori` field par: khaali ho to error de aisa `check(Object o)`.
Q44.3 Kisi bhi record ko `naam=value` ke Map mein badlo (`getRecordComponents`).
Q44.4 `@Retention(SOURCE)` ho to `isAnnotationPresent` kya dega?

## 45. Package, Maven aur project ka dhaancha

### Kahani
Ek kagaz par kahani theek hai. Par **poori kitaab** ke liye chapter, index, aur chhapai wala chahiye. **Maven** wahi chhapai wala hai: saaman (libraries) laata hai, jodta hai, test karta hai, pack karta hai.

### Matlab kya hai
- **Package** = folder jaisa naam: `com.riya.dukaan`.
- **Maven** = build auzaar. **`pom.xml`** = project ki parchi.
- **Dependency** = bahar ki library: `groupId`, `artifactId`, `version`.
- **JAR** = band dabba jisme saari classes.
- **Gradle** = doosra aisa hi auzaar, Android mein zyada.
- **Module** (`module-info.java`) = package se bada dabba: kya dikhana hai, kya chahiye.

### Code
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
  <dependencies>
    <dependency>
      <groupId>org.junit.jupiter</groupId>
      <artifactId>junit-jupiter</artifactId>
      <version>6.1.3</version>
      <scope>test</scope>
    </dependency>
  </dependencies>
  <build>
    <plugins>
      <plugin>
        <artifactId>maven-compiler-plugin</artifactId>
        <version>3.16.0</version>
      </plugin>
      <plugin>
        <artifactId>maven-surefire-plugin</artifactId>
        <version>3.7.0</version>
      </plugin>
    </plugins>
  </build>
</project>
```

```java file=src/main/java/com/riya/dukaan/Bill.java
package com.riya.dukaan;

public class Bill {
    public static int kul(int daam, int kitne) {
        return daam * kitne;
    }

    public static void main(String[] args) {
        System.out.println("Kul " + kul(10, 3));
    }
}
```

```java file=src/test/java/com/riya/dukaan/BillTest.java
package com.riya.dukaan;

import static org.junit.jupiter.api.Assertions.assertEquals;
import org.junit.jupiter.api.Test;

class BillTest {
    @Test
    void teenPen() {
        assertEquals(30, Bill.kul(10, 3));
    }
}
```

```sh
mvn package | grep -E "Skipped: 0$|BUILD"
ls target/*.jar
java -cp target/dukaan-1.0.jar com.riya.dukaan.Bill
```

### Line by line
- Folder ka dhaancha tay hai: `src/main/java` asli code, `src/test/java` tests. Package ka naam = folder.
- `<scope>test</scope>` = yeh library sirf test mein, dabbe mein nahi jayegi.
- `mvn package` ne sab kiya: compile, test, jar. Test fail hota to jar nahi banta.
- `target/` bana-banaya maal hai. Ise git mein mat daalo.

| Command | Kaam |
|---|---|
| `mvn compile` | sirf compile |
| `mvn test` | compile + test |
| `mvn package` | jar bhi |
| `mvn clean` | `target` saaf |
| `mvn dependency:tree` | kaun kisko laaya |

### Galti mat karna
Library ka version bina soche "sabse naya" mat karo, aur aankh band karke internet se jar mat uthao. Do libraries ko alag version chahiye to `dependency:tree` se dekho.

### Yaad rakho
pom = parchi. Dhaancha tay. package = test ke baad jar.

### Practice
Q45.1 Maven ke bina 2 files `javac` aur `java -cp` se chalao.
Q45.2 `pom.xml` mein Jackson library kaise jodoge?
Q45.3 `scope` ke `compile`, `test`, `provided`, `runtime` ka matlab likho.
Q45.4 `1.4.2` version ke teen number kya batate hain?
Q45.5 `module-info.java` likho jo `com.riya.dukaan` dikhaye aur `java.sql` maange.

## 46. Testing: JUnit aur Mockito

### Kahani
Pul banane ke baad pehle **khaali truck** chalaya jaata hai, phir bhara. Log baad mein. Test = khaali truck. Aur asli bank ko phone karne ki jagah **nakli bank** = mock.

### Matlab kya hai
- `@Test` = yeh ek jaanch hai. `assertEquals(chahiye, mila)`.
- `assertThrows` = error aana chahiye.
- `@BeforeEach` = har test se pehle taiyaari.
- `@ParameterizedTest` = ek test, kai values.
- **Mockito**: `mock(X.class)` nakli, `when(...).thenReturn(...)` sikhao, `verify(...)` bulaya gaya kya?

### Code
```java file=Dukaan.java
interface Bank { boolean kaato(String kaun, int rs); }

class Dukaan {
    private final Bank bank;
    Dukaan(Bank bank) { this.bank = bank; }

    int discount(int rs) { return rs >= 1000 ? rs * 90 / 100 : rs; }

    String becho(String kaun, int rs) {
        if (rs <= 0) throw new IllegalArgumentException("Rakam?");
        return bank.kaato(kaun, discount(rs)) ? "Le jao" : "Paise nahi";
    }
}
```

```java junit
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;
import org.junit.jupiter.api.*;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

class DukaanTest {
    Bank bank = mock(Bank.class);
    Dukaan dukaan = new Dukaan(bank);

    @ParameterizedTest
    @CsvSource({"999, 999", "1000, 900", "2000, 1800"})
    void discount(int rs, int chahiye) {
        assertEquals(chahiye, dukaan.discount(rs));
    }

    @Test
    void paiseHaiToMaalMilega() {
        when(bank.kaato("riya", 900)).thenReturn(true);
        assertEquals("Le jao", dukaan.becho("riya", 1000));
        verify(bank).kaato("riya", 900);
    }

    @Test
    void galatRakamParBankKoMatChhedo() {
        assertThrows(IllegalArgumentException.class,
                     () -> dukaan.becho("riya", 0));
        verifyNoInteractions(bank);
    }
}
```

### Line by line
- `999` aur `1000`: hamesha **kinare** wali values test karo.
- Mock ko nahi sikhaya to `false`, `0` ya `null` deta hai.
- `verify` ne pakka kiya ki discount ke baad wali rakam kati, asli nahi.
- Har test ke liye naya `DukaanTest` object banta hai, isliye tests ek doosre ko nahi bigaadte.

### Galti mat karna
Sab kuch mock mat karo, warna sirf mock hi test ho raha hai. Mock sirf bahar ki cheezon ka: bank, email, network. Aur test ka naam `test1` nahi, kahani jaisa.

### Yaad rakho
Taiyaari, kaam, jaanch. Kinare zaroor.

### Practice
Q46.1 `prime(int)` ke liye tests: 0, 1, 2, 9, 97.
Q46.2 `Khaata.nikalo` ke 3 tests likho.
Q46.3 Mock se "bank ne error diya" sikhao aur dekho dukaan kya kare.
Q46.4 Pehle test, phir code (TDD): `romanSe("XIV")` 14 de.
Q46.5 Yeh kyun bura test hai: `assertTrue(true)` aur 10 cheezein ek hi test mein?

## 47. JDBC: Java se database

### Kahani
Java Hindi bolti hai, database SQL. Beech mein **dubhaashiya**: JDBC. Har database ka apna dubhaashiya (**driver**) hai, par tumhari baat ek hi tareeke ki.

### Matlab kya hai
- `Connection` = phone line. `PreparedStatement` = sawaal, khaali jagah `?` ke saath. `ResultSet` = jawab ki lines.
- **Transaction** = sab ho ya kuch na ho: `setAutoCommit(false)`, `commit`, `rollback`.
- **Connection pool** (HikariCP) = khuli lines taiyaar rakho.

SQL ka poora gyaan Database book mein hai. Yahan sirf jodna.

### Code
```java
import java.sql.*;

void bhejo(Connection c, int se, int ko, int rs) throws SQLException {
    c.setAutoCommit(false);
    try (var p = c.prepareStatement(
            "update khaata set rs = rs + ? where id = ?")) {
        p.setInt(1, rs);
        p.setInt(2, ko);
        p.executeUpdate();
        p.setInt(1, -rs);
        p.setInt(2, se);
        p.executeUpdate();
        c.commit();
    } catch (SQLException e) {
        c.rollback();
        IO.println("Wapas liya");
    } finally {
        c.setAutoCommit(true);
    }
}

void dikhao(Connection c) throws SQLException {
    try (var s = c.createStatement();
         var r = s.executeQuery("select naam, rs from khaata")) {
        while (r.next())
            IO.print(r.getString("naam") + "=" + r.getInt("rs") + " ");
        IO.println("");
    }
}

void main() throws SQLException {
    try (var c = DriverManager.getConnection("jdbc:sqlite::memory:")) {
        try (var s = c.createStatement()) {
            s.execute("create table khaata (id integer primary key, "
                      + "naam text, rs int check (rs >= 0))");
        }
        try (var p = c.prepareStatement(
                "insert into khaata (naam, rs) values (?, ?)")) {
            for (String n : List.of("Riya", "Aman")) {
                p.setString(1, n);
                p.setInt(2, 100);
                p.addBatch();
            }
            p.executeBatch();
        }
        bhejo(c, 1, 2, 30);
        dikhao(c);
        bhejo(c, 1, 2, 500);
        dikhao(c);
    }
}
```

### Line by line
- `?` ke number **1 se** shuru, 0 se nahi.
- `r.next()` = agli line par jao, khatam ho to `false`.
- 500 bhejne par Aman ko mil chuke the, par Riya minus mein jaati. Database ne mana kiya, `rollback` ne **dono** wapas kiye.
- `addBatch` = kai lines ek chakkar mein.

### Galti mat karna
`"... where naam = '" + naam + "'"` kabhi nahi! Koi `' or '1'='1` likh dega to poora database khul jayega. Ise **SQL injection** kehte hain. Hamesha `?`.

### Yaad rakho
`?` se bharo, try se band karo, paise ka kaam transaction mein.

### Practice
Q47.1 `Student` table se record ki list banao: `List<Student> sab()`.
Q47.2 `Optional<Student> dhoondo(int id)` likho.
Q47.3 Injection khud karke dekho: jodne wala tareeka vs `?`.
Q47.4 `StudentRepo` interface aur uska JDBC wala bachcha banao. Fayda?
Q47.5 Connection pool kyun chahiye?

## 48. HTTP aur JSON

### Kahani
Java ka program **doosre program** se baat karta hai: "Bhai, mausam bata." Baat HTTP se, chitthi JSON mein.

### Matlab kya hai
- **`HttpClient`** = Java ka apna browser jaisa. `send` (ruk kar), `sendAsync` (saath).
- **Jackson** = JSON aur objects ke beech dubhaashiya. Java ke paas apna JSON abhi nahi hai.

### Code
```java
import com.sun.net.httpserver.HttpServer;
import java.net.http.*;
import tools.jackson.databind.json.JsonMapper;

record Mausam(String sheher, double temp, List<String> salah) {}

HttpServer server() throws IOException {
    var s = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
    s.createContext("/mausam", x -> {
        byte[] b = """
            {"sheher":"Delhi","temp":31.5,"salah":["paani","topi"]}
            """.getBytes();
        x.getResponseHeaders().add("Content-Type", "application/json");
        x.sendResponseHeaders(200, b.length);
        try (var o = x.getResponseBody()) { o.write(b); }
    });
    s.start();
    return s;
}

void main() throws Exception {
    var s = server();
    var mapper = JsonMapper.shared();
    try (var client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(2)).build()) {
        String url = "http://127.0.0.1:" + s.getAddress().getPort();
        var req = HttpRequest.newBuilder(URI.create(url + "/mausam"))
            .timeout(Duration.ofSeconds(2))
            .header("Accept", "application/json").GET().build();
        var r = client.send(req, HttpResponse.BodyHandlers.ofString());
        IO.println(r.statusCode());

        Mausam m = mapper.readValue(r.body(), Mausam.class);
        IO.println(m.sheher() + " " + m.temp() + " " + m.salah());
        IO.println(mapper.writeValueAsString(
            new Mausam("Pune", 28, List.of())));
        IO.println(mapper.readTree(r.body()).at("/salah/1").asString());

        var gum = HttpRequest.newBuilder(URI.create(url + "/gum"))
            .build();
        IO.println(client.send(gum, HttpResponse.BodyHandlers.ofString())
            .statusCode());
    } finally { s.stop(0); }
}
```

### Line by line
- Server bhi Java ka hi hai, sirf seekhne aur test ke liye. Asli server Spring Boot se.
- `readValue(..., Mausam.class)` ne JSON se seedha record banaya.
- `readTree(...).at("/salah/1")` = bina class ke andar jhaanko.
- `/gum` par `404` mila, exception nahi! Status **khud** check karna padta hai.

### Galti mat karna
Timeout na lagana. Doosra server atka to tumhara bhi hamesha ke liye atka. Aur `HttpClient` har request par naya mat banao, ek hi rakho.

Purane code mein Jackson ka naam `com.fasterxml.jackson` hai (version 2). Version 3 mein `tools.jackson` ho gaya.

### Yaad rakho
Timeout lagao, status dekho, record mein badlo.

### Practice
Q48.1 POST request bhejo jisme JSON body ho, server use wapas kare.
Q48.2 JSON `{"items":[{"naam":"pen","rs":10}]}` ko records mein badlo aur jod nikaalo.
Q48.3 3 URLs ek saath `sendAsync` se lao.
Q48.4 `lao(url)` method: 200 par body, 404 par khaali `Optional`, baaki par error.
Q48.5 JSON mein `user_name` hai, record mein `userName`. Kaise jodoge? (`@JsonProperty`)

## 49. Design patterns: aajmaaye hue nuskhe

### Kahani
Nani ke nuskhe: khaansi mein adrak-shahad. Har baar nayi dawa nahi dhoondni. Programmers ke bhi nuskhe hain: **design patterns**.

### Matlab kya hai

| Pattern | Dikkat | Hal |
|---|---|---|
| **Strategy** | tareeka badalna hai | kaam ko bahar se do (Q21.2) |
| **Factory** | kaunsa object banega, ek jagah tay ho | banane wala method |
| **Builder** | bahut saare options | kadam-kadam se (Ch 26) |
| **Singleton** | poori app mein ek hi | `enum` ya ek jagah bana kar sabko do |
| **Observer** | kuch ho to sabko batao | sunne walon ki list |
| **Decorator** | upar se nayi khoobi | lapeto |
| **Adapter** | plug alag, socket alag | beech ka dabba |
| **Template Method** | dhaancha pakka, beech khaali | abstract class (Ch 19) |

**SOLID** paanch salah: ek class ek kaam; naya jodo, purana mat chhedo; bachcha papa ki jagah chal sake; chhote interface; vaade par nirbhar raho, class par nahi.

### Code
```java
interface Chai { int daam(); String naam(); }
record Saadi() implements Chai {
    public int daam() { return 10; }
    public String naam() { return "chai"; }
}
record Adrak(Chai andar) implements Chai {             // Decorator
    public int daam() { return andar.daam() + 5; }
    public String naam() { return "adrak " + andar.naam(); }
}
record Badi(Chai andar) implements Chai {
    public int daam() { return andar.daam() * 2; }
    public String naam() { return "badi " + andar.naam(); }
}

Chai banao(String kaunsi) {                            // Factory
    return switch (kaunsi) {
        case "saadi" -> new Saadi();
        case "khaas" -> new Badi(new Adrak(new Saadi()));
        default -> throw new IllegalArgumentException(kaunsi);
    };
}

class Ghanti {                                         // Observer
    private final List<Consumer<String>> sunneWale = new ArrayList<>();
    void suno(Consumer<String> s) { sunneWale.add(s); }
    void bajao(String kya) { sunneWale.forEach(s -> s.accept(kya)); }
}

void main() {
    var c = banao("khaas");
    IO.println(c.naam() + " " + c.daam());

    var g = new Ghanti();
    g.suno(x -> IO.println("Rasoi: " + x));
    g.suno(x -> IO.println("SMS: " + x));
    g.bajao("order aaya");
}
```

### Line by line
- `Badi(Adrak(Saadi))`: (10 + 5) x 2 = 30. Lapetne ka kram matter karta hai.
- Decorator ke bina har mel ke liye class chahiye hoti: `BadiAdrakChai`, `ChhotiAdrakChai`...
- `Ghanti` ko nahi pata sunne wale kaun hain. Kal WhatsApp jodo, Ghanti nahi badlegi.

### Galti mat karna
Pattern dikhane ke liye pattern mat lagao. 10 line ke kaam ke liye `AbstractChaiFactoryBuilder` mat banao. Pehle dikkat, phir nuskha.

### Yaad rakho
Nuskha tab, jab beemari ho.

### Practice
Q49.1 Upar `Elaichi` decorator jodo.
Q49.2 Singleton `Config` enum se banao. Zyada singleton buri aadat kyun?
Q49.3 Adapter: purana `OldPrinter.printText(String[])` ko naye `Printer.chhapo(String)` mein lagao.
Q49.4 Undo wala remote: **Command** pattern (`karo`, `ulta`).
Q49.5 Kaunsa pattern? (a) `Comparator` dena, (b) `BufferedReader(new FileReader())`, (c) button click ka listener.
Q49.6 Is class ko SOLID se sudharo: `Report` jo data laaye, HTML banaye aur email bheje.

## Revision Test 7

R7.1 Stack, heap, GC: teen line mein.
R7.2 Annotation khud kuch karta hai? To JUnit kaise chalta hai?
R7.3 `mvn package` ke andar kya-kya hota hai?
R7.4 PreparedStatement kyun zaroori?
R7.5 Mock kab banaoge, kab nahi?
R7.6 Ek logger decorator likho jo kisi bhi `Function<A,B>` ko lapet kar input-output print kare.

## Project 7: Java mein AI Agent

**Goal:** Bina kisi framework ke, plain Java mein agent loop: tools annotation se, yaaddasht database mein, aur tests.

**Kaise dikhega:**

```text
Tools: [daam(String), guna(int, int), yaad_rakho(String, String)]
  daam(pen) -> 10
  guna(10, 3) -> 30
Agent: 3 pen 30 rupaye ke hain.
  daam(ghoda) -> ERROR: ghoda nahi bikta
Agent: Ghoda hum nahi bechte.
  yaad_rakho(naam, Riya) -> ok
Agent: Yaad rakh liya!
Dobara khola, yaad hai: {naam=Riya}
```

**Niyam:**

- `Model` ek interface. Abhi `NakliModel`, kal asli API.
- Model ka jawab `sealed`: `Bolo(text)` ya `Chalao(tool, args)`.
- Tools `@Tool` sticker wale methods. Naye tool ke liye loop na badle.
- Tool ki error agent ko na todey, model ko text mein mile.
- Zyada se zyada 6 chakkar.

**Steps:**

1. `Jawab` sealed interface aur `NakliModel`.
2. `Tools` class: reflection se dhoondo aur chalao. Text args ko sahi type mein badlo.
3. `Agent` loop.
4. SQLite wali `Yaad`.
5. JUnit tests.

**Extra challenge:** `HttpModel` likho jo JSON bheje aur `Jawab` banaye. Apne nakli server par chalao.
