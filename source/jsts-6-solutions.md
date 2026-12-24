### Q27.1
```ts
function namaste(naam: string, baar: number): string {
  return `Namaste ${naam}! `.repeat(baar).trim();
}
console.log(namaste("Riya", 2));
```
### Q27.2
`(string | number)[]`. Matlab har khaana dono mein se kuch bhi. Pakka kram chahiye to `[number, string]` tuple likho.
### Q27.3
```ts
const a: any = "chai";
console.log(a.length);             // koi jaanch nahi
const u: unknown = "chai";
if (typeof u === "string") console.log(u.length);
```
```ts fail
const u: unknown = "chai";
console.log(u.length);
```
### Q27.4
Nahi, types mit jaate hain. `typeof` sirf JS wale 8 shabd deta hai. Class ho to `instanceof`, shakl ho to field dekho ya Zod.
### Q28.1
```ts
type Kitaab = { naam: string; pages: number; lekhak?: string };
const line = (k: Kitaab): string =>
  `${k.naam} (${k.pages}) - ${k.lekhak ?? "anjaan"}`;
console.log(line({ naam: "Godan", pages: 300 }));
```
### Q28.2
```ts
type Item = { naam: string; rs: number; kitne: number };
type Order = { id: number; items: Item[] };
const kul = (o: Order): number =>
  o.items.reduce((k, i) => k + i.rs * i.kitne, 0);
console.log(kul({ id: 1, items: [{ naam: "pen", rs: 10, kitne: 3 }] }));
```
### Q28.3
`type` union, tuple, mapped sab bana sakta hai; `interface` nahi. `interface` do baar likho to jud jaata hai; `type` do baar likhna error hai.
### Q28.4
```ts
type Hisaab = (a: number, b: number) => number;
const jod: Hisaab = (a, b) => a + b;
const guna: Hisaab = (a, b) => a * b;
console.log(jod(2, 3), guna(2, 3));
```
### Q29.1
```ts
type Shape = { type: "circle"; r: number }
  | { type: "rectangle"; l: number; b: number };
const area = (s: Shape): number =>
  s.type === "circle" ? Math.PI * s.r ** 2 : s.l * s.b;
console.log(area({ type: "rectangle", l: 2, b: 5 }));
```
### Q29.2
```ts
const list = (x: string | string[]): string[] =>
  Array.isArray(x) ? x : [x];
console.log(list("a"), list(["a", "b"]));
```
### Q29.3
```ts fail
type Shape = { type: "circle"; r: number } | { type: "triangle"; h: number };
function area(s: Shape): number {
  switch (s.type) {
    case "circle": return 3.14 * s.r ** 2;
    default: return s satisfies never;
  }
}
```
Bhoola hua case compile par hi pakda gaya.
### Q29.4
```ts
function hasNaam(x: unknown): x is { naam: string } {
  return typeof x === "object" && x !== null
    && "naam" in x && typeof x.naam === "string";
}
const x: unknown = JSON.parse('{"naam":"Riya"}');
if (hasNaam(x)) console.log(x.naam.toUpperCase());
```
### Q29.5
`!` = "mujh par bharosa karo, khaali nahi hai". Galat nikle to chalte waqt toot jayega, aur TS chup rahega. `if` ya `??` lo.
### Q30.1
```ts
const aakhri = <T>(list: T[]): T | undefined => list.at(-1);
console.log(aakhri([1, 2, 3]), aakhri([]));
```
### Q30.2
```ts
function dher<T, K extends string>(
  list: T[], fn: (x: T) => K): Partial<Record<K, T[]>> {
  const out: Partial<Record<K, T[]>> = {};
  for (const x of list) (out[fn(x)] ??= []).push(x);
  return out;
}
console.log(dher([1, 2, 3], (x) => (x % 2 ? "odd" : "even")));
```
### Q30.3
```ts
class Dabba<T> {
  readonly andar: T;
  constructor(x: T) { this.andar = x; }
  map<U>(fn: (x: T) => U): Dabba<U> { return new Dabba(fn(this.andar)); }
}
console.log(new Dabba("chai").map((s) => s.length).andar + 1);
```
### Q30.4
```ts
const chhaanto = <T, K extends keyof T>(l: T[], k: K, v: T[K]): T[] =>
  l.filter((x) => x[k] === v);
const l = [{ naam: "Riya", cls: 5 }, { naam: "Om", cls: 6 }];
console.log(chhaanto(l, "cls", 5));
```
`chhaanto(l, "cls", "5")` par laal line.
### Q30.5
```ts
type Result<T, E = string> = { ok: true; v: T } | { ok: false; e: E };
const bhaag = (a: number, b: number): Result<number> =>
  b === 0 ? { ok: false, e: "zero se bhaag" } : { ok: true, v: a / b };
for (const r of [bhaag(6, 2), bhaag(1, 0)])
  console.log(r.ok ? r.v : r.e);
```
### Q31.1
```ts
type Product = { id: number; naam: string; rs: number };
type NayaProduct = Omit<Product, "id">;
type ProductBadlav = Partial<NayaProduct>;
const b: ProductBadlav = { rs: 12 };
console.log(b);
```
### Q31.2
```ts fail
type Din = "som" | "mangal" | "budh";
const khana: Record<Din, string> = { som: "dal", mangal: "rajma" };
```
### Q31.3
```ts
async function user() { return { id: 1, naam: "Riya" }; }
type User = Awaited<ReturnType<typeof user>>;
const u: User = await user();
console.log(u.naam);
```
### Q31.4
```ts
type Haal = "naya" | "bana" | "gaya";
type Baaki = Exclude<Haal, "gaya">;
type SirfTum = Extract<Haal | "chor", "naya" | "chor">;
const a: Baaki = "bana", b: SirfTum = "chor";
console.log(a, b);
```
Exclude = nikaalo, Extract = sirf yeh rakho.
### Q31.5
Sirf `string`. List badal sakti hai, to TS har text maan leta hai.
### Q32.1
```ts
type MeraPartial<T> = { [K in keyof T]?: T[K] };
const x: MeraPartial<{ a: number; b: string }> = { a: 1 };
console.log(x);
```
### Q32.2
```ts
type MeraReturn<F> = F extends (...a: never[]) => infer R ? R : never;
const f = (x: number) => ({ x });
const r: MeraReturn<typeof f> = { x: 5 };
console.log(r);
```
### Q32.3
```ts
type Getters<T> = {
  [K in keyof T & string as `get${Capitalize<K>}`]: () => T[K]
};
const g: Getters<{ naam: string }> = { getNaam: () => "Riya" };
console.log(g.getNaam());
```
### Q32.4
```ts
type SirfText<T> = {
  [K in keyof T as T[K] extends string ? K : never]: T[K]
};
const s: SirfText<{ naam: string; umar: number }> = { naam: "Riya" };
console.log(s);
```
### Q32.5
```ts
type DeepReadonly<T> = T extends object
  ? { readonly [K in keyof T]: DeepReadonly<T[K]> } : T;
const c: DeepReadonly<{ a: { b: number } }> = { a: { b: 1 } };
console.log(c.a.b);
```
```ts fail
type DeepReadonly<T> = T extends object
  ? { readonly [K in keyof T]: DeepReadonly<T[K]> } : T;
const c: DeepReadonly<{ a: { b: number } }> = { a: { b: 1 } };
c.a.b = 2;
```
### Q33.1
```ts
import { z } from "zod";
const Signup = z.object({
  email: z.email(), umar: z.number().min(5).max(100),
  p1: z.string().min(8), p2: z.string(),
}).refine((x) => x.p1 === x.p2, { path: ["p2"], message: "nahi mila" });
const r = Signup.safeParse(
  { email: "r@x.in", umar: 10, p1: "aam12345", p2: "kela" });
console.log(r.error?.issues.map((i) => [i.path[0], i.message]));
```
### Q33.2
```ts
import { z } from "zod";
const Pay = z.discriminatedUnion("type", [
  z.object({ type: z.literal("upi"), id: z.string().includes("@") }),
  z.object({ type: z.literal("card"), number: z.string().length(16) }),
]);
const p = Pay.parse({ type: "upi", id: "riya@bank" });
if (p.type === "upi") console.log(p.id);
```
### Q33.3
```ts
import { z } from "zod";
const Env = z.object({
  PORT: z.coerce.number().int().default(3000),
  MODE: z.enum(["dev", "prod"]).default("dev"),
});
console.log(Env.parse({ PORT: "8080" }));        // asli: process.env
```
App shuru hote hi jaancho, raat ko nahi.
### Q33.4
```ts
import { z } from "zod";
const S = z.object({ sheher: z.string().describe("jaise Pune") });
const { $schema, ...j } = z.toJSONSchema(S);
console.log(j);
```
AI model ko tool ke args isi shakl mein batate hain. OpenAPI docs mein bhi.
### Q34.1
```ts norun
const pehla = list[0];
if (pehla) console.log(pehla.naam);          // 1. jaancho
console.log(list[0]?.naam ?? "koi nahi");    // 2. default
```
### Q34.2
```json norun
"scripts": {
  "dev": "node --watch app.ts",
  "check": "tsc",
  "test": "node --test"
}
```
### Q34.3
```ts norun
// purani-lib.d.ts
declare module "purani-lib" {
  export function jodo(a: number, b: number): number;
  export const VERSION: string;
}
```
### Q34.4
Chalte waqt woh import hat jaata hai: file bina wajah load nahi hoti, circular import kam, aur Node jaise auzaar jo types nahi samajhte unhe saaf pata hota hai.
### Q34.5
1. `allowJs`, `strict: false`, CI mein `tsc`. 2. Saanjhi chhoti files (utils, types) pehle. 3. Jo file chhuo woh `.ts` bane. 4. Bahar ke data par Zod. 5. Folder-folder `strict` chalu. Ek saath sab badalne ki koshish mat karo.
### R6.1
`any`: jaanch band. `unknown`: kuch bhi, pehle dekho. `never`: ho hi nahi sakta.
### R6.2
Aise haal jo saath ho hi nahi sakte (loading aur error dono), aur bhoole hue case.
### R6.3
User ke saare khaane, `id` chhod kar, sab optional. PATCH ke body ke liye badhiya.
### R6.4
`: Type`: yeh shakl do, bas itna hi yaad rakho. `satisfies`: jaancho par asli type rakho. `as`: jaanch band, mera bharosa karo.
### R6.5
TS chalte waqt hota hi nahi. Bahar ka data chalte waqt aata hai.
### R6.6
```ts
const getProp = <T, K extends keyof T>(o: T, k: K): T[K] => o[k];
console.log(getProp({ naam: "Riya" }, "naam"));
```
### P6
```ts file=registry.ts
import { z } from "zod";

export interface Tool<N extends string, S extends z.ZodObject> {
  naam: N;
  kaam: string;
  args: S;
  chalao(a: z.output<S>): string | Promise<string>;
}
export const tool = <const N extends string, S extends z.ZodObject>(
  t: Tool<N, S>): Tool<N, S> => t;

type Daftar = Record<string, (args: unknown) => Promise<string>>;

export class Registry<M extends object = {}> {
  readonly #kaam: Daftar;
  readonly #shakl: object[];
  constructor(kaam: Daftar = {}, shakl: object[] = []) {
    this.#kaam = kaam;
    this.#shakl = shakl;
  }

  jodo<N extends string, S extends z.ZodObject>(t: Tool<N, S>) {
    if (Object.hasOwn(this.#kaam, t.naam))
      throw new Error(`${t.naam} pehle se hai`);
    const { $schema, ...input_schema } = z.toJSONSchema(t.args);   // extra
    return new Registry<M & Record<N, z.input<S>>>(
      { ...this.#kaam,
        [t.naam]: async (a) => t.chalao(t.args.parse(a)) },
      [...this.#shakl,
       { name: t.naam, description: t.kaam, input_schema }]);
  }
  naam(): string[] { return Object.keys(this.#kaam); }
  shakl(): object[] { return this.#shakl; }

  chalao<K extends keyof M & string>(naam: K, args: M[K]): Promise<string> {
    return this.chalaoText(naam, args);
  }

  /** Model ke liye: kuch bhi aaye, hamesha text jaaye. */
  async chalaoText(naam: string, args: unknown): Promise<string> {
    const f = Object.hasOwn(this.#kaam, naam) ? this.#kaam[naam] : undefined;
    if (!f)
      return `ERROR ${naam} tool nahi. Yeh hain: ${this.naam().join(", ")}`;
    try {
      return await f(args);
    } catch (e) {
      if (e instanceof z.ZodError)
        return "ERROR " + e.issues
          .map((i) => `${i.path.join(".")}: ${i.code}`).join(", ");
      return `ERROR ${e instanceof Error ? e.message : e}`;
    }
  }
}
```
```ts file=agent.ts
import { Registry } from "./registry.ts";

export type Jawab =
  | { type: "bolo"; text: string }
  | { type: "tool"; naam: string; args: unknown };
export type Message = { kaun: "user" | "agent" | "tool"; text: string };
export interface Model { poochho(m: readonly Message[]): Promise<Jawab> }

export async function agent<M extends object>(
  model: Model, tools: Registry<M>, sawaal: string): Promise<string> {
  const m: Message[] = [{ kaun: "user", text: sawaal }];
  for (let i = 0; i < 5; i++) {
    const j = await model.poochho(m);
    switch (j.type) {
      case "bolo": return j.text;
      case "tool": {
        const r = await tools.chalaoText(j.naam, j.args);
        console.log(`  ${j.naam} ${JSON.stringify(j.args)} -> ${r}`);
        m.push({ kaun: "tool", text: r });
        break;
      }
      default: j satisfies never;
    }
  }
  return "Had aa gayi.";
}

export const nakli = (...jawab: Jawab[]): Model => ({
  poochho: async () => jawab.shift() ?? { type: "bolo", text: "bas" },
});
```
```ts file=tools.ts
import { z } from "zod";
import { Registry, tool } from "./registry.ts";

export const tools = new Registry()
  .jodo(tool({
    naam: "guna", kaam: "Do number guna karo",
    args: z.object({ a: z.number(), b: z.number() }),
    chalao: ({ a, b }) => String(a * b),
  }))
  .jodo(tool({
    naam: "mausam", kaam: "Sheher ka mausam (nakli)",
    args: z.object({ sheher: z.string() }),
    chalao: async ({ sheher }) => `${sheher}: 28 C`,
  }));
```
```ts
import { agent, nakli } from "./agent.ts";
import { tools } from "./tools.ts";

console.log("Tools:", tools.naam().join(", "));
console.log("Agent:", await agent(nakli(
  { type: "tool", naam: "guna", args: { a: 6, b: 7 } },
  { type: "tool", naam: "mausam", args: { sheher: "Pune" } },
  { type: "bolo", text: "42 aur Pune mein 28 C" }), tools, "6x7? Pune?"));
console.log("Agent:", await agent(nakli(
  { type: "tool", naam: "guna", args: { a: "x" } },
  { type: "tool", naam: "udo", args: {} },
  { type: "bolo", text: "Maaf karna, nahi hua." }), tools, "Udo!"));
console.log(await tools.chalao("guna", { a: 2, b: 5 }));
console.dir(tools.shakl()[1], { depth: null });
```
Galat naam ya args likhte hi laal line:
```ts fail
import { tools } from "./tools.ts";
tools.chalao("guna", { a: 6, c: 7 });
```
Tests:
```ts file=agent.test.ts
import { test } from "node:test";
import assert from "node:assert/strict";
import { agent, nakli } from "./agent.ts";
import { tools } from "./tools.ts";

test("sahi args", async () =>
  assert.equal(await tools.chalao("guna", { a: 3, b: 3 }), "9"));
test("galat args text banta hai", async () =>
  assert.match(await tools.chalaoText("guna", null), /^ERROR/));
test("anjaan tool", async () =>
  assert.match(await tools.chalaoText("toString", {}), /tool nahi/));
test("5 chakkar ki had", async () => {
  const j = { type: "tool", naam: "guna", args: { a: 1, b: 1 } } as const;
  assert.equal(await agent(nakli(j, j, j, j, j, j), tools, "?"),
               "Had aa gayi.");
});
```
```sh
node --test --test-reporter=dot agent.test.ts
```
`toString` wala test dekho: `hasOwn` na hota to model `toString` naam bhej kar object ka andar ka method chala leta.
