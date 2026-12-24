### Q25.1
```ts file=app/api/saaman/route.ts
import type { NextRequest } from "next/server";
import { z } from "zod";
const SAB = [{ naam: "pen", rs: 10 }, { naam: "bag", rs: 500 }];
export async function GET(req: NextRequest) {
  const max = z.coerce.number().default(Infinity)
    .safeParse(req.nextUrl.searchParams.get("max") ?? undefined);
  if (!max.success)
    return Response.json({ error: "max number do" }, { status: 400 });
  return Response.json(SAB.filter((s) => s.rs <= max.data));
}
```
```tsx file=app/page.tsx
export default function Page() { return <p>API dekho</p>; }
```
```try
GET /api/saaman?max=100
GET /api/saaman?max=chai
```
### Q25.2
```ts file=app/api/hook/route.ts
import { createHmac, timingSafeEqual } from "node:crypto";
export async function POST(req: Request) {
  const kachcha = await req.text();              // pehle text, JSON baad mein
  const sahi = createHmac("sha256", "raaz").update(kachcha).digest();
  const aaya = Buffer.from(req.headers.get("x-sign") ?? "", "hex");
  if (aaya.length !== sahi.length || !timingSafeEqual(aaya, sahi))
    return new Response("nakli", { status: 401 });
  return Response.json({ mila: JSON.parse(kachcha).id });
}
```
```tsx file=app/page.tsx
export default function Page() { return <p>Hook</p>; }
```
```try
POST /api/hook {"id": 7} | x-sign: abcd
```
### Q25.3
```tsx norun
const roko = useRef<AbortController>(null);
roko.current = new AbortController();
await fetch("/api/ai", { method: "POST", body, signal: roko.current.signal });
<button type="button" onClick={() => roko.current?.abort()}>Roko</button>
```
`abort` par `fetch`/`read` `AbortError` phenkta hai, use galti ki tarah mat dikhao. Poora: Project 5.
### Q25.4
`useChat` hook, bahut saare provider ek jaise, tool calls ki streaming, message ke types. Jaldi product banana ho to lo; seekhne ke liye ek baar khud banao.
### Q25.5
Faltu network chakkar, aur build ke waqt server hai hi nahi. Function seedha bulao.
### Q26.1
```ts norun
export async function hatao(id: string) {
  const u = await user();                        // login?
  await db.query("DELETE FROM kaam WHERE id = $1 AND user_id = $2", [id, u]);
  refresh();
}
```
### Q26.2
Khatra: **open redirect**. Koi `?se=https://chor.com` bhej de. Sirf wahi maano jo `/` se shuru ho par `//` ya `/\` se nahi; ya `new URL(se, apniSite).origin === apniSite`.
### Q26.3
```ts norun
export const admin = async () => {
  const u = await user();
  if ((await roleOf(u)) !== "admin") notFound();
  return u;
};
```
Role database se lo; token mein rakha to 7 din purana ho sakta hai.
### Q26.4
1) Google par bhejo (state + PKCE). 2) User haan kare. 3) Code ke saath wapas. 4) Server code ko token se badle. 5) State aur token jaancho. 6) Apna session cookie do.
### Q26.5
Cookie mein sirf session id, asli session database mein: row hatao, turant bahar. Ya token 15 minute ka + refresh token database mein.
### Q27.1
Nahi. Usi level ke layout ka error **upar** wale `error.tsx` ko jata hai.
### Q27.2
Server: `instrumentation.ts` mein `onRequestError`. Browser: `error.tsx` ke `useEffect` mein.
### Q27.3
`app/daam/not-found.tsx` banao. Us raaste mein `notFound()` bulane par wahi dikhega.
### Q27.4
Yeh sabse bade `layout.tsx` ki **jagah** aata hai, aur `<html>` wahin tha.
### Q28.1
```tsx norun
export async function generateMetadata({ params }: PageProps<"/film/[id]">) {
  const f = await ekFilm((await params).id);
  return { title: f?.naam ?? "Nahi mili", description: f?.kahani };
}
```
### Q28.2
```ts file=app/robots.ts
import type { MetadataRoute } from "next";
export default function robots(): MetadataRoute.Robots {
  return { rules: { userAgent: "*", allow: "/", disallow: "/admin" },
           sitemap: "https://meri-site.in/sitemap.xml" };
}
```
```tsx file=app/page.tsx
export default function Page() { return <p>x</p>; }
```
```try
GET /robots.txt
```
Yeh sirf vinati hai, taala nahi. `/admin` par login zaroori.
### Q28.3
Bade layout mein: `title: { template: "%s | Meri Site", default: "Meri Site" }`.
### Q28.4
Share wali photo code se banata hai (`ImageResponse`): har film ka apna poster naam ke saath.
### Q28.5
Aam sudhaar: badi photo (`sizes`), bina `alt`, faltu JS (`"use client"` neeche lao), rang ka farak kam.
### Q29.1
```ts file=vitest.config.ts
import { defineConfig } from "vitest/config";
export default defineConfig({ test: {
  alias: {
    "server-only": new URL("./khaali.ts", import.meta.url).pathname } } });
