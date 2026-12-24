# Part 5: Lambda, Streams aur tareekh

## 35. Lambda: kaam ko dabbe mein rakho

### Kahani
Dost ko sirf paise nahi, **kaam** bhi de sakte ho: "Jab ghanti baje, darwaza kholna." Tumne kaam **de diya**, woh baad mein karega. Lambda = kaam ko cheez ki tarah dena.

### Matlab kya hai
- **Lambda** `(a, b) -> a + b` = bina naam ka method.
- **Functional interface** = jisme ek hi khaali method ho. Lambda usi mein baithta hai.
- **Method reference** `String::toUpperCase` = lambda ka aur chhota roop.

| Interface | Kya | Bulana |
|---|---|---|
| `Supplier<T>` | kuch nahi lo, do | `get()` |
| `Consumer<T>` | lo, kuch mat do | `accept(x)` |
| `Function<A, B>` | A lo, B do | `apply(x)` |
| `Predicate<T>` | haan ya nahi | `test(x)` |
| `BinaryOperator<T>` | do lo, ek do | `apply(a, b)` |

### Code
```java
interface Hisaab { int karo(int a, int b); }

int chalao(Hisaab h) { return h.karo(6, 3); }

Function<Integer, Integer> gunaKarne(int n) {
    return x -> x * n;              // n yaad rakhega
}

void main() {
    IO.println(chalao((a, b) -> a + b) + " " + chalao(Math::max));

    Predicate<String> lamba = s -> s.length() > 4;
    Predicate<String> aSe = s -> s.startsWith("a");
    IO.println(lamba.and(aSe.negate()).test("samosa"));

    Function<String, String> saaf = String::strip;
    IO.println(saaf.andThen(String::toUpperCase).apply("  chai "));

    var teenGuna = gunaKarne(3);
    IO.println(teenGuna.apply(5));

    Supplier<List<String>> naya = ArrayList::new;
    var l = naya.get();
    Consumer<String> jodo = l::add;
    jodo.accept("aam");
    IO.println(l);
}
```

### Line by line
- `chalao` ko kaam diya, usne 6 aur 3 par chalaya.
- `and`, `negate`, `andThen` se chhote kaam jodkar bada bana.
- `gunaKarne(3)` ne jo function diya usme `3` **yaad** hai (closure).

### Galti mat karna
Lambda ke andar bahar ka variable **badal nahi** sakte:

```java fail
void main() {
    int n = 0;
    Runnable r = () -> n++;
}
```

Variable `final` jaisa hona chahiye. 10 line ka lambda bhi mat likho, method bana kar `this::naam` do.

### Yaad rakho
Kaam bhi cheez hai. Ek khaali method wala interface = lambda ka ghar.

### Practice
Q35.1 Lambda likho: number ka square, String ulta, even check.
Q35.2 `dohrao(int n, Runnable r)` banao.
Q35.3 `Map<String, BinaryOperator<Integer>>` se calculator: "+", "-", "*".
Q35.4 `koshish(Supplier<T> kaam, int baar)`: error aaye to dobara, aakhir mein error.
Q35.5 Kya farak: `x -> IO.println(x)` aur `IO::println`?
Q35.6 `cache(Function<A,B> f)` banao jo ek hi sawaal ka hisaab dobara na kare.

## 36. Streams: factory ki belt

### Kahani
Aam ki factory: belt par aam aate hain. Pehla kadam: kharab **hatao**. Doosra: **juice banao**. Teesra: **bottle mein bharo**. Stream wahi belt hai.

### Matlab kya hai
- **Stream** = cheezon ki belt. Asli list nahi badalti.
- **Beech ke kadam** (aalsi, abhi nahi chalte): `filter`, `map`, `sorted`, `distinct`, `limit`, `skip`, `flatMap`.
- **Aakhri kadam** (belt chalu): `toList`, `count`, `sum`, `forEach`, `reduce`, `anyMatch`, `findFirst`.

