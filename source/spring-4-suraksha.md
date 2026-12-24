# Part 4: Suraksha aur Testing

## 14. Spring Security: gate par guard

### Kahani
Society ka gate. Guard do sawaal poochhta hai: **"Kaun ho?"** (authentication) aur **"Kahan jaane ki ijaazat hai?"** (authorization). Mehmaan garden mein, resident ghar mein, chaabi wala office mein.

### Matlab kya hai
- `starter-security` jodte hi **sab band**. Phir tum darwaze kholte ho.
- **`SecurityFilterChain`** = guard ki rule book.
- **`UserDetailsService`** = users kahan se milenge.
- **`PasswordEncoder`** (BCrypt) = password ka aisa hash jo wapas nahi khulta.
- **401** = pata nahi kaun ho. **403** = pata hai, par ijaazat nahi.

### Code
```spring file=Guard.java
import org.springframework.context.annotation.*;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.method.configuration.*;
import org.springframework.security.config.annotation.web.builders.*;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.core.userdetails.*;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.provisioning.*;
import org.springframework.security.web.SecurityFilterChain;

@Configuration
@EnableMethodSecurity
class Guard {
    @Bean
    SecurityFilterChain niyam(HttpSecurity http) throws Exception {
        return http
            .authorizeHttpRequests(a -> a
                .requestMatchers("/garden").permitAll()
                .requestMatchers("/office/**").hasRole("ADMIN")
                .anyRequest().authenticated())
            .httpBasic(Customizer.withDefaults())
            .sessionManagement(s -> s.sessionCreationPolicy(
                SessionCreationPolicy.STATELESS))
            .csrf(c -> c.disable())
            .build();
    }

    @Bean
    PasswordEncoder encoder() { return new BCryptPasswordEncoder(); }

    @Bean
    UserDetailsService log(PasswordEncoder e) {
        return new InMemoryUserDetailsManager(
            User.withUsername("riya").password(e.encode("aam"))
                .roles("USER").build(),
            User.withUsername("boss").password(e.encode("kela"))
                .roles("ADMIN").build());
    }
}
```

```spring file=Society.java
import java.security.Principal;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

@RestController
class Society {
    @GetMapping("/garden") String garden() { return "Sab aao"; }
    @GetMapping("/ghar") String ghar(Principal p) {
        return "Aao " + p.getName();
    }
    @GetMapping("/office") String office() { return "Boss ka kamra"; }

    @GetMapping("/diary/{kiski}")
    @PreAuthorize("#kiski == authentication.name")
    String diary(@PathVariable String kiski) { return "raaz"; }
}
```

`cml5YTphYW0=` bas `riya:aam` ka Base64 hai, taala nahi. Isliye HTTPS zaroori.

```try
GET /garden
GET /ghar
GET /ghar | Authorization: Basic cml5YTphYW0=
GET /office | Authorization: Basic cml5YTphYW0=
GET /office | Authorization: Basic Ym9zczprZWxh
GET /diary/riya | Authorization: Basic cml5YTphYW0=
GET /diary/aman | Authorization: Basic cml5YTphYW0=
```

### Line by line
- Niyam **upar se neeche** padhe jaate hain. Pehla milne wala jeetta hai, isliye `anyRequest` sabse ant mein.
- `@PreAuthorize` method par guard. Riya sirf apni diary dekh sakti hai, Aman ki par `403`.
- `STATELESS` = server kuch yaad nahi rakhta, har baar pehchaan bhejo.

### Galti mat karna
`csrf.disable()` sirf tab jab browser **cookie se login na** ho (jaise token wali API). Cookie wali website mein band kiya to doosri site user ke naam par button daba degi. Aur password kabhi seedha database mein mat rakho.

### Yaad rakho
Kaun ho = 401. Ijaazat = 403. Sab band, phir zaroorat ke darwaze kholo.

