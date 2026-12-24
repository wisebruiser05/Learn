### Q9.1
```spring file=Kitaab.java
import jakarta.persistence.*;
import org.springframework.data.jpa.repository.JpaRepository;

@Entity
class Kitaab {
    @Id @GeneratedValue Long id;
    String naam;
    protected Kitaab() {}
    Kitaab(String naam) { this.naam = naam; }
}

interface KitaabRepo extends JpaRepository<Kitaab, Long> {}
```
```spring app
import java.util.List;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final KitaabRepo repo;
    Dekho(KitaabRepo repo) { this.repo = repo; }
    public void run(String... a) {
        var teen = repo.saveAll(List.of(new Kitaab("A"), new Kitaab("B"),
                                        new Kitaab("C")));
        repo.delete(teen.getFirst());
        IO.println(repo.count());
    }
}
```
### Q9.2
```spring file=User.java
import jakarta.persistence.*;
import org.springframework.data.jpa.repository.JpaRepository;

@Entity
@Table(name = "app_user")               // user kai database mein reserved
class User {
    @Id @GeneratedValue Long id;
    @Column(unique = true, nullable = false) String email;
    protected User() {}
    User(String email) { this.email = email; }
}

interface UserRepo extends JpaRepository<User, Long> {}
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final UserRepo repo;
    Dekho(UserRepo repo) { this.repo = repo; }
    public void run(String... a) {
        repo.save(new User("r@x.in"));
        try { repo.save(new User("r@x.in")); }
        catch (DataIntegrityViolationException e) {
            IO.println(e.getClass().getSimpleName());
        }
    }
}
```
### Q9.3
```spring file=Saamaan.java
import jakarta.persistence.*;
import org.springframework.data.jpa.repository.JpaRepository;

enum Haal { NAYA, PURANA }

@Entity
class Saamaan {
    @Id @GeneratedValue Long id;
    @Enumerated(EnumType.STRING) Haal haal;
    protected Saamaan() {}
    Saamaan(Haal h) { haal = h; }
}

interface SaamaanRepo extends JpaRepository<Saamaan, Long> {}
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final SaamaanRepo repo;
    private final JdbcClient db;
    Dekho(SaamaanRepo r, JdbcClient d) { repo = r; db = d; }
    public void run(String... a) {
        repo.save(new Saamaan(Haal.PURANA));
        IO.println(db.sql("select haal from saamaan")
            .query(String.class).single());
    }
}
```
Default number (0, 1) rakhta hai. Enum ka kram badla to purana data galat ho jayega.
### Q9.4
JPA: niyam (interfaces). Hibernate: un niyamon ko poora karne wali library. Spring Data JPA: uske upar, repository ka code khud banane wala.
### Q9.5
```spring file=Note.java
import jakarta.persistence.*;
import java.time.Instant;
import org.hibernate.annotations.CreationTimestamp;
import org.springframework.data.jpa.repository.JpaRepository;

@Entity
class Note {
    @Id @GeneratedValue Long id;
    @CreationTimestamp Instant banaKab;
}

interface NoteRepo extends JpaRepository<Note, Long> {}
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final NoteRepo repo;
    Dekho(NoteRepo repo) { this.repo = repo; }
    public void run(String... a) {
        IO.println(repo.save(new Note()).banaKab != null);
    }
}
```
### Q10.1
```spring file=Student.java
import jakarta.persistence.*;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

@Entity
class Student {
    @Id @GeneratedValue Long id;
    int marks;
    protected Student() {}
    Student(int m) { marks = m; }
}

interface StudentRepo extends JpaRepository<Student, Long> {
    List<Student> findTop3ByOrderByMarksDesc();
}
```
```spring app
import java.util.stream.IntStream;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final StudentRepo repo;
    Dekho(StudentRepo repo) { this.repo = repo; }
    public void run(String... a) {
        IntStream.of(40, 90, 70, 85).forEach(
            m -> repo.save(new Student(m)));
        IO.println(repo.findTop3ByOrderByMarksDesc().stream()
            .map(s -> s.marks).toList());
    }
}
```
### Q10.2
```spring file=Student.java
import jakarta.persistence.*;
import org.springframework.data.jpa.repository.JpaRepository;

@Entity
class Student {
    @Id @GeneratedValue Long id;
    String naam;
    int marks;
    protected Student() {}
    Student(String n, int m) { naam = n; marks = m; }
}

interface StudentRepo extends JpaRepository<Student, Long> {}
```
```spring
import java.util.*;
import org.springframework.boot.CommandLineRunner;
import org.springframework.data.domain.Pageable;
import org.springframework.web.bind.annotation.*;

record Panna(List<String> naam, long kul) {}

@RestController
class C implements CommandLineRunner {
    private final StudentRepo repo;
    C(StudentRepo repo) { this.repo = repo; }
    public void run(String... a) {
        repo.saveAll(List.of(new Student("Riya", 90),
            new Student("Om", 60), new Student("Zoya", 95)));
    }
    @GetMapping("/student")
    Panna list(Pageable p) {
        var page = repo.findAll(p);
        return new Panna(page.map(s -> s.naam).getContent(),
                         page.getTotalElements());
    }
}
```
```try
GET /student?page=0&size=2&sort=marks,desc
```
`size` ki upar ki had Spring khud rakhta hai (2000). `spring.data.web.pageable.max-page-size` se kam karo.
### Q10.3
```spring file=Student.java
import jakarta.persistence.*;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

@Entity
class Student {
    @Id @GeneratedValue Long id;
    String naam;
    String sheher;
    int marks;
    protected Student() {}
    Student(String n, String s, int m) {
        naam = n;
        sheher = s;
        marks = m;
    }
}

interface StudentRepo extends JpaRepository<Student, Long> {
    @Query("""
        select s.sheher || ': ' || s.naam from Student s
        where s.marks = (select max(x.marks) from Student x
                         where x.sheher = s.sheher)
        order by s.sheher""")
    List<String> toppers();
}
```
```spring app
import java.util.List;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final StudentRepo repo;
    Dekho(StudentRepo repo) { this.repo = repo; }
    public void run(String... a) {
        repo.saveAll(List.of(new Student("Riya", "Pune", 90),
            new Student("Zoya", "Pune", 70),
            new Student("Om", "Goa", 60)));
        IO.println(repo.toppers());
    }
}
```
### Q10.4
`Page` kul ginti bhi laata hai (ek aur `count` query). `Slice` sirf batata hai "aage aur hai ya nahi". "Aur dikhao" button ke liye Slice sasta.
### Q10.5
App **shuru hi nahi hogi**: "No property 'nam' found for type 'Student'". Achha hai, chalte waqt nahi, shuru mein pakda.
### Q11.1
```spring file=Post.java
import jakarta.persistence.*;
import java.util.*;
import org.springframework.data.jpa.repository.JpaRepository;

@Entity
class Post {
    @Id @GeneratedValue Long id;
    @OneToMany(mappedBy = "post", cascade = CascadeType.ALL,
               orphanRemoval = true)
    List<Comment> comments = new ArrayList<>();
    Post jodo(String t) {
        comments.add(new Comment(t, this));
        return this;
    }
}

@Entity
class Comment {
    @Id @GeneratedValue Long id;
    String text;
    @ManyToOne(fetch = FetchType.LAZY) Post post;
    protected Comment() {}
    Comment(String t, Post p) { text = t; post = p; }
}

interface PostRepo extends JpaRepository<Post, Long> {}
interface CommentRepo extends JpaRepository<Comment, Long> {}
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final PostRepo posts;
    private final CommentRepo comments;
    Dekho(PostRepo p, CommentRepo c) { posts = p; comments = c; }
    public void run(String... a) {
        var p = posts.save(new Post().jodo("wah").jodo("mast"));
        IO.println(comments.count());
        posts.deleteById(p.id);
        IO.println(comments.count());
    }
}
```
### Q11.2
```spring file=Teacher.java
import jakarta.persistence.*;
import java.util.*;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;

@Entity
class Teacher {
    @Id @GeneratedValue Long id;
    @OneToMany(mappedBy = "teacher", cascade = CascadeType.ALL)
    List<Bachcha> bachche = new ArrayList<>();
    Teacher jodo() { bachche.add(new Bachcha(this)); return this; }
}

@Entity
class Bachcha {
    @Id @GeneratedValue Long id;
    @ManyToOne(fetch = FetchType.LAZY) Teacher teacher;
    protected Bachcha() {}
    Bachcha(Teacher t) { teacher = t; }
}

interface TeacherRepo extends JpaRepository<Teacher, Long> {
    @Override
    @EntityGraph(attributePaths = "bachche")
    List<Teacher> findAll();
}
```
```properties file=res/application.properties
spring.jpa.properties.hibernate.generate_statistics=true
```
```spring app
import jakarta.persistence.EntityManagerFactory;
import org.hibernate.SessionFactory;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final TeacherRepo repo;
    private final EntityManagerFactory emf;
    Dekho(TeacherRepo r, EntityManagerFactory e) { repo = r; emf = e; }
    public void run(String... a) {
        for (int i = 0; i < 5; i++) repo.save(new Teacher().jodo());
        var st = emf.unwrap(SessionFactory.class).getStatistics();
        st.clear();
        int n = repo.findAll().stream().mapToInt(
            t -> t.bachche.size()).sum();
        IO.println(n + " bachche, " + st.getPrepareStatementCount()
                   + " query");
    }
}
```
### Q11.3
```spring file=Club.java
import jakarta.persistence.*;
import java.util.*;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

@Entity
class Club {
    @Id String naam;
    protected Club() {}
    Club(String n) { naam = n; }
}

@Entity
class Student {
    @Id String naam;
    @ManyToMany Set<Club> clubs = new HashSet<>();
    protected Student() {}
    Student(String n, Club... c) { naam = n; clubs.addAll(List.of(c)); }
}

interface ClubRepo extends JpaRepository<Club, String> {}
interface StudentRepo extends JpaRepository<Student, String> {
    @Query("select s.naam from Student s join s.clubs c "
           + "where c.naam = :club order by s.naam")
    List<String> club(String club);
}
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final ClubRepo c;
    private final StudentRepo s;
    Dekho(ClubRepo c, StudentRepo s) { this.c = c; this.s = s; }
    public void run(String... a) {
        var chess = c.save(new Club("chess"));
        var naach = c.save(new Club("naach"));
        s.save(new Student("Riya", chess, naach));
        s.save(new Student("Aman", chess));
        IO.println(s.club("chess") + " " + s.club("naach"));
    }
}
```
Beech ki table mein aur column chahiye (kab joda) to `@ManyToMany` ki jagah alag entity banao.
### Q11.4
```spring file=Post.java
import jakarta.persistence.*;
import java.util.*;
import org.springframework.data.jpa.repository.JpaRepository;

@Entity
class Post {
    @Id @GeneratedValue Long id;
    @OneToMany(mappedBy = "post", cascade = CascadeType.ALL,
               orphanRemoval = true)
    List<Comment> comments = new ArrayList<>();
}

@Entity
class Comment {
    @Id @GeneratedValue Long id;
    @ManyToOne(fetch = FetchType.LAZY) Post post;
    protected Comment() {}
    Comment(Post p) { post = p; }
}

interface PostRepo extends JpaRepository<Post, Long> {}
interface CommentRepo extends JpaRepository<Comment, Long> {}
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;
import org.springframework.transaction.support.TransactionTemplate;

@Component
class Dekho implements CommandLineRunner {
    private final PostRepo posts;
    private final CommentRepo comments;
    private final TransactionTemplate tx;
    Dekho(PostRepo p, CommentRepo c, TransactionTemplate t) {
        posts = p;
        comments = c;
        tx = t;
    }
    public void run(String... a) {
        var p = new Post();
        p.comments.add(new Comment(p));
        p.comments.add(new Comment(p));
        Long id = posts.save(p).id;
        tx.executeWithoutResult(t ->
            posts.findById(id).orElseThrow().comments.removeFirst());
        IO.println(comments.count());
    }
}
```
List se nikaala, database se bhi gaya.
### Q11.5
Hibernate samajhta hai yeh alag rishta hai aur ek **teesri table** bana deta hai. Insert bhi zyada. `mappedBy` bolta hai "asli chaabi wahan hai".
### Q12.1
```spring file=Bank.java
import jakarta.persistence.*;
import java.io.IOException;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Entity
class Parchi { @Id @GeneratedValue Long id; }

interface ParchiRepo extends JpaRepository<Parchi, Long> {}

@Service
class Bank {
    private final ParchiRepo repo;
    Bank(ParchiRepo r) { repo = r; }

    @Transactional
    public void dhokha() throws IOException {
        repo.save(new Parchi());
        throw new IOException();
    }
    @Transactional(rollbackFor = Exception.class)
    public void theek() throws IOException {
        repo.save(new Parchi());
        throw new IOException();
    }
}
```
```spring app
import java.io.IOException;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final Bank b;
    private final ParchiRepo repo;
    Dekho(Bank b, ParchiRepo repo) { this.b = b; this.repo = repo; }
    public void run(String... a) {
        try { b.dhokha(); } catch (IOException e) { }
        IO.println("dhokha: " + repo.count());
        try { b.theek(); } catch (IOException e) { }
        IO.println("theek: " + repo.count());
    }
}
```
Pehla commit ho gaya. Doosra nahi, isliye ginti 1 hi rahi.
### Q12.2
```spring file=Kaam.java
import jakarta.persistence.*;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.*;

@Entity
class Log { @Id @GeneratedValue Long id; }
@Entity
class Parchi { @Id @GeneratedValue Long id; }

interface LogRepo extends JpaRepository<Log, Long> {}
interface ParchiRepo extends JpaRepository<Parchi, Long> {}

@Service
class LogService {
    private final LogRepo repo;
    LogService(LogRepo r) { repo = r; }
    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void likho() { repo.save(new Log()); }
}

@Service
class Kaam {
    private final ParchiRepo repo;
    private final LogService log;
    Kaam(ParchiRepo r, LogService l) { repo = r; log = l; }
    @Transactional
    public void karo() {
        repo.save(new Parchi());
        log.likho();
        throw new IllegalStateException();
    }
}
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final Kaam k;
    private final LogRepo l;
    private final ParchiRepo p;
    Dekho(Kaam k, LogRepo l, ParchiRepo p) {
        this.k = k;
        this.l = l;
        this.p = p;
    }
    public void run(String... a) {
        try { k.karo(); } catch (IllegalStateException e) { }
        IO.println("log " + l.count() + ", parchi " + p.count());
    }
}
```
### Q12.3
```spring file=Bank.java
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.support.*;
import org.springframework.data.jpa.repository.JpaRepository;

@Service
class Bank {
    public boolean bahar() { return andar(); }      // this.andar()

    @Transactional
    public boolean andar() {
        return TransactionSynchronizationManager
            .isActualTransactionActive();
    }
}
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final Bank b;
    Dekho(Bank b) { this.b = b; }
    public void run(String... a) {
        IO.println("seedha: " + b.andar());
        IO.println("this se: " + b.bahar());
    }
}
```
### Q12.4
Optimistic: takraav kam ho to (profile badalna). Pessimistic (`@Lock(PESSIMISTIC_WRITE)`): takraav bahut ho to. Tickets mein aksar sabse achha ek hi SQL: `update seat set bika = true where id = ? and bika = false`, aur dekho 1 line badli ya 0.
### Q13.1
```sql file=res/db/migration/V1__phal.sql
create table phal (naam varchar(50) primary key);
insert into phal values ('aam'), ('seb');
```
```sql file=res/db/migration/V3__rang.sql
alter table phal add column rang varchar(20);
update phal set rang = 'peela' where naam = 'aam';
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final JdbcClient db;
    Dekho(JdbcClient db) { this.db = db; }
    public void run(String... a) {
        db.sql("select * from phal order by naam").query().listOfRows()
            .forEach(IO::println);
    }
}
```
### Q13.2
1. Naya column jodo. 2. App dono mein likhe. 3. Purana data naye mein copy. 4. App naye se padhe. 5. Agli release mein purana hatao. Ek saath badla to purani chalti app toot jayegi.
### Q13.3
```sql file=res/db/migration/V1__phal.sql
create table phal (
    id bigint generated by default as identity primary key,
    naam varchar(50)
);
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.jdbc.support.GeneratedKeyHolder;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final JdbcClient db;
    Dekho(JdbcClient db) { this.db = db; }
    public void run(String... a) {
        var chaabi = new GeneratedKeyHolder();
        db.sql("insert into phal (naam) values (:n)").param("n", "aam")
            .update(chaabi, "id");
        IO.println("id " + chaabi.getKey());
    }
}
```
### Q13.4
JPA: roz ka save, badlo, rishte. `JdbcClient`: reports, bade SQL, tezi. Seedha JDBC: lagbhag kabhi nahi, bas andar kya hota hai yeh samajhne ke liye.
### R3.1
Transaction ke andar layi hui entity badli to commit par Hibernate khud `update` bhejta hai.
### R3.2
Pakdo: `show-sql` ya statistics mein queries gino. Theek: `join fetch`, `@EntityGraph`, ya DTO query.
### R3.3
Checked exception par rollback nahi; `this.` se bulao to kaam nahi karta; andar dheema kaam (HTTP, email) taala lamba kar deta hai.
### R3.4
```sql norun
select * from student where naam like 'R%' and marks between 40 and 80;
```
### R3.5
```spring file=Product.java
import jakarta.persistence.*;
import org.springframework.data.jpa.repository.*;
import org.springframework.data.jpa.repository.Query;
import org.springframework.transaction.annotation.Transactional;

@Entity
class Product {
    @Id @GeneratedValue Long id;
    int paise;
    protected Product() {}
    Product(int p) { paise = p; }
}

interface ProductRepo extends JpaRepository<Product, Long> {
    @Transactional
    @Modifying(clearAutomatically = true)
    @Query("update Product p set p.paise = p.paise * 110 / 100")
    int badhao();
}
```
```spring app
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
class Dekho implements CommandLineRunner {
    private final ProductRepo repo;
    Dekho(ProductRepo r) { repo = r; }
    public void run(String... a) {
        repo.save(new Product(1000));
        IO.println(repo.badhao() + " badla, ab "
                   + repo.findAll().getFirst().paise);
    }
}
```
### P3
```sql file=res/db/migration/V1__library.sql
create table kitaab (
    id bigint generated by default as identity primary key,
    naam varchar(100) not null,
    bahar boolean default false not null,
    version int default 0 not null
);
create table udhaar (
    id bigint generated by default as identity primary key,
    kitaab_id bigint not null references kitaab(id),
    member varchar(50) not null,
    liya timestamp with time zone not null,
    wapas timestamp with time zone
);
insert into kitaab (naam) values ('Godan'), ('Gaban');
```
```properties file=res/application.properties
spring.jpa.hibernate.ddl-auto=validate
spring.jpa.open-in-view=false
spring.mvc.problemdetails.enabled=true
```
```spring file=Kitaab.java
import jakarta.persistence.*;

@Entity
class Kitaab {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) Long id;
    String naam;
    boolean bahar;
    @Version int version;                // do log ek saath? ek hi jeetega

    void lautAayi() { bahar = false; }
}
```
```spring file=Udhaar.java
import jakarta.persistence.*;
import java.time.Instant;

@Entity
class Udhaar {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) Long id;
    @ManyToOne(fetch = FetchType.LAZY, optional = false) Kitaab kitaab;
    String member;
    Instant liya = Instant.now();
    Instant wapas;
    protected Udhaar() {}
    Udhaar(Kitaab k, String m) { kitaab = k; member = m; }
}
```
```spring file=Library.java
import java.time.Instant;
import java.util.List;
import org.springframework.data.domain.Limit;
import org.springframework.data.jpa.repository.*;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

record Top(String naam, long baar) {}

interface KitaabRepo extends JpaRepository<Kitaab, Long> {}
interface UdhaarRepo extends JpaRepository<Udhaar, Long> {
    @Query("select k.naam, count(u) from Udhaar u join u.kitaab k "
           + "group by k.id, k.naam order by count(u) desc")
    List<Top> top(Limit had);
}

@Service
class Library {
    private final KitaabRepo kitaabein;
    private final UdhaarRepo udhaar;
    Library(KitaabRepo k, UdhaarRepo u) { kitaabein = k; udhaar = u; }

    static ResponseStatusException error(HttpStatus s, String m) {
        return new ResponseStatusException(s, m);
    }

    @Transactional
    public Long lo(long id, String member) {
        var k = kitaabein.findById(id).orElseThrow(
            () -> error(HttpStatus.NOT_FOUND, "kitaab nahi"));
        if (k.bahar) throw error(HttpStatus.CONFLICT, "pehle se bahar");
        k.bahar = true;
        return udhaar.save(new Udhaar(k, member)).id;
    }

    @Transactional
    public void wapas(long id) {
        var u = udhaar.findById(id).orElseThrow(
            () -> error(HttpStatus.NOT_FOUND, "udhaar nahi"));
        if (u.wapas != null)
            throw error(HttpStatus.CONFLICT, "de chuke ho");
        u.wapas = Instant.now();
        u.kitaab.lautAayi();          // LAZY hai: field nahi, method!
    }
}
```
```spring file=LibraryController.java
import java.util.*;
import org.springframework.dao.OptimisticLockingFailureException;
import org.springframework.data.domain.*;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;

record Maang(long kitaabId, String member) {}
record KitaabDto(Long id, String naam, boolean bahar) {}
record Panna(List<KitaabDto> kitaab, long kul) {}

@RestController
class LibraryController {
    private final Library library;
    private final KitaabRepo kitaabein;
    private final UdhaarRepo udhaar;
    LibraryController(Library l, KitaabRepo k, UdhaarRepo u) {
        library = l;
        kitaabein = k;
        udhaar = u;
    }

    @PostMapping("/udhaar")
    @ResponseStatus(HttpStatus.CREATED)
    Map<String, Long> lo(@RequestBody Maang m) {
        return Map.of("id", library.lo(m.kitaabId(), m.member()));
    }
    @PostMapping("/udhaar/{id}/wapas")
    void wapas(@PathVariable long id) { library.wapas(id); }

    @GetMapping("/kitaab")
    Panna list(Pageable p) {
        var page = kitaabein.findAll(p);
        var dto = page.map(k -> new KitaabDto(k.id, k.naam, k.bahar));
        return new Panna(dto.getContent(), page.getTotalElements());
    }
    @GetMapping("/top")
    List<Top> top() { return udhaar.top(Limit.of(1)); }

    @ExceptionHandler
    ProblemDetail takraav(OptimisticLockingFailureException e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.CONFLICT,
            "Abhi kisi aur ne le li");
    }
}
```
```try
POST /udhaar {"kitaabId":1,"member":"Riya"}
POST /udhaar {"kitaabId":1,"member":"Aman"}
POST /udhaar/1/wapas
GET /kitaab?page=0&size=1
GET /top
```
`u.kitaab.bahar = false` likhte to **kuch nahi badalta**: LAZY object ek khol hai aur field khol par lag jaati. Method khol ke andar tak jaata hai.

Asli PostgreSQL par "ek hi baar bahar" ka aur pakka taala: `create unique index on udhaar (kitaab_id) where wapas is null`.
