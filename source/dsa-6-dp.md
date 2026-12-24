# Part 6: Dynamic Programming aur interview

## 27. DP 1: Dadi ka hisaab wala register

### Kahani
Chhotu poochta hai "1+1+1+1+1 kitna?" Riya: "5". "Ab ek aur +1?" Riya turant: "6". Dobara shuru se nahi gina, pichhla jawab yaad tha. Dadi bhi register rakhti hain: "10 roti ka aata itna, to 11 ka bas thoda aur." **Dynamic Programming** yahi hai: chhote sawaal ka jawab likh lo, bada sawaal usse banao.

### Matlab kya hai
- **DP** = recursion + yaad. Do baatein sach hon tab:
    - Wahi chhote sawaal **baar-baar** aate hain (overlapping subproblems).
    - Bade ka sabse achha jawab chhote ke sabse achhe jawab se banta hai (optimal substructure).
- **State** = "is waqt mujhe kya-kya pata hona chahiye?" Jaise: kitni seedhi bachi.
- **Transition** = chhote state se bade ka jawab banane ka niyam.
- **Memo** (upar se neeche) = recursion likho, jawab dict mein rakho.
- **Table** (neeche se upar) = chhote se shuru, loop se bharo.

| | Memo | Table |
|---|---|---|
| likhna | aasaan, recursion jaisa | kram sochna padta hai |
| kaunse state | sirf zaroori | aksar saare |
| khatra | recursion ki had | galat kram |
| jagah kam karna | mushkil | aasaan, purani row phenk do |

**Paanch kadam, har DP mein:**

```text
1. state       dp[i] ka matlab ek poore vaakya mein likho
2. transition  aakhri faisla kya tha? har option aazmao
3. base        sabse chhota jawab
4. kram        chhota pehle bane
5. jawab       kaunsa khaana dekhna hai?
```

**Time = kitne state x ek state ka kaam.** Bas yahi formula.

### Code
**Seedhi (stairs).** Har seedhi par paav rakhne ki mehnat likhi hai. Ek ya do kadam chadh sakte ho. Kam se kam mehnat mein upar? Teen roop, ek hi soch:

```python
from functools import lru_cache
from jaanch import jaancho

calls = 0
def seedha(m, i=None):
    """i-vi seedhi (0 se) ke upar pahunchne ki kam mehnat"""
    global calls
    calls += 1
    i = len(m) if i is None else i
    if i <= 1:
        return 0
    return min(seedha(m, i - 1) + m[i - 1], seedha(m, i - 2) + m[i - 2])

def memo(m):
    @lru_cache(None)
    def f(i):
        if i <= 1:
            return 0
        return min(f(i - 1) + m[i - 1], f(i - 2) + m[i - 2])
    return f(len(m)), f.cache_info().misses

def table(m):
    dp = [0] * (len(m) + 1)
    for i in range(2, len(m) + 1):
        dp[i] = min(dp[i - 1] + m[i - 1], dp[i - 2] + m[i - 2])
    return dp

def do_dabbe(m):                       # sirf pichhle do yaad
    a = b = 0
    for i in range(2, len(m) + 1):
        a, b = b, min(b + m[i - 1], a + m[i - 2])
    return b

m = [10, 15, 20, 5, 30]
print("table:", table(m))
lamba = [(i * 7) % 10 + 1 for i in range(20)]
print("20 seedhi | seedha:", seedha(lamba), "calls", calls,
      "| memo (jawab, state):", memo(lamba))
jaancho(do_dabbe, seedha,
        lambda r: ([r.randint(0, 9) for _ in range(r.randint(0, 9))],))
def memo_se(m):
    return memo(m)[0]

jaancho(memo_se, lambda m: table(m)[-1],
        lambda r: ([r.randint(0, 9) for _ in range(r.randint(0, 30))],))
```

**Sawaal 1: sikke (coin change).** Greedy Chapter 17 mein haara tha: sikke 1, 5, 7 se 10 rupaye. DP: "aakhri sikka kaunsa tha?" Har sikka aazmao. (Mashhoor naam: Coin Change.)

```python
from itertools import product
from jaanch import jaancho

INF = float("inf")

def kam_sikke(sikke, kul):
    dp = [0] + [INF] * kul              # dp[x] = x ke liye kam sikke
    aakhri = [None] * (kul + 1)
    for x in range(1, kul + 1):
        for s in sikke:
            if s <= x and dp[x - s] + 1 < dp[x]:
                dp[x], aakhri[x] = dp[x - s] + 1, s
    if dp[kul] == INF:
        return -1, []
    liye, x = [], kul
    while x:                            # table se ulta chalo
        liye.append(aakhri[x])
        x -= aakhri[x]
    return dp[kul], liye

def dp_dikhao(sikke, kul):
    print("rupaye", *(f"{x:>2}" for x in range(kul + 1)))
    print("sikke ", *(f"{kam_sikke(sikke, x)[0]:>2}"
                      for x in range(kul + 1)))

dp_dikhao([1, 5, 7], 14)
print("10 rupaye:", kam_sikke([1, 5, 7], 10),
      "| 3 rupaye, sikke 2:", kam_sikke([2], 3))

def dheema(sikke, kul):
    for k in range(kul + 1):
        if any(sum(p) == kul for p in product(sikke, repeat=k)):
            return k
    return -1

def tez(sikke, kul):
    k, liye = kam_sikke(sikke, kul)
    assert k == -1 or (sum(liye) == kul and len(liye) == k)
    return k

jaancho(tez, dheema, lambda r: (
    r.sample(range(1, 8), r.randint(1, 3)), r.randint(0, 9)), baar=200)
```

**Sawaal 2: mithai ki lambi mez (house robber).** Line mein rakhe dabbon mein alag-alag ginti ki mithai hai. Niyam: **padosi** do dabbe nahi le sakte. Sabse zyada kitni? (Mashhoor naam: House Robber.) State: "pehle `i` dabbon mein se sabse achha". Aakhri dabba liya ya nahi:

```python
from itertools import product
from jaanch import jaancho

def mithai(a):
    chhoda = liya = 0                # aakhri dabba chhoda / liya
    for x in a:
        chhoda, liya = max(chhoda, liya), chhoda + x
    return max(chhoda, liya)

def dheema(a):
    return max(sum(x for x, k in zip(a, liye) if k)
               for liye in product((0, 1), repeat=len(a))
               if not any(p and q for p, q in zip(liye, liye[1:])))

print(mithai([2, 7, 9, 3, 1]))
jaancho(mithai, dheema,
        lambda r: ([r.randint(0, 9) for _ in range(r.randint(0, 9))],))
```

**Sawaal 3: kitne tareeke?** Ab kam se kam nahi, **ginti**. Loop ka kram badalte hi sawaal badal jata hai:

```python
def jodi(sikke, kul):              # 1+2 aur 2+1 ek hi
    dp = [1] + [0] * kul
    for s in sikke:                # sikka bahar
        for x in range(s, kul + 1):
            dp[x] += dp[x - s]
    return dp[kul]

def kram(sikke, kul):              # 1+2 aur 2+1 alag
    dp = [1] + [0] * kul
    for x in range(1, kul + 1):    # rupaye bahar
        dp[x] = sum(dp[x - s] for s in sikke if s <= x)
    return dp[kul]

print("4 rupaye, sikke 1 2 3:", jodi([1, 2, 3], 4), kram([1, 2, 3], 4))

def gino(sikke, kul, sorted_hi, pichhla=0):
    if kul == 0:
        return 1
    return sum(gino(sikke, kul - s, sorted_hi, s) for s in sikke
               if s <= kul and (not sorted_hi or s >= pichhla))

for kul in range(13):
    assert jodi([1, 2, 5], kul) == gino([1, 2, 5], kul, True)
    assert kram([1, 2, 5], kul) == gino([1, 2, 5], kul, False)
print("12 rupaye tak dono sahi")
```

