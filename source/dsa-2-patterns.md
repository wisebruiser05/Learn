# Part 2: Patterns

## 6. Two pointers: line ke dono sire

### Kahani
School mein bachche lambai ke hisaab se line mein khade hain, chhota se lamba. Sir ko do bachche chahiye jinki lambai milkar theek 280 cm ho. Riya ne pehle aur aakhri bachche ko dekha: jod zyada nikla. To lambe wale ko hataya aur uske baaju wale ko dekha. Kam nikla to chhoti taraf se ek aage badhi. Ek hi chakkar mein jodi mil gayi, kisi ko do baar nahi dekha.

### Matlab kya hai
- **Two pointers** = do index jo soch-samajh kar chalte hain. "Pointer" yahan bas index hai.
- **Opposite ends** = ek baayein se, ek daayein se, beech mein milte hain. Aksar **sorted** list chahiye.
- **Fast / slow** = dono ek hi taraf chalte hain. Tez wala padhta hai, dheema wala likhta hai.
- **Dedupe** = dohre hatana.

```text
opposite ends                    fast / slow
[1, 3, 4, 6, 8, 11]              [2, 2, 3, 3, 3, 5]
 i ->          <- j               s     f ->
```

| Tareeka | Time | Space |
|---|---|---|
| har jodi (brute force) | O(n²) | O(1) |
| hash map (Chapter 5) | O(n) | O(n) |
| two pointers, sorted par | O(n) | O(1) |
| pehle sort, phir two pointers | O(n log n) | sort ki jagah |

### Code
**Sawaal 1: lambai ki jodi.** (Mashhoor naam: Two Sum II.)

```python
from jaanch import jaancho

def jodi(a, kul, dikhao=False):
    i, j = 0, len(a) - 1
    while i < j:
        s = a[i] + a[j]
        if dikhao:
            print(f"  {a[i]} + {a[j]} = {s}")
        if s == kul:
            return True
        if s < kul:
            i += 1                # chhota wala bekaar, hatao
        else:
            j -= 1                # bada wala bekaar, hatao
    return False

print(jodi([120, 125, 130, 142, 150, 165], 280, dikhao=True))

def dheema(a, kul):
    return any(a[i] + a[j] == kul
               for i in range(len(a)) for j in range(i))

def banao(r):
    n = r.randint(0, 7)
    return sorted(r.randint(0, 9) for _ in range(n)), r.randint(0, 18)

jaancho(jodi, dheema, banao)
```

**Sawaal 2: sorted list se dohre hatao, wahin par.** (Mashhoor naam: Remove Duplicates from Sorted Array.)

```python
from jaanch import jaancho

def dohre_hatao(a):
    likho = 0                         # slow: agli saaf jagah
    for x in a:                       # fast: sab padhta hai
        if likho == 0 or x != a[likho - 1]:
            a[likho] = x
            likho += 1
    del a[likho:]
    return a

print(dohre_hatao([2, 2, 3, 3, 3, 5]))
jaancho(dohre_hatao, lambda a: sorted(set(a)), lambda r: (
    sorted(r.randint(0, 5) for _ in range(r.randint(0, 9))),))
```

**Sawaal 3: teen ka jod zero.** Khaate mein plus aur minus entries hain. Kaunsi teen milkar zero hoti hain? Har teen ek hi baar do. (Mashhoor naam: **Three-Sum**.) Brute force: teen loop, O(n³). Behtar: sort karo, ek ko pakdo, baaki do ke liye Sawaal 1. Kul O(n²):

```python
from itertools import combinations
from jaanch import jaancho

def teen_zero(a):
    a = sorted(a)
    out = []
    for k in range(len(a) - 2):
        if a[k] > 0:
            break                          # ab sab plus, zero nahi hoga
        if k > 0 and a[k] == a[k - 1]:
            continue                       # yeh pehla number ho chuka
        i, j = k + 1, len(a) - 1
        while i < j:
            s = a[k] + a[i] + a[j]
            if s < 0:
                i += 1
            elif s > 0:
                j -= 1
            else:
                out.append((a[k], a[i], a[j]))
                i += 1
                while i < j and a[i] == a[i - 1]:
                    i += 1                 # dohra jawab mat do
    return out

print(teen_zero([-4, 1, -1, 2, -1, 0, 3]))
jaancho(teen_zero,
        lambda a: sorted({t for t in combinations(sorted(a), 3)
                          if sum(t) == 0}),
        lambda r: ([r.randint(-5, 5) for _ in range(r.randint(0, 9))],))
```

### Line by line
- **Hatana sahi kyun hai?** Pehla jod 120 + 165 = 285, zyada. 165 ke saath sabse chhota (120) bhi zyada de raha hai, to 165 kisi ke saath nahi chalega. Bina dekhe poore ek line ke jawab hat gaye. Interview mein yeh wajah **zaroor** bolo.
- Har kadam par `i` ya `j` ek badhta hai, isliye kul n se kam kadam.
- `dohre_hatao` mein `likho` hamesha `x` ke peeche ya barabar rehta hai, isliye bina padha number kabhi nahi mitta.
- `teen_zero` mein dohra rokna do jagah hai: pehla number, aur doosra number. Teesra apne aap tay ho jata hai.
- Jawab ki list ki jagah alag baat hai. Extra space mein sort ka kharcha gino.

**Kaise pehchano?** "Sorted hai" + "do cheezein jo milkar..." to opposite ends. "In-place hatao / chhaanto" to fast-slow. "Do sorted list jodo" to har list ka ek pointer. Sorted nahi hai aur index chahiye? To hash map, kyunki sort se index kho jaate hain.

**Asli kaam mein:** database ka **merge join** yahi hai: do sorted table, do ungliyan, ek chakkar. Do sorted log files jodna bhi.

### Galti mat karna
Bina sorted list par opposite ends lagana. Code chalega, jawab chupke se galat aayega. Aur `while i < j` ki jagah `i <= j` likh diya to ek hi bachcha do baar gin liya jayega.

### Yaad rakho
Har kadam par bata sako ki "yeh sire wala kabhi jawab nahi ho sakta", tabhi two pointers sahi hai.

