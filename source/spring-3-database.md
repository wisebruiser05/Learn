# Part 3: Database

## 9. JPA: class hi table

### Kahani
JDBC mein tum khud har dabba utha kar almari mein rakhte the. **JPA** ek naukar hai: "Yeh Student rakh do", "Student 5 lao". Almari ka taala, khaana, sab woh dekhta hai.

### Matlab kya hai
- **JPA** = niyamon ki kitaab. **Hibernate** = jo asli kaam karta hai.
- `@Entity` = yeh class ek table hai. Object = ek line.
- `@Id`, `@GeneratedValue` = pehchaan, database khud dega.
- **`JpaRepository<Student, Long>`** = sirf interface likho, `save`, `findById`, `findAll`, `deleteById` muft.
- **Dirty checking** = transaction ke andar object badlo, `save` bina bhi database badal jaata hai.

`starter-data-jpa` aur ek driver chahiye. Yahan **H2** hai, memory wala chhota database. Asli mein PostgreSQL ka driver aur `spring.datasource.url`.

### Code
```spring file=Student.java
import jakarta.persistence.*;

@Entity
class Student {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 50)
    private String naam;
    private int marks;

    protected Student() {}                    // JPA ko chahiye

    Student(String naam, int marks) {
        this.naam = naam;
        this.marks = marks;
    }

    Long getId() { return id; }
    String getNaam() { return naam; }
    int getMarks() { return marks; }
    void setMarks(int m) { marks = m; }
}
```

```spring file=StudentRepo.java
import org.springframework.data.jpa.repository.JpaRepository;

interface StudentRepo extends JpaRepository<Student, Long> {}
```

```properties file=res/application.properties
spring.jpa.show-sql=true
spring.jpa.open-in-view=false
```

```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;
import org.springframework.transaction.support.TransactionTemplate;

@Component
class Dekho implements CommandLineRunner {
    private final StudentRepo repo;
    private final TransactionTemplate tx;
    Dekho(StudentRepo repo, TransactionTemplate tx) {
        this.repo = repo;
        this.tx = tx;
    }

    public void run(String... args) {
        Long id = repo.save(new Student("Riya", 80)).getId();
        IO.println("id mili: " + id);
        tx.executeWithoutResult(t ->
            repo.findById(id).orElseThrow().setMarks(95));  // save nahi!
        IO.println(repo.findById(id).orElseThrow().getMarks());
        IO.println(repo.count() + " student");
    }
}
```

### Line by line
- Pehli lines mein Hibernate ne khud table banayi (sirf memory database mein default).
- `save` par `insert`, `findById` par `select`. SQL humne nahi likha.
- `setMarks` ke baad `save` nahi, phir bhi `update` gaya. Yahi dirty checking.

### Galti mat karna
Record `@Entity` nahi ban sakta: JPA ko khaali constructor aur badalne layak fields chahiye. Record DTO ke liye rakho. Aur production mein `ddl-auto=update` par bharosa mat karo, Chapter 13 wali migrations lo.

### Yaad rakho
Entity = line, Repository = almari ka naukar.

### Practice
Q9.1 `Kitaab` entity aur repo. 3 save karo, ek hatao, ginti batao.
Q9.2 `email` column unique karo. Do baar wahi daalne par kaunsi exception?
Q9.3 `enum Haal { NAYA, PURANA }` field ko text ke roop mein rakho.
Q9.4 JPA, Hibernate, Spring Data JPA: kaun kya hai?
Q9.5 `@CreationTimestamp` se `banaKab` khud bhare.

## 10. Queries aur Pages

### Kahani
Naukar itna samajhdaar ki **naam se kaam samajh le**: "findByNaam" suna aur naam se dhoondh laya. Lamba kaam ho to parchi par likh do: `@Query`.

### Matlab kya hai

| Method naam | Matlab |
|---|---|
| `findByNaam(x)` | naam = x |
| `findByMarksGreaterThan(x)` | marks > x |
| `findByNaamContainingIgnoreCase(x)` | andar ho |
| `countByMarksLessThan(x)` | ginti |
| `existsByNaam(x)` | hai ya nahi |

