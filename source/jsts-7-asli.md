# Part 7: Asli Project ke Auzaar

## 35. Regex: text mein pattern

### Kahani
Dakiya ke paas chitthiyon ka dher hai. Woh poori chitthi nahi padhta. Uski aankh sirf ek **shakl** dhoondti hai: "lagataar 6 ank". Mil gaya to PIN code. **Regex** aisi hi aankh hai: tum shakl batao, computer text mein use dhoond kar de.

### Matlab kya hai
- **Regex** (regular expression) = text ki shakl likhne ki chhoti bhasha. `/` ke beech likhte hain: `/\d{6}/`.

| Likho | Matlab |
|---|---|
| `\d` `\w` `\s` | ank, akshar-ank-underscore, khaali jagah |
| `.` | koi bhi ek akshar (nayi line chhod kar) |
| `[abc]` `[^abc]` | inme se ek, inke alawa ek |
| `+` `*` `?` | 1 ya zyada, 0 ya zyada, 0 ya 1 |
| `{6}` `{2,4}` | theek 6, 2 se 4 |
| `^` `$` `\b` | shuru, ant, shabd ka kinara |
| `a\|b` | a ya b |
| `(...)` `(?:...)` | **group**: yaad rakho, sirf jodo |
| `(?<naam>...)` | **named group**: naam ke saath yaad rakho |
| `(?=...)` `(?!...)` | aage yeh ho, aage yeh na ho (dekho, uthao mat) |

- **Flags** `/` ke baad: `g` = saare, `i` = bada-chhota ek, `m` = har line ka `^ $`, `s` = `.` nayi line bhi le, `u` = Unicode sahi samjho.
- `re.test(text)` = haan ya nahi. `text.match(re)` = pehla. `text.matchAll(re)` = saare, groups ke saath. `text.replace(re, naya)` = badlo.

### Code
```js
const chitthi = "Riya, Pune 411001. Aman, Jaipur 302001. Ph 9876543210";

console.log(/\d{6}/.test(chitthi));
console.log(chitthi.match(/\d{6}/g));
console.log(chitthi.match(/\b\d{6}\b/g));

const PIN = /^[1-9]\d{5}$/;
for (const p of ["411001", "011001", "4110012"]) console.log(p, PIN.test(p));
```

Ab groups. Log ki line ko tukdon mein todo:

```js
const line = "2026-01-05 ERROR [bill] paise kam: 40";
const re = /^(?<din>\S+) (?<level>\w+) \[(?<kahan>\w+)\] (?<baat>.+)$/;
const { din, level, kahan, baat } = line.match(re).groups;
console.log({ din, level, kahan, baat });

const text = "Milte hain 05/01/2026 ko, phir 12/02/2026 ko";
const D = /(?<d>\d{2})\/(?<m>\d{2})\/(?<y>\d{4})/g;
console.log(text.replace(D, "$<y>-$<m>-$<d>"));
console.log([...text.matchAll(D)].map((x) => `${x.groups.m} @${x.index}`));

const snake = "meraNayaNaam".replace(/[A-Z]/g, (x) => "_" + x.toLowerCase());
console.log(snake, "1234567".replace(/\B(?=(\d{3})+$)/g, ","));
```

Laalchi aur sabr wala, Hindi, aur user ka text:

```js
const h = "<b>chai</b> aur <b>bun</b>";
console.log(h.match(/<b>.+<\/b>/)[0]);
console.log(h.match(/<b>.+?<\/b>/)[0]);

console.log(/^\w+$/.test("चाय"), /^[\p{L}\p{M}]+$/u.test("चाय"));

const dhoondo = "1+1";                       // user ne likha
console.log(new RegExp(dhoondo).test("1+1=2"));
console.log(new RegExp(RegExp.escape(dhoondo)).test("1+1=2"));
```

### Line by line
- Bina `\b` ke phone number ke andar se bhi 6 ank kat kar aa gaye: `987654`. `\b` ne shabd ka kinara maanga, to sirf PIN bache.
- **Jaanchna hai** to `^...$` zaroor. Nahi to `4110012` ke andar bhi 6 ank mil jaate.
- `$<y>` = named group ko nayi jagah rakho. `replace` mein function bhi de sakte ho.
- `.+` **laalchi** hai: jitna ho sake utna khaya, dono `<b>` nigal gaya. `.+?` pehle mauke par ruk gaya.
- `\w` sirf English akshar jaanta hai. Hindi ke liye `\p{L}` (koi bhi akshar) aur `\p{M}` (matra), `u` flag ke saath.
- `1+1` mein `+` ka khaas matlab hai, isliye seedha dhoondne par nahi mila. `RegExp.escape` ne use aam akshar bana diya. (Yeh naye browser aur Node 24 se hai.)

### Galti mat karna
**Catastrophic backtracking**: kuch pattern galat text par lakhon raaste aazmate hain. Loop ke andar loop, jaise `(a+)+`, sabse badnaam hai:

```js
const bura = /^(a+)+$/, achha = /^a+$/;
const naapo = (re, n) => {
  const text = "a".repeat(n) + "!", t = performance.now();
  re.test(text);
  return performance.now() - t;
};
naapo(bura, 15); naapo(achha, 15);                      // garam karo
const [a, b] = [naapo(bura, 18), naapo(bura, 25)];
console.log("7 akshar badhe, samay 20 guna se zyada?", b > 20 * a);
console.log("achha pattern 1 lakh akshar par tez?", naapo(achha, 1e5) < b);
```

Har naya akshar kaam ko lagbhag doguna karta hai. Server par koi aisa text bhej de to poora server jam: iska naam **ReDoS** hai. Bachav: `(x+)+` jaisi shakl mat likho, input ki lambai pehle roko (`text.length > 200` to mana), aur pattern saada rakho.

Doosri galti: `g` wala regex `test` ke saath. Woh apni jagah (`lastIndex`) yaad rakhta hai:

```js
const re = /pen/g;
console.log(re.test("pen"), re.test("pen"), re.test("pen"));
```

**Regex kab nahi:** HTML ya JSON padhna (uska parser lo: `DOMParser`, `JSON.parse`), tareekh sach mein hai ya nahi (`31/02` shakl mein sahi hai), aur email ki poori jaanch (link bhej kar dekho). Seedha `includes`, `startsWith`, `split` se ho jaye to regex mat lagao.

### Yaad rakho
Jaanchna ho to `^` aur `$`. Naam wale group lo. Loop ke andar loop mat likho.

### Practice
Q35.1 Vehicle number jaancho: `MH12AB1234` (2 akshar, 2 ank, 1-2 akshar, 4 ank). Galat wale bhi aazmao.
Q35.2 Text se saare hashtag nikaalo: `#chai #monsoon2026`. Hindi hashtag bhi chale.
Q35.3 Card number `4111 1111 1111 1234` ko `**** **** **** 1234` banao.
Q35.4 `{{naam}}` wale template mein object se values bharo. Value na mile to khaali.
Q35.5 `/^(\d+)*$/` mein khatra kya hai? Isi kaam ka surakshit pattern likho.

## 36. Debounce, throttle, cancel

### Kahani
Lift ka darwaza: koi andar aaya to 3 second ruka. Beech mein doosra aaya to ginti **phir se** 3. Jab koi nahi aata tab band: yeh **debounce**. Mele ka gate-keeper: bheed kitni bhi ho, har 10 second mein **ek** ko jaane deta hai: yeh **throttle**. Aur koi bole "rehne do, hum seedhi se jaa rahe" to lift ka bulawa **cancel**.

