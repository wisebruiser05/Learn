# Part 4: Next.js

## 19. Next.js kya hai

### Kahani
React = engine. Akela engine sadak par nahi chalta: pahiye, seat, headlight chahiye. **Next.js** = poori gaadi. Routing, server, cache, photo, SEO, sab saath.

### Matlab kya hai
- Vite app: browser khaali HTML leta hai, phir JS se sab banata hai. Next: **server pe HTML ban kar** aata hai. Tez, aur Google padh sakta hai.
- **Folder = URL**. `app/page.tsx` = `/`. `app/hum/page.tsx` = `/hum`.
- `layout.tsx` = chaaron taraf ka dhaancha, page badle to bhi tika rehta hai.
- `npm run dev` = banate waqt. `npm run build` + `npm start` = asli.

```sh norun
npx create-next-app@latest meri-dukaan
```

### Code
```tsx file=app/layout.tsx
import Link from "next/link";

export const metadata = { title: "Riya ki Dukaan" };

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="hi">
      <body>
        <nav><Link href="/">Ghar</Link> | <Link href="/hum">Hum</Link></nav>
        {children}
      </body>
    </html>
  );
}
```

```tsx file=app/page.tsx
export default function Page() {
  return <h2>Dukaan khul gayi!</h2>;
}
```

```tsx file=app/hum/page.tsx
export default function Page() {
  return <h2>Hum 1990 se hain</h2>;
}
```

```next
```

```shot
shot Pehla page
click nav a:nth-of-type(2)
js location.pathname + " | " + document.title
shot Bina reload
```

### Line by line
- `○ (Static)` = build ke waqt hi HTML ban gaya. Sabse tez.
- `<Link>` dikhte hi agla page **pehle se** mangwa leta hai (prefetch).

### Galti mat karna
Purane tutorial mein `pages/` folder, `getServerSideProps` milega: woh **Pages Router** hai. Naya kaam **App Router** (`app/`). Dono mat milao. Aur `next build` ka table padhne ki aadat dalo.

### Yaad rakho
Folder = raasta, page = beech, layout = chaaron taraf.

### Practice
Q19.1 `/sampark` page aur nav mein link.
Q19.2 `/admin` ke liye alag andar ka layout.
Q19.3 `(dukaan)` jaisa bracket wala folder kya karta hai?
Q19.4 SSR, SSG, CSR: farak ek-ek line.
Q19.5 Kab Next, kab sirf Vite + React?

## 20. Server aur Client Component

### Kahani
**Rasoi** (server): yahan masala, chaaku, tijori ki chaabi. **Table** (browser): grahak yahan button dabata hai. Khana rasoi mein bane, table par sirf plate jaye. Chaabi table par kabhi nahi!

### Matlab kya hai
- `app/` mein sab **Server Component** hai: `async` ho sakta hai, database seedha, JS browser ko nahi jaati.
- `"use client"` = is file se neeche browser wala: `useState`, `onClick`, `useEffect`.
- Server → Client ko props de sakta hai (sirf saadhe data: text, number, object, Date, promise).
- Client ke andar server component? `children` se do.

### Code
```ts file=lib/db.ts
import "server-only";
export async function saaman() {
  const chaabi = "db-ka-raaz";                  // browser tak nahi jayega
  return [{ id: 1, naam: "Pen", rs: 10 }, { id: 2, naam: "Bag", rs: 500 }]
    .filter(() => chaabi.length > 0);
}
```

```tsx file=app/cart.tsx
"use client";
import { useState } from "react";

export function Cart({ naam }: { naam: string }) {
  const [n, setN] = useState(0);
  return <button onClick={() => setN(n + 1)}>{naam} cart mein: {n}</button>;
}
```

```tsx file=app/page.tsx
import { saaman } from "@/lib/db";
import { Cart } from "./cart";

export default async function Page() {
  console.log("yeh server par chhapa");
  const sab = await saaman();
  return sab.map((s) => (
    <p key={s.id}>{s.naam}: {s.rs} <Cart naam={s.naam} /></p>
  ));
}
```

```shot
click p:nth-of-type(1) button
shot Server ka data, client ka button
```

```tsx file=app/page.tsx
import { useState } from "react";
export default function Page() {
  const [n] = useState(0);
  return <p>{n}</p>;
}
```

```next fail
```

### Line by line
- `server-only` = galti se client mein import kiya to **build fail**. Suraksha!
- `console.log` kahan gaya? `npm run build` ke terminal mein: page pehle hi ban gaya tha. Browser ke console mein kuch nahi.
- `Cart` chhota hai, isliye sirf woh JS browser gaya.
- `@/` = project ka root.

### Galti mat karna
Poore page par `"use client"` mat lagao, sabse **chhote** button par lagao. Aur client ko poora user object mat bhejo: `password_hash` bhi HTML mein chala jayega! Sirf zaroori khaane.

