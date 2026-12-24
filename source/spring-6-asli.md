# Part 6: Asli Project

## 24. OpenAPI: apne aap docs

### Kahani
Ek dhabe mein menu card nahi hai. Har grahak waiter se poochhta hai: "Kya hai? Kitne ka? Teekha hai?" Waiter thak gaya. Phir ek card chhapa: naam, daam, teekha hai ya nahi, aur "yeh khatam ho sakta hai". Ab foreign ka tourist bhi khud order kar leta hai. Tumhari API ka menu card = **OpenAPI**. Aur daam badle to purana card ekdum phenkte nahi, kuch din dono chalte hain.

### Matlab kya hai
- **OpenAPI** = API ka menu card, ek JSON ya YAML file. Kaunsa raasta, kya bhejna, kya milega, kaunsi galti.
- **springdoc** = tumhare controllers padh kar yeh card khud banata hai.
- **Swagger UI** = card ka sundar page, jahan se "Try it out" daba kar request bhejo.
- **Schema** = data ki shakal: kaunsa khaana, type, zaroori ya nahi.
- **Generated client** = card padh kar auzaar doosri bhasha ka code khud likh deta hai.
- **API versioning** = purane app toote bina naya jawab dena.
- **Breaking change** = jisse purana client toote: khaana hataya, naam badla, naya zaroori khaana maanga. Naya khaana **jodna** aam taur par surakshit hai.

### Code
Do raaste hain: `springdoc-openapi-starter-webmvc-api` sirf JSON deta hai, `springdoc-openapi-starter-webmvc-ui` page bhi. Dono Boot ke saath nahi aate, version khud likho (Boot 4 ke liye springdoc 3).

```spring file=DishController.java
import io.swagger.v3.oas.annotations.*;
import io.swagger.v3.oas.annotations.media.*;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.constraints.*;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

@Schema(description = "Menu ki ek cheez")
record Dish(
    @Schema(description = "Kitchen ka number", example = "7") long id,
    @NotBlank @Size(max = 30) @Schema(example = "dosa") String naam,
    @Positive @Schema(description = "Rupaye", example = "80") int rs) {}

@RestController
@RequestMapping("/dishes")
@Tag(name = "Menu", description = "Dhabe ka menu")
class DishController {
    @Operation(summary = "Ek dish lao")
    @ApiResponse(responseCode = "200", description = "Mil gayi")
    @ApiResponse(responseCode = "404", description = "Aisi dish nahi",
                 content = @Content)
    @GetMapping(value = "/{id}",
                produces = MediaType.APPLICATION_JSON_VALUE)
    Dish ek(@Parameter(description = "Dish ka number")
            @PathVariable long id) {
        if (id != 7)
            throw new ResponseStatusException(HttpStatus.NOT_FOUND);
        return new Dish(7, "dosa", 80);
    }

    @Hidden
    @GetMapping("/andar-ka")
    String andarKa() { return "card par nahi dikhna"; }
}
```

```spring file=ApiInfo.java
import io.swagger.v3.oas.annotations.OpenAPIDefinition;
import io.swagger.v3.oas.annotations.info.Info;
import io.swagger.v3.oas.annotations.servers.Server;
import org.springframework.context.annotation.Configuration;

@Configuration
@OpenAPIDefinition(
    info = @Info(title = "Dhaba API", version = "1.4.0"),
    servers = @Server(url = "https://api.dhaba.example"))
class ApiInfo {}
```

```try
GET /v3/api-docs
```

Card ko **test** se pakka karo, warna koi chupke se naam badal dega aur mobile app tootegi:

```spring junit
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.*;
import org.springframework.test.web.servlet.assertj.MockMvcTester;
import static org.assertj.core.api.Assertions.assertThat;

@SpringBootTest
@AutoConfigureMockMvc
class ApiCardTest {
    @Autowired MockMvcTester mvc;

    @Test void vaadaWahiHai() {
        var card = assertThat(mvc.get().uri("/v3/api-docs"))
            .hasStatusOk().bodyJson();
        card.extractingPath("$.paths").asMap()
            .containsOnlyKeys("/dishes/{id}");
        card.extractingPath("$.components.schemas.Dish.properties")
            .asMap().containsOnlyKeys("id", "naam", "rs");
    }
}
```

**API versioning.** Spring 7 mein yeh andar hi hai. Client ek header mein batata hai use kaunsa jawab chahiye:

```spring file=BillController.java
import org.springframework.web.bind.annotation.*;

record BillV1(int rs) {}
record BillV2(int rs, int gst, String mudra) {}

@RestController
class BillController {
    @GetMapping(value = "/bill", version = "1.0")
    BillV1 purana() { return new BillV1(105); }

    @GetMapping(value = "/bill", version = "2.0+")
    BillV2 naya() { return new BillV2(100, 5, "INR"); }
}
```

```properties file=res/application.properties
spring.mvc.apiversion.use.header=X-API-Version
spring.mvc.apiversion.default=1.0
spring.mvc.apiversion.supported=1.0,2.0,2.1
spring.mvc.problemdetails.enabled=true
```

```try
GET /bill
GET /bill | X-API-Version: 2.0
GET /bill | X-API-Version: 2.1
GET /bill | X-API-Version: 9
GET /dishes/7 | X-API-Version: 2.0
```

**Client apne aap.** Card se doosri bhasha ka code banta hai. `openapi-typescript` aur `openapi-generator` mashhoor auzaar hain (yahan nahi chalaye):

```sh norun
npx openapi-typescript http://localhost:8080/v3/api-docs -o api.d.ts
openapi-generator-cli generate -g python \
  -i http://localhost:8080/v3/api-docs -o python-client
```

### Line by line
- `/andar-ka` card mein nahi aaya, `@Hidden` ne chhupaya. Par raasta **khula** hai! Chhupana suraksha nahi hai.
- `@Size(max = 30)` card mein `maxLength: 30` ban gaya, `@Positive` ban gaya `exclusiveMinimum: 0`. Validation ek baar likho, card muft.
- `required` mein sirf `naam` hai. `id` aur `rs` `int` hain to hamesha aate hain, par card ko yeh pata nahi. Pakka karna ho to `@Schema(requiredMode = Schema.RequiredMode.REQUIRED)`.
- Bill ka default `1.0` hai: purana app header bhejta hi nahi, use wahi purana jawab mila.
- `version = "2.0+"` = 2.0 aur uske baad ke sab, jab tak koi aur naya na likhe. Isliye `2.1` ne bhi naya jawab diya.
- `9` supported list mein nahi, to `400`. Chupchaap galat jawab dene se behtar.
- `/dishes` par version likha hi nahi, woh har version mein same hai.

| Version kahan | Misaal | Kab |
|---|---|---|
| Raaste mein | `/api/v1/bill` | sabse saaf dikhta hai, public API |
| Header | `X-API-Version: 2` | URL same rehta hai |
| Query | `?version=2` | browser mein jaanchna aasaan |

**Code pehle ya card pehle?** Ek team, ek app: code likho, card khud bane. Do team saath kaam karein: pehle card par sehmati, phir dono apna kaam.

### Galti mat karna
- Naya version har chhote badlaav par mat banao. Naya khaana jodna breaking nahi hai. Do version matlab do ka bug, do ka test.
- Entity (`@Entity`) seedha lautaya to card mein database ki shakal, password ka hash bhi, sab chhap jayega. DTO lo.
- `/v3/api-docs` aur Swagger UI default mein khule rehte hain. Andar ki API ho to production mein `springdoc.api-docs.enabled=false` ya login ke peeche.
- Purana version band karne ki tareekh **pehle** batao, aur logs mein ginte raho ki kaun ab bhi use kar raha hai.

### Yaad rakho
Card code se bane, test se pakka ho. Jodna theek, hatana aur badalna naye version mein.

### Practice
Q24.1 Batao breaking hai ya nahi: (a) `rs` ko `rupaye` kiya, (b) naya khaana `teekha` joda, (c) `naam` 30 ki jagah 20 akshar tak, (d) naya marzi wala query parameter.
Q24.2 `POST /dishes` jodo jiske card mein `201`, `400` aur ek example body dikhe.
Q24.3 Poore card mein "Bearer token chahiye" wala taala jodo. (`@SecurityScheme`)
Q24.4 Path wala version lagao: `/v1/bill` aur `/v2/bill`. (`use.path-segment`)
Q24.5 `1.0` ko band karna hai. Kadam likho, taaki koi mobile app na toote.

## 25. CORS, rate limit, security headers

### Kahani
Colony mein paani ka tanker aaya. Pehla niyam: list mein likhe ghar hi le sakte hain. Doosra: ek ghar ko 3 balti, phir thoda ruko. Teesra: Aman balti bhar kar gaya, raste mein bhool gaya ki bhari thi, wapas aaya. Tanker wale ne parchi dekhi: "tumhari 7 number balti de chuka hoon", dobara nahi di. Teen niyam: **CORS**, **rate limit**, **idempotency key**.

### Matlab kya hai
- **Origin** = `scheme + host + port`. `http://localhost:3000` aur `http://localhost:8080` do alag origin hain.
- **CORS** = tumhara server browser ko batata hai: "is origin ka JavaScript mera jawab padh sakta hai". Yeh **browser** maanta hai. curl aur doosre server par koi asar nahi.
- **Preflight** = asli request se pehle browser ka `OPTIONS` sawaal: "aisi POST bhej sakta hoon?"
- **CSRF** = doosri website tumhare browser ki **cookie** ke sahare tumhare naam se button daba de.
- **Rate limit** = ek client kitni baar. **Token bucket**: balti mein token, har request ek leti hai, dheere-dheere bharte hain.
- **Security headers** = browser ko hukum: iframe mein mat kholo, type mat andaaza lagao, sirf HTTPS.
- **Idempotency key** = client ka diya number. Wahi number dobara aaye to kaam dobara nahi, pehla jawab wapas.

