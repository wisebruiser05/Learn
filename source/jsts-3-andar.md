# Part 3: Andar ki baat

## 14. Scope aur Closure

### Kahani
Mummy ne tiffin pack kiya aur school bhej diya. Mummy ghar par, par tiffin **saath** hai. Function bhi jahan bana wahan ke variables **bag mein** le jaata hai. Yeh **closure** hai.

### Matlab kya hai
- **Scope** = variable kahan tak dikhta hai. `let`/`const` apne `{}` ke andar.
- Andar wala bahar dekh sakta hai, bahar wala andar nahi.
- **Closure** = function + uske bag ke variables.
- **Hoisting**: `function` upar likhne se pehle bhi bula sakte ho, `const` arrow nahi.

### Code
```js
function gullak() {
  let paise = 0;
  return {
    daalo(x) { paise += x; return paise; },
    kitne: () => paise,
  };
}
const riya = gullak();
const aman = gullak();
riya.daalo(10);
riya.daalo(5);
aman.daalo(100);
console.log(riya.kitne(), aman.kitne(), riya.paise);

const guna = (n) => (x) => x * n;
const double = guna(2);
console.log(double(21), [1, 2, 3].map(guna(10)));

const kaam = [];
for (let i = 0; i < 3; i++) kaam.push(() => i);
console.log(kaam.map((f) => f()));
```

### Line by line
- `paise` bahar se koi nahi chhoo sakta. Sirf `daalo` aur `kitne`.
- Riya aur Aman ke alag bag.
- `guna(2)` ne ek function **lautaya** jise 2 yaad hai.
- `let i` har chakkar mein naya. `var` hota to teeno 3 dete!

### Galti mat karna
Line aane se pehle `const` use kiya:

```js fail
console.log(x);
const x = 5;
```

### Yaad rakho
Function apna bag saath le jaata hai.

### Practice
Q14.1 `counter()` jo `badhao`, `ghatao`, `reset` de.
Q14.2 `ekBaar(fn)`: kitni bhi baar bulao, kaam ek hi baar.
Q14.3 `yaadWala(fn)` (memoize): same input par dobara hisaab na kare.
Q14.4 `var` wale loop ka output pehle socho phir dekho.
Q14.5 `debounce(fn, ms)` kya hai? Banao.

## 15. this: main kaun?

### Kahani
"**Mera** ghar" kaun bole us par depend karta hai. Riya bole to Riya ka, Aman bole to Aman ka. `this` bilkul waisa: **kaun bula raha hai**.

### Matlab kya hai

| Kaise bulaya | `this` |
|---|---|
| `riya.hello()` | `riya` |
| `hello()` akela | `undefined` |
| `hello.call(aman)` | `aman` |
| `new Kutta()` | naya object |
| arrow `=>` | jahan **likha** gaya wahan ka |

- `bind(x)` = hamesha ke liye baandh do.

### Code
```js
const riya = {
  naam: "Riya",
  dost: ["Aman", "Zoya"],
  hello() { return "Main " + this.naam; },
  dikhao() { return this.dost.map((d) => `${this.naam}-${d}`); },
};
console.log(riya.hello());
console.log(riya.hello.call({ naam: "Om" }));
console.log(riya.dikhao());

const pakka = riya.hello.bind(riya);
console.log(pakka());
```

### Line by line
- `dikhao` ke andar arrow hai, isliye uska `this` bhi riya. Purana `function` hota to toot jaata.
- `call` ne us waqt ke liye `this` badla.

### Galti mat karna
Method ko nikaal kar akela bulaya to `this` kho gaya:

```js fail
const riya = { naam: "Riya", hello() { return this.naam; } };
const f = riya.hello;
f();
```

`setTimeout(riya.hello, 100)` mein bhi yahi hota hai. `() => riya.hello()` likho.

### Yaad rakho
Dot ke baayein kaun hai, wahi `this`. Arrow apna nahi rakhta.

### Practice
Q15.1 Object `gaadi` jisme `tez()` speed 10 badhaye aur `this` lautaye, taaki `gaadi.tez().tez()` chale.
Q15.2 `call`, `apply`, `bind` ka farak.
Q15.3 Method ko arrow banaya: `hello: () => this.naam`. Kya hoga?
Q15.4 Apna `meraBind(fn, obj)`.

## 16. Prototype aur Class

### Kahani
Tumhe cycle chalana nahi aata? Papa se poochho. Unhe nahi aata? Dada se. JS object mein cheez na mile to woh apne **prototype** se poochhta hai, phir uske prototype se.

### Matlab kya hai
- **Prototype chain** = poochhne ki seedhi.
- **`class`** = usi ka saaf tareeka.
- `#paise` = sach mein private.
- `static` = class ka apna. `get`/`set` = field jaisa dikhne wala method.
- `extends`, `super` = papa se lo.

