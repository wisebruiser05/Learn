# Part 3: Dhoondna aur Sajana

## 12. Recursion: line mein mera number kya hai

### Kahani
Mandir ki lambi line mein Aman khada hai. Jaanna hai ki woh kaunse number par hai. Woh aage wale se poochta hai: "tumhara number?" Woh bhi apne aage wale se poochta hai. Sabse aage wala bolta hai "main 1". Phir jawab wapas aata hai: 2, 3, 4... Aman tak. Sabne ek hi chhota kaam kiya: aage wale ka jawab + 1.

### Matlab kya hai
- **Recursion** = function jo khud ko **chhote** sawaal ke saath bulata hai.
- **Base case** = sabse chhota sawaal jiska jawab seedha pata hai ("main 1"). Yeh na ho to kabhi nahi rukega.
- **Call stack** = adhoore function calls ka dher (Chapter 8 wala stack). Har call apne variables ke saath upar rakha jata hai.
- **Stack overflow** = dher had se bada. Python mein `RecursionError`, aam taur par 1000 call ke aas-paas.
- **Memo** = nikala hua jawab likh lo, dobara mat nikaalo.
- **Tail recursion** = jab khud ko bulana function ka bilkul aakhri kaam ho. Kuch languages ise loop bana deti hain, **Python aur Java nahi**.

Recursion likhne ke teen sawaal:

```text
1. Sabse chhota sawaal kaunsa hai?         -> base case
2. Chhote sawaal ka jawab MIL GAYA maan lo. -> bharosa
3. Usse mera jawab kaise bana?             -> ek line
```

| | Time | Space (stack) |
|---|---|---|
| `number(n)`, ek call | O(n) | O(n) |
| `fib(n)`, do call, bina memo | lagbhag O(1.6^n) | O(n) |
| `fib(n)` memo ke saath | O(n) | O(n) |
| aadha karke ek call | O(log n) | O(log n) |

### Code
Call stack ko aankhon se dekho:

```python
def number(n, gehra=0):
    print("  " * gehra + f"number({n}) bulaya")
    if n == 1:                          # base case
        jawab = 1
    else:
        jawab = number(n - 1, gehra + 1) + 1
    print("  " * gehra + f"number({n}) = {jawab}")
    return jawab

number(4)
```

**Do call wali recursion** aur memo ki jhalak. Seedhi par ek ya do kadam chadh sakte ho; n seedhi kitne tareeke se? (Poori baat Chapter 27 mein.)

```python
from functools import lru_cache

calls = 0
def seedhi(n):
    global calls
    calls += 1
    if n <= 1:
        return 1
    return seedhi(n - 1) + seedhi(n - 2)

@lru_cache(maxsize=None)
def seedhi_memo(n):
    if n <= 1:
        return 1
    return seedhi_memo(n - 1) + seedhi_memo(n - 2)

for n in (5, 10, 20):
    calls = 0
    print(f"n={n:<3} tareeke {seedhi(n):>6}  calls {calls:>6}")
print("memo n=80:", seedhi_memo(80), "calls:",
      seedhi_memo.cache_info().misses)
```

**Sawaal 1: dabbe ke andar dabba.** Order ki list mein combo hai, combo mein aur combo. Kul kitne ka? Yahan loop se mushkil hai kyunki gehraai pata nahi:

```python
import random

def kul(order):
    if isinstance(order, int):              # base: seedha daam
        return order
    return sum(kul(x) for x in order)       # list: har tukda jodo

def kul_loop(order):                        # wahi kaam, apna stack
    stack, jod = [order], 0
    while stack:
        x = stack.pop()
        if isinstance(x, int):
            jod += x
        else:
            stack.extend(x)
    return jod

print(kul([20, [10, 15, [5, 5]], 40]))

def banao(r, g=4):
    if g == 0 or r.random() < 0.4:
        return r.randint(1, 9)
    return [banao(r, g - 1) for _ in range(r.randint(0, 3))]

def seedha_jod(x):                          # text ke ank jodo
    return sum(int(c) for c in str(x) if c.isdigit())

r = random.Random(1)
for _ in range(500):
    x = [banao(r)]
    assert kul(x) == kul_loop(x) == seedha_jod(x)
print("500 random order, teeno tareeke same")
```

**Sawaal 2: Hanoi ka mandir.** n thaali khambe A se C par le jao. Ek baar mein ek, badi kabhi chhoti ke upar nahi:

```python
def hanoi(n, se, tak, beech):
    if n == 0:
        return []
    return (hanoi(n - 1, se, beech, tak)       # upar ka dher hatao
            + [(n, se, tak)]                   # sabse badi thaali
            + hanoi(n - 1, beech, tak, se))    # dher wapas upar

for n, a, b in hanoi(3, "A", "C", "B"):
    print(f"thaali {n}: {a} -> {b}")

def jaanch(n):                                 # niyam sach mein maane?
    kh = {"A": list(range(n, 0, -1)), "B": [], "C": []}
    for t, a, b in hanoi(n, "A", "C", "B"):
        assert kh[a].pop() == t and (not kh[b] or kh[b][-1] > t)
        kh[b].append(t)
    assert kh["C"] == list(range(n, 0, -1))

for n in range(1, 11):
    jaanch(n)
print("chaal:", [len(hanoi(n, "A", "C", "B")) for n in range(1, 11)])
```

Bahut gehra gaye to:

```python fail
def number(n):
    return 1 if n == 1 else number(n - 1) + 1

print(number(500))
print(number(100_000))
```

### Line by line
- `number(4)` ka output: neeche jaate waqt sirf "bulaya", koi jawab nahi. Jawab wapas **upar aate** waqt bante hain. Chaar adhoore call ek saath stack par the, isliye space O(n).
- `seedhi(20)` ne 21,891 call kiye, jabki alag sawaal sirf 21 hain (0 se 20). Baaki sab dohraav. Memo ne har sawaal ek baar kiya: n=80 par 81 calls.
- `kul` mein bharosa dekho: hum andar ki list ke baare mein sochte hi nahi. "Uska jod mil jayega" maan kar bas jodte hain.
- `kul_loop` dikhata hai ki har recursion ko apne stack se loop bana sakte ho. Data bahut gehra ho to yahi raasta hai.
- Hanoi ki chaal 2^n - 1 hai. Yahan yeh kharab code nahi hai, sawaal hi itni chaal maangta hai.
- `number(500)` chala, `number(100_000)` had par gir gaya. `sys.setrecursionlimit` se had badha sakte ho, par yeh ilaaj nahi, sirf der hai.

**Tail recursion:** `def jod(n, ab_tak): return jod(n - 1, ab_tak + n)`. Aakhri kaam khud ko bulana hai, wapas aakar kuch karna nahi. Phir bhi Python har call stack par rakhta hai (error mein poora raasta dikhane ke liye). Isliye Python mein aisa code seedha `while` loop bana do.

**Kaise pehchano?** Sawaal ke andar wahi sawaal chhota ho kar dikhe: folder mein folder, ped mein ped, "pehla lo, baaki ka jawab". Ped, backtracking, merge sort, DP sab isi par khade hain.

**Asli kaam mein:** JSON ghoomna, comment ke neeche comment, folder ka size, category ke andar category.

