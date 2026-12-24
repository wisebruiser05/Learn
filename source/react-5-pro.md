# Part 5: Next.js Pro

## 25. Route Handlers aur AI Streaming

### Kahani
Server Action = apne ghar ki ghanti. **Route Handler** = dukaan ki khidki: bahar wala (mobile app, webhook, doosri company) bhi yahin se maang sakta hai.

### Matlab kya hai
- `app/api/x/route.ts` mein `export async function GET/POST(req)`.
- Web ka standard: `Request` lo, `Response` do.
- Jawab tukde-tukde: `new Response(stream)`. AI ka jawab isi se.
- Isi folder mein `page.tsx` nahi ho sakta.

### Code
```ts file=lib/stream.ts
/** Generator ke text ko browser wali stream banao. */
export function stream(g: AsyncGenerator<string>): ReadableStream {
  const bytes = new TextEncoder();
  return new ReadableStream({
    async pull(c) {
      const { done, value } = await g.next();
      if (done) c.close(); else c.enqueue(bytes.encode(value));
    },
    async cancel() { await g.return(undefined); },     // user chala gaya
  });
}
```

```ts file=app/api/ai/route.ts
import { setTimeout as ruko } from "node:timers/promises";
import { z } from "zod";
import { stream } from "@/lib/stream";

const Body = z.object({ q: z.string().trim().min(1).max(500) });

export async function POST(req: Request) {
  const b = Body.safeParse(await req.json().catch(() => null));
  if (!b.success) return Response.json({ error: "q do" }, { status: 400 });

  async function* bolo() {                     // nakli model
    for (const t of ["Tumne ", "poocha: ", b.data!.q]) {
      if (req.signal.aborted) return;
      yield t;
      await ruko(60);
    }
  }
  return new Response(stream(bolo()), {
    headers: { "content-type": "text/plain; charset=utf-8" } });
}
```

```tsx file=app/page.tsx
"use client";
import { useState } from "react";

export default function Page() {
  const [t, setT] = useState("");
  async function pucho(f: FormData) {
    setT("");
    const r = await fetch("/api/ai", { method: "POST",
      body: JSON.stringify({ q: f.get("q") }) });
    if (!r.ok) return setT("Gadbad: " + (await r.json()).error);
    const reader = r.body!.pipeThrough(new TextDecoderStream()).getReader();
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      setT((x) => x + value);
    }
  }
  return (
    <form action={pucho}>
      <input name="q" aria-label="Sawaal" /> <button>Poocho</button>
      <p role="status">{t}</p>
    </form>
  );
}
```

```try
POST /api/ai {"q": "chai kaise banti hai?"}
POST /api/ai {"q": " "}
```

```shot
type input | aam meetha hai?
click button
wait 300
shot Tukde judte gaye
```

### Line by line
- Generator → stream → browser mein ek-ek tukda `setT` se judta hai.
- `pull` = browser taiyaar ho tabhi agla tukda. `cancel` = generator band, uska `finally` chalega.
- `req.signal` = user ne band kiya. LLM ka bill bachao.
- Asli model: `bolo` ki jagah SDK ka stream (Node book, Project 4).

### Galti mat karna
API key kabhi client component mein nahi, hamesha route handler ke andar. Aur AI wala raasta bina login aur rate limit ke khula chhoda = koi tumhare paise se apna app chala lega.

### Yaad rakho
Bahar walon ke liye khidki, stream ke liye bhi.

### Practice
Q25.1 `GET /api/saaman?max=100`.
Q25.2 Webhook: signature (HMAC) jaanch kar hi maano.
Q25.3 "Roko" button `AbortController` se.
Q25.4 Vercel AI SDK kya deta hai? Kab lo?
Q25.5 Server Component se apna hi `/api` fetch kyun nahi?

## 26. Login aur Proxy

### Kahani
Society ka gate (**proxy**): bina pass wale ko wahin se mod do. Par ghar ka taala bhi zaroori, gate se koi kood aaye to? Asli jaanch **har kamre mein**.

### Matlab kya hai
- Login → signed token **httpOnly cookie** mein.
- `proxy.ts` (pehle naam `middleware.ts` tha) = page se pehle chalta hai. Sirf halki jaanch: "cookie hai?".
- Asli jaanch **data ke paas**: ek `user()` function, har page, action, route mein.
- Taiyaar: Better Auth, Auth.js, Clerk. Asli product mein yahi lo.

