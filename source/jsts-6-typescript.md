# Part 6: TypeScript

## 27. TypeScript kyun

### Kahani
Dabbe par likha hai "sirf chai patti". Koi namak daalne lage to dabba **pehle hi** bol de: "Yeh namak hai!" JS mein chai peene ke baad pata chalta. **TypeScript** = label wale dabbe.

### Matlab kya hai
- TypeScript (TS) = JavaScript + types. File `.ts`.
- Types sirf **likhte waqt** jaanch ke liye. Chalte waqt mit jaate hain.
- `let x: number`. Aksar likhna bhi nahi padta, TS khud samajh leta hai (**inference**).
- `npx tsc --noEmit` = sirf jaancho. Naya Node `.ts` file seedha chala bhi deta hai (types ko hata kar, **bina jaanche**).

### Code
```ts
const naam: string = "Riya";
let umar = 10;                       // khud samjha: number
const marks: number[] = [90, 80];
const jodi: [string, number] = ["pen", 10];

function bill(rs: number, kitne = 1): string {
  return `${rs * kitne} rupaye`;
}
console.log(naam, umar, marks.length, jodi[0], bill(20, 3));
```

Ab galti:

```ts fail
function bill(rs: number) {
  return rs * 2;
}
bill("bees");
```

### Line by line
- `(rs: number): string` = number lo, string do.
- `[string, number]` = **tuple**: pakka do khaane, pakke type.
- Galti program chalne se **pehle** pakdi gayi. VS Code mein laal line usi waqt.

### Galti mat karna
`any` = "kuch bhi", yaani label phaad diya. Jahan pata nahi, wahan **`unknown`** lo: use karne se pehle jaanchna padega.

### Yaad rakho
Type = label. `any` se bacho.

### Practice
Q27.1 `namaste(naam: string, baar: number)` types ke saath.
Q27.2 `const x = [1, "a"]` ka type kya? Editor mein mouse le jaakar dekho.
Q27.3 `any` aur `unknown` ka farak code se.
Q27.4 Chalte waqt type hota hai? `typeof x === "Kutta"` chalega?

## 28. Object types: type aur interface

### Kahani
School form: naam (zaroori), phone (optional), roll number (chhapne ke baad badal nahi sakte). Form ki **shakl** pehle tay. Bharne wala galat bhare to form wapas.

### Matlab kya hai
- `type User = { naam: string }` ya `interface User { naam: string }`.
- `?` = optional. `readonly` = badlo mat.
- `Record<string, number>` = koi bhi text key, number value.
- **Shakl dekhi jaati hai, naam nahi** (structural).
- `type` union bhi bana sakta hai, `interface` `extends` se badhta hai. Dono theek, ek chuno.

### Code
```ts
interface User {
  readonly id: number;
  naam: string;
  phone?: string;
}
interface Teacher extends User {
  vishay: string;
}
const t: Teacher = { id: 1, naam: "Meera", vishay: "Maths" };

function card(u: User): string {
  return `${u.naam} ${u.phone?.slice(-4) ?? "phone nahi"}`;
}
console.log(card(t));

const stock: Record<string, number> = { pen: 5 };
stock.copy = 9;
console.log(stock);
```

```ts fail
interface User { readonly id: number; naam: string }
const u: User = { id: 1, nam: "Riya" };
```

### Line by line
- `Teacher` ko `User` maangne wale function mein diya. Zyada hai, kam nahi, to chalega.
- `phone` ho bhi sakta hai nahi bhi, isliye TS ne `?.` lagwaya.
- `nam` spelling galti turant pakdi, aur sahi naam bhi suggest kiya!

### Galti mat karna
`readonly` sirf TS ki jaanch hai, chalte waqt taala nahi. Aur `Record<string, number>` mein `stock.xyz` ko TS number maan leta hai jabki `undefined` hai! `tsconfig` mein `noUncheckedIndexedAccess` chalu karo.

### Yaad rakho
Shakl likho, `?` optional, `readonly` pakka.

### Practice
Q28.1 `Kitaab` type: naam, pages, optional lekhak. Function jo ek line de.
Q28.2 Nested: `Order` mein `items: Item[]`. Kul nikaalo.
Q28.3 `type` aur `interface` mein 2 farak.
Q28.4 Function ka type likho: do number lekar number de. Usse `jod` aur `guna` banao.

## 29. Union aur Narrowing

