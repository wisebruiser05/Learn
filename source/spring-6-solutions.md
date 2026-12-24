### Q24.1
(a) **Breaking**: purana client `rs` dhoondega, `null` milega. (b) Nahi, naya khaana jodna aam taur par theek hai. Par kuch sakht clients anjaan khaane par error dete hain, isliye pehle bata do. (c) **Breaking**: 25 akshar bhejne wala jo kal tak chalta tha, aaj `400` payega. (d) Nahi, na bhejo to purana vyavahar.
### Q24.2
```spring file=DishController.java
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.media.*;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

record NayiDish(
    @NotBlank @Schema(example = "idli") String naam,
    @Positive @Schema(example = "40") int rs) {}

@RestController
class DishController {
    @Operation(summary = "Nayi dish jodo")
    @ApiResponse(responseCode = "201", description = "Ban gayi")
    @ApiResponse(responseCode = "400", description = "Naam ya daam galat",
                 content = @Content)
    @PostMapping("/dishes")
    @ResponseStatus(HttpStatus.CREATED)
    NayiDish jodo(@Valid @RequestBody NayiDish d) { return d; }
}
```
```spring junit
import static org.assertj.core.api.Assertions.assertThat;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.*;
import org.springframework.test.web.servlet.assertj.MockMvcTester;

@SpringBootTest
@AutoConfigureMockMvc
class CardTest {
    @Autowired MockMvcTester mvc;

    @Test void cardMeinSabHai() {
        var card = assertThat(mvc.get().uri("/v3/api-docs")).bodyJson();
        card.extractingPath("$.paths['/dishes'].post.responses").asMap()
            .containsOnlyKeys("201", "400");
        card.extractingPath(
            "$.components.schemas.NayiDish.properties.naam.example")
            .isEqualTo("idli");
    }
}
```
Body ka example alag se nahi likha. Har khaane ka `example` milkar poora namoona ban jaata hai.
### Q24.3
```spring file=ApiInfo.java
import io.swagger.v3.oas.annotations.OpenAPIDefinition;
import io.swagger.v3.oas.annotations.enums.SecuritySchemeType;
import io.swagger.v3.oas.annotations.security.*;
import io.swagger.v3.oas.annotations.servers.Server;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.bind.annotation.*;

@Configuration
@SecurityScheme(name = "token", type = SecuritySchemeType.HTTP,
                scheme = "bearer", bearerFormat = "JWT")
@OpenAPIDefinition(security = @SecurityRequirement(name = "token"),
    servers = @Server(url = "https://api.dhaba.example"))
class ApiInfo {}

@RestController
class Hi {
    @GetMapping("/hi") String hi() { return "hi"; }
}
```
```try
GET /v3/api-docs
```
Yeh sirf card par likha hai. Asli taala Spring Security lagata hai (Chapter 15). Swagger UI mein ab "Authorize" button dikhega. Login wale raaste par `@SecurityRequirements` (khaali) laga kar taala hatao.
### Q24.4
```properties file=res/application.properties
spring.mvc.apiversion.use.path-segment=0
spring.mvc.apiversion.supported=1,2
spring.mvc.problemdetails.enabled=true
```
```spring file=BillController.java
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/{version}")
class BillController {
    @GetMapping(value = "/bill", version = "1")
    String purana() { return "105"; }
    @GetMapping(value = "/bill", version = "2")
    String naya() { return "100 + 5 GST"; }
}
```
```try
GET /v1/bill
GET /v2/bill
GET /v7/bill
```
`0` = raaste ka pehla hissa. `v` Spring khud hata deta hai.
### Q24.5
1. Logs ya metric se dekho kaun `1.0` maangta hai, aur kitna.
2. Tareekh tay karo aur sabko batao: docs, email, aur jawab mein `Deprecation` aur `Sunset` header.
3. Mobile app ka naya version pehle nikaalo. Log purani app mahino tak rakhte hain, isliye lamba samay do.
4. Band karne se pehle ek-do baar thodi der ke liye band karke dekho kaun chillaata hai.
5. Tareekh par `410 Gone` aur saaf sandesh do, chupchaap `404` nahi.
### Q25.1
**Alag origin**, kyunki host alag hai. (Par dono `dukaan.example` ke neeche hain, isliye browser unhe **same-site** maanta hai, aur `SameSite=Lax` cookie jaati hai.) Karna hai: CORS mein theek wahi origin, `setAllowCredentials(true)`, client mein `fetch(..., {credentials: "include"})`, CSRF taala chalu (`csrf(c -> c.spa())`), cookie `Secure` aur `HttpOnly`.
### Q25.2
```spring file=Guard.java
import org.springframework.context.annotation.*;
import org.springframework.security.config.annotation.web.builders.*;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.web.bind.annotation.*;

@Configuration
class Guard {
    @Bean SecurityFilterChain niyam(HttpSecurity http) throws Exception {
        return http.csrf(c -> c.spa())
            .authorizeHttpRequests(a -> a.anyRequest().permitAll())
            .build();
    }
}

@RestController
class Paisa {
    @PostMapping("/bhejo") String bhejo() { return "gaya"; }
}
```
```spring junit
import static org.assertj.core.api.Assertions.assertThat;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.*;
import org.springframework.security.test.web.servlet.request.*;
import org.springframework.test.web.servlet.assertj.MockMvcTester;

@SpringBootTest
@AutoConfigureMockMvc
class CsrfTest {
    @Autowired MockMvcTester mvc;

    @Test void binaToken() {
        assertThat(mvc.post().uri("/bhejo")).hasStatus(403);
    }
    @Test void tokenKeSaath() {
        assertThat(mvc.post().uri("/bhejo")
            .with(SecurityMockMvcRequestPostProcessors.csrf()))
            .hasStatusOk();
    }
}
```
Test ka `csrf()` sahi token khud laga deta hai. Browser mein React app `XSRF-TOKEN` cookie padh kar `X-XSRF-TOKEN` header mein wapas bhejti hai. Doosri website cookie **padh** nahi sakti, isliye header bana hi nahi sakti.
### Q25.3
Chaabi `login:<naam>`, had 5, umar 15 minute, Redis mein, sirf **galat** koshish par ginti. Khatra: koi jaan-boojh kar Riya ke naam se 5 galat password daale aur asli Riya bahar reh jaye. Isliye poora taala nahi, dheema karo: naam **aur** IP dono ki had, had ke baad captcha ya email. Jawab hamesha ek jaisa: "naam ya password galat". Yeh mat batao ki naam hai ya nahi.
### Q25.4
Table mein `unique (malik, idem_key)`. Kram yahi rakho, sab ek transaction mein:
```java norun
try {
    return tx.execute(s -> {
        long id = insertOrder(malik, key, naya);  // yahin UNIQUE rokta hai
        stockGhatao(naya);                        // na ho to sab wapas
        return lao(id);
    });
} catch (DuplicateKeyException e) {
    return pehleWala(malik, key, naya);           // body alag ho to 422
}
```
"Pehle `select`, na mile to `insert`" kaafi nahi: do request dono `select` mein khaali dekhengi. Faisla database ka niyam kare. Poora chalta code Project 6 mein, do thread wale test ke saath.
### Q25.5
**Clickjacking.** Chor ne apni website par "Muft phone! Yahan dabao" button lagaya. Uske **upar** tumhari bank ki website paaradarshi (dikhti nahi) iframe mein rakhi, theek "Paise bhejo" button us jagah. Tumne phone dabaya, asal mein bank ka button daba, aur tum login the. `DENY` kehta hai: meri website kisi ke dabbe mein nahi khulegi. Naya tareeka CSP ka `frame-ancestors 'none'` hai, dono rakh sakte ho.
### Q26.1
`404`. `403` se pata chal jaata hai ki file **hai**. Parcel ke record mein `malik` rakho aur dhoondte waqt hi lagao, baad mein nahi:
```java norun
var p = repo.findByIdAndMalik(id, principal.getName())
    .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND));
```
Query mein lagaya to jaanch bhoolna mushkil hai.
### Q26.2
```spring file=Kai.java
import java.util.List;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.server.ResponseStatusException;

@RestController
class Kai {
    @PostMapping("/kai")
    List<String> lo(@RequestParam List<MultipartFile> files) {
        if (files.size() > 3)
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,
                                              "3 se zyada nahi");
        return files.stream()
            .map(f -> f.getOriginalFilename() + " " + f.getSize())
            .toList();
    }
}
```
```spring junit
import static org.assertj.core.api.Assertions.assertThat;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.mock.web.MockMultipartFile;
import org.springframework.test.web.servlet.assertj.MockMvcTester;

@WebMvcTest(Kai.class)
class KaiTest {
    @Autowired MockMvcTester mvc;

    MockMvcTester.MockMultipartMvcRequestBuilder bhejo(int kitni) {
        var r = mvc.post().uri("/kai").multipart();
        for (int i = 1; i <= kitni; i++)
            r = r.file(new MockMultipartFile("files", i + ".txt",
                                             "text/plain", new byte[i]));
        return r;
    }
    @Test void doChalengi() {
        assertThat(bhejo(2)).hasStatusOk().bodyJson()
            .isStrictlyEqualTo("[\"1.txt 1\", \"2.txt 2\"]");
    }
    @Test void chaarNahi() { assertThat(bhejo(4)).hasStatus(400); }
}
```
Khaane ka naam (`files`) sab files ka same hota hai.
### Q26.3
```java
import java.security.*;

final Map<String, String> hashSeId = new HashMap<>();
int n = 0;

String rakho(InputStream aaya, Path ghar) throws Exception {
    var md = MessageDigest.getInstance("SHA-256");
    var temp = Files.createTempFile(ghar, "aadhi", null);
    try (var in = new DigestInputStream(aaya, md);
         var out = Files.newOutputStream(temp)) {
        in.transferTo(out);              // likhte-likhte hash bhi bana
    }
    var hash = HexFormat.of().formatHex(md.digest());
    var purani = hashSeId.get(hash);
    if (purani != null) { Files.delete(temp); return purani; }
    var id = "f" + ++n;
    Files.move(temp, ghar.resolve(id));
    hashSeId.put(hash, id);
    return id;
}

void main() throws Exception {
    var ghar = Files.createDirectories(Path.of("ghar"));
    for (String s : List.of("aam", "kela", "aam"))
        IO.print(rakho(new ByteArrayInputStream(s.getBytes()), ghar) + " ");
    IO.println("");
}
```
Dhyan: do alag user ki same file ko ek id doge to malik ki jaanch har user ke record par karo, file par nahi.
### Q26.4
1. Browser server se poochhe: "mujhe 2 MB ki PDF daalni hai".
2. Server login, had aur type dekhe, database mein `BAAKI` record banaye, aur 5 minute wala presigned **PUT** link de.
3. Browser seedha S3 par `PUT` kare. Bada data tumhare server se guzra hi nahi.
4. Browser "ho gaya" bole, ya S3 ka event aaye. Server asli size aur pehle byte dekhe, tab `PAKKA` kare.
5. Raat ko `BAAKI` wale purane record aur files saaf.
### Q26.5
```java
record Galti(int line, String kya) {}
record Natija(int theek, List<Galti> galat) {}

Natija padho(BufferedReader r) throws IOException {
    int theek = 0;
    var galat = new ArrayList<Galti>();
    r.readLine();                              // naam wali line
    int n = 1;
    for (String l; (l = r.readLine()) != null; ) {
        n++;
        var t = l.split(",", -1);
        if (t.length != 2) galat.add(new Galti(n, "2 khaane chahiye"));
        else if (!t[1].matches("[1-9]\\d{0,6}"))
            galat.add(new Galti(n, "rs galat: " + t[1]));
        else theek++;
        if (galat.size() >= 100) break;        // jawab bhi had mein
    }
    return new Natija(theek, galat);
}

void main() throws IOException {
    var csv = "naam,rs\npen,10\nkela,das\nghoda\ncopy,40\n";
    var n = padho(new BufferedReader(new StringReader(csv)));
    IO.println("theek " + n.theek());
    n.galat().forEach(g -> IO.println("line " + g.line() + ": " + g.kya()));
}
```
Controller `200` ke saath yahi `Natija` lautaye. User ek hi baar mein saari galti theek kar le, ek-ek karke nahi.
### Q27.1
- **state**: chor apna login code tumhare browser mein daal kar tumhe **apne** khaate mein login kara deta (login CSRF). `state` match nahi hoga.
- **PKCE**: beech mein code chura liya, to bhi `code_verifier` ke bina token nahi milega.
- **nonce**: purani ya kisi aur login ki ID token dobara chalana (replay). `nonce` is login ka nahi hoga.
### Q27.2
```sql file=res/db/migration/V1__users.sql
create table users (
  id bigint generated always as identity primary key,
  provider varchar(20) not null,
  sub varchar(255) not null,
  email varchar(255),
  unique (provider, sub)
);
```
```spring file=UserRepo.java
import org.springframework.dao.DuplicateKeyException;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

@Repository
class UserRepo {
    private final JdbcClient db;
    UserRepo(JdbcClient db) { this.db = db; }

    long pehchano(String provider, String sub, String email) {
        int n = db.sql("update users set email = ? "
                + "where provider = ? and sub = ?")
            .params(email, provider, sub).update();
        if (n == 0) {
            try {
                db.sql("insert into users (provider, sub, email) "
                    + "values (?, ?, ?)")
                    .params(provider, sub, email).update();
            } catch (DuplicateKeyException e) {
                // doosri tab ne abhi bana diya, theek hai
            }
        }
        return db.sql("select id from users "
                + "where provider = ? and sub = ?")
            .params(provider, sub).query(Long.class).single();
    }
}
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final UserRepo r;
    Dekho(UserRepo r) { this.r = r; }
    public void run(String... args) {
        IO.println(r.pehchano("google", "s-12", "riya@old.example"));
        IO.println(r.pehchano("google", "s-12", "riya@new.example"));
        IO.println(r.pehchano("github", "s-12", "koi@aur.example"));
    }
}
```
Pehchaan `provider` + `sub`. Email badla, id wahi rahi. GitHub ka `s-12` alag insaan hai. Yeh `OidcUserService` ko lapet kar, ya login safal hone wale handler mein bulao.
### Q27.3
```properties file=res/application.properties
spring.security.oauth2.client.registration.google.client-id=nakli
spring.security.oauth2.client.registration.google.client-secret=nakli
```
```spring file=Guard.java
import org.springframework.context.annotation.*;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.*;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.web.bind.annotation.*;

@Configuration
class Guard {
    @Bean SecurityFilterChain niyam(HttpSecurity http) throws Exception {
        return http.authorizeHttpRequests(a -> a
                .requestMatchers("/admin").hasRole("ADMIN")
                .anyRequest().authenticated())
            .oauth2Login(Customizer.withDefaults()).build();
    }
}

@RestController
class Admin {
    @GetMapping("/admin") String admin() { return "boss"; }
}
```
```spring junit
import static org.assertj.core.api.Assertions.assertThat;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.*;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.test.web.servlet.request.*;
import org.springframework.test.web.servlet.assertj.MockMvcTester;

@SpringBootTest
@AutoConfigureMockMvc
class AdminTest {
    @Autowired MockMvcTester mvc;

    @Test void adminAndar() {
        var dadi = SecurityMockMvcRequestPostProcessors.oidcLogin()
            .authorities(new SimpleGrantedAuthority("ROLE_ADMIN"));
        assertThat(mvc.get().uri("/admin").with(dadi)).hasStatusOk();
    }
    @Test void baakiBahar() {
        var riya = SecurityMockMvcRequestPostProcessors.oidcLogin();
        assertThat(mvc.get().uri("/admin").with(riya)).hasStatus(403);
    }
    @Test void binaLoginGooglePar() {
        assertThat(mvc.get().uri("/admin")).hasStatus(302);
    }
}
```
Google ka pata, token ka raasta, sab Spring ko pehle se pata hai. `oidcLogin().authorities(...)` tumhare role wale mapper ko **chhod deta hai**, seedha authority rakhta hai. Mapper ka test poore chakkar wale test mein.
### Q27.4
App se logout: hamari session cookie gayi, par Google mein abhi bhi login ho. Dobara "Google se login" dabaya to bina password andar. Shared computer par yeh khatra hai. Provider se bhi logout karwao: OIDC ka `end_session_endpoint`, Spring mein `OidcClientInitiatedLogoutSuccessHandler`. Har provider yeh nahi deta. Tab user ko saaf likho: "Google se bhi logout karo".
### Q27.5
**Refresh rotation**: har baar refresh token use ho to naya mile aur purana band. Chor ne use kiya, phir asli user ka purana token aaya (ya ulta): ek hi token **do baar** dikha. Matlab chori. Us poore parivaar ke saare token band karo, dono ko dobara login. Isliye refresh token server par (hash) yaad rakhna padta hai.
### Q28.1
| Cheez | TTL | Kyun |
|---|---|---|
| menu | 10 min, badle to turant hatao | thoda purana chalega |
| OTP | 5 min | suraksha, use hote hi hatao |
| login session | 30 min bina kaam ke | dobara login ka dard vs khatra |
| cricket score | 2 se 5 second | taaza chahiye, par lakhon log |
| desh ki list | 1 din | lagbhag kabhi nahi badalti |
### Q28.2
Haan, warna koi `/dish/xyz1`, `/dish/xyz2`... maangta rahe aur har baar database par jaye. Isliye "nahi mila" ko bhi **chhoti** TTL (30 se 60 second) se rakho. Khatra: chor lakhon jhoothe naam bhej kar Redis bhar de. Hal: pehle id ki shakal jaancho, rate limit, aur nayi dish bane to uski "nahi hai" wali parchi hatao. Spring `null` ko default mein cache karta hai (`spring.cache.redis.cache-null-values=true`).
### Q28.3
```redis start
```
```properties file=res/application.properties
spring.data.redis.url=${REDIS_URL}
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;

@Component
class Khel implements CommandLineRunner {
    private final StringRedisTemplate redis;
    Khel(StringRedisTemplate r) { redis = r; }

    public void run(String... args) {
        var z = redis.opsForZSet();
        z.add("khel", "Riya", 50);
        z.add("khel", "Aman", 70);
        z.add("khel", "Zoya", 40);
        z.add("khel", "Kabir", 60);
        z.incrementScore("khel", "Riya", 25);
        for (var t : z.reverseRangeWithScores("khel", 0, 2))
            IO.println(t.getValue() + " " + t.getScore().intValue());
        IO.println("Zoya ka number: "
            + (z.reverseRank("khel", "Zoya") + 1));
    }
}
```
### Q28.4
Yahan Redis ka pata jaan-boojh kar galat hai (port 1), jaise gir gaya ho:
```properties file=res/application.properties
spring.data.redis.url=redis://127.0.0.1:1
spring.data.redis.timeout=300ms
spring.data.redis.connect-timeout=300ms
```
```spring file=CacheConfig.java
import org.springframework.cache.annotation.*;
import org.springframework.cache.interceptor.*;
import org.springframework.context.annotation.Configuration;

@Configuration
@EnableCaching
class CacheConfig implements CachingConfigurer {
    @Override public CacheErrorHandler errorHandler() {
        return new LoggingCacheErrorHandler();   // log karo, aage badho
    }
}
```
```spring file=DishService.java
import org.springframework.cache.annotation.Cacheable;
import org.springframework.stereotype.Service;

@Service
class DishService {
    @Cacheable("dish")
    public String lao(String naam) { return naam + " database se"; }
}
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final DishService s;
    Dekho(DishService s) { this.s = s; }
    public void run(String... args) {
        IO.println(s.lao("laddu"));
        IO.println(s.lao("laddu"));
    }
}
```
Dhyan do: `@CacheEvict` fail hua to purana daam TTL tak rahega. Isliye TTL hamesha. Aur Redis ke bina saara bojh database par, use bhi naapo.
### Q28.5
Sab ek saath database par jayengi (cache avalanche), database dheema ya band. Hal: TTL mein thoda random jodo: `600 + random(0..60)` second. Tab chaabiyan alag-alag samay par khatam hongi.
### Q29.1
(a) Counter, sirf badhta hai. (b) Gauge, upar-neeche. (c) Timer, ginti aur samay dono. (d) Gauge. (HikariCP yeh khud deta hai: `hikaricp.connections.active`.)
### Q29.2
```spring file=Line.java
import io.micrometer.core.instrument.*;
import java.util.concurrent.*;
import org.springframework.stereotype.Component;

@Component
class Line {
    private final BlockingQueue<String> q = new LinkedBlockingQueue<>();
    Line(MeterRegistry m) {
        Gauge.builder("line.lambai", q, BlockingQueue::size)
            .description("Kitne parcel ruke hain").register(m);
    }
    void daalo(String s) { q.add(s); }
    String nikaalo() { return q.poll(); }
}
```
```spring junit
import static org.assertj.core.api.Assertions.assertThat;
import io.micrometer.core.instrument.simple.SimpleMeterRegistry;
import org.junit.jupiter.api.Test;

class LineTest {
    @Test void lambaiDikhtiHai() {
        var m = new SimpleMeterRegistry();
        var line = new Line(m);
        line.daalo("a");
        line.daalo("b");
        assertThat(m.get("line.lambai").gauge().value()).isEqualTo(2);
        line.nikaalo();
        assertThat(m.get("line.lambai").gauge().value()).isEqualTo(1);
    }
}
```
Gauge number **rakhta** nahi, poochhne par us waqt dekhta hai. Isliye use badhana-ghatana nahi padta. Aur woh object ko kamzor dhaage se pakadta hai: `q` ko class mein sambhal kar rakho, warna GC use le jayega aur number `NaN`.
### Q29.3
Sabse achha: likhte waqt hi saaf karo, ek hi method se. Phir ek jaal, jo bhool ko pakde:
```spring file=Chhupao.java
import java.util.regex.Pattern;
import org.springframework.boot.json.JsonWriter;
import org.springframework.boot.logging.structured.*;

class Chhupao implements StructuredLoggingJsonMembersCustomizer<Object> {
    private static final Pattern PHONE =
        Pattern.compile("\\b([6-9]\\d)\\d{6}(\\d{2})\\b");

    static String saaf(String s) {
        return PHONE.matcher(s).replaceAll("$1******$2");
    }
    @Override public void customize(JsonWriter.Members<Object> m) {
        m.applyingValueProcessor((path, value) ->
            value instanceof String s ? saaf(s) : value);
    }
}
```
```properties file=res/application.properties
logging.level.com.riya=INFO
logging.structured.format.console=ecs
logging.structured.json.customizer=com.riya.dukaan.Chhupao
logging.structured.json.include=message,phone
```
```spring app
import org.slf4j.*;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private static final Logger log = LoggerFactory.getLogger("com.riya");
    public void run(String... args) {
        log.atInfo().addKeyValue("phone", "9812345610")
            .log("OTP bheja 9812345610 par, order 4711");
    }
}
```
Regex har shakal nahi pakdega (`98123 45610`). Jaal aakhri bachaav hai, pehla nahi.
### Q29.4
```properties file=res/application.properties
management.tracing.sampling.probability=1.0
```
```spring file=Kaam.java
import io.micrometer.tracing.Tracer;
import java.util.concurrent.CompletableFuture;
import org.springframework.context.annotation.*;
import org.springframework.core.task.TaskDecorator;
import org.springframework.core.task.support.*;
import org.springframework.scheduling.annotation.*;
import org.springframework.stereotype.Component;

@Configuration
@EnableAsync
class AsyncConfig {
    @Bean TaskDecorator dhaaga() {
        return new ContextPropagatingTaskDecorator();
    }
}

@Component
class Kaam {
    private final Tracer tracer;
    Kaam(Tracer t) { tracer = t; }

    String id() {
        var s = tracer.currentSpan();
        return s == null ? "koi nahi" : s.context().traceId();
    }
    @Async CompletableFuture<String> peeche() {
        return CompletableFuture.completedFuture(id());
    }
}
```
```spring app
import io.micrometer.observation.*;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final Kaam kaam;
    private final ObservationRegistry nazar;
    Dekho(Kaam k, ObservationRegistry o) { kaam = k; nazar = o; }

    public void run(String... args) {
        Observation.createNotStarted("order", nazar).observe(() -> {
            String yahan = kaam.id(), wahan = kaam.peeche().join();
            IO.println("trace id hai: " + !yahan.equals("koi nahi"));
            IO.println("peeche bhi wahi: " + yahan.equals(wahan));
        });
    }
}
```
Boot `TaskDecorator` bean ko apne aap `@Async` wale thread pool par laga deta hai. Bean hata kar chalao, "peeche bhi wahi: false" aayega.
### Q29.5
1. **Metrics**: p95 aur p99 kab badhte hain? Har ghante, bheed mein, ya ek hi server par? Database pool bhara to nahi?
2. **Trace**: 8 second wali ek request kholo. Kaunsa span lamba? Bank ki call, query, ya spans ke beech khaali jagah (taala, GC, pool ka intezaar)?
3. **Log**: usi `traceId` ki lines. Retry hua? Timeout?
4. Shak ko naapo, ek cheez badlo, dobara dekho. "Kabhi-kabhi" ka matlab average mat dekho.
### Q30.1
| Release | Database | Code |
|---|---|---|
| A | `paise` jodo, khaali chalega. `paise = rs * 100` hisson mein bharo | dono likho, `rs` padho |
| B | bache hue bharo, milao ki dono barabar hain | dono likho, `paise` padho |
| C | `paise` ko `not null` | sirf `paise` likho aur padho. Pehle `rs` ki `not null` hatao |
| D | `rs` hatao | kuch nahi |

