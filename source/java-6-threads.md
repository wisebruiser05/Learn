# Part 6: Saath-saath kaam

## 40. Thread, race aur synchronized

### Kahani
Ek rasoi, do rasoiye. Kaam jaldi hoga. Par dono ne **ek hi namak** ki shishi ek saath uthayi: ek ne dekha "namak nahi pada", doosre ne bhi. Dono ne daal diya! Khaana kharab. Yeh **race condition** hai.

### Matlab kya hai
- **Thread** = program ke andar ek kaam karne wala.
- `start()` = chalu karo. `join()` = khatam hone tak ruko.
- **Race condition** = do threads ek cheez ko ek saath badlein, nateeja kismat par.
- **`synchronized`** = ek waqt mein ek hi andar. Taala.
- **`volatile`** = sab threads taaza value dekhein (par `++` ke liye kaafi nahi).
- **Deadlock** = A ke paas chaabi 1, B ke paas chaabi 2, dono doosri ka intezaar. Hamesha ke liye.

### Code
```java
class Ginti {
    int bina = 0;
    private int taala = 0;

    void badhaoBina() { bina++; }
    synchronized void badhao() { taala++; }
    synchronized int taala() { return taala; }
}

void main() throws InterruptedException {
    var g = new Ginti();
    Runnable kaam = () -> {
        for (int i = 0; i < 100_000; i++) {
            g.badhaoBina();
            g.badhao();
        }
    };
    var a = new Thread(kaam, "rasoiya-1");
    var b = new Thread(kaam, "rasoiya-2");
    a.start();
    b.start();
    a.join();
    b.join();
    IO.println("Taale ke saath: " + g.taala());
    IO.println("Bina taala 200000 se zyada kabhi nahi: "
               + (g.bina <= 200_000));
}
```

### Line by line
- `bina++` asal mein 3 kadam hai: padho, ek jodo, likho. Beech mein doosra ghus gaya to ek ginti gayi.
- Apne computer par `g.bina` print karke dekho. Har baar alag aur aksar 200000 se **kam**.
- `synchronized` method par ek hi thread andar, isliye hamesha 200000.

### Galti mat karna
`run()` mat bulao, `start()` bulao. `run()` se naya thread banta hi nahi, kaam usi line mein hota hai. Aur deadlock se bachne ke liye sab jagah taale **ek hi kram** mein lo.

### Yaad rakho
Saanjhi cheez badal rahe ho? Taala lagao. Sabse achha: saanjhi cheez rakho hi mat.

### Practice
Q40.1 Do threads banao, ek 1 se 5, doosra a se e print kare. 3 baar chalao, kram dekho.
Q40.2 `run()` aur `start()` mein thread ka naam print karke farak dikhao.
Q40.3 Bank khaate mein do threads ek saath 100 mein se 80-80 nikaalein. Surakshit banao.
Q40.4 Deadlock ka code samjhao (likho) aur use theek karo.
Q40.5 Immutable object (record) ko taale ki zaroorat kyun nahi?

## 41. Executor aur CompletableFuture

### Kahani
Har order par naya rasoiya bharti karoge? Nahi! **4 rasoiye** rakho, order ki parchi line mein lagao. Jo khaali ho, agli parchi uthaye. Yeh **thread pool** hai.

### Matlab kya hai
- **`ExecutorService`** = rasoiyon ki team. `submit(kaam)` = parchi do.
- **`Future`** = token: jawab baad mein `get()` se.
- **`CompletableFuture`** = "ho jaye to phir yeh karna": `thenApply`, `thenCombine`, `exceptionally`.

### Code
```java
int dheeraKaam(int x) {
    try { Thread.sleep(200); }
    catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    return x * x;
}

void main() throws Exception {
    long t = System.nanoTime();
    try (var team = Executors.newFixedThreadPool(4)) {
        var tokens = new ArrayList<Future<Integer>>();
        for (int i = 1; i <= 4; i++) {
            int x = i;
            tokens.add(team.submit(() -> dheeraKaam(x)));
        }
        int kul = 0;
        for (var f : tokens) kul += f.get();
        IO.println(kul);
    }
    long ms = (System.nanoTime() - t) / 1_000_000;
    IO.println("800 ms se bahut kam: " + (ms < 700));

    var daam = CompletableFuture.supplyAsync(() -> dheeraKaam(10));
    var tax = CompletableFuture.supplyAsync(() -> dheeraKaam(3));
    IO.println(daam.thenCombine(tax, Integer::sum)
        .thenApply(x -> "Bill " + x).join());

    IO.println(CompletableFuture.supplyAsync(() -> 10 / 0)
        .exceptionally(e -> -1).join());
}
```

### Line by line
- 4 kaam, har ek 200 ms. Akele 800 ms lagte, team ne lagbhag 200 mein kiya.
- `try (var team = ...)` ant mein sabka intezaar karke team band karta hai.
- `thenCombine` = dono aa jayein to jodo.
- `exceptionally` = gadbad ho to yeh lo.
- `interrupt()` dobara lagaya, taaki "ruk jao" ka ishaara kho na jaye.

### Galti mat karna
Team band karna bhoole to program khatam hi nahi hota. Aur `submit` ke andar ki exception **chupchaap** baithi rehti hai jab tak `get()` na bulao.

### Yaad rakho
Naya thread mat banao, team ko parchi do.

