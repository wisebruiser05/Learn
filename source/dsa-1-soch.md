## Is book ko kaise padhein

**DSA** = Data Structures (data rakhne ke dabbe) aur Algorithms (kaam karne ke tareeke). Yeh book dono cheezein sikhati hai: interview ke sawaal hal karna, aur asli project mein sahi dabba chunna.

**Pehle kya aana chahiye?** Python book ke Chapter 1 se 20 tak: loop, list, dictionary, function aur class. Bas itna.

**Har chapter ka tareeka wahi hai:** kahani, matlab, code, line by line, galti, practice.

**Har sawaal teen kadam mein:**

1. Pehle seedha, dheema tareeka.
2. Phir ginti: woh kitne **kadam** leta hai, aur kyun zyada hai. Hum second nahi ginte, kyunki har computer alag hai.
3. Phir behtar tareeka, aur uska kharcha.

**Bharosa mat karo, jaancho.** Tez code aksar chhoti galti chhupa leta hai. Isliye hum use dheeme code se sainkdon random inputs par milate hain. Yeh aadat Chapter 2 se shuru hoti hai.

**Hints:** har sawaal ke neeche hint hai. Pehle 15-20 minute khud socho, phir hint, solution sabse aakhir mein. Kagaz aur pencil saath rakho. DSA screen par kam, kagaz par zyada samajh aata hai.

**Kuch install nahi karna hai.** Sirf Python chahiye. Tests ke liye `pytest`:

```sh norun
python -m venv venv
source venv/bin/activate
pip install pytest
```

**Doosri language mein interview doge?** Idea har jagah wahi hai. Jahan Java ya JavaScript ka auzaar alag hai, wahan ek line mein likha hai.

**Mashhoor sawaalon ke naam:** kahin-kahin "mashhoor naam: Two Sum" jaisa likha milega. Us naam se tum practice sites par wahi idea dhoondh sakte ho. Yahan ke sawaal hamare apne shabdon mein hain.

## Study Plan: tick lagate jao

{{TICKS}}

# Part 1: Soch

## 1. DSA kyun, aur Big-O: mele mein khoya bachcha

### Kahani
Mele mein Chhotu kho gaya. Aman har aadmi se poochta hai: "Chhotu ko dekha?" 100 log hain to 100 sawaal. 10,000 log hain to 10,000 sawaal. Riya seedha mike wale ke paas gayi aur ek baar bola: "Chhotu, gate par aao." Bheed 100 ho ya 10,000, uska kaam ek hi hai. Dono ne sahi kaam kiya. Farak tab dikhta hai jab bheed badhti hai.

### Matlab kya hai
- **Data structure** = data rakhne ka tareeka (line, dabba, ped).
- **Algorithm** = kaam ke pakke kadam.
- **n** = input kitna bada hai. Yahan: bheed.
- **Big-O** = n badhne par kaam **kis raftaar se** badhta hai. Yeh second nahi batata.

| Big-O | Naam | n doguna to kaam | Example |
|---|---|---|---|
| **O(1)** | constant | utna hi | mike, `a[5]` |
| **O(log n)** | log | bas ek kadam aur | har baar aadha hatao |
| **O(n)** | linear | doguna | sabse poocho |
| **O(n log n)** | n log n | doguna se thoda zyada | achha sort |
| **O(n²)** | quadratic | 4 guna | har jodi dekho |
| **O(2^n)** | exponential | **ek** badhao to doguna | har subset |

- **Best case** = kismat achhi (pehla hi aadmi jaanta tha). **Worst case** = kismat kharab. **Average case** = aam din. Sirf "O(n)" bola jaye to aam taur par worst case samjho.
- **Space** = kitni **extra** jagah lagi. Yeh bhi Big-O mein likhte hain.
- **Amortized** = kabhi-kabhi mehnga, par sab baar ka average sasta.

### Code
Second ki jagah **kadam** gino. Har function apne kadam lautata hai:

```python
def log_kadam(n):              # har baar aadha
    k = 0
    while n > 1:
        n //= 2
        k += 1
    return k

def har_jodi(n):               # loop ke andar loop
    k = 0
    for i in range(n):
        for j in range(n):
            k += 1
    return k

def har_subset(n):             # har cheez: lo ya chhodo
    if n == 0:
        return 1
    return har_subset(n - 1) + har_subset(n - 1)

print("  n  log n  n log n    n^2      2^n")
for n in (4, 8, 16):
    print(f"{n:>3} {log_kadam(n):>6} {n * log_kadam(n):>8}"
          f" {har_jodi(n):>6} {har_subset(n):>8}")
```

Ek hi kaam, do tareeke: list mein koi naam do baar to nahi aaya?

```python
def dohra_dheema(a):
    kadam = 0
    for i in range(len(a)):
        for j in range(i + 1, len(a)):
            kadam += 1
            if a[i] == a[j]:
                return True, kadam
    return False, kadam

def dohra_tez(a):
    dekhe, kadam = set(), 0
    for x in a:
        kadam += 1
        if x in dekhe:             # set mein dhoondna O(1)
            return True, kadam
        dekhe.add(x)
    return False, kadam

for n in (100, 200, 400):
    a = list(range(n))             # koi dohra nahi: worst case
    print(n, dohra_dheema(a), dohra_tez(a))
print("kismat achhi:", dohra_dheema([7, 7] + list(range(98))))
```

**Best, worst, average** ek saath: 100 logon mein ek ko ek-ek karke dhoondo, har jagah ke liye:

```python
def dhoondo(a, x):
    for i, y in enumerate(a):
        if x == y:
            return i + 1           # kitne kadam lage

a = list(range(100))
k = [dhoondo(a, x) for x in a]
print("best", min(k), "| worst", max(k), "| average", sum(k) / len(k))
```

**Amortized** ko naapo. Dabba bhar jaye to doguna bada lo aur sab purana copy karo:

```python
jagah, bhare, copy = 1, 0, 0
sabse_mehnga = 0
for x in range(1000):
    if bhare == jagah:
        copy += bhare              # purana sab naye dabbe mein
        sabse_mehnga = bhare
        jagah *= 2
    bhare += 1

print("1000 append mein kul copy:", copy)
print("ek append ka average:", (1000 + copy) / 1000)
print("sabse mehnge append ne copy kiye:", sabse_mehnga)
```

