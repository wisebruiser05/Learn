### Q1.1
(a) O(1). (b) O(n): n + n = 2n, 2 hat gaya. (c) O(n): andar wala loop hamesha 10, pakka number. (d) O(n²): `in` khud ek chhupa loop hai. (e) O(log n): har baar teesra hissa bachta hai. Log ka aadhaar 2 ho ya 3, Big-O same.
### Q1.2
```python
def har_kadam(n):
    k = 0
    for i in range(n):
        for j in range(i):
            k += 1
    return k

for n in (10, 20, 40):
    print(n, har_kadam(n), n * (n - 1) // 2)
```
0 + 1 + 2 + ... + (n-1) = n(n-1)/2. Har baar lagbhag 4 guna, to O(n²).
### Q1.3
```python
def dheema(a, b):
    kadam, dono = 0, []
    for x in a:
        for y in b:
            kadam += 1
            if x == y:
                dono.append(x)
                break
    return dono, kadam

def tez(a, b):
    kadam, s = 0, set()
    for y in b:
        kadam += 1
        s.add(y)
    dono = []
    for x in a:
        kadam += 1
        if x in s:
            dono.append(x)
    return dono, kadam

a = [f"n{i}" for i in range(0, 200)]
b = [f"n{i}" for i in range(198, 400)]
print("dheema:", dheema(a, b))
print("tez:   ", tez(a, b))
```
Dheema 40,000 ke aas-paas, tez 200 + 202. Do alag input hain, isliye O(n + m) likha, O(n) nahi.
### Q1.4
```python
def kul_copy(n, bada):
    jagah = 1
    bhare = copy = 0
    for _ in range(n):
        if bhare == jagah:
            copy += bhare
            jagah = bada(jagah)
        bhare += 1
    return copy

for n in (1000, 2000, 4000):
    print(n, "doguna:", kul_copy(n, lambda j: 2 * j),
          "| +10:", kul_copy(n, lambda j: j + 10))
```
`+10` mein n doguna hua to copy 4 guna. Kul O(n²), yaani har append average O(n). Amortized O(1) nahi raha. Raaz "guna" mein hai: 2 ki jagah 1.5 ya 1.125 guna bhi chalta, bas jodna nahi.
### Q1.5
```python
def ulta_naya(a):               # time O(n), space O(n)
    return [a[i] for i in range(len(a) - 1, -1, -1)]

def ulta_wahin(a):              # time O(n), space O(1)
    i, j = 0, len(a) - 1
    while i < j:
        a[i], a[j] = a[j], a[i]
        i, j = i + 1, j - 1

a = [1, 2, 3, 4, 5]
print(ulta_naya(a), a)
ulta_wahin(a)
print(a)
```
Doosra purani list badal deta hai. Agar kisi aur ko purana kram chahiye tha to yeh bug hai. In-place hamesha behtar nahi.
### Q2.1
Teen achhe sawaal: (1) Dohre number? `[5, 5, 3]` ka jawab 5 ya 3? (2) Doosra ho hi nahi, jaise `[5]` ya `[5, 5]`, to kya lautaun? (3) Numbers minus mein ho sakte hain, aur list kitni badi? Pehla sawaal sabse zaroori hai, code usi se badalta hai.
### Q2.2
```python
from jaanch import jaancho

def dheema(a):
    alag = sorted(set(a))
    return alag[-2] if len(alag) > 1 else None

def tez(a):
    pehla = doosra = None
    for x in a:
        if x == pehla or x == doosra:
            continue
        if pehla is None or x > pehla:
            pehla, doosra = x, pehla
        elif doosra is None or x > doosra:
            doosra = x
    return doosra

print(tez([4, 9, 2, 9, 7]), tez([5, 5]), tez([-3, -8]))
jaancho(tez, dheema,
        lambda r: ([r.randint(-4, 4) for _ in range(r.randint(0, 6))],))
```
Sort O(n log n), ek chakkar O(n) time aur O(1) space.
### Q2.3
(a) Dono khaali; ek khaali; sab dohre; ek list doosri se bahut lambi. (b) Khaali text; ek hi shabd; do shabd barabar lambe (kaunsa doon?); beech mein kai space. (c) 0; ek ank; minus number; bahut bada number.
### Q2.4
```python fail
from jaanch import jaancho

def sabse_bada(a):
    best = 0
    for x in a:
        best = max(best, x)
    return best

jaancho(sabse_bada, max,
        lambda r: ([r.randint(-5, 5) for _ in range(r.randint(1, 3))],))
```
Jab sab number minus mein hon, 0 jeet jata hai jo list mein hai hi nahi. Sudhaar: `best = a[0]`, aur khaali list ka faisla alag se. Random jaanch mein minus number dena mat bhoolo, warna yeh bug chhup jata.
### Q2.5
```python
from jaanch import jaancho

def tez(daam):
    return sum(max(0, b - a) for a, b in zip(daam, daam[1:]))

def dheema(daam, i=0, khareeda=None):
    if i == len(daam):
        return 0
    best = dheema(daam, i + 1, khareeda)             # kuch mat karo
    if khareeda is None:
        return max(best, dheema(daam, i + 1, daam[i]))
    return max(best, daam[i] - khareeda + dheema(daam, i + 1))

print(tez([7, 1, 5, 3, 6, 4]))
jaancho(tez, dheema,
        lambda r: ([r.randint(0, 9) for _ in range(r.randint(0, 8))],))
```
1 se 5 ka chadhaav, aur 3 se 6 ka. Lamba chadhaav (1, 3, 6) bhi chhote chadhaavon ka jod hai (2 + 3 = 5), isliye har roz ki badhat jod lo, girawat chhod do.
### Q3.1
```python
class MeriList:
    def __init__(self, cheezein):
        self.dabba = list(cheezein) + [None] * 2
        self.n = len(self.dabba) - 2

    def pop(self, i):
        if not 0 <= i < self.n:
            raise IndexError(i)
        x = self.dabba[i]
        for j in range(i, self.n - 1):       # aage se khiskao
            self.dabba[j] = self.dabba[j + 1]
        self.n -= 1
        self.dabba[self.n] = None
        return x

a = MeriList("ABCD")
print(a.pop(1), a.dabba)
print(a.pop(2), a.dabba)
```
Ant wala `pop` O(1), beech wala O(n). Khaali khaana `None` karna zaroori hai, warna hatai hui cheez memory mein atki rehti hai (memory leak).
### Q3.2
```python
from jaanch import jaancho

def ghumao(a, k):
    n = len(a)
    if n == 0:
        return a
    k %= n                       # k, n se bada ho sakta hai

    def ulta(i, j):
        while i < j:
            a[i], a[j] = a[j], a[i]
            i, j = i + 1, j - 1

    ulta(0, n - 1)
    ulta(0, k - 1)
    ulta(k, n - 1)
    return a

def dheema(a, k):
    for _ in range(k):
        if a:
            a.insert(0, a.pop())
    return a

print(ghumao([1, 2, 3, 4, 5], 2))
jaancho(ghumao, dheema, lambda r: (
    list(range(r.randint(0, 7))), r.randint(0, 20)))
```
Poora ulta: 5 4 3 2 1. Pehle 2 ulta: 4 5. Baaki ulta: 1 2 3. Teen ulta, O(n) time, O(1) space.
### Q3.3
```python
from math import prod
from jaanch import jaancho

def baaki_guna(a):
    n = len(a)
    out = [1] * n
    for i in range(1, n):                # out[i] = baayein sab ka guna
        out[i] = out[i - 1] * a[i - 1]
    daayein = 1
    for i in range(n - 1, -1, -1):
        out[i] *= daayein
        daayein *= a[i]
    return out

print(baaki_guna([2, 3, 4]), baaki_guna([2, 0, 4]))
jaancho(baaki_guna,
        lambda a: [prod(a[:i] + a[i + 1:]) for i in range(len(a))],
        lambda r: ([r.randint(-3, 3) for _ in range(r.randint(0, 6))],))
```
Prefix sum wala idea, jod ki jagah guna, aur dono taraf se. Bhaag wala tareeka 0 aate hi toot jata.
### Q3.4
```python
from jaanch import jaancho

def kadane_jagah(a):
    yahan, shuru = a[0], 0
    best, jagah = a[0], (0, 0)
    for i in range(1, len(a)):
        if yahan < 0:                    # purana daur bojh hai
            yahan, shuru = a[i], i
        else:
            yahan += a[i]
        if yahan > best:
            best, jagah = yahan, (shuru, i)
    return best, jagah

def tez(a):
    best, (i, j) = kadane_jagah(a)
    assert sum(a[i:j + 1]) == best       # jagah bhi sahi hai
    return best

def dheema(a):
    n = len(a)
    return max(sum(a[i:j]) for i in range(n) for j in range(i + 1, n + 1))

print(kadane_jagah([3, -5, 4, -1, 6, -9, 2]))
jaancho(tez, dheema,
        lambda r: ([r.randint(-9, 9) for _ in range(r.randint(1, 9))],))
```
Barabar jod ke kai tukde ho sakte hain, isliye jaanch mein jagah nahi, jod milaya.
### Q3.5
```python
from itertools import accumulate
from jaanch import jaancho

def tukde(a, k):
    p = list(accumulate(a, initial=0))
    return sum(p[j] - p[i] == k
               for i in range(len(p)) for j in range(i + 1, len(p)))

def dheema(a, k):
    return sum(sum(a[i:j]) == k for i in range(len(a))
               for j in range(i + 1, len(a) + 1))

print(tukde([1, 2, -1, 2, 1], 3))
jaancho(tukde, dheema, lambda r: (
    [r.randint(-3, 3) for _ in range(r.randint(0, 8))], r.randint(-3, 5)))
```
`dheema` O(n³) hai (sum khud loop hai), prefix se O(n²). Chapter 5 mein dict ise O(n) karta hai.
### Q4.1
```python
def ulta_vaakya(s):
    return " ".join(reversed(s.split()))

print(repr(ulta_vaakya("main ghar  gaya")), repr(ulta_vaakya("  ")))
```
`split()` bina argument ke saare extra space kha jata hai. O(n) time aur space.
### Q4.2
```python
from itertools import groupby
from jaanch import jaancho

def chhota(s):
    tukde, i = [], 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]:
            j += 1
        tukde.append(s[i] + (str(j - i) if j - i > 1 else ""))
        i = j
    return "".join(tukde)

def library(s):
    out = [(c, len(list(g))) for c, g in groupby(s)]
    return "".join(c + (str(n) if n > 1 else "") for c, n in out)

print(chhota("aaabcc"), chhota("abc"))
jaancho(chhota, library,
        lambda r: ("".join(r.choices("ab", k=r.randint(0, 9))),))
```
Do loop hain par O(n): `j` jahan ruka, `i` wahin se shuru. Har akshar do baar se zyada nahi dekha jata.
### Q4.3
```python
from jaanch import jaancho
import os

def saanjha(shabd):
    if not shabd:
        return ""
    chhota, bada = min(shabd), max(shabd)      # ABC kram ke kinare
    for i, c in enumerate(chhota):
        if c != bada[i]:
            return chhota[:i]
    return chhota

print(saanjha(["mithai", "mithu", "mitti"]))
jaancho(saanjha, os.path.commonprefix, lambda r: (
    ["".join(r.choices("ab", k=r.randint(0, 5)))
     for _ in range(r.randint(0, 4))],))
```
ABC kram mein sabse pehla aur sabse aakhri shabd jitna milte hain, beech wale bhi utna milenge hi.
### Q4.4
```python
from jaanch import jaancho

def ghuma(a, b):
    return len(a) == len(b) and b in a + a

print(ghuma("tiffin", "fintif"), ghuma("tiffin", "finfit"))
jaancho(ghuma,
        lambda a, b: a == b or any(a[i:] + a[:i] == b
                                   for i in range(len(a))),
        lambda r: ("".join(r.choices("ab", k=r.randint(0, 5))),
                   "".join(r.choices("ab", k=r.randint(0, 5)))))
```
`a + a` mein har ghumav chhupa hai: "tif**fintif**fin". Lambai ki jaanch na ho to "tif" bhi pass ho jata.
### Q4.5
```python
from jaanch import jaancho

def lamba_palindrome(s):
    best = ""
    for beech in range(len(s)):
        for i, j in ((beech, beech), (beech, beech + 1)):  # odd, even
            while i >= 0 and j < len(s) and s[i] == s[j]:
                i, j = i - 1, j + 1
            if j - i - 1 > len(best):
                best = s[i + 1:j]
    return best

def tez(s):
    p = lamba_palindrome(s)
    assert p == p[::-1] and p in s
    return len(p)

def dheema(s):
    return max((j - i for i in range(len(s))
                for j in range(i + 1, len(s) + 1)
                if s[i:j] == s[i:j][::-1]), default=0)

print(lamba_palindrome("banarasi"), lamba_palindrome("abba"))
jaancho(tez, dheema,
        lambda r: ("".join(r.choices("abc", k=r.randint(0, 9))),))
```
Har beech se bahar ki taraf phailo. 2n beech, har ek par O(n), kul O(n²). Brute force O(n³) hai. "abba" ka beech do akshar ke darmiyaan hai, isliye do shuruaat.
### Q5.1
```python
from collections import Counter

class ChhotaMap:
    def __init__(self):
        self.khaane = [[] for _ in range(8)]
        self.n = 0

    def _khaana(self, key):
        return self.khaane[sum(map(ord, key)) % 8]

    def put(self, key, value):
        self.hatao(key)
        self._khaana(key).append((key, value))
        self.n += 1

    def hatao(self, key):
        khaana = self._khaana(key)
        for i, (k, _) in enumerate(khaana):
            if k == key:
                khaana[i] = khaana[-1]     # aakhri ko yahan lao
                khaana.pop()
                self.n -= 1
                return True
        return False

m = ChhotaMap()
m.put("raat", 1)
m.put("taar", 2)                          # wahi khaana
print(m.hatao("raat"), m.hatao("raat"), m.n, m._khaana("taar"))
```
Khaane ke andar kram se matlab nahi, isliye aakhri cheez ko khaali jagah par la diya, kuch khiskana nahi pada. `MeraMap` mein bhi yahi tareeka chalega, bas khaana `self.khaane[self._hash(key)]` se lo.
### Q5.2
```python
from jaanch import jaancho

def lagataar(a):
    s, best = set(a), 0
    for x in s:
        if x - 1 not in s:              # sirf silsile ka pehla
            y = x
            while y in s:
                y += 1
            best = max(best, y - x)
    return best

def dheema(a):
    best = 0
    for x in a:
        k = 0
        while x + k in a:
            k += 1
        best = max(best, k)
    return best

print(lagataar([10, 4, 2, 3, 11, 1]))
jaancho(lagataar, dheema,
        lambda r: ([r.randint(0, 12) for _ in range(r.randint(0, 9))],))
```
`if x - 1 not in s` hi raaz hai. `while` sirf silsile ke pehle number se chalta hai, isliye har number kul do baar dikhta hai: O(n). Sort se O(n log n) hota.
### Q5.3
```python
def hatao_dohre(a):
    dekhe, out = set(), []
    for x in a:
        if x not in dekhe:
            dekhe.add(x)
            out.append(x)
    return out

a = [3, 1, 3, 2, 1]
print(hatao_dohre(a), list(dict.fromkeys(a)))
```
`list(set(a))` kram ka vaada nahi karta. `dict.fromkeys` kram rakhta hai, kaam par yahi ek line kaafi hai.
### Q5.4
```python
from jaanch import jaancho

def same_dhaancha(a, b):
    if len(a) != len(b):
        return False
    aage, peeche = {}, {}
    for x, y in zip(a, b):
        if aage.setdefault(x, y) != y or peeche.setdefault(y, x) != x:
            return False
    return True

for a, b in [("mama", "papa"), ("mama", "didi"), ("mama", "mami")]:
    print(a, b, same_dhaancha(a, b))
jaancho(same_dhaancha,
        lambda a, b: [a.index(c) for c in a] == [b.index(c) for c in b],
        lambda r: ("".join(r.choices("abc", k=4)),
                   "".join(r.choices("abc", k=4))))
```
Do map chahiye. Sirf `aage` hota to "ab" aur "cc" pass ho jate: a se c, b se bhi c.
### Q5.5
```python
def banao_map(hash_fn, n=200, khaane=512):
    m = [[] for _ in range(khaane)]
    for i in range(n):
        k = f"naam{i}"
        m[hash_fn(k) % khaane].append(k)
    return m

def tulna(m, hash_fn, key):
    return m[hash_fn(key) % len(m)].index(key) + 1

def achha(s):
    h = 0
    for c in s:
        h = h * 31 + ord(c)
    return h

for naam, f in (("hamesha 0", lambda s: 0), ("achha", achha)):
    print(f"{naam:<10} tulna:", tulna(banao_map(f), f, "naam199"))
```
Kharab hash ne map ko lambi list bana diya: O(n). Dabba wahi, kharab hash ne sab bigaad diya.
### R1.1
n doguna, kaam 4 guna: O(n²).
### R1.2
O(n x m), kyunki list mein `in` ek chhupa loop hai. `b = set(b)` pehle ek baar karo, phir O(n + m).
### R1.3
O(1): **har** baar sasta. Amortized O(1): average sasta, par kabhi ek baar O(n). Jahan har ek kaam ka samay pakka chahiye, jaise game ka har frame ya live trading, wahan woh ek mehnga append chubh sakta hai. Ilaaj: pehle se jagah bana lo.
### R1.4
Khaane barabar size ke aur lagataar hain, isliye pata = shuru + i x size, ek hisaab. Beech mein daalne par baad wale sab ko ek khaana khiskana padta hai.
### R1.5
Apne shabdon mein dohrao aur sawaal poocho (dohre? khaali? n kitna bada?), ek example haath se hal karo, brute force aur uska Big-O bolo. Code iske baad.
### R1.6
```python
from collections import Counter

def akela(a):
    return next(x for x, k in Counter(a).items() if k == 1)

print(akela([4, 7, 4, 9, 7]))
```
O(n) time, O(n) space. Chapter 11 mein XOR se O(1) space ho jayega.
### R1.7
```python
from jaanch import jaancho

def barabar(a):
    pehla = {0: -1}               # jod -> sabse pehla index
    jod = best = 0
    for i, x in enumerate(a):
        jod += 1 if x else -1     # 0 ko -1 maano
        if jod in pehla:
            best = max(best, i - pehla[jod])
        else:
            pehla[jod] = i
    return best

def dheema(a):
    n = len(a)
    return max((j - i for i in range(n) for j in range(i, n + 1)
                if 2 * sum(a[i:j]) == j - i), default=0)

print(barabar([0, 1, 1, 1, 0, 0, 1]))
jaancho(barabar, dheema,
        lambda r: ([r.randint(0, 1) for _ in range(r.randint(0, 10))],))
```
0 ko -1 maante hi sawaal "jod 0 wala sabse lamba tukda" ban gaya. Sirf **pehla** index rakha, kyunki sabse lamba chahiye.
### R1.8
Khaane mein key bhi rakhi hoti hai, sirf value nahi. Khaane tak hash le jata hai, phir `==` se sahi key milayi jaati hai. Isliye key ka hash aur `==` dono sahi hone chahiye.
### P1
```python
from collections import Counter

class Ginti:
    def __init__(self):
        self.khaane = [[] for _ in range(8)]
        self.n = 0

    def _hash(self, key):                    # O(shabd ki lambai)
        h = 0
        for c in key:
            h = h * 31 + ord(c)
        return h % len(self.khaane)

    def jodo(self, key, kitne=1):            # average O(1)
        khaana = self.khaane[self._hash(key)]
        for jodi in khaana:
            if jodi[0] == key:
                jodi[1] += kitne
                return
        khaana.append([key, kitne])
        self.n += 1
        if self.n > 0.75 * len(self.khaane):
            sab = list(self.items())
            self.khaane = [[] for _ in range(2 * len(self.khaane))]
            self.n = 0
            for k, v in sab:
                self.jodo(k, v)

    def items(self):                         # O(n)
        for khaana in self.khaane:
            for k, v in khaana:
                yield k, v

def shabd_nikaalo(text):                     # O(text)
    saaf = "".join(c.lower() if c.isalnum() else " " for c in text)
    return saaf.split()

def sabse_zyada(g, k):                       # O(n log n)
    return sorted(g.items(), key=lambda kv: (-kv[1], kv[0]))[:k]

def anagram_dher(g):
    dher = {}
    for shabd, _ in g.items():
        dher.setdefault("".join(sorted(shabd)), []).append(shabd)
    return sorted(sorted(d) for d in dher.values() if len(d) > 1)

def chart(shabd):
    ginti = Counter(map(len, shabd))
    for lambai in sorted(ginti):
        print(f"  {lambai} | " + "#" * ginti[lambai])

text = """Raat mein taar par taal baji. Lata boli: taal suno!
Taal par lata naachi, aur raat bhar taar hile."""
shabd = shabd_nikaalo(text)
g = Ginti()
for w in shabd:
    g.jodo(w)

print(f"shabd: {len(shabd)}, alag: {g.n}")
print("sabse zyada:", ", ".join(f"{k} ({v})" for k, v in sabse_zyada(g, 3)))
print("anagram:", *anagram_dher(g))
print("lambai:")
chart(shabd)
print(f"load factor {g.n / len(g.khaane):.2f}")
assert dict(g.items()) == Counter(shabd)
print("Counter se milaya: sahi")

def top_k(jodiyan, k):                       # extra: O(n x k)
    top = []
    for w, v in jodiyan:
        top.append((-v, w))
        top.sort()
        del top[k:]                          # k se zyada mat rakho
    return [(w, -v) for v, w in top]

assert top_k(g.items(), 3) == sabse_zyada(g, 3)
print("bina poore sort ke top 3 bhi same")
```
Sort key `(-ginti, shabd)`: zyada ginti pehle, barabar ho to ABC kram. Extra mein `top` kabhi k + 1 se bada nahi hota, isliye 10 lakh shabd par bhi 4 cheezon ka hi sort hota hai.