### Galti mat karna
- Base case hai, par wahan tak pahunchte nahi: `number(0)` upar wale code mein minus mein chala jayega. Base ko `n <= 1` likhna zyada safe hai.
- `return` bhoolna: `hanoi(...)` bulaya par jawab upar bheja nahi, `None` mila.
- User se aaye JSON par bina had ki recursion. Koi 1 lakh gehra JSON bhej kar server gira sakta hai.

### Yaad rakho
Base case, bharosa, ek line ka jod. Wahi chhota sawaal baar-baar aaye to memo.

### Practice
Q12.1 `ulta(s)` recursion se string ulta karo. Time O(n²) kyun hai agar `s[1:]` use karo?
Q12.2 `ank_jod(9875)`: ank jodte jao jab tak ek ank na bache (9875 se 29, 11, 2). Recursion se.
Q12.3 `power(a, n)` O(log n) recursion se. Calls gino.
Q12.4 Ghar ke folder ki nested dict: value ya to size (int) ya dict. Har folder ka kul size do. (`du` command jaisa)
Q12.5 `[1, [2, [3, 4]], 5]` ko `[1, 2, 3, 4, 5]` banao, recursion se aur stack se. Kram wahi rahe. (Flatten Nested List)

## 13. Sorting 1: lambai ki line

### Kahani
PT sir ko bachche lambai se khade karne hain. Aman ka tareeka: baaju-baaju do bachche dekho, galat hon to badlo, poori line mein baar-baar. Riya ka: sabse chhota dhoondo, aage khada karo, phir baaki mein se. Zoya ka: ek-ek bachcha bulao aur use uski sahi jagah ghusa do, jaise taash ke patte haath mein. Teeno sahi hain. Kaam kitna hua, woh alag hai.

### Matlab kya hai
- **Sorting** = kram mein lagana.
- **Bubble sort** = padosi milao, galat to badlo. Har chakkar mein sabse bada ant mein pahunchta hai.
- **Selection sort** = baaki mein se sabse chhota chuno, aage rakho.
- **Insertion sort** = ek-ek karke sahi jagah ghusao.
- **Stable** = barabar cheezon ka purana kram bacha rahe. Naam se sort list ko marks se sort kiya, to same marks wale abhi bhi naam ke kram mein.
- **In-place** = extra jagah O(1).

```text
insertion:  [30 | 10 20 40]      | ke baayein sab sorted
            [10 30 | 20 40]
            [10 20 30 | 40]
            [10 20 30 40 |]
```

| | Best | Average, worst | Space | Stable |
|---|---|---|---|---|
| Bubble (jaldi ruko ke saath) | O(n) | O(n²) | O(1) | haan |
| Selection | O(n²) | O(n²) | O(1) | nahi |
| Insertion | O(n) | O(n²) | O(1) | haan |

### Code
Teeno, aur har ek ke kadam:

```python file=sort1.py
def bubble(a):
    a, tulna, badla = a[:], 0, 0
    for ant in range(len(a) - 1, 0, -1):
        hila = False
        for i in range(ant):
            tulna += 1
            if a[i] > a[i + 1]:
                a[i], a[i + 1] = a[i + 1], a[i]
                badla += 1
                hila = True
        if not hila:                  # poora chakkar shaant: ho gaya
            break
    return a, tulna, badla

def selection(a):
    a, tulna, badla = a[:], 0, 0
    for i in range(len(a) - 1):
        chhota = i
        for j in range(i + 1, len(a)):
            tulna += 1
            if a[j] < a[chhota]:
                chhota = j
        if chhota != i:
            a[i], a[chhota] = a[chhota], a[i]
            badla += 1
    return a, tulna, badla

def insertion(a):
    a, tulna, badla = a[:], 0, 0
    for i in range(1, len(a)):
        x, j = a[i], i
        while j > 0:
            tulna += 1
            if a[j - 1] <= x:         # <= se stable rehta hai
                break
            a[j] = a[j - 1]           # khiskao
            badla += 1
            j -= 1
        a[j] = x
    return a, tulna, badla
```

```python
import random
from jaanch import jaancho
from sort1 import bubble, insertion, selection

r = random.Random(1)
n = 200
tarah = {
    "phenta hua": r.sample(range(n), n),
    "pehle se sorted": list(range(n)),
    "lagbhag sorted": [i ^ 1 for i in range(n)],
    "poora ulta": list(range(n, 0, -1)),
}
print(f"{'n = 200':<16}{'bubble':>14}{'selection':>14}{'insertion':>14}")
for naam, a in tarah.items():
    k = [f(a)[1:] for f in (bubble, selection, insertion)]
    print(f"{naam:<16}" + "".join(f"{f'{t}/{b}':>14}" for t, b in k))

for f in (bubble, selection, insertion):
    def tez(a, f=f):
        return f(a)[0]
    tez.__name__ = f.__name__
    jaancho(tez, sorted, lambda r: (
        [r.randint(0, 9) for _ in range(r.randint(0, 9))],))
```

Ginti `tulna/badla` hai. Ab **stability** aankhon se. Naam ke kram wali list ko marks se sort karo:

```python
def insertion_key(a, key):
    a = a[:]
    for i in range(1, len(a)):
        x, j = a[i], i
        while j > 0 and key(a[j - 1]) > key(x):
            a[j] = a[j - 1]
            j -= 1
        a[j] = x
    return a

def selection_key(a, key):
    a = a[:]
    for i in range(len(a)):
        c = min(range(i, len(a)), key=lambda j: key(a[j]))
        a[i], a[c] = a[c], a[i]
    return a

log = [("Aman", 80), ("Dev", 80), ("Riya", 60), ("Zoya", 80)]
marks = lambda x: x[1]
print("insertion:", [n for n, _ in insertion_key(log, marks)])
print("selection:", [n for n, _ in selection_key(log, marks)])
print("Python:   ", [n for n, _ in sorted(log, key=marks)])
```

**Sawaal: kam se kam padosi adla-badli.** Bachche line mein hain. Sirf padosi badal sakte ho. Sorted karne mein kam se kam kitni adla-badli? Jawab: jitni **ulti jodiyan** (inversions) hain. Bubble sort utni hi karta hai:

```python
from jaanch import jaancho
from sort1 import bubble

def adla_badli(a):
    return bubble(a)[2]

def ulti_jodi(a):
    return sum(a[i] > a[j] for j in range(len(a)) for i in range(j))

print(adla_badli([3, 1, 2]), adla_badli([4, 3, 2, 1]))
jaancho(adla_badli, ulti_jodi,
        lambda r: ([r.randint(0, 9) for _ in range(r.randint(0, 9))],))
```

### Line by line
- Selection hamesha 19,900 tulna karta hai (n(n-1)/2), chahe list pehle se sorted ho. Par badalna bahut kam: zyada se zyada n - 1. Jahan likhna mehnga ho wahan yeh faida hai.
- Pehle se sorted par bubble aur insertion sirf 199 tulna mein nikal gaye. Lagbhag sorted par insertion bubble se bhi sasta.
- Poore ulte par teeno 19,900. Yahi worst case hai.
- Selection ne pehla kadam Riya ko aage laya aur Aman ko door phenk diya, Dev ke peeche. Isliye woh stable nahi. Insertion aur Python ka `sorted` kram bachate hain.
- `<=` ko `<` karoge to insertion sorted to dega, par barabar walon ka kram bigaad dega.
- Bubble ki har adla-badli theek **ek** ulti jodi seedhi karti hai. Isliye ginti barabar nikli.

