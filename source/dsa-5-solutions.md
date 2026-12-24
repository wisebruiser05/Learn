### Q23.1
```python
def bada_taapu(naksha):
    g = [list(row) for row in naksha]
    R, C = len(g), len(g[0])

    def dubao(r, c):
        g[r][c] = "."
        stack, k = [(r, c)], 0
        while stack:
            y, x = stack.pop()
            k += 1
            for b, a in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
                if 0 <= b < R and 0 <= a < C and g[b][a] == "#":
                    g[b][a] = "."
                    stack.append((b, a))
        return k

    return max((dubao(r, c) for r in range(R) for c in range(C)
                if g[r][c] == "#"), default=0)

print(bada_taapu(["##..#", "#...#", "..#..", ".##.#"]))
print(bada_taapu(["..", ".."]))

import random
def dheema(m):                             # rang phailao, phir gino
    z = {(r, c): (r, c) for r, row in enumerate(m)
         for c, x in enumerate(row) if x == "#"}
    for _ in z:
        for r, c in z:
            z[r, c] = min(z.get(b, z[r, c]) for b in (
                (r, c), (r+1, c), (r-1, c), (r, c+1), (r, c-1)))
    return max(map(list(z.values()).count, z.values()), default=0)

r = random.Random(1)
for _ in range(300):
    m = ["".join(r.choices("#.", k=4)) for _ in range(4)]
    assert bada_taapu(m) == dheema(m)
print("300 naksha sahi")
```
`stack` mein daalte waqt hi dubaya, isliye koi khaana do baar nahi gina.
### Q23.2
```python
import random

def sadna(m):
    g = [list(row) for row in m]
    R, C, t = len(g), len(g[0]), 0
    line = [(r, c) for r in range(R) for c in range(C) if g[r][c] == "S"]
    taaza = sum(row.count("T") for row in g)
    while line and taaza:
        t, agla = t + 1, []
        for y, x in line:
            for b, a in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
                if 0 <= b < R and 0 <= a < C and g[b][a] == "T":
                    g[b][a] = "S"
                    taaza -= 1
                    agla.append((b, a))
        line = agla
    return -1 if taaza else t

def dheema(m):                          # har minute poora naksha
    g, t = [list(row) for row in m], 0
    while any("T" in row for row in g):
        naya = [row[:] for row in g]
        for r, row in enumerate(g):
            for c, x in enumerate(row):
                if x == "S":
                    for b, a in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)):
                        if (0 <= b < len(g) and 0 <= a < len(row)
                                and g[b][a] == "T"):
                            naya[b][a] = "S"
        if naya == g:
            return -1
        g, t = naya, t + 1
    return t

print(sadna(["STT", "TT.", ".TT"]), sadna(["ST.", "..T"]))
r = random.Random(1)
for _ in range(300):
    C = r.randint(1, 5)
    m = ["".join(r.choices("STTT.", k=C)) for _ in range(r.randint(1, 5))]
    assert sadna(m) == dheema(m)
print("300 tokri sahi")
```
Saare sade santre **ek saath** queue mein. Ek-ek se alag BFS chalate to bahut mehnga aur galat hota.
### Q23.3
```python
import random
from collections import deque
from itertools import product

def do_team(n, dushman):
    g = [[] for _ in range(n)]
    for a, b in dushman:
        g[a].append(b)
        g[b].append(a)
    team = {}
    for s in range(n):                    # har alag toli se shuru
        if s in team:
            continue
        team[s], q = 0, deque([s])
        while q:
            a = q.popleft()
            for b in g[a]:
                if b not in team:
                    team[b] = 1 - team[a]
                    q.append(b)
                elif team[b] == team[a]:
                    return False
    return True

print(do_team(4, [(0, 1), (1, 2), (2, 3), (3, 0)]),
      do_team(3, [(0, 1), (1, 2), (2, 0)]))
r = random.Random(1)
for _ in range(500):
    n = r.randint(1, 6)
    d = [(a, b) for a in range(n) for b in range(a) if r.random() < 0.4]
    assert do_team(n, d) == any(all(t[a] != t[b] for a, b in d)
                                for t in product((0, 1), repeat=n))
print("500 class sahi")
```
Teen dushman ka tikon toot jata hai. Odd lambai ka cycle ho to do team nahi ban sakti.
### Q23.4
```python
from collections import defaultdict, deque

def badlaav(se, tak, shabd):
    dher = defaultdict(list)                 # "gh_r" -> [ghar, ...]
    for w in {se, *shabd}:
        for i in range(len(w)):
            dher[w[:i] + "_" + w[i + 1:]].append(w)
    q, doori = deque([se]), {se: 0}
    while q:
        w = q.popleft()
        if w == tak:
            return doori[w]
        for i in range(len(w)):
            for y in dher[w[:i] + "_" + w[i + 1:]]:
                if y not in doori:
                    doori[y] = doori[w] + 1
                    q.append(y)
    return -1

shabd = ["ghor", "nhar", "naar", "naam", "ghaa", "nhor"]
print(badlaav("ghar", "naam", shabd), badlaav("ghar", "seb!", shabd))

import random
from itertools import permutations
def ek_farak(a, b):
    return sum(x != y for x, y in zip(a, b)) == 1

r = random.Random(1)
for _ in range(200):
    a, b, *s = ["".join(r.choices("abc", k=3)) for _ in range(6)]
    s.append(b)
    beech = list({*s} - {a, b})
    sach = 0 if a == b else next(
        (k + 1 for k in range(len(beech) + 1)
         for p in permutations(beech, k)
         if all(map(ek_farak, (a, *p), (*p, b)))), -1)
    assert badlaav(a, b, s) == sach
print("200 sahi")
```
ghar, nhar, naar, naam: 3 badlaav. Node = shabd, edge = ek akshar ka farak. `_` wale dher se padosi jaldi milte hain, har jodi milane ki zaroorat nahi. (Shabd nakli hain.)
### Q23.5
```python
class Node:
    def __init__(self, val):
        self.val, self.padosi = val, []

def copy(node):
    bana = {}                             # purana -> naya
    def chalo(n):
        if n in bana:
            return bana[n]
        naya = bana[n] = Node(n.val)      # pehle likho, phir utro
        naya.padosi = [chalo(p) for p in n.padosi]
        return naya
    return node and chalo(node)

a, b, c = Node("Riya"), Node("Aman"), Node("Dev")
a.padosi, b.padosi, c.padosi = [b, c], [a, c], [a, b]
x = copy(a)
print(x.val, [p.val for p in x.padosi], "| alag cheez:", x is not a)
print("cycle bhi bana:", x.padosi[0].padosi[0] is x)
```
`bana` mein pehle daalna zaroori hai, warna cycle mein recursion kabhi nahi rukegi. Python ka `copy.deepcopy` andar yahi karta hai.
### Q24.1
```python
import random
from collections import deque
from itertools import permutations

def ho_sakta(n, jodi):
    g, baaki = [[] for _ in range(n)], [0] * n
    for baad, pehle in jodi:
        g[pehle].append(baad)
        baaki[baad] += 1
    q, ho_gaye = deque(i for i in range(n) if not baaki[i]), 0
    while q:
        a = q.popleft()
        ho_gaye += 1
        for b in g[a]:
            baaki[b] -= 1
            if not baaki[b]:
                q.append(b)
    return ho_gaye == n

print(ho_sakta(3, [(1, 0), (2, 1)]), ho_sakta(2, [(1, 0), (0, 1)]))
r = random.Random(1)
for _ in range(300):
    n = r.randint(1, 5)
    j = [(a, b) for a in range(n) for b in range(n)
         if a != b and r.random() < 0.2]
    sach = any(all(p.index(b) < p.index(a) for a, b in j)
               for p in permutations(range(n)))
    assert ho_sakta(n, j) == sach
print("300 sahi")
```
### Q24.2
```python
import heapq
import random
from itertools import permutations

def chhoti_line(g):
    baaki = dict.fromkeys(g, 0)
    for a in g:
        for b in g[a]:
            baaki[b] += 1
    h = [a for a in g if not baaki[a]]
    heapq.heapify(h)
    line = []
    while h:
        a = heapq.heappop(h)              # taiyaar walon mein sabse chhota
        line.append(a)
        for b in g[a]:
            baaki[b] -= 1
            if not baaki[b]:
                heapq.heappush(h, b)
    return line if len(line) == len(g) else None

print(chhoti_line({"c": ["a"], "b": [], "a": [], "d": ["b"]}))
r = random.Random(1)
for _ in range(300):
    n = r.randint(1, 5)
    g = {a: [b for b in range(n) if a != b and r.random() < 0.2]
         for a in range(n)}
    sach = next((list(p) for p in permutations(range(n)) if all(
        p.index(a) < p.index(b) for a in g for b in g[a])), None)
    assert chhoti_line(g) == sach
print("300 sahi")
```
Queue ki jagah heap. O(E + V log V). Build tools mein yeh kaam ka hai: har baar **same** kram aata hai.
### Q24.3
```python
from collections import deque

def kam_samay(minute, g):
    baaki = dict.fromkeys(minute, 0)
    for a in g:
        for b in g[a]:
            baaki[b] += 1
    shuru = dict.fromkeys(minute, 0)       # kab shuru ho sakta hai
    q = deque(a for a in minute if not baaki[a])
    khatam = {}
    while q:
        a = q.popleft()
        khatam[a] = shuru[a] + minute[a]
        for b in g.get(a, []):
            shuru[b] = max(shuru[b], khatam[a])   # sabse der wala
            baaki[b] -= 1
            if not baaki[b]:
                q.append(b)
    return max(khatam.values()), khatam

minute = {"aata": 10, "sabzi": 25, "roti": 15, "parosna": 5}
g = {"aata": ["roti"], "roti": ["parosna"], "sabzi": ["parosna"]}
print(kam_samay(minute, g))

import random
r = random.Random(1)
for _ in range(300):
    n = r.randint(1, 7)
    m = {a: r.randint(1, 9) for a in range(n)}
    g = {a: [b for b in range(a + 1, n) if r.random() < 0.4]
         for a in range(n)}
    def zanjeer(a):                    # a se shuru sabse lambi
        return m[a] + max(map(zanjeer, g[a]), default=0)
    assert kam_samay(m, g)[0] == max(map(zanjeer, m))
print("300 sahi")
```
Roti ki zanjeer 10 + 15 = 25, sabzi 25, phir parosna 5: kul 30. Ek aur aadmi laane se kuch nahi badlega. Lambi zanjeer chhoti karni padegi.
### Q24.4
```python
from collections import deque

def kram(shabd):
    g = {c: set() for w in shabd for c in w}
    for a, b in zip(shabd, shabd[1:]):
        for x, y in zip(a, b):
            if x != y:
                g[x].add(y)               # sirf pehla farak batata hai
                break
        else:
            if len(a) > len(b):           # "abc" ke baad "ab": galat
                return None
    baaki = dict.fromkeys(g, 0)
    for a in g:
        for b in g[a]:
            baaki[b] += 1
    q, out = deque(c for c in g if not baaki[c]), ""
    while q:
        a = q.popleft()
        out += a
        for b in sorted(g[a]):
            baaki[b] -= 1
            if not baaki[b]:
                q.append(b)
    return out if len(out) == len(g) else None

print(kram(["wrt", "wrf", "er", "ett", "rftt"]), kram(["z", "x", "z"]),
      kram(["abc", "ab"]))

import random
from itertools import permutations
r, mile = random.Random(1), 0
for _ in range(500):
    s = ["".join(r.choices("abcd", k=r.randint(1, 3))) for _ in range(3)]
    ok = ["".join(p) for p in permutations({c for w in s for c in w})
          if s == sorted(s, key=lambda w: [p.index(c) for c in w])]
    k = kram(s)
    assert k in ok if ok else k is None
    mile += bool(ok)
print("500 baar sahi,", mile, "mein kram mumkin tha")
```
Padosi shabd milao, pehla alag akshar ek teer deta hai. `sorted` isliye ki set ka kram har baar badal sakta hai.
### Q24.5
```python
import random
from dsu import DSU

def gol(g):
    dekhe = set()
    for s in g:
        if s in dekhe:
            continue
        dekhe.add(s)
        stack = [(s, None)]
        while stack:
            a, se = stack.pop()
            for b in g[a]:
                if b == se:
                    continue                # jahan se aaye
                if b in dekhe:
                    return True
                dekhe.add(b)
                stack.append((b, a))
    return False

print(gol({0: [1], 1: [0, 2], 2: [1]}), gol({0: [1, 2], 1: [0, 2],
                                            2: [0, 1]}))
r = random.Random(1)
for _ in range(500):
    n = r.randint(1, 6)
    e = [(a, b) for a in range(n) for b in range(a) if r.random() < 0.3]
    g = {i: [] for i in range(n)}
    d = DSU(range(n))
    for a, b in e:
        g[a].append(b), g[b].append(a)
    assert gol(g) == (not all([d.union(a, b) for a, b in e]))
print("500 graph, Union-Find se bhi yahi")
```
Dhyan: do node ke beech **do** alag edge ho sakti hon to maa ka naam nahi, edge ka number yaad rakho.
### Q25.1
```python
import heapq

def signal(n, taar, shuru):
    g = {i: [] for i in range(n)}
    for a, b, t in taar:
        g[a].append((b, t))
    doori, h = {}, [(0, shuru)]
    while h:
        d, a = heapq.heappop(h)
        if a in doori:
            continue
        doori[a] = d                       # nikla to pakka
        for b, t in g[a]:
            if b not in doori:
                heapq.heappush(h, (d + t, b))
    return max(doori.values()) if len(doori) == n else -1

print(signal(4, [(1, 0, 1), (1, 2, 1), (2, 3, 1)], 1),
      signal(2, [(0, 1, 5)], 1))

import random
r = random.Random(1)
for _ in range(300):                       # Bellman-Ford se milao
    n = r.randint(1, 6)
    taar = [(a, b, r.randint(0, 9)) for a in range(n) for b in range(n)
            if a != b and r.random() < 0.4]
    d = [0] + [10**9] * (n - 1)
    for _ in range(n):
        for a, b, t in taar:
            d[b] = min(d[b], d[a] + t)
    assert signal(n, taar, 0) == (max(d) if max(d) < 10**8 else -1)
print("300 sahi")
```
Jawab = sabse door wale ki doori. Yeh Dijkstra ka chhota roop hai: `doori` mein tabhi likho jab heap se nikle.
### Q25.2
```python
import random

def flight(n, udaan, a, b, k):
    inf = float("inf")
    d = [inf] * n
    d[a] = 0
    for _ in range(k + 1):                 # k stop = k+1 udaan
        naya = d[:]                        # pichhle chakkar se hi
        for x, y, rs in udaan:
            naya[y] = min(naya[y], d[x] + rs)
        d = naya
    return d[b] if d[b] < inf else -1

def dheema(n, udaan, a, b, k):
    if a == b:
        return 0
    if k < 0:
        return float("inf")
    return min((rs + dheema(n, udaan, y, b, k - 1)
                for x, y, rs in udaan if x == a), default=float("inf"))

u = [(0, 1, 100), (1, 2, 100), (0, 2, 500)]
print(flight(3, u, 0, 2, 1), flight(3, u, 0, 2, 0))
r = random.Random(1)
for _ in range(300):
    n = r.randint(2, 5)
    u = [(x, y, r.randint(1, 20)) for x in range(n) for y in range(n)
         if x != y and r.random() < 0.4]
    k = r.randint(0, 3)
    s = dheema(n, u, 0, n - 1, k)
    assert flight(n, u, 0, n - 1, k) == (-1 if s == float("inf") else s)
print("300 sahi")
```
Yeh Bellman-Ford hai jo sirf k + 1 chakkar chala. `d[:]` ki copy na ho to ek hi chakkar mein do udaan gin sakti hain.
### Q25.3
```python
import heapq
import random

def mehnat(h):
    R, C = len(h), len(h[0])
    best, line = {(0, 0): 0}, [(0, 0, 0)]
    while line:
        m, y, x = heapq.heappop(line)
        if (y, x) == (R - 1, C - 1):
            return m
        if m > best[y, x]:
            continue
        for b, a in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
            if 0 <= b < R and 0 <= a < C:
                k = max(m, abs(h[b][a] - h[y][x]))     # jod nahi, max
                if k < best.get((b, a), 10**9):
                    best[b, a] = k
                    heapq.heappush(line, (k, b, a))

def dheema(h):                       # had badhate jao, BFS se dekho
    R, C, had = len(h), len(h[0]), 0
    while True:
        dekhe, line = {(0, 0)}, [(0, 0)]
        for y, x in line:
            for b, a in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
                if (0 <= b < R and 0 <= a < C and (b, a) not in dekhe
                        and abs(h[b][a] - h[y][x]) <= had):
                    dekhe.add((b, a))
                    line.append((b, a))
        if (R - 1, C - 1) in dekhe:
            return had
        had += 1

print(mehnat([[1, 2, 2], [3, 8, 2], [5, 3, 5]]))
r = random.Random(1)
for _ in range(200):
    C = r.randint(1, 4)
    h = [[r.randint(0, 9) for _ in range(C)] for _ in range(r.randint(1, 4))]
    assert mehnat(h) == dheema(h)
print("200 sahi")
```
Dijkstra jod par hi nahi, har us keemat par chalta hai jo aage badhne se ghatti nahi. `dheema` ko binary search laga do to woh bhi achha jawab hai.
### Q25.4
```python
import heapq
import random

def kitne_raaste(g, a, b):
    doori, tareeke, h = {a: 0}, {a: 1}, [(0, a)]
    while h:
        d, x = heapq.heappop(h)
        if d > doori[x]:
            continue
        for y, k in g[x]:
            n = d + k
            if n < doori.get(y, float("inf")):
                doori[y], tareeke[y] = n, tareeke[x]    # naya sabse chhota
                heapq.heappush(h, (n, y))
            elif n == doori[y]:
                tareeke[y] += tareeke[x]                # utna hi achha
    return tareeke.get(b, 0)

def dheema(g, a, b):
    sab = []
    def chalo(x, d, dekhe):
        if x == b:
            sab.append(d)
            return
        for y, k in g[x]:
            if y not in dekhe:
                chalo(y, d + k, dekhe | {y})
    chalo(a, 0, {a})
    return sab.count(min(sab)) if sab else 0

g = {0: [(1, 1), (2, 1)], 1: [(3, 1)], 2: [(3, 1)], 3: []}
print(kitne_raaste(g, 0, 3))
r = random.Random(1)
for _ in range(300):
    n = r.randint(2, 6)
    g = {a: [(b, r.randint(1, 3)) for b in range(n)
             if a != b and r.random() < 0.5] for a in range(n)}
    assert kitne_raaste(g, 0, n - 1) == dheema(g, 0, n - 1)
print("300 sahi")
```
Keemat 0 wali edge ho to yeh ginti galat ho sakti hai, isliye yahan sab kam se kam 1.
### Q25.5
```python
from math import log

def munafa(rate):
    """rate[a][b] = 1 a ke badle kitne b (nakli rate)"""
    naam = list(rate)
    d = dict.fromkeys(naam, 0.0)            # sab se ek saath shuru
    for _ in naam:
        hila = False
        for a in naam:
            for b, x in rate[a].items():
                if d[a] - log(x) < d[b] - 1e-9:
                    d[b] = d[a] - log(x)
                    hila = True
        if not hila:
            return False
    return True

theek = {"RS": {"A": 0.5}, "A": {"RS": 1.9, "B": 2}, "B": {"RS": 0.9}}
chalaak = {"RS": {"A": 0.5}, "A": {"RS": 1.9, "B": 2}, "B": {"RS": 1.1}}
print(munafa(theek), munafa(chalaak))

import random
from itertools import permutations
from math import prod
r, haan = random.Random(1), 0
for _ in range(300):
    n = r.randint(2, 4)
    rate = {a: {b: r.choice([0.5, 0.7, 0.9, 1.3]) for b in range(n)
                if a != b} for a in range(n)}
    sach = any(prod(rate[a][b] for a, b in zip(p, p[1:] + p[:1])) > 1
               for k in range(2, n + 1) for p in permutations(range(n), k))
    assert munafa(rate) == sach
    haan += sach
print("300 table sahi,", haan, "mein munafa")
```
Guna 1 se bada chahiye: 0.5 x 2 x 1.1 = 1.1. `log` guna ko jod banata hai, aur minus lagane se "bada guna" = "negative cycle". `1e-9` float ki chhoti galti se bachne ke liye. Asli bazaar mein fees yeh munafa kha jaati hai.
### Q26.1
```python
from dsu import DSU

def hilao(n, taar):
    if len(taar) < n - 1:
        return -1                      # taar hi kam hain
    d = DSU(range(n))
    for a, b in taar:
        d.union(a, b)
    return d.toli - 1

print(hilao(4, [(0, 1), (0, 2), (1, 2)]), hilao(6, [(0, 1), (0, 2)]))

import random
from itertools import combinations
r = random.Random(1)
for _ in range(100):
    n = r.randint(2, 4)
    sab = list(combinations(range(n), 2))
    taar = r.sample(sab, r.randint(0, len(sab)))
    def juda(t):
        d = DSU(range(n))
        for a, b in t:
            d.union(a, b)
        return d.toli == 1
    sach = min((len(set(taar) - set(t)) for t in
                combinations(sab, len(taar)) if juda(t)), default=-1)
    assert hilao(n, taar) == sach
print("100 network sahi")
```
k toliyan jodne ko k - 1 taar. Kul taar n - 1 ya zyada hon to extra (cycle wale) hamesha kaafi milte hain.
### Q26.2
```python
from dsu import DSU

def extra(edges):
    d = DSU({x for e in edges for x in e})
    for a, b in edges:
        if not d.union(a, b):
            return a, b

print(extra([(1, 2), (1, 3), (2, 3)]))
print(extra([(1, 2), (2, 3), (3, 4), (1, 4), (1, 5)]))

import random
r = random.Random(1)
for _ in range(300):
    n = r.randint(3, 8)
    e = [(r.randrange(i), i) for i in range(1, n)]        # ek ped
    e.append(r.choice([(a, b) for b in range(n) for a in range(b)
                       if (a, b) not in e]))
    r.shuffle(e)
    def ped(t):
        d = DSU(range(n))
        return all([d.union(a, b) for a, b in t])
    assert extra(e) == [x for x in e if ped([y for y in e if y != x])][-1]
print("300 sahi")
```
Jis edge ne pehle se judi hui jodi ko joda, wahi cycle banati hai. Extra edge ek hi hai, to pehli aisi edge hi list ki aakhri cycle wali edge hai.
### Q26.3
```python
import random

class Zameen:
    def __init__(self):
        self.maa, self.taapu = {}, 0

    def find(self, x):
        while self.maa[x] != x:
            self.maa[x] = self.maa[self.maa[x]]   # aadha compression
            x = self.maa[x]
        return x

    def aayi(self, r, c):
        if (r, c) not in self.maa:
            self.maa[r, c] = (r, c)
            self.taapu += 1
            for b in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)):
                if b in self.maa and self.find(b) != self.find((r, c)):
                    self.maa[self.find(b)] = self.find((r, c))
                    self.taapu -= 1
        return self.taapu

z = Zameen()
print([z.aayi(*p) for p in [(0, 0), (0, 2), (2, 2), (0, 1), (1, 2)]])

def dheema(khaane):
    baaki, k = set(khaane), 0
    while baaki:
        k, line = k + 1, [baaki.pop()]
        for y, x in line:
            for b in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
                if b in baaki:
                    baaki.remove(b)
                    line.append(b)
    return k

r = random.Random(1)
for _ in range(100):
    z, sab = Zameen(), []
    for _ in range(15):
        p = (r.randrange(5), r.randrange(5))
        sab.append(p)
        assert z.aayi(*p) == dheema(sab)
print("100 naksha, har kadam sahi")
```
Naya khaana +1 taapu, har alag padosi toli -1. BFS se har baar dobara ginna padta. Yahan Union-Find chamakta hai: naye jod aate ja rahe hain.
### Q26.4
```python
import random
from dsu import DSU

def kharcha(p):                           # Prim, bina heap: O(n²)
    n, andar, kul = len(p), set(), 0
    paas = [float("inf")] * n
    if n:
        paas[0] = 0
    for _ in range(n):
        a = min((i for i in range(n) if i not in andar),
                key=paas.__getitem__)
        andar.add(a)
        kul += paas[a]
        for b in range(n):
            if b not in andar:
                k = abs(p[a][0] - p[b][0]) + abs(p[a][1] - p[b][1])
                paas[b] = min(paas[b], k)
    return kul

def kruskal(p):
    n = len(p)
    d, kul = DSU(range(n)), 0
    for k, a, b in sorted(
            (abs(p[a][0] - p[b][0]) + abs(p[a][1] - p[b][1]), a, b)
            for a in range(n) for b in range(a)):
        if d.union(a, b):
            kul += k
    return kul

print(kharcha([(0, 0), (2, 2), (3, 10), (5, 2), (7, 0)]))
r = random.Random(1)
for _ in range(300):
    p = [(r.randint(0, 9), r.randint(0, 9)) for _ in range(r.randint(0, 9))]
    assert kharcha(p) == kruskal(p)
print("300 sahi")
```
Yahan har jodi edge hai, E = n²/2. Kruskal O(n² log n), bina heap ka Prim O(n²). Ghane graph mein seedha Prim jeetta hai.
### Q26.5
```python
from dsu import DSU

def sach(lines):
    d = DSU({c for s in lines for c in (s[0], s[-1])})
    for s in lines:
        if s[1:3] == "==":
            d.union(s[0], s[-1])
    return all(d.find(s[0]) != d.find(s[-1])
               for s in lines if s[1:3] == "!=")

print(sach(["a==b", "b==c", "a!=d"]), sach(["a==b", "c!=a", "b==c"]))

import random
from itertools import product
r = random.Random(1)
for _ in range(300):
    lines = [r.choice("abcd") + r.choice(["==", "!="]) + r.choice("abcd")
             for _ in range(r.randint(1, 6))]
    dheema = any(all((v[s[0]] == v[s[-1]]) == (s[1] == "=") for s in lines)
                 for v in (dict(zip("abcd", p))
                           for p in product(range(4), repeat=4)))
    assert sach(lines) == dheema
print("300 sahi")
```
Do chakkar zaroori: pehle **saare** `==`, phir `!=`. Ek hi chakkar mein doosra example galat pass ho jata.
### R5.1
List: 10,000 x 50 = 5 lakh khaane. Matrix: 10 crore, jinme 99% se zyada 0. List lo.
### R5.2
Jab har edge ki keemat barabar ho. Alag keemat par kam **kadam** wala raasta deta hai, sasta nahi.
### R5.3
"Dekha hua" do tarah ka hai: abhi ke raaste par (grey), ya poora ho chuka (kaala). Grey par wapas aana cycle hai, kaale par aana nahi. Do rang mein dono mil jaate aur jhootha cycle milta.
### R5.4
`A->B 2`, `A->C 5`, `C->B -4`. Dijkstra B ko 2 par pakka kar deta hai, jabki C se hokar 1 hai. Woh maanta hai ki aage badhne se keemat kabhi nahi ghatti.
### R5.5
(a) BFS, node = `(station, line)` (b) Dijkstra (c) topological sort (d) MST (e) Union-Find.
### R5.6
```python
import random
from collections import deque

def doctor_doori(m):
    R, C = len(m), len(m[0])
    d = {(r, c): 0 for r in range(R) for c in range(C) if m[r][c] == "D"}
    q = deque(d)
    while q:
        y, x = q.popleft()
        for b in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
            if (0 <= b[0] < R and 0 <= b[1] < C and b not in d
                    and m[b[0]][b[1]] == "."):
                d[b] = d[y, x] + 1
                q.append(b)
    return d

m = ["D.#.", "...D", ".#.."]
d = doctor_doori(m)
for r in range(3):
    print(*(d.get((r, c), "#") for c in range(4)))

def akela(m, s):                       # ek khaane se BFS
    dekhe, line = {s: 0}, [s]
    for y, x in line:
        if m[y][x] == "D":
            return dekhe[y, x]
        for b in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
            if (0 <= b[0] < len(m) and 0 <= b[1] < len(m[0])
                    and b not in dekhe and m[b[0]][b[1]] != "#"):
                dekhe[b] = dekhe[y, x] + 1
                line.append(b)

r = random.Random(1)
for _ in range(300):
    C = r.randint(1, 5)
    m = ["".join(r.choices("D...#", k=C)) for _ in range(r.randint(1, 5))]
    d = doctor_doori(m)
    assert all(d.get((y, x)) == akela(m, (y, x))
               for y in range(len(m)) for x in range(C) if m[y][x] != "#")
print("300 naksha sahi")
```
Ulta socho: mareez se doctor nahi, saare **doctor se ek saath** BFS. Har khaane se alag BFS O(khaane²) hota, yeh O(khaane) hai.
### R5.7
```python
import random

def surakshit(g):
    rang = {}
    def theek(a):
        if a in rang:
            return rang[a] == "kaala"
        rang[a] = "grey"
        if all(theek(b) for b in g[a]):
            rang[a] = "kaala"              # sab raaste khatam hote hain
            return True
        return False                       # grey hi rahega
    return [a for a in g if theek(a)]

print(surakshit({0: [1, 2], 1: [2, 3], 2: [5], 3: [0], 4: [5], 5: [],
                 6: []}))

def dheema(g):                             # n+1 kadam chal paye = phansa
    ok = []
    for s in g:
        abhi = {s}
        for _ in g:
            abhi = {b for a in abhi for b in g[a]}
        if not abhi:
            ok.append(s)
    return ok

r = random.Random(1)
for _ in range(500):
    n = r.randint(1, 6)
    g = {a: [b for b in range(n) if r.random() < 0.25] for a in range(n)}
    assert surakshit(g) == dheema(g)
print("500 graph sahi")
```
### R5.8
0 keemat wala node utna hi paas hai jitna abhi wala, isliye aage. 1 wala ek kadam door, isliye peeche. Deque hamesha doori ke kram mein rehti hai, heap ka kaam muft mein.
### P5
```python file=shehar.py
import heapq
from collections import defaultdict
from dsu import DSU

TAREEKE = {      # (minute, rupaye, badla) -> heap mein tulna ki keemat
    "tez": lambda m, rs, badla: (m, rs),
    "sasta": lambda m, rs, badla: (rs, m),
    "badlaav": lambda m, rs, badla: (badla, m),
}

class Shehar:
    def __init__(self, sadak):
        self.sadak, self.bandh = list(sadak), set()
        self.g = defaultdict(list)
        for a, b, s, m, rs in self.sadak:
            self.g[a].append((b, s, m, rs))
            self.g[b].append((a, s, m, rs))

    def band(self, a, b):
        self.bandh.add(frozenset((a, b)))

    def khol(self, a, b):
        self.bandh.discard(frozenset((a, b)))

    def _padosi(self, a):
        for b, s, m, rs in self.g[a]:
            if frozenset((a, b)) not in self.bandh:
                yield b, s, m, rs

    def raasta(self, a, b, tareeka):
        """O(E log E), state = (jagah, sawaari)"""
        keemat = TAREEKE[tareeka]
        h, n = [((0, 0), 0, a, "", 0, 0, 0, None)], 0
        pakka = set()
        while h:
            _, _, x, s, m, rs, badla, pichhla = heapq.heappop(h)
            if (x, s) in pakka:
                continue
            pakka.add((x, s))
            yahan = (x, s, pichhla)
            if x == b:
                return m, rs, badla, self._likho(yahan)
            for y, t, dm, drs in self._padosi(x):
                if (y, t) not in pakka:
                    k = badla + (s not in ("", t))
                    n += 1                    # barabar par faisla
                    heapq.heappush(h, (
                        keemat(m + dm, rs + drs, k), n, y, t,
                        m + dm, rs + drs, k, yahan))
        return None

    @staticmethod
    def _likho(yahan):
        out = []
        while yahan:
            x, s, yahan = yahan
            out.append(str(x))
            if s:
                out.append(f"-{s}->")
        return " ".join(reversed(out))

    def toliyan(self):
        d = DSU(self.g)
        for a in self.g:
            for b, *_ in self._padosi(a):
                d.union(a, b)
        return d.toli

    def zaroori(self):                        # O(E x E)
        abhi, out = self.toliyan(), []
        for jodi in sorted({tuple(sorted(s[:2])) for s in self.sadak}):
            if frozenset(jodi) in self.bandh:
                continue
            self.band(*jodi)
            if self.toliyan() > abhi:
                out.append(jodi)
            self.khol(*jodi)
        return out
```
```python
import random
from shehar import TAREEKE, Shehar

s = Shehar([("Ghar", "Station", "auto", 9, 20),
            ("Station", "Office", "metro", 12, 15),
            ("Ghar", "Mandi", "bus", 20, 5),
            ("Mandi", "Office", "bus", 25, 5),
            ("Station", "Mandi", "bus", 8, 5),
            ("Office", "Mall", "auto", 6, 10)])

def dikhao(a, b):
    print(f"{a} -> {b}")
    for t in TAREEKE:
        r = s.raasta(a, b, t)
        if r is None:
            print(f"  {t:<8}: raasta nahi")
        else:
            m, rs, k, p = r
            print(f"  {t:<8}: {m} min, Rs {rs}, {k} badlaav\n"
                  f"            {p}")

dikhao("Ghar", "Office")
s.band("Station", "Office")
print("Station-Office band hua:", s.raasta("Ghar", "Office", "tez")[:2])
s.khol("Station", "Office")
print("toliyan:", s.toliyan(), "| zaroori sadak:", s.zaroori())
s.band("Office", "Mall")
print("Mall tak:", s.raasta("Ghar", "Mall", "tez"),
      "| toliyan:", s.toliyan())

def dheema(s, a, b, keemat):                 # har seedha raasta
    best = None
    def chalo(x, sw, m, rs, k, dekhe):
        nonlocal best
        if x == b:
            v = keemat(m, rs, k)
            best = v if best is None else min(best, v)
            return
        for y, t, dm, drs in s._padosi(x):
            if y not in dekhe:
                chalo(y, t, m + dm, rs + drs, k + (sw not in ("", t)),
                      dekhe | {y})
    chalo(a, "", 0, 0, 0, {a})
    return best

r, nahi = random.Random(1), 0
for _ in range(300):
    n = r.randint(2, 5)
    sadak = [(a, b, r.choice(["bus", "auto"]), r.randint(1, 9),
              r.randint(1, 9)) for a in range(n) for b in range(a)
             for _ in range(2) if r.random() < 0.45]
    x = Shehar(sadak)
    if n > 2:
        x.band(0, 1)
    for t, keemat in TAREEKE.items():
        mila, sach = x.raasta(0, n - 1, t), dheema(x, 0, n - 1, keemat)
        assert (mila and keemat(*mila[:3])) == sach
        nahi += mila is None
print("300 shehar x 3 tareeke sahi, raasta nahi tha:", nahi)
```
Teeno tareeke ek hi Dijkstra se, sirf keemat ka tuple badla. Tuple jod par bhi chalta hai, kyunki aage badhne se koi hissa ghatta nahi. State mein sawaari na rakhte to "badlaav" galat aata: ek jagah bus se pahunchna aur auto se pahunchna, aage ke liye do alag baatein hain. `zaroori` seedha tareeka hai; bade shehar ke liye Tarjan ka O(V + E) tareeka padho.

Extra: A* mein heap ki keemat mein `andaza` jodo, par `m` mein nahi. Andaza = seedhi doori / sabse tez sawaari ki raftaar; isse asli samay kabhi kam nahi hoga, isliye jawab sahi rehta hai.