### Practice
Q6.1 Do sorted lists ko jodkar ek sorted list banao, bina `sort` ke. (Merge Sorted Array jaisa)
Q6.2 Sorted list jisme minus bhi hain, har number ka square sorted kram mein do, O(n): `[-4,-1,0,3]` se `[0,1,9,16]`. (Squares of a Sorted Array)
Q6.3 Do khambon ke beech tirpaal mein paani: khambon ki lambai ki list hai, paani = chhota khamba x doori. Sabse zyada kitna? (Container With Most Water)
Q6.4 List mein sirf 0, 1, 2 hain. Ek chakkar mein, in-place sort karo. (Sort Colors)
Q6.5 Teen ka jod `kul` ke sabse **paas** kitna aa sakta hai? (3Sum Closest)

## 7. Sliding window: chalti bus ki khidki

### Kahani
Bus ki khidki se ek waqt mein 3 dukaanein dikhti hain. Bus ek dukaan aage badhi: ek nayi dukaan aayi, ek purani gayi, do wahi rahin. Aman har baar teeno dukaanon ka hisaab dobara karta hai. Riya sirf nayi jodti hai aur purani ghatati hai. Sadak lambi ho to Riya aaram se baithi hoti hai, Aman paseene mein.

### Matlab kya hai
- **Window** = lagataar tukda, `a[l]` se `a[r]` tak.
- **Fixed window** = size tay. Ek andar, ek bahar.
- **Variable window** = size badalta hai. `r` badhao; niyam toote to `l` ko tab tak badhao jab tak theek na ho.
- **At most k** = "zyada se zyada k" wala niyam. "**Theek k**" = `at_most(k) - at_most(k - 1)`.

```text
a = [4, 2, 7, 1, 8]     window 3
    [4  2  7]           jod 13
       [2  7  1]        13 - 4 + 1 = 10
          [7  1  8]     10 - 2 + 8 = 16
```

| Tareeka | Time |
|---|---|
| har window dobara jodo | O(n x k) |
| sarakti window | O(n) |
| har tukda dekho (variable) | O(n²) ya O(n³) |
| variable window | O(n), har item ek baar andar, ek baar bahar |

### Code
**Sawaal 1, fixed:** lagataar `k` dinon ki sabse zyada kamai.

```python
from jaanch import jaancho

def best_k(a, k):
    jod = best = sum(a[:k])
    for r in range(k, len(a)):
        jod += a[r] - a[r - k]            # naya andar, purana bahar
        best = max(best, jod)
    return best

print(best_k([4, 2, 7, 1, 8], 3))

def banao(r):
    a = [r.randint(-5, 9) for _ in range(r.randint(1, 9))]
    return a, r.randint(1, len(a))

jaancho(best_k, lambda a, k: max(sum(a[i:i + k])
        for i in range(len(a) - k + 1)), banao)
```

**Sawaal 2, variable:** gaanon ki playlist mein sabse lamba silsila jisme koi gaana dohraya na jaye. (Mashhoor naam: Longest Substring Without Repeating Characters.)

```python
from jaanch import jaancho

def bina_dohre(s, dikhao=False):
    andar, l, best = set(), 0, 0
    for r, x in enumerate(s):
        while x in andar:                 # niyam toota: l badhao
            andar.remove(s[l])
            l += 1
        andar.add(x)
        best = max(best, r - l + 1)
        if dikhao:
            print("  " * l + " ".join(s[l:r + 1]))
    return best

print(bina_dohre("abcbad", dikhao=True))

def dheema(s):
    n = len(s)
    return max((j - i for i in range(n) for j in range(i + 1, n + 1)
                if len(set(s[i:j])) == j - i), default=0)

jaancho(bina_dohre, dheema,
        lambda r: ("".join(r.choices("abcd", k=r.randint(0, 9))),))
```

**Sawaal 3, at most k:** ped line mein hain, har ped par ek kism ka phal. Tumhare paas `k` tokriyan hain, ek tokri mein ek hi kism. Lagataar kitne ped tak? Aur kitne tukde aise hain jinme **theek** `k` kism hai? (Mashhoor naam: Fruit Into Baskets, Subarrays with K Different Integers.)

```python
from collections import Counter
from jaanch import jaancho

def at_most(a, k):
    """(sabse lambi window, aise kul tukde) jinme <= k kism"""
    ginti, l, best, tukde = Counter(), 0, 0, 0
    for r, x in enumerate(a):
        ginti[x] += 1
        while len(ginti) > k:
            ginti[a[l]] -= 1
            if ginti[a[l]] == 0:
                del ginti[a[l]]           # warna len galat rahega
            l += 1
        best = max(best, r - l + 1)
        tukde += r - l + 1                # r par khatam hone wale
    return best, tukde

def theek_k(a, k):
    return at_most(a, k)[1] - at_most(a, k - 1)[1]

ped = ["aam", "seb", "aam", "kela", "kela", "aam"]
print("2 tokri, lagataar ped:", at_most(ped, 2)[0])
print("theek 2 kism wale tukde:", theek_k(ped, 2))

def dheema(a, k):
    n = len(a)
    return sum(len(set(a[i:j])) == k
               for i in range(n) for j in range(i + 1, n + 1))

jaancho(theek_k, dheema, lambda r: (
    [r.randint(1, 4) for _ in range(r.randint(0, 9))], r.randint(1, 4)))
```

### Line by line
- `while` ke andar `while` nahi, par `for` ke andar `while` hai. Phir O(n) kaise? `l` poore program mein sirf aage badhta hai, kul n baar. To `for` ke n + `while` ke n = 2n. Yeh jawab interview mein zaroor poocha jata hai.
- "abcbad" ke output mein tukda seedhi ki tarah daayein sarakta hai. Doosra `b` aaya to `a` aur `b` dono hatane pade, tab window `c b` bani.
- `tukde += r - l + 1`: `r` par khatam hone wale sahi tukde itne hi hain, kyunki chhota tukda bhi "at most k" rehta hai.
- `theek_k` seedha window se mushkil hai: niyam "theek k" chhota karne par toot bhi sakta hai aur ban bhi sakta hai. "At most" mein yeh gadbad nahi.

**Window kab sahi hai?** Jab yeh baat sach ho: **window badhao to niyam sirf kharab ho sakta hai, ghatao to sirf theek.** "Jod <= k" wale sawaal mein agar minus number hain to yeh sach nahi. Tab prefix sum + dict lo (Chapter 5).

**Kaise pehchano?** "Lagataar", "substring", "sabse lamba/chhota tukda", "jisme zyada se zyada k". Dhaancha har baar yahi:

```text
for r:  a[r] ko andar lo
        while niyam toota:  a[l] ko bahar karo, l += 1
        jawab dekho         (sabse lamba)
"sabse chhota" chahiye to jawab while ke ANDAR dekho
```

**Asli kaam mein:** rate limiter ("pichhle 60 second mein 100 se zyada request nahi", Chapter 29), monitoring ka moving average, TCP ki window.

### Galti mat karna
- Window mein dobara `sum(a[l:r+1])` likhna. Phir se O(n x k) ho gaya.
- `Counter` mein 0 ginti wali key chhod dena. `len(ginti)` jhooth bolega.
- Minus numbers par "jod" wali variable window.

### Yaad rakho
Naya jodo, purana ghatao. `l` kabhi peeche nahi jata.

### Practice
Q7.1 Sabse **chhota** lagataar tukda jiska jod kam se kam `k` ho (sab number plus). Na mile to 0. (Minimum Size Subarray Sum)
Q7.2 0 aur 1 ki list, zyada se zyada `k` zero ko 1 bana sakte ho. 1 ki sabse lambi line? (Max Consecutive Ones III)
Q7.3 Bade text mein kitni jagah `pat` ka koi anagram baitha hai? Fixed window. (Find All Anagrams)
Q7.4 Text ka sabse chhota tukda jisme `zaroori` ke saare akshar hon, ginti ke saath. (Minimum Window Substring)
Q7.5 `[3, -2, 5]` aur k = 5 par Q7.1 wala code chalao. Jawab galat kyun aata hai?

## 8. Stack: thaali ka dher

### Kahani
Bhandare mein dhuli thaaliyan ek ke upar ek rakhi hain. Nayi thaali upar rakhi jaati hai, aur uthani ho to bhi upar wali. Neeche wali khinchoge to sab gir jayega. Jo aakhir mein aayi, woh pehle gayi. Phone ka "back" button bhi yahi hai: jo page aakhri khula, woh pehle band.

### Matlab kya hai
- **Stack** = **LIFO** (Last In, First Out).
- **push** = upar rakho. **pop** = upar se uthao. **peek** = upar wali dekho, uthao mat.
- **Monotonic stack** = stack jisme numbers hamesha ek hi kram mein rehte hain (jaise bada neeche, chhota upar). Niyam todne wale pop ho jaate hain.
- **Infix** = `3 + 4`. **Postfix** = `3 4 +`, jisme bracket ki zaroorat nahi.

```text
push 1, push 2, push 3        pop -> 3
   | 3 |  <- top                 |   |
   | 2 |                         | 2 |  <- top
   | 1 |                         | 1 |
   +---+                         +---+
```

| Kaam | Python list se | Kharcha |
|---|---|---|
| push | `append(x)` | O(1) amortized |
| pop | `pop()` | O(1) |
| peek | `s[-1]` | O(1) |
| beech ki cheez | mat karo | O(n) |

Java mein `ArrayDeque` lo, purani `Stack` class nahi. JavaScript mein array ka `push` aur `pop`.

### Code
Apna stack, linked dabbon se. Phir **undo** do stack se:

```python
class Stack:
    def __init__(self):
        self.top = None                   # (value, neeche wala)
        self.n = 0

    def push(self, x):
        self.top = (x, self.top)
        self.n += 1

    def pop(self):
        if self.top is None:
            raise IndexError("stack khaali hai")
        x, self.top = self.top
        self.n -= 1
        return x

class Editor:
    def __init__(self):
        self.text, self.undo_s, self.redo_s = "", Stack(), Stack()

    def likho(self, t):
        self.undo_s.push(self.text)
        self.redo_s = Stack()             # naya raasta, purana redo gaya
        self.text += t

    def undo(self):
        if self.undo_s.n:
            self.redo_s.push(self.text)
            self.text = self.undo_s.pop()

    def redo(self):
        if self.redo_s.n:
            self.undo_s.push(self.text)
            self.text = self.redo_s.pop()

e = Editor()
e.likho("Riya "), e.likho("ghar "), e.likho("gayi")
e.undo(), e.undo()
print(repr(e.text))
e.redo()
print(repr(e.text))
e.likho("aayi")
e.redo()                                  # ab kuch nahi hona chahiye
print(repr(e.text))
```

**Sawaal 1: brackets.** Har khula bracket sahi kram mein band hua? (Mashhoor naam: Valid Parentheses.) Dheema tareeka: `()`, `[]`, `{}` ko baar-baar mitao, O(n²).

```python
from jaanch import jaancho

def sahi_bracket(s):
    jodi, stack = {")": "(", "]": "[", "}": "{"}, []
    for c in s:
        if c in "([{":
            stack.append(c)
        elif c in jodi:
            if not stack or stack.pop() != jodi[c]:
                return False
    return not stack                      # koi khula to nahi bacha?

def dheema(s):
    purana = None
    while s != purana:
        purana = s
        for p in ("()", "[]", "{}"):
            s = s.replace(p, "")
    return s == ""

for s in ("{[()]}", "([)]", "((", ")"):
    print(f"{s:<7}", sahi_bracket(s))
jaancho(sahi_bracket, dheema,
        lambda r: ("".join(r.choices("()[]", k=r.randint(0, 6))),))
```

**Sawaal 2: agla garam din.** Har din ka tapmaan hai. Har din ke liye batao: kitne din baad usse garam din aayega? (Mashhoor naam: Daily Temperatures.) Har din se aage dekhte jao to O(n²). Monotonic stack: jin dinon ko abhi jawab nahi mila, woh stack mein intezaar karte hain.

```python
from jaanch import jaancho

def garam_din(t, dikhao=False):
    jawab = [0] * len(t)
    stack = []                            # intezaar wale din (index)
    for i, x in enumerate(t):
        while stack and t[stack[-1]] < x:
            j = stack.pop()
            jawab[j] = i - j              # j ko jawab mil gaya
        stack.append(i)
        if dikhao:
            print(f"din {i} ({x}) stack:", [t[j] for j in stack])
    return jawab

def dheema(t):
    return [next((j - i for j in range(i + 1, len(t)) if t[j] > t[i]), 0)
            for i in range(len(t))]

print(garam_din([30, 28, 27, 29, 33, 31], dikhao=True))
jaancho(garam_din, dheema,
        lambda r: ([r.randint(1, 6) for _ in range(r.randint(0, 9))],))
```