### Code
```ts file=lib/auth.ts
import "server-only";
import { SignJWT, jwtVerify } from "jose";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { cache } from "react";

const key = new TextEncoder().encode(process.env.SESSION_SECRET);

export async function andar(id: string) {
  const t = await new SignJWT().setProtectedHeader({ alg: "HS256" })
    .setSubject(id).setExpirationTime("7d").sign(key);
  (await cookies()).set("s", t, { httpOnly: true, secure: true,
    sameSite: "lax", path: "/", maxAge: 7 * 86400 });
}
export const user = cache(async (): Promise<string> => {
  const t = (await cookies()).get("s")?.value ?? "";
  const r = await jwtVerify(t, key, { algorithms: ["HS256"] })
    .catch(() => null);
  if (!r?.payload.sub) redirect("/login");
  return r.payload.sub;
});
```

```ts file=app/actions.ts
"use server";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { andar } from "@/lib/auth";

export async function login(_: string, f: FormData): Promise<string> {
  // asli mein: database + argon2 (Node book, chapter 11)
  if (f.get("naam") !== "riya" || f.get("pass") !== "samosa123")
    return "Naam ya password galat";
  await andar("riya");
  redirect("/tijori");
}
export async function logout() {
  (await cookies()).delete("s");
  redirect("/login");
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

```tsx file=app/tijori/page.tsx
import { Suspense } from "react";
import { user } from "@/lib/auth";
import { logout } from "../actions";

async function Andar() {
  return <h3>Namaste {await user()}, yeh raha sona</h3>;
}
export default function Page() {
  return (
    <>
      <Suspense fallback="..."><Andar /></Suspense>
      <form action={logout}><button>Logout</button></form>
    </>
  );
}
```

```ts file=proxy.ts
import { NextResponse, type NextRequest } from "next/server";

export function proxy(req: NextRequest) {
  if (!req.cookies.has("s"))
    return NextResponse.redirect(new URL("/login", req.url));
}
export const config = { matcher: "/tijori/:path*" };
```

```shot
open /tijori
js location.pathname
type input[name=naam] | riya
type input[name=pass] | galat
click button
wait 100
shot Galat password
type input[name=naam] | riya
type input[name=pass] | samosa123
click button
wait 300
shot Andar
js "JS ko cookie dikhi? " + (document.cookie !== "")
click button
wait 200
js location.pathname
```

### Line by line
- Bina cookie: proxy ne page chalne se pehle hi `/login` bheja.
- Nakli cookie (`s=kuchbhi`) proxy se nikal jayegi, par `user()` signature jaanch kar rok dega.
- `cache` (React): ek request mein 5 jagah `user()` bulao, jaanch ek baar.

### Galti mat karna
Sirf `proxy.ts` par bharosa mat karo. Server Action aur API ko alag se jaancho. `layout.tsx` mein login jaanch bhi kaafi nahi: page badalne par layout dobara nahi chalta!

### Yaad rakho
Gate halka, taala har kamre mein.

### Practice
Q26.1 Server Action mein "yeh cheez isi ki hai?" jaancho.
Q26.2 Login ke baad wahin bhejo jahan se aaya (`?se=`). Khatra kya?
Q26.3 Role: sirf admin.
Q26.4 "Login with Google" (OAuth) ke kadam.
Q26.5 JWT cookie mein hai, user ko block karna hai abhi. Kaise?

## 27. Gadbad aur Loading

### Kahani
Train late ho to board par likha aata hai. Kuch na likha ho to log ghabrate hain. Har haalat ka **board** lagao.

### Matlab kya hai

| File | Kab dikhti hai |
|---|---|
| `loading.tsx` | page aa raha hai |
| `error.tsx` | andar kuch phata (client component) |
| `not-found.tsx` | `notFound()` ya galat URL |
| `global-error.tsx` | sabse bada layout hi phata |

- `error.tsx` ko `error` aur `retry` milta hai.
- Production mein server ka asli message browser ko **nahi** jata, sirf `digest` number.

### Code
```tsx file=app/daam/error.tsx
"use client";
export default function ErrorPage({ error, retry }: {
  error: Error & { digest?: string }; retry: () => void;
}) {
  return (
    <div role="alert">
      <p>Daam abhi nahi mil rahe.</p>
      <p>Password dikha? {String(error.message.includes("raaz123"))}</p>
      <button onClick={() => retry()}>Dobara</button>
    </div>
  );
}
```

```tsx file=app/daam/page.tsx
import { connection } from "next/server";
import { Suspense } from "react";

