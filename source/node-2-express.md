# Part 2: Express se API

## 6. Express: raaste

### Kahani
Pichhle chapter mein har darwaza khud banaya. **Express** = taiyaar building: "is raaste par yeh aadmi baithega".

### Matlab kya hai
- `app.get("/saaman/:id", (req, res) => ...)`.
- `req.params` (raasta), `req.query` (`?q=`), `req.body` (JSON).
- `app.use(express.json())` = body khud khol do.
- `Router` = ek vishay ke raaste alag file mein.
- **REST**: naam se raasta (`/saaman`), kaam method se (GET, POST, PATCH, DELETE).

### Code
```ts file=saaman.ts
import { Router } from "express";

type Saaman = { id: number; naam: string; rs: number };
const sab = new Map<number, Saaman>([[1, { id: 1, naam: "pen", rs: 10 }]]);
let agla = 2;

export const saaman = Router();

saaman.get("/", (req, res) => {
  const had = Number(req.query.max ?? Infinity);
  res.json([...sab.values()].filter((s) => s.rs <= had));
});
saaman.get("/:id", (req, res) => {
  const s = sab.get(Number(req.params.id));
  if (!s) return res.status(404).json({ error: "nahi mila" });
  res.json(s);
});
saaman.post("/", (req, res) => {
  const s = { id: agla++, naam: req.body.naam, rs: req.body.rs };
  sab.set(s.id, s);
  res.status(201).location(`/saaman/${s.id}`).json(s);
});
saaman.delete("/:id", (req, res) => {
  res.sendStatus(sab.delete(Number(req.params.id)) ? 204 : 404);
});
```

```ts file=server.ts
import express from "express";
import { saaman } from "./saaman.ts";

const app = express();
app.use(express.json());
app.use("/saaman", saaman);
app.listen(process.env.PORT ?? 3000, () => console.log("Chalu"));
```

```try
POST /saaman {"naam": "bag", "rs": 500} | show: location
GET /saaman?max=100
GET /saaman/7
DELETE /saaman/2
```

### Line by line
- `app.use("/saaman", saaman)`: router ke andar `/` ka matlab `/saaman`.
- `return res...` = aage mat jao, warna do jawab.
- 204 = ho gaya, dikhane ko kuch nahi.

### Galti mat karna
Raaston ka **kram** zaroori: `/:id` pehle likha aur `/sasta` baad mein, to `sasta` ko id samjha jayega. Khaas pehle, aam baad mein. Aur `req.params` hamesha **text** hai.

### Yaad rakho
Raasta = cheez, method = kaam.

### Practice
Q6.1 `PATCH /saaman/:id` sirf bheji hui cheezein badle.
Q6.2 `GET /saaman/sasta` sabse sasti cheez. Kahan likhoge?
Q6.3 Pagination: `?page=2&size=1`, jawab mein kul ginti bhi.
Q6.4 REST ke raaste socho: school ke bachche aur unke marks.
Q6.5 PUT aur PATCH ka farak. "Idempotent" kya?

## 7. Middleware: beech ke chowkidar

### Kahani
Airport: ticket jaanch → security → passport → plane. Har counter: aage jaane do (`next()`) ya rok do. **Middleware** wahi counters hain, line mein.

### Matlab kya hai
- `(req, res, next) => {...}`. `next()` = aage bhejo.
- `app.use(m)` = sab par. `app.get("/x", m, kaam)` = sirf yahan.
- `res.locals` = agle counter ke liye parchi.
- `res.on("finish", ...)` = jawab jaane ke baad.

### Code
```ts file=server.ts
import express, { type RequestHandler } from "express";
import { randomUUID } from "node:crypto";

const log: RequestHandler = (req, res, next) => {
  res.locals.rid = req.get("x-request-id") ?? randomUUID();
  res.on("finish", () =>
    console.log(res.locals.rid, req.method, req.originalUrl, res.statusCode));
  next();
};
const chaabi = (sahi: string): RequestHandler => (req, res, next) => {
  if (req.get("x-chaabi") !== sahi)
    return res.status(401).json({ error: "chaabi galat" });
  next();
};

const app = express();
app.use(log);
app.get("/", (req, res) => res.send("Sab dekh sakte hain"));
app.get("/tijori", chaabi("khul-ja"), (req, res) => res.send("Sona!"));
app.use((req, res) => res.status(404).json({ error: "raasta nahi" }));
app.listen(process.env.PORT ?? 3000);
```