### Matlab kya hai
- **Debounce** = shor thamne ke baad ek baar. Search box, autosave.
- **Throttle** = shor ke beech bhi, par itne samay mein ek hi baar. Scroll, mouse, location bhejna.
- **Race condition** = do kaam saath chale aur kaun pehle khatam hoga pata nahi. Purana jawab naye ke baad aa jaye to screen par galat cheez.
- **AbortController** = "rehne do" ka button. `signal` kaam ko do, `abort()` dabao.
- **Retry** = fail hua to phir koshish, har baar zyada ruk kar (**backoff**), thoda idhar-udhar samay ke saath (**jitter**).
- **Concurrency limit** = ek waqt mein itne hi kaam.

### Code
```js file=samay.js
export function debounce(fn, ms) {
  let t;
  const f = (...a) => {
    clearTimeout(t);
    t = setTimeout(fn, ms, ...a);
  };
  f.cancel = () => clearTimeout(t);
  return f;
}
export function throttle(fn, ms) {
  let t, baaki;                          // baaki = beech ka sabse naya
  const agla = () => {
    t = undefined;
    if (baaki) { const a = baaki; baaki = undefined; f(...a); }
  };
  const f = (...a) => {
    if (t) { baaki = a; return; }
    fn(...a);
    t = setTimeout(agla, ms);
  };
  return f;
}
```

```js
import { setTimeout as ruko } from "node:timers/promises";
import { debounce, throttle } from "./samay.js";

const search = debounce((x) => console.log("dhoondo:", x), 150);
for (const x of ["c", "ch", "cha", "chai"]) { search(x); await ruko(5); }
await ruko(250);

const jagah = [];
const bhejo = throttle((x) => jagah.push(x), 200);
for (let i = 1; i <= 20; i++) bhejo(i);
await ruko(300);
console.log("20 baar bulaya, gaya:", jagah);

const save = debounce(() => console.log("kabhi nahi"), 20);
save();
save.cancel();
```

Ab race. Nakli server chhote sawaal par **dheema** hai (zyada result):

```js file=server.mjs
import { setTimeout as ruko } from "node:timers/promises";
const saaman = ["pen", "pencil", "paper", "pump"];
export default async function server(req, res) {
  const url = new URL(req.url, "http://x");
  if (url.pathname !== "/dhoondo") return false;
  const q = url.searchParams.get("q");
  await ruko(q.length === 1 ? 500 : 50);
  res.end(JSON.stringify(saaman.filter((s) => s.startsWith(q))));
  return true;
}
```

```html file=index.html
<!doctype html>
<meta charset="utf-8">
<style>body { font: 16px sans-serif; margin: 12px }</style>
<p>Bina cancel: <input id="a"> <b id="ra"></b></p>
<p>Cancel wala: <input id="b"> <b id="rb"></b></p>
<script type="module" src="app.js"></script>
```

```js file=app.js
const $ = (s) => document.querySelector(s);
const lao = async (q, signal) =>
  (await fetch("/dhoondo?q=" + encodeURIComponent(q), { signal })).json();

$("#a").addEventListener("input", async (e) => {
  $("#ra").textContent = (await lao(e.target.value)).join(", ");
});

let pichhla;
$("#b").addEventListener("input", async (e) => {
  pichhla?.abort();
  const mera = (pichhla = new AbortController());
  try {
    const list = await lao(e.target.value, mera.signal);
    $("#rb").textContent = list.join(", ");
  } catch (err) {
    if (err.name !== "AbortError") throw err;
    console.log("purana sawaal radd");
  }
});
```

```shot 420
js for (const s of ["#a", "#b"]) for (const t of ["p", "pen"]) { const i = document.querySelector(s); i.value = t; i.dispatchEvent(new Event("input")); }; undefined
wait 800
shot Dono mein pehle p likha, turant baad pen
```

Aur mazboot retry, jise beech mein roka bhi ja sake:

```js
import { setTimeout as ruko } from "node:timers/promises";

const PHIR = new Set([408, 429, 500, 502, 503, 504]);
class HttpError extends Error {
  constructor(status) { super(`HTTP ${status}`); this.status = status; }
}
async function retry(fn, { baar = 4, ms = 10, signal } = {}) {
  for (let i = 1; ; i++) {
    signal?.throwIfAborted();
    try { return await fn(i); }
    catch (e) {
      const phir = !(e instanceof HttpError) || PHIR.has(e.status);
      if (!phir || i === baar || signal?.aborted) throw e;
      const had = ms * 2 ** (i - 1);
      await ruko(had / 2 + Math.random() * (had / 2), null, { signal });
    }
  }
}
const nakliApi = (...status) => async (i) => {
  console.log("  koshish", i, "->", status[i - 1]);
  if (status[i - 1] !== 200) throw new HttpError(status[i - 1]);
  return "chai";
};
console.log(await retry(nakliApi(503, 429, 200)));
await retry(nakliApi(400)).catch((e) => console.log(e.message));

const signal = AbortSignal.any([AbortSignal.timeout(60)]);
await retry(nakliApi(503, 503, 503), { ms: 5000, signal })
  .catch((e) => console.log(e.name));
```

### Line by line
- `debounce`: har naya akshar purani ghadi mita deta hai. Sirf `chai` bacha.
- `throttle`: pehla turant gaya, beech ke chhoot gaye, par **aakhri** (20) zaroor gaya. Aakhri chhoot jaye to map par gaadi galat jagah khadi dikhegi.
- Pehle box mein `pen` likha hai par list `p` wali: dheema purana jawab baad mein aaya aur naye ko mita gaya. Doosre box mein purani request hi radd ho gayi.
- `AbortError` galti nahi hai, humne hi roka. Use chupchap lo, baaki error upar jaane do.
- `400` par retry nahi: hamara data galat hai, 10 baar bhejne se sahi nahi hoga. `503` aur `429` mein thodi der baad kaam ban sakta hai.
- Jitter (`Math.random`) isliye ki hazaar phone **ek saath** dobara na aayein.
- Aakhri mein 60 ms ka timeout tha, intezaar hazaaron ms ka. `ruko` ko `signal` diya, isliye beech mein uth gaya.

Concurrency limit Chapter 25 ke `hadWala` se. Agar kaam alag-alag jagah se aate hain to "gate" wali shakl lo:

```js
function gate(n) {
  let andar = 0;
  const line = [];
  return async (kaam) => {
    if (andar >= n) await new Promise((ok) => line.push(ok));
    else andar++;
    try { return await kaam(); }
    finally { const agla = line.shift(); if (agla) agla(); else andar--; }
  };
}
const had = gate(2);
let abhi = 0, sabse = 0;
const kaam = (x) => had(async () => {
  sabse = Math.max(sabse, ++abhi);
  await new Promise((r) => setTimeout(r, 10));
  abhi--;
  return x * 10;
});
console.log(await Promise.all([1, 2, 3, 4, 5].map(kaam)), "max", sabse);
```

### Galti mat karna
**Har cheez par retry mat lagao.** "Paise kaato" wali POST ka jawab raaste mein kho gaya, par paise kat chuke the. Retry kiya to **do baar** kate. Aisi request ke saath idempotency key (har order ka pakka number) bhejo, server do baar na kare. Aur retry ke andar retry (library bhi, tum bhi) se 3 x 3 = 9 request jaati hain.

React ya loop mein `debounce(...)` ko har baar naya mat banao. Naya function = nayi ghadi = kuch nahi rukega. Ek baar banao, wahi bulao.

### Yaad rakho
Search = debounce, scroll = throttle, purana = abort, 503 = retry, 400 = mat karo.

