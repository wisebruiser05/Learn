# Part 4: Ped

## 18. Binary tree: khaandaan ka naksha

### Kahani
Dadi ne deewar par khaandaan ka naksha banaya. Upar Pardada, neeche unke do bachche, unke neeche unke. Riya poochti hai: "Hum kitni peedhi hain? Mera aur Aman ka sabse paas ka saanjha bujurg kaun?" Dadi ulta ped dikhati hai: jad upar, patte neeche. Computer ka ped bhi aise hi ulta banta hai.

### Matlab kya hai
- **Tree** = node aur unke bachche, bina gol chakkar ke. **Root** = sabse upar. **Leaf** = jiska koi bachcha nahi.
- **Binary tree** = har node ke zyada se zyada **do** bachche: left aur right.
- **Depth** / height = kitni manzil. Hum yahan node ginte hain (akela root = 1).
- **Traversal** = sab nodes par ghoomna:
    - **Preorder**: khud, left, right (copy banane mein).
    - **Inorder**: left, khud, right (BST mein sorted aata hai).
    - **Postorder**: left, right, khud (folder ka size).
    - **Level order**: manzil dar manzil, queue se (BFS).
- **Diameter** = kisi bhi do node ke beech ka sabse lamba raasta.
- **LCA** (Lowest Common Ancestor) = do node ka sabse paas ka saanjha bujurg.

```text
          1            pre   : 1 2 4 5 3 6
        /   \          in    : 4 2 5 1 3 6
       2     3         post  : 4 5 2 6 3 1
      / \     \        level : 1 | 2 3 | 4 5 6
     4   5     6
```

| Kaam | Time | Space |
|---|---|---|
| koi bhi traversal | O(n) | O(height) stack, ya O(chaudaai) queue |
| depth, diameter, LCA | O(n) | O(height) |
| height, ped santulit ho | O(log n) | |
| height, ped line jaisa ho | **O(n)** | |

### Code
Poore Part ka saathi. `banao` list se ped banata hai (manzil dar manzil, `None` = khaali), `dikhao` use kagaz par utaarta hai:

```python lib=ped.py
from collections import deque

class Node:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def banao(a):
    if not a or a[0] is None:
        return None
    root = Node(a[0])
    q, i = deque([root]), 1
    while q and i < len(a):
        n = q.popleft()
        for taraf in ("left", "right"):
            if i < len(a) and a[i] is not None:
                setattr(n, taraf, Node(a[i]))
                q.append(getattr(n, taraf))
            i += 1
    return root

def random_ped(r, n, had=9):
    """n node ka tedha-medha ped"""
    if n == 0:
        return None
    k = r.randrange(n)
    return Node(r.randint(0, had), random_ped(r, k, had),
                random_ped(r, n - 1 - k, had))

def dikhao(root):
    """har node ka column = inorder ka number"""
    jagah, manzil = [0], {}
    def ghoomo(n, g):
        if n:
            ghoomo(n.left, g + 1)
            manzil.setdefault(g, []).append((jagah[0], str(n.val)))
            jagah[0] += len(str(n.val)) + 1
            ghoomo(n.right, g + 1)
    ghoomo(root, 0)
    for g in sorted(manzil):
        line = ""
        for c, t in manzil[g]:
            line = line.ljust(c) + t
        print("  " + line)
```

```python
from collections import deque
from ped import banao, dikhao

def pre(n):
    return [n.val] + pre(n.left) + pre(n.right) if n else []

def ino(n):
    return ino(n.left) + [n.val] + ino(n.right) if n else []

def post(n):
    return post(n.left) + post(n.right) + [n.val] if n else []

def level(root):
    out, q = [], deque([root] if root else [])
    while q:
        manzil = []
        for _ in range(len(q)):          # sirf is manzil ke
            n = q.popleft()
            manzil.append(n.val)
            q.extend(x for x in (n.left, n.right) if x)
        out.append(manzil)
    return out

root = banao([1, 2, 3, 4, 5, None, 6])
dikhao(root)
print("pre  ", pre(root))
print("in   ", ino(root))
print("post ", post(root))
print("level", level(root))
```

**Bina recursion ke inorder.** Interview mein pasand kiya jata hai, aur bahut gehre ped par zaroori:

```python
import random
from ped import random_ped

def ino(n):
    return ino(n.left) + [n.val] + ino(n.right) if n else []

def ino_loop(n):
    out, stack = [], []
    while n or stack:
        while n:                 # jitna left ja sako
            stack.append(n)
            n = n.left
        n = stack.pop()
        out.append(n.val)
        n = n.right
    return out

r = random.Random(1)
for _ in range(500):
    p = random_ped(r, r.randint(0, 12))
    assert ino(p) == ino_loop(p)
print("500 ped, dono inorder same")
```

**Sawaal 1: depth aur diameter.** Seedha tareeka: har node par dono taraf ki gehraai dobara nikaalo, O(n²). Behtar: ek hi ghoom mein neeche se **do** baatein upar bhejo. (Mashhoor naam: Diameter of Binary Tree.)

```python
import random
from ped import banao, random_ped

def diameter(root):
    best = 0

    def gehra(n):
        nonlocal best
        if not n:
            return 0
        l, r = gehra(n.left), gehra(n.right)
        best = max(best, l + r)        # mujhse hokar jaane wala raasta
        return 1 + max(l, r)           # upar wale ko sirf ek taraf

    depth = gehra(root)
    return depth, best

def dheema(root):                      # har node par BFS
    if not root:
        return 0, 0
    padosi = {root: []}
    def jodo(n):
        for b in (n.left, n.right):
            if b:
                padosi[n].append(b)
                padosi[b] = [n]
                jodo(b)
    jodo(root)

    def sabse_door(s):
        doori, line = {s: 0}, [s]
        for x in line:
            for y in padosi[x]:
                if y not in doori:
                    doori[y] = doori[x] + 1
                    line.append(y)
        return max(doori.values())

    return sabse_door(root) + 1, max(map(sabse_door, padosi))

print("depth, diameter:", diameter(banao([1, 2, 3, 4, 5, None, 6])))
r = random.Random(1)
for _ in range(500):
    p = random_ped(r, r.randint(0, 12))
    assert diameter(p) == dheema(p)
print("500 ped, sab sahi")
```

**Sawaal 2: saanjha bujurg (LCA).** Seedha: dono ke root tak ke raaste likho, aakhri same node lo. Ek ghoom mein bhi hota hai:

```python
import random
from ped import banao, random_ped

def lca(n, p, q):
    if n is None or n is p or n is q:
        return n
    l, r = lca(n.left, p, q), lca(n.right, p, q)
    if l and r:
        return n                 # ek idhar mila, ek udhar: main hoon
    return l or r                # jahan mila, use upar bhejo

def raasta(n, x):
    if n is None:
        return None
    if n is x:
        return [n]
    neeche = raasta(n.left, x) or raasta(n.right, x)
    return neeche and [n] + neeche

def lca_raasta(root, p, q):
    return [a for a, b in zip(raasta(root, p), raasta(root, q))
            if a is b][-1]

root = banao(["Pardada", "Dada", "Bua", "Papa", "Chacha",
              None, "Aman", "Riya"])
riya, aman = root.left.left.left, root.right.right
print("Riya, Aman ->", lca(root, riya, aman).val)
print("Riya, Chacha ->", lca(root, riya, root.left.right).val)

def sab(n):
    return [n] + sab(n.left) + sab(n.right) if n else []

r = random.Random(1)
for _ in range(500):
    root = random_ped(r, r.randint(1, 12))
    p, q = r.choice(sab(root)), r.choice(sab(root))
    assert lca(root, p, q) is lca_raasta(root, p, q)
print("500 ped, sab sahi")
```

### Line by line
- Teeno traversal ka code ek jaisa hai, sirf `[n.val]` ki jagah badli. Naam isi se yaad rakho: pre = khud **pehle**, post = khud **baad** mein.
- `level` mein `for _ in range(len(q))` queue ki **abhi** ki lambai par atka hai, isliye manzil alag-alag bani. Yeh line BFS ke aadhe sawaalon ka jawab hai.
- `[n.val] + pre(...) + pre(...)` padhne mein sundar hai par lambe tedhe ped par O(n²) copy. Asli code mein ek hi `out` list mein `append` karo.
- `diameter` ka asli sabak: function **ek cheez lautata** hai (gehraai) aur **doosri yaad** rakhta hai (best). Har node ek baar, O(n). Yahi dhaancha "maximum path sum" aur "santulit hai?" mein bhi.
- `lca` mein p khud q ka bujurg ho to? `n is p` par hi ruk gaye aur p lauta, jo sahi hai.
- LCA ki yeh code maan leti hai ki dono ped mein hain. Interviewer se pooch lo.

**Kaise pehchano?** Khud se poocho: "bachchon ka jawab mil gaya, ab mera kya?" (postorder). "Har manzil", "sabse paas ka patta", "daayein se kaisa dikhta hai" to level order. "Root se patte tak" to preorder, raasta saath lekar.

**Asli kaam mein:** HTML ka DOM, React ke component, folder, JSON, compiler ka syntax tree, comment thread. Machine learning ka decision tree bhi (ML book Chapter 39).

### Galti mat karna
- `if not n.left` aur `if n.left.val` ka kram. `None.val` sabse aam crash hai. Base case mein `None` sambhalo, har jagah `if` mat lagao.
- Leaf ki jaanch `not n` se nahi, `not n.left and not n.right` se. "Sabse kam gehraai" wale sawaal mein ek taraf khaali ho to woh patta nahi hai.
- Depth mein node gino ya raaste (edges)? Pehle pooch lo, jawab mein 1 ka farak hota hai.

### Yaad rakho
Bachchon se jawab lo, apna jodo, upar bhejo. Manzil chahiye to queue.

### Practice
Q18.1 Ped santulit hai? Har node par dono taraf ki gehraai ka farak 1 tak. O(n) mein. (Balanced Binary Tree)
Q18.2 Ped ko sheeshe mein dikhao: left aur right palto. (Invert Binary Tree)
Q18.3 Daayein se dekho to kaunse node dikhenge, upar se neeche? (Right Side View)
Q18.4 Root se kisi patte tak ka jod `kul` hai? Saare aise raaste do. (Path Sum II)
Q18.5 Ped ko text mein badlo aur text se wapas ped banao. (Serialize and Deserialize)

## 19. Binary search tree: baayein chhota, daayein bada

### Kahani
Mohalle ki library mein har mez par ek kitaab hai aur ek niyam: "is kitaab se pehle ke naam baayein kamre mein, baad ke daayein." Kitaab dhoondne wala har kamre mein ek hi tulna karta hai aur aadhi library chhod deta hai. Par ek saal kisi ne kitaabein ABC kram mein hi rakh di. Har kamre ka bas daayan darwaza khulta raha, aur library ek lambi galli ban gayi.

### Matlab kya hai
- **BST** (Binary Search Tree) = har node ke left mein **saare** chhote, right mein **saare** bade.
- **Inorder** ghoomo to sorted milta hai.
- **Balance** = dono taraf lagbhag barabar. Tab height O(log n).
- **Rotation** = teen-chaar teer badal kar ped ko seedha karna, BST ka niyam bacha rahe.
- **AVL tree** = har node par dono taraf ki height ka farak 1 tak; toote to rotation. Bahut seedha, dhoondna tez.
- **Red-black tree** = nodes ko laal/kaala rang aur 5 niyam; thoda dheela balance, daalne-hatane mein kam rotation. Java ka `TreeMap` yahi hai.

```text
        50                 1, 2, 3, 4 kram se daalo:
       /  \                1
     30    70                \
    /  \     \                2
  20    40    80                \
                                 3 ...   yeh list hai, ped nahi
```

| Kaam | Santulit | Galli jaisa (worst) | Sorted list | Dict |
|---|---|---|---|---|
| dhoondo | O(log n) | O(n) | O(log n) | O(1) |
| daalo, hatao | O(log n) | O(n) | O(n) | O(1) |
| sabse chhota | O(log n) | O(n) | O(1) | O(n) |
| "20 se 40 ke beech" | O(log n + jawab) | O(n) | O(log n + jawab) | O(n) |

Dict zyada tez hai. BST tab jab **kram** bhi chahiye aur data badalta bhi rahe.

### Code
Daalo, dhoondo, hatao. Hatana teen case hai: bachcha nahi, ek bachcha, do bachche:

```python file=bst.py
from ped import Node

def daalo(n, x):
    if n is None:
        return Node(x)
    if x < n.val:
        n.left = daalo(n.left, x)
    elif x > n.val:
        n.right = daalo(n.right, x)
    return n                            # dohra: kuch mat karo

def dhoondo(n, x):
    kadam = 0
    while n and n.val != x:
        n = n.left if x < n.val else n.right
        kadam += 1
    return n is not None, kadam

def hatao(n, x):
    if n is None:
        return None
    if x < n.val:
        n.left = hatao(n.left, x)
    elif x > n.val:
        n.right = hatao(n.right, x)
    elif n.left is None or n.right is None:
        return n.left or n.right        # 0 ya 1 bachcha
    else:
        agla = n.right                  # 2 bachche: agla bada
        while agla.left:
            agla = agla.left
        n.val = agla.val
        n.right = hatao(n.right, agla.val)
    return n

def inorder(n):
    return inorder(n.left) + [n.val] + inorder(n.right) if n else []

def height(n):
    return 1 + max(height(n.left), height(n.right)) if n else 0
```

