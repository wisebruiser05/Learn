### Q6.1
```python
from jaanch import jaancho

def jodo(a, b):
    i = j = 0
    out = []
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    return out + a[i:] + b[j:]

def banao(r):
    return tuple(sorted(r.randint(0, 9) for _ in range(r.randint(0, 6)))
                 for _ in range(2))

print(jodo([1, 4, 9], [2, 4]))
jaancho(jodo, lambda a, b: sorted(a + b), banao)
```
O(n + m). Yahi merge sort ka dil hai (Chapter 14).
### Q6.2
```python
from jaanch import jaancho

def square(a):
    out = [0] * len(a)
    i, j = 0, len(a) - 1
    for k in range(len(a) - 1, -1, -1):      # bade se bharo
        if abs(a[i]) > abs(a[j]):
            out[k] = a[i] ** 2
            i += 1
        else:
            out[k] = a[j] ** 2
            j -= 1
    return out

print(square([-4, -1, 0, 3]))
jaancho(square, lambda a: sorted(x * x for x in a), lambda r: (
    sorted(r.randint(-9, 9) for _ in range(r.randint(0, 8))),))
```
Sabse bada square hamesha kisi ek sire par hoga, beech mein nahi.
### Q6.3
```python
from jaanch import jaancho

def paani(h):
    i, j, best = 0, len(h) - 1, 0
    while i < j:
        best = max(best, min(h[i], h[j]) * (j - i))
        if h[i] < h[j]:
            i += 1
        else:
            j -= 1
    return best

print(paani([1, 8, 6, 2, 5, 4, 8, 3, 7]))
jaancho(paani, lambda h: max((min(h[i], h[j]) * (j - i)
        for j in range(len(h)) for i in range(j)), default=0),
        lambda r: ([r.randint(0, 9) for _ in range(r.randint(0, 8))],))
```
Chhote khambe ko hatao. Use rakh kar bada wala andar laao to doori ghategi aur unchaai chhote se zyada ho nahi sakti, yaani kabhi behtar nahi.
### Q6.4
```python
from jaanch import jaancho

def teen_rang(a):
    zero, i, do = 0, 0, len(a) - 1
    while i <= do:
        if a[i] == 0:
            a[zero], a[i] = a[i], a[zero]
            zero, i = zero + 1, i + 1
        elif a[i] == 2:
            a[do], a[i] = a[i], a[do]
            do -= 1                    # i wahin: naya aaya, dekho
        else:
            i += 1
    return a

print(teen_rang([2, 0, 2, 1, 1, 0]))
jaancho(teen_rang, sorted,
        lambda r: ([r.randint(0, 2) for _ in range(r.randint(0, 9))],))
```
2 se badalne par `i` aage nahi badhta, kyunki daayein se aaya number abhi dekha nahi. Yeh **Dutch National Flag** kehlata hai.
### Q6.5
```python
from itertools import combinations
from jaanch import jaancho

def paas(a, kul):
    a = sorted(a)
    best = sum(a[:3])
    for k in range(len(a) - 2):
        i, j = k + 1, len(a) - 1
        while i < j:
            s = a[k] + a[i] + a[j]
            if abs(s - kul) < abs(best - kul):
                best = s
            if s < kul:
                i += 1
            elif s > kul:
                j -= 1
            else:
                return s
    return best

def doori(a, kul):
    return abs(paas(a, kul) - kul)

print(paas([-1, 2, 1, -4], 1))
jaancho(doori, lambda a, kul: min(abs(sum(t) - kul)
        for t in combinations(a, 3)), lambda r: (
    [r.randint(-9, 9) for _ in range(r.randint(3, 8))],
    r.randint(-15, 15)))
```
Do jawab barabar doori par ho sakte hain, isliye jaanch mein doori milayi.
### Q7.1
```python
from jaanch import jaancho

def chhota_tukda(a, k):
    l = jod = 0
    best = len(a) + 1
    for r, x in enumerate(a):
        jod += x
        while jod >= k:                       # theek hai: aur chhota karo
            best = min(best, r - l + 1)
            jod -= a[l]
            l += 1
    return best if best <= len(a) else 0

print(chhota_tukda([2, 3, 1, 2, 4, 3], 7))
jaancho(chhota_tukda, lambda a, k: min(
        (j - i for i in range(len(a)) for j in range(i + 1, len(a) + 1)
         if sum(a[i:j]) >= k), default=0),
        lambda r: ([r.randint(1, 9) for _ in range(r.randint(0, 8))],
                   r.randint(1, 25)))
```
"Sabse chhota" mein jawab `while` ke andar dekha jata hai.
### Q7.2
```python
from jaanch import jaancho

def lambi_line(a, k):
    l = zero = best = 0
    for r, x in enumerate(a):
        zero += x == 0
        while zero > k:
            zero -= a[l] == 0
            l += 1
        best = max(best, r - l + 1)
    return best

print(lambi_line([1, 1, 0, 0, 1, 1, 1, 0, 1], 1))
jaancho(lambi_line, lambda a, k: max(
        (j - i for i in range(len(a)) for j in range(i + 1, len(a) + 1)
         if a[i:j].count(0) <= k), default=0),
        lambda r: ([r.randint(0, 1) for _ in range(r.randint(0, 9))],
                   r.randint(0, 3)))
```
Sawaal ka asli roop: "sabse lamba tukda jisme zyada se zyada k zero hon". Badalna kuch nahi hai, bas ginna hai.
### Q7.3
```python
from collections import Counter
from jaanch import jaancho

def anagram_jagah(text, pat):
    k = len(pat)
    farak = Counter(pat)                    # kitne aur chahiye
    out = []
    for r, c in enumerate(text):
        farak[c] -= 1
        if r >= k:
            farak[text[r - k]] += 1
        if r >= k - 1 and not any(farak.values()):
            out.append(r - k + 1)
    return out

print(anagram_jagah("cbaebabacd", "abc"))
jaancho(anagram_jagah, lambda t, p: [
        i for i in range(len(t) - len(p) + 1)
        if sorted(t[i:i + len(p)]) == sorted(p)],
        lambda r: ("".join(r.choices("abc", k=r.randint(0, 9))),
                   "".join(r.choices("abc", k=r.randint(1, 3)))))
```
`any` har baar alag akshar ginta hai, zyada se zyada 26 ke aas-paas. Isliye O(n x 26), yaani O(n).
### Q7.4
```python
from collections import Counter
from jaanch import jaancho

def sabse_chhota(text, zaroori):
    chahiye = Counter(zaroori)
    baaki = len(zaroori)                   # kitne akshar abhi nahi mile
    l, best = 0, ""
    for r, c in enumerate(text):
        baaki -= chahiye[c] > 0
        chahiye[c] -= 1                    # extra hue to minus
        while baaki == 0:
            if not best or r - l + 1 < len(best):
                best = text[l:r + 1]
            chahiye[text[l]] += 1
            baaki += chahiye[text[l]] > 0
            l += 1
    return best

def dheema(t, z):
    n = len(t)
    tukde = [t[i:j] for i in range(n) for j in range(i + 1, n + 1)
             if not Counter(z) - Counter(t[i:j])]
    return min(tukde, key=len, default="")

print(sabse_chhota("ADOBECODEBANC", "ABC"))
jaancho(sabse_chhota, dheema,
        lambda r: ("".join(r.choices("abc", k=r.randint(0, 9))),
                   "".join(r.choices("abc", k=r.randint(1, 3)))))
```
Minus wali ginti ka matlab "yeh akshar zaroorat se zyada hai". Use hatane par window theek rehti hai.
### Q7.5
```python
def chhota_tukda(a, k):
    l = jod = 0
    best = len(a) + 1
    for r, x in enumerate(a):
        jod += x
        while jod >= k:
            best = min(best, r - l + 1)
            jod -= a[l]
            l += 1
    return best if best <= len(a) else 0

print("window:", chhota_tukda([3, -2, 5], 5))
print("sach: [5] ki lambai", 1)
```
Jawab 3 aaya. Poora jod 6 hua, best 3. Phir 3 hataya to jod 3, jo 5 se kam hai, loop ruk gaya. Par agar -2 bhi hatate to jod phir 5 ho jata. Minus number ke saath "ghatane se jod ghatega" sach nahi raha, isliye window ka niyam toot gaya.
### Q8.1
```python
class MinStack:
    def __init__(self):
        self.s = []                          # (value, ab tak ka min)

    def push(self, x):
        chhota = min(x, self.s[-1][1]) if self.s else x
        self.s.append((x, chhota))

    def pop(self):
        return self.s.pop()[0]

    def sabse_chhota(self):
        return self.s[-1][1]

import random
r, m, asli = random.Random(1), MinStack(), []
for _ in range(3000):
    if asli and r.random() < 0.45:
        assert m.pop() == asli.pop()
    else:
        x = r.randint(0, 50)
        m.push(x)
        asli.append(x)
    if asli:
        assert m.sabse_chhota() == min(asli)
print("3000 kaam, min hamesha sahi")
```
Har thaali ke saath likh diya "mere tak sabse chhota kaun". Pop karte hi purana min apne aap wapas.
### Q8.2
```python
def postfix(s):
    kaam = {"+": lambda a, b: a + b, "-": lambda a, b: a - b,
            "*": lambda a, b: a * b, "/": lambda a, b: int(a / b)}
    stack = []
    for t in s.split():
        if t in kaam:
            b, a = stack.pop(), stack.pop()      # pehle b nikla
            stack.append(kaam[t](a, b))
        else:
            stack.append(int(t))
    return stack[0]

print(postfix("3 4 + 2 *"), postfix("10 4 -"), postfix("7 -2 /"))
```
Kram dhyan se: upar wala `b` hai. Ulta kiya to 10 - 4 = -6 ho jata. Bhaag yahan zero ki taraf kaata hai; Python ka `//` -4 deta.
### Q8.3
```python
import posixpath
from jaanch import jaancho

def saaf_raasta(p):
    stack = []
    for t in p.split("/"):
        if t == "..":
            if stack:
                stack.pop()
        elif t and t != ".":
            stack.append(t)
    return "/".join(stack)

print(saaf_raasta("a/b/../c/./d"), "|", saaf_raasta("../../a//b"))
jaancho(saaf_raasta,
        lambda p: posixpath.normpath("/" + p).lstrip("/"),
        lambda r: ("/".join(r.choices(["a", "b", "..", ".", ""],
                                      k=r.randint(1, 7))),))
```
Web server par user ka diya raasta khole bina saaf mat karo: `../../` se koi bahar ki file padh sakta hai (path traversal).
### Q8.4
```python
from jaanch import jaancho

def bada_rect(h):
    stack, best = [], 0                   # unchaai badhte kram mein
    for i, x in enumerate(h + [0]):       # ant ka 0 sab nikalwa dega
        while stack and h[stack[-1]] >= x:
            unchaai = h[stack.pop()]
            baayein = stack[-1] if stack else -1
            best = max(best, unchaai * (i - baayein - 1))
        stack.append(i)
    return best

print(bada_rect([2, 1, 5, 6, 2, 3]))
jaancho(bada_rect, lambda h: max(
        (min(h[i:j]) * (j - i) for i in range(len(h))
         for j in range(i + 1, len(h) + 1)), default=0),
        lambda r: ([r.randint(0, 6) for _ in range(r.randint(0, 9))],))
```
Bar pop hota hai jab uska daayein ka chhota mil gaya. Uske neeche wala stack ka index baayein ka chhota hai. Dono ke beech poora uska ilaaka. O(n).
### Q8.5
```python
class DoStackQueue:
    def __init__(self):
        self.andar, self.bahar = [], []
        self.kadam = 0

    def jodo(self, x):
        self.andar.append(x)

    def nikaalo(self):
        if not self.bahar:
            while self.andar:
                self.bahar.append(self.andar.pop())
                self.kadam += 1
        return self.bahar.pop()

q = DoStackQueue()
for i in range(1000):
    q.jodo(i)
print([q.nikaalo() for _ in range(3)])
q.jodo("naya")
baaki = [q.nikaalo() for _ in range(998)]
print(baaki[0], baaki[-1], "| palatne ke kadam:", q.kadam)
```
Ek palta mehnga hai (1000 kadam), par har cheez zindagi mein **ek hi baar** palti jaati hai. Kul n kaam mein O(n), isliye amortized O(1).
### Q9.1
```python
class Ring:
    def __init__(self, size):
        self.d, self.i, self.kitne = [None] * size, 0, 0

    def jodo(self, x):
        self.d[self.i] = x                      # purane par hi likho
        self.i = (self.i + 1) % len(self.d)
        self.kitne = min(self.kitne + 1, len(self.d))

    def sab(self):
        shuru = (self.i - self.kitne) % len(self.d)
        return [self.d[(shuru + k) % len(self.d)]
                for k in range(self.kitne)]

r = Ring(3)
for log in ("a", "b"):
    r.jodo(log)
print(r.sab())
for log in ("c", "d", "e"):
    r.jodo(log)
print(r.sab(), "andar:", r.d)
```
Memory kabhi nahi badhti. Server ke "aakhri 1000 log" aise hi rakhte hain.
### Q9.2
```python
from collections import deque

def binary(n):
    q, out = deque(["1"]), []
    while len(out) < n:
        s = q.popleft()
        out.append(s)
        q.append(s + "0")
        q.append(s + "1")
    return out

print(binary(7))
assert binary(200) == [f"{i:b}" for i in range(1, 201)]
print("200 tak sahi")
```
Har number do bachche deta hai: ant mein 0 aur ant mein 1. Yeh ek ped par BFS hai.
### Q9.3
```python
from collections import deque

class HaalKiGinti:
    def __init__(self, had=10):
        self.had, self.q = had, deque()

    def aaya(self, t):
        self.q.append(t)
        while self.q[0] <= t - self.had:
            self.q.popleft()
        return len(self.q)

h = HaalKiGinti()
print([h.aaya(t) for t in (1, 5, 10, 11, 14, 30)])
```
t = 11 par `1` hat gaya, kyunki 10 second poore ho gaye. Har request ek baar andar, ek baar bahar: amortized O(1). Yahi rate limiter ka beej hai.
### Q9.4
```python
from collections import deque
from jaanch import jaancho

def aakhri(n, k):
    q = deque(range(1, n + 1))
    while len(q) > 1:
        q.rotate(-(k - 1))              # k-1 log ghoom kar peeche
        q.popleft()
    return q[0]

def list_se(n, k):
    a, i = list(range(1, n + 1)), 0
    while len(a) > 1:
        i = (i + k - 1) % len(a)
        a.pop(i)
    return a[0]

print(aakhri(7, 3))
jaancho(aakhri, list_se, lambda r: (r.randint(1, 30), r.randint(1, 9)))
```
O(n x k). `rotate` peeche ki taraf ghumana hai, minus se aage ke log ant mein jaate hain.
### Q9.5
```python
from collections import deque
from jaanch import jaancho

def window_min(a, k):
    q, out = deque(), []
    for i, x in enumerate(a):
        while q and a[q[-1]] >= x:       # sirf yeh nishaan palta
            q.pop()
        q.append(i)
        if q[0] <= i - k:
            q.popleft()
        if i >= k - 1:
            out.append(a[q[0]])
    return out

def banao(r):
    a = [r.randint(0, 9) for _ in range(r.randint(1, 10))]
    return a, r.randint(1, len(a))

print(window_min([4, 2, 1, 6, 3, 2, 1], 3))
jaancho(window_min, lambda a, k: [min(a[i:i + k])
        for i in range(len(a) - k + 1)], banao)
```
Ab bade aur purane bekaar hain. Deque badhte kram mein rehta hai.
### Q10.1
```python
class Node:
    def __init__(self, val, next=None):
        self.val, self.next = val, next

def beech(head):
    dheema = tez = head
    while tez and tez.next:
        dheema, tez = dheema.next, tez.next.next
    return dheema.val

for n in (1, 4, 5):
    head = None
    for x in range(n, 0, -1):
        head = Node(x, head)
    print(n, "->", beech(head))
```
Khargosh khatam, kachhua aadhe par.
### Q10.2
```python
from jaanch import jaancho

class Node:
    def __init__(self, val, next=None):
        self.val, self.next = val, next

def ant_se_hatao(a, k):
    head = None
    for x in reversed(a):
        head = Node(x, head)
    dummy = Node(None, head)
    aage = peeche = dummy
    for _ in range(k):                 # aage ko k kadam ki badhat
        aage = aage.next
    while aage.next:
        aage, peeche = aage.next, peeche.next
    peeche.next = peeche.next.next
    out, x = [], dummy.next
    while x:
        out.append(x.val)
        x = x.next
    return out

def banao(r):
    n = r.randint(1, 8)
    return list(range(n)), r.randint(1, n)

print(ant_se_hatao([1, 2, 3, 4, 5], 2))
jaancho(ant_se_hatao, lambda a, k: a[:-k] + a[len(a) - k + 1:], banao)
```
Dono ke beech hamesha k ka fasla. Dummy ki wajah se pehla node hatana bhi alag case nahi raha.
### Q10.3
```python
from jaanch import jaancho

class Node:
    def __init__(self, val, next=None):
        self.val, self.next = val, next

def palindrome(a):
    head = None
    for x in reversed(a):
        head = Node(x, head)
    dheema = tez = head
    while tez and tez.next:                    # 1. beech tak
        dheema, tez = dheema.next, tez.next.next
    peeche = None
    while dheema:                              # 2. aadhi list ulti
        dheema.next, peeche, dheema = peeche, dheema, dheema.next
    while peeche:                              # 3. dono sire milao
        if head.val != peeche.val:
            return False
        head, peeche = head.next, peeche.next
    return True

print(palindrome([1, 2, 3, 2, 1]), palindrome([1, 2]))
jaancho(palindrome, lambda a: a == a[::-1],
        lambda r: ([r.randint(0, 1) for _ in range(r.randint(0, 7))],))
```
Teen purane tukde jode: beech, ulta, milao. Kaam par list ko baad mein wapas seedha kar dena achhi aadat hai, kyunki humne caller ki list badal di.
### Q10.4
```python
from jaanch import jaancho

class Node:
    def __init__(self, val, next=None):
        self.val, self.next = val, next

def banao_list(n):
    head = None
    for c in str(n):                  # aakhri ank sabse aage aayega
        head = Node(int(c), head)
    return head

def jod(x, y):
    a, b, haasil = banao_list(x), banao_list(y), 0
    dummy = ant = Node(0)
    while a or b or haasil:
        s = haasil + (a.val if a else 0) + (b.val if b else 0)
        haasil, ank = divmod(s, 10)
        ant.next = Node(ank)
        ant = ant.next
        a, b = a and a.next, b and b.next
    out, x = "", dummy.next
    while x:
        out, x = str(x.val) + out, x.next
    return int(out)

print(jod(342, 465), jod(999, 1))
jaancho(jod, lambda x, y: x + y,
        lambda r: (r.randint(0, 9999), r.randint(0, 999)))
```
`while` mein `or haasil` bhoole to 999 + 1 = 000 ho jata.
### Q10.5
```python
from jaanch import jaancho

class Node:
    def __init__(self, val, next=None):
        self.val, self.next = val, next

def naya_kram(a):
    if not a:
        return []
    head = None
    for x in reversed(a):
        head = Node(x, head)
    dheema = tez = head
    while tez.next and tez.next.next:
        dheema, tez = dheema.next, tez.next.next
    doosri, dheema.next = dheema.next, None       # do hisse
    ulti = None
    while doosri:
        doosri.next, ulti, doosri = ulti, doosri, doosri.next
    x = head
    while ulti:                                   # ek idhar, ek udhar
        agla, ulti_agla = x.next, ulti.next
        x.next, ulti.next = ulti, agla
        x, ulti = agla, ulti_agla
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out

def dheema_tareeka(a):
    out = []
    while a:
        out.append(a.pop(0))
        if a:
            out.append(a.pop())
    return out

print(naya_kram([1, 2, 3, 4, 5]))
jaancho(naya_kram, dheema_tareeka,
        lambda r: (list(range(r.randint(0, 9))),))
```
Beech, ulta, milao: wahi teen tukde. `dheema.next = None` na karo to list mein cycle ban jata hai.
### Q11.1
```python
from jaanch import jaancho

def gayab(a):
    x = len(a)
    for i, y in enumerate(a):
        x ^= i ^ y
    return x

def banao(r):
    a = list(range(r.randint(1, 9)))
    a.pop(r.randrange(len(a)))
    r.shuffle(a)
    return (a,)

print(gayab([3, 0, 1]))
jaancho(gayab, lambda a: (set(range(len(a) + 1)) - set(a)).pop(), banao)
```
Har maujood number do baar aata hai (index ki tarah aur value ki tarah) aur kat jata hai. `n(n+1)/2 - sum(a)` bhi chalta hai.
### Q11.2
```python
def bits(n):
    b = [0] * (n + 1)
    for x in range(1, n + 1):
        b[x] = b[x >> 1] + (x & 1)
    return b

print(bits(8))
assert bits(1000) == [x.bit_count() for x in range(1001)]
print("1000 tak sahi")
```
x ka aakhri bit hatao to x // 2 bachta hai, uska jawab pehle se pata hai. Yeh chhota sa DP hai (Chapter 27).
### Q11.3
```python
from functools import reduce
from math import gcd

def agli_baar(minute):
    return reduce(lambda a, b: a * b // gcd(a, b), minute)

print(agli_baar([12, 18]), agli_baar([12, 18, 5]))
```
36 minute baad. LCM = a x b / GCD.
### Q11.4
```python
from math import factorial
from jaanch import jaancho

def zero(n):
    k = 0
    while n:
        n //= 5
        k += n
    return k

print(zero(25), zero(1000))
jaancho(zero, lambda n: len(s := str(factorial(n))) - len(s.rstrip("0")),
        lambda r: (r.randint(0, 200),), baar=100)
```
Zero 2 x 5 se banta hai. 2 bahut hain, 5 kam. Isliye 5 gino, phir 25 (do 5), 125, aage bhi. O(log n).
### Q11.5
```python
from collections import Counter
from jaanch import jaancho

def do_akele(a):
    x = 0
    for y in a:
        x ^= y                    # x = p ^ q
    farak = x & -x                # ek bit jahan p aur q alag hain
    p = 0
    for y in a:
        if y & farak:
            p ^= y                # sirf ek dher ka XOR
    return sorted([p, x ^ p])

def banao(r):
    s = r.sample(range(60), r.randint(2, 7))
    b = s + s[2:]
    r.shuffle(b)
    return (b,)

print(do_akele([1, 2, 1, 3, 2, 5]))
jaancho(do_akele, lambda a: sorted(
        x for x, k in Counter(a).items() if k == 1), banao)
```
Jis bit par dono alag hain, us bit se list ko do dher mein baanto. Har dher mein ek akela, baaki jode. `x & -x` sabse neeche ka on bit deta hai.
### R2.1
Sorted ho tabhi pata hota hai ki `i` badhane se jod badhega aur `j` ghatane se ghatega. Isi se hum ek sire ko hamesha ke liye hata sakte hain.
### R2.2
`l` kabhi peeche nahi jata, poore program mein kul n baar badhta hai. `r` bhi n baar. Kul 2n, yaani O(n).
### R2.3
(a) stack (b) queue (c) `deque(maxlen=100)` (d) set (e) monotonic stack.
### R2.4
Dict akela "sabse purana kaun" O(1) mein nahi batata. List akeli key dhoondne mein O(n) leti hai. Dict node tak pahunchata hai, doubly list use O(1) mein nikaal kar aage lagati hai.
### R2.5
```python
class Node:
    def __init__(self, val, next=None):
        self.val, self.next = val, next

head = Node(1, Node(2, Node(3)))
peeche = None
while head:
    peeche, head.next, head = head, peeche, head.next
while peeche:
    print(peeche.val, end=" ")
    peeche = peeche.next
print()
```
Haan, chalta hai. Pehle poora daayan hissa padha jata hai, phir baayein se daayein bhara jata hai. `head.next` bharte waqt `head` abhi purana hai. Kram `head, head.next, ...` kar doge to toot jayega. Samajh na aaye to alag-alag line likho, wahi behtar code hai.
### R2.6
```python
from collections import deque
from jaanch import jaancho

def lamba_tukda(a, had):
    bade, chhote = deque(), deque()          # max aur min ke liye
    l = best = 0
    for r, x in enumerate(a):
        while bade and a[bade[-1]] <= x:
            bade.pop()
        while chhote and a[chhote[-1]] >= x:
            chhote.pop()
        bade.append(r)
        chhote.append(r)
        while a[bade[0]] - a[chhote[0]] > had:
            l += 1
            if bade[0] < l:
                bade.popleft()
            if chhote[0] < l:
                chhote.popleft()
        best = max(best, r - l + 1)
    return best

print(lamba_tukda([10, 1, 2, 4, 7, 2], 5))
jaancho(lamba_tukda, lambda a, h: max(
        (j - i for i in range(len(a)) for j in range(i + 1, len(a) + 1)
         if max(a[i:j]) - min(a[i:j]) <= h), default=0),
        lambda r: ([r.randint(0, 9) for _ in range(r.randint(0, 9))],
                   r.randint(0, 6)))
```
Do pattern ek saath: variable window aur monotonic deque. O(n).
### R2.7
Sabse neeche ka on bit band karta hai. 12 = 1100, 11 = 1011, AND = 1000 = 8.
### R2.8
```python
from jaanch import jaancho

def baarish(h):
    i, j = 0, len(h) - 1
    b = d = paani = 0                 # baayein, daayein ka max
    while i < j:
        if h[i] < h[j]:
            b = max(b, h[i])
            paani += b - h[i]
            i += 1
        else:
            d = max(d, h[j])
            paani += d - h[j]
            j -= 1
    return paani

print(baarish([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]))
jaancho(baarish, lambda h: sum(
        min(max(h[:i + 1]), max(h[i:])) - x for i, x in enumerate(h)),
        lambda r: ([r.randint(0, 6) for _ in range(r.randint(0, 9))],))
```
Har khambe par paani = min(baayein ka max, daayein ka max) - khud. Chhoti taraf ka jawab hamesha pakka hai, kyunki doosri taraf usse bada koi hai hi. O(n) time, O(1) space.
### P2
```python file=editor.py
from collections import OrderedDict, deque

class Editor:
    def __init__(self, had=1000):
        self.b, self.d = [], []          # cursor ke baayein / daayein
        self.undo_q, self.redo_s = deque(maxlen=had), []

    # --- andar ke kaam: har ek apna ulta lautata hai
    def _likho(self, text):
        self.b.extend(text)
        return ("mitao", len(text))

    def _mitao(self, k):
        k = min(k, len(self.b))
        gaya = "".join(self.b[len(self.b) - k:])
        del self.b[len(self.b) - k:]
        return ("likho", gaya)

    def _chalo(self, k):                 # minus = baayein
        k = max(-len(self.b), min(k, len(self.d)))
        for _ in range(abs(k)):
            if k > 0:
                self.b.append(self.d.pop())
            else:
                self.d.append(self.b.pop())
        return ("chalo", -k)

    def _karo(self, kaam):
        return getattr(self, "_" + kaam[0])(kaam[1])

    def karo(self, naam, x):
        self.undo_q.append(self._karo((naam, x)))
        self.redo_s.clear()

    def undo(self):
        if self.undo_q:
            self.redo_s.append(self._karo(self.undo_q.pop()))

    def redo(self):
        if self.redo_s:
            self.undo_q.append(self._karo(self.redo_s.pop()))

    def text(self):
        return "".join(self.b) + "".join(reversed(self.d))

    def dikhao(self):
        return "".join(self.b) + "|" + "".join(reversed(self.d))

    def bracket(self):
        jodi, khule = {")": "(", "]": "[", "}": "{"}, []
        for i, c in enumerate(self.text()):
            if c in "([{":
                khule.append((c, i))
            elif c in jodi:
                if not khule or khule[-1][0] != jodi[c]:
                    return f"index {i} par {c!r} galat hai"
                khule.pop()
        if khule:
            return "index {1} par {0!r} khula hai".format(*khule[-1])
        return "sab theek"

class HaalKi:
    def __init__(self, had=3):
        self.had, self.d = had, OrderedDict()

    def kholi(self, naam):
        self.d[naam] = True
        self.d.move_to_end(naam)
        if len(self.d) > self.had:
            self.d.popitem(last=False)

    def sab(self):
        return list(reversed(self.d))
```
```python
import random
from editor import Editor, HaalKi

e = Editor()
e.karo("likho", "print(a")
print(e.dikhao())
e.karo("chalo", -2)
print(e.dikhao())
e.karo("likho", "X")
print(e.dikhao())
e.undo()
print(e.dikhao(), "->", e.bracket())

h = HaalKi()
for f in ("a.py", "b.py", "c.py", "a.py", "d.py"):
    h.kholi(f)
print("haal ki files:", h.sab())

# dheema editor: poora (text, cursor) har baar yaad rakhta hai
r, e = random.Random(1), Editor(had=10**6)
halat, purani, aage = ("", 0), [], []
for _ in range(10_000):
    kya = r.choice(["likho", "mitao", "chalo", "undo", "redo"])
    s, c = halat
    if kya in ("undo", "redo"):
        yahan, wahan = (purani, aage) if kya == "undo" else (aage, purani)
        if yahan:
            wahan.append(halat)
            halat = yahan.pop()
        getattr(e, kya)()
    else:
        purani.append(halat)
        aage.clear()
        if kya == "likho":
            x = "".join(r.choices("ab()", k=r.randint(1, 3)))
            halat = (s[:c] + x + s[c:], c + len(x))
        elif kya == "mitao":
            x = r.randint(1, 3)
            halat = (s[:max(0, c - x)] + s[c:], max(0, c - x))
        else:
            x = r.randint(-4, 4)
            halat = (s, max(0, min(len(s), c + x)))
        e.karo(kya, x)
    s, c = halat
    assert e.dikhao() == s[:c] + "|" + s[c:]
print("10,000 random kaam, dheeme editor jaisa hi")
```
Sabse sundar baat: har andar wala kaam apna **ulta** lautata hai. Isliye undo aur redo dono ek hi `_karo` se chalte hain. Yahan ek kaam mein k akshar hon to O(k), text ki lambai se farak nahi.

Extra ke liye: `karo("likho", x)` mein dekho ki undo ka aakhri kaam bhi `mitao` hai aur beech mein cursor nahi hila; tab naya kaam jodne ki jagah usi ki ginti badha do. Cursor hilte hi ek nishaan laga do ki naya jhund shuru.