**Sawaal 3: calculator (expression evaluation).** `2 + 3 * (4 - 1)`. Do stack: ek number ka, ek nishaan ka. Jis nishaan ka haq zyada hai (`*`), woh pehle hal hota hai:

```python
import re
from jaanch import jaancho

HAQ = {"+": 1, "-": 1, "*": 2}

def ganit(s):
    num, nishaan = [], []

    def hal():
        b, a, op = num.pop(), num.pop(), nishaan.pop()
        num.append(a + b if op == "+" else a - b if op == "-" else a * b)

    for t in re.findall(r"\d+|[-+*()]", s):
        if t.isdigit():
            num.append(int(t))
        elif t == "(":
            nishaan.append(t)
        elif t == ")":
            while nishaan[-1] != "(":
                hal()
            nishaan.pop()
        else:
            while nishaan and HAQ.get(nishaan[-1], 0) >= HAQ[t]:
                hal()                     # purana haq bada ya barabar
            nishaan.append(t)
    while nishaan:
        hal()
    return num[0]

print(ganit("2 + 3 * (4 - 1)"), ganit("10 - 4 - 3"))

def sawaal(r, gehra=3):
    if gehra == 0 or r.random() < 0.3:
        return str(r.randint(0, 9))
    s = sawaal(r, gehra - 1) + r.choice("+-*") + sawaal(r, gehra - 1)
    return f"({s})" if r.random() < 0.5 else s

jaancho(ganit, eval, lambda r: (sawaal(r),))
```

### Line by line
- Undo ka raaz: naya likhte hi `redo_s` khaali. Warna redo tumhe us text par le jata jo ab hai hi nahi.
- `sahi_bracket` mein teen galtiyan pakdi jaati hain: galat jodi, band karne ko kuch khula nahi, aur ant mein khula bacha. Aakhri wali log aksar bhoolte hain.
- `garam_din` ka stack dekho: numbers neeche se upar ghatte hue. 29 aaya to 27 aur 28 dono ko jawab mil gaya, 30 baitha raha. Har din ek baar push, zyada se zyada ek baar pop, isliye O(n).
- `ganit` mein `>=` hai, `>` nahi. Isi se `10 - 4 - 3` baayein se chalta hai aur 3 aata hai. `>` hota to 10 - (4 - 3) = 9 ho jata.
- `sawaal` random ganit banata hai, kabhi bracket ke saath, kabhi bina. `eval` yahan sirf hamare apne banaye text par hai. User ke text par `eval` **kabhi nahi**, woh tumhare computer par kuch bhi chala sakta hai. Isi liye calculator khud likha.

**Kaise pehchano?** "Andar ke andar" (bracket, folder, HTML tag) to stack. "Agla bada / pichhla chhota" to monotonic stack. "Sabse haal wala pehle" to stack.

**Asli kaam mein:** function calls khud ek stack par chalte hain (Chapter 12), browser history, compiler, JSON parser.

### Galti mat karna
Khaali stack par `pop()` ya `s[-1]`: `IndexError`. Har pop se pehle poocho "kuch hai?". Aur monotonic stack mein value nahi **index** rakho, doori aksar baad mein chahiye hoti hai.

### Yaad rakho
Jo abhi adhoora hai, use stack par rakho. Jab uska jawab aaye, utaar lo.

### Practice
Q8.1 `MinStack` banao: `push`, `pop`, aur `sabse_chhota()`, teeno O(1). (Min Stack)
Q8.2 Postfix hal karo: `"3 4 + 2 *"` se 14. (Evaluate Reverse Polish Notation)
Q8.3 `"a/b/../c/./d"` jaise folder ke raaste ko saaf karo: `"a/c/d"`. (Simplify Path)
Q8.4 Bar chart mein sabse bada rectangle (chaudaai har bar ki 1). (Largest Rectangle in Histogram)
Q8.5 Do stack se queue banao. Har kaam amortized O(1) kyun hai?

## 9. Queue, Deque: ticket ki line

### Kahani
Railway counter par line lagi hai. Jo pehle aaya, uski ticket pehle. Beech mein ghusna mana. Ab socho deewar ke saath 5 kursiyan gol ghere mein hain. Aage wala utha to kursi khaali, aur naya aadmi usi khaali kursi par baith sakta hai. Kisi ko khiskana nahi pada.

### Matlab kya hai
- **Queue** = **FIFO** (First In, First Out). Ant mein jodo, aage se nikaalo.
- **Circular queue** (ring buffer) = tay size ka array jo ghoom kar shuru par aata hai: `(i + 1) % size`.
- **Deque** (Double Ended Queue, "dek") = dono taraf se jodo aur nikaalo.
- **BFS** (Breadth First Search) = paas wale pehle, door wale baad mein. Queue se chalta hai. Poora Chapter 23 mein.
- **Monotonic deque** = deque jisme values ghatte kram mein hain. Aage hamesha window ka sabse bada.

```text
size 5, aage = 3, kitne = 4
index   0    1    2    3    4
      [ C ][ D ][   ][ A ][ B ]
                       ^ aage        kram: A B C D
```

| Kaam | `list` | `deque` |
|---|---|---|
| ant mein jodo | O(1)* | O(1) |
| aage se nikaalo | **O(n)** | O(1) |
| aage jodo | O(n) | O(1) |
| beech ka `q[i]` | O(1) | O(n) |

\* amortized

### Code
Circular queue khud se:

```python
class RingQueue:
    def __init__(self, size):
        self.d = [None] * size
        self.aage = self.kitne = 0

    def jodo(self, x):
        if self.kitne == len(self.d):
            raise OverflowError("line bhari hai")
        self.d[(self.aage + self.kitne) % len(self.d)] = x
        self.kitne += 1

    def nikaalo(self):
        if self.kitne == 0:
            raise IndexError("line khaali hai")
        x, self.d[self.aage] = self.d[self.aage], None
        self.aage = (self.aage + 1) % len(self.d)
        self.kitne -= 1
        return x

q = RingQueue(5)
for x in "xyzAB":
    q.jodo(x)
print(q.nikaalo(), q.nikaalo(), q.nikaalo())
q.jodo("C"), q.jodo("D")
print(q.d, "aage:", q.aage, "kitne:", q.kitne)
```

Library wala `deque`. `maxlen` se "aakhri n yaad rakho" muft mein:

```python
from collections import deque

q = deque(["Riya", "Aman"])
q.append("Dadi")                 # ant mein
q.appendleft("Doctor")           # aage (emergency)
print(q.popleft(), "|", q.pop(), "|", list(q))

haal_ke = deque(maxlen=3)
for page in ["home", "cart", "pay", "done"]:
    haal_ke.append(page)
print(list(haal_ke))
```

**Sawaal 1: BFS ki jhalak.** Number 1 par ho. Ek kadam mein `+1` ya `x2` kar sakte ho. `kul` tak kam se kam kitne kadam? Paas wale pehle dekho, to pehli baar pahunchna hi sabse chhota raasta hai:

```python
from collections import deque
from jaanch import jaancho

def kam_kadam(kul):
    q, dekhe = deque([(1, 0)]), {1}
    while q:
        x, k = q.popleft()
        if x == kul:
            return k
        for y in (x + 1, x * 2):
            if y <= kul and y not in dekhe:
                dekhe.add(y)
                q.append((y, k + 1))

def dheema(kul):
    if kul == 1:
        return 0
    a = [dheema(kul - 1)]
    if kul % 2 == 0:
        a.append(dheema(kul // 2))
    return 1 + min(a)

print([(n, kam_kadam(n)) for n in (2, 7, 10, 100)])
jaancho(kam_kadam, dheema, lambda r: (r.randint(1, 60),), baar=100)
```

**Sawaal 2: har window ka sabse bada.** Har `k` minute ki khidki mein sabse zyada bheed kitni thi? (Mashhoor naam: Sliding Window Maximum.) Har window ka `max` lo to O(n x k). Deque mein sirf woh rakho jo kabhi jeet sakta hai:

```python
from collections import deque
from jaanch import jaancho

def window_max(a, k, dikhao=False):
    q, out = deque(), []                  # index, values ghatte kram mein
    for i, x in enumerate(a):
        while q and a[q[-1]] <= x:
            q.pop()                       # chhota aur purana: bekaar
        q.append(i)
        if q[0] <= i - k:
            q.popleft()                   # khidki se bahar
        if i >= k - 1:
            out.append(a[q[0]])
        if dikhao:
            print(f"{x} aaya, deque:", [a[j] for j in q])
    return out

print(window_max([4, 2, 1, 6, 3, 2, 1], 3, dikhao=True))

def banao(r):
    a = [r.randint(0, 9) for _ in range(r.randint(1, 10))]
    return a, r.randint(1, len(a))

jaancho(window_max, lambda a, k: [max(a[i:i + k])
        for i in range(len(a) - k + 1)], banao)
```

### Line by line
- Ring mein C aur D ghoom kar index 0 aur 1 par baithe. Kram `aage` se padha jata hai, index 0 se nahi. Koi copy nahi, har kaam O(1).
- "bhara" aur "khaali" dono mein aage aur peeche ek hi jagah aa jaate hain, isliye `kitne` alag se rakha. Yeh purana mashhoor bug hai.
- `kam_kadam` mein `dekhe` mein **queue mein daalte waqt** likha, nikaalte waqt nahi. Warna ek hi number kai baar line mein lag jata.
- `window_max`: 6 aaya to 4, 2, 1 sab hat gaye. Woh purane bhi hain aur chhote bhi, 6 ke rehte kabhi nahi jeetenge. Har index ek baar andar, ek baar bahar: O(n).

**Kaise pehchano?** "Aane ke kram mein", "sabse kam kadam" (sab kadam barabar hon) to queue. "Har window ka max/min" to monotonic deque. "Aakhri n" to `deque(maxlen=n)`.

**Asli kaam mein:** message queue aur worker (DevOps book Chapter 28), printer, ring buffer mein audio aur logs, web server ki request line. Kai threads hon to `queue.Queue` lo, usme taala laga hota hai. Java mein `ArrayDeque`; JavaScript mein taiyaar deque nahi hai, `shift()` O(n) ho sakta hai, isliye array ke saath ek `aage` index rakhte hain.

### Galti mat karna
- `list.pop(0)` se queue. Chhote test mein pata nahi chalta, 1 lakh par rengta hai.
- Bina had ki queue. Kaam aane ki raftaar nikalne se zyada hui to memory bhar jayegi aur server girega. Had rakho aur bharne par saaf "abhi nahi" bolo.

### Yaad rakho
Pehle aao, pehle paao: `deque`. Aage se nikaalna list se mat karo.

### Practice
Q9.1 `RingQueue` ko aisa banao ki bharne par error na de, sabse purani cheez hata kar nayi rakhe.
Q9.2 Queue se 1 se n tak ke binary number banao: "1", "10", "11", "100"... bina `bin` ke.
Q9.3 `HaalKiGinti` class: `aaya(t)` pichhle 10 second (t-10 se bada, t tak) mein kitni request aayi, woh lautaye. (Number of Recent Calls)
Q9.4 n bachche gol ghere mein, har k-va bahar. Aakhri kaun bacha? Queue se. (Josephus)
Q9.5 `window_max` ko `window_min` banao. Kya badla?

## 10. Linked list: khazane ki parchi

### Kahani
Khazana khoj ke khel mein pehli parchi par likha hai: "agli parchi neem ke neeche." Wahan likha hai: "agli tulsi ke gamle mein." 5vi parchi par seedha nahi ja sakte, pehli chaar padhni padengi. Par beech mein nayi parchi jodna bahut aasaan hai: ek parchi par pata badlo, bas. Kisi ko khiskana nahi.

### Matlab kya hai
- **Node** = ek parchi: value aur agle ka pata (`next`).
- **Head** = pehla node. Yeh kho gaya to poori list kho gayi.
- **Singly linked** = sirf aage ka pata. **Doubly linked** = aage aur peeche dono.
- **Cycle** = koi node peeche ke node par ishaara kare, chakkar kabhi khatam na ho.
- **Dummy node** = nakli pehla node, taaki "pehla hatana hai" wala alag case na likhna pade.
- **LRU cache** (Least Recently Used) = chhota godaam; bharne par jo sabse der se kaam nahi aaya use nikaalo.

```text
singly:  head -> [3] -> [7] -> [9] -> None
doubly:  None <- [3] <-> [7] <-> [9] -> None
```