```
```ts file=khaali.ts
export {};
```
```ts file=daam.ts
import "server-only";
export const gst = (rs: number) => Math.round(rs * 118) / 100;
```
```ts file=daam.test.ts
import { expect, test } from "vitest";
import { gst } from "./daam";
test("gst", () => expect(gst(100)).toBe(118));
```
```sh
npx vitest run 2>&1 | grep Tests
```
`server-only` Next ke bahar jaan-boojh kar error deta hai, isliye test mein khaali file se badla.
### Q29.2
`.env`: sabke liye. `.env.local`: sirf mera computer, git mein nahi, baaki se jeet-ta hai. `.env.production`: sirf `build`/`start` par.
### Q29.3
Next ka bundle analyzer (`npx next experimental-analyze`, ya `@next/bundle-analyzer`). Aksar: date library, chart, poora icon pack.
### Q29.4
```tsx norun
"use client";
const Chart = dynamic(() => import("./chart"),
  { ssr: false, loading: () => <p>Chart...</p> });
```
### Q29.5
```ts norun
import { defineConfig } from "@playwright/test";
export default defineConfig({
  webServer: { command: "npm run build && npm start",
               url: "http://localhost:3000" },
  use: { baseURL: "http://localhost:3000" },
});
```
### Q30.1
Env jaanch, build aur test hare, migration, HTTPS, security headers (CSP), error service, health check, wapas purane par jaane ka tareeka.
### Q30.2
Purani JS file ya Server Action ki id server par nahi mili. Next page ko poora reload karta hai; `deploymentId` set karo taaki pata chale. API badlo to purana kuch din chale.
### Q30.3
Har pull request ka apna link. Merge se pehle sab dekh lein.
### Q30.4
1) Kaunsa page, kitna (asli users ka data). 2) Server ka waqt: dheemi SQL, waterfall. 3) Cache ho sakta hai? 4) JS ka size. 5) Photo.
### R5.1
Halki jaanch hai; action/route seedhe bulaye ja sakte hain, aur matcher mein raasta chhoot sakta hai.
### R5.2
XSS se token churana. (CSRF ke liye `sameSite`.)
### R5.3
`return`. Ummeed wali galti.
### R5.4
`after` usi server ki memory mein, crash par gaya. Queue database mein, retry ke saath.
### R5.5
Sahi size/format, lazy, jagah pehle se (CLS nahi).
### R5.6
Sabke browser mein chhap jayegi, chori pakki.
### P5
```ts file=lib/db.ts
import "server-only";
import pg from "pg";

const g = globalThis as { pool?: pg.Pool; ready?: Promise<unknown> };
const pool = (g.pool ??= new pg.Pool({
  connectionString: process.env.DATABASE_URL, max: 5 }));
