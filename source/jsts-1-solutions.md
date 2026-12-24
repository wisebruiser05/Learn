### Q1.1
```js
console.log("Riya");
console.log("Class", 5);
```
### Q1.2
`4` aaya. Console JS ka turant jawab dene wala khilona hai, `console.log` likhna bhi zaroori nahi.
### Q1.3
```js
console.log(1, 2);
console.log(1 + 2);
```
Pehla do cheezein, doosra ek jod.
### Q1.4
HTML = maidan aur pitch. CSS = jersey ke rang, ghaas ki kataai. JS = khiladi jo daudte hain, scoreboard jo badalta hai.
### Q2.1
```js
const naam = "Riya", umar = 10, chaiPasand = true;
console.log(typeof naam, typeof umar, typeof chaiPasand);
```
### Q2.2
```js
let a = "chai", b = "coffee";
const thali = a;
a = b;
b = thali;
console.log(a, b);
```
Chapter 11 mein ek line wala tareeka aayega.
### Q2.3
`undefined`: kuch rakha hi nahi. `null`: tumne khud kaha "khaali hai".
### Q2.4
```js
const paise = 4999;
console.log(paise * 3, `${(paise * 3) / 100} rupaye`);
```
Hisaab paise mein, dikhate waqt 100 se bhaag.
### Q2.5
`2din` galat (number se shuru). `class` galat (JS ka apna shabd). `mera_naam` aur `$rs` sahi.
### Q3.1
```js
const m = 135;
console.log(Math.floor(m / 60), "ghante", m % 60, "minute");
```
### Q3.2
```js
console.log("2" + 2 + 2, 2 + 2 + "2", "6" / "2");
```
Baayein se daayein. Text mil gaya to uske baad `+` sirf jodta hai. `/` hamesha hisaab.
### Q3.3
```js
const n = 14;
console.log(n % 2 === 0);
```
### Q3.4
`true`! Khaali list pehle text `""`, phir 0 ban jaati hai. Seekh: `==` ke jaadu mein mat pado, `===` lo.
### Q3.5
`||`, kyunki `""` ko bhi khaali maanna hai. `??` sirf `null`/`undefined` par chalta hai.
### Q4.1
```js
const s = "riya sharma";
let out = "";
for (const w of s.split(" ")) out += w[0].toUpperCase() + w.slice(1) + " ";
console.log(out.trim());
```
### Q4.2
```js
const s = "madam";
console.log(s === [...s].reverse().join(""));
```
### Q4.3
```js
const p = "9876543210";
console.log(p.slice(-4).padStart(p.length, "*"));
```
### Q4.4
```js
console.log("  main   chai  peeta hoon ".trim().split(/\s+/).length);
```
`/\s+/` = ek ya zyada khaali jagah.
### Q4.5
```js
console.log("👍".length, [..."👍"].length);
```
JS text ko 16-bit tukdon mein ginta hai, emoji ke 2 tukde. `[...]` asli akshar ginta hai.
### Q5.1
```js
const umar = 15;
if (umar < 13) console.log("bachcha");
else if (umar < 20) console.log("teenager");
else console.log("bada");
```
### Q5.2
```js
const a = 4, b = 9, c = 7;
let bada = a;
if (b > bada) bada = b;
if (c > bada) bada = c;
console.log(bada);
```
### Q5.3
```js
for (const y of [2000, 1900, 2028, 2027])
  console.log(y, (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0);
```
### Q5.4
```js
const m = 2;
switch (m) {
  case 2: console.log("28 ya 29"); break;
  case 4: case 6: case 9: case 11: console.log(30); break;
  default: console.log(31);
}
```
### Q5.5
```js
const a = 3, b = 8;
let r;
if (a > b) r = a;
else r = b;
console.log(r);
```
### Q6.1
```js
let jod = 0;
for (let i = 1; i <= 100; i++) jod += i;
console.log(jod);
```
### Q6.2
```js
for (let i = 1; i <= 4; i++) console.log("*".repeat(i));
```
### Q6.3
```js
let out = "";
for (let i = 1; i <= 15; i++) {
  if (i % 15 === 0) out += "FizzBuzz ";
  else if (i % 3 === 0) out += "Fizz ";
  else if (i % 5 === 0) out += "Buzz ";
  else out += i + " ";
}
console.log(out);
```
Dono wali shart sabse upar.
### Q6.4
```js
let n = 4729, jod = 0;
while (n > 0) {
  jod += n % 10;
  n = Math.floor(n / 10);
}
console.log(jod);
```
### Q6.5
```js
let out = "";
for (let n = 2; n <= 20; n++) {
  let prime = true;
  for (let i = 2; i * i <= n; i++) if (n % i === 0) prime = false;
  if (prime) out += n + " ";
}
console.log(out);
```
### R1.1
`const` hamesha pehle. `let` jab value badalni ho. `var` kabhi nahi, uska scope ajeeb hai.
### R1.2
`0 == ""` sach, `0 === ""` jhooth. `"5" == 5` sach, `"5" === 5` jhooth. `==` type badal kar milata hai.
### R1.3
`false`, `0` (aur `-0`, `0n`), `""`, `null`, `undefined`, `NaN`.
### R1.4
```js
const s = "abc";
console.log(s[0] + s[1].toUpperCase() + s[2]);
```
### R1.5
```js
let jod = 0;
for (let i = 7; i <= 50; i += 7) jod += i;
console.log(jod);
```
### R1.6
`for...of`: list ya text ki har cheez. `while`: jab pata nahi kitni baar.
### P1
```js
function khelo(chhupa, bolo) {
  let se = 1, tak = 100, baar = 0;
  while (true) {
    const beech = Math.floor((se + tak) / 2);
    baar++;
    if (beech === chhupa) {
      if (bolo) console.log(`${beech} -> Sahi! ${baar} baar mein`);
      return baar;
    }
    const chhota = beech < chhupa;
    if (bolo) console.log(beech, "->", chhota
      ? "chhota hai, bada bolo" : "bada hai, chhota bolo");
    if (chhota) se = beech + 1;
    else tak = beech - 1;
  }
}
khelo(68, true);

let sabse = 0;                                       // extra
for (let n = 1; n <= 100; n++) sabse = Math.max(sabse, khelo(n, false));
console.log("Sabse zyada", sabse, "baar");
```
(Function agle chapter mein hai. Bina function ke `while` wala hissa akela bhi chalega.) Har baar aadha: 100 → 50 → 25 → 12 → 6 → 3 → 1. Isliye 7 kaafi.