### Line by line
- Bina memo 20 seedhi par 21,891 calls, memo mein sirf 21 state. Ginti Chapter 12 jaisi hi, kyunki dhaancha wahi hai.
- `dp[i]` ka vaakya: "seedhi i par khade hone ki kam se kam mehnat". Yeh vaakya likh nahi paaye to code mat likho.
- `do_dabbe`: transition sirf pichhle do dekhta hai, to poori list kyun rakhein? Space O(n) se O(1).
- Sikkon ki table mein 10 ke neeche 2 hai (5 + 5), aur 14 ke neeche 2 (7 + 7). `aakhri` ki wajah se kaunse sikke, yeh bhi mila. Time O(kul x sikke).
- `chhoda, liya = ...`: naya `liya` **purane** `chhoda` se banta hai. Python ek saath badalta hai, isliye sahi. Do line mein likhoge to teesra variable chahiye.
- `jodi` mein sikka bahar: ek sikke ka kaam poora, phir agla. Isliye kram sirf ek hi ban sakta hai. `kram` mein har rupaye par koi bhi aakhri sikka.

**Kaise pehchano?** Yeh teen shabd + chunaav: "**kam se kam / zyada se zyada**", "**kitne tareeke**", "**ho sakta hai kya**". Har kadam par option hain, aur greedy ka ulta example mil gaya. Pehle recursion likho, phir `@lru_cache` lagao. Interview mein yahi raasta sabse safe hai.

**Asli kaam mein:** `git diff`, text wrap, spell check (Chapter 28), discount coupon ka sabse achha mel, DNA milana, ads ka budget.

### Galti mat karna
- `@lru_cache` wale function ko list dena: `TypeError: unhashable`. Index bhejo, list bahar rakho.
- `dp = [[0] * m] * n`: sab row ek hi list (Chapter 3).
- "Nahi ho sakta" ke liye 0 ya -1 rakh kar `min` lena. `inf` rakho, ant mein badlo.
- Memo par bahut gehri recursion. n bada ho to table.

### Yaad rakho
Aakhri faisla kya tha? Har option aazmao, sabse achha likh lo.

### Practice
Q27.1 Ek baar mein 1, 2 ya 3 seedhi. n seedhi kitne tareeke se? O(1) space.
Q27.2 Mithai ke dabbe **gol** mez par hain, pehla aur aakhri bhi padosi. (House Robber II)
Q27.3 "12" ko "AB" ya "L" padh sakte ho (A=1 ... Z=26). Ankon ki string kitne tareeke se padhi ja sakti hai? (Decode Ways)
Q27.4 `"dadighargayi"` ko dictionary ke shabdon mein tod sakte ho? (Word Break)
Q27.5 Lagataar tukde ka sabse bada **guna**, minus bhi hain. (Maximum Product Subarray) State mein do cheezein chahiye, kyun?

## 28. DP 2: thaila, do kahaniyan, aur table

### Kahani
Mele se ghar jaana hai aur thaila 5 kilo ka hai. Khilona 3 kilo, khushi 4. Kitaab 2 kilo, khushi 3. Mithai 4 kilo, khushi 5. Har cheez ek hi baar. Aman "sabse zyada khushi wali" mithai uthata hai: 5. Riya khilona + kitaab leti hai: 7. Ab state mein **do** cheezein hain: kaunsi cheez tak dekha, aur thaile mein kitni jagah bachi. Do cheezein matlab **table** jisme row aur column dono hain.

### Matlab kya hai
- **2D DP** = state mein do number, `dp[i][j]`.
- **0/1 Knapsack** = har cheez lo ya chhodo, had ke andar sabse zyada keemat.
- **Partition** = numbers ko do barabar jod wale hisson mein baantna. Yeh bhi knapsack hai.
- **LCS** (Longest Common Subsequence) = do string ka sabse lamba saanjha silsila, beech ke akshar chhod sakte ho.
- **Edit distance** (Levenshtein) = ek shabd se doosra banane mein kam se kam badlaav: jodo, hatao, badlo.
- **LIS** (Longest Increasing Subsequence) = sabse lamba badhta silsila.
- **Grid paths** = naksha mein sirf daayein aur neeche, kitne raaste ya sabse sasta raasta.

| Sawaal | State | Time |
|---|---|---|
| knapsack | cheez i tak, jagah w | O(n x W) |
| LCS, edit distance | a ke i akshar, b ke j akshar | O(n x m) |
| LIS | i par khatam | O(n²), ya O(n log n) |
| grid | khaana (r, c) | O(R x C) |

### Code
**Knapsack**, table ke saath:

```python
from itertools import product
from jaanch import jaancho

def thaila(cheez, W, dikhao=False):       # (wajan, khushi)
    dp = [[0] * (W + 1)]
    for wajan, khushi in cheez:
        up = dp[-1]
        dp.append([max(up[w], up[w - wajan] + khushi)
                   if w >= wajan else up[w] for w in range(W + 1)])
    if dikhao:
        print("jagah      ", *range(W + 1))
        for (wj, kh), row in zip([(0, 0)] + cheez, dp):
            print(f"+ {wj}kg({kh})   ", *row)
    return dp[-1][W]

def ek_row(cheez, W):                     # space O(W)
    dp = [0] * (W + 1)
    for wajan, khushi in cheez:
        for w in range(W, wajan - 1, -1):      # ULTA chalo
            dp[w] = max(dp[w], dp[w - wajan] + khushi)
    return dp[W]

print(thaila([(3, 4), (2, 3), (4, 5)], 5, dikhao=True))

def dheema(cheez, W):
    return max(sum(k for (_, k), l in zip(cheez, liye) if l)
               for liye in product((0, 1), repeat=len(cheez))
               if sum(w for (w, _), l in zip(cheez, liye) if l) <= W)

def banao(r):
    return ([(r.randint(1, 6), r.randint(1, 9))
             for _ in range(r.randint(0, 7))], r.randint(0, 15))

jaancho(thaila, dheema, banao)
jaancho(ek_row, dheema, banao)
```

**Partition:** mithai ke dabbon ko do bachchon mein barabar wajan ka baant sakte ho? (Mashhoor naam: Partition Equal Subset Sum.) Kul ka aadha ban sakta hai kya, bas:

```python
from itertools import product
from jaanch import jaancho

def baant(a):
    if sum(a) % 2:
        return False
    ban = {0}                          # ab tak kaunse jod bante hain
    for x in a:
        ban |= {y + x for y in ban}
    return sum(a) // 2 in ban

print(baant([1, 5, 11, 5]), baant([1, 2, 5]))
jaancho(baant, lambda a: any(
        sum(x if s else -x for x, s in zip(a, p)) == 0
        for p in product((0, 1), repeat=len(a))),
        lambda r: ([r.randint(1, 9) for _ in range(r.randint(0, 8))],))
```