const ready = () => (g.ready ??= pool.query(`
  CREATE TABLE IF NOT EXISTS chats (id int GENERATED ALWAYS AS IDENTITY
    PRIMARY KEY, user_id text NOT NULL, title text NOT NULL);
  CREATE TABLE IF NOT EXISTS messages (id int GENERATED ALWAYS AS IDENTITY
    PRIMARY KEY, chat_id int NOT NULL REFERENCES chats, kaun text NOT NULL,
    text text NOT NULL)`));
export type Msg = { kaun: "user" | "agent" | "tool"; text: string };

export async function q<T extends pg.QueryResultRow>(
  sql: string, v: unknown[] = []): Promise<T[]> {
  await ready();
  return (await pool.query<T>(sql, v)).rows;
}
export const chats = (u: string) => q<{ id: number; title: string }>(
  "SELECT id, title FROM chats WHERE user_id = $1 ORDER BY id DESC LIMIT 30",
  [u]);
export const baatein = (id: number, u: string) => q<Msg>(
  `SELECT m.kaun, m.text FROM messages m JOIN chats c ON c.id = m.chat_id
   WHERE c.id = $1 AND c.user_id = $2 ORDER BY m.id`, [id, u]);
export const nayi = async (u: string, title: string) =>
  (await q<{ id: number }>("INSERT INTO chats (user_id, title) " +
    "VALUES ($1, $2) RETURNING id", [u, title.slice(0, 40)]))[0]!.id;
export const rakho = (id: number, m: Msg[]) => q(
  `INSERT INTO messages (chat_id, kaun, text)
   SELECT $1, * FROM unnest($2::text[], $3::text[])`,
  [id, m.map((x) => x.kaun), m.map((x) => x.text)]);
```
```ts file=lib/auth.ts
import "server-only";
import { SignJWT, jwtVerify } from "jose";
import { cookies } from "next/headers";
import { cache } from "react";

const key = new TextEncoder().encode(process.env.SESSION_SECRET);
export async function andar(id: string) {
  const t = await new SignJWT().setProtectedHeader({ alg: "HS256" })
    .setSubject(id).setExpirationTime("7d").sign(key);
  (await cookies()).set("s", t, { httpOnly: true, secure: true,
    sameSite: "lax", path: "/", maxAge: 7 * 86400 });
}
export const user = cache(async (): Promise<string | null> => {
  const t = (await cookies()).get("s")?.value ?? "";
  const r = await jwtVerify(t, key, { algorithms: ["HS256"] })
    .catch(() => null);
  return r?.payload.sub ?? null;
});
```
```ts file=lib/model.ts
import type { Msg } from "./db";
export type Kadam = { t: string }
  | { tool: string; args: Record<string, string> };
const ruko = (ms: number) => new Promise((ok) => setTimeout(ok, ms));

/** NAKLI model: fixed niyam. Asli ke liye bas yeh function badlo. */
export async function* model(m: Msg[]): AsyncGenerator<Kadam> {
  const last = m.at(-1)!;
  const kya = /(\w+) (kitne|becho)/.exec(last.text);
  if (last.kaun === "user" && kya) {
    yield { tool: kya[2] === "becho" ? "bech_do" : "stock_dekho",
            args: { naam: kya[1]! } };
    return;
  }
  const jawab = last.kaun === "tool"
    ? `Maine dekha: ${last.text.split("-> ")[1]}`
    : /lamba/.test(last.text) ? "bahut lambi kahani ".repeat(40)
    : "Stock ke baare mein poochho, jaise: pen kitne hain?";
  for (const shabd of jawab.split(/(?<= )/)) {
    await ruko(30);
    yield { t: shabd };
  }
}
```
```ts file=lib/agent.ts
import "server-only";
import type { Msg } from "./db";
import { model } from "./model";

const stock = new Map([["pen", 5], ["bag", 1]]);
const TOOLS: Record<string, (a: Record<string, string>) => string> = {
  stock_dekho: (a) => `${a.naam} ${stock.get(a.naam!) ?? "nahi hai"}`,
  bech_do: (a) => {
    const n = stock.get(a.naam!) ?? 0;
    if (n < 1) return "stock khatam";
    stock.set(a.naam!, n - 1);
    return `${a.naam} bika, bache ${n - 1}`;
  },
};
export const KHATRA = new Set(["bech_do"]);
export type Event = { event: "text"; data: { t: string } }
  | { event: "tool"; data: { text: string } }
  | { event: "poocho"; data: { tool: string } };

