### Q7.1
```js
const f = (c) => (c * 9) / 5 + 32;
console.log(f(37), f(100));
```
### Q7.2
```js
const bill = (rs, tip = 10) => rs + (rs * tip) / 100;
console.log(bill(200), bill(200, 0));
```
### Q7.3
```js
const sabseLamba = (...shabd) => {
  let s = "";
  for (const x of shabd) if (x.length > s.length) s = x;
  return s;
};
console.log(sabseLamba("chai", "samosa", "pani"));
```
### Q7.4
```js
const baarBaar = (n, kaam) => {
  for (let i = 1; i <= n; i++) kaam(i);
};
baarBaar(3, (i) => console.log("Namaste", i));
```
### Q7.5
`undefined`. JS ne `{}` ko object nahi, function ka body samjha, aur `a:` ek label ban gaya. Object ke liye `({ a: x })`.
### Q8.1
```js
const m = [80, 45, 92, 67, 71];
let jod = 0;
for (const x of m) jod += x;
console.log(Math.max(...m), Math.min(...m), jod / m.length);
```
### Q8.2
```js
const l = [3, 1, 3, 2, 1], out = [];
for (const x of l) if (!out.includes(x)) out.push(x);
console.log(out);
```
`[...new Set(l)]` bhi, Chapter 12 mein.
### Q8.3
```js
const ghumao = (a, n) => {
  const k = n % a.length;
  return [...a.slice(-k), ...a.slice(0, -k)];
};
console.log(ghumao([1, 2, 3, 4, 5], 2));
```
### Q8.4
```js
const a = ["Riya", "Aman"], b = ["Aman", "Zoya"], dono = [];
for (const x of a) if (b.includes(x)) dono.push(x);
console.log(dono);
```
### Q8.5
`[1, 2]`. Dono ek hi list ke naam. Alag: `const b = [...a]`.
### Q9.1
```js
const n = [1, 2, 3, 4];
console.log(n.filter((x) => x % 2 === 0).map((x) => x * x)
  .reduce((a, b) => a + b, 0));
```
### Q9.2
```js
const ginti = "chai aur chai do".split(" ").reduce((o, s) => {
  o[s] = (o[s] ?? 0) + 1;
  return o;
}, {});
console.log(ginti);
```
### Q9.3
```js
const meraMap = (list, fn) => {
  const out = [];
  for (let i = 0; i < list.length; i++) out.push(fn(list[i], i));
  return out;
};
console.log(meraMap([1, 2, 3], (x, i) => x * i));
```
### Q9.4
```js
console.log(["main hoon", "chai do"].flatMap((v) => v.split(" ")));
```
### Q9.5
```js
const s = [
  { naam: "Riya", cls: "5A", m: 90 }, { naam: "Om", cls: "5B", m: 70 },
  { naam: "Zoya", cls: "5A", m: 95 },
];
const dher = Object.groupBy(s, (x) => x.cls);
for (const cls of Object.keys(dher)) {
  const top = dher[cls].reduce((a, b) => (b.m > a.m ? b : a));
  console.log(cls, top.naam);
}
```
### Q9.6
```js
console.log(["Om", "Anushka", "Riya"]
  .reduce((a, b) => (b.length > a.length ? b : a), ""));
```
### Q10.1
```js
const k = { naam: "Godan", lekhak: "Premchand", pages: 300 };
k.pages += 10;
console.log(k);
```
### Q10.2
```js
const d = { pen: 10, bag: 500, copy: 40 };
console.log(Object.entries(d).reduce((a, b) => (b[1] > a[1] ? b : a))[0]);
```
### Q10.3
```js
const o = { a: 1, b: 2 };
console.log(Object.fromEntries(Object.entries(o).map(([k, v]) => [v, k])));
```
### Q10.4
```js
const same = (a, b) => {
  const k = Object.keys(a);
  return k.length === Object.keys(b).length
    && k.every((x) => Object.hasOwn(b, x) && a[x] === b[x]);
};
console.log(same({ a: 1 }, { a: 1 }), same({ a: 1 }, { a: 1, b: 2 }));
```
### Q10.5
```js
const user = { naam: "Riya" };
console.log(user.address?.city ?? "pata nahi");
```
### Q11.1
```js
let a = 1, b = 2;
[a, b] = [b, a];
console.log(a, b);
```
### Q11.2
```js
const user = { naam: "Riya", password: "x", umar: 10 };
const { password, ...baaki } = user;
console.log(baaki);
```
### Q11.3
```js
console.log([...[1, 2], 3, ...[4]]);
```
### Q11.4
```js
const settings = (user) => ({ rang: "neela", size: 16, ...user });
console.log(settings({ size: 20 }));
```
Default pehle, user baad mein.
### Q11.5
```js
const state = { user: { naam: "Riya", pata: { sheher: "Pune", pin: 1 } } };
const naya = {
  ...state,
  user: { ...state.user,
          pata: { ...state.user.pata, sheher: "Goa" } },
};
console.log(state.user.pata.sheher, naya.user.pata);
```
### Q12.1
```js
const pehlaDobara = (l) => {
  const dekha = new Set();
  for (const x of l) {
    if (dekha.has(x)) return x;
    dekha.add(x);
  }
};
console.log(pehlaDobara([3, 5, 1, 5, 3]));
```
### Q12.2
```js
const kram = (s) => [...s.toLowerCase()].sort().join("");
console.log(kram("listen") === kram("Silent"));
```
### Q12.3
```js
const m = Map.groupBy(["chai", "aam", "chini"], (s) => s[0]);
console.log(m);
```
### Q12.4
`WeakMap` mein key object hota hai, aur woh object kahin aur use na ho to entry khud saaf. Example: kisi DOM element ke saath apna data, element gaya to data bhi gaya.
### Q13.1
```js
const o = { d: new Date(0), f() {}, u: undefined, n: NaN };
console.log(JSON.parse(JSON.stringify(o)));
```
Function aur `undefined` gayab, Date text ban gaya, NaN `null`. `structuredClone` behtar (function wahan bhi nahi).
### Q13.2
```js
const din = (new Date("2027-03-01") - new Date("2027-01-04")) / 864e5;
console.log(Math.floor(din / 7), "hafte", din % 7, "din");
```
### Q13.3
```js
const paasa = () => Math.floor(Math.random() * 6) + 1;
const sab = Array.from({ length: 1000 }, paasa);
console.log(Math.min(...sab), Math.max(...sab));
```
### Q13.4
```js
const d = new Date("2027-01-26T00:00:00Z");
console.log(new Intl.DateTimeFormat("en-IN",
  { day: "numeric", month: "long", year: "numeric",
    timeZone: "UTC" }).format(d));
```
`timeZone` na do to kisi desh mein 25 January dikh sakta hai.
### Q13.5
```js
const u = { naam: "Riya", password: "aam" };
console.log(JSON.stringify(u,
  (k, v) => (k === "password" ? undefined : v)));
```
### R2.1
map: har ek ko badlo. filter: kuch rakho. reduce: sabko ek banao.
### R2.2
```js
console.log([3, 20, 100].sort());
```
Text ki tarah: "100" < "20" < "3".
### R2.3
Failana (`[...a]`), copy + badlav (`{...o, x: 1}`), bacha hua pakadna (`(...sab)` ya `[a, ...baaki]`).
### R2.4
Upari: andar ke object saanjhe. Gehri: sab alag. `{...o}` upari, `structuredClone` gehri.
### R2.5
```js
const g = {};
for (const c of "masala chai") if (c !== " ") g[c] = (g[c] ?? 0) + 1;
console.log(Object.entries(g).reduce((a, b) => (b[1] > a[1] ? b : a)));
```
### R2.6
Object: tay fields. Map: keys badalti hain, bahut hain, ya text nahi.
### P2
```js
const balls = [
  { kaun: "Riya", run: 4 }, { kaun: "Riya", run: 4 },
  { kaun: "Aman", run: 0, wide: true }, { kaun: "Riya", run: 4 },
  { kaun: "Riya", run: 0 }, { kaun: "Aman", run: 6 },
  { kaun: "Aman", run: 0, wide: true }, { kaun: "Aman", run: 0 },
  { kaun: "Aman", run: 0, out: true },
];
const log = new Map(["Riya", "Aman", "Zoya"]
  .map((n) => [n, { run: 0, ball: 0 }]));
let kul = 0, out = 0, sahi = 0, sookhi = 0, sabseSookhi = 0;

for (const b of balls) {
  kul += b.run + (b.wide ? 1 : 0);
  if (b.out) out++;
  if (b.wide) continue;                 // wide = ball nahi ginte
  sahi++;
  const k = log.get(b.kaun);
  k.run += b.run;
  k.ball++;
  sookhi = b.run === 0 ? sookhi + 1 : 0;
  sabseSookhi = Math.max(sabseSookhi, sookhi);
}

console.log(`Kul: ${kul}/${out} (${Math.floor(sahi / 6)}.${sahi % 6} over)`);
for (const [naam, { run, ball }] of log) {
  const sr = ball ? Math.round((run / ball) * 100) : 0;
  console.log(naam.padEnd(5), String(run).padStart(3), "run",
              String(ball).padStart(2), "ball ", "SR", sr);
}
const kitne = (r) => balls.filter((b) => b.run === r && !b.wide).length;
console.log(`Chauke: ${kitne(4)}, Chhakke: ${kitne(6)}`);
console.log("Sabse lambi sookhi:", sabseSookhi);           // extra
```
