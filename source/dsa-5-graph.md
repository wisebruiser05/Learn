# Part 5: Graph

## 23. Graph kya hai: kaun kiska dost

### Kahani
Riya ne kagaz par class ke bachchon ke naam likhe aur doston ke beech line kheenchi. Ab sawaal shuru: "Zoya tak chitthi pahunchani hai, sirf dost ke haath. Kitne haath lagenge?" "Class mein kitni toliyan hain jo aapas mein judi hi nahi?" Yeh kagaz ek **graph** hai. Gali ka naksha, internet, metro, sab yahi kagaz hain.

### Matlab kya hai
- **Node** (vertex) = gola, yahan bachcha. **Edge** = line, yahan dosti.
- **Directed** = ek taraf ki line (Instagram follow). **Undirected** = dono taraf (dosti).
- **Weighted** = line par number (kilometre, kiraya).
- **Degree** = ek node se kitni line. **Path** = raasta. **Cycle** = raasta jo wapas wahin aaye.
- **Connected component** = ek toli, jisme sab ek doosre tak pahunch sakte hain.
- **V** = nodes, **E** = edges.
- **Adjacency list** = har node ke padosiyon ki list. **Adjacency matrix** = V x V ka table, 1 matlab line hai.
- **BFS** = paas wale pehle (queue). **DFS** (Depth First Search) = ek raaste par ant tak, phir wapas (stack ya recursion).

```text
 Riya --- Aman --- Zoya        list:  Riya: Aman, Dev
   |        |                         Aman: Riya, Dev, Zoya
  Dev ------+                         ...
                               toli 1: Riya Aman Dev Zoya
 Chhotu --- Mithu              toli 2: Chhotu Mithu
```

| | List | Matrix |
|---|---|---|
| jagah | O(V + E) | O(V²) |
| "a-b line hai?" | O(degree) | O(1) |
| ek ke saare padosi | O(degree) | O(V) |
| kab lo | lagbhag hamesha | chhota ya bahut ghana graph |

BFS aur DFS dono: time O(V + E), space O(V).

### Code
Graph banao, dono roop mein:

```python
from collections import defaultdict

dosti = [("Riya", "Aman"), ("Aman", "Zoya"), ("Riya", "Dev"),
         ("Aman", "Dev"), ("Chhotu", "Mithu")]
g = defaultdict(list)
for a, b in dosti:
    g[a].append(b)
    g[b].append(a)              # undirected: dono taraf

for k, v in g.items():
    print(f"{k:<7}", v)

naam = sorted(g)
print("\nmatrix:", naam)
for a in naam:
    print(f"{a:<7}", *(int(b in g[a]) for b in naam))
```

**BFS, DFS aur toliyan:**

```python file=graph.py
from collections import deque

def bfs(g, shuru):
    """har node ki doori, aur woh kahan se aaya"""
    doori, se, q = {shuru: 0}, {shuru: None}, deque([shuru])
    while q:
        a = q.popleft()
        for b in g[a]:
            if b not in doori:
                doori[b], se[b] = doori[a] + 1, a
                q.append(b)
    return doori, se

def raasta(se, tak):
    if tak not in se:
        return None
    out = []
    while tak is not None:
        out.append(tak)
        tak = se[tak]
    return out[::-1]

def dfs(g, shuru):
    dekhe, kram, stack = set(), [], [shuru]
    while stack:
        a = stack.pop()
        if a in dekhe:
            continue
        dekhe.add(a)
        kram.append(a)
        stack.extend(reversed(g[a]))     # pehla padosi pehle nikle
    return kram

def toliyan(g):
    dekhe, out = set(), []
    for a in g:
        if a not in dekhe:
            toli = dfs(g, a)
            dekhe.update(toli)
            out.append(toli)
    return out

def random_graph(r, n, m, directed=False):
    g = {i: [] for i in range(n)}
    jodi = [(a, b) for a in range(n) for b in range(n)
            if a != b and (directed or a < b)]
    for a, b in r.sample(jodi, min(m, len(jodi))):
        g[a].append(b)
        if not directed:
            g[b].append(a)
    return g
```

```python
import random
from itertools import permutations
from graph import bfs, dfs, raasta, random_graph, toliyan

g = {"Riya": ["Aman", "Dev"], "Aman": ["Riya", "Dev", "Zoya"],
     "Dev": ["Riya", "Aman"], "Zoya": ["Aman"],
     "Chhotu": ["Mithu"], "Mithu": ["Chhotu"]}
doori, se = bfs(g, "Riya")
print("BFS doori:", doori)
print("Riya se Zoya:", raasta(se, "Zoya"))
print("DFS kram:", dfs(g, "Riya"))
print("toliyan:", toliyan(g))

def dheema(g, s, t):                    # har seedha raasta aazmao
    baaki = [x for x in g if x not in (s, t)]
    for k in range(len(baaki) + 1):
        for beech in permutations(baaki, k):
            p = (s, *beech, t)
            if all(b in g[a] for a, b in zip(p, p[1:])):
                return k + 1

r = random.Random(1)
for _ in range(200):
    n = r.randint(2, 6)
    g = random_graph(r, n, r.randint(0, 8))
    doori, se = bfs(g, 0)
    for t in range(1, n):
        assert doori.get(t) == dheema(g, 0, t)
        p = raasta(se, t)
        assert p is None or len(p) - 1 == doori[t]
    assert set(dfs(g, 0)) == set(doori)
print("200 graph, BFS hamesha sabse chhota raasta")
```

**Sawaal 1: grid bhi graph hai.** Naksha: `#` zameen, `.` paani. Kitne taapu? Har khaana ek node, chaar taraf ke padosi edges. List banani hi nahi padti. (Mashhoor naam: Number of Islands.)