### Line by line
- Table mein n 4 se 16 hua, yaani 4 guna. `log n` sirf 2 badha, `n^2` 16 guna hua, aur `2^n` 16 se 65536 par pahunch gaya. Isliye O(2^n) sirf bahut chhote n par chalta hai.
- `dohra_dheema` 100 par 4950 kadam: 99 + 98 + ... + 1, yaani n(n-1)/2. Ise bhi O(n²) kehte hain. Aadha hona badhne ki raftaar nahi badalta. Har line mein n doguna hua aur kadam lagbhag 4 guna.
- `dohra_tez` mein kadam utne hi jitne log. Keemat: `dekhe` set mein n tak naam rakhne pade. Yaani **time O(n), space O(n)**. Tezi aksar jagah dekar milti hai.
- `kismat achhi` wale mein 1 hi kadam. Best case par ghamand mat karo.
- Average 50.5 aaya, yaani lagbhag n/2. Woh bhi O(n) hi hai.
- Ek append ne 512 cheezein copy ki, phir bhi average append 2.023 kadam ka raha. Yahi **amortized O(1)** hai. Python ki list aise hi badhti hai, bas thoda-thoda, doguna nahi. Chapter 3 mein dekhenge.

**Big-O nikaalne ke 4 niyam:**

```text
1. ek ke baad ek       ->  jodo, bada rakho   O(n) + O(n²) = O(n²)
2. ek ke andar ek      ->  guna               O(n) x O(n)  = O(n²)
3. pakka number hatao  ->  O(3n + 50)         = O(n)
4. do alag input       ->  do alag akshar     O(n + m), O(n x m)
```

**Kitna n, kaunsa Big-O?** Yeh mota andaza hai, pakka number machine par hai. Simple Python loop ek second mein mote taur par kuch crore se kam kadam karta hai:

| n lagbhag | Itna chalega |
|---|---|
| 20 | O(2^n) |
| 300 | O(n³) |
| 3,000 | O(n²) |
| 10 lakh | O(n log n), O(n) |
| arbon | O(log n), O(1) |

Interview mein sawaal ke saath n ki had likhi ho to yeh table aadha jawab de deti hai.

### Galti mat karna
Chhupa hua loop. Yeh ek line dikhti hain, par andar n kadam hain: `x in meri_list`, `a.insert(0, x)`, `a.pop(0)`, `a[1:]`, `max(a)`, `s += "x"`. Loop ke andar likha to O(n²) ban gaya. Production mein aksar yahi hota hai: test mein 50 rows the, live mein 5 lakh.

Ulti galti bhi hoti hai: 20 cheezon par O(n²) hatane mein din mat lagao. Pehle dekho n kitna ho sakta hai.

### Yaad rakho
n doguna karke socho: kaam kitna badha? Wahi Big-O hai. Time ke saath space bhi bolo.

### Practice
Q1.1 Big-O batao: (a) list ka aakhri item lena, (b) do alag loop ek ke baad ek, dono n tak, (c) loop n tak, andar loop 10 tak, (d) loop n tak, andar `x in list`, (e) `while n > 0: n //= 3`.
Q1.2 `har_kadam(n)` likho jo do loop `for i in range(n): for j in range(i)` ke kadam gine. n = 10, 20, 40 par chalao. Kitne guna badha?
Q1.3 Do lists mein kaunse naam dono mein hain? Pehle O(n x m) likho, phir O(n + m). Dono ke kadam gino.
Q1.4 Dabba doguna karne ki jagah har baar sirf 10 badhao. 1000 append mein kul copy kitni? Kya yeh ab bhi amortized O(1) hai?
Q1.5 `ulta(a)` do tareeke se likho: ek jo nayi list banaye, ek jo usi list ko palte. Dono ka time aur space likho.

## 2. Problem hal karne ka tareeka: bina sune daudne wala Aman

### Kahani
Dadi boli "bazaar se...", aur Aman daud gaya. Wapas aaya 2 kilo aalu lekar. Dadi ko chahiye the 2 **darjan kele**. Riya ruki, poora suna, do sawaal pooche: "kaccha ya pakka? paise kitne?" Phir gayi aur ek hi baar mein kaam ho gaya. Interview mein bhi zyada log Aman ban jaate hain: sawaal aadha suna aur code shuru.

### Matlab kya hai
Saat kadam. Har sawaal par, har baar:

| Kadam | Kya karo |
|---|---|
| 1. **Samjho** | apne shabdon mein dohrao, sawaal poocho |
| 2. **Example** | ek chhota example haath se hal karo |
| 3. **Brute force** | seedha, dheema tareeka bolo aur uska Big-O |
| 4. **Sudhaaro** | kaunsa kaam baar-baar ho raha hai? |
| 5. **Likho** | saaf naam, chhote function |
| 6. **Jaancho** | code ko example par haath se chalao |
| 7. **Edge case** | ajeeb input: khaali, ek, dohra, minus |

- **Brute force** = har mumkin jawab aazmao. Yeh sharm ki baat nahi, yeh shuruaat hai. Baad mein yahi jaanch ke kaam aata hai.
- **Edge case** = kinare wala input, jahan code aksar girta hai.
- **Constraint** = sawaal ki had, jaise "n 1 lakh tak". Isse pata chalta hai ki kaunsa Big-O chahiye.
- **Zor se socho** (talk aloud) = interviewer dimaag nahi padh sakta. Chup baith kar sahi jawab dene se behtar hai bolte hue sochna.

### Code
Sawaal: "Stock ke daam ki list hai, har din ka ek. Ek din khareedo, uske **baad** kisi din becho. Sabse zyada munafa kitna?" (Mashhoor naam: Best Time to Buy and Sell Stock.)

**Kadam 1, samjho.** Poocho: usi din bech sakte hain? (nahi) Daam girte hi rahein to? (mat khareedo, munafa 0) List khaali ho sakti hai? (haan, 0)

**Kadam 2, example.** `[7, 2, 5, 1, 6]` par haath se: 1 mein khareedo, 6 mein becho, 5 ka munafa. 7 sabse bada hai par woh pehle aata hai, kaam ka nahi.