**Kab kaam aata hai?** Kaam par hamesha `sort()` lo. Par yeh teen jaan lo kyunki:

- Chhoti list (kuch darjan) par insertion bade sort se tez hota hai. Python ka apna sort bhi chhote tukdon par insertion chalata hai (Chapter 14).
- Interviewer "stable kya hai" zaroor poochta hai.
- "Data lagbhag sorted hai" sunte hi insertion bolo.

### Galti mat karna
Do cheezon se sort karna ho (marks, phir naam) aur stable sort ka faida na lena. Do raaste: `key=lambda x: (-x.marks, x.naam)`, ya pehle naam se sort, phir marks se (sort stable hai, isliye chalega). Kram ulta kiya (pehle marks, phir naam) to galat.

SQL mein barabar rows ka kram **tay nahi** hai. Page 1 aur page 2 par ek hi row aa sakti hai. `order by marks desc, id` likho.

### Yaad rakho
Bubble padosi, selection chuno, insertion ghusao. Stable = barabar walon ka kram bacha.

### Practice
Q13.1 `[5, 2, 4, 1]` par insertion sort haath se: har chakkar ke baad list likho. Code se milao.
Q13.2 Insertion sort mein jagah binary search se dhoondo (`bisect`). Tulna kitni ghati? Kya ab O(n log n) ho gaya?
Q13.3 List mein har cheez apni sahi jagah se zyada se zyada `k` door hai. Insertion ka kharcha kya hoga? Chala kar gino.
Q13.4 Selection sort ko stable banao. Kya kharcha badha?
Q13.5 Class ki list ko marks ghatte, aur same marks par naam badhte kram mein lagao, do alag tareekon se.

## 14. Sorting 2: do sorted dher milana

### Kahani
Teacher ke paas 100 copiyan hain, roll number se lagani hain. Woh aadhi Riya ko, aadhi Aman ko deti hai. Dono apna dher laga kar laate hain. Ab teacher sirf dono dher ke **upar** wali copy dekhti hai: jo chhoti, woh pehle. 100 copiyan, 100 nazar. Riya ne bhi apna dher aise hi do doston mein baanta tha.

### Matlab kya hai
- **Divide and conquer** = todo, chhote hal karo, jodo.
- **Merge sort** = aadha-aadha todo, sorted dher milao.
- **Quick sort** = ek **pivot** chuno; chhote baayein, bade daayein; dono taraf dobara.
- **Heap sort** = sabse bada baar-baar nikaalo, heap se (heap ki poori baat Chapter 20 mein).
- **Counting sort** = tulna hi mat karo, gino. Values ka range chhota ho tab.
- **Radix sort** = pehle ikai se sort, phir dahai se, phir saikda.
- **Timsort** = Python aur Java (objects) ka asli sort. Pehle se sorted tukde (**runs**) dhoondh kar milata hai.
- **Custom key** = kis baat par sort karna hai, yeh batane wala function.

```text
        [5 2 8 1]                 log n manzil
       /         \
    [5 2]       [8 1]             har manzil par n kaam
    /   \       /   \
  [5]  [2]    [8]  [1]            kul O(n log n)
    \   /       \   /
    [2 5]       [1 8]
        \       /
       [1 2 5 8]
```

| | Average | Worst | Space | Stable |
|---|---|---|---|---|
| Merge | O(n log n) | O(n log n) | O(n) | haan |
| Quick | O(n log n) | **O(n²)** | O(log n) average | nahi |
| Heap | O(n log n) | O(n log n) | O(1) | nahi |
| Counting (range k) | O(n + k) | O(n + k) | O(n + k) | haan |
| Radix (d ank) | O(d x n) | O(d x n) | O(n) | haan |
| Timsort | O(n log n) | O(n log n) | O(n) | haan |

Tulna se sort karne wala koi bhi tareeka worst case mein O(n log n) se behtar nahi ho sakta. Counting aur radix tulna karte hi nahi, isliye woh bach nikalte hain.

### Code
Tulna ginne ke liye number ko ek dabbe mein daalte hain jo `<` par ginta hai:

```python file=sort2.py
import random

class G:                               # tulna ginne wala number
    ginti = 0
    def __init__(self, v): self.v = v
    def __lt__(self, o):
        G.ginti += 1
        return self.v < o.v

def merge(a):
    if len(a) <= 1:
        return a
    m = len(a) // 2
    x, y = merge(a[:m]), merge(a[m:])
    out, i, j = [], 0, 0
    while i < len(x) and j < len(y):
        if y[j] < x[i]:                # barabar par x pehle: stable
            out.append(y[j])
            j += 1
        else:
            out.append(x[i])
            i += 1
    return out + x[i:] + y[j:]

def quick(a, pivot=lambda l, r: l):    # default: pehla (kharab)
    a = a[:]
    kaam = [(0, len(a) - 1)]           # apna stack, recursion nahi
    while kaam:
        l, r = kaam.pop()
        if l >= r:
            continue
        p = pivot(l, r)
        a[p], a[r] = a[r], a[p]
        likho = l
        for i in range(l, r):
            if a[i] < a[r]:
                a[likho], a[i] = a[i], a[likho]
                likho += 1
        a[likho], a[r] = a[r], a[likho]    # pivot apni pakki jagah
        kaam += [(l, likho - 1), (likho + 1, r)]
    return a

def quick_random(a):
    r_ = random.Random(1)
    return quick(a, lambda l, r: r_.randint(l, r))

def heap(a):
    a = a[:]

    def neeche(i, n):                  # bada upar, chhota neeche
        while (c := 2 * i + 1) < n:
            if c + 1 < n and a[c] < a[c + 1]:
                c += 1
            if not a[i] < a[c]:
                return
            a[i], a[c] = a[c], a[i]
            i = c

    for i in range(len(a) // 2 - 1, -1, -1):
        neeche(i, len(a))
    for ant in range(len(a) - 1, 0, -1):
        a[0], a[ant] = a[ant], a[0]    # sabse bada ant mein
        neeche(0, ant)
    return a
```

```python
import random
from jaanch import jaancho
from sort2 import G, heap, merge, quick, quick_random

sab = [merge, quick, quick_random, heap, sorted]
n = 1000
r = random.Random(2)
print(f"{'n = 1000':<14}" + "".join(f"{f.__name__:>13}" for f in sab))
for naam, a in (("phenta hua", r.sample(range(n), n)),
                ("sorted", list(range(n)))):
    print(f"{naam:<14}", end="")
    for f in sab:
        G.ginti = 0
        f([G(x) for x in a])
        print(f"{G.ginti:>13}", end="")
    print()

for f in sab[:4]:
    jaancho(f, sorted, lambda r: (
        [r.randint(0, 9) for _ in range(r.randint(0, 12))],))
```

**Bina tulna ke:** umar 0 se 100 hi hoti hai, to 101 dabbe kaafi hain.