```python
import random

def taapu(naksha):
    g = [list(row) for row in naksha]
    R, C, kitne = len(g), len(g[0]), 0
    for r in range(R):
        for c in range(C):
            if g[r][c] != "#":
                continue
            kitne += 1
            stack = [(r, c)]
            g[r][c] = "."                    # dooba do: dekha hua
            while stack:
                y, x = stack.pop()
                for b, a in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
                    if 0 <= b < R and 0 <= a < C and g[b][a] == "#":
                        g[b][a] = "."
                        stack.append((b, a))
    return kitne

naksha = ["##..#",
          "#...#",
          "..#..",
          ".##.#"]
print("taapu:", taapu(naksha))

def dheema(naksha):                          # number phailao
    z = {(r, c): (r, c) for r, row in enumerate(naksha)
         for c, x in enumerate(row) if x == "#"}
    hila = True
    while hila:
        hila = False
        for r, c in z:
            for b in ((r + 1, c), (r, c + 1)):
                if b in z and z[b] != z[r, c]:
                    z[b] = z[r, c] = min(z[b], z[r, c])
                    hila = True
    return len(set(z.values()))

r = random.Random(1)
for _ in range(500):
    C = r.randint(1, 6)
    n = ["".join(r.choices("#.", k=C)) for _ in range(r.randint(1, 6))]
    assert taapu(n) == dheema(n)
print("500 naksha sahi")
```

**Sawaal 2: bhool bhulaiya ka sabse chhota raasta.** S se E tak, raasta bana kar dikhao:

```python
import random
from collections import deque

m = ["S.#....",
     "..#.##.",
     "#...#..",
     "..#...E"]

def chalo(m):
    R, C = len(m), len(m[0])
    jagah = {m[r][c]: (r, c) for r in range(R) for c in range(C)}
    se, q = {jagah["S"]: None}, deque([jagah["S"]])
    while q:
        y, x = q.popleft()
        if (y, x) == jagah["E"]:
            break
        for b in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
            if (0 <= b[0] < R and 0 <= b[1] < C and b not in se
                    and m[b[0]][b[1]] != "#"):
                se[b] = (y, x)
                q.append(b)
    if jagah["E"] not in se:
        return None, m                       # raasta hai hi nahi
    p, k = se[jagah["E"]], 1
    g = [list(row) for row in m]
    while p and p != jagah["S"]:
        g[p[0]][p[1]] = "o"
        p, k = se[p], k + 1
    return k, g

k, g = chalo(m)
print("kadam:", k)
for row in g:
    print("".join(row))

def dheema(m):                               # seedhe raaste, DFS
    z = {(r, c): x for r, row in enumerate(m) for c, x in enumerate(row)}
    def f(n, dekhe):
        if z.get(n, "#") == "#" or n in dekhe:
            return 99
        if z[n] == "E":
            return 0
        y, x = n
        return 1 + min(f(b, dekhe | {n}) for b in
                       ((y+1, x), (y-1, x), (y, x+1), (y, x-1)))
    k = f(next(n for n in z if z[n] == "S"), frozenset())
    return k if k < 90 else None

r = random.Random(1)
for _ in range(200):
    a = r.choices("..#", k=12)
    i, j = r.sample(range(12), 2)
    a[i], a[j] = "S", "E"
    n = ["".join(a[t:t + 4]) for t in (0, 4, 8)]
    assert chalo(n)[0] == dheema(n)
print("200 bhool bhulaiya sahi")
```

### Line by line
- Matrix aaina jaisi hai: `[a][b]` aur `[b][a]` same, kyunki dosti dono taraf hai. Zyadatar 0 hain, isi liye list jeetti hai. 10 lakh users ki matrix mein 10^12 khaane honge.
- BFS mein node ko queue mein **daalte waqt** `doori` mein likha. Nikaalte waqt likhte to ek node kai baar ghusta.
- `se` dict se raasta ulta chal kar banta hai. "Doori batao" ke baad interviewer "raasta bhi dikhao" zaroor poochta hai.
- DFS Riya, Aman, Dev, phir Zoya gaya: ek dost pakda aur gehra utra. BFS pehle Riya ke saare dost dekhta.
- **BFS sabse chhota raasta deta hai jab har edge ki keemat barabar ho.** DFS yeh vaada nahi karta. Keemat alag ho to Chapter 25.
- `toliyan` mein do loop hain, phir bhi O(V + E): har node ek hi toli mein ginta hai.
- `taapu` mein naksha ki copy badli, asli nahi. Khaane ko "dooba" dena hi `dekhe` set ka kaam kar gaya.

**Kaise pehchano?** Jahan "X se Y judta hai" ho wahan graph hai, chahe sawaal mein yeh shabd na ho: shabd badlo ek-ek akshar (Word Ladder), number tala ghumao, khaane ka naksha. Khud se poocho: **node kya hai, edge kya hai?** Jawab mil gaya to aadha kaam ho gaya.

| Chahiye | Lo |
|---|---|
| kam se kam kadam, barabar keemat | BFS |
| pahunch sakte hain? toliyan? | koi bhi |
| cycle, kram, saare raaste | DFS |
| kai jagah se ek saath phailna | BFS, sab shuru wale queue mein |

**Asli kaam mein:** "aap inhe jaante honge" (dost ka dost = doori 2), web crawler, garbage collector (kaunsi memory tak ab koi nahi pahunchta), microservices ka naksha.

### Galti mat karna
- `dekhe` bhoolna: cycle mein program ghoomta rahega.
- Undirected mein sirf ek taraf ki edge jodna.
- Akele node (jinki koi edge nahi) list mein aate hi nahi, agar graph sirf edges se banaya. "Kitni toliyan" galat aayega.
- Grid par recursion wala DFS: 1000 x 1000 par `RecursionError`. Stack ya BFS lo.

