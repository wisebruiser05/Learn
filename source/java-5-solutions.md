### Q35.1
```java
void main() {
    UnaryOperator<Integer> square = x -> x * x;
    UnaryOperator<String> ulta =
        s -> new StringBuilder(s).reverse().toString();
    Predicate<Integer> even = x -> x % 2 == 0;
    IO.println(square.apply(7) + " " + ulta.apply("chai") + " "
               + even.test(7));
}
```
`UnaryOperator<T>` = `Function<T, T>`.
### Q35.2
```java
void dohrao(int n, Runnable r) {
    for (int i = 0; i < n; i++) r.run();
}

void main() {
    dohrao(3, () -> IO.print("tali "));
    IO.println("");
}
```
### Q35.3
```java
void main() {
    Map<String, BinaryOperator<Integer>> calc = Map.of(
        "+", Integer::sum, "-", (a, b) -> a - b, "*", (a, b) -> a * b);
    IO.println(calc.get("*").apply(6, 7) + " "
               + calc.get("-").apply(6, 7));
}
```
### Q35.4
```java
<T> T koshish(Supplier<T> kaam, int baar) {
    for (int i = 1; ; i++) {
        try { return kaam.get(); }
        catch (RuntimeException e) {
            IO.println("koshish " + i + ": " + e.getMessage());
            if (i >= baar) throw e;
        }
    }
}

void main() {
    int[] n = {0};
    IO.println(koshish(() -> {
        if (++n[0] < 3) throw new RuntimeException("net band");
        return "mila";
    }, 5));
}
```
`int[] n` chaal hai: array ka pata nahi badalta, andar badal sakta hai.
### Q35.5
Kaam bilkul same. Doosra chhota aur saaf hai, jab lambda sirf ek method ko wahi cheez de raha ho.
### Q35.6
```java
<A, B> Function<A, B> cache(Function<A, B> f) {
    var yaad = new HashMap<A, B>();
    return a -> yaad.computeIfAbsent(a, f);
}

void main() {
    var f = cache((Integer x) -> {
        IO.print("(hisaab) ");
        return x * x;
    });
    IO.println(f.apply(9) + " " + f.apply(9));
}
```
### Q36.1
```java
void main() {
    IO.println(IntStream.rangeClosed(1, 20).filter(x -> x % 3 == 0)
        .map(x -> x * x).sum());
}
```
### Q36.2
```java
void main() {
    IO.println(Stream.of("Riya", "Kabir", "Zoya", "Anaya")
        .filter(s -> s.length() > 4).map(String::toUpperCase)
        .sorted().toList());
}
```
### Q36.3
```java
void main() {
    IO.println(Arrays.stream("mera chhota sa bageecha hai".split(" "))
        .max(Comparator.comparingInt(String::length)).orElse(""));
}
```
### Q36.4
```java
void main() {
    IO.println(List.of(List.of(1, 2), List.of(2, 3)).stream()
        .flatMap(List::stream).distinct().toList());
}
```
### Q36.5
```java
void main() {
    IO.println(Stream.iterate(1, x -> x * 2).limit(8).toList());
}
```
### Q36.6
```java
void main() {
    IO.println(IntStream.of(1, 4, 6, 7).filter(x -> x % 2 == 0)
        .average().orElse(0));
}
```
### Q36.7
```java
void main() {
    IO.println(Stream.of(3, 1, 2).peek(x -> IO.print("a" + x + " "))
        .sorted().peek(x -> IO.print("b" + x + " ")).toList());
}
```
Bina `sorted` ke ek cheez poori belt paar karti. `sorted` ko **sab** chahiye, isliye pehle saare "a", phir "b".
### Q37.1
```java
void main() {
    IO.println(Stream.of("aam", "seb", "angoor", "santra").collect(
        Collectors.groupingBy(s -> s.charAt(0))));
}
```
### Q37.2
```java
record S(String naam, int marks) {}

void main() {
    IO.println(Stream.of(new S("Riya", 80), new S("Om", 30)).collect(
        Collectors.partitioningBy(s -> s.marks() >= 40,
            Collectors.mapping(S::naam, Collectors.toList()))));
}
```
### Q37.3
```java
void main() {
    String t = "chai pani chai doodh pani chai lassi";
    Arrays.stream(t.split(" "))
        .collect(Collectors.groupingBy(s -> s, TreeMap::new,
                                       Collectors.counting()))
        .entrySet().stream()
        .sorted(Map.Entry.<String, Long>comparingByValue().reversed())
        .limit(3).forEach(IO::println);
}
```
### Q37.4
```java
record S(String naam, int kaksha, int marks) {}

void main() {
    var m = Stream.of(new S("Riya", 5, 80), new S("Om", 5, 90),
                      new S("Zoya", 6, 70)).collect(Collectors.toMap(
        S::kaksha, s -> s,
        BinaryOperator.maxBy(Comparator.comparingInt(S::marks)),
        TreeMap::new));
    m.forEach((k, s) -> IO.println(k + " " + s.naam()));
}
```
### Q37.5
```java
record B(String sheher, int rs) {}

void main() {
    var m = Stream.of(new B("Pune", 100), new B("Pune", 201),
                      new B("Delhi", 50)).collect(Collectors.groupingBy(
        B::sheher, TreeMap::new, Collectors.averagingInt(B::rs)));
    m.forEach((k, v) -> IO.println("%s %.1f".formatted(k, v)));
}
```
### Q38.1
```java
Optional<Integer> number(String s) {
    try { return Optional.of(Integer.parseInt(s)); }
    catch (NumberFormatException e) { return Optional.empty(); }
}

void main() { IO.println(number("5") + " " + number("x")); }
```
### Q38.2
```java
String z(List<String> l) {
    return l.stream().filter(s -> s.startsWith("Z")).findFirst()
        .map(String::toUpperCase).orElse("KOI NAHI");
}

void main() {
    IO.println(z(List.of("Om", "Zoya")) + " " + z(List.of("Om")));
}
```
### Q38.3
```java
record Pata(String sheher) {}
record User(String naam, Pata pata) {}

String sheher(User u) {
    return Optional.ofNullable(u).map(User::pata).map(Pata::sheher)
        .orElse("pata nahi");
}

void main() {
    IO.println(sheher(new User("Riya", new Pata("Pune"))) + ", "
               + sheher(new User("Om", null)) + ", " + sheher(null));
}
```
### Q38.4
```java
void main() {
    var l = List.of(Optional.of(1), Optional.<Integer>empty(),
                    Optional.of(3));
    IO.println(l.stream().flatMap(Optional::stream).toList());
}
```
### Q39.1
```java
void main() {
    var p = Period.between(LocalDate.of(2015, 3, 31),
                           LocalDate.of(2026, 1, 5));
    IO.println("%d saal %d mahine %d din".formatted(
        p.getYears(), p.getMonths(), p.getDays()));
}
```
Asli aaj ke liye `LocalDate.now()`.
### Q39.2
```java
void main() {
    IO.println(LocalDate.of(2026, 1, 7).with(
        TemporalAdjusters.next(DayOfWeek.MONDAY)));
}
```
### Q39.3
```java
void main() {
    IO.println(LocalDate.of(2026, 1, 1)
        .datesUntil(LocalDate.of(2026, 2, 1))
        .filter(d -> d.getDayOfWeek() == DayOfWeek.SUNDAY).toList());
}
```
### Q39.4
```java
void main() {
    var udi = ZonedDateTime.of(2026, 1, 15, 14, 30, 0, 0,
                               ZoneId.of("Asia/Kolkata"));
    IO.println(udi.plusHours(9)
        .withZoneSameInstant(ZoneId.of("Europe/London")).toLocalTime());
}
```
### Q39.5
```java
long fine(LocalDate li, LocalDate di) {
    return 2 * Math.max(0, ChronoUnit.DAYS.between(li, di) - 14);
}

void main() {
    var li = LocalDate.of(2026, 1, 1);
    IO.println(fine(li, li.plusDays(10)) + " "
               + fine(li, li.plusDays(20)));
}
```
### R5.1
`map`: ek aata hai, ek jaata hai. `["a b", "c"]` se do arrays. `flatMap`: andar ki cheezein bahar nikaal kar ek belt, `[a, b, c]`.
### R5.2
Beech ke kadam tab tak nahi chalte jab tak aakhri kadam na aaye, aur jitni zaroorat utni hi cheezein dekhi jaati hain.
### R5.3
`orElse` ka hisaab hamesha chalta hai, `orElseGet` ka sirf khaali hone par. Database call ya mehanga kaam ho to `orElseGet`.
### R5.4
4. Sorted 1, 4, 5. Ek chhoda, pehla 4.
### R5.5
`Supplier`, `Predicate`, `Consumer`, `Function`.
### R5.6
```java
void main() {
    IO.println("banana".chars().mapToObj(c -> (char) c).collect(
        Collectors.groupingBy(c -> c, TreeMap::new,
                              Collectors.counting())));
}
```
### P5
```java
record Bikri(LocalDate din, String sheher, String cheez, int rs) {}

Optional<Bikri> padho(String line) {
    try {
        String[] t = line.split(",");
        return Optional.of(new Bikri(LocalDate.parse(t[0]), t[1], t[2],
                                     Integer.parseInt(t[3])));
    } catch (DateTimeParseException | NumberFormatException
             | ArrayIndexOutOfBoundsException e) {
        return Optional.empty();
    }
}

int kul(List<Bikri> l) { return l.stream().mapToInt(Bikri::rs).sum(); }

TreeMap<YearMonth, Integer> mahine(List<Bikri> l) {
    return l.stream().collect(Collectors.groupingBy(
        b -> YearMonth.from(b.din()), TreeMap::new,
        Collectors.summingInt(Bikri::rs)));
}

String topCheez(List<Bikri> l) {
    return l.stream().collect(Collectors.groupingBy(
            Bikri::cheez, Collectors.summingInt(Bikri::rs)))
        .entrySet().stream().max(Map.Entry.comparingByValue())
        .map(e -> e.getKey() + " (" + e.getValue() + ")").orElse("-");
}

Map<String, Integer> sabseBada(List<Bikri> l) {
    return l.stream().collect(Collectors.toMap(
        Bikri::sheher, Bikri::rs, Math::max, TreeMap::new));
}

int ravivar(List<Bikri> l) {
    return kul(l.stream().filter(
        b -> b.din().getDayOfWeek() == DayOfWeek.SUNDAY).toList());
}

void main() throws IOException {
    Path p = Path.of("bikri.csv");
    Files.writeString(p, """
        2026-01-04,Delhi,chai,400
        2026-01-10,Pune,samosa,600
        2026-01-20,Delhi,lassi,150
        2026-02-01,Pune,lassi,300
        2026-02-30,Pune,chai,abc
        2026-02-05,Delhi,chai,700
        2026-02-12,Pune,samosa,300
        """);
    var lines = Files.readAllLines(p);
    var l = lines.stream().map(this::padho).flatMap(Optional::stream)
        .toList();
    IO.println("Kharab lines: " + (lines.size() - l.size()));
    IO.println("Kul: " + kul(l));
    IO.println("Mahine: " + mahine(l));
    IO.println("Top cheez: " + topCheez(l));
    IO.println("Sheher ka sabse bada order: " + sabseBada(l));
    IO.println("Ravivar ki bikri: " + ravivar(l));

    var m = List.copyOf(mahine(l).values());       // extra challenge
    for (int i = 1; i < m.size(); i++)
        IO.println("Badhat: %.1f%%".formatted(
            (m.get(i) - m.get(i - 1)) * 100.0 / m.get(i - 1)));
}
```