```python
import random
from bst import daalo, dhoondo, hatao, height, inorder
from ped import dikhao

root = None
for x in (50, 30, 70, 20, 40, 80):
    root = daalo(root, x)
dikhao(root)
print("40 hai?", dhoondo(root, 40), "| 60 hai?", dhoondo(root, 60))
root = hatao(root, 50)
print("50 hataya:")
dikhao(root)

r, root, asli = random.Random(1), None, set()
for _ in range(3000):
    x = r.randint(0, 60)
    if r.random() < 0.5:
        root = daalo(root, x)
        asli.add(x)
    else:
        root = hatao(root, x)
        asli.discard(x)
    assert inorder(root) == sorted(asli)
print("3000 kaam, inorder hamesha sorted set jaisa")

for naam, a in (("phenta", r.sample(range(500), 500)),
                ("sorted", range(500))):
    root = None
    for x in a:
        root = daalo(root, x)
    print(f"500 {naam} daale, height {height(root)}")
```

**Balance ka idea.** Ek rotation, aur AVL daalna:

```python
import random
from ped import Node, dikhao

def h(n):
    return n.h if n else 0

def theek(n):
    n.h = 1 + max(h(n.left), h(n.right))
    return n

def daayein(y):                   #     y          x
    x = y.left                    #    / \        / \
    y.left, x.right = x.right, y  #   x   C  ->  A   y
    theek(y)                      #  / \            / \
    return theek(x)               # A   B          B   C

def baayein(x):
    y = x.right
    x.right, y.left = y.left, x
    theek(x)
    return theek(y)

def avl(n, x):
    if n is None:
        return theek(Node(x))
    if x < n.val:
        n.left = avl(n.left, x)
    elif x > n.val:
        n.right = avl(n.right, x)
    theek(n)
    farak = h(n.left) - h(n.right)
    if farak > 1:                         # left bhaari
        if x > n.left.val:                # tedha case: pehle seedha
            n.left = baayein(n.left)
        return daayein(n)
    if farak < -1:
        if x < n.right.val:
            n.right = daayein(n.right)
        return baayein(n)
    return n

root = None
for x in range(1, 8):                     # sorted! galli banni thi
    root = avl(root, x)
dikhao(root)

def jaancho(n, l=float("-inf"), r=float("inf")):
    if n:
        assert l < n.val < r
        assert abs(h(n.left) - h(n.right)) <= 1
        jaancho(n.left, l, n.val), jaancho(n.right, n.val, r)

rr = random.Random(1)
for _ in range(100):
    root = None
    for x in rr.choices(range(60), k=60):
        root = avl(root, x)
        jaancho(root)
print("100 ped, har kadam par santulit")
root = None
for x in range(500):
    root = avl(root, x)
print("500 sorted daale, AVL height", h(root))
```

**Sawaal 1: yeh sach mein BST hai?** (Mashhoor naam: Validate BST.) Aam galti: sirf bachche ko maa-baap se milana.

```python
import random
from ped import banao, dikhao, random_ped

def galat(n):                          # sirf padosi dekhta hai
    if not n:
        return True
    return ((not n.left or n.left.val < n.val)
            and (not n.right or n.right.val > n.val)
            and galat(n.left) and galat(n.right))

def sahi(n, l=float("-inf"), r=float("inf")):
    if not n:
        return True
    return (l < n.val < r and sahi(n.left, l, n.val)
            and sahi(n.right, n.val, r))

p = banao([50, 30, 70, 20, 60])
dikhao(p)
print("galat bola:", galat(p), "| sahi bola:", sahi(p))

def ino(n):
    return ino(n.left) + [n.val] + ino(n.right) if n else []

r, haan = random.Random(1), 0
for _ in range(3000):
    p = random_ped(r, r.randint(0, 5))
    a = ino(p)
    assert sahi(p) == all(x < y for x, y in zip(a, a[1:]))
    haan += sahi(p)
print("3000 ped mein", haan, "BST, sab sahi pehchane")
```

**Sawaal 2: k-va sabse chhota.** Inorder sorted hai, to k-va aate hi ruko. O(height + k):

```python
import random
from bst import daalo

def kva(root, k):
    stack, n = [], root
    while True:
        while n:
            stack.append(n)
            n = n.left
        n = stack.pop()
        k -= 1
        if k == 0:
            return n.val
        n = n.right

r = random.Random(1)
for _ in range(300):
    a = r.sample(range(100), r.randint(1, 15))
    root = None
    for x in a:
        root = daalo(root, x)
    k = r.randint(1, len(a))
    assert kva(root, k) == sorted(a)[k - 1]
print("300 ped, k-va hamesha sahi")
```

### Line by line
- `n.left = daalo(n.left, x)`: "bachche ko naya bachcha de do" wala dhaancha. Isse khaali jagah par naya node apne aap jud jata hai.
- 50 hataya to uski jagah **agla bada** (70) aaya. Uska left hamesha khaali hota hai, isliye use hatana aasaan case hai.
- 500 phente hue par height 20 ke aas-paas, sorted par **500**. Wahi code, wahi data, sirf kram alag. Asli data (id, tareekh) aksar sorted hi aata hai, isliye bina balance ka BST production mein mat rakho.
- AVL ne sorted 1..7 se bhi poora santulit ped banaya, aur 500 par height 9.
- `galat` ko 60 theek laga kyunki 60 > 30. Par 60, 50 ke **left** mein baitha hai. Isliye har node ke saath uski had `(l, r)` neeche bhejo.

**Red-black yaad kaise rakhein?** Ratna nahi. Bas: "AVL se dheela, height zyada se zyada lagbhag 2 log n, daalna-hatana sasta, `TreeMap` aur C++ `map` mein yahi." Interview mein poora code koi nahi maangta.

**Kaise pehchano?** "Kram bhi, badlaav bhi": agla bada, range, k-va. Ped diya ho aur BST likha ho to pehla khayal inorder, doosra khayal "ek taraf chhod sakta hoon".