| Login kaise | CSRF taala |
|---|---|
| `Authorization: Bearer` header, cookie nahi | band kar sakte ho |
| cookie (session, `oauth2Login`) | **chalu rakho** |
| React app, cookie wala login | `csrf(c -> c.spa())` |

### Code
```spring file=Guard.java
import java.time.Duration;
import java.util.List;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.*;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.*;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.web.cors.*;

@Configuration
class Guard {
    @Bean SecurityFilterChain niyam(HttpSecurity http) throws Exception {
        return http
            .cors(Customizer.withDefaults())
            .csrf(c -> c.disable())            // cookie se login nahi hai
            .sessionManagement(s -> s.sessionCreationPolicy(
                SessionCreationPolicy.STATELESS))
            .headers(h -> h.contentSecurityPolicy(p ->
                p.policyDirectives(
                    "default-src 'none'; frame-ancestors 'none'")))
            .authorizeHttpRequests(a -> a.anyRequest().permitAll())
            .build();
    }

    @Bean CorsConfigurationSource corsConfigurationSource(
            @Value("${dukaan.origins}") List<String> origins) {
        var c = new CorsConfiguration();
        c.setAllowedOrigins(origins);
        c.setAllowedMethods(List.of("GET", "POST"));
        c.setAllowedHeaders(List.of("Authorization", "Content-Type",
                                    "Idempotency-Key"));
        c.setExposedHeaders(List.of("Retry-After"));
        c.setMaxAge(Duration.ofHours(1));
        var s = new UrlBasedCorsConfigurationSource();
        s.registerCorsConfiguration("/**", c);
        return s;
    }
}
```

```properties file=res/application.properties
dukaan.origins=https://dukaan.example,http://localhost:3000
dukaan.otp.had=3
dukaan.otp.bharo=1s
spring.mvc.problemdetails.enabled=true
```

Token bucket khud banate hain, taaki andar dikhe:

```spring file=Balti.java
import java.time.Duration;

/** Ek client ki balti. now = nanosecond, bahar se, taaki test ho sake. */
class Balti {
    private final int had;
    private final long ekToken;          // ek token kitne ns mein
    private double token;
    private long pichhla;

    Balti(int had, Duration ekToken, long now) {
        this.had = had;
        this.ekToken = ekToken.toNanos();
        token = had;
        pichhla = now;
    }

    /** 0 = le lo. Warna itne second ruko. */
    synchronized long lo(long now) {
        token = Math.min(had, token + (double) (now - pichhla) / ekToken);
        pichhla = now;
        if (token >= 1) {
            token--;
            return 0;
        }
        return (long) Math.ceil((1 - token) * ekToken / 1e9);
    }
}
```

```spring file=RateLimit.java
import jakarta.servlet.*;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.time.Duration;
import java.util.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
class RateLimit extends OncePerRequestFilter {
    private final int had;
    private final Duration bharo;
    private final Map<String, Balti> baltiyan = Collections
        .synchronizedMap(new LinkedHashMap<>(16, .75f, true) {
            @Override protected boolean removeEldestEntry(
                    Map.Entry<String, Balti> e) {
                return size() > 10_000;          // memory ki had
            }
        });

    RateLimit(@Value("${dukaan.otp.had}") int had,
              @Value("${dukaan.otp.bharo}") Duration bharo) {
        this.had = had;
        this.bharo = bharo;
    }

    @Override protected boolean shouldNotFilter(HttpServletRequest r) {
        return !r.getRequestURI().equals("/otp");
    }

    @Override protected void doFilterInternal(HttpServletRequest req,
            HttpServletResponse res, FilterChain aage)
            throws IOException, ServletException {
        long now = System.nanoTime();
        long ruko = baltiyan.computeIfAbsent(req.getRemoteAddr(),
            k -> new Balti(had, bharo, now)).lo(now);
        if (ruko == 0) {
            aage.doFilter(req, res);
            return;
        }
        res.setStatus(429);
        res.setHeader("Retry-After", "" + ruko);
        res.setContentType("application/problem+json");
        res.getWriter().write("""
            {"title":"Too Many Requests","status":429}""");
    }
}
```

```spring file=OrderController.java
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

record NayaOrder(String cheez, int kitne) {}
record Order(int id, String cheez, int kitne) {}

@RestController
class OrderController {
    private record Yaad(NayaOrder kya, Order jawab) {}
    private final Map<String, Yaad> dekhe = new ConcurrentHashMap<>();
    private final AtomicInteger n = new AtomicInteger();

    @PostMapping("/orders")
    @ResponseStatus(HttpStatus.CREATED)
    Order banao(@RequestHeader("Idempotency-Key") String key,
                @RequestBody NayaOrder naya) {
        var y = dekhe.computeIfAbsent(key, k -> new Yaad(naya,
            new Order(n.incrementAndGet(), naya.cheez(), naya.kitne())));
        if (!y.kya().equals(naya))
            throw new ResponseStatusException(
                HttpStatus.UNPROCESSABLE_CONTENT, "key purani, order naya");
        return y.jawab();
    }

    @PostMapping("/otp") String otp() { return "bhej diya"; }
}
```

**CORS**, phir **headers**:

```try
OPTIONS /orders | Origin: http://localhost:3000 | Access-Control-Request-Method: POST | show: Access-Control-Allow-Origin | show: Access-Control-Allow-Methods
OPTIONS /orders | Origin: https://chor.example | Access-Control-Request-Method: POST | show: Access-Control-Allow-Origin
POST /otp | show: Content-Security-Policy | show: X-Content-Type-Options | show: X-Frame-Options | show: Cache-Control
```

**Rate limit** aur **idempotency**:

```try
POST /otp
POST /otp
POST /otp
POST /otp | show: Retry-After
wait 1.1
POST /otp
POST /orders {"cheez":"pen","kitne":2} | Idempotency-Key: k-81
POST /orders {"cheez":"pen","kitne":2} | Idempotency-Key: k-81
POST /orders {"cheez":"pen","kitne":9} | Idempotency-Key: k-81
POST /orders {"cheez":"pen","kitne":2}
```

`Balti` ko bina server aur bina `sleep` ke jaancho, waqt hum dete hain:

```spring junit
import static org.assertj.core.api.Assertions.assertThat;
import java.time.Duration;
import org.junit.jupiter.api.Test;

class BaltiTest {
    @Test void teenPhirRuko() {
        long sec = 1_000_000_000L;
        var b = new Balti(3, Duration.ofSeconds(10), 0);
        assertThat(new long[]{b.lo(0), b.lo(0), b.lo(0), b.lo(0)})
            .containsExactly(0, 0, 0, 10);
        assertThat(b.lo(4 * sec)).isEqualTo(6);
        assertThat(b.lo(10 * sec)).isZero();
    }
}
```

Library lena ho to **Bucket4j** yahi kaam karti hai, Redis ke saath bhi (yahan install nahi, sirf dikhaya):

```java norun
Bucket balti = Bucket.builder()
    .addLimit(l -> l.capacity(3).refillGreedy(3, Duration.ofMinutes(1)))
    .build();
if (!balti.tryConsume(1)) { /* 429 do */ }
```

### Line by line
- `localhost:3000` ko header mila, `chor.example` ko `403`. Origin config file se aaye, isliye har environment ki apni list.
- CORS wali bean ka **method naam** `corsConfigurationSource` hi hona chahiye. Spring Security ise naam se dhoondta hai. Naam `cors` rakha to koi error nahi, bas header gayab. (Yeh kitaab likhte waqt sach mein hua!)
- `nosniff`, `DENY`, `no-store` humne nahi likhe. Spring Security default mein deta hai. HTTPS par `Strict-Transport-Security` bhi aata hai.
- Teen OTP gaye, chautha `429`. `Retry-After: 1` ne client ko bataya kitna rukna hai. 1.1 second baad balti mein ek token aa gaya.
- `k-81` do baar aaya, order `id: 1` ek hi raha. Wahi key par alag saaman = client ka bug, `422`. Key hi nahi = `400`.
- `synchronized` isliye ki ek hi client ki do request saath aa sakti hain.

**Production mein kya badlega?**

| Yahan | Asli mein |
|---|---|
| Balti memory mein, har server ki alag | Redis mein ek hi balti (Chapter 28) |
| Key memory mein, restart par gayab | database table, `UNIQUE (user_id, key)`, order ke saath ek hi transaction |
| IP se pehchaan | login ho to user id. Ek office ke 200 log ek hi IP se aate hain |
| Sirf app mein | gateway, nginx ya CDN par bhi |

### Galti mat karna
- `setAllowedOrigins("*")` ke saath cookie nahi chalti, aur "bas chal jaye" ke liye har origin ko wapas lautana sabse khatarnaak hai: koi bhi website user ke naam se padh legi.
- CORS ko **suraksha** mat samjho. Woh sirf browser ko rokta hai. Permission check phir bhi likhna hai.
- Load balancer ke peeche `getRemoteAddr()` sabka same aata hai: balancer ka. `server.forward-headers-strategy` lagao, par `X-Forwarded-For` par tabhi bharosa jab apna proxy use set karta ho. Warna koi bhi nakli IP likh dega.
- Login aur OTP ki had alag aur sakht rakho. Poori API par ek hi had se ya chor bach jaata hai, ya asli user phansta hai.
- Payment jaisi bahari cheez `computeIfAbsent` ke andar mat bulao. Database mein pehle "chal raha hai" likho, phir kaam.

### Yaad rakho
CORS browser ke liye, had chor ke liye, key dobara dabane walon ke liye. Cookie hai to CSRF taala chalu.

