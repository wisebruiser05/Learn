# Part 2: REST API

## 4. GET: do, dhoondo, chhaanto

### Kahani
Library counter: "Kitaab number 5 do." (path) "Hindi ki kitaabein dikhao, kram se." (query). Counter wala dono samajhta hai.

### Matlab kya hai
- `@RequestMapping("/kitaab")` class par = sabka saanjha pata.
- `@PathVariable` = pate ka hissa: `/kitaab/5`.
- `@RequestParam` = `?` ke baad: `/kitaab?bhasha=hindi`.
- Object lautao, Boot use **JSON** bana deta hai (Jackson).
- `Optional` se `404` aasaan.

### Code
```spring file=KitaabController.java
import java.util.*;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

record Kitaab(int id, String naam, String bhasha) {}

@RestController
@RequestMapping("/kitaab")
class KitaabController {
    private final List<Kitaab> sab = List.of(
        new Kitaab(1, "Godan", "hindi"),
        new Kitaab(2, "Malgudi Days", "english"),
        new Kitaab(3, "Gaban", "hindi"));

    @GetMapping
    List<Kitaab> list(@RequestParam(required = false) String bhasha,
                      @RequestParam(defaultValue = "10") int had) {
        return sab.stream()
            .filter(k -> bhasha == null || k.bhasha().equals(bhasha))
            .limit(had).toList();
    }

    @GetMapping("/{id}")
    ResponseEntity<Kitaab> ek(@PathVariable int id) {
        return ResponseEntity.of(sab.stream()
            .filter(k -> k.id() == id).findFirst());
    }
}
```

```try
GET /kitaab?bhasha=hindi&had=1
GET /kitaab/2
GET /kitaab/99
```

### Line by line
- `required = false` = na do to `null`. `defaultValue` = na do to 10.
- `ResponseEntity.of(Optional)`: mila to `200`, khaali to `404`.
- Record seedha JSON bana. Kuch likhna nahi pada.

### Galti mat karna
Database ki poori class (jisme password bhi ho) seedha mat lautao. Alag record banao jisme sirf dikhane wali cheezein hon (DTO, Chapter 8). Aur list hamesha **had** ke saath do, warna 10 lakh lines chali jayengi.

### Yaad rakho
Path = kaun. Query = kaise.

### Practice
Q4.1 `/kitaab/dhoondo?q=da` naam mein dhoonde, bade-chhote akshar bhool kar.
Q4.2 `sort=naam` par kram se do.
Q4.3 `had` 1 se 50 ke beech hi ho, bahar ho to 50.
Q4.4 `/kitaab/ginti` har bhasha ki ginti de. `/{id}` se takrayega kya?

## 5. POST, PUT, PATCH, DELETE

### Kahani
Dukaan ka register: **naya likho** (POST), **poori line badlo** (PUT), **ek khaana badlo** (PATCH), **line kaato** (DELETE).

### Matlab kya hai

| Kaam | Method | Achha status |
|---|---|---|
| naya | POST | `201` aur `Location` |
| poora badlo | PUT | `200` |
| thoda badlo | PATCH | `200` |
| hatao | DELETE | `204` khaali |

- `@RequestBody` = JSON ko object banao.
- **Idempotent** = do baar bhejo, asar ek baar jaisa. PUT aur DELETE hain, POST nahi.

### Code
```spring file=CheezController.java
import java.net.URI;
import java.util.*;
import java.util.concurrent.ConcurrentSkipListMap;
import java.util.concurrent.atomic.AtomicInteger;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;

record NayiCheez(String naam, int rs) {}
record Cheez(int id, String naam, int rs) {}

@RestController
@RequestMapping("/cheez")
class CheezController {
    private final Map<Integer, Cheez> sab = new ConcurrentSkipListMap<>();
    private final AtomicInteger agla = new AtomicInteger(1);

    @PostMapping
    ResponseEntity<Cheez> jodo(@RequestBody NayiCheez n) {
        var c = new Cheez(agla.getAndIncrement(), n.naam(), n.rs());
        sab.put(c.id(), c);
        return ResponseEntity.created(URI.create("/cheez/" + c.id()))
            .body(c);
    }

    @PutMapping("/{id}")
    ResponseEntity<Cheez> badlo(@PathVariable int id,
                                @RequestBody NayiCheez n) {
        return ResponseEntity.of(Optional.ofNullable(
            sab.computeIfPresent(id,
                (k, v) -> new Cheez(id, n.naam(), n.rs()))));
    }

    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void hatao(@PathVariable int id) { sab.remove(id); }

    @GetMapping
    Collection<Cheez> sab() { return sab.values(); }
}
```

