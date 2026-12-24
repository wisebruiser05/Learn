# Part 3: Suraksha aur Live

## 11. Login: password aur token

### Kahani
Mela ke gate par ID dikhao (login), haath par **stamp** lagta hai (token). Andar har jhoole par stamp dikhao, ID baar-baar nahi. Stamp nakli na ho, isliye khaas syaahi (**signature**).

### Matlab kya hai
- Password kabhi mat rakho. **Hash** rakho: **argon2id** (jaan-boojh kar dheema).
- **JWT** = `header.payload.signature`. Payload **koi bhi padh sakta hai**, badal nahi sakta.
- Access token chhota (15 min). Lamba **refresh token** database mein, taaki radd ho sake.
- Browser app: token `httpOnly` **cookie** mein, `localStorage` mein nahi.
- `npm i argon2 jose`

### Code
```ts file=auth.ts
import argon2 from "argon2";
import type { RequestHandler } from "express";
import { SignJWT, jwtVerify } from "jose";

const key = new TextEncoder().encode(
  process.env.JWT_SECRET ?? "sirf-seekhne-ke-liye-32-akshar-lamba!");

export const hash = (p: string) => argon2.hash(p);
export const milao = (h: string, p: string) => argon2.verify(h, p);
export const token = (id: string, role: string) =>
  new SignJWT({ role }).setProtectedHeader({ alg: "HS256" })
    .setSubject(id).setIssuedAt().setExpirationTime("15m").sign(key);

export const login: RequestHandler = async (req, res, next) => {
  const t = req.get("authorization")?.replace(/^Bearer /, "") ?? "";
  try {
    const { payload } = await jwtVerify(t, key, { algorithms: ["HS256"] });
    res.locals.user = { id: payload.sub, role: payload.role };
  } catch { return res.status(401).json({ error: "login karo" }); }
  next();
};
export const sirf = (role: string): RequestHandler => (req, res, next) =>
  res.locals.user.role === role
    ? next() : res.status(403).json({ error: "ijaazat nahi" });
```

```ts file=server.ts
import express from "express";
import { z } from "zod";
import { hash, login, milao, sirf, token } from "./auth.ts";

const users = new Map<string, { hash: string; role: string }>();
users.set("meera@x.in", { hash: await hash("teacher123"), role: "admin" });
const nakli = await hash("koi-nahi");
const Body = z.object({ email: z.email(), password: z.string().min(8) });

const app = express();
app.use(express.json());
app.post("/signup", async (req, res) => {
  const b = Body.safeParse(req.body);
  if (!b.success)
    return res.status(400).json({ error: "email/password galat" });
  const { email, password } = b.data;
  if (users.has(email)) return res.sendStatus(409);
  users.set(email, { hash: await hash(password), role: "user" });
  res.sendStatus(201);
});
app.post("/login", async (req, res) => {
  const b = Body.safeParse(req.body);
  const u = b.success ? users.get(b.data.email) : undefined;
  const ok = await milao(u?.hash ?? nakli, b.data?.password ?? "");
  if (!u || !ok)
    return res.status(401).json({ error: "email ya password galat" });
  res.json({ token: await token(b.data!.email, u.role) });
});
app.get("/main", login, (req, res) => { res.json(res.locals.user); });
app.get("/admin", login, sirf("admin"), (req, res) => { res.send("Tijori"); });
app.listen(process.env.PORT ?? 3000);
```

```try
POST /signup {"email": "riya@x.in", "password": "samosa123"}
POST /login {"email": "riya@x.in", "password": "galatgalat"}
POST /login {"email": "riya@x.in", "password": "samosa123"} | save: t=token
GET /main | Authorization: Bearer {t}
GET /admin | Authorization: Bearer {t}
GET /main | Authorization: Bearer {t}x
POST /login {"email": "meera@x.in", "password": "teacher123"} | save: a=token
GET /admin | Authorization: Bearer {a}
```