const g = globalThis as { baar?: number };
async function Daam() {
  await connection();
  g.baar = (g.baar ?? 0) + 1;
  if (g.baar % 2) throw new Error("db password raaz123 galat");
  return <p>Pen 10 rupaye</p>;
}
export default function Page() {
  return <Suspense fallback={<p>Aa raha...</p>}><Daam /></Suspense>;
}
```

```tsx file=app/page.tsx
import Link from "next/link";
export default function Page() { return <Link href="/daam">Daam</Link>; }
```

```shot errors
open /daam
wait 200
shot Phata, par saaf
click button
wait 300
shot Dobara: chal gaya
```

### Line by line
- Server ki screen par poora error, browser mein raaz nahi gaya.
- `retry()` = sirf woh hissa server se dobara.

### Galti mat karna
Ummeed wali galti (form khaali, stock kam) ke liye `throw` mat karo, `return` karo. `error.tsx` sirf **achanak** wali gadbad ke liye.

### Yaad rakho
Har haalat ka board. Raaz andar.

### Practice
Q27.1 `error.tsx` apne hi folder ke `layout.tsx` ka error pakadta hai?
Q27.2 Error ko Sentry jaisi service tak: kahan likhoge?
Q27.3 `/daam` ke liye alag `not-found`.
Q27.4 `global-error.tsx` mein `<html>` kyun likhna padta hai?

## 28. SEO, Photo, Font

### Kahani
WhatsApp par link bheja: khaali dabba dikha ya sundar photo aur title? Dukaan ka **board** bhi sundar banao.

### Matlab kya hai
- `metadata` = title, description, share wali photo (Open Graph).
- `sitemap.ts`, `robots.ts` = Google ka naksha.
- `next/image` = sahi size, naya format, dheere-dheere load, jagah pehle se (uchhal nahi).
- `next/font` = font apne server se, Google ko request nahi.

### Code
```tsx file=app/film/page.tsx
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Lagaan",
  description: "Gaon wale, cricket, aur lagaan",
  openGraph: { images: ["https://meri-site.in/lagaan.png"] },
};
export default function Page() {
  const ld = { "@context": "https://schema.org", "@type": "Movie",
               name: "Lagaan" };
  return (
    <main>
      <h1>Lagaan</h1>
      <script type="application/ld+json" dangerouslySetInnerHTML={{
        __html: JSON.stringify(ld).replaceAll("<", "\\u003c") }} />
    </main>
  );
}
```

```ts file=app/sitemap.ts
import type { MetadataRoute } from "next";
export default function sitemap(): MetadataRoute.Sitemap {
  return [{ url: "https://meri-site.in/film" }];
}
```

```shot
open /film
js document.title
js document.querySelector('meta[property="og:image"]').content
```

```try
GET /sitemap.xml
```

```tsx norun
import Image from "next/image";
import { Poppins } from "next/font/google";
const poppins = Poppins({ subsets: ["latin"], weight: "400" });

<main className={poppins.className}>
  <Image src="/lagaan.png" alt="Lagaan ka poster" width={600} height={400}
    preload />              {/* sabse badi, upar wali photo */}
  <Image src="/x.png" alt="" fill sizes="(max-width: 600px) 100vw, 300px" />
</main>
```

### Line by line
- JSON-LD = Google ko saaf bhasha mein "yeh film hai".
- `sizes` = kitni jagah legi. Na do to mobile par bhi badi photo.
- `.replaceAll("<", ...)`: data mein `</script>` aaye to page na toote.

### Galti mat karna
Bahar ki photo ke liye `next.config.ts` mein `images.remotePatterns` mein **sirf** apna domain. Sab khol diya to log tumhare server se apni photo chhoti karwayenge.

### Yaad rakho
Title, photo, naksha.

### Practice
Q28.1 `[id]` page ka title data se.
Q28.2 `robots.ts`: `/admin` mana.
Q28.3 Title ka saancha: "Lagaan | Meri Site".
Q28.4 `opengraph-image.tsx` kya karta hai?
Q28.5 Lighthouse chalao, 3 sudhaar likho.

## 29. Test, Env, Baad ka Kaam

### Kahani
Dukaan kholne se pehle: bijli hai? gas hai? Tabhi shutter uthao. Aur grahak ko plate dekar **baad mein** register likho, use mat rokho.

### Matlab kya hai
- `lib/` ke function: Vitest. Poora raasta: Playwright, `next build` ke upar.
- Env: shuru mein Zod se. `NEXT_PUBLIC_` = sabko dikhega.
- `after(() => ...)` = jawab jaane ke **baad** (log, analytics).
- `instrumentation.ts` = server shuru hote hi ek baar (OpenTelemetry).

### Code
```ts file=app/api/order/route.ts
import { after } from "next/server";
import { setTimeout as ruko } from "node:timers/promises";