```try
POST /cheez {"naam": "pen", "rs": 10}
PUT /cheez/1 {"naam": "gel pen", "rs": 15}
PUT /cheez/9 {"naam": "x", "rs": 1}
DELETE /cheez/1
GET /cheez
POST /cheez {"naam": "pen", "rs": "das"}
```

### Line by line
- Client `NayiCheez` bhejta hai, `id` nahi. Id server deta hai.
- `created(...)` se `201` aur `Location: /cheez/1` header.
- Kai requests ek saath aati hain, isliye `ConcurrentSkipListMap` aur `AtomicInteger`, saadharan `HashMap` nahi.
- `"das"` number nahi, Boot ne khud `400` diya.

### Galti mat karna
GET se kuch badalna (`/delete?id=5`). Browser aur Google GET link khud kholte rehte hain. Sab delete!

### Yaad rakho
Kriya method mein, naam pate mein: `DELETE /cheez/1`, na ki `/deleteCheez`.

### Practice
Q5.1 PATCH banao: sirf bheji hui cheez badle (`rs` ya `naam`).
Q5.2 DELETE na mili cheez par `404` de.
Q5.3 PUT do baar bhejo aur POST do baar. Kya farak dikha?
Q5.4 `POST /cheez/bahut` ek saath list jode, kitni judi woh bataye.
Q5.5 In pate ko sudharo: `GET /getUser?id=1`, `POST /updateCheez/3`, `GET /cheez/3/delete`.

## 6. Validation: darwaze par jaanch

### Kahani
Mela ke gate par guard: ticket hai? umar theek? jhole mein kuch galat to nahi? **Andar aane se pehle** jaanch, taaki andar shanti rahe.

### Matlab kya hai
`starter-validation` jodo. Phir record par sticker:

| Sticker | Matlab |
|---|---|
| `@NotBlank` | text khaali na ho |
| `@Size(min, max)` | lambai |
| `@Min`, `@Max`, `@Positive` | number ki had |
| `@Email`, `@Pattern` | shakl |
| `@NotNull` | null na ho |
| `@Valid` | andar ke object ko bhi jaancho |

### Code
```spring file=OrderController.java
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import java.util.List;
import org.springframework.web.bind.annotation.*;

record Line(@NotBlank String cheez, @Positive int kitne) {}

record Order(
    @NotBlank @Size(max = 30, message = "naam bahut lamba") String naam,
    @Email String email,
    @NotEmpty List<@Valid Line> lines) {}

@RestController
class OrderController {
    @PostMapping("/order")
    String order(@Valid @RequestBody Order o) {
        return o.naam() + ": " + o.lines().size() + " cheez";
    }

    @GetMapping("/order/{id}")
    String ek(@PathVariable @Min(1) int id) { return "order " + id; }
}
```

```properties file=res/application.properties
spring.web.error.include-message=always
```

```try
POST /order {"naam": "Riya", "lines": [{"cheez": "pen", "kitne": 2}]}
POST /order {"naam": " ", "email": "x", "lines": [{"cheez": "pen", "kitne": 0}]}
GET /order/0
```

### Line by line
- `@Valid` na lagao to sticker **kuch nahi** karte.
- `include-message` se pata chala ki 3 galtiyan hain. Kaunsi? Yeh saaf dikhana agle chapter mein.
- `email` par `@NotBlank` nahi, isliye na do to chalta hai. `null` ko `@Email` maaf karta hai.

### Galti mat karna
Sirf browser ke form par check mat rakho. Koi bhi seedha request bhej sakta hai. Server ki jaanch zaroori. Aur `int` kabhi `null` nahi ho sakta: na bhejo to JSON padhte hi `400`, par kaunsi field, yeh saaf nahi pata chalta. `Integer` + `@NotNull` se saaf sandesh milta hai.

### Yaad rakho
Sticker record par, `@Valid` darwaze par.

### Practice
Q6.1 Signup: naam 2-20, umar 5-100, phone 10 digit, password kam se kam 8.
Q6.2 Apna sticker `@Sheher` banao jo sirf Pune, Delhi, Goa maane.
Q6.3 `@AssertTrue` method se check: `se` tareekh `tak` se pehle ho.
Q6.4 `int umar` na bheja to kya hua? `Integer` ke saath kya?

