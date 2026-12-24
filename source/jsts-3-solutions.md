### Q14.1
```js
const counter = () => {
  let n = 0;
  return { badhao: () => ++n, ghatao: () => --n, reset: () => (n = 0) };
};
const c = counter();
console.log(c.badhao(), c.badhao(), c.ghatao(), c.reset());
```
### Q14.2
```js
const ekBaar = (fn) => {
  let hua = false, v;
  return (...a) => {
    if (!hua) { hua = true; v = fn(...a); }
    return v;
  };
};
const f = ekBaar(() => { console.log("chala"); return 7; });
console.log(f(), f());
```
### Q14.3
```js
const yaadWala = (fn) => {
  const yaad = new Map();
  return (x) => {
    if (!yaad.has(x)) yaad.set(x, fn(x));
    return yaad.get(x);
  };
};
const sq = yaadWala((x) => { console.log("  hisaab", x); return x * x; });
console.log(sq(9));
console.log(sq(9));
```
### Q14.4
```js
const k = [];
for (var i = 0; i < 3; i++) k.push(() => i);
console.log(k.map((f) => f()));
```
`var` poore function mein ek hi. Loop ke baad woh 3 hai, sab wahi dekhte hain.
### Q14.5
Baar-baar bulao to purana radd, ant mein ruk kar **ek** baar. Search box ke liye.
```js
const debounce = (fn, ms) => {
  let t;
  return (...a) => {
    clearTimeout(t);
    t = setTimeout(() => fn(...a), ms);
  };
};
const dhoondo = debounce((q) => console.log("dhoondha:", q), 30);
for (const q of ["c", "ch", "chai"]) dhoondo(q);
```
### Q15.1
```js
const gaadi = {
  speed: 0,
  tez() { this.speed += 10; return this; },
};
console.log(gaadi.tez().tez().speed);
```
### Q15.2
`call(obj, a, b)` abhi chalao, args alag-alag. `apply(obj, [a, b])` abhi, args list mein. `bind(obj)` abhi mat chalao, bandha hua function do.
### Q15.3
Arrow ka `this` object nahi, bahar wala hota hai. Module mein `undefined`, to error. Object ke method ke liye `hello() {}` likho.
### Q15.4
```js
const meraBind = (fn, obj) => (...a) => fn.call(obj, ...a);
const h = meraBind(function (x) { return this.naam + x; }, { naam: "Om" });
console.log(h("!"));
```
### Q16.1
```js
class Rectangle {
  constructor(l, b) { this.l = l; this.b = b; }
  area() { return this.l * this.b; }
  badaKaro(x) { return new this.constructor(this.l * x, this.b * x); }
}
class Square extends Rectangle {
  constructor(a) { super(a, a); }
}
console.log(new Rectangle(2, 3).badaKaro(2).area());
console.log(new Square(3).badaKaro(2) instanceof Square);
```
### Q16.2
```js
class Taapmaan {
  constructor(c) { this.c = c; }
  get f() { return (this.c * 9) / 5 + 32; }
  set f(v) { this.c = ((v - 32) * 5) / 9; }
}
const t = new Taapmaan(100);
console.log(t.f);
t.f = 32;
console.log(t.c);
```
### Q16.3
```js
class Stack {
  #a = [];
  push(x) { this.#a.push(x); return this; }
  pop() { return this.#a.pop(); }
  peek() { return this.#a.at(-1); }
  get size() { return this.#a.length; }
}
const s = new Stack().push(1).push(2);
console.log(s.pop(), s.peek(), s.size);
```
### Q16.4
```js
const a = [];
console.log(Object.hasOwn(a, "map"), Object.hasOwn(Array.prototype, "map"));
console.log(Object.getPrototypeOf(Array.prototype) === Object.prototype);
console.log(Object.getPrototypeOf(Object.prototype));
```
Array → Array.prototype → Object.prototype → null.
### Q16.5
```js
const jaanwar = { bolo() { return `${this.naam}: ${this.awaaz}`; } };
const kutta = Object.create(jaanwar);
kutta.naam = "Moti";
kutta.awaaz = "bhow";
console.log(kutta.bolo(), jaanwar.isPrototypeOf(kutta));
```
### Q17.1
```js
function umarLo(x) {
  if (typeof x !== "number" || Number.isNaN(x))
    throw new TypeError("number do");
  if (x < 0 || x > 120) throw new RangeError("0 se 120");
  return x;
}
for (const x of [10, "das", 200])
  try { console.log(umarLo(x)); }
  catch (e) { console.log(e.name, e.message); }
```
### Q17.2
```js
const koshish = (fn, d) => { try { return fn(); } catch { return d; } };
console.log(koshish(() => JSON.parse("{"), {}));
```
### Q17.3
```js
const f = () => { try { throw new Error("x"); } finally { return "nigla"; } };
console.log(f());
```
Error **gayab** ho gayi! `finally` mein `return` kabhi mat likho.
### Q17.4
```js
function retry(fn, n) {
  let aakhri;
  for (let i = 1; i <= n; i++) {
    try { return fn(i); } catch (e) { aakhri = e; }
  }
  throw aakhri;
}
console.log(retry((i) => {
  if (i < 3) throw new Error("busy");
  return "mila " + i;
}, 5));
```
### Q18.1
```js
function* range(a, b, step = 1) {
  for (let i = a; i < b; i += step) yield i;
}
console.log([...range(0, 10, 3)]);
```
### Q18.2
```js
function* fib() {
  let [a, b] = [0, 1];
  while (true) { yield a; [a, b] = [b, a + b]; }
}
console.log(fib().take(10).toArray());
```
### Q18.3
```js
const r = {
  se: 1, tak: 5,
  *[Symbol.iterator]() {
    for (let i = this.se; i <= this.tak; i++) yield i;
  },
};
console.log([...r]);
```
### Q18.4
```js
function* seedha(l) {
  for (const x of l) Array.isArray(x) ? yield* seedha(x) : yield x;
}
console.log([...seedha(["a", ["b", ["c"]], "d"])]);
```
### Q19.1
```js file=shapes.js
export const square = (a) => a * a;
export const circle = (r) => Math.PI * r * r;
```
```js
import { square, circle } from "./shapes.js";
console.log(square(4), circle(1).toFixed(2));
```
### Q19.2
Named: aam taur par yahi, naam har jagah same, editor khud import kar deta hai. Default: jab file sach mein ek hi cheez ho (React page).
### Q19.3
```js file=ginti.js
export const g = { n: 0 };
```
```js file=a.js
import { g } from "./ginti.js";
g.n++;
```
```js
import "./a.js";
import { g } from "./ginti.js";
g.n++;
console.log(g.n);
```
Ek hi baar bana, sab wahi baant rahe hain.
### Q19.4
`^1.4.2` = 1.4.2 ya usse naya, par 2 se kam. Lock file mein **theek kaunsa** version laga woh likha hai, taaki dost aur server par bilkul wahi lage. Use git mein daalo, CI mein `npm ci`.
### R3.1
Function apne janm ki jagah ke variables yaad rakhta hai: `const g = n => x => x * n`.
### R3.2
Dot se bulaya: dot ke pehle wala. Akela: `undefined`. `new`: naya object. Arrow: bahar wala. (`call/bind`: jo tum do.)
### R3.3
`Object.prototype` par, chain ke lagbhag ant mein.
### R3.4
`hua` (chal chuka?) aur `v` (pehla nateeja).
### R3.5
`#x` sach mein private, bahar likho to syntax error. `_x` sirf shishtachaar, koi bhi chhoo sakta hai.
### R3.6
```js
class Ghanti {
  #sab = new Map();
  on(naam, f) {
    if (!this.#sab.has(naam)) this.#sab.set(naam, new Set());
    this.#sab.get(naam).add(f);
    return () => this.#sab.get(naam).delete(f);
  }
  emit(naam, ...a) { for (const f of this.#sab.get(naam) ?? []) f(...a); }
}
const e = new Ghanti();
const band = e.on("a", (x) => console.log("suna", x));
e.emit("a", 5);
band();
e.emit("a", 6);
```
### P3
```js file=store.js
export class Store {
  #states;
  #kaan = new Set();
  constructor(shuru) { this.#states = [structuredClone(shuru)]; }

  get state() { return structuredClone(this.#states.at(-1)); }

  badlo(fn) {
    this.#states.push(structuredClone(fn(this.state)));
    this.#khabar();
  }
  undo() {
    if (this.#states.length > 1) this.#states.pop();
    return this.state;
  }
  suno(fn) {
    this.#kaan.add(fn);
    return () => this.#kaan.delete(fn);
  }
  #khabar() { for (const f of this.#kaan) f(this.state); }

  *[Symbol.iterator]() {                              // extra
    for (const s of this.#states) yield structuredClone(s);
  }
}
```
```js
import { Store } from "./store.js";
const s = new Store({});
const band = s.suno((x) => console.log("Khabar:", JSON.stringify(x)));
const aurEk = (o) => ({ ...o, chai: (o.chai ?? 0) + 1 });
s.badlo(aurEk);
s.badlo(aurEk);
band();
console.log("Undo:  ", JSON.stringify(s.undo()));
s.state.chai = 999;                          // sirf copy badli
console.log("Bahar se badla?", JSON.stringify(s.state));
s.badlo(aurEk);
console.log("Itihaas:", JSON.stringify([...s]));
```