/** m mein nayi baatein jodta hai. haan = user ne khatre wale ko OK kiya. */
export async function* agent(m: Msg[], haan: boolean, signal: AbortSignal):
  AsyncGenerator<Event> {
  for (let i = 0; i < 5; i++) {
    let text = "", tool = false;
    try {
      for await (const k of model(m)) {
        if (signal.aborted) return;
        if ("t" in k) {
          text += k.t;
          yield { event: "text", data: { t: k.t } };
          continue;
        }
        if (KHATRA.has(k.tool) && !haan) {
          yield { event: "poocho",
                  data: { tool: `${k.tool} ${JSON.stringify(k.args)}` } };
          return;
        }
        tool = true;
        const jawab = TOOLS[k.tool]?.(k.args) ?? "aisa tool nahi";
        const line = `${k.tool} ${JSON.stringify(k.args)} -> ${jawab}`;
        m.push({ kaun: "tool", text: line });
        yield { event: "tool", data: { text: line } };
      }
    } finally {
      if (text) m.push({ kaun: "agent", text });      // roka to bhi bache
    }
    if (!tool) return;
  }
}
```
```ts file=lib/sse.ts
export type Aaya = { event: string; data: any };
/** Tukde kahin se bhi kat sakte hain, isliye buffer. */
export async function* padho(body: ReadableStream<Uint8Array>):
  AsyncGenerator<Aaya> {
  const r = body.pipeThrough(new TextDecoderStream() as never)
    .getReader() as ReadableStreamDefaultReader<string>;
  let buf = "";
  for (;;) {
    const { done, value } = await r.read();
    if (done) return;
    const hisse = (buf + value).split("\n\n");
    buf = hisse.pop()!;
    for (const h of hisse) {
      const event = /^event: (.*)$/m.exec(h)?.[1] ?? "message";
      const data = /^data: (.*)$/m.exec(h)?.[1];
      if (data) yield { event, data: JSON.parse(data) };
    }
  }
}
```
```ts file=lib/stream.ts
export function stream(g: AsyncGenerator<string>): ReadableStream {
  const bytes = new TextEncoder();
  return new ReadableStream({
    async pull(c) {
      const { done, value } = await g.next();
      if (done) c.close(); else c.enqueue(bytes.encode(value));
    },
    async cancel() { await g.return(undefined); },
  });
}
```
```ts file=app/api/chat/route.ts
import { z } from "zod";
import { agent } from "@/lib/agent";
import { user } from "@/lib/auth";
import { baatein, nayi, rakho } from "@/lib/db";
import { stream } from "@/lib/stream";

const Body = z.strictObject({ text: z.string().trim().min(1).max(2000),
  chat: z.number().int().nullable(), haan: z.boolean().default(false) });