### Kahani
Dabbe mein **chai ya coffee**. Peene se pehle dekho kaunsi hai. Dekh liya to ab pakka pata. Yeh dekhna = **narrowing**.

### Matlab kya hai
- `string | number` = yeh **ya** woh.
- Literal type: `"chota" | "bada"` = sirf yeh do shabd.
- Narrowing: `typeof`, `in`, `instanceof`, `===`.
- **Discriminated union** = har shakl par ek `type` ka label. **Sabse kaam ki cheez.**
- `never` = kabhi nahi ho sakta. Bhoola case pakadta hai.

### Code
```ts
type Haal =
  | { type: "loading" }
  | { type: "ok"; data: string[] }
  | { type: "error"; wajah: string };

function dikhao(h: Haal): string {
  switch (h.type) {
    case "loading": return "Ruko...";
    case "ok": return `${h.data.length} cheez`;
    case "error": return `Gadbad: ${h.wajah}`;
    default: return h satisfies never;
  }
}
console.log(dikhao({ type: "ok", data: ["pen"] }));
console.log(dikhao({ type: "error", wajah: "net nahi" }));

function lambai(x: string | number | null): number {
  if (x === null) return 0;
  if (typeof x === "string") return x.length;
  return String(x).length;
}
console.log(lambai("chai"), lambai(12345), lambai(null));
```

```ts fail
type Size = "chota" | "bada";
const s: Size = "medium";
```

### Line by line
- `case "ok"` ke andar TS ko pata hai `data` hai. `"error"` mein `data` likhte to laal line.
- `h satisfies never`: kal chautha haal joda aur yahan bhoole to error aayega.

### Galti mat karna
`{ loading: boolean, data?: ..., error?: ... }` mat banao. Loading bhi, error bhi, dono ek saath sach ho sakte hain. Union mein **galat haal ban hi nahi sakta**.

### Yaad rakho
Label dekho, type pakka.

### Practice
Q29.1 `Shape`: circle ya rectangle. `area()` likho.
Q29.2 `string | string[]` lekar hamesha array do.
Q29.3 Teesri shape `triangle` jodo aur dekho TS kahan rokta hai.
Q29.4 Apna type guard: `function hasNaam(x: unknown): x is { naam: string }`.
Q29.5 `value!` (non-null) kab khatarnaak hai?

## 30. Generics: khaali label

### Kahani
Courier ka dabba: "andar **___** hai." Kitaab daalo to "kitaab hai", khilona to "khilona hai". Khaali jagah `T` hai. Jo daaloge, wahi niklega.

### Matlab kya hai
- `function pehla<T>(list: T[]): T | undefined`
- TS aksar `T` khud pehchaan leta hai.
- `<T extends { id: number }>` = kuch bhi, par id zaroor ho.
- `keyof T` = T ki keys. `T[K]` = us key ka type.

### Code
```ts
function pehla<T>(list: T[]): T | undefined {
  return list[0];
}
console.log(pehla([5, 6])?.toFixed(1), pehla(["chai"])?.toUpperCase());

function khaana<T, K extends keyof T>(o: T, k: K): T[K] {
  return o[k];
}
const pen = { naam: "pen", rs: 10 };
console.log(khaana(pen, "rs") + 5);

class Godaam<T extends { id: number }> {
  #sab = new Map<number, T>();
  rakho(x: T): this { this.#sab.set(x.id, x); return this; }
  lao(id: number): T | undefined { return this.#sab.get(id); }
}
const g = new Godaam<{ id: number; naam: string }>();
console.log(g.rakho({ id: 1, naam: "Riya" }).lao(1)?.naam);
```

```ts fail
function khaana<T, K extends keyof T>(o: T, k: K): T[K] {
  return o[k];
}
khaana({ naam: "pen" }, "daam");
```

### Line by line
- `pehla([5, 6])` number deta hai isliye `toFixed` mila; text wale par `toUpperCase`.
- `khaana(pen, "rs")` ka type `number`, `"naam"` ka `string`.

### Galti mat karna
`<T>` sirf ek jagah use hua to generic ki zaroorat nahi. `function f<T>(x: T): void` se `unknown` behtar. Aur `as T` likh kar zabardasti mat karo, TS ko jhooth bol rahe ho.

### Yaad rakho
T = jo doge, wahi loge.