### Practice
Q14.1 `/teacher/**` sirf TEACHER ya ADMIN ke liye.
Q14.2 GET sab ke liye khula, POST sirf login walon ke liye.
Q14.3 Users database se lao: apna `UserDetailsService`.
Q14.4 BCrypt ko do baar chala kar dikhao ki hash alag aata hai, phir bhi match hota hai.
Q14.5 `/files/1` khol kar koi `/files/2` likh de to kya check chahiye? Is hamle ka naam?

## 15. JWT: pehchaan ki parchi

### Kahani
Mela mein ek baar ticket khidki par pehchaan dikhao, haath par **mohar** lag jaati hai. Ab har jhoole par bas mohar dikhao. Mohar nakli nahi ban sakti. Yeh **JWT** hai.

### Matlab kya hai
- JWT = teen tukde: `header.data.signature`.
- **Data chhupa nahi hai**, koi bhi padh sakta hai! Sirf badal nahi sakta.
- `exp` = kab tak chalega. Chhota rakho (15 minute).
- `starter-oauth2-resource-server` token jaanchne ka kaam khud karta hai.

### Code
```spring file=Guard.java
import java.nio.charset.StandardCharsets;
import javax.crypto.SecretKey;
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
    private final SecretKey raaz;
    Guard(@Value("${jwt.raaz}") String s) {
        raaz = new SecretKeySpec(s.getBytes(StandardCharsets.UTF_8),
                                 "HmacSHA256");
    }

    @Bean SecurityFilterChain niyam(HttpSecurity http) throws Exception {
        return http.csrf(c -> c.disable())
            .authorizeHttpRequests(a -> a
                .requestMatchers("/login").permitAll()
                .requestMatchers("/admin").hasAuthority("SCOPE_admin")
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

```spring file=LoginController.java
import java.time.*;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.*;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

record Login(String naam, String password) {}

@RestController
class LoginController {
    private final JwtEncoder encoder;
    private final PasswordEncoder bcrypt;
    private final Map<String, String> users;

    LoginController(JwtEncoder encoder, PasswordEncoder bcrypt) {
        this.encoder = encoder;
        this.bcrypt = bcrypt;
        users = Map.of("riya", bcrypt.encode("aam"));
    }

    @PostMapping("/login")
    Map<String, String> login(@RequestBody Login l) {
        String hash = users.get(l.naam());
        if (hash == null || !bcrypt.matches(l.password(), hash))
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED);
        var ab = Instant.now();
        var data = JwtClaimsSet.builder().subject(l.naam())
            .issuedAt(ab).expiresAt(ab.plus(Duration.ofMinutes(15)))
            .claim("scope", "padho").build();
        var head = JwsHeader.with(MacAlgorithm.HS256).build();
        return Map.of("token", encoder.encode(
            JwtEncoderParameters.from(head, data)).getTokenValue());
    }

    @GetMapping("/main")
    String main(@AuthenticationPrincipal Jwt jwt) {
        return jwt.getSubject() + " ke paas: " + jwt.getClaim("scope");
    }

    @GetMapping("/admin") String admin() { return "boss"; }
}
```

```properties file=res/application.properties
jwt.raaz=${JWT_RAAZ:yeh-sirf-seekhne-ke-liye-hai-32-akshar}
```

```try
POST /login {"naam": "riya", "password": "galat"}
POST /login {"naam": "riya", "password": "aam"} | save: token=token
GET /main
GET /main | Authorization: Bearer {token}
GET /main | Authorization: Bearer {token}x
GET /admin | Authorization: Bearer {token}
```

### Line by line
- Login par hash milaya, token banaya, `sub` mein naam.
- Token na ho ya ek akshar bhi badla ho: `401`.
- `scope: padho` ban gaya `SCOPE_padho`. Admin wala nahi tha, isliye `403`.
- Raaz environment se aata hai. HS256 ke liye kam se kam 32 akshar.

### Galti mat karna
Token mein password ya phone mat daalo. Aur JWT turant **radd nahi** hota: logout ke baad bhi `exp` tak chalta hai. Isliye chhota samay + refresh token. Bade projects mein login khud mat banao, Keycloak, Auth0 ya Cognito jaisi service lo.

### Yaad rakho
JWT = mohar. Padh sakte ho, badal nahi sakte.

### Practice
Q15.1 Token ka beech wala tukda khol kar data padho, bina raaz ke.
Q15.2 `roles` claim se `ROLE_ADMIN` banao (`JwtAuthenticationConverter`).
Q15.3 1 second wala token banao aur khatam hone par kya hota hai dekho. (Spring 60 second ki chhoot deta hai!)
Q15.4 Refresh token ka tareeka shabdon mein samjhao.
Q15.5 Token browser mein kahan rakhein: localStorage ya HttpOnly cookie?

## 16. Testing

### Kahani
Car ki jaanch: pehle **akela brake** (unit test, seconds mein 1000), phir **brake + pahiya** (slice test), phir **poori car sadak par** (integration test, dheema). Zyada chhote, thode bade.

### Matlab kya hai

| Test | Kya chalta hai | Tezi |
|---|---|---|
| Saada JUnit + Mockito | sirf ek class | sabse tez |
| `@WebMvcTest` | controller, JSON, errors | tez |
| `@DataJpaTest` | repository, database | theek |
| `@SpringBootTest` | poori app | dheema |

- **`@MockitoBean`** = Spring ke godaam mein nakli bean rakho.
- **`MockMvcTester`** = bina server ke nakli request.

### Code
```spring file=Phal.java
import jakarta.persistence.*;