### Yaad rakho
Node kya, edge kya? Kam kadam to BFS. `dekhe` kabhi mat bhoolo.

### Practice
Q23.1 Sabse bade taapu mein kitne khaane hain? (Max Area of Island)
Q23.2 Tokri mein kuch santre sade hain. Har minute sada hua apne chaar padosi santre sada deta hai. Kitne minute mein sab? Kabhi nahi to -1. (Rotting Oranges)
Q23.3 Class ko do team mein baanto, dushman ek team mein na hon. Ho sakta hai? (Is Graph Bipartite)
Q23.4 "ghar" se "naam" tak, ek baar mein ek akshar, har beech ka shabd list mein. Kam se kam badlaav? (Word Ladder)
Q23.5 Graph ki poori copy banao jisme cycle bhi ho sakta hai. Node class ke saath. (Clone Graph)

## 24. Topological sort aur cycle: pehle moze, phir joote

### Kahani
School ke liye taiyaar hona hai. Moze se pehle joote nahi pehen sakte. Shirt se pehle tie nahi. Par moze pehle ya shirt, isse farak nahi. Riya ek line banati hai jisme har cheez apni zaroorat ke baad aati hai. Ab socho kisi ne likha: "tie se pehle coat, coat se pehle tie". Ab koi line ban hi nahi sakti. Yeh **cycle** hai.

### Matlab kya hai
- **DAG** (Directed Acyclic Graph) = teer wala graph, bina gol chakkar ke.
- **Topological sort** = aisi line jisme har teer aage ki taraf jaye. Ek se zyada sahi line ho sakti hain.
- **Indegree** = mujh par kitne teer aate hain, yaani mere kitne kaam pehle baaki hain.
- **Kahn** = jiska indegree 0 hai woh karo, uske teer mitao, dobara dekho.
- **DFS colours** (rang): **safed** = dekha nahi, **grey** = abhi iske andar hain, **kaala** = poora ho gaya. Grey se dobara takraye to **cycle**.
- **Course schedule** = isi sawaal ka mashhoor roop: "yeh subject lene se pehle woh".

```text
moze ----> joote            indegree: moze 0, shirt 0, pant 0
pant ----> joote                      joote 2, tie 1, coat 1
shirt ---> tie ---> coat
line: moze shirt pant tie joote coat   (ek sahi jawab)
```

| | Time | Space | Khaas |
|---|---|---|---|
| Kahn | O(V + E) | O(V) | cycle: line adhoori rahi |
| DFS rang | O(V + E) | O(V) | cycle ka raasta bhi de sakta hai |

### Code
```python file=topo.py
from collections import deque

def kahn(g):
    """g[a] = [b, ...]: a pehle, b baad mein. Cycle ho to None."""
    baaki = {a: 0 for a in g}
    for a in g:
        for b in g[a]:
            baaki[b] += 1
    q = deque(a for a in g if baaki[a] == 0)
    line = []
    while q:
        a = q.popleft()
        line.append(a)
        for b in g[a]:
            baaki[b] -= 1
            if baaki[b] == 0:          # sab zaroorat poori
                q.append(b)
    return line if len(line) == len(g) else None

def cycle(g):
    """DFS rang se: cycle ka raasta, ya None"""
    rang, raasta = dict.fromkeys(g, "safed"), []

    def chalo(a):
        rang[a] = "grey"
        raasta.append(a)
        for b in g[a]:
            if rang[b] == "grey":          # apne hi raaste par wapas
                return raasta[raasta.index(b):] + [b]
            if rang[b] == "safed" and (c := chalo(b)):
                return c
        raasta.pop()
        rang[a] = "kaala"
        return None

    for a in g:
        if rang[a] == "safed" and (c := chalo(a)):
            return c
    return None
```

```python
import random
from itertools import permutations
from topo import cycle, kahn

kapde = {"moze": ["joote"], "pant": ["joote"], "shirt": ["tie"],
         "tie": ["coat"], "joote": [], "coat": []}
print("line:", kahn(kapde))
kapde["coat"] = ["shirt"]
print("line:", kahn(kapde), "| cycle:", cycle(kapde))

def sahi_line(g, line):
    n = {a: i for i, a in enumerate(line)}
    return all(n[a] < n[b] for a in g for b in g[a])

r, gol = random.Random(1), 0
for _ in range(400):
    n = r.randint(1, 5)
    g = {a: [b for b in range(n) if a != b and r.random() < 0.25]
         for a in range(n)}
    line, c = kahn(g), cycle(g)
    ho_sakta = any(sahi_line(g, p) for p in permutations(range(n)))
    assert (line is not None) == ho_sakta == (c is None)
    if line:
        assert sahi_line(g, line)
    else:
        gol += 1
        assert c[0] == c[-1] and all(b in g[a] for a, b in zip(c, c[1:]))
print("400 graph,", gol, "mein cycle, sab sahi")
```

**Sawaal 1: kitne semester?** Har subject ek semester ka hai, ek saath kitne bhi le sakte ho, bas zaroorat poori ho. Kahn ko **manzil dar manzil** chalao. (Mashhoor naam: Parallel Courses.)

