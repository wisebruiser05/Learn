### Q40.1
```java norun
void main() {
    new Thread(() -> {
        for (int i = 1; i <= 5; i++) IO.println(i);
    }).start();
    new Thread(() -> {
        for (char c = 'a'; c <= 'e'; c++) IO.println(c);
    }).start();
}
```
Kram har baar alag ho sakta hai: `1 2 a 3 b...`. Chhote kaam mein aksar pehla poora ho jaata hai. Kram par bharosa mat karo.
### Q40.2
```java
void main() throws InterruptedException {
    Runnable r = () -> IO.println(Thread.currentThread().getName());
    var t = new Thread(r, "naya-thread");
    t.run();
    t.start();
    t.join();
}
```
`run()` `main` mein hi chala. `start()` ne naya thread banaya.
### Q40.3
```java
class Khaata {
    private int rs = 100;
    synchronized boolean nikalo(int x) {
        if (x > rs) return false;
        rs -= x;
        return true;
    }
    synchronized int rs() { return rs; }
}

void main() throws InterruptedException {
    var k = new Khaata();
    var safal = new AtomicInteger();
    Runnable r = () -> { if (k.nikalo(80)) safal.incrementAndGet(); };
    var a = Thread.ofPlatform().start(r);
    var b = Thread.ofPlatform().start(r);
    a.join();
    b.join();
    IO.println(safal + " safal, bacha " + k.rs());
}
```
**Check aur badlav dono** ek hi taale mein hone chahiye.
### Q40.4
Thread 1: taala A, phir B. Thread 2: taala B, phir A. Dono pehla le kar doosre ka intezaar karte hain, hamesha. Theek: dono hamesha A pehle, B baad mein. Khaaton mein: chhoti id wale ka taala pehle.
### Q40.5
Race tab hoti hai jab koi **badle**. Record badalta hi nahi, sab bas padhte hain.
### Q41.1
```java
int mausam(String s) {
    try { Thread.sleep(100); }
    catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    return s.length() * 5;
}

void main() throws Exception {
    var tokens = new TreeMap<String, Future<Integer>>();
    try (var team = Executors.newFixedThreadPool(5)) {
        for (String s : List.of("Delhi", "Pune", "Goa", "Leh", "Agra"))
            tokens.put(s, team.submit(() -> mausam(s)));
    }
    var m = new TreeMap<String, Integer>();
    for (var e : tokens.entrySet()) m.put(e.getKey(), e.getValue().get());
    IO.println(m);
}
```
### Q41.2
```java
void main() throws Exception {
    try (var team = Executors.newFixedThreadPool(3)) {
        var kaam = new ArrayList<Callable<String>>();
        for (String s : List.of("Delhi", "Pune"))
            kaam.add(() -> s + " ok");
        for (var f : team.invokeAll(kaam)) IO.println(f.get());
    }
}
```
`invokeAll` sabke khatam hone tak rukta hai, kram wahi rehta hai.
### Q41.3
```java
void main() {
    var f = CompletableFuture.supplyAsync(() -> {
        try { Thread.sleep(2000); }
        catch (InterruptedException e) { }
        return "aa gaya";
    }).completeOnTimeout("bahut der", 100, TimeUnit.MILLISECONDS);
    IO.println(f.join());
}
```
`orTimeout` default ki jagah error deta hai.
### Q41.4
```java
CompletableFuture<Integer> daam(String dukaan, int rs) {
    return CompletableFuture.supplyAsync(() -> {
        if (rs < 0) throw new RuntimeException(dukaan + " band");
        return rs;
    }).exceptionally(e -> Integer.MAX_VALUE);
}

void main() {
    var sab = List.of(daam("A", 120), daam("B", -1), daam("C", 95));
    IO.println(sab.stream().mapToInt(CompletableFuture::join).min()
        .getAsInt());
}
```
### Q41.5
CPU wala: lagbhag jitne core (`availableProcessors()`). Network wala: bahut zyada, kyunki woh zyada-tar intezaar karte hain. Aaj uske liye virtual threads.
### Q42.1
```java
void main() {
    var jod = new LongAdder();
    try (var ex = Executors.newVirtualThreadPerTaskExecutor()) {
        for (int i = 1; i <= 100; i++) {
            int x = i;
            ex.submit(() -> jod.add(x));
        }
    }
    IO.println(jod.sum());
}
```
### Q42.2
Padhna bahut, badalna kam (jaise sunne walon ki list): `CopyOnWriteArrayList`. Badalna bhi bahut: `synchronizedList`, par us par loop chalate waqt khud taala lagana padta hai.
### Q42.3
```java
void main() {
    var shuru = new CountDownLatch(1);
    var pahunche = new ConcurrentLinkedQueue<String>();
    try (var ex = Executors.newVirtualThreadPerTaskExecutor()) {
        for (String n : List.of("Riya", "Aman", "Zoya"))
            ex.submit(() -> { shuru.await(); return pahunche.add(n); });
        IO.println("Taiyaar... bhaago!");
        shuru.countDown();
    }
    IO.println(pahunche.size() + " pahunche");
}
```
### Q42.4
```java
void main() throws InterruptedException {
    var taala = new ReentrantLock();
    taala.lock();
    var t = Thread.ofVirtual().start(() -> {
        if (taala.tryLock()) {
            try { IO.println("mila"); } finally { taala.unlock(); }
        } else IO.println("Vyast hai, baad mein aata hoon");
    });
    t.join();
    taala.unlock();
}
```
Hamesha intezaar karne ki jagah kuch aur kar sakte ho. Deadlock se bachata hai.
### Q42.5
```java
void main() throws Exception {
    var tokri = new ArrayBlockingQueue<Integer>(2);
    var banane = Thread.ofVirtual().start(() -> {
        try {
            for (int i = 1; i <= 4; i++) tokri.put(i);
            tokri.put(-1);                       // bas
        } catch (InterruptedException e) { }
    });
    int kul = 0;
    for (int r; (r = tokri.take()) != -1; ) kul += r;
    banane.join();
    IO.println("Khaayi rotiyon ka jod " + kul);
}
```
Tokri bhari ho to `put` rukta hai, khaali ho to `take`.
### Q42.6
Check aur put do alag kadam hain. Beech mein doosra thread daal sakta hai. `putIfAbsent` ya `computeIfAbsent` ek hi atoot kadam hain.
### R6.1
Race: do rasoiye ek saath namak daalein. Deadlock: do log ek patle pul par aamne-saamne, dono kehte hain "pehle tum hato".
### R6.2
`synchronized`: ek waqt mein ek, kai kadam saath. `volatile`: sab taaza value dekhein, par kadam nahi jodta. `Atomic`: ek value ke liye bina taale atoot kadam.
### R6.3
(a) Haan, zyada-tar intezaar. (b) Nahi, CPU ka kaam hai.
### R6.4
Har kaam ke baad ruk gaye, to saath-saath kuch hua hi nahi. Pehle **sab** submit karo, phir `get`.
### R6.5
```java
void main() throws InterruptedException {
    var n = new AtomicInteger();
    var threads = new ArrayList<Thread>();
    for (int t = 0; t < 10; t++)
        threads.add(Thread.ofPlatform().start(() -> {
            for (int i = 0; i < 1000; i++) n.incrementAndGet();
        }));
    for (Thread t : threads) t.join();
    IO.println(n);
}
```
### P6
```java
import com.sun.net.httpserver.HttpServer;
import java.net.http.*;

record Nateeja(String raasta, int code, boolean retry) {
    boolean zinda() { return code == 200; }
    String line() {
        return code == 0 ? "%-8s --- TIMEOUT".formatted(raasta)
            : "%-8s %d %s".formatted(raasta, code,
                                     zinda() ? "ZINDA" : "BAND");
    }
}

final AtomicInteger andar = new AtomicInteger();
final AtomicInteger sabseZyada = new AtomicInteger();

HttpServer server() throws IOException {
    var s = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
    s.setExecutor(Executors.newVirtualThreadPerTaskExecutor());
    s.createContext("/", x -> {
        String p = x.getRequestURI().getPath();
        try {
            if (p.equals("/dheera")) Thread.sleep(1000);
        } catch (InterruptedException e) { }
        x.sendResponseHeaders(switch (p) {
            case "/ok", "/dheera" -> 200;
            case "/toota" -> 500;
            default -> 404;
        }, -1);
        x.close();
    });
    s.start();
    return s;
}

int ekBaar(HttpClient c, URI u) throws Exception {
    sabseZyada.accumulateAndGet(andar.incrementAndGet(), Math::max);
    try {
        return c.send(HttpRequest.newBuilder(u)
            .timeout(Duration.ofMillis(300)).build(),
            HttpResponse.BodyHandlers.discarding()).statusCode();
    } catch (HttpTimeoutException e) {
        return 0;
    } finally { andar.decrementAndGet(); }
}

Nateeja check(HttpClient c, String ghar, String raasta, Semaphore d)
        throws Exception {
    d.acquire();
    try {
        URI u = URI.create(ghar + raasta);
        int code = ekBaar(c, u);
        boolean retry = code >= 500;
        if (retry) code = ekBaar(c, u);
        return new Nateeja(raasta, code, retry);
    } finally { d.release(); }
}

void main() throws Exception {
    var s = server();
    String ghar = "http://127.0.0.1:" + s.getAddress().getPort();
    var darwaza = new Semaphore(2);
    var tokens = new ArrayList<Future<Nateeja>>();
    try (var c = HttpClient.newHttpClient();
         var ex = Executors.newVirtualThreadPerTaskExecutor()) {
        for (String r : List.of("/ok", "/dheera", "/toota", "/gum"))
            tokens.add(ex.submit(() -> check(c, ghar, r, darwaza)));
        for (var t : tokens) t.get();
    }
    var sab = new ArrayList<Nateeja>();
    for (var t : tokens) sab.add(t.get());
    sab.forEach(n -> IO.println(n.line()));
    IO.println("Zinda: %d/%d, retry hue: %d".formatted(
        sab.stream().filter(Nateeja::zinda).count(), sab.size(),
        sab.stream().filter(Nateeja::retry).count()));
    IO.println("Ek waqt mein 2 se zyada nahi: "
               + (sabseZyada.get() <= 2));

    Files.write(Path.of("report.csv"), sab.stream()         // extra
        .map(n -> n.raasta() + "," + n.code()).toList());
    IO.println(Files.readAllLines(Path.of("report.csv")));
    s.stop(0);
}
```