**Kadam 3, brute force.** Har khareed ke liye har bech dekho, O(n²):

```python file=stock.py
def dheema(daam):
    best = 0
    for i in range(len(daam)):
        for j in range(i + 1, len(daam)):
            best = max(best, daam[j] - daam[i])
    return best

def tez(daam):
    best = 0
    sasta = float("inf")            # ab tak ka sabse kam daam
    for d in daam:
        best = max(best, d - sasta) # aaj becha to?
        sasta = min(sasta, d)
    return best
```

**Kadam 4, sudhaaro.** Dheema code har din ke liye purane saare din dobara dekhta hai. Par "aaj bechna hai" to purane dinon mein se sirf **ek** cheez chahiye: sabse sasta din. Use saath lekar chalo, bas. O(n) time, O(1) space.

**Kadam 6 aur 7, jaancho:**

```python
from stock import dheema, tez

for daam in ([7, 2, 5, 1, 6], [], [5], [5, 4, 3], [3, 3], [1, 9]):
    print(daam, "->", tez(daam), dheema(daam))
```

Haath ke example kam hain. Ab woh auzaar banate hain jo poori book mein saath chalega:

```python lib=jaanch.py
import copy
import random

def jaancho(tez, dheema, banao, baar=500, beej=1):
    """tez aur dheeme function ko random inputs par milata hai.
    banao(r) ek tuple deta hai: function ke arguments."""
    r = random.Random(beej)              # beej tay, to har baar same
    for _ in range(baar):
        args = banao(r)
        a = tez(*copy.deepcopy(args))
        b = dheema(*copy.deepcopy(args))
        assert a == b, f"input {args}: tez {a}, dheema {b}"
    print(f"{tez.__name__}: {baar} random input, sab sahi")
```

```python
from jaanch import jaancho
from stock import dheema, tez

def banao(r):
    n = r.randint(0, 8)
    return ([r.randint(0, 9) for _ in range(n)],)

jaancho(tez, dheema, banao)
```

Aur yeh galti pakadta bhi hai. Aman ne socha: "sabse bada minus sabse chhota". Dekhne mein theek lagta hai:

```python fail
from jaanch import jaancho
from stock import dheema

def aman_ka(daam):
    return max(daam) - min(daam) if daam else 0

jaancho(aman_ka, dheema,
        lambda r: ([r.randint(0, 9) for _ in range(r.randint(0, 4))],))
```

### Line by line
- `sasta = float("inf")`: infinity, yaani "abhi tak kuch nahi dekha". Pehla daam isse hamesha chhota hoga.
- `best` pehle badla, `sasta` baad mein. Aaj ka daam hi khareed aur bech dono ban jaye, tab bhi 0 aata hai, isliye yahan ulta kram bhi nuksaan nahi karta. Par soch saaf rakhne ke liye "pehle purane se jawab, phir aaj ko jodo" ki aadat daalo.
- `jaancho` inputs **chhote** rakhta hai. Do fayde: dheema code bhi jhat se chalta hai, aur galti mili to input itna chhota hota hai ki haath se samajh aa jaye.
- `beej` (seed) tay hai, isliye galti dobara bhi wahi milegi. Bina seed ke bug aankh-micholi khelta hai.
- `deepcopy` isliye ki koi function list ko badal de to doosre ko saaf input mile.
- Aman wala code giraa, aur error mein poora input likha hai. Bechne ka din khareedne ke baad hona chahiye, yeh baat woh bhool gaya tha.

**Kadam 4 ke liye poochne wale sawaal:**

| Khud se poocho | Aksar kaam aata hai |
|---|---|
| Kya main ek hi cheez baar-baar dhoond raha hoon? | set / dict (Chapter 5) |
| Kya sort karne se aasaan hoga? | sort, two pointers (6, 14) |
| Kya padosi hisse ka jawab phir se gin raha hoon? | window, prefix sum (3, 7) |
| Kya sabse chhota/bada baar-baar chahiye? | heap (20) |
| Kya chhote sawaal ka jawab bade mein lagta hai? | recursion, DP (12, 27) |

**Zor se kaise bolein?** Aisa:

```text
"Toh mujhe do din chunne hain, bech wala baad mein. Sahi?
 Ek example: 7 2 5 1 6, jawab 5.
 Seedha tareeka: har jodi, O(n²). n ek lakh ho to bahut dheema.
 Har bech ke din mujhe sirf ab tak ka sabse sasta din chahiye.
 Woh main saath le chalta hoon, to O(n). Likhoon?"
```

"Likhoon?" zaroori hai. Interviewer wahin bata dega ki raasta sahi hai ya nahi.

### Galti mat karna
Yaad kiya hua solution bina samjhe chhaap dena. Interviewer ek chhoti baat badal dega ("ab do baar khareed sakte ho") aur sab ruk jayega. Har sawaal ke baad khud se poocho: **kaunsi ek baat** ne ise tez banaya? Yahan: "purane dinon mein se sirf sabse sasta yaad rakho". Yeh ek line copy mein likho, code nahi.

Naukri mein bhi yahi kadam hain, bas "interviewer" ki jagah client aur team hai.

### Yaad rakho
Samjho, example, brute force, sudhaaro, likho, jaancho, kinare dekho. Code paanchva kadam hai, pehla nahi.

### Practice
Q2.1 Sawaal: "list mein doosra sabse bada number do". Code se pehle interviewer se poochne wale 3 sawaal likho.
Q2.2 Usi sawaal ka dheema (sort) aur tez (ek chakkar) code likho, aur `jaancho` se milao. Dohre number ek hi gino.
Q2.3 In functions ke liye 4-4 edge case likho: (a) do sorted lists jodna, (b) vaakya mein sabse lamba shabd, (c) ek number ke ank jodna.
Q2.4 Is code mein bug hai: `def sabse_bada(a): best = 0` phir loop mein `best = max(best, x)`. Kaunsa input ise todta hai? `jaancho` se pakdo.
Q2.5 Ab stock jitni baar chaho khareedo-becho (ek waqt mein ek hi haath mein). Brute force aur tez, dono socho.

## 3. Array aur list: cinema ki seat