export async function POST(req: Request) {
  const u = await user();
  if (!u) return Response.json({ error: "login karo" }, { status: 401 });
  const b = Body.safeParse(await req.json().catch(() => null));
  if (!b.success)
    return Response.json({ error: "galat data" }, { status: 400 });
  const { text, haan } = b.data;
  const m = b.data.chat ? await baatein(b.data.chat, u) : [];
  if (b.data.chat && !m.length)
    return Response.json({ error: "chat nahi mili" }, { status: 404 });
  const chat = b.data.chat ?? await nayi(u, text);
  const purane = m.length;
  if (!haan) m.push({ kaun: "user", text });

  async function* events() {
    const sse = (event: string, data: object) =>
      `event: ${event}\ndata: ${JSON.stringify(data)}\n\n`;
    yield sse("chat", { id: chat });
    try {
      for await (const e of agent(m, haan, req.signal))
        yield sse(e.event, e.data);
    } catch (e) {
      console.error("agent:", (e as Error).message);
      yield sse("error", { error: "gadbad" });
    } finally {
      await rakho(chat, m.slice(purane));
    }
  }
  return new Response(stream(events()), { headers: {
    "content-type": "text/event-stream", "cache-control": "no-cache" } });
}
```
```ts file=app/actions.ts
"use server";
import { redirect } from "next/navigation";
import { andar } from "@/lib/auth";
export async function login(_: string, f: FormData): Promise<string> {
  // asli mein: users table + argon2
  const naam = String(f.get("naam"));
  if (!["riya", "om"].includes(naam) || f.get("pass") !== "samosa123")
    return "Naam ya password galat";
  await andar(naam);
  redirect("/");
}
```
```tsx file=app/login/page.tsx
"use client";
import { useActionState } from "react";
import { login } from "../actions";
export default function Page() {
  const [galti, action] = useActionState(login, "");
  return (
    <form action={action}>
      <input name="naam" aria-label="Naam" />
      <input name="pass" type="password" aria-label="Password" />
      <button>Login</button>
      {galti && <p role="alert">{galti}</p>}
    </form>
  );
}
```
```tsx file=app/chat.tsx
"use client";
import { useRouter } from "next/navigation";
import { useRef, useState } from "react";
import type { Msg } from "@/lib/db";
import { padho } from "@/lib/sse";

const RANG = { user: "#dbeafe", agent: "#f1f5f9", tool: "#fef9c3" };

export function Chat({ id, shuru }: { id: number | null; shuru: Msg[] }) {
  const [sab, setSab] = useState(shuru);
  const [haal, setHaal] = useState<"khaali" | "chal">("khaali");
  const [poocho, setPoocho] = useState<string | null>(null);
  const [galti, setGalti] = useState("");
  const chat = useRef(id), roko = useRef<AbortController>(null);
  const router = useRouter();

  async function bhejo(text: string, haan = false) {
    setHaal("chal"); setGalti(""); setPoocho(null);
    if (!haan) setSab((s) => [...s, { kaun: "user", text }]);
    roko.current = new AbortController();
    try {
      const r = await fetch("/api/chat", { method: "POST",
        signal: roko.current.signal,
        body: JSON.stringify({ text, chat: chat.current, haan }) });
      if (!r.ok) throw new Error((await r.json()).error);
      let naya = true;
      for await (const { event, data } of padho(r.body!)) {
        if (event === "chat") chat.current = data.id;
        if (event === "error") throw new Error(data.error);
        if (event === "poocho") setPoocho(data.tool);
        if (event === "tool") {
          naya = true;
          setSab((s) => [...s, { kaun: "tool", text: data.text }]);
        }
        if (event === "text") {
          const pehla = naya;
          naya = false;
          setSab((s) => pehla ? [...s, { kaun: "agent", text: data.t }]
            : s.with(-1, { kaun: "agent", text: s.at(-1)!.text + data.t }));
        }
      }
    } catch (e) {
      if (!roko.current.signal.aborted) setGalti((e as Error).message);
    }
    setHaal("khaali");
    if (id === null && chat.current) router.push(`/c/${chat.current}`);
    else router.refresh();
  }
  return (
    <section style={{ flex: 1 }}>
      <div aria-live="polite">
        {sab.map((m, i) => (
          <div key={i} className={m.kaun} style={{ background: RANG[m.kaun],
            borderRadius: 8, padding: 6, margin: 4,
            marginLeft: m.kaun === "user" ? 40 : 4 }}>
            {m.kaun === "tool" ? <code>{m.text}</code> : m.text}
          </div>
        ))}
      </div>
      {poocho && (
        <p role="alert">Chalaun? <code>{poocho}</code>{" "}
          <button id="haan" onClick={() => bhejo("haan", true)}>Haan</button>
          <button onClick={() => setPoocho(null)}>Nahi</button></p>
      )}
      {galti && <p role="alert">{galti}</p>}
      <form onSubmit={(e) => {
        e.preventDefault();
        const f = e.currentTarget, t = String(new FormData(f).get("t")).trim();
        if (!t || haal === "chal") return;
        f.reset();
        void bhejo(t);
      }}>
        <input name="t" aria-label="Message" autoComplete="off" />
        {haal === "chal"
          ? <button type="button" id="roko"
              onClick={() => roko.current?.abort()}>Roko</button>
          : <button>Bhejo</button>}
      </form>
    </section>
  );
}
```
```tsx file=app/dhaancha.tsx
import Link from "next/link";
import { notFound, redirect } from "next/navigation";
import { user } from "@/lib/auth";
import { baatein, chats } from "@/lib/db";
import { Chat } from "./chat";