**LCS aur edit distance.** Dono mein ek hi sawaal: "aakhri akshar same hai?"

```python file=do_text.py
def lcs(a, b):
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i, x in enumerate(a, 1):
        for j, y in enumerate(b, 1):
            if x == y:
                dp[i][j] = dp[i - 1][j - 1] + 1       # dono lo
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    out, i, j = [], len(a), len(b)
    while i and j:                                    # ulta chalo
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1])
            i, j = i - 1, j - 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return out[::-1], dp

def edit(a, b):
    dp = [[i + j if i * j == 0 else 0 for j in range(len(b) + 1)]
          for i in range(len(a) + 1)]
    for i, x in enumerate(a, 1):
        for j, y in enumerate(b, 1):
            dp[i][j] = min(dp[i - 1][j] + 1,              # hatao
                           dp[i][j - 1] + 1,              # jodo
                           dp[i - 1][j - 1] + (x != y))   # badlo
    return dp[-1][-1], dp

def dikhao(a, b, dp):
    print("     ", *b)
    for c, row in zip(" " + a, dp):
        print("  " + c, *row)
```

```python
from itertools import combinations
from do_text import dikhao, edit, lcs
from jaanch import jaancho

s, dp = lcs("mithai", "malai")
print("LCS:", "".join(s))
k, dp = edit("mitai", "mithai")
print("edit distance:", k)
dikhao("mitai", "mithai", dp)

def tez(a, b):
    s, dp = lcs(a, b)
    assert len(s) == dp[-1][-1]
    return len(s)

def lcs_dheema(a, b):
    sab = [{c for k in range(len(s) + 1) for c in combinations(s, k)}
           for s in (a, b)]
    return max(map(len, sab[0] & sab[1]))

def edit_tez(a, b):
    return edit(a, b)[0]

def edit_dheema(a, b):                     # BFS: ek badlaav = ek kadam
    abhi, k = {a}, 0
    while b not in abhi:
        k, naye = k + 1, set()
        for s in abhi:
            for i in range(len(s) + 1):
                naye.add(s[:i] + s[i + 1:])
                for c in set(b):
                    naye |= {s[:i] + c + s[i:], s[:i] + c + s[i + 1:]}
        abhi = naye
    return k

def banao(r):
    return tuple("".join(r.choices("abc", k=r.randint(0, 5)))
                 for _ in range(2))

jaancho(tez, lcs_dheema, banao)
jaancho(edit_tez, edit_dheema, lambda r: tuple(
        s[:4] for s in banao(r)), baar=100)
```

**LIS.** Har din ki kamai hai. Sabse lamba badhta silsila (beech ke din chhod sakte ho):

```python
from bisect import bisect_left
from itertools import combinations
from jaanch import jaancho

def lis(a):                               # O(n²)
    dp = []                               # dp[i]: i par khatam
    for i, x in enumerate(a):
        dp.append(1 + max((dp[j] for j in range(i) if a[j] < x),
                          default=0))
    return max(dp, default=0)

def lis_tez(a, dikhao=False):             # O(n log n)
    poonchh = []     # poonchh[k]: k+1 lambe silsile ka chhota se chhota ant
    for x in a:
        i = bisect_left(poonchh, x)
        poonchh[i:i + 1] = [x]
        if dikhao:
            print(f"{x:>2} aaya:", poonchh)
    return len(poonchh)

print(lis([4, 10, 3, 5, 8, 6]), lis_tez([4, 10, 3, 5, 8, 6], True))

def dheema(a):
    return max(k for k in range(len(a) + 1) for c in combinations(a, k)
               if all(x < y for x, y in zip(c, c[1:])))

def banao(r):
    return ([r.randint(0, 9) for _ in range(r.randint(0, 9))],)

jaancho(lis, dheema, banao, baar=200)
jaancho(lis_tez, dheema, banao, baar=200)
```

**Grid paths.** Ghar upar-baayein, school neeche-daayein. Sirf daayein ya neeche, `#` par khudaai chal rahi hai:

```python
import random

def raaste(m):
    dp = [0] * len(m[0])
    dp[0] = 1
    for row in m:
        for c, x in enumerate(row):
            if x == "#":
                dp[c] = 0
            elif c:
                dp[c] += dp[c - 1]      # upar wala + baayan wala
    return dp[-1]

def dheema(m, r=0, c=0):
    if r == len(m) or c == len(m[0]) or m[r][c] == "#":
        return 0
    if (r, c) == (len(m) - 1, len(m[0]) - 1):
        return 1
    return dheema(m, r + 1, c) + dheema(m, r, c + 1)

print(raaste(["...", ".#.", "..."]), raaste(["." * 10] * 10))
r = random.Random(1)
for _ in range(300):
    C = r.randint(1, 5)
    m = ["".join(r.choices("...#", k=C)) for _ in range(r.randint(1, 5))]
    assert raaste(m) == dheema(m)
print("300 naksha sahi")
```

### Line by line
- Knapsack table ki aakhri row, jagah 5: 7. Upar jaakar dekho: "3kg" aur "2kg" ki rows mein bana, "4kg" ne is khaane mein kuch nahi badla.
- `ek_row` mein `w` **ulta** kyun? Seedha chaloge to `dp[w - wajan]` mein yahi cheez pehle se judi hogi, yaani ek cheez do baar. Do baar allowed ho (sikke) to seedha chalo.
- O(n x W) **pseudo-polynomial** hai: W = 100 crore ho to table banegi hi nahi. Interview mein yeh kehna achha lagta hai.
- `baant` mein table ki jagah set: "kaunse jod bante hain". Same idea, kam code.
- Edit table: upar ki row "khaali se banana" (sirf jodo), baayan column "sab hatao". Neeche-daayein kone mein jawab 1: "mitai" mein ek `h` jodna.
- LIS ka `poonchh` **asli silsila nahi** hai: aakhri list `[3, 5, 6]` yahan sach mein silsila hai, par hamesha nahi hoti. Sirf lambai par bharosa karo. Idea: chhota ant behtar, kyunki uske baad zyada log jud sakte hain.
- `raaste` mein `dp[c]` padhne se pehle upar wali row ka number hai, `dp[c-1]` isi row ka. Do row ki zaroorat nahi.

**Kaise pehchano?**

| Sawaal mein | State |
|---|---|
| cheezein + had (wajan, paisa, samay) | `(i, bachi had)` |
| do string ya do list | `(i, j)` |
| ek list, "silsila" | `i par khatam` |
| naksha, do disha | `(r, c)` |
| tukda `i` se `j`, "beech se todo" | `(i, j)` range, chhoti lambai pehle |
| n <= 20, "kaun-kaun ho gaya" | bitmask |

**Asli kaam mein:** `git diff` LCS ka bhai hai, "kya aap yeh kehna chahte the" mein edit distance, DNA milana, photo ko samajhdaari se patla karna (seam carving = grid DP), budget baantna.

### Galti mat karna
- `dp[i][j]` mein `i` = ginti hai ya index? Table ek badi banao (`n + 1`), aur akshar `a[i - 1]` padho. Aadhe bug yahin hain.
- Substring (lagataar) aur subsequence (chhod kar) mein gadbad. Substring mein akshar na mile to 0, `max` nahi.
- Do 1 lakh line ki files par n x m table: 10^10 khaane. Asli diff pehle same shuruaat aur ant kaat dete hain, aur Myers jaisa tareeka lete hain jo farak kam ho to tez hai.