### Yaad rakho
Rasoi mein banao, table par chhota button.

### Practice
Q20.1 In mein kaun client: like button, footer, blog ka text, search box, chart jo hover par hile?
Q20.2 Client `Tabs` ke andar server component `children` se.
Q20.3 `Date.now()` render mein likha to "hydration mismatch". Kyun?
Q20.4 `NEXT_PUBLIC_` kya karta hai?
Q20.5 Client component server par bhi chalta hai? Kab?

## 21. Dynamic raaste

### Kahani
Har film ke liye alag page file? 1000 film = 1000 file? Nahi, ek hi **saancha**: `[id]`.

### Matlab kya hai
- `app/film/[id]/page.tsx` → `params` ek **promise** hai: `const { id } = await params`.
- `searchParams` (`?q=`) bhi promise.
- `generateStaticParams` = "yeh id pehle se bana do".
- `notFound()` → `not-found.tsx`. `redirect("/x")`.
- `[...sab]` = kitne bhi tukde.

### Code
```ts file=lib/film.ts
export const FILM = [{ id: "1", naam: "Lagaan" }, { id: "2", naam: "Dangal" }];
```

```tsx file=app/film/[id]/page.tsx
import { notFound } from "next/navigation";
import { FILM } from "@/lib/film";

export function generateStaticParams() {
  return FILM.map(({ id }) => ({ id }));
}
export async function generateMetadata({ params }: PageProps<"/film/[id]">) {
  const { id } = await params;
  return { title: FILM.find((f) => f.id === id)?.naam ?? "Nahi mili" };
}
export default async function Page({ params }: PageProps<"/film/[id]">) {
  const { id } = await params;
  const f = FILM.find((x) => x.id === id);
  if (!f) notFound();
  return <h2>{f.naam}</h2>;
}
```

```tsx file=app/not-found.tsx
export default function NotFound() {
  return <h2>Rasta bhatak gaye!</h2>;
}
```

```tsx file=app/page.tsx
import { Suspense } from "react";
import Link from "next/link";
import { FILM } from "@/lib/film";

async function List({ sp }: { sp: PageProps<"/">["searchParams"] }) {
  const q = String((await sp).q ?? "").toLowerCase();
  return FILM.filter((f) => f.naam.toLowerCase().includes(q)).map((f) => (
    <p key={f.id}><Link href={`/film/${f.id}`}>{f.naam}</Link></p>
  ));
}
export default function Page({ searchParams }: PageProps<"/">) {
  return (
    <>
      <form><input name="q" aria-label="Dhoondho" /><button>Go</button></form>
      <Suspense fallback={<p>...</p>}><List sp={searchParams} /></Suspense>
    </>
  );
}
```

```next
```

```shot
type input | dan
click button
js location.search
shot Search server par hua
click p a
js document.title
open /film/99
shot Nahi mili
```

### Line by line
- `PageProps<"/film/[id]">` = Next khud banaya type. `id` ki spelling galat to laal.
- `○ /film/1`, `/film/2` = `generateStaticParams` ne pehle se bana diye. Baaki id maangne par (`◐`).
- `<form>` bina JS ke bhi chalta hai: URL mein `?q=` aa jata hai.

### Galti mat karna
`params.id` seedha (bina `await`) purana tareeka hai, ab nahi chalta. Aur URL ki id par bharosa mat karo, `notFound` sambhalo.

### Yaad rakho
`[id]` = saancha. params = promise.

### Practice
Q21.1 `/blog/[slug]` 2 post ke saath.
Q21.2 `/docs/[...raasta]` jo raasta dikhaye.
Q21.3 `useRouter`, `usePathname`, `useSearchParams` kis component mein?
Q21.4 Purana URL `/movie/1` → `/film/1` hamesha ke liye.
Q21.5 Khule page ka link mota (active).

## 22. Data aur Streaming

### Kahani
Thali aane mein der: poori thali ka intezaar, ya **roti pehle, sabzi garam aate hi**? Streaming = jo taiyaar hai woh pehle.

### Matlab kya hai
- Server component mein seedha `await db.query(...)`. API banane ki zaroorat nahi.
- `<Suspense fallback>` = dheeme hisse ki jagah pehle "aa raha hai", phir asli.
- `loading.tsx` = poore page ka fallback.
- Do request **saath**: `Promise.all`, ya do alag Suspense.
- `cache(fn)` (React) = ek hi render mein do baar maanga to ek hi baar chale.