Har release ke baad pichhla version chal sakta hai, isliye rollback hamesha bacha hai.
### Q30.2
```yaml file=.github/workflows/test.yml
name: test
on: [pull_request]
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    services:
      db:
        image: postgres:18
        env:
          POSTGRES_PASSWORD: sirf-ci
          POSTGRES_DB: dukaan
        ports: ["5432:5432"]
        options: >-
          --health-cmd "pg_isready -U postgres"
          --health-interval 5s
          --health-retries 10
    env:
      SPRING_DATASOURCE_URL: jdbc:postgresql://localhost:5432/dukaan
      SPRING_DATASOURCE_USERNAME: postgres
      SPRING_DATASOURCE_PASSWORD: sirf-ci
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-java@v6
        with:
          distribution: temurin
          java-version: 25
          cache: maven
      - run: ./mvnw -B -ntp verify
```
```vsh
actionlint .github/workflows/test.yml && echo "theek hai"
```
`options` ke bina test database taiyaar hone se pehle shuru ho jaate. Yeh password sirf is chhote CI database ka hai, isliye chhupaya nahi. Doosra raasta: Testcontainers, jo laptop par bhi same chalta hai.
### Q30.3
```yaml file=res/application.yaml
pul.sms: nakli
```
```yaml file=res/application-prod.yaml
pul.sms: asli
```
```spring file=Sms.java
import org.springframework.boot.autoconfigure.condition.*;
import org.springframework.stereotype.Component;

interface Sms {}

@Component
@ConditionalOnProperty(name = "pul.sms", havingValue = "nakli")
class NakliSms implements Sms {}

@Component
@ConditionalOnProperty(name = "pul.sms", havingValue = "asli")
class AsliSms implements Sms {}
```
```spring junit
import static org.assertj.core.api.Assertions.assertThat;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.ApplicationContext;
import org.springframework.test.context.ActiveProfiles;

@SpringBootTest
@ActiveProfiles("prod")
class ProdTest {
    @Autowired ApplicationContext ghar;

    @Test void sirfAsli() {
        assertThat(ghar.getBeansOfType(Sms.class).values())
            .singleElement().isInstanceOf(AsliSms.class);
    }
}
```
Setting ka naam galat likha to dono bean gayab, aur yeh test pakad lega.
### Q30.4
1. **Pehle rollback**, pichhla `sha`. Wajah baad mein. User abhi dukhi hai.
2. Team ko ek line: "14:05 deploy ke baad 6% fail, rollback chal raha".
3. Dekho fail rate wapas 0.1% hua? Nahi hua to wajah deploy nahi thi.
4. Migration expand wali thi to purana code chalega. Isliye hi expand-contract.
5. Ab aaraam se: kaunsa endpoint, kaunsi exception, ek `traceId` kholo.
6. Test likho jo yeh pakadta, phir dobara deploy, is baar thode grahak par.
### Q30.5
**App ke andar**: aasaan, code aur table saath chalte hain, chhoti team ke liye kaafi. **Alag kadam** (CI ka job): app ko table badalne ki ijaazat (DDL) deni hi nahi padti, lambi migration app ko shuru hone se nahi rokti, aur fail hui to naya server uthta hi nahi. Bada database ho to alag kadam.
### R6.1
springdoc controllers aur types padh kar. Test isliye ki koi naam badle to CI ruke, mobile app nahi. Breaking: khaana hatana ya naam badalna, naya **zaroori** khaana maangna.
### R6.2
CORS sirf browser maanta hai, server bas header deta hai. CSRF taala tab chalu rahe jab login **cookie** se ho, kyunki browser cookie khud bhej deta hai.
### R6.3
Size ki had; pehle byte se asli type; apna banaya naam aur `..` se bachaav; malik ki jaanch download par. Aur: `attachment` + `nosniff`, static folder se bahar, zaroorat ho to virus scan.
### R6.4
ID token: **kaun** hai, app ke liye. Access token: API ko **kya karne do**, API ke liye. Role hum tay karte hain (apna database ya apne server ke claim), Google nahi.
### R6.5
Taale ki umar khatam ho sakti hai jab kaam chal raha ho (lamba GC, dheemi bank). Tab do log andar. Paise ke liye database ka `UNIQUE` niyam aur transaction, aur bank ko idempotency key.
### R6.6
Metric: kab se, kitna, alarm. Trace: kaunsa hissa dheema. Log: us request mein theek kya hua. User id tag mein daala to har user ki alag line banti hai, lakhon, aur Prometheus ki memory bhar jaati hai.
### R6.7
Deploy ke waqt purana code zinda hai aur `naam` maangta hai, rename karte hi tootega, rollback bhi nahi hoga. Kadam: jodo aur bharo; naya code dono likhe; sab server naye hone ke baad pakka karo; ant mein purana hatao.
### R6.8
Same body: kaam dobara nahi, pehla jawab wapas (`201`, wahi id). Alag body: `422`, client ka bug hai, chupchaap purana jawab dena galat hoga.
### P6
Config aur table. Paisa paise mein, stock minus nahi, aur idempotency ka asli taala `unique`:
```redis start
```
```properties file=res/application.properties
spring.application.name=orders
spring.mvc.problemdetails.enabled=true
spring.jpa.open-in-view=false
spring.data.redis.url=${REDIS_URL}
spring.data.redis.timeout=300ms
spring.cache.redis.time-to-live=5m
spring.cache.redis.key-prefix=orders:v1:
jwt.raaz=${JWT_RAAZ:yeh-sirf-seekhne-ke-liye-hai-32-akshar}
orders.had=30
management.endpoints.web.exposure.include=health,prometheus
```
```sql file=res/db/migration/V1__shuru.sql
create table product (
  id bigint primary key,
  naam varchar(60) not null,
  paise bigint not null check (paise > 0),
  stock int not null check (stock >= 0)
);
create table orders (
  id bigint generated always as identity primary key,
  malik varchar(60) not null,
  idem_key varchar(80) not null,
  product_id bigint not null references product,
  kitne int not null check (kitne > 0),
  kul_paise bigint not null,
  halat varchar(20) not null,
  unique (malik, idem_key)
);
create table outbox (
  id bigint generated always as identity primary key,
  order_id bigint not null references orders,
  bheja boolean default false not null
);
insert into product values (1, 'copy', 2000, 10), (2, 'pen', 1000, 100);
```
Dil yahan hai. **Pehle order likho**, tab stock kaato. Doosri same request `insert` par hi ruk jaati hai:
```spring file=OrderService.java
import io.micrometer.core.instrument.MeterRegistry;
import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.*;
import java.util.*;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.jdbc.support.GeneratedKeyHolder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;
import org.springframework.web.server.ResponseStatusException;

record NayaOrder(@Schema(example = "1") long productId,
                 @Min(1) @Max(1000) @Schema(example = "2") int kitne) {}
record Order(long id, long productId, int kitne, long kulPaise,
             String halat) {}

@Service
class OrderService {
    private static final String KHAANE = "select id, product_id, kitne, "
        + "kul_paise, halat from orders where ";
    private final JdbcClient db;
    private final TransactionTemplate tx;
    private final MeterRegistry ginti;

    OrderService(JdbcClient db, TransactionTemplate tx, MeterRegistry m) {
        this.db = db;
        this.tx = tx;
        ginti = m;
    }

    Order banao(String malik, String key, NayaOrder n) {
        var pehla = keySe(malik, key);
        if (pehla.isPresent()) return milao(pehla.get(), n);
        try {
            var o = tx.execute(s -> naya(malik, key, n));
            ginti.counter("orders.bane", "halat", o.halat()).increment();
            return o;
        } catch (DuplicateKeyException e) {      // jude hue ne jeet liya
            return milao(keySe(malik, key).orElseThrow(), n);
        }
    }

    private Order naya(String malik, String key, NayaOrder n) {
        long daam = db.sql("select paise from product where id = ?")
            .param(n.productId()).query(Long.class).optional()
            .orElseThrow(() -> nahi(HttpStatus.NOT_FOUND, "product nahi"));
        var id = new GeneratedKeyHolder();
        db.sql("insert into orders (malik, idem_key, product_id, kitne, "
                + "kul_paise, halat) values (?, ?, ?, ?, ?, 'NAYA')")
            .params(malik, key, n.productId(), n.kitne(),
                    Math.multiplyExact(daam, (long) n.kitne()))
            .update(id, "id");
        int kata = db.sql("update product set stock = stock - ? "
                + "where id = ? and stock >= ?")
            .params(n.kitne(), n.productId(), n.kitne()).update();
        if (kata == 0) throw nahi(HttpStatus.CONFLICT, "itna stock nahi");
        long oid = id.getKey().longValue();
        db.sql("insert into outbox (order_id) values (?)")
            .param(oid).update();
        return ek("id = ?", oid).orElseThrow();
    }

    private static Order milao(Order o, NayaOrder n) {
        if (o.productId() != n.productId() || o.kitne() != n.kitne())
            throw nahi(HttpStatus.UNPROCESSABLE_CONTENT,
                       "key purani, order alag");
        return o;
    }

    Order dikhao(long id, String kaun, boolean admin) {
        return (admin ? ek("id = ?", id)
                      : ek("id = ? and malik = ?", id, kaun))
            .orElseThrow(() -> nahi(HttpStatus.NOT_FOUND, "order nahi"));
    }

    private Optional<Order> keySe(String malik, String key) {
        return ek("malik = ? and idem_key = ?", malik, key);
    }
    private Optional<Order> ek(String shart, Object... v) {
        return db.sql(KHAANE + shart).params(v)
            .query(Order.class).optional();
    }
    static ResponseStatusException nahi(HttpStatus s, String m) {
        return new ResponseStatusException(s, m);
    }
}
```
Products: list cache mein, par **stock nahi**, woh har pal badalta hai:
```spring file=ProductService.java
import java.time.Duration;
import java.util.List;
import org.springframework.boot.cache.autoconfigure.*;
import org.springframework.cache.annotation.*;
import org.springframework.cache.interceptor.*;
import org.springframework.context.annotation.*;
import org.springframework.data.redis.cache.*;
import org.springframework.data.redis.serializer.*;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Service;

record Product(long id, String naam, long paise) {}
record Products(List<Product> products) {}

@Configuration
@EnableCaching
class CacheConfig implements CachingConfigurer {
    @Override public CacheErrorHandler errorHandler() {
        return new LoggingCacheErrorHandler();     // Redis gire to bhi chalo
    }
    @Bean RedisCacheManagerBuilderCustomizer json() {
        return b -> b.withCacheConfiguration("products",
            b.cacheDefaults().serializeValuesWith(
                RedisSerializationContext.SerializationPair.fromSerializer(
                    new JacksonJsonRedisSerializer<>(Products.class))));
    }
}

@Service
class ProductService {
    private final JdbcClient db;
    ProductService(JdbcClient db) { this.db = db; }

    @Cacheable("products")
    public Products sab() {
        return new Products(db.sql(
            "select id, naam, paise from product order by id")
            .query(Product.class).list());
    }

    @CacheEvict(cacheNames = "products", allEntries = true)
    public void daam(long id, long paise) {
        if (db.sql("update product set paise = ? where id = ?")
                .params(paise, id).update() == 0)
            throw OrderService.nahi(HttpStatus.NOT_FOUND, "product nahi");
    }
}
```
```spring file=Api.java
import io.swagger.v3.oas.annotations.*;
import io.swagger.v3.oas.annotations.enums.SecuritySchemeType;
import io.swagger.v3.oas.annotations.security.*;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Positive;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;

record NayaDaam(@Positive long paise) {}

@RestController
@RequestMapping("/v1")
@SecurityScheme(name = "token", type = SecuritySchemeType.HTTP,
                scheme = "bearer", bearerFormat = "JWT")
class Api {
    private final OrderService orders;
    private final ProductService products;
    Api(OrderService o, ProductService p) { orders = o; products = p; }

    @GetMapping("/products")
    Products products() { return products.sab(); }

    @PutMapping("/products/{id}/price")
    @SecurityRequirement(name = "token")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void daam(@PathVariable long id, @Valid @RequestBody NayaDaam d) {
        products.daam(id, d.paise());
    }

    @Operation(summary = "Order banao. Same key, same jawab")
    @PostMapping("/orders")
    @SecurityRequirement(name = "token")
    @ResponseStatus(HttpStatus.CREATED)
    Order banao(@RequestHeader("Idempotency-Key") String key,
                @Valid @RequestBody NayaOrder n, Authentication a) {
        if (key.isBlank() || key.length() > 80)
            throw OrderService.nahi(HttpStatus.BAD_REQUEST, "key galat");
        return orders.banao(a.getName(), key, n);
    }

    @GetMapping("/orders/{id}")
    @SecurityRequirement(name = "token")
    Order ek(@PathVariable long id, Authentication a) {
        boolean admin = a.getAuthorities().stream()
            .anyMatch(x -> "ROLE_ADMIN".equals(x.getAuthority()));
        return orders.dikhao(id, a.getName(), admin);
    }
}
```
Suraksha. `/login` sirf seekhne ke liye hai (teen nakli naam, ek nakli password), asli mein token Chapter 27 wale login server se aayega:
```spring file=Guard.java
import java.time.*;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.*;
import org.springframework.http.*;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.*;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.*;
import org.springframework.security.oauth2.server.resource.authentication.*;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.web.bind.annotation.*;

@Configuration
class Guard {
    private final SecretKeySpec raaz;
    Guard(@Value("${jwt.raaz}") String s) {
        raaz = new SecretKeySpec(s.getBytes(), "HmacSHA256");
    }

    @Bean SecurityFilterChain niyam(HttpSecurity h) throws Exception {
        return h.csrf(c -> c.disable())
            .sessionManagement(s -> s.sessionCreationPolicy(
                SessionCreationPolicy.STATELESS))
            .authorizeHttpRequests(a -> a
                .requestMatchers("/login", "/v3/api-docs/**",
                                 "/actuator/health/**").permitAll()
                .requestMatchers(HttpMethod.GET, "/v1/products")
                    .permitAll()
                .requestMatchers(HttpMethod.PUT, "/v1/products/**")
                    .hasRole("ADMIN")
                .requestMatchers("/actuator/**").hasRole("ADMIN")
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
    @Bean JwtDecoder decoder() {
        return NimbusJwtDecoder.withSecretKey(raaz).build();
    }
    @Bean JwtEncoder encoder() {
        return NimbusJwtEncoder.withSecretKey(raaz).build();
    }
}

record Form(String naam, String password) {}

@RestController
class NakliLogin {
    private final JwtEncoder jwt;
    NakliLogin(JwtEncoder j) { jwt = j; }

    @PostMapping("/login")
    Map<String, String> login(@RequestBody Form f) {
        if (!Set.of("riya", "aman", "boss").contains(f.naam())
                || !"seekho".equals(f.password()))
            throw OrderService.nahi(HttpStatus.UNAUTHORIZED, "galat");
        var ab = Instant.now();
        var data = JwtClaimsSet.builder().subject(f.naam()).issuedAt(ab)
            .expiresAt(ab.plus(Duration.ofMinutes(15)))
            .claim("role", f.naam().equals("boss") ? "ADMIN" : "USER")
            .build();
        return Map.of("token", jwt.encode(JwtEncoderParameters.from(
            JwsHeader.with(MacAlgorithm.HS256).build(), data))
            .getTokenValue());
    }
}
```
Had. Redis gire to **andar aane do**, dukaan band karna zyada mehnga hai. (Login par ulta sochna: wahan rokna behtar ho sakta hai.)
```spring file=Had.java
import jakarta.servlet.*;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.util.List;
import org.slf4j.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.dao.DataAccessException;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.script.RedisScript;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
class Had extends OncePerRequestFilter {
    private static final Logger log = LoggerFactory.getLogger(Had.class);
    private static final RedisScript<Long> GINO = RedisScript.of("""
        local n = redis.call('incr', KEYS[1])
        if n == 1 then redis.call('expire', KEYS[1], 60) end
        return n""", Long.class);
    private final StringRedisTemplate redis;
    private final int had;

    Had(StringRedisTemplate redis, @Value("${orders.had}") int had) {
        this.redis = redis;
        this.had = had;
    }

    boolean aaneDo(String kaun) {
        try {
            return redis.execute(GINO, List.of("had:" + kaun)) <= had;
        } catch (DataAccessException e) {
            log.warn("Redis nahi mila, had band", e);
            return true;
        }
    }

    @Override protected boolean shouldNotFilter(HttpServletRequest r) {
        return !("POST".equals(r.getMethod())
                 && r.getRequestURI().equals("/v1/orders"));
    }

    @Override protected void doFilterInternal(HttpServletRequest req,
            HttpServletResponse res, FilterChain aage)
            throws IOException, ServletException {
        var kaun = req.getUserPrincipal();        // security pehle chal chuki
        if (kaun == null || aaneDo(kaun.getName())) {
            aage.doFilter(req, res);
            return;
        }
        res.setStatus(429);
        res.setHeader("Retry-After", "60");
        res.setContentType("application/problem+json");
        res.getWriter().write("""
            {"title":"Too Many Requests","status":429}""");
    }
}
```
Extra challenge: outbox. Order aur chitthi ek hi transaction mein bane the, ab yeh bhejta hai:
```spring file=Dakiya.java
import java.time.Duration;
import java.util.*;
import org.slf4j.*;
import org.springframework.dao.DataAccessException;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.scheduling.annotation.*;
import org.springframework.stereotype.Component;

@Component
@EnableScheduling
class Dakiya {
    private static final Logger log =
        LoggerFactory.getLogger(Dakiya.class);
    private final JdbcClient db;
    private final StringRedisTemplate redis;
    Dakiya(JdbcClient db, StringRedisTemplate r) { this.db = db; redis = r; }

    @Scheduled(initialDelay = 60_000, fixedDelay = 5_000)
    void chakkar() {
        try {                       // umar 4 second, khud khul jayega
            if (Boolean.TRUE.equals(redis.opsForValue().setIfAbsent(
                    "lock:dakiya", "1", Duration.ofSeconds(4))))
                bhejo();
        } catch (DataAccessException e) { log.warn("agli baar", e); }
    }

    int bhejo() {
        var ids = db.sql("select id from outbox where not bheja "
            + "order by id fetch first 100 rows only")
            .query(Long.class).list();
        for (long id : ids) {
            log.info("chitthi {} bheji", id);     // asli mein queue ya email
            db.sql("update outbox set bheja = true where id = ?")
                .param(id).update();
        }
        return ids.size();
    }
}
```
Bheja aur nishaan lagane se pehle gir gaye to chitthi **do baar** jayegi. Isliye padhne wala bhi idempotent ho, chitthi ki id se.
```try
POST /login {"naam":"riya","password":"seekho"} | save: riya=token
POST /login {"naam":"aman","password":"seekho"} | save: aman=token
POST /login {"naam":"boss","password":"seekho"} | save: boss=token
GET /v1/products
POST /v1/orders {"productId":1,"kitne":2} | Idempotency-Key: k-1 | Authorization: Bearer {riya}
POST /v1/orders {"productId":1,"kitne":2} | Idempotency-Key: k-1 | Authorization: Bearer {riya}
POST /v1/orders {"productId":1,"kitne":3} | Idempotency-Key: k-1 | Authorization: Bearer {riya}
GET /v1/orders/1 | Authorization: Bearer {aman}
PUT /v1/products/1/price {"paise":2500} | Authorization: Bearer {riya}
PUT /v1/products/1/price {"paise":2500} | Authorization: Bearer {boss}
GET /v1/products
GET /v1/orders/1 | Authorization: Bearer {boss}
GET /actuator/prometheus?includedNames=orders_bane | Authorization: Bearer {boss}
```
Aman ko `404`, boss ko order dikha. Daam badla to list turant nayi, par purane order ka `kulPaise` 4000 hi raha. Kam stock ka `409` neeche test mein hai.
```redis
GET "orders:v1:products::SimpleKey []"
```
Tests. Sabse zaroori: 8 thread, ek hi key, ek hi pal:
```spring junit
import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;
import java.util.*;
import java.util.concurrent.*;
import org.junit.jupiter.api.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.*;
import org.springframework.data.redis.RedisConnectionFailureException;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.script.RedisScript;
import org.springframework.http.MediaType;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.security.test.web.servlet.request.*;
import org.springframework.test.web.servlet.assertj.*;
import org.springframework.web.server.ResponseStatusException;

@SpringBootTest(properties = "orders.had=5")
@AutoConfigureMockMvc
class OrderTest {
    @Autowired OrderService s;
    @Autowired Dakiya dakiya;
    @Autowired JdbcClient db;
    @Autowired MockMvcTester mvc;

    @BeforeEach void saaf() {
        db.sql("delete from outbox").update();
        db.sql("delete from orders").update();
        db.sql("update product set stock = 10 where id = 1").update();
    }
    int stock() {
        return db.sql("select stock from product where id = 1")
            .query(Integer.class).single();
    }
    MvcTestResult bhejo(String kaun, String key) {
        return mvc.post().uri("/v1/orders").with(
                SecurityMockMvcRequestPostProcessors.jwt()
                    .jwt(j -> j.subject(kaun)))
            .header("Idempotency-Key", key)
            .contentType(MediaType.APPLICATION_JSON)
            .content("{\"productId\":1,\"kitne\":1}").exchange();
    }

    @Test void aathThreadEkOrder() throws Exception {
        var ids = ConcurrentHashMap.<Long>newKeySet();
        var seeti = new CountDownLatch(1);
        var kaam = new ArrayList<Future<?>>();
        try (var pool = Executors.newFixedThreadPool(8)) {
            for (int i = 0; i < 8; i++)
                kaam.add(pool.submit(() -> {
                    seeti.await();
                    ids.add(s.banao("riya", "k", new NayaOrder(1, 3))
                        .id());
                    return null;
                }));
            seeti.countDown();
            for (var f : kaam) f.get();
        }
        assertThat(ids).hasSize(1);
        assertThat(stock()).isEqualTo(7);
    }
    @Test void stockKamToOrderBhiNahi() {
        assertThatExceptionOfType(ResponseStatusException.class)
            .isThrownBy(() -> s.banao("riya", "k", new NayaOrder(1, 11)))
            .withMessageContaining("409");
        assertThat(db.sql("select count(*) from orders")
            .query(Integer.class).single()).isZero();
        assertThat(stock()).isEqualTo(10);
    }
    @Test void sameKeyAlagLogAlagOrder() {
        var n = new NayaOrder(1, 1);
        assertThat(s.banao("riya", "k", n).id())
            .isNotEqualTo(s.banao("aman", "k", n).id());
    }
    @Test void doosreKaOrderNahiDikhta() {
        long id = s.banao("riya", "k", new NayaOrder(1, 1)).id();
        assertThatThrownBy(() -> s.dikhao(id, "aman", false))
            .hasMessageContaining("404");
        assertThat(s.dikhao(id, "boss", true).kitne()).isEqualTo(1);
    }
    @Test void chhathiRequestRuki() {
        for (int i = 0; i < 5; i++)
            assertThat(bhejo("tez", "k" + i)).hasStatus(201);
        assertThat(bhejo("tez", "k9")).hasStatus(429)
            .hasHeader("Retry-After", "60");
        assertThat(bhejo("aaraam", "k")).hasStatus(201);
    }
    @Test void redisGiraToBhiAndar() {
        var redis = mock(StringRedisTemplate.class);
        when(redis.execute(any(RedisScript.class), anyList()))
            .thenThrow(new RedisConnectionFailureException("gira"));
        assertThat(new Had(redis, 1).aaneDo("riya")).isTrue();
    }
    @Test void chitthiEkBaar() {
        s.banao("riya", "k", new NayaOrder(1, 1));
        assertThat(dakiya.bhejo()).isEqualTo(1);
        assertThat(dakiya.bhejo()).isZero();
    }
}
```
CI file Chapter 30 wali hi, bas Redis ek `service`:
```yaml file=.github/workflows/ci.yml
name: ci
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    services:
      redis:
        image: redis:8
        ports: ["6379:6379"]
        options: --health-cmd "redis-cli ping" --health-interval 5s
    env:
      REDIS_URL: redis://localhost:6379
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-java@v6
        with:
          distribution: temurin
          java-version: 25
          cache: maven
      - run: ./mvnw -B -ntp verify
```
```vsh
actionlint .github/workflows/ci.yml && echo "theek hai"
```
**Runbook** (ek page, README mein):

- **Deploy**: `main` par merge, CI image banaye, staging par smoke test, phir production mein ek server, 10 minute nazar, baaki.
- **Rollback**: pichhle `sha` wali image. Migration expand wali hai, isliye purana code chalega.
- **Alarm 1**: 5xx 2% se zyada 10 minute. Pehle aakhri deploy dekho.
- **Alarm 2**: order ka p95 1 second se upar. Trace kholo, database pool dekho.
- **Alarm 3**: `outbox` mein 10 minute se purani chitthi. Dakiya ya uski manzil atki hai.

Production mein: `/login` hatao aur `issuer-uri` lagao, `application-prod` mein PostgreSQL, `JWT_RAAZ` ka default hatao taaki bhoolne par app shuru hi na ho.
