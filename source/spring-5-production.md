# Part 5: Asli duniya

## 17. Cache: jawab yaad rakho

### Kahani
Dukaandaar se har baar poochho "chai kitne ki?" aur woh har baar godaam jaakar rate dekhe? Nahi, **parchi counter par chipka li**. Rate badla to parchi phaado.

### Matlab kya hai
- `@EnableCaching` = shuru karo.
- `@Cacheable("daam")` = pehle parchi dekho, na ho to method chalao aur likho.
- `@CacheEvict` = parchi phaado. `@CachePut` = nayi likho.
- Default cache memory mein `Map` hai. Asli mein **Caffeine** (ek server) ya **Redis** (kai server).

### Code
```spring file=DaamService.java
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.cache.annotation.*;
import org.springframework.stereotype.Service;

@Service
@EnableCaching
class DaamService {
    private final Map<String, Integer> db =
        new ConcurrentHashMap<>(Map.of("chai", 10));

    @Cacheable("daam")
    public int daam(String naam) {
        IO.println("  godaam gaya: " + naam);
        return db.get(naam);
    }

    @CacheEvict(value = "daam", key = "#naam")
    public void badlo(String naam, int rs) { db.put(naam, rs); }
}
```

```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final DaamService s;
    Dekho(DaamService s) { this.s = s; }

    public void run(String... args) {
        IO.println(s.daam("chai"));
        IO.println(s.daam("chai"));
        s.badlo("chai", 12);
        IO.println(s.daam("chai"));
    }
}
```

### Line by line
- Doosri baar "godaam gaya" nahi aaya. Method chala hi nahi!
- `badlo` ne parchi phaadi, isliye teesri baar phir godaam.

### Galti mat karna
Har user ka alag jawab ho (mera khaata) aur key mein user na ho, to Riya ko Aman ka khaata dikhega! Aur default `Map` cache kabhi khaali nahi hota, memory bharti rahegi. Caffeine mein size aur time ki had do.

### Yaad rakho
Bahut padha jaye, kam badle = cache. Badalte hi phaado.

### Practice
Q17.1 `@CachePut` se badlo aur dikhao ki godaam jaana nahi pada.
Q17.2 `condition` se sirf lambe naam cache karo.
Q17.3 Yeh cache karoge? Mausam, bank balance, desh ki list, OTP.
Q17.4 Do server hain, dono ka apna cache. Kya gadbad hogi?

## 18. Peeche ka kaam: Scheduling, Async, Events

### Kahani
Raat 2 baje safai wala khud aata hai (**scheduled**). Order lete hi waiter peeche awaaz deta hai aur agle grahak ke paas chala jaata hai (**async**). Ghanti baji, chef bhi suna, cashier bhi (**event**).

### Matlab kya hai
- `@Scheduled(fixedDelay = ...)` ya `cron = "0 0 2 * * *"` (second minute ghanta din mahina hafta).
- `@Async` = alag thread mein chalao, ruko mat.
- `ApplicationEventPublisher` = ghanti bajao. `@EventListener` = suno.
- `@TransactionalEventListener` = sirf commit ke **baad** suno.
- `spring.threads.virtual.enabled=true` = har request virtual thread par.

### Code
```spring file=Kaam.java
import java.util.concurrent.*;
import org.springframework.context.event.EventListener;
import org.springframework.scheduling.annotation.*;
import org.springframework.stereotype.Component;

record OrderAaya(int id) {}

@Component
@EnableScheduling
@EnableAsync
class Kaam {
    private final CountDownLatch teenBaar = new CountDownLatch(3);

    public void ruko() throws InterruptedException { teenBaar.await(); }

    @Scheduled(fixedRate = 50)
    void safai() { teenBaar.countDown(); }

    @Async
    public CompletableFuture<String> bhaari() {
        return CompletableFuture.completedFuture(
            "virtual thread: " + Thread.currentThread().isVirtual());
    }

    @EventListener
    void chef(OrderAaya o) { IO.println("Chef: order " + o.id()); }

    @EventListener
    void cashier(OrderAaya o) { IO.println("Cashier: bill " + o.id()); }
}
```

```properties file=res/application.properties
spring.threads.virtual.enabled=true
```

```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final Kaam kaam;
    private final ApplicationEventPublisher ghanti;
    Dekho(Kaam k, ApplicationEventPublisher g) { kaam = k; ghanti = g; }

    public void run(String... args) throws Exception {
        kaam.ruko();
        IO.println("Safai 3 baar ho gayi");
        IO.println(kaam.bhaari().get());
        ghanti.publishEvent(new OrderAaya(7));
    }
}
```