### Yaad rakho
Do cheezein badal rahi hain to do number wala state. Table kagaz par bharo, phir code.

### Practice
Q28.1 Grid mein har khaane ka kharcha hai. Daayein ya neeche. Kam se kam kharcha, aur raasta bhi. (Minimum Path Sum)
Q28.2 `ek_row` ko badlo: har cheez jitni baar chaho. (Unbounded Knapsack)
Q28.3 Do string ka sabse lamba saanjha **substring** (lagataar). LCS se kya badla?
Q28.4 String ko palindrome banane ke liye kam se kam kitne akshar jodne padenge? (LCS se rishta dhoondo)
Q28.5 Numbers ke aage + ya - lagao taaki jod `kul` ho. Kitne tareeke? (Target Sum)

## 29. DSA asli project mein: kirana dukaan ka raaz

### Kahani
Lala ji ki dukaan dekhne mein aam hai. Par roz bikne wala saaman counter par, kam bikne wala andar (cache). Ek grahak ko ek minute mein 3 se zyada order nahi (rate limit). "Naya kya aaya?" ke liye purani aur nayi list milate hain (diff). Darwaze par ek chhoti parchi hai: "yeh cheez **pakka nahi** hai", jisse andar jaana bach jata hai (bloom filter). Lala ji ne DSA nahi padha, par sab use karte hain.

### Matlab kya hai
- **LRU + TTL cache** = purana nikaalo, aur **TTL** (kitni der tak sahi maane) ke baad bhi hatao.
- **Rate limiter** = "itne samay mein itni baar". Do tareeke:
    - **Sliding window log**: haal ki har request ka samay deque mein. Pakka, par memory zyada.
    - **Token bucket**: balti mein token, dheere-dheere bharte hain. O(1) memory, chhota jhatka (burst) chalne deta hai.
- **Autocomplete** = trie (Chapter 21) ya sorted list + bisect.
- **Diff** = LCS (Chapter 28): jo saanjha nahi, woh `-` ya `+`.
- **Bloom filter** = bits ki chhoti patti. "Nahi hai" bole to **pakka** nahi. "Shayad hai" bole to galat bhi ho sakta hai (**false positive**).
- **Consistent hashing** = server ko gol ghere par baithao. Ek server badha to thodi hi keys hilti hain, sab nahi.

| Cheez | Andar ka DSA | Kharcha |
|---|---|---|
| LRU | dict + doubly list | O(1) |
| Token bucket | do number | O(1) |
| Bloom | bits + k hash | O(k), bahut kam memory |
| Hash ring | sorted list + bisect | O(log servers) |
| Diff | DP table | O(n x m) |

### Code
**Cache aur rate limiter.** Ghadi bahar se dete hain, taaki test mein samay humare haath mein ho:

```python
from collections import OrderedDict, deque

class Cache:
    def __init__(self, jagah, ttl, ghadi):
        self.jagah, self.ttl, self.ghadi = jagah, ttl, ghadi
        self.d, self.mila, self.nahi = OrderedDict(), 0, 0

    def lo(self, key, banao):
        t = self.ghadi()
        if key in self.d and self.d[key][1] > t:
            self.d.move_to_end(key)
            self.mila += 1
            return self.d[key][0]
        self.nahi += 1
        self.d[key] = (banao(key), t + self.ttl)
        self.d.move_to_end(key)
        if len(self.d) > self.jagah:
            self.d.popitem(last=False)
        return self.d[key][0]

class Window:                                  # log wala
    def __init__(self, had, second, ghadi):
        self.had, self.s, self.ghadi = had, second, ghadi
        self.q = deque()

    def chalega(self):
        t = self.ghadi()
        while self.q and self.q[0] <= t - self.s:
            self.q.popleft()
        if len(self.q) == self.had:
            return False
        self.q.append(t)
        return True

class Balti:                                   # token bucket
    def __init__(self, size, bharti, ghadi):   # bharti: token/second
        self.size, self.bharti, self.ghadi = size, bharti, ghadi
        self.token, self.pichhla = size, ghadi()

    def chalega(self):
        t = self.ghadi()
        self.token = min(self.size,
                         self.token + (t - self.pichhla) * self.bharti)
        self.pichhla = t
        if self.token < 1:
            return False
        self.token -= 1
        return True

ab = [0]
ghadi = lambda: ab[0]
c = Cache(2, ttl=10, ghadi=ghadi)
for ab[0], k in [(0, "a"), (1, "b"), (2, "a"), (3, "c"), (4, "b"),
                 (20, "b")]:
    c.lo(k, str.upper)
print("cache mila/nahi:", c.mila, c.nahi, "| andar:", list(c.d))

ab[0] = 0
w, b = Window(3, 10, ghadi), Balti(3, 0.5, ghadi)
print("t   window balti")
for ab[0] in (0, 0, 1, 1, 3, 9, 10, 10):
    print(f"{ab[0]:<3} {w.chalega()!s:<6} {b.chalega()}")
```

**Diff.** LCS par chalo, saanjha line waisi, baaki `-` aur `+`:

```python
import random

def diff(a, b):
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]     # ant se bharo
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            dp[i][j] = (dp[i + 1][j + 1] + 1 if a[i] == b[j]
                        else max(dp[i + 1][j], dp[i][j + 1]))
    i = j = 0
    while i < n or j < m:
        if i < n and j < m and a[i] == b[j]:
            yield " ", a[i]
            i, j = i + 1, j + 1
        elif j == m or i < n and dp[i + 1][j] >= dp[i][j + 1]:
            yield "-", a[i]
            i += 1
        else:
            yield "+", b[j]
            j += 1

purani = ["chawal", "daal", "tel", "namak"]
nayi = ["chawal", "chini", "tel", "namak", "sabun"]
for nishaan, line in diff(purani, nayi):
    print(nishaan, line)

r = random.Random(1)
for _ in range(500):
    a, b = (r.choices("abc", k=r.randint(0, 8)) for _ in range(2))
    d = list(diff(a, b))
    assert [x for s, x in d if s != "+"] == a      # purani wapas bani
    assert [x for s, x in d if s != "-"] == b      # nayi bani
print("500 diff: purani aur nayi dono wapas ban gayi")
```

**Bloom filter.** 1000 email yaad rakhne hain, sirf 10,000 bits mein:

```python
from hashlib import sha256

class Bloom:
    def __init__(self, bits, k):
        self.bits, self.k, self.d = bits, k, bytearray(bits // 8 + 1)

    def _jagah(self, x):
        for i in range(self.k):
            h = sha256(f"{i}:{x}".encode()).digest()
            yield int.from_bytes(h[:8], "big") % self.bits

    def daalo(self, x):
        for p in self._jagah(x):
            self.d[p // 8] |= 1 << p % 8

    def shayad(self, x):
        return all(self.d[p // 8] >> p % 8 & 1 for p in self._jagah(x))

b = Bloom(10_000, k=7)
for i in range(1000):
    b.daalo(f"user{i}@x.in")
print("daale hue sab mile?", all(b.shayad(f"user{i}@x.in")
                                 for i in range(1000)))
galat = sum(b.shayad(f"naya{i}@x.in") for i in range(10_000))
print(f"10,000 naye mein {galat} par jhootha 'shayad'"
      f" ({galat / 10_000:.2%}) | memory {len(b.d)} byte")
```