### Practice
Q25.1 React app `https://app.dukaan.example` par hai, API `https://api.dukaan.example` par. Same origin hai? Kya-kya set karoge agar login cookie se hai?
Q25.2 CSRF chalu karke test likho: bina token POST par 403, token ke saath 200.
Q25.3 Login ke liye had user ke **naam** par lagao: 5 galat koshish 15 minute mein. Khatra kya hai?
Q25.4 Idempotency ko database table se karo: `UNIQUE` niyam, dono request ek saath aayein tab bhi ek order.
Q25.5 `X-Frame-Options: DENY` kis hamle se bachata hai? Kahani mein samjhao.

## 26. File upload aur download

### Kahani
Post office mein parcel dene jao. Babu pehle **taulta** hai: 20 kilo se zyada nahi. Phir **kholkar dekhta** hai, dabbe par "kitaab" likha hone se nahi maanta. Phir apna **number** chipkata hai, tumhara likha naam godaam mein nahi chalta. Lene aao to number aur pehchaan dikhao. File upload mein yahi chaar kaam hain.

### Matlab kya hai
- **Multipart** = ek request mein kai hisse: file, naam, form ke khaane.
- **`MultipartFile`** = aayi hui file. `getOriginalFilename()` **client ka likha** hai, bharosa mat karo.
- **Magic bytes** = file ke pehle kuch byte asli pehchaan batate hain. PDF `%PDF-` se shuru hoti hai.
- **Path traversal** = naam mein `../../etc/passwd` likh kar tumhare server ki doosri file chhoona.
- **Object storage** (S3) = file ka alag godaam, sab servers ka saanjha. **Presigned URL** = thodi der ka khaas link, jisse browser seedha S3 se baat kare.
- **Streaming** = file ko tukdon mein bhejna, poori memory mein nahi.

### Code
```properties file=res/application.properties
spring.servlet.multipart.max-file-size=2KB
spring.servlet.multipart.max-request-size=4KB
spring.mvc.problemdetails.enabled=true
dukaan.files=files
```

Godaam ek vaada hai. Aaj disk, kal S3:

```spring file=Godaam.java
import java.io.*;
import java.nio.file.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.*;
import org.springframework.stereotype.Component;

interface Godaam {
    void rakho(String id, InputStream data) throws IOException;
    Resource lao(String id);
}

@Component
class DiskGodaam implements Godaam {
    private final Path ghar;
    DiskGodaam(@Value("${dukaan.files}") Path ghar) throws IOException {
        this.ghar = Files.createDirectories(ghar.toAbsolutePath());
    }
    public void rakho(String id, InputStream data) throws IOException {
        Files.copy(data, pata(id));
    }
    public Resource lao(String id) {
        return new FileSystemResource(pata(id));
    }
    private Path pata(String id) {
        Path p = ghar.resolve(id).normalize();
        if (!p.startsWith(ghar)) throw new IllegalArgumentException();
        return p;
    }
}
```

```spring file=FileController.java
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.core.io.Resource;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.web.servlet.mvc.method.annotation.*;

record Parcel(String id, String naam, String type, long size) {}

@RestController
class FileController {
    private static final Map<String, MediaType> PEHCHAAN = Map.of(
        "%PDF-", MediaType.APPLICATION_PDF,
        "GIF89a", MediaType.IMAGE_GIF);

    private final Godaam godaam;
    private final Map<String, Parcel> register = new ConcurrentHashMap<>();
    FileController(Godaam godaam) { this.godaam = godaam; }

    @PostMapping("/files")
    @ResponseStatus(HttpStatus.CREATED)
    Parcel lo(@RequestParam MultipartFile file) throws IOException {
        if (file.isEmpty()) throw nahi(HttpStatus.BAD_REQUEST, "khaali");
        var type = pehchano(file);
        var p = new Parcel(UUID.randomUUID().toString(),
                           saaf(file.getOriginalFilename()),
                           type.toString(), file.getSize());
        try (var in = file.getInputStream()) { godaam.rakho(p.id(), in); }
        register.put(p.id(), p);            // asli mein database, malik bhi
        return p;
    }

    @GetMapping("/files/{id}")
    ResponseEntity<Resource> do_(@PathVariable String id) {
        var p = register.get(id);
        if (p == null) throw nahi(HttpStatus.NOT_FOUND, "nahi hai");
        return ResponseEntity.ok()
            .contentType(MediaType.parseMediaType(p.type()))
            .header(HttpHeaders.CONTENT_DISPOSITION, ContentDisposition
                .attachment().filename(p.naam(), StandardCharsets.UTF_8)
                .build().toString())
            .header("X-Content-Type-Options", "nosniff")
            .body(godaam.lao(id));
    }

    @GetMapping("/report.csv")
    ResponseEntity<StreamingResponseBody> report() {
        var csv = MediaType.parseMediaType("text/csv");
        return ResponseEntity.ok().contentType(csv).body(out -> {
            var w = new OutputStreamWriter(out, StandardCharsets.UTF_8);
            w.write("id,rs\n");
            for (int i = 1; i <= 3; i++) w.write(i + "," + i * 10 + "\n");
            w.flush();
        });
    }

    private static MediaType pehchano(MultipartFile f) throws IOException {
        String shuru;
        try (var in = f.getInputStream()) {
            shuru = new String(in.readNBytes(8), StandardCharsets.US_ASCII);
        }
        return PEHCHAAN.entrySet().stream()
            .filter(e -> shuru.startsWith(e.getKey()))
            .map(Map.Entry::getValue).findFirst()
            .orElseThrow(() -> nahi(HttpStatus.UNSUPPORTED_MEDIA_TYPE,
                                    "sirf PDF ya GIF"));
    }

    static String saaf(String naam) {
        var n = naam == null ? "" : naam.replaceAll(".*[/\\\\]", "")
            .replaceAll("[^A-Za-z0-9._ -]", "_");
        return n.isBlank() ? "file" : n.substring(0, Math.min(80, n.length()));
    }

    private static ResponseStatusException nahi(HttpStatus s, String m) {
        return new ResponseStatusException(s, m);
    }
}
```

```try
POST /files | file: file=bill.pdf:%PDF-1.7 Riya ka bill | save: id=id
GET /files/{id} | show: Content-Type | show: Content-Disposition
GET /files/{id} | Range: bytes=0-7 | show: Content-Range
POST /files | file: file=../../etc/bill.pdf:%PDF-1.7 chalaki | save: doosri=id
POST /files | file: file=photo.pdf:<script>chori()</script>
GET /files/kuch-bhi
GET /report.csv | show: Content-Type
```

**Bahut badi file** aur PNG ke byte try wale dabbe mein nahi likh sakte, unhe test mein dekho:

```spring junit
import static org.assertj.core.api.Assertions.assertThat;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.web.client.RestClient;

@SpringBootTest(
    webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class UploadTest {
    @LocalServerPort int port;

    int bhejo(byte[] data) {
        var form = new LinkedMultiValueMap<String, Object>();
        form.add("file", new ByteArrayResource(data) {
            @Override public String getFilename() { return "x.pdf"; }
        });
        return RestClient.create("http://localhost:" + port).post()
            .uri("/files").body(form)
            .exchange((req, res) -> res.getStatusCode().value());
    }

    @Test void badiFileDarwazeParRuki() {
        assertThat(bhejo(new byte[3000])).isEqualTo(413);
    }
    @Test void pngKiPehchaanListMeinNahi() {
        assertThat(bhejo(new byte[]{(byte) 0x89, 'P', 'N', 'G'}))
            .isEqualTo(415);
    }
    @Test void naamSaaf() {
        assertThat(FileController.saaf("..\\..\\a b;.pdf"))
            .isEqualTo("a b_.pdf");
    }
}
```

**S3 aaye to?** Wahi `Godaam` vaada, nayi class. Aksar file tumhare server se guzarti hi nahi, bas link bana kar do (sirf dikhaya, AWS SDK v2 chahiye):

```java norun
String link(S3Presigner s3, String id) {
    return s3.presignGetObject(b -> b
        .signatureDuration(Duration.ofMinutes(5))
        .getObjectRequest(g -> g.bucket("dukaan-files").key(id)))
        .url().toString();
}
```

| | Server ki disk | S3 jaisa godaam |
|---|---|---|
| Do server hon | ek ki file doosre ko nahi dikhti | saanjha |
| Container dobara bana | file gayi (volume na ho to) | surakshit |
| Kharcha | server ke saath | jitna rakha aur bheja |
| Kab | seekhna, ek chhota server | lagbhag har asli project |

### Line by line
- Id humne banayi (`UUID`), client ka naam sirf **dikhane** ke liye rakha. Disk par `../../etc/bill.pdf` kabhi pahuncha hi nahi, naam se bhi `bill.pdf` bacha.
- `photo.pdf` ke andar `<script>` tha. Naam pakka jhootha ho sakta hai, pehle byte dekh kar `415` diya.
- `attachment` = browser khole nahi, download kare. `nosniff` = type mat andaaza lagao. Dono milkar chhupi hui HTML ko chalne se rokte hain.
- `Range: bytes=0-7` par `206` aur 8 byte aaye. Hamne kuch nahi likha: `Resource` lautao to Spring video aage-peeche karna aur ruka download jodna khud sambhalta hai.
- `StreamingResponseBody` mein line banti gayi aur jaati gayi. 10 lakh rows bhi memory nahi bharti.
- 3000 byte par `413`. File controller tak aayi hi nahi. Default had bhi chhoti hai: ek file 1 MB, poori request 10 MB.