**Python mein kya?** Standard library mein sorted map **nahi** hai (JavaScript mein bhi nahi). `bisect.insort` list mein O(n) khisakta hai, phir bhi kuch hazaar tak bahut tez. Bada kaam ho to `sortedcontainers` library, ya database. Java mein `TreeMap`.

**Asli kaam mein:** database ka index **B-tree** hai: BST ka chauda bhai, jisme ek node mein sainkdon keys hoti hain taaki disk kam baar padhni pade (Databases book Chapter 18).

### Galti mat karna
- Hatate waqt root badal sakta hai. `hatao(root, 50)` nahi, `root = hatao(root, 50)`.
- Barabar values kahan jayengi, pehle tay karo.
- BST bol kar O(log n) bol dena. Kaho "O(height): santulit ho to log n, warna n".

### Yaad rakho
Left chhota, right bada, inorder sorted. Balance nahi to galli.

### Practice
Q19.1 BST mein `x` se bada sabse chhota number (`agla`) O(height) mein.
Q19.2 Sorted list se santulit BST banao. (Convert Sorted Array to BST)
Q19.3 BST mein do value ka LCA O(height) mein, aam LCA se aasaan kyun?
Q19.4 BST mein `a` se `b` tak ki saari values, bekaar daaliyan chhod kar. Kitne node dekhe, gino. (Range query)
Q19.5 Galti se BST ke do node ki value aapas mein badal gayi. Theek karo. (Recover BST)

## 20. Heap: hospital ki emergency

### Kahani
Hospital mein mareez aane ke kram se nahi, **kitna gambhir hai** us hisaab se dekhe jaate hain. Nurse ko poori line sorted nahi rakhni. Bas itna chahiye: "is waqt sabse gambhir kaun?" Woh gaya to agla sabse gambhir. Poora sort karna zyada mehnat hai, aur naya mareez har minute aata hai.

### Matlab kya hai
- **Heap** = ped jisme har maa-baap apne bachchon se chhota (**min-heap**) ya bada (**max-heap**). Bhai-behen ka aapas mein koi kram nahi.
- **Priority queue** = "sabse zaroori pehle" wali line. Heap ise banane ka tareeka hai.
- Heap poora bhara ped hai, isliye **array** mein rakhte hain. Koi teer nahi chahiye:

```text
        2              index:  0  1  2  3  4  5
      /   \            array: [2, 5, 3, 9, 6, 8]
     5     3
    / \   /            bachche: 2i+1, 2i+2
   9   6 8             maa-baap: (i-1) // 2
```

- **Sift up** = naya ant mein aata hai, chhota ho to upar chadhta hai.
- **Sift down** = sabse upar wala gaya, aakhri ko upar rakha, woh neeche utarta hai.
- **heapify** = poori list ko O(n) mein heap banana.

| Kaam | Heap | Sorted list |
|---|---|---|
| sabse chhota dekho | O(1) | O(1) |
| daalo | O(log n) | O(n) |
| sabse chhota nikaalo | O(log n) | O(1) ant se |
| n cheezein ek saath | O(n) heapify | O(n log n) |
| koi bhi x dhoondo | O(n) | O(log n) |

### Code
Khud banao, phir `heapq` se milao:

```python
import heapq
import random

class Heap:
    def __init__(self):
        self.a = []

    def push(self, x):
        a, i = self.a, len(self.a)
        a.append(x)
        while i and a[i] < a[(i - 1) // 2]:         # upar chadho
            p = (i - 1) // 2
            a[i], a[p] = a[p], a[i]
            i = p

    def pop(self):
        a = self.a
        a[0], a[-1] = a[-1], a[0]
        x, i = a.pop(), 0
        while True:                                 # neeche utro
            c = min((j for j in (2 * i + 1, 2 * i + 2) if j < len(a)),
                    key=a.__getitem__, default=None)
            if c is None or a[i] <= a[c]:
                return x
            a[i], a[c] = a[c], a[i]
            i = c

h = Heap()
for x in (9, 5, 8, 2, 6, 3):
    h.push(x)
    print(f"{x} daala:", h.a)
print("nikla", h.pop(), "| bacha", h.a)

r, mera, asli = random.Random(1), Heap(), []
for _ in range(5000):
    if asli and r.random() < 0.45:
        assert mera.pop() == heapq.heappop(asli)
    else:
        x = r.randint(0, 99)
        mera.push(x), heapq.heappush(asli, x)
    assert not asli or mera.a[0] == asli[0]
print("5000 kaam, heapq jaisa hi")
```

**`heapq` kaam par.** Yeh min-heap hai, seedhi list par chalta hai:

```python
import heapq

line = []
heapq.heappush(line, (2, 1, "bukhar"))
heapq.heappush(line, (1, 2, "saans ki dikkat"))
heapq.heappush(line, (2, 3, "haddi"))
while line:
    gambhir, _, kya = heapq.heappop(line)
    print(gambhir, kya)

a = [7, 2, 9, 4]
heapq.heapify(a)
print(a[0], heapq.nlargest(2, a), heapq.nsmallest(2, a))
bade = [-x for x in (7, 2, 9)]            # max-heap: minus lagao
heapq.heapify(bade)
print("sabse bada:", -heapq.heappop(bade))
```

**Sawaal 1: top-k.** 1 lakh bikri mein sabse badi 3. Sort O(n log n) aur sab yaad rakhna. Heap mein sirf k rakho: O(n log k), jagah O(k). (Mashhoor naam: Top K / Kth Largest.)

```python
import heapq
from jaanch import jaancho

def top_k(a, k):
    h = []
    for x in a:
        if len(h) < k:
            heapq.heappush(h, x)
        elif x > h[0]:                    # sabse kamzor se behtar?
            heapq.heapreplace(h, x)
    return sorted(h, reverse=True)

print(top_k([40, 90, 10, 70, 95, 20], 3))
jaancho(top_k, lambda a, k: sorted(a, reverse=True)[:k], lambda r: (
    [r.randint(0, 50) for _ in range(r.randint(0, 12))],
    r.randint(1, 5)))
```

**Sawaal 2: chalta hua beech wala (median stream).** Number aate ja rahe hain, har baar median batao. (Mashhoor naam: Find Median from Data Stream.) Do heap: chhota aadha max-heap mein, bada aadha min-heap mein. Beech wale dono ke **muh** par:

```python
import heapq
import random
from statistics import median

class Beech:
    def __init__(self):
        self.chhote, self.bade = [], []     # chhote: minus wale

    def aaya(self, x):
        heapq.heappush(self.chhote, -x)
        heapq.heappush(self.bade, -heapq.heappop(self.chhote))
        if len(self.bade) > len(self.chhote):
            heapq.heappush(self.chhote, -heapq.heappop(self.bade))

    def median(self):
        if len(self.chhote) > len(self.bade):
            return -self.chhote[0]
        return (self.bade[0] - self.chhote[0]) / 2

b = Beech()
for x in (5, 15, 1, 3):
    b.aaya(x)
    print(f"{x:>2} aaya | chhote {sorted(-y for y in b.chhote)}"
          f" | bade {sorted(b.bade)} | median {b.median()}")

r, b, a = random.Random(1), Beech(), []
for _ in range(2000):
    x = r.randint(-50, 50)
    b.aaya(x), a.append(x)
    assert b.median() == median(a)
print("2000 number, median hamesha sahi")
```

**Sawaal 3: k sorted list milao.** 5 server ki log files, har ek samay se sorted. Ek file banao. (Mashhoor naam: Merge k Sorted Lists.) Heap mein har list ka sirf **pehla** item:

```python
import heapq
from jaanch import jaancho

def milao(lists):
    h = [(a[0], i, 0) for i, a in enumerate(lists) if a]
    heapq.heapify(h)
    out = []
    while h:
        x, i, j = h[0]
        out.append(x)
        if j + 1 < len(lists[i]):
            heapq.heapreplace(h, (lists[i][j + 1], i, j + 1))
        else:
            heapq.heappop(h)
    return out

print(milao([[1, 5, 9], [2, 3], [4, 8]]))
print("library:", list(heapq.merge([1, 5, 9], [2, 3], [4, 8])))
jaancho(milao, lambda ls: sorted(x for a in ls for x in a), lambda r: (
    [sorted(r.randint(0, 20) for _ in range(r.randint(0, 5)))
     for _ in range(r.randint(0, 4))],))
```

### Line by line
- `2 daala` ke baad `[2, 5, 8, 9]`: 2 ant mein aaya, do baar upar chadha. Zyada se zyada height jitne kadam, yaani log n.
- Array poora sorted **nahi** hai. Heap sirf `a[0]` ka vaada karta hai. `h.a` ko sorted samajh kar mat padho.
- `(gambhir, number, kya)`: barabar gambhir ho to number se faisla, jo pehle aaya woh pehle. Number na ho aur teesri cheez dict ho to Python dict ki tulna par `TypeError` deta hai.
- Top-k mein **min**-heap: sabse bade chahiye, par darwaze par un k mein sabse kamzor khada hai. Naya aane wala usi se ladta hai.
- Median mein har number dono heap se hokar jata hai, isse chhote aadhe ka har number bade aadhe se chhota ya barabar rehta hai. Har number O(log n), sort karte to har baar O(n log n).
- k list, kul N cheezein: O(N log k). Saari jod kar sort: O(N log N), aur saari files RAM mein.

**heapify O(n) kyun?** Aadhe node patte hain, unhe utarna hi nahi. Chauthaai ko ek kadam, aathve hisse ko do. Jod n ke aas-paas rukta hai.

**Kaise pehchano?** "Sabse bada/chhota **baar-baar**, beech mein naye bhi aa rahe hain", "top k", "k sorted", "median", "agla kaam kaunsa". Ek hi baar min chahiye to `min()` kaafi.

**Asli kaam mein:** kaam ka scheduler ("agla kaunsa timer bajega"), Dijkstra (Chapter 25), external sort (Chapter 14), search ke top 10 nateeje, vector search mein sabse paas ke k (AI Agents book Chapter 78). Java mein `PriorityQueue`; JavaScript mein taiyaar heap **nahi**, interview mein upar wali `Heap` class yaad rakho ya pooch kar maan lo.

### Galti mat karna
- `heapq` ko max-heap samajhna. Default min hai. Minus lagao; naye Python (3.14) mein `heapq.heappush_max` jaise function bhi hain.
- Heap mein rakhi cheez ko seedha badalna. Kram toot jata hai. Nayi entry daalo aur purani ko nikalte waqt chhod do (**lazy delete**, Chapter 25).
- `heap.sort()` baar-baar. Poora faida gaya.

### Yaad rakho
Heap sirf ek vaada karta hai: sabse chhota aage. Top-k bade ke liye min-heap.

### Practice
Q20.1 `heapify` khud likho, neeche se upar. Adla-badli gino: n = 1000, 2000, 4000 par.
Q20.2 Shabdon mein sabse zyada aane wale `k`, barabar ho to ABC kram. (Top K Frequent Words)
Q20.3 Rassiyon ko jodna hai, do jodne ka kharcha unki lambai ka jod. Sab ek karne ka kam se kam kharcha? (Connect Sticks)
Q20.4 Kaam A, A, A, B, B: ek hi kaam ke beech kam se kam `n` minute ka fasla. Kam se kam kul samay? (Task Scheduler)
Q20.5 Points mein se (0, 0) ke sabse paas ke `k`, n bahut bada maano. (K Closest Points)

## 21. Trie: phone apne aap shabd poora karta hai

### Kahani
Phone mein "mi" likha, aur neeche aaya: mithai, mithu, mitti. Phone ne poori dictionary nahi dekhi. Usne "m" wala darwaza khola, uske andar "i" wala, aur jo us kamre ke andar tha woh dikha diya. Jitne akshar likhe, utne darwaze. Dictionary mein 1 lakh shabd hon ya 1 crore, darwaze utne hi.

### Matlab kya hai
- **Trie** ("try" bolte hain) ya **prefix tree** = ped jisme har kadam ek **akshar** hai. Ek jaisi shuruaat wale shabd ek hi raasta baant-te hain.
- **Prefix** = shabd ka shuru ka tukda.
- **Ant ka nishaan** = "yahan ek poora shabd khatam hota hai". Iske bina "mit" aur "mitti" mein farak nahi pata chalega.
- **Autocomplete** = prefix tak jao, phir andar ke shabd do.

```text
(root)
  +-- l - a - d - d - u*
  +-- m - i - t*
               +-- h - a - i*
               +-- t - i*
* = yahan ek shabd khatam:  laddu, mit, mithai, mitti
```

L = shabd ki lambai, n = kitne shabd:

| Kaam | Trie | Set | Sorted list + bisect |
|---|---|---|---|
| poora shabd hai? | O(L) | O(L) | O(L log n) |
| prefix se koi hai? | O(L) | **O(n x L)** | O(L log n) |
| prefix ke saare shabd | O(L + jawab) | O(n x L) | O(L log n + jawab) |
| memory | bahut zyada | theek | sabse kam |

### Code
Khud banao. Har node ek dict (akshar se agla node) aur ek nishaan:

```python file=trie.py
class Trie:
    def __init__(self):
        self.agle, self.ant = {}, False

    def daalo(self, shabd):
        n = self
        for c in shabd:
            n = n.agle.setdefault(c, Trie())
        n.ant = True

    def jao(self, prefix):
        n = self
        for c in prefix:
            n = n.agle.get(c)
            if n is None:
                return None
        return n

    def hai(self, shabd):
        n = self.jao(shabd)
        return n is not None and n.ant

    def shuru_se(self, prefix):
        return self.jao(prefix) is not None

    def sab(self, ab=""):
        """is node ke neeche ke saare shabd, ABC kram mein"""
        if self.ant:
            yield ab
        for c in sorted(self.agle):
            yield from self.agle[c].sab(ab + c)

    def poora_karo(self, prefix):
        n = self.jao(prefix)
        return n.sab(prefix) if n else iter(())

def dikhao(n, naam="(root)", gehra=0):
    print("  " * gehra + naam + (" *" if n.ant else ""))
    for c in sorted(n.agle):
        dikhao(n.agle[c], c, gehra + 1)
```

```python
import random
from itertools import islice
from trie import Trie, dikhao

t = Trie()
for s in ("mit", "mithai", "mitti", "laddu"):
    t.daalo(s)
dikhao(t)
print(t.hai("mitt"), t.shuru_se("mitt"), list(t.poora_karo("mit")))
print("sirf pehle 2:", list(islice(t.poora_karo("mi"), 2)))

r = random.Random(1)
for _ in range(200):
    shabd = {"".join(r.choices("abc", k=r.randint(1, 5)))
             for _ in range(r.randint(0, 15))}
    t = Trie()
    for s in shabd:
        t.daalo(s)
    p = "".join(r.choices("abc", k=r.randint(0, 3)))
    assert t.hai(p) == (p in shabd)
    mile = sorted(s for s in shabd if s.startswith(p))
    assert list(t.poora_karo(p)) == mile
print("200 random dictionary, sab sahi")
```

**Sawaal 1: top 3 sujhav, jaldi.** Autocomplete ko sabse **mashhoor** shabd chahiye, ABC wale nahi. Prefix "a" ke neeche lakhon shabd ho sakte hain, sab par ghoomna dheema. To daalte waqt hi har node par top 3 likh do. (Mashhoor naam: Search Autocomplete System.)

```python
import random

class Sujhav:
    def __init__(self, k=3):
        self.k, self.agle, self.top = k, {}, {}

    def daalo(self, shabd, kitni_baar):
        for i in range(len(shabd) + 1):        # har prefix ke liye
            p = shabd[:i]
            top = self.top.get(p, []) + [(-kitni_baar, shabd)]
            self.top[p] = sorted(top)[:self.k]

    def do(self, prefix):
        return [s for _, s in self.top.get(prefix, [])]

s = Sujhav()
for shabd, n in [("mithai", 50), ("mitti", 80), ("mithu", 20),
                 ("mirch", 70), ("mela", 90)]:
    s.daalo(shabd, n)
print("m   ->", s.do("m"))
print("mit ->", s.do("mit"))
print("x   ->", s.do("x"))

r = random.Random(1)
for _ in range(200):
    d = {"".join(r.choices("ab", k=r.randint(1, 5))): r.randint(1, 9)
         for _ in range(10)}
    s = Sujhav()
    for w, n in d.items():
        s.daalo(w, n)
    p = "".join(r.choices("ab", k=r.randint(0, 3)))
    sach = sorted((w for w in d if w.startswith(p)),
                  key=lambda w: (-d[w], w))[:3]
    assert s.do(p) == sach
print("200 random jaanch, sab sahi")
```

**Sawaal 2: bindi matlab koi bhi akshar.** "m.t" se "mit" bhi, "mat" bhi. (Mashhoor naam: Add and Search Word.)

```python
import random
import re
from trie import Trie

def mile(n, pat, i=0):
    if i == len(pat):
        return n.ant
    if pat[i] == ".":
        return any(mile(b, pat, i + 1) for b in n.agle.values())
    b = n.agle.get(pat[i])
    return b is not None and mile(b, pat, i + 1)

r = random.Random(1)
for _ in range(1000):
    shabd = {"".join(r.choices("abc", k=r.randint(1, 4)))
             for _ in range(5)}
    t = Trie()
    for s in shabd:
        t.daalo(s)
    pat = "".join(r.choices("abc.", k=r.randint(1, 4)))
    assert mile(t, pat) == any(re.fullmatch(pat, s) for s in shabd)
print("1000 pattern, regex jaisa hi jawab")
```

### Line by line
- "mit" aur "mithai" ek hi `m-i-t` raasta baant-te hain. `*` na hota to "mit" shabd hai ya sirf raasta, pata nahi chalta. Isi liye `hai("mitt")` False aur `shuru_se("mitt")` True.
- `sab` ek generator hai (`yield`). Sirf 2 chahiye to `islice` ke saath 2 ke baad ruk jata hai, poora ped nahi ghoomta.
- `Sujhav` mein asli node hi nahi banaye: prefix ko dict ki key bana diya. Trie ka yahi **sasta roop** hai. Keemat: L lambai ke shabd par L + 1 jagah likhna, aur memory zyada. Fayda: jawab turant.
- Yeh wahi sauda hai jo database index karta hai: likhna mehnga, padhna sasta.
- `mile` mein bindi par saare bachche aazmaane padte hain: trie + backtracking.

**Kaise pehchano?** "Shuru hota hai", "prefix", "bahut saare shabd ek saath dhoondo" (Word Search II: grid + trie), "sabse bada XOR" (bits ki trie). Sirf "yeh shabd hai ya nahi" to set hi kaafi.

**Asli kaam mein:** search box, spell check, IP routing (sabse lamba milta prefix jeetta hai), web framework ke raaste `/users/:id`. Kai systems sorted list + bisect hi use karte hain, kyunki trie Python mein bahut memory khati hai. Teeno library mein (Python, Java, JavaScript) taiyaar trie nahi hai, khud likhni padti hai.

### Galti mat karna
- `ant` ka nishaan bhoolna.
- Har node par 26 khaane ki list, jabki asli text mein Hindi, emoji, number bhi hain. Dict lo.
- Autocomplete mein har key dabate hi server ko request. Thoda ruko (**debounce**) aur nateeje cache karo.
- User ka text chhote-bade akshar mein aata hai. Daalte aur dhoondte waqt ek jaisa saaf karo.

### Yaad rakho
Trie mein samay shabd ki lambai par nirbhar hai, dictionary ke size par nahi.

