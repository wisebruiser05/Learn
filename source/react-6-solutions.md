### Q31.1
Server state: login wala cart (server uska maalik), notification ki ginti. Client state: dark mode, search box ka text, form ka adhoora text. Cart bina login ke sirf browser mein ho to woh client state hai. Khoj **dabane ke baad** search ka shabd URL mein jaye.
### Q31.2
```ts file=retry.ts
export class HttpError extends Error {
  constructor(public status: number) { super(`HTTP ${status}`); }
}
export const retry = (kitni: number, e: Error) =>
  !(e instanceof HttpError && e.status < 500) && kitni < 2;
```
```ts file=retry.test.ts
import { QueryClient } from "@tanstack/react-query";
import { expect, test } from "vitest";
import { HttpError, retry } from "./retry";

async function kitniBaar(e: Error) {
  let n = 0;
  const c = new QueryClient();
  await c.query({ queryKey: ["x"], retry, retryDelay: 0,
    queryFn: () => { n++; throw e; } }).catch(() => {});
  return n;
}
test("404: ek hi baar", async () => {
  expect(await kitniBaar(new HttpError(404))).toBe(1);
});
test("500 aur net band: 1 + 2 dobara", async () => {
  expect(await kitniBaar(new HttpError(500))).toBe(3);
  expect(await kitniBaar(new TypeError("net band"))).toBe(3);
});
```
```sh
npx vitest run --reporter=verbose 2>&1 | grep -E "✓|✗|×|Tests"
```
429 ("zyada tez ho") bhi 4xx hai. Use dobara karna ho to server ka `Retry-After` maano.
### Q31.3
```tsx
import { QueryClient, QueryClientProvider, useMutation,
         useQuery } from "@tanstack/react-query";

const db = ["Chai"];                                   // nakli server
const ruko = () => new Promise((ok) => setTimeout(ok, 150));
const client = new QueryClient();

function List() {
  const q = useQuery({ queryKey: ["l"],
    queryFn: async () => { await ruko(); return [...db]; } });
  const m = useMutation({
    mutationFn: async (x: string) => { await ruko(); db.push(x); },
    onSettled: (_d, _e, _v, _r, ctx) =>
      ctx.client.invalidateQueries({ queryKey: ["l"] }),
  });
  return (
    <>
      <ul>
        {q.data?.map((x) => <li key={x}>{x}</li>)}
        {m.isPending && <li style={{ opacity: 0.4 }}>{m.variables}</li>}
      </ul>
      <button onClick={() => m.mutate("Samosa")}>+ Samosa</button>
    </>
  );
}
export default function App() {
  return <QueryClientProvider client={client}><List /></QueryClientProvider>;
}
```
```shot
wait 250
click button
shot Halka: abhi raaste mein
wait 500
shot Pakka
```
`onSettled` se promise **lautana** zaroori hai. Tab tak mutation `isPending` rehti hai jab tak nayi list na aa jaye, isliye beech mein item gayab nahi hota.
### Q31.4
`placeholderData`: list ke cache se us order ko dhoondh kar do. Woh dikhta hai, par Query use asli nahi maanti, isliye poora data laati hai. `initialData` asli maan liya jaata hai aur `staleTime` tak naya nahi aata. List mein adhoora order ho to `initialData` galat hai.
### Q31.5
- Stock ka number: 5 second ya 0. Galat dikha to galat bikega. Bechte waqt server phir bhi jaanche.
- Desh ki list: `Infinity`, shayad hi badle.
- Chat: polling nahi, WebSocket ya SSE. Naya message aaye to cache mein daalo.
- Apna profile: 5 minute. Khud badla to `invalidate`.
### Q32.1
Orders: TanStack Query. Khuli row: `useState` (link share karna ho to URL). Theme: Context ya chhota store, `localStorage` ke saath. Search filter: URL. Music player: Zustand, kyunki har page par bajta rahe. Form ka text: form ke andar (RHF ya DOM).
### Q32.2
```ts file=cart.ts
import { create } from "zustand";
type Cart = { paise: number; kupon: string | null;
  jodo: (p: number) => void; lagao: (k: string) => void };
const KUPON: Record<string, number> = { DIWALI10: 10, PEHLA50: 50 };

export const useCart = create<Cart>()((set) => ({
  paise: 0, kupon: null,
  jodo: (p) => set((s) => ({ paise: s.paise + p })),
  lagao: (k) => set({ kupon: Object.hasOwn(KUPON, k) ? k : null }),
}));
export const dena = (s: Cart) =>
  s.paise - Math.round(s.paise * (KUPON[s.kupon ?? ""] ?? 0) / 100);
```
```ts file=cart.test.ts
import { beforeEach, expect, test } from "vitest";
import { dena, useCart } from "./cart";
beforeEach(() => useCart.setState(useCart.getInitialState(), true));

test("kupon ke baad joda, tab bhi hisaab sahi", () => {
  const { jodo, lagao } = useCart.getState();
  jodo(1000); lagao("DIWALI10"); jodo(1000);
  expect(dena(useCart.getState())).toBe(1800);
});
test("nakli kupon", () => {
  const { jodo, lagao } = useCart.getState();
  jodo(1000); lagao("FREE");
  expect(dena(useCart.getState())).toBe(1000);
});
```
```sh
npx vitest run --reporter=verbose 2>&1 | grep -E "✓|✗|×|Tests"
```
`dena` state hota to har `jodo` ke baad use bhi badalna yaad rakhna padta. Asli daam aur kupon server par dobara jaancho.
### Q32.3
```ts file=toast.ts
import { create } from "zustand";
type Toast = { id: number; text: string };
let agla = 1;
export const useToast = create<{ sab: Toast[] }>()(() => ({ sab: [] }));

export function dikhao(text: string) {
  const id = agla++;
  useToast.setState((s) => ({ sab: [...s.sab, { id, text }] }));
  setTimeout(() => useToast.setState((s) => ({
    sab: s.sab.filter((t) => t.id !== id) })), 2000);
}
```
```ts file=toast.test.ts
import { expect, test, vi } from "vitest";
import { dikhao, useToast } from "./toast";
const text = () => useToast.getState().sab.map((t) => t.text);

test("har toast apne 2 second baad jaye", () => {
  vi.useFakeTimers();
  dikhao("Save hua");
  vi.advanceTimersByTime(1500);
  dikhao("Gaya");
  expect(text()).toEqual(["Save hua", "Gaya"]);
  vi.advanceTimersByTime(500);
  expect(text()).toEqual(["Gaya"]);
  vi.advanceTimersByTime(1500);
  expect(text()).toEqual([]);
});
```
```sh
npx vitest run --reporter=verbose 2>&1 | grep -E "✓|✗|×|Tests"
```
Dikhane wala dabba `role="status"` rakhe, taaki screen reader bhi bole. Galti wala toast khud gayab mat karo.
### Q32.4
```ts file=cart.ts
import { create } from "zustand";
import { createJSONStorage, persist } from "zustand/middleware";
export const useCart = create<{ paise: number }>()(persist(
  () => ({ paise: 0 }),
  { name: "cart", version: 2,
    storage: createJSONStorage(() => localStorage),
    migrate: (purana, version) => {
      if (version >= 2) return purana as { paise: number };
      const { rs } = purana as { rs?: number };
      return { paise: Math.round((rs ?? 0) * 100) };
    } }));
```
```ts file=vitest.config.ts
import { defineConfig } from "vitest/config";
export default defineConfig({
  test: { environment: "jsdom",
          environmentOptions: { jsdom: { url: "http://localhost" } } } });
```
```ts file=cart.test.ts
import { expect, test } from "vitest";
test("purane user ka cart bacha", async () => {
  localStorage.setItem("cart",
    JSON.stringify({ state: { rs: 45.5 }, version: 1 }));
  const { useCart } = await import("./cart");
  expect(useCart.getState().paise).toBe(4550);
  expect(JSON.parse(localStorage.getItem("cart")!).version).toBe(2);
});
```
```sh
npx vitest run --reporter=verbose 2>&1 | grep -E "✓|✗|×|Tests"
```
### Q32.5
Pehle React DevTools ke Profiler se dekho: Context badalne par kaun-kaun bana aur kitna samay laga. Theme din mein ek baar badle to Context theek hai. Har akshar ya har second badle aur bahut component jaagein, tab: (1) Context ko do hisson mein baanto, (2) phir bhi dheema ho to Zustand. Bina naape mat badlo.
### Q33.1
```ts
import * as z from "zod";
const Naya = z.object({
  pass: z.string().min(8, "Kam se kam 8 akshar"),
  dobara: z.string(),
}).refine((d) => d.pass === d.dobara, {
  path: ["dobara"], message: "Dono same nahi hain" });

for (const d of [{ pass: "samosa123", dobara: "samosa124" },
                 { pass: "samosa123", dobara: "samosa123" }]) {
  const r = Naya.safeParse(d);
  console.log(r.success ? "ok"
    : r.error.issues.map((i) => `${i.path.join(".")}: ${i.message}`));
}
```
`pass` 8 akshar se chhota ho tab bhi dono galtiyan saath dikhti hain. Par koi khaana gayab ho ya number aa jaye, to `refine` chalta hi nahi, sirf type ki galti aati hai.
### Q33.2
```tsx norun
const { formState: { isDirty, isSubmitSuccessful } } = form;
useEffect(() => {
  if (!isDirty || isSubmitSuccessful) return;
  const roko = (e: BeforeUnloadEvent) => e.preventDefault();
  window.addEventListener("beforeunload", roko);
  return () => window.removeEventListener("beforeunload", roko);
}, [isDirty, isSubmitSuccessful]);
```
Kab nahi: kuch badla hi nahi, ya save ho chuka. Browser apna hi message dikhata hai, tumhara nahi. App ke andar page badalne par yeh nahi chalta, wahan router ka blocker lagta hai. Sabse achha: draft khud save karte raho.
### Q33.3
```ts
import * as z from "zod";
const Bill = z.object({
  naam: z.string().trim().min(2, "Naam kam se kam 2 akshar ka"),
  items: z.array(z.object({ cheez: z.string().min(1, "Naam likho") })),
});
type Jawab = { ok: true } | { ok: false; galti: Record<string, string> };

export async function banao(data: unknown): Promise<Jawab> {
  // Next.js mein is file ke upar "use server", aur sabse pehle login ki jaanch
  const r = Bill.safeParse(data);
  if (r.success) return { ok: true };          // yahan database
  const galti: Record<string, string> = {};
  for (const i of r.error.issues) galti[i.path.join(".")] ??= i.message;
  return { ok: false, galti };
}
console.log(await banao({ naam: "R", items: [{ cheez: "" }] }));
console.log(await banao({ naam: "Riya", items: [{ cheez: "Pen" }] }));
```
`items.0.cheez` wahi naam hai jo RHF use karta hai. Isliye client par har ek ke liye `setError(khaana, { message })` seedha lag jaata hai.
### Q33.4
```tsx norun
function Kitni({ control }: { control: Control<BillIn> }) {
  const items = useWatch({ control, name: "items" });
  const kul = items.reduce((a, i) => a + (Number(i.kitne) || 0), 0);
  return <output>Kul {kul} cheezein</output>;
}
```
`useWatch` ek chhote component ke andar hai, isliye sirf wahi dobara banta hai.
### Q33.5
`useActionState`. Do khaane, ek submit: browser ka form kaafi hai, JS bhi kam. RHF ka fayda tab: badhti-ghatti rows, kai panne, ek khaana doosre par nirbhar, likhte-likhte galti hatana, ya 10 se zyada khaane.
### Q34.1
```css file=in.css
@import "tailwindcss";
```
```html file=index.html
<!doctype html><html lang="hi-Latn"><meta charset="utf-8"><title>B</title>
<link rel="stylesheet" href="style.css"><body class="p-4">
<div id="root"></div><script type="module" src="app.js"></script></body></html>
```
```tsx
const ROOP = {
  naya: "bg-blue-100 text-blue-900",
  gaya: "bg-green-100 text-green-900",
  ruka: "bg-amber-100 text-amber-900",
};
function Badge({ haal }: { haal: keyof typeof ROOP }) {
  return <span className={
    `rounded-full px-2 py-0.5 text-sm font-medium ${ROOP[haal]}`}>
    {haal}</span>;
}
export default function App() {
  return <p className="flex gap-2">
    <Badge haal="naya" /><Badge haal="gaya" /><Badge haal="ruka" /></p>;
}
```
```sh
npx tailwindcss -i in.css -o style.css 2> log.txt && echo "bana"
```
```shot
shot Teen roop
```
### Q34.2
```css file=in.css
@import "tailwindcss" source(none);
@source "./galat.tsx";
@source "./sahi.tsx";
```
```tsx file=galat.tsx
export const A = ({ rang }: { rang: string }) =>
  <b className={`bg-${rang}-500`}>x</b>;
```
```tsx file=sahi.tsx
const BG = { red: "bg-red-500", lime: "bg-lime-500" };
export const B = ({ rang }: { rang: keyof typeof BG }) =>
  <b className={BG[rang]}>x</b>;
```
```sh
npx tailwindcss -i in.css -o out.css 2> log.txt
grep -o "^  \.bg-[a-z]*-500" out.css
```
`galat.tsx` ko `rang="blue"` do to `bg-blue-500` chahiye thi. Woh CSS mein hai hi nahi. Jo poore naam likhe the wahi bane.
### Q34.3
```tsx
import { useEffect, useState } from "react";
type Chuna = "light" | "dark" | "system";
const media = matchMedia("(prefers-color-scheme: dark)");

export default function App() {
  const [c, setC] = useState<Chuna>("system");
  useEffect(() => {
    const lagao = () => {
      document.documentElement.dataset.theme =
        c === "system" ? (media.matches ? "dark" : "light") : c;
    };
    lagao();
    if (c !== "system") return;
    media.addEventListener("change", lagao);
    return () => media.removeEventListener("change", lagao);
  }, [c]);
  return (
    <fieldset>
      <legend>Theme</legend>
      {(["light", "dark", "system"] as const).map((x) => (
        <label key={x}><input type="radio" name="t" checked={c === x}
          onChange={() => setC(x)} /> {x} </label>))}
    </fieldset>
  );
}
```
```shot
click label:nth-of-type(2)
js document.documentElement.dataset.theme
shot Dark chuna
```
`localStorage` mein **chunaav** (`system`) rakho, nateeja (`dark`) nahi.
### Q34.4
- Startup ka product, 2 log: Tailwind + shadcn/ui. Tez, aur code tumhara.
- Company ka andar wala tool, 40 form: MUI jaisi taiyaar library. Dikhne se zyada kaam zaroori.
- Purani site jisme pehle se CSS hai: CSS Modules. Ek-ek component badlo, sab ek saath nahi.
### Q34.5
1. Storybook mein har roop ki purani tasveer pakki karo (visual test). 2. Badlaav ek hi jagah: `NAAP`. 3. Tasveeron ka farak dekho, jahan jaan-boojh kar badla wahan haan. 4. Jo toota, aksar wahan `className` se zabardasti ki gayi hogi. Unhe theek karo. 5. Bada badlaav ho to naya `naap` jodo, purane ko dheere hatao, aur changelog likho.
### Q35.1
```ts
const HISSE = [["day", 86400], ["hour", 3600], ["minute", 60]] as const;

function kitnaPehle(kab: Date, abhi: Date, locale: string) {
  const s = Math.round((kab.getTime() - abhi.getTime()) / 1000);
  const f = new Intl.RelativeTimeFormat(locale, { numeric: "auto" });
  for (const [naam, itne] of HISSE)
    if (Math.abs(s) >= itne) return f.format(Math.trunc(s / itne), naam);
  return f.format(0, "second");
}
const abhi = new Date("2027-01-05T12:00:00Z");
for (const kab of ["2027-01-05T11:55:00Z", "2027-01-05T09:00:00Z",
                   "2027-01-04T10:00:00Z", "2027-01-05T11:59:50Z"])
  console.log(kitnaPehle(new Date(kab), abhi, "en"), "|",
              kitnaPehle(new Date(kab), abhi, "hi"));
```
`abhi` bahar se aata hai, isliye test aasan. Dhyan: yeh "24 ghante = kal" maanta hai. Sahi "kal" ke liye user ke zone ki tareekh milao.
### Q35.2
```ts
function paiseMein(text: string): number | null {
  const saaf = text.trim().replace(/^₹\s*/, "").replaceAll(",", "");
  const m = /^(\d{1,12})(?:\.(\d{1,2}))?$/.exec(saaf);
  if (!m) return null;
  return Number(m[1]) * 100 + Number((m[2] ?? "").padEnd(2, "0"));
}
for (const t of ["1,50,000.50", "₹ 99.5", "19.99", "abc", "10.555", ""])
  console.log(JSON.stringify(t), paiseMein(t));
```
`19.99 * 100` float mein `1998.9999999999998` hota hai. Isliye rupaye aur paise alag padhe. Germany mein `1.500,50` likhte hain, wahan yeh function nahi chalega.
### Q35.3
```ts file=shabd.test.ts
import { expect, test } from "vitest";
const en = { namaste: "Hello {naam}", kul: "Total" };
const hi = { namaste: "नमस्ते {naam}", kul: "कुल" };
const khaane = (s: string) => [...s.matchAll(/\{(\w+)\}/g)]
  .map((m) => m[1]).sort();

test("keys same", () => {
  expect(Object.keys(hi).sort()).toEqual(Object.keys(en).sort());
});
test("khaane same", () => {
  for (const k of Object.keys(en) as (keyof typeof en)[])
    expect(khaane(hi[k]), k).toEqual(khaane(en[k]));
});
test("aisi galti pakdi jaati hai", () => {
  expect(khaane("नमस्ते {nam}")).not.toEqual(khaane(en.namaste));
});
```
```sh
npx vitest run --reporter=verbose 2>&1 | grep -E "✓|✗|×|Tests"
```
Teesra test dikhata hai ki `{nam}` jaisi galti pakdi jaati hai. TypeScript ke liye `{nam}` aur `{naam}` dono sirf text hain, isliye woh nahi pakadta. Woh yeh bhi nahi pakadta ki anuvaad galat ya khaali hai.
### Q35.4
`margin-inline-start`, `text-align: start`, `inset-inline-end: 0`, `border-inline-end`. Tailwind mein `ms-4`, `text-start`, `border-e`. Teer wale icon ko bhi palatna padta hai, par play button ya logo ko nahi.
### Q35.5
Teeno. Jo dikh raha hai woh hamesha **URL** se (share, Google, cache). URL mein bhasha na ho to: login user ki profile, phir cookie, phir `Accept-Language`, phir default. User ne bhasha badli to URL badlo, cookie aur profile mein yaad rakho. IP se desh dekh kar zabardasti mat bhejo.
### Q36.1
GST ka hisaab: unit. Khaali cart par button band: component. Payment ka raasta: E2E (sandbox ke saath). Dark mode ka rang: visual, aur farak ka number unit test se (Chapter 34). `formatDate`: unit.
### Q36.2
```tsx file=O.test.tsx
import { QueryClient, QueryClientProvider, useMutation,
         useQuery } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test, vi } from "vitest";

const api = async (u: string, i?: RequestInit) => {
  const r = await fetch(u, i), d = await r.json();
  if (!r.ok) throw new Error(d.error);
  return d;
};
function Orders() {
  const q = useQuery<string[]>({ queryKey: ["o"],
                                 queryFn: () => api("/api/orders") });
  const m = useMutation({ mutationFn: (x: string) =>
    api(`/api/orders/${x}`, { method: "DELETE" }) });
  return <>{q.data?.map((x) => <button key={x}
    onClick={() => m.mutate(x)}>{x} hatao</button>)}
    {m.isError && <p role="alert">{m.error.message}</p>}</>;
}
test("409: message dikhe, item rahe", async () => {
  vi.stubGlobal("fetch", async (_u: string, i?: RequestInit) =>
    i?.method === "DELETE"
      ? Response.json({ error: "Order ja chuka" }, { status: 409 })
      : Response.json(["Chai"]));
  render(<QueryClientProvider client={new QueryClient()}><Orders />
  </QueryClientProvider>);
  await userEvent.click(await screen.findByText("Chai hatao"));
  expect((await screen.findByRole("alert")).textContent)
    .toBe("Order ja chuka");
  expect(screen.getByText("Chai hatao")).toBeTruthy();
});
```
```ts file=vitest.config.ts
import { defineConfig } from "vitest/config";
export default defineConfig({ test: { environment: "jsdom", globals: true } });
```
```sh
npx vitest run --reporter=verbose 2>&1 | grep -E "✓|✗|×|Tests"
```
### Q36.3
1. Usi test ko 50 baar chalao (`npx playwright test --repeat-each=50`), pakka karo ki flaky hai. 2. Haarne wali baar ka trace kholo: kaunsa kadam, us waqt screen par kya tha. 3. Aam wajah dhoondo: sleep, doosre test ka data, asli ghadi, random, animation, kram. 4. Wajah theek karo. Turant na ho to test ko alag karo aur ticket banao. Sirf `retries` badhana ilaaj nahi, parda hai.
### Q36.4
Ek baar login karke cookies file mein bacha lo (`storageState`), aur baaki test usi se shuru hon. Playwright mein iske liye ek "setup" project banta hai. Login ka apna ek test alag rahe. Woh file git mein mat daalo, usme session hai.
### Q36.5
Coverage batata hai line **chali**, yeh nahi ki jawab jaancha gaya. Bina `expect` ka test bhi coverage badhata hai. Aur jo code likha hi nahi (khaali list, net band) woh ginti mein aata hi nahi. Dekho bug kahan se aa rahe hain, aur har bug ke saath pehle ek laal test likho.
### Q37.1
Pehle likh do: kaun dekhega, kab wapas jayenge. **0-10 minute:** nayi version par error ki ginti, login aur payment khud karke dekho. **10-60 minute:** error wale users ka %, API ka p95, LCP/INP, aur dhande ka number (order prati minute) kal isi waqt se. **Wapas kab:** error users 1% se upar, ya orders 20% kam, ya payment toota. Pehle wapas jao (flag band ya purani version), wajah baad mein dhoondo. Yeh number apne app ke hisaab se rakho.
### Q37.2
```ts file=flag.ts
export type Niyam = { haal: "band" | "sab" }
  | { haal: "team"; log: string[] }
  | { haal: "pratishat"; n: number; log?: string[] };

function number(text: string): number {
  let h = 2166136261;
  for (const c of text) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return ((h ^ (h >>> 15)) >>> 0) % 100;
}
export function chalu(naam: string, n: Niyam | undefined, user: string) {
  switch (n?.haal) {
    case "sab": return true;
    case "team": return n.log.includes(user);
    case "pratishat":
      return !!n.log?.includes(user) || number(`${naam}:${user}`) < n.n;
    default: return false;              // band, ya flag mila hi nahi
  }
}
```
```ts file=flag.test.ts
import { expect, test } from "vitest";
import { chalu } from "./flag";
const log = Array.from({ length: 200 }, (_, i) => `u${i}`);

test("band, sab, aur anjaan flag", () => {
  expect(chalu("x", { haal: "band" }, "riya")).toBe(false);
  expect(chalu("x", { haal: "sab" }, "riya")).toBe(true);
  expect(chalu("x", undefined, "riya")).toBe(false);
});
test("team", () => {
  const n = { haal: "team", log: ["om"] } as const;
  expect(chalu("x", { ...n, log: [...n.log] }, "om")).toBe(true);
  expect(chalu("x", { ...n, log: [...n.log] }, "riya")).toBe(false);
});
test("0% = koi nahi, 100% = sab, team phir bhi", () => {
  const p = (n: number) => ({ haal: "pratishat" as const, n, log: ["om"] });
  expect(log.some((u) => chalu("x", p(0), u))).toBe(false);
  expect(log.every((u) => chalu("x", p(100), u))).toBe(true);
  expect(chalu("x", p(0), "om")).toBe(true);
});
```
```sh
npx vitest run --reporter=verbose 2>&1 | grep -E "✓|✗|×|Tests"
```
Anjaan flag = band. Flag service gir jaye to app purane raaste par chale.
### Q37.3
1. **Kam kaam karo:** 5000 rows hain to sirf dikhne wali banao (virtualization), ya server se 20 lao. 2. **Input ko pehle:** `useDeferredValue` ya `startTransition` se list peeche bane, akshar turant dikhe (Chapter 16). 3. **Bhaari hisaab hatao:** Web Worker mein ya server par. Pehle Profiler se dekho samay kahan ja raha hai. Debounce request bachata hai, par bhaari render ko halka nahi karta.
### Q37.4
```ts
type Ghatnayein = {
  cart_khola: { kitne: number };
  order_bana: { paise: number; tareeka: "upi" | "cash" };
};
const line: string[] = [];
function ghatna<K extends keyof Ghatnayein>(naam: K, d: Ghatnayein[K]) {
  line.push(JSON.stringify({ naam, ...d }));
}
ghatna("order_bana", { paise: 4550, tareeka: "upi" });
console.log(line[0]);
```
```ts fail
type Ghatnayein = { cart_khola: { kitne: number } };
declare function ghatna<K extends keyof Ghatnayein>(
  naam: K, d: Ghatnayein[K]): void;
ghatna("cart_khola", { kitne: 2, phone: "9811111111" });
```
Phone galti se bhi nahi ja sakta. Server par bhi wahi list jaancho.
### Q37.5
1. `npm` ka cache on. 2. Lint, types, test alag job mein, ek saath. 3. E2E ko hisson mein baanto (`--shard=1/4`). 4. PR par sirf Chromium, baaki browser raat ko. 5. Purane push ki job radd (`concurrency`). Aur: dheeme 5 test dhoondo, aksar unhi mein aadha samay jaata hai.
### R6.1
Jo bhi cheez jawab badalti hai: panna, filter, id, bhasha, kaunsa user. `panna` bhoole to panna 2 par bhi panna 1 dikhega. User bhoole to logout ke baad doosre ko purane ka data dikh sakta hai. Isliye logout par `client.clear()` bhi.
### R6.2
Chalti request roko, purane ki photo lo, turant naya dikhao, galti par photo wapas, aakhir mein invalidate karke sach lao.
### R6.3
Pehla poora store leta hai: kuch bhi badle, component dobara bane. Doosra sirf `khula` badalne par.
### R6.4
Browser ka code user ke haath mein hai. Koi seedha API par kuch bhi bhej sakta hai. Browser ki jaanch suvidha hai, server ki jaanch suraksha.
### R6.5
Tailwind files ko text ki tarah padh kar poore class naam dhoondta hai. Code chalata nahi, isliye juda hua naam use dikhta hi nahi aur CSS nahi banti.
### R6.6
Paisa: paise mein poora number, dikhate waqt `Intl.NumberFormat`. Samay: UTC mein rakho, user ke zone mein dikhao. Text: dictionary mein, poora vaakya, plural `Intl.PluralRules` se.
### R6.7
Dheeme, mehnge, aur zyada jagah se toot sakte hain (net, browser, data). Haarein to wajah dhoondhna lamba. Isliye sirf paise wale raaste, baaki neeche ke star par.
### R6.8
Feature flag: `number("naya-cart:" + user) < 5`. Code dono raaste ka live. Error aur orders dono samooh ke alag dekho. Gadbad par flag 0, deploy ki zaroorat nahi.
### P6
```js file=server.mjs
const naam = ["Riya", "Om", "Zoya", "Kabir", "Isha", "Dev", "Meera"];
const orders = Array.from({ length: 23 }, (_, i) => ({
  id: 23 - i, grahak: naam[i % 7], paise: 4550 + i * 1000,
  haal: i % 3 === 2 ? "bheja" : "naya",
  kab: new Date(Date.UTC(2027, 0, 5, 12 - i * 3)).toISOString() }));
const ATKA = 20;                       // is order ko server mana karega

export default async function (req, res) {
  const u = new URL(req.url, "http://x");
  if (!u.pathname.startsWith("/api/")) return false;
  await new Promise((ok) => setTimeout(ok, 60));
  const bolo = (d, code = 200) => {
    res.writeHead(code, { "content-type": "application/json" });
    res.end(JSON.stringify(d));
    return true;
  };
  let body = {};
  if (req.method === "POST") {
    let t = "";
    for await (const x of req) t += x;
    try { body = JSON.parse(t); } catch { return bolo({ error: "json" }, 400); }
  }
  if (u.pathname === "/api/ginti") return bolo({
    naya: orders.filter((o) => o.haal === "naya").length,
    bheja: orders.filter((o) => o.haal === "bheja").length,
    paise: orders.reduce((a, o) => a + o.paise, 0) });
  if (u.pathname === "/api/orders/bhejo") {
    if (!Array.isArray(body.ids)) return bolo({ error: "ids do" }, 400);
    const mana = [];
    for (const o of orders.filter((o) => body.ids.includes(o.id)))
      if (o.id === ATKA) mana.push(o.id); else o.haal = "bheja";
    return bolo({ mana });
  }
  if (req.method === "POST") {
    const { grahak, items } = body;    // asli server par: wahi Zod schema
    if (typeof grahak !== "string" || !Array.isArray(items) || !items.length)
      return bolo({ error: "galat order" }, 400);
    const o = { id: orders.length + 1, grahak, haal: "naya",
      paise: items.reduce((a, i) => a + i.kitne * i.daam, 0),
      kab: "2027-01-05T13:00:00.000Z" };
    orders.unshift(o);
    return bolo(o, 201);
  }
  const haal = u.searchParams.get("haal"), q = u.searchParams.get("q") ?? "";
  const se = Number(u.searchParams.get("se")) || 0;
  const mile = orders.filter((o) => (!haal || o.haal === haal)
    && o.grahak.toLowerCase().includes(q.toLowerCase()));
  return bolo({ rows: mile.slice(se, se + 5), kul: mile.length });
}
```
```ts file=schema.ts
import * as z from "zod";
export const HAAL = ["naya", "bheja"] as const;
export const Order = z.object({ id: z.number(), grahak: z.string(),
  paise: z.int(), haal: z.enum(HAAL), kab: z.iso.datetime() });
export const Panna = z.object({ rows: z.array(Order), kul: z.int() });
export const Ginti = z.object({ naya: z.int(), bheja: z.int(),
                                paise: z.int() });
export type Panna = z.infer<typeof Panna>;

/** Galti ka message = dictionary ki chaabi. */
export const Naya = z.object({
  grahak: z.string().trim().min(2, "naamChhota"),
  items: z.array(z.object({
    cheez: z.string().trim().min(1, "zaroori"),
    kitne: z.string().regex(/^[1-9]\d?$/, "ginti").transform(Number),
    daam: z.string().regex(/^\d{1,7}(\.\d{1,2})?$/, "daamGalat")
      .transform((s) => Math.round(Number(s) * 100)),
  })).min(1, "zaroori"),
});
export type NayaIn = z.input<typeof Naya>;
export type NayaOut = z.output<typeof Naya>;
```
```ts file=api.ts
import { keepPreviousData, queryOptions } from "@tanstack/react-query";
import * as z from "zod";
import { Ginti, type NayaOut, Order, Panna } from "./schema";

async function lao<T>(shakl: z.ZodType<T>, url: string, init?: RequestInit) {
  const r = await fetch(url, init);
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return shakl.parse(await r.json());
}
const post = (d: unknown): RequestInit => ({ method: "POST",
  headers: { "content-type": "application/json" }, body: JSON.stringify(d) });

export type Filter = { haal: string; q: string; se: number };
export const ordersQuery = (f: Filter) => queryOptions({
  queryKey: ["orders", "list", f],
  queryFn: ({ signal }) => lao(Panna, "/api/orders?" + new URLSearchParams(
    { haal: f.haal, q: f.q, se: String(f.se) }), { signal }),
  staleTime: 10_000, placeholderData: keepPreviousData });
export const gintiQuery = queryOptions({ queryKey: ["orders", "ginti"],
  queryFn: ({ signal }) => lao(Ginti, "/api/ginti", { signal }) });
export const bhejo = (ids: number[]) => lao(
  z.object({ mana: z.array(z.number()) }), "/api/orders/bhejo", post({ ids }));
export const banao = (d: NayaOut) => lao(Order, "/api/orders", post(d));
```
```ts file=shabd.ts
import { usePasand } from "./pasand";
const en = {
  orders: "Orders", naya: "New", bheja: "Sent", sab: "All", kul: "Sales",
  khojo: "Search customer", khojBtn: "Search", grahak: "Customer",
  daam: "Price", haal: "Status", kab: "When", bhejo: "Send",
  chune: { one: "{n} selected", other: "{n} selected" },
  mile: { one: "{n} order", other: "{n} orders" },
  pichhla: "Previous", agla: "Next", nayaOrder: "New order",
  wapas: "Back to orders", cheez: "Item", kitne: "Qty", jodo: "Add item",
  hatao: "Remove", save: "Save", theme: "Dark / light", bhasha: "हिन्दी",
  chuno: "Select order {n}", mana: "Server refused order {n}",
  toota: "Could not load. Try again.", dobara: "Retry", khaali: "Nothing here",
  naamChhota: "At least 2 letters", zaroori: "Required",
  ginti: "1 to 99", daamGalat: "Like 99.50",
};
const hi: typeof en = {
  orders: "ऑर्डर", naya: "नया", bheja: "भेजा", sab: "सब", kul: "बिक्री",
  khojo: "ग्राहक खोजो", khojBtn: "खोजो", grahak: "ग्राहक",
  daam: "दाम", haal: "हाल", kab: "कब", bhejo: "भेजो",
  chune: { one: "{n} चुना", other: "{n} चुने" },
  mile: { one: "{n} ऑर्डर", other: "{n} ऑर्डर" },
  pichhla: "पिछला", agla: "अगला", nayaOrder: "नया ऑर्डर",
  wapas: "ऑर्डर पर वापस", cheez: "चीज़", kitne: "कितने", jodo: "चीज़ जोड़ो",
  hatao: "हटाओ", save: "सेव करो", theme: "गहरा / हल्का", bhasha: "English",
  chuno: "ऑर्डर {n} चुनो", mana: "सर्वर ने ऑर्डर {n} को मना किया",
  toota: "नहीं आया। फिर कोशिश करो।", dobara: "फिर से", khaali: "कुछ नहीं मिला",
  naamChhota: "कम से कम 2 अक्षर", zaroori: "ज़रूरी है",
  ginti: "1 से 99", daamGalat: "जैसे 99.50",
};
type Shabd = typeof en;
type Seedha = { [K in keyof Shabd]: Shabd[K] extends string ? K : never
  }[keyof Shabd];

export function useShabd() {
  const b = usePasand((s) => s.bhasha), s = { en, hi }[b], loc = `${b}-IN`;
  const paisa = new Intl.NumberFormat(loc,
    { style: "currency", currency: "INR" });
  const din = new Intl.DateTimeFormat(loc, { dateStyle: "medium",
    timeStyle: "short", timeZone: "Asia/Kolkata" });
  const bharo = (x: string, n: number | string) => x.replace("{n}", String(n));
  return {
    t: (k: Seedha, n: number | string = "") => bharo(s[k], n),
    ginti: (k: "chune" | "mile", n: number) => bharo(
      s[k][new Intl.PluralRules(b).select(n) === "one" ? "one" : "other"], n),
    galti: (k?: string) => k && Object.hasOwn(s, k)
      ? String(s[k as Seedha]) : k,
    paisa: (p: number) => paisa.format(p / 100),
    din: (iso: string) => din.format(new Date(iso)),
  };
}
```
```ts file=pasand.ts
import { create } from "zustand";
import { createJSONStorage, persist } from "zustand/middleware";
type Pasand = {
  bhasha: "en" | "hi"; theme: "light" | "dark"; chune: number[];
  bhashaBadlo: () => void; themeBadlo: () => void;
  chuno: (id: number) => void; saaf: () => void;
};
export const usePasand = create<Pasand>()(persist((set) => ({
  bhasha: "en", theme: "light", chune: [],
  bhashaBadlo: () => set((s) => ({ bhasha: s.bhasha === "en" ? "hi" : "en" })),
  themeBadlo: () => set((s) => (
    { theme: s.theme === "dark" ? "light" : "dark" })),
  chuno: (id) => set((s) => ({ chune: s.chune.includes(id)
    ? s.chune.filter((x) => x !== id) : [...s.chune, id] })),
  saaf: () => set({ chune: [] }),
}), { name: "pasand", version: 1, storage: createJSONStorage(
        () => localStorage),
      partialize: ({ bhasha, theme }) => ({ bhasha, theme }) }));
```
```css file=src.css
@import "tailwindcss";
:root { --surface: #fff; --ink: #1f2937; --kinara: #d1d5db; --main: #1d4ed8;
  --main-ink: #fff; --khatra: #b91c1c; color-scheme: light; }
[data-theme=dark] { --surface: #111827; --ink: #f3f4f6; --kinara: #374151;
  --main: #93c5fd; --main-ink: #111827; --khatra: #fca5a5;
  color-scheme: dark; }
@theme inline {
  --color-surface: var(--surface); --color-ink: var(--ink);
  --color-kinara: var(--kinara); --color-main: var(--main);
  --color-main-ink: var(--main-ink); --color-khatra: var(--khatra);
}
```
```html file=index.html
<!doctype html>
<html lang="en">
<meta charset="utf-8"><title>Dashboard</title>
<meta name="viewport" content="width=device-width">
<link rel="stylesheet" href="/style.css">
<script>
  try {
    const { state } = JSON.parse(localStorage.getItem("pasand"));
    document.documentElement.dataset.theme = state.theme;
  } catch { /* pehli baar: light */ }
</script>
<body class="bg-surface text-ink p-4">
<div id="root"></div>
<script type="module" src="/app.js"></script>
</body>
</html>
```
```tsx file=ui.tsx
import { useId } from "react";
const ROOP = {
  main: "bg-main text-main-ink border-main",
  halka: "border-kinara hover:bg-ink/10 aria-pressed:border-main",
};
export function Button({ roop = "halka", ...p }:
  React.ComponentProps<"button"> & { roop?: keyof typeof ROOP }) {
  return <button type="button" {...p} className={
    `rounded-lg border px-3 py-1 text-sm font-medium disabled:opacity-50
     focus-visible:outline-2 outline-offset-2 outline-main ${ROOP[roop]}`} />;
}
export function Field({ label, galti, ...p }: React.ComponentProps<"input">
  & { label: string; galti?: string | undefined }) {
  const id = useId();
  return (
    <div className="flex-1">
      <label htmlFor={id} className="block text-sm">{label}</label>
      <input id={id} aria-invalid={!!galti}
        aria-describedby={galti ? `${id}-e` : undefined} {...p}
        className="w-full rounded border border-kinara px-2 py-1" />
      {galti && <p id={`${id}-e`} role="alert"
        className="text-sm text-khatra">{galti}</p>}
    </div>
  );
}
```
```tsx file=Orders.tsx
import { useMutation, useQuery } from "@tanstack/react-query";
import { useSearchParams } from "react-router";
import { bhejo, gintiQuery, ordersQuery } from "./api";
import { usePasand } from "./pasand";
import { HAAL, type Panna } from "./schema";
import { useShabd } from "./shabd";
import { Button } from "./ui";

export function Dabbe() {
  const { t, paisa } = useShabd();
  const { data } = useQuery(gintiQuery);
  const dabbe = [[t("naya"), data?.naya], [t("bheja"), data?.bheja],
                 [t("kul"), data && paisa(data.paise)]] as const;
  return (
    <dl className="grid grid-cols-3 gap-2">
      {dabbe.map(([naam, n]) => (
        <div key={naam} className="rounded-lg border border-kinara p-2">
          <dt className="text-sm opacity-80">{naam}</dt>
          <dd className="text-lg font-bold">{n ?? "..."}</dd>
        </div>))}
    </dl>
  );
}
export function Orders() {
  const { t, ginti, paisa, din } = useShabd();
  const [sp, setSp] = useSearchParams();
  const haal = HAAL.find((h) => h === sp.get("haal")) ?? "";
  const q = sp.get("q") ?? "", se = Math.max(0, Number(sp.get("se")) || 0);
  const list = useQuery(ordersQuery({ haal, q, se }));
  const chune = usePasand((s) => s.chune);
  const chuno = usePasand((s) => s.chuno);
  const saaf = usePasand((s) => s.saaf);

  const jao = (naya: Record<string, string>) => {
    saaf(); m.reset();                    // purana message bhi hatao
    setSp(Object.entries({ haal, q, ...naya }).filter(([, v]) => v));
  };
  const m = useMutation({
    mutationFn: bhejo,
    onMutate: async (ids, { client }) => {
      const queryKey = ["orders", "list"];
      await client.cancelQueries({ queryKey });
      const pehle = client.getQueriesData<Panna>({ queryKey });
      client.setQueriesData<Panna>({ queryKey }, (d) => d && { ...d,
        rows: d.rows.map((o) => ids.includes(o.id)
          ? { ...o, haal: "bheja" as const } : o) });
      saaf();
      return { pehle };
    },
    onError: (_e, _ids, r, { client }) =>
      r?.pehle.forEach(([k, d]) => client.setQueryData(k, d)),
    onSettled: (_d, _e, _ids, _r, { client }) =>
      client.invalidateQueries({ queryKey: ["orders"] }),
  });
  return (
    <>
      <div className="my-3 flex flex-wrap items-center gap-2">
        {["", ...HAAL].map((h) => (
          <Button key={h} aria-pressed={h === haal}
            onClick={() => jao({ haal: h })}>
            {t((h || "sab") as "sab" | "naya" | "bheja")}</Button>))}
        <form key={q} className="flex gap-2" role="search" onSubmit={(e) => {
          e.preventDefault();
          jao({ q: String(new FormData(e.currentTarget).get("q")).trim() });
        }}>
          <input name="q" defaultValue={q} aria-label={t("khojo")} size={12}
            placeholder={t("khojo")}
            className="rounded border border-kinara px-2 py-1 text-sm" />
          <Button type="submit">{t("khojBtn")}</Button>
        </form>
      </div>
      {list.isError && <p role="alert">{t("toota")}{" "}
        <Button onClick={() => list.refetch()}>{t("dobara")}</Button></p>}
      {list.data?.rows.length === 0 && <p>{t("khaali")}</p>}
      {!!list.data?.rows.length && (
        <table className={`w-full text-left text-sm ${
          list.isPlaceholderData ? "opacity-50" : ""}`}>
          <thead><tr><td /><th>#</th><th>{t("grahak")}</th><th>{t("daam")}</th>
            <th>{t("haal")}</th><th className="hidden md:table-cell">
              {t("kab")}</th></tr></thead>
          <tbody>
            {list.data.rows.map((o) => (
              <tr key={o.id} className="border-t border-kinara">
                <td className="py-1"><input type="checkbox"
                  aria-label={t("chuno", o.id)} disabled={o.haal !== "naya"}
                  checked={chune.includes(o.id)}
                  onChange={() => chuno(o.id)} /></td>
                <td>{o.id}</td><td>{o.grahak}</td>
                <td>{paisa(o.paise)}</td>
                <td>{t(o.haal)}</td>
                <td className="hidden md:table-cell">{din(o.kab)}</td>
              </tr>))}
          </tbody>
        </table>)}
      <div className="mt-3 flex flex-wrap items-center gap-2">
        <Button disabled={se === 0}
          onClick={() => jao({ se: se > 5 ? String(se - 5) : "" })}>
          {t("pichhla")}</Button>
        <Button disabled={se + 5 >= (list.data?.kul ?? 0)}
          onClick={() => jao({ se: String(se + 5) })}>{t("agla")}</Button>
        <span>{ginti("mile", list.data?.kul ?? 0)}</span>
        {chune.length > 0 && <Button roop="main"
          onClick={() => m.mutate(chune)}>
          {t("bhejo")} ({ginti("chune", chune.length)})</Button>}
      </div>
      <p role="status" className="text-khatra">
        {m.isError ? t("toota")
          : m.data?.mana.map((id) => t("mana", id)).join(", ")}</p>
    </>
  );
}
```
```tsx file=NayaOrder.tsx
import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation } from "@tanstack/react-query";
import { useFieldArray, useForm } from "react-hook-form";
import { useNavigate } from "react-router";
import { banao } from "./api";
import { Naya, type NayaIn, type NayaOut } from "./schema";
import { useShabd } from "./shabd";
import { Button, Field } from "./ui";

const KHAALI = { cheez: "", kitne: "1", daam: "" };
export function NayaOrder() {
  const { t, galti } = useShabd();
  const jao = useNavigate();
  const { register, control, handleSubmit, formState: { errors } } =
    useForm<NayaIn, unknown, NayaOut>({ resolver: zodResolver(Naya),
      defaultValues: { grahak: "", items: [KHAALI] } });
  const { fields, append, remove } = useFieldArray({ control,
                                                     name: "items" });
  const m = useMutation({
    mutationFn: banao,
    onSuccess: async (_o, _v, _r, { client }) => {
      await client.invalidateQueries({ queryKey: ["orders"] });
      await jao("/");
    },
  });
  return (
    <form noValidate onSubmit={handleSubmit((d) => m.mutate(d))}
      className="mt-3 grid gap-3">
      <h2 className="text-lg font-bold">{t("nayaOrder")}</h2>
      <Field label={t("grahak")} galti={galti(errors.grahak?.message)}
        {...register("grahak")} />
      {fields.map((f, i) => {
        const e = errors.items?.[i];
        return (
          <div key={f.id} role="group" aria-label={`${t("cheez")} ${i + 1}`}
            className="flex items-start gap-2">
            <Field label={t("cheez")} galti={galti(e?.cheez?.message)}
              {...register(`items.${i}.cheez`)} />
            <Field label={t("kitne")} galti={galti(e?.kitne?.message)}
              inputMode="numeric" {...register(`items.${i}.kitne`)} />
            <Field label={t("daam")} galti={galti(e?.daam?.message)}
              inputMode="decimal" {...register(`items.${i}.daam`)} />
            {fields.length > 1 && <Button onClick={() => remove(i)}
              aria-label={`${t("hatao")} ${i + 1}`}>x</Button>}
          </div>);
      })}
      <div className="flex gap-2">
        <Button onClick={() => append(KHAALI)}>{t("jodo")}</Button>
        <Button type="submit" roop="main" disabled={m.isPending}>
          {t("save")}</Button>
      </div>
      {m.isError && <p role="alert">{t("toota")}</p>}
    </form>
  );
}
```
```tsx
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useEffect } from "react";
import { BrowserRouter, Link, Route, Routes } from "react-router";
import { NayaOrder } from "./NayaOrder";
import { Dabbe, Orders } from "./Orders";
import { usePasand } from "./pasand";
import { useShabd } from "./shabd";
import { Button } from "./ui";

const client = new QueryClient();
function Upar() {
  const { t } = useShabd();
  const { bhasha, theme, bhashaBadlo, themeBadlo } = usePasand();
  useEffect(() => {
    document.documentElement.lang = bhasha;
    document.documentElement.dataset.theme = theme;
  }, [bhasha, theme]);
  return (
    <header className="mb-3 flex flex-wrap items-center gap-2">
      <h1 className="mr-auto text-xl font-bold">
        <Link to="/">{t("orders")}</Link></h1>
      <Link to="/naya" className="text-main underline">{t("nayaOrder")}</Link>
      <Button onClick={bhashaBadlo}>{t("bhasha")}</Button>
      <Button onClick={themeBadlo}>{t("theme")}</Button>
    </header>
  );
}
export default function App() {
  return (
    <QueryClientProvider client={client}>
      <BrowserRouter>
        <Upar />
        <main>
          <Dabbe />
          <Routes>
            <Route path="/naya" element={<NayaOrder />} />
            <Route path="*" element={<Orders />} />
          </Routes>
        </main>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
```
```sh
npx tailwindcss -i src.css -o style.css --minify 2> log.txt && echo "css bani"
```
```shot 640
wait 200
click tbody tr:nth-child(1) input
click tbody tr:nth-child(4) input
shot Do order chune
click =Send (2 selected)
wait 300
shot 23 gaya, 20 ko server ne mana kiya
click =Sent
wait 200
type input[name=q] | riya
key Enter
wait 200
js location.search
click header button:nth-of-type(1)
click header button:nth-of-type(2)
shot Filter + khoj, Hindi, dark
```
```shot 640
wait 200
click header a[href="/naya"]
click button[type=submit]
shot Khaali form
type input[name=grahak] | Tara
type input[name="items.0.cheez"] | Chai
type input[name="items.0.kitne"] | 3
type input[name="items.0.daam"] | 19.99
click button[type=submit]
wait 400
shot Tara ka order sabse upar
```
Tests, nakli `fetch` ke saath:
```ts file=vitest.config.ts
import { defineConfig } from "vitest/config";
export default defineConfig({
  test: { environment: "jsdom", globals: true, unstubGlobals: true,
          environmentOptions: { jsdom: { url: "http://localhost" } } } });
```
```tsx file=app.test.tsx
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { beforeEach, expect, test, vi } from "vitest";
import { NayaOrder } from "./NayaOrder";
import { Orders } from "./Orders";
import { usePasand } from "./pasand";

const order = (id: number, haal = "naya") => ({ id, haal, paise: 4550,
  grahak: `G${id}`, kab: "2027-01-05T12:00:00.000Z" });
let aaye: string[], bheje: unknown[], rows: ReturnType<typeof order>[];

beforeEach(() => {
  aaye = []; bheje = []; rows = [order(1), order(2)];
  usePasand.setState(usePasand.getInitialState(), true);
  vi.stubGlobal("fetch", async (url: string, init?: RequestInit) => {
    aaye.push(url);
    if (init?.body) bheje.push(JSON.parse(String(init.body)));
    if (url.endsWith("/bhejo")) {
      rows = [order(1, "bheja"), order(2)];
      return Response.json({ mana: [2] });
    }
    return Response.json(init?.method === "POST" ? order(3)
      : { rows, kul: rows.length });
  });
});
const kholo = (ui: React.ReactNode, path = "/") => render(
  <QueryClientProvider client={new QueryClient()}>
    <MemoryRouter initialEntries={[path]}>{ui}</MemoryRouter>
  </QueryClientProvider>);

test("URL ka filter server tak, galat filter nahi", async () => {
  kholo(<Orders />, "/?haal=naya&q=ri");
  await screen.findByText("G1");
  expect(aaye[0]).toBe("/api/orders?haal=naya&q=ri&se=0");
  kholo(<Orders />, "/?haal=hack&se=-9");
  await vi.waitFor(() =>
    expect(aaye[1]).toBe("/api/orders?haal=&q=&se=0"));
});
test("aadha safal: ek gaya, ek wapas, wajah dikhi", async () => {
  kholo(<Orders />);
  await userEvent.click(await screen.findByLabelText("Select order 1"));
  await userEvent.click(screen.getByLabelText("Select order 2"));
  await userEvent.click(screen.getByRole("button", { name: /^Send/ }));
  await screen.findByText("Server refused order 2");
  expect(bheje).toEqual([{ ids: [1, 2] }]);
  const haal = (g: string) => within(
    screen.getByText(g).closest("tr")!).queryByText("Sent");
  await vi.waitFor(() => expect(haal("G2")).toBeNull());
  expect(haal("G1")).not.toBeNull();
});
test("form: galti dikhe, sahi par paise mein jaye", async () => {
  kholo(<NayaOrder />);
  const save = screen.getByRole("button", { name: "Save" });
  await userEvent.click(save);
  expect(await screen.findByText("At least 2 letters")).toBeTruthy();
  expect(bheje).toEqual([]);
  await userEvent.type(screen.getByLabelText("Customer"), "Tara");
  await userEvent.type(screen.getByLabelText("Item"), "Chai");
  await userEvent.type(screen.getByLabelText("Price"), "19.99");
  await userEvent.click(save);
  await vi.waitFor(() => expect(bheje).toEqual([{ grahak: "Tara",
    items: [{ cheez: "Chai", kitne: 1, daam: 1999 }] }]));
});
```
```sh
npx vitest run --reporter=verbose 2>&1 | grep -E "✓|✗|×|Tests"
```
CI ke liye Chapter 37 wali `ci.yml` jaisi ki taisi rakho. Playwright nahi lagaya to `e2e` job hata do.