### Code
```js
class Khaata {
  static #kitne = 0;
  #paise = 0;
  constructor(naam) {
    this.naam = naam;
    Khaata.#kitne++;
  }
  get paise() { return this.#paise; }
  daalo(x) {
    if (x <= 0) throw new Error("Galat rakam");
    this.#paise += x;
    return this;
  }
  static ginti() { return Khaata.#kitne; }
}

class Bachat extends Khaata {
  byaj(pct) { return this.daalo((this.paise * pct) / 100); }
  daalo(x) {
    console.log("  +", x);
    return super.daalo(x);
  }
}

const k = new Bachat("Riya").daalo(1000).byaj(5);
console.log(k.naam, k.paise, Khaata.ginti());
console.log(k instanceof Khaata, Object.hasOwn(k, "daalo"));
console.log(Object.getPrototypeOf(k) === Bachat.prototype);
```

### Line by line
- `daalo` `k` ke paas nahi (`false`), uske prototype `Bachat` par hai. Hazaar khaate, method ek.
- `return this` se jod-jod kar bulaya.
- `k.#paise` bahar likho to file chalegi hi nahi.

### Galti mat karna
`extends` wali class ke constructor mein `super()` se pehle `this` mat chhuo. Aur teen-chaar level ka khaandaan mat banao, tukde jodna (composition) behtar.

### Yaad rakho
Nahi mila to prototype se poochho. Class usi ki saaf shakl.

### Practice
Q16.1 `Rectangle` class: `area`, `badaKaro(x)`. `Square` uska bachcha.
Q16.2 `Taapmaan` class: `get f()` aur `set f(v)` jo Celsius badle.
Q16.3 `Stack` class private array ke saath: push, pop, peek, size.
Q16.4 `[].map` kahan rehta hai? Chain dikhao.
Q16.5 Bina class ke `Object.create` se prototype banao.

## 17. Errors sambhalo

### Kahani
Circus mein upar rassi, neeche **jaal**. Gire to bhi bache. `try` = rassi, `catch` = jaal, `finally` = show ke baad safai, har haal mein.

### Matlab kya hai
- `throw new Error("...")` = gadbad ki ghanti.
- Apni class: `class PaiseKam extends Error`.
- `{ cause: e }` = asli wajah saath rakho.
- Pakdo wahin jahan **kuch kar sako**. Warna upar jaane do.

### Code
```js
class PaiseKam extends Error {
  name = "PaiseKam";
  constructor(kitne) {
    super(`${kitne} rupaye kam hain`);
    this.kitne = kitne;
  }
}
function kharido(paas, daam) {
  if (paas < daam) throw new PaiseKam(daam - paas);
  return paas - daam;
}
for (const paas of [100, 20]) {
  try {
    console.log("Bacha", kharido(paas, 50));
  } catch (e) {
    if (!(e instanceof PaiseKam)) throw e;
    console.log(`${e.name}: ${e.message}, udhaar lo ${e.kitne}`);
  } finally {
    console.log("Shukriya");
  }
}
function config(t) {
  try { return JSON.parse(t); }
  catch (e) { throw new Error("Config kharaab", { cause: e }); }
}
try { config("{"); }
catch (e) { console.log(e.message, "<-", e.cause.name); }
```

### Line by line
- Sirf apni jaani-pehchaani error pakdi. Baaki `throw e` se upar.
- `cause` se asli `SyntaxError` nahi khoya.

### Galti mat karna
Khaali `catch {}` sabse buri aadat. Galti chhup gayi, 3 din dhoondte raho. Aur `throw "text"` mat karo, usme stack (kahan hua) nahi hota.

### Yaad rakho
Error phenko saaf naam ke saath, pakdo jahan ilaaj ho.

### Practice
Q17.1 `umarLo(x)`: number nahi to TypeError, 0-120 se bahar to RangeError.
Q17.2 `koshish(fn, default)`: error aaye to default.
Q17.3 `finally` mein `return` likha to kya hota hai?
Q17.4 `retry(fn, n)`: n baar try, phir aakhri error.

## 18. Iterators aur Generators

### Kahani
Chocolate dispenser: button dabao, **ek** niklegi. Saari ek saath nahi. Generator bhi maango to ek deta hai, phir **ruk** jaata hai.

### Matlab kya hai
- `function*` aur `yield` = ek do aur ruko.
- `for...of`, `...` un sab par chalta hai jinke paas `[Symbol.iterator]` ho.
- Anant list bhi bana sakte ho, kyunki maangne par hi banti hai.
- Iterator ke apne `map`, `filter`, `take` bhi hain, bina poori list banaye.