### Code
```java
record Phal(String naam, int daam, boolean taaza) {}

void main() {
    var dukaan = List.of(new Phal("aam", 80, true),
        new Phal("seb", 150, true), new Phal("kela", 40, false),
        new Phal("angoor", 90, true));

    IO.println(dukaan.stream()
        .filter(Phal::taaza)
        .sorted(Comparator.comparingInt(Phal::daam).reversed())
        .map(p -> p.naam().toUpperCase())
        .toList());

    IO.println(dukaan.stream().mapToInt(Phal::daam).sum() + " "
        + dukaan.stream().mapToInt(Phal::daam).average().orElse(0));
    IO.println(dukaan.stream().anyMatch(p -> p.daam() > 100));

    IO.println(IntStream.rangeClosed(1, 5).map(x -> x * x)
        .boxed().toList());
    IO.println(Stream.of("a b", "c").flatMap(s -> Stream.of(s.split(" ")))
        .toList());
    IO.println(Stream.of(2, 3, 4).reduce(1, (a, b) -> a * b));

    Stream.of(1, 2, 3, 4).peek(x -> IO.print("dekha" + x + " "))
        .filter(x -> x % 2 == 0).findFirst().ifPresent(IO::println);
}
```

### Line by line
- `filter` = chhaanto. `map` = badlo. `reduce` = sab milakar ek.
- `mapToInt` se `sum`, `average` milte hain.
- `flatMap` = dabbon ke andar ke dabbe khol kar ek line.
- Aakhri mein sirf 1 aur 2 dekhe gaye! 2 mil gaya, belt ruk gayi. Yahi **aalsi** hona hai.

### Galti mat karna
Stream ek hi baar chalti hai:

```java fail
void main() {
    var s = Stream.of(1, 2, 3);
    s.count();
    s.count();
}
```

`forEach` ke andar bahar ki list mein `add` mat karo, `toList()` lo.

### Yaad rakho
Chhaanto, badlo, jodo.

### Practice
Q36.1 1 se 20 mein se 3 se bhaag hone wale numbers ke square ka jod.
Q36.2 Naamon ki list: 4 se lambe, bade akshar mein, sorted.
Q36.3 Vaakya ka sabse lamba shabd.
Q36.4 `List<List<Integer>>` ko ek list banao, bina duplicate.
Q36.5 `Stream.iterate` se 1, 2, 4, 8... pehle 8.
Q36.6 Yeh loop stream mein likho: even numbers ka average.
Q36.7 `peek` se dekho ki `sorted` aane par belt kaise badalti hai.

## 37. Collectors: belt ke ant par dabbe

### Kahani
Belt ke ant par aam ko **size ke hisaab se alag dabbon** mein daalna hai: chhote, bade. Yeh kaam **Collectors** ka hai.

### Matlab kya hai
- `groupingBy(f)` = Map: group se list.
- `groupingBy(f, counting())` = group se ginti.
- `partitioningBy` = do dabbe: true, false.
- `joining(", ")` = text jodo. `toMap(k, v)` = Map.

### Code
```java
record Bikri(String sheher, String cheez, int rs) {}

void main() {
    var b = List.of(new Bikri("Pune", "chai", 200),
        new Bikri("Delhi", "chai", 500), new Bikri("Pune", "samosa", 300),
        new Bikri("Delhi", "lassi", 100));

    IO.println(b.stream().collect(Collectors.groupingBy(
        Bikri::sheher, TreeMap::new, Collectors.summingInt(Bikri::rs))));
    IO.println(b.stream().collect(Collectors.groupingBy(
        Bikri::cheez, TreeMap::new, Collectors.counting())));
    IO.println(b.stream().collect(Collectors.partitioningBy(
        x -> x.rs() >= 300, Collectors.mapping(
            Bikri::cheez, Collectors.toList()))));
    IO.println(b.stream().map(Bikri::cheez).distinct().sorted()
        .collect(Collectors.joining(", ", "[", "]")));

    var kul = b.stream().collect(Collectors.toMap(
        Bikri::sheher, Bikri::rs, Integer::sum, TreeMap::new));
    kul.entrySet().stream()
        .sorted(Map.Entry.<String, Integer>comparingByValue().reversed())
        .forEach(e -> IO.println(e.getKey() + " " + e.getValue()));

    var s = b.stream().mapToInt(Bikri::rs).summaryStatistics();
    IO.println(s.getMin() + " " + s.getMax() + " " + s.getAverage());
    IO.println(Stream.of(1, 2, 3, 4, 5)
        .gather(Gatherers.windowFixed(2)).toList());
}
```