```try
GET / | x-request-id: r1
GET /tijori | x-request-id: r2
GET /tijori | x-request-id: r3 | x-chaabi: khul-ja
GET /kahin | x-request-id: r4
```

### Line by line
- `chaabi("khul-ja")` = middleware **banane wala** function (closure!).
- Aakhri `app.use` = koi raasta na mila to yahan.
- Request id se ek request ki poori kahani logs mein milti hai.

### Galti mat karna
`next()` bhoole = request latak gayi. `next()` ke baad jawab bhi bheja = do jawab. Aur `express.json()` raaston ke **baad** lagaya to `req.body` undefined.

### Yaad rakho
Line mein counters. Aage bhejo ya roko.

### Practice
Q7.1 Middleware jo har jawab mein `x-power: chai` header lagaye.
Q7.2 Rate limit khud banao: ek IP se 10 second mein 3 request.
Q7.3 Sirf raat ko band: `band(kab)` middleware, 503.
Q7.4 `cors` kya karta hai? Kab chahiye?
Q7.5 Kitna waqt laga, `x-ms` header mein. `finish` mein header kyun nahi laga sakte?

## 8. Jaanch aur Errors

### Kahani
Har kamre mein alag fire brigade nahi hoti. **Ek** hoti hai, sab wahin phone karte hain. Error bhi ek hi jagah sambhalo.

### Matlab kya hai
- **Zod** se body, query, params jaancho.
- Express 5: `async` function mein `throw` = khud error handler tak. (Express 4 mein nahi tha!)
- **Error handler** = 4 parameter wala middleware, **sabse aakhir** mein.
- Do tarah: **ummeed wali** (404, 409: saaf batao), **bug** (500: log karo, user ko sirf "gadbad").

### Code
```ts file=error.ts
import type { ErrorRequestHandler } from "express";
import { z } from "zod";

export class AppError extends Error {
  readonly status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}
export const errors: ErrorRequestHandler = (e, req, res, next) => {
  if (res.headersSent) return next(e);
  if (e instanceof z.ZodError)
    return res.status(400).json({ error: "galat data",
      kahan: e.issues.map((i) => `${i.path.join(".")}: ${i.message}`) });
  if (e instanceof AppError)
    return res.status(e.status).json({ error: e.message });
  if (e.type === "entity.parse.failed")
    return res.status(400).json({ error: "JSON toota hai" });
  console.error("BUG:", e.message);
  res.status(500).json({ error: "hamari taraf gadbad" });
};
```

```ts file=server.ts
import express from "express";
import { z } from "zod";
import { AppError, errors } from "./error.ts";

const Naya = z.strictObject({
  naam: z.string().trim().min(2, "kam se kam 2 akshar"),
  rs: z.number().positive("0 se zyada"),
});
const app = express();
app.use(express.json({ limit: "10kb" }));

app.post("/saaman", async (req, res) => {
  const s = Naya.parse(req.body);
  if (s.naam === "pen") throw new AppError(409, "pen pehle se hai");
  res.status(201).json(s);
});
app.get("/bug", async () => { throw new Error("password=123 leak!"); });
app.use(errors);
app.listen(process.env.PORT ?? 3000);
```

```try
POST /saaman {"naam": " bag ", "rs": 500}
POST /saaman {"naam": "b", "rs": -5}
POST /saaman {"naam": "pen", "rs": 5}
POST /saaman {toota
GET /bug
```

### Line by line
- `strictObject` = anjaan khaane bhi mana (`admin: true` chupke se nahi ghusega).
- Bug ka asli message sirf hamari screen par, user ko nahi.
- Handler se `throw`, sambhalna ek hi jagah.

### Galti mat karna
User ko `e.stack` ya database ka error kabhi mat bhejo, chor ko naksha mil jaata hai. Aur `catch (e) {}` khaali = bug hamesha ke liye chhupa.

### Yaad rakho
Darwaze par Zod, ant mein ek error handler.

### Practice
Q8.1 `jaancho(schema)` middleware jo `req.body` jaanche.
Q8.2 Query ke liye schema: `page` (default 1), `sort` sirf do me se ek.
Q8.3 `id` param UUID hona chahiye, warna 400.
Q8.4 `process.on("unhandledRejection")`: kya karna chahiye, kyun?
Q8.5 Error ka standard shakl (Problem Details, RFC 9457) mein badlo.