| Kaam | Array | Linked list |
|---|---|---|
| i-va item | O(1) | O(n) |
| shuru mein jodo | O(n) | O(1) |
| node haath mein hai, wahin hatao | O(n) | doubly mein O(1) |
| memory | kam, paas-paas | zyada, bikhri hui |

### Code
List banao, **ulti** karo, aur do sorted lists **jodo**:

```python file=kadi.py
class Node:
    def __init__(self, val, next=None):
        self.val, self.next = val, next

def banao(cheezein):
    head = None
    for x in reversed(cheezein):
        head = Node(x, head)
    return head

def list_mein(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out

def ulti(head):
    peeche = None
    while head:
        agla = head.next          # 1. aage ka pata bachao
        head.next = peeche        # 2. teer ulta karo
        peeche = head             # 3. dono ek kadam aage
        head = agla
    return peeche

def milao(a, b):
    dummy = ant = Node(None)
    while a and b:
        if a.val <= b.val:
            ant.next, a = a, a.next
        else:
            ant.next, b = b, b.next
        ant = ant.next
    ant.next = a or b             # jo bacha, poora jod do
    return dummy.next
```

```python
from jaanch import jaancho
from kadi import banao, list_mein, milao, ulti

print(list_mein(ulti(banao([3, 7, 9]))))
print(list_mein(milao(banao([1, 4, 9]), banao([2, 4]))))

def ulti_list(a):
    return list_mein(ulti(banao(a)))

def milao_list(a, b):
    return list_mein(milao(banao(a), banao(b)))

def sorted_list(r):
    return sorted(r.randint(0, 9) for _ in range(r.randint(0, 6)))

jaancho(ulti_list, lambda a: a[::-1], lambda r: (sorted_list(r),))
jaancho(milao_list, lambda a, b: sorted(a + b),
        lambda r: (sorted_list(r), sorted_list(r)))
```

**Cycle pakdo.** Seedha: har node set mein likho, O(n) jagah. Behtar: **Floyd** ka kachhua aur khargosh. Kachhua 1 kadam, khargosh 2 kadam. Gol raasta hai to khargosh peeche se aa kar mil jayega:

```python
import random
from kadi import banao

def cycle_shuru(head):
    dheema = tez = head
    while tez and tez.next:
        dheema, tez = dheema.next, tez.next.next
        if dheema is tez:                   # mil gaye: cycle hai
            dheema = head                   # ek ko shuru par bhejo
            while dheema is not tez:
                dheema, tez = dheema.next, tez.next
            return dheema                   # yahin se gol shuru
    return None

def dheema_tareeka(head):
    dekhe = set()
    while head and head not in dekhe:
        dekhe.add(head)
        head = head.next
    return head

r = random.Random(1)
gol = 0
for _ in range(500):
    head = banao(list(range(r.randint(1, 10))))
    nodes, x = [], head
    while x:
        nodes.append(x)
        x = x.next
    if r.random() < 0.7:
        nodes[-1].next = r.choice(nodes)    # aakhri ko peeche jodo
    m = cycle_shuru(head)
    assert m is dheema_tareeka(head)
    gol += m is not None
print("500 list,", gol, "mein cycle, sab sahi pakde")
```

**LRU cache.** Chahiye: `get` aur `put` dono O(1). Dict akela kram nahi janta, list akeli dhoondne mein dheemi. Dono saath: dict se node milta hai, **doubly linked list** se kram:

```python
import random
from collections import OrderedDict

class Node:
    __slots__ = ("key", "val", "pre", "next")

class LRU:
    def __init__(self, jagah):
        self.jagah, self.d = jagah, {}
        self.naya, self.purana = Node(), Node()       # dono dummy
        self.naya.next, self.purana.pre = self.purana, self.naya

    def _nikaalo(self, n):
        n.pre.next, n.next.pre = n.next, n.pre

    def _aage(self, n):
        n.pre, n.next = self.naya, self.naya.next
        n.pre.next = n.next.pre = n

    def get(self, key):
        n = self.d.get(key)
        if n is None:
            return None
        self._nikaalo(n)
        self._aage(n)                                 # abhi kaam aaya
        return n.val

    def put(self, key, val):
        if key in self.d:
            self._nikaalo(self.d[key])
        elif len(self.d) == self.jagah:
            sabse_purana = self.purana.pre
            self._nikaalo(sabse_purana)
            del self.d[sabse_purana.key]
        n = self.d[key] = Node()
        n.key, n.val = key, val
        self._aage(n)

c = LRU(2)
c.put("riya", 1), c.put("aman", 2)
c.get("riya")                                         # riya taaza
c.put("dadi", 3)                                      # aman gaya
print([(k, c.get(k)) for k in ("riya", "aman", "dadi")])

r, mera, asli = random.Random(1), LRU(4), OrderedDict()
for i in range(5000):
    k = r.randint(0, 8)
    if r.random() < 0.5:
        if k in asli:
            asli.move_to_end(k)
        assert mera.get(k) == asli.get(k)
    else:
        mera.put(k, i)
        asli[k] = i
        asli.move_to_end(k)
        if len(asli) > 4:
            asli.popitem(last=False)
print("5000 kaam, OrderedDict jaisa hi")
```

### Line by line
- `ulti` ke teen kadam ratna nahi, drawing banana. Kadam 1 bhoole to baaki list hamesha ke liye gayi. O(n) time, O(1) space.
- `milao` ne koi naya node nahi banaya, sirf teer badle. `dummy` ke bina pehle node ke liye alag `if` likhna padta.
- **Doosra chakkar kyun chalta hai?** Milne tak khargosh kachhue se poore gol chakkar jitna aage hai. Isi hisaab se head se gol ke shuru tak ki doori, aur milne ki jagah se gol ke shuru tak ki doori (poore chakkar chhod kar), barabar nikalti hai. Isliye dono ek-ek kadam chal kar wahin milte hain.
- LRU mein node ke andar `key` bhi hai. Purana node nikaalte waqt dict se bhi hatana hai, aur uske liye key chahiye.
- Do dummy (`naya`, `purana`) ki wajah se `_nikaalo` aur `_aage` mein ek bhi `if` nahi.
- `is` se node milaye, `==` se nahi. Humein "wahi parchi" chahiye, "same value" nahi.

**Kaise pehchano?** "Middle", "cycle", "ant se k-va" to do speed ke pointer. "Kram badle aur dhoondna bhi O(1)" to dict + doubly linked list. Kaam par LRU ke liye `functools.lru_cache` ya `OrderedDict` lo (Python book Chapter 47); Java mein `LinkedHashMap`.