### Line by line
- `safai` kisi ne nahi bulaya, ghadi ne bulaya.
- `ghanti` ko nahi pata kaun sun raha hai. Kal SMS wala jodo to order wala code nahi badlega.
- `@EventListener` usi thread mein, kram se chalta hai. Alag chahiye to saath `@Async`.

### Galti mat karna
3 server chal rahe hain to `@Scheduled` **teeno par** chalega, email 3 baar! ShedLock jaisa taala ya ek alag scheduler lo. Doosra dhokha: `@Async` wali class par khol (proxy) lagta hai. `kaam.teenBaar` seedha padhoge to `null` milega! Hamesha method se baat karo. Aur `@Async` method ki exception chupchaap kho sakti hai. `CompletableFuture` lautao ya handler lagao.

### Yaad rakho
Ghadi, peeche, ghanti. Zaroori kaam sirf memory mein mat rakho, server band hua to gaya.

### Practice
Q18.1 Cron likho: har Somwar subah 9 baje; har 15 minute.
Q18.2 `fixedRate` aur `fixedDelay` mein farak?
Q18.3 `@Order` se cashier ko chef se pehle bulao.
Q18.4 Order rollback hua par email chala gaya! Kaise rokoge?

## 19. Doosre server se baat: RestClient aur retry

### Kahani
Tumhari dukaan ko godaam ki dukaan se poochhna hai. Phone kiya, busy. **Phir try karo**, thoda ruk kar. Par 100 baar nahi! Aur ek minute hold par khade bhi mat raho.

### Matlab kya hai
- **`RestClient`** = Spring ka saaf HTTP client.
- **`@HttpExchange`** interface = sirf vaada likho, Spring code banata hai.
- **Timeout** = hamesha lagao.
- **`@Retryable`** (Spring 7 mein andar hi) = fail ho to phir. `@EnableResilientMethods` se chalu.
- **`@ConcurrencyLimit`** = ek saath kitne.

### Code
Ek hi app mein nakli godaam bhi hai, taaki asli HTTP call ho:

```spring file=Godaam.java
import java.util.concurrent.atomic.AtomicInteger;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

record Stock(String naam, int kitne) {}

@RestController
class Godaam {
    private final AtomicInteger n = new AtomicInteger();

    @GetMapping("/godaam/{naam}")
    Stock stock(@PathVariable String naam) {
        if (n.incrementAndGet() % 3 != 0) {
            IO.println("LOG godaam: busy");
            throw new ResponseStatusException(
                HttpStatus.SERVICE_UNAVAILABLE);
        }
        IO.println("LOG godaam: diya");
        return new Stock(naam, 42);
    }
}
```

```spring file=GodaamClient.java
import org.springframework.core.env.Environment;
import org.springframework.resilience.annotation.*;
import org.springframework.stereotype.Service;
import org.springframework.web.client.*;

@Service
@EnableResilientMethods
class GodaamClient {
    private final RestClient http;
    private final Environment env;
    GodaamClient(RestClient.Builder b, Environment env) {
        http = b.build();
        this.env = env;
    }

    @Retryable(includes = HttpServerErrorException.class,
               maxRetries = 3, delay = 50, multiplier = 2)
    public Stock lao(String naam) {
        return http.get()
            .uri("http://localhost:{p}/godaam/{n}",
                 env.getProperty("local.server.port"), naam)
            .retrieve().body(Stock.class);
    }
}
```

```spring file=DukaanController.java
import org.springframework.web.bind.annotation.*;

@RestController
class DukaanController {
    private final GodaamClient c;
    DukaanController(GodaamClient c) { this.c = c; }

    @GetMapping("/dukaan/{naam}")
    String hai(@PathVariable String naam) {
        return c.lao(naam).kitne() + " " + naam + " milenge";
    }
}
```

```properties file=res/application.properties
spring.http.clients.connect-timeout=1s
spring.http.clients.read-timeout=2s
```

```try
GET /dukaan/pen
```

### Line by line
- Godaam ne do baar mana kiya, teesri baar diya. User ko pata bhi nahi chala.
- `multiplier = 2`: 50, 100, 200 ms ruko. Dheere-dheere lamba.
- Sirf **5xx** par retry. `404` par phir poochhne ka fayda nahi.

### Galti mat karna
POST (paisa kaatna) ko aankh band karke retry mat karo, do baar kat sakta hai! Pehle **idempotency key** bhejo. Aur doosra server poori tarah mara ho to retry use aur dabaata hai. Tab **circuit breaker** (Resilience4j): kuch der phone hi mat karo.

### Yaad rakho
Timeout hamesha, retry thoda, sirf surakshit kaam par.