### Line by line
- User na mile tab bhi `nakli` hash se milaya: jawab ka **waqt same**, chor ko pata na chale email hai ya nahi.
- `algorithms: ["HS256"]` pakka likha, chor apna algorithm na chala sake.
- `login` = kaun ho (401). `sirf("admin")` = ijaazat (403).

### Galti mat karna
Sirf login jaanchna kaafi nahi: `GET /orders/55` par yeh bhi dekho ki order 55 **usi ka** hai. Yeh sabse aam security galti hai (**IDOR**). SQL mein hi `AND user_id = $2`.

### Yaad rakho
Hash password, sign token, har cheez par "kiska hai?".

### Practice
Q11.1 Signup ko PostgreSQL se jodo.
Q11.2 Apne notes hi dikhen: doosre ke note par 404. 403 kyun nahi?
Q11.3 Refresh token ka tareeka: kahan rakhoge, logout kaise?
Q11.4 Cookie mein `httpOnly`, `secure`, `sameSite`: ek-ek line. CSRF kya?
Q11.5 JWT ya session: kab kya?

## 12. File Upload

### Kahani
Watchman parcel leta hai par **khol kar dekhta** hai: size theek? Andar sach mein photo hai ya saanp?

### Matlab kya hai
- File `multipart/form-data` mein aati hai. `express.json` nahi samajhta. **multer** samajhta hai.
- Had: size, ginti, type.
- `mimetype` user bhejta hai, **jhooth ho sakta hai**. Pehle bytes (magic number) dekho.
- Naam khud banao. Asli jagah: **S3** jaisa storage (AWS book), server ki disk nahi.

### Code
```ts file=server.ts
import express, { type ErrorRequestHandler } from "express";
import { randomUUID } from "node:crypto";
import { mkdir, writeFile } from "node:fs/promises";
import multer from "multer";

await mkdir("uploads", { recursive: true });
const upload = multer({
  storage: multer.memoryStorage(), limits: { fileSize: 100, files: 1 } });
const PNG = Buffer.from([0x89, 0x50, 0x4e, 0x47]);

const app = express();
app.post("/photo", upload.single("photo"), async (req, res) => {
  if (!req.file) return res.status(400).json({ error: "photo do" });
  if (!req.file.buffer.subarray(0, 4).equals(PNG))
    return res.status(415).json({ error: "yeh PNG nahi hai" });
  const naam = `${randomUUID()}.png`;
  await writeFile(`uploads/${naam}`, req.file.buffer);
  res.status(201).json({ naam });
});
app.use("/uploads", express.static("uploads", { fallthrough: false }));
app.use(((e, req, res, next) => {
  if (e.code === "LIMIT_FILE_SIZE")
    return res.status(413).json({ error: "100 bytes se badi" });
  res.status(e.status ?? 500).json({ error: "gadbad" });
}) as ErrorRequestHandler);
app.listen(process.env.PORT ?? 3000);
```

```try
POST /photo | file: photo=goa.png:main asal mein text hoon
POST /photo | file: photo=../../x.png:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
GET /uploads/nahi.png
```

### Line by line
- Pehli file ka naam `.png` tha par andar text. Pakdi gayi.
- Doosri had se badi, multer ne beech mein hi roka.
- `100` bytes sirf dikhane ke liye. Asli mein 5 MB jaisa.

### Galti mat karna
User ka diya naam disk par kabhi mat likho: `../../server.ts` tumhara code mita dega. Aur upload ki file usi domain se HTML ke roop mein mat dikhao, script chal jayegi.

### Yaad rakho
Had, asli type, apna naam.

### Practice
Q12.1 PNG ya JPEG dono (JPEG: `ff d8 ff`).
Q12.2 Ek saath 3 photo tak (`upload.array`).
Q12.3 Badi file: RAM mein rakhe bina kaise?
Q12.4 S3 "presigned URL" kya hai? Kyun behtar?
Q12.5 Private photo: sirf maalik dekhe. Raasta likho.

## 13. Live: SSE aur WebSocket