**Consistent hashing.** 3 cache server hain, chautha aaya. Kitni keys ka ghar badla?

```python
from bisect import bisect_right
from collections import Counter
from hashlib import sha256

def h(x):
    return int.from_bytes(sha256(x.encode()).digest()[:8], "big")

class Ring:
    def __init__(self, servers, nakli=100):     # har server 100 jagah
        self.ring = sorted((h(f"{s}#{i}"), s)
                           for s in servers for i in range(nakli))
        self.jagah = [p for p, _ in self.ring]

    def kaun(self, key):                        # ghadi ki disha mein agla
        i = bisect_right(self.jagah, h(key)) % len(self.ring)
        return self.ring[i][1]

keys = [f"cart:{i}" for i in range(10_000)]
purane, naye = ["s1", "s2", "s3"], ["s1", "s2", "s3", "s4"]

mod = sum(h(k) % 3 != h(k) % 4 for k in keys)
a, b = Ring(purane), Ring(naye)
ring = [(a.kaun(k), b.kaun(k)) for k in keys]
hili = [(x, y) for x, y in ring if x != y]
print(f"% se: {mod / 100:.0f}% keys hili | ring se: {len(hili) / 100:.0f}%")
print("hili hui sab kahan gayin:", {y for _, y in hili})
print("naya batwara:", sorted(Counter(y for _, y in ring).items()))
```

### Line by line
- Cache: `b` ko t=3 par `c` ne nikaal diya (a haal mein kaam aaya tha), t=4 par dobara bana, t=20 par TTL khatam to phir bana. Ek hi baar mila.
- Rate limiter: t=1 ki doosri request dono ne roki. t=3 par balti mein token bhar chuka tha, isliye balti ne jaane diya, window ne nahi. Window "10 second mein 3" ka **pakka** niyam hai, balti "average raftaar + chhota jhatka".
- t=10 par window khuli, kyunki t=0 wali do request ab 10 second purani hain.
- Diff: "daal" gayi, "chini" aur "sabun" aaye. Jaanch ka sundar tareeka: diff se dono files wapas bana kar dekho.
- Bloom: ek bhi asli chhoota nahi. Jhootha "shayad" 1% ke aas-paas. 1000 email 1251 byte mein, jabki poora text kai guna hota. Hatana mumkin nahi: ek bit kai cheezon ka saanjha hai.
- Ring: `% n` se lagbhag teen chauthai keys hil gayin, yaani cache lagbhag khaali aur database par poora bojh. Ring se lagbhag chauthai, aur woh **sab** naye server par gayin.
- `nakli` (virtual nodes) isliye ki 3 hi points hote to ghera barabar nahi bant-ta.

**Kaun kya use karta hai:**

| Jagah | DSA |
|---|---|
| Python `dict`, `set` | hash table, open addressing |
| Python `list.sort` | Timsort parivaar ka merge sort |
| `asyncio` ke timer | heap (`heapq`) |
| PostgreSQL index | B-tree; full-text ke liye GIN (ulta index) |
| PostgreSQL join | hash join, merge join, nested loop |
| Redis sorted set | skip list + hash table |
| Redis ka LRU | andaze wala: kuch keys ka sample |
| Cassandra, RocksDB | Bloom filter, taaki disk kam padhein |
| Git | hash se juda DAG, diff mein Myers |
| Vector database | HNSW: parat dar parat graph par lalchi khoj |
| Kubernetes scheduler | priority queue (heap) |
| Linux ka CPU scheduler | red-black tree |

Databases book Chapter 18, DevOps book Chapter 24 se 27, aur AI Agents book Chapter 78 mein inka asli istemaal hai.

**Kaise chuno, kaam par?** Pehle teen sawaal: kaunsa kaam sabse zyada baar hoga (padhna ya likhna)? Data kitna badhega? Kram chahiye ya nahi? Phir library dhoondo. Khud ka LRU ya rate limiter production mein tabhi, jab library na chale.

### Galti mat karna
- Memory wala rate limiter 4 server par: har server ki apni ginti, asli had 4 guna. Ginti Redis mein rakho (DevOps book Chapter 25).
- `lru_cache` ko method par ya badalne wale data par lagana: purana jawab milta rahega, aur object memory mein atka rahega. `maxsize` do.
- Bloom ke "shayad" ko "haan" maan lena. Uske baad asli jagah jaancho.
- Cache, ring, balti sab mein **ghadi aur hash** bahar se dene layak banao, warna test nahi likh paoge. Python ka `hash("text")` har process mein alag hota hai, servers ke beech kabhi mat use karo.

### Yaad rakho
Asli systems chhote DSA tukdon ka jod hain. Tukda pehchano, library lo, had jaano.

### Practice
Q29.1 `Balti` ko har user ke liye alag banao, aur purane shaant users ki balti memory se hatao.
Q29.2 Bloom mein bits 5000, 10000, 20000 karke jhootha "shayad" kitna? k = 7 rakho.
Q29.3 `Ring` mein `nakli` 1, 10, 200 karke dekho sabse bhare server par kitni keys.
Q29.4 LFU cache: sabse **kam baar** kaam aaya use nikaalo, barabar ho to sabse purana. (LFU Cache)
Q29.5 Tumhari app mein kahan kya loge: (a) "username liya hua hai?" 10 crore naam, (b) sabse zyada bikne wale 10, abhi, (c) coupon ek user ek baar, (d) mithai ke naam mein spelling galti, (e) reminder har minute bhejna.

## 30. Interview ka map: net practice se match tak

### Kahani
Aman ne 500 sawaal ratt liye. Match ke din pehli gend thodi alag aayi aur woh ruk gaya. Riya ne 120 sawaal kiye, par har ek ke baad ek line likhi: "yeh kaunsi gend thi, aur kaise pehchani?" Match mein woh gend ko pehchan leti hai, chahe rang naya ho. Yeh chapter woh pehchaan wali copy hai.

### Matlab kya hai
**Pattern table.** Sawaal padho, baayan column dhoondo:

| Sawaal mein dikhe | Pehla khayal | Chapter |
|---|---|---|
| "pehle dekha?", jodi ka jod, ginti | hash map, set | 5 |
| sorted, do sire, in-place chhaanto | two pointers | 6 |
| lagataar tukda, "zyada se zyada k" | sliding window | 7 |
| lagataar jod, minus bhi | prefix sum + dict | 3, 5 |
| andar ke andar, agla bada | stack | 8 |
| kam se kam kadam, manzil | BFS | 9, 23 |
| "kam se kam X ki kaam ho jaye" | binary search on answer | 15 |
| saare tareeke do, n chhota | backtracking | 16 |
| `(shuru, ant)` | sort + greedy | 17 |
| top k, median, k sorted | heap | 20 |
| prefix, bahut saare shabd | trie | 21 |
| range + update | Fenwick, segment tree | 22 |
| pehle yeh phir woh | topological sort | 24 |
| keemat wala raasta | Dijkstra | 25 |
| judte jao, toliyan | Union-Find | 26 |
| kitne tareeke, sabse achha, chunaav | DP | 27, 28 |

**8 hafte ka plan** (roz 1 se 2 ghante, 2 naye sawaal + 1 purana dobara):