### Galti mat karna
- `file.getBytes()` poori file memory mein lata hai. 50 log 20 MB bhejein to 1 GB. `getInputStream()` lo.
- `Content-Type` jo client ne bheja, uspar bharosa mat karo. Aur magic byte bhi **poora** saboot nahi, ek file do tarah ki ban sakti hai. Isliye alag naam, `attachment`, `nosniff`, aur zaroorat ho to virus scan.
- Upload folder ko `static/` ke andar mat rakho. Kisi ne `.html` daali to tumhari site par uska code chalega.
- Id andaaze se nahi milti, phir bhi `GET /files/{id}` par **malik ki jaanch** karo. Link WhatsApp par forward ho jaate hain.
- nginx ya load balancer ki apni had hoti hai. App 20 MB le aur nginx 1 MB, to user ko 413 milega aur tumhare log khaali.
- File save hui aur database fail: anaath file. Raat ko ek kaam jo bina register wali purani files hataye.

### Yaad rakho
Taulo, kholkar dekho, apna number chipkao, malik jaancho.

### Practice
Q26.1 Sirf malik apni file download kare. Doosre ko kaunsa status, aur kyun?
Q26.2 Do files ek saath lo (`List<MultipartFile>`), kul 3 se zyada nahi.
Q26.3 File ka SHA-256 nikaalo **streaming** se, aur wahi file dobara aaye to purani id do.
Q26.4 Browser seedha S3 par upload kare: kadam likho. Server ka kaam kya bacha?
Q26.5 Kharab CSV upload par poori request fail nahi, line number ke saath galtiyan lautao.

## 27. Google se login: OAuth2 aur OIDC

### Kahani
Cinema hall student ko aadhe daam par ticket deta hai. Cinema wala tumse school ka **password** nahi maangta. Woh tumhe school ke office bhejta hai. Office tumhe pehchaan kar ek **parchi** deta hai: "Haan, Riya hamari student hai", mohar ke saath. Cinema wala sirf mohar jaanchta hai. School = Google. Cinema = tumhari app. Password school ke bahar kabhi nahi gaya.

### Matlab kya hai
- **OAuth2** = "is app ko mera **itna** kaam karne do" (permission).
- **OIDC** (OpenID Connect) = OAuth2 ke upar "aur yeh **kaun** hai" (pehchaan). Google login yahi hai.
- **Client** = tumhari app. **Authorization server** = Google. **Resource server** = API jo token jaanchti hai (Chapter 15).
- **Scope** = kitni ijaazat: `openid`, `email`, `profile`.
- **Authorization code** = ek baar ka chhota number. Browser ke raaste sirf yeh aata hai, token nahi.
- **ID token** = OIDC ki parchi, ek JWT: `sub` (pakki id), `email`, `name`.
- **PKCE** = shuru mein ek raaz ka hash bhejo, ant mein raaz. Beech mein code churane wala bekaar.
- **state** = "yeh login maine hi shuru kiya tha". **nonce** = "yeh parchi isi login ki hai".

```text
Browser        Tumhari app              Google
  | login dabaya  |                        |
  |<-- jao -------|  state, nonce, PKCE    |
  |------------- "main Riya hoon" -------->|
  |<------------ code ke saath wapas ------|
  |-- code ------>|                        |
  |               |-- code + raaz -------->|   seedhi baat
  |               |<-- ID token -----------|
  |<-- cookie ----|  mohar jaanchi         |
```

### Code
Asli Google ke liye bas itna. Id aur secret `console.cloud.google.com` se milte hain, aur wahan redirect URL `https://tumhari-app/login/oauth2/code/google` likhna padta hai:

```properties norun
spring.security.oauth2.client.registration.google.client-id=${GOOGLE_ID}
spring.security.oauth2.client.registration.google.client-secret=${GOOGLE_SECRET}
```

Hum asli account use nahi karenge. Hamari app mein provider ka naam `school` hai, aur uska pata config se aata hai:

```yaml file=res/application.yaml
school.url: http://localhost:9999
dukaan.admins: dadi@school.example
spring.security.oauth2.client:
  registration.school:
    client-name: Riya ka School
    client-id: cinema
    client-secret: ${SCHOOL_SECRET:nakli}
    authorization-grant-type: authorization_code
    redirect-uri: "{baseUrl}/login/oauth2/code/{registrationId}"
    scope: openid,email
  provider.school:
    authorization-uri: ${school.url}/authorize
    token-uri: ${school.url}/token
    jwk-set-uri: ${school.url}/jwks
    user-name-attribute: sub
```

```spring file=Guard.java
import java.util.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.*;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.*;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.*;
import org.springframework.security.core.authority.mapping.*;
import org.springframework.security.oauth2.core.oidc.user.*;
import org.springframework.security.web.SecurityFilterChain;

@Configuration
class Guard {
    @Bean SecurityFilterChain niyam(HttpSecurity http) throws Exception {
        return http
            .authorizeHttpRequests(a -> a
                .requestMatchers("/").permitAll()
                .requestMatchers("/admin").hasRole("ADMIN")
                .anyRequest().authenticated())
            .oauth2Login(Customizer.withDefaults())
            .build();
    }

    /** School batata hai KAUN hai. KYA kar sakta hai, hum tay karte. */
    @Bean GrantedAuthoritiesMapper roles(
            @Value("${dukaan.admins}") Set<String> admins) {
        return purane -> {
            var naye = new HashSet<GrantedAuthority>(purane);
            for (var a : purane)
                if (a instanceof OidcUserAuthority o
                        && Boolean.TRUE.equals(
                            o.getIdToken().getEmailVerified())
                        && admins.contains(o.getIdToken().getEmail()))
                    naye.add(new SimpleGrantedAuthority("ROLE_ADMIN"));
            return naye;
        };
    }
}
```

```spring file=Cinema.java
import org.springframework.security.core.annotation.*;
import org.springframework.security.oauth2.core.oidc.user.OidcUser;
import org.springframework.web.bind.annotation.*;

@RestController
class Cinema {
    @GetMapping("/") String khula() { return "Aaj ki film: Sholay"; }
    @GetMapping("/main") String main(@AuthenticationPrincipal OidcUser u) {
        return u.getSubject() + " " + u.getEmail();
    }
    @GetMapping("/admin") String admin() { return "hisaab ki copy"; }
}
```

```try
GET /
GET /login
```

Ab poora chakkar. Asli Google ki jagah **chhota nakli school**, isi computer par, JDK ke server se. Woh PKCE bhi jaanchta hai aur asli RSA mohar lagata hai:

```spring file=NakliSchool.java
import com.nimbusds.jose.*;
import com.nimbusds.jose.crypto.RSASSASigner;
import com.nimbusds.jose.jwk.*;
import com.nimbusds.jose.jwk.gen.RSAKeyGenerator;
import com.nimbusds.jwt.*;
import com.sun.net.httpserver.*;
import java.io.IOException;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import org.springframework.web.util.UriComponentsBuilder;

class NakliSchool {
    final List<String> diary = new ArrayList<>();
    String email = "riya@school.example";
    private Map<String, String> shuru;
    private final RSAKey chaabi;
    private final HttpServer s;

    NakliSchool() throws Exception {
        chaabi = new RSAKeyGenerator(2048).keyID("k1").generate();
        s = HttpServer.create(new InetSocketAddress("localhost", 0), 0);
        s.createContext("/authorize", this::pehchano);
        s.createContext("/token", this::parchi);
        s.createContext("/jwks", x -> json(x, new JWKSet(
            chaabi.toPublicJWK()).toString()));
        s.start();
    }
    String url() { return "http://localhost:" + s.getAddress().getPort(); }

    private void pehchano(HttpExchange x) throws IOException {
        shuru = khaane(x.getRequestURI().getRawQuery());
        diary.add("bheja gaya: " + new TreeSet<>(shuru.keySet()));
        var wapas = UriComponentsBuilder
            .fromUriString(shuru.get("redirect_uri"))
            .queryParam("code", "ek-baar-7")
            .queryParam("state", "{s}")
            .encode().buildAndExpand(shuru.get("state")).toUriString();
        x.getResponseHeaders().add("Location", wapas);
        x.sendResponseHeaders(302, -1);
        x.close();
    }

    private void parchi(HttpExchange x) throws IOException {
        var f = khaane(new String(x.getRequestBody().readAllBytes(),
                                  StandardCharsets.UTF_8));
        try {
            var hash = Base64.getUrlEncoder().withoutPadding()
                .encodeToString(MessageDigest.getInstance("SHA-256")
                    .digest(f.get("code_verifier").getBytes()));
            boolean pkce = hash.equals(shuru.get("code_challenge"));
            diary.add("code " + f.get("code") + ", PKCE sahi: " + pkce);
            var ab = new Date();
            var jwt = new SignedJWT(
                new JWSHeader.Builder(JWSAlgorithm.RS256)
                    .keyID("k1").build(),
                new JWTClaimsSet.Builder().issuer(url()).subject("s-12")
                    .audience("cinema").issueTime(ab)
                    .expirationTime(new Date(ab.getTime() + 60_000))
                    .claim("nonce", shuru.get("nonce"))
                    .claim("email", email).claim("email_verified", true)
                    .build());
            jwt.sign(new RSASSASigner(chaabi));
            json(x, """
                {"access_token":"nakli","token_type":"Bearer",
                 "expires_in":60,"scope":"openid email",
                 "id_token":"%s"}""".formatted(jwt.serialize()));
        } catch (Exception e) { throw new IOException(e); }
    }

    private static void json(HttpExchange x, String s) throws IOException {
        x.getResponseHeaders().add("Content-Type", "application/json");
        x.sendResponseHeaders(200, s.length());
        try (var o = x.getResponseBody()) { o.write(s.getBytes()); }
    }
    private static Map<String, String> khaane(String q) {
        var m = new HashMap<String, String>();
        for (var kv : q.split("&")) {
            var t = kv.split("=", 2);
            m.put(t[0], URLDecoder.decode(t[1], StandardCharsets.UTF_8));
        }
        return m;
    }
}
```

Browser ki jagah `HttpClient`, jo cookie yaad rakhta hai aur redirect par khud chalta hai:

```spring junit
import static org.assertj.core.api.Assertions.assertThat;
import java.net.*;
import java.net.http.*;
import org.junit.jupiter.api.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.boot.webmvc.test.autoconfigure.*;
import org.springframework.security.test.web.servlet.request.*;
import org.springframework.test.context.*;
import org.springframework.test.web.servlet.assertj.MockMvcTester;

@SpringBootTest(
    webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@AutoConfigureMockMvc
class LoginTest {
    static NakliSchool school;
    @LocalServerPort int port;
    @Autowired MockMvcTester mvc;

    @DynamicPropertySource static void pata(DynamicPropertyRegistry r)
            throws Exception {
        school = new NakliSchool();
        r.add("school.url", school::url);
    }

    HttpResponse<String> kholo(String email, String raasta)
            throws Exception {
        school.email = email;
        school.diary.clear();
        try (var browser = HttpClient.newBuilder()
                .cookieHandler(new CookieManager())
                .followRedirects(HttpClient.Redirect.ALWAYS).build()) {
            return browser.send(HttpRequest.newBuilder(URI.create(
                "http://localhost:" + port + raasta)).build(),
                HttpResponse.BodyHandlers.ofString());
        }
    }

    @Test void pooraChakkar() throws Exception {
        assertThat(kholo("riya@school.example", "/main").body())
            .isEqualTo("s-12 riya@school.example");
        assertThat(school.diary).containsExactly(
            "bheja gaya: [client_id, code_challenge, "
            + "code_challenge_method, nonce, redirect_uri, "
            + "response_type, scope, state]",
            "code ek-baar-7, PKCE sahi: true");
    }
    @Test void roleHumTayKarteHain() throws Exception {
        assertThat(kholo("riya@school.example", "/admin").statusCode())
            .isEqualTo(403);
        assertThat(kholo("dadi@school.example", "/admin").body())
            .isEqualTo("hisaab ki copy");
    }
    @Test void binaSchoolKeJaldiTest() {
        var riya = SecurityMockMvcRequestPostProcessors.oidcLogin()
            .idToken(t -> t.subject("s-9").claim("email", "a@b.in"));
        assertThat(mvc.get().uri("/main").with(riya))
            .hasBodyTextEqualTo("s-9 a@b.in");
    }
}
```

### Line by line
- `/login` ka page humne nahi likha. Har registration ke liye ek button khud ban gaya. Google aur GitHub dono jodo to do button.
- `pooraChakkar` mein browser `/main` par gaya, school pahuncha, code lekar laut aaya, aur app ne **peeche se** code ko ID token se badla. Diary mein `state`, `nonce` aur `code_challenge` khud lage the. Spring Security 7 PKCE apne aap bhejta hai.
- `s-12` = `sub`. Database mein user ki pehchaan yahi rakho. Email badal sakta hai, `sub` nahi.
- Riya ko `/admin` par `403`, Dadi ko raasta mila. School ne sirf kaha **kaun** hai. Role hamari list se aaya. Asli mein yeh list database mein.
- `email_verified` dekha. Warna koi provider par kisi aur ka email likh kar admin ban jata.
- `oidcLogin()` = provider ke bina jaldi wala test. Poora chakkar ek-do test mein, baaki sab isse.
- Login ke baad yahan **cookie** (session) hai. Isliye CSRF taala chalu chhoda (Chapter 25).

**Kaunsa bane?**

| Haalat | Lo |
|---|---|
| Spring hi page deta hai, ya React ke peeche Spring | `oauth2Login`, cookie |
| Mobile app, ya doosra server API bulata hai | resource server, `Authorization: Bearer` (Chapter 15) |
| Tumhare apne users, password, 2FA, sab ek jagah | Keycloak, Auth0, Cognito jaisa alag server |
| Do server aapas mein, user nahi | `client_credentials` |

API ko sirf bade server ke token jaanchne hon to raaz bhi nahi chahiye, mohar ki public chaabi khud aati hai:

```properties norun
spring.security.oauth2.resourceserver.jwt.issuer-uri=\
https://login.dukaan.example
spring.security.oauth2.resourceserver.jwt.audiences=dukaan-api
```

### Galti mat karna
- **ID token se API mat kholo.** Woh app ke liye pehchaan hai. API ke liye access token hai, jiska `aud` (kiske liye) API ka ho.
- `client-secret` git mein ya React/mobile app ke andar mat rakho. Wahan koi bhi nikaal lega.
- Token ko `localStorage` mein rakhne se XSS par chori hota hai. Browser app ke liye server par rakho, browser ko sirf HttpOnly cookie do.
- Redirect URL provider mein theek wahi likho. Ek `/` ka farak bhi `redirect_uri_mismatch` deta hai. Load balancer ke peeche `http` dikhe to `server.forward-headers-strategy` dekho.
- `@school.example` par khatam hone wale har email ko admin mat banao. Domain ki jaanch alag niyam hai, role alag.
- Pehli baar aaye user ka record `sub` se banao. Purane password wale khaate se sirf same email dekh kar mat jodo, pehle us khaate mein login karwao.

### Yaad rakho
Password school ke paas, parchi hamare paas. Woh bataye kaun, hum tay karein kya.

### Practice
Q27.1 `state`, `nonce`, PKCE: teeno kis hamle ko rokte hain?
Q27.2 Pehli baar login par user ko database mein banao, doosri baar wahi mile. Pehchaan kis cheez se?
Q27.3 `oidcLogin()` se test likho jisme authority `ROLE_ADMIN` ho aur `/admin` khule.
Q27.4 "Google se logout" aur "app se logout" mein farak. User ne shared computer par logout dabaya to kya hona chahiye?
Q27.5 Access token 15 minute mein khatam, refresh token 30 din. Refresh token churaya gaya to kaise pata chalega?

## 28. Redis ke saath Spring

### Kahani
Mithai ki dukaan mein teen counter hain. Har counter wale ki jeb mein apni rate ki parchi thi. Laddu ka daam badla, ek ne parchi badli, do ne nahi. Grahak lad pada. Ab beech mein **ek safed board** hai: rate wahan, kaunsa grahak kiske paas hai wahan, aur "main bhatti saaf kar raha hoon" bhi wahan. Teeno wahi dekhte hain. Board = **Redis**.

### Matlab kya hai
- **Redis** = memory wala tez store, sab servers ka saanjha. Chaabi se value, aur har chaabi ki apni umar.
- **TTL** = umar. Khatam to chaabi khud gayab.
- **Shared cache** = `@Cacheable` wahi, bas `Map` ki jagah Redis.
- **Spring Session** = login wali session Redis mein. Kisi bhi server par jao, pehchaane jaoge.
- **Lock** = "yeh kaam abhi main kar raha hoon", taaki do server ek hi kaam na karein.
- **Cache stampede** = mashhoor chaabi khatam hui aur 500 request ek saath database par toot padi.

### Code
```redis start
```

```properties file=res/application.properties
spring.data.redis.url=${REDIS_URL}
spring.data.redis.timeout=500ms
spring.cache.redis.time-to-live=10m
spring.cache.redis.key-prefix=dukaan:v1:
```

```spring file=RedisConfig.java
import java.time.Duration;
import org.springframework.boot.cache.autoconfigure.*;
import org.springframework.cache.annotation.EnableCaching;
import org.springframework.context.annotation.*;
import org.springframework.data.redis.cache.*;
import org.springframework.data.redis.connection.RedisConnectionFactory;
import org.springframework.data.redis.serializer.*;

@Configuration
@EnableCaching
class RedisConfig {
    /** "dish" cache: JSON, padhne layak. Aur bhaagte waqt taala. */
    @Bean RedisCacheManagerBuilderCustomizer json(
            RedisConnectionFactory redis) {
        return b -> b.cacheWriter(RedisCacheWriter
            .lockingRedisCacheWriter(redis, Duration.ofMillis(20),
                RedisCacheWriter.TtlFunction.just(Duration.ofSeconds(10)),
                BatchStrategies.scan(100)))
            .withCacheConfiguration("dish",
            b.getCacheConfigurationFor("dish")
                .orElse(b.cacheDefaults()).serializeValuesWith(
                    RedisSerializationContext.SerializationPair
                        .fromSerializer(new JacksonJsonRedisSerializer<>(
                            Dish.class))));
    }
}
```

```spring file=DishService.java
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.cache.annotation.*;
import org.springframework.stereotype.Service;

record Dish(String naam, int rs) {}

@Service
class DishService {
    private final Map<String, Dish> db = new ConcurrentHashMap<>(
        Map.of("laddu", new Dish("laddu", 20)));

    @Cacheable(cacheNames = "dish", sync = true)
    public Dish lao(String naam) {
        IO.println("  database gaya: " + naam);
        try { Thread.sleep(50); } catch (InterruptedException e) { }
        return db.get(naam);
    }

    @CacheEvict(cacheNames = "dish", key = "#d.naam()")
    public void badlo(Dish d) { db.put(d.naam(), d); }
}
```

**Session.** `spring-boot-starter-session-data-redis` jodo, code mein kuch nahi badalta:

```spring file=Tokri.java
import jakarta.servlet.http.HttpSession;
import java.util.*;
import org.springframework.web.bind.annotation.*;

@RestController
class Tokri {
    @PostMapping("/tokri/{cheez}")
    List<String> daalo(@PathVariable String cheez, HttpSession s) {
        var t = new ArrayList<String>();
        if (s.getAttribute("tokri") instanceof List<?> purani)
            purani.forEach(x -> t.add((String) x));
        t.add(cheez);
        s.setAttribute("tokri", t);
        return t;
    }
}
```

```try
POST /tokri/laddu | save: c=header.Set-Cookie
POST /tokri/barfi | Cookie: {c}
POST /tokri/jalebi
```

```redis
EVAL "return #redis.call('keys', 'spring:session:sessions:*')" 0
```