## 7. Error handling: saaf jawab

### Kahani
Dukaandaar chillaye "ERROR 500 NullPointer!" to grahak bhaag jayega. Achha dukaandaar: "Maaf karna, yeh cheez khatam ho gayi." Error bhi **izzat se**.

### Matlab kya hai
- `@RestControllerAdvice` = poori app ka ek shikayat counter.
- `@ExceptionHandler(X.class)` = X aaye to yeh jawab.
- **`ProblemDetail`** = error ka duniya bhar ka tay dhaancha (RFC 9457): `status`, `title`, `detail`.

### Code
```spring file=Errors.java
import java.util.*;
import org.springframework.http.*;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.*;

class NahiMila extends RuntimeException {
    NahiMila(String kya) { super(kya + " nahi mila"); }
}

@RestControllerAdvice
class Errors {
    @ExceptionHandler
    ProblemDetail nahiMila(NahiMila e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.NOT_FOUND,
                                                e.getMessage());
    }

    @ExceptionHandler
    ProblemDetail galat(MethodArgumentNotValidException e) {
        var p = ProblemDetail.forStatus(HttpStatus.BAD_REQUEST);
        p.setTitle("Form mein galti");
        var m = new TreeMap<String, String>();
        e.getBindingResult().getFieldErrors()
            .forEach(f -> m.put(f.getField(), f.getDefaultMessage()));
        p.setProperty("galtiyan", m);
        return p;
    }

    @ExceptionHandler
    ProblemDetail anjaan(Exception e) {
        IO.println("LOG " + e);             // asli wajah sirf log mein
        return ProblemDetail.forStatusAndDetail(
            HttpStatus.INTERNAL_SERVER_ERROR, "Hamari galti. Phir aana.");
    }
}
```

```spring file=PhalController.java
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import org.springframework.web.bind.annotation.*;

record Phal(@NotBlank(message = "naam do") String naam,
            @Positive(message = "zero se bada") int rs) {}

@RestController
class PhalController {
    @GetMapping("/phal/{id}")
    String ek(@PathVariable int id) {
        if (id == 0) throw new IllegalStateException("db password galat");
        throw new NahiMila("Phal " + id);
    }

    @PostMapping("/phal")
    Phal jodo(@Valid @RequestBody Phal p) { return p; }
}
```

```try
GET /phal/7
POST /phal {"naam": "", "rs": -5}
GET /phal/0
```

### Line by line
- Controller mein koi `try` nahi. Bas `throw`, baaki counter sambhalega.
- `setProperty` se apni cheezein jodi: kaunsi field, kya galti.
- Aakhri wale mein asli wajah "db password galat" sirf **server ki screen** par gayi, user ko nahi.

### Galti mat karna
`Exception` wala handler sab kuch nigal leta hai, Spring ki apni `404`/`405` bhi `500` ban jaati hain. Asli app mein class ko `ResponseEntityExceptionHandler` ka bachcha banao, woh Spring wali errors sahi status ke saath sambhalta hai.

### Yaad rakho
throw karo, counter jawab dega. Andar ki baat andar.

### Practice
Q7.1 `StockKhatam` exception par `409` do, `bacha` property ke saath.
Q7.2 Galat JSON (`{naam:`) par saaf sandesh do (`HttpMessageNotReadableException`).
Q7.3 `ResponseEntityExceptionHandler` se dikhao ki anjaan pate par ab `404` aata hai.
Q7.4 `@ResponseStatus` seedha exception class par lagana kab theek hai?

## 8. Parat (layers), DTO aur Filter

### Kahani
Restaurant: **waiter** order leta hai, **chef** banata hai, **store wala** saamaan rakhta hai. Waiter khud khaana banane lage to gadbad. Aur gate par **guard** har aane-jaane wale ko register mein likhta hai.

### Matlab kya hai

| Parat | Kaam |
|---|---|
| Controller | HTTP samjho, jawab do |
| Service | asli niyam |
| Repository | data rakho, lao |

- **DTO** = dikhane/lene wala alag record.
- **Filter** = har request se pehle aur baad chalne wala guard.

### Code
```spring file=User.java
class User {
    final int id;
    final String naam;
    final String password;
    User(int id, String naam, String password) {
        this.id = id;
        this.naam = naam;
        this.password = password;
    }
}
```