### Practice
Q19.1 `@HttpExchange` interface se wahi godaam client banao.
Q19.2 `404` aaye to `Optional.empty()` lautao.
Q19.3 Retry ke baad bhi fail ho to "baad mein aana" kaho.
Q19.4 Circuit breaker ke teen haal samjhao: band, khula, aadha khula.

## 20. Messaging: chitthi ka dabba

### Kahani
Phone par dono ka hona zaroori. **Chitthi** dabbe mein daalo aur jao. Doosra jab free hoga tab padhega. Dabba bhara rahe, chitthi khoti nahi.

### Matlab kya hai
- **Producer** daalta hai, **consumer** nikaalta hai, beech mein **broker** (dabba).
- **Queue** = ek chitthi ek ko. **Topic** = sabko copy.
- Bade naam: **RabbitMQ**, **Kafka**, ActiveMQ, AWS SQS. Spring mein sab ek jaise lagte hain.
- **DLQ** (dead letter queue) = jo baar-baar fail hui, alag dabbe mein.

### Code
Yahan ActiveMQ ka dabba app ke andar hi chal raha hai:

```spring file=Kitchen.java
import java.util.concurrent.*;
import org.springframework.jms.annotation.JmsListener;
import org.springframework.stereotype.Component;

@Component
class Kitchen {
    final CountDownLatch bane = new CountDownLatch(3);

    @JmsListener(destination = "orders")
    void banao(String order) {
        if (order.equals("jala hua")) {
            IO.println("  phenka: " + order);
            throw new IllegalStateException("nahi banega");
        }
        IO.println("Bana: " + order);
        bane.countDown();
    }

    @JmsListener(destination = "ActiveMQ.DLQ")
    void kharaab(String order) {
        IO.println("Kharaab dabbe mein: " + order);
        bane.countDown();
    }
}
```

```properties file=res/application.properties
spring.activemq.broker-url=vm://localhost?broker.persistent=false&\
jms.redeliveryPolicy.maximumRedeliveries=2&\
jms.redeliveryPolicy.initialRedeliveryDelay=50
```

```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.jms.core.JmsClient;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final JmsClient jms;
    private final Kitchen kitchen;
    Dekho(JmsClient j, Kitchen k) { jms = j; kitchen = k; }

    public void run(String... args) throws Exception {
        for (String s : new String[]{"chai", "jala hua", "samosa"})
            jms.destination("orders").send(s);
        kitchen.bane.await();
    }
}
```

### Line by line
- "jala hua" 1 + 2 = 3 baar try hua, phir DLQ mein.
- Baaki orders ka kaam nahi ruka.
- Sunne wala bean ho to app khud band nahi hoti, agli chitthi ka intezaar karti hai. Band karne ke liye `Ctrl+C`.

**Kafka kab?** Lakhon events har second, purane events dobara padhne hon. **RabbitMQ kab?** Kaam baantna, alag-alag raaste. **Queue hi nahi chahiye?** Ek hi app hai to Chapter 18 ka event kaafi.

### Galti mat karna
Chitthi **do baar** bhi aa sakti hai. Consumer aisa banao ki do baar chalne par bhi nuksaan na ho: message id yaad rakho. Aur database save + message bhejna do alag kaam hain, beech mein toot sakta hai. Hal: **outbox** table (Q20.3).

### Yaad rakho
Dabba beech mein, dono azaad. Do baar aane ke liye taiyaar raho.

### Practice
Q20.1 Consumer jo wahi id do baar aaye to doosri baar chhod de.
Q20.2 Queue aur topic ka ek-ek asli example.
Q20.3 Outbox tareeka kadam se samjhao.
Q20.4 Signup par email: seedha bhejo, event, ya queue? Kyun?

## 21. Actuator: app ki nabz

### Kahani
Doctor nabz, bukhaar, BP dekhta hai. Bina jaanch ke "theek lag raha hai" nahi chalta. **Actuator** app ka doctor hai.

### Matlab kya hai
- `/actuator/health` = zinda ho?
- **liveness** = atak gaye ho to restart karo. **readiness** = abhi grahak bhejein?
- `/actuator/metrics` = ginti aur samay. Prometheus uthata hai, Grafana graph banata hai.
- **Micrometer** = apni ginti banane ka auzaar.
- **Logs** (kya hua), **metrics** (kitna), **traces** (kahan dheema): teeno chahiye.

### Code
```properties file=res/application.properties
management.endpoints.web.exposure.include=health,metrics
management.endpoint.health.show-details=always
management.endpoint.health.probes.enabled=true
management.health.diskspace.enabled=false
management.health.ssl.enabled=false
```