### Practice
Q36.1 Batao debounce ya throttle: resize par layout, "Like" button, live location, form autosave.
Q36.2 Debounce mein `turant: true` jodo: pehli baar turant chale, phir shor thamne tak chup.
Q36.3 Bina AbortController ke race theek karo: sirf aakhri request ka jawab maano (ginti se).
Q36.4 `Retry-After: 2` header aaye to kitna rukna hai? `kitnaRuko(header, i)` likho jo header na ho to backoff de.
Q36.5 100 photo upload karni hain. `gate`, `retry` aur `AbortController` milkar kaise lagenge? Code ka dhaancha likho.

## 37. Testing: Vitest

### Kahani
Shaadi ka khana 500 logon ke liye. Halwai har cheez **parosne se pehle** chamach se chakhta hai. Namak zyada nikla to patila abhi theek hoga, mehmaanon ke saamne nahi. Test = woh chamach. Aur ek baar chakhna likh diya to computer har badlav par khud chakhta hai.

### Matlab kya hai
- **Unit test** = ek chhote hisse ki jaanch. **Integration test** = kai hisse saath.
- **Vitest** = test chalane wala. Vite ki hi settings leta hai, TypeScript seedha samajhta hai. `npm i -D vitest`.
- `test("kya hona chahiye", ...)`, `expect(asli).toBe(ummeed)`. `toBe` = wahi cheez, `toEqual` = andar ka maal same.
- **Mock** = nakli function ya module. `vi.fn()` yaad rakhta hai kisne kya bulaya. `vi.mock("./file.ts")` poori file nakli.
- **Fake timers** = nakli ghadi. 1 ghanta ek pal mein.
- **Coverage** = tests ne code ki kitni lines chalayi.
- **TDD** = pehle test (laal), phir code (hara), phir safai (refactor).

### Code
**TDD** se shuru. Niyam: 500 se upar order par delivery muft, warna 40. Khaali order par error. Pehle test:

```ts file=delivery.test.ts
import { describe, expect, test } from "vitest";
import { delivery } from "./delivery.ts";

describe("delivery", () => {
  test.each([
    [100, 40],
    [499, 40],
    [500, 0],
    [900, 0],
  ])("%i rupaye par %i", (rs, ummeed) => {
    expect(delivery(rs)).toBe(ummeed);
  });
  test("khaali order mana", () => {
    expect(() => delivery(0)).toThrow("khaali");
  });
});
```

Code jaldi mein likha, `>` lagaya:

```ts file=delivery.ts
export function delivery(rs: number): number {
  if (rs <= 0) throw new RangeError("order khaali hai");
  return rs > 500 ? 0 : 40;
}
```

```sh fail
npx vitest run --reporter=verbose 2>&1 | grep -E "✓|×|Assertion|Tests " \
  | sed -E "s/ [0-9]+ms//"
```

Kinare wala test (500) bol pada. Theek karo:

```ts file=delivery.ts
export function delivery(rs: number): number {
  if (rs <= 0) throw new RangeError("order khaali hai");
  return rs >= 500 ? 0 : 40;
}
```

```sh
npx vitest run --reporter=verbose 2>&1 | grep -E "✓|×|Tests"
```

Ab **mocks** aur **nakli ghadi**. Yeh code email bhejta hai aur 1 ghante ka cache rakhta hai:

```ts file=mail.ts
export async function mailBhejo(ko: string, baat: string): Promise<void> {
  throw new Error(`asli mail server chahiye: ${ko} ${baat}`);
}
```

```ts file=order.ts
import { mailBhejo } from "./mail.ts";

export async function orderKaro(email: string, rs: number) {
  if (rs <= 0) return { ok: false as const };
  await mailBhejo(email, `Order ${rs} ka`);
  return { ok: true as const };
}
export function yaad<T>(lao: () => Promise<T>, ms: number) {
  let v: { x: T; tak: number } | undefined;
  return async (): Promise<T> => {
    if (!v || Date.now() >= v.tak) v = { x: await lao(), tak: Date.now() + ms };
    return v.x;
  };
}
```

```ts file=order.test.ts
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { mailBhejo } from "./mail.ts";
import { orderKaro, yaad } from "./order.ts";

vi.mock("./mail.ts", () => ({ mailBhejo: vi.fn(async () => {}) }));

beforeEach(() => { vi.useFakeTimers(); });
afterEach(() => { vi.useRealTimers(); vi.clearAllMocks(); });

test("order par ek mail jaata hai", async () => {
  await expect(orderKaro("r@x.in", 50)).resolves.toEqual({ ok: true });
  expect(mailBhejo).toHaveBeenCalledExactlyOnceWith("r@x.in", "Order 50 ka");
});
test("galat order par mail nahi", async () => {
  expect(await orderKaro("r@x.in", 0)).toEqual({ ok: false });
  expect(mailBhejo).not.toHaveBeenCalled();
});
test("cache 1 ghante tak wahi, phir naya", async () => {
  const lao = vi.fn().mockResolvedValueOnce(10).mockResolvedValue(12);
  const daam = yaad(lao, 3_600_000);
  expect([await daam(), await daam()]).toEqual([10, 10]);
  vi.advanceTimersByTime(3_600_000);
  expect(await daam()).toBe(12);
  expect(lao).toHaveBeenCalledTimes(2);
});
```

```sh
npx vitest run order --reporter=verbose 2>&1 | grep -E "✓|×|Tests"
```

**Coverage** Vitest mein alag package se aata hai: `npm i -D @vitest/coverage-v8`. Settings:

```ts norun
// vitest.config.ts, phir: npx vitest run --coverage
import { defineConfig } from "vitest/config";
export default defineConfig({
  test: {
    coverage: {
      include: ["src/**/*.ts"],           // bina test wali files bhi dikhen
      thresholds: { lines: 80, branches: 80 },   // kam hua to CI laal
    },
  },
});
```

Woh package yahan nahi chalaya. Node ka apna coverage bina kisi package ke chalta hai, matlab wahi hai:

```ts file=chhoot.ts
export function chhoot(rs: number, coupon?: string): number {
  if (coupon === "DIWALI") return rs * 0.8;
  if (coupon === "PURANA") return rs * 0.9;
  return rs;
}
```

```ts file=node-chhoot.ts
import assert from "node:assert/strict";
import { test } from "node:test";
import { chhoot } from "./chhoot.ts";

test("bina coupon", () => assert.equal(chhoot(100), 100));
test("diwali", () => assert.equal(chhoot(100, "DIWALI"), 80));
```

```sh
node --test --experimental-test-coverage node-chhoot.ts | grep "chhoot.ts"
```

### Line by line
- `test.each` ek hi test ko kai number ke saath chalata hai. **Kinare** (499, 500) sabse zaroori: galtiyan wahin baithti hain.
- Laal test ne asli bug pakda: `>` aur `>=`. Isi liye test pehle laal hona chahiye. Jo test kabhi laal nahi hua, uspar bharosa kaisa?
- `vi.mock` file ke sabse upar uth kar chalta hai, imports se bhi pehle. Isliye `order.ts` ko nakli mail mila.
- `clearAllMocks` ke bina doosre test ko pehle test ki ginti dikhti.
- Coverage table ke khaane: lines %, branches %, functions %. `chhoot.ts` ki lines 100% hain, phir bhi branch 80%: `PURANA` wala `return` kabhi chala hi nahi. Isliye sirf lines mat dekho.

### Galti mat karna
**Andar ka tareeka mat jaancho, nateeja jaancho.** "Pehle `x()` bula phir `y()`" wala test har safai par tootega, bug ek bhi nahi pakdega. Sirf **bahar ki duniya** nakli karo: mail, payment, samay, internet. Apna hisaab wala code asli chalne do.

`await expect(...).resolves` mein `await` bhoole to jaanch poori hone se pehle test khatam. Purane tools mein aisa test **jhooth-mooth hara** ho jaata tha, naya Vitest ise fail karke batata hai. Aur 100% coverage ka matlab "koi bug nahi" bilkul nahi: line chali, par jawab sahi tha yeh `expect` batata hai.