### Line by line
- `groupingBy` ke teen hisse: kis se group, kaunsa Map, group ke andar kya karna.
- `toMap` ka teesra hissa: same chaabi aaye to kya karo.
- `gather` + `windowFixed(2)` = do-do ke tukde. Yeh Java 24 se pakka aaya.

### Galti mat karna
`toMap` mein same chaabi aur teesra hissa nahi to:

```java fail
void main() {
    Stream.of("aam", "seb").collect(
        Collectors.toMap(String::length, s -> s));
}
```

### Yaad rakho
groupingBy = SQL ka GROUP BY.

### Practice
Q37.1 Shabdon ko pehle akshar se group karo.
Q37.2 Students ko paas/fail mein baanto, sirf naam.
Q37.3 Text mein top 3 shabd aur unki ginti.
Q37.4 Har class ka topper nikaalo (`maxBy` ya `toMap`).
Q37.5 Har sheher ki average bikri, 1 digit dashamlav.

## 38. Optional: shayad hai, shayad nahi

### Kahani
Tohfe ka dabba mila. Khaali bhi ho sakta hai! Seedha haath mat daalo, pehle **hila kar dekho**. `Optional` wahi dabba hai jispar likha hai: "khaali ho sakta hoon".

### Matlab kya hai
- `Optional.of(x)`, `Optional.empty()`, `Optional.ofNullable(x)`.
- `orElse(d)`, `orElseGet(() -> ...)`, `orElseThrow()`.
- `map`, `filter`, `flatMap`, `ifPresent`.

### Code
```java
record User(String naam, String email) {
    Optional<String> emailShayad() { return Optional.ofNullable(email); }
}

Optional<User> dhoondo(int id) {
    return switch (id) {
        case 1 -> Optional.of(new User("Riya", "riya@mail.com"));
        case 2 -> Optional.of(new User("Aman", null));
        default -> Optional.empty();
    };
}

String mahanga() {
    IO.print("(hisaab chala) ");
    return "?";
}

void main() {
    for (int id = 1; id <= 3; id++) {
        IO.println(id + " " + dhoondo(id)
            .flatMap(User::emailShayad)
            .map(e -> e.substring(e.indexOf('@') + 1))
            .orElse("email nahi"));
    }
    IO.println(dhoondo(1).map(User::naam).orElse(mahanga()));
    IO.println(dhoondo(1).map(User::naam).orElseGet(() -> mahanga()));
}
```

### Line by line
- Ek bhi `if (x != null)` nahi! Khaali ho to seedha `orElse` par.
- `map` jawab dabbe mein rakhta hai. `emailShayad` khud dabba deta hai, isliye `flatMap` (dabbe mein dabba nahi).
- `orElse(mahanga())` ne bekaar hisaab chalaya, `orElseGet` ne nahi.

### Galti mat karna
Bina dekhe `get()`:

```java fail
void main() {
    Optional<String> o = Optional.empty();
    o.get();
}
```

Optional sirf method ke **jawab** ke liye. Field ya parameter mein mat lo.

### Yaad rakho
Null lautane ki jagah Optional.

### Practice
Q38.1 `Optional<Integer> number(String s)`: galat text par khaali.
Q38.2 List mein pehla naam jo "Z" se shuru ho, bade akshar mein, warna "KOI NAHI".
Q38.3 `if (user != null && user.pata() != null) ...` ko Optional se likho.
Q38.4 `List<Optional<Integer>>` se sirf asli numbers ki list.

## 39. Tareekh aur samay

### Kahani
"Kal subah 9 baje milte hain." Kaunsa kal? **Kis desh ka** 9? India ka 9 aur London ka 9 alag hai. Tareekh dikhti aasaan hai, hai nahi.

### Matlab kya hai