### Kahani
Cinema ki ek line mein seat 0 se 9 tak hain. "Seat 7 par kaun hai?" Seedha chal kar dekh lo, ek kadam. Par beech mein seat 3 par naya dost bithana ho, to 3 se aage wale sab ek-ek seat khiskenge. Aur line bhar gayi to? Poori toli badi line mein jayegi. Array bilkul yahi hai.

### Matlab kya hai
- **Array** = memory mein ek ke baad ek rakhe barabar size ke khaane. Isliye `a[i]` ka pata seedha hisaab se: `shuru + i x size`. Yahi O(1) hai.
- **Dynamic array** = array jo bharne par badi jagah lekar sab copy kar leta hai. Python ki `list` yahi hai. (Java: `ArrayList`, JavaScript: `Array`.)
- **In-place** = usi array mein kaam, extra jagah O(1).
- **Prefix sum** = ab tak ka jod, pehle se likha hua. Cricket ka scoreboard: har over ke baad kul run.
- **Subarray** = lagataar tukda. **Subsequence** = kram wahi, par beech ke chhod sakte ho.
- **Kadane** = sabse bade jod wala subarray ek chakkar mein.

```text
index    0    1    2    3    4
       +----+----+----+----+----+
value  | 40 | 10 | 30 | 20 | 50 |
       +----+----+----+----+----+
pata   100  108  116  124  132      (har khaana 8 byte, nakli pata)
a[3] = 100 + 3 x 8 = 124, seedha
```

| Kaam | Kharcha | Kyun |
|---|---|---|
| `a[i]` padhna, badalna | O(1) | seedha pata |
| `append`, ant se `pop()` | O(1) amortized | koi nahi khiskta |
| `insert(i, x)`, `pop(i)` | O(n) | baad wale sab khiskte hain |
| `x in a`, `a.index(x)` | O(n) | ek-ek dekho |
| `a[i:j]` | O(j - i) | copy banti hai |

### Code
Apna dynamic array. Andar ek tay size ka dabba hai:

```python
class MeriList:
    def __init__(self):
        self.n = 0
        self.dabba = [None] * 2        # tay size ka array maano
        self.kadam = 0                 # kitni cheezein hilayi

    def _bada_karo(self):
        naya = [None] * (len(self.dabba) * 2)
        for i in range(self.n):
            naya[i] = self.dabba[i]
            self.kadam += 1
        self.dabba = naya

    def insert(self, i, x):
        if self.n == len(self.dabba):
            self._bada_karo()
        for j in range(self.n, i, -1):     # peeche se khiskao
            self.dabba[j] = self.dabba[j - 1]
            self.kadam += 1
        self.dabba[i] = x
        self.n += 1

    def append(self, x):
        self.insert(self.n, x)

a = MeriList()
for x in "ABD":
    a.append(x)
a.insert(2, "C")
print(a.dabba, "bhare:", a.n)
a.insert(0, "Z")
print(a.dabba, "bhare:", a.n)

for naam in ("ant mein", "shuru mein"):
    b = MeriList()
    for x in range(1000):
        b.insert(b.n if naam == "ant mein" else 0, x)
    print(naam, "1000 jode, kadam:", b.kadam)
```

**Asli Python list** bhi thodi extra jagah rakhti hai. `getsizeof` se dekho kab-kab badhi:

```python
import sys

a, purana, badhi = [], -1, []
for i in range(1000):
    a.append(i)
    if sys.getsizeof(a) != purana:
        purana = sys.getsizeof(a)
        badhi.append(i + 1)
print("in lambai par badi hui:", badhi[:9], "...")
print("1000 append mein kul", len(badhi), "baar")
```

**Sawaal 1: run ka hisaab.** Har over ke run hain. Baar-baar poocha jata hai: "over i se j tak kitne run?" (Mashhoor naam: Range Sum Query.) Seedha tareeka har baar jodta hai, O(n) har sawaal par. Prefix sum ek baar taiyaari karta hai, phir har sawaal O(1):

```python
from itertools import accumulate
from jaanch import jaancho

def taiyaar(run):
    return list(accumulate(run, initial=0))    # p[i] = pehle i ka jod

run = [6, 4, 10, 0, 7, 12]
p = taiyaar(run)
print("run   ", run)
print("prefix", p)
print("index 2 se 4 tak:", p[5] - p[2])

def tez(run, i, j):
    p = taiyaar(run)
    return p[j + 1] - p[i]

def banao(r):
    n = r.randint(1, 8)
    i = r.randrange(n)
    return [r.randint(-5, 9) for _ in range(n)], i, r.randrange(i, n)

jaancho(tez, lambda run, i, j: sum(run[i:j + 1]), banao)
```

**Sawaal 2: sabse achha daur.** Dukaan ka roz ka munafa hai, kabhi minus. Kaunse lagataar dinon ka jod sabse bada tha? (Mashhoor naam: Maximum Subarray.) Har shuru, har ant dekho to O(n²). **Kadane** ka idea: aaj tak ka daur minus mein hai to use chhodo, aaj se naya shuru karo.

```python
from jaanch import jaancho

def kadane(a):
    yahan = best = a[0]
    for x in a[1:]:
        yahan = max(x, yahan + x)      # naya shuru, ya purana jaari
        best = max(best, yahan)
    return best

def dheema(a):
    n = len(a)
    return max(sum(a[i:j]) for i in range(n) for j in range(i + 1, n + 1))

a = [3, -5, 4, -1, 6, -9, 2]
yahan = 0
print("   x  yahan")
for i, x in enumerate(a):
    yahan = x if i == 0 else max(x, yahan + x)
    print(f"{x:>4} {yahan:>6}")
print("best:", kadane(a))
jaancho(kadane, dheema,
        lambda r: ([r.randint(-9, 9) for _ in range(r.randint(1, 9))],))
```

**Sawaal 3: in-place.** Zero ko ant mein bhejo, baaki ka kram wahi rahe. (Mashhoor naam: Move Zeroes.) `likho` batata hai agla kaam ka number kahan jayega:

```python
from jaanch import jaancho

def zero_peeche(a):
    likho = 0
    for i in range(len(a)):
        if a[i] != 0:
            a[likho], a[i] = a[i], a[likho]
            likho += 1
    return a

def dheema(a):
    kaam_ke = [x for x in a if x != 0]
    return kaam_ke + [0] * (len(a) - len(kaam_ke))

print(zero_peeche([0, 5, 0, 3, 8]))
jaancho(zero_peeche, dheema,
        lambda r: ([r.randint(0, 3) for _ in range(r.randint(0, 9))],))
```

### Line by line
- `MeriList` mein "C" beech mein aaya to "D" ek khaana khiska. "Z" aane par dabba bhara tha, isliye pehle 8 khaane ka naya dabba bana, phir sab khiske.
- 1000 baar ant mein jodne par lagbhag 1000 hi copy hue. Shuru mein jodne par lagbhag 5 lakh. Wahi list, wahi 1000 cheezein, sirf jagah alag.
- Asli list pehle append par 4 ki jagah leti hai, 5ve par badi hoti hai, phir 9ve par. 1000 append mein sirf thodi baar. `getsizeof` ka number Python version par badal sakta hai, idea nahi.
- Prefix mein ek extra `0` shuru mein hai. Isi se `p[j+1] - p[i]` har jagah chalta hai, `i = 0` par bhi, bina `if` ke.
- Kadane ki table: 3, phir -2, phir 4. Teesre din `yahan + x` = 2 tha aur akela 4 usse bada, isliye purana daur chhoda. Aage 3, 9 bana, wahi jawab.
- `a[0]` se shuru kiya, 0 se nahi. Sab din nuksaan ke hon to jawab sabse kam nuksaan hona chahiye, 0 nahi.
- `zero_peeche`: time O(n), extra space O(1). `dheema` ne nayi list banayi, O(n) space.

**Kaise pehchano?** "Lagataar tukda + jod, aur sawaal baar-baar" to prefix sum. "Sabse bada lagataar jod" to Kadane. "Extra jagah mat lo" to do index: ek padhne ka, ek likhne ka.

**Asli kaam mein:** prefix sum analytics mein "ab tak ki kul bikri" column hai (SQL mein window function, Databases book Chapter 11). NumPy array asli mein barabar khaanon wala array hai. Python `list` mein khaane mein cheez nahi, cheez ka **pata** hota hai, isliye usme alag type saath reh sakte hain.

### Galti mat karna
- `[[0] * 3] * 2` do line nahi banata, ek hi line ka pata do baar rakhta hai. Ek badlo to dono badle. `[[0] * 3 for _ in range(2)]` likho.
- List par loop karte hue usi se `remove` mat karo, cheezein chhoot jaati hain. Nayi list banao ya upar wala `likho` tareeka lo.
- Queue ke liye `pop(0)` mat lo, `deque` lo (Chapter 9).

### Yaad rakho
Index se lena sasta, beech mein ghusana mehnga. Lagataar jod baar-baar chahiye to prefix sum pehle bana lo.

### Practice
Q3.1 `MeriList` mein `pop(i)` jodo jo item hataye aur lautaye. Khaali khaane `None` ho jayein.
Q3.2 List ko `k` jagah daayein ghumao, in-place: `[1,2,3,4,5]`, k=2 se `[4,5,1,2,3]`. Extra space O(1). (Rotate Array)
Q3.3 Har jagah ke liye baaki sab ka guna do, bina bhaag (`/`) ke: `[2,3,4]` se `[12,8,6]`. (Product of Array Except Self)
Q3.4 Kadane ko badlo taaki jod ke saath shuru aur ant index bhi de.
Q3.5 Kitne lagataar tukdon ka jod theek `k` hai? O(n²) prefix sum se karo. O(n) Chapter 5 ke baad socho.

## 4. String: deewar par likha board

### Kahani
Dukaan ka naam deewar par pakke rang se likha hai: "RIYA SWEETS". Ek akshar badalna ho to painter pehle poori deewar safed karega, phir poora naam dobara likhega. Python ki string aisi hi hai: ek baar bani, to badal nahi sakti. Har badlaav nayi deewar hai.

### Matlab kya hai
- **String** = akshar ki line. `s[i]` O(1), `s[i:j]` ek nayi copy.
- **Immutable** = badli nahi ja sakti. `s[0] = "x"` error deta hai. (Java aur JavaScript mein bhi string immutable hai.)
- **Palindrome** = ulta padho to bhi wahi: "nayan".
- **Anagram** = wahi akshar, alag kram: "raat" aur "taar".
- **Substring** = lagataar tukda. **Prefix** = shuru ka tukda. **Suffix** = ant ka tukda.
- **Pattern matching** = bade text (n) mein chhota pattern (m) dhoondna.
- **KMP** = pattern matching bina peeche laute, O(n + m). Naam teen logon ka hai: Knuth, Morris, Pratt.

| Kaam | Kharcha |
|---|---|
| `s[i]`, `len(s)` | O(1) |
| `s + t`, `s[i:j]`, `s[::-1]` | nayi string ki lambai |
| `"".join(tukde)` | O(kul lambai) |
| `s == t` | O(n) worst |
| `t in s` | seedha tareeka O(n x m) worst |

### Code
Loop mein `+=` kitna mehnga ho **sakta** hai? Har baar poori deewar dobara likhne ka hisaab:

```python
def jodne_ke_kadam(shabd):
    s, kadam = "", 0
    for w in shabd:
        s = s + w              # nayi string: purana + naya
        kadam += len(s)
    return kadam

for n in (100, 200, 400):
    shabd = ["ab"] * n
    print(n, "| +=:", jodne_ke_kadam(shabd),
          "| join:", len("".join(shabd)))
```

```python fail
s = "Riya"
s[0] = "P"
```

**Sawaal 1: palindrome.** Dono taraf se dekho, sirf akshar aur ank gino, bade-chhote ka farak nahi. (Mashhoor naam: Valid Palindrome.)

```python
from jaanch import jaancho

def palindrome(s):
    i, j = 0, len(s) - 1
    while i < j:
        if not s[i].isalnum():
            i += 1
        elif not s[j].isalnum():
            j -= 1
        elif s[i].lower() != s[j].lower():
            return False
        else:
            i, j = i + 1, j - 1
    return True

def dheema(s):
    saaf = [c.lower() for c in s if c.isalnum()]
    return saaf == saaf[::-1]

print(palindrome("Nayan"), palindrome("Na, ya n!"), palindrome("Riya"))
jaancho(palindrome, dheema,
        lambda r: ("".join(r.choices("aAb ,", k=r.randint(0, 7))),))
```

