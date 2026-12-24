### Q27.1
```python
from jaanch import jaancho

def tareeke(n):
    a, b, c = 0, 0, 1                 # pichhle teen
    for _ in range(n):
        a, b, c = b, c, a + b + c
    return c

def dheema(n):
    if n < 0:
        return 0
    return 1 if n == 0 else sum(dheema(n - k) for k in (1, 2, 3))

print([tareeke(n) for n in range(1, 9)])
jaancho(tareeke, dheema, lambda r: (r.randint(0, 14),), baar=40)
```
Aakhri kadam 1, 2 ya 3 tha. Teeno ke tareeke jodo. n = 0 ka jawab 1: "kuch mat karo" bhi ek tareeka hai.
### Q27.2
```python
from itertools import product
from jaanch import jaancho

def line(a):
    chhoda = liya = 0
    for x in a:
        chhoda, liya = max(chhoda, liya), chhoda + x
    return max(chhoda, liya)

def gol(a):
    if len(a) == 1:
        return a[0]
    return max(line(a[1:]), line(a[:-1]))

def dheema(a):
    n = len(a)
    return max(sum(x for x, k in zip(a, l) if k)
               for l in product((0, 1), repeat=n)
               if n < 2 or not any(l[i] and l[i - 1] for i in range(n)))

print(gol([2, 3, 2]), gol([1, 2, 3, 1]))
jaancho(gol, dheema,
        lambda r: ([r.randint(0, 9) for _ in range(r.randint(1, 9))],))
```
Pehla aur aakhri dono saath nahi ho sakte. To ek baar pehle ke bina, ek baar aakhri ke bina, purana code do baar. `l[i - 1]` mein i = 0 par `l[-1]` aata hai, yahi gol hai.
### Q27.3
```python
from jaanch import jaancho

def padho(s):
    pichhla, abhi = 0, 1              # dp[i-1], dp[i]
    for i, c in enumerate(s):
        naya = abhi if c != "0" else 0
        if i and "10" <= s[i - 1:i + 1] <= "26":
            naya += pichhla
        pichhla, abhi = abhi, naya
    return abhi

def dheema(s):
    if not s:
        return 1
    return sum(dheema(s[k:]) for k in (1, 2)
               if len(s) >= k and s[0] != "0" and int(s[:k]) <= 26)

print(padho("12"), padho("226"), padho("06"), padho("10"))
jaancho(padho, dheema,
        lambda r: ("".join(r.choices("01236", k=r.randint(1, 9))),))
```
Seedhi wala hi sawaal, bas har kadam par niyam. 0 akela kuch nahi hota, yahi sab ko phansata hai.
### Q27.4
```python
from jaanch import jaancho

def toot_sakta(s, shabd):
    shabd = set(shabd)
    lamba = max(map(len, shabd), default=0)
    dp = [True] + [False] * len(s)     # dp[i]: pehle i akshar toot gaye
    for i in range(1, len(s) + 1):
        dp[i] = any(dp[j] and s[j:i] in shabd
                    for j in range(max(0, i - lamba), i))
    return dp[-1]

def dheema(s, shabd):
    return not s or any(dheema(s[len(w):], shabd)
                        for w in shabd if s.startswith(w))

print(toot_sakta("dadighargayi", ["dadi", "ghar", "gayi", "da"]),
      toot_sakta("dadigharga", ["dadi", "ghar", "gayi"]))
jaancho(toot_sakta, dheema, lambda r: (
    "".join(r.choices("ab", k=r.randint(0, 9))),
    ["".join(r.choices("ab", k=r.randint(1, 3))) for _ in range(2)]))
```
State: "pehle i akshar toot sakte hain?" Transition: aakhri shabd kahan se shuru hua.
### Q27.5
```python
from math import prod
from jaanch import jaancho

def bada_guna(a):
    bada = chhota = best = a[0]
    for x in a[1:]:
        teen = (x, bada * x, chhota * x)
        bada, chhota = max(teen), min(teen)
        best = max(best, bada)
    return best

print(bada_guna([2, 3, -2, 4]), bada_guna([-2, 3, -4]))
jaancho(bada_guna, lambda a: max(
        prod(a[i:j]) for i in range(len(a))
        for j in range(i + 1, len(a) + 1)),
        lambda r: ([r.randint(-4, 4) for _ in range(r.randint(1, 8))],))
```
Sabse chhota (minus) bhi yaad rakho, kyunki agla minus use sabse bada bana dega. Isliye Kadane mein ek ki jagah do state.
### Q28.1
```python
import random

def sasta(g):
    R, C = len(g), len(g[0])
    dp = [[0] * C for _ in range(R)]
    for r in range(R):
        for c in range(C):
            pehle = [dp[r - 1][c]] * (r > 0) + [dp[r][c - 1]] * (c > 0)
            dp[r][c] = g[r][c] + min(pehle, default=0)
    raasta, r, c = [], R - 1, C - 1
    while r or c:
        if c == 0 or r and dp[r - 1][c] <= dp[r][c - 1]:
            r -= 1
            raasta.append("neeche")
        else:
            c -= 1
            raasta.append("daayein")
    return dp[-1][-1], raasta[::-1]

def dheema(g, r=0, c=0):
    if r == len(g) or c == len(g[0]):
        return float("inf")
    if (r, c) == (len(g) - 1, len(g[0]) - 1):
        return g[r][c]
    return g[r][c] + min(dheema(g, r + 1, c), dheema(g, r, c + 1))

print(sasta([[1, 3, 1], [1, 5, 1], [4, 2, 1]]))
r = random.Random(1)
for _ in range(300):
    C = r.randint(1, 5)
    g = [[r.randint(0, 9) for _ in range(C)] for _ in range(r.randint(1, 5))]
    k, p = sasta(g)
    y = x = 0
    kul = g[0][0]
    for d in p:
        y, x = (y + 1, x) if d == "neeche" else (y, x + 1)
        kul += g[y][x]
    assert k == kul == dheema(g)
print("300 sahi, raasta bhi")
```
Chaaron disha allowed hoti to DP nahi chalta (gol chakkar), Dijkstra chahiye hota.
### Q28.2
```python
from jaanch import jaancho

def baar_baar(cheez, W):
    dp = [0] * (W + 1)
    for wajan, khushi in cheez:
        for w in range(wajan, W + 1):          # SEEDHA
            dp[w] = max(dp[w], dp[w - wajan] + khushi)
    return dp[W]

def dheema(cheez, W):
    return max((k + dheema(cheez, W - w) for w, k in cheez if w <= W),
               default=0)

print(baar_baar([(3, 4), (2, 3)], 7))
jaancho(baar_baar, dheema, lambda r: (
    [(r.randint(1, 5), r.randint(1, 9)) for _ in range(r.randint(0, 3))],
    r.randint(0, 9)))
```
Sirf ek range badli. Seedha chalne par `dp[w - wajan]` mein yahi cheez pehle se ho sakti hai, aur ab wahi chahiye.
### Q28.3
```python
from jaanch import jaancho

def saanjha(a, b):
    dp, best, ant = [0] * (len(b) + 1), 0, 0
    for i, x in enumerate(a, 1):
        naya = [0]
        for j, y in enumerate(b, 1):
            naya.append(dp[j - 1] + 1 if x == y else 0)   # toota: 0
            if naya[-1] > best:
                best, ant = naya[-1], i
        dp = naya
    return a[ant - best:ant]

def tez(a, b):
    s = saanjha(a, b)
    assert s in a and s in b
    return len(s)

def dheema(a, b):
    return max(j - i for i in range(len(a) + 1)
               for j in range(i, len(a) + 1) if a[i:j] in b)

print(saanjha("gharwala", "garwali"))
jaancho(tez, dheema, lambda r: (
    "".join(r.choices("abc", k=r.randint(0, 8))),
    "".join(r.choices("abc", k=r.randint(0, 8)))))
```
State ab "yahan **khatam** hone wala tukda" hai. Akshar na mile to silsila toota, 0. Aur jawab kone mein nahi, poori table ka max hai.
### Q28.4
```python
from jaanch import jaancho

def jodne(s):
    t = s[::-1]
    dp = [0] * (len(s) + 1)
    for x in s:
        naya = [0]
        for j, y in enumerate(t, 1):
            naya.append(dp[j - 1] + 1 if x == y else max(dp[j], naya[-1]))
        dp = naya
    return len(s) - dp[-1]

def dheema(s):
    if len(s) < 2:
        return 0
    if s[0] == s[-1]:
        return dheema(s[1:-1])
    return 1 + min(dheema(s[1:]), dheema(s[:-1]))

print(jodne("mama"), jodne("nayan"), jodne("abcd"))
jaancho(jodne, dheema,
        lambda r: ("".join(r.choices("abc", k=r.randint(0, 9))),))
```
String aur uske ulte ka LCS = sabse lamba palindrome silsila. Jo usme nahi, har us akshar ka ek jodidaar chahiye.
### Q28.5
```python
from collections import Counter
from itertools import product
from jaanch import jaancho

def nishaan(a, kul):
    ban = Counter({0: 1})                 # jod -> kitne tareeke
    for x in a:
        naya = Counter()
        for y, k in ban.items():
            naya[y + x] += k
            naya[y - x] += k
        ban = naya
    return ban[kul]

print(nishaan([1, 1, 1, 1, 1], 3))
jaancho(nishaan, lambda a, kul: sum(
        sum(x * s for x, s in zip(a, p)) == kul
        for p in product((1, -1), repeat=len(a))), lambda r: (
    [r.randint(0, 5) for _ in range(r.randint(0, 8))], r.randint(-9, 9)))
```
Partition wala set, bas "ban sakta hai?" ki jagah "kitne tareeke". State = ab tak ka jod.
### Q29.1
```python
class Balti:
    def __init__(self, size, bharti, t):
        self.size, self.bharti = size, bharti
        self.token, self.pichhla = size, t

    def chalega(self, t):
        self.token = min(self.size,
                         self.token + (t - self.pichhla) * self.bharti)
        self.pichhla = t
        if self.token < 1:
            return False
        self.token -= 1
        return True

class Limiter:
    def __init__(self, size, bharti, safai=100):
        self.size, self.bharti, self.d = size, bharti, {}
        self.safai, self.agli = safai, safai

    def chalega(self, user, t):
        if t >= self.agli:
            bhar_gayi = self.size / self.bharti    # itne mein poori bhari
            self.d = {u: b for u, b in self.d.items()
                      if t - b.pichhla < bhar_gayi}
            self.agli = t + self.safai
        if user not in self.d:
            self.d[user] = Balti(self.size, self.bharti, t)
        return self.d[user].chalega(t)

l = Limiter(2, 0.5)
print([l.chalega("riya", 0) for _ in range(3)], l.chalega("aman", 0))
print("yaad:", len(l.d))
l.chalega("dadi", 200)
print("200 second baad yaad:", list(l.d))
```
Jo balti poori bhar chuki, use bhoolna safe hai: nayi balti bhi poori bhari hi milti. Safai na ho to hamlawar nakli user naam bhej kar memory bhar dega.
### Q29.2
```python
from hashlib import sha256
from math import exp

def jagah(x, bits, k=7):
    for i in range(k):
        h = sha256(f"{i}:{x}".encode()).digest()
        yield int.from_bytes(h[:8], "big") % bits

for bits in (5000, 10_000, 20_000):
    d = set()
    for i in range(1000):
        d.update(jagah(f"user{i}", bits))
    galat = sum(all(p in d for p in jagah(f"naya{i}", bits))
                for i in range(5000))
    formula = (1 - exp(-7 * 1000 / bits)) ** 7
    print(f"{bits:>6} bits: naapa {galat / 5000:.2%}, "
          f"formula {formula:.2%}")
```
Har cheez ke liye 10 bit rakho to lagbhag 1% galat. Aadhi memory ki to galti kai guna. (Yahan samajhne ke liye bits ki jagah set rakha hai.)
### Q29.3
```python
from bisect import bisect_right
from collections import Counter
from hashlib import sha256

def h(x):
    return int.from_bytes(sha256(x.encode()).digest()[:8], "big")

keys = [h(f"cart:{i}") for i in range(10_000)]
for nakli in (1, 10, 200):
    ring = sorted((h(f"{s}#{i}"), s) for s in ("s1", "s2", "s3", "s4")
                  for i in range(nakli))
    p = [x for x, _ in ring]
    c = Counter(ring[bisect_right(p, k) % len(p)][1] for k in keys)
    print(f"nakli {nakli:>3}: sabse bhara {max(c.values())}, "
          f"sabse khaali {min(c[s] for s in ('s1', 's2', 's3', 's4'))}")
```
Barabar hota to har ek par 2500. Zyada nakli jagah se batwara barabar hota hai, keemat thodi memory.
### Q29.4
```python
import random
from collections import OrderedDict, defaultdict

class LFU:
    def __init__(self, jagah):
        self.jagah, self.d, self.kam = jagah, {}, 0
        self.dher = defaultdict(OrderedDict)    # kitni baar -> keys

    def _badha(self, key):
        val, k = self.d[key]
        del self.dher[k][key]
        if not self.dher[k]:
            del self.dher[k]
            if self.kam == k:
                self.kam = k + 1
        self.d[key] = (val, k + 1)
        self.dher[k + 1][key] = True

    def get(self, key):
        if key not in self.d:
            return None
        self._badha(key)
        return self.d[key][0]

    def put(self, key, val):
        if key in self.d:
            self.d[key] = (val, self.d[key][1])
            self._badha(key)
            return
        if len(self.d) == self.jagah:
            purana, _ = self.dher[self.kam].popitem(last=False)
            if not self.dher[self.kam]:
                del self.dher[self.kam]
            del self.d[purana]
        self.d[key], self.kam = (val, 1), 1
        self.dher[1][key] = True

r, mera, asli = random.Random(1), LFU(3), {}     # key: [val, baar, kab]
for t in range(5000):
    k = r.randint(0, 6)
    if r.random() < 0.5:
        if k in asli:
            asli[k][1:] = asli[k][1] + 1, t
        assert mera.get(k) == (asli[k][0] if k in asli else None)
    else:
        mera.put(k, t)
        if k in asli:
            asli[k] = [t, asli[k][1] + 1, t]
        else:
            if len(asli) == 3:
                del asli[min(asli, key=lambda x: asli[x][1:])]
            asli[k] = [t, 1, t]
    assert set(mera.d) == set(asli)
print("5000 kaam, dheeme LFU jaisa hi")
```
Har "kitni baar" ke liye ek chhota LRU dher, aur `kam` = sabse chhoti ginti. Sab O(1).
### Q29.5
(a) Bloom filter pehle: "nahi" bole to turant "mil sakta hai". "Shayad" bole to database ka unique index. Aakhri faisla hamesha database ka. (b) dict mein ginti + size 10 ka heap, ya Redis sorted set. (c) set, ya database mein `(user, coupon)` par unique constraint: do request ek saath aayein to bhi sahi. (d) trie ya edit distance, chhoti list par seedha edit distance kaafi. (e) heap, key = agla samay. Server band hua to bhi yaad rahe, isliye asli data database mein.
### Q30.1
(a) variable sliding window (b) do heap (c) n = 18: bitmask / meet in the middle, ya partition wala set agar jod chhote (d) BFS (e) binary search on answer.
### Q30.2
```python
import random

SAWAAL = {"playlist": dict(
    level="beech", minute=25,
    text="lamba(s): sabse lamba lagataar tukda bina dohre akshar",
    hint=["window socho", "dohra aaya to baayan sira badhao"],
    sach=lambda s: max((j - i for i in range(len(s))
                        for j in range(i + 1, len(s) + 1)
                        if len(set(s[i:j])) == j - i), default=0),
    banao=lambda r: ("".join(r.choices("abcd", k=r.randint(0, 8))),))}

def galat(s):                  # dohra aate hi sab saaf: galat
    andar, best = set(), 0
    for c in s:
        if c in andar:
            andar = set()
        andar.add(c)
        best = max(best, len(andar))
    return best

s, r, mile = SAWAAL["playlist"], random.Random(1), []
for _ in range(300):
    args = s["banao"](r)
    if galat(*args) != s["sach"](*args):
        mile.append((len(args[0]), args[0], galat(*args), s["sach"](*args)))
print("kitni baar galat:", len(mile), "| sabse chhota:", min(mile))
```
Yahi dict apne `mock.py` ke `SAWAAL` mein daal do. Achhe `sach` ki pehchaan: itna seedha ki uske galat hone ka shak na ho.
### Q30.3
Namuna: "Kele wale sawaal (Q15.4) mein `kam se kam` aur `jaanchna aasaan` dono the, maine DP socha. Nishaani: jawab badhao to haan hi rehta hai, to binary search." Har line mein teen cheez: sawaal, meri galti, nishaani.
### Q30.4
(1) O(n log n) aa kahan se raha hai: sort se? Kya sort ki jagah hash ya counting chalega? (2) Kya mujhe **poora** kram chahiye, ya sirf max, k-va, ya "pehle dekha"? (3) Kya har item dekhna zaroori hai? Haan to O(n) se neeche nahi ja sakte. Agar tulna se poora sort hi maanga hai to O(n log n) se behtar nahi hoga, yeh bhi ek achha jawab hai.
### Q30.5
Iska koi ek jawab nahi. Khud se poocho: 5 minute mein sawaal pooche the (din ka ant? kinare milna takrao hai?)? Brute force bola tha? Aakhri khaali hissa (18 baje tak) bhoole the? Jo bhoole, woh ek line apni copy mein.
### R6.1
Memo: recursion jaisa soch kar likh do, sirf zaroori state bante hain. Table: recursion ki had nahi, aur purani row phenk kar memory bachti hai.
### R6.2
"`dp[x]` = theek x rupaye banane ke liye kam se kam kitne sikke." Jawab `dp[10]`, base `dp[0] = 0`.
### R6.3
Ulta chalne par `dp[w - wajan]` abhi purani row ka hai, isliye cheez ek hi baar judti hai. Seedha chale to cheez baar-baar judti hai: unbounded knapsack, jaise sikke.
### R6.4
LCS 3 ("ace"). Edit distance 2: `b` aur `d` hatao. Sirf hatane se kaam ho gaya, isliye 5 - 3 = 2.
### R6.5
```python
from jaanch import jaancho

def munafa(daam, k):
    inf = float("inf")
    khaali = [0] * (k + 1)               # j sauda, haath khaali
    haath = [-inf] * (k + 1)             # j-va sauda chalu
    for d in daam:
        for j in range(k, 0, -1):
            khaali[j] = max(khaali[j], haath[j] + d)
            haath[j] = max(haath[j], khaali[j - 1] - d)
    return max(khaali)

def dheema(daam, k, i=0, kharid=None):
    if i == len(daam):
        return 0
    best = dheema(daam, k, i + 1, kharid)
    if kharid is not None:
        best = max(best, daam[i] - kharid + dheema(daam, k, i + 1))
    elif k:
        best = max(best, dheema(daam, k - 1, i + 1, daam[i]))
    return best

print(munafa([3, 2, 6, 5, 0, 3], 2))
jaancho(munafa, dheema, lambda r: (
    [r.randint(0, 9) for _ in range(r.randint(0, 7))], r.randint(0, 3)))
```
State teen cheez: din, kitne saude, haath mein hai ya nahi. Din wali jagah bacha li. Ise **state machine DP** kehte hain.
### R6.6
"Nahi": pakka nahi, database jaane ki zaroorat nahi. "Haan" ka matlab "shayad": asli jagah jaakar jaancho, sirf iske bharose faisla mat lo.
### R6.7
`% 2` hote hi zyadatar keys ka server badal jata hai, cache lagbhag khaali, sab request database par (stampede). Consistent hashing mein sirf mare hue server ki keys baaki do mein bant jaati hain, unki apni keys wahin rehti hain.
### R6.8
```python
from functools import lru_cache
from itertools import accumulate
from jaanch import jaancho

def kharcha(a):
    p = list(accumulate(a, initial=0))
    @lru_cache(None)
    def f(i, j):                           # a[i:j] ek karne ka
        if j - i <= 1:
            return 0
        return p[j] - p[i] + min(f(i, m) + f(m, j)
                                 for m in range(i + 1, j))
    return f(0, len(a))

def dheema(a):
    if len(a) < 2:
        return 0
    return min(a[i] + a[i + 1] + dheema(
        a[:i] + [a[i] + a[i + 1]] + a[i + 2:]) for i in range(len(a) - 1))

print(kharcha([1, 9, 1, 9]))
jaancho(kharcha, dheema, lambda r: (
    [r.randint(1, 9) for _ in range(r.randint(0, 6))],), baar=200)
```
Range DP: aakhri jod kahan hua (`m`)? O(n³). Heap do sabse chhote uthata hai, par woh padosi hon zaroori nahi. Yahan dono 1 door hain.
### P6
```python file=khoj.py
import heapq
import math
from collections import Counter, OrderedDict, defaultdict

BEKAAR = {"ka", "ki", "ke", "hai", "aur", "mein", "se", "ko", "ek"}

def tokens(text):                                  # O(text)
    saaf = "".join(c if c.isalnum() else " " for c in text.lower())
    return [w for w in saaf.split() if w not in BEKAAR]

def edit(a, b):                                    # O(len a x len b)
    dp = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        naya = [i]
        for j, y in enumerate(b, 1):
            naya.append(min(dp[j] + 1, naya[-1] + 1,
                            dp[j - 1] + (x != y)))
        dp = naya
    return dp[-1]

class Trie:
    def __init__(self):
        self.root = {}

    def daalo(self, w):
        n = self.root
        for c in w:
            n = n.setdefault(c, {})
        n["*"] = w

    def shuru_se(self, p):
        n = self.root
        for c in p:
            if c not in n:
                return
            n = n[c]
        stack = [n]
        while stack:
            for k, v in stack.pop().items():
                if k == "*":
                    yield v
                else:
                    stack.append(v)

class Search:
    def __init__(self, cache=100):
        self.docs, self.index = {}, defaultdict(dict)
        self.trie, self.cache, self.jagah = Trie(), OrderedDict(), cache
        self.mila = self.nahi = 0

    def jodo(self, id, title, text=""):            # O(shabd)
        self.hatao(id)
        ginti = Counter(tokens(title + " " + text))
        self.docs[id] = (title, ginti)
        for w, k in ginti.items():
            if w not in self.index:
                self.trie.daalo(w)
            self.index[w][id] = k
        self.cache.clear()

    def hatao(self, id):
        if id in self.docs:
            for w in self.docs.pop(id)[1]:
                del self.index[w][id]
                if not self.index[w]:
                    del self.index[w]
            self.cache.clear()

    def mashhoor(self, w):                         # kitne documents mein
        return len(self.index.get(w, ()))

    def idf(self, w):
        return math.log(1 + len(self.docs) / self.mashhoor(w))

    def sudhaaro(self, w, had=2):                  # O(alag shabd x L²)
        if w in self.index:
            return w
        paas = [(d, -self.mashhoor(x), x) for x in self.index
                if abs(len(x) - len(w)) <= had
                and (d := edit(w, x)) <= had]
        return min(paas)[2] if paas else None

    def poora_karo(self, p, k=3):
        p = p.lower()
        sab = (w for w in self.trie.shuru_se(p) if w in self.index)
        return heapq.nsmallest(k, sab, key=lambda w: (-self.mashhoor(w), w))

    def khojo(self, query, k=3):
        """(sudhre shabd, [(id, score), ...])"""
        likhe = tuple(tokens(query))
        if (likhe, k) in self.cache:
            self.mila += 1
            self.cache.move_to_end((likhe, k))
            return self.cache[likhe, k]
        self.nahi += 1
        shabd = [x for w in likhe if (x := self.sudhaaro(w))]
        score = defaultdict(float)
        for w in shabd:                            # sirf kaam ke docs
            for id, tf in self.index[w].items():
                score[id] += tf * self.idf(w)
        top = heapq.nsmallest(k, score.items(),    # O(n log k)
                              key=lambda x: (-round(x[1], 9), x[0]))
        self.cache[likhe, k] = jawab = (shabd, top)
        if len(self.cache) > self.jagah:
            self.cache.popitem(last=False)
        return jawab
```
```python
from khoj import Search, tokens

s = Search()
for id, (title, text) in enumerate([
        ("Dadi ka gajar halwa", "gajar doodh cheeni aur ghee"),
        ("Sooji halwa jaldi mein", "sooji ghee cheeni"),
        ("Garam samosa", "aalu matar aur garam tel"),
        ("Gaon ki kheer", "doodh chawal cheeni")], 1):
    s.jodo(id, title, text)

def dikhao(q):
    print(">", q)
    shabd, top = s.khojo(q)
    if shabd != tokens(q):
        print("  shayad:", " ".join(shabd) or "(kuch nahi mila)")
    for i, (id, sc) in enumerate(top, 1):
        print(f"  {i}. {s.docs[id][0]:<24}{sc:.2f}")

dikhao("gajar halwa")
dikhao("gajr halva")
dikhao("gajar ka halwa")
dikhao("pizza")
print('> "ga"  -> ', ", ".join(s.poora_karo("ga")))
print(f"cache: {s.mila} mila, {s.nahi} nahi")
```
```python pytest
import math
import random
import pytest
from khoj import Search, edit, tokens

@pytest.fixture
def s():
    s = Search(cache=2)
    s.jodo(1, "gajar halwa", "gajar doodh")
    s.jodo(2, "sooji halwa")
    s.jodo(3, "kheer", "doodh chawal")
    return s

def ids(s, q, k=3):
    return [id for id, _ in s.khojo(q, k)[1]]

def test_tokens():
    assert tokens("Dadi ka HALWA, aur kheer!") == ["dadi", "halwa", "kheer"]

def test_zyada_milta_pehle(s):
    assert ids(s, "gajar halwa") == [1, 2]

def test_khaali_aur_anjaan(s):
    assert s.khojo("") == ([], [])
    assert s.khojo("xylophone")[1] == []

def test_spelling(s):
    assert s.sudhaaro("halva") == "halwa"
    assert s.sudhaaro("gajr") == "gajar"

def test_edit():
    assert [edit("", "abc"), edit("abc", "abc"), edit("mitai", "mithai"),
            edit("ab", "ba")] == [3, 0, 1, 2]

def test_autocomplete(s):
    assert s.poora_karo("d") == ["doodh"]
    assert s.poora_karo("z") == []

def test_hatao_ke_baad_na_dikhe(s):
    s.hatao(1)
    assert ids(s, "halwa") == [2] and "gajar" not in s.index
    assert s.poora_karo("ga") == []

def test_cache_naye_doc_par_khaali(s):
    assert ids(s, "kheer") == [3]
    s.khojo("kheer")
    assert (s.mila, s.nahi) == (1, 1)
    s.jodo(4, "kheer kheer")
    assert ids(s, "kheer") == [4, 3]

def test_wahi_id_dobara(s):
    s.jodo(3, "laddu")
    assert ids(s, "laddu") == [3] and "chawal" not in s.index

def test_dheeme_search_jaisa():
    r = random.Random(1)
    for _ in range(300):
        docs = {i: r.choices("pqrstu", k=r.randint(1, 6))
                for i in range(r.randint(1, 6))}
        s = Search()
        for i, w in docs.items():
            s.jodo(i, " ".join(w))
        q = [w for w in r.choices("pqrstu", k=2) if w in s.index]
        sab = []
        for i, w in docs.items():
            sc = sum(w.count(x) * math.log(1 + len(docs) / sum(
                x in d for d in docs.values())) for x in q)
            if sc:
                sab.append((-round(sc, 9), i))
        k = r.randint(1, 4)
        assert ids(s, " ".join(q), k) == [i for _, i in sorted(sab)[:k]]
```
**Complexity report** (n = documents, V = alag shabd, L = shabd ki lambai):

| Kaam | Time | Kya mehnga ho sakta hai |
|---|---|---|
| `jodo` | O(document ke shabd x L) | cache khaali hota hai |
| `khojo`, sahi spelling | O(milte documents x log k) | bahut aam shabd |
| `sudhaaro` | O(V x L²) | V lakhon mein: trie + edit row saath chalao (Project 4 ka extra) |
| `poora_karo` | O(prefix ke neeche ke node) | chhota prefix: har node par top k rakho |
| cache | O(1) | |

Asli search engine (Elasticsearch, PostgreSQL full-text) isi inverted index par khade hain, aur score ka tareeka aksar BM25 hota hai, jo TF-IDF ka sudhra hua bhai hai.

Extra (phrase): `index[w][id]` mein jagah ki sorted list rakho. "gajar halwa" ke liye dekho ki gajar ki kisi jagah `p` par halwa `p + 1` par hai: do pointer se, O(dono list).
