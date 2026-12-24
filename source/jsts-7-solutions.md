### Q35.1
```js
const GAADI = /^[A-Z]{2}\d{2}[A-Z]{1,2}\d{4}$/;
for (const x of ["MH12AB1234", "DL01C0007", "MH1AB1234", "mh12ab1234"])
  console.log(x, GAADI.test(x));
```
Chhote akshar bhi lene hain to `i` flag, ya pehle `toUpperCase()`. Asli number ke aur bhi naye roop hain, yeh sirf ek shakl hai.
### Q35.2
```js
const text = "Garam #chai aur #monsoon2026, saath mein #चाय";
console.log(text.match(/#[\p{L}\p{M}\p{N}_]+/gu));
```
`\w` lete to Hindi wala chhoot jaata. `\p{N}` = koi bhi ank.
### Q35.3
```js
const chhupao = (s) => s.replace(/\d(?=(?:\s?\d){4})/g, "*");
console.log(chhupao("4111 1111 1111 1234"));
```
Har woh ank jiske aage kam se kam 4 aur ank hain, `*` ban gaya. Aakhri 4 bach gaye.
### Q35.4
```js
const bharo = (t, o) =>
  t.replace(/\{\{\s*(\w+)\s*\}\}/g, (_, k) =>
    Object.hasOwn(o, k) ? String(o[k]) : "");
console.log(bharo("Namaste {{naam}}, {{ rs }} dena hai{{xyz}}.",
  { naam: "Riya", rs: 40 }));
```
`hasOwn` isliye ki `{{constructor}}` likh kar koi object ka andar ka maal na nikaal le.
### Q35.5
`(\d+)*` = loop ke andar loop. `111...1x` jaisa text ho to ankon ko tukdon mein baantne ke lakhon tareeke hain, regex sab aazmata hai. Surakshit:
```js
const re = /^\d*$/;
console.log(re.test("12345"), re.test("1".repeat(50_000) + "x"));
```
### Q36.1
Resize par layout: debounce (rukne ke baad ek baar) ya throttle agar saath-saath hilna chahiye. Like button: dono nahi, pehle click par button band karo aur server par idempotent rakho. Live location: throttle. Form autosave: debounce.
### Q36.2
```js
function debounce(fn, ms, { turant = false } = {}) {
  let t;
  return (...a) => {
    if (turant && t === undefined) fn(...a);
    clearTimeout(t);
    t = setTimeout(() => { t = undefined; if (!turant) fn(...a); }, ms);
  };
}
const likho = debounce((x) => console.log("chala", x), 30, { turant: true });
likho(1); likho(2); likho(3);
await new Promise((r) => setTimeout(r, 100));
likho(4);
```
2 aur 3 chup rahe. Shor thamne ke baad 4 phir turant chala.
### Q36.3
```js
const ruko = (ms) => new Promise((r) => setTimeout(r, ms));
let ginti = 0, screen = "";
async function dhoondo(q, der) {
  const mera = ++ginti;
  await ruko(der);                          // yahan fetch hota
  if (mera !== ginti) return;               // koi naya aa gaya
  screen = `result: ${q}`;
}
await Promise.all([dhoondo("p", 60), dhoondo("pen", 10)]);
console.log(screen);
```
Screen sahi rahi. Par purani request server par chalti rahi, abort use bhi bachata.
### Q36.4
```js
function kitnaRuko(header, i, abhi = Date.now()) {
  if (header) {
    const s = Number(header);
    const ms = Number.isNaN(s) ? Date.parse(header) - abhi : s * 1000;
    if (ms >= 0) return Math.min(ms, 60_000);
  }
  return Math.min(500 * 2 ** (i - 1), 30_000);
}
console.log(kitnaRuko("2", 1), kitnaRuko(null, 3), kitnaRuko(null, 20));
console.log(kitnaRuko("Mon, 05 Jan 2026 10:00:05 GMT", 1,
  Date.UTC(2026, 0, 5, 10, 0, 0)));
```
`Retry-After` second bhi ho sakta hai, tareekh bhi. Upar ki had isliye ki galat header ghanton na rukwa de.
### Q36.5
```js norun
const had = gate(4);                             // ek saath 4
const band = new AbortController();
cancelButton.onclick = () => band.abort();

const nateeje = await Promise.allSettled(photos.map((p) =>
  had(() => retry(
    () => upload(p, { signal: band.signal, key: p.id }),
    { baar: 3, signal: band.signal }))));
const fail = photos.filter((_, i) => nateeje[i].status === "rejected");
```
Gate **bahar**, retry **andar**: retry ke intezaar mein bhi jagah bhari rahe, server par bojh na badhe. `allSettled` se ek fail baaki 99 ko nahi rokta. `key` se do baar upload nahi hota.
### Q37.1
```ts file=naam.test.ts
import { expect, test } from "vitest";
import { naamSaaf } from "./naam.ts";
test.each([
  [" riya  SHARMA ", "Riya Sharma"],
  ["aman", "Aman"],
  ["", ""],
  ["   ", ""],
])("%j -> %j", (andar, bahar) => expect(naamSaaf(andar)).toBe(bahar));
```
```ts file=naam.ts
export const naamSaaf = (x: string): string =>
  x.trim().split(/\s+/).filter(Boolean)
    .map((s) => s[0]!.toUpperCase() + s.slice(1).toLowerCase()).join(" ");
```
```sh
npx vitest run --reporter=verbose 2>&1 | grep -E "✓|×|Tests"
```
### Q37.2
```ts file=debounce.test.ts
import { afterEach, beforeEach, expect, test, vi } from "vitest";
function debounce<A extends unknown[]>(fn: (...a: A) => void, ms: number) {
  let t: ReturnType<typeof setTimeout> | undefined;
  return (...a: A) => { clearTimeout(t); t = setTimeout(fn, ms, ...a); };
}
beforeEach(() => { vi.useFakeTimers(); });
afterEach(() => { vi.useRealTimers(); });

test("aakhri value, ek hi baar", () => {
  const fn = vi.fn();
  const d = debounce(fn, 300);
  d("c"); d("ch"); d("chai");
  vi.advanceTimersByTime(299);
  expect(fn).not.toHaveBeenCalled();
  vi.advanceTimersByTime(1);
  expect(fn).toHaveBeenCalledExactlyOnceWith("chai");
});
```
```sh
npx vitest run --reporter=verbose 2>&1 | grep -E "✓|×|Tests"
```
299 aur 300 dono dekhe: kinara.
### Q37.3
`Math.random` bahar se lo:
```ts
function draw(naam: string[], pasa: () => number = Math.random): string {
  if (!naam.length) throw new Error("koi naam nahi");
  return naam[Math.floor(pasa() * naam.length)]!;
}
const n = ["Riya", "Aman", "Om"];
console.log(draw(n, () => 0), draw(n, () => 0.5), draw(n, () => 0.999));
```
Test mein pakka number do. Yahi baat `Date.now` par bhi.
### Q37.4
`toBe` = "kya yeh **wahi** object hai" (`Object.is`). `{a: 1}` har baar naya object banta hai. Andar ka maal milana ho to `toEqual`. Aur sakht: `toStrictEqual`, jo `undefined` wale khaane bhi dekhta hai.
### Q37.5
```ts file=ulta.test.ts
import * as fc from "fast-check";
import { expect, test } from "vitest";
const ulta = (s: string) => [...s].reverse().join("");
test("do baar ulta = wahi", () => {
  fc.assert(fc.property(fc.string(), (s) => {
    expect(ulta(ulta(s))).toBe(s);
  }));
});
```
```sh
npx vitest run --reporter=verbose 2>&1 | grep -E "✓|×|Tests"
```
Aam test mein example tum sochte ho. Yahan tum sirf **niyam** likhte ho aur library 100 alag text banati hai, ajeeb wale bhi. Fail mile to use chhota karke dikhati hai.
### Q38.1
```json norun
"scripts": {
  "check": "npm run format:check && npm run lint && tsc && npm test"
}
```
`&&` = pehla pass ho tabhi agla. `;` = pehla fail ho phir bhi agla, aur CI ko sirf aakhri ka nateeja dikhta hai, galti chhup jaati hai.
### Q38.2
(a) 1.4.3. (b) 1.5.0. (c) 2.0.0, kyunki use karne walon ka code tootega.
### Q38.3
`dependencies`: chalte waqt chahiye, jaise `zod`. `devDependencies`: sirf banate waqt, jaise `vitest`. `peerDependencies`: "tumhare project mein pehle se hona chahiye, main apna alag nahi launga", jaise React ki library ke liye `react`. Do React ek page mein gadbad karte hain.
### Q38.4
```js norun
// eslint-disable-next-line no-console -- CLI hai, yahi output hai
console.log(report);
```
Theek tab jab rule yahan sach mein galat bol raha ho, aur `--` ke baad wajah likhi ho. Poori file ya poora rule band karna shortcut hai.
### Q38.5
```json file=package.json
{ "private": true, "type": "module" }
```
```html file=index.html
<!doctype html><script type="module" src="/main.js"></script>
```
```js file=bada.js
export const graph = () => "BADA GRAPH CODE";
```
```js file=main.js
document.onclick = async () => {
  const { graph } = await import("./bada.js");
  document.title = graph();
};
```
```sh
npx vite build --logLevel warn
ls dist/assets | sed -E 's/-[A-Za-z0-9_-]{8}\./-HASH./'
```
Vite ne `bada` ki **alag** file banayi. Woh pehle click par hi download hogi, isliye page jaldi khulta hai. Ise **code splitting** kehte hain.
### Q39.1
```js
function surakshitLink(x) {
  try {
    const u = new URL(x, "https://dukaan.in");
    return ["http:", "https:"].includes(u.protocol) ? u.href : "#";
  } catch { return "#"; }
}
for (const x of ["https://a.in/x", "/chai", "javascript:alert(1)",
  " JAVASCRIPT:alert(1)", "http://"]) console.log(surakshitLink(x));
```
`startsWith("javascript:")` se khoobiyan chhoot jaati hain (space, bade akshar). Sahi ki list rakho, galat ki nahi.
### Q39.2
Sirf `https://a.in/shop`. `http` = alag protocol, `:8080` = alag port, `api.a.in` = alag naam. Raasta origin mein nahi gina jaata.
### Q39.3
```js
import { createHash } from "node:crypto";
const file = "console.log('main library hoon')";
const h = createHash("sha384").update(file).digest("base64");
console.log(`integrity="sha384-${h.slice(0, 20)}..."`, h.length);
```
`<script src="..." integrity="sha384-..." crossorigin="anonymous">`. Ek akshar bhi badla to hash alag, browser nahi chalayega.
### Q39.4
HTTPS raaste ko bachata hai, browser ke **andar** nahi. Ek XSS ya ek bigda npm package page par chala to `localStorage.getItem("token")` ek line hai. Token httpOnly cookie mein rakho, `SameSite` aur Origin ki jaanch ke saath. XSS phir bhi nuksaan karega (user ke naam se request), par token chura kar apne computer par nahi le jaa sakega.
### Q39.5
Server har page ke liye naya random number banata hai:
```text
Content-Security-Policy: script-src 'self' 'nonce-r4nd0m'
<script nonce="r4nd0m"> ... </script>
```
Sirf sahi nonce wali script chalti hai. Hamla karne wale ko agla number pata nahi. Nonce **har response** mein naya ho, page cache ho gaya to bekaar.
### Q40.1
LCP: hero photo chhoti aur sahi size, use `loading="lazy"` mat do aur `fetchpriority="high"` do; server ka jawab tez (cache, CDN). INP: lambe kaam tukdon mein ya Worker mein; click par pehle chhota badlav dikhao, bhaari kaam baad mein. CLS: photo aur video ko `width`/`height`; ad aur banner ke liye jagah pehle se.
### Q40.2
Har baar page khula, naya interval juda, purana chalta raha. 10 baar khola to har second 10 request.
```js norun
function chatKholo() {
  const id = setInterval(refresh, 1000);
  return () => clearInterval(id);          // band karte waqt zaroor bulao
}
const band = chatKholo();
// page badla:
band();
```
React mein yahi `useEffect` ka lautaya hua function hai.
### Q40.3
```js
const ginti = new WeakMap();
const dekha = (o) => {
  ginti.set(o, (ginti.get(o) ?? 0) + 1);
  return ginti.get(o);
};
const pen = { naam: "pen" };
dekha(pen);
console.log(dekha(pen), dekha({ naam: "pen" }));
```
`pen` ka kaam khatam hua to uski ginti bhi apne aap jaayegi. `Map` hota to dono hamesha rehte. Doosra object alag hai, isliye 1.
### Q40.4
```js norun
for (const x of list) ul.append(liBanao(x));       // 1. ek-ek
ul.append(...list.map(liBanao));                   // 2. ek saath
```
Naya browser dono ko ek hi baar rangta hai jab tak beech mein naap na padho. Phir bhi doosra saaf hai aur beech mein `offsetHeight` padhne ki galti nahi hone deta. Asli bachat: 1000 ki jagah jitne dikh rahe hain utne hi banao.
### Q40.5
1. Debounce, 5 minute ka kaam. 2. Chhaantna sasta karo: pehle se chhote akshar bana kar rakho, sirf pehle 50 result dikhao. 3. Worker ko do. Pehle DevTools mein dekho samay chhaantne mein jaa raha hai ya DOM banane mein.
### Q41.1
```ts
type Mohar<T, B extends string> = T & { readonly __mohar: B };
type Rupaya = Mohar<number, "Rupaya">;
type Paisa = Mohar<number, "Paisa">;
const rupaya = (n: number) => n as Rupaya;
const paisaBanao = (r: Rupaya) => Math.round(r * 100) as Paisa;
const jod = (a: Paisa, b: Paisa) => (a + b) as Paisa;

const p = paisaBanao(rupaya(10.5));
console.log(jod(p, paisaBanao(rupaya(2))));
```
```ts fail
type Mohar<T, B extends string> = T & { readonly __mohar: B };
type Rupaya = Mohar<number, "Rupaya">;
type Paisa = Mohar<number, "Paisa">;
const jod = (a: Paisa, b: Paisa) => (a + b) as Paisa;
jod(1050 as Paisa, 2 as Rupaya);
```
Dhyan do: `+` khud mohar nahi dekhta, `p + r` chal jayega aur sirf `number` dega. Isliye jodna hamesha `jod` se.
### Q41.2
```ts
type Result<T, E> = { ok: true; value: T } | { ok: false; error: E };
function koshish<T>(fn: () => T): Result<T, Error> {
  try { return { ok: true, value: fn() }; }
  catch (e) {
    return { ok: false,
      error: e instanceof Error ? e : new Error(String(e)) };
  }
}
const a = koshish(() => JSON.parse('{"x": 1}') as { x: number });
const b = koshish(() => JSON.parse("{"));
console.log(a.ok && a.value.x, b.ok ? "?" : b.error.name);
```
JS mein koi `throw "text"` bhi kar sakta hai, isliye `instanceof` jaancha.
### Q41.3
`note?: string` ka matlab "khaana ho hi na", `undefined` rakhna alag baat hai. PATCH API mein farak dikhta hai: khaana nahi bheja = mat chhedo, bheja = badlo. `{ ...purana, ...{ note: undefined } }` purana note **mita** deta hai. `"note" in x` bhi alag jawab deta hai.
### Q41.4
Ki yeh toot bhi sakta hai, aur kis-kis wajah se. TypeScript throw ko type mein nahi likhta. Bulane wala bhool jayega. Isliye ummeed wali galti ko `Result` mein lautao, ya kam se kam `/** @throws */` likho.
### Q41.5
1. Project references ke saath `tsc -b`, aur build ka cache. 2. Sirf badle packages aur unpar nirbhar packages ke test (monorepo tools, jaise Turborepo ya Nx, yeh nikaal dete hain). 3. Kaam alag jobs mein saath-saath, `npm` cache ke saath. Pehle dekho 20 minute jaate kahan hain.
### R7.1
Pehla "andar kahin 6 ank hain", doosra "poora text theek 6 ank hai". `"4110012"` pehle mein haan, doosre mein nahi.
### R7.2
Debounce request kam karta hai, par do request phir bhi ek saath raaste mein ho sakti hain aur purani baad mein aa sakti hai. Nayi bhejte waqt purani ko `abort()` karo.
### R7.3
`vi.fn`: nakli function jo yaad rakhe kaise bulaya. `vi.mock`: poori file nakli. `vi.useFakeTimers`: nakli ghadi.
### R7.4
`npm ci`. Lock file se bilkul wahi version, `package.json` se na mile to fail, aur lock ko badalta nahi.
### R7.5
XSS: hamla, user ka text script ban gaya. CSRF: hamla, doosri site ne tumhari cookie se request bhijwa di. CORS: niyam, kaun sa doosra origin jawab padh sakta hai.
### R7.6
`cache` se kabhi kuch hatta nahi, har order hamesha memory mein. Had lagao (LRU), ya order poora hone par `delete`, ya TTL.
### R7.7
`VITE_` wali cheez browser ke bundle mein chhap jaati hai, koi bhi F12 se secret padh lega. Secret server par rakho, aur jo leak hua use turant badlo.
### R7.8
Ummeed wali galti jise bulane wala sambhalega: Result. Bug ya jiska yahan ilaaj nahi: throw.
### P7
Folder:
```text
mazboot/
  README.md  package.json  .oxlintrc.json
  tsconfig.json  tsconfig.build.json
  src/   result.ts  gate.ts  retry.ts  index.ts
  test/  gate.test.ts  retry.test.ts
  .github/workflows/  ci.yml  publish.yml
```
```json file=package.json
{
  "name": "mazboot",
  "version": "1.0.0",
  "description": "gate, retry aur Result: chhote typed auzaar",
  "license": "MIT",
  "type": "module",
  "sideEffects": false,
  "exports": {
    ".": { "types": "./dist/index.d.ts", "default": "./dist/index.js" }
  },
  "files": ["dist"],
  "engines": { "node": ">=22" },
  "repository": {
    "type": "git",
    "url": "git+https://github.com/tumhara-naam/mazboot.git"
  },
  "scripts": {
    "format": "prettier --check src test",
    "lint": "oxlint --deny-warnings src test",
    "types": "tsc",
    "test": "vitest run",
    "check": "npm run format && npm run lint && npm run types && npm test",
    "build": "tsc -p tsconfig.build.json"
  },
  "devDependencies": {
    "oxlint": "^1.99.0",
    "prettier": "^3.10.0",
    "typescript": "^7.1.2",
    "vitest": "^5.1.2"
  }
}
```
```json file=tsconfig.json
{
  "compilerOptions": {
    "target": "es2022",
    "lib": ["es2024", "dom"],
    "module": "nodenext",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true,
    "verbatimModuleSyntax": true,
    "erasableSyntaxOnly": true,
    "allowImportingTsExtensions": true,
    "skipLibCheck": true,
    "types": [],
    "noEmit": true
  },
  "include": ["src", "test"]
}
```
```json file=tsconfig.build.json
{
  "extends": "./tsconfig.json",
  "compilerOptions": {
    "noEmit": false,
    "allowImportingTsExtensions": false,
    "rewriteRelativeImportExtensions": true,
    "declaration": true,
    "rootDir": "src",
    "outDir": "dist"
  },
  "include": ["src"]
}
```
```json file=.oxlintrc.json
{
  "categories": { "correctness": "error", "suspicious": "error" },
  "rules": { "typescript/no-explicit-any": "error", "eqeqeq": "error" }
}
```
```ts file=src/result.ts
export type Result<T, E> =
  | { readonly ok: true; readonly value: T }
  | { readonly ok: false; readonly error: E };

export const ok = <T>(value: T): Result<T, never> => ({ ok: true, value });
export const err = <E>(error: E): Result<never, E> => ({ ok: false, error });
```
```ts file=src/gate.ts
export type Gate = <T>(kaam: () => Promise<T>) => Promise<T>;

/** Ek waqt mein zyada se zyada `had` kaam. Baaki line mein. */
export function gate(had: number): Gate {
  if (!Number.isInteger(had) || had < 1)
    throw new RangeError(`had 1 ya zyada chahiye, mila ${had}`);
  let andar = 0;
  const line: (() => void)[] = [];
  return async (kaam) => {
    if (andar >= had) await new Promise<void>((aao) => line.push(aao));
    else andar++;
    try {
      return await kaam();
    } finally {
      const agla = line.shift();
      if (agla) agla();
      else andar--;
    }
  };
}
```
```ts file=src/retry.ts
import { err, ok, type Result } from "./result.ts";

export type RetryError = {
  readonly type: "haar_gaye" | "radd";
  readonly koshish: number;
  readonly wajah: unknown;
};
export interface RetryOptions {
  /** Kul kitni koshish. Default 3. */
  baar?: number;
  /** Pehla intezaar, phir har baar doguna. Default 200. */
  ms?: number;
  signal?: AbortSignal;
  /** false do to dobara koshish nahi. */
  phir?: (error: unknown) => boolean;
  onRetry?: (error: unknown, koshish: number) => void;
}

const ruko = (ms: number, signal?: AbortSignal) =>
  new Promise<void>((khatam) => {
    const uth = () => {
      clearTimeout(t);
      signal?.removeEventListener("abort", uth);
      khatam();
    };
    const t = setTimeout(uth, ms);
    signal?.addEventListener("abort", uth);
  });

/** Kaam chalao, fail ho to ruk kar phir. Kabhi throw nahi karta. */
export async function retry<T>(
  kaam: (koshish: number) => T | Promise<T>,
  { baar = 3, ms = 200, signal, phir = () => true, onRetry }: RetryOptions = {},
): Promise<Result<T, RetryError>> {
  for (let i = 1; ; i++) {
    if (signal?.aborted)
      return err({ type: "radd", koshish: i - 1, wajah: signal.reason });
    try {
      return ok(await kaam(i));
    } catch (wajah) {
      if (i >= baar || !phir(wajah))
        return err({ type: "haar_gaye", koshish: i, wajah });
      onRetry?.(wajah, i);
      const had = ms * 2 ** (i - 1);
      await ruko(had / 2 + Math.random() * (had / 2), signal);
    }
  }
}
```
```ts file=src/index.ts
export { gate, type Gate } from "./gate.ts";
export { err, ok, type Result } from "./result.ts";
export { retry, type RetryError, type RetryOptions } from "./retry.ts";
```
```ts file=test/gate.test.ts
import { expect, test } from "vitest";
import { gate } from "../src/index.ts";

test.each([0, -1, 1.5])("had %d mana", (n) => {
  expect(() => gate(n)).toThrow(RangeError);
});

test("ek saath 2 se zyada nahi, kram wahi", async () => {
  const had = gate(2);
  let abhi = 0;
  let sabse = 0;
  const kaam = (x: number) =>
    had(async () => {
      sabse = Math.max(sabse, ++abhi);
      await Promise.resolve();
      abhi--;
      return x * 2;
    });
  expect(await Promise.all([1, 2, 3, 4, 5].map(kaam))).toEqual([
    2, 4, 6, 8, 10,
  ]);
  expect(sabse).toBe(2);
});

test("fail hone par bhi jagah khaali hoti hai", async () => {
  const had = gate(1);
  await expect(had(() => Promise.reject(new Error("toota")))).rejects.toThrow(
    "toota",
  );
  await expect(had(async () => "chala")).resolves.toBe("chala");
});
```
```ts file=test/retry.test.ts
import { afterEach, beforeEach, expect, expectTypeOf, test, vi } from "vitest";
import { retry } from "../src/index.ts";

beforeEach(() => {
  vi.useFakeTimers();
});
afterEach(() => {
  vi.useRealTimers();
});
const busy = new Error("busy");

test("pehli baar safal", async () => {
  const kaam = vi.fn(() => 5);
  const r = await retry(kaam);
  expectTypeOf(r.ok ? r.value : 0).toEqualTypeOf<number>();
  expect(r).toEqual({ ok: true, value: 5 });
  expect(kaam).toHaveBeenCalledTimes(1);
});

test("do fail, teesri safal", async () => {
  const kaam = vi
    .fn<() => Promise<string>>()
    .mockRejectedValueOnce(busy)
    .mockRejectedValueOnce(busy)
    .mockResolvedValue("chai");
  const onRetry = vi.fn();
  const p = retry(kaam, { onRetry });
  await vi.runAllTimersAsync();
  expect(await p).toEqual({ ok: true, value: "chai" });
  expect(onRetry.mock.calls).toEqual([
    [busy, 1],
    [busy, 2],
  ]);
});

test("sab fail", async () => {
  const p = retry(() => Promise.reject(busy), { baar: 2 });
  await vi.runAllTimersAsync();
  expect(await p).toEqual({
    ok: false,
    error: { type: "haar_gaye", koshish: 2, wajah: busy },
  });
});

test("phir false: turant ruko", async () => {
  const kaam = vi.fn(() => Promise.reject(busy));
  const r = await retry(kaam, { phir: () => false });
  expect(r).toMatchObject({ ok: false, error: { koshish: 1 } });
});

test("intezaar ke beech radd", async () => {
  const band = new AbortController();
  const kaam = vi.fn(() => Promise.reject(busy));
  const p = retry(kaam, { ms: 60_000, signal: band.signal });
  await vi.advanceTimersByTimeAsync(10);
  band.abort("user gaya");
  expect(await p).toEqual({
    ok: false,
    error: { type: "radd", koshish: 1, wajah: "user gaya" },
  });
  expect(vi.getTimerCount()).toBe(0);
});

test("pehle se radd: kaam chale hi nahi", async () => {
  const kaam = vi.fn(() => 1);
  const r = await retry(kaam, { signal: AbortSignal.abort() });
  expect(r).toMatchObject({ error: { type: "radd", koshish: 0 } });
  expect(kaam).not.toHaveBeenCalled();
});
```
```text file=README.md
# mazboot

Teen chhote typed auzaar: gate, retry, Result. Koi dependency nahi.

    npm install mazboot

    import { retry } from "mazboot";
    const r = await retry(() => fetch("/daam"), { baar: 4 });
    if (r.ok) console.log(r.value.status);
    else console.log(r.error.type, r.error.koshish);

- gate(n): ek waqt mein zyada se zyada n kaam
- retry(kaam, { baar, ms, signal, phir, onRetry }): Result deta hai
```
```sh
npm run --silent format
npm run --silent lint && echo "lint ok"
npm run --silent types && echo "types ok"
npm test --silent 2>&1 | grep -E "Test Files|Tests"
npm run --silent build && ls dist
```
Ab grahak ban kar. Alag folder, tarball se install, bilkul waise jaise npm se:
```ts file=grahak/main.ts
import { gate, retry } from "mazboot";

const had = gate(2);
const r = await had(() =>
  retry((i) => {
    if (i < 3) throw new Error("busy");
    return `chai, koshish ${i}`;
  }, { ms: 5 }));
console.log(r.ok ? r.value : r.error.type);

const s = await retry(() => { throw new Error("404"); },
  { phir: () => false });
if (!s.ok) console.log(s.error.type, s.error.koshish);
```
```json file=grahak/tsconfig.json
{
  "compilerOptions": {
    "module": "nodenext",
    "target": "esnext",
    "strict": true,
    "noEmit": true
  }
}
```
```sh
npm pack --silent && tar tzf mazboot-1.0.0.tgz | sort
cd grahak && npm init -y > /dev/null && npm pkg set type=module
npm install --silent ../mazboot-1.0.0.tgz && ls node_modules
npx tsc && echo "types mile"
node main.ts
```
CI ki do files:
```yaml file=.github/workflows/ci.yml
name: ci
on:
  push:
    branches: [main]
  pull_request:
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        node: [22, 24]
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with:
          node-version: ${{ matrix.node }}
          cache: npm
      - run: npm ci
      - run: npm run check
      - run: npm run build
      - run: npm pack --dry-run
```
```yaml file=.github/workflows/publish.yml
name: publish
on:
  push:
    tags: ["v*"]
permissions:
  contents: read
  id-token: write
jobs:
  npm:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with:
          node-version: 24
          registry-url: https://registry.npmjs.org
          package-manager-cache: false
      - run: npm ci
      - run: npm run check
      - run: npm run build
      - run: npm publish
```
```vsh
actionlint .github/workflows/*.yml && echo "workflow files theek"
```
`actionlint` ne sirf file ki shakl jaanchi. GitHub par yeh chalayi nahi gayi, aur `npm publish` bhi nahi kiya.

Dhyan dene layak:

- `id-token: write` = **trusted publishing**. npm ki site par package ki settings mein ek baar batao ki kaunsi repo aur kaunsi workflow file bharose wali hai. Phir koi npm token rakhna nahi padta, isliye chori bhi nahi hota. Naye package ka pehla version pehle haath se daalna pad sakta hai, npm ke docs mein dekh lo.
- `ruko` mein listener **hataya**. Na hatate to ek lambe signal par hazaar retry = hazaar listener: Chapter 40 wala leak. Test `getTimerCount()` se ghadi bhi jaanchta hai.
- `Result<T, never>`: `ok()` ke type mein galti ho hi nahi sakti, isliye har `E` ke saath fit hota hai.
- `sideEffects: false` = bundler ko ijaazat ki jo use na ho use hata de.
- Grahak folder wala test sabse kaam ka: `exports` ya `files` mein galti ho to source ke test hare rehte hain aur users ke yahan toot jaata hai.