**Sawaal 2: anagram.** Sort karke milao to O(n log n). Ginti karke milao to O(n):

```python
from collections import Counter
from jaanch import jaancho

def anagram(a, b):
    if len(a) != len(b):
        return False
    ginti = [0] * 26                   # sirf a-z maana hai
    for x, y in zip(a, b):
        ginti[ord(x) - ord("a")] += 1
        ginti[ord(y) - ord("a")] -= 1
    return not any(ginti)

print(anagram("raat", "taar"), anagram("raat", "taat"))
print("library se:", Counter("raat") == Counter("taar"))

def banao(r):
    n = r.randint(0, 4)
    return tuple("".join(r.choices("abc", k=n)) for _ in range(2))

jaancho(anagram, lambda a, b: sorted(a) == sorted(b), banao)
```

**Sawaal 3: pattern dhoondna.** Seedha tareeka: har jagah pattern rakh kar milao. Kharab din par bahut kadam:

```python file=pattern.py
def seedha(text, pat):
    kadam = 0
    for i in range(len(text) - len(pat) + 1):
        j = 0
        while j < len(pat):
            kadam += 1
            if text[i + j] != pat[j]:
                break
            j += 1
        if j == len(pat):
            return i, kadam
    return -1, kadam

def lps(pat):
    """lps[i]: pat[:i+1] ka sabse lamba prefix jo suffix bhi hai"""
    a, k = [0] * len(pat), 0
    for i in range(1, len(pat)):
        while k and pat[i] != pat[k]:
            k = a[k - 1]
        if pat[i] == pat[k]:
            k += 1
        a[i] = k
    return a

def kmp(text, pat):
    if not pat:
        return 0, 0
    a, k, kadam = lps(pat), 0, 0
    for i, c in enumerate(text):
        kadam += 1
        while k and c != pat[k]:
            k = a[k - 1]               # text mein peeche nahi jaate
            kadam += 1
        if c == pat[k]:
            k += 1
        if k == len(pat):
            return i - k + 1, kadam
    return -1, kadam
```

```python
from jaanch import jaancho
from pattern import kmp, lps, seedha

print("lps:", list(zip("ababc", lps("ababc"))))
text, pat = "ab" * 500 + "c", "ab" * 20 + "c"
print("seedha (jagah, kadam):", seedha(text, pat))
print("kmp    (jagah, kadam):", kmp(text, pat))
print("Python find:", text.find(pat))

def tez(t, p):
    return kmp(t, p)[0]

jaancho(tez, lambda t, p: t.find(p),
        lambda r: ("".join(r.choices("ab", k=r.randint(0, 12))),
                   "".join(r.choices("ab", k=r.randint(0, 4)))), baar=2000)
```

### Line by line
- `+=` ke kadam: n doguna, kaam lagbhag 4 guna. `join` pehle kul lambai jaan leta hai, ek hi deewar banata hai. CPython kabhi-kabhi `+=` ko andar se tez kar deta hai, par us par bharosa mat karo. `join` hamesha sahi hai.
- Palindrome mein `i` aur `j` koi copy nahi banate: O(n) time, O(1) space. `s[::-1]` wala ek line ka hai, par O(n) jagah leta hai. Interview mein dono bolo.
- Anagram mein ek hi `ginti` array: a ne badhaya, b ne ghataya. Sab zero bache to barabar. 26 khaane, yaani space O(1). Hindi ya emoji wale text ke liye `Counter` lo.
- **lps ka matlab:** "ababc" mein "abab" tak pahunche aur agla akshar nahi mila. "abab" ka ant "ab" hai, aur shuru bhi "ab" hai. To pattern ko poora shuru se nahi, 2 akshar **mil chuke** maan kar jaari rakho. Isliye text mein kabhi peeche nahi jaana padta.
- Dekho kadam ka farak: seedhe tareeke ne har jagah lagbhag poora pattern milaya aur aakhri akshar par haara. KMP ke kadam text ki lambai ke doguna ke andar rehte hain.

**Kaise pehchano?** "Dono taraf se same?" to do index. "Kram se matlab nahi, bas akshar" to ginti. "Bahut saare tukde jodne hain" to list + `join`. "Text mein dhoondo" to kaam par `in` ya `find`, interview mein seedha tareeka likh kar KMP ka idea bolo. Poora KMP likhwana aam nahi hai.

**Asli kaam mein:** editor ka Ctrl+F, `grep`, plagiarism jaanch. Bahut saare pattern ek saath dhoondne ho to Trie (Chapter 21) aur regex.

### Galti mat karna
- `s.replace("a", "b")` ne `s` nahi badla. Naya text lautaya. `s = s.replace(...)` likho.
- `len("नमस्ते")` 6 hai, 4 nahi. Python code point ginta hai, dikhne wale akshar nahi. Asli duniya ke naam par "string ulta karo" matra ko tod deta hai.
- `is` se string mat milao, `==` se milao.

### Yaad rakho
String badalti nahi. Tukde list mein jodo, ant mein ek baar `join`.

### Practice
Q4.1 Vaakya ke shabdon ka kram ulta karo: `"main ghar  gaya"` se `"gaya ghar main"`. Extra space hat jaye.
Q4.2 Lagataar dohre akshar chhote karo: `"aaabcc"` se `"a3bc2"`. Akela akshar bina number ke. (String Compression jaisa)
Q4.3 Kai shabdon ka sabse lamba saanjha prefix: `["mithai", "mithu", "mitti"]` se `"mit"`. (Longest Common Prefix)
Q4.4 Kya `b`, `a` ko ghumane se ban sakta hai? `"tiffin"` aur `"fintif"`. Ek line ka jawab bhi hai. (Rotate String)
Q4.5 Text mein sabse lamba palindrome tukda dhoondo, O(n²) mein. (Longest Palindromic Substring)

## 5. Hashing: dhobi ke number wale khaane