### Practice
Q30.1 `aakhri<T>(list: T[])`.
Q30.2 `dher<T, K extends string>(list, fn)` groupBy, types ke saath.
Q30.3 `Dabba<T>` class: `map<U>(fn)` naya `Dabba<U>` de.
Q30.4 `chhaanto(list, key, value)`: key galat to error, value ka type bhi galat to error.
Q30.5 `Result<T, E = string>` union type banao aur use karo.

## 31. Utility types: taiyaar auzaar

### Kahani
Photocopy machine ke button: "sab optional kar do", "sirf naam aur phone copy", "password chhod kar". Naya form haath se mat likho, button dabao.

### Matlab kya hai

| Button | Kaam |
|---|---|
| `Partial<T>` | sab optional |
| `Required<T>` | sab zaroori |
| `Readonly<T>` | sab pakka |
| `Pick<T, "a">` | sirf yeh |
| `Omit<T, "a">` | yeh chhod kar |
| `Record<K, V>` | keys → value |
| `Exclude<U, X>` | union se hatao |
| `ReturnType<F>`, `Awaited<P>` | function/promise se kya nikla |

- **`satisfies`** = jaancho, par asli type mat bhoolo.
- **`as const`** = sab ekdam pakka, literal.

### Code
```ts
interface User { id: number; naam: string; password: string }
type NayaUser = Omit<User, "id">;
type Dikhao = Pick<User, "id" | "naam">;

function badlo(u: User, b: Partial<NayaUser>): User {
  return { ...u, ...b };
}
const u = badlo({ id: 1, naam: "Riya", password: "x" }, { naam: "Ria" });
const d: Dikhao = { id: u.id, naam: u.naam };
console.log(d);

const ROLES = ["admin", "teacher", "student"] as const;
type Role = (typeof ROLES)[number];
const isRole = (x: string): x is Role =>
  (ROLES as readonly string[]).includes(x);
console.log(isRole("teacher"), isRole("chor"));

const rang = {
  laal: "#f00",
  hara: [0, 255, 0],
} satisfies Record<string, string | number[]>;
console.log(rang.laal.toUpperCase(), rang.hara.length);
```

### Line by line
- `User` badla to `NayaUser` aur `Dikhao` khud badlenge. **Ek hi jagah sach.**
- `(typeof ROLES)[number]` = list se union: `"admin" | "teacher" | "student"`.
- `satisfies` ki wajah se TS ko yaad hai ki `laal` text hai.

### Galti mat karna
`const x = {} as User` TS ko chup karata hai, x abhi bhi khaali hai! `as` se pehle socho, `satisfies` ya `: User` lo. TS `enum` ki jagah upar wala `as const` tareeka seedha hai, aur Node bhi use chala leta hai.

### Yaad rakho
Naya type mat likho, purane se nikaalo.

### Practice
Q31.1 `Product` se `NayaProduct` (bina id) aur `ProductBadlav` (sab optional, bina id).
Q31.2 `Record` se har din ka khaana. Ek din bhoole to error.
Q31.3 `ReturnType` aur `Awaited` se async function ka nateeja type.
Q31.4 `Exclude` aur `Extract` ek example se.
Q31.5 `as const` hatao to `Role` kya banega?

## 32. Mapped, Conditional aur Template types

### Kahani
Ab tum button dabane wale nahi, **machine banane wale** ho. Type se type banana: "har khaane par yeh karo", "agar yeh ho to woh".

### Matlab kya hai
- **Mapped**: `{ [K in keyof T]: ... }` = har key par ghoomo.
- **Conditional**: `T extends string ? A : B`.
- **`infer`** = "yahan jo hai use naam de do".
- **Template literal**: `` `on${Capitalize<K>}` ``.

### Code
```ts
type Khali<T> = { [K in keyof T]: T[K] | null };
type Andar<T> = T extends (infer X)[] ? X : T;
type Sunne<T> = {
  [K in keyof T & string as `on${Capitalize<K>}`]: (v: T[K]) => void
};

type Form = { naam: string; umar: number };
const f: Khali<Form> = { naam: null, umar: 10 };
const x: Andar<string[]> = "chai";
const s: Sunne<Form> = {
  onNaam: (v) => console.log(v.toUpperCase()),
  onUmar: (v) => console.log(v + 1),
};
s.onNaam(x);
s.onUmar(f.umar ?? 0);

type Params<P> = P extends `${string}:${infer A}/${infer B}`
  ? A | Params<B>
  : P extends `${string}:${infer A}` ? A : never;
function link<P extends string>(p: P, v: Record<Params<P>, string>) {
  return Object.entries<string>(v).reduce(
    (t, [k, x]) => t.replace(`:${k}`, x), p as string);
}
console.log(link("/class/:c/student/:id", { c: "5", id: "12" }));
```