| Hafta | Kya | Kitne sawaal |
|---|---|---|
| 1 | Part 1: Big-O, array, string, hash | 14 |
| 2 | Two pointers, window, stack | 14 |
| 3 | Queue, linked list, bits, recursion | 14 |
| 4 | Sorting, binary search, intervals | 14 |
| 5 | Trees, heap, trie | 16 |
| 6 | Graph poora | 16 |
| 7 | DP, backtracking | 16 |
| 8 | Sirf mock interview aur purane galat sawaal | 6 mock |

- **Spaced repetition** = galat hua sawaal 1 din, 3 din, 7 din baad **dobara**, bina dekhe.
- **Mock interview** = 45 minute ki ghadi, zor se bolna, koi sunne wala.

**45 minute kaise baantein:**

```text
0  -  5   samjho, sawaal poocho, example
5  - 12   brute force bolo, Big-O, phir behtar idea, "likhoon?"
12 - 30   code, bolte hue
30 - 38   haath se chalao, edge case, bug khud pakdo
38 - 45   Big-O dobara, "aur time hota to...", tumhare sawaal
```

### Code
**Ek mock ka poora safar.** Interviewer: "Delivery boy ko order mile hain, har ek `(kab taiyaar, kitna time lagega)`. Ek boy. Free hote hi taiyaar orders mein se **sabse chhota** uthata hai, barabar ho to pehle number wala. Kis kram mein order pahunchenge?" (Mashhoor naam: Single-Threaded CPU.)

```text
Tum : "Koi order taiyaar na ho to boy ruk kar intezaar karega?"
      "Haan."
Tum : "Example: (0,5) (1,2) (2,1). 0 se 5 tak pehla. Tab tak 1 aur 2
       taiyaar. Chhota 2 hai, phir 1. Kram 0, 2, 1. Sahi?"
      "Sahi."
Tum : "Seedha: har baar saare orders dekho, sabse chhota chuno. O(n²).
       Baar-baar 'sabse chhota' aur beech mein naye aate hain.
       Yeh heap ki nishaani hai. Taiyaar hone ke samay se sort,
       phir heap. O(n log n). Likhoon?"
```

```python
import heapq
from jaanch import jaancho

def kram(orders):
    line = sorted((t, k, i) for i, (t, k) in enumerate(orders))
    h, out, ab, j = [], [], 0, 0
    while len(out) < len(orders):
        if not h and ab < line[j][0]:
            ab = line[j][0]                    # intezaar: samay koodao
        while j < len(line) and line[j][0] <= ab:
            heapq.heappush(h, line[j][1:])     # (kitna, number)
            j += 1
        k, i = heapq.heappop(h)
        ab += k
        out.append(i)
    return out

def dheema(orders):
    baaki, ab, out = set(range(len(orders))), 0, []
    while baaki:
        taiyaar = [i for i in baaki if orders[i][0] <= ab]
        if not taiyaar:
            ab += 1
            continue
        i = min(taiyaar, key=lambda i: (orders[i][1], i))
        ab += orders[i][1]
        out.append(i)
        baaki.remove(i)
    return out

print(kram([(0, 5), (1, 2), (2, 1)]), kram([(9, 1), (3, 2)]), kram([]))
jaancho(kram, dheema, lambda r: (
    [(r.randint(0, 12), r.randint(1, 5))
     for _ in range(r.randint(0, 7))],))
```

**Khud ka mock interview kit.** Sawaal, ghadi, chhupe hue random test, aur kitne hint liye. Naye sawaal `SAWAAL` mein jodte jao:

```python file=mock.py
import copy
import random
import time

SAWAAL = {
    "jodi": dict(
        level="aasaan", minute=20,
        text="do_cheezein(daam, kul): do alag cheezon ka jod kul? "
             "True ya False",
        hint=["har daam ka saathi kaun?", "pehle dekha hua yaad rakho"],
        sach=lambda a, k: any(a[i] + a[j] == k for i in range(len(a))
                              for j in range(i)),
        banao=lambda r: ([r.randint(-5, 9) for _ in range(r.randint(0, 7))],
                         r.randint(-5, 18))),
    "stage": dict(
        level="beech", minute=30,
        text="stage(shows): kam se kam kitne stage, (shuru, ant)",
        hint=["sirf ghatnaon par ruko", "ant pehle gino, shuru baad mein"],
        sach=lambda s: max((sum(a <= t < b for a, b in s)
                            for t in range(30)), default=0),
        banao=lambda r: ([(x, x + r.randint(1, 5)) for x in
                          r.choices(range(20), k=r.randint(0, 7))],)),
}

class Mock:
    def __init__(self, naam, ghadi=time.monotonic):
        self.s, self.naam, self.ghadi = SAWAAL[naam], naam, ghadi
        self.shuru, self.hint_liye, self.koshish = ghadi(), 0, 0

    def hint(self):
        self.hint_liye = min(self.hint_liye + 1, len(self.s["hint"]))
        return self.s["hint"][self.hint_liye - 1]

    def bacha(self):
        return self.s["minute"] - (self.ghadi() - self.shuru) / 60

    def jamao(self, fn, baar=300):
        """(paas?, pehli galti ka sabse chhota input)"""
        self.koshish += 1
        r, galat = random.Random(self.naam), []
        for _ in range(baar):
            args = self.s["banao"](r)
            sach = self.s["sach"](*copy.deepcopy(args))
            try:
                mila = fn(*copy.deepcopy(args))
            except Exception as e:
                mila = f"{type(e).__name__}: {e}"
            if mila != sach:
                galat.append((len(str(args)), args, mila, sach))
        if not galat:
            return True, None
        _, args, mila, sach = min(galat, key=lambda g: g[0])
        return False, f"input {args}: tumhara {mila}, sahi {sach}"

    def report(self, paas):
        ank = 100 * paas - 10 * self.hint_liye - 10 * (self.koshish - 1)
        ank -= 20 * (self.bacha() < 0)
        return (f"{self.naam} ({self.s['level']}): {max(0, ank)}/100, "
                f"koshish {self.koshish}, hint {self.hint_liye}, "
                f"bacha {self.bacha():.0f} min")
```

Ek nakli mock chalao. Ghadi bhi nakli hai, taaki 25 minute intezaar na karna pade:

```python
from mock import Mock

ab = [0]
m = Mock("stage", ghadi=lambda: ab[0])
print(m.s["text"])

def pehli(shows):                       # jaldi mein likha
    abhi = best = 0
    for _, d in sorted([(s, -1) for s, e in shows]
                       + [(e, 1) for s, e in shows]):
        abhi -= d
        best = max(best, abhi)
    return best

ab[0] = 12 * 60
print(m.jamao(pehli))
print("hint:", m.hint())
print("hint:", m.hint())

def doosri(shows):
    abhi = best = 0
    for _, d in sorted([(s, 1) for s, e in shows]
                       + [(e, -1) for s, e in shows]):
        abhi += d
        best = max(best, abhi)
    return best

ab[0] = 21 * 60
paas, galti = m.jamao(doosri)
print(paas, "|", m.report(paas))
```

Kit khud bhi code hai, to uske bhi test:

```python pytest
from mock import SAWAAL, Mock

def test_sahi_jawab_paas_hota_hai():
    for naam, s in SAWAAL.items():
        assert Mock(naam).jamao(s["sach"]) == (True, None)

def test_crash_bhi_galti_ginta_hai():
    paas, galti = Mock("jodi").jamao(lambda a, k: a[0] == k)
    assert not paas and "IndexError" in galti

def test_der_hone_par_ank_kat_te_hain():
    ab = [0]
    m = Mock("jodi", ghadi=lambda: ab[0])
    m.jamao(SAWAAL["jodi"]["sach"])
    assert "100/100" in m.report(True)
    ab[0] = 21 * 60
    assert "80/100" in m.report(True)

def test_hint_khatam_ho_to_aakhri_dohrao():
    m = Mock("jodi")
    assert [m.hint() for _ in range(3)][1:] == [SAWAAL["jodi"]["hint"][1]] * 2
```

