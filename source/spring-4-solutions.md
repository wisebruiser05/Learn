### Q14.1
```spring file=Guard.java
import org.springframework.context.annotation.*;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.*;
import org.springframework.security.core.userdetails.*;
import org.springframework.security.provisioning.*;
import org.springframework.security.web.SecurityFilterChain;

@Configuration
class Guard {
    @Bean SecurityFilterChain niyam(HttpSecurity h) throws Exception {
        return h.authorizeHttpRequests(a -> a
                .requestMatchers("/teacher/**")
                    .hasAnyRole("TEACHER", "ADMIN")
                .anyRequest().authenticated())
            .httpBasic(Customizer.withDefaults()).build();
    }
    @Bean UserDetailsService log() {
        return new InMemoryUserDetailsManager(
            User.withUsername("t").password("{noop}t")
                .roles("TEACHER").build(),
            User.withUsername("s").password("{noop}s")
                .roles("STUDENT").build());
    }
}
```
```spring
import org.springframework.web.bind.annotation.*;

@RestController
class C {
    @GetMapping("/teacher/marks") String m() { return "marks"; }
}
```
```try
GET /teacher/marks | Authorization: Basic dDp0
GET /teacher/marks | Authorization: Basic czpz
```
`{noop}` = bina hash. Sirf seekhne ke liye!
### Q14.2
```spring norun
http.authorizeHttpRequests(a -> a
    .requestMatchers(HttpMethod.GET, "/**").permitAll()
    .anyRequest().authenticated())
```
Yahan "sab GET" mein `/admin` wale GET bhi khul gaye. Asli app mein `"/kitaab/**"` jaisa saaf pata do.
### Q14.3
```spring norun
@Service
class DbUsers implements UserDetailsService {
    private final UserRepo repo;
    DbUsers(UserRepo repo) { this.repo = repo; }

    public UserDetails loadUserByUsername(String naam) {
        var u = repo.findByNaam(naam).orElseThrow(
            () -> new UsernameNotFoundException("nahi mila"));
        return User.withUsername(u.getNaam()).password(u.getHash())
            .roles(u.getRole()).build();
    }
}
```
Bean bana diya, Spring Security khud use karega. Poora chalta code P4 mein.
### Q14.4
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    public void run(String... args) {
        var e = new BCryptPasswordEncoder();
        String a = e.encode("aam"), b = e.encode("aam");
        IO.println(a.equals(b) + " " + e.matches("aam", a) + " "
                   + e.matches("aam", b));
    }
}
```
Har baar naya **salt** andar milta hai, isliye do logon ka same password bhi alag dikhta hai.
### Q14.5
Har baar check: is file ka malik kaun, aur token wala wahi hai? Hamla: **IDOR** (Broken Object Level Authorization). Sabse aam galti.
### Q15.1
```java
void main() {
    String beech = "eyJzdWIiOiJyaXlhIiwic2NvcGUiOiJwYWRobyJ9";
    IO.println(new String(Base64.getUrlDecoder().decode(beech)));
}
```
Koi raaz nahi laga. Isliye token mein raaz mat rakho.
### Q15.2
```spring norun
@Bean
JwtAuthenticationConverter roles() {
    var g = new JwtGrantedAuthoritiesConverter();
    g.setAuthoritiesClaimName("roles");
    g.setAuthorityPrefix("ROLE_");
    var c = new JwtAuthenticationConverter();
    c.setJwtGrantedAuthoritiesConverter(g);
    return c;
}
```
Ab token mein `"roles": ["ADMIN"]` ho to `hasRole("ADMIN")` chalega. P5 mein chalta hua dekho.
### Q15.3
```spring app
import java.time.*;
import javax.crypto.spec.SecretKeySpec;
import org.springframework.boot.CommandLineRunner;
import org.springframework.security.oauth2.core.*;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.*;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    void padho(String naam, NimbusJwtDecoder d, String token) {
        try { IO.println(naam + ": " + d.decode(token).getSubject()); }
        catch (JwtException e) { IO.println(naam + ": khatam"); }
    }
    public void run(String... args) {
        var k = new SecretKeySpec("a".repeat(32).getBytes(),
                                  "HmacSHA256");
        var ab = Instant.now();
        // 10 second pehle khatam ho chuka
        var c = JwtClaimsSet.builder().subject("riya")
            .issuedAt(ab.minusSeconds(20))
            .expiresAt(ab.minusSeconds(10)).build();
        String token = NimbusJwtEncoder.withSecretKey(k).build().encode(
            JwtEncoderParameters.from(
                JwsHeader.with(MacAlgorithm.HS256).build(), c))
            .getTokenValue();
        var d = NimbusJwtDecoder.withSecretKey(k).build();
        padho("default", d, token);
        d.setJwtValidator(new JwtTimestampValidator(Duration.ZERO));
        padho("chhoot 0", d, token);
    }
}
```
Do server ki ghadi thodi alag ho sakti hai, isliye 60 second ki chhoot.
### Q15.4
Login par do token: **access** (15 min, har request) aur **refresh** (kai din, database mein hash). Access khatam to refresh bhej kar naya lo. Har baar refresh bhi badlo. Purana refresh dobara aaya matlab chori: us user ke saare refresh radd.
### Q15.5
localStorage: koi bhi JavaScript padh sakta hai, XSS hua to chori. HttpOnly cookie: JavaScript nahi padh sakta, par CSRF se bachna padega (`SameSite` aur CSRF token). Website ke liye aksar HttpOnly cookie behtar.
### Q16.1
```spring file=Bill.java
class Bill {
    static int kul(int rs, int kitne) {
        int k = rs * kitne;
        return k >= 500 ? k * 90 / 100 : k;
    }
}
```
```spring junit
import static org.junit.jupiter.api.Assertions.assertEquals;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

