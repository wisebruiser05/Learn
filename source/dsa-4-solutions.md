### Q18.1
```python
import random
from ped import banao, random_ped

def santulit(root):
    def gehra(n):                       # -1 matlab toot gaya
        if not n:
            return 0
        l, r = gehra(n.left), gehra(n.right)
        if l < 0 or r < 0 or abs(l - r) > 1:
            return -1
        return 1 + max(l, r)
    return gehra(root) >= 0

def h(n):
    return 1 + max(h(n.left), h(n.right)) if n else 0

def dheema(n):
    return not n or (abs(h(n.left) - h(n.right)) <= 1
                     and dheema(n.left) and dheema(n.right))

print(santulit(banao([1, 2, 3, 4])), santulit(banao([1, 2, None, 3])))
r = random.Random(1)
for _ in range(500):
    p = random_ped(r, r.randint(0, 9))
    assert santulit(p) == dheema(p)
print("500 ped sahi")
```
Dheema har node par height dobara nikaalta hai. Tez mein ek hi number do khabar lata hai: gehraai, ya -1.
### Q18.2
```python
from ped import banao, dikhao

def sheesha(n):
    if n:
        n.left, n.right = sheesha(n.right), sheesha(n.left)
    return n

p = sheesha(banao([1, 2, 3, 4, 5]))
dikhao(p)
```
Python mein daayan hissa poora pehle nikalta hai, isliye ek line mein palatna safe hai.
### Q18.3
```python
import random
from collections import deque
from ped import banao, random_ped

def daayein_se(root):
    out, q = [], deque([root] if root else [])
    while q:
        out.append(q[-1].val)            # manzil ka aakhri
        for _ in range(len(q)):
            n = q.popleft()
            q.extend(x for x in (n.left, n.right) if x)
    return out

def dfs(root):
    out = []
    def chalo(n, g):
        if n:
            if g == len(out):            # is manzil par pehla
                out.append(n.val)
            chalo(n.right, g + 1)        # daayan pehle
            chalo(n.left, g + 1)
    chalo(root, 0)
    return out

print(daayein_se(banao([1, 2, 3, 4])))
r = random.Random(1)
for _ in range(500):
    p = random_ped(r, r.randint(0, 9))
    assert daayein_se(p) == dfs(p)
print("500 ped, dono tareeke same")
```
Galti: sirf right-right chalte jana. Upar ke example mein 4 left taraf hai par dikhta hai, kyunki us manzil par wahi akela hai.
### Q18.4
```python
import random
from ped import banao, random_ped

def raaste(root, kul):
    out, ab = [], []
    def chalo(n, baaki):
        if not n:
            return
        ab.append(n.val)
        if not n.left and not n.right and baaki == n.val:
            out.append(ab[:])
        chalo(n.left, baaki - n.val)
        chalo(n.right, baaki - n.val)
        ab.pop()                         # backtrack
    chalo(root, kul)
    return out

def sab(n):
    if not n:
        return []
    if not n.left and not n.right:
        return [[n.val]]
    return [[n.val] + x for x in sab(n.left) + sab(n.right)]

print(raaste(banao([5, 4, 8, 11, None, 3, 4, 7, 2]), 22))
r = random.Random(1)
for _ in range(500):
    p, kul = random_ped(r, r.randint(0, 9), 4), r.randint(0, 12)
    assert raaste(p, kul) == [x for x in sab(p) if sum(x) == kul]
print("500 ped sahi")
```
### Q18.5
```python
import random
from ped import Node, random_ped, banao

def likho(n):
    return f"{n.val} {likho(n.left)} {likho(n.right)}" if n else "#"

def padho(s):
    tukde = iter(s.split())
    def ek():
        t = next(tukde)
        return None if t == "#" else Node(int(t), ek(), ek())
    return ek()

s = likho(banao([1, 2, 3, None, 4]))
print(s)
assert likho(padho(s)) == s

def same(a, b):
    if not a or not b:
        return a is b
    return (a.val == b.val and same(a.left, b.left)
            and same(a.right, b.right))

r = random.Random(1)
for _ in range(500):
    p = random_ped(r, r.randint(0, 12))
    assert same(p, padho(likho(p)))
print("500 ped gaye aur wapas aaye")
```
`#` se khaali jagah likhi, isliye akele preorder se ped wapas ban gaya. `Node(int(t), ek(), ek())` mein pehla `ek()` left hai, kyunki arguments baayein se chalte hain.
### Q19.1
```python
import random
from ped import Node

def daalo(n, x):
    if not n:
        return Node(x)
    if x < n.val:
        n.left = daalo(n.left, x)
    elif x > n.val:
        n.right = daalo(n.right, x)
    return n

def agla(n, x):
    best = None
    while n:
        if n.val > x:
            best, n = n.val, n.left     # chalega, aur chhota dekho
        else:
            n = n.right
    return best

r = random.Random(1)
for _ in range(500):
    a, root = r.sample(range(40), r.randint(1, 12)), None
    for y in a:
        root = daalo(root, y)
    x = r.randint(0, 40)
    assert agla(root, x) == min((y for y in a if y > x), default=None)
print("500 ped sahi")
```
Yahi binary search hai, bas array ki jagah ped par.
### Q19.2
```python
from ped import Node, dikhao

def ped_banao(a):
    if not a:
        return None
    m = len(a) // 2
    return Node(a[m], ped_banao(a[:m]), ped_banao(a[m + 1:]))

def h(n):
    return 1 + max(h(n.left), h(n.right)) if n else 0

def ino(n):
    return ino(n.left) + [n.val] + ino(n.right) if n else []

dikhao(ped_banao([1, 2, 3, 4, 5, 6, 7]))
for k in range(200):
    p = ped_banao(list(range(k)))
    assert ino(p) == list(range(k)) and h(p) == k.bit_length()
print("200 size, har baar sabse kam height")
```
Slice ki copy se O(n log n). Index bhejo to O(n).
### Q19.3
```python
import random
from ped import Node

def daalo(n, x):
    if not n:
        return Node(x)
    if x < n.val:
        n.left = daalo(n.left, x)
    elif x > n.val:
        n.right = daalo(n.right, x)
    return n

def lca(n, p, q):
    while True:
        if p < n.val and q < n.val:
            n = n.left
        elif p > n.val and q > n.val:
            n = n.right
        else:
            return n.val               # yahin raaste alag hue

def raasta(n, x):
    out = [n.val]
    while n.val != x:
        n = n.left if x < n.val else n.right
        out.append(n.val)
    return out

r = random.Random(1)
for _ in range(500):
    a, root = r.sample(range(40), r.randint(1, 12)), None
    for y in a:
        root = daalo(root, y)
    p, q = r.choice(a), r.choice(a)
    dheema = [x for x, y in zip(raasta(root, p), raasta(root, q))
              if x == y][-1]
    assert lca(root, p, q) == dheema
print("500 ped sahi")
```
Aam ped mein pata nahi p kis taraf hai, dono taraf dhoondna padta hai: O(n). BST mein ek tulna bata deti hai.
### Q19.4
```python
import random
from ped import Node

def ped_banao(a):
    if not a:
        return None
    m = len(a) // 2
    return Node(a[m], ped_banao(a[:m]), ped_banao(a[m + 1:]))

def beech(root, a, b):
    out, dekhe = [], 0
    def chalo(n):
        nonlocal dekhe
        if not n:
            return
        dekhe += 1
        if n.val > a:                  # left mein kuch ho sakta hai
            chalo(n.left)
        if a <= n.val <= b:
            out.append(n.val)
        if n.val < b:
            chalo(n.right)
    chalo(root)
    return out, dekhe

root = ped_banao(list(range(1000)))
out, dekhe = beech(root, 300, 309)
print(out, "| dekhe node:", dekhe, "/ 1000")
r = random.Random(1)
for _ in range(300):
    a, b = sorted(r.choices(range(1000), k=2))
    assert beech(root, a, b)[0] == list(range(a, b + 1))
print("300 range sahi")
```
Database `where umar between 20 and 30` index par yahi karta hai.
### Q19.5
```python
import random
from ped import Node

def ped_banao(a):
    if not a:
        return None
    m = len(a) // 2
    return Node(a[m], ped_banao(a[:m]), ped_banao(a[m + 1:]))

def nodes(n):
    return nodes(n.left) + [n] + nodes(n.right) if n else []

def theek_karo(root):
    pichhla = pehla = doosra = None
    for n in nodes(root):
        if pichhla and pichhla.val > n.val:    # kram toota
            pehla = pehla or pichhla
            doosra = n
        pichhla = n
    if pehla:
        pehla.val, doosra.val = doosra.val, pehla.val

r = random.Random(1)
for _ in range(500):
    k = r.randint(2, 12)
    root = ped_banao(list(range(k)))
    a, b = r.sample(nodes(root), 2)
    a.val, b.val = b.val, a.val
    theek_karo(root)
    assert [n.val for n in nodes(root)] == list(range(k))
print("500 ped theek hue")
```
Inorder sorted hona chahiye. `1 5 3 4 2 6` mein kram do jagah toota: pehli toot ka bada (5), aakhri toot ka chhota (2). Padosi badle hon to ek hi toot, isliye `doosra` har baar badalta hai.
### Q20.1
```python
import random

def heapify(a):
    badla = 0
    for i in range(len(a) // 2 - 1, -1, -1):
        while (c := 2 * i + 1) < len(a):
            if c + 1 < len(a) and a[c + 1] < a[c]:
                c += 1
            if a[i] <= a[c]:
                break
            a[i], a[c] = a[c], a[i]
            badla += 1
            i = c
    return badla

r = random.Random(1)
for n in (1000, 2000, 4000):
    ulta = list(range(n, 0, -1))
    a = r.sample(range(n), n)
    print(n, "phenta:", heapify(a), "| poora ulta:", heapify(ulta))
    assert all(a[(i - 1) // 2] <= a[i] for i in range(1, n))
```
Adla-badli n se kam rahi aur n doguna par lagbhag doguni: O(n).
### Q20.2
```python
import heapq
from collections import Counter
from jaanch import jaancho

def top(shabd, k):
    ginti = Counter(shabd)
    return heapq.nsmallest(k, ginti, key=lambda w: (-ginti[w], w))

def dheema(shabd, k):
    alag = sorted(set(shabd))
    return sorted(alag, key=shabd.count, reverse=True)[:k]

print(top("aam seb aam kela seb aam nimbu".split(), 2))
jaancho(top, dheema, lambda r: (
    r.choices("abcdef", k=r.randint(0, 12)), r.randint(1, 4)))
```
`nsmallest` andar k size ka heap rakhta hai: O(n log k). `dheema` stable sort ka faida leta hai: pehle ABC, phir ginti.
### Q20.3
```python
import heapq
from jaanch import jaancho

def kharcha(r):
    h, kul = r[:], 0
    heapq.heapify(h)
    while len(h) > 1:
        x = heapq.heappop(h) + heapq.heappop(h)
        kul += x
        heapq.heappush(h, x)
    return kul

def dheema(r):
    if len(r) < 2:
        return 0
    return min(r[i] + r[j] + dheema(
        [x for k, x in enumerate(r) if k not in (i, j)] + [r[i] + r[j]])
        for j in range(len(r)) for i in range(j))

print(kharcha([2, 4, 3]))
jaancho(kharcha, dheema, lambda r: (
    [r.randint(1, 9) for _ in range(r.randint(0, 6))],), baar=60)
```
Jo pehle judta hai woh baar-baar ginta hai, isliye chhote pehle. Zip file ki **Huffman coding** yahi greedy hai.
### Q20.4
```python
from collections import Counter
import heapq
from jaanch import jaancho

def samay(kaam, n):
    h = [-k for k in Counter(kaam).values()]
    heapq.heapify(h)
    t, aaram = 0, []                       # (kab taiyaar, bache)
    while h or aaram:
        while aaram and aaram[0][0] <= t:
            heapq.heappush(h, heapq.heappop(aaram)[1])
        if h:
            bache = heapq.heappop(h) + 1
            if bache:
                heapq.heappush(aaram, (t + n + 1, bache))
        t += 1
    return t

def dheema(kaam, n):                       # har raasta, BFS
    halat, t = {(tuple(sorted(Counter(kaam).items())), ())}, 0
    while True:
        if any(not baaki for baaki, _ in halat):
            return t
        naye = set()
        for baaki, haal in halat:
            naye.add((baaki, (haal + ("-",))[-n:] if n else ()))
            for i, (c, k) in enumerate(baaki):
                if c not in haal:
                    b = baaki[:i] + ((c, k - 1),) * (k > 1) + baaki[i + 1:]
                    naye.add((b, (haal + (c,))[-n:] if n else ()))
        halat, t = naye, t + 1

print(samay("AAABB", 2))
jaancho(samay, dheema, lambda r: (
    "".join(r.choices("ABC", k=r.randint(0, 6))), r.randint(0, 2)), baar=80)
```
A B - A B - A: 7 minute. Jiske sabse zyada bache hain, use pehle karo. Kaam karke woh `aaram` mein jata hai.
### Q20.5
```python
import heapq
import random

def paas(points, k):
    h = []                              # max-heap: minus doori
    for x, y in points:                 # stream bhi chalegi
        d = (-(x * x + y * y), x, y)
        if len(h) < k:
            heapq.heappush(h, d)
        elif d > h[0]:
            heapq.heapreplace(h, d)
    return sorted(-d for d, _, _ in h)

r = random.Random(1)
for _ in range(500):
    p = [(r.randint(-9, 9), r.randint(-9, 9))
         for _ in range(r.randint(0, 15))]
    k = r.randint(1, 5)
    assert paas(p, k) == sorted(x * x + y * y for x, y in p)[:k]
print("500 jaanch sahi")
```
Square root ki zaroorat nahi: doori ka kram square par bhi wahi hai. RAM mein sirf k points. Vector search ka "top k" bhi yahi hai, bas do ki jagah sainkdon number.
### Q21.1
```python
import random

class Trie:
    def __init__(self):
        self.agle, self.ant = {}, False

def daalo(n, s):
    for c in s:
        n = n.agle.setdefault(c, Trie())
    n.ant = True

def hatao(n, s, i=0):
    """True lautaye agar yeh node ab bekaar hai"""
    if i == len(s):
        n.ant = False
    elif s[i] in n.agle and hatao(n.agle[s[i]], s, i + 1):
        del n.agle[s[i]]
    return not n.ant and not n.agle

def sab(n, ab=""):
    return ([ab] if n.ant else []) + [
        w for c in sorted(n.agle) for w in sab(n.agle[c], ab + c)]

def node(n):
    return 1 + sum(node(b) for b in n.agle.values())

t = Trie()
daalo(t, "mit"), daalo(t, "mithai")
print("node:", node(t))
hatao(t, "mithai")
print(sab(t), "node:", node(t))

r, t, asli = random.Random(1), Trie(), set()
for _ in range(2000):
    s = "".join(r.choices("ab", k=r.randint(1, 5)))
    if r.random() < 0.5:
        daalo(t, s), asli.add(s)
    else:
        hatao(t, s), asli.discard(s)
    assert sab(t) == sorted(asli)
    assert node(t) == len({s[:i] for s in asli
                           for i in range(len(s) + 1)} | {""})
print("2000 kaam, ek bhi bekaar node nahi")
```
### Q21.2
```python
import random

def badlo(jad, vaakya):
    trie = {}
    for j in jad:
        n = trie
        for c in j:
            n = n.setdefault(c, {})
        n["*"] = True
    out = []
    for w in vaakya.split():
        n = trie
        for i, c in enumerate(w):
            if "*" in n:
                w = w[:i]
                break
            if c not in n:
                break
            n = n[c]
        out.append(w)
    return " ".join(out)

print(badlo(["khel", "pad"], "khelna aur padhai"))
r = random.Random(1)
def shabd(n):
    return "".join(r.choices("ab", k=r.randint(1, n)))
for _ in range(500):
    jad, w = [shabd(3) for _ in range(3)], [shabd(6) for _ in range(4)]
    dheema = [min([j for j in jad if x.startswith(j)] + [x], key=len)
              for x in w]
    assert badlo(jad, " ".join(w)).split() == dheema
print("500 sahi")
```
Yahan trie seedhi nested dict hai, class ki zaroorat nahi. `"*"` ant ka nishaan.
### Q21.3
```python
from collections import Counter

def chhota_naam(shabd):
    ginti = Counter(s[:i] for s in shabd for i in range(1, len(s) + 1))
    return [next((s[:i] for i in range(1, len(s) + 1)
                  if ginti[s[:i]] == 1), s) for s in shabd]

print(chhota_naam(["dadi", "dada", "didi"]))
print(chhota_naam(["mit", "mithai"]))

import random
r = random.Random(1)
for _ in range(300):
    s = list({"".join(r.choices("ab", k=r.randint(1, 5))) for _ in range(6)})
    for w, chhota in zip(s, chhota_naam(s)):
        ok = [w[:i] for i in range(1, len(w) + 1)
              if not any(x.startswith(w[:i]) for x in s if x != w)]
        assert chhota == (ok[0] if ok else w)
print("300 sahi")
```
Har prefix par "kitne shabd yahan se guzre" ginti. Ginti 1 hote hi akela. "mit" khud doosre ka prefix hai, uske liye koi akela prefix nahi, isliye poora shabd diya. Git ke chhote commit hash isi idea par hain.
### Q21.4
```python
import random

def lamba(shabd):
    bana, best = {""}, ""
    for w in sorted(shabd):            # chhota prefix hamesha pehle
        if w[:-1] in bana:
            bana.add(w)
            if len(w) > len(best):     # barabar par ABC wala pehla
                best = w
    return best

print(lamba(["a", "am", "ama", "amar", "k", "ka", "kal", "kalam"]))
r = random.Random(1)
for _ in range(500):
    s = {"".join(r.choices("ab", k=r.randint(1, 4))) for _ in range(9)}
    ok = [w for w in s if all(w[:i] in s for i in range(1, len(w) + 1))]
    assert lamba(s) == min(ok, key=lambda w: (-len(w), w), default="")
print("500 sahi")
```
"kalam" nahi bana kyunki "kala" nahi hai. Trie par BFS bhi chalta: sirf `ant` wale node par aage badho.
### Q21.5
```python
from jaanch import jaancho

def bada_xor(a, bit=5):
    trie = {}
    for x in a:
        n = trie
        for b in range(bit - 1, -1, -1):
            n = n.setdefault(x >> b & 1, {})
    best = 0
    for x in a:
        n, ab = trie, 0
        for b in range(bit - 1, -1, -1):
            chahiye = 1 - (x >> b & 1)        # ulta bit mile to 1 bane
            if chahiye in n:
                ab |= 1 << b
                n = n[chahiye]
            else:
                n = n[1 - chahiye]
        best = max(best, ab)
    return best

print(bada_xor([3, 10, 5, 25, 2, 8]))
jaancho(bada_xor, lambda a: max(x ^ y for x in a for y in a),
        lambda r: ([r.randrange(32) for _ in range(r.randint(1, 9))],))
```
Upar wala bit sabse keemti hai, isliye wahin se lalchi. O(n x bit). 5 bit sirf 0-31 ke liye, asli mein 31 lo.
### Q22.1
```python
n, r = 1000, 1000
prefix = fenwick = 0
for k in range(r):
    i = k * 7919 % n
    prefix += n - i              # update: i ke baad sab prefix
    prefix += 2                  # sawaal: do number
    j = i + 1
    while j <= n:                # update
        fenwick += 1
        j += j & -j
    for j in (i + 1, i):         # sawaal: do baar tak()
        while j:
            fenwick += 1
            j -= j & -j
print("prefix sum:", prefix, "| fenwick:", fenwick)
```
Prefix sum lagbhag n x sawaal, Fenwick sawaal x log n. Update na hote to prefix sum hi jeetta: 2 kadam har sawaal par.
### Q22.2
```python
import random

def banao(a):
    size = 1
    while size < len(a):
        size *= 2
    t = [(float("inf"), -1)] * (2 * size)
    for i, x in enumerate(a):
        t[size + i] = (x, i)
    for i in range(size - 1, 0, -1):
        t[i] = min(t[2 * i], t[2 * i + 1])
    return t, size

def pucho(t, size, l, r):
    best, l, r = (float("inf"), -1), l + size, r + size + 1
    while l < r:
        if l & 1:
            best, l = min(best, t[l]), l + 1
        if r & 1:
            r -= 1
            best = min(best, t[r])
        l, r = l // 2, r // 2
    return best

a = [5, 2, 8, 2, 9]
print(pucho(*banao(a), 1, 4), pucho(*banao(a), 2, 4))
r = random.Random(1)
for _ in range(500):
    a = [r.randint(0, 9) for _ in range(r.randint(1, 12))]
    i, j = sorted(r.choices(range(len(a)), k=2))
    assert pucho(*banao(a), i, j) == min(
        (a[k], k) for k in range(i, j + 1))
print("500 sahi")
```
Number ki jagah `(number, index)` ki jodi rakho. `min` pehle number dekhta hai, barabar par chhota index.
### Q22.3
```python
from fenwick import Fenwick
from jaanch import jaancho

def ulti_jodi(a):
    kram = {x: i for i, x in enumerate(sorted(set(a)))}
    f, k = Fenwick(len(kram)), 0
    for dekhe, x in enumerate(a):
        i = kram[x]
        k += dekhe - f.tak(i)           # pehle aaye aur mujhse bade
        f.jodo(i, 1)
    return k

def merge_se(a):                        # Q14.1 wala
    def f(a):
        if len(a) < 2:
            return a, 0
        m = len(a) // 2
        (x, p), (y, q) = f(a[:m]), f(a[m:])
        k = sum(sum(u > v for u in x) for v in y)
        return sorted(x + y), p + q + k
    return f(a)[1]

print(ulti_jodi([4, 3, 2, 1]), ulti_jodi([3, 1, 2]))
jaancho(ulti_jodi, merge_se, lambda r: (
    [r.randint(0, 9) for _ in range(r.randint(0, 12))],))
```
O(n log n), merge sort wale jitna hi. Fenwick ka faida: number ek-ek karke aate rahein to bhi har baar jawab taiyaar.
### Q22.4
```python
import random

class RangeUpdate:
    def __init__(self, n):
        self.t = [0] * (n + 2)

    def _jodo(self, i, x):
        i += 1
        while i < len(self.t):
            self.t[i] += x
            i += i & -i

    def range_jodo(self, l, r, x):
        self._jodo(l, x)            # yahan se +x shuru
        self._jodo(r + 1, -x)       # yahan khatam

    def kya(self, i):
        i, s = i + 1, 0
        while i:
            s += self.t[i]
            i -= i & -i
        return s

r, a, f = random.Random(1), [0] * 15, RangeUpdate(15)
for _ in range(2000):
    i, j = sorted(r.choices(range(15), k=2))
    x = r.randint(-5, 5)
    for k in range(i, j + 1):
        a[k] += x
    f.range_jodo(i, j, x)
    k = r.randrange(15)
    assert f.kya(k) == a[k]
print("2000 kaam sahi")
```
**Difference array** ka idea: `l` par +x, `r + 1` par -x. Ab `i` ki value = shuru se `i` tak ka jod.
### Q22.5
(a) prefix sum. (b) Fenwick (score ke dabbon par ginti), ya Redis sorted set. (c) monotonic deque, Chapter 9. (d) seedha `sum`, kuch mat banao.
### R4.1
```python
from ped import banao, dikhao

p = banao([1, 2, 3, None, 4])
dikhao(p)

def g(n, kram):
    if not n:
        return []
    tukde = {"k": [n.val], "l": g(n.left, kram), "r": g(n.right, kram)}
    return sum((tukde[c] for c in kram), [])

print("pre", g(p, "klr"), "in", g(p, "lkr"), "post", g(p, "lrk"))
```
Level order: 1, phir 2 3, phir 4.
### R4.2
Adhoora. O(height) hai: santulit ho to O(log n), sorted data daala ho aur balance na ho to O(n).
### R4.3
Nahi, sirf `a[0]` pakka sabse chhota hai. Doosra sabse chhota `a[1]` **ya** `a[2]` mein hai.
### R4.4
100 size ka min-heap, log ek-ek line padho. O(n log 100) samay, 100 line ki RAM. Poora sort O(n log n) aur saara data disk par ghumana padta.
### R4.5
Sirf "poora shabd hai?" to set: kam memory, tez. Prefix, autocomplete, bindi wala pattern, ya bahut saare shabd ek saath dhoondne ho to trie.
### R4.6
```python
import random
from ped import banao, random_ped

def bada_raasta(root):
    best = float("-inf")
    def upar(n):
        nonlocal best
        if not n:
            return 0
        l, r = max(0, upar(n.left)), max(0, upar(n.right))  # minus chhodo
        best = max(best, n.val + l + r)
        return n.val + max(l, r)
    upar(root)
    return best

def dheema(root):
    pad = {}
    def jodo(n):
        pad.setdefault(n, [])
        for b in (n.left, n.right):
            if b:
                pad[n].append(b)
                pad[b] = [n]
                jodo(b)
    jodo(root)
    def chalo(n, se):
        return n.val + max([0] + [chalo(m, n) for m in pad[n]
                                  if m is not se])
    return max(chalo(n, None) for n in pad)

print(bada_raasta(banao([-10, 9, 20, None, None, 15, 7])))
r = random.Random(1)
for _ in range(500):
    p = random_ped(r, r.randint(1, 9))
    q = [p]
    for n in q:
        n.val -= 5
        q += [b for b in (n.left, n.right) if b]
    assert bada_raasta(p) == dheema(p)
print("500 ped sahi")
```
Diameter wala hi dhaancha: do taraf ka jawab apne paas, ek taraf ka upar.
### R4.7
```python
import random
from ped import Node, dikhao, random_ped

def ped_banao(pre, ino):
    jagah, it = {x: i for i, x in enumerate(ino)}, iter(pre)
    def ek(l, r):
        if l > r:
            return None
        x = next(it)                       # preorder ka agla = root
        m = jagah[x]
        return Node(x, ek(l, m - 1), ek(m + 1, r))
    return ek(0, len(ino) - 1)

dikhao(ped_banao([3, 9, 20, 15, 7], [9, 3, 15, 20, 7]))

def pre(n):
    return [n.val] + pre(n.left) + pre(n.right) if n else []
def ino(n):
    return ino(n.left) + [n.val] + ino(n.right) if n else []

r = random.Random(1)
for _ in range(300):
    p = random_ped(r, r.randint(0, 10))
    q = [p] if p else []
    for i, n in enumerate(q):              # sab value alag
        n.val = i
        q += [b for b in (n.left, n.right) if b]
    a, b = pre(p), ino(p)
    naya = ped_banao(a, b)
    assert (pre(naya), ino(naya)) == (a, b)
print("300 ped sahi")
```
Preorder batata hai root kaun, inorder batata hai uske left mein kaun-kaun. Value alag honi zaroori hai. Dict ki wajah se O(n).
### R4.8
```python
import heapq
from jaanch import jaancho

def kamre(meeting):
    h = []                                # kamre kab khaali honge
    for s, e in sorted(meeting):
        if h and h[0] <= s:
            heapq.heapreplace(h, e)       # sabse pehle khaali wala do
        else:
            heapq.heappush(h, e)
    return len(h)

def sweep(meeting):
    abhi = best = 0
    for _, d in sorted([(s, 1) for s, _ in meeting]
                       + [(e, -1) for _, e in meeting]):
        abhi += d
        best = max(best, abhi)
    return best

def banao(r):
    s = [r.randint(0, 15) for _ in range(r.randint(0, 8))]
    return ([(x, x + r.randint(1, 5)) for x in s],)

print(kamre([(9, 12), (10, 11), (11, 14), (13, 15)]))
jaancho(kamre, sweep, banao)
```
Heap ka faida: yeh bhi pata chalta hai ki **kaunsa** kamra dena hai.
### P4
```python file=sujhav.py
import heapq
from collections import OrderedDict

class Node:
    __slots__ = ("agle", "ginti", "top")
    def __init__(self):
        self.agle, self.ginti, self.top = {}, 0, []

class SearchBox:
    def __init__(self, k=3, haal_had=5):
        self.root, self.k = Node(), k
        self.haal, self.haal_had = OrderedDict(), haal_had
        self.dekhe = 0

    @staticmethod
    def saaf(s):
        return s.strip().lower()

    def jodo(self, shabd, n=1):               # O(L x k log k)
        shabd = self.saaf(shabd)
        raasta = [self.root]
        for c in shabd:
            raasta.append(raasta[-1].agle.setdefault(c, Node()))
        raasta[-1].ginti += n
        naya = (-raasta[-1].ginti, shabd)
        for node in raasta:
            baaki = [t for t in node.top if t[1] != shabd]
            node.top = sorted(baaki + [naya])[:self.k]

    def _jao(self, prefix):
        n = self.root
        for c in prefix:
            n = n.agle.get(c)
            if n is None:
                return None
        return n

    def sujhav(self, prefix):                 # O(L)
        n = self._jao(self.saaf(prefix))
        self.dekhe = 1
        return [(s, -g) for g, s in n.top] if n else []

    def dheema(self, prefix):                 # poora hissa ghoomo
        prefix = self.saaf(prefix)
        self.dekhe, sab = 0, []
        stack = [(self._jao(prefix), prefix)]
        while stack:
            n, s = stack.pop()
            if n is None:
                continue
            self.dekhe += 1
            if n.ginti:
                sab.append((-n.ginti, s))
            stack.extend((b, s + c) for c, b in n.agle.items())
        return [(s, -g) for g, s in heapq.nsmallest(self.k, sab)]

    def chuna(self, shabd):
        shabd = self.saaf(shabd)
        self.jodo(shabd)
        self.haal[shabd] = True
        self.haal.move_to_end(shabd)
        if len(self.haal) > self.haal_had:
            self.haal.popitem(last=False)

    def hatao(self, shabd):
        shabd = self.saaf(shabd)
        raasta = [self.root]
        for c in shabd:
            if c not in raasta[-1].agle:
                return False
            raasta.append(raasta[-1].agle[c])
        if not raasta[-1].ginti:
            return False
        raasta[-1].ginti = 0
        for i in range(len(raasta) - 1, -1, -1):    # neeche se upar
            n, s = raasta[i], shabd[:i]
            if i < len(shabd):
                b = n.agle[shabd[i]]
                if not b.agle and not b.ginti:
                    del n.agle[shabd[i]]            # bekaar node
            sab = [t for b in n.agle.values() for t in b.top]
            if n.ginti:
                sab.append((-n.ginti, s))
            n.top = sorted(sab)[:self.k]
        self.haal.pop(shabd, None)
        return True

    def pattern(self, p):
        out = []
        def chalo(n, i, ab):
            if i == len(p):
                if n.ginti:
                    out.append(ab)
                return
            for c in (sorted(n.agle) if p[i] == "." else [p[i]]):
                if c in n.agle:
                    chalo(n.agle[c], i + 1, ab + c)
        chalo(self.root, 0, "")
        return out

    def maaf(self, likha, galti=1):
        """extra: poore shabd jo zyada se zyada `galti` door hon"""
        out = []
        def chalo(n, ab, row):
            # row[j] = ab ko likha[:j] banane ki galtiyan
            if n.ginti and row[-1] <= galti:
                out.append((row[-1], ab))
            if min(row) > galti:
                return                              # pruning
            for c, b in n.agle.items():
                naya = [row[0] + 1]
                for j, d in enumerate(likha, 1):
                    naya.append(min(naya[-1] + 1, row[j] + 1,
                                    row[j - 1] + (c != d)))
                chalo(b, ab + c, naya)
        chalo(self.root, "", list(range(len(likha) + 1)))
        return [s for _, s in sorted(out)]
```
```python
import random
from sujhav import SearchBox

b = SearchBox()
for s, n in [("mirch", 70), ("Mithai", 50), ("mitti", 45), ("mela", 30),
             ("motor", 12), ("laddu", 90)]:
    b.jodo(s, n)

def dikhao(p):
    print(f"> {p:<6}", ", ".join(f"{s} ({n})" for s, n in b.sujhav(p))
          or "(kuch nahi)")

dikhao("mi")
b.chuna("mirch")
for _ in range(10):
    b.chuna("mitti")
print("chuna: mirch, phir mitti x 10")
dikhao(" MI ")
print("> m.t.i ", b.pattern("m.t.i"))
dikhao("khoob")
print("haal ke:", list(reversed(b.haal)))
b.sujhav("m")
tez = b.dekhe
b.dheema("m")
print(f'prefix "m" par dekhe node: {tez} (bina cache: {b.dekhe})')
print("mithi ki galti:", b.maaf("mithi", 1), b.maaf("mithia", 2))

r, b, asli = random.Random(1), SearchBox(k=2), {}
for _ in range(3000):
    s = "".join(r.choices("ab", k=r.randint(1, 5)))
    if r.random() < 0.6:
        n = r.randint(1, 5)
        b.jodo(s, n)
        asli[s] = asli.get(s, 0) + n
    else:
        assert b.hatao(s) == (asli.pop(s, None) is not None)
    p = "".join(r.choices("ab", k=r.randint(0, 3)))
    sach = sorted((-n, w) for w, n in asli.items() if w.startswith(p))
    assert b.sujhav(p) == b.dheema(p) == [(w, -n) for n, w in sach[:2]]
print("3000 random kaam, sab sahi")
```
Ginti sirf badhti hai, isliye `jodo` mein raaste ki top list theek karna aasaan hai: naya wala daalo, k rakho. Ghatne par (`hatao`) list mein jagah khaali hoti hai, isliye bachchon ki top list se dobara banana padta hai. `maaf` mein har kadam par edit distance ki ek row saath chalti hai, uski poori kahani Chapter 28 mein. "mithia" se "mithai" akshar ki adla-badli hai, jo seedhi edit distance mein 2 galti ginti hai, isliye wahan had 2 di.