```python
import random

def semester(g):
    baaki = {a: 0 for a in g}
    for a in g:
        for b in g[a]:
            baaki[b] += 1
    abhi, out = [a for a in g if baaki[a] == 0], []
    while abhi:
        out.append(abhi)
        agla = []
        for a in abhi:
            for b in g[a]:
                baaki[b] -= 1
                if baaki[b] == 0:
                    agla.append(b)
        abhi = agla
    return out

g = {"maths": ["ML", "DSA"], "python": ["DSA", "ML", "API"],
     "DSA": ["interview"], "API": ["interview"], "ML": [],
     "interview": []}
for i, s in enumerate(semester(g), 1):
    print(f"semester {i}:", s)

def zanjeer(g, a):                      # a se shuru sabse lambi
    return 1 + max((zanjeer(g, b) for b in g[a]), default=0)

r = random.Random(1)
for _ in range(300):
    n = r.randint(1, 7)                 # teer sirf aage: cycle nahi
    g = {a: [b for b in range(a + 1, n) if r.random() < 0.4]
         for a in range(n)}
    assert len(semester(g)) == max(zanjeer(g, a) for a in g)
print("300 baar: semester = sabse lambi zanjeer")
```

**Library se.** Python mein `graphlib` hai, jo cycle par error deta hai. Dhyan: isme ulta likhte hain, "yeh kaam **in ke baad**":

```python fail
from graphlib import TopologicalSorter

ke_baad = {"joote": ["moze", "pant"], "tie": ["shirt"], "coat": ["tie"]}
print(list(TopologicalSorter(ke_baad).static_order()))

ke_baad["shirt"] = ["coat"]
list(TopologicalSorter(ke_baad).static_order())
```

### Line by line
- Kahn mein pehle moze, pant, shirt nikle: inka indegree 0 tha. `joote` tab aaya jab moze **aur** pant dono ho gaye.
- Cycle hone par bache hue sab ka indegree 0 kabhi nahi hota, queue khaali ho jaati hai. `len(line) == len(g)` isi ki jaanch hai.
- Rang do nahi, **teen** kyun? "Dekha hua" hone ka matlab cycle nahi: `A -> B, A -> C, B -> D, C -> D` mein D do baar milta hai, par cycle nahi. Cycle tabhi jab woh **abhi ke raaste** (grey) par ho.
- Undirected graph mein cycle alag tareeke se: `dekhe` hue par pahunche aur woh wahi nahi jahan se aaye. Ya Union-Find (Chapter 26).
- `semester` ki ginti = sabse lambi zaroorat ki zanjeer. Chahe kitne bhi log lage hon, isse jaldi nahi ho sakta. Project management mein ise **critical path** kehte hain.

**Kaise pehchano?** "Pehle yeh, phir woh", "zaroorat", "dependency", "kya sab poora ho sakta hai?", "kis kram mein". Turant DAG socho.

**Asli kaam mein:** build tools (Makefile, npm, Maven), CI/CD ke jobs ka kram (DevOps book Chapter 13-14), Terraform kis cheez ko pehle banaye (DevOps book Chapter 32), spreadsheet ke cell, database migration, git ka commit graph khud DAG hai, import ka gol chakkar.

### Galti mat karna
- Teer ki disha ulti samajhna. `(a, b)` mein "a se pehle b" hai ya "b se pehle a"? Ek chhota example likh kar pakka karo.
- Wahi dependency do baar list mein: indegree do baar badha, do baar ghata, theek hai. Par ek jagah set aur doosri jagah list kiya to hamesha atka rahega.
- "Sahi jawab" ko ek hi line maan kar test likhna. Test mein **niyam** jaancho, line nahi.

### Yaad rakho
Indegree 0 wala pehle. Line adhoori rahi to cycle hai.

### Practice
Q24.1 `n` subject aur `(baad, pehle)` ki jodiyan. Sab poore ho sakte hain? (Course Schedule)
Q24.2 Kai sahi line mein se ABC kram mein sabse chhoti do.
Q24.3 Har kaam ke minute diye hain, zaroorat bhi. Bahut saare log hain. Poora kaam kam se kam kitne minute? (Parallel Courses III)
Q24.4 Ajnabi bhasha ke shabd uske ABC kram mein lage hain. Akshar ka kram nikaalo: `["wrt", "wrf", "er", "ett", "rftt"]` se `"wertf"`. (Alien Dictionary)
Q24.5 Undirected graph mein cycle hai? DFS se, apne maa-baap ko chhod kar.

## 25. Sabse chhota raasta: auto wale bhaiya ka dimaag

### Kahani
Auto wale bhaiya ko ghar se station jaana hai. Seedhi sadak 10 minute ki hai, par gali se hokar 3 + 4 minute. Kam mod wala raasta hamesha tez nahi hota. Bhaiya ka tareeka: jo jagah **abhi tak sabse paas** hai, wahan se aage dekho. Us jagah ka samay ab pakka, kyunki kahin aur se hokar aana aur lamba hi hoga.

### Matlab kya hai
- **Relax** = "tum tak pahunchne ka naya raasta mila, purane se sasta hai kya?" Haan to likh do.
- **Dijkstra** = heap se sabse paas wala nikaalo, uske padosi relax karo. Minus keemat **nahi** chalti.
- **Bellman-Ford** = saari edges ko V-1 baar relax karo. Minus chalta hai. V-ve baar bhi sudhra to **negative cycle** hai.
- **Floyd-Warshall** = har node se har node, teen loop: "k se hokar jaana sasta hai?"
- **0-1 BFS** = keemat sirf 0 ya 1 ho to heap ki jagah deque: 0 wala aage, 1 wala peeche.
- **A\*** ("A star") = Dijkstra + andaza ki manzil kitni door hai (**heuristic**). Andaza asli se zyada na ho, to jawab sahi rehta hai.

```text
ghar --10-- station        ghar -> gali -> station = 3 + 4 = 7
   \        /
    3      4               BFS (kam mod) kahega 10 wala, 1 kadam
     \    /                Dijkstra kahega 7 wala
      gali
```