```ts fail
type Sunne<T> = {
  [K in keyof T & string as `on${Capitalize<K>}`]: (v: T[K]) => void
};
const s: Sunne<{ naam: string }> = { onnaam: () => {} };
```

### Line by line
- `Sunne` ne `naam` se `onNaam` banaya aur `v` ka type bhi sahi rakha.
- `link` ne pate ke text se samjha ki `c` aur `id` chahiye. Ek bhoole to error. Next.js jaise frameworks yahi karte hain.

### Galti mat karna
Aise types library ke liye badhiya, roz ke code mein bojh. Agar dost 1 minute mein na samjhe to saada type likho.

### Yaad rakho
`in keyof` ghoomo, `extends ?` poochho, `infer` pakdo.

### Practice
Q32.1 Apna `MeraPartial<T>`.
Q32.2 `MeraReturn<F>`: function kya lautata hai.
Q32.3 `Getters<T>`: `{naam: string}` → `{getNaam: () => string}`.
Q32.4 `SirfText<T>`: sirf wahi keys jinki value string hai.
Q32.5 `DeepReadonly<T>` andar tak.

## 33. Bahar ka data aur Zod

### Kahani
TS ghar ke andar ka chowkidar hai. Bahar se aaye **parcel** (JSON, form, API) ko usne dekha hi nahi. Darwaze par alag jaanch chahiye: **Zod**.

### Matlab kya hai
- `await r.json()` ka type jhootha ho sakta hai. Server ne kuch aur bheja to TS ko pata nahi.
- **Zod** = chalte waqt jaancho **aur** type muft mein lo.
- `z.infer<typeof S>` = schema se type.
- `safeParse` = toote nahi, nateeja bataye.

### Code
```ts
import { z } from "zod";

const Order = z.object({
  naam: z.string().trim().min(2),
  kitne: z.coerce.number().int().positive(),
  size: z.enum(["chota", "bada"]).default("chota"),
});
type Order = z.infer<typeof Order>;

function lo(body: unknown): string {
  const r = Order.safeParse(body);
  if (!r.success)
    return r.error.issues
      .map((i) => `${i.path.join(".")}: ${i.code}`).join(", ");
  const o: Order = r.data;
  return `${o.naam} x${o.kitne} ${o.size}`;
}
console.log(lo({ naam: " chai ", kitne: "2" }));
console.log(lo({ naam: "c", kitne: -1, size: "medium" }));
console.log(lo("kachra"));
```

### Line by line
- `coerce` ne `"2"` ko 2 banaya, form ke liye kaam ka.
- Ek hi schema se jaanch **aur** type. Do jagah likhna nahi.
- AI agent ke tool ke args bhi isi se jaanchte hain.

### Galti mat karna
`const o = (await r.json()) as Order` sabse aam jhooth. Teen mahine baad `undefined` kahin aur phatega. Darwaze par hi `parse` karo.

### Yaad rakho
Andar TS, darwaze par Zod.

### Practice
Q33.1 Signup schema: email, umar 5-100, do password same.
Q33.2 Zod union: `{type:"upi", id}` ya `{type:"card", number}`.
Q33.3 `process.env` ko Zod se jaancho, PORT number bane.
Q33.4 Schema se JSON Schema nikaalo (`z.toJSONSchema`). Kis kaam ka?

## 34. tsconfig aur asli project

### Kahani
Guard ko kitna sakht rakhna hai, yeh **chitthi** mein likha hai: `tsconfig.json`. Pehle din se sakht rakho. Baad mein sakhti badhana mushkil.

### Matlab kya hai
- `strict: true` = zaroori.
- `noUncheckedIndexedAccess` = `list[0]` khaali bhi ho sakta hai.
- `noEmit` = sirf jaancho, banana kisi aur ka kaam (Vite, esbuild).
- `erasableSyntaxOnly` = sirf woh TS jo seedha mit jaye, taaki Node bhi chala le.
- `.d.ts` = sirf types. `npm i -D @types/x` = JS library ke types.