@Entity
class Phal {
    @Id @GeneratedValue Long id;
    @Column(unique = true) String naam;
    int rs;
    protected Phal() {}
    Phal(String naam, int rs) { this.naam = naam; this.rs = rs; }
}
```

```spring file=PhalService.java
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Service;

interface PhalRepo extends JpaRepository<Phal, Long> {
    Optional<Phal> findByNaam(String naam);
}

@Service
class PhalService {
    private final PhalRepo repo;
    PhalService(PhalRepo repo) { this.repo = repo; }

    int bill(String naam, int kitne) {
        if (kitne <= 0) throw new IllegalArgumentException("kitne?");
        int rs = repo.findByNaam(naam).orElseThrow().rs * kitne;
        return rs >= 500 ? rs * 90 / 100 : rs;
    }
}
```

```spring file=PhalController.java
import java.util.*;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;

@RestController
class PhalController {
    private final PhalService s;
    PhalController(PhalService s) { this.s = s; }

    @GetMapping("/bill/{naam}/{n}")
    Map<String, Integer> bill(@PathVariable String naam,
                              @PathVariable int n) {
        return Map.of("rs", s.bill(naam, n));
    }

    @ExceptionHandler
    ProblemDetail nahi(NoSuchElementException e) {
        return ProblemDetail.forStatus(HttpStatus.NOT_FOUND);
    }
}
```

**1. Sirf class** (Spring hai hi nahi):

```spring file=PhalServiceTest.java
import static org.assertj.core.api.Assertions.*;
import static org.mockito.Mockito.*;
import java.util.Optional;
import org.junit.jupiter.api.*;

class PhalServiceTest {
    PhalRepo repo = mock(PhalRepo.class);
    PhalService s = new PhalService(repo);

    @Test void badeBillParChhoot() {
        when(repo.findByNaam("aam"))
            .thenReturn(Optional.of(new Phal("aam", 100)));
        assertThat(s.bill("aam", 4)).isEqualTo(400);
        assertThat(s.bill("aam", 5)).isEqualTo(450);
    }
    @Test void zeroNahi() {
        assertThatIllegalArgumentException()
            .isThrownBy(() -> s.bill("aam", 0));
        verifyNoInteractions(repo);
    }
}
```

**2. Sirf controller:**

```spring file=PhalControllerTest.java
import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.when;
import java.util.NoSuchElementException;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.test.context.bean.override.mockito.*;
import org.springframework.test.web.servlet.assertj.MockMvcTester;

@WebMvcTest(PhalController.class)
class PhalControllerTest {
    @Autowired MockMvcTester mvc;
    @MockitoBean PhalService s;