**Lock** aur **saanjhi had**. Dono chhote Lua script se, kyunki "dekho aur badlo" beech mein tootna nahi chahiye:

```spring file=Board.java
import java.time.Duration;
import java.util.*;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.script.RedisScript;
import org.springframework.stereotype.Component;

@Component
class Board {
    private static final RedisScript<Long> CHHODO = RedisScript.of("""
        if redis.call('get', KEYS[1]) == ARGV[1]
        then return redis.call('del', KEYS[1]) end
        return 0""", Long.class);
    private static final RedisScript<Long> GINO = RedisScript.of("""
        local n = redis.call('incr', KEYS[1])
        if n == 1 then redis.call('pexpire', KEYS[1], ARGV[1]) end
        return n""", Long.class);

    private final StringRedisTemplate redis;
    Board(StringRedisTemplate redis) { this.redis = redis; }

    /** Taala mila to kaam karo, warna chupchaap aage badho. */
    boolean akela(String naam, Duration umar, Runnable kaam) {
        String chaabi = "lock:" + naam;
        String main = UUID.randomUUID().toString();
        if (!Boolean.TRUE.equals(
                redis.opsForValue().setIfAbsent(chaabi, main, umar)))
            return false;
        try { kaam.run(); return true; }
        finally { redis.execute(CHHODO, List.of(chaabi), main); }
    }

    boolean had(String kaun, int kitni, Duration mein) {
        Long n = redis.execute(GINO, List.of("had:" + kaun),
                               "" + mein.toMillis());
        return n <= kitni;
    }
}
```

```spring app
import java.time.Duration;
import java.util.concurrent.*;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final DishService s;
    private final Board board;
    Dekho(DishService s, Board b) { this.s = s; board = b; }

    public void run(String... args) throws Exception {
        IO.println(s.lao("laddu"));
        IO.println(s.lao("laddu"));
        s.badlo(new Dish("laddu", 25));
        try (var pool = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < 50; i++) pool.submit(() -> s.lao("laddu"));
        }
        IO.println("50 log ek saath, ab: " + s.lao("laddu"));

        var min = Duration.ofMinutes(1);
        var andar = new CountDownLatch(1);
        var ho = new CountDownLatch(1);
        try (var pool = Executors.newVirtualThreadPerTaskExecutor()) {
            var ek = pool.submit(() -> board.akela("report", min, () -> {
                andar.countDown();
                try { ho.await(); } catch (InterruptedException e) { }
            }));
            andar.await();
            IO.println("doosra server: "
                       + board.akela("report", min, () -> {}));
            ho.countDown();
            IO.println("pehla server: " + ek.get());
        }
        IO.println("ab khaali: " + board.akela("report", min, () -> {}));

        for (int i = 1; i <= 4; i++)
            IO.print(board.had("riya", 3, min) + " ");
        IO.println("");
    }
}
```

Board par kya likha hai, seedha dekho:

```redis
GET dukaan:v1:dish::laddu
GET had:riya
EXISTS lock:report
```

### Line by line
- `database gaya` do baar: pehli baar, aur daam badalne ke baad. Beech wali baar board se mila.
- Chaabi `dukaan:v1:dish::laddu`: hamara prefix, cache ka naam, phir key. Value saaf JSON hai, `redis-cli` se padh sakte ho. Yeh JSON sirf `dish` cache ke liye set kiya. Baaki cache default Java serialization lete hain, jo `Serializable` maangta hai aur class badle to toot sakta hai.
- Daam badalte hi 50 log ek saath aaye, database sirf **ek** gaya. Yeh do cheezein milkar hua: `sync = true` aur `lockingRedisCacheWriter`. Sirf `sync = true` rakha to dheron log database pahunch gaye the (hum bhi chaunke): Redis wala cache bina taale ke thread nahi rokta. Taale ki umar 10 second rakhi, warna taala lekar server mar gaya to sab atak jaate. Taala poore `dish` cache par lagta hai, isliye sirf mehnge, mashhoor cache par rakho.
- Tokri ki cookie bheji to purana saaman mila, cookie nahi bheji to nayi tokri. Redis mein 2 session bane. App restart ho, ya request doosre server par jaye, tokri wahi rahegi.
- Taala: doosre ko `false` mila, usne kaam chhod diya. `setIfAbsent` "nahi hai to rakho" ek hi kadam mein karta hai.
- Taala kholte waqt `main` (apna random number) milaya. Warna mera taala umar poori hone par khul chuka hota aur main **kisi aur ka** taala khol deta.
- `had`: teen baar `true`, chauthi baar `false`. Chapter 25 wali balti ab teeno counter ki ek hai.

**Redis kahan, kahan nahi?**

| Kaam | Redis? |
|---|---|
| bahut padha jaye, thoda purana chalega | haan, cache |
| login session, OTP, rate limit | haan, TTL ke saath |
| order, paisa, stock ka asli hisaab | nahi, database |
| "do baar bilkul na ho" wala kaam | taala + database ka `UNIQUE` niyam |

### Galti mat karna
- **Taala pakka nahi hai.** Kaam taale ki umar se lamba chala, ya JVM ka GC lamba ruka, to doosra bhi ghus jayega. Isliye taala kaam **bachane** ke liye, sahi hone ki guarantee database se.
- TTL bhoola to chaabi hamesha. Har `set` ke saath umar.
- Cache ki shakal badli (khaana ka naam badla) aur deploy kiya: purana JSON naye code mein tootega. Prefix `v1` se `v2` karo.
- Redis gir gaya to `@Cacheable` error dega aur poori app band dikhegi, jabki database theek hai. `CacheErrorHandler` lagao (Q28.4), aur `timeout` chhota rakho. Default bahut lamba hai.
- `KEYS *` production mein mat chalao, Redis ek-ek kaam karta hai, sab ruk jaate hain. `SCAN` lo. Upar `KEYS` sirf chhote seekhne wale Redis par hai.
- Badi list ya 5 MB ka JSON ek chaabi mein mat daalo. Har baar poora aana-jaana padega.
- `@Cacheable` method ko usi class ke andar se bulaya to cache lagta hi nahi, proxy beech mein nahi aata.

### Yaad rakho
Ek board, sabke liye. Har chaabi ki umar. Board mit jaye tab bhi dukaan chalni chahiye.

### Practice
Q28.1 In sab ki TTL kitni rakhoge aur kyun: menu, OTP, login session, cricket score, desh ki list?
Q28.2 "Nahi mila" ko bhi cache karna chahiye? Khatra aur hal likho. (cache penetration)
Q28.3 Leaderboard: `ZSet` se top 3 nikaalo.
Q28.4 Redis band ho tab bhi `lao` database se jawab de. (`CacheErrorHandler`)
Q28.5 1000 chaabi ek hi second mein khatam hoti hain. Kya hoga, aur ek line ka hal?

## 29. Metrics, logs, trace

### Kahani
Courier company mein subah malik ke teen sawaal hote hain. "Aaj **kitne** parcel gaye, kitne late?" Board par number hain. "Parcel 4711 ke saath **kya hua**?" Register mein likha hai. "Woh Nagpur mein **3 ghante kyun ruka**?" Tracking number daalo, poora raasta dikh jaata hai. Metrics, logs aur trace yahi teen hain. Teeno ko jodne wala dhaaga: **tracking number**.

### Matlab kya hai
- **Metric** = number jo samay ke saath badalta hai. Sasta, alarm isi par.
- **Log** = ek ghatna ki line. **Structured log** = JSON, taaki khaane se dhoondh sako.
- **Trace** = ek request ka poora safar. Uska har tukda ek **span**.
- **Trace id** = tracking number. Header `traceparent` mein ek server se doosre tak jaata hai. **Correlation id** ka naam bhi sunoge, kaam wahi.
- **Micrometer** = metrics ka SLF4J. Code ek, peeche Prometheus, Datadog ya koi aur.
- **Prometheus** = har kuch second mein `/actuator/prometheus` padh kar number jama karta hai. **Grafana** graph banata hai.
- **Counter** sirf badhta hai, **Gauge** upar-neeche (queue ki lambai), **Timer** kitni baar aur kitni der.
- **Cardinality** = ek metric ke kitne alag roop. Tag mein user id daala to lakhon roop, Prometheus baith jayega.

### Code
```properties file=res/application.properties
spring.application.name=courier
management.endpoints.web.exposure.include=health,prometheus
management.metrics.tags.app=courier
management.tracing.sampling.probability=1.0

logging.level.com.riya=INFO
logging.file.name=app.json
logging.structured.format.file=ecs
logging.threshold.console=OFF
logging.structured.json.exclude=@timestamp,process,ecs,service,spanId
```

```spring file=Courier.java
import io.micrometer.core.instrument.*;
import io.micrometer.observation.*;
import java.util.Map;
import org.slf4j.*;
import org.springframework.core.env.Environment;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestClient;
import org.springframework.web.server.ResponseStatusException;

@RestController
class Courier {
    private static final Logger log =
        LoggerFactory.getLogger(Courier.class);
    private final MeterRegistry ginti;
    private final ObservationRegistry nazar;
    private final RestClient http;
    private final Environment env;

    Courier(MeterRegistry m, ObservationRegistry o,
            RestClient.Builder b, Environment env) {
        ginti = m;
        nazar = o;
        http = b.build();             // Spring wala builder, new nahi
        this.env = env;
    }

    @PostMapping("/parcel/{sheher}")
    String bhejo(@PathVariable String sheher) {
        String raasta = Observation
            .createNotStarted("parcel.raasta", nazar)
            .observe(() -> http.get()
                .uri("http://localhost:{p}/raasta/{s}",
                     env.getProperty("local.server.port"), sheher)
                .retrieve().body(String.class));
        ginti.counter("parcel.bheje", "tareeka", raasta).increment();
        log.atInfo().addKeyValue("sheher", sheher)
            .addKeyValue("tareeka", raasta).log("parcel nikla");
        return raasta;
    }

    @GetMapping("/raasta/{sheher}")
    String raasta(@PathVariable String sheher) {
        log.info("raasta dhoondha");
        return switch (sheher) {
            case "pune" -> "truck";
            case "leh" -> "hawai";
            default -> throw new ResponseStatusException(
                HttpStatus.NOT_FOUND);
        };
    }
}
```