### Code
```json file=tsconfig.json
{
  "compilerOptions": {
    "target": "es2024",
    "module": "nodenext",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "erasableSyntaxOnly": true,
    "verbatimModuleSyntax": true,
    "allowImportingTsExtensions": true,
    "types": ["node"],
    "noEmit": true
  },
  "include": ["*.ts"]
}
```

```json file=package.json
{
  "type": "module",
  "devDependencies": { "typescript": "^7.1.2", "@types/node": "^26.0.0" }
}
```

Pehle ek baar: `npm install`.

```ts file=bill.ts
export interface Item { naam: string; rs: number }
export function kul(items: Item[]): number {
  return items.reduce((k, i) => k + i.rs, 0);
}
```

```ts file=bill.test.ts
import { test } from "node:test";
import assert from "node:assert/strict";
import { kul, type Item } from "./bill.ts";

test("khaali bill 0", () => assert.equal(kul([]), 0));
test("jod", () => {
  const items: Item[] = [
    { naam: "pen", rs: 10 }, { naam: "bag", rs: 500 }];
  assert.equal(kul(items), 510);
});
```

```sh
npx tsc && echo "Types theek"
node --test --test-reporter=dot
node -e 'import("./bill.ts").then((m) => console.log(m.kul([])))'
```

### Line by line
- `tsc` ne kuch nahi bola = sab theek.
- `node --test` Node ka apna test chalane wala, kuch install nahi. Do dot = do test pass.
- `import { type Item }` = yeh sirf type hai, chalte waqt hata do.

**JS se TS mein aana:** `allowJs` se shuru, ek-ek file `.ts` karo, chhoti files pehle, `strict` ant mein.

### Galti mat karna
Bina `typescript` install kiye `npx tsc` chalaya to npm **kisi aur ka** `tsc` naam wala package utha laata hai! Pehle `npm install -D typescript`. Aur Node `.ts` chala deta hai par **types jaanchta nahi**. CI mein `tsc` alag se zaroor chalao. `// @ts-ignore` ki jagah `// @ts-expect-error wajah` likho, theek hote hi khud batayega ki hata do.

### Yaad rakho
strict pehle din se. Node chalata hai, tsc jaanchta hai.

### Practice
Q34.1 `noUncheckedIndexedAccess` ke saath `list[0].naam` theek karo, do tareeke.
Q34.2 `package.json` mein `dev`, `check`, `test` scripts likho.
Q34.3 Ek purani JS library ke liye chhota `.d.ts` likho.
Q34.4 `import type` kyun?
Q34.5 JS ki 200 file ki app TS mein laani hai. Plan do.

## Revision Test 6

R6.1 `any`, `unknown`, `never` ek-ek line.
R6.2 Discriminated union kya bachata hai?
R6.3 `Partial<Omit<User, "id">>` ka matlab?
R6.4 `as`, `satisfies`, `: Type`: farak.
R6.5 TS hai to Zod kyun?
R6.6 `getProp(o, "naam")` ka type likho jo galat key par toote.

## Project 6: Typed Tool Registry

**Goal:** AI agent ke tools ka daftar jisme **galti ban hi na sake**: args Zod se jaanche, types khud nikle, aur chhota agent loop use chalaye.

**Kaise dikhega:**

```text
Tools: guna, mausam
  guna {"a":6,"b":7} -> 42
  mausam {"sheher":"Pune"} -> Pune: 28 C
Agent: 42 aur Pune mein 28 C
  guna {"a":"x"} -> ERROR a: invalid_type, b: invalid_type
  udo {} -> ERROR udo tool nahi. Yeh hain: guna, mausam
Agent: Maaf karna, nahi hua.
```

**Niyam:**

- `tool({ naam, kaam, args: z.object(...), chalao })`: `chalao` ke args ka type schema se **khud** aaye.
- `registry.chalao("guna", { a: 6, b: 7 })`: galat naam ya args par TS error.
- Model se aaya data `unknown`, darwaze par jaanch. Error text ban kar model ko jaye, program na toote.
- Loop max 5 chakkar. Model nakli, ek interface ke peeche.
- `as any` ek bhi nahi.

**Steps:**

1. `tool()` helper generic ke saath.
2. `Registry` jo naam se tool type yaad rakhe.
3. `chalaoText(naam, args: unknown)` model ke liye.
4. Agent loop, discriminated union wale messages.
5. `node:test` se 4 test.

**Extra challenge:** Har tool ka JSON Schema nikaalo, jaisa asli LLM API maangti hai.