| Tareeka | Keemat kaisi | Kya deta hai | Time |
|---|---|---|---|
| BFS | sab barabar | ek se sab | O(V + E) |
| 0-1 BFS | 0 ya 1 | ek se sab | O(V + E) |
| Dijkstra | minus nahi | ek se sab | O(E log V) |
| Bellman-Ford | minus chalega | ek se sab, negative cycle | O(V x E) |
| Floyd-Warshall | minus chalega | sab se sab | O(V³) |
| A* | minus nahi | ek se ek | Dijkstra tak, aksar kam node |

### Code
```python file=raaste.py
import heapq

INF = float("inf")

def dijkstra(g, shuru):
    """g[a] = [(b, keemat), ...]"""
    doori, se = {a: INF for a in g}, {}
    doori[shuru] = 0
    h = [(0, shuru)]
    while h:
        d, a = heapq.heappop(h)
        if d > doori[a]:               # purani entry, chhodo
            continue
        for b, k in g[a]:
            if d + k < doori[b]:       # relax
                doori[b], se[b] = d + k, a
                heapq.heappush(h, (d + k, b))
    return doori, se

def bellman_ford(g, shuru):
    """(doori, negative cycle hai kya)"""
    doori = {a: INF for a in g}
    doori[shuru] = 0
    for baar in range(len(g)):
        hila = False
        for a in g:
            for b, k in g[a]:
                if doori[a] + k < doori[b]:
                    doori[b] = doori[a] + k
                    hila = True
        if not hila:
            return doori, False
    return doori, True                 # V-ve chakkar mein bhi hila

def floyd(g):
    d = {a: {b: INF for b in g} for a in g}
    for a in g:
        d[a][a] = 0
        for b, k in g[a]:
            d[a][b] = min(d[a][b], k)
    for k in g:                        # k sabse bahar wala loop!
        for a in g:
            for b in g:
                d[a][b] = min(d[a][b], d[a][k] + d[k][b])
    return d
```

```python
import random
from raaste import INF, bellman_ford, dijkstra, floyd

g = {"ghar": [("station", 10), ("gali", 3)],
     "gali": [("station", 4), ("mandir", 2)],
     "mandir": [("station", 1)], "station": []}
doori, se = dijkstra(g, "ghar")
print(doori)
p = ["station"]
while p[-1] in se:
    p.append(se[p[-1]])
print(" -> ".join(reversed(p)))

def dheema(g, a, tak, dekhe=frozenset()):   # har seedha raasta
    if a == tak:
        return 0
    return min((k + dheema(g, b, tak, dekhe | {a})
                for b, k in g[a] if b not in dekhe | {a}), default=INF)

r = random.Random(1)
for _ in range(300):
    n = r.randint(1, 6)
    g = {a: [(b, r.randint(0, 9)) for b in range(n)
             if a != b and r.random() < 0.4] for a in range(n)}
    d = dijkstra(g, 0)[0]
    assert d == bellman_ford(g, 0)[0] == floyd(g)[0]
    assert d == {t: dheema(g, 0, t) for t in g}
print("300 graph: Dijkstra = Bellman-Ford = Floyd = har raasta")
```

**Minus keemat.** Coupon wali sadak: jao to paise wapas. Dijkstra kahan phisalta hai?

```python
from raaste import bellman_ford

def dijkstra_ek_baar(g, shuru):       # kitaabi roop: ek baar pakka
    doori = {a: float("inf") for a in g}
    doori[shuru], pakka = 0, set()
    while len(pakka) < len(g):
        a = min((x for x in g if x not in pakka), key=doori.get)
        pakka.add(a)
        for b, k in g[a]:
            if b not in pakka:
                doori[b] = min(doori[b], doori[a] + k)
    return doori

g = {"A": [("B", 2), ("C", 5)], "B": [("D", 1)], "C": [("B", -4)],
     "D": []}
print("Dijkstra:    ", dijkstra_ek_baar(g, "A"))
print("Bellman-Ford:", bellman_ford(g, "A"))
g["D"] = [("C", 1)]                   # B -> D -> C -> B = 1 + 1 - 4
print("negative cycle?", bellman_ford(g, "A")[1])
```

**0-1 BFS aur A\*.** Naksha mein `.` khaali hai, `#` deewar jise todna 1 mehnat hai. Kam se kam kitni deewar todni padegi?

```python
import heapq
import random
from collections import deque

def padosi(m, y, x):
    for b, a in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
        if 0 <= b < len(m) and 0 <= a < len(m[0]):
            yield b, a

def todo(m):                                # 0-1 BFS
    ant = (len(m) - 1, len(m[0]) - 1)
    doori, q = {(0, 0): 0}, deque([(0, 0)])
    while q:
        n = q.popleft()
        for b in padosi(m, *n):
            k = m[b[0]][b[1]] == "#"
            if doori[n] + k < doori.get(b, 10**9):
                doori[b] = doori[n] + k
                (q.append if k else q.appendleft)(b)
    return doori[ant]

def kadam(m, andaza):                       # A*: # band, har kadam 1
    R, C = len(m), len(m[0])
    h, doori, dekhe = [(0, 0, (0, 0))], {(0, 0): 0}, 0
    while h:
        _, d, n = heapq.heappop(h)
        d = -d
        if d > doori[n]:
            continue
        dekhe += 1
        if n == (R - 1, C - 1):
            return d, dekhe
        for b in padosi(m, *n):
            if m[b[0]][b[1]] == "." and d + 1 < doori.get(b, 10**9):
                doori[b] = d + 1
                door = (R - 1 - b[0] + C - 1 - b[1]) if andaza else 0
                heapq.heappush(h, (d + 1 + door, -d - 1, b))
    return None, dekhe

print("todni padi:", todo([".#.", "##.", "..."]),
      todo(["...", "##.", "..."]))
khula = ["." * 20] * 20
print("Dijkstra (kadam, dekhe):", kadam(khula, andaza=False))
print("A*       (kadam, dekhe):", kadam(khula, andaza=True))

r = random.Random(1)
for _ in range(300):
    n = r.randint(2, 7)
    m = ["".join(r.choices("..#", k=n)) for _ in range(n)]
    m[0] = "." + m[0][1:]
    m[-1] = m[-1][:-1] + "."
    assert kadam(m, True)[0] == kadam(m, False)[0]
    assert (todo(m) == 0) == (kadam(m, False)[0] is not None)
print("300 naksha sahi")
```