**Asli kaam mein:** git ka har commit apne pichhle ka hash rakhta hai (DevOps book Chapter 6), Redis ki list, `deque` andar se dabbon ki linked list hai, browser ka cache.

### Galti mat karna
- Kaam par seedhi list ki jagah linked list mat lo "kyunki insert O(1) hai". Beech tak **pahunchna** O(n) hai, aur bikhri memory computer ke liye dheemi hai. Zyadatar array jeetta hai.
- `while tez.next` likhna bina `tez` jaanche: `None.next` par `AttributeError`.

### Yaad rakho
Teer badalne se pehle aage ka pata bachao. Dummy node lagao, aadhe `if` gayab.

### Practice
Q10.1 Beech ka node ek hi chakkar mein. Even lambai mein doosra beech wala. (Middle of the Linked List)
Q10.2 Ant se k-va node hatao, ek chakkar mein. (Remove Nth Node From End)
Q10.3 List palindrome hai? O(1) extra jagah mein. (Palindrome Linked List)
Q10.4 Do number ulte kram mein linked list mein hain: 342 = 2->4->3. Unka jod list mein do. (Add Two Numbers)
Q10.5 List ko `L0, Ln, L1, Ln-1...` kram mein karo: 1,2,3,4,5 se 1,5,2,4,3. (Reorder List)

## 11. Bits aur ganit: bijli ke switch

### Kahani
Ghar mein 4 switch hain: pankha, light, TV, fridge. Kaun on hai? Riya chaar 0 aur 1 likhti hai: `0101`. Poore ghar ka haal ek chhote number mein aa gaya. Ek switch dabana ho to bas ek akshar badlo. Computer ke andar **sab kuch** aise hi switch hain.

### Matlab kya hai
- **Binary** = sirf 0 aur 1. `0101` = 4 + 1 = 5. Har jagah ki keemat 1, 2, 4, 8, doguni.
- **AND** `&` = dono 1 to 1. **OR** `|` = koi ek 1 to 1. **XOR** `^` = alag hon to 1.
- **Shift** `<<` = baayein khiskao, x2. `>>` = daayein, aadha.
- **Mask** = number jo batata hai kaunse switch dekhne hain.
- **GCD** = sabse bada saanjha bhaag. 12 aur 18 ka 6.
- **Prime** = sirf 1 aur khud se bate.
- **Modulo** `%` = bhaag ke baad bacha hua.
- **Overflow** = number dabbe se bada ho jaye. Python ka `int` jitna chahe bada hota hai; Java ka `int` 32 bit ka hai aur chupke se palat jata hai.

| Kaam (i-va switch) | Code |
|---|---|
| on hai? | `x >> i & 1` |
| on karo | `x | 1 << i` |
| band karo | `x & ~(1 << i)` |
| ulta karo | `x ^ 1 << i` |
| sabse chhota on hatao | `x & (x - 1)` |
| 2 ki power hai? | `x > 0 and x & (x - 1) == 0` |

### Code
Switch board:

```python
PANKHA, LIGHT, TV, FRIDGE = (1 << i for i in range(4))

ghar = LIGHT | FRIDGE
def dikhao(naam, x):
    print(f"{naam:<16} {x:04b} = {x}")

dikhao("light + fridge", ghar)
dikhao("pankha bhi on", ghar | PANKHA)
dikhao("light band", ghar & ~LIGHT)
dikhao("TV ulta", ghar ^ TV)
print("fridge on hai?", bool(ghar & FRIDGE))
```

**Sawaal 1: akela moja.** Har rang ke do moje hain, ek rang ka sirf ek. Kaunsa akela? (Mashhoor naam: Single Number.) Dict se O(n) jagah. XOR se O(1): `x ^ x = 0`, aur kram se farak nahi padta.

```python
from collections import Counter
from functools import reduce
from operator import xor
from jaanch import jaancho

def akela(a):
    return reduce(xor, a)

def banao(r):
    a = r.sample(range(50), r.randint(1, 6))
    b = a + a[1:]                    # pehle ko chhod sab do baar
    r.shuffle(b)
    return (b,)

print(akela([4, 7, 4, 9, 7]))
jaancho(akela, lambda a: Counter(a).most_common()[-1][0], banao)

def kitne_on(x):                     # jitne on, utne hi chakkar
    k = 0
    while x:
        x &= x - 1
        k += 1
    return k

jaancho(kitne_on, int.bit_count, lambda r: (r.randrange(1 << 30),))
```

**Sawaal 2: har subset, bits se.** n cheezein to 0 se 2^n - 1 tak har number ek thaila hai:

```python
cheez = ["aam", "seb", "kela"]
for mask in range(1 << len(cheez)):
    thaila = [c for i, c in enumerate(cheez) if mask >> i & 1]
    print(f"{mask:03b}", thaila)
```

**GCD, prime chhalni (sieve), aur tez power:**

```python file=ganit.py
def gcd(a, b):                       # Euclid
    while b:
        a, b = b, a % b
    return a

def chhalni(n):                      # n tak ke saare prime
    prime = [True] * (n + 1)
    prime[:2] = [False] * len(prime[:2])
    p = 2
    while p * p <= n:
        if prime[p]:
            for k in range(p * p, n + 1, p):
                prime[k] = False     # p ke pahade kaato
        p += 1
    return [i for i, ok in enumerate(prime) if ok]

def tez_power(a, b, m):              # a ** b % m
    out = 1
    a %= m
    while b:
        if b & 1:
            out = out * a % m
        a = a * a % m                # a, a^2, a^4, a^8 ...
        b >>= 1
    return out % m
```

```python
import math
from ganit import chhalni, gcd, tez_power
from jaanch import jaancho

print("gcd:", gcd(12, 18), "| lcm:", 12 * 18 // gcd(12, 18))
print("30 tak prime:", chhalni(30))
print("3^200 ka aakhri ank:", tez_power(3, 200, 10))

jaancho(gcd, math.gcd, lambda r: (r.randint(0, 99), r.randint(0, 99)))
jaancho(chhalni, lambda n: [x for x in range(2, n + 1)
                            if all(x % d for d in range(2, x))],
        lambda r: (r.randint(0, 120),), baar=60)
jaancho(tez_power, pow, lambda r: (
    r.randint(0, 50), r.randint(0, 60), r.randint(1, 40)))
```