class BillTest {
    @ParameterizedTest
    @CsvSource({"100,1,100", "100,4,400", "100,5,450", "499,1,499"})
    void bill(int rs, int n, int chahiye) {
        assertEquals(chahiye, Bill.kul(rs, n));
    }
}
```
### Q16.2
```spring file=PhalController.java
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import org.springframework.web.bind.annotation.*;

record Phal(@NotBlank String naam, @Positive int rs) {}

@RestController
class PhalController {
    @PostMapping("/phal") Phal p(@Valid @RequestBody Phal p) { return p; }
}
```
```spring junit
import static org.assertj.core.api.Assertions.assertThat;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.assertj.MockMvcTester;

@WebMvcTest(PhalController.class)
class PhalTest {
    @Autowired MockMvcTester mvc;

    int status(String json) {
        return mvc.post().uri("/phal").content(json)
            .contentType(MediaType.APPLICATION_JSON).exchange()
            .getResponse().getStatus();
    }
    @Test void theek() {
        assertThat(status("{\"naam\":\"aam\",\"rs\":5}")).isEqualTo(200);
    }
    @Test void galat() {
        assertThat(status("{\"naam\":\"\",\"rs\":5}")).isEqualTo(400);
        assertThat(status("{\"naam\":\"aam\",\"rs\":0}")).isEqualTo(400);
    }
}
```
### Q16.3
```spring file=Office.java
import org.springframework.context.annotation.*;
import org.springframework.security.config.annotation.web.builders.*;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.web.bind.annotation.*;

@RestController
class Office { @GetMapping("/office") String o() { return "kamra"; } }

@Configuration
class Guard {
    @Bean SecurityFilterChain niyam(HttpSecurity h) throws Exception {
        return h.authorizeHttpRequests(a -> a
            .anyRequest().hasRole("ADMIN")).build();
    }
}
```
```spring junit
import static org.assertj.core.api.Assertions.assertThat;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.*;
import org.springframework.security.test.context.support.WithMockUser;
import org.springframework.test.web.servlet.assertj.MockMvcTester;

@SpringBootTest
@AutoConfigureMockMvc
class OfficeTest {
    @Autowired MockMvcTester mvc;

    @Test @WithMockUser(roles = "USER") void userNahi() {
        assertThat(mvc.get().uri("/office")).hasStatus(403);
    }
    @Test @WithMockUser(roles = "ADMIN") void adminHaan() {
        assertThat(mvc.get().uri("/office")).hasStatusOk();
    }
}
```
### Q16.4
```spring file=Dukaan.java
import java.time.*;

class Dukaan {
    private final Clock c;
    Dukaan(Clock c) { this.c = c; }
    boolean khuli() {
        int h = LocalTime.now(c).getHour();
        return h >= 9 && h < 21;
    }
}
```
```spring junit
import static org.junit.jupiter.api.Assertions.assertEquals;
import java.time.*;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