export async function POST() {
  after(async () => {
    await ruko(100);
    console.log("2. register likha (baad mein)");
  });
  console.log("1. jawab bheja");
  return Response.json({ ok: true }, { status: 201 });
}
```

```ts file=instrumentation.ts
import { z } from "zod";
export function register() {
  z.object({ SESSION_SECRET: z.string().min(32) }).parse(process.env);
  console.log("0. env theek hai");
}
```

```try
POST /api/order {}
wait 0.4
```

### Line by line
- User ko jawab 1 par mil gaya, 2 ka intezaar nahi.
- Secret chhota hota to server shuru hi nahi hota. Raat ko 2 baje se achha abhi pata chale.

### Galti mat karna
`after` pakka nahi hai: server us pal mar gaya to kaam gaya. Email, paisa = **queue** (Node book, chapter 14).

### Yaad rakho
Pehle jaanch, turant jawab, baad mein register.

### Practice
Q29.1 `lib` ke ek function ka Vitest test. `server-only` se kya dikkat?
Q29.2 `.env`, `.env.local`, `.env.production`: farak.
Q29.3 Bundle mein sabse bhaari kya? Kaise dekhoge?
Q29.4 Bhaari chart sirf zaroorat par: `next/dynamic`.
Q29.5 Playwright config jo khud `npm start` kare.

## 30. Deploy

### Kahani
Ghar mein khana achha bana. Ab dukaan mein: wahi swaad, roz, hazaar logon ko.

### Matlab kya hai
- **Vercel**: git push, ho gaya. Next banane wali company.
- **Apna server/Docker/AWS**: `output: "standalone"` = chhota folder.
- Sirf static: `output: "export"` (server wali cheezein nahi).
- Kai server hon to: cache saanjha (Redis), `NEXT_SERVER_ACTIONS_ENCRYPTION_KEY` sab par same.

### Code
```ts norun
// next.config.ts
import type { NextConfig } from "next";
export default {
  cacheComponents: true,
  partialPrefetching: true,
  output: "standalone",
  poweredByHeader: false,
} satisfies NextConfig;
```

```dockerfile norun
FROM node:24-slim AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:24-slim
WORKDIR /app
ENV NODE_ENV=production HOSTNAME=0.0.0.0
COPY --from=build /app/.next/standalone ./
COPY --from=build /app/.next/static ./.next/static
COPY --from=build /app/public ./public
USER node
CMD ["node", "server.js"]
```

### Line by line
- Do hisse: banane wala bada, chalane wala chhota.
- `static` aur `public` alag copy, standalone mein nahi aate (aksar CDN par rakhte hain).

### Galti mat karna
`NEXT_PUBLIC_...` **build ke waqt** chhap jata hai. Ek hi image ko test aur asli dono mein chalaoge to URL purana rahega. Aur build ke waqt secrets Docker mein `ENV` se mat daalo, image mein reh jate hain.

### Yaad rakho
Ek baar banao, har jagah wahi chalao.

### Practice
Q30.1 Deploy checklist: 8 cheezein.
Q30.2 Purana tab khula hai, naya version aa gaya. Kya toot sakta hai?
Q30.3 Preview deploy kya hai?
Q30.4 Site dheemi hai: kram se kya dekhoge?

## Revision Test 5

R5.1 `proxy.ts` akela kaafi kyun nahi?
R5.2 `httpOnly` cookie kis hamle se bachati hai?
R5.3 `throw` ya `return`: form khaali?
R5.4 `after` aur queue ka farak.
R5.5 `next/image` ke 3 fayde.
R5.6 `NEXT_PUBLIC_API_KEY` mein kya galat?

## Project 5: Agent Chat App

**Goal:** ChatGPT jaisa app: login, purani baatein, jawab behta hua, tool ka card, "Roko" button.

**Kaise dikhega:**

- Baayin taraf baaton ki list, daayin taraf chat.
- "pen kitne hain?" → tool card `stock_dekho {"naam":"pen"}` → jawab tukde-tukde.
- Page refresh karo: sab wahin.

**Niyam:**

- Model **nakli**, ek file mein. Asli ke liye bas wahi file badle.
- PostgreSQL mein itihaas. Har query mein user ki shart.
- `Roko` dabaya: server bhi ruke, jitna aaya utna save.
- Agent ka text HTML ki tarah mat dikhao (React khud bachata hai).
- Max 5 tool chakkar. SSE padhne wala function alag, uska test.

**Steps:**

1. Login (chapter 26). 2. Tables aur `lib/db.ts`.
3. Agent loop generator. 4. `/api/chat` SSE.
5. Chat component. 6. List aur `/c/[id]`. 7. Test.

**Extra challenge:** Khatarnaak tool (`bech_do`) par pehle user se "Haan/Nahi".