### Code
```tsx file=app/page.tsx
import { Suspense } from "react";
import { connection } from "next/server";
import { setTimeout as ruko } from "node:timers/promises";

async function Hissa({ naam, ms }: { naam: string; ms: number }) {
  await connection();                       // har request par taaza
  await ruko(ms);
  return <p>{naam} aa gaya</p>;
}
export default function Page() {
  return (
    <>
      <h2>Thali</h2>
      <Suspense fallback={<p>Roti ban rahi...</p>}>
        <Hissa naam="Roti" ms={50} />
      </Suspense>
      <Suspense fallback={<p>Sabzi pak rahi...</p>}>
        <Hissa naam="Sabzi" ms={400} />
      </Suspense>
    </>
  );
}
```

Tukde kab aaye, khud naapo:

```ts file=app/naap/route.ts
export async function GET(req: Request) {
  const r = await fetch(new URL("/", req.url));
  const kab: Record<string, string> = {}, t = performance.now();
  for await (const tukda of r.body!.pipeThrough(new TextDecoderStream())) {
    const html = tukda.replaceAll("<!-- -->", "");
    for (const x of ["Sabzi pak rahi", "Roti aa gaya", "Sabzi aa gaya"])
      if (html.includes(x))
        kab[x] ??= `${((performance.now() - t) / 1000).toFixed(1)} second`;
  }
  return Response.json(kab);
}
```

```try
GET /naap
```

```shot
wait 500
shot Sab aa gaya
```

### Line by line
- Page ka dhaancha turant, Roti jaldi, Sabzi baad mein. Ek hi request!
- `connection()` = "yeh build ke waqt mat banao".

### Galti mat karna
**Waterfall:** `const a = await x(); const b = await y();` jab b ko a nahi chahiye. 1 + 1 = 2 second. `Promise.all` se 1. Aur apne hi server ke `/api` ko server component se `fetch` mat karo, function seedha bulao.

### Yaad rakho
Jo taiyaar, woh pehle.

### Practice
Q22.1 Waterfall ko `Promise.all` se theek karo, waqt naapo.
Q22.2 `loading.tsx` lagao.
Q22.3 Promise server se client ko do, client `use` kare.
Q22.4 Fallback asli ke naap ka kyun ho? (CLS)
Q22.5 PostgreSQL se list dikhao.

## 23. Cache

### Kahani
Har grahak ke liye naya aata? Nahi: subah **gundh kar rakh lo**. Par kal ka aata mat khilao. Kitni der rakhein, kab phenkein: yahi cache.

### Matlab kya hai
- `cacheComponents: true` (naye app mein pehle se): **kuch bhi khud cache nahi**, tum bolo.
- `"use cache"` function/component ke andar = jawab yaad rakho. Arguments = chaabi.
- `cacheLife("hours")` = kitni der. `cacheTag("saaman")` = naam ki parchi.
- Badla? Server Action mein `updateTag("saaman")` = turant. `revalidateTag("saaman", "max")` = purana dikhao, peeche naya lao.
- Cookies/`searchParams` wala hissa: `<Suspense>` ke andar.

### Code
```tsx file=app/page.tsx
import { Suspense } from "react";
import { cacheLife, cacheTag, updateTag } from "next/cache";
import { connection } from "next/server";

const g = globalThis as { taaza?: number };

async function mehnga() {
  "use cache";
  cacheLife("hours");
  cacheTag("daam");
  return `Daam list no. ${100 + Math.floor(Math.random() * 900)}`;
}
async function Taaza() {
  await connection();
  g.taaza = (g.taaza ?? 0) + 1;
  return <p>Har baar naya: {g.taaza}</p>;
}
export default async function Page() {
  async function badlo() {
    "use server";
    updateTag("daam");
  }
  return (
    <>
      <p>Cache: {await mehnga()}</p>
      <Suspense fallback={<p>...</p>}><Taaza /></Suspense>
      <form action={badlo}><button>Daam badle</button></form>
    </>
  );
}
```

```next
```

```shot
open /
open /
wait 200
shot Teen baar khola
click button
wait 200
shot updateTag ke baad
```

### Line by line
- `◐` = **Partial Prerender**: aadha page (daam) pehle se bana, aadha (taaza) har request par. Dono ek page mein!
- Teen baar khola: neeche ka badha, upar ka number wahi raha.
- `Math.random` sirf isliye, taaki dikhe ki function sach mein dobara chala. Button ke baad naya number.

### Galti mat karna
Kisi ek user ka data (`"use cache"` mein bina user id ke) cache kiya to **doosre ko dikh jayega**. User id argument mein do, ya cache mat karo. Purane tutorials mein `export const revalidate = 60` aur `fetch(..., { next: { revalidate } })` milega: woh pichhla model hai.

### Yaad rakho
Bolo "use cache", bolo kitni der, badla to tag.

### Practice
Q23.1 Alag argument par alag cache: `daam("pen")`, `daam("bag")`.
Q23.2 `updateTag` aur `revalidateTag`: kab kaun?
Q23.3 In mein kya cache karoge: product list, cart, blog, bank balance?
Q23.4 `"use cache"` ke andar `cookies()` kyun nahi?
Q23.5 `cacheLife` ka apna object likho: 1 minute taaza, 1 ghante tak purana chale.