### Kahani
Dhobi ke paas 10 khaane hain, 0 se 9. Kapde ki parchi ka number 47 hai to khaana 7. Tum aakar bolte ho "47", woh seedha khaana 7 kholta hai. Poora dher nahi palatna padta. Kabhi 47 aur 17 dono khaana 7 mein mil jaate hain. Tab bhi us khaane mein do hi kapde dekhne hain.

### Matlab kya hai
- **Hash function** = kisi bhi cheez se ek number banane wala niyam. Same cheez, hamesha same number.
- **Bucket** = khaana. `hash(key) % kitne_khaane` se chuna jata hai.
- **Collision** = do alag key, ek hi khaana. Yeh hoga hi. Do ilaaj:
    - **Chaining**: khaane mein chhoti list rakho.
    - **Open addressing**: agla khaali khaana dhoondo. Python ka `dict` yahi karta hai.
- **Load factor** = bhare / khaane. Zyada bhara to dheema, isliye table badi ki jaati hai (**resize**).
- **Set** = sirf key. **Dict** (hash map) = key ke saath value.

```text
"riya" -> hash -> 734 -> 734 % 4 = 2     (numbers nakli)

khaana 0: []
khaana 1: [("dadi", 70)]
khaana 2: [("riya", 9), ("aman", 11)]    <- collision, dono yahin
khaana 3: []
```

| Kaam | Average | Worst (sab ek khaane mein) |
|---|---|---|
| daalo, dhoondo, hatao | O(1) | O(n) |
| sabse chhoti key | O(n) | O(n) |
| space | O(n) | O(n) |

### Code
Apna hash map, chaining ke saath. Hash function bhi khud ka, kyunki Python ka `hash("riya")` har baar program chalane par badalta hai (suraksha ke liye):

```python file=meramap.py
class MeraMap:
    def __init__(self, khaane=4):
        self.khaane = [[] for _ in range(khaane)]
        self.n = 0

    def _hash(self, key):
        h = 0
        for c in key:
            h = h * 131 + ord(c)
        return h % len(self.khaane)

    def put(self, key, value):
        khaana = self.khaane[self._hash(key)]
        for i, (k, _) in enumerate(khaana):
            if k == key:
                khaana[i] = (key, value)       # purani badlo
                return
        khaana.append((key, value))
        self.n += 1
        if self.n > 0.75 * len(self.khaane):
            self._bada_karo()

    def get(self, key, default=None):
        for k, v in self.khaane[self._hash(key)]:
            if k == key:
                return v
        return default

    def _bada_karo(self):
        sab = [kv for khaana in self.khaane for kv in khaana]
        self.khaane = [[] for _ in range(2 * len(self.khaane))]
        self.n = 0
        for k, v in sab:                       # sabka naya khaana
            self.put(k, v)
```

```python
import random
from meramap import MeraMap

m = MeraMap()
for naam, umar in [("riya", 9), ("aman", 11), ("dadi", 70), ("zoya", 8)]:
    m.put(naam, umar)
    print(naam, "->", [len(k) for k in m.khaane])
m.put("riya", 10)
print(m.get("riya"), m.get("chhotu", "nahi mila"), "| kul", m.n)

r, asli, mera = random.Random(1), {}, MeraMap()    # dict se milao
for _ in range(5000):
    k = "".join(r.choices("abcd", k=r.randint(1, 5)))
    if r.random() < 0.5:
        asli[k] = mera.n
        mera.put(k, asli[k])
    assert mera.get(k) == asli.get(k)
assert mera.n == len(asli)
print("5000 kaam, dict jaisa hi. sabse bhara khaana:",
      max(len(k) for k in mera.khaane))
```

**Sawaal 1: do cheezein, poore paise.** Dukaan mein daam ki list hai aur jeb mein `kul` rupaye. Kaunsi do cheezein milkar theek utne ki hain? (Mashhoor naam: Two Sum.) Har jodi dekho to O(n²). Behtar: har daam par poocho "mera **saathi** `kul - d` pehle dikha kya?"

```python
from jaanch import jaancho

def do_cheezein(daam, kul):
    dekhe = {}                          # daam -> index
    for i, d in enumerate(daam):
        if kul - d in dekhe:
            return dekhe[kul - d], i
        dekhe[d] = i
    return None

print(do_cheezein([20, 45, 10, 35], 55))
print(do_cheezein([25, 10], 50))

def mila(daam, kul):                    # jodi sach mein sahi hai?
    j = do_cheezein(daam, kul)
    if j:
        assert j[0] < j[1] and daam[j[0]] + daam[j[1]] == kul
    return j is not None

def dheema(daam, kul):
    n = len(daam)
    return any(daam[i] + daam[j] == kul
               for i in range(n) for j in range(i + 1, n))

jaancho(mila, dheema, lambda r: (
    [r.randint(0, 9) for _ in range(r.randint(0, 6))], r.randint(0, 18)))
```

**Sawaal 2: frequency map.** Kaunsi mithai sabse zyada biki, aur kaunsa akshar sabse pehle **akela** aaya?

```python
from collections import Counter, defaultdict

bikri = "laddu barfi laddu jalebi barfi laddu".split()
print(Counter(bikri).most_common(2))

def pehla_akela(s):
    ginti = Counter(s)                              # chakkar 1
    return next((c for c in s if ginti[c] == 1), None)   # chakkar 2

print(pehla_akela("mummy"), pehla_akela("noon"))

dher = defaultdict(list)                # anagram ke dher
for w in "raat taar kamal kalam ghar".split():
    dher["".join(sorted(w))].append(w)
print(dict(dher))
```

**Sawaal 3: kitne tukdon ka jod k?** (Q3.5 ka tez jawab, Subarray Sum Equals K.) Prefix sum aur dict saath: "ab tak ka jod `p`" hai, to pehle kitni baar `p - k` aaya tha?

```python
from collections import Counter
from jaanch import jaancho

def tukde_k(a, k):
    dekhe = Counter({0: 1})             # khaali prefix bhi ek baar
    p = jawab = 0
    for x in a:
        p += x
        jawab += dekhe[p - k]
        dekhe[p] += 1
    return jawab

def dheema(a, k):
    n = len(a)
    return sum(sum(a[i:j]) == k
               for i in range(n) for j in range(i + 1, n + 1))

print(tukde_k([1, 2, -1, 2, 1], 3))
jaancho(tukde_k, dheema, lambda r: (
    [r.randint(-3, 3) for _ in range(r.randint(0, 8))], r.randint(-3, 5)))
```