```spring file=ChaiController.java
import io.micrometer.core.instrument.*;
import org.springframework.boot.health.contributor.*;
import org.springframework.stereotype.Component;
import org.springframework.web.bind.annotation.*;

@RestController
class ChaiController {
    private final Counter chai;
    ChaiController(MeterRegistry m) { chai = m.counter("chai.biki"); }

    @GetMapping("/chai")
    String chai() {
        chai.increment();
        return "garam chai";
    }
}

@Component("doodh")
class DoodhHealth implements HealthIndicator {
    public Health health() {
        return Health.up().withDetail("litre", 5).build();
    }
}
```

```try
GET /chai
GET /chai
GET /actuator/metrics/chai.biki
GET /actuator/health/doodh
GET /actuator/health/readiness
GET /actuator/env
```

### Line by line
- `chai.biki` 2 ho gaya. Yeh asli dhande ki ginti hai, sirf CPU nahi.
- `env` ne `404` diya: humne khola hi nahi. Achha, usme raaz hote hain.

### Galti mat karna
`exposure.include=*` duniya ke liye khol diya to `heapdump` se saari memory (passwords bhi!) koi le jayega. Sirf zaroori kholo aur alag port ya login ke peeche rakho. Liveness mein database check mat daalo: database gira to saari apps restart hoti rahengi.

### Yaad rakho
Health, ginti, log. Bina nabz ke app mat chhodo.

### Practice
Q21.1 `Timer` se naapo ki bill banane mein kitna samay laga.
Q21.2 Stock 0 ho to health `DOWN`. Status code kya aata hai?
Q21.3 Raat ko 3 baje jagane layak 3 alarm batao.
Q21.4 Har log line mein request id kaise? (MDC)

## 22. Docker, deploy aur Microservices

### Kahani
Ghar badalna hai: saamaan khula bheja to toot gaya. **Dabbe** mein pack kiya to jahan jaye waisa hi khule. Docker = dabba.

Aur **microservice**: ek bade dhabe ki jagah chai wala, samosa wala, paan wala alag. Ek band ho to baaki chalein. Par ab aapas mein baat karni padegi!

### Matlab kya hai
- `./mvnw package` = ek jar, server andar.
- Dockerfile **ya** `./mvnw spring-boot:build-image` (bina Dockerfile).
- **Graceful shutdown** = chalte kaam poore karke band. Boot mein default chalu.
- **Monolith** = ek app. **Modular monolith** = ek app, saaf hisse. **Microservices** = kai apps.

### Code
Sirf dikhane ke liye (Docker chahiye):

```dockerfile norun
FROM eclipse-temurin:25-jdk AS bana
WORKDIR /app
COPY . .
RUN ./mvnw -q package -DskipTests
RUN java -Djarmode=tools -jar target/*.jar \
    extract --layers --destination out

FROM eclipse-temurin:25-jre
WORKDIR /app
RUN useradd app
USER app
COPY --from=bana /app/out/dependencies/ ./
COPY --from=bana /app/out/application/ ./
ENV JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=75"
ENTRYPOINT ["sh", "-c", "exec java -jar *.jar"]
```

```yaml norun
# compose.yaml
services:
  app:
    build: .
    ports: ["8080:8080"]
    environment:
      SPRING_DATASOURCE_URL: jdbc:postgresql://db/dukaan
      SPRING_DATASOURCE_USERNAME: dukaan
      SPRING_DATASOURCE_PASSWORD: ${DB_PASSWORD}
    depends_on:
      db: {condition: service_healthy}
  db:
    image: postgres:18
    environment:
      POSTGRES_DB: dukaan
      POSTGRES_USER: dukaan
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    healthcheck: {test: ["CMD", "pg_isready", "-U", "dukaan"]}
```

### Line by line
- Do stage: pehle mein banaya, doosre mein sirf zaroori cheez. Dabba chhota.
- Libraries alag parat: code badla to sirf chhoti parat dobara jayegi.
- `USER app` = root nahi. `exec` = band karne ka signal seedha Java ko mile.
- `extract` dependencies ko `lib/` mein aur app ka patla jar alag rakhta hai.

**Kab todein?**

| Sawaal | Jawab |
|---|---|
| Team 5 log ki | monolith |
| Hisse saaf chahiye | modular monolith (Spring Modulith) |
| 10 team, alag speed se deploy | microservices |

Microservices mein yeh sab bhi chahiye: gateway, config server, tracing, circuit breaker, queue. Spring Cloud inke auzaar deta hai.

### Galti mat karna
Pehle din se 12 microservices mat banao. Ek transaction ka kaam phir 3 server aur outbox maangta hai. Pehle saaf monolith.