class DukaanTest {
    @ParameterizedTest
    @CsvSource({"08:59,false", "09:00,true", "20:59,true", "21:00,false"})
    void samay(String t, boolean khuli) {
        var ruki = Clock.fixed(Instant.parse("2030-01-01T" + t + ":00Z"),
                               ZoneOffset.UTC);
        assertEquals(khuli, new Dukaan(ruki).khuli());
    }
}
```
### Q16.5
Jab query sirf PostgreSQL mein chalti ho (JSONB, `on conflict`), taale ya migrations jaanchne hon. Test Docker mein asli PostgreSQL chalata hai aur baad mein hata deta hai.
### R4.1
401: token hi nahi bheja. 403: token hai, par student ne admin wala kaam maanga.
### R4.2
Header, data (payload), signature. Pehle do koi bhi padh sakta hai. Signature se badlav pakda jaata hai.
### R4.3
Doosri site tumhare browser se, tumhari cookie ke saath, chupke se request bhejwa de. Jab pehchaan cookie se nahi balki `Authorization` header se ho, tab band kar sakte ho.
### R4.4
`@WebMvcTest`: controllers, advice, filters, JSON. Service aur repo nahi. `@SpringBootTest`: sab kuch.
### R4.5
Asli email: nakli bean do. 5 second sona: `Clock` ya Awaitility lo. Pichhle test ka data: har test apna data khud banaye, warna akela chalane par fail.
### P4
```spring file=Data.java
import jakarta.persistence.*;
import java.time.Instant;
import java.util.*;
import org.springframework.data.jpa.repository.JpaRepository;

@Entity
@Table(name = "app_user")
class AppUser {
    @Id String naam;
    String hash;
    int galat;
    Instant taalaTak;
    protected AppUser() {}
    AppUser(String n, String h) { naam = n; hash = h; }
}

@Entity
class Entry {
    @Id @GeneratedValue Long id;
    String malik;
    String text;
    protected Entry() {}
    Entry(String m, String t) { malik = m; text = t; }
}

interface UserRepo extends JpaRepository<AppUser, String> {}
interface EntryRepo extends JpaRepository<Entry, Long> {
    List<Entry> findByMalik(String malik);
    Optional<Entry> findByIdAndMalik(Long id, String malik);
}
```
```spring file=Guard.java
import javax.crypto.spec.SecretKeySpec;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.*;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.*;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.oauth2.jwt.*;
import org.springframework.security.web.SecurityFilterChain;

@Configuration
class Guard {
    private final SecretKeySpec raaz;
    Guard(@Value("${jwt.raaz}") String s) {
        raaz = new SecretKeySpec(s.getBytes(), "HmacSHA256");
    }
    @Bean SecurityFilterChain niyam(HttpSecurity h) throws Exception {
        return h.csrf(c -> c.disable())
            .authorizeHttpRequests(a -> a
                .requestMatchers("/signup", "/login").permitAll()
                .anyRequest().authenticated())
            .oauth2ResourceServer(o -> o.jwt(Customizer.withDefaults()))
            .build();
    }
    @Bean JwtEncoder encoder() {
        return NimbusJwtEncoder.withSecretKey(raaz).build();
    }
    @Bean JwtDecoder decoder() {
        return NimbusJwtDecoder.withSecretKey(raaz).build();
    }
    @Bean PasswordEncoder bcrypt() { return new BCryptPasswordEncoder(); }
}
```
```properties file=res/application.properties
jwt.raaz=${JWT_RAAZ:yeh-sirf-seekhne-ke-liye-hai-32-akshar}
spring.mvc.problemdetails.enabled=true
```
```spring file=Login.java
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import java.time.*;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

record Form(@NotBlank String naam,
            @NotNull @Size(min = 8, max = 72) String password) {}

@RestController
class Login {
    private final UserRepo users;
    private final PasswordEncoder bcrypt;
    private final JwtEncoder jwt;
    Login(UserRepo u, PasswordEncoder b, JwtEncoder j) {
        users = u;
        bcrypt = b;
        jwt = j;
    }

    @PostMapping("/signup")
    @ResponseStatus(HttpStatus.CREATED)
    void signup(@Valid @RequestBody Form f) {
        if (users.existsById(f.naam()))
            throw new ResponseStatusException(HttpStatus.CONFLICT);
        users.save(new AppUser(f.naam(), bcrypt.encode(f.password())));
    }