```spring file=TraceHeader.java
import io.micrometer.tracing.Tracer;
import jakarta.servlet.*;
import jakarta.servlet.http.*;
import java.io.IOException;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

/** Grahak ko tracking number do, shikayat mein wahi bolega. */
@Component
class TraceHeader extends OncePerRequestFilter {
    private final Tracer tracer;
    TraceHeader(Tracer t) { tracer = t; }

    @Override protected void doFilterInternal(HttpServletRequest req,
            HttpServletResponse res, FilterChain aage)
            throws IOException, ServletException {
        var span = tracer.currentSpan();
        if (span != null)
            res.setHeader("X-Trace-Id", span.context().traceId());
        aage.doFilter(req, res);
    }
}
```

```try
POST /parcel/pune | traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01 | show: X-Trace-Id
POST /parcel/pune
POST /parcel/leh
GET /actuator/prometheus?includedNames=parcel_bheje
```

```sh
grep 4bf92f app.json | fold -w 74
```

**Alarm** Prometheus mein likhte hain (sirf dikhaya, Prometheus yahan nahi chalaya):

```yaml norun
groups:
  - name: courier
    rules:
      - alert: ZyadaGalti
        expr: |
          sum(rate(http_server_requests_seconds_count{status=~"5.."}[5m]))
            / sum(rate(http_server_requests_seconds_count[5m])) > 0.02
        for: 10m
        labels: {severity: page}
        annotations:
          summary: "2% se zyada request fail"
          runbook: "https://wiki.example/courier/5xx"
```

### Line by line
- Pehli request mein `traceparent` hum ne bheja, jaise gateway bhejta hai. App ne wahi number aage badhaya: `X-Trace-Id` mein wahi laut kar aaya.
- `/parcel` ne andar se `/raasta` ko HTTP call kiya. Dono ki log line mein **wahi** `traceId`. Do alag server hote tab bhi yahi hota. Isi se bikhre hue logs jud jaate hain.
- Yeh jaadu Spring ke diye `RestClient.Builder` se hua. `RestClient.create()` se banate to header jaata hi nahi aur safar beech mein toot jaata.
- `sheher` aur `tareeka` log mein alag khaane bane. "leh wale saare parcel" dhoondhna ab ek filter hai.
- Counter ka naam `parcel.bheje` likha, Prometheus mein `parcel_bheje_total` bana. Tag `tareeka` ke do hi roop: `truck`, `hawai`. `sheher` ko tag nahi banaya, sheher hazaaron ho sakte hain.
- `Observation` ek teer se do shikaar: usi naam ka timer bhi aur trace ka span bhi.
- Asli file mein samay, process aur `spanId` bhi hote hain. Kitaab mein `exclude` se hataye, taaki output har baar same rahe.
- Yahan trace kahin bheja nahi gaya. Bhejne ke liye `spring-boot-starter-opentelemetry` (OTLP) ya `spring-boot-starter-zipkin` jodo.

**Kis par alarm?** Chaar number har API ke liye: kitni request, kitni fail, kitni der (p95), kitna bhara (CPU, pool). User ko dard ho to jagao, CPU 80% par nahi.

| Sawaal | Kahan dekho |
|---|---|
| kab se kharab hai? | metrics, graph |
| kaunsi request, kaunsa grahak? | logs, `traceId` se |
| kaunsa hissa dheema? | trace |

### Galti mat karna
- **Default sampling 10% hai.** Seekhte waqt 1.0 rakho, warna "trace aata hi nahi" sochoge. Production mein 100% mehnga pad sakta hai.
- User id, email, order id ko metric ka **tag** mat banao. Log mein likho, tag mein nahi.
- Average se dhokha: 99 request 10 ms, ek 10 second, average 110 ms "theek" dikhta hai. p95 aur p99 dekho: `management.metrics.distribution.percentiles-histogram.http.server.requests=true`.
- `@Async` ya apne thread pool mein trace id kho jaati hai. `ContextPropagatingTaskDecorator` ko bean banao (Q29.4).
- `/actuator/prometheus` duniya ke liye mat kholo. `management.server.port` se alag port do, jo sirf andar se dikhe.
- 40 alarm jo roz bajte hain, unhe koi nahi dekhta. Har alarm ke saath likho: karna kya hai (**runbook**).

### Yaad rakho
Kitna: metric. Kya hua: log. Kahan: trace. Dhaaga: trace id.

### Practice
Q29.1 Counter, Gauge ya Timer? (a) kitne order bane, (b) queue mein abhi kitne, (c) bill banne ka samay, (d) khule database connection.
Q29.2 Queue ki lambai ka `Gauge` banao aur test se jaancho.
Q29.3 Phone number log mein `98******10` ban kar jaye. Kahan lagaoge? (`StructuredLoggingJsonMembersCustomizer` ya apna method)
Q29.4 `@Async` method mein bhi wahi trace id laao aur dikhao.
Q29.5 "Checkout kabhi-kabhi 8 second leta hai." Metrics, trace, log se kram mein kya dekhoge?

## 30. CI/CD aur release

### Kahani
Highway ka purana pul badalna hai. Sarkaar gaadiyan nahi rokti. Pehle bagal mein **naya pul** banta hai. Us par bhaari truck chala kar jaancha jaata hai. Phir thodi gaadiyan naye par, phir saari. Purana kuch din khada rehta hai, gadbad ho to wapas mod do. Aur tab hi tootta hai. App badalna bhi aisa hi ho: grahak ko pata hi na chale.

### Matlab kya hai
- **CI** = har push par machine khud build aur test kare. **CD** = pass hua to wahi cheez aage pahunche.
- **Artifact** = ek baar bana dabba (jar ya image). Staging aur production mein **wahi** dabba, alag config.
- **Profile** = config ka naam: `dev`, `staging`, `prod`.
- **Migration** = Flyway ki SQL file, app ke saath chalti hai (Chapter 13).
- **Zero downtime** = purana aur naya version kuch der **saath** chalte hain.
- **Expand-contract** = pehle jodo, dono chalne do, aakhir mein purana hatao.
- **Rollback** = pichhla dabba wapas. Database wapas nahi jaata, isliye migration purane code ke saath bhi chalni chahiye.

### Code
CI file. `actionlint` se jaanchi hui:

```yaml file=.github/workflows/ci.yml
name: ci
on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: ${{ github.ref != 'refs/heads/main' }}

jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-java@v6
        with:
          distribution: temurin
          java-version: 25
          cache: maven
      - run: ./mvnw -B -ntp verify

  image:
    needs: test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    timeout-minutes: 20
    permissions:
      contents: read
      packages: write
    env:
      IMAGE: ghcr.io/${{ github.repository }}:${{ github.sha }}
    steps:
      - uses: actions/checkout@v7
      - uses: docker/login-action@v4
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - run: docker build -t "$IMAGE" .
      - run: docker push "$IMAGE"
```

```vsh
actionlint .github/workflows/ci.yml && echo "theek hai"
```

**Profiles.** Saanjhi file, aur har jagah ki chhoti file jo sirf farak likhe:

```yaml file=res/application.yaml
spring:
  application.name: pul
  datasource.url: jdbc:h2:mem:pul
  jpa.open-in-view: false
  lifecycle.timeout-per-shutdown-phase: 20s
management.endpoint.health.probes.enabled: true
pul.sms: nakli
```

```yaml file=res/application-prod.yaml
spring.datasource.url: ${DB_URL}
pul.sms: asli
```

```spring file=Sms.java
import org.springframework.boot.autoconfigure.condition.*;
import org.springframework.stereotype.Component;

interface Sms { String bhejo(String kisko); }

@Component
@ConditionalOnProperty(name = "pul.sms", havingValue = "nakli")
class NakliSms implements Sms {
    public String bhejo(String kisko) { return "[nakli] " + kisko; }
}

@Component
@ConditionalOnProperty(name = "pul.sms", havingValue = "asli")
class AsliSms implements Sms {
    public String bhejo(String kisko) { return "[asli] " + kisko; }
}
```

**Naya server kab grahak le?** Kubernetes ya load balancer readiness poochhta hai:

```try
GET /actuator/health/liveness
GET /actuator/health/readiness
```

**Migration bina band kiye.** Kaam: `naam` column ko `pura_naam` karna. Seedha `rename` kiya to chal raha purana version usi pal tootega. Teen release mein karo:

```sql file=res/db/migration/V1__grahak.sql
create table grahak (
  id bigint generated always as identity primary key,
  naam varchar(60) not null
);
insert into grahak (naam) values ('Riya'), ('Aman');
```

```sql file=res/db/migration/V2__jodo.sql
-- Release A (expand): naya column, khaali chalega
alter table grahak add column pura_naam varchar(120);
update grahak set pura_naam = naam where pura_naam is null;
```

```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final JdbcClient db;
    private final Sms sms;
    Dekho(JdbcClient db, Sms sms) { this.db = db; this.sms = sms; }

    private void dikhao(String kaun, String sql) {
        IO.println(kaun + ": "
            + db.sql(sql).query(String.class).list());
    }

    public void run(String... args) {
        // purana version abhi zinda hai aur apne tareeke se likhta hai
        db.sql("insert into grahak (naam) values ('Dadi')").update();
        // naya version dono column likhta hai
        db.sql("insert into grahak (naam, pura_naam) "
               + "values ('Zoya', 'Zoya Khan')").update();

        dikhao("purana padhta hai", "select naam from grahak order by id");
        dikhao("naya padhta hai  ", "select coalesce(pura_naam, naam) "
               + "from grahak order by id");
        IO.println(sms.bhejo("Riya"));
    }
}
```