**Overflow** Python mein nahi dikhta, par interview Java mein ho sakta hai. Java ka 32 bit `int` yahan nakal karke dekho:

```python
def java_int(x):                     # 32 bit mein baithao
    x &= 0xFFFFFFFF
    return x - (1 << 32) if x >> 31 else x

bada = 2**31 - 1
print("sabse bada int:", bada, "| +1 =", java_int(bada + 1))
l, r = 1_500_000_000, 2_000_000_000
print("l + r            =", java_int(l + r))
print("l + (r - l) // 2 =", java_int(l + java_int(r - l) // 2))
```

### Line by line
- `ghar & ~LIGHT`: `~` sab ulta karta hai, to mask mein sirf light 0 hai. AND se sirf wahi band hui.
- XOR se jode kat gaye, akela bacha. Kram koi bhi ho.
- `x & (x - 1)` sabse chhota on switch band karta hai: `1100 & 1011 = 1000`. Kaam par `x.bit_count()` hai.
- GCD ka idea: `a` aur `b` ka saanjha bhaag, `b` aur `a % b` ka bhi wahi hai. Number bahut jaldi chhote hote hain, O(log n).
- Chhalni `p * p` se shuru hoti hai, kyunki usse chhote pahade pehle hi kat chuke. Time O(n log log n), lagbhag O(n). Har number ko alag jaanchna bahut dheema hai.
- `tez_power`: 200 guna ki jagah 200 ke 8 bit, yaani 8 chakkar. O(log b). Python mein `pow(a, b, m)` yahi karta hai.
- Java mein `l + r` minus ban gaya! Isliye binary search mein `l + (r - l) / 2` likhte hain. Yeh asli library ka mashhoor bug raha hai.

**Kaise pehchano?** "Har cheez do baar, ek akeli" to XOR. "n <= 20 aur har subset" to bitmask. "Jawab 10^9 + 7 ke modulo mein do" to har guna ke baad `%`. "Dono saath mein phir kab?" to LCM. "Sabse bada barabar tukda" to GCD.

**Asli kaam mein:** Linux file permission `755` teen-teen bit hain (DevOps book Chapter 2), feature flags, IP address ka subnet mask, Bloom filter (Chapter 29), RSA mein modular power.

### Galti mat karna
- `x & 1 == 0` ka matlab Python mein `(x & 1) == 0` hai, par Java, C aur JavaScript mein `x & (1 == 0)` hai. Bracket hamesha lagao.
- `^` power nahi hai. `2 ^ 3` = 1. Power `**` hai.
- Paise ka hisaab `float` mein mat karo: `0.1 + 0.2 != 0.3`. Paise `int` paise mein rakho.
- Password ya chaabi ke liye apna ganit mat likho, jaanchi hui library lo.

### Yaad rakho
AND se dekho, OR se jalao, XOR se palto. Jode XOR mein kat jaate hain.

### Practice
Q11.1 0 se n tak ke number mein se ek gayab hai. XOR se dhoondo. (Missing Number)
Q11.2 0 se n tak har number mein kitne bit on hain, ek list do, O(n) mein. (Counting Bits)
Q11.3 `lcm` se batao: ek bus har 12 minute, doosri har 18 minute. Dono abhi saath nikli, agli baar kab? Kai buson ke liye function banao.
Q11.4 n! ke ant mein kitne zero hain, bina n! nikaale? (Factorial Trailing Zeroes)
Q11.5 List mein **do** number akele hain, baaki sab do baar. O(1) jagah mein dono nikaalo. (Single Number III)

## Revision Test 2

R2.1 Two pointers opposite ends ke liye list sorted kyun chahiye? Ek line mein wajah.
R2.2 Variable window mein `for` ke andar `while` hai, phir bhi O(n). Samjhao.
R2.3 Kaunsa dabba: (a) undo, (b) print queue, (c) aakhri 100 log line, (d) "yeh id pehle aayi?", (e) agla bada number.
R2.4 LRU cache mein sirf dict ya sirf list kyun kaafi nahi?
R2.5 `peeche, head.next, head = head, peeche, head.next` se list ulti hoti hai? Chala kar dekho.
R2.6 Fruit stall par bikri ki list hai. Sabse lamba lagataar tukda jisme sabse bade aur sabse chhote ka antar `had` tak ho. (Longest Continuous Subarray With Limit)
R2.7 `x & (x - 1)` kya karta hai? x = 12 par haath se.
R2.8 Baarish ke baad khambon ke beech kitna paani rukega? Har khambe ki chaudaai 1. Two pointers se. (Trapping Rain Water)

## Project 2: Text Editor ka dimaag

**Goal:** Ek chhota editor bina screen ke: cursor, likhna, mitana, undo/redo, bracket jaanch, aur haal hi mein kholi files ki list. Har kaam ka Big-O tay hai aur dheeme editor se milakar jaancha hua.

**Kaise dikhega:**

```text
likho "print(a"     -> print(a|
baayein 2           -> print|(a
likho "X"           -> printX|(a
undo                -> print|(a
bracket jaanch      -> index 5 par '(' khula hai
haal ki files       -> ['c.py', 'a.py']
10,000 random kaam, dheeme editor jaisa hi
```

**Niyam:**

- Text do stack mein: cursor ke baayein ka aur daayein ka (**gap buffer** jaisa idea). Likhna aur mitana O(1).
- Undo mein poora text copy **mat** karo. Ulta kaam yaad rakho ("ek akshar mitao").
- Undo ki had 1000 kaam, purane apne aap hatein.
- Naya kaam hote hi redo khaali.
- Bracket jaanch pehli galti ki jagah bataye.
- Haal ki files mein dohra na ho, had 3.

**Steps:**

1. `Editor` class: `baayein_s`, `daayein_s`.
2. `likho(text)`, `mitao()`, `chalo(k)` (minus = baayein).
3. Har kaam ke saath uska ulta `undo_q` mein (`deque(maxlen=1000)`).
4. `undo()`, `redo()`.
5. `bracket()`: stack mein index bhi rakho.
6. `HaalKi` class: `OrderedDict` ya apna LRU.
7. Ek dheema editor (string + cursor number) likho aur random kaam dono par chalao.

**Extra challenge:** Lagataar likhe akshar ek hi undo mein jayein, jaise asli editor mein. Cursor hila to naya jhund shuru.
