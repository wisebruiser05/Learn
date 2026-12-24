# Is book ko kaise padhein

Pehli programming bhasha hai to bhi chalega. Python book padhi hai to aur aasaan.

1. **Code khud type karo.** File banao `a.js`, chalao `node a.js`.
2. Har chapter ke Practice sawaal karo. Atko to hint. Solutions alag PDF mein.
3. Part 1 se 5 = **JavaScript**. Part 6 = **TypeScript**, jo JavaScript ka samajhdaar bhai hai. Part 7 = **asli project ke auzaar**: tests, tooling, suraksha, publish.

**Pehle install karo:** `nodejs.org` se LTS version. Terminal mein `node --version` likho, number aaye to taiyaar.

## Study Plan: tick lagate jao

Roz 1 chapter. Lagbhag 8 hafte.

{{TICKS}}

# Part 1: Shuruaat

## 1. JavaScript kya hai

### Kahani
Ghar ki deewar = **HTML**. Rang = **CSS**. Bijli, pankha, darwaze ki ghanti = **JavaScript**. Bina JS website sirf photo hai.

### Matlab kya hai
- JavaScript (JS) browser ke andar chalti hai. **Node.js** se computer aur server par bhi.
- Java aur JavaScript **alag** bhashayein hain. Bas naam milta hai.
- `console.log(...)` = screen par dikhao.

### Code
```js
console.log("Namaste JavaScript!");
console.log(5 + 3);
console.log("Umar:", 10);
```

### Line by line
- Text quotes mein, number bina quotes.
- Comma se kai cheezein ek line mein.
- `;` line ka ant. Bhool jao to JS aksar khud laga leti hai, par lagana saaf hai.
- `//` ke baad comment, computer nahi padhta.

### Galti mat karna
Bade-chhote akshar alag hain. `Console.log` nahi chalega:

```js fail
Console.log("hi");
```

### Yaad rakho
HTML dhaancha, CSS rang, JS dimaag.

### Practice
Q1.1 Apna naam aur class do line mein print karo.
Q1.2 Browser mein `F12` dabao, Console kholo aur `2 + 2` likho. Kya hua?
Q1.3 `console.log(1, 2)` aur `console.log(1 + 2)` mein farak batao.
Q1.4 HTML, CSS aur JS ko cricket match se samjhao.

## 2. Variables aur Types

### Kahani
Dabbe par naam likho, andar cheez rakho. **`const`** = seal band dabba, cheez nahi badlegi. **`let`** = khulne wala dabba.

### Matlab kya hai

| Type | Example |
|---|---|
| `string` | `"chai"` |
| `number` | `5`, `2.5` (dono ek hi type!) |
| `boolean` | `true`, `false` |
| `undefined` | abhi kuch rakha hi nahi |
| `null` | jaan-bujhkar khaali |
| `bigint` | `10n`, bahut bade poore number |
| `object` | `{}`, `[]` |

- Pehle `const` socho. Badalna ho tab `let`. Purana `var` mat lo.

### Code
```js
const naam = "Riya";
let score = 10;
score = score + 5;
let pata;

console.log(naam, score, pata);
console.log(typeof naam, typeof score, typeof pata, typeof null);
console.log(0.1 + 0.2);
console.log(2n ** 70n);
```

### Line by line
- `score` mein naya 15 aa gaya.
- `typeof null` "object" bolta hai. Yeh JS ki 1995 ki galti hai, theek nahi kar sakte, purani websites toot jayengi.
- `0.1 + 0.2` bilkul 0.3 nahi. Computer dashamlav aise hi rakhta hai. Paise **paise mein** (poora number) rakho.

### Galti mat karna
`const` badla to error:

```js fail
const pi = 3;
pi = 4;
```

Par `const` list ke **andar** ka saamaan badal sakta hai (Chapter 8). Dabba seal hai, andar wala thaila nahi.

### Yaad rakho
const pehle, let zaroorat par, var kabhi nahi.

### Practice
Q2.1 Apna naam, umar aur "kya pasand hai chai" teen variables mein rakho aur type print karo.
Q2.2 Do variables ki value adla-badli karo.
Q2.3 `let x; console.log(x)` kya dega? `null` se farak?
Q2.4 49.99 rupaye ko poore number mein kaise rakhoge?
Q2.5 Yeh naam sahi hain? `2din`, `mera_naam`, `class`, `$rs`.