export async function Dhaancha({ p }: { p?: Promise<{ id: string }> }) {
  const u = await user();
  if (!u) redirect("/login");
  const id = p ? Number((await p).id) : null;
  if (id !== null && !(Number.isInteger(id) && id < 2 ** 31)) notFound();
  const [list, m] = await Promise.all([chats(u), id ? baatein(id, u) : []]);
  if (id !== null && !m.length) notFound();
  return (
    <div style={{ display: "flex", gap: 10 }}>
      <nav style={{ width: 110, fontSize: 13 }}>
        <Link href="/">+ Nayi baat</Link>
        {list.map((c) => (
          <p key={c.id}><Link href={`/c/${c.id}`}>{c.title}</Link></p>
        ))}
      </nav>
      <Chat key={id} id={id} shuru={m} />
    </div>
  );
}
```
```tsx file=app/page.tsx
import { Suspense } from "react";
import { Dhaancha } from "./dhaancha";
export default function Page() {
  return <Suspense fallback={<p>Khul raha...</p>}><Dhaancha /></Suspense>;
}
```
```tsx file=app/c/[id]/page.tsx
import { Suspense } from "react";
import { Dhaancha } from "../../dhaancha";
export default function Page({ params }: PageProps<"/c/[id]">) {
  return <Suspense fallback={<p>Khul raha...</p>}><Dhaancha p={params} />
    </Suspense>;
}
```
```next
```
```shot 520
type input[name=naam] | riya
type input[name=pass] | samosa123
click button
wait 400
type input[name=t] | pen kitne hain?
click form button
wait 700
js location.pathname
shot Tool card aur jawab
type input[name=t] | pen becho
click form button
wait 300
shot Khatre wale par pehle poocho
click #haan
wait 700
shot Haan ke baad
type input[name=t] | lamba sunao
js document.querySelector("form button").click(); setTimeout(() => document.querySelector("#roko").click(), 250); undefined
wait 900
js document.querySelector(".agent:last-child").textContent.length < 400 ? "beech mein ruka" : "nahi ruka"
open /c/1
wait 200
shot Refresh ke baad: ruka hua bhi bacha
```
Doosre ki chat aur bina login:
```try
POST /api/chat {"text": "hi", "chat": 1}
```
SSE padhne wale ka test, tukda akshar ke beech se kaat kar:
```ts file=lib/sse.test.ts
import { expect, test } from "vitest";
import { padho } from "./sse";
test("kahin se bhi kato", async () => {
  const b = new TextEncoder().encode(
    'event: text\ndata: {"t":"चाय"}\n\nevent: done\ndata: {}\n\n');
  for (let n = 1; n <= b.length; n++) {
    const tukde: Uint8Array[] = [];
    for (let i = 0; i < b.length; i += n) tukde.push(b.slice(i, i + n));
    const out = [];
    for await (const e of padho(ReadableStream.from(tukde))) out.push(e);
    expect(out).toEqual([{ event: "text", data: { t: "चाय" } },
                         { event: "done", data: {} }]);
  }
});
```
```sh
npx vitest run lib 2>&1 | grep Tests
```
**Asli model:** `lib/model.ts` ka `model()` badlo. Node book ke Project 4 mein Claude wala poora function hai (key sirf server par). `haan` wala tareeka bhi asli app mein behtar karo: kis tool call ko haan ki, uski id server par bachao.