### Kahani
- Aam HTTP = **chitthi**: pooche to jawab.
- **SSE** = **radio**: server bolta rahe, tum suno.
- **WebSocket** = **phone call**: dono bolein.

### Matlab kya hai
- **SSE**: `text/event-stream`, `data: ...\n\n`. AI ka jawab tukde-tukde mein isi se aata hai. Toota to browser khud jodta hai.
- **WebSocket**: `ws` library. Chat, game.
- Zinda hai? **ping/pong**. Marre hue connection hatao.

### Code
```ts file=server.ts
import express from "express";
import { setTimeout as ruko } from "node:timers/promises";

const app = express();
app.get("/ai", async (req, res) => {
  res.writeHead(200, { "content-type": "text/event-stream",
                       "cache-control": "no-cache" });
  let gaya = false;
  res.on("close", () => { gaya = true; });
  for (const shabd of ["Chai", "garam", "hai"]) {
    if (gaya) return;                       // user chala gaya, paisa bachao
    res.write(`data: ${JSON.stringify({ shabd })}\n\n`);
    await ruko(20);
  }
  res.end("event: khatam\ndata: {}\n\n");
});
app.listen(process.env.PORT ?? 3000);
```

```try
GET /ai
```

WebSocket, server aur do dost ek hi program mein:

```ts
import { once } from "node:events";
import { WebSocket, WebSocketServer } from "ws";

const wss = new WebSocketServer({ port: 0, maxPayload: 1024 });
wss.on("connection", (ws, req) => {
  const naam = new URL(req.url!, "http://x").searchParams.get("naam");
  ws.on("message", (d) => {
    for (const c of wss.clients)
      if (c !== ws && c.readyState === WebSocket.OPEN) c.send(`${naam}: ${d}`);
  });
});
await once(wss, "listening");
const { port } = wss.address() as { port: number };

const jodo = async (naam: string) => {
  const ws = new WebSocket(`ws://localhost:${port}?naam=${naam}`);
  await once(ws, "open");
  ws.on("message", (d) => console.log(`[${naam} ko mila] ${d}`));
  return ws;
};
const [riya, om] = [await jodo("Riya"), await jodo("Om")];
riya.send("Kaise ho?");
await once(om, "message");
om.send("Badhiya!");
await once(riya, "message");
riya.close(); om.close(); wss.close();
```

### Line by line
- `data:` + khaali line = ek SSE khabar.
- `res.on("close")`: user ne tab band kiya. LLM ka paisa bachao.
- `c !== ws` = khud ko wapas mat bhejo.

### Galti mat karna
Do server chala diye to Riya server 1 par, Om server 2 par: message nahi pahunchega! Beech mein **Redis pub/sub** ya PostgreSQL `LISTEN/NOTIFY` chahiye. Aur WebSocket mein login `upgrade` ke waqt hi jaancho, aur `Origin` bhi.

### Yaad rakho
Sirf server bole: SSE. Dono: WebSocket.

### Practice
Q13.1 SSE par har 10 ms ghadi, 3 baar, phir band.
Q13.2 WebSocket mein kamre (rooms).
Q13.3 Browser mein `EventSource` ka code likho.
Q13.4 Ping/pong se mare connection hatao.
Q13.5 Polling, SSE, WebSocket: cricket score, chat, AI jawab, notification?

## 14. Queue: baad mein karo

### Kahani
Dhobi ko kapde do, **parchi** lo, ghar jao. Wahin khade mat raho. Email, PDF, AI ka lamba kaam: request mein mat karo, **queue** mein daalo.

### Matlab kya hai
- Request → job daalo → turant **202** + job id. **Worker** peeche karta hai.
- Fail? **Retry**, har baar zyada ruk kar (backoff). Baar-baar fail = alag dabba (**dead letter**).
- Job do baar chal sakta hai, isliye kaam **idempotent** ho.
- PostgreSQL ka `SKIP LOCKED` (DB book) chhoti-madhyam queue ke liye kaafi. Badi: BullMQ (Redis), SQS (AWS).

### Code
```ts file=queue.ts
import pg from "pg";
export const db = new pg.Pool({ connectionString: process.env.DATABASE_URL });
await db.query(`CREATE TABLE IF NOT EXISTS jobs (
  id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY, kya text NOT NULL,
  data jsonb NOT NULL, haal text NOT NULL DEFAULT 'naya',
  koshish int NOT NULL DEFAULT 0, kab timestamptz NOT NULL DEFAULT now(),
  galti text)`);