## 24. Server Actions

### Kahani
Pehle: form → API banao → fetch likho → JSON → wapas. Ab: table se seedha rasoi ki **ghanti**. Button dabao, server ka function chala.

### Matlab kya hai
- `"use server"` wali file ke function = browser se bulaye ja sakte hain.
- `<form action={fn}>`: JS load na hui ho tab bhi chalta hai.
- `useActionState` = jawab, galti, pending.
- Baad mein `updateTag` / `refresh()` / `redirect`.

### Code
```ts file=lib/kaam.ts
import "server-only";
type Kaam = { id: string; text: string };
const g = globalThis as { kaam?: Kaam[] };        // asli mein: PostgreSQL
export const sab = (): Kaam[] => (g.kaam ??= []);
```

```ts file=app/actions.ts
"use server";
import { refresh } from "next/cache";
import { z } from "zod";
import { sab } from "@/lib/kaam";

const Naya = z.object({ text: z.string().trim().min(3, "3 akshar to likho") });

export async function jodo(_: string, form: FormData) {
  const r = Naya.safeParse(Object.fromEntries(form));
  if (!r.success) return r.error.issues[0]!.message;
  sab().push({ id: crypto.randomUUID(), ...r.data });
  refresh();
  return "";
}
export async function hatao(form: FormData) {
  const i = sab().findIndex((k) => k.id === form.get("id"));
  if (i >= 0) sab().splice(i, 1);
  refresh();
}
```

```tsx file=app/form.tsx
"use client";
import { useActionState } from "react";
import { jodo } from "./actions";

export function Form() {
  const [galti, action, pending] = useActionState(jodo, "");
  return (
    <form action={action}>
      <input name="text" aria-label="Kaam" />
      <button disabled={pending}>Jodo</button>
      {galti && <p role="alert">{galti}</p>}
    </form>
  );
}
```

```tsx file=app/page.tsx
import { Suspense } from "react";
import { connection } from "next/server";
import { sab } from "@/lib/kaam";
import { hatao } from "./actions";
import { Form } from "./form";

async function List() {
  await connection();
  return sab().map((k) => (
    <form key={k.id} action={hatao} className="k">
      {k.text} <button name="id" value={k.id}>x</button>
    </form>
  ));
}
export default function Page() {
  return <><Form /><Suspense fallback="..."><List /></Suspense></>;
}
```

```shot
type input | ab
click button
wait 100
shot Server ne mana kiya
type input | Homework
click button
wait 100
type input | Khelna
click button
wait 100
shot Do kaam
click .k button
wait 100
shot Ek hataya
```

### Line by line
- `fetch` ek baar bhi nahi likha.
- `refresh()` = page ka server wala hissa dobara lao.

### Galti mat karna
Server Action ek **khula darwaza** hai: koi bhi seedha POST kar sakta hai, button dikhe ya na dikhe. Har action ke andar: login jaancho, "yeh cheez isi ki hai?" jaancho, Zod se data jaancho. `hatao` mein abhi yeh nahi hai, Chapter 26 mein karenge.

### Yaad rakho
Ghanti baji, rasoi ne kaam kiya. Har ghanti par "kaun ho?".

### Practice
Q24.1 "Hua" toggle wala action.
Q24.2 Banne ke baad `/kaam/[id]` par bhejo.
Q24.3 `useOptimistic` se turant dikhao.
Q24.4 `bind` se action ko id do.
Q24.5 Server Action ya Route Handler: kab kaun?

## Revision Test 4

R4.1 Server Component mein kya nahi kar sakte?
R4.2 `○`, `◐`, `ƒ` ka matlab.
R4.3 `params` ke saath `await` kyun?
R4.4 `"use cache"` ki chaabi kisse banti hai?
R4.5 Server Action ko surakshit kaise?
R4.6 Waterfall kya hai?

## Project 4: Notes ki Website

**Goal:** Public blog + likhne wala form, PostgreSQL ke saath.

**Kaise dikhega:** `/` post list (cache), `/post/[id]` poora post, `/likho` form; naya post daalte hi list mein.

**Niyam:**

- SQL sirf `lib/` mein, `server-only`.
- List `"use cache"` + tag. Naya post → `updateTag`.
- Zod, `useActionState`, galat id par `notFound`.
- "Kitni baar padha" browser se gino, render mein nahi: Next ek page ko ek se zyada baar bana sakta hai.

**Steps:**

1. Table aur `lib/post.ts`. 2. List aur ek post.
3. Form + action. 4. Cache aur tag. 5. Views.

**Extra challenge:** Search `?q=` server par.
