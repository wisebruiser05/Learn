# Is book ko kaise padhein

Pehle **Java book** poori karo, khaaskar Part 3 (OOP), Chapter 44 (annotation), 45 (Maven) aur 47 (JDBC). FastAPI book padhi hai to bahut kuch jaana-pehchaana lagega.

1. Har chapter ka code apne project mein likho aur chalao.
2. "Request bheji" wale dabbe asli chalte server ke jawab hain. Apne se milao.
3. Har Part ke ant mein **Revision Test** aur **Project**.

**Files ke baare mein:** Har Java file `src/main/java/com/riya/dukaan/` mein hai aur uski pehli line `package com.riya.dukaan;` hai. Jagah bachane ke liye yeh line har baar nahi likhi. Config files `src/main/resources/` mein, tests `src/test/java/com/riya/dukaan/` mein.

## Study Plan: tick lagate jao

Roz 1 chapter. Lagbhag 5 hafte.

{{TICKS}}

# Part 1: Shuruaat

## 1. Spring Boot kya hai

### Kahani
Ghar banana hai. Ya to eent, cement, bijli, paani sab khud jodo. Ya **taiyaar flat** lo: bijli-paani laga hua, bas apna saamaan rakho. Spring = saara saamaan. **Spring Boot** = taiyaar flat.

### Matlab kya hai
- **Spring** = Java ka sabse bada framework.
- **Spring Boot** = Spring + sahi default settings + andar hi server. Seedha chalao.
- **Starter** = ek kaam ka poora packet, jaise `starter-webmvc`.
- **Auto-configuration** = Boot dekhta hai kaunsi library hai aur khud set kar deta hai.

**Project banao:** `start.spring.io` kholo. Maven, Java 25, aur "Spring Web" chuno. Zip kholo. Yeh book **Spring Boot 4.2** par hai.

### Code
Poori app ka darwaza. Yeh file har chapter mein hai:

```spring lib=src/App.java
package com.riya.dukaan;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class App {
    public static void main(String[] args) {
        SpringApplication.run(App.class, args);
    }
}
```

Pehla controller:

```spring file=NamasteController.java
import org.springframework.web.bind.annotation.*;

@RestController
class NamasteController {
    @GetMapping("/")
    String namaste() {
        return "Namaste Spring!";
    }

    @GetMapping("/jod/{a}/{b}")
    int jod(@PathVariable int a, @PathVariable int b) {
        return a + b;
    }
}
```

`./mvnw spring-boot:run` se chalao, phir browser mein `localhost:8080`:

```try
GET /
GET /jod/4/5
GET /jod/4/chai
```

### Line by line
- `@SpringBootApplication` = "yahan se shuru, is package ke andar sab dhoondo".
- `@RestController` = is class ke methods web ka jawab dete hain.
- `@GetMapping("/")` = GET request is pate par aaye to yeh method.
- `{a}` pate ka khaali hissa hai, `@PathVariable` use utha kar `int` banata hai.
- "chai" int nahi bana, to Boot ne khud `400` diya. Tumne ek line nahi likhi!

### Galti mat karna
Class ko `App` wale package ke **bahar** rakha to Spring use dekhega hi nahi, aur `404` aayega. Sab `com.riya.dukaan` ke andar ya uske bachche package mein.

### Yaad rakho
App class darwaza, RestController jawab dene wala, server andar hi hai.

### Practice
Q1.1 `/guna/{a}/{b}` banao.
Q1.2 `/namaste/{naam}` jo "Namaste Riya!" bole.
Q1.3 Spring aur Spring Boot mein kya farak hai? Apni kahani se.
Q1.4 `/ulta/{shabd}` jo shabd ulta kare.

## 2. Dependency Injection aur Beans

### Kahani
Hotel mein chef khud khet se tamatar nahi laata. **Manager** saamaan chef ki mez par rakh deta hai. Chef bas bolta hai: "Mujhe tamatar chahiye." Spring wahi manager hai.

### Matlab kya hai
- **Bean** = object jise Spring banata aur sambhalta hai.
- **Container** (ApplicationContext) = saare beans ka godaam.
- **Dependency Injection (DI)** = constructor mein maango, Spring de dega.
- `@Component`, `@Service`, `@Repository`, `@Controller` = "mujhe bean banao". Kaam same, naam se samajh aata hai.
- `@Bean` = method se bean, jab class tumhari nahi hai.
- Default mein har bean **ek hi** banta hai (singleton).

### Code
```spring file=Discount.java
interface Discount {
    int lagao(int rs);
}
```

```spring file=Discounts.java
import org.springframework.context.annotation.*;
import org.springframework.stereotype.Component;

@Component
@Primary
class Diwali implements Discount {
    public int lagao(int rs) { return rs * 80 / 100; }
}

@Component("koiNahi")
class KoiNahi implements Discount {
    public int lagao(int rs) { return rs; }
}

@Configuration
class Settings {
    @Bean
    java.time.Clock ghadi() { return java.time.Clock.systemUTC(); }
}
```

```spring file=BillService.java
import java.time.Clock;
import java.util.List;
import org.springframework.stereotype.Service;

@Service
class BillService {
    private final Discount discount;
    private final List<Discount> sab;
    private final Clock ghadi;

    BillService(Discount discount, List<Discount> sab, Clock ghadi) {
        this.discount = discount;
        this.sab = sab;
        this.ghadi = ghadi;
    }

    String bill(int rs) {
        return discount.lagao(rs) + " rupaye, " + sab.size()
            + " discount maujood, zone " + ghadi.getZone();
    }
}
```

App shuru hote hi kuch chalana ho to `CommandLineRunner`:

```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Shuru implements CommandLineRunner {
    private final BillService a, b;
    Shuru(BillService a, BillService b) { this.a = a; this.b = b; }

    public void run(String... args) {
        IO.println(a.bill(1000));
        IO.println("Ek hi bean: " + (a == b));
    }
}
```

### Line by line
- Kahin bhi `new BillService(...)` nahi likha! Spring ne constructor dekha aur sab de diya.
- Do `Discount` the. `@Primary` wala jeeta.
- `List<Discount>` maango to **saare** milte hain. Naya discount class jodo, list mein khud aa jayega.
- `Clock` Java ki class hai, us par `@Component` nahi laga sakte, isliye `@Bean`.

### Galti mat karna
Do bean, koi `@Primary` nahi, to Spring confuse:

```spring file=Bajao.java
interface Bajao { String awaaz(); }

@org.springframework.stereotype.Component
class Dhol implements Bajao { public String awaaz() { return "dham"; } }

@org.springframework.stereotype.Component
class Tabla implements Bajao { public String awaaz() { return "ta"; } }
```

```spring fail
import org.springframework.stereotype.Component;

@Component
class Band {
    Band(Bajao b) {}
}
```

`@Primary` ya `@Qualifier("dhol")` se batao. Aur field par `@Autowired` mat lagao. Constructor behtar: `final` ho sakta hai aur test mein `new` se ban jaata hai. Singleton bean mein user ka data field mein mat rakho, sab users ka mil jayega!

### Yaad rakho
Maango constructor mein, banayega Spring.

### Practice
Q2.1 `SandeshService` interface, `Sms` aur `Email` bean. `@Qualifier` se Email chuno.
Q2.2 Saare `SandeshService` ko ek saath sandesh bhejne wala service banao.
Q2.3 Bean ek hi hai, yeh counter se dikhao. Isme khatra kya hai?
Q2.4 `@Component` aur `@Bean` mein kab kaunsa?
Q2.5 DI se test aasaan kaise hota hai? `new` se `BillService` banakar dikhao.

## 3. Config aur Profiles

### Kahani
Ghar mein pankha dheere, dukaan mein tez. Pankha wahi, **button** alag. App bhi wahi, par laptop par alag database, server par alag.

### Matlab kya hai
- **`application.properties`** (ya `.yaml`) = settings ki file.
- **Profile** = haalat ke hisaab se settings: `dev`, `prod`. File: `application-prod.properties`.
- **`@ConfigurationProperties`** = settings ko record mein bharo.
- **Kram**: command line > environment variable > profile file > aam file.

### Code
```properties file=res/application.properties
dukaan.naam=Riya Store
dukaan.had=5
dukaan.sheher=Pune,Delhi
dukaan.der=30s
spring.profiles.active=dev
```

```properties file=res/application-dev.properties
dukaan.had=100
```

```spring file=DukaanConfig.java
import java.time.Duration;
import java.util.List;
import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties("dukaan")
record DukaanConfig(String naam, int had, List<String> sheher,
                    Duration der) {}
```

```spring app
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.CommandLineRunner;
import org.springframework.boot.context.properties.*;
import org.springframework.stereotype.Component;

@Component
@EnableConfigurationProperties(DukaanConfig.class)
class Dikhao implements CommandLineRunner {
    private final DukaanConfig c;
    private final String rang;

    Dikhao(DukaanConfig c, @Value("${dukaan.rang:neela}") String rang) {
        this.c = c;
        this.rang = rang;
    }

    public void run(String... args) {
        IO.println(c);
        IO.println(c.der().toSeconds() + " " + rang);
    }
}
```

### Line by line
- `had` 5 nahi, 100 aaya: `dev` profile ne aam file ko dabaya.
- `Pune,Delhi` khud List bana, `30s` khud Duration.
- `@Value("${dukaan.rang:neela}")` = setting na mile to "neela".
- Server par: `DUKAAN_HAD=50` environment variable bhi chalega. Bade akshar, dot ki jagah `_`.

### Galti mat karna
Password ko properties file mein likh kar git mein mat daalo! `${DB_PASSWORD}` likho aur server par environment variable do.

### Yaad rakho
Code ek, settings bahar. Raaz environment mein.

### Practice
Q3.1 `mail.host`, `mail.port`, `mail.ssl` ka record banao aur print karo.
Q3.2 `prod` profile mein alag discount bean do (`@Profile`).
Q3.3 Setting galat ho (had = -5) to app shuru hi na ho. Kaise?
Q3.4 Teen jagah `dukaan.had` likha: file mein 5, environment mein 50, command line par 7. Kaunsa jeetega?

## Revision Test 1

R1.1 Bean, container, DI: teen line mein.
R1.2 `@SpringBootApplication` kya-kya karta hai?
R1.3 Constructor injection field injection se kyun behtar?
R1.4 Controller banaya par `404` aa raha hai. 3 wajah batao.
R1.5 `/time` endpoint banao jo `Clock` bean se saal bataye. Clock bean kyun, seedha `now()` kyun nahi?

## Project 1: Quote Machine

**Goal:** API jo har baar ek suvichaar de. Kaunsa de, yeh tareeka config se badle.

**Kaise dikhega:**

```text
GET /quote        -> {"text":"Roz thoda padho","number":1}
GET /quote        -> {"text":"Galti se seekho","number":2}
GET /quote/sab    -> 3
```

**Niyam:**

- Quotes `application.properties` se aayein.
- `Chuno` interface: `Baari` (ek-ek karke) aur `Pehla` (hamesha pehla). `quote.tareeka` setting se tay ho.
- Controller ko nahi pata kaunsa `Chuno` hai.

**Steps:**

1. Config record.
2. `Chuno` aur dono bean, `@ConditionalOnProperty` ke saath.
3. Service, phir controller.

**Extra challenge:** `Baari` ko ek saath aane wali 100 requests ke liye surakshit banao.