### Code
```js
function* ginti(se = 1) {
  while (true) yield se++;
}
const g = ginti();
console.log(g.next(), g.next().value);
console.log(ginti().filter((x) => x % 7 === 0).take(3).toArray());

class Playlist {
  #gaane = ["A", "B", "C"];
  *[Symbol.iterator]() { yield* this.#gaane; }
}
const p = new Playlist();
console.log([...p]);
for (const gaana of p) if (gaana !== "B") console.log(gaana);

function* panne(list, n) {
  for (let i = 0; i < list.length; i += n) yield list.slice(i, i + n);
}
console.log([...panne([1, 2, 3, 4, 5], 2)]);
```

### Line by line
- `while (true)` anant hai par atka nahi, `yield` par rukta hai.
- `take(3)` ke baad ginti ruk gayi.
- `Playlist` ab `for...of` samajhti hai.

### Galti mat karna
Generator ek hi baar chalta hai. Dobara `[...g]` khaali dega. Aur `[...ginti()]` memory bhar dega, pehle `take`.

### Yaad rakho
yield = do aur ruko.

### Practice
Q18.1 `range(a, b, step)` generator.
Q18.2 Fibonacci generator, pehle 10.
Q18.3 Object ko `for...of` layak banao: `{se: 1, tak: 5}`.
Q18.4 Folder ka ped (nested list) `yield*` se seedha karo.

## 19. Modules: code baanto

### Kahani
Ek hi kamre mein kitchen, bathroom, bedroom? Nahi. Alag kamre, beech mein darwaze. **`export`** = darwaza kholo, **`import`** = andar lo.

### Matlab kya hai
- `export const x`, `export function f` = naam se bahar.
- `export default` = file ki ek mukhya cheez.
- `import { x } from "./file.js"`.
- Purana tareeka (CommonJS): `require`, `module.exports`. Purane code mein milega.
- **npm** = duniya bhar ka saamaan. `npm install naam`.

### Code
```js file=hisaab.js
export const GST = 18;
export const kul = (rs) => rs + (rs * GST) / 100;
export default function bill(naam, rs) {
  return `${naam}: ${kul(rs)}`;
}
```

```js
import bill, { GST, kul as jod } from "./hisaab.js";
import * as sab from "./hisaab.js";
import { basename } from "node:path";

console.log(bill("Riya", 100), GST, jod(50));
console.log(Object.keys(sab));
console.log(basename("/ghar/photo.png"));

const m = await import("./hisaab.js");
console.log(m.GST);
```

### Line by line
- Default bina bracket, baaki `{}` mein. `as` se naam badla.
- `node:` = Node ke andar wali library.
- `await import()` = zaroorat par hi laao.
- Node mein naye tareeke ke liye `package.json` mein `"type": "module"` rakho.

### Galti mat karna
Do file ek doosre ko import karein (circular) to ek ko adhoora milega. Saanjhi cheez teesri file mein nikaalo. Aur npm package daalne se pehle dekho: kitne log use karte hain, kab update hua. Koi bhi package tumhare computer par code chalata hai!

### Yaad rakho
Ek file, ek kaam. export kholo, import lo.

### Practice
Q19.1 `shapes.js` mein do functions, doosri file se use karo.
Q19.2 Named aur default export mein kab kaunsa?
Q19.3 Module ka variable kitni baar banta hai? Counter se dikhao.
Q19.4 `package.json` mein `^1.4.2` ka matlab? `package-lock.json` kyun?

## Revision Test 3

R3.1 Closure ek line aur ek example.
R3.2 `this` ke chaar niyam.
R3.3 Prototype chain mein `toString` kahan milta hai?
R3.4 `ekBaar` wale function mein closure ne kya yaad rakha?
R3.5 `class` mein `#x` aur `_x` ka farak.
R3.6 `event.on("a", f)` aur `event.emit("a", 5)` wali class banao.

## Project 3: Mini Library (event wala store)

**Goal:** Chhota `Store`: data rakho, badlo, badalte hi sabko khabar, aur undo.

**Kaise dikhega:**

```text
Khabar: {"chai":1}
Khabar: {"chai":2}
Undo:   {"chai":1}
Bahar se badla? {"chai":1}
```

**Niyam:**

- `store.js` alag module, state `#private`.
- `badlo(fn)`: fn purani state le kar **nayi** state de.
- `suno(fn)` sunna band karne wala function lautaye.
- Bahar se koi state chhed na sake.

**Steps:**

1. Class aur `state` getter.
2. Sunne walon ka Set.
3. Undo ke liye purani states ka dher.

**Extra challenge:** `for (const s of store)` poora itihaas de (generator).