**Kitne test?** Zyada chhote tez unit, kuch integration, aur bahut kam poore browser wale (**E2E**). Bug mila? Pehle usko pakadne wala laal test, phir ilaaj. Woh bug phir kabhi chupke se nahi aayega.

### Yaad rakho
Laal, hara, safai. Kinare jaancho. Sirf bahar wala nakli.

### Practice
Q37.1 `naamSaaf(" riya  SHARMA ")` = `"Riya Sharma"`. TDD se: pehle 4 test, phir code.
Q37.2 Chapter 36 ke `debounce` ka test nakli ghadi se: 3 baar bulao, ek hi baar chale, aakhri value ke saath.
Q37.3 `random` par bana lucky draw kaise test karoge? Code thoda badal kar dikhao.
Q37.4 `toBe({a: 1})` kyun fail hota hai jab dono same dikhte hain?
Q37.5 **Property test**: `fast-check` se jaancho ki `ulta(ulta(text))` hamesha wahi text de. Yeh aam test se alag kaise hai?

## 38. Tooling: Vite, ESLint, Prettier

### Kahani
Shaadi ka card chhapwana hai. Ek banda spelling aur galat tareekh pakadta hai (**linter**). Doosra sab lines barabar karta hai (**formatter**). Machine sab panne jod kar ek sundar card banati hai (**bundler**). Aur card par likha hai kaunsa kaagaz, kaunsi syaahi, taaki agli baar **bilkul wahi** bane (**lock file**).

### Matlab kya hai
- **package.json scripts** = team ke saanjhe hukum. Sab `npm run build` likhte hain, andar kya chalta hai yaad nahi rakhna padta.
- **Bundling** = kai files jod kar kam, chhoti files banana. **Vite** = dev mein turant dikhane wala server, aur `vite build` se bundle.
- **Tree shaking** = jo export kisi ne use nahi kiya, use bundle se hata dena.
- **Source map** = chhote kiye code se asli line tak ka naksha.
- **ESLint** = galti pakadne wala. **Prettier** = sajawat karne wala. Dono ka kaam alag.
- **Semver** = `BADA.CHHOTA.PATCH`: tod-phod, naya kaam, sudhaar.
- **husky** + **lint-staged** = git commit se pehle, sirf badli files par jaanch.

### Code
```json file=package.json
{
  "name": "card",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build --logLevel warn",
    "lint": "eslint .",
    "format": "prettier --write .",
    "format:check": "prettier --check ."
  }
}
```

```html file=index.html
<!doctype html>
<h1 id="card"></h1>
<script type="module" src="/main.js"></script>
```

```js file=naam.js
export const sajao = (x) => `** ${x.trim()} **`;
export const bekaar = () => "KISI NE USE NAHI KIYA";
```

```js file=main.js
import { sajao } from "./naam.js";

document.querySelector("#card").textContent = sajao(" Riya weds Aman ");
console.log(import.meta.env.VITE_SHEHER);
```

```js file=vite.config.js
import { defineConfig } from "vite";

export default defineConfig({ build: { sourcemap: true } });
```

`.env` mein do cheezein rakhi, ek `VITE_` se shuru:

```text file=.env
VITE_SHEHER=Pune
DB_PASSWORD=raaz123
```

```sh
npm run --silent build
ls dist dist/assets | sed -E 's/-[A-Za-z0-9_-]{8}\./-HASH./'
grep -c "KISI NE USE" dist/assets/*.js || echo "bekaar function hat gaya"
grep -o "Pune" dist/assets/*.js | head -1 | sed 's/.*://'
grep -c "raaz123" dist/assets/*.js || echo "DB_PASSWORD bundle mein nahi"
```

Ab **ESLint**. Settings ek hi file mein (`eslint.config.js`, ise flat config kehte hain):

```js file=eslint.config.js
import js from "@eslint/js";
import { defineConfig } from "eslint/config";

export default defineConfig([
  { ignores: ["dist/"] },
  {
    files: ["**/*.js"],
    plugins: { js },
    extends: ["js/recommended"],
    languageOptions: { globals: { document: "readonly", console: "readonly" } },
    rules: { eqeqeq: "error", "no-var": "error" },
  },
]);
```

```js file=ganda.js
import { sajao } from "./naam.js";
export function bill(rs,kitne){
    var kul = rs*kitne
    if (kitne == 0) return kull
    return kul }
```

```sh fail
npx eslint ganda.js | tail -n +3
npx prettier --check ganda.js
npx eslint --fix ganda.js > /dev/null
npx prettier --write --log-level silent ganda.js
cat ganda.js
```

**Semver**: `^` aur `~` kya-kya aane dete hain?

```sh
npx semver -r "^1.4.2" 1.4.1 1.4.9 1.9.0 2.0.0
npx semver -r "~1.4.2" 1.4.9 1.5.0
npx semver -r "^0.4.2" 0.4.9 0.5.0
```

Commit se pehle ki jaanch. Yeh chalaya nahi gaya, isliye output nahi:

```sh norun
npm install -D husky lint-staged
npx husky init                      # .husky/pre-commit banata hai
echo "npx lint-staged" > .husky/pre-commit
```

```json norun
"lint-staged": {
  "*.{js,ts}": ["eslint --fix", "prettier --write"],
  "*.{css,md,json}": "prettier --write"
}
```

### Line by line
- File ke naam mein **hash** hai. Code badla to naam badla, isliye browser purani file cache se nahi uthata. `.map` file = source map.
- `bekaar` import hi nahi hua, to bundle mein aaya hi nahi: tree shaking. Yeh `import/export` se hi theek chalta hai, `require` se nahi.
- `VITE_` se shuru cheez bundle mein **chhap** jaati hai. `DB_PASSWORD` nahi gaya, kyunki uske aage `VITE_` nahi tha. Kisi secret ke aage `VITE_` kabhi mat lagana.
- ESLint ne `kull` pakda jo hai hi nahi: yeh chalte waqt phatta. `sajao` import kiya par use nahi hua, woh bhi pakda. `--fix` ne `var` theek kiya, par `==` aur `kull` tumhe hi theek karne honge: machine tumhara matlab nahi jaanti.
- Prettier ne jagah aur `;` sudhaare. Is par bahas band, sabka code ek jaisa.
- `^1.4.2` = 2.0.0 se pehle tak sab. `~1.4.2` = sirf patch. **`^0.4.2` sirf 0.4.x** leta hai: 0 wale version mein chhota number bhi tod-phod maana jaata hai.

**TypeScript ki lint:** ESLint ko `.ts` padhne ke liye `typescript-eslint` package chahiye. Jab yeh book likhi gayi, uski docs TypeScript 6.1 se neeche tak ka support batati thi aur hum TypeScript 7 par hain, isliye yahan use nahi chalaya. Apne project mein pehle uska "dependency versions" page dekho. Doosra raasta **oxlint** hai, bahut tez aur `.ts` seedha padhta hai:

```ts file=jaldi.ts
export function pehla(list: number[]) {
  const bekaar = 5;
  if (list.length = 0) return null;
  return list[0]!;
}
```

```sh fail
npx oxlint jaldi.ts | sed "s/ help:.*//" | fold -s -w 74
```

`list.length = 0` ne tulna nahi ki, list **khaali kar di**! Linter ne pakda, types ne nahi.

### Galti mat karna
**Lock file** (`package-lock.json`) git mein daalo. Usme har package ka theek version aur uska **integrity** hash hota hai. CI aur server par `npm ci`: woh lock ko maanta hai aur `package.json` se na mile to ruk jaata hai. `npm install` lock ko badal sakta hai.