### Line by line
- Ghar se station: seedha 10, gali se 7, par gali + mandir se 3 + 2 + 1 = 6. Dijkstra ne wahi diya.
- Python ke `heapq` mein purani entry badal nahi sakte. Isliye nayi daal di, aur nikalte waqt `d > doori[a]` se purani chhod di (**lazy delete**). Interview mein yahi roop likho.
- **Sahi kyun hai?** Heap se nikla node sabse paas hai. Kisi aur raaste se aata to pehle kisi aur (utne hi ya zyada door) node se hota, aur aage ki keemat minus nahi. To kam ho hi nahi sakta.
- Minus aate hi yeh daleel tooti: `B` ko 2 par pakka kiya, baad mein C se 5 - 4 = 1 mila. `D` bhi galat raha. Lazy wala roop chhote example mein minus par bhi sahi aa sakta hai, par uska time bahut bigad sakta hai aur negative cycle par kabhi nahi rukta. Minus dikhe to Bellman-Ford.
- Negative cycle ho to "sabse sasta" hota hi nahi: ghoomte raho, ghatta rahega.
- Floyd mein `k` **bahar** hona zaroori hai. Matlab: "ab tak sirf pehle k node ke beech se jaane ki ijaazat hai." Yeh DP hai.
- A* ne khule maidan mein bahut kam khaane dekhe, jawab wahi. Andaza (seedhi ginti ki doori) asli se kabhi zyada nahi, isliye jawab sahi. Barabar par aage wale ko pehle liya (`-d`), warna khule maidan mein faida nahi dikhta.

**Kaise pehchano?** "Kam se kam keemat / samay" + graph. Phir table: keemat barabar? 0-1? minus? sab jodiyan? Ek trick: "zyada se zyada `k` stop" ho to node = `(jagah, stop)` bana do, baaki code wahi. Is **state graph** se aadhe mushkil sawaal khulte hain.

**Asli kaam mein:** Maps (asli systems raaste pehle se taiyaar rakhte hain, tabhi itne tez), network router ka OSPF Dijkstra par hai, game mein dushman ka chalna A* se, currency ke chakkar mein munafa (arbitrage) negative cycle se.

### Galti mat karna
- Weighted graph par seedha BFS. Kam mod wala raasta milega, sasta nahi.
- Heap mein `(naam, doori)` likhna. Pehle **doori** honi chahiye.
- Floyd V = 5000 par: 125 arab kadam. Har node se Dijkstra chalao.
- Raasta hai hi nahi: `inf` ko user ko dikha dena.

### Yaad rakho
Barabar keemat BFS, plus keemat Dijkstra, minus Bellman-Ford, sab-se-sab Floyd.

### Practice
Q25.1 Ek node se signal chala. Sab tak pahunchne mein kitna samay? Koi chhoot jaye to -1. (Network Delay Time)
Q25.2 Sabse sasta flight, zyada se zyada `k` stop. (Cheapest Flights Within K Stops)
Q25.3 Pahaadi raasta: grid mein unchaai. Raaste ki mehnat = padosi khaanon ka **sabse bada** antar. Kam se kam mehnat? (Path With Minimum Effort)
Q25.4 Kitne alag sabse chhote raaste hain A se B? (Number of Ways to Arrive at Destination)
Q25.5 Currency rate ki table hai. Koi chakkar hai jisme ghoom kar paisa badh jaye? Guna ko jod mein badlo.

## 26. Union-Find aur MST: toliyan milao, taar bachao

### Kahani
Mele mein kai chhoti toliyan hain. Har toli ka ek mukhiya hai. "Kya Riya aur Dev ek hi toli mein hain?" Dono se poocho tumhara mukhiya kaun, naam same to haan. Do toli milti hain to ek mukhiya doosre ko apna mukhiya maan leta hai. Phir bijli wala aata hai: saare ghar taar se jodne hain, par taar **kam se kam** lage. Woh sabse chhota taar pehle uthata hai, aur dekhta hai ki dono ghar pehle se jude to nahi.

### Matlab kya hai
- **Union-Find** (DSU, Disjoint Set Union) = toliyon ka hisaab. `find(x)` = mukhiya, `union(a, b)` = toli milao.
- **Path compression** = mukhiya dhoondte waqt raaste ke sab ko seedha mukhiya se jod do, agli baar ek kadam.
- **Union by size** = chhoti toli badi mein mile, ulta nahi.
- **Spanning tree** = sab node jude hue, bina cycle ke, theek V - 1 edge.
- **MST** (Minimum Spanning Tree) = sabse sasta spanning tree.
- **Kruskal** = edges saste se mehnge, cycle na bane to le lo (Union-Find).
- **Prim** = ek ghar se shuru, hamesha sabse sasta taar jo naye ghar tak jaye (heap).

```text
find(4) se pehle:   1 <- 2 <- 3 <- 4       3 kadam ki galli
find(4) ke baad:    1 <- 2
                    1 <- 3                 sab seedhe mukhiya se
                    1 <- 4
```