### Line by line
- `h * 131 + ord(c)`: kram ka asar rahe, isliye guna. Sirf jodte to "raat" aur "taar" hamesha takraate.
- Chautha naam aate hi load factor 0.75 se upar gaya aur khaane 4 se 8 hue. Khaane badle to `% len` bhi badla, isliye **sabko dobara** baithana pada. Yeh ek mehnga kadam hai, par amortized O(1).
- 5000 kaam ke baad bhi sabse bhare khaane mein mutthi bhar cheezein hain. Isliye dhoondna average O(1).
- `do_cheezein`: pehle saathi dhoonda, **phir** khud ko daala. Ulta karte to 25 apna hi saathi ban jata, jawab `(0, 0)` aata.
- `pehla_akela` do chakkar, phir bhi O(n). "O(n) + O(n)" abhi bhi O(n) hai.
- Anagram ke dher ki key = sort kiya shabd. Yeh bada pattern hai: **jo cheezein ek jaisi maanni hain, unki key same bana do.**
- `tukde_k`: `{0: 1}` ke bina index 0 se shuru hone wale tukde chhoot jaate.

**Kaise pehchano?** Yeh shabd dikhein: "pehle dekha hai?", "kitni baar", "jodi jiska jod", "dohra", "dher banao", "O(n) mein karo". Pehla khayal hash map.

**Asli kaam mein:** database ka hash index aur hash join, cache ki key (DevOps book Chapter 24-25), git (har file ka naam uska hash hai, DevOps book Chapter 6), password ke hash (woh alag kism, jaan-boojh kar dheema). Java mein `HashMap`, JavaScript mein `Map`.

### Galti mat karna
- List `dict` ki key nahi ban sakti, kyunki woh badal sakti hai. `tuple` banao: `d[tuple(a)]`.
- Kram chahiye to dict `sorted` nahi hota, sirf daalne ka kram rakhta hai. "Sabse chhoti key" baar-baar chahiye to heap ya sorted list. (Java mein `TreeMap` taiyaar milta hai, Python aur JavaScript mein nahi.)
- "Dict O(1) hai" bolkar ruko mat. Bolo "average O(1), worst O(n)". Hamlawar jaan-boojh kar takraane wali keys bhej sakta hai, isi liye Python string ka hash har baar badalta hai.
- `defaultdict` mein sirf **dekhne** se bhi key ban jaati hai. Jaanchne ke liye `in` ya `get` lo.

### Yaad rakho
Baar-baar "hai kya?" poochna ho to set ya dict. Jagah do, samay lo.

### Practice
Q5.1 `MeraMap` mein `hatao(key)` jodo. Key na ho to `False` do.
Q5.2 List mein sabse lambi lagataar ginti dhoondo, kram kuch bhi ho: `[10, 4, 2, 3, 11, 1]` se 4 (1,2,3,4). O(n). (Longest Consecutive Sequence)
Q5.3 `hatao_dohre(a)`: dohre hatao, pehla wala rahe aur kram na badle.
Q5.4 Do shabd "ek jaise dhaanche" ke hain? "mama" aur "papa" haan, "mama" aur "didi" haan, "mama" aur "mami" nahi. (Isomorphic Strings)
Q5.5 `MeraMap` ke `_hash` ko hamesha 0 lautane wala banao. 200 keys mein aakhri ko `get` karne mein kitni tulna? Asli wale se milao.

## Revision Test 1

R1.1 Ek function n = 1000 par 2000 kadam leta hai aur n = 2000 par 8000. Big-O kya lagta hai?
R1.2 `for x in a: if x in b: ...`, dono lists. Big-O kya hai, aur ek shabd badal kar kaise sudhrega?
R1.3 Amortized O(1) aur O(1) mein kya farak hai? Kis kaam mein yeh farak chubh sakta hai?
R1.4 Array mein index se lena O(1) kyun hai, par beech mein daalna O(n)?
R1.5 Interview mein sawaal milte hi pehle 3 kaam kya karoge?
R1.6 List mein ek number baaki sab do-do baar hain, ek akela hai. Dict se O(n) mein nikaalo.
R1.7 0 aur 1 ki list mein sabse lamba tukda jisme 0 aur 1 barabar hon. Prefix sum aur dict se karo. (Contiguous Array)
R1.8 Do keys ek hi khaane mein gayin. Map sahi value kaise deta hai?

## Project 1: Shabd Ginti Report

**Goal:** Ek chhota program jo text padh kar uski report banaye: sabse zyada aane wale shabd, anagram ke dher, aur lambai ka chart. Sab apne `MeraMap` jaise dabbe se, aur `Counter` se milakar jaancha hua.

**Kaise dikhega:**

```text
shabd: 19, alag: 13
sabse zyada: taal (3), lata (2), par (2)
anagram: [lata taal] [raat taar]
lambai:
  3 | ###
  4 | ###############
Counter se milaya: sahi
```

**Niyam:**

- Ginti wala dabba khud ka ho: `put`, `get`, `items`. Hash function bhi khud ka.
- Punctuation hatao, sab chhote akshar.
- Barabar ginti ho to ABC kram, taaki report har baar same aaye.
- Anagram ke dher mein ek shabd ek hi baar dikhe, aur sirf woh dher jisme 2 ya zyada shabd hon.
- Aakhir mein apni ginti `Counter` se milao.
- Comment mein har function ka Big-O likho.

**Steps:**

1. `shabd_nikaalo(text)`: chhote akshar, saaf, `split`.
2. `Ginti` class: khaane, `jodo(key)`, `items()`, bharne par bada.
3. `sabse_zyada(g, k)`: sort key do cheezon ki.
4. `anagram_dher(g)`: key = sort kiya shabd.
5. `chart(g)`: lambai se ginti, phir `#`.
6. `Counter` se `assert`.

**Extra challenge:** 10 lakh shabd aayein aur sirf top 3 chahiye. Poora sort kiye bina kaise? (Chapter 20 ka heap iska asli jawab hai, abhi ek chakkar se socho.)