- **`Pageable`** = kaunsa page, kitne, kis kram mein.
- **`@Query`** = JPQL (class ke naam se) ya `nativeQuery = true` (asli SQL).
- **Projection** = poori entity nahi, sirf chahiye wali cheezein record mein.

### Code
```spring file=Student.java
import jakarta.persistence.*;

@Entity
class Student {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    Long id;
    String naam;
    String sheher;
    int marks;
    protected Student() {}
    Student(String naam, String sheher, int marks) {
        this.naam = naam;
        this.sheher = sheher;
        this.marks = marks;
    }
    @Override public String toString() { return naam + ":" + marks; }
}
```

```spring file=StudentRepo.java
import java.util.List;
import org.springframework.data.domain.*;
import org.springframework.data.jpa.repository.*;

record SheherAvg(String sheher, Double avg) {}

interface StudentRepo extends JpaRepository<Student, Long> {
    List<Student> findBySheherAndMarksGreaterThan(String s, int m);
    boolean existsByNaamIgnoreCase(String naam);
    Page<Student> findByMarksGreaterThan(int m, Pageable p);

    @Query("""
        select s.sheher, avg(s.marks) from Student s
        group by s.sheher order by s.sheher""")
    List<SheherAvg> average();

    @Modifying
    @Query("update Student s set s.marks = s.marks + :n "
           + "where s.marks < 40")
    int grace(int n);
}
```

```spring app
import java.util.List;
import org.springframework.boot.CommandLineRunner;
import org.springframework.data.domain.*;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

@Component
class Dekho implements CommandLineRunner {
    private final StudentRepo repo;
    Dekho(StudentRepo repo) { this.repo = repo; }

    @Transactional
    public void run(String... args) {
        repo.saveAll(List.of(new Student("Riya", "Pune", 90),
            new Student("Aman", "Delhi", 35),
            new Student("Zoya", "Pune", 70),
            new Student("Om", "Delhi", 60)));
        IO.println(repo.findBySheherAndMarksGreaterThan("Pune", 80));
        IO.println(repo.existsByNaamIgnoreCase("RIYA"));
        var p = repo.findByMarksGreaterThan(0,
            PageRequest.of(0, 2, Sort.by("marks").descending()));
        IO.println(p.getContent() + " page 1/" + p.getTotalPages()
                   + ", kul " + p.getTotalElements());
        IO.println(repo.average());
        IO.println(repo.grace(5) + " ko grace mila");
    }
}
```

### Line by line
- `findBySheherAndMarksGreaterThan` ka code Spring ne naam padh kar banaya.
- `PageRequest.of(0, 2, ...)` = pehla page (0 se ginti), 2 har page.
- `@Modifying` = yeh query badalti hai. Transaction ke andar hi chalegi.

### Galti mat karna
`findAll()` ke baad Java mein `filter` mat karo. 10 lakh lines memory mein aa jayengi. Chhaantna database ka kaam hai. Aur `@Query` mein text `+` se mat jodo, `:n` jaise parameter do (injection!).

### Yaad rakho
Chhota sawaal naam se, bada `@Query` se, lambi list `Pageable` se.

### Practice
Q10.1 `findTop3ByOrderByMarksDesc` banao aur chalao.
Q10.2 Controller: `/student?page=0&size=2&sort=marks,desc` seedha `Pageable` le.
Q10.3 Sabse zyada marks wala har sheher ka, native SQL ya JPQL se.
Q10.4 `Page` aur `Slice` mein farak?
Q10.5 Naam galat likho: `findByNam`. Kya hoga aur kab?

## 11. Relations aur N+1 ki bimari

### Kahani
Ek teacher, kai bachche. Teacher ka naam jaanne ke liye tum **har bachche ke ghar alag chakkar** lagao: 30 bachche, 30 chakkar. Samajhdaar ek hi baar mein poori list laata hai. 30 chakkar wali bimari ka naam **N+1**.