| | Time |
|---|---|
| Union-Find, dono sudhaar | lagbhag O(1) har kaam (amortized, asli naam: inverse Ackermann) |
| Union-Find, koi sudhaar nahi | O(n) har kaam tak |
| Kruskal | O(E log E), sort ka |
| Prim (heap) | O(E log V) |

### Code
```python lib=dsu.py
class DSU:
    def __init__(self, cheezein):
        self.maa = {x: x for x in cheezein}
        self.size = dict.fromkeys(self.maa, 1)
        self.toli = len(self.maa)
        self.kadam = 0

    def find(self, x):
        jad = x
        while self.maa[jad] != jad:
            jad = self.maa[jad]
            self.kadam += 1
        while self.maa[x] != jad:           # path compression
            self.maa[x], x = jad, self.maa[x]
        return jad

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return False                    # pehle se ek toli
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.maa[b] = a                     # chhoti badi mein
        self.size[a] += self.size[b]
        self.toli -= 1
        return True
```

```python
import random
from dsu import DSU

d = DSU(["Riya", "Aman", "Dev", "Zoya", "Chhotu"])
d.union("Riya", "Aman"), d.union("Dev", "Zoya")
print("Riya-Dev ek toli?", d.find("Riya") == d.find("Dev"), d.toli)
d.union("Aman", "Zoya")
print("Riya-Dev ek toli?", d.find("Riya") == d.find("Dev"), d.toli)

class Seedha:                                # koi sudhaar nahi
    def __init__(self, n):
        self.maa, self.kadam = list(range(n)), 0
    def find(self, x):
        while self.maa[x] != x:
            x = self.maa[x]
            self.kadam += 1
        return x
    def union(self, a, b):
        self.maa[self.find(a)] = self.find(b)

for D in (Seedha(2000), DSU(range(2000))):
    for i in range(1999):
        D.union(0, i + 1)                    # kharab kram
    print(f"{type(D).__name__:<7} kadam {D.kadam}")

r = random.Random(1)
for _ in range(200):                         # rang badal kar milao
    d, rang = DSU(range(10)), list(range(10))
    for _ in range(12):
        a, b = r.randrange(10), r.randrange(10)
        assert d.union(a, b) == (rang[a] != rang[b])
        rang = [rang[b] if x == rang[a] else x for x in rang]
        assert d.toli == len(set(rang))
print("200 baar, toliyan sahi")
```

**Kruskal aur Prim**, har mumkin tree se milakar:

```python file=mst.py
import heapq
from dsu import DSU

def kruskal(n, edges):                       # (keemat, a, b)
    d, liye = DSU(range(n)), []
    for k, a, b in sorted(edges):
        if d.union(a, b):                    # cycle nahi bana
            liye.append((k, a, b))
    return liye if len(liye) == n - 1 else None

def prim(n, edges):
    g = {i: [] for i in range(n)}
    for k, a, b in edges:
        g[a].append((k, b))
        g[b].append((k, a))
    andar, kul, h = set(), 0, [(0, 0)]
    while h and len(andar) < n:
        k, a = heapq.heappop(h)
        if a in andar:
            continue
        andar.add(a)
        kul += k
        for e in g[a]:
            if e[1] not in andar:
                heapq.heappush(h, e)
    return kul if len(andar) == n else None
```

```python
import random
from itertools import combinations
from dsu import DSU
from mst import kruskal, prim

taar = [(4, 0, 1), (1, 1, 2), (3, 0, 2), (6, 2, 3), (2, 3, 4),
        (5, 1, 3)]
print("liye:", kruskal(5, taar))
print("kul taar:", sum(k for k, _, _ in kruskal(5, taar)), prim(5, taar))

def dheema(n, edges):
    best = None
    for c in combinations(edges, n - 1):
        d = DSU(range(n))
        if all(d.union(a, b) for _, a, b in c):
            kul = sum(k for k, _, _ in c)
            best = kul if best is None else min(best, kul)
    return best

r = random.Random(1)
for _ in range(300):
    n = r.randint(1, 5)
    e = [(r.randint(1, 9), a, b) for a in range(n) for b in range(a)
         if r.random() < 0.7]
    m = kruskal(n, e)
    kul = None if m is None else sum(k for k, _, _ in m)
    assert kul == prim(n, e) == dheema(n, e)
print("300 graph: Kruskal = Prim = har tree")
```

**Sawaal: ek hi aadmi ke kai khaate.** Har khaate mein naam aur email hain. Ek email saanjha to aadmi ek hi. Jodo. (Mashhoor naam: Accounts Merge.) Asli kaam mein ise "customer deduplication" kehte hain:

```python
from collections import defaultdict
from dsu import DSU

khaate = [["Riya", "r@x.in", "riya@y.in"], ["Aman", "a@x.in"],
          ["Riya", "riya@y.in", "r2@z.in"], ["Riya", "alag@x.in"]]

d, pehla = DSU(range(len(khaate))), {}
for i, (_, *emails) in enumerate(khaate):
    for e in emails:
        d.union(i, pehla.setdefault(e, i))    # is email ka pehla khaata

sab = defaultdict(set)
for i, (_, *emails) in enumerate(khaate):
    sab[d.find(i)].update(emails)
for i, emails in sorted(sab.items()):
    print(khaate[i][0], sorted(emails))
```