### Practice
Q21.1 `Trie` mein `hatao(shabd)` jodo. Bekaar node bhi hatao, par "mithai" hatane par "mit" bacha rahe.
Q21.2 Shabdon ko sabse chhoti jad se badlo: jad `["khel", "pad"]`, vaakya "khelna aur padhai" se "khel aur pad". (Replace Words)
Q21.3 Har shabd ka sabse chhota prefix jo kisi aur ka na ho: `["dadi", "dada", "didi"]`.
Q21.4 Sabse lamba shabd jise ek-ek akshar jodkar banaya ja sake, har kadam par ek shabd ho: "a", "am", "ama". (Longest Word in Dictionary)
Q21.5 Numbers ki list mein do ka sabse bada XOR, bits ki trie se. (Maximum XOR of Two Numbers)

## 22. Segment tree, Fenwick tree: over 5 se 12 tak kitne run

### Kahani
Scorer se log baar-baar poochte hain: "over 5 se 12 tak kitne run?" Chapter 3 ka prefix sum jawab turant deta hai. Par aaj umpire beech-beech mein purane over ka run **badal** raha hai. Ek over badla, to uske baad ke saare prefix dobara likhne padte hain. Scorer ek chart banata hai: poora match, do aadhe, chaar chauthai. Over badla to bas uske upar wale 3-4 dabbe theek karo.

### Matlab kya hai
- **Range query** = `i` se `j` tak ka jod, min ya max.
- **Segment tree** = ped jisme har node ek tukde ka jawab rakhta hai. Bada tukda = do chhote tukdon ka jod.
- **Fenwick tree** (BIT, Binary Indexed Tree) = chhota, chalaak array. Sirf jod jaise kaam, code 10 line ka.
- **Point update** = ek jagah badlo. **Lazy propagation** = poore range ko badlo, par neeche ka kaam baad ke liye taal do.

```text
            [0-7: 36]
          /           \
     [0-3: 10]      [4-7: 26]
      /    \         /     \
   [0-1:3][2-3:7][4-5:11][6-7:15]
    1  2   3  4   5  6    7  8

jod(2..5) = [2-3: 7] + [4-5: 11] = 18     sirf do dabbe
```

| Tareeka | Range ka jawab | Ek badlo |
|---|---|---|
| seedha array | O(n) | O(1) |
| prefix sum | O(1) | O(n) |
| segment tree | O(log n) | O(log n) |
| Fenwick | O(log n) | O(log n) |

**Kab chahiye?** Tabhi jab sawaal **aur** badlaav dono bahut hon. Kuch badalta nahi to prefix sum. Sawaal kam to seedha `sum`.

### Code
Segment tree, bina recursion ke. Patte `size` se shuru, `i` ka maa-baap `i // 2`:

```python
import random

class SegTree:
    def __init__(self, a, jodo, khaali):
        self.jodo, self.khaali = jodo, khaali
        self.size = 1
        while self.size < len(a):
            self.size *= 2
        self.t = ([khaali] * self.size + list(a)
                  + [khaali] * (self.size - len(a)))
        for i in range(self.size - 1, 0, -1):
            self.t[i] = jodo(self.t[2 * i], self.t[2 * i + 1])

    def badlo(self, i, x):
        i += self.size
        self.t[i] = x
        while i > 1:
            i //= 2
            self.t[i] = self.jodo(self.t[2 * i], self.t[2 * i + 1])

    def pucho(self, l, r):                  # l se r tak, dono shaamil
        baayan = daayan = self.khaali
        l, r = l + self.size, r + self.size + 1
        while l < r:
            if l & 1:                       # daayan bachcha: khud lo
                baayan = self.jodo(baayan, self.t[l])
                l += 1
            if r & 1:
                r -= 1
                daayan = self.jodo(self.t[r], daayan)
            l, r = l // 2, r // 2
        return self.jodo(baayan, daayan)

s = SegTree([1, 2, 3, 4, 5, 6, 7, 8], lambda a, b: a + b, 0)
i = 1
while i <= s.size:
    print(s.t[i:2 * i])
    i *= 2
print("jod 2..5:", s.pucho(2, 5))
s.badlo(3, 40)
print("index 3 ko 40 kiya:", s.pucho(2, 5))

for naam, jodo, khaali, seedha in (
        ("sum", lambda a, b: a + b, 0, sum),
        ("min", min, float("inf"), min), ("max", max, -1, max)):
    r = random.Random(1)
    a = [r.randint(0, 99) for _ in range(13)]
    s = SegTree(a, jodo, khaali)
    for _ in range(2000):
        i, j = sorted(r.choices(range(13), k=2))
        if r.random() < 0.5:
            a[i] = r.randint(0, 99)
            s.badlo(i, a[i])
        assert s.pucho(i, j) == seedha(a[i:j + 1])
    print(naam, "2000 kaam sahi")
```

**Fenwick.** `i & -i` sabse neeche ka on bit deta hai (Chapter 11). Wahi batata hai ki index `i` kitne lambe tukde ka malik hai:

```python lib=fenwick.py
class Fenwick:
    def __init__(self, n):
        self.t = [0] * (n + 1)            # index 1 se shuru

    def jodo(self, i, x):                 # a[i] += x
        i += 1
        while i < len(self.t):
            self.t[i] += x
            i += i & -i

    def tak(self, i):                     # a[0] + ... + a[i]
        i, s = i + 1, 0
        while i:
            s += self.t[i]
            i -= i & -i
        return s

    def beech(self, i, j):
        return self.tak(j) - (self.tak(i - 1) if i else 0)
```

```python
import random
from fenwick import Fenwick

for i in range(1, 9):
    print(f"t[{i}] = {i:04b} -> {i & -i} khaane:",
          list(range(i - (i & -i), i)))

r, n = random.Random(1), 20
a, f = [0] * n, Fenwick(n)
for _ in range(3000):
    i, j = sorted(r.choices(range(n), k=2))
    x = r.randint(-9, 9)
    a[i] += x
    f.jodo(i, x)
    assert f.beech(i, j) == sum(a[i:j + 1])
print("3000 kaam sahi")
```

**Sawaal: mere baad kitne chhote?** Race ke number ki list hai. Har ek ke **baad** aane walon mein kitne usse chhote hain? (Mashhoor naam: Count of Smaller Numbers After Self.) Har ek ke liye aage dekho to O(n²). Peeche se chalo aur Fenwick mein "yeh number dikh gaya" likhte jao:

```python
from fenwick import Fenwick
from jaanch import jaancho

def baad_mein_chhote(a):
    kram = {x: i for i, x in enumerate(sorted(set(a)))}
    f, out = Fenwick(len(kram)), []
    for x in reversed(a):
        i = kram[x]
        out.append(f.tak(i - 1) if i else 0)
        f.jodo(i, 1)
    return out[::-1]

print(baad_mein_chhote([5, 2, 6, 1]))
jaancho(baad_mein_chhote, lambda a: [
        sum(y < x for y in a[i + 1:]) for i, x in enumerate(a)],
        lambda r: ([r.randint(-20, 20) for _ in range(r.randint(0, 12))],))
```

### Line by line
- Pehle block mein ped ki manzilein chhapi: upar 36, phir 10 aur 26, neeche asli number. Upar wali drawing yahi hai.
- `badlo` sirf ek patte se root tak chadhta hai: 8 number par 3 dabbe, 10 lakh par 20.
- `pucho` mein `baayan` aur `daayan` alag rakhe taaki kram na bigde. Jod mein farak nahi, par "string jodo" jaise kaam mein padta.
- Ek hi class sum, min, max teeno ke liye chali. Bas do cheez do: `jodo` function aur `khaali` value (jo jodne par kuch na badle).
- Fenwick table: `t[6]` do khaane (4, 5) ka malik, `t[8]` aath ka. Jod nikaalte waqt malik se malik koodte hain, zyada se zyada log n kood.
- `kram` ne bade number ko 0, 1, 2 bana diya. Ise **coordinate compression** kehte hain: value 100 crore ho par alag number 1000 hi hon to 1000 khaane kaafi.
- Fenwick min/max ke liye aam taur par nahi chalta, kyunki `beech` ghatane par tika hai aur min ko ghata nahi sakte.

**Lazy propagation, ek line mein:** "5 se 500 tak sab mein +3" ho to 500 patte mat chhuo; bade dabbe par chipka do "+3 baaki hai", aur jab koi us dabbe ke andar jaye tab neeche bhejo.

**Kaise pehchano?** "Range ka jawab" + "beech mein update" + n aur sawaal dono lakh. Yeh aam interview mein kam aata hai, competitive coding mein zyada. Naam aur table yaad ho to bhi achha asar padta hai.

**Asli kaam mein:** time-series database "ghante, din, mahine" ke pehle se jode hue dabbe (rollup) rakhte hain: wahi segment tree wala idea. Leaderboard mein "mera rank kya" Fenwick se nikal sakta hai; Redis sorted set yahi sawaal skip list se hal karta hai.

### Galti mat karna
- Har range sawaal par segment tree le aana. 90% kaam prefix sum ya sliding window se ho jata hai.
- Fenwick mein index 0: `0 & -0 = 0`, loop kabhi nahi rukega. Isliye andar +1 karte hain.
- Dono taraf shaamil hai ya nahi, ek hi niyam rakho. Yahan `pucho(l, r)` mein dono shaamil.

### Yaad rakho
Sirf sawaal: prefix sum. Sawaal aur badlaav: Fenwick (jod) ya segment tree (kuch bhi).

### Practice
Q22.1 Prefix sum aur Fenwick ke kadam gino: n = 1000, 1000 update aur 1000 sawaal, ek ke baad ek.
Q22.2 `SegTree` se "sabse chhota number aur uska index" nikaalo.
Q22.3 Fenwick se ulti jodiyan (inversions) gino. Q14.1 ke jawab se milao.
Q22.4 Range update, point query: "l se r tak sab mein +x", phir "index i par kya hai?" Fenwick aur difference ke idea se.
Q22.5 In mein kya loge: (a) saal bhar ka data badalta nahi, range jod chahiye, (b) live leaderboard, rank chahiye, (c) har 5 minute ki window ka max, (d) din mein ek sawaal.

## Revision Test 4

R4.1 Ped `[1, 2, 3, None, 4]` ka pre, in, post aur level order kagaz par likho, phir code se milao.
R4.2 BST mein dhoondna O(log n) hai: sach ya adhoora sach?
R4.3 Heap ka array sorted hota hai? `a[1]` doosra sabse chhota hota hai?
R4.4 10 crore log lines, sabse dheemi 100 request chahiye, RAM kam. Tareeka aur Big-O.
R4.5 Trie aur set mein kab kya?
R4.6 Ped ka sabse bada raasta-jod (raasta kahin se kahin tak, node ki value minus bhi). (Binary Tree Maximum Path Sum)
R4.7 Preorder `[3, 9, 20, 15, 7]` aur inorder `[9, 3, 15, 20, 7]` se ped banao. (Construct Binary Tree)
R4.8 Meeting `(shuru, ant)`: kam se kam kamre, is baar **heap** se. Sweep line se milao.

## Project 4: Sujhav wala Search Box

**Goal:** Phone jaisa autocomplete: prefix par top sujhav, har chunav se seekhna, bindi wala pattern, aur haal ke searches. Dheeme tareeke se poori tarah jaancha hua.

**Kaise dikhega:**

```text
> mi     mirch (70), mithai (50), mitti (45)
chuna: mirch, phir mitti x 10
> mi     mirch (71), mitti (55), mithai (50)
> m.t.i  ['mitti']
> khoob  (kuch nahi)
haal ke: ['mitti', 'mirch']
prefix "m" par dekhe node: 1 (bina cache: 18)
```

**Niyam:**

- Asli trie banao, har node par top `k` ki chhoti list.
- `chuna(shabd)` se ginti badhe aur raaste ke har node ki top list theek rahe.
- Barabar ginti par ABC kram.
- Chhote-bade akshar aur kinare ke space se farak na pade.
- Ek `dheema` tareeka bhi ho (poore ped par ghoom kar heap se top k), random jaanch ke liye aur dekhe gaye node ki ginti ke liye.
- `hatao(shabd)`: gandi baat wala shabd sujhav se poori tarah gayab.

**Steps:**

1. `Node`: `agle`, `ginti` (0 = shabd nahi), `top`.
2. `jodo(shabd, n)`: neeche jao, phir raaste ke har node ki `top` theek karo.
3. `sujhav(prefix)`: node tak jao, `top` do.
4. `dheema(prefix)`: neeche ke saare shabd, `heapq.nsmallest` se top k.
5. `pattern(p)`: bindi wala.
6. `hatao`: `ginti` 0, phir raaste ke node ki `top` bachchon ki `top` se dobara banao, neeche se upar.
7. Haal ke: `OrderedDict`.

**Extra challenge:** Likhne ki galti maaf karo: "mithi" par bhi "mithai" (ek akshar chhoota). Trie par ghoomte hue "kitni galti bachi" saath lekar chalo.