Source map production par sabko dikha to tumhara asli code bhi dikh jaata hai. `sourcemap: "hidden"` banao aur `.map` file sirf error tracking wali service ko do.

Hook sirf suvidha hai: `git commit --no-verify` use chhod deta hai. Isliye lint, format aur test **CI mein bhi** chalao.

### Yaad rakho
ESLint galti, Prettier sajawat, Vite jodna, lock file wahi-ka-wahi.

### Practice
Q38.1 `package.json` mein `check` script banao jo format, lint, types aur test ek ke baad ek chalaye. `&&` aur `;` mein farak?
Q38.2 Tumhari library ka version 1.4.2 hai. Naya version kya: (a) bug theek, (b) naya optional parameter, (c) function ka naam badla?
Q38.3 `dependencies`, `devDependencies`, `peerDependencies`: ek-ek example.
Q38.4 ESLint mein ek line par rule band karna ho to? Kab theek hai?
Q38.5 `await import("./bada.js")` se Vite kya karta hai? Do files banakar build mein dekho.

## 39. Browser ki suraksha

### Kahani
Society ka gate. Koi delivery wale ki shirt pehen kar andar aa gaya aur tumhare ghar **ki chaabi** le gaya: XSS. Koi tumhare naam se nakli chitthi likh kar guard ko thama gaya, guard ne maan li kyunki lifaafa tumhare ghar ka tha: CSRF. Suraksha ek taala nahi, kai parat hain.

### Matlab kya hai
- **Origin** = `https` + naam + port. **Same-origin policy** = ek origin ki script doosre origin ka jawab **padh** nahi sakti.
- **CORS** = doosra server header se ijaazat deta hai: "is origin ko padhne do".
- **XSS** = user ka text script ban kar chal gaya. Sabse khatarnaak: ab chor ki script **tumhari site** hai.
- **CSRF** = doosri site tumhare browser se tumhari site ko request bhijwa de, cookie apne aap saath chali jaye.
- **CSP** (Content-Security-Policy) = header jo browser ko batata hai script kahan se chal sakti hai.
- **Supply chain** = tumhare npm packages. Unme se ek bigda to tumhara code bigda.

| | httpOnly cookie | localStorage |
|---|---|---|
| JS padh sakti hai | nahi | haan (XSS mein chori) |
| Request ke saath khud jaata hai | haan (CSRF socho) | nahi |
| Kya rakho | login session | theme, draft, bhasha |

### Code
**XSS** aur **CSP**. Comment mein kisi ne HTML likh diya:

```html file=index.html
<!doctype html>
<meta charset="utf-8">
<style>body { font: 16px sans-serif; margin: 12px }</style>
<p>innerHTML: <span id="a"></span></p>
<p>textContent: <span id="b"></span></p>
<p id="haal">Sab theek</p>
<script type="module" src="app.js"></script>
```

```js file=app.js
const comment = `Mast! <img src="x"
  onerror="haal.textContent = 'Script chal gayi'">`;
document.querySelector("#a").innerHTML = comment;
document.querySelector("#b").textContent = comment;
document.addEventListener("securitypolicyviolation", (e) =>
  console.log("CSP ne roka:", e.effectiveDirective, e.blockedURI));
```

```shot 400
wait 200
shot Bina CSP: hamla safal
```

Ab wahi page, bas ek `meta` line zyada:

```html file=index.html
<!doctype html>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="script-src 'self'">
<style>body { font: 16px sans-serif; margin: 12px }</style>
<p>innerHTML: <span id="a"></span></p>
<p>textContent: <span id="b"></span></p>
<p id="haal">Sab theek</p>
<script type="module" src="app.js"></script>
```

```shot 400
wait 200
shot CSP ke saath: wahi galti, par script nahi chali
```

**CORS** aankhon se. Page `127.0.0.1` par hai aur `localhost` se maang raha hai. Naam alag, to browser ke liye origin alag:

```js file=server.mjs
let paise = 100;
export default async function server(req, res) {
  const { pathname } = new URL(req.url, "http://x");
  if (pathname === "/khula") {
    res.setHeader("access-control-allow-origin", req.headers.origin);
    res.end("daam 10");
  } else if (pathname === "/band") res.end("gupt baat");
  else if (pathname === "/kaato") { paise -= 40; res.end("kat gaye"); }
  else if (pathname === "/paise") res.end(String(paise));
  else return false;
  return true;
}
```

```html file=index.html
<!doctype html>
<p>Console dekho</p>
<script type="module" src="app.js"></script>
```

```js file=app.js
const doosra = `http://localhost:${location.port}`;
const maango = (raasta, opt) => fetch(doosra + raasta, opt)
  .then((r) => r.text()).catch((e) => `${e.name}: jawab padhne nahi mila`);

console.log("khula:", await maango("/khula"));
console.log("band:", await maango("/band"));
console.log("kaato:", await maango("/kaato", { method: "POST" }));
console.log("bache paise:", await (await fetch("/paise")).text());
```

```shot 300
wait 300
```

**CSRF** ka ilaaj server par: cookie wali request sach mein apne page se aayi?

```js
const APNA = "https://dukaan.in";
export function apniHai(method, headers) {
  if (["GET", "HEAD", "OPTIONS"].includes(method)) return true;
  const site = headers.get("sec-fetch-site");      // browser khud likhta hai
  if (site) return site === "same-origin";
  return headers.get("origin") === APNA;           // purane browser
}
const jaanch = [
  ["GET", {}],
  ["POST", { "sec-fetch-site": "same-origin" }],
  ["POST", { "sec-fetch-site": "cross-site", origin: "https://chor.in" }],
  ["POST", { origin: "https://chor.in" }],
  ["POST", {}],
];
for (const [m, h] of jaanch)
  console.log(m, JSON.stringify(h), apniHai(m, new Headers(h)));
```

Login ki cookie aise bhejo:

```text
Set-Cookie: __Host-sid=...; Path=/; Secure; HttpOnly; SameSite=Lax
```

### Line by line
- `innerHTML` ne `<img>` banaya, photo nahi mili, `onerror` chal gaya. `<script>` tag hona zaroori hi nahi.
- `textContent` ne wahi cheez sirf akshar maani.
- `script-src 'self'` = script sirf apni files se. `onerror="..."` jaisi andar likhi script band. CSP **doosri parat** hai, pehli parat `textContent` hi hai.
- `/kaato` ka jawab padhne nahi mila, **phir bhi paise 60 reh gaye**! CORS jawab padhne se rokta hai, request pahunchne se nahi. Isliye CORS CSRF ka ilaaj nahi.
- JSON body ya khaas header wali request se pehle browser `OPTIONS` bhej kar poochhta hai: ise **preflight** kehte hain.
- `HttpOnly` = JS na padhe. `Secure` = sirf HTTPS. `SameSite=Lax` = doosri site ki POST ke saath cookie na jaye. `__Host-` naam browser se pakka karwata hai ki cookie isi host ki hai.

### Galti mat karna
CORS error dekh kar `Access-Control-Allow-Origin: *` chipka dena, ya jo origin aaye use hi wapas likh dena (upar `/khula` ne wahi kiya, sirf dikhane ke liye) jab cookie bhi chalti ho: poori duniya tumhare user ka data padh legi. Pakki list rakho.

HTML sach mein dikhana hai (blog editor)? `DOMPurify` jaisi library se saaf karo, khud regex se nahi. Link mein bhi khatra: `javascript:...` wala URL. `new URL(x).protocol` ko `https:` se milao.

**Supply chain** ki aadatein:

- Naye package se pehle: naam ki spelling, kaun chalata hai, kya sach mein chahiye?
- Lock file + `npm ci`. `npm audit` CI mein.
- `npm config set ignore-scripts true`: install ke waqt package ka code na chale. Kuch packages (jaise `esbuild`) ko script chahiye hoti hai, unhe alag se ijaazat do.
- `min-release-age=7` (naya npm): 7 din se naya version mat lo. Bigde version aksar jaldi pakde jaate hain.
- CDN se script? `integrity="sha384-..."` lagao, file badli to browser nahi chalayega.

### Yaad rakho
User ka text = text. Session = httpOnly cookie. CORS padhna rokta hai, bhejna nahi.

### Practice
Q39.1 `surakshitLink(text)` likho: sirf `http:` aur `https:` chale, baaki `#`.
Q39.2 In do mein se kaunsa same origin hai `https://a.in` ke saath: `http://a.in`, `https://a.in:8080`, `https://api.a.in`, `https://a.in/shop`?
Q39.3 CDN ki file ke liye `integrity` ka hash Node se banao.
Q39.4 Dost bolta hai: "Token localStorage mein hai, par site par HTTPS hai, to safe". Jawab do.
Q39.5 Inline script zaroori ho to CSP mein `'unsafe-inline'` ki jagah kya? (nonce) Kaise kaam karta hai?