## 9. PostgreSQL ke saath

### Kahani
Ab tak data RAM mein tha, server band to sab gaya. Ab munshi (PostgreSQL) ko do.

### Matlab kya hai
- `npm i pg`. `Pool` = pehle se khule connection.
- `pool.query("... $1", [value])`: hamesha `$1`, kabhi text jod kar nahi.
- Transaction: **ek hi** client: `pool.connect()` → BEGIN → COMMIT/ROLLBACK → `release()`.
- Teen parat: **raasta** (HTTP) → **service** (niyam) → **repo** (SQL).

### Code
```ts file=db.ts
import pg from "pg";

pg.types.setTypeParser(20, Number);            // bigint/count text aata hai
export const pool = new pg.Pool({
  connectionString: process.env.DATABASE_URL, max: 10 });

export async function transaction<T>(
  kaam: (c: pg.PoolClient) => Promise<T>): Promise<T> {
  const c = await pool.connect();
  try {
    await c.query("BEGIN");
    const r = await kaam(c);
    await c.query("COMMIT");
    return r;
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally { c.release(); }
}
```

```ts file=khaata.ts
import { pool, transaction } from "./db.ts";

export type Khaata = { naam: string; rs: number };
export const sab = async () =>
  (await pool.query<Khaata>("SELECT * FROM khaata ORDER BY naam")).rows;

export const bhejo = (se: string, ko: string, rs: number) =>
  transaction(async (c) => {
    const a = await c.query(
      "UPDATE khaata SET rs = rs - $1 WHERE naam = $2 AND rs >= $1", [rs, se]);
    if (!a.rowCount) throw new Error("paise kam ya naam galat");
    const b = await c.query(
      "UPDATE khaata SET rs = rs + $1 WHERE naam = $2", [rs, ko]);
    if (!b.rowCount) throw new Error("lene wala nahi mila");
  });
```

```ts file=server.ts
import express from "express";
import { pool } from "./db.ts";
import { bhejo, sab } from "./khaata.ts";

await pool.query(`
  DROP TABLE IF EXISTS khaata;
  CREATE TABLE khaata (naam text PRIMARY KEY, rs int NOT NULL);
  INSERT INTO khaata VALUES ('Riya', 150), ('Om', 0)`);

const app = express();
app.use(express.json());
app.get("/khaata", async (req, res) => { res.json(await sab()); });
app.post("/bhejo", async (req, res) => {
  const { se, ko, rs } = req.body;
  try { await bhejo(se, ko, rs); res.sendStatus(204); }
  catch (e) { res.status(409).json({ error: (e as Error).message }); }
});
app.listen(process.env.PORT ?? 3000);
```

```try
POST /bhejo {"se": "Riya", "ko": "Om", "rs": 100}
POST /bhejo {"se": "Riya", "ko": "Kabir", "rs": 10}
POST /bhejo {"se": "Riya", "ko": "Om", "rs": 100}
GET /khaata
```

### Line by line
- `AND rs >= $1` = jaanch aur ghatana ek hi hukum mein, do request saath aayein to bhi sahi.
- Kabir nahi mila → `throw` → ROLLBACK → Riya ke 10 wapas.
- `release()` `finally` mein. Bhoole to pool khatam.

### Galti mat karna
Transaction mein `pool.query` mat use karo! Har baar alag connection mil sakta hai, BEGIN kisi aur par, UPDATE kisi aur par. Transaction mein hamesha `c`.

### Yaad rakho
`$1` hamesha. Transaction = ek client.

### Practice
Q9.1 `notes` API: banao, list, hatao. SQL wali.
Q9.2 Unique toota (code `23505`) to 409.
Q9.3 PATCH: sirf bheje khaane badlo, `COALESCE` se.
Q9.4 Migration runner: `migrations/001_x.sql` files kram se, ek hi baar.
Q9.5 ORM (Prisma, Drizzle) kab, seedha SQL kab?

## 10. MongoDB ke saath

### Kahani
Wahi dhaba, bas munshi ki jagah files wala godaam.