## 3. Hisaab aur tulna

### Kahani
Teacher poochhe: "5 aur '5' same hain?" Dheela teacher: "Haan." Sakht teacher: "Nahi, ek number hai, ek likha hua." JS mein `==` dheela, **`===` sakht**. Sakht lo.

### Matlab kya hai
- `+ - * /`, `%` bacha hua, `**` ghaat.
- `===` barabar, `!==` barabar nahi, `< > <= >=`.
- `&&` aur, `||` ya, `!` ulta.
- **Falsy** (jhooth jaise): `false, 0, "", null, undefined, NaN`. Baaki sab truthy.
- `??` = sirf `null`/`undefined` ho to doosra lo.

### Code
```js
console.log(17 % 5, 2 ** 10, Math.floor(17 / 5));
console.log(5 == "5", 5 === "5");
console.log("5" + 3, "5" - 3, Number("5") + 3);
console.log(Number("chai"), NaN === NaN, Number.isNaN(NaN));

const chai = 0;
console.log(chai || 10, chai ?? 10);
let n = 5;
n += 2;
n++;
console.log(n);
```

### Line by line
- `"5" + 3` = `"53"` (jod diya), `"5" - 3` = `2` (hisaab kiya). Isliye pehle `Number()` karo.
- `NaN` = "number nahi". Khud ke barabar bhi nahi! `Number.isNaN` se poochho.
- 0 chai sach mein 0 hai. `||` ne use jhooth samajh kar 10 de diya, `??` ne nahi.

### Galti mat karna
`if (score)` likha aur score 0 tha, to "score hai hi nahi" samajh liya. Saaf likho: `if (score !== undefined)`.

### Yaad rakho
Hamesha `===`. Default ke liye `??`.

### Practice
Q3.1 135 minute ko ghante aur minute mein badlo.
Q3.2 Pehle socho phir chalao: `"2" + 2 + 2`, `2 + 2 + "2"`, `"6" / "2"`.
Q3.3 Number even hai ya nahi, `true`/`false` print karo.
Q3.4 `[] == false` kya deta hai? Isse kya seekha?
Q3.5 User ne naam khaali `""` diya to "Mehmaan" dikhao, `??` ya `||`?

## 4. String: text ka khel

### Kahani
Motiyon ki maala. Har moti ka number, **0 se**. Maala kaat sakte ho, jod sakte ho, par ek moti badal nahi sakte, nayi maala banti hai.

### Matlab kya hai
- **Template string**: backtick `` ` `` mein `${...}` se value daalo. Kai line bhi chalegi.
- `length`, `[0]`, `at(-1)` aakhri.
- `toUpperCase()`, `trim()`, `includes()`, `slice()`, `split()`, `replaceAll()`, `padStart()`.

### Code
```js
const s = "  Masala Chai  ".trim();
console.log(s.length, s[0], s.at(-1));
console.log(s.toUpperCase(), s.includes("Chai"));
console.log(s.slice(0, 6), s.split(" "));
console.log(s.replaceAll("a", "@"));

const rs = 20;
console.log(`${s} ${rs} ki, 3 ki ${rs * 3}`);
console.log("7".padStart(3, "0"), "ha".repeat(3));
```

### Line by line
- `slice(0, 6)`: 0 se 5 tak. 6 shaamil nahi.
- `${rs * 3}` ke andar hisaab bhi chalta hai.
- Koi method purani string nahi badalta, nayi deta hai.

### Galti mat karna
`s.toUpperCase();` likh kar chhod diya to kuch nahi badla. `s = s.toUpperCase()` karo ya naye naam mein rakho.

### Yaad rakho
Backtick lo, `${}` se bharo.

### Practice
Q4.1 "riya sharma" ko "Riya Sharma" banao.
Q4.2 Shabd ulta padhne par same hai? (`madam`)
Q4.3 `"9876543210"` ko `"******3210"` dikhao.
Q4.4 Vaakya mein kitne shabd hain, beech mein zyada space ho tab bhi.
Q4.5 `"👍".length` kya hai? Kyun?

## 5. if, switch aur chhota if

### Kahani
Baarish? Chhata lo. Warna topi. Zindagi bhar yahi karte ho: **agar... to... warna**.

### Matlab kya hai
- `if (...) { } else if (...) { } else { }`
- **Ternary**: `shart ? haan : na`. Chhote faisle ke liye.
- `switch` = ek cheez ko kai se milao. Har `case` ke baad `break`.

### Code
```js
const marks = 72;
if (marks >= 90) console.log("Shabash!");
else if (marks >= 40) console.log("Pass");
else console.log("Phir se");