**Release B** jab chal jaye aur koi purana server na bache, tab contract (alag deploy, kuch din baad):

```sql norun
-- V3__pakka.sql : bache hue bharo, phir zaroori karo
update grahak set pura_naam = naam where pura_naam is null;
alter table grahak alter column pura_naam set not null;
-- V4__hatao.sql : Release C, jab koi code naam ko padhta hi nahi
alter table grahak drop column naam;
```

**Image.** Bina Dockerfile `./mvnw spring-boot:build-image`, ya Chapter 22 wali Dockerfile ka pakka roop. Docker yahan band hai, isliye build ka output nahi. `pom.xml` mein `finalName` `pul` maana hai:

```dockerfile norun
FROM eclipse-temurin:25-jdk AS bana
WORKDIR /bana
COPY .mvn/ .mvn/
COPY mvnw pom.xml ./
RUN ./mvnw -q dependency:go-offline
COPY src/ src/
RUN ./mvnw -q package -DskipTests
RUN java -Djarmode=tools -jar target/pul.jar \
    extract --layers --destination nikla

FROM eclipse-temurin:25-jre
WORKDIR /app
RUN useradd --system --uid 10001 app
COPY --from=bana /bana/nikla/dependencies/ ./
COPY --from=bana /bana/nikla/spring-boot-loader/ ./
COPY --from=bana /bana/nikla/snapshot-dependencies/ ./
COPY --from=bana /bana/nikla/application/ ./
USER 10001
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "pul.jar"]
```

**AI jodna ho?** **Spring AI** (2.1, Boot 4.2 ke saath) isi andaaz mein hai: starter `spring-ai-starter-model-openai`, chaabi environment se, aur `ChatClient` inject. Sirf dikhaya, model ki chaabi ke bina chalega nahi:

```java norun
@Service
class Madadgaar {
    private final ChatClient chat;
    Madadgaar(ChatClient.Builder b) { chat = b.build(); }

    String poochho(String sawaal) {
        return chat.prompt().user(sawaal).call().content();
    }
}
```

Agent, tools aur RAG ki poori kahani AI Agents book mein.

### Line by line
- `test` fail to `image` bana hi nahi. PR par sirf test, `main` par image. Purani PR ka chalta kaam naya push aate hi band (`concurrency`), par `main` ka nahi.
- Image ka naam commit ke `sha` se. `latest` se kabhi pata nahi chalta ki asal mein kya chal raha hai.
- `permissions` upar sirf padhne ki. Likhne ki ijaazat usi job ko, jise chahiye.
- `application-prod.yaml` tab lagti hai jab `SPRING_PROFILES_ACTIVE=prod` ho. Yahan nahi tha, isliye nakli SMS. `if (profile == prod)` code mein kahin nahi.
- "Purana version" ne sirf `naam` likha, "naye" ne dono. Dono apne tareeke se sab padh paaye. `coalesce` = pehla jo khaali na ho. Yahi expand ka fayda.
- Dockerfile mein `pom.xml` pehle, `src` baad mein: code badla to libraries dobara nahi utarti.

**Ek release ke kadam:**

1. PR: chhota, test, review. Merge.
2. CI ek image banaye. Staging par **wahi** image, smoke test.
3. Migration chale (expand wali). Boot shuru hote waqt Flyway khud chalata hai aur taala lekar, taaki do server saath na chalayein. Badi migration alag kadam mein.
4. Ek naya server, readiness `UP`, thode grahak. 10 minute fail rate aur p95 dekho.
5. Theek to baaki. Nahi to pichhla `sha` wapas.
6. Purane server ko band karne ka signal: naye kaam band, chalte kaam 20 second tak poore (`server.shutdown=graceful`, Boot mein default).

### Galti mat karna
- Chal chuki `V2` file ko kabhi mat badlo. Flyway checksum milata hai aur app shuru hi nahi hogi. Naya `V5` likho.
- Badi table par `update` ya `not null` ek hi baar mein mat karo, table lock ho jayegi. Hisson mein bharo. Databases book mein tareeka hai.
- Staging ke liye alag build mat karo. "Staging par chala tha" tabhi matlab rakhta hai jab dabba wahi ho.
- Production ke raaz GitHub ki file mein nahi. `secrets` bhi sirf CI ke kaam ke. App ke raaz server ke secret manager se aayein.
- Liveness mein database mat jodo (Chapter 21). Readiness mein bhi soch kar: database 5 second atka to **saare** server ek saath bahar ho jayenge.
- Shukrawar shaam ko pehli baar deploy mat seekho. Rollback pehle ek baar **karke** dekho.

### Yaad rakho
Ek dabba, kai jagah. Pehle jodo, baad mein hatao. Rollback hamesha taiyaar.

### Practice
Q30.1 Expand-contract se karo: `orders.rs` (rupaye, int) ko `paise` (bigint) banana. Har release mein kya?
Q30.2 CI mein PostgreSQL ke saath test chahiye. `services` wala hissa likho aur `actionlint` se jaancho.
Q30.3 Test likho jo pakka kare ki `prod` profile mein `AsliSms` hi bean hai.
Q30.4 Deploy ke 5 minute baad fail rate 0.1% se 6%. Kram se kya karoge?
Q30.5 Migration app ke andar chale ya alag kadam mein? Dono ka ek-ek fayda.

## Revision Test 6

R6.1 OpenAPI card kaun banata hai, aur use test kyun karein? Breaking change ke do example.
R6.2 CORS kaun maanta hai: browser, curl, ya server? CSRF taala kab chalu rahe?
R6.3 Upload par kam se kam chaar jaanch.
R6.4 ID token aur access token ka farak. Role kaun tay karta hai?
R6.5 Redis ka taala paisa kaatne ke liye kaafi kyun nahi?
R6.6 Metric, log, trace: "checkout dheema hai" mein teeno ka kaam. Tag mein user id kyun nahi?
R6.7 `pura_naam` wali migration mein seedha rename kyun nahi? Kadam batao.
R6.8 Same `Idempotency-Key` do baar aayi: same body, aur alag body. Dono mein jawab?

## Project 6 (Final): Order Service, production ke liye taiyaar

**Goal:** Ek chhoti order service jise tum sach mein live kar sako: docs, login, idempotency, rate limit, cache, metrics, migration, tests, CI.

**Endpoints:**

| Method | Path | Kaun | Kaam |
|---|---|---|---|
| `GET` | `/v1/products` | koi bhi | list, Redis cache se |
| `PUT` | `/v1/products/{id}/price` | `ADMIN` | daam badlo, cache hatao |
| `POST` | `/v1/orders` | login | order, `Idempotency-Key` ke saath |
| `GET` | `/v1/orders/{id}` | malik ya `ADMIN` | ek order |
| `GET` | `/v3/api-docs`, `/actuator/health` | koi bhi | card, nabz |

**Kaise dikhega:**

```text
POST /v1/orders {"productId":1,"kitne":2}  Idempotency-Key: k-1
  201 {"id":1,"productId":1,"kitne":2,"kulPaise":4000,"halat":"NAYA"}
wahi dobara          -> 201, wahi id 1, stock ek hi baar kata
k-1, par kitne 3     -> 422
stock se zyada       -> 409
aman, riya ka order  -> 404
31vi request ek minute mein -> 429, Retry-After
```

**Niyam:**

- Paisa `long` paise mein. Kul **server** nikaale, us waqt ke daam se.
- Stock ek hi `update ... where stock >= ?` se kate. Order aur stock ek transaction mein.
- Idempotency database ke `UNIQUE (malik, idem_key)` se. Do request bilkul saath aayein tab bhi ek order.
- Login JWT se (Chapter 15), role token ke claim se. Doosre ka order: `404`.
- Rate limit Redis mein, user ke naam par. Redis gire to order phir bhi chale.
- Tables sirf Flyway se. `orders.bane` counter, tag sirf `halat`.
- Kam se kam 6 test, ek bilkul-saath wala bhi.

**Steps:**

1. Flyway: `product`, `orders`. `JdbcClient` se repo.
2. `OrderService`: idempotency, stock, kul.
3. Security: resource server, roles.
4. Rate limit filter, cache, `CacheErrorHandler`.
5. Metrics aur OpenAPI.
6. Tests: do thread, wahi key. Doosre ka order. Role.
7. CI file, `actionlint`, Dockerfile, aur ek page ka runbook: deploy, rollback, teen alarm.

**Extra challenge:** Order bante hi `outbox` table mein ek chitthi, usi transaction mein. Ek `@Scheduled` kaam use bheje, Redis ke taale ke saath. Phir `halat` ka expand-contract migration likho.

## Aage kya?

Shabaash! Ab tumhari Spring Boot app sirf chalti nahi, live rehne ke layak hai.

- **Databases book**: index, dheemi query, migration bina band kiye.
- **DevOps book**: Docker, Kubernetes, pipeline, Prometheus poori gehraai se. Phir **AWS book**: yahi app cloud par.
- **AI Agents book**: isi service ke tools ko agent chalaye. **ML book**: model andar se.
- **JavaScript + TypeScript**, phir **React + Next.js**: is API ke liye website. **Node** aur **FastAPI** mein wahi soch doosri bhasha mein, FastAPI ke pehle **Python book**.
- **DSA book**: interview ke liye. Kuch bhoole ho to **Java book** ka Part 8.
- Padhte raho: `docs.spring.io/spring-boot` aur `spring.io/guides`.

Khud banao: dukaan ka billing, school app, hostel mess. Project 6 ka dhaancha teeno mein chalega.
