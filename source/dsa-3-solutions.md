### Q12.1
```python
def ulta(s):
    if len(s) <= 1:
        return s
    return ulta(s[1:]) + s[0]

print(ulta("mithai"))
```
n call hain, aur har call `s[1:]` ki copy banata hai: n + (n-1) + ... = O(n²). Copy ki jagah index bhejo to O(n). Kaam par `s[::-1]`.
### Q12.2
```python
from jaanch import jaancho

def ank_jod(n):
    if n < 10:
        return n
    return ank_jod(sum(int(c) for c in str(n)))

print(ank_jod(9875))
jaancho(ank_jod, lambda n: 0 if n == 0 else 1 + (n - 1) % 9,
        lambda r: (r.randrange(10**9),))
```
Yahan "dheema" ki jagah ganit ka seedha formula hai (digital root). Do alag raaste, ek jawab: yeh bhi achhi jaanch hai.
### Q12.3
```python
from jaanch import jaancho

calls = 0
def power(a, n):
    global calls
    calls += 1
    if n == 0:
        return 1
    aadha = power(a, n // 2)          # ek hi call, do baar kaam
    return aadha * aadha * (a if n % 2 else 1)

print(power(2, 100), "calls:", calls)
jaancho(power, pow, lambda r: (r.randint(-5, 5), r.randint(0, 40)))
```
8 calls. Agar `power(a, n//2) * power(a, n//2)` likhte to do call, aur faida khatam: phir O(n).
### Q12.4
```python
def du(naam, x, out, raasta=""):
    if isinstance(x, int):
        return x
    yahan = f"{raasta}/{naam}"
    kul = sum(du(k, v, out, yahan) for k, v in x.items())
    out[yahan] = kul
    return kul

ghar = {"photo": {"mela.jpg": 300, "purani": {"dadi.jpg": 120}},
        "khaali": {}, "note.txt": 5}
out = {}
du("ghar", ghar, out)
for k in sorted(out):
    print(f"{out[k]:>5}  {k}")
```
Pehle bachche, phir khud: folder ka size tab tak nahi pata jab tak andar sab na gin lo. Ped mein ise **postorder** kehte hain (Chapter 18).
### Q12.5
```python
def seedhi(a):
    out = []
    for x in a:
        if isinstance(x, list):
            out += seedhi(x)
        else:
            out.append(x)
    return out

def seedhi_stack(a):
    out, stack = [], [a]
    while stack:
        x = stack.pop()
        if isinstance(x, list):
            stack.extend(reversed(x))   # pehla upar rahe
        else:
            out.append(x)
    return out

a = [1, [2, [3, 4]], 5, []]
print(seedhi(a), seedhi_stack(a))

import random
def banao(r, g):
    return [r.randint(0, 9) if g == 0 or r.random() < 0.5
            else banao(r, g - 1) for _ in range(r.randint(0, 3))]

r = random.Random(1)
for _ in range(500):
    a = banao(r, 4)
    saaf = [int(c) for c in str(a) if c.isdigit()]
    assert seedhi(a) == seedhi_stack(a) == saaf
print("500 random, sab sahi")
```
`reversed` ke bina kram ulta ho jata, kyunki stack aakhri wala pehle deta hai.
### Q13.1
```python
a = [5, 2, 4, 1]
for i in range(1, len(a)):
    x, j = a[i], i
    while j > 0 and a[j - 1] > x:
        a[j] = a[j - 1]
        j -= 1
    a[j] = x
    print(f"{x} ghusaya:", a[:i + 1], "|", a[i + 1:])
```
### Q13.2
```python
import random
from bisect import bisect_right

class G:
    tulna = 0
    def __init__(self, v): self.v = v
    def __lt__(self, o):
        G.tulna += 1
        return self.v < o.v

def seedha(a):
    khiske = 0
    for i in range(1, len(a)):
        x, j = a[i], i
        while j > 0 and x < a[j - 1]:
            a[j] = a[j - 1]
            j, khiske = j - 1, khiske + 1
        a[j] = x
    return khiske

def binary(a):
    khiske = 0
    for i in range(1, len(a)):
        x = a[i]
        j = bisect_right(a, x, 0, i)
        a[j + 1:i + 1] = a[j:i]
        khiske += i - j
        a[j] = x
    return khiske

for f in (seedha, binary):
    G.tulna = 0
    a = [G(v) for v in random.Random(1).sample(range(500), 500)]
    k = f(a)
    assert [g.v for g in a] == list(range(500))
    print(f"{f.__name__:<7} tulna {G.tulna:>6}  khiske {k}")
```
Tulna bahut ghati, par khiskana utna hi. Isliye kul abhi bhi O(n²). `bisect_right` liya, taaki stable rahe.
### Q13.3
```python
import random

def kadam(a):
    k = 0
    for i in range(1, len(a)):
        x, j = a[i], i
        while j > 0 and a[j - 1] > x:
            a[j] = a[j - 1]
            j, k = j - 1, k + 1
        a[j] = x
    return k

r = random.Random(1)
for n in (500, 1000, 2000):
    a = []
    for i in range(0, n, 4):               # 4-4 ke jhund phente
        a += r.sample(range(i, i + 4), 4)
    print(n, "khiske:", kadam(a))
```
Har cheez zyada se zyada kuch kadam khiskti hai, isliye O(n x k). k chhota to lagbhag O(n). Heap se O(n log k) bhi hota hai (Chapter 20).
### Q13.4
```python
from jaanch import jaancho

def stable_selection(a):
    for i in range(len(a)):
        c = min(range(i, len(a)), key=lambda j: a[j][0])
        a.insert(i, a.pop(c))         # badlo mat, khiskao
    return a

print(stable_selection([(80, "Aman"), (80, "Dev"), (60, "Riya")]))
jaancho(stable_selection, lambda a: sorted(a, key=lambda x: x[0]),
        lambda r: ([(r.randint(0, 3), i) for i in range(8)],))
```
Adla-badli ki jagah khiskaya. Ab har chakkar mein O(n) khiskana bhi, par kul O(n²) hi raha. Jo faida tha (kam likhna), woh gaya.
### Q13.5
```python
c = [("Zoya", 80), ("Riya", 60), ("Aman", 80), ("Dev", 95)]

ek = sorted(c, key=lambda x: (-x[1], x[0]))

do = sorted(c)                                    # pehle naam
do.sort(key=lambda x: x[1], reverse=True)         # phir marks

print([n for n, _ in ek])
assert ek == do
```
`reverse=True` bhi stable rehta hai: barabar walon ka kram nahi palatta. Doosra tareeka tab kaam aata hai jab key par minus na lag sake (text).
### Q14.1
```python
from jaanch import jaancho

def ulti_jodi(a):
    if len(a) <= 1:
        return a, 0
    m = len(a) // 2
    (x, p), (y, q) = ulti_jodi(a[:m]), ulti_jodi(a[m:])
    out, i, k = [], 0, p + q
    for v in y:
        while i < len(x) and x[i] <= v:
            out.append(x[i])
            i += 1
        k += len(x) - i          # x ke bache hue sab v se bade
        out.append(v)
    return out + x[i:], k

def tez(a):
    return ulti_jodi(a)[1]

print(tez([4, 3, 2, 1]), tez([3, 1, 2]))
jaancho(tez, lambda a: sum(
        a[i] > a[j] for j in range(len(a)) for i in range(j)),
        lambda r: ([r.randint(0, 9) for _ in range(r.randint(0, 12))],))
```
Milate waqt daayein ka `v` nikla to baayein ke bache hue sab ke saath ulti jodi bani. Ek saath gin liye.
### Q14.2
```python
import random
from jaanch import jaancho

class G:                                 # tulna ginne wala
    ginti = 0
    def __init__(self, v): self.v = v
    def __lt__(self, o):
        G.ginti += 1
        return self.v < o.v

def quick_random(a):                     # chapter wala, chhota roop
    if len(a) <= 1:
        return a
    a = a[:]
    p = a.pop(random.Random(len(a)).randrange(len(a)))
    chhota, baaki = [], []
    for x in a:
        (chhota if x < p else baaki).append(x)
    return quick_random(chhota) + [p] + quick_random(baaki)

def quick3(a):
    a, r_ = a[:], random.Random(1)
    kaam = [(0, len(a) - 1)]
    while kaam:
        l, r = kaam.pop()
        if l >= r:
            continue
        p = a[r_.randint(l, r)]
        chhota, i, bada = l, l, r
        while i <= bada:
            if a[i] < p:
                a[chhota], a[i] = a[i], a[chhota]
                chhota, i = chhota + 1, i + 1
            elif p < a[i]:
                a[bada], a[i] = a[i], a[bada]
                bada -= 1
            else:
                i += 1
        kaam += [(l, chhota - 1), (bada + 1, r)]
    return a

for f in (quick_random, quick3):
    G.ginti = 0
    f([G(7) for _ in range(900)])
    print(f"{f.__name__:<13} 900 barabar:", G.ginti)
jaancho(quick3, sorted, lambda r: (
    [r.randint(0, 5) for _ in range(r.randint(0, 12))],))
```
Sab barabar hon to `a[i] < pivot` kabhi sach nahi, har baar sirf ek number hata: 899 + 898 + ... (900 isliye ki recursive roop 1000 gehraai par gir jata, yeh khud ek sabak hai.) Teen hisson mein barabar wale ek saath kaam se bahar: O(n).
### Q14.3
```python
from jaanch import jaancho

def cyclic(a):                     # 1..n, sab ek baar
    i = 0
    while i < len(a):
        ghar = a[i] - 1
        if a[i] != a[ghar]:
            a[i], a[ghar] = a[ghar], a[i]
        else:
            i += 1
    return a

def banao(r):
    a = list(range(1, r.randint(1, 10)))
    r.shuffle(a)
    return (a,)

print(cyclic([3, 1, 5, 4, 2]))
jaancho(cyclic, sorted, banao)
```
Har adla-badli ek number ko uske pakke ghar bhejti hai, isliye zyada se zyada n - 1 adla-badli. O(n), jagah O(1).
### Q14.4
```python
v = ["1.10", "1.9", "1.2.1"]
print("text ki tarah:", sorted(v))
print("sahi:", sorted(v, key=lambda s: [int(x) for x in s.split(".")]))
```
Text mein "1.10" "1.9" se pehle aata hai, kyunki "1" "9" se chhota hai. Release script ka asli bug.
### Q14.5
```python
from jaanch import jaancho

def takrao(slot):
    slot = sorted(slot)
    return any(a[1] > b[0] for a, b in zip(slot, slot[1:]))

def dheema(slot):
    return any(a[0] < b[1] and b[0] < a[1]
               for i, a in enumerate(slot) for b in slot[:i])

def banao(r):
    s = [r.randint(0, 20) for _ in range(r.randint(0, 5))]
    return ([(x, x + r.randint(1, 4)) for x in s],)

print(takrao([(9, 10), (10, 11)]), takrao([(9, 11), (10, 12)]))
jaancho(takrao, dheema, banao)
```
Shuru se sort ke baad takrao hai to kisi **padosi** jodi mein zaroor dikhega.
### Q15.1
```python
from bs import pehla_haan
from jaanch import jaancho

def kitni_baar(a, x):
    n = len(a)
    return (pehla_haan(0, n, lambda i: a[i] > x)
            - pehla_haan(0, n, lambda i: a[i] >= x))

print(kitni_baar([1, 3, 5, 7, 7, 9], 7))
jaancho(kitni_baar, lambda a, x: a.count(x), lambda r: (
    sorted(r.randint(0, 5) for _ in range(r.randint(0, 9))),
    r.randint(0, 6)))
```
Upper minus lower. Ek jagah dhoondh kar dono taraf ek-ek chalna O(n) ban jata hai jab sab barabar hon.
### Q15.2
```python
from math import isqrt
from bs import pehla_haan
from jaanch import jaancho

def jad(n):
    return pehla_haan(0, n + 2, lambda x: x * x > n) - 1

print(jad(17), jad(10**18))
jaancho(jad, isqrt, lambda r: (r.randrange(10**r.randint(1, 18)),))
```
"Pehla x jiska square n se bada" nikaalo, ek ghatao. `math.sqrt` float hai, bade numbers par galat ho sakta hai.
### Q15.3
```python
from bs import pehla_haan
from jaanch import jaancho

def sabse_chhota(a):
    return a[pehla_haan(0, len(a), lambda i: a[i] <= a[-1])]

def banao(r):
    a = sorted(r.sample(range(30), r.randint(1, 9)))
    k = r.randint(0, 9)
    return (a[k:] + a[:k],)

print(sabse_chhota([30, 40, 50, 10, 20]))
jaancho(sabse_chhota, min, banao)
```
"Kya yeh aakhri number se chhota ya barabar hai?" N N N H H. Template wahi, sirf sawaal badla.
### Q15.4
```python
from bs import pehla_haan
from jaanch import jaancho

def ghante(dher, k):
    return sum((d + k - 1) // k for d in dher)

def kam_k(dher, h):
    return pehla_haan(1, max(dher), lambda k: ghante(dher, k) <= h)

print(kam_k([3, 6, 7, 11], 8))

def banao(r):
    dher = [r.randint(1, 15) for _ in range(r.randint(1, 6))]
    return dher, r.randint(len(dher), 20)

jaancho(kam_k, lambda d, h: next(
        k for k in range(1, max(d) + 1) if ghante(d, k) <= h), banao)
```
`(d + k - 1) // k` upar wala bhaag hai (ceil), bina float ke. h kam se kam dher ki ginti hona chahiye, warna hal hai hi nahi.
### Q15.5
```python
from itertools import combinations
from bs import pehla_haan
from jaanch import jaancho

def lag_gaye(jagah, d):                 # d doori par kitne jhande
    k, pichhla = 0, float("-inf")
    for x in jagah:
        if x - pichhla >= d:
            k, pichhla = k + 1, x
    return k

def doori(jagah, c):
    jagah = sorted(jagah)
    range_ = jagah[-1] - jagah[0] + 1
    return pehla_haan(1, range_, lambda d: lag_gaye(jagah, d) < c) - 1

print(doori([1, 2, 8, 4, 9], 3))

def banao(r):
    a = r.sample(range(25), r.randint(2, 7))
    return a, r.randint(2, len(a))

jaancho(doori, lambda a, c: max(
        min(y - x for x, y in zip(t, t[1:]))
        for t in combinations(sorted(a), c)), banao)
```
"Zyada se zyada" wale mein pehla **nahi** dhoondo aur ek ghatao. Jhande lagana greedy hai: jahan pehli baar lag sake, lagao.
### Q16.1
```python
from itertools import product

PAD = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl",
       "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}

def shabd(s):
    out = []

    def chalo(i, ab):
        if i == len(s):
            out.append(ab)
            return
        for c in PAD[s[i]]:
            chalo(i + 1, ab + c)

    if s:
        chalo(0, "")
    return out

print(shabd("23"))
assert shabd("279") == ["".join(p) for p in product("abc", "pqrs", "wxyz")]
```
`ab + c` nayi string hai, isliye wapas lene ki zaroorat nahi padi. Kul 4^n tak.
### Q16.2
```python
from itertools import product

def bracket(n):
    out = []

    def chalo(s, khule, band):
        if len(s) == 2 * n:
            out.append(s)
            return
        if khule < n:
            chalo(s + "(", khule + 1, band)
        if band < khule:                    # pruning
            chalo(s + ")", khule, band + 1)

    chalo("", 0, 0)
    return out

def theek(s):
    k = 0
    for c in s:
        k += 1 if c == "(" else -1
        if k < 0:
            return False
    return k == 0

print(bracket(3))
for n in range(6):
    sab = ["".join(p) for p in product("()", repeat=2 * n)]
    assert sorted(bracket(n)) == sorted(filter(theek, sab))
print([len(bracket(n)) for n in range(1, 9)])
```
Galat raaste bante hi nahi, isliye baad mein chhaantna nahi pada. Ginti Catalan numbers hai.
### Q16.3
```python
from itertools import combinations
from jaanch import jaancho

def subsets(a):
    a, out, ab = sorted(a), [], []

    def chalo(i):
        out.append(ab[:])
        for j in range(i, len(a)):
            if j > i and a[j] == a[j - 1]:
                continue              # isi manzil par dohra
            ab.append(a[j])
            chalo(j + 1)
            ab.pop()

    chalo(0)
    return sorted(out)

print(subsets([1, 2, 2]))
jaancho(subsets, lambda a: sorted(map(list, {
        c for k in range(len(a) + 1)
        for c in combinations(sorted(a), k)})),
        lambda r: ([r.randint(0, 3) for _ in range(r.randint(0, 6))],),
        baar=200)
```
`j > i` ka matlab: usi manzil par doosri baar wahi number mat lo. Neeche ki manzil par le sakte ho, isliye `[2, 2]` bana.
### Q16.4
```python
def hai(grid, shabd):
    R, C = len(grid), len(grid[0])

    def chalo(r, c, i):
        if not (0 <= r < R and 0 <= c < C) or grid[r][c] != shabd[i]:
            return False
        if i == len(shabd) - 1:
            return True
        grid[r][c] = "#"                       # yahan aa chuke
        mila = any(chalo(r + y, c + x, i + 1)
                   for y, x in ((0, 1), (1, 0), (0, -1), (-1, 0)))
        grid[r][c] = shabd[i]                  # wapas
        return mila

    return any(chalo(r, c, 0) for r in range(R) for c in range(C))

grid = [list("RIYA"), list("MATN"), list("LIAG")]
for s in ("RIYA", "MATAG", "TAYI", "YAY", "RIR"):
    print(f"{s:<6}", hai(grid, s))

import random
from itertools import permutations
r = random.Random(1)
for _ in range(150):
    g = [r.choices("AB", k=3) for _ in range(2)]
    s = "".join(r.choices("AB", k=r.randint(1, 5)))
    khaane = [(y, x) for y in range(2) for x in range(3)]
    sach = any(all(g[y][x] == c for (y, x), c in zip(p, s)) and all(
        abs(a - c) + abs(b - d) == 1 for (a, b), (c, d) in zip(p, p[1:]))
        for p in permutations(khaane, len(s)))
    assert hai(g, s) == sach
print("150 grid sahi")
```
`mila` pehle rakha, grid wapas theek ki, tab return. "RIR" nahi bana kyunki R ek hi baar hai. Worst O(khaane x 3^lambai).
### Q16.5
```python
from jaanch import jaancho

def kaato(s):
    out, ab = [], []

    def chalo(i):
        if i == len(s):
            out.append(ab[:])
            return
        for j in range(i + 1, len(s) + 1):
            t = s[i:j]
            if t == t[::-1]:
                ab.append(t)
                chalo(j)
                ab.pop()

    chalo(0)
    return sorted(out)

def dheema(s):                         # har jagah: kaato ya nahi
    out = []
    for m in range(1 << max(0, len(s) - 1)):
        tukde, t = [], s[:1]
        for i, c in enumerate(s[1:]):
            if m >> i & 1:
                tukde.append(t)
                t = ""
            t += c
        tukde += [t] if t else []
        if all(t == t[::-1] for t in tukde):
            out.append(tukde)
    return sorted(out)

print(kaato("aab"))
jaancho(kaato, dheema,
        lambda r: ("".join(r.choices("ab", k=r.randint(0, 8))),), baar=100)
```
### Q17.1
```python
from jaanch import jaancho

def jodo(slot, naya):
    s, e = naya
    pehle = [x for x in slot if x[1] < s]
    baad = [x for x in slot if x[0] > e]
    for a, b in slot[len(pehle):len(slot) - len(baad)]:
        s, e = min(s, a), max(e, b)
    return pehle + [(s, e)] + baad

def dheema(slot, naya):
    out = []
    for s, e in sorted(slot + [naya]):
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(e, out[-1][1]))
        else:
            out.append((s, e))
    return out

def banao(r):
    p = sorted(r.sample(range(25), 2 * r.randint(0, 5)))
    s = r.randint(0, 20)
    return list(zip(p[::2], p[1::2])), (s, s + r.randint(1, 6))

print(jodo([(1, 3), (6, 9), (12, 15)], (8, 13)))
jaancho(jodo, dheema, banao)
```
Teen hisse: poora pehle, takrata hua, poora baad. Sort ki zaroorat nahi, isliye O(n).
### Q17.2
```python
from itertools import combinations
from jaanch import jaancho

def hatao(show):
    khaali, rakhe = float("-inf"), 0
    for s, e in sorted(show, key=lambda x: x[1]):
        if s >= khaali:
            khaali, rakhe = e, rakhe + 1
    return len(show) - rakhe

def dheema(show):
    for k in range(len(show) + 1):
        for c in combinations(sorted(show), len(show) - k):
            if all(a[1] <= b[0] for a, b in zip(c, c[1:])):
                return k

def banao(r):
    s = [r.randint(0, 10) for _ in range(r.randint(0, 6))]
    return ([(x, x + r.randint(1, 4)) for x in s],)

print(hatao([(1, 2), (2, 3), (3, 4), (1, 3)]))
jaancho(hatao, dheema, banao)
```
Kul minus zyada se zyada rakhe hue. Wahi purana sawaal, ulta poocha hua.
### Q17.3
```python
from jaanch import jaancho

def pahunche(a):
    door = 0
    for i, k in enumerate(a):
        if i > door:
            return False
        door = max(door, i + k)
    return True

def dheema(a, i=0):
    return i >= len(a) - 1 or any(
        dheema(a, i + k) for k in range(1, a[i] + 1))

print(pahunche([2, 3, 1, 1, 4]), pahunche([3, 2, 1, 0, 4]))
jaancho(pahunche, dheema,
        lambda r: ([r.randint(0, 3) for _ in range(r.randint(1, 8))],))
```
Kahan se kooda, yaad rakhne ki zaroorat nahi. Bas "ab tak sabse door kahan tak ja sakta hoon".
### Q17.4
```python
from itertools import permutations
from jaanch import jaancho

def khush(bhookh, biscuit):
    bhookh, i = sorted(bhookh), 0
    for b in sorted(biscuit):
        if i < len(bhookh) and b >= bhookh[i]:
            i += 1
    return i

def dheema(bhookh, biscuit):
    n = max(len(bhookh), len(biscuit))
    b = biscuit + [0] * (n - len(biscuit))
    return max(sum(y >= x for x, y in zip(bhookh, p))
               for p in permutations(b))

print(khush([1, 2, 3], [1, 1]), khush([1, 2], [1, 2, 3]))
jaancho(khush, dheema, lambda r: (
    [r.randint(1, 6) for _ in range(r.randint(0, 5))],
    [r.randint(1, 6) for _ in range(r.randint(0, 5))]), baar=200)
```
Sabse chhoti bhookh ko sabse chhota kaafi biscuit. Bada biscuit bade ke liye bachao.
### Q17.5
```python
from jaanch import jaancho

def khaali(a, b, k, shuru=9, ant=18):
    out, tab_se = [], shuru
    for s, e in sorted(a + b) + [(ant, ant)]:
        if s - tab_se >= k:
            out.append((tab_se, s))
        tab_se = max(tab_se, e)
    return out

def dheema(a, b, k):
    free = [all(not s <= t < e for s, e in a + b) for t in range(9, 18)]
    out, t = [], 0
    while t < 9:
        u = t
        while u < 9 and free[u]:
            u += 1
        if u - t >= k:
            out.append((t + 9, u + 9))
        t = u + 1
    return out

def banao(r):
    def slot():
        s = [r.randint(9, 16) for _ in range(r.randint(0, 3))]
        return [(x, x + r.randint(1, 18 - x)) for x in s]
    return slot(), slot(), r.randint(1, 3)

print(khaali([(9, 10), (12, 14)], [(11, 13)], 1))
jaancho(khaali, dheema, banao)
```
Dono ki list ek kar do, takrao apne aap sambhal jata hai. Ant mein nakli `(18, 18)` daala taaki din ka aakhri khaali hissa na chhoote. Calendar app ka "find a time" button yahi hai.
### R3.1
Call stack se. Har adhoora call apne variables ke saath memory mein baitha rehta hai. Gehraai n to space O(n).
### R3.2
(a) insertion (b) counting, 101 dabbe (c) merge ya Timsort, yaani `sorted` (d) external merge sort: tukde RAM mein sort karke file par, phir sab milao.
### R3.3
Jab pivot har baar sabse chhota ya bada nikle: sorted list par pehla pivot, ya sab number barabar. Bachao: random pivot, aur teen hisson wala partition.
### R3.4
Nahi. `H` ke baad `N` aa gaya, to beech dekh kar aadha hatana galat ho sakta hai. Jawab ek hi baar N se H hona chahiye.
### R3.5
Sab jagah ek hi list ka pata jayega. Ant mein woh khaali ho chuki hogi, to `[[], [], []...]` dikhega.
### R3.6
```python
from jaanch import jaancho

def hai(m, x):
    C = len(m[0])
    l, r = 0, len(m) * C
    while l < r:
        k = (l + r) // 2
        if m[k // C][k % C] >= x:
            r = k
        else:
            l = k + 1
    return l < len(m) * C and m[l // C][l % C] == x

def banao(r):
    R, C = r.randint(1, 4), r.randint(1, 4)
    a = sorted(r.sample(range(30), R * C))
    return [a[i:i + C] for i in range(0, R * C, C)], r.randint(0, 30)

print(hai([[1, 3, 5], [7, 9, 11]], 9), hai([[1, 3, 5], [7, 9, 11]], 8))
jaancho(hai, lambda m, x: any(x in row for row in m), banao)
```
Matrix ko ek lambi sorted list maano: index k, row `k // C`, column `k % C`.
### R3.7
```python
import heapq
from itertools import permutations
from jaanch import jaancho

def kaam(jobs):
    samay, liye = 0, []                    # max-heap (minus karke)
    for din, had in sorted(jobs, key=lambda x: x[1]):
        samay += din
        heapq.heappush(liye, -din)
        if samay > had:                    # sabse lamba kaam chhodo
            samay += heapq.heappop(liye)
    return len(liye)

def dheema(jobs):
    best = 0
    for p in permutations(jobs):
        t = k = 0
        for din, had in p:
            if t + din <= had:
                t, k = t + din, k + 1
        best = max(best, k)
    return best

print(kaam([(3, 5), (4, 6), (2, 7), (5, 20)]))
jaancho(kaam, dheema, lambda r: (
    [(r.randint(1, 5), r.randint(1, 12))
     for _ in range(r.randint(0, 5))],), baar=200)
```
Deadline ke kram mein lo. Der hui to ab tak ka sabse lamba kaam chhodo: ginti utni hi rahi, samay sabse zyada bacha. `heapq` Chapter 20 mein; tab tak list mein se `max` nikaal sakte ho.
### R3.8
Sahi: adla-badli wali daleel do, yaani kisi bhi achhe jawab mein apna lalchi kadam daal kar dikhao ki woh kharab nahi hua. Saath mein brute force se random jaanch. Galat: ek hi ulta example kaafi hai, jaise sikke 1, 5, 7 aur 10 rupaye.
### P3
```python file=mela.py
from bisect import bisect_right
from collections import namedtuple

Show = namedtuple("Show", "shuru ant naam")

def kitne_stage(shows):                         # O(n log n)
    ghatna = sorted([(s.shuru, 1) for s in shows]
                    + [(s.ant, -1) for s in shows])
    abhi = best = 0
    for _, d in ghatna:
        abhi += d
        best = max(best, abhi)
    return best

def baanto(shows):                              # O(n x stage)
    stage = []
    for s in sorted(shows):
        for st in stage:
            if st[-1].ant <= s.shuru:
                st.append(s)
                break
        else:
            stage.append([s])
    return stage

def ek_stage(shows):                            # O(n log n)
    out = []
    for s in sorted(shows, key=lambda s: s.ant):
        if not out or s.shuru >= out[-1].ant:
            out.append(s)
    return out

class Abhi:
    def __init__(self, shows):
        self.shows = sorted(shows)
        self.shuru = [s.shuru for s in self.shows]

    def kya(self, t):
        k = bisect_right(self.shuru, t)         # baaki shuru hi nahi hue
        return sorted(s.naam for s in self.shows[:k] if s.ant > t)

def takrate(a, b):
    return a.shuru < b.ant and b.shuru < a.ant

def judge(shows, pasand, had):
    """pasand: judge -> show ke naam. Plan (dict) ya None."""
    liye = {j: [] for j in pasand}

    def options(s):
        return [j for j in pasand if s.naam in pasand[j]
                and len(liye[j]) < had
                and not any(takrate(s, x) for x in liye[j])]

    def chalo(baaki):
        if not baaki:
            return True
        s = min(baaki, key=lambda s: len(options(s)))
        for j in options(s):
            liye[j].append(s)
            if chalo([x for x in baaki if x is not s]):
                return True
            liye[j].pop()
        return False

    if not chalo(list(shows)):
        return None
    return {s.naam: j for j in liye for s in liye[j]}
```
```python
import random
from itertools import combinations, product
from mela import (Abhi, Show, baanto, ek_stage, judge, kitne_stage,
                  takrate)

mela = [Show(9, 10, "Kathak"), Show(9, 12, "Natak"),
        Show(10, 12, "Jaadu"), Show(11, 13, "Kavita"),
        Show(12, 14, "Gaana"), Show(13, 15, "Kushti")]
print(f"shows: {len(mela)}, stage chahiye: {kitne_stage(mela)}")
for i, st in enumerate(baanto(mela), 1):
    print(f"stage {i}:", " | ".join(
        f"{s.naam} {s.shuru}-{s.ant}" for s in st))
print("ek hi stage ho to:", [s.naam for s in ek_stage(mela)])
print("11 baje:", ", ".join(Abhi(mela).kya(11)))
pasand = {"Riya": {"Kathak", "Jaadu", "Gaana"},
          "Aman": {"Natak", "Kavita", "Kushti", "Jaadu"},
          "Dadi": {"Kavita", "Gaana", "Natak"}}
print("judge:")
for show, j in judge(mela, pasand, 2).items():
    print(f"  {show} -> {j}")
print("had 1 ho to:", judge(mela, pasand, 1))

r = random.Random(1)
for _ in range(300):
    shows = []
    for i in range(r.randint(0, 6)):
        s = r.randint(0, 9)
        shows.append(Show(s, s + r.randint(1, 4), f"s{i}"))
    st = baanto(shows)
    assert len(st) == kitne_stage(shows)
    assert sorted(x for a in st for x in a) == sorted(shows)
    assert not any(takrate(a, b) for x in st for a, b in combinations(x, 2))
    dheema = max(k for k in range(len(shows) + 1) if any(
        not any(takrate(a, b) for a, b in combinations(c, 2))
        for c in combinations(shows, k)))
    assert len(ek_stage(shows)) == dheema
    t = r.randint(0, 12)
    assert Abhi(shows).kya(t) == sorted(
        s.naam for s in shows if s.shuru <= t < s.ant)
    # judge: har mumkin baant dekho
    P = {j: {s.naam for s in shows if r.random() < 0.6} for j in "AB"}

    def theek(plan):
        return all(s.naam in P[j] for s, j in plan) and all(
            sum(k == j for _, k in plan) <= 3 for j in P) and not any(
            a[1] == b[1] and takrate(a[0], b[0])
            for a, b in combinations(plan, 2))

    sach = any(theek(list(zip(shows, p)))
               for p in product("AB", repeat=len(shows)))
    plan = judge(shows, P, 3)
    assert (plan is not None) == sach
    assert plan is None or theek([(s, plan[s.naam]) for s in shows])
print("sab jaanch paas")
```
`baanto` greedy hai aur sweep line ki ginti se kabhi zyada stage nahi leta: naya stage tabhi khulta hai jab baaki sab usi waqt bhare hon. `Abhi` abhi bhi worst case mein O(n) hai (sab pehle shuru, bahut pehle khatam). Pakka tez chahiye to interval tree, jo Chapter 22 ke segment tree ka rishtedaar hai.

Extra: show ko ant se sort karo. `best[i] = max(best[i-1], ticket[i] + best[p])`, jahan `p` = kitne show `shuru[i]` tak khatam ho chuke, `bisect_right` se. O(n log n). Greedy ka ulta example: 9-10 ka 1 ticket aur 9-12 ka 100 ticket.