| Class | Kya |
|---|---|
| `LocalDate` | sirf tareekh (janamdin) |
| `LocalTime` | sirf time |
| `LocalDateTime` | dono, desh nahi pata |
| `ZonedDateTime` | dono + desh |
| `Instant` | duniya bhar ka ek pal (save karne ke liye) |
| `Period`, `Duration` | kitne din/mahine, kitne second |

### Code
```java
void main() {
    var janam = LocalDate.of(2015, 3, 31);
    IO.println(janam.plusMonths(1) + " " + janam.getDayOfWeek());

    var exam = LocalDate.parse("2026-03-10");
    var aaj = LocalDate.of(2026, 2, 20);
    IO.println(ChronoUnit.DAYS.between(aaj, exam) + " din baaki");
    var p = Period.between(janam, aaj);
    IO.println(p.getYears() + " saal " + p.getMonths() + " mahine");

    var f = DateTimeFormatter.ofPattern("dd/MM/yyyy");
    IO.println(exam.format(f) + " " + LocalDate.parse("05/01/2026", f));

    var india = ZonedDateTime.of(2026, 1, 15, 9, 0, 0, 0,
                                 ZoneId.of("Asia/Kolkata"));
    IO.println(india.withZoneSameInstant(ZoneId.of("Europe/London"))
        .toLocalTime());
    IO.println(india.toInstant());
    IO.println(Duration.ofMinutes(135).toHours() + " ghante");
}
```

### Line by line
- 31 March + 1 mahina = 30 April. Java ne khud sambhala.
- Sab objects **immutable** hain, `plusMonths` naya deta hai.
- India ka 9 baje London mein raat ke 3:30.

### Galti mat karna
`yyyy` (saal) aur `YYYY` (hafte wala saal) alag hain. `MM` mahina, `mm` minute. Galat likha to saal ke ant mein ajeeb bugs. Aur purani `Date`, `Calendar` classes naye code mein mat lo.

### Yaad rakho
Save `Instant` mein, dikhao user ke zone mein.

### Practice
Q39.1 Apni umar saal, mahine, din mein nikaalo (aaj ki jagah tay tareekh do).
Q39.2 Agla Somvaar kab hai? (`TemporalAdjusters`)
Q39.3 Do tareekhon ke beech ke saare Ravivar.
Q39.4 Delhi se 14:30 par udi flight 9 ghante baad London pahunchi. Wahan kya baja?
Q39.5 Library fine: 14 din muft, phir 2 rupaye roz. Method likho.

## Revision Test 5

R5.1 `map` aur `flatMap` ka farak ek example se.
R5.2 Stream "aalsi" hai, matlab?
R5.3 `orElse` aur `orElseGet` mein kab farak padta hai?
R5.4 Yeh kya dega? `Stream.of(5,1,4).sorted().skip(1).findFirst().get()`
R5.5 Kaunsa functional interface: random number do, email valid hai?, log likho, text se lambai?
R5.6 Text ke har akshar ki ginti ek stream se `TreeMap` mein nikaalo.

## Project 5: Sales Report

**Goal:** CSV se bikri padh kar poori report banao, sirf streams se.

**Kaise dikhega:**

```text
Kharab lines: 1
Kul: 2450
Mahine: {2026-01=1150, 2026-02=1300}
Top cheez: chai (1100)
Sheher ka sabse bada order: {Delhi=700, Pune=600}
Ravivar ki bikri: 700
```

**Data** (`bikri.csv`):

```text
2026-01-04,Delhi,chai,400
2026-01-10,Pune,samosa,600
2026-01-20,Delhi,lassi,150
2026-02-01,Pune,lassi,300
2026-02-30,Pune,chai,abc
2026-02-05,Delhi,chai,700
2026-02-12,Pune,samosa,300
```

**Niyam:**

- `record Bikri(LocalDate din, String sheher, String cheez, int rs)`.
- Kharab line par program na toote. `Optional` se chhaanto aur gino.
- Har report ek alag method.

**Steps:**

1. Ek line ko `Optional<Bikri>` banao.
2. Sahi aur kharab alag karo.
3. Ek-ek report likho.

**Extra challenge:** Mahine se mahine kitne percent badha, batao.