```python
from jaanch import jaancho

def counting(a, k=101):
    ginti = [0] * k
    for x in a:
        ginti[x] += 1
    return [x for x in range(k) for _ in range(ginti[x])]

def radix(a):
    jagah = 1
    while a and jagah <= max(a):
        dabbe = [[] for _ in range(10)]
        for x in a:                        # kram bacha: stable
            dabbe[x // jagah % 10].append(x)
        a = [x for d in dabbe for x in d]
        jagah *= 10
    return a

a = [170, 45, 75, 90, 802, 24, 2, 66]
for jagah in (1, 10, 100):
    a.sort(key=lambda x: x // jagah % 10)  # ek ank par stable sort
    print(f"{jagah:>3} ka ank:", a)
jaancho(counting, sorted, lambda r: (
    [r.randint(0, 100) for _ in range(r.randint(0, 20))],))
jaancho(radix, sorted, lambda r: (
    [r.randint(0, 9999) for _ in range(r.randint(0, 20))],))
```

**Library se, custom key.** Kaam par yahi chalega:

```python
from functools import cmp_to_key
from itertools import permutations
from jaanch import jaancho

order = [("Riya", 250, "delhi"), ("aman", 90, "pune"),
         ("Dadi", 250, "agra")]
print([o[0] for o in sorted(order, key=lambda o: (-o[1], o[0].lower()))])
print([o[0] for o in sorted(order, key=lambda o: o[0].lower())])

# number jodkar sabse bada number banao: [3, 30, 34] -> 34330
def bada_number(a):
    def pehle(x, y):                       # x+y bada to x pehle
        return -1 if x + y > y + x else 1 if x + y < y + x else 0
    return int("".join(sorted(map(str, a), key=cmp_to_key(pehle))))

print(bada_number([3, 30, 34, 5, 9]))
jaancho(bada_number, lambda a: max(
        int("".join(p)) for p in permutations(map(str, a))),
        lambda r: ([r.randint(0, 99) for _ in range(r.randint(1, 5))],),
        baar=200)
```

**Sawaal: k-va sabse bada, poora sort kiye bina.** Quick sort ka aadha kaam: pivot ke baad sirf **ek** taraf jao. Average O(n). (Mashhoor naam: Kth Largest Element, tareeka: Quickselect.)

```python
import random
from jaanch import jaancho

def kva_bada(a, k):
    r = random.Random(0)
    while True:
        p = r.choice(a)
        bade = [x for x in a if x > p]
        barabar = a.count(p)
        if k <= len(bade):
            a = bade
        elif k <= len(bade) + barabar:
            return p
        else:
            k -= len(bade) + barabar
            a = [x for x in a if x < p]

def banao(r):
    a = [r.randint(0, 20) for _ in range(r.randint(1, 12))]
    return a, r.randint(1, len(a))

print(kva_bada([3, 9, 1, 7, 7], 3))
jaancho(kva_bada, lambda a, k: sorted(a)[-k], banao)
```

### Line by line
- Phente hue 1000 par sab lagbhag 9 se 17 hazaar tulna ke beech. Chapter 13 wale tareeke yahan lagbhag 5 lakh lete.
- Sorted list par `quick` (pehla pivot) 4,99,500 tulna: har baar pivot sabse chhota nikla, ek taraf khaali, dusri taraf sab. Yahi O(n²) hai. Random pivot ne ise wapas neeche la diya.
- Sorted list par Python ka `sorted` (Timsort) sirf 999 tulna: ek nazar mein dekh liya ki sab ek hi run hai. Asli data aksar aadha sorted hota hai, isliye Timsort jeetta hai.
- Radix ka jaadu stable hone mein hai: ikai se lagaya kram dahai lagate waqt barabar walon mein bacha rehta hai.
- `-o[1]` se zyada paisa pehle, `lower()` se chhote-bade akshar barabar. Number na ho aur ulta kram chahiye to do baar stable sort karo.
- `cmp_to_key`: jab "kaun pehle" sirf do ko aamne-saamne rakh kar pata chale.
- `kva_bada`: har baar lagbhag aadha chhoot jata hai, n + n/2 + n/4 + ... = 2n. Worst O(n²) hai, par random pivot se bahut kam sambhav.

| Haalat | Kya loon |
|---|---|
| aam kaam | `sorted` / `.sort()` |
| memory tang, worst pakka chahiye | heap sort |
| values chhote range mein | counting |
| data RAM se bada | merge sort, tukde file par (**external sort**) |
| sirf top k | heap (Chapter 20) ya quickselect |

**Kaise pehchano?** Kram badalne se jawab nahi badalta, aur sort ke baad padosi hi kaafi hain? To sort karo. O(n log n) manzoor hai jab n 10 lakh tak ho.

**Asli kaam mein:** database `order by` index ho to sort karta hi nahi (Databases book Chapter 18-19), data RAM se bada ho to disk par merge sort karta hai. Git ka log samay se, search ke nateeje score se.

### Galti mat karna
- `a = a.sort()`: `.sort()` `None` lautata hai. `a.sort()` ya `a = sorted(a)`.
- JavaScript ka `[10, 9, 1].sort()` bina function ke **text** ki tarah sort karta hai: `1, 10, 9`. `(a, b) => a - b` do.
- `cmp` function jo kabhi "barabar" (0) nahi bolta. Java aisi tulna par error phenk sakta hai ("Comparison method violates its general contract").
- Top 10 ke liye 1 crore ka poora sort.

### Yaad rakho
Merge: todo aur milao. Quick: pivot random. Kaam par `sorted(key=...)`.

### Practice
Q14.1 Merge sort mein thoda jod kar ulti jodiyan (inversions) O(n log n) mein gino.
Q14.2 `quick` ko 1000 **barabar** number do. Random pivot bhi dheema kyun hai? Teen hisson (chhota, barabar, bada) se theek karo.
Q14.3 Roll number 1 se 60 hain, bachche 60. O(n) mein, in-place sort. (Cyclic Sort)
Q14.4 Version sort karo: `["1.10", "1.9", "1.2.1"]` sahi kram mein.
Q14.5 Time slot ki list se: kya koi do slot takrate hain? Sort se O(n log n).

## 15. Binary search: number socho, main bataunga

### Kahani
Riya ne 1 se 100 ke beech ek number socha. Aman poochta hai: "50 se bada?" "Haan." "75 se bada?" "Nahi." Har jawab par aadhe number gayab. 7 sawaal mein kaam khatam. Chhotu 1, 2, 3 karke poochta raha, 73 sawaal. Yeh khel sirf isliye chalta hai kyunki number **kram** mein hain.

### Matlab kya hai
- **Binary search** = beech dekho, aadha hatao. O(log n). 10 lakh cheezon mein bhi 20 kadam.
- Asli zaroorat "sorted" nahi, yeh hai: **nahi nahi nahi haan haan haan**. Ek jagah ke baad jawab hamesha "haan". Humein pehla "haan" dhoondna hai.
- **Lower bound** = pehli jagah jahan `a[i] >= x`. **Upper bound** = pehli jagah jahan `a[i] > x`.
- **Binary search on answer** = list mein nahi, **jawab** ke range mein dhoondo: "5 ghante mein ho jayega? 6 mein?"
- **Rotated array** = sorted list jo beech se kaat kar ghuma di gayi: `[30, 40, 50, 10, 20]`.