### Matlab kya hai
- `npm i mongodb`. Poori app mein **ek** `MongoClient`.
- `db.collection<Type>("posts")` = types ke saath.
- `ObjectId` text se banta hai, galat text par error. `ObjectId.isValid`.
- **Mongoose** = schema wali library, bahut projects mein milegi.

### Code
```ts file=server.ts
import express from "express";
import { MongoClient, ObjectId } from "mongodb";
import { z } from "zod";

const db = new MongoClient(process.env.MONGO_URL!).db();
type Post = { title: string; likes: number; tags: string[] };
const posts = db.collection<Post>("posts");
await posts.createIndex({ tags: 1, likes: -1 });

const Naya = z.object({
  title: z.string().min(1), tags: z.array(z.string()).max(5).default([]) });

const app = express();
app.use(express.json());
app.param("id", (req, res, next, id) =>
  ObjectId.isValid(id) ? next() : res.status(400).json({ error: "id galat" }));

app.post("/posts", async (req, res) => {
  const p = { ...Naya.parse(req.body), likes: 0 };
  const { insertedId } = await posts.insertOne(p);
  res.status(201).json({ id: insertedId, title: p.title });
});
app.post("/posts/:id/like", async (req, res) => {
  const p = await posts.findOneAndUpdate({ _id: new ObjectId(req.params.id) },
    { $inc: { likes: 1 } }, { returnDocument: "after" });
  if (!p) return res.sendStatus(404);
  res.json({ likes: p.likes });
});
app.get("/posts", async (req, res) => {
  const tag = z.string().optional().parse(req.query.tag);
  res.json(await posts.find(tag ? { tags: tag } : {})
    .project({ _id: 0 }).sort({ likes: -1 }).limit(20).toArray());
});
app.listen(process.env.PORT ?? 3000);
```

```try
POST /posts {"title": "Chai", "tags": ["khana"]} | save: p=id
POST /posts/{p}/like
POST /posts/{p}/like
POST /posts/abc/like
GET /posts?tag=khana
GET /posts?tag=khel
```

### Line by line
- `app.param("id", ...)` = jis raaste mein `:id` hai, pehle yeh jaanch.
- `findOneAndUpdate` = badlo aur naya dikhao, ek jhatke mein.

### Galti mat karna
**NoSQL injection:** login mein `{ email, password: req.body.password }` aur user ne bheja `{"password": {"$ne": ""}}` = "password khaali nahi hai" = sab khul gaya! Zod se `z.string()` pakka karo, object aane hi mat do.

### Yaad rakho
Ek client. ObjectId jaancho. Zod se text pakka.

### Practice
Q10.1 Comment jodo: post ke andar aakhri 3 aur alag collection.
Q10.2 `?after=<id>` wali keyset pagination.
Q10.3 Injection wala hamla dikhao aur Zod se roko.
Q10.4 Tag ke hisaab se kul likes, aggregation API.
Q10.5 Mongoose aur seedha driver: farak.

## Revision Test 2

R2.1 Express mein error handler kahan aur kitne parameter?
R2.2 401 aur 403 ka farak.
R2.3 Transaction mein `pool.query` kyun nahi?
R2.4 `z.strictObject` kis hamle se bachata hai?
R2.5 Middleware ka kram: json, log, auth, raaste, 404, error.
R2.6 `req.params.id === 5` hamesha jhooth. Kyun?

## Project 2: Dukaan API

**Goal:** PostgreSQL wali poori dukaan: saaman, order, stock.

**Kaise dikhega:**

```text
POST /orders {"grahak":"Riya","items":[{"id":1,"kitne":2}]}
                                      -> 201 kul 20
POST /orders {"grahak":"Om","items":[{"id":1,"kitne":99}]}
                                      -> 409 pen: stock kam (3 bache)
GET  /orders/1                        -> items ke saath
```

**Niyam:**

- Order = stock ghatao + order + items, **ek transaction**.
- Do log aakhri pen saath maangein to ek ko hi mile.
- Bikte waqt ka daam order mein likho.
- Zod, ek error handler, teen parat (raasta, service, SQL).

**Steps:**

1. Tables. 2. `db.ts` aur `transaction`.
3. `orderKaro` service. 4. Raaste. 5. Errors.

**Extra challenge:** `Idempotency-Key` header: same key dobara aaye to naya order na bane, purana jawab mile.