const ticket = marks > 50 ? "muft" : "50 rupaye";
console.log(ticket);

const din = "itwaar";
switch (din) {
  case "shaniwaar":
  case "itwaar":
    console.log("Chhutti");
    break;
  default:
    console.log("School");
}
```

### Line by line
- Upar se neeche, pehla sach mila to baaki chhod diye. Isliye bada number pehle.
- Do case ek saath likhe to dono ka ek kaam.

### Galti mat karna
`if (x = 5)` hisaab nahi, x mein 5 **daal** diya, aur hamesha sach! `===` likho. Aur `break` bhoole to neeche wale case bhi chalenge.

### Yaad rakho
Sabse sakht shart sabse upar.

### Practice
Q5.1 Umar se batao: bachcha (13 se kam), teenager (20 se kam), bada.
Q5.2 Teen number mein sabse bada, bina `Math.max`.
Q5.3 Leap year pata karo.
Q5.4 Mahine ka number lekar kitne din. `switch` se.
Q5.5 `const r = a > b ? a : b;` ko `if` mein likho.

## 6. Loops: baar-baar

### Kahani
Teacher: "100 baar likho: main shor nahi karunga." Tum likho to haath dukhe. Computer ko loop do.

### Matlab kya hai
- `for (let i = 0; i < 5; i++)` = ginti wala.
- `for (const x of list)` = har cheez ek-ek karke. **Sabse zyada kaam aata hai.**
- `while (shart)` = jab tak sach.
- `break` bahar niklo, `continue` agla chakkar.

### Code
```js
for (let i = 1; i <= 3; i++) console.log("Table", 7 * i);

for (const phal of ["aam", "kela"]) console.log(phal);

let paise = 100, din = 0;
while (paise >= 30) {
  paise -= 30;
  din++;
}
console.log(din, "din chale,", paise, "bache");

for (const c of "a1b2") {
  if (c >= "0" && c <= "9") continue;
  console.log(c);
}
```

### Line by line
- `for` mein teen hisse: shuru, kab tak, har baar kya.
- `continue` ne number chhod diye.

### Galti mat karna
`while` mein andar kuch badla nahi to **anant loop**, program atak jayega. `Ctrl+C` se roko. Aur list ke liye `for...in` mat lo, woh index ko text mein deta hai. `for...of` lo.

### Yaad rakho
List hai to `for...of`. Ginti hai to `for`. Pata nahi kab tak to `while`.

### Practice
Q6.1 1 se 100 ka jod.
Q6.2 Taaron ka triangle, 4 line.
Q6.3 FizzBuzz 1 se 15: 3 par Fizz, 5 par Buzz, dono par FizzBuzz.
Q6.4 Number ke digits ka jod (`4729` → 22).
Q6.5 20 tak ke prime numbers.

## Revision Test 1

R1.1 `const`, `let`, `var`: kaunsa kab?
R1.2 `==` aur `===` ka farak, do example.
R1.3 Falsy values ki list likho.
R1.4 `"abc"` ke beech wala akshar bada karke `"aBc"` banao.
R1.5 1 se 50 mein jo 7 se bhaag ho unka jod.
R1.6 `for...of` aur `while`, kab kaunsa?

## Project 1: Number Pehchano

**Goal:** Computer ne number socha hai. Anumaan do, computer bataye bada ya chhota.

**Kaise dikhega:**

```text
50 -> chhota hai, bada bolo
75 -> bada hai, chhota bolo
62 -> chhota hai, bada bolo
68 -> Sahi! 4 baar mein
```

**Niyam:**

- Number 1 se 100.
- Computer khud bhi khele: har baar beech wala number bole.
- 7 se zyada baar kabhi na lage.

**Steps:**

1. Chhupa number 68 rakho.
2. Do had: 1 aur 100. Beech nikaalo.
3. Jawab ke hisaab se ek had khiskao, jab tak mile nahi.

**Extra challenge:** 1 se 100 har number ke liye khelo aur sabse zyada kitni baar lagi, batao.
