### Q11.1
```ts norun
app.post("/signup", async (req, res) => {
  const { email, password } = Body.parse(req.body);
  const r = await db.query(`INSERT INTO users (email, hash)
    VALUES (lower($1), $2) ON CONFLICT DO NOTHING`,
    [email, await hash(password)]);
  res.sendStatus(r.rowCount ? 201 : 409);
});
```
### Q11.2
```ts norun
app.get("/notes/:id", login, async (req, res) => {
  const { rows } = await db.query(
    "SELECT * FROM notes WHERE id = $1 AND user_id = $2",
    [req.params.id, res.locals.user.id]);
  rows[0] ? res.json(rows[0]) : res.sendStatus(404);
});
```
403 bolta hai "hai to sahi, tumhara nahi". 404 yeh bhi nahi batata.
### Q11.3
Lamba random text, database mein uska **hash** + user + kab tak. Har baar use par naya do, purana radd (rotation). Purana dobara aaye = chori, sab radd. Logout = row hatao.
### Q11.4
`httpOnly`: JS padh nahi sakti. `secure`: sirf HTTPS. `sameSite`: doosri site se aayi request mein cookie nahi. CSRF: doosri site tumhare login ka fayda utha kar chupke se request bheje. `sameSite=lax` + Origin jaanch.
### Q11.5
Session (id cookie mein, data server par): turant logout, ek website ke liye saral. JWT: kai service, mobile. Shak ho to session.
### Q12.1
```ts
const pehchano = (b: Buffer): "png" | "jpg" | null => {
  const h = b.subarray(0, 4).toString("hex");
  return h === "89504e47" ? "png" : h.startsWith("ffd8ff") ? "jpg" : null;
};
console.log(pehchano(Buffer.from([0xff, 0xd8, 0xff, 0xe0])),
            pehchano(Buffer.from("hello")));
```
### Q12.2
`upload.array("photo", 3)`, files `req.files` mein. `limits.files: 3` bhi.
### Q12.3
`multer.diskStorage` ya seedha stream: `pipeline(req, fileYaS3)`. RAM mein sirf ek tukda.
### Q12.4
Server ek khaas link banata hai (5 minute ka), browser **seedha S3** ko file deta hai. Server ka bojh zero.
### Q12.5
```ts norun
app.get("/photo/:id", login, async (req, res) => {
  const p = await meriPhoto(req.params.id, res.locals.user.id);
  if (!p) return res.sendStatus(404);
  res.sendFile(p.naam, { root: "uploads" });
});
```
### Q13.1
```ts file=server.ts
import express from "express";
const app = express();
app.get("/ghadi", (req, res) => {
  res.writeHead(200, { "content-type": "text/event-stream" });
  let n = 0;
  const t = setInterval(() => {
    res.write(`id: ${++n}\ndata: tik ${n}\n\n`);
    if (n === 3) res.end();
  }, 10);
  res.on("close", () => clearInterval(t));
});
app.listen(process.env.PORT ?? 3000);
```
```try
GET /ghadi
```
`clearInterval` bhoole to user gaya, ghadi chalti rahi: leak.
### Q13.2
```ts
class Kamre<T> {
  #sab = new Map<string, Set<T>>();
  jodo(k: string, x: T) {
    if (!this.#sab.has(k)) this.#sab.set(k, new Set());
    this.#sab.get(k)!.add(x);
  }
  nikaalo(x: T) {
    for (const [k, s] of this.#sab)
      if (s.delete(x) && !s.size) this.#sab.delete(k);
  }
  log(k: string, chhod?: T) {
    return [...(this.#sab.get(k) ?? [])].filter((x) => x !== chhod);
  }
}
const k = new Kamre<string>();
k.jodo("5A", "riya"); k.jodo("5A", "om"); k.jodo("5B", "ali");
console.log(k.log("5A", "riya"));
```
`ws.on("close", () => kamre.nikaalo(ws))` mat bhoolna.
### Q13.3
```js norun
const es = new EventSource("/ai");
es.onmessage = (e) => { div.textContent += JSON.parse(e.data).shabd + " "; };
es.addEventListener("khatam", () => es.close());
```
`close` na kiya to browser khud dobara jodega aur sab phir se!
### Q13.4
```ts norun
const zinda = new WeakSet<WebSocket>();
wss.on("connection", (ws) => {
  zinda.add(ws);
  ws.on("pong", () => zinda.add(ws));
});
setInterval(() => {
  for (const ws of wss.clients) {
    if (!zinda.has(ws)) { ws.terminate(); continue; }
    zinda.delete(ws);
    ws.ping();
  }
}, 30_000);
```
### Q13.5
Score: SSE. Chat: WebSocket. AI jawab: SSE. Notification: SSE, ya bahut kam ho to 1 minute ki polling bhi chalegi.
### Q14.1
```ts file=server.ts
import express from "express";
import pg from "pg";
const db = new pg.Pool({ connectionString: process.env.DATABASE_URL });
await db.query(`CREATE TABLE IF NOT EXISTS jobs (id int GENERATED ALWAYS
  AS IDENTITY PRIMARY KEY, haal text NOT NULL DEFAULT 'naya')`);
const app = express();
app.post("/report", async (req, res) => {
  const { rows } = await db.query(
    "INSERT INTO jobs DEFAULT VALUES RETURNING id");
  res.status(202).location(`/jobs/${rows[0].id}`).json(rows[0]);
});
app.get("/jobs/:id", async (req, res) => {
  const { rows } = await db.query(
    "SELECT * FROM jobs WHERE id = $1", [Number(req.params.id) || 0]);
  rows[0] ? res.json(rows[0]) : res.sendStatus(404);
});
app.listen(process.env.PORT ?? 3000);
```
```try
POST /report | show: location
GET /jobs/1
```
### Q14.2
Ghadi se job banao jiska naam unique ho: `INSERT ... ('report:2027-01-05') ON CONFLICT DO NOTHING`. Dono server koshish karein, ek hi banega.
### Q14.3
Pehle `sent(job_id UNIQUE)` mein daalo; 0 row = pehle bhej chuke. Email company ko bhi idempotency key do. 100% "theek ek baar" mushkil hai, isliye do baar se nuksaan na ho.
### Q14.4
```sql norun
UPDATE jobs SET haal = 'naya', koshish = 0, kab = now() WHERE haal = 'mara';
```
### Q14.5
Order aur "yeh khabar bhejni hai" dono ek hi database, ek hi transaction mein. Peeche ka worker khabar bhejta hai. Isliye order bana par khabar gayab, yeh ho hi nahi sakta.
### Q15.1
Toota access control (kiska hai jaancho), injection (`$1`, Zod), kamzor login (argon2, rate limit), galat settings (helmet), purane packages (`npm audit`).
### Q15.2
error: koi uthe. warn: ajeeb par chal raha. info: zaroori ghatna (order bana). debug: sirf seekhte/dhoondhte waqt.
### Q15.3
User de `http://169.254.169.254/...` (cloud ki chaabi wala andar ka pata) ya `localhost`. Bachav: sirf tay domains; IP nikaal kar private range roko, redirect band, alag network.
### Q15.4
```ts norun
app.get("/healthz", (req, res) => { res.send("zinda"); });
app.get("/readyz", async (req, res) => {
  try { await db.query("SELECT 1"); res.send("taiyaar"); }
  catch { res.status(503).send("database nahi"); }
});
```
healthz fail = restart karo. readyz fail = abhi traffic mat bhejo. healthz mein database mat jaancho, warna DB gira to saare server restart!
### Q15.5
```ts
const bura = JSON.parse('{"__proto__": {"admin": true}}');
const milao = (a: any, b: any) => {
  for (const k in b)
    if (typeof b[k] === "object") milao(a[k] ??= {}, b[k]); else a[k] = b[k];
};
milao({}, bura);
console.log("sab admin?", ({} as any).admin);
delete (Object.prototype as any).admin;
```
Har object admin ban gaya! Zod se jaancho, gehra merge khud mat likho, `Object.create(null)` ya `Map`.
### R3.1
Nahi, base64 hai, koi bhi padh lega. Sirf badal nahi sakta.
### R3.2
Doosre ki cheez id badal kar dekhna. Har query mein maalik ki shart.
### R3.3
User khud likh kar bhejta hai.
### R3.4
SSE: server hi lagataar bolta hai. User ka sawaal aam POST.
### R3.5
Worker beech mein mar sakta hai, job dobara chalega.
### R3.6
Password, token/API key, card number (aur bina zaroorat niji jaankari).
### P3
```ts file=quiz.ts
import { z } from "zod";

export const Aaya = z.discriminatedUnion("type", [
  z.strictObject({ type: z.literal("jawab"), v: z.string().max(50) }),
]);
export type Gaya =
  | { type: "sawaal"; text: string }
  | { type: "board"; board: Record<string, number> }
  | { type: "galti"; text: string };

export class Quiz {
  #score = new Map<string, number>();
  #sahi: string | null = null;
  sawaal(text: string, sahi: string): Gaya {
    this.#sahi = sahi;
    return { type: "sawaal", text };              // sahi jawab bahar nahi
  }
  jawab(naam: string, v: string): { sabko: boolean; m: Gaya } {
    if (this.#sahi === null)
      return { sabko: false, m: { type: "galti", text: "pehle hi khatam" } };
    if (v.trim() !== this.#sahi)
      return { sabko: false, m: { type: "galti", text: "galat jawab" } };
    this.#sahi = null;
    this.#score.set(naam, (this.#score.get(naam) ?? 0) + 10);
    return { sabko: true, m: this.board() };
  }
  board(): Gaya {
    return { type: "board", board: Object.fromEntries(this.#score) };
  }
}
```
```ts file=server-ws.ts
import { jwtVerify } from "jose";
import { WebSocket, WebSocketServer } from "ws";
import { Aaya, Quiz, type Gaya } from "./quiz.ts";

export function chalao(key: Uint8Array) {
  const quiz = new Quiz();
  const wss = new WebSocketServer({ port: 0, maxPayload: 1024 });
  const ek = (ws: WebSocket, m: Gaya) => ws.send(JSON.stringify(m));
  const sab = (m: Gaya) => {
    for (const c of wss.clients) if (c.readyState === WebSocket.OPEN) ek(c, m);
  };
  wss.on("connection", async (ws, req) => {
    let naam = "";
    const ginti: number[] = [];
    ws.on("error", () => ws.terminate());
    ws.on("message", (d) => {
      const ab = Date.now();
      while (ginti[0]! < ab - 1000) ginti.shift();
      if (ginti.push(ab) > 5) return ws.close(1008, "bahut tez");
      if (!naam) return;
      let m;
      try { m = Aaya.parse(JSON.parse(String(d))); }
      catch { return ek(ws, { type: "galti", text: "message galat" }); }
      const r = quiz.jawab(naam, m.v);
      r.sabko ? sab(r.m) : ek(ws, r.m);
    });
    try {
      const t = new URL(req.url!, "http://x").searchParams.get("token") ?? "";
      naam = (await jwtVerify(t, key, { algorithms: ["HS256"] })).payload.sub!;
    } catch {
      ek(ws, { type: "galti", text: "token galat" });
      return ws.close(1008);
    }
  });
  return { wss, poochho: (q: string, a: string) => sab(quiz.sawaal(q, a)) };
}
```
```ts
import { SignJWT } from "jose";
import { once } from "node:events";
import { setTimeout as ruko } from "node:timers/promises";
import { WebSocket } from "ws";
import type { Gaya } from "./quiz.ts";
import { chalao } from "./server-ws.ts";

const key = new TextEncoder().encode("seekhne-wali-chaabi-32-akshar-lambi");
const { wss, poochho } = chalao(key);
await once(wss, "listening");
const { port } = wss.address() as { port: number };

const dikhao = (m: Gaya) => m.type === "board"
  ? Object.entries(m.board).map((x) => x.join(" ")).join(", ") : m.text;
async function jodo(naam: string, token?: string) {
  token ??= await new SignJWT().setProtectedHeader({ alg: "HS256" })
    .setSubject(naam).setExpirationTime("1h").sign(key);
  const ws = new WebSocket(`ws://localhost:${port}?token=${token}`);
  ws.on("message", (d) => {
    const m: Gaya = JSON.parse(String(d));
    console.log(`[${naam}] ${m.type}: ${dikhao(m)}`);
  });
  await once(ws, "open");
  await ruko(30);
  return ws;
}
const riya = await jodo("Riya"), om = await jodo("Om");
poochho("6 x 7 ?", "42");
await ruko(30);
riya.send('{"type":"jawab","v":"42"}');
await ruko(30);
om.send('{"type":"jawab","v":"42"}');
await ruko(30);
await jodo("Aman", "nakli");
om.send("kachra{");
await ruko(30);
for (let i = 0; i < 8; i++) om.send("spam");
const [code, wajah] = await once(om, "close");
console.log("Om band:", code, String(wajah));
riya.close(); wss.close();
```
**Extra:** score naam (token) se juda hai, connection se nahi. Isliye dobara jude to wahi score; `connection` par `ek(ws, quiz.board())` bhej do. Token URL mein logs mein reh sakta hai: asli app mein cookie, ya pehla message token ho.