```text
x = 7 kahan?     1  3  5  7  7  9
a[i] >= 7 ?      N  N  N  H  H  H
                          ^ lower bound = 3
a[i] > 7 ?       N  N  N  N  N  H
                                ^ upper bound = 5     ginti 5 - 3 = 2
```

| Tareeka | Time |
|---|---|
| ek-ek dekho | O(n) |
| binary search | O(log n) |
| pehle sort, phir **ek** baar dhoondo | O(n log n), seedhe se bhi mehnga |
| answer par, har jaanch O(n) | O(n log range) |

### Code
**Ek hi template**, sab jagah. `ok(i)` woh sawaal hai jiska jawab N N N H H H hai:

```python lib=bs.py
def pehla_haan(l, r, ok):
    """l..r-1 mein pehla i jahan ok(i) sach. Koi nahi to r."""
    while l < r:
        m = (l + r) // 2
        if ok(m):
            r = m             # m khud jawab ho sakta hai, rakho
        else:
            l = m + 1         # m jawab nahi, hatao
    return l
```

```python
from bisect import bisect_left, bisect_right
from bs import pehla_haan
from jaanch import jaancho

a = [1, 3, 5, 7, 7, 9]
print("lower:", pehla_haan(0, len(a), lambda i: a[i] >= 7),
      "| bisect_left:", bisect_left(a, 7))
print("upper:", pehla_haan(0, len(a), lambda i: a[i] > 7),
      "| bisect_right:", bisect_right(a, 7))

kadam = []
pehla_haan(0, 1_000_000, lambda i: kadam.append(i) or i >= 730_000)
print("10 lakh mein kadam:", len(kadam), "| pehle teen:", kadam[:3])

def jagah(a, x):                       # x ka pehla index, ya -1
    i = pehla_haan(0, len(a), lambda i: a[i] >= x)
    return i if i < len(a) and a[i] == x else -1

jaancho(jagah, lambda a, x: a.index(x) if x in a else -1, lambda r: (
    sorted(r.randint(0, 9) for _ in range(r.randint(0, 9))),
    r.randint(-1, 10)))
```

**Sawaal 1: jawab par binary search.** Dadi ko laddu ke dabbe pahunchane hain, kram badal nahi sakte. `din` dinon mein sab pahunchne chahiye. Thele ki kam se kam kitni shakti (ek din mein kitne laddu) chahiye? (Mashhoor naam: Capacity To Ship Packages.) Dheema: shakti 1, 2, 3... aazmao. Par shakti badhe to din kabhi nahi badhte: N N N H H H!

```python
from bs import pehla_haan
from jaanch import jaancho

def kitne_din(dabbe, shakti):
    din = 1
    bhara = 0
    for d in dabbe:
        if bhara + d > shakti:
            din, bhara = din + 1, 0
        bhara += d
    return din

def kam_shakti(dabbe, din):
    return pehla_haan(max(dabbe), sum(dabbe),
                      lambda s: kitne_din(dabbe, s) <= din)

dabbe = [3, 2, 2, 4, 1, 4]
for s in range(4, 9):
    print(f"shakti {s}: {kitne_din(dabbe, s)} din",
          "H" if kitne_din(dabbe, s) <= 3 else "N")
print("3 din ke liye:", kam_shakti(dabbe, 3))

def dheema(dabbe, din):                    # har tarah ke tukde
    if din == 1:
        return sum(dabbe)
    return min(max(sum(dabbe[:i]), dheema(dabbe[i:], din - 1))
               for i in range(len(dabbe) + 1))

jaancho(kam_shakti, dheema, lambda r: (
    [r.randint(1, 9) for _ in range(r.randint(1, 7))], r.randint(1, 4)))
```

**Sawaal 2: ghumayi hui list.** Raat ki shift ka register beech se shuru hai. Isme `x` kahan? O(log n). (Mashhoor naam: Search in Rotated Sorted Array.) Kahin se bhi kaato, **ek aadha hamesha sorted** hota hai:

```python
from jaanch import jaancho

def ghuma_dhoondo(a, x):
    l, r = 0, len(a) - 1
    while l <= r:
        m = (l + r) // 2
        if a[m] == x:
            return m
        if a[l] <= a[m]:                   # baayan aadha sorted
            if a[l] <= x < a[m]:
                r = m - 1
            else:
                l = m + 1
        else:                              # daayan aadha sorted
            if a[m] < x <= a[r]:
                l = m + 1
            else:
                r = m - 1
    return -1

print(ghuma_dhoondo([30, 40, 50, 10, 20], 10))

def banao(r):
    a = sorted(r.sample(range(20), r.randint(0, 9)))   # dohre nahi
    k = r.randint(0, 9)
    return a[k:] + a[:k], r.randint(0, 19)

jaancho(ghuma_dhoondo,
        lambda a, x: a.index(x) if x in a else -1, banao)
```

### Line by line
- Template ke do niyam yaad karo: `ok(m)` sach to `r = m` (m ko rakho), jhooth to `l = m + 1` (m ko hatao). `while l < r`. Range har baar chhoti hoti hai, isliye kabhi nahi atakta.
- 10 lakh mein 20 kadam. Pehla sawaal 5,00,000 par: aadha gayab.
- `kam_shakti` ki had: kam se kam `max(dabbe)` (warna sabse bada dabba uthega hi nahi), zyada se zyada `sum` (sab ek din mein). Template `r` ko tab lautata hai jab beech mein koi haan na mile, aur `sum` par to hamesha haan hai.
- Table mein shakti badhne par din kabhi nahi badhe. Yeh ek-taraf-jaana (**monotonic**) hi binary search ki chaabi hai. Likhne se pehle ise apne aap ko samjhao.
- `ghuma_dhoondo` mein `a[l] <= a[m]` ka `<=` zaroori hai: do hi cheezein bachi hon to `l == m` hota hai.

**Kaise pehchano?**

- "Sorted" + "dhoondo" to seedha.
- "**Kam se kam** kitna ... ki kaam ho jaye" ya "**zyada se zyada** kitna ... ki phir bhi chale" to answer par. Pehchaan: jawab diya ho to jaanchna aasaan hai, seedha nikaalna mushkil.
- n arbon mein hai, ya O(log n) maanga hai.

**Asli kaam mein:** database ka B-tree index isi ka bada bhai hai (Databases book Chapter 18). `git bisect` commits par yahi karta hai: "kis commit se bug aaya?" (DevOps book Chapter 8). Load test mein "kitne user tak server tikega".

### Galti mat karna
- `l = m` likhna (bina + 1): do cheezein bachne par loop **kabhi nahi** rukega.
- Bina sorted list par `bisect`. Koi error nahi, bas galat jawab.
- Ek baar dhoondne ke liye sort mat karo, `in` hi sasta hai.
- Java mein `(l + r) / 2` overflow (Chapter 11).

### Yaad rakho
N N N H H H banao, pehla H dhoondo. Haan to `r = m`, nahi to `l = m + 1`.

### Practice
Q15.1 Sorted list mein `x` kitni baar aaya, O(log n) mein. (First and Last Position)
Q15.2 `n` ka poora square root (neeche wala), bina `sqrt` ke. 10^18 par bhi.
Q15.3 Ghumayi hui list (dohre nahi) ka sabse chhota number O(log n) mein. (Find Minimum in Rotated Sorted Array)
Q15.4 Kele ke dher hain. Ghante mein `k` kele, ek ghante mein ek hi dher. `h` ghante mein sab khatam ho, sabse chhota `k`? (Koko Eating Bananas)
Q15.5 Nadi ke paar jaane ke patthar tay jagah par hain. `c` jhande lagane hain taaki paas-paas ke do jhandon ki doori zyada se zyada ho. (Aggressive Cows)

