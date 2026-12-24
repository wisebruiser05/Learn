### Q19.1
```tsx file=app/sampark/page.tsx
export default function Page() { return <h2>Phone karo: 12345</h2>; }
```
```shot
open /sampark
shot Naya page
```
### Q19.2
`app/admin/layout.tsx` banao. Woh bade layout ke **andar** baithega: `<html>` dobara mat likho.
### Q19.3
Folder ko group karta hai par URL mein nahi aata: `app/(dukaan)/cart/page.tsx` = `/cart`. Alag group ko alag layout.
### Q19.4
CSR: browser mein bane. SSG: build par bane. SSR: har request par server bane. Next mein ek hi page mein teeno.
### Q19.5
Next: blog, dukaan, SEO, server chahiye. Vite: login ke peeche ka dashboard, sirf frontend, backend alag.
### Q20.1
Client: like button, search box (type karte hi), chart. Server: footer, blog text.
### Q20.2
```tsx file=app/tabs.tsx
"use client";
import { useState } from "react";
export function Khul({ children }: { children: React.ReactNode }) {
  const [on, setOn] = useState(false);
  return <><button onClick={() => setOn(!on)}>Dekho</button>{on && children}</>;
}
```
```tsx file=app/page.tsx
import { Khul } from "./tabs";
async function Raaz() { return <p>Main server par bana</p>; }
export default function Page() { return <Khul><Raaz /></Khul>; }
```
```shot
click button
shot Client ke andar server
```
### Q20.3
Server par waqt 10:00:00, browser mein 10:00:01. Dono ka HTML alag, React uljha. `useEffect` ke baad dikhao, ya server se ek hi value prop mein bhejo.
### Q20.4
Us naam ki env value **browser ke JS mein chhap** jaati hai. API key par kabhi mat lagao!
### Q20.5
Haan: pehla HTML banane ke liye server par bhi chalta hai (`window` wahan nahi hai). Phir browser mein "zinda" hota hai (hydration).
### Q21.1
```tsx file=app/blog/[slug]/page.tsx
import { notFound } from "next/navigation";
const POST: Record<string, string> = { chai: "Chai garam", goa: "Goa door" };
export const generateStaticParams = () =>
  Object.keys(POST).map((slug) => ({ slug }));
export default async function Page({ params }: PageProps<"/blog/[slug]">) {
  const { slug } = await params;
  if (!Object.hasOwn(POST, slug)) notFound();
  return <article>{POST[slug]}</article>;
}
```
```shot
open /blog/goa
shot Goa
```
### Q21.2
```tsx file=app/docs/[...raasta]/page.tsx
import { Suspense } from "react";
async function R({ p }: { p: PageProps<"/docs/[...raasta]">["params"] }) {
  return <p>{(await p).raasta.join(" > ")}</p>;
}
export default function Page({ params }: PageProps<"/docs/[...raasta]">) {
  return <Suspense fallback="..."><R p={params} /></Suspense>;
}
```
```shot
open /docs/react/hooks/useState
shot Teen tukde
```
### Q21.3
Sirf Client Component mein, `next/navigation` se. (`next/router` purana hai.)
### Q21.4
```ts norun
// next.config.ts
async redirects() {
  return [{ source: "/movie/:id", destination: "/film/:id", permanent: true }];
}
```
### Q21.5
```tsx norun
"use client";
const raasta = usePathname();
<Link href="/hum"
  aria-current={raasta === "/hum" ? "page" : undefined}>Hum</Link>
```
CSS: `[aria-current="page"] { font-weight: bold }`.
### Q22.1
```ts
import { setTimeout as ruko } from "node:timers/promises";
const a = () => ruko(100, "a"), b = () => ruko(100, "b");
let t = performance.now();
await a(); await b();
const ek = performance.now() - t;
t = performance.now();
await Promise.all([a(), b()]);
console.log("aadha waqt:", (performance.now() - t) < ek * 0.75);
```
### Q22.2
```tsx file=app/loading.tsx
export default function Loading() { return <p>Pak raha hai...</p>; }
```
```tsx file=app/page.tsx
import { connection } from "next/server";
import { setTimeout as ruko } from "node:timers/promises";
export default async function Page() {
  await connection();
  await ruko(100);
  return <p>Taiyaar</p>;
}
```
```try
GET /
```
HTML mein dono: pehle fallback, phir asli (browser khud badal deta hai).
### Q22.3
```tsx file=app/dikhao.tsx
"use client";
import { use } from "react";
export function Dikhao({ p }: { p: Promise<string> }) {
  return <button>{use(p)}</button>;
}
```
```tsx file=app/page.tsx
import { Suspense } from "react";
import { connection } from "next/server";
import { Dikhao } from "./dikhao";
const lao = async () => { await connection(); return "Garam khabar"; };
export default function Page() {
  return <Suspense fallback="..."><Dikhao p={lao()} /></Suspense>;
}
```
```shot
shot Promise aaya
```
`await` nahi kiya, promise hi bhej diya.
### Q22.4
Chhota fallback, bada content = page uchhalta hai, user galat button daba deta hai.
### Q22.5
Project 4 mein poora.
### Q23.1
```tsx file=app/page.tsx
import { cacheLife } from "next/cache";
const g = globalThis as { log?: string[] };
async function daam(kya: string) {
  "use cache";
  cacheLife("hours");
  (g.log ??= []).push(kya);
  return kya.length * 10;
}
export default async function Page() {
  const l = [await daam("pen"), await daam("bag"), await daam("copy"),
             await daam("pen")];
  return <p>{l.join(", ")} | chala: {g.log?.join(" ")}</p>;
}
```
```shot
shot pen do baar, chala ek baar
```
### Q23.2
User ne khud badla, turant dikhna chahiye: `updateTag`. Blog/CMS ka webhook: `revalidateTag(tag, "max")`, thodi der chalega.
### Q23.3
Product list, blog: haan. Cart, balance: nahi.
### Q23.4
Cookie har user ki alag. Cache sabka saanjha. Isliye Next build/run par rok deta hai. Value bahar nikaal kar argument mein do.
### Q23.5
`cacheLife({ stale: 60, revalidate: 60, expire: 3600 })`.
### Q24.1
```ts norun
export async function toggle(form: FormData) {
  const k = sab().find((x) => x.id === form.get("id"));
  if (k) k.hua = !k.hua;
  refresh();
}
```
### Q24.2
Action ke ant mein `redirect(`/kaam/${id}`)`. `redirect` andar se error phenkta hai, isliye `try` ke andar mat rakho.
### Q24.3
```tsx norun
const [dikhe, umeed] = useOptimistic(kaam,
  (l, t: string) => [...l, { id: "abhi", text: t }]);
<form action={async (f) => {
  umeed(String(f.get("text")));
  await jodo("", f);
}}>
```
### Q24.4
`<form action={hatao.bind(null, k.id)}>`, action: `async function hatao(id: string)`. Id phir bhi browser se aa rahi hai, jaancho.
### Q24.5
Apne hi UI ka form/button: Action. Mobile app, webhook, streaming, doosri company: Route Handler.
### R4.1
`useState`, `useEffect`, `onClick`, `window`.
### R4.2
Poora pehle se bana; aadha pehle aadha live; har request par.
### R4.3
Promise hai: page ka baaki hissa pehle ban sake.
### R4.4
Function + arguments + bahar se pakdi values.
### R4.5
Login, maalik, Zod: teeno action ke **andar**.
### R4.6
Ek ke baad ek intezaar, jab saath ho sakta tha.
### P4
```ts file=lib/post.ts
import "server-only";
import { cacheLife, cacheTag } from "next/cache";
import pg from "pg";

const g = globalThis as { pool?: pg.Pool; taiyaar?: Promise<unknown> };
const db = (g.pool ??= new pg.Pool({
  connectionString: process.env.DATABASE_URL, max: 5 }));
const taiyaar = () => (g.taiyaar ??= db.query(`
  SELECT pg_advisory_lock(7);
  CREATE TABLE IF NOT EXISTS post (id int GENERATED ALWAYS AS IDENTITY
    PRIMARY KEY, title text NOT NULL, body text NOT NULL,
    padha int NOT NULL DEFAULT 0);
  SELECT pg_advisory_unlock(7)`));          // asli mein: migration
export type Post = { id: number; title: string; body: string };

export async function posts(): Promise<Post[]> {
  "use cache";
  cacheLife("hours");
  cacheTag("post");
  await taiyaar();
  return (await db.query(
    "SELECT id, title, body FROM post ORDER BY id DESC LIMIT 50")).rows;
}
export async function dhoondho(q: string): Promise<Post[]> {
  return q ? (await posts()).filter((p) =>
    (p.title + p.body).toLowerCase().includes(q.toLowerCase())) : posts();
}
export async function ekPost(id: number): Promise<Post | undefined> {
  "use cache";
  cacheLife("hours");
  cacheTag("post");
  await taiyaar();
  return (await db.query(
    "SELECT id, title, body FROM post WHERE id = $1", [id])).rows[0];
}
export async function badhao(id: number): Promise<number> {
  return (await db.query("UPDATE post SET padha = padha + 1 WHERE id = $1 " +
    "RETURNING padha", [id])).rows[0]?.padha ?? 0;
}
export async function banao(title: string, body: string): Promise<number> {
  await taiyaar();
  return (await db.query("INSERT INTO post (title, body) VALUES ($1, $2) " +
    "RETURNING id", [title, body])).rows[0].id;
}
```
```ts file=app/actions.ts
"use server";
import { updateTag } from "next/cache";
import { redirect } from "next/navigation";
import { z } from "zod";
import { badhao, banao } from "@/lib/post";

const Naya = z.object({ title: z.string().trim().min(3, "Title chhota hai"),
                        body: z.string().trim().min(5, "Thoda aur likho") });
export async function likho(_: string, f: FormData): Promise<string> {
  const r = Naya.safeParse(Object.fromEntries(f));
  if (!r.success) return r.error.issues.map((i) => i.message).join(", ");
  await banao(r.data.title, r.data.body);
  updateTag("post");
  redirect("/");
}
export async function padha(id: number): Promise<number> {
  return badhao(z.number().int().parse(id));
}
```
```tsx file=app/likho/page.tsx
"use client";
import { useActionState } from "react";
import { likho } from "../actions";
export default function Page() {
  const [galti, action, pending] = useActionState(likho, "");
  return (
    <form action={action}>
      <p><input name="title" placeholder="Title" /></p>
      <p><textarea name="body" placeholder="Kahani" /></p>
      <button disabled={pending}>Chhapo</button>
      {galti && <p role="alert">{galti}</p>}
    </form>
  );
}
```
```tsx file=app/page.tsx
import Link from "next/link";
import { Suspense } from "react";
import { dhoondho } from "@/lib/post";
async function List({ sp }: { sp: PageProps<"/">["searchParams"] }) {
  const l = await dhoondho(String((await sp).q ?? ""));
  return l.length === 0 ? <p>Koi post nahi</p> : (
    <ul>{l.map((p) => (
      <li key={p.id}><Link href={`/post/${p.id}`}>{p.title}</Link></li>
    ))}</ul>
  );
}
export default function Page({ searchParams }: PageProps<"/">) {
  return (
    <>
      <h2>Meri kahaniyan</h2>
      <form><input name="q" aria-label="Dhoondho" /><button>Go</button></form>
      <Suspense fallback={<p>...</p>}><List sp={searchParams} /></Suspense>
      <Link href="/likho">Naya likho</Link>
    </>
  );
}
```
```tsx file=app/post/[id]/gino.tsx
"use client";
import { useEffect, useRef, useState } from "react";
import { padha } from "../../actions";
export function Gino({ id }: { id: number }) {
  const [n, setN] = useState<number | null>(null);
  const hua = useRef(false);                 // StrictMode mein bhi ek baar
  useEffect(() => {
    if (hua.current) return;
    hua.current = true;
    padha(id).then(setN, () => {});
  }, [id]);
  return <small>{n === null ? "..." : `${n} baar padha`}</small>;
}
```
```tsx file=app/post/[id]/page.tsx
import { notFound } from "next/navigation";
import { Suspense } from "react";
import { ekPost } from "@/lib/post";
import { Gino } from "./gino";
type P = PageProps<"/post/[id]">;
async function Ek({ params }: Pick<P, "params">) {
  const id = Number((await params).id);
  const p = Number.isInteger(id) && id < 2 ** 31 ? await ekPost(id) : undefined;
  if (!p) notFound();
  return (
    <article><h2>{p.title}</h2><p>{p.body}</p><Gino id={id} /></article>
  );
}
export default function Page({ params }: P) {
  return (
    <Suspense fallback={<p>Khul raha...</p>}><Ek params={params} /></Suspense>
  );
}
```
```next
```
```shot
open /likho
type input | Hi
click button
wait 150
shot Galat form
type input | Chai ki kahani
type textarea | Ek thi chai, bahut garam.
click button
wait 400
shot Turant list mein
open /post/1
wait 200
open /post/1
wait 200
shot Do baar khola
open /?q=goa
shot Search khaali
```