export const daalo = async (kya: string, data: unknown): Promise<number> =>
  (await db.query("INSERT INTO jobs (kya, data) VALUES ($1, $2) RETURNING id",
                  [kya, JSON.stringify(data)])).rows[0].id;

type Kaam = Record<string, (data: any) => Promise<void>>;
export async function ekKaro(kaam: Kaam, max = 3): Promise<boolean> {
  const { rows: [j] } = await db.query(`
    UPDATE jobs SET haal = 'chalu', koshish = koshish + 1,
      kab = now() + interval '1 minute'
    WHERE id = (SELECT id FROM jobs
      WHERE haal IN ('naya', 'chalu') AND kab <= now()
      ORDER BY kab, id LIMIT 1 FOR UPDATE SKIP LOCKED) RETURNING *`);
  if (!j) return false;
  try {
    await kaam[j.kya]!(j.data);
    await db.query("UPDATE jobs SET haal = 'hua' WHERE id = $1", [j.id]);
  } catch (e) {
    await db.query(`UPDATE jobs SET haal = $2, galti = $3,
      kab = now() + interval '10 ms' * 2 ^ koshish WHERE id = $1`,
      [j.id, j.koshish >= max ? "mara" : "naya", (e as Error).message]);
  }
  return true;
}
```

```ts
import { setTimeout as ruko } from "node:timers/promises";
import { daalo, db, ekKaro } from "./queue.ts";

let n = 0;
const kaam = {
  email: async (d: { ko: string }) => {
    if (d.ko === "om" && ++n < 2) throw new Error("server busy");
    console.log("email gaya:", d.ko);
  },
  pdf: async () => { throw new Error("font nahi"); },
};
await daalo("email", { ko: "riya" });
await daalo("email", { ko: "om" });
await daalo("pdf", {});

const worker = async () => {
  for (let khaali = 0; khaali < 15;)
    if (await ekKaro(kaam)) khaali = 0;
    else { khaali++; await ruko(10); }
};
await Promise.all([worker(), worker()]);
console.log((await db.query(
  "SELECT kya, haal, koshish, galti FROM jobs ORDER BY id")).rows);
await db.end();
```

### Line by line
- Job uthate hi `kab` = 1 minute baad. Worker mar gaya to 1 minute baad koi aur utha lega.
- Do worker saath, `SKIP LOCKED` se kabhi same job nahi.
- `pdf` teen baar fail → `mara`. Insaan dekhega.

### Galti mat karna
`setTimeout` ya "request ke baad promise chhod do" ko queue mat samjho: server restart hua to kaam **gayab**. Aur order bana kar alag se queue mein daala, beech mein crash? Order aur job **ek hi transaction** mein daalo (**outbox**).

### Yaad rakho
Turant parchi, peeche kaam, fail par retry.

### Practice
Q14.1 API: `POST /report` → 202 + id, `GET /jobs/:id` → haal.
Q14.2 Roz subah 8 baje ka kaam. Do server hon to do baar na chale?
Q14.3 Idempotent email: do baar job chale par email ek.
Q14.4 `mara` jobs dobara chalane wala command.
Q14.5 Outbox pattern apne shabdon mein.

## 15. Security aur Logs

### Kahani
Ghar mein taala, kundi, kutta, CCTV. Ek tuta to doosra bachaye. Aur **CCTV** (logs) na ho to pata hi nahi kya hua.

### Matlab kya hai
- **helmet** = bachaav wale headers. **Rate limit**. CORS sirf apni site. Body ki had. HTTPS.
- Secrets environment mein, code ya git mein nahi. `npm audit`.
- **Structured log** = JSON, taaki machine dhoondh sake: **pino**.
- Log mein password, token, card **kabhi nahi** (`redact`).
- `AsyncLocalStorage` = har log mein request id khud.
- **OpenTelemetry** = request ka poora safar kai servers mein.

### Code
```ts file=server.ts
import express from "express";
import { rateLimit } from "express-rate-limit";
import helmet from "helmet";
import { AsyncLocalStorage } from "node:async_hooks";
import { pino } from "pino";