    @PostMapping("/login")
    Map<String, String> login(@RequestBody Form f) {
        var ab = Instant.now();
        var u = users.findById(f.naam()).orElseThrow(
            () -> new ResponseStatusException(HttpStatus.UNAUTHORIZED));
        if (u.taalaTak != null && ab.isBefore(u.taalaTak))
            throw new ResponseStatusException(
                HttpStatus.TOO_MANY_REQUESTS, "1 minute ruko");
        if (!bcrypt.matches(f.password(), u.hash)) {
            if (++u.galat >= 3) {
                u.galat = 0;
                u.taalaTak = ab.plusSeconds(60);
            }
            users.save(u);
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED);
        }
        u.galat = 0;
        users.save(u);
        var data = JwtClaimsSet.builder().subject(u.naam).issuedAt(ab)
            .expiresAt(ab.plus(Duration.ofMinutes(15))).build();
        return Map.of("token", jwt.encode(JwtEncoderParameters.from(
            JwsHeader.with(MacAlgorithm.HS256).build(), data))
            .getTokenValue());
    }
}
```
```spring file=DiaryController.java
import java.security.Principal;
import java.util.List;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;

record Naya(String text) {}
record EntryDto(Long id, String text) {}

@RestController
@RequestMapping("/diary")
class DiaryController {
    private final EntryRepo repo;
    DiaryController(EntryRepo r) { repo = r; }

    static EntryDto dto(Entry e) { return new EntryDto(e.id, e.text); }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    EntryDto likho(@RequestBody Naya n, Principal p) {
        return dto(repo.save(new Entry(p.getName(), n.text())));
    }
    @GetMapping
    List<EntryDto> sab(Principal p) {
        return repo.findByMalik(p.getName()).stream()
            .map(DiaryController::dto).toList();
    }
    @GetMapping("/{id}")
    ResponseEntity<EntryDto> ek(@PathVariable Long id, Principal p) {
        return ResponseEntity.of(repo.findByIdAndMalik(id, p.getName())
            .map(DiaryController::dto));
    }
}
```
```try
POST /signup {"naam":"riya","password":"aam12345"}
POST /signup {"naam":"aman","password":"kela12345"}
POST /login {"naam":"riya","password":"aam12345"} | save: riya=token
POST /login {"naam":"aman","password":"kela12345"} | save: aman=token
POST /diary {"text":"Aaj mela dekha"} | Authorization: Bearer {riya}
GET /diary | Authorization: Bearer {riya}
GET /diary/1 | Authorization: Bearer {aman}
POST /login {"naam":"aman","password":"galat"}
POST /login {"naam":"aman","password":"galat"}
POST /login {"naam":"aman","password":"galat"}
POST /login {"naam":"aman","password":"kela12345"}
```
```spring junit
import static org.assertj.core.api.Assertions.assertThat;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.*;
import org.springframework.http.MediaType;
import org.springframework.security.test.context.support.WithMockUser;
import org.springframework.test.web.servlet.assertj.MockMvcTester;
import org.springframework.transaction.annotation.Transactional;

@SpringBootTest
@AutoConfigureMockMvc
@Transactional
class DiaryTest {
    @Autowired MockMvcTester mvc;
    @Autowired EntryRepo repo;
    @Autowired UserRepo users;

    @Test void binaLogin() {
        assertThat(mvc.get().uri("/diary")).hasStatus(401);
    }
    @Test @WithMockUser("riya") void apni() {
        var e = repo.save(new Entry("riya", "x"));
        assertThat(mvc.get().uri("/diary/" + e.id)).hasStatusOk();
    }
    @Test @WithMockUser("aman") void doosreKi() {
        var e = repo.save(new Entry("riya", "x"));
        assertThat(mvc.get().uri("/diary/" + e.id)).hasStatus(404);
    }
    @Test void passwordHash() {
        assertThat(mvc.post().uri("/signup")
            .contentType(MediaType.APPLICATION_JSON)
            .content("{\"naam\":\"om\",\"password\":\"aam12345\"}"))
            .hasStatus(201);
        assertThat(users.findById("om").get().hash).startsWith("$2");
    }
}
```
Taala user ke naam par hai, to koi jaanbujh kar tumhe baahar rakh sakta hai. Asli app mein IP ke hisaab se bhi gino.
