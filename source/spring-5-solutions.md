### Q17.1
```spring file=Daam.java
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.cache.annotation.*;
import org.springframework.stereotype.Service;

@Service
@EnableCaching
class Daam {
    private final Map<String, Integer> db = new ConcurrentHashMap<>();

    @Cacheable("daam") public Integer daam(String n) {
        IO.println("godaam gaya");
        return db.get(n);
    }
    @CachePut(value = "daam", key = "#n") public Integer badlo(String n,
                                                               int rs) {
        db.put(n, rs);
        return rs;                   // yahi cache mein likha jayega
    }
}
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final Daam d;
    Dekho(Daam d) { this.d = d; }
    public void run(String... a) {
        d.badlo("chai", 12);
        IO.println(d.daam("chai"));
    }
}
```
"godaam gaya" ek baar bhi nahi aaya.
### Q17.2
```spring norun
@Cacheable(value = "daam", condition = "#naam.length() > 5")
public int daam(String naam) { ... }
```
### Q17.3
Mausam: haan, 10 minute. Bank balance: nahi (ya bahut soch kar). Desh ki list: haan, lamba. OTP: cache nahi, par Redis mein **samay ke saath rakhna** theek hai.
### Q17.4
Server 1 ne badla aur apni parchi phaadi. Server 2 ki purani parchi waisi hi. User ko kabhi naya, kabhi purana daam. Hal: saanjha Redis, ya chhota samay.
### Q18.1
`0 0 9 * * MON` aur `0 */15 * * * *`. Spring mein pehla khaana **second** hai. `zone = "Asia/Kolkata"` bhi likho.
### Q18.2
`fixedRate`: shuru se shuru tak ka samay. `fixedDelay`: khatam hone se agle shuru tak. Kaam lamba ho sakta hai to `fixedDelay` surakshit.
### Q18.3
```spring file=Kaan.java
import org.springframework.context.event.EventListener;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;

record Aaya(int id) {}

@Component
class Kaan {
    @EventListener @Order(2) void chef(Aaya a) { IO.println("chef"); }
    @EventListener @Order(1) void cash(Aaya a) { IO.println("cashier"); }
}
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final ApplicationEventPublisher p;
    Dekho(ApplicationEventPublisher p) { this.p = p; }
    public void run(String... a) { p.publishEvent(new Aaya(1)); }
}
```
### Q18.4
`@TransactionalEventListener` (default: commit ke baad). Order rollback hua to listener chalega hi nahi. Commit ke turant baad server gira to email phir bhi kho sakta hai, uske liye outbox (Q20.3).
### Q19.1
```spring file=GodaamApi.java
import org.springframework.context.annotation.*;
import org.springframework.core.env.Environment;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.support.RestClientAdapter;
import org.springframework.web.service.annotation.*;
import org.springframework.web.service.invoker.*;

record Stock(String naam, int kitne) {}

@HttpExchange("/godaam")
interface GodaamApi {
    @GetExchange("/{naam}")
    Stock lao(@PathVariable String naam);
}

@Configuration
class Setup {
    @Bean @Lazy GodaamApi api(RestClient.Builder b, Environment env) {
        var http = b.baseUrl("http://localhost:"
            + env.getProperty("local.server.port")).build();
        return HttpServiceProxyFactory.builderFor(
            RestClientAdapter.create(http)).build()
            .createClient(GodaamApi.class);
    }
}
```
```spring
import org.springframework.context.annotation.Lazy;
import org.springframework.web.bind.annotation.*;

@RestController
class C {
    private final GodaamApi api;
    C(@Lazy GodaamApi api) { this.api = api; }
    @GetMapping("/godaam/{n}") Stock g(@PathVariable String n) {
        return new Stock(n, 42);
    }
    @GetMapping("/dukaan/{n}") int d(@PathVariable String n) {
        return api.lao(n).kitne();
    }
}
```
```try
GET /dukaan/pen
```
`@Lazy` sirf isliye ki yahan godaam isi app mein hai aur port shuru hone ke baad pata chalta hai. Asli app mein pata settings se aata hai, `@Lazy` nahi chahiye.
### Q19.2
```spring norun
Optional<Stock> lao(String naam) {
    try {
        return Optional.ofNullable(http.get().uri("/godaam/{n}", naam)
            .retrieve().body(Stock.class));
    } catch (HttpClientErrorException.NotFound e) {
        return Optional.empty();
    }
}
```
### Q19.3
```spring norun
@GetMapping("/dukaan/{naam}")
ResponseEntity<String> hai(@PathVariable String naam) {
    try {
        return ResponseEntity.ok(c.lao(naam).kitne() + " milenge");
    } catch (RestClientException e) {
        return ResponseEntity.status(503).header("Retry-After", "30")
            .body("Godaam band hai, thodi der mein aana");
    }
}
```
### Q19.4
**Closed** (band): sab theek, calls ja rahi hain. Bahut fail hue to **open** (khula): call hi mat karo, turant "baad mein". Kuch der baad **half-open**: 2-3 call bhej kar dekho. Theek hain to closed, warna phir open. Bijli ke fuse jaisa!
### Q20.1
```spring file=Kitchen.java
import java.util.*;
import java.util.concurrent.*;
import org.springframework.jms.annotation.JmsListener;
import org.springframework.stereotype.Component;

@Component
class Kitchen {
    private final Set<String> dekhe = ConcurrentHashMap.newKeySet();
    final CountDownLatch aaye = new CountDownLatch(3);

    @JmsListener(destination = "orders")
    void banao(String id) {
        IO.println(id + (dekhe.add(id) ? ": banaya" : ": pehle hi bana"));
        aaye.countDown();
    }
}
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.jms.core.JmsClient;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final JmsClient jms;
    private final Kitchen k;
    Dekho(JmsClient j, Kitchen k) { jms = j; this.k = k; }
    public void run(String... a) throws Exception {
        for (String id : new String[]{"o1", "o2", "o1"})
            jms.destination("orders").send(id);
        k.aaye.await();
    }
}
```
Asli mein yeh `Set` database ki unique column ho, warna restart par sab bhool jayega.
### Q20.2
Queue: photo chhoti karo, 5 worker, har photo ek ko. Topic: "order bana" sunkar email, stock aur report teeno ko copy.
### Q20.3
1. Ek hi transaction mein `orders` aur `outbox` dono table mein likho. 2. Alag kaam outbox ki nayi lines padh kar queue mein daale. 3. Daal kar "bhej diya" likhe. Beech mein gira to dobara bhejega, isliye consumer idempotent ho.
### Q20.4
Seedha: email server dheema to signup dheema. Event + async: tez, par server gira to email gaya. Queue: tez aur pakka. Chhoti app mein event theek, zaroori email ke liye queue/outbox.
### Q21.1
```properties file=res/application.properties
management.endpoints.web.exposure.include=metrics
```
```spring
import io.micrometer.core.instrument.*;
import org.springframework.web.bind.annotation.*;

@RestController
class Bill {
    private final Timer t;
    Bill(MeterRegistry m) { t = m.timer("bill.samay"); }
    @GetMapping("/bill") int bill() { return t.record(() -> 6 * 7); }
}
```
```try
GET /bill
GET /actuator/metrics/bill.samay
```
`COUNT` kitni baar, `TOTAL_TIME` kul second, `MAX` sabse dheema. Tumhare number alag honge.
### Q21.2
```spring
import org.springframework.boot.health.contributor.*;
import org.springframework.stereotype.Component;

@Component("stock")
class StockHealth implements HealthIndicator {
    public Health health() {
        int n = 0;
        return (n > 0 ? Health.up() : Health.down())
            .withDetail("bacha", n).build();
    }
}
```
```try
GET /actuator/health
```
`503`. Isliye load balancer us server ko grahak nahi bhejta. Par stock khatam hona **server ki bimari nahi**, asli app mein ise metric banao, health nahi.
### Q21.3
1. 5 minute mein 5% se zyada requests 5xx. 2. App ek bhi zinda nahi. 3. Paise wali queue ruk gayi. CPU 80% par mat jagao, user ko dard ho tabhi.
### Q21.4
Filter mein `MDC.put("id", id)`, `finally` mein `MDC.clear()`, aur log pattern mein `%X{id}`. Virtual ya async thread mein yeh khud nahi jaata, dhyan rakho.
### Q22.1
`target/` (naya banega), `.git` (bada), `.env` (raaz!), `*.md`, IDE ke folder. Dabba chhota, raaz andar nahi jaate.
### Q22.2
Exit code 137 matlab memory zyada hui (OOMKilled). `MaxRAMPercentage` dekho: heap ke alawa threads, metaspace bhi memory lete hain, 75% chhote dabbe mein zyada ho sakta hai. Leak ho to heap dump. Ya sach mein zyada memory do.
### Q22.3
Catalog (cheezein, daam), Order (order aur uski lines, **daam ki copy** ke saath), Payment (len-den). Har ek ka apna database. Koi doosre ki table seedhi nahi padhta, API ya event se.
### Q22.4
**Saga**: har kadam ka ulta kadam. Order bana (PENDING) → payment fail event → order CANCELLED → stock wapas. Ek bada rollback nahi hota, chhote-chhote "maafi" kadam hote hain.
### Q23.1
Bank: Spring Boot (log, libraries, madad). Lambda: Quarkus/Micronaut native, ya Spring + SnapStart. Seekhne wala: Spring Boot, naukri aur jawab sabse zyada.
### Q23.2
Native build pehle se dekhta hai kaunsa code chahiye aur baaki phenk deta hai. Reflection chalte waqt naam se dhoondti hai, build ko pata hi nahi chalta. Isliye pehle se batana padta hai (hints).
### Q23.3
```java norun
@Path("/namaste")
class NamasteResource {
    @GET
    @Path("/{naam}")
    public String hi(String naam,
                     @QueryParam("bhasha") @DefaultValue("hi") String b) {
        return (b.equals("en") ? "Hello " : "Namaste ") + naam;
    }
}
```
### R5.1
Key mein user bhoolna (doosre ka data dikhna) aur badalne par evict na karna (purana data).
### R5.2
Karo: timeout, 503, aur kaam idempotent ho. Nahi: 400/404, ya paisa kaatne wala POST bina idempotency key.
### R5.3
Broker "kam se kam ek baar" ka vaada karta hai. Kaam ho gaya par "ho gaya" bolne se pehle gire to wahi message phir aayega.
### R5.4
Liveness fail: restart karo. Readiness fail: restart nahi, bas grahak mat bhejo.
### R5.5
1. Metrics: kaunsa endpoint, kab se. 2. Trace: samay kahan gaya. 3. SQL: N+1? index? 4. Doosri service dheemi? 5. Tab cache ya code. Pehle naapo!
### R5.6
Jawab turant chahiye: HTTP. Usi app ke andar batana: event. Baad mein ho, khona nahi chahiye: queue.
### P5
```properties file=res/application.properties
jwt.raaz=${JWT_RAAZ:yeh-sirf-seekhne-ke-liye-hai-32-akshar}
spring.mvc.problemdetails.enabled=true
```
```spring file=Tool.java
import java.util.Map;

interface Tool {
    String naam();
    String kaam();
    Map<String, Class<?>> args();
    default boolean sirfAdmin() { return false; }
    String chalao(Map<String, Object> a) throws Exception;
}
```
```spring file=Tools.java
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.stereotype.Component;

@Component
class Yaad {
    final Map<String, String> sab = new ConcurrentHashMap<>();
}

@Component
class Guna implements Tool {
    public String naam() { return "guna"; }
    public String kaam() { return "Do number guna karo"; }
    public Map<String, Class<?>> args() {
        return new TreeMap<>(Map.of("a", Integer.class,
                                    "b", Integer.class));
    }
    public String chalao(Map<String, Object> a) {
        return "" + Math.multiplyExact((int) a.get("a"),
                                       (int) a.get("b"));
    }
}

@Component
class Mausam implements Tool {
    public String naam() { return "mausam"; }
    public String kaam() { return "Sheher ka mausam (nakli)"; }
    public Map<String, Class<?>> args() {
        return Map.of("sheher", String.class);
    }
    public String chalao(Map<String, Object> a) {
        return a.get("sheher") + ": 28 degree";
    }
}

@Component
class YaadRakho implements Tool {
    private final Yaad yaad;
    YaadRakho(Yaad y) { yaad = y; }
    public String naam() { return "yaad_rakho"; }
    public String kaam() { return "Ek baat yaad rakho"; }
    public Map<String, Class<?>> args() {
        return new TreeMap<>(Map.of("kya", String.class,
                                    "value", String.class));
    }
    public String chalao(Map<String, Object> a) {
        yaad.sab.put((String) a.get("kya"), (String) a.get("value"));
        return "ok";
    }
}

@Component
class Hatao implements Tool {
    private final Yaad yaad;
    Hatao(Yaad y) { yaad = y; }
    public String naam() { return "hatao"; }
    public String kaam() { return "Saari yaaddasht mitao"; }
    public Map<String, Class<?>> args() { return Map.of(); }
    @Override public boolean sirfAdmin() { return true; }
    public String chalao(Map<String, Object> a) {
        yaad.sab.clear();
        return "saaf";
    }
}
```
```spring file=Hisaab.java
import jakarta.persistence.*;
import org.springframework.data.jpa.repository.JpaRepository;

@Entity
class Hisaab {
    @Id @GeneratedValue Long id;
    String kaun;
    String tool;
    long ms;
    boolean theek;
    protected Hisaab() {}
    Hisaab(String kaun, String tool, long ms, boolean theek) {
        this.kaun = kaun;
        this.tool = tool;
        this.ms = ms;
        this.theek = theek;
    }
}

interface HisaabRepo extends JpaRepository<Hisaab, Long> {}
```
```spring file=ToolService.java
import java.time.*;
import java.util.*;
import java.util.function.Function;
import java.util.stream.Collectors;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

@Service
class ToolService {
    private final Map<String, Tool> tools;
    private final HisaabRepo hisaab;
    private final Map<String, Deque<Instant>> calls = new HashMap<>();

    ToolService(List<Tool> sab, HisaabRepo hisaab) {
        tools = new TreeMap<>(sab.stream().collect(
            Collectors.toMap(Tool::naam, Function.identity())));
        this.hisaab = hisaab;
    }

    Collection<Tool> sab(boolean admin) {
        return tools.values().stream()
            .filter(t -> admin || !t.sirfAdmin()).toList();
    }

    static ResponseStatusException error(HttpStatus s, String m) {
        return new ResponseStatusException(s, m);
    }

    synchronized void had(String kaun) {
        var q = calls.computeIfAbsent(kaun, k -> new ArrayDeque<>());
        var purana = Instant.now().minus(Duration.ofMinutes(1));
        while (!q.isEmpty() && q.peek().isBefore(purana)) q.poll();
        if (q.size() >= 10)
            throw error(HttpStatus.TOO_MANY_REQUESTS, "1 minute mein 10");
        q.add(Instant.now());
    }

    static void jaancho(Tool t, Map<String, Object> args) {
        t.args().forEach((k, type) -> {
            if (args.get(k) == null)
                throw error(HttpStatus.BAD_REQUEST, k + " chahiye");
            if (!type.isInstance(args.get(k)))
                throw error(HttpStatus.BAD_REQUEST, k + " ka type galat");
        });
    }

    String chalao(String kaun, boolean admin, String naam,
                  Map<String, Object> args) {
        had(kaun);
        Tool t = tools.get(naam);
        if (t == null)
            throw error(HttpStatus.NOT_FOUND, naam + " tool nahi");
        if (t.sirfAdmin() && !admin)
            throw error(HttpStatus.FORBIDDEN, "sirf admin");
        jaancho(t, args);
        long shuru = System.nanoTime();
        boolean theek = false;
        try {
            String r = t.chalao(args);
            theek = true;
            return r;
        } catch (Exception e) {
            throw error(HttpStatus.UNPROCESSABLE_CONTENT,
                        "tool toota: " + e.getMessage());
        } finally {
            hisaab.save(new Hisaab(kaun, naam,
                (System.nanoTime() - shuru) / 1_000_000, theek));
        }
    }
}
```
```spring file=ToolController.java
import java.util.*;
import java.util.stream.Collectors;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;

record HisaabDto(String kaun, String tool, boolean theek) {}

@RestController
class ToolController {
    private final ToolService s;
    private final HisaabRepo hisaab;
    ToolController(ToolService s, HisaabRepo h) {
        this.s = s;
        hisaab = h;
    }

    static boolean admin(Authentication a) {
        return a.getAuthorities().stream()
            .anyMatch(x -> "ROLE_ADMIN".equals(x.getAuthority()));
    }

    @GetMapping("/tools")
    List<String> list(Authentication a) {
        return s.sab(admin(a)).stream().map(Tool::naam).toList();
    }

    @GetMapping(value = "/tools", params = "shakl=llm")
    List<Map<String, Object>> llm(Authentication a) {          // extra
        return s.sab(admin(a)).stream().map(t -> {
            var props = new TreeMap<String, Object>();
            t.args().forEach((k, c) -> props.put(k, Map.of("type",
                c == Integer.class ? "integer" : "string")));
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("name", t.naam());
            m.put("description", t.kaam());
            m.put("input_schema", Map.of("type", "object",
                "properties", props, "required", t.args().keySet()));
            return m;
        }).toList();
    }

    @PostMapping("/tools/{naam}")
    Map<String, String> chalao(@PathVariable String naam,
            @RequestBody Map<String, Object> args, Authentication a) {
        return Map.of("result",
                      s.chalao(a.getName(), admin(a), naam, args));
    }

    @GetMapping("/hisaab")
    List<HisaabDto> hisaab(Authentication a) {
        return hisaab.findAll().stream()
            .filter(h -> admin(a) || h.kaun.equals(a.getName()))
            .map(h -> new HisaabDto(h.kaun, h.tool, h.theek)).toList();
    }
}
```
```spring file=Guard.java
import java.time.*;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.*;
import org.springframework.http.HttpStatus;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.*;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.*;
import org.springframework.security.oauth2.server.resource.authentication.*;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

@Configuration
class Guard {
    private final SecretKeySpec raaz;
    Guard(@Value("${jwt.raaz}") String s) {
        raaz = new SecretKeySpec(s.getBytes(), "HmacSHA256");
    }
    @Bean SecurityFilterChain niyam(HttpSecurity h) throws Exception {
        return h.csrf(c -> c.disable())
            .authorizeHttpRequests(a -> a
                .requestMatchers("/login").permitAll()
                .anyRequest().authenticated())
            .oauth2ResourceServer(o -> o.jwt(Customizer.withDefaults()))
            .build();
    }
    @Bean JwtAuthenticationConverter roles() {
        var g = new JwtGrantedAuthoritiesConverter();
        g.setAuthoritiesClaimName("role");
        g.setAuthorityPrefix("ROLE_");
        var c = new JwtAuthenticationConverter();
        c.setJwtGrantedAuthoritiesConverter(g);
        return c;
    }
    @Bean JwtEncoder encoder() {
        return NimbusJwtEncoder.withSecretKey(raaz).build();
    }
    @Bean JwtDecoder decoder() {
        return NimbusJwtDecoder.withSecretKey(raaz).build();
    }
    @Bean PasswordEncoder bcrypt() { return new BCryptPasswordEncoder(); }
}

record Form(String naam, String password) {}
record Banda(String hash, String role) {}

@RestController
class Login {
    private final Map<String, Banda> log;
    private final PasswordEncoder bcrypt;
    private final JwtEncoder jwt;
    Login(PasswordEncoder b, JwtEncoder j) {
        bcrypt = b;
        jwt = j;
        log = Map.of(                       // asli mein database se
            "agent", new Banda(b.encode("robot123"), "USER"),
            "boss", new Banda(b.encode("boss1234"), "ADMIN"));
    }
    @PostMapping("/login")
    Map<String, String> login(@RequestBody Form f) {
        var u = log.get(f.naam());
        if (u == null || !bcrypt.matches(f.password(), u.hash()))
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED);
        var ab = Instant.now();
        var data = JwtClaimsSet.builder().subject(f.naam()).issuedAt(ab)
            .expiresAt(ab.plus(Duration.ofMinutes(15)))
            .claim("role", u.role()).build();
        return Map.of("token", jwt.encode(JwtEncoderParameters.from(
            JwsHeader.with(MacAlgorithm.HS256).build(), data))
            .getTokenValue());
    }
}
```
```try
POST /login {"naam":"agent","password":"robot123"} | save: token=token
GET /tools | Authorization: Bearer {token}
POST /tools/guna {"a":6,"b":7} | Authorization: Bearer {token}
POST /tools/guna {"a":6} | Authorization: Bearer {token}
POST /tools/udo {} | Authorization: Bearer {token}
POST /tools/hatao {} | Authorization: Bearer {token}
POST /tools/guna {"a":2000000000,"b":7} | Authorization: Bearer {token}
GET /hisaab | Authorization: Bearer {token}
GET /tools
```
Tests:
```spring junit
import static org.assertj.core.api.Assertions.*;
import static org.mockito.Mockito.*;
import java.util.*;
import org.junit.jupiter.api.*;
import org.springframework.web.server.ResponseStatusException;

class ToolServiceTest {
    HisaabRepo repo = mock(HisaabRepo.class);
    ToolService s = new ToolService(
        List.of(new Guna(), new Hatao(new Yaad())), repo);

    int status(String tool, boolean admin, Map<String, Object> a) {
        return catchThrowableOfType(ResponseStatusException.class,
            () -> s.chalao("x", admin, tool, a)).getStatusCode().value();
    }
    @Test void guna() {
        assertThat(s.chalao("x", false, "guna", Map.of("a", 6, "b", 7)))
            .isEqualTo("42");
        verify(repo).save(any());
    }
    @Test void argsNahi() {
        assertThat(status("guna", false, Map.of("a", 6))).isEqualTo(400);
    }
    @Test void typeGalat() {
        assertThat(status("guna", false, Map.of("a", 6, "b", "x")))
            .isEqualTo(400);
    }
    @Test void permission() {
        assertThat(status("hatao", false, Map.of())).isEqualTo(403);
        assertThat(s.chalao("b", true, "hatao", Map.of()))
            .isEqualTo("saaf");
    }
    @Test void had() {
        for (int i = 0; i < 10; i++)
            s.chalao("tez", false, "guna", Map.of("a", 1, "b", 1));
        assertThatThrownBy(() -> s.chalao("tez", false, "guna",
            Map.of("a", 1, "b", 1))).hasMessageContaining("429");
    }
}
```
Had ki ginti memory mein hai. Do server hon to Redis mein rakho.