### Line by line
- `Seedha` mein kharab kram ne galli bana di: 2000 par lagbhag 20 lakh kadam. `DSU` mein 0 kadam: badi toli ka mukhiya kabhi nahi badla, to 0 khud hi mukhiya raha aur upar chadhna hi nahi pada. Do chhote sudhaar ka itna asar.
- `union` `False` lautata hai jab dono pehle se ek toli mein hon. Matlab yeh edge **cycle** banayegi. Yahi Kruskal ki jaan hai, aur undirected cycle ka ek line ka jawab bhi.
- **Lalchi hona sahi kyun?** Kisi bhi do hisson ke beech sabse sasta taar kisi na kisi sabse saste jaal mein hota hai (**cut property**). Mehnga taar rakha ho to sasta daalo, ek cycle banega, mehnga hata do: jaal juda raha, kharcha kam ya barabar. Wahi adla-badli wali daleel, Chapter 17.
- Kruskal ne 4 aur 6 wale taar chhode: unse pehle hi ghar jud chuke the.
- `accounts` mein do "Riya" alag rahi: naam same hona saboot nahi, email saanjha hona hai.

**Prim ya Kruskal?** Edges ki list mile ya graph halka ho to Kruskal. Ghana graph ya padosi list ho to Prim. Interview mein Kruskal chhota padta hai.

**Kaise pehchano?** "Kya jude hain?" + "naye jod aate ja rahe hain" to Union-Find. Ek hi baar poochna ho to BFS bhi chalega. "Sab ko sabse saste mein jodo" to MST. Dhyan: MST ek jagah se doosri ka **sabse chhota raasta nahi** deta.

**Asli kaam mein:** network ka taar, photo mein ek rang ke hisse dhoondna, duplicate customer, data ke dher (hierarchical clustering, ML book Chapter 49).

### Galti mat karna
- `maa[a] == maa[b]` se tulna. Mukhiya `find` se hi pata chalta hai.
- `union` mein `a` aur `b` ko jodna, unke **mukhiya** ko nahi.
- Union-Find toli **todna** nahi jaanta. Edge hatani ho to ulta samay chalao (aakhir se jodte jao), ya BFS dobara.

### Yaad rakho
Mukhiya poocho, mukhiya milao. Sasta taar pehle, cycle na bane.

### Practice
Q26.1 `n` computer aur taar ki list. Taar nikaal kar kahin aur laga sakte ho. Sab jodne ke liye kam se kam kitne taar hilaane? (Number of Operations to Make Network Connected)
Q26.2 Ek ped mein kisi ne ek extra edge jod di. Kaunsi hatayein? (Redundant Connection)
Q26.3 Taapu Union-Find se gino, aur ek-ek karke zameen aati jaye to har baar ginti batao. (Number of Islands II)
Q26.4 Points diye hain, kharcha = `|x1-x2| + |y1-y2|`. Sabko jodne ka kam se kam kharcha. (Min Cost to Connect All Points)
Q26.5 `a == b` aur `a != b` ki line hain. Sab ek saath sach ho sakti hain? (Satisfiability of Equality Equations)

## Revision Test 5

R5.1 Adjacency list aur matrix: 10,000 users, har ek ke 50 dost. Kitni jagah, kaunsa loge?
R5.2 BFS sabse chhota raasta kab deta hai, kab nahi?
R5.3 DFS mein do nahi teen rang kyun?
R5.4 Dijkstra minus edge par kyun toot-ta hai? 3 node ka example.
R5.5 Kaunsa tareeka: (a) kam se kam metro badalna, (b) sabse sasta toll, (c) npm install ka kram, (d) sab gaon ko pipe se jodna, (e) do user kabhi jude the ya nahi.
R5.6 Grid mein har khaali khaane se sabse paas ke doctor tak kitne kadam? Kai doctor hain. (Walls and Gates jaisa)
R5.7 Directed graph mein kaunse node "surakshit" hain, jahan se koi bhi raasta cycle mein nahi phansta? (Find Eventual Safe States)
R5.8 0-1 BFS mein `appendleft` kyun, `append` kyun?

## Project 5: Shehar ka Route Finder

**Goal:** Ek chhote shehar ka raasta dhoondne wala program: sabse tez, sabse sasta, kam se kam badlaav, band sadak ka dhyan, aur naksha text mein. Sab kuch brute force se jaancha hua.

**Kaise dikhega:**

```text
Ghar -> Office
  tez     : 21 min, Rs 35, 1 badlaav
            Ghar -auto-> Station -metro-> Office
  sasta   : 45 min, Rs 10, 0 badlaav
            Ghar -bus-> Mandi -bus-> Office
  badlaav : ...
Station-Office band hua: 42 min, Rs 30
toliyan: 1 | zaroori sadak: Mall-Office
Mall-Office band hua: Mall tak raasta nahi
```

**Niyam:**

- Sadak = `(a, b, sawaari, minute, rupaye)`, dono taraf.
- Ek hi Dijkstra, alag **keemat function** se. Teen baar code copy nahi.
- "Kam badlaav" mein state = `(jagah, sawaari)`. Pehli sawaari badlaav nahi ginti. Barabar badlaav par kam samay.
- Raasta na ho to saaf "raasta nahi", `inf` nahi.
- `band(a, b)` aur `khol(a, b)` se sadak hatao aur wapas lao.
- "Zaroori sadak" (**bridge**) = jise band karne par shehar do hisson mein toot jaye.

**Steps:**

1. `Shehar` class: sadak ki list aur `band` ka set.
2. `_padosi(jagah)`: band sadak chhod kar.
3. `raasta(a, b, tareeka)`: Dijkstra, state `(jagah, sawaari)`, keemat tuple mein.
4. `toliyan()`: Union-Find.
5. `zaroori()`: har sadak hata kar toliyan gino.
6. Random shehar par har seedha raasta ginne wale dheeme tareeke se milao.

**Extra challenge:** A* jodo: har jagah ke `(x, y)` ho aur andaza = seedhi doori / sabse tez sawaari. Kitne node kam dekhe, dikhao. Bridge O(V + E) mein bhi nikalte hain (Tarjan ka tareeka), padh kar jodo.