## 40. Performance aur memory

### Kahani
Aman ka school bag. Har din nayi kaapi daali, purani kabhi nahi nikaali. Ek mahine baad bag uthta hi nahi: **memory leak**. Aur ek din teacher ne usse akele 500 sawaal hal karne ko kaha, tab tak woh kisi ki baat nahi sun paaya: **event loop block**. Ilaaj dono ka alag hai.

### Matlab kya hai
- Browser ka **main thread** sab karta hai: JS, click, rang bharna. JS 50 ms se lamba chala to **long task**: page atakta hai.
- **Web Worker** = doosra thread. DOM nahi chhoo sakta, sirf message se baat.
- **Memory leak** = cheez ka kaam khatam, par koi use abhi bhi pakde hai, isliye safai wala (**garbage collector**) nahi utha sakta.
- **DOM cost** = page badalna mehnga hai. Naap padhna aur badalna baari-baari karo to browser har baar poora hisaab dobara karta hai (**layout thrashing**).
- **Core Web Vitals** = Google ke teen number, asli users ke 75% visit mein achhe hone chahiye:

| Naam | Kya naapta hai | Achha |
|---|---|---|
| **LCP** | sabse badi cheez kab dikhi | 2.5 s tak |
| **INP** | click par jawab kitni der mein dikha | 200 ms tak |
| **CLS** | page kitna uchhla | 0.1 tak |

### Code
Bhaari kaam, pehle main thread par, phir Worker mein:

```html file=index.html
<!doctype html>
<meta charset="utf-8">
<style>body { font: 16px sans-serif; margin: 12px }</style>
<button id="yahan">Yahin karo</button>
<button id="wahan">Worker ko do</button>
<p id="r">...</p>
<script type="module" src="app.js"></script>
```

```js file=prime.js
export function primes(n) {
  let kitne = 0;
  for (let i = 2; i < n; i++) {
    let ok = true;
    for (let j = 2; j * j <= i; j++) if (i % j === 0) { ok = false; break; }
    if (ok) kitne++;
  }
  return kitne;
}
```

```js file=worker.js
import { primes } from "./prime.js";
onmessage = (e) => postMessage(primes(e.data));
```

```js file=app.js
import { primes } from "./prime.js";
const N = 2_000_000;
let tik = 0;
setInterval(() => tik++, 10);
const dikhao = (kahan, n) => {
  const s = `${kahan}: ${n} primes. Beech mein ghadi chali? ${tik > 0}`;
  document.querySelector("#r").textContent = s;
  console.log(s);
};
document.querySelector("#yahan").onclick = () => {
  tik = 0;
  dikhao("yahin", primes(N));
};
let w;
document.querySelector("#wahan").onclick = () => {
  w ??= new Worker("worker.js", { type: "module" });     // ek baar banao
  tik = 0;
  w.onmessage = (e) => dikhao("worker", e.data);
  w.postMessage(N);
};
```

```shot 420
click #yahan
shot Yahin karo dabaya
js document.querySelector("#wahan").click()
wait 1500
```

Worker na lena ho to kaam ko **tukdon** mein karo aur beech mein saans lo:

```js
const saans = () => new Promise((r) => setTimeout(r, 0));
async function tukdeMein(list, kaam, ms = 10) {
  let t = performance.now(), saansein = 0;
  for (const x of list) {
    kaam(x);
    if (performance.now() - t > ms) {
      await saans(); saansein++; t = performance.now();
    }
  }
  return saansein;
}
let clicks = 0;
const user = setInterval(() => clicks++, 5);
const jalao = () => {
  const t = performance.now();
  while (performance.now() - t < 2);
};
const n = await tukdeMein(Array(60).fill(0), jalao);
clearInterval(user);
console.log("saans li?", n >= 5, "| beech mein click suna?", clicks >= 3);
```

**Leak** pakdo. `WeakRef` cheez ko pakadta nahi, sirf dekhta hai ki zinda hai ya nahi. `--expose-gc` se safai khud bula sakte hain (sirf seekhne ke liye):

```js file=leak.js
import { setTimeout as ruko } from "node:timers/promises";
const page = new EventTarget();                 // jaise window

function kholo(saaf) {
  const bada = new Array(1e5).fill("photo");
  const ab = new AbortController();
  page.addEventListener("resize", () => bada.length, { signal: ab.signal });
  if (saaf) ab.abort();                         // popup band, listener hataya
  return new WeakRef(bada);
}
const [chhoda, hataya] = [kholo(false), kholo(true)];
await ruko(10);
gc();
console.log("listener chhoda -> memory mein:", chhoda.deref() !== undefined);
console.log("listener hataya -> memory mein:", hataya.deref() !== undefined);
```

```sh
node --expose-gc leak.js
```

**DOM cost** aur **CLS** naapo:

```html file=index.html
<!doctype html>
<meta charset="utf-8">
<style>body { font: 16px sans-serif; margin: 12px }</style>
<div id="ad"></div>
<h3>Khabar</h3>
<div id="box" style="height: 60px; overflow: hidden"></div>
<script type="module" src="app.js"></script>
```

```js file=app.js
const box = document.querySelector("#box");
box.append(...Array.from({ length: 1500 }, () => document.createElement("p")));
const p = [...box.children];
const naapo = (fn) => {
  const t = performance.now();
  fn();
  return performance.now() - t;
};

const mila = naapo(() => {
  for (const x of p) x.style.width = box.offsetWidth - 10 + "px";
});
const alag = naapo(() => {
  const w = box.offsetWidth;                         // padho ek baar
  for (const x of p) x.style.width = w - 20 + "px";  // phir sab likho
  box.offsetHeight;
});
console.log("padho-likho mila kar 5 guna dheema?", mila > 5 * alag);

let cls = 0;
new PerformanceObserver((l) => {
  for (const e of l.getEntries()) if (!e.hadRecentInput) cls += e.value;
}).observe({ type: "layout-shift", buffered: true });
await new Promise((r) => setTimeout(r, 200));
document.querySelector("#ad").style.height = "120px";   // ad der se aayi
await new Promise((r) => setTimeout(r, 300));
console.log("page uchhla, CLS 0 se zyada?", cls > 0);
```

```shot 360
wait 700
```