## 16. Backtracking: bhool bhulaiya

### Kahani
Mele ki bhool bhulaiya mein Chhotu har mod par baayan raasta leta hai aur deewar par chalk se nishaan lagata hai. Raasta band mila to **ek mod wapas** aata hai, nishaan mitata hai, aur doosra raasta leta hai. Poora baahar jaakar dobara shuru nahi karta. Aise hi use bahar ka raasta mil jata hai, ya pakka pata chal jata hai ki raasta hai hi nahi.

### Matlab kya hai
- **Backtracking** = ek kadam chuno, aage badho, na bane to **woh kadam wapas lo**, agla aazmao.
- **Subset** = kuch bhi chuno (2^n). **Permutation** = sabko alag kram mein (n!). **Combination** = theek k chuno.
- **N-Queens** = n x n board par n rani, koi kisi ko na kaate.
- **Pruning** = jis daali par jawab ho hi nahi sakta, use wahin kaat do. Isi se backtracking kaam ka banta hai.

```text
                    []
          lo aam /      \ chhodo
             [aam]        []
        lo seb/  \      /   \
     [aam,seb] [aam] [seb]   []        2 cheez, 4 patte = 2^2
```

Dhaancha hamesha yahi:

```text
def chalo(ab_tak):
    if poora ho gaya:  copy karke rakho; return
    for har agla kadam:
        if kadam galat:  continue        <- pruning
        kadam lo
        chalo(...)
        kadam WAPAS lo                   <- backtrack
```

| Sawaal | Kitne raaste | Kitna n chalega |
|---|---|---|
| subsets | 2^n | 20 ke aas-paas |
| permutations | n! | 9-10 |
| N-Queens, pruning ke saath | n! se bahut kam | 10-12 (Python) |

### Code
Subsets aur permutations, library se milakar:

```python
from itertools import combinations, permutations
from jaanch import jaancho

def subsets(a):
    out, ab = [], []

    def chalo(i):
        if i == len(a):
            out.append(ab[:])          # copy! ab aage badlega
            return
        ab.append(a[i])                # lo
        chalo(i + 1)
        ab.pop()                       # wapas
        chalo(i + 1)                   # chhodo

    chalo(0)
    return sorted(out)

def perms(a):
    out, ab, liya = [], [], [False] * len(a)

    def chalo():
        if len(ab) == len(a):
            out.append(ab[:])
            return
        for i, x in enumerate(a):
            if liya[i]:
                continue
            liya[i] = True
            ab.append(x)
            chalo()
            ab.pop()
            liya[i] = False

    chalo()
    return sorted(out)

print(subsets(["aam", "seb"]))
print(["".join(p) for p in perms("abc")])

def banao(r):
    return (r.sample(range(9), r.randint(0, 5)),)

jaancho(subsets, lambda a: sorted(
    list(c) for k in range(len(a) + 1) for c in combinations(a, k)),
    banao, baar=50)
jaancho(perms, lambda a: sorted(map(list, permutations(a))),
        banao, baar=50)
```

**Sawaal 1: jod banao.** Sikkon mein se (har ek jitni baar chaho) `kul` banane ke saare tareeke. (Mashhoor naam: Combination Sum.) Pruning ka asar gino:

```python
def tareeke(sikke, kul, kaato):
    sikke, out, ab, kadam = sorted(sikke), [], [], 0

    def chalo(i, baaki):
        nonlocal kadam
        kadam += 1
        if baaki == 0:
            out.append(ab[:])
        if baaki <= 0:
            return
        for j in range(i, len(sikke)):
            if kaato and sikke[j] > baaki:
                break                      # aage sab aur bade hain
            ab.append(sikke[j])
            chalo(j, baaki - sikke[j])     # j hi: dobara le sakte
            ab.pop()

    chalo(0, kul)
    return out, kadam

print(tareeke([2, 3, 5], 8, True)[0])
for kaato in (False, True):
    out, kadam = tareeke([2, 3, 5, 7, 11], 40, kaato)
    print("pruning" if kaato else "bina   ", "| tareeke", len(out),
          "| kadam", kadam)
```

**Sawaal 2: N-Queens.** Har row mein ek rani. Column aur dono tirchhi line yaad rakho. Ek tirchhi par `r - c` same, doosri par `r + c`:

```python
from itertools import permutations

def rani(n):
    out, jagah = [], []
    col, d1, d2 = set(), set(), set()

    def chalo(r):
        if r == n:
            out.append(jagah[:])
            return
        for c in range(n):
            if c in col or r - c in d1 or r + c in d2:
                continue
            col.add(c), d1.add(r - c), d2.add(r + c)
            jagah.append(c)
            chalo(r + 1)
            jagah.pop()
            col.remove(c), d1.remove(r - c), d2.remove(r + c)

    chalo(0)
    return out

for c in rani(6)[0]:
    print(" ".join("R" if i == c else "." for i in range(6)))

def dheema(n):
    return [list(p) for p in permutations(range(n))
            if len({r - c for r, c in enumerate(p)}) == n
            and len({r + c for r, c in enumerate(p)}) == n]

assert all(rani(n) == dheema(n) for n in range(1, 8))
print("n = 1..8 ke jawab:", [len(rani(n)) for n in range(1, 9)])
```

**Sawaal 3: Sudoku.** Khaali khaana lo, jo number baith sakta hai baithao, aage badho, na bane to mitao. Ek samajhdaari: pehle woh khaana lo jisme **sabse kam** options hain:

```python
def options(b, r, c):
    dikhe = set(b[r]) | {b[i][c] for i in range(9)}
    y, x = r // 3 * 3, c // 3 * 3
    dikhe |= {b[i][j] for i in range(y, y + 3) for j in range(x, x + 3)}
    return [k for k in range(1, 10) if k not in dikhe]

def hal(b, samajhdaar):
    kadam = 0

    def chalo():
        nonlocal kadam
        kadam += 1
        khaali = [(r, c) for r in range(9) for c in range(9)
                  if b[r][c] == 0]
        if not khaali:
            return True
        if samajhdaar:
            r, c = min(khaali, key=lambda k: len(options(b, *k)))
        else:
            r, c = khaali[0]
        for k in options(b, r, c):
            b[r][c] = k
            if chalo():
                return True
            b[r][c] = 0
        return False

    return chalo(), kadam

sawaal = """53..7.... 6..195... .98....6.
8...6...3 4..8.3..1 7...2...6
.6....28. ...419..5 ....8..79"""

for samajhdaar in (False, True):
    b = [[int(c) if c != "." else 0 for c in row]
         for row in sawaal.split()]
    print("mila:", *hal(b, samajhdaar), "kadam")
for row in b[:3]:
    print(*row)
sahi = set(range(1, 10))
assert all(set(row) == sahi for row in b)
assert all(set(k) == sahi for k in zip(*b))
assert all({b[r + i][c + j] for i in range(3) for j in range(3)} == sahi
           for r in (0, 3, 6) for c in (0, 3, 6))
print("har row, column, dabba sahi")
```