### Matlab kya hai
- `@ManyToOne` = kai bachche, ek teacher. Table mein `teacher_id`.
- `@OneToMany(mappedBy = "teacher")` = ulti taraf se dekho. Naya column nahi banta.
- `@ManyToMany` = bachche aur clubs, beech mein teesri table.
- **LAZY** = tab lao jab maange. **EAGER** = hamesha saath lao.
- `cascade` = teacher save/delete to bachche bhi. `orphanRemoval` = list se hata to line bhi hati.

### Code
```spring file=Teacher.java
import jakarta.persistence.*;
import java.util.*;

@Entity
class Teacher {
    @Id @GeneratedValue Long id;
    String naam;

    @OneToMany(mappedBy = "teacher", cascade = CascadeType.ALL,
               orphanRemoval = true)
    List<Bachcha> bachche = new ArrayList<>();

    protected Teacher() {}
    Teacher(String naam) { this.naam = naam; }
    Teacher jodo(String naam) {
        bachche.add(new Bachcha(naam, this));    // dono taraf jodo
        return this;
    }
}
```

```spring file=Bachcha.java
import jakarta.persistence.*;

@Entity
class Bachcha {
    @Id @GeneratedValue Long id;
    String naam;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    Teacher teacher;

    protected Bachcha() {}
    Bachcha(String naam, Teacher t) {
        this.naam = naam;
        this.teacher = t;
    }
}
```

```spring file=TeacherRepo.java
import java.util.List;
import org.springframework.data.jpa.repository.*;

interface TeacherRepo extends JpaRepository<Teacher, Long> {
    @Query("select t from Teacher t left join fetch t.bachche")
    List<Teacher> sabSaath();
}
```

```properties file=res/application.properties
spring.jpa.properties.hibernate.generate_statistics=true
```

```spring app
import jakarta.persistence.*;
import java.util.List;
import org.hibernate.SessionFactory;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;
import org.springframework.transaction.support.TransactionTemplate;

@Component
class Dekho implements CommandLineRunner {
    private final TeacherRepo repo;
    private final TransactionTemplate tx;
    private final EntityManagerFactory emf;
    Dekho(TeacherRepo r, TransactionTemplate tx, EntityManagerFactory e) {
        repo = r;
        this.tx = tx;
        emf = e;
    }

    void gino(String kya, java.util.function.Supplier<List<Teacher>> s) {
        var st = emf.unwrap(SessionFactory.class).getStatistics();
        st.clear();
        int n = tx.execute(t -> s.get().stream()
            .mapToInt(x -> x.bachche.size()).sum());
        IO.println(kya + ": " + n + " bachche, "
                   + st.getPrepareStatementCount() + " query");
    }

    public void run(String... args) {
        for (int i = 1; i <= 5; i++)
            repo.save(new Teacher("T" + i).jodo("a").jodo("b"));
        gino("findAll", repo::findAll);
        gino("join fetch", repo::sabSaath);
        try {
            repo.findAll().getFirst().bachche.size();
        } catch (org.hibernate.LazyInitializationException e) {
            IO.println("Transaction ke bahar: Lazy error");
        }
    }
}
```

### Line by line
- `findAll`: 1 query teachers ki + 5 har teacher ke bachchon ki = **6**. 1000 teacher hote to 1001!
- `join fetch` ne sab ek hi query mein laaya.
- Transaction band, phir lazy list maangi to error. Zaroori cheez andar hi laao, ya DTO banao.

### Galti mat karna
Entity ko seedha JSON mat banao: teacher → bachche → teacher → ... ghoomta rahega. DTO do. Aur `@ManyToOne` default **EAGER** hota hai, hamesha `LAZY` likho.

Ek chhupa jaal: LAZY object asli nahi, ek **khol** hai. `bachcha.teacher.naam` seedha field se padho to `null` mil sakta hai, aur `teacher.naam = "x"` khol par hi reh jaata hai. Isliye entity mein field `private` rakho aur getter/method se baat karo.

