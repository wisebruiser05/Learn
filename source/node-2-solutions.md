### Q6.1
```ts file=server.ts
import express from "express";
const sab = new Map([[1, { id: 1, naam: "pen", rs: 10 }]]);
const app = express();
app.use(express.json());
app.patch("/saaman/:id", (req, res) => {
  const s = sab.get(Number(req.params.id));
  if (!s) return res.sendStatus(404);
  const { naam = s.naam, rs = s.rs } = req.body;
  sab.set(s.id, { ...s, naam, rs });
  res.json(sab.get(s.id));
});
app.listen(process.env.PORT ?? 3000);
```
```try
PATCH /saaman/1 {"rs": 12, "id": 99}
```
`id: 99` ka asar nahi: sirf jo khaane humne chune.
### Q6.2
```ts norun
saaman.get("/sasta", (req, res) => {
  const [s] = [...sab.values()].sort((a, b) => a.rs - b.rs);
  res.json(s ?? null);
});
```
`/:id` se **pehle**.
### Q6.3
```ts file=server.ts
import express from "express";
const sab = ["pen", "bag", "copy"];
const app = express();
app.get("/saaman", (req, res) => {
  const page = Math.max(1, Number(req.query.page) || 1);
  const size = Math.min(100, Math.max(1, Number(req.query.size) || 20));
  const se = (page - 1) * size;
  res.json({ data: sab.slice(se, se + size), kul: sab.length, page });
});
app.listen(process.env.PORT ?? 3000);
```
```try
GET /saaman?page=2&size=1
```
Size ki had na ho to koi `size=10000000` bhejega.
### Q6.4
`GET /bachche`, `GET /bachche/5`, `GET /bachche/5/marks`, `POST /bachche/5/marks`, `DELETE /marks/88`. Raaste mein kaam ka naam (`/getMarks`) nahi.
### Q6.5
PUT = poori cheez badlo. PATCH = kuch hissa. Idempotent = 10 baar karo, nateeja ek baar jaisa: GET, PUT, DELETE haan; POST nahi.
### Q7.1
```ts file=server.ts
import express from "express";
const app = express();
app.use((req, res, next) => { res.set("x-power", "chai"); next(); });
app.get("/", (req, res) => res.send("hi"));
app.listen(process.env.PORT ?? 3000);
```
```try
GET / | show: x-power
```
### Q7.2
```ts file=server.ts
import express, { type RequestHandler } from "express";
const had = (n: number, ms: number): RequestHandler => {
  const aaye = new Map<string, number[]>();
  return (req, res, next) => {
    const ab = Date.now(), ip = req.ip ?? "?";
    const l = (aaye.get(ip) ?? []).filter((t) => ab - t < ms);
    if (l.length >= n)
      return res.status(429).set("retry-after", String(ms / 1000)).send("ruko");
    aaye.set(ip, [...l, ab]);
    next();
  };
};
const app = express();
app.use(had(3, 10_000));
app.get("/", (req, res) => res.send("ok"));
app.listen(process.env.PORT ?? 3000);
```
```try
GET /
GET /
GET /
GET / | show: retry-after
```
Kai server hon to ginti Redis mein. Taiyaar: `express-rate-limit`.
### Q7.3
```ts norun
const band = (ghanta: () => number): RequestHandler => (req, res, next) =>
  ghanta() >= 22 || ghanta() < 6
    ? res.status(503).send("Subah aana") : next();
app.use(band(() => new Date().getHours()));
```
Waqt function se liya, isliye test mein nakli waqt de sakte ho.
### Q7.4
Browser doosri site ka jawab tabhi dikhata hai jab server ijaazat de. Frontend `localhost:5173`, API `:3000`: tab chahiye. `cors({ origin: "https://meri-site.in" })`, sabke liye `*` soch kar.
### Q7.5
`finish` tab aata hai jab headers ja chuke. Isliye jawab bhejne se theek pehle:
```ts file=server.ts
import express from "express";
const app = express();
app.use((req, res, next) => {
  const t = performance.now(), asli = res.writeHead;
  res.writeHead = function (this: typeof res, ...a: any[]) {
    res.setHeader("x-ms-hai", String(performance.now() - t >= 0));
    return asli.apply(this, a as never);
  } as typeof res.writeHead;
  next();
});
app.get("/", (req, res) => res.send("ok"));
app.listen(process.env.PORT ?? 3000);
```
```try
GET / | show: x-ms-hai
```
(Yahan sirf "hai" dikhaya kyunki waqt har baar alag.) Asli duniya mein `Server-Timing` header.
### Q8.1
```ts file=server.ts
import express, { type RequestHandler } from "express";
import { z } from "zod";
const jaancho = (s: z.ZodType): RequestHandler => (req, res, next) => {
  const r = s.safeParse(req.body);
  if (!r.success)
    return res.status(400).json(z.flattenError(r.error).fieldErrors);
  req.body = r.data;
  next();
};
const app = express();
app.use(express.json());
app.post("/x", jaancho(z.object({ n: z.number() })), (req, res) =>
  res.json({ dugna: req.body.n * 2 }));
app.listen(process.env.PORT ?? 3000);
```
```try
POST /x {"n": 4}
POST /x {"n": "4"}
```
### Q8.2
```ts
import { z } from "zod";
const Q = z.object({
  page: z.coerce.number().int().min(1).default(1),
  sort: z.enum(["naam", "rs"]).default("naam"),
});
console.log(Q.parse({ page: "2" }), Q.safeParse({ sort: "drop" }).success);
```
### Q8.3
```ts norun
app.param("id", (req, res, next, id) => {
  z.uuid().parse(id);          // galat to ZodError -> error handler -> 400
  next();
});
```
### Q8.4
Log karo aur process **band** karo (exit 1), manager (Docker, systemd) naya chala dega. Anjaan haal mein chalte rehna zyada khatarnaak.
### Q8.5
```ts norun
res.status(409).type("application/problem+json").json({
  type: "about:blank", title: "Conflict", status: 409,
  detail: "pen pehle se hai", instance: req.originalUrl });
```
### Q9.1
```ts file=server.ts
import express from "express";
import pg from "pg";
const db = new pg.Pool({ connectionString: process.env.DATABASE_URL });
await db.query(`CREATE TABLE IF NOT EXISTS notes (
  id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY, text text NOT NULL)`);
const app = express();
app.use(express.json());
app.get("/notes", async (req, res) => {
  res.json((await db.query("SELECT * FROM notes ORDER BY id")).rows);
});
app.post("/notes", async (req, res) => {
  const r = await db.query(
    "INSERT INTO notes (text) VALUES ($1) RETURNING *", [req.body.text]);
  res.status(201).json(r.rows[0]);
});
app.delete("/notes/:id", async (req, res) => {
  const r = await db.query("DELETE FROM notes WHERE id = $1", [req.params.id]);
  res.sendStatus(r.rowCount ? 204 : 404);
});
app.listen(process.env.PORT ?? 3000);
```
```try
POST /notes {"text": "'); DROP TABLE notes; --"}
GET /notes
DELETE /notes/1
DELETE /notes/1
```
Hamla bas ek ajeeb note ban gaya.
### Q9.2
```ts
import pg from "pg";
const db = new pg.Pool({ connectionString: process.env.DATABASE_URL });
await db.query("CREATE TABLE u (email text UNIQUE)");
const banao = async (email: string) => {
  try { await db.query("INSERT INTO u VALUES ($1)", [email]); return 201; }
  catch (e) {
    if (e instanceof pg.DatabaseError && e.code === "23505") return 409;
    throw e;
  }
};
console.log(await banao("r@x.in"), await banao("r@x.in"));
await db.end();
```
### Q9.3
```ts norun
await pool.query(`UPDATE saaman SET naam = COALESCE($2, naam),
  rs = COALESCE($3, rs) WHERE id = $1 RETURNING *`,
  [id, b.naam ?? null, b.rs ?? null]);
```
Kami: kisi khaane ko jaan-boojh kar NULL nahi kar sakte.
### Q9.4
```ts
import { mkdir, readFile, readdir, writeFile } from "node:fs/promises";
import pg from "pg";
await mkdir("migrations", { recursive: true });
await writeFile("migrations/001_a.sql", "CREATE TABLE a (id int);");
await writeFile("migrations/002_b.sql", "ALTER TABLE a ADD naam text;");

const c = new pg.Client({ connectionString: process.env.DATABASE_URL });
await c.connect();
async function migrate() {
  // do server ek saath na chalayein
  await c.query("SELECT pg_advisory_lock(42)");
  await c.query("CREATE TABLE IF NOT EXISTS hua (naam text PRIMARY KEY)");
  const { rows } = await c.query<{ naam: string }>("SELECT naam FROM hua");
  const hua = new Set(rows.map((r) => r.naam)), naye: string[] = [];
  for (const f of (await readdir("migrations")).sort()) {
    if (hua.has(f)) continue;
    await c.query("BEGIN");
    await c.query(await readFile(`migrations/${f}`, "utf8"));
    await c.query("INSERT INTO hua VALUES ($1)", [f]);
    await c.query("COMMIT");
    naye.push(f);
  }
  await c.query("SELECT pg_advisory_unlock(42)");
  return naye;
}
console.log(await migrate(), await migrate());
await c.end();
```
Beech mein error aaya to process band, connection band, PostgreSQL khud ROLLBACK karta hai.
### Q9.5
ORM: bahut saari saral CRUD, types khud, migrations saath. Seedha SQL: report, window functions, tezi. Aksar dono saath. SQL aana har haal mein zaroori.
### Q10.1
```ts norun
await comments.insertOne({ post: _id, naam, text, kab: new Date() });
await posts.updateOne({ _id }, { $inc: { kulComments: 1 },
  $push: { aakhri: { $each: [{ naam, text }], $slice: -3 } } });
```
### Q10.2
```ts
import { MongoClient, type ObjectId } from "mongodb";
const client = new MongoClient(process.env.MONGO_URL!);
const c = client.db().collection<{ n: number }>("p");
await c.insertMany([1, 2, 3, 4, 5].map((n) => ({ n })));
const page = (after?: ObjectId) =>
  c.find(after ? { _id: { $gt: after } } : {}).sort({ _id: 1 }).limit(2)
    .toArray();
const p1 = await page(), p2 = await page(p1.at(-1)!._id);
console.log(p1.map((x) => x.n), p2.map((x) => x.n));
await client.close();
```
### Q10.3
```ts
import { MongoClient } from "mongodb";
import { z } from "zod";
const client = new MongoClient(process.env.MONGO_URL!);
const u = client.db().collection("u");
await u.insertOne({ email: "r@x.in", pin: "1234" });
const body = JSON.parse('{"email": "r@x.in", "pin": {"$ne": ""}}');
console.log("bina jaanch:", (await u.findOne(body)) !== null);
const Login = z.object({ email: z.email(), pin: z.string() });
console.log("Zod:", Login.safeParse(body).success);
await client.close();
```
(Asli app mein pin seedha nahi, hash. Agla part.)
### Q10.4
```ts norun
app.get("/tags", async (req, res) => {
  res.json(await posts.aggregate([
    { $unwind: "$tags" },
    { $group: { _id: "$tags", likes: { $sum: "$likes" } } },
    { $sort: { likes: -1 } }]).toArray());
});
```
### Q10.5
Mongoose: schema, jaanch, hooks, `populate`, thoda bhaari. Driver: seedha, tez, TypeScript achha, jaanch khud (Zod).
### R2.1
Sabse aakhir, 4 parameter `(err, req, res, next)`. 3 likhe to Express use aam middleware samjhega.
### R2.2
401: pata nahi tum kaun. 403: pata hai, par ijaazat nahi.
### R2.3
Har `pool.query` alag connection le sakta hai.
### R2.4
Mass assignment: chupke se `admin: true` ya `rs: 0` bhejna.
### R2.5
log → json → auth → raaste → 404 → error.
### R2.6
Params text hain: `"5"`. `Number(...)` karo.
### P2
```ts file=db.ts
import pg from "pg";
export const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });
export async function transaction<T>(
  kaam: (c: pg.PoolClient) => Promise<T>): Promise<T> {
  const c = await pool.connect();
  try {
    await c.query("BEGIN");
    const r = await kaam(c);
    await c.query("COMMIT");
    return r;
  } catch (e) { await c.query("ROLLBACK"); throw e; }
  finally { c.release(); }
}
export const banao = () => pool.query(`
  CREATE TABLE IF NOT EXISTS saaman (id int PRIMARY KEY, naam text NOT NULL,
    rs int NOT NULL, stock int NOT NULL CHECK (stock >= 0));
  CREATE TABLE IF NOT EXISTS orders (
    id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY, grahak text NOT NULL,
    kul int NOT NULL, chaabi text UNIQUE);
  CREATE TABLE IF NOT EXISTS items (order_id int REFERENCES orders,
    saaman_id int REFERENCES saaman, kitne int NOT NULL, rs int NOT NULL,
    PRIMARY KEY (order_id, saaman_id));
  INSERT INTO saaman VALUES (1, 'pen', 10, 5), (2, 'bag', 500, 1)
  ON CONFLICT DO NOTHING`);
```
```ts file=orders.ts
import { z } from "zod";
import { pool, transaction } from "./db.ts";

export class AppError extends Error {
  readonly status: number;
  constructor(status: number, m: string) { super(m); this.status = status; }
}
export const Order = z.strictObject({
  grahak: z.string().trim().min(1),
  items: z.array(z.strictObject({
    id: z.number().int(), kitne: z.number().int().positive() })).min(1).max(50),
}).refine((o) => new Set(o.items.map((i) => i.id)).size === o.items.length,
  "ek cheez ek hi baar likho");

export const orderKaro = (o: z.infer<typeof Order>, chaabi: string | null) =>
  transaction(async (c) => {
    if (chaabi) {                                                // extra
      await c.query("SELECT pg_advisory_xact_lock(hashtext($1))", [chaabi]);
      const p = await c.query(
        "SELECT id, kul FROM orders WHERE chaabi = $1", [chaabi]);
      if (p.rows[0]) return { ...p.rows[0], purana: true };
    }
    let kul = 0;
    const lines: [number, number, number][] = [];
    // chhoti id pehle: do order ek doosre mein na atkein (deadlock)
    for (const i of o.items.toSorted((a, b) => a.id - b.id)) {
      const r = await c.query(`UPDATE saaman SET stock = stock - $2
        WHERE id = $1 AND stock >= $2 RETURNING rs`, [i.id, i.kitne]);
      if (!r.rows[0]) {
        const s = await c.query(
          "SELECT naam, stock FROM saaman WHERE id = $1", [i.id]);
        throw s.rows[0]
          ? new AppError(409,
              `${s.rows[0].naam}: stock kam (${s.rows[0].stock} bache)`)
          : new AppError(404, `saaman ${i.id} nahi hai`);
      }
      kul += r.rows[0].rs * i.kitne;
      lines.push([i.id, i.kitne, r.rows[0].rs]);
    }
    const { rows: [n] } = await c.query(`INSERT INTO orders
      (grahak, kul, chaabi) VALUES ($1, $2, $3) RETURNING id, kul`,
      [o.grahak, kul, chaabi]);
    for (const l of lines)
      await c.query("INSERT INTO items VALUES ($1, $2, $3, $4)", [n.id, ...l]);
    return n;
  });

export async function dekho(id: number) {
  const { rows: [o] } = await pool.query(`
    SELECT o.id, o.grahak, o.kul, json_agg(json_build_object(
      'naam', s.naam, 'kitne', i.kitne, 'rs', i.rs) ORDER BY s.id) AS items
    FROM orders o JOIN items i ON i.order_id = o.id
    JOIN saaman s ON s.id = i.saaman_id WHERE o.id = $1 GROUP BY o.id`, [id]);
  if (!o) throw new AppError(404, "order nahi mila");
  return o;
}
```
```ts file=server.ts
import express, { type ErrorRequestHandler } from "express";
import { z } from "zod";
import { banao } from "./db.ts";
import { AppError, Order, dekho, orderKaro } from "./orders.ts";

await banao();
const app = express();
app.use(express.json({ limit: "20kb" }));
app.post("/orders", async (req, res) => {
  const chaabi = req.get("idempotency-key") ?? null;
  const { purana, ...o } = await orderKaro(Order.parse(req.body), chaabi);
  res.status(purana ? 200 : 201).json(o);
});
app.get("/orders/:id", async (req, res) => {
  res.json(await dekho(z.coerce.number().int().parse(req.params.id)));
});
app.use(((e, req, res, next) => {
  if (e instanceof z.ZodError)
    return res.status(400).json({ error: z.prettifyError(e) });
  if (e instanceof AppError)
    return res.status(e.status).json({ error: e.message });
  console.error("BUG:", e.message);
  res.status(500).json({ error: "gadbad" });
}) as ErrorRequestHandler);
app.listen(process.env.PORT ?? 3000);
```
```try
POST /orders {"grahak":"Riya","items":[{"id":1,"kitne":2}]} | idempotency-key: k1
POST /orders {"grahak":"Riya","items":[{"id":1,"kitne":2}]} | idempotency-key: k1
POST /orders {"grahak":"Om","items":[{"id":1,"kitne":99}]}
POST /orders {"grahak":"Om","items":[{"id":2,"kitne":1},{"id":1,"kitne":4}]}
GET /orders/1
GET /orders/77
```
Chautha dekho: 4 pen nahi the to bag bhi nahi kata, poora order wapas. Saabit karo, 10 log ek saath aakhri bag par:
```ts
import { pool } from "./db.ts";
import { orderKaro } from "./orders.ts";
const r = await Promise.allSettled(Array.from({ length: 10 }, (_, i) =>
  orderKaro({ grahak: `g${i}`, items: [{ id: 2, kitne: 1 }] }, null)));
console.log("mile:", r.filter((x) => x.status === "fulfilled").length);
await pool.end();
```