### Line by line
- `ab[:]` ki copy sabse zaroori akshar hai. `out.append(ab)` likhte to ant mein sab ek hi khaali list dikhate.
- "lo" ke baad `pop`, tab "chhodo". Har kadam jo liya, wapas hua. `ab` har samay sirf abhi ke raaste ka haal hai.
- `chalo(j, ...)` mein `j` se shuru karne se `[2, 3, 3]` aur `[3, 2, 3]` dono nahi bante.
- Pruning: jawab utne hi, kadam kam. Sort karne se `break` lag paya, `continue` se bhi behtar.
- N-Queens mein n = 2 aur 3 ka koi hal nahi, 8 ke 92. Teen set se "yahan rakh sakta hoon?" O(1) hua.
- Sudoku mein samajhdaar tareeke ke kadam kaafi kam: 51 khaali khaane aur 52 kadam, yaani ek bhi galat anumaan nahi hua. Yeh aasaan sudoku hai, mushkil sudoku mein samajhdaar tareeka bhi kabhi-kabhi wapas aata hai.

**Kaise pehchano?** "**Saare** tareeke do", "koi ek hal dhoondo jo sab niyam maane", aur n chhota (20 se kam). Agar sirf **ginti** ya **sabse achha** chahiye to ruko, shayad DP hai (Chapter 27).

**Asli kaam mein:** exam ya shift ka timetable, regex engine (galat pattern par backtracking se server atak sakta hai), package manager ka "kaunse version saath chalenge", puzzle.

### Galti mat karna
- Kadam wapas lena bhoolna, ya beech mein `return` kar dena jisse wapas lene wali line chhoot jaye.
- Dohre wale input par dohre jawab: `[1, 1, 2]` ke subsets. Sort karo aur `if j > i and a[j] == a[j-1]: continue`.
- User ke input par bina had ka backtracking. Time ki had lagao.

### Yaad rakho
Chuno, chalo, wapas lo. Jaldi kaato.

### Practice
Q16.1 Phone ke keypad par "23" ke saare shabd: ad, ae, af, bd... (Letter Combinations)
Q16.2 n jodi bracket ke saare sahi tareeke: n = 3 par 5. (Generate Parentheses)
Q16.3 `[1, 2, 2]` ke subsets, bina dohre ke. (Subsets II)
Q16.4 Akshar ke grid mein shabd dhoondo: upar-neeche-baayein-daayein, ek khaana ek baar. (Word Search)
Q16.5 Text ko aise kaato ki har tukda palindrome ho, saare tareeke: "aab". (Palindrome Partitioning)

## 17. Greedy aur Intervals: ek stage, bahut saare show

### Kahani
Mele mein ek stage hai aur 5 log show karna chahte hain. Sabke time alag hain, kuch takrate hain. Aman bolta hai "jo sabse pehle shuru ho use lo". Pehla wala hi 5 ghante baitha raha. Riya bolti hai "jo sabse pehle **khatam** ho use lo", taaki stage jaldi khaali ho. Riya ka tareeka kabhi nahi haarta.

### Matlab kya hai
- **Greedy** = har kadam par abhi ka sabse achha chuno, peeche mudkar mat dekho.
- Greedy **hamesha sahi nahi** hota. Sahi tab jab saabit kar sako ki pehla lalchi kadam kisi bhi sabse achhe jawab mein baith sakta hai (**exchange argument** = adla-badli wali daleel).
- **Interval** = `(shuru, ant)`. **Overlap** = `a.shuru < b.ant and b.shuru < a.ant`.
- **Activity selection** = bina takraye sabse zyada interval.
- **Merge intervals** = takrate hue jodkar ek.
- **Sweep line** = samay par ek line chalao, sirf ghatnaon par ruko: koi aaya +1, koi gaya -1.

```text
Kathak   |====|
Natak      |============|
Jaadu          |===|
Gaana              |=====|
Kavita                    |==|
         9    10   11    12   13
```

| Sawaal | Kis par sort | Time |
|---|---|---|
| sabse zyada show | **ant** | O(n log n) |
| takrate jodo | **shuru** | O(n log n) |
| ek saath sabse zyada kitne | ghatnayein | O(n log n) |

### Code
Kab greedy sahi hai, kab nahi? Sikkon se. 10 rupaye ke sikke 1, 2, 5 hain: bade se shuru karo, chalega. Par sikke 1, 5, 7 hon to?

```python
from functools import lru_cache

def lalchi(sikke, kul):
    k = 0
    for s in sorted(sikke, reverse=True):
        k += kul // s
        kul %= s
    return k

def sahi(sikke, kul):
    @lru_cache(None)
    def f(x):
        return 0 if x == 0 else 1 + min(f(x - s) for s in sikke if s <= x)
    return f(kul)

print("1,2,5  -> 11 rupaye:", lalchi([1, 2, 5], 11), sahi([1, 2, 5], 11))
print("1,5,7  -> 10 rupaye:", lalchi([1, 5, 7], 10), sahi([1, 5, 7], 10))
galat = [x for x in range(1, 30)
         if lalchi([1, 5, 7], x) != sahi([1, 5, 7], x)]
print("1,5,7 mein lalchi yahan haara:", galat)
```

**Sawaal 1: sabse zyada show.** Teen lalchi tareeke, sirf ek sahi:

```python
import random
from itertools import combinations
from jaanch import jaancho

def chuno(show, key):
    khaali, k = 0, 0
    for s, e in sorted(show, key=key):
        if s >= khaali:
            k, khaali = k + 1, e
    return k

def pehle_khatam(show):
    return chuno(show, key=lambda x: x[1])

def dheema(show):
    for k in range(len(show), 0, -1):
        for c in combinations(sorted(show), k):
            if all(a[1] <= b[0] for a, b in zip(c, c[1:])):
                return k
    return 0

def banao(r):
    out = []
    for _ in range(r.randint(0, 7)):
        s = r.randint(0, 12)
        out.append((s, s + r.randint(1, 5)))
    return (out,)

r, galat = random.Random(1), {"pehle shuru": 0, "sabse chhota": 0}
for _ in range(500):
    show = banao(r)[0]
    sach = dheema(show)
    galat["pehle shuru"] += chuno(show, lambda x: x[0]) != sach
    galat["sabse chhota"] += chuno(
        show, lambda x: x[1] - x[0]) != sach
print("500 mein kitni baar galat:", galat)
jaancho(pehle_khatam, dheema, banao)
```

**Sawaal 2: takrate slot jodo.** Doctor ke calendar ke busy slot aapas mein chadhe hue hain, saaf list do. (Mashhoor naam: Merge Intervals.)

```python
from jaanch import jaancho

def milao(slot):
    out = []
    for s, e in sorted(slot):
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)     # max zaroori
        else:
            out.append([s, e])
    return out

print(milao([(9, 10), (13, 15), (9, 12), (12, 13), (17, 18)]))

def dheema(slot):                      # har aadha ghanta alag se
    bhara = {t for s, e in slot for t in range(2 * s, 2 * e + 1)}
    out = []
    for t in sorted(bhara):
        if out and t == out[-1][1] + 1:
            out[-1][1] = t
        else:
            out.append([t, t])
    return [[s // 2, e // 2] for s, e in out]

def banao(r):
    s = [r.randint(0, 15) for _ in range(r.randint(0, 6))]
    return ([(x, x + r.randint(1, 4)) for x in s],)

jaancho(milao, dheema, banao)
```

