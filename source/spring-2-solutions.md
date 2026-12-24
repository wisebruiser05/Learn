### Q4.1
```spring
import java.util.*;
import org.springframework.web.bind.annotation.*;

@RestController
class Dhoondo {
    private final List<String> sab = List.of("Godan", "Malgudi Days",
                                             "Gaban");
    @GetMapping("/kitaab/dhoondo")
    List<String> dhoondo(@RequestParam String q) {
        String chhota = q.toLowerCase();
        return sab.stream()
            .filter(k -> k.toLowerCase().contains(chhota)).toList();
    }
}
```
```try
GET /kitaab/dhoondo?q=DA
```
### Q4.2
```spring
import java.util.*;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

record Kitaab(int id, String naam) {}

@RestController
class Kram {
    private final List<Kitaab> sab = List.of(new Kitaab(1, "Godan"),
                                             new Kitaab(2, "Gaban"));
    @GetMapping("/kitaab")
    List<Kitaab> list(@RequestParam(defaultValue = "id") String sort) {
        Comparator<Kitaab> c = switch (sort) {
            case "id" -> Comparator.comparing(Kitaab::id);
            case "naam" -> Comparator.comparing(Kitaab::naam);
            default -> throw new ResponseStatusException(
                HttpStatus.BAD_REQUEST);
        };
        return sab.stream().sorted(c).toList();
    }
}
```
```try
GET /kitaab?sort=naam
```
Sirf tay naam maano. User ka text seedha SQL ke `order by` mein kabhi nahi.
### Q4.3
```spring
import org.springframework.web.bind.annotation.*;

@RestController
class Had {
    @GetMapping("/had")
    int had(@RequestParam(defaultValue = "10") int had) {
        return Math.clamp(had, 1, 50);
    }
}
```
```try
GET /had?had=900
GET /had?had=-3
```
Yahan neeche wali galti 1 ban gayi. "Bahar to 50" bilkul waisa chahiye to: `had < 1 || had > 50 ? 50 : had`.
### Q4.4
```spring
import java.util.*;
import java.util.stream.Collectors;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/kitaab")
class Ginti {
    private final List<String> bhasha = List.of("hindi", "english",
                                                "hindi");
    @GetMapping("/ginti")
    Map<String, Long> ginti() {
        return bhasha.stream().collect(Collectors.groupingBy(
            b -> b, TreeMap::new, Collectors.counting()));
    }
    @GetMapping("/{id}")
    String ek(@PathVariable int id) { return "#" + id; }
}
```
```try
GET /kitaab/ginti
GET /kitaab/5
```
Nahi takrata: Spring **zyada saaf** pate ko pehle chunta hai, likhne ka kram chahe jo ho.
### Q5.1
```spring
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

record Cheez(int id, String naam, int rs) {}
record Thoda(String naam, Integer rs) {}

@RestController
class CheezController {
    private final Map<Integer, Cheez> sab = new ConcurrentHashMap<>(
        Map.of(1, new Cheez(1, "pen", 10)));

    @PatchMapping("/cheez/{id}")
    ResponseEntity<Cheez> thoda(@PathVariable int id,
                                @RequestBody Thoda t) {
        return ResponseEntity.of(Optional.ofNullable(
            sab.computeIfPresent(id, (k, c) -> new Cheez(id,
                t.naam() != null ? t.naam() : c.naam(),
                t.rs() != null ? t.rs() : c.rs()))));
    }
}
```
```try
PATCH /cheez/1 {"rs": 12}
```
`Integer` isliye taaki "nahi bheja" (`null`) pata chale.
### Q5.2
```spring
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
class Hatao {
    private final Map<Integer, String> sab =
        new ConcurrentHashMap<>(Map.of(1, "pen"));

    @DeleteMapping("/cheez/{id}")
    ResponseEntity<Void> hatao(@PathVariable int id) {
        return sab.remove(id) == null
            ? ResponseEntity.notFound().build()
            : ResponseEntity.noContent().build();
    }
}
```
```try
DELETE /cheez/1
DELETE /cheez/1
```
### Q5.3
PUT do baar: cheez wahi rahi, ek hi. POST do baar: do cheezein bani, id 1 aur 2. Isliye PUT idempotent hai.
### Q5.4
```spring
import java.util.*;
import org.springframework.web.bind.annotation.*;

record NayiCheez(String naam, int rs) {}

@RestController
class Bahut {
    private final List<NayiCheez> sab =
        Collections.synchronizedList(new ArrayList<>());

    @PostMapping("/cheez/bahut")
    Map<String, Integer> jodo(@RequestBody List<NayiCheez> l) {
        sab.addAll(l);
        return Map.of("judi", l.size());
    }
}
```
```try
POST /cheez/bahut [{"naam": "pen", "rs": 10}, {"naam": "copy", "rs": 40}]
```
### Q5.5
`GET /users/1`, `PUT /cheez/3` (ya PATCH), `DELETE /cheez/3`.
### Q6.1
```spring
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;

record Signup(@NotBlank @Size(min = 2, max = 20) String naam,
              @Min(5) @Max(100) int umar,
              @NotNull @Pattern(regexp = "\\d{10}") String phone,
              @NotNull @Size(min = 8) String password) {}

@RestController
class SignupController {
    @PostMapping("/signup")
    @ResponseStatus(HttpStatus.CREATED)
    String signup(@Valid @RequestBody Signup s) { return s.naam(); }
}
```
```try
POST /signup {"naam":"Riya","umar":11,"phone":"9876543210","password":"aam12345"}
POST /signup {"naam":"R","umar":3,"phone":"98","password":"x"}
```
`@Pattern` aur `@Size` `null` ko chhod dete hain, isliye `@NotNull` bhi.
### Q6.2
```spring file=Sheher.java
import jakarta.validation.*;
import java.lang.annotation.*;
import java.util.Set;

@Target({ElementType.FIELD, ElementType.PARAMETER})
@Retention(RetentionPolicy.RUNTIME)
@Constraint(validatedBy = SheherJaanch.class)
@interface Sheher {
    String message() default "sirf Pune, Delhi, Goa";
    Class<?>[] groups() default {};
    Class<? extends Payload>[] payload() default {};
}

class SheherJaanch implements ConstraintValidator<Sheher, String> {
    public boolean isValid(String s, ConstraintValidatorContext c) {
        return s == null || Set.of("Pune", "Delhi", "Goa").contains(s);
    }
}
```
```spring
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.*;

record Pata(@Sheher String sheher) {}

@RestController
class PataController {
    @PostMapping("/pata") String p(@Valid @RequestBody Pata p) {
        return "theek";
    }
}
```
```try
POST /pata {"sheher": "Goa"}
POST /pata {"sheher": "Mars"}
```
### Q6.3
```spring
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import java.time.LocalDate;
import org.springframework.web.bind.annotation.*;

record Chhutti(@NotNull LocalDate se, @NotNull LocalDate tak) {
    @AssertTrue(message = "se pehle, tak baad mein")
    boolean isKramTheek() {
        return se == null || tak == null || se.isBefore(tak);
    }
}

@RestController
class ChhuttiController {
    @PostMapping("/chhutti")
    String c(@Valid @RequestBody Chhutti c) { return "mazze karo"; }
}
```
```try
POST /chhutti {"se": "2027-01-01", "tak": "2027-01-05"}
POST /chhutti {"se": "2027-01-05", "tak": "2027-01-01"}
```
### Q6.4
Dono chala kar dekho:
```spring
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotNull;
import org.springframework.web.bind.annotation.*;

record A(int umar) {}
record B(@NotNull Integer umar) {}

@RestController
class Umar {
    @PostMapping("/a") int a(@Valid @RequestBody A a) { return a.umar(); }
    @PostMapping("/b") int b(@Valid @RequestBody B b) { return b.umar(); }
}
```
```try
POST /a {}
POST /b {}
```
Dono `400`, par wajah alag. `int` mein JSON padhna hi fail (Boot 4 ka Jackson 3 khaali ko `int` mein nahi daalta; purane Boot mein chupchaap 0 ban jaata tha!). `Integer` + `@NotNull` mein validation fail, to Chapter 7 ka counter field ka naam bata sakta hai.
### Q7.1
```spring
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;

class StockKhatam extends RuntimeException {
    final int bacha;
    StockKhatam(int b) { super("Itna stock nahi"); bacha = b; }
}

@RestControllerAdvice
class Errors {
    @ExceptionHandler
    ProblemDetail stock(StockKhatam e) {
        var p = ProblemDetail.forStatusAndDetail(HttpStatus.CONFLICT,
                                                 e.getMessage());
        p.setProperty("bacha", e.bacha);
        return p;
    }
}

@RestController
class Kharido {
    @PostMapping("/kharido/{n}") String k(@PathVariable int n) {
        if (n > 3) throw new StockKhatam(3);
        return "lo";
    }
}
```
```try
POST /kharido/5
```
### Q7.2
```spring
import java.util.Map;
import org.springframework.http.*;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.annotation.*;

@RestControllerAdvice
class Errors {
    @ExceptionHandler
    ProblemDetail json(HttpMessageNotReadableException e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST,
            "JSON galat hai. Quote aur bracket dekho.");
    }
}

@RestController
class C {
    @PostMapping("/x") Map<String, Object> x(
        @RequestBody Map<String, Object> m) { return m; }
}
```
```try
POST /x {naam:
```
### Q7.3
```spring
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.method.annotation.*;

@RestControllerAdvice
class Errors extends ResponseEntityExceptionHandler {
    @ExceptionHandler
    ProblemDetail anjaan(RuntimeException e) {
        return ProblemDetail.forStatusAndDetail(
            HttpStatus.INTERNAL_SERVER_ERROR, "Hamari galti");
    }
}

@RestController
class C {
    @GetMapping("/toota") String t() { throw new RuntimeException("x"); }
}
```
```try
GET /kahin-nahi
GET /toota
POST /toota
```
### Q7.4
Jab exception ka hamesha ek hi status ho aur koi extra data nahi dena: `@ResponseStatus(HttpStatus.NOT_FOUND) class NahiMila ...`. Baaki ke liye advice, taaki sab errors ek jaise dikhein.
### Q8.1
```spring file=IdFilter.java
import jakarta.servlet.*;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.util.*;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
class IdFilter extends OncePerRequestFilter {
    protected void doFilterInternal(HttpServletRequest q,
            HttpServletResponse r, FilterChain aage)
            throws ServletException, IOException {
        String id = q.getHeader("X-Request-Id");
        if (id == null || !id.matches("[\\w-]{1,40}"))
            id = UUID.randomUUID().toString();
        r.setHeader("X-Request-Id", id);
        q.setAttribute("id", id);
        aage.doFilter(q, r);
    }
}
```
```spring
import org.springframework.web.bind.annotation.*;

@RestController
class C {
    @GetMapping("/") String i(@RequestAttribute String id) {
        return id.length() + " akshar";
    }
}
```
```try
GET /
GET / | X-Request-Id: abc
```
Client ki id par bhi shakl ki jaanch, warna log mein kachra likhwa dega.
### Q8.2
```spring file=KeyFilter.java
import jakarta.servlet.*;
import jakarta.servlet.http.*;
import java.io.IOException;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
class KeyFilter extends OncePerRequestFilter {
    protected void doFilterInternal(HttpServletRequest q,
            HttpServletResponse r, FilterChain aage)
            throws ServletException, IOException {
        if ("raaz".equals(q.getHeader("X-Key"))) aage.doFilter(q, r);
        else r.setStatus(401);
    }
}
```
```spring
import org.springframework.web.bind.annotation.*;

@RestController
class C { @GetMapping("/") String i() { return "andar"; } }
```
```try
GET /
GET / | X-Key: raaz
```
### Q8.3
```spring file=UserService.java
import java.util.*;

interface UserRepo { boolean hai(String naam); void save(String naam); }

class UserService {
    private final UserRepo repo;
    UserService(UserRepo r) { repo = r; }
    boolean banao(String naam) {
        if (repo.hai(naam)) return false;
        repo.save(naam);
        return true;
    }
}
```
```spring junit
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;
import org.junit.jupiter.api.Test;

class UserServiceTest {
    @Test void doBaarNahi() {
        var set = new HashSet<String>();
        var s = new UserService(new UserRepo() {
            public boolean hai(String n) { return set.contains(n); }
            public void save(String n) { set.add(n); }
        });
        assertTrue(s.banao("riya"));
        assertFalse(s.banao("riya"));
    }
}
```
### Q8.4
Umar 18: service (asli niyam). JSON padhna: controller. SQL: repository. Email: service ek `EmailSender` ko bolti hai. Status code: controller ya error counter.
### R2.1
201, 400, 401, 403, 404, 409, 500.
### R2.2
User `{naam, phone}`. PUT mein sirf `{naam}` bheja to phone gaya (poori jagah badli). PATCH mein phone waisa hi raha.
### R2.3
Password jaise raaz nahi nikalte; database badla to API nahi tooti; client ko sirf zaroori cheez, chhota jawab.
### R2.4
Controller: "email ki shakl theek hai". Service: "yeh email pehle se registered hai" (iske liye data dekhna padta hai).
### R2.5
```properties file=res/application.properties
spring.mvc.problemdetails.enabled=true
```
```spring
import java.util.Map;
import org.springframework.http.*;
import org.springframework.web.*;
import org.springframework.web.bind.annotation.*;

@RestController
class Temp {
    @GetMapping("/temp")
    Map<String, Double> temp(@RequestParam double c) {
        if (c < -273.15)
            throw new ErrorResponseException(HttpStatus.BAD_REQUEST,
                ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST,
                    "Itni thand hoti hi nahi"), null);
        return Map.of("f", c * 9 / 5 + 32);
    }
}
```
```try
GET /temp?c=37
GET /temp?c=-300
```
### P2
```spring file=TodoRepo.java
import java.util.*;
import org.springframework.stereotype.Repository;

record Todo(int id, String kaam, boolean hoGaya) {}

@Repository
class TodoRepo {
    private final Map<Integer, Todo> sab = new TreeMap<>();
    private int agla = 1;

    synchronized Todo jodo(String kaam) {
        var t = new Todo(agla++, kaam, false);
        sab.put(t.id(), t);
        return t;
    }
    synchronized List<Todo> sab() { return List.copyOf(sab.values()); }
    synchronized Optional<Todo> badlo(int id, String kaam, Boolean ho) {
        return Optional.ofNullable(sab.computeIfPresent(id, (k, t) ->
            new Todo(id, kaam != null ? kaam : t.kaam(),
                     ho != null ? ho : t.hoGaya())));
    }
    synchronized int hataoPura() {
        int n = sab.size();
        sab.values().removeIf(Todo::hoGaya);
        return n - sab.size();
    }
}
```
```spring file=TodoService.java
import java.util.List;
import org.springframework.stereotype.Service;

class NahiMila extends RuntimeException {
    NahiMila(int id) { super("Todo " + id + " nahi mila"); }
}
class Bahut extends RuntimeException {
    Bahut() { super("Pehle 5 kaam poore karo"); }
}

@Service
class TodoService {
    private final TodoRepo repo;
    TodoService(TodoRepo repo) { this.repo = repo; }

    synchronized Todo jodo(String kaam) {      // gino aur jodo ek saath
        if (list(false).size() >= 5) throw new Bahut();
        return repo.jodo(kaam);
    }
    List<Todo> list(Boolean ho) {
        return repo.sab().stream()
            .filter(t -> ho == null || t.hoGaya() == ho).toList();
    }
    Todo ek(int id) {
        return repo.sab().stream().filter(t -> t.id() == id)
            .findFirst().orElseThrow(() -> new NahiMila(id));
    }
    Todo badlo(int id, String kaam, Boolean ho) {
        return repo.badlo(id, kaam, ho)
            .orElseThrow(() -> new NahiMila(id));
    }
    int hataoPura() { return repo.hataoPura(); }
}
```
```spring file=TodoController.java
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import java.net.URI;
import java.util.*;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

record Naya(@NotBlank @Size(max = 100) String kaam) {}
record Badlav(@Size(min = 1, max = 100) String kaam, Boolean hoGaya) {}

@RestController
@RequestMapping("/todo")
class TodoController {
    private final TodoService s;
    TodoController(TodoService s) { this.s = s; }

    @PostMapping
    ResponseEntity<Todo> jodo(@Valid @RequestBody Naya n) {
        var t = s.jodo(n.kaam());
        return ResponseEntity.created(URI.create("/todo/" + t.id()))
            .body(t);
    }
    @GetMapping
    List<Todo> list(@RequestParam(required = false) Boolean hoGaya) {
        return s.list(hoGaya);
    }
    @GetMapping("/{id}")
    Todo ek(@PathVariable int id) { return s.ek(id); }

    @PatchMapping("/{id}")
    Todo badlo(@PathVariable int id, @Valid @RequestBody Badlav b) {
        return s.badlo(id, b.kaam(), b.hoGaya());
    }
    @DeleteMapping("/pura")
    Map<String, Integer> pura() {
        return Map.of("hataye", s.hataoPura());
    }
}
```
```spring
import java.util.*;
import org.springframework.http.*;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.*;

@RestControllerAdvice
class Errors {
    @ExceptionHandler
    ProblemDetail nahi(NahiMila e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.NOT_FOUND,
                                                e.getMessage());
    }
    @ExceptionHandler
    ProblemDetail bahut(Bahut e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.CONFLICT,
                                                e.getMessage());
    }
    @ExceptionHandler
    ProblemDetail form(MethodArgumentNotValidException e) {
        var p = ProblemDetail.forStatus(HttpStatus.BAD_REQUEST);
        var m = new TreeMap<String, String>();
        e.getBindingResult().getFieldErrors()
            .forEach(f -> m.put(f.getField(), f.getDefaultMessage()));
        p.setProperty("galtiyan", m);
        return p;
    }
}
```
```try
POST /todo {"kaam":"doodh lao"}
PATCH /todo/1 {"hoGaya":true}
GET /todo?hoGaya=false
POST /todo {"kaam":""}
GET /todo/9
DELETE /todo/pura
```
