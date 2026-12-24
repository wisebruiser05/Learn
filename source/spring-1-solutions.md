### Q1.1
```spring
import org.springframework.web.bind.annotation.*;

@RestController
class Guna {
    @GetMapping("/guna/{a}/{b}")
    int guna(@PathVariable int a, @PathVariable int b) { return a * b; }
}
```
```try
GET /guna/6/7
```
### Q1.2
```spring
import org.springframework.web.bind.annotation.*;

@RestController
class Namaste {
    @GetMapping("/namaste/{naam}")
    String hi(@PathVariable String naam) {
        return "Namaste " + naam + "!";
    }
}
```
```try
GET /namaste/Riya
```
### Q1.3
Spring = saara saamaan, par jodna tumhe hai. Spring Boot = wahi saamaan, pehle se juda hua ghar: server andar, settings taiyaar. Boot Spring ke **upar** hai, uski jagah nahi.
### Q1.4
```spring
import org.springframework.web.bind.annotation.*;

@RestController
class Ulta {
    @GetMapping("/ulta/{shabd}")
    String ulta(@PathVariable String shabd) {
        return new StringBuilder(shabd).reverse().toString();
    }
}
```
```try
GET /ulta/chai
```
### Q2.1
```spring file=Sandesh.java
import org.springframework.stereotype.Component;

interface SandeshService { String bhejo(String s); }

@Component("sms")
class Sms implements SandeshService {
    public String bhejo(String s) { return "SMS: " + s; }
}

@Component("email")
class Email implements SandeshService {
    public String bhejo(String s) { return "Email: " + s; }
}
```
```spring app
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final SandeshService s;
    Dekho(@Qualifier("email") SandeshService s) { this.s = s; }
    public void run(String... a) { IO.println(s.bhejo("hi")); }
}
```
### Q2.2
```spring file=Sandesh.java
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;

interface SandeshService { void bhejo(String s); }

@Component @Order(1)
class Sms implements SandeshService {
    public void bhejo(String s) { IO.println("SMS: " + s); }
}

@Component @Order(2)
class Email implements SandeshService {
    public void bhejo(String s) { IO.println("Email: " + s); }
}
```
```spring app
import java.util.List;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class SabKo implements CommandLineRunner {
    private final List<SandeshService> sab;
    SabKo(List<SandeshService> sab) { this.sab = sab; }
    public void run(String... a) {
        sab.forEach(s -> s.bhejo("Chhutti!"));
    }
}
```
`@Order` se list ka kram tay hua.
### Q2.3
```spring
import org.springframework.web.bind.annotation.*;

@RestController
class Ginti {
    private int n;
    @GetMapping("/") int aao() { return ++n; }
}
```
```try
GET /
GET /
```
Sab users ek hi `n` baant rahe hain. Khatra: ek saath requests mein race (`AtomicInteger` lo), aur agar yahan user ka data rakha to doosre ko dikh jayega.
### Q2.4
Class tumhari hai: `@Component` (ya `@Service`). Class library ki hai, ya banate waqt settings chahiye: `@Bean` method.
### Q2.5
```spring file=BillService.java
import org.springframework.stereotype.Service;

interface Discount { int lagao(int rs); }

@Service
class BillService {
    private final Discount d;
    BillService(Discount d) { this.d = d; }
    int bill(int rs) { return d.lagao(rs); }
}
```
```spring junit
import static org.junit.jupiter.api.Assertions.assertEquals;
import org.junit.jupiter.api.Test;

class BillTest {
    @Test void aadha() {
        assertEquals(50, new BillService(rs -> rs / 2).bill(100));
    }
}
```
Spring chalu hi nahi hua. Nakli discount constructor se diya, bas.
### Q3.1
```properties file=res/application.properties
mail.host=smtp.example.com
mail.port=587
mail.ssl=true
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.boot.context.properties.*;
import org.springframework.stereotype.Component;

@ConfigurationProperties("mail")
record Mail(String host, int port, boolean ssl) {}

@Component
@EnableConfigurationProperties(Mail.class)
class Dekho implements CommandLineRunner {
    private final Mail m;
    Dekho(Mail m) { this.m = m; }
    public void run(String... a) { IO.println(m); }
}
```
### Q3.2
```properties file=res/application.properties
spring.profiles.active=prod
```
```spring file=Discounts.java
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

interface Discount { int lagao(int rs); }

@Component @Profile("!prod")
class Muft implements Discount { public int lagao(int rs) { return 0; } }

@Component @Profile("prod")
class Das implements Discount {
    public int lagao(int rs) { return rs * 90 / 100; }
}
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final Discount d;
    Dekho(Discount d) { this.d = d; }
    public void run(String... a) { IO.println(d.lagao(100)); }
}
```
### Q3.3
Record par `@Validated` aur field par sticker (`starter-validation` chahiye):
```properties file=res/application.properties
dukaan.had=-5
```
```spring fail
import jakarta.validation.constraints.Min;
import org.springframework.boot.context.properties.*;
import org.springframework.context.annotation.Configuration;
import org.springframework.validation.annotation.Validated;

@Validated
@ConfigurationProperties("dukaan")
record DukaanConfig(@Min(1) int had) {}

@Configuration
@EnableConfigurationProperties(DukaanConfig.class)
class Settings {}
```
Shuru mein hi rukna achha hai. Raat 2 baje pata chalne se behtar.
### Q3.4
Command line: **7**. Phir environment, phir file.
### R1.1
Bean: Spring ka banaya object. Container: beans ka godaam. DI: constructor mein maango, godaam se mil jaata hai.
### R1.2
Teen kaam: is package ke neeche components dhoondna, auto-configuration chalu karna, aur khud ek `@Configuration` class hona.
### R1.3
Field `final` ho sakti hai, bina Spring ke `new` se test ho jaata hai, aur zyada dependencies hon to lamba constructor khud chillata hai.
### R1.4
1. Class `App` ke package se bahar. 2. `@RestController` bhool gaye. 3. Pata ya method galat (class par `@RequestMapping` ka hissa jodna bhool gaye).
### R1.5
```spring
import java.time.*;
import org.springframework.context.annotation.*;
import org.springframework.web.bind.annotation.*;

@Configuration
class Settings {
    // sach mein: Clock.systemDefaultZone()
    @Bean Clock ghadi() {
        return Clock.fixed(Instant.parse("2030-01-01T00:00:00Z"),
                           ZoneOffset.UTC);
    }
}

@RestController
class Samay {
    private final Clock c;
    Samay(Clock c) { this.c = c; }
    @GetMapping("/time") int saal() { return Year.now(c).getValue(); }
}
```
```try
GET /time
```
Bean hai to test mein ghadi rok sakte ho, jaise yahan 2030 par roki.
### P1
```properties file=res/application.properties
quote.tareeka=baari
quote.sab=Roz thoda padho,Galti se seekho,Poochhne mein sharm nahi
```
```spring file=Chuno.java
import java.util.concurrent.atomic.AtomicInteger;
import org.springframework.boot.autoconfigure.condition.*;
import org.springframework.stereotype.Component;

interface Chuno { int agla(int kul); }

@Component
@ConditionalOnProperty(name = "quote.tareeka", havingValue = "baari")
class Baari implements Chuno {
    private final AtomicInteger n = new AtomicInteger();
    public int agla(int kul) {                      // extra: atoot kadam
        return n.getAndUpdate(x -> (x + 1) % kul);
    }
}

@Component
@ConditionalOnProperty(name = "quote.tareeka", havingValue = "pehla")
class Pehla implements Chuno {
    public int agla(int kul) { return 0; }
}
```
```spring file=QuoteService.java
import java.util.List;
import org.springframework.boot.context.properties.*;
import org.springframework.stereotype.Service;

@ConfigurationProperties("quote")
record QuoteConfig(String tareeka, List<String> sab) {}

record Quote(String text, int number) {}

@Service
@EnableConfigurationProperties(QuoteConfig.class)
class QuoteService {
    private final QuoteConfig config;
    private final Chuno chuno;
    QuoteService(QuoteConfig config, Chuno chuno) {
        this.config = config;
        this.chuno = chuno;
    }
    Quote ek() {
        int i = chuno.agla(config.sab().size());
        return new Quote(config.sab().get(i), i + 1);
    }
    int kitne() { return config.sab().size(); }
}
```
```spring
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/quote")
class QuoteController {
    private final QuoteService s;
    QuoteController(QuoteService s) { this.s = s; }
    @GetMapping Quote ek() { return s.ek(); }
    @GetMapping("/sab") int sab() { return s.kitne(); }
}
```
```try
GET /quote
GET /quote
GET /quote/sab
```
Extra: 100 log ek saath, har quote ki ginti barabar honi chahiye:
```spring junit
import static org.junit.jupiter.api.Assertions.assertEquals;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicIntegerArray;
import org.junit.jupiter.api.Test;

class BaariTest {
    @Test void ekSaath() {
        var b = new Baari();
        var g = new AtomicIntegerArray(4);
        try (var ex = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < 100; i++)
                ex.submit(() -> g.incrementAndGet(b.agla(4)));
        }
        assertEquals("[25, 25, 25, 25]", g.toString());
    }
}
```