### Yaad rakho
Ek saaf app se shuru. Dard ho tab todo.

### Practice
Q22.1 `.dockerignore` mein kya-kya aur kyun?
Q22.2 Container ko 512 MB diya aur woh baar-baar marta hai. Kya dekhoge?
Q22.3 Dukaan app ko 3 service mein todo. Kaunsa data kiska?
Q22.4 Order bana, payment fail. Alag services mein wapas kaise? (Saga)

## 23. Spring ke padosi: Quarkus aur Micronaut

### Kahani
Ek hi sheher mein teen dabbe wale. Spring sabse purana, sabse bada menu. **Quarkus** aur **Micronaut** halke, turant garam.

### Matlab kya hai
Spring chalte waqt sab dhoondta hai. Quarkus aur Micronaut bahut kaam **build ke waqt** kar lete hain, isliye jaldi shuru hote hain aur kam memory lete hain.

| | Spring Boot | Quarkus | Micronaut |
|---|---|---|---|
| Naukri, madad | sabse zyada | badh rahi | kam |
| Raasta | `@GetMapping` | `@GET @Path` | `@Get` |
| Bean | `@Service` | `@ApplicationScoped` | `@Singleton` |
| Dev mein | DevTools | live reload bahut achha | theek |
| Native image | hai | mukhya khoobi | mukhya khoobi |

### Code
Wahi "namaste", sirf dikhane ke liye:

```java norun
// Quarkus
@Path("/namaste")
class NamasteResource {
    @GET
    @Path("/{naam}")
    public String hi(String naam) { return "Namaste " + naam; }
}

// Micronaut
@Controller("/namaste")
class NamasteController {
    @Get("/{naam}")
    String hi(String naam) { return "Namaste " + naam; }
}
```

### Line by line
- Naam alag, soch wahi: raasta, bean, constructor injection, repository.
- **Native image** (GraalVM) = Java ko seedha machine ki file banao. Turant shuru, kam memory, par build dheemi aur reflection par pabandi. Spring Boot bhi kar sakta hai.

### Galti mat karna
"Tez shuru hota hai" sun kar framework mat badlo. Mahine bhar chalne wala server 2 second mein shuru ho ya 0.1 mein, farak nahi. Lambda jaisi jagah farak padta hai.

### Yaad rakho
Spring aa gaya to baaki 3 din mein aa jayenge.

### Practice
Q23.1 Teen haalaat ke liye framework chuno aur wajah do: bank ki badi app, AWS Lambda, seekhne wala.
Q23.2 Native image mein reflection dikkat kyun deta hai?
Q23.3 `NamasteController` ko Quarkus style mein likho jo `?bhasha=` bhi le.

## Revision Test 5

R5.1 Cache mein sabse khatarnaak 2 galtiyan.
R5.2 Retry kab karna aur kab nahi?
R5.3 Consumer idempotent kyun hona chahiye?
R5.4 Liveness aur readiness ka farak.
R5.5 Ek API dheemi hai. Kram se kya dekhoge?
R5.6 Event, queue aur seedhi HTTP call: teeno kab?

## Project 5: Tools API with login

**Goal:** Woh server jisse AI agent apne tools chalata hai. Login, permission, had, hisaab. Java book ka agent iska client ban sakta hai.

**Kaise dikhega:**

```text
POST /login {"naam":"agent","password":"robot123"}   -> token
GET  /tools                    -> [guna, mausam, yaad_rakho]
POST /tools/guna {"a":6,"b":7}         -> {"result":"42"}
POST /tools/guna {"a":6}               -> 400 b chahiye
POST /tools/udo {}                     -> 404 udo tool nahi
POST /tools/hatao {}  (agent)          -> 403
GET  /hisaab                           -> har call ka log
```

**Niyam:**

- `Tool` interface: `naam()`, `kaam()`, `args()`, `chalao(Map)`. Naya tool = nayi class, bas.
- JWT login. `hatao` sirf `admin` ke liye.
- Har call database mein: kaun, kaunsa, kitna samay, theek ya nahi.
- Ek user 1 minute mein 10 call, phir `429`.
- Tool toote to server na toote, saaf ProblemDetail.

**Steps:**

1. Tool interface aur 4 tools, `List<Tool>` inject.
2. Service: dhoondo, permission, args jaancho, chalao, hisaab.
3. JWT security (Chapter 15).
4. Rate limit.
5. Tests: kam se kam 5.

**Extra challenge:** `GET /tools?shakl=llm` tools ko JSON Schema mein de, jaisa AI model maangte hain.