### Line by line
- Mock wale sawaal mein do chhupi baatein thi: boy ka intezaar (`ab` ko koodana), aur barabar par chhota number. Dono sawaal poochne se nikli, code likhte waqt nahi.
- `pehli` mein kya galat tha? Shuru ko ant se pehle gina. Kit ne sabse **chhota** galat input dikhaya: ek show khatam, doosra usi waqt shuru. Chhota input dekhte hi bug samajh aata hai.
- `jamao` crash ko bhi galti ginta hai, program band nahi hota.
- Report ke ank ka niyam hamara apna hai. Asli interview mein ank nahi, baat-cheet dekhi jaati hai: kaise socha, kaise suna, bug kaise pakda.

**Kya bolna hai jab...**

| Haalat | Bolo |
|---|---|
| kuch nahi sujh raha | "Main ek chhota example haath se karta hoon" |
| yaad hai yeh sawaal | "Maine aisa kuch dekha hai", phir wajah ke saath samjhao |
| hint mila | "Achha, matlab ... to main ..." (use karo, bahas nahi) |
| bug mila | "Yeh line galat hai kyunki...", chup-chaap mat badlo |
| time kam | "Poora code nahi hoga, par baaki kadam yeh hain" |
| Big-O | time **aur** space, aur worst ya average |

### Galti mat karna
Sabse aam galtiyan, jo sach mein number kaat-ti hain:

- Sawaal samjhe bina code. Do minute ke sawaal 20 minute bachate hain.
- Chup rehna.
- Brute force bole bina "best solution" dhoondte rehna, aur khaali board chhodna. Chalta hua dheema code khaali board se behtar hai.
- Apna code haath se na chalana. `i <= j` wale bug wahin dikh jaate hain.
- Naam `a`, `b`, `x2`, `temp3`. Is book mein jagah bachane ko chhote naam hain, interview mein `left`, `seen`, `best` likho.
- Sirf solution padhna. Aankh ko lagta hai samajh gaya, haath ko nahi aata. Band karke dobara likho.
- Sirf DSA. Junior role mein project, SQL, aur "tumne kya banaya" utna hi zaroori hai.

### Yaad rakho
Pattern pehchano, zor se socho, chhota chalao, khud jaancho.

### Practice
Q30.1 In mein kaunsa pattern: (a) sabse chhota tukda jisme jod >= k, sab plus, (b) 1 lakh number, har kadam par median, (c) n = 18, sab ko do team mein sabse barabar, (d) word se word ek akshar badal kar, (e) `h` ghante mein kaam khatam karne ki kam se kam raftaar.
Q30.2 `SAWAAL` mein apna ek sawaal jodo (sabse lamba tukda bina dohre), aur ek galat jawab dekar dekho kit pakadta hai.
Q30.3 Pichhle 5 sawaal jo tumse nahi hue, har ek ke liye ek line: "kis nishaani se pehchanna tha?"
Q30.4 Interviewer: "tumhara code O(n log n) hai, O(n) ho sakta hai?" Teen sawaal jo tum khud se poochoge.
Q30.5 Ek mock poora karo: Q17.5 (do logon ka khaali slot), 30 minute, zor se bolkar. Phir likho kahan atke.

## Revision Test 6

R6.1 Memo aur table: ek-ek faida.
R6.2 Is DP ka state ek vaakya mein: sikke 1, 5, 7 se kam se kam sikke.
R6.3 Knapsack ki ek row mein `w` ulta kyun chalta hai? Seedha chale to kaunsa sawaal hal hota hai?
R6.4 "abcde" aur "ace": LCS kitna? Edit distance kitna?
R6.5 Ek dost ke paas `k` baar khareedne-bechne ka mauka hai, daam ki list di hai. Sabse zyada munafa? (Stock IV)
R6.6 Bloom filter "nahi" bole, aur "haan" bole. Dono par app kya kare?
R6.7 3 cache server `% 3` se chalte hain. Ek mar gaya. Kya hoga, aur consistent hashing kya bachata hai?
R6.8 Matrix chain jaisa: laddu ke dher line mein, do **padosi** dher jodne ka kharcha unka jod. Sab ek karne ka kam se kam kharcha? Q20.3 wala heap yahan kyun nahi chalega?

## Project 6 (Final): Mini search engine

**Goal:** Ek chhota search engine jo is book ke aadhe chapters ko ek saath jod de: text se index, ranking, autocomplete, spelling sudhaar, cache, aur tests. GitHub par rakhne layak.

**Kaise dikhega:**

```text
> gajar halwa
  1. Dadi ka gajar halwa     4.32
  2. Sooji halwa jaldi mein  1.10
> gajr halva
  shayad: gajar halwa
  ...
> "ga"  ->  gajar, gaon, garam
cache: 1 mila, 3 nahi
10 passed
```

**Niyam:**

- **Tokenizer**: chhote akshar, punctuation hatao, bekaar shabd (`ka`, `ki`, `hai`) chhodo.
- **Inverted index** = shabd se `{document: kitni baar}`. Jaise kitaab ke peeche ki suchi.
- Score = **TF-IDF** jaisa: shabd document mein zyada baar to zyada, har document mein ho to kam.
- Top k **heap** se, poora sort nahi. Barabar score par chhota document number.
- Shabd index mein na ho to edit distance 2 tak ka sabse paas ka shabd, barabar par zyada mashhoor.
- Autocomplete trie se. Nateeje LRU cache mein; naya document aate hi cache khaali.
- Kam se kam 8 test, jinme ek dheeme search se random milaan ho.

**Steps:**

1. `tokens(text)`.
2. `Index`: `jodo(id, title, text)`, `hatao(id)`.
3. `score`: har query shabd ke liye `tf * idf`, dict mein jodte jao.
4. `heapq.nsmallest` se top k, key `(-score, id)`.
5. `sudhaaro(shabd)`: lambai ka farak 2 se zyada ho to edit distance mat chalao.
6. `Trie` autocomplete, mashhoor pehle.
7. `Cache`, aur sab jodne wali `Search` class.
8. Tests, aur README mein har kaam ka Big-O.

**Extra challenge:** Phrase search: `"gajar halwa"` quote mein ho to dono shabd saath-saath chahiye. Index mein ginti ki jagah **jagah ki list** rakho aur two pointers se milao.

## DSA Dictionary