### Line by line
- Main thread par ghadi ek baar bhi nahi tik-tik hui: us waqt click, scroll sab band. Worker ke saath ghadi chalti rahi, jawab wahi.
- `tukdeMein` har 10 ms par `setTimeout` se jagah chhodta hai. Naye Chrome mein iske liye `scheduler.yield()` bhi hai.
- `resize` ka listener `bada` ko pakde baitha raha, isliye woh memory mein bacha. `signal` se listener hatana sabse saaf tareeka: ek `abort()`, sab listeners gaye.
- `offsetWidth` padhte hi browser ko naya hisaab karna padta hai kyunki tumne abhi kuch badla. 1500 baar yahi hua. Pehle sab **padho**, phir sab **likho**.
- Ad ne Khabar ko neeche dhakela: yahi CLS hai. Ilaaj: photo aur ad ke liye jagah pehle se (`width`, `height`, `min-height`).

**Leak ke aam kaaran:** na hataya listener ya `setInterval`, hamesha badhta `Map` cache, closure mein pakda bada data, aur page se hataya element jise koi variable abhi bhi pakde hai. Object ke saath judi jaankari ke liye `WeakMap` lo: object gaya to entry bhi gayi.

**DevTools:** *Performance* tab mein record karo, laal kone wale long task dekho. *Memory* tab mein heap snapshot lo, kaam 5 baar karo, phir doosra snapshot, *Comparison* mein dekho kya badhta gaya. *Lighthouse* ek report deta hai, par woh ek lab test hai. Asli users ke number `web-vitals` library se jama karo.

### Galti mat karna
Bina naape tez karna. `for` ko `while` banane se kuch nahi hota jab 3 MB ki photo LCP kha rahi ho. Kram: **naapo, sabse bada hissa theek karo, phir naapo.** Aur chhote kaam ke liye Worker mat banao: data bhejna (copy) hi kaam se mehnga pad jata hai.

10,000 lines ki list? Sab DOM mein mat daalo. Sirf jo dikh rahi hain woh banao: **virtual list**.

### Yaad rakho
Lamba kaam tukdon mein ya Worker mein. Jo kholo, use band bhi karo. Pehle naapo.

### Practice
Q40.1 LCP, INP, CLS: har ek ko sudhaarne ke 2 tareeke.
Q40.2 Yeh leak dhoondo: chat page kholte hi `setInterval(refresh, 1000)`, page badalne par kuch nahi. Theek karo.
Q40.3 Object par "kitni baar dekha" yaad rakhna hai bina leak ke. `WeakMap` se likho.
Q40.4 1000 `<li>` jodne ke do tareeke likho: ek-ek karke, aur ek saath. Kaunsa kyun?
Q40.5 Search har akshar par 200 ms ka chhaantna karti hai aur typing atakti hai. Teen ilaaj batao, sabse aasaan pehle.

## 41. TypeScript asli project mein

### Kahani
Dawa ki dukaan. Do safed sheeshi, bilkul ek jaisi, ek khaansi ki ek aankh ki. Dono `string` jaisi hain: shakl ek, matlab alag. Isliye compounder har sheeshi par **mohar** lagata hai. Aur bade godaam mein har kamre ki apni list hoti hai, poora godaam har baar nahi ginte. Bade TypeScript project mein yahi do kaam hain.

### Matlab kya hai
- **Strict settings** = `strict` ke upar aur sakhti: `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `noImplicitOverride`.
- **Branded type** = aam type par mohar, taaki `GrahakId` ki jagah `OrderId` na chale.
- **Result** = error ko phenkna nahi, **lautana**. Label wali union (**discriminated errors**), taaki bulane wala har galti dekhe.
- **Declaration file** (`.d.ts`) = sirf types, code nahi. JS library ke saath jaati hai.
- **Project references** = bada project tukdon mein; `tsc -b` sirf badla tukda banata hai.
- **Monorepo** = ek git repo mein kai packages. npm mein `workspaces`.
- **Publish** = package ko npm par daalna.

### Code
**Branded types:**

```ts
type Mohar<T, B extends string> = T & { readonly __mohar: B };
type GrahakId = Mohar<string, "GrahakId">;
type OrderId = Mohar<string, "OrderId">;

function grahakId(x: string): GrahakId {
  if (!/^g_\d+$/.test(x)) throw new Error(`galat grahak id: ${x}`);
  return x as GrahakId;                    // `as` sirf is darwaze par
}
const orders = (g: GrahakId) => `orders of ${g}`;
console.log(orders(grahakId("g_7")));
```

```ts fail
type Mohar<T, B extends string> = T & { readonly __mohar: B };
type GrahakId = Mohar<string, "GrahakId">;
type OrderId = Mohar<string, "OrderId">;
const orders = (g: GrahakId) => `orders of ${g}`;
orders("o_55" as OrderId);
```

**Result**, label wali galtiyon ke saath:

```ts
type Result<T, E> = { ok: true; value: T } | { ok: false; error: E };
const ok = <T>(value: T) => ({ ok: true, value }) as const;
const err = <E>(error: E) => ({ ok: false, error }) as const;

type KhareedError =
  | { type: "stock_kam"; bache: number }
  | { type: "nahi_mila"; naam: string };

const stock = new Map([["pen", 3]]);
function khareedo(naam: string, n: number): Result<number, KhareedError> {
  const hai = stock.get(naam);
  if (hai === undefined) return err({ type: "nahi_mila", naam });
  if (hai < n) return err({ type: "stock_kam", bache: hai });
  stock.set(naam, hai - n);
  return ok(hai - n);
}
function samjhao(e: KhareedError): string {
  switch (e.type) {
    case "stock_kam": return `sirf ${e.bache} bache`;
    case "nahi_mila": return `${e.naam} nahi rakhte`;
    default: return e satisfies never;
  }
}
for (const [naam, n] of [["pen", 2], ["pen", 5], ["hathi", 1]] as const) {
  const r = khareedo(naam, n);
  console.log(r.ok ? `bacha ${r.value}` : samjhao(r.error));
}
```

**Monorepo + project references.** Do packages: `core` (hisaab) aur `app` (use karne wala):

```json file=mono/package.json
{
  "name": "dukaan",
  "private": true,
  "type": "module",
  "workspaces": ["packages/*"]
}
```

```json file=mono/tsconfig.base.json
{
  "compilerOptions": {
    "target": "es2024",
    "module": "nodenext",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true,
    "noImplicitOverride": true,
    "verbatimModuleSyntax": true,
    "rewriteRelativeImportExtensions": true,
    "composite": true,
    "types": []
  }
}
```

```json file=mono/tsconfig.json
{
  "files": [],
  "references": [{ "path": "packages/core" }, { "path": "packages/app" }]
}
```

```json file=mono/packages/core/package.json
{
  "name": "@dukaan/core",
  "version": "1.0.0",
  "type": "module",
  "exports": {
    ".": { "types": "./dist/index.d.ts", "default": "./dist/index.js" }
  },
  "files": ["dist"]
}
```

```json file=mono/packages/core/tsconfig.json
{
  "extends": "../../tsconfig.base.json",
  "compilerOptions": { "rootDir": "src", "outDir": "dist" },
  "include": ["src"]
}
```

```ts file=mono/packages/core/src/index.ts
export interface Item {
  naam: string;
  rs: number;
  note?: string;
}
/** Saare items ka jod. */
export const kul = (items: readonly Item[]): number =>
  items.reduce((k, i) => k + i.rs, 0);
```

```json file=mono/packages/app/package.json
{
  "name": "@dukaan/app",
  "version": "1.0.0",
  "private": true,
  "type": "module",
  "dependencies": { "@dukaan/core": "^1.0.0" }
}
```

```json file=mono/packages/app/tsconfig.json
{
  "extends": "../../tsconfig.base.json",
  "compilerOptions": {
    "rootDir": "src", "outDir": "dist", "lib": ["esnext", "dom"]
  },
  "include": ["src"],
  "references": [{ "path": "../core" }]
}
```

```ts file=mono/packages/app/src/main.ts
import { kul, type Item } from "@dukaan/core";