### Practice
Q41.1 5 shehron ka mausam (nakli, 100 ms) ek saath lao aur Map mein rakho.
Q41.2 `invokeAll` se wahi kaam.
Q41.3 Ek kaam 1 second se zyada le to chhod do (`get(timeout)` ya `orTimeout`).
Q41.4 Teen dukaanon se daam lao, sabse sasta batao. Ek dukaan fail ho to bhi chale.
Q41.5 CPU wale kaam ke liye team kitni badi? Network wale ke liye?

## 42. Virtual threads aur taiyaar auzaar

### Kahani
Purana thread = **bada truck**: mehanga, 1000 se zyada mein sadak jaam. Virtual thread = **cycle**: lakhon chala lo. Zyada-tar kaam intezaar ka hai (network, database), to cycle hi kaafi hai.

### Matlab kya hai
- **Virtual thread** (Java 21 se) = halka thread. Intezaar mein asli thread ko chhod deta hai.
- **`AtomicInteger`** = bina taale surakshit ginti.
- **`ConcurrentHashMap`** = surakshit Map.
- **`Semaphore`** = ek waqt mein itne hi andar.
- **`ReentrantLock`** = zyada control wala taala. **`CountDownLatch`** = sab aa jayein tab chalo.

### Code
```java
void main() throws Exception {
    var ginti = new AtomicInteger();
    var kaun = new ConcurrentHashMap<Integer, Integer>();
    long t = System.nanoTime();
    try (var ex = Executors.newVirtualThreadPerTaskExecutor()) {
        for (int i = 0; i < 10_000; i++) {
            int n = i;
            ex.submit(() -> {
                Thread.sleep(100);
                ginti.incrementAndGet();
                kaun.merge(n % 3, 1, Integer::sum);
                return null;
            });
        }
    }
    IO.println(ginti + " " + kaun);
    IO.println("5 second se kam: "
               + (System.nanoTime() - t < 5_000_000_000L));

    var darwaza = new Semaphore(3);
    var andar = new AtomicInteger();
    var sabseZyada = new AtomicInteger();
    try (var ex = Executors.newVirtualThreadPerTaskExecutor()) {
        for (int i = 0; i < 20; i++) ex.submit(() -> {
            darwaza.acquire();
            try {
                sabseZyada.accumulateAndGet(andar.incrementAndGet(),
                                            Math::max);
                Thread.sleep(20);
                andar.decrementAndGet();
            } finally { darwaza.release(); }
            return null;
        });
    }
    IO.println("Ek waqt mein zyada se zyada: " + sabseZyada);
}
```

### Line by line
- 10,000 kaam, har ek 100 ms ka intezaar. Akele 1000 second, yahan 5 se bhi kam.
- `incrementAndGet` ek hi atoot kadam hai.
- `Semaphore(3)`: 20 log, par andar kabhi 3 se zyada nahi. API ki rate limit ke liye badhiya.

### Galti mat karna
Virtual threads ka **pool mat banao**, har kaam ko naya do. Aur bhaari hisaab (CPU) mein yeh tez nahi karte, core utne hi hain.

Java mein **structured concurrency** (`StructuredTaskScope`) bhi aa raha hai, jo saathi kaamon ko ek parivaar ki tarah sambhalta hai. Java 26 mein woh abhi **preview** hai, isliye asli project mein ruko.

### Yaad rakho
Intezaar wala kaam = virtual thread. Ginti = Atomic. Had = Semaphore.

### Practice
Q42.1 100 virtual threads se `LongAdder` ya `AtomicLong` mein 1 se 100 jodo.
Q42.2 `synchronizedList` ya `CopyOnWriteArrayList`: kab kaunsa?
Q42.3 `CountDownLatch` se race shuru karo: 3 daudne wale ek saath bhaagein.
Q42.4 `ReentrantLock` ka `tryLock` kis kaam ka hai? Code likho.
Q42.5 Producer-consumer: `BlockingQueue` se ek banaye, ek khaye.
Q42.6 `if (!map.containsKey(k)) map.put(k, v)` ConcurrentHashMap par bhi galat kyun?

## Revision Test 6

R6.1 Race condition aur deadlock apni kahani se samjhao.
R6.2 `synchronized`, `volatile`, `Atomic`: teeno ka farak.
R6.3 Virtual thread kahan madad karega: (a) 5000 websites check, (b) video convert?
R6.4 `Future.get()` turant bulate jao har submit ke baad. Kya galti hui?
R6.5 Bina taale ke surakshit counter banao aur 10 threads se test karo.

## Project 6: Website Checker

**Goal:** Kai websites ek saath check karo: kaun zinda, kaun band, kitni der. Asli internet nahi, apna chhota server.

**Kaise dikhega:**

```text
/ok      200 ZINDA
/dheera  --- TIMEOUT
/toota   500 BAND
/gum     404 BAND
Zinda: 1/4, retry hue: 1
Ek waqt mein 2 se zyada nahi: true
```

**Niyam:**

- Virtual threads, par ek waqt mein 2 hi request (`Semaphore`).
- 300 ms mein jawab na aaye to TIMEOUT.
- `500` par ek baar dobara koshish.
- Nateeja record mein, kram wahi jo diya tha.

**Steps:**

1. `HttpServer` se chhota server jisme 3 raaste hon.
2. Ek URL check karne wala method.
3. Sabko saath chalao, tokens ki list rakho.

**Extra challenge:** Report ko `report.csv` mein likho.