| Shabd | Ek line mein |
|---|---|
| 0-1 BFS | keemat 0 ya 1 ho to deque se sabse chhota raasta |
| 0/1 Knapsack | had wale thaile mein sabse keemti cheezein, har ek ek baar |
| A* | Dijkstra + manzil ki doori ka andaza |
| Adjacency list | har node ke padosiyon ki list |
| Adjacency matrix | V x V table: kaun kisse juda |
| Algorithm | kaam ke pakke kadam |
| Amortized | kabhi mehnga, par average sasta |
| Anagram | wahi akshar, alag kram |
| Array | ek ke baad ek barabar khaane, index O(1) |
| AVL tree | kada santulit BST, rotation se |
| Backtracking | chuno, chalo, na bane to wapas lo |
| Base case | sabse chhota sawaal jahan recursion rukti hai |
| Bellman-Ford | minus keemat par bhi chalne wala raasta tareeka |
| BFS | paas wale pehle, queue se |
| Big-O | n badhne par kaam kis raftaar se badhta hai |
| Binary search | beech dekho, aadha hatao |
| Binary tree | har node ke zyada se zyada do bachche |
| Bitmask | ek number ke bits mein kai haan/nahi |
| Bloom filter | "pakka nahi" ya "shayad", bahut kam memory |
| Bridge | edge jise hatane par graph toot jaye |
| Brute force | har mumkin jawab aazmao |
| BST | left chhota, right bada |
| Bucket | hash table ka ek khaana |
| B-tree | chauda BST, database index mein |
| Call stack | adhoore function calls ka dher |
| Chaining | takraye to khaane mein list |
| Collision | do key, ek hi khaana |
| Component | aapas mein judi hui toli |
| Consistent hashing | server badhe to thodi hi keys hilein |
| Counting sort | tulna nahi, ginti se sort |
| Cycle | raasta jo wapas wahin aaye |
| DAG | teer wala graph, bina cycle |
| Deque | dono taraf se khulne wali line |
| DFS | ek raaste par ant tak, phir wapas |
| Diameter | ped ka sabse lamba raasta |
| Dijkstra | plus keemat par sabse sasta raasta, heap se |
| Divide and conquer | todo, hal karo, jodo |
| DP | chhote jawab likh lo, bada usse banao |
| Dummy node | nakli pehla node, `if` bachane ko |
| Edge | do node ke beech ki line |
| Edge case | kinare wala input: khaali, ek, dohra |
| Edit distance | ek shabd se doosra banane ke kam badlaav |
| Fenwick tree | chhota array: jod aur badlaav O(log n) |
| FIFO | pehle aaya, pehle gaya |
| Floyd-Warshall | sab se sab ka raasta, teen loop |
| GCD | sabse bada saanjha bhaag |
| Greedy | har kadam par abhi ka sabse achha |
| Hash function | cheez se number banane ka niyam |
| Hash table | hash se seedha khaane par |
| Heap | sabse chhota (ya bada) hamesha upar |
| Heuristic | samajhdaar andaza |
| Immutable | jo badla na ja sake |
| In-place | extra jagah lagbhag nahi |
| Indegree | mujh par kitne teer |
| Inorder | left, khud, right |
| Interval | shuru aur ant wala tukda |
| Inversion | ulti jodi: bada pehle, chhota baad mein |
| Inverted index | shabd se documents ki suchi |
| Kadane | sabse bade jod wala lagataar tukda, O(n) |
| Kahn | indegree 0 wala pehle: topological sort |
| KMP | text mein peeche laute bina pattern dhoondna |
| Kruskal | sasta taar pehle, cycle nahi: MST |
| LCA | do node ka sabse paas ka saanjha bujurg |
| LCS | do list ka sabse lamba saanjha silsila |
| Level order | ped manzil dar manzil |
| LIFO | aakhir mein aaya, pehle gaya |
| Linked list | parchi par agli parchi ka pata |
| LIS | sabse lamba badhta silsila |
| Load factor | hash table kitni bhari hai |
| LRU | sabse der se kaam na aaya nikaalo |
| Memoization | nikala hua jawab yaad rakhna |
| Merge sort | aadha-aadha todo, sorted milao |
| Monotonic stack | stack jisme values ek hi kram mein |
| MST | sabko jodne ka sabse sasta jaal |
| N-Queens | n rani, koi kisi ko na kaate |
| Negative cycle | ghoomte raho, keemat ghatti rahe |
| Node | graph ya ped ka ek gola |
| Open addressing | takraye to agla khaali khaana |
| Overflow | number dabbe se bada |
| Palindrome | ulta-seedha ek |
| Path compression | sab ko seedha mukhiya se jodna |
| Permutation | sabko alag-alag kram mein |
| Pivot | quick sort ka beech wala |
| Postorder | left, right, khud |
| Prefix sum | shuru se yahan tak ka jod |
| Preorder | khud, left, right |
| Prim | ek jagah se MST badhate jao |
| Priority queue | sabse zaroori pehle |
| Pruning | bekaar daali pehle hi kaatna |
| Queue | FIFO line |
| Quickselect | poora sort kiye bina k-va |
| Quick sort | pivot ke dono taraf baanto |
| Radix sort | ek-ek ank par stable sort |
| Recursion | function khud ko chhote sawaal par bulaye |
| Red-black tree | dheela santulit BST, `TreeMap` mein |
| Relax | naya raasta sasta ho to likh do |
| Rotation | ped seedha karna, BST niyam bacha kar |
| Segment tree | tukdon ke jawab ka ped |
| Sieve | prime nikaalne ki chhalni |
| Sliding window | sarakta tukda: naya jodo, purana ghatao |
| Space complexity | kitni extra jagah |
| Stable sort | barabar walon ka kram bacha rahe |
| Stack | LIFO dher |
| State | DP mein "mujhe kya pata hona chahiye" |
| Subarray | lagataar tukda |
| Subsequence | kram wahi, beech ke chhoot sakte hain |
| Sweep line | samay par line chalao, ghatna gino |
| Tail recursion | khud ko bulana hi aakhri kaam |
| Timsort | Python ka sort, taiyaar tukde dhoondta hai |
| Token bucket | token se rate limit |
| Topological sort | har cheez apni zaroorat ke baad |
| Transition | chhote state se bada banane ka niyam |
| Trie | akshar-akshar ka ped, prefix ke liye |
| Two pointers | do index samajhdaari se chalte hain |
| Union-Find | toliyan milao, mukhiya poocho |

## Aage kya?

Shabaash! Ab tum sawaal dekh kar ghabrate nahi, pehle nishaani dhoondte ho. Yeh aadat naukri mein bhi roz kaam aayegi.

**Agle 8 hafte:** Chapter 30 ka plan chalao. Har Part ke Revision Test ko ek mahine baad **bina hint** dobara karo. Kisi practice site par "mashhoor naam" dhoondo aur wahan jama karo.

**Is DSA ko asli jagah dekho:**

1. **Python** book: Chapter 47 (`collections`, `itertools`) aur Chapter 52 (testing). Yahan ke saare auzaar wahin rakhe hain.
2. **Databases** book: Chapter 18 ka index aur 19 ka EXPLAIN ab alag hi samajh aayega.
3. **FastAPI**, **Spring Boot** ya **Node** book: Project 6 ke search engine ko API banao.
4. **JavaScript + TypeScript** aur phir **React** book: usi par search box, debounce ke saath.
5. **Java** book: Chapter 51 mein yahi Big-O Java collections ke saath. Interview Java mein dena ho to Part 2 ke sawaal Java mein likho.
6. **DevOps** aur **AWS** books: cache, queue, load balancer. Chapter 29 ke tukde bade roop mein.
7. **ML** aur **AI Agents** books: trees, graph aur "sabse paas ke k" wahan model aur vector search ban jaate hain.

Project 4, 5 aur 6 ko GitHub par rakho, README mein Big-O ki table ke saath. Interviewer poochega "yeh kaise chalta hai?", aur is baar jawab tumhare paas hoga.