const items: Item[] = [{ naam: "pen", rs: 10 }, { naam: "bag", rs: 500 }];
console.log("Kul", kul(items), "| pehla:", items[0]?.naam);
```

```sh
cd mono && npm install --silent && ls -l node_modules/@dukaan | sed 's/.*-> //'
npx tsc -b && echo "dono packages bane"
node packages/app/dist/main.js
cat packages/core/dist/index.d.ts
npm pack --dry-run --json -w @dukaan/core | grep '"path"'
```

Sakht settings kya pakadti hain:

```ts file=mono/packages/app/src/bura.ts
import type { Item } from "@dukaan/core";

const items: Item[] = [];
console.log(items[0].naam);                       // khaali list ho to?
export const x: Item = { naam: "pen", rs: 10, note: undefined };
```

```sh fail
cd mono && npx tsc -b | grep error | fold -s -w 74
```

### Line by line
- Chalte waqt mohar kuch nahi hai, `GrahakId` sirf text hai. Mohar sirf TS ke liye. `as` **ek hi** jagah: jaanchne wale function mein. (Zod mein yahi `.brand()` se milta hai.)
- `Result` mein `r.value` tab tak nahi khulta jab tak `r.ok` na dekho. Nayi galti jodi to `samjhao` ki `never` wali line laal.
- `workspaces` ne `node_modules/@dukaan/core` ko asli folder se **jod** diya (symlink). npm par daale bina import chal gaya.
- `tsc -b` pehle `core`, phir `app` banata hai. Dobara chalao to jo nahi badla use chhod deta hai.
- `.d.ts` mein sirf types aur comment bache. Library use karne wale ka editor yahi padhta hai.
- `exports` = package ka asli darwaza. Jo yahan nahi likha, bahar se import nahi hoga. `files` = npm par sirf yeh jaye.

**Throw kab, Result kab?** Ummeed wali galti (stock kam, coupon purana) = Result. Bug ya aisi cheez jiska yahan ilaaj nahi (database gayab) = throw. Dono ko mila kar har function mein Result mat bhar do.

**Publish:**

```sh norun
npm version minor        # version badhao + git tag
npm pack --dry-run       # kya-kya jayega, zaroor dekho
npm publish --access public
```

Aaj behtar tareeka: laptop se nahi, CI se, **trusted publishing** ke saath (npm GitHub ki pehchaan par bharosa karta hai, koi token rakhna nahi padta). Project 7 mein file banaoge. JS library ke types `@types/naam` se aate hain, na hon to apni chhoti `.d.ts` likho (Chapter 34).

### Galti mat karna
Library ke `.d.ts` mein jo dikhta hai woh **vaada** hai. Return type badla to users ka code toota: yeh major version hai. Export ke function ka return type khud likho, warna andar ka chhota badlav chupke se vaada badal dega.

`npm publish` se pehle `npm pack --dry-run` na dekhna: `.env` ya tests bhi duniya ko chale jaate hain. Aur saanjha code do hi jagah hai to monorepo ki jaldi mat karo, ek folder kaafi hai.

### Yaad rakho
Ek jaisi shakl par mohar. Ummeed wali galti lautao. Darwaza `exports`, saamaan `files`.

### Practice
Q41.1 `Paisa` aur `Rupaya` branded number banao taaki galti se jud na jayein. Badalne wala function bhi.
Q41.2 `koshish(fn)` likho jo throw karne wale function ko `Result` mein badle.
Q41.3 `exactOptionalPropertyTypes` ke saath `{ note: undefined }` kyun mana? Asli zindagi mein kahan farak padta hai?
Q41.4 `throw` wale function ka signature `(): number` hai. Isme kya jaankari chhupi reh gayi?
Q41.5 50 packages wale repo mein CI 20 minute leti hai. Teen tareeke batao jisse sirf zaroori kaam ho.

## Revision Test 7

R7.1 `/\d{6}/` aur `/^\d{6}$/` mein farak, ek example ke saath.
R7.2 Search box: debounce lagaya, phir bhi kabhi purana result dikhta hai. Kyun, aur ilaaj?
R7.3 `vi.fn`, `vi.mock`, `vi.useFakeTimers`: ek-ek line.
R7.4 `npm install` aur `npm ci`: CI mein kaunsa aur kyun?
R7.5 XSS, CSRF, CORS: kaun hamla hai, kaun niyam? Ek-ek line.
R7.6 Is code mein leak kahan hai: `const cache = new Map(); on("order", (o) => cache.set(o.id, o))`?
R7.7 `VITE_STRIPE_SECRET` naam ka env variable. Kya galat hai?
R7.8 Result kab, throw kab?

## Project 7 (Final): Apni npm library, mazboot

**Goal:** Ek chhoti typed library jo tum sach mein npm par daal sako: `gate` (ek waqt mein itne hi), `retry` (cancel ke saath) aur `Result`. Tests, lint, build aur CI sab ke saath.

**Kaise dikhega:**

```text
$ npm run check
format ok, lint ok, types ok, tests 11 passed
$ npm run build && npm pack
mazboot-1.0.0.tgz: dist/ (js + d.ts), README.md, package.json
```

Aur use karne wala:

```ts norun
import { gate, retry } from "mazboot";

const had = gate(3);
const r = await had(() => retry(() => lao("/daam"), { baar: 4 }));
if (r.ok) console.log(r.value);
else console.log(r.error.type, r.error.koshish);
```

**Niyam:**

- `retry` throw nahi karta, `Result` deta hai. Galti ke do label: `haar_gaye` (sab koshish khatam) aur `radd` (signal se roka).
- `phir(error)` option: `false` de to usi waqt ruk jao.
- Koi `any` nahi, koi dependency nahi.
- Tests nakli ghadi se, ek bhi asli intezaar nahi. Kinare jaancho: `gate(0)`, pehli hi baar safal, beech mein abort.
- `exports`, `files` aur `types` sahi. Bani hui library ko **alag folder mein install karke** jaancho, sirf source ko nahi.
- CI: har push par `check` aur `build`. Tag par publish, bina kisi token ke.

**Steps:**

1. `src/result.ts`, phir `src/gate.ts`, phir `src/retry.ts`, sab `src/index.ts` se bahar.
2. Har file ka test, TDD se.
3. `package.json`, `tsconfig.json`, `.oxlintrc.json`.
4. Build aur `npm pack --dry-run`.
5. Nakli grahak folder: tarball install karo, use karo.
6. `.github/workflows/ci.yml` aur `publish.yml`.
7. README: kya hai, install, 10 line ka example.

**Extra challenge:** `retry` ke har fail par `onRetry` callback, aur ek type-test: `retry(() => 5)` ka `value` number hi ho.

## Aage kya?

Ab tumhare paas JavaScript aur TypeScript ka poora dabba hai: bhasha, browser, async, types, tests aur publish.

- **React + Next.js book**: isi JS/TS se sundar apps.
- **Databases book**, phir **Node.js book**: isi JS se server. **FastAPI** ya **Spring Boot** bhi server hi hain, Python aur Java mein.
- **DevOps book**: is part ki CI file se aage, Docker se production tak. Phir **AWS book**.
- **DSA book**: interview ke sawaal. **AI Agents** aur **ML** books: apni app mein AI.
- `developer.mozilla.org` (MDN) JS ki sabse achhi dictionary, `typescriptlang.org/docs` TS ki.

`mazboot` ko sach mein GitHub par daalo. Interview mein "maine library banayi, uske tests aur CI yeh rahe" sau certificate se bhaari hai.