### Yaad rakho
LAZY rakho, zaroorat par `join fetch`. Queries gino!

### Practice
Q11.1 `Post` aur `Comment` banao. Post hatao to comments bhi hatein.
Q11.2 `@EntityGraph` se wahi N+1 theek karo.
Q11.3 `Student` aur `Club` ka `@ManyToMany`. Ek club ke bachche nikaalo.
Q11.4 `orphanRemoval` ko chala kar dikhao.
Q11.5 `mappedBy` na likho to kya hota hai?

## 12. Transactions: sab ya kuch nahi

### Kahani
Riya ne Aman ko 100 bheje. Riya ke 100 kate, aur bijli chali gayi. Aman ko nahi mile! **Transaction**: dono kaam hon, ya dono na hon.

### Matlab kya hai
- `@Transactional` method shuru par `begin`, theek khatam par `commit`, RuntimeException par `rollback`.
- **Checked exception** par default rollback **nahi** hota! `rollbackFor` do.
- `readOnly = true` = sirf padhna, thoda tez.
- **`@Version`** (optimistic lock) = kisi aur ne beech mein badla to error.

### Code
```spring file=Khaata.java
import jakarta.persistence.*;

@Entity
class Khaata {
    @Id String naam;
    int rs;
    @Version int version;
    protected Khaata() {}
    Khaata(String naam, int rs) { this.naam = naam; this.rs = rs; }
}
```

```spring file=Bank.java
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

interface KhaataRepo extends JpaRepository<Khaata, String> {}

@Service
class Bank {
    private final KhaataRepo repo;
    Bank(KhaataRepo repo) { this.repo = repo; }

    @Transactional
    public void bhejo(String se, String ko, int rs) {
        var a = repo.findById(se).orElseThrow();
        a.rs -= rs;
        repo.saveAndFlush(a);                   // database mein kat gaya
        var b = repo.findById(ko).orElseThrow();  // yahan toot sakta hai
        b.rs += rs;
    }
}
```

```spring app
import java.util.*;
import org.springframework.boot.CommandLineRunner;
import org.springframework.dao.OptimisticLockingFailureException;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final Bank bank;
    private final KhaataRepo repo;
    Dekho(Bank bank, KhaataRepo repo) {
        this.bank = bank;
        this.repo = repo;
    }

    void dikhao(String s) {
        IO.println(s + ": " + repo.findAll().stream()
            .map(k -> k.naam + "=" + k.rs).sorted().toList());
    }

    public void run(String... args) {
        repo.saveAll(List.of(new Khaata("Riya", 500),
                             new Khaata("Aman", 0)));
        bank.bhejo("Riya", "Aman", 100);
        dikhao("Theek");
        try { bank.bhejo("Riya", "Bhoot", 100); }
        catch (NoSuchElementException e) { dikhao("Toota, wapas"); }

        var tab1 = repo.findById("Riya").get();    // do browser tab
        var tab2 = repo.findById("Riya").get();
        tab1.rs = 1;
        repo.save(tab1);
        tab2.rs = 2;
        try { repo.save(tab2); }
        catch (OptimisticLockingFailureException e) {
            IO.println("Kisi ne beech mein badal diya, phir se padho");
        }
    }
}
```

### Line by line
- "Bhoot" nahi mila, exception aayi, Riya ke kate hue 100 bhi **wapas**.
- `@Version` har badlav par badhta hai. tab2 ke paas purana number tha, isliye mana.

### Galti mat karna
Ek hi class ke andar `this.bhejo()` bulane se `@Transactional` kaam **nahi** karta. Spring class ke bahar ek khol (proxy) lagata hai, andar ki call khol se nahi guzarti. Alag bean mein rakho. Aur transaction ke andar email ya dheemi HTTP call mat karo, taala lamba lagega.

### Yaad rakho
Paisa = transaction. Service ke public method par lagao.