**Sawaal 3: kitne platform?** Trainon ke aane-jaane ka samay hai. Kam se kam kitne platform chahiye? **Sweep line:** (Mashhoor naam: Meeting Rooms II.)

```python
from jaanch import jaancho

def platform(train, dikhao=False):
    ghatna = []
    for s, e in train:
        ghatna += [(s, 1), (e, -1)]     # barabar par -1 pehle
    abhi = best = 0
    for t, d in sorted(ghatna):
        abhi += d
        best = max(best, abhi)
        if dikhao:
            print(f"{t:>3} {'aayi' if d > 0 else 'gayi'} {'#' * abhi}")
    return best

print(platform([(9, 12), (10, 11), (11, 14), (13, 15)], dikhao=True))

def dheema(train):
    return max((sum(s <= t < e for s, e in train)
                for t in range(25)), default=0)

def banao(r):
    s = [r.randint(0, 15) for _ in range(r.randint(0, 7))]
    return ([(x, x + r.randint(1, 5)) for x in s],)

jaancho(platform, dheema, banao)
```

### Line by line
- 1, 5, 7 se 10 rupaye: lalchi ne 7 liya, phir teen baar 1, kul 4 sikke. Sahi jawab 5 + 5, do sikke. Is tarah ke sawaal DP hain (Chapter 27).
- "Pehle shuru" aur "sabse chhota" dono sunne mein theek lagte hain, par random jaanch ne pakad liya. Isliye greedy ko hamesha brute force se milao.
- **Pehle khatam kyun sahi?** Kisi bhi sabse achhe jawab ka pehla show lo aur use sabse pehle khatam hone wale se badal do. Woh aur pehle khatam hoga, to aage kisi se nahi takrayega. Ginti utni hi. Yahi adla-badli wali daleel hai.
- `milao` mein `max` bhoolna sabse aam bug: `(9, 12)` ke andar `(9, 10)` ho to ant 12 hi rehna chahiye.
- `platform` mein `(11, -1)` `(11, 1)` se pehle aata hai, kyunki tuple ki tulna mein -1 chhota hai. Yaani jo 11 baje gayi, uska platform 11 baje wali ko mil gaya. Niyam ulta ho to nishaan badalna padega: interviewer se **zaroor** poocho.

**Kaise pehchano?** `(shuru, ant)` dikha to pehle sort. "Sabse zyada bina takraye" ant se, "jodo" shuru se, "ek saath kitne" sweep line. Baaki greedy: "har kadam par local sabse achha" ka khayal aaye to 5 minute **ulta example** dhoondo. Mil gaya to DP.

**Asli kaam mein:** calendar app, meeting room, server par CPU ka schedule, "kitne user ek saath online the", billing ke overlap, log ke samay jodna.

### Galti mat karna
- Greedy ka code likh kar "lagta hai sahi hai" bolna. Do line ki daleel do, ya brute force se milao.
- Kinare: `(9, 10)` aur `(10, 11)` takrate hain ya nahi? Sawaal par nirbhar hai. Pehle tay karo, phir `<` ya `<=`.
- Asli calendar mein timezone. Sab samay UTC mein laakar hi sort karo.

### Yaad rakho
Interval dikhe to sort. Greedy bole to daleel do.

### Practice
Q17.1 Naya slot sorted, bina takraye wali list mein jodo aur takrate hue mila do, O(n). (Insert Interval)
Q17.2 Kam se kam kitne show hataane padenge taaki koi na takraye? (Non-overlapping Intervals)
Q17.3 `a[i]` = index i se zyada se zyada kitna kood sakte ho. Aakhri tak pahunchoge? (Jump Game)
Q17.4 Bachchon ko biscuit: har bachche ki bhookh aur har biscuit ka size. Zyada se zyada kitne bachche khush? (Assign Cookies)
Q17.5 Do logon ke busy slot diye hain, 9 se 18 ke beech dono ke saath **khaali** slot nikaalo, kam se kam `k` ghante ke.

## Revision Test 3

R3.1 Recursion ki space cost kahan se aati hai, jab humne koi list nahi banayi?
R3.2 Kaunsa sort: (a) 60 cheezein, lagbhag sorted, (b) 1 crore umar 0-100, (c) barabar walon ka kram bachana hai aur data RAM mein hai, (d) 500 GB ki file.
R3.3 Quick sort ka worst case kab, aur bachao kya?
R3.4 `ok(x)` ka jawab `N H H N H H` hai. Kya binary search chalegi?
R3.5 Backtracking mein `out.append(ab)` likha, `ab[:]` nahi. Kya dikhega?
R3.6 Sorted matrix: har row sorted, aur agli row ka pehla number pichhli ke aakhri se bada. `x` hai ya nahi, O(log(rows x cols))? (Search a 2D Matrix)
R3.7 Kaam ki list `(kitne din lagenge, deadline)`. Zyada se zyada kitne kaam samay par? Greedy, brute force se milao. (Course Schedule III jaisa)
R3.8 Greedy sahi hai yeh kaise dikhaoge, aur galat hai yeh kaise?

## Project 3: Mela Stage Planner

**Goal:** Mele ke shows ka planner: kitne stage chahiye, kaunsa show kis stage par, ek hi stage ho to kaunse show, aur "abhi 11 baje kya chal raha hai?" ka jhat jawab.

**Kaise dikhega:**

```text
shows: 6, stage chahiye: 3
stage 1: Kathak 9-10 | Jaadu 10-12 | Gaana 12-14
stage 2: Natak 9-12 | Kushti 13-15
stage 3: Kavita 11-13
ek hi stage ho to: ['Kathak', 'Jaadu', 'Gaana']
11 baje: Jaadu, Kavita, Natak
judge:
  Kathak -> Riya
  Natak -> Dadi
  ...
sab jaanch paas
```

**Niyam:**

- Kam se kam stage. Same stage par do show na takrayein (ek 10 par khatam, doosra 10 par shuru: chalega).
- "Abhi kya chal raha hai" har baar poori list na ghoome: shuru ke samay par binary search se bekaar hissa kaato.
- Judge baantna backtracking se: har show ko ek judge, har judge ke pasand ke show alag, koi judge ek samay par do jagah nahi, aur ek judge ke zyada se zyada `had` show.
- Har function brute force se random par mila ho.

**Steps:**

1. `Show` namedtuple: `shuru, ant, naam`.
2. `kitne_stage(shows)`: sweep line.
3. `baanto(shows)`: shuru se sort, jo stage khaali ho use do, warna naya.
4. `ek_stage(shows)`: ant se sort.
5. `abhi(shows, t)`: `bisect` se.
6. `judge(shows, pasand, had)`: backtracking, sabse kam options wala show pehle.
7. Jaanch: stage ki ginti = sweep line ki ginti, ek stage wala = saare subset.

**Extra challenge:** Ek stage par sabse zyada **show** nahi, sabse zyada **ticket** chahiye (har show ke ticket alag). Greedy ka ulta example dhoondo. Sahi tareeka: ant se sort, DP, aur binary search.