    @Test void json() {
        when(s.bill("aam", 2)).thenReturn(200);
        assertThat(mvc.get().uri("/bill/aam/2")).hasStatusOk()
            .bodyJson().extractingPath("$.rs").isEqualTo(200);
    }
    @Test void nahiMila() {
        when(s.bill("x", 1)).thenThrow(NoSuchElementException.class);
        assertThat(mvc.get().uri("/bill/x/1")).hasStatus(404);
    }
}
```

**3. Sirf database** aur **4. poori app:**

```spring file=PhalRepoTest.java
import static org.assertj.core.api.Assertions.*;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.dao.DataIntegrityViolationException;

@DataJpaTest
class PhalRepoTest {
    @Autowired PhalRepo repo;

    @Test void naamUnique() {
        repo.saveAndFlush(new Phal("aam", 10));
        assertThatExceptionOfType(DataIntegrityViolationException.class)
            .isThrownBy(() -> repo.saveAndFlush(new Phal("aam", 20)));
    }
}
```

```spring junit
import static org.assertj.core.api.Assertions.assertThat;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.*;
import org.springframework.test.web.servlet.assertj.MockMvcTester;
import org.springframework.transaction.annotation.Transactional;

@SpringBootTest
@AutoConfigureMockMvc
@Transactional
class PooriAppTest {
    @Autowired MockMvcTester mvc;
    @Autowired PhalRepo repo;

    @Test void shuruSeAntTak() {
        repo.save(new Phal("kela", 5));
        assertThat(mvc.get().uri("/bill/kela/3")).hasStatusOk()
            .bodyText().isEqualTo("{\"rs\":15}");
    }
}
```

### Line by line
- Service test mein Spring chalu hi nahi hua, isliye sabse tez.
- `@DataJpaTest` aur `@Transactional` test ke baad sab rollback kar dete hain. Agla test saaf.
- Chaar test files, sab ek command se: `./mvnw test`.

### Galti mat karna
Har test ko `@SpringBootTest` mat banao, 500 test 20 minute lenge. Aur H2 par paas hua to PostgreSQL par bhi chalega, zaroori nahi. Asli database ke test ke liye **Testcontainers** (Docker) dekho.

### Yaad rakho
Zyada unit, thode slice, bahut kam poori app.

### Practice
Q16.1 `@CsvSource` se bill ke 4 case.
Q16.2 POST ka `@WebMvcTest`: galat form par 400.
Q16.3 `@WithMockUser` se security wala test: USER ko 403, ADMIN ko 200.
Q16.4 `Clock` ko test mein rok kar "sirf din mein khula" service jaancho.
Q16.5 Testcontainers kab chahiye?

## Revision Test 4

R4.1 401 aur 403 ka farak, ek-ek example.
R4.2 JWT ke teen tukde. Kaunsa padha ja sakta hai?
R4.3 CSRF kya hai aur kab band kar sakte ho?
R4.4 `@WebMvcTest` aur `@SpringBootTest` mein kya load hota hai?
R4.5 Is test mein kya kharaab hai: asli email bhejta hai, 5 second sota hai, pichhle test ke data par chalta hai?

## Project 4: Diary with Login

**Goal:** Sabki apni private diary. JWT login aur tests ke saath.

**Kaise dikhega:**

```text
POST /signup {"naam":"riya","password":"aam12345"}  -> 201
POST /login  -> {"token": "..."}
POST /diary {"text":"Aaj mela dekha"}   -> 201
GET /diary   -> sirf apni entries
GET /diary/1 (aman)                     -> 404
```

**Niyam:**

- Password BCrypt.
- Doosre ki entry par `404`, `403` nahi (warna pata chal jaata hai ki entry hai).
- Kam se kam 4 test.

**Steps:**

1. User aur Entry entity.
2. Security config, signup, login.
3. Diary service jo hamesha malik ke naam se dhoondhe.
4. Tests.

**Extra challenge:** 3 galat password par 1 minute ka taala.