```spring file=UserRepo.java
import java.util.*;
import org.springframework.stereotype.Repository;

@Repository
class UserRepo {
    private final Map<Integer, User> sab = new HashMap<>();
    synchronized User save(String naam, String password) {
        var u = new User(sab.size() + 1, naam, password);
        sab.put(u.id, u);
        return u;
    }
    synchronized boolean hai(String naam) {
        return sab.values().stream().anyMatch(u -> u.naam.equals(naam));
    }
}
```

```spring file=UserService.java
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

@Service
class UserService {
    private final UserRepo repo;
    UserService(UserRepo repo) { this.repo = repo; }

    User banao(String naam, String password) {
        if (repo.hai(naam))
            throw new ResponseStatusException(HttpStatus.CONFLICT);
        return repo.save(naam, password);
    }
}
```

```spring file=UserController.java
import org.springframework.web.bind.annotation.*;

record NayaUser(String naam, String password) {}
record UserDto(int id, String naam) {
    static UserDto se(User u) { return new UserDto(u.id, u.naam); }
}

@RestController
class UserController {
    private final UserService service;
    UserController(UserService service) { this.service = service; }

    @PostMapping("/user")
    UserDto banao(@RequestBody NayaUser n) {
        return UserDto.se(service.banao(n.naam(), n.password()));
    }
}
```

```spring file=GateRegister.java
import jakarta.servlet.*;
import jakarta.servlet.http.*;
import java.io.IOException;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
class GateRegister extends OncePerRequestFilter {
    protected void doFilterInternal(HttpServletRequest q,
            HttpServletResponse r, FilterChain aage)
            throws ServletException, IOException {
        r.setHeader("X-App", "dukaan");
        aage.doFilter(q, r);
        IO.println("LOG " + q.getMethod() + " " + q.getRequestURI()
                   + " " + r.getStatus());
    }
}
```

```try
POST /user {"naam": "riya", "password": "aam123"}
POST /user {"naam": "riya", "password": "x"}
```

### Line by line
- Jawab mein password nahi, kyunki `UserDto` mein hai hi nahi.
- Service ko HTTP ke JSON ka pata nahi, controller ko storage ka nahi.
- `aage.doFilter` = "andar jaane do". Uske baad ka code jawab ban jaane ke baad chala.

### Galti mat karna
Filter mein `aage.doFilter` bhool gaye to request wahin atki, khaali jawab jayega. Aur controller mein repository seedha mat bulao, niyam bikhar jaate hain.

### Yaad rakho
Waiter, chef, store. Guard gate par.

### Practice
Q8.1 Filter jo har request ko id de (`X-Request-Id`), client ne di ho to wahi.
Q8.2 Filter: `X-Key: raaz` na ho to `401`.
Q8.3 Service ko bina Spring ke test kaise karoge? Code likho.
Q8.4 Yeh kaam kis parat ka hai: umar 18 check, JSON padhna, SQL, email bhejna, status code?

## Revision Test 2

R2.1 Sahi status batao: naya bana, form galat, login nahi, ijaazat nahi, nahi mila, pehle se hai, server toota.
R2.2 PUT aur PATCH mein farak ek example se.
R2.3 DTO ke 3 fayde.
R2.4 Validation controller mein aur niyam service mein. Dono ka ek-ek example.
R2.5 `/temp?c=37` banao jo Fahrenheit de, -273 se kam par `400` ProblemDetail.

## Project 2: Todo API

**Goal:** Poori todo API: layers, validation, saaf errors. Abhi memory mein.

**Kaise dikhega:**

```text
POST /todo {"kaam":"doodh lao"}   -> 201
PATCH /todo/1 {"hoGaya":true}     -> 200
GET /todo?hoGaya=false            -> 200 []
POST /todo {"kaam":""}            -> 400 galtiyan: kaam
GET /todo/9                       -> 404 Todo 9 nahi mila
```

**Niyam:**

- Controller, service, repo alag.
- `kaam` 1 se 100 akshar.
- Errors sab `ProblemDetail`.
- Ek user 5 se zyada adhoore kaam na rakhe, `409`.

**Steps:**

1. Record aur repo.
2. Service aur niyam.
3. Controller aur DTO.
4. Error counter.

**Extra challenge:** `DELETE /todo/pura` saare ho chuke kaam hataye aur ginti bataye.