const parchi = new AsyncLocalStorage<{ rid: string }>();
const log = pino({
  base: null, timestamp: false, redact: ["body.password", "token"],
  mixin: () => ({ ...parchi.getStore() }),
});
const orderKaro = () => log.info("order bana");       // rid diya nahi!

const app = express();
app.use(helmet());
app.use(rateLimit({ windowMs: 60_000, limit: 2, legacyHeaders: false }));
app.use(express.json({ limit: "10kb" }));
app.use((req, res, next) =>
  parchi.run({ rid: req.get("x-request-id") ?? crypto.randomUUID() }, next));
app.post("/order", (req, res) => {
  log.info({ body: req.body }, "aaya");
  orderKaro();
  res.sendStatus(201);
});
app.listen(process.env.PORT ?? 3000);
```

```try
POST /order {"naam": "Riya", "password": "raaz"} | x-request-id: r1 | show: x-content-type-options
POST /order {"naam": "Om"} | x-request-id: r2 | show: x-powered-by
POST /order {"naam": "Om"} | x-request-id: r3
```

### Line by line
- Password ki jagah `[Redacted]`.
- `orderKaro` ko `rid` diya hi nahi, phir bhi log mein aaya. `AsyncLocalStorage` ka jaadu.
- `{ ...parchi }` = **copy** do. Pino isi object mein likhta hai, asli diya to pichhli log ka data agli mein ghus jaata hai.
- Teesri request 429.

### Galti mat karna
Proxy (nginx, load balancer) ke peeche `req.ip` **proxy ka** hota hai: sab users ek hi ginti mein. `app.set("trust proxy", 1)` lagao, par `true` mat (koi bhi nakli IP bhej dega).

### Yaad rakho
Kai taale, saaf logs, secrets bahar.

### Practice
Q15.1 OWASP Top 10 mein se 5 aur Node mein bachav.
Q15.2 Error, warn, info, debug: kab kya?
Q15.3 **SSRF**: user ka diya URL server `fetch` kare. Khatra aur bachav?
Q15.4 Health check: `/healthz` aur `/readyz` ka farak, code.
Q15.5 Prototype pollution kya? `__proto__` wala JSON.

## Revision Test 3

R3.1 JWT ka payload chhupa hota hai kya?
R3.2 IDOR kya hai, bachav?
R3.3 `mimetype` par bharosa kyun nahi?
R3.4 SSE ya WebSocket: AI chat?
R3.5 Queue ka kaam idempotent kyun?
R3.6 Log mein 3 cheezein jo kabhi na hon.

## Project 3: Live Quiz

**Goal:** Teacher sawaal bheje, bachche WebSocket par jawab dein, sabko live leaderboard.

**Kaise dikhega:**

```text
[Riya] sawaal: 6 x 7 ?
[Om] sawaal: 6 x 7 ?
[Riya] board: Riya 10
[Om] board: Riya 10
[Om] galti: pehle hi khatam
[Aman] galti: token galat
```

**Niyam:**

- Judne ke liye token (JWT). Nakli token par band.
- Pehla sahi jawab = 10 number, phir sawaal band.
- Har message Zod se jaancho, galat message par server na gire.
- Sahi jawab bachchon ko kabhi na jaye.
- Bahut tez message (5 per second se zyada) par band.

**Steps:**

1. Message ke types: discriminated union, dono taraf.
2. Judna aur token.
3. `Quiz` class, WebSocket se alag (test ho sake).
4. Sabko bhejo.

**Extra challenge:** Net tuta, dobara juda: score wahi rahe.