### Practice
Q12.1 `IOException` phenko aur dikhao ki commit ho gaya. Phir theek karo.
Q12.2 `REQUIRES_NEW` se log bachao, chahe asli kaam rollback ho.
Q12.3 `this.` wali galti chala kar dikhao.
Q12.4 Optimistic aur pessimistic lock: tickets ki bikri mein kaunsa?

## 13. Flyway: database ka itihaas

### Kahani
Ghar mein naya kamra joda, deewar todi. Har badlav **diary** mein number ke saath: 1, 2, 3. Doosra ghar bana to diary dekh kar bilkul waisa. Flyway wahi diary.

### Matlab kya hai
- Files: `src/main/resources/db/migration/V1__naam.sql`, `V2__...` (do underscore!).
- App shuru hote hi jo nahi chali woh chalti hai, ek hi baar.
- `flyway_schema_history` table mein hisaab.
- `ddl-auto=validate` = Hibernate sirf jaanche, badle nahi.

### Code
```sql file=res/db/migration/V1__phal_table.sql
create table phal (
    id bigint generated by default as identity primary key,
    naam varchar(50) not null
);
insert into phal (naam) values ('aam'), ('kela');
```

```sql file=res/db/migration/V2__daam_jodo.sql
alter table phal add column daam int default 10 not null;
```

```properties file=res/application.properties
spring.jpa.hibernate.ddl-auto=validate
```

```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Component;

record Phal(long id, String naam, int daam) {}

@Component
class Dekho implements CommandLineRunner {
    private final JdbcClient db;
    Dekho(JdbcClient db) { this.db = db; }

    public void run(String... args) {
        db.sql("select * from phal where daam >= :d").param("d", 5)
            .query(Phal.class).list().forEach(IO::println);
        db.sql("""
            select "version", "description" from "flyway_schema_history"
            where "version" is not null order by "installed_rank" """)
            .query().listOfRows().forEach(IO::println);
    }
}
```

### Line by line
- V1 phir V2 khud chali. Purani lines ko `daam` 10 mila.
- **`JdbcClient`** = Spring ka saada SQL tareeka, bina JPA. `:d` parameter, `.query(Phal.class)` record bhar deta hai. Report jaise bade SQL ke liye badhiya.

### Galti mat karna
Chal chuki file **kabhi mat badlo**. Flyway checksum dekhta hai aur app shuru nahi hogi. Galti theek karni ho to V3 banao.

### Yaad rakho
Diary mein purana panna nahi badalte, naya likhte hain.

### Practice
Q13.1 V3: `rang` column jodo, aam ka peela kar do.
Q13.2 Column ka naam badalna hai aur purani app abhi chal rahi hai. Kadam batao.
Q13.3 `JdbcClient` se insert karke nayi id lo.
Q13.4 JPA, `JdbcClient`, JDBC: kab kaunsa?

## Revision Test 3

R3.1 Dirty checking kya hai?
R3.2 N+1 pakdoge kaise aur theek kaise?
R3.3 `@Transactional` ke 3 dhokhe.
R3.4 `findByNaamStartingWithAndMarksBetween` ka SQL likho.
R3.5 `Product` entity + repo + `@Modifying` se sabka daam 10% badhao.

## Project 3: Library Database

**Goal:** Kitaab, member aur udhaar ka asli database wala API.

**Kaise dikhega:**

```text
POST /udhaar {"kitaabId":1,"member":"Riya"}  -> 201
POST /udhaar {"kitaabId":1,"member":"Aman"}  -> 409 pehle se bahar
POST /udhaar/1/wapas                         -> 200
GET /kitaab?page=0&size=1                    -> 1 kitaab, kul 2
```

**Niyam:**

- Tables Flyway se.
- `Udhaar` ka `Kitaab` se `@ManyToOne` LAZY.
- Do log ek saath wahi kitaab maangein to sirf ek ko mile.
- Entity kabhi JSON mein na jaye.

**Steps:**

1. V1 migration aur entities.
2. Repo aur service, transaction ke saath.
3. Controller, DTO, errors.

**Extra challenge:** `GET /top` sabse zyada udhaar li gayi kitaab, ek hi query mein.
