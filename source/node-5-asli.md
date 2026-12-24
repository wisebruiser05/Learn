# Part 5: Asli Project

## 21. API ka naksha: OpenAPI

### Kahani
Naya ghar ban raha hai. Bijli wala, plumber aur badhai alag-alag din aate hain, phir bhi switch deewar mein aur nal sink ke upar hi lagta hai. Kyunki teeno ke haath mein **ek hi naksha** hai. API ka naksha bhi hota hai: usse dekh kar app wale aur server wale ek doosre ka intezaar kiye bina kaam karte hain.

### Matlab kya hai
- **Contract** = pakka vaada: kaunsa raasta, kya bhejna, kya milega, galti kaisi dikhegi.
- **OpenAPI** = yeh vaada likhne ka standard (JSON ya YAML file). Isse docs ka page, client ka code aur tests apne aap ban sakte hain.
- **Zod se OpenAPI** = jaanch wale schema se hi naksha nikaalo. Do jagah likhoge to ek jhooth bolega.
- **Versioning** = `/v1/...`. Purana vaada todna ho to `/v2`, purana kuch mahine saath chale.
- **Pagination** = lambi list tukdon mein. **Cursor** = "is cheez ke baad wale do".
- **Problem Details (RFC 9457)** = galti ki standard shakl: `type`, `title`, `status`, `detail`.
- **Idempotency key** = har kaam ki parchi ka number. Wahi parchi dobara aaye to kaam dobara nahi, purana jawab.

### Code
Sabse pehle schemas. Yahi jaanch bhi hain, yahi naksha bhi:

```ts file=schema.ts
import { z } from "zod";

export const NayaOrder = z.strictObject({
  naam: z.string().trim().min(2).max(50).describe("Kiska order"),
  rs: z.int().positive().max(100_000).describe("Rupaye"),
});
export const Order = z.object({ id: z.int(), naam: z.string(), rs: z.int() });
export const OrderList = z.object({
  data: z.array(Order),
  agla: z.string().nullable().describe("Agle page ka cursor"),
});
export const Page = z.object({
  had: z.coerce.number().int().min(1).max(100).default(20),
  cursor: z.string().max(100).optional(),
});
export const Problem = z.object({
  type: z.string(), title: z.string(), status: z.int(),
  detail: z.string().optional(),
  errors: z.array(z.object({ kahan: z.string(), kya: z.string() })).optional(),
});
```

```ts file=naksha.ts
import { z } from "zod";
import { NayaOrder, Order, OrderList, Page, Problem } from "./schema.ts";

const naam = { NayaOrder, Order, OrderList, Problem };
const schemas = Object.fromEntries(Object.entries(naam).map(([k, s]) => {
  const { $schema, ...shakl } = z.toJSONSchema(s);
  return [k, shakl];
}));
const body = (k: keyof typeof naam, type = "application/json") => ({
  content: { [type]: { schema: { $ref: `#/components/schemas/${k}` } } } });
const galti = (description: string) =>
  ({ description, ...body("Problem", "application/problem+json") });
const query = Object.entries(
  z.toJSONSchema(Page, { io: "input" }).properties ?? {});

export const naksha = {
  openapi: "3.1.1",
  info: { title: "Order API", version: "1.0.0" },
  servers: [{ url: "/v1" }],
  paths: {
    "/orders": {
      get: {
        operationId: "orderList", summary: "Orders, naye pehle",
        parameters: query.map(([name, schema]) =>
          ({ name, in: "query", required: false, schema })),
        responses: {
          200: { description: "Ek page", ...body("OrderList") },
          400: galti("Query galat") },
      },
      post: {
        operationId: "orderBanao", summary: "Naya order",
        parameters: [{ name: "Idempotency-Key", in: "header", required: true,
          schema: { type: "string", minLength: 8, maxLength: 100 } }],
        requestBody: { required: true, ...body("NayaOrder") },
        responses: {
          201: { description: "Ban gaya", ...body("Order") },
          400: galti("Data galat"),
          422: galti("Wahi key, alag data") },
      },
    },
  },
  components: { schemas },
};
```

Naksha sahi hai ya nahi, yeh aankh se nahi, auzaar se jaancho:

```ts
import { writeFile } from "node:fs/promises";
import { naksha } from "./naksha.ts";
await writeFile("openapi.json", JSON.stringify(naksha, null, 2));
console.log(naksha.components.schemas.NayaOrder);
console.log(naksha.paths["/orders"].get.parameters);
```

```vsh
openapi-spec-validator openapi.json
```

Ab server. Order aur parchi **ek hi transaction** mein:

```ts file=orders.ts
import { createHash } from "node:crypto";
import pg from "pg";

export const db = new pg.Pool({ connectionString: process.env.DATABASE_URL });
await db.query(`
  DROP TABLE IF EXISTS orders, parchi;
  CREATE TABLE orders (id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    naam text NOT NULL, rs int NOT NULL);
  CREATE TABLE parchi (key text PRIMARY KEY, hash text NOT NULL,
    jawab jsonb, bana timestamptz NOT NULL DEFAULT now())`);

export type Order = { id: number; naam: string; rs: number };
export class KeyGalat extends Error {}

export async function banao(key: string, o: Omit<Order, "id">) {
  const hash = createHash("sha256").update(JSON.stringify(o)).digest("hex");
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const nayi = await c.query(`INSERT INTO parchi (key, hash) VALUES ($1, $2)
      ON CONFLICT DO NOTHING`, [key, hash]);
    if (!nayi.rowCount) {
      const { rows: [p] } = await c.query(
        "SELECT hash, jawab FROM parchi WHERE key = $1", [key]);
      await c.query("COMMIT");
      if (p.hash !== hash) throw new KeyGalat();
      return { order: p.jawab as Order, purana: true };
    }
    const { rows: [order] } = await c.query<Order>(
      "INSERT INTO orders (naam, rs) VALUES ($1, $2) RETURNING *",
      [o.naam, o.rs]);
    await c.query("UPDATE parchi SET jawab = $2 WHERE key = $1", [key, order]);
    await c.query("COMMIT");
    return { order: order!, purana: false };
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally { c.release(); }
}

export async function list(had: number, cursor?: string) {
  const se = cursor
    ? Number(Buffer.from(cursor, "base64url").toString()) : 2 ** 31 - 1;
  if (!Number.isInteger(se)) return null;
  const { rows } = await db.query<Order>(
    "SELECT * FROM orders WHERE id < $1 ORDER BY id DESC LIMIT $2",
    [se, had + 1]);
  const data = rows.slice(0, had);
  return { data, agla: rows.length > had
    ? Buffer.from(String(data.at(-1)!.id)).toString("base64url") : null };
}
```

```ts file=server.ts
import express, { type ErrorRequestHandler, type Response } from "express";
import { z } from "zod";
import { naksha } from "./naksha.ts";
import { KeyGalat, banao, list } from "./orders.ts";
import { NayaOrder, Page } from "./schema.ts";

type Extra = { errors?: { kahan: string; kya: string }[] };
const problem = (res: Response, status: number, title: string,
                 detail?: string, extra: Extra = {}) =>
  res.status(status).type("application/problem+json").send(JSON.stringify(
    { type: "about:blank", title, status, detail, ...extra }));

const v1 = express.Router();
v1.get("/orders", async (req, res) => {
  const p = Page.parse(req.query);
  const r = await list(p.had, p.cursor);
  if (!r) return problem(res, 400, "Bad Request", "cursor galat hai");
  res.json(r);
});
v1.post("/orders", async (req, res) => {
  const key = req.get("idempotency-key") ?? "";
  if (key.length < 8 || key.length > 100)
    return problem(res, 400, "Bad Request", "Idempotency-Key header do");
  const { order, purana } = await banao(key, NayaOrder.parse(req.body));
  if (purana) res.set("idempotent-replayed", "true");
  res.status(201).location(`/v1/orders/${order.id}`).json(order);
});

const app = express();
app.use(express.json({ limit: "10kb" }));
app.get("/openapi.json", (req, res) => { res.json(naksha); });
app.use("/v1", v1);
app.use((req, res) => { problem(res, 404, "Not Found"); });
app.use(((e, req, res, next) => {
  if (res.headersSent) return next(e);
  if (e instanceof z.ZodError)
    return problem(res, 400, "Bad Request", "data galat", {
      errors: e.issues.map((i) =>
        ({ kahan: i.path.join("."), kya: i.message })) });
  if (e instanceof KeyGalat)
    return problem(res, 422, "Unprocessable Content",
                   "yeh key alag data ke saath aa chuki hai");
  if (e.type === "entity.parse.failed")
    return problem(res, 400, "Bad Request", "JSON toota hai");
  console.error("BUG", e.message);
  problem(res, 500, "Internal Server Error");
}) as ErrorRequestHandler);
app.listen(process.env.PORT ?? 3000);
```

```try
POST /v1/orders {"naam": "Riya", "rs": 50} | idempotency-key: parchi-001
POST /v1/orders {"naam": "Riya", "rs": 50} | idempotency-key: parchi-001 | show: idempotent-replayed
POST /v1/orders {"naam": "Riya", "rs": 999} | idempotency-key: parchi-001 | show: content-type
POST /v1/orders {"naam": "Om", "rs": 70} | idempotency-key: parchi-002
POST /v1/orders {"naam": "Zoya", "rs": 90} | idempotency-key: parchi-003
GET /v1/orders?had=2 | save: c=agla
GET /v1/orders?had=2&cursor={c}
GET /v1/orders?had=500
```

### Line by line
- `z.toJSONSchema` ne `min(2)` ko `minLength: 2` banaya. Zod mein niyam badla to naksha khud badla.
- Doosri baar wahi parchi: order wahi `id` 1, naya nahi bana. (Khaano ka kram badla dikhta hai: `jsonb` kram yaad nahi rakhta, maal wahi hai.) Net tuta, user ne dobara dabaya: ek hi order.
- Wahi parchi par alag data = 422. Client ki galti hai, chupke se maan lena galat hota.
- Do same request **theek ek saath** aayein? `INSERT ... ON CONFLICT` par doosri pehli ke COMMIT tak rukti hai, phir purana jawab padhti hai.
- `had + 1` maanga: ek zyada mila to aage aur hai. `COUNT(*)` ki zaroorat nahi.
- Cursor `id < ...` par chalta hai, isliye 10 lakhve page par bhi tez. `OFFSET` pehle saari rows gin kar chhodta hai, aur beech mein naya order aaya to ek cheez do baar dikhti hai.
- `type: "about:blank"` = koi khaas panna nahi, `title` hi kaafi hai. Apni galtiyon ke liye docs ka link do.

**Client ka code** naksha se banta hai (yahan chalaya nahi):

```sh norun
npx openapi-typescript http://localhost:3000/openapi.json -o api.d.ts
```

**Kya tod-phod hai, kya nahi:**

| Badlav | v1 mein chalega? |
|---|---|
| Jawab mein naya khaana | haan |
| Naya optional input | haan |
| Khaane ka naam ya type badalna, hatana | nahi, v2 |
| Optional ko zaroori karna | nahi, v2 |
| Enum mein naya value **jawab** mein | sambhal kar: purani app toot sakti hai |

Band karne se pehle bata do: `Deprecation` aur `Sunset` headers, email, aur dekho logs mein kaun abhi bhi v1 use karta hai.

### Galti mat karna
Docs alag file mein haath se likhna. Teen hafte mein jhoothi. CI mein do jaanch rakho: naksha valid hai, aur pichhle naksha se tod-phod nahi hui.

Idempotency key ko **user ke saath** jodo (`user_id + key`), warna ek user doosre ki parchi ka jawab padh lega. Aur purani parchiyan kuch din baad mitao.

### Yaad rakho
Ek schema: jaanch bhi, naksha bhi. Paise wali POST par parchi. List par cursor.

### Practice
Q21.1 `GET /orders/{id}` ko naksha mein jodo: path parameter, 200 aur 404.
Q21.2 Batao `v1` mein chalega ya `v2` chahiye: (a) `rs` ko paise mein dena, (b) `note` khaana jodna, (c) `naam` ki had 50 se 20 karna.
Q21.3 `OFFSET` pagination ki do dikkatein. Kab phir bhi theek hai?
Q21.4 `badlaavToda(purana, naya)` likho: jo paths ya methods gayab hue unki list de.
Q21.5 PUT aur DELETE ko parchi kyun nahi chahiye, POST ko kyun chahiye?

## 22. ORM: Drizzle aur Prisma

### Kahani
Riya ko Tamil nahi aati, dukaandaar ko sirf Tamil aati hai. Beech mein ek **dubhashiya** khada hai: Riya apni bhasha mein bolti hai, woh sahi Tamil mein kehta hai. Roz ka saamaan aaraam se aa jaata hai. Par kisi khaas mithai ki bareek baat karni ho to thodi Tamil khud aani chahiye. **ORM** woh dubhashiya hai, Tamil SQL hai.

### Matlab kya hai
- **ORM** = tables ko code ke types se jodne wali library. Tum TypeScript likho, woh SQL bhejta hai.
- **Schema** = tables ka naksha code mein. Isse types aur migration dono nikalte hain.
- **Query builder** = `db.select().from(orders)`: SQL jaisa hi, par types ke saath.
- **Relations** = "grahak ke orders". Ek query mein saath laao.
- **Migration** = database badalne ki number wali files, git mein.
- **Drizzle** = SQL ke bahut paas, chhota. **Prisma** = apni schema file aur apni bhasha, zyada cheezein tay.

### Code
```ts file=schema.ts
import { relations, sql } from "drizzle-orm";
import { check, index, integer, pgTable, text } from "drizzle-orm/pg-core";

const id = integer().primaryKey().generatedAlwaysAsIdentity();
export const grahak = pgTable("grahak", {
  id,
  naam: text().notNull(),
  email: text().notNull().unique(),
});
export const orders = pgTable("orders", {
  id,
  grahakId: integer("grahak_id").notNull().references(() => grahak.id),
  rs: integer().notNull(),
  haal: text({ enum: ["naya", "bheja"] }).notNull().default("naya"),
}, (t) => [
  index("orders_grahak").on(t.grahakId),
  check("rs_sahi", sql`${t.rs} > 0`),
]);

export const grahakRel = relations(grahak, ({ many }) =>
  ({ orders: many(orders) }));
export const ordersRel = relations(orders, ({ one }) => ({
  grahak: one(grahak, { fields: [orders.grahakId], references: [grahak.id] }),
}));
export type Order = typeof orders.$inferSelect;
export type NayaOrder = typeof orders.$inferInsert;
```

Migration ki file `drizzle-kit` banata hai. Woh yahan install nahi hai, isliye command sirf dikhayi hai:

```sh norun
npx drizzle-kit generate --dialect postgresql --schema ./schema.ts
```

Isliye yeh do files humne haath se, usi shakl mein likhi hain. Chalana asli hai:

```sql file=drizzle/0000_shuru.sql
CREATE TABLE "grahak" (
  "id" integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  "naam" text NOT NULL,
  "email" text NOT NULL CONSTRAINT "grahak_email_unique" UNIQUE
);
--> statement-breakpoint
CREATE TABLE "orders" (
  "id" integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  "grahak_id" integer NOT NULL REFERENCES "grahak"("id"),
  "rs" integer NOT NULL CONSTRAINT "rs_sahi" CHECK ("rs" > 0),
  "haal" text DEFAULT 'naya' NOT NULL
);
--> statement-breakpoint
CREATE INDEX "orders_grahak" ON "orders" ("grahak_id");
```

```json file=drizzle/meta/_journal.json
{
  "version": "7",
  "dialect": "postgresql",
  "entries": [
    { "idx": 0, "version": "7", "when": 1767225600000,
      "tag": "0000_shuru", "breakpoints": true }
  ]
}
```

```ts file=db.ts
import { drizzle } from "drizzle-orm/node-postgres";
import { migrate } from "drizzle-orm/node-postgres/migrator";
import * as schema from "./schema.ts";

export const ginti = { sql: [] as string[] };
export const db = drizzle(process.env.DATABASE_URL!, {
  schema, logger: { logQuery: (q) => { ginti.sql.push(q); } } });
await migrate(db, { migrationsFolder: "drizzle" });
```

```ts
import { and, desc, eq, gte, sql } from "drizzle-orm";
import { db } from "./db.ts";
import { grahak, orders } from "./schema.ts";

const naye = await db.insert(grahak).values([
  { naam: "Riya", email: "r@x.in" }, { naam: "Om", email: "o@x.in" },
]).returning();
const [riya, om] = naye;
await db.insert(orders).values([
  { grahakId: riya!.id, rs: 50 }, { grahakId: riya!.id, rs: 200 },
  { grahakId: om!.id, rs: 70 },
]);

console.log(await db.select({ id: orders.id, rs: orders.rs }).from(orders)
  .where(and(eq(orders.grahakId, riya!.id), gte(orders.rs, 100))));

const q = db.select({
  naam: grahak.naam, kul: sql<number>`sum(${orders.rs})::int`,
}).from(grahak).innerJoin(orders, eq(orders.grahakId, grahak.id))
  .groupBy(grahak.id).orderBy(desc(sql`2`));
console.log(await q);
console.log(q.toSQL().sql.replace(/ (from|inner|group|order) /g, "\n  $1 "));
await db.$client.end();
```

Ab sabse mashhoor ORM ki galti, **N+1**, aur uska ilaaj:

```ts
import { eq } from "drizzle-orm";
import { db, ginti } from "./db.ts";
import { orders } from "./schema.ts";

ginti.sql.length = 0;
for (const g of await db.query.grahak.findMany())
  await db.select().from(orders).where(eq(orders.grahakId, g.id));
console.log("loop mein:", ginti.sql.length, "query");

ginti.sql.length = 0;
const sab = await db.query.grahak.findMany({
  columns: { naam: true },
  with: { orders: { columns: { rs: true } } },
});
console.log("with se:", ginti.sql.length, "query");
console.dir(sab, { depth: 4 });

await db.transaction(async (tx) => {
  await tx.update(orders).set({ haal: "bheja" }).where(eq(orders.id, 1));
  await tx.insert(orders).values({ grahakId: 1, rs: -5 });
}).catch((e: Error & { cause?: { code?: string; constraint?: string } }) =>
  console.log(e.cause?.code, e.cause?.constraint));
console.log(await db.select({ haal: orders.haal }).from(orders)
  .where(eq(orders.id, 1)));
await db.$client.end();
```

```ts fail
import type { NayaOrder } from "./schema.ts";
const o: NayaOrder = { grahakId: 1, rs: 50, haal: "gum" };
```

**Prisma** mein wahi cheez. Yahan chalaya nahi gaya:

```text
// prisma/schema.prisma
generator client {
  provider = "prisma-client"
  output   = "../generated"
}
datasource db {
  provider = "postgresql"
}
model Grahak {
  id     Int     @id @default(autoincrement())
  naam   String
  email  String  @unique
  orders Order[]
}
model Order {
  id       Int    @id @default(autoincrement())
  rs       Int
  grahakId Int
  grahak   Grahak @relation(fields: [grahakId], references: [id])
}
```

```ts norun
// npx prisma migrate dev --name shuru && npx prisma generate
import { PrismaPg } from "@prisma/adapter-pg";
import { PrismaClient } from "./generated/client";

const adapter = new PrismaPg({ connectionString: process.env.DATABASE_URL });
const prisma = new PrismaClient({ adapter });
const sab = await prisma.grahak.findMany({
  where: { orders: { some: { rs: { gte: 100 } } } },
  include: { orders: true },
});
```

### Line by line
- `$inferSelect` = padhne ka type, `$inferInsert` = likhne ka (`id` aur `haal` optional). Table badli to types khud badle.
- ``sql`...` `` ke andar `${orders.rs}` column ban jaata hai, aur aam value `$1` parameter banti hai. Isliye injection nahi.
- `toSQL()` dikhata hai asli SQL kya gaya. ORM ho ya na ho, yeh padhna aana chahiye.
- Loop mein 3 query: 1 list ki + 2 grahak ki. 1000 grahak hote to 1001. `with` ne ek hi query mein sab laaya.
- Transaction ka doosra hissa `rs_sahi` CHECK par toota, to pehla `bheja` bhi wapas: haal abhi bhi `naya`.
- Drizzle asli PostgreSQL ki galti ko `e.cause` mein rakhta hai. `23514` = CHECK toota, `23505` = unique, `23503` = foreign key.
- `migrate` ek table mein likhta hai kaunsi file chal chuki. Doosre block mein dobara nahi chali.

Yeh code Drizzle ke `0.45` se hai. Uske naye 1.0 (abhi release candidate) mein relations likhne ka tareeka badla hai (`defineRelations`), docs mein "v1 to v2" dekho.

**Kab kya?**

| Haal | Chuno |
|---|---|
| Aam CRUD, types chahiye | Drizzle ya Prisma |
| SQL achhi aati hai, chhota rakhna hai | Drizzle |
| Team naye logon ki, sab taiyaar chahiye | Prisma |
| Report, window function, `SKIP LOCKED`, badi list | **Raw SQL** (``db.execute(sql`...`)`` ya `pg`) |

### Galti mat karna
Dev mein schema seedha database par "push" kar diya aur wahi aadat production mein: column ka naam badla to push use **mita kar naya** bana sakta hai, data gaya. Production mein hamesha migration file, insaan ki aankh se padhi hui. Naam badalna = naya column, copy, phir purana hatao.

Aur poori row laane ki aadat (`findMany()` bina `columns`, bina `limit`): password hash bhi API mein chala jaata hai, aur 10 lakh row RAM mein.

### Yaad rakho
ORM dubhashiya hai. SQL phir bhi seekho, `toSQL()` dekho, loop mein query mat karo.

### Practice
Q22.1 `products` table Drizzle schema mein likho: naam unique, `rs` positive, `tags` text array, `bana` waqt.
Q22.2 "Sabse zyada kharch karne wale 3 grahak" Drizzle mein.
Q22.3 Stock ghatao surakshit tareeke se: `update ... set stock = stock - n where stock >= n`. Drizzle mein, aur stock kam ho to pata chale.
Q22.4 Unique email toota (`23505`) to `null` lautane wala `grahakJodo`. Baaki error upar jaane do.
Q22.5 Dost kehta hai "ORM hai to SQL seekhne ki zaroorat nahi". Teen jagah batao jahan yeh toot jaata hai.

## 23. Queue: BullMQ + Redis

### Kahani
Post office ka parcel wala ghar aaya, taala mila. Kal phir aayega, phir parson. Teen baar nahi mila to parcel ek alag kamre mein jaata hai, jahan insaan pata padh kar faisla karta hai. English mein us kamre ka naam sach mein **dead letter office** tha. Queue mein bhi bilkul yahi hota hai.

### Matlab kya hai
- **BullMQ** = Redis par chalne wali queue library. Chapter 14 mein humne PostgreSQL se khud banayi thi; yahan tezi, der wale kaam, aur retry taiyaar milte hain.
- **Queue** = kaam daalne ki jagah. **Worker** = kaam karne wala, aksar alag process.
- **Job** = ek kaam: naam, data, aur `opts`.
- **Retries** = `attempts: 3`. **Backoff** = har baar zyada rukna.
- **Delayed** = "2 ghante baad karo". **Job scheduler** = "roz 8 baje karo".
- **Dead letter** = baar-baar fail hone wale kaam ka alag dabba.
- **Idempotent worker** = kaam do baar chale to bhi asar ek baar.
- **Graceful stop** = naya kaam mat lo, haath wala poora karo, phir band.

### Code
```redis start
```

```ts file=queue.ts
import { Queue, type JobsOptions } from "bullmq";
import { Redis } from "ioredis";

export const redis = new Redis(process.env.REDIS_URL!,
  { maxRetriesPerRequest: null });              // worker ko yeh chahiye
export type Mail = { ko: string };
export const NIYAM: JobsOptions = {
  attempts: 3,
  backoff: { type: "exponential", delay: 50 },  // asli mein 1000+
  removeOnComplete: { count: 1000 },            // Redis bhar na jaye
};
export const mail = new Queue<Mail>("mail",
  { connection: redis, defaultJobOptions: NIYAM });
export const mara = new Queue<Mail & { wajah: string }>("mail-mara",
  { connection: redis });
```

```ts
import { QueueEvents, UnrecoverableError, Worker } from "bullmq";
import { mail, mara, redis, type Mail } from "./queue.ts";

const events = new QueueEvents("mail", { connection: redis });
await events.waitUntilReady();              // pehle kaan lagao, phir kaam
const riya = await mail.add("welcome", { ko: "riya@x.in" });
const om = await mail.add("welcome", { ko: "om@x.in" });
const pdf = await mail.add("welcome", { ko: "toota@x.in" });
const galat = await mail.add("welcome", { ko: "pata-hi-nahi" });
const baad = await mail.add("yaad", { ko: "zoya@x.in" }, { delay: 600 });

const worker = new Worker<Mail>("mail", async (job) => {
  const { ko } = job.data;
  if (!ko.includes("@")) throw new UnrecoverableError("email galat");
  if (ko.startsWith("toota")) throw new Error("server band");
  if (ko.startsWith("om") && job.attemptsMade === 0) throw new Error("busy");
  return `gaya ${ko}`;
}, { connection: redis, concurrency: 1 });

worker.on("completed", (j, r) => console.log(r, "| koshish", j.attemptsMade));
worker.on("failed", (j, e) => {
  if (!j?.finishedOn) return;                    // abhi aur koshish baaki
  mara.add("mara", { ...j.data, wajah: e.message }, { jobId: `mara-${j.id}` });
});
worker.on("error", (e) => console.error("redis:", e.message));

for (const j of [riya, om, pdf, galat, baad])
  await j.waitUntilFinished(events).catch(() => {});
await new Promise((r) => setTimeout(r, 50));

const dekho = (await mara.getJobs()).map((j) => j.data.wajah).sort();
console.log("mare hue:", dekho);
console.log(await mail.getJobCounts("completed", "failed", "delayed"));
await worker.close(); await events.close();
await mail.close(); await mara.close(); await redis.quit();
```

**Idempotent**: ek hi order ka mail do baar queue mein aa gaya (client ne retry kiya). Aur **graceful stop** ek saath dekho:

```ts
import { setTimeout as ruko } from "node:timers/promises";
import { Queue, Worker } from "bullmq";
import { Redis } from "ioredis";

const redis = new Redis(process.env.REDIS_URL!, { maxRetriesPerRequest: null });
const q = new Queue("bill", { connection: redis });
await q.add("bill", { order: 7 });
await q.add("bill", { order: 7 });
await q.add("bill", { order: 8 }, { jobId: "bill-8" });
await q.add("bill", { order: 8 }, { jobId: "bill-8" });   // yeh juda hi nahi
await q.add("bill", { order: 9 });
await q.add("bill", { order: 10 });
console.log("line mein:", await q.count());

let pakda!: () => void;
const nauPakda = new Promise<void>((ok) => { pakda = ok; });
const worker = new Worker("bill", async (job) => {
  const { order } = job.data;
  const pehli = await redis.set(`bill-gaya:${order}`, "1", "EX", 86400, "NX");
  if (!pehli) return console.log(`order ${order}: pehle ho chuka, chhoda`);
  if (order === 9) { pakda(); await ruko(300); }
  console.log(`order ${order}: bill bheja`);
}, { connection: redis });

await nauPakda;                    // 9 beech mein hai, tabhi SIGTERM aaya
console.log("band karo, 9 beech mein hai");
await worker.close();
console.log("band hua. line mein bache:", await q.count());
await q.close(); await redis.quit();
```

Roz ka kaam aur worker ka asli file (process alag chalta hai):

```ts norun
await report.upsertJobScheduler("subah-ki-report",
  { pattern: "0 8 * * *", tz: "Asia/Kolkata" },
  { name: "report", data: {} });

// worker.ts : node worker.ts
process.once("SIGTERM", async () => {
  await worker.close();            // haath wala kaam poora hone do
  await db.end();
  await redis.quit();
});
```

### Line by line
- Riya pehli koshish mein, Om doosri mein. Zoya ka 600 ms baad.
- `toota` teen baar fail, phir `mara` mein. `pata-hi-nahi` par `UnrecoverableError`: galat pata teen baar likhne se sahi nahi hota, isliye seedha mara.
- `attemptsMade` har koshish khatam hone par badhta hai, isliye pehli koshish ke andar woh 0 hai. `finishedOn` tabhi bharta hai jab ab koi koshish baaki nahi.
- Order 8 ka doosra job juda hi nahi: **wahi `jobId`** Redis mein pehle se tha. Order 7 do baar juda, par worker ne `SET NX` se pakda.
- `worker.close()` ne order 9 ko poora hone diya aur 10 ko chhua nahi. 10 line mein surakshit hai, agla worker utha lega.
- `upsertJobScheduler` ka naam pakka hai, isliye 5 server ek hi schedule banate hain, 5 report nahi jaati.

**`SET NX` ka chhupa khatra:** nishaan lagaya, phir bill bhejne se pehle worker mar gaya. Ab retry ko lagega ho chuka! Do behtar tareeke: (1) kaam database mein hai to nishaan aur kaam **ek transaction** mein. (2) Kaam bahar ki service karti hai to use hi idempotency key do (payment wale yeh dete hain).

**Worker beech mein mar gaya to?** Job ka taala (lock) kuch second mein chhoot jaata hai, BullMQ use **stalled** maan kar kisi aur ko de deta hai. Yaani job do baar chal sakta hai: isi liye idempotent.

### Galti mat karna
- Job mein poora object mat bhejo. `{ orderId: 7 }` bhejo, worker taaza data khud padhe. Aur job ka data Redis mein padha ja sakta hai: password, card nahi.
- Redis mein `maxmemory-policy` **noeviction** ho. Cache wali setting (`allkeys-lru`) memory bharne par **jobs hi mita degi**. Cache aur queue ke Redis alag rakho.
- CPU wala lamba kaam worker ka event loop rok de to taala renew nahi hota aur job do baar chalta hai. Aisa kaam alag process ya thread mein (BullMQ ise sandboxed processor kehta hai).
- Order bana, phir `queue.add` se pehle crash: mail kabhi nahi. Ilaaj wahi **outbox** (Chapter 14).

**PostgreSQL queue ya BullMQ?** Redis pehle se nahi hai aur kaam roz kuch hazaar: PostgreSQL kaafi. Bahut saare, der wale, rate limit wale kaam: BullMQ. (BullMQ 6 mein PostgreSQL backend bhi aaya hai, hum Redis wala hi use kar rahe hain.)

### Yaad rakho
Teen koshish, phir mara dabba. Do baar chale to bhi asar ek. Band karte waqt haath ka kaam poora.

### Practice
Q23.1 Backoff `exponential`, `delay: 1000`, `attempts: 5`. Kab-kab koshish hogi?
Q23.2 `mara` dabbe ke saare kaam wapas asli queue mein daalne wala function likho.
Q23.3 Mail service sirf 2 mail per second leti hai. Worker mein kaise rokoge?
Q23.4 Video banane ka kaam 10 minute leta hai. User ko progress kaise dikhaoge? API ke raaste socho.
Q23.5 Queue par nazar: kaun se 3 number dekhoge, aur kab ghanti bajni chahiye?

## 24. Google se login: OAuth aur OIDC

### Kahani
Hotel ka valet: tum use ghar ki chaabi nahi dete, sirf **valet key** dete ho jo gaadi chala sakti hai par dikki nahi khol sakti. "Google se login" mein bhi tumhari app ko Google ka password kabhi nahi milta. Google khud user se poochhta hai aur app ko ek chhoti, sirf kaam bhar ki chaabi deta hai.

### Matlab kya hai
- **OAuth 2** = "is app ko mere calendar mein dekhne do". Ijaazat (authorization).
- **OIDC** (OpenID Connect) = OAuth ke upar "yeh banda kaun hai". Pehchaan (login).
- **Provider** = Google, GitHub. **Client** = tumhari app.
- **Authorization code** = ek baar chalne wali parchi, jise server token mein badalta hai.
- **PKCE** = shuru mein app ek raaz (`verifier`) banati hai aur sirf uska hash (`challenge`) bhejti hai. Parchi badalte waqt asli raaz dikhana padta hai. Chori hui parchi bekaar.
- **state** = "yeh wapsi usi browser ki hai jisne login shuru kiya" (CSRF se bachav). **nonce** = "yeh ID token isi login ka hai".
- **ID token** = provider ka sign kiya JWT: user kaun hai.

```text
browser        hamari app            provider (Google)
   | -- /login --> |                       |
   | <-- jao, state + challenge + nonce    |
   | ------------- /authorize -----------> | user ka password yahan
   | <------------ wapas, code + state --- |
   | -- /callback->| -- code + verifier -> |
   |               | <-- id_token -------- |
   | <-- session cookie                    |
```

### Code
Asli Google yahan nahi hai. Yeh chhota **nakli provider** hai jo hamare hi computer par chalta hai aur har baar Riya ko login maan leta hai:

```ts file=provider.ts
import { createHash, randomUUID } from "node:crypto";
import express from "express";
import { SignJWT, exportJWK, generateKeyPair } from "jose";

const { publicKey, privateKey } = await generateKeyPair("RS256");
const jwk = { ...(await exportJWK(publicKey)), kid: "k1", alg: "RS256" };
type Parchi = { challenge: string; nonce: string; redirect: string };
const parchiyan = new Map<string, Parchi>();
const WAPSI = "http://localhost:4100/callback";     // pehle se register

export const provider = express();
export const iss = "http://localhost:4200";
provider.use(express.urlencoded());
provider.get("/.well-known/openid-configuration", (req, res) => {
  res.json({ issuer: iss, authorization_endpoint: `${iss}/authorize`,
             token_endpoint: `${iss}/token`, jwks_uri: `${iss}/jwks` });
});
provider.get("/jwks", (req, res) => { res.json({ keys: [jwk] }); });
provider.get("/authorize", (req, res) => {
  const q = req.query as Record<string, string>;
  if (q.redirect_uri !== WAPSI || q.code_challenge_method !== "S256")
    return res.status(400).send("mana");
  const code = randomUUID();
  parchiyan.set(code, { challenge: q.code_challenge!, nonce: q.nonce!,
                        redirect: q.redirect_uri });
  res.redirect(`${WAPSI}?${new URLSearchParams({ code, state: q.state! })}`);
});
provider.post("/token", async (req, res) => {
  const { code, code_verifier = "", redirect_uri } = req.body;
  const p = parchiyan.get(code);
  parchiyan.delete(code);                           // ek hi baar
  const hash = createHash("sha256").update(code_verifier).digest("base64url");
  if (!p || p.challenge !== hash || p.redirect !== redirect_uri)
    return res.status(400).json({ error: "invalid_grant" });
  const id_token = await new SignJWT({ nonce: p.nonce, email: "riya@x.in",
                                       email_verified: true })
    .setProtectedHeader({ alg: "RS256", kid: "k1" }).setSubject("g-1001")
    .setIssuer(iss).setAudience("dukaan-app").setIssuedAt()
    .setExpirationTime("5m").sign(privateKey);
  res.json({ token_type: "Bearer", access_token: randomUUID(), id_token });
});
```

Ab hamari app. Yahi code asli Google ke saath bhi chalega, sirf `iss`, client id aur secret badlega:

```ts file=app.ts
import { createHash, randomBytes } from "node:crypto";
import cookieParser from "cookie-parser";
import express from "express";
import { createRemoteJWKSet, jwtVerify } from "jose";

const raaz = () => randomBytes(32).toString("base64url");
const WAPSI = "http://localhost:4100/callback";
type Safar = { state: string; nonce: string; verifier: string };

export async function appBanao(iss: string, clientId: string) {
  const d = await (await fetch(
    `${iss}/.well-known/openid-configuration`)).json();
  const keys = createRemoteJWKSet(new URL(d.jwks_uri));
  const safar = new Map<string, Safar>();          // asli mein Redis, 10 min
  const session = new Map<string, { sub: string; email: string }>();
  const kuki = { httpOnly: true, sameSite: "lax", path: "/",
                 secure: process.env.NODE_ENV === "production" } as const;

  const app = express();
  app.use(cookieParser());
  app.get("/login", (req, res) => {
    const s = { state: raaz(), nonce: raaz(), verifier: raaz() };
    const id = raaz();
    safar.set(id, s);
    res.cookie("safar", id, { ...kuki, maxAge: 600_000 });
    res.redirect(`${d.authorization_endpoint}?${new URLSearchParams({
      response_type: "code", client_id: clientId, redirect_uri: WAPSI,
      scope: "openid email", state: s.state, nonce: s.nonce,
      code_challenge_method: "S256",
      code_challenge: createHash("sha256").update(s.verifier)
        .digest("base64url") })}`);
  });
  app.get("/callback", async (req, res) => {
    const s = safar.get(req.cookies.safar);
    safar.delete(req.cookies.safar);
    res.clearCookie("safar", kuki);
    if (!s || req.query.state !== s.state)
      return res.status(400).send("state galat, login phir se karo");
    const r = await fetch(d.token_endpoint, { method: "POST",
      body: new URLSearchParams({ grant_type: "authorization_code",
        code: String(req.query.code), redirect_uri: WAPSI,
        client_id: clientId, code_verifier: s.verifier }) });
    if (!r.ok) return res.status(400).send("code nahi chala");
    const { payload } = await jwtVerify((await r.json()).id_token, keys,
      { issuer: iss, audience: clientId, algorithms: ["RS256"] });
    if (payload.nonce !== s.nonce) return res.status(400).send("nonce galat");
    const sid = raaz();                            // naya session, hamesha
    session.set(sid, { sub: payload.sub!, email: String(payload.email) });
    res.cookie("sid", sid, { ...kuki, maxAge: 7 * 86_400_000 });
    res.redirect("/main");
  });
  app.get("/main", (req, res) => {
    const u = session.get(req.cookies.sid);
    u ? res.json(u) : res.status(401).send("login karo");
  });
  app.post("/logout", (req, res) => {
    session.delete(req.cookies.sid);
    res.clearCookie("sid", kuki).sendStatus(204);
  });
  return app;
}
```

Ek chhota "browser" jo cookies yaad rakhta hai, aur do hamle:

```ts
import { once } from "node:events";
import { appBanao } from "./app.ts";
import { iss, provider } from "./provider.ts";

const p = provider.listen(4200);
await once(p, "listening");
const a = (await appBanao(iss, "dukaan-app")).listen(4100);
await once(a, "listening");

class Browser {
  #jar = new Map<string, string>();
  async jao(url: string, method = "GET") {
    const r = await fetch(url, { method, redirect: "manual", headers: {
      cookie: [...this.#jar].map(([k, v]) => `${k}=${v}`).join("; ") } });
    for (const c of r.headers.getSetCookie()) {
      const [, k, v] = /^([^=]+)=([^;]*)/.exec(c)!;
      v ? this.#jar.set(k!, v) : this.#jar.delete(k!);
    }
    const aage = r.headers.get("location");
    return { status: r.status, text: await r.text(),
             aage: aage ? new URL(aage, url).href : "" };
  }
}
const app = "http://localhost:4100";
const riya = new Browser();
const l = await riya.jao(`${app}/login`);
const bheja = new URL(l.aage).searchParams;
console.log("1.", l.status, "challenge gaya?", bheja.has("code_challenge"),
            "verifier gaya?", bheja.has("code_verifier"));
const g = await riya.jao(l.aage);
console.log("2.", g.status, "wapsi:",
            [...new URL(g.aage).searchParams.keys()].join(" "));
const c = await riya.jao(g.aage);
console.log("3.", c.status, new URL(c.aage).pathname);
console.log("4.", (await riya.jao(c.aage)).text);

console.log("wahi link dobara:", (await riya.jao(g.aage)).text);

const chor = new Browser();              // chor apna login shuru karta hai
const cg = await chor.jao((await chor.jao(`${app}/login`)).aage);
console.log("chor ka link Riya ko:", (await riya.jao(cg.aage)).text);

const code = new URL((await riya.jao(
  (await riya.jao(`${app}/login`)).aage)).aage).searchParams.get("code")!;
const churaya = await fetch(`${iss}/token`, { method: "POST",
  body: new URLSearchParams({ code, code_verifier: "andaza",
                              redirect_uri: `${app}/callback` }) });
console.log("churaya code, bina verifier:", await churaya.json());

await riya.jao(`${app}/logout`, "POST");
console.log("logout ke baad:", (await riya.jao(`${app}/main`)).status);
a.close(); p.close(); a.closeAllConnections(); p.closeAllConnections();
```

Ab **refresh rotation**. Mobile app jaise clients ke paas chhota access token (15 min) aur lamba refresh token hota hai. Har baar use par refresh token **naya**, purana mara:

```ts
import { createHash, randomBytes, randomUUID } from "node:crypto";

type Row = { user: string; parivaar: string; tak: number; chala: boolean };
const table = new Map<string, Row>();              // asli mein database
const hash = (t: string) => createHash("sha256").update(t).digest("hex");

function naya(user: string, parivaar: string = randomUUID()): string {
  const t = randomBytes(32).toString("base64url");
  table.set(hash(t), { user, parivaar, chala: false,
                       tak: Date.now() + 30 * 86_400_000 });
  return t;                                        // table mein sirf hash
}
function badlo(t: string): { token: string } | { error: string } {
  const r = table.get(hash(t));
  if (!r || r.tak < Date.now()) return { error: "login karo" };
  if (r.chala) {                                   // purana dobara aaya!
    for (const [k, x] of table) if (x.parivaar === r.parivaar) table.delete(k);
    return { error: "chori ka shak, sab radd" };
  }
  r.chala = true;
  return { token: naya(r.user, r.parivaar) };
}

const t1 = naya("riya");
const r2 = badlo(t1);                              // Riya ka phone
const t2 = "token" in r2 ? r2.token : "";
console.log("rotation:", t2 !== "" && t2 !== t1);
console.log("chor purana lekar aaya:", badlo(t1));
console.log("Riya ka naya bhi band:", badlo(t2));
```

### Line by line
- Step 1 mein `code_challenge` gaya, `verifier` nahi. Step 2 mein sirf `code` aur `state` wapas. Token browser ke URL mein kabhi nahi aata.
- Chor ne apna login shuru karke link Riya ko bhej diya. Riya ke browser ki cookie us safar ki nahi, isliye mana. Bina `state` ke Riya chupke se **chor ke khaate** mein login ho jaati aur apna card wahan daal deti.
- Code churaya bhi to `verifier` nahi pata: `invalid_grant`.
- ID token par paanch jaanch: signature (provider ki public key se), `iss`, `aud`, `exp`, `nonce`. `aud` chhodi to kisi doosri app ka token bhi chal jaata.
- User ko **`sub`** se pehchaano, email se nahi. Email badal sakta hai, `sub` nahi.
- Purana refresh token dobara aaya matlab do logon ke paas hai. Kaun asli hai pata nahi, isliye poora parivaar radd, dono login karein.

**Session ya JWT?**

| | Session (cookie + database/Redis) | JWT access token |
|---|---|---|
| Logout / ban turant | haan | nahi, exp tak chalta hai |
| Har request par database | haan (Redis se sasta) | nahi |
| Kahan achha | apni website | kai services, mobile, doosri API |

Apni website hai? **Session** lo. Zyada log JWT bina zaroorat ke lagate hain aur phir logout ki dikkat jhelte hain.

### Galti mat karna
- Yeh code samajhne ke liye hai. Asli project mein `openid-client`, Auth.js ya Better Auth jaisi library lo, jo naye niyam ke saath badalti rahe. Par upar ka safar samajhna zaroori hai, warna unki settings galat bharoge.
- `redirect_uri` poora-poora milna chahiye. `*.dukaan.in` jaisa khula pattern = code chor ke paas.
- Email same dekh kar purane khaate se jod dena: pehle `email_verified` dekho aur purane khaate ka login bhi maango. Warna koi tumhare email se nakli khaata bana kar pehle baith jayega.
- Password lekar token dene wala purana flow aur implicit flow: naye niyam (RFC 9700) pehle ko mana karte hain, doosre se door rehne ko kehte hain.

### Yaad rakho
Code + PKCE + state + nonce. `sub` se pehchaan. Apni site par session cookie.

### Practice
Q24.1 `state`, `nonce`, `code_verifier`: kaun kis hamle se bachata hai? Ek-ek line.
Q24.2 `/callback` par `?error=access_denied` aaya (user ne "nahi" dabaya). Kya dikhaoge? Code ki do line.
Q24.3 `users` aur `pehchaan` tables banao taaki ek user Google **aur** GitHub dono se aa sake.
Q24.4 "Sab phone se logout karo" session mein kaise, JWT mein kaise?
Q24.5 Do tab ek saath wahi refresh token bhejein to Riya bekaar mein bahar ho jayegi. Kaise sambhaloge?

## 25. GraphQL aur gRPC: kab

### Kahani
REST thali hai: jo likha hai wahi aayega, papad nahi chahiye to bhi. **GraphQL** buffet hai: apni plate, jitna chahiye utna, ek hi chakkar mein. **gRPC** kitchen ka intercom hai: grahak nahi sunta, rasoiye chhote code mein tez baat karte hain. Shaadi ho to buffet, dhaba ho to thali. Sab jagah buffet lagana bewakoofi hai.

### Matlab kya hai
- **GraphQL** = ek hi raasta (`/graphql`), client likhta hai use kya-kya chahiye.
- **Schema** = sab types aur sawaalon ki list. `!` = khaali nahi hoga.
- **Resolver** = function jo ek khaana bharta hai. **Query** = padhna, **Mutation** = badalna.
- **DataLoader** = ek hi pal ke chhote-chhote "yeh id lao" jod kar **ek** bada sawaal. N+1 ka ilaaj.
- **gRPC** = server se server baat, `.proto` file se types, bytes mein (chhota aur tez).
- **tRPC** = client aur server dono TypeScript hon to bina schema file ke types seedhe share.

### Code
```ts file=data.ts
export const ginti = { db: 0 };
const kitaabein = [
  { id: 1, naam: "Godan", lekhakId: 1 },
  { id: 2, naam: "Gaban", lekhakId: 1 },
  { id: 3, naam: "Tamas", lekhakId: 2 },
];
const lekhak = [{ id: 1, naam: "Premchand" }, { id: 2, naam: "Bhisham Sahni" }];
export type Lekhak = (typeof lekhak)[number];

export async function kitaabLao(had: number) {
  ginti.db++;
  return kitaabein.slice(0, had);
}
export async function lekhakLao(ids: readonly number[]) {
  ginti.db++;                                      // WHERE id = ANY($1)
  return lekhak.filter((l) => ids.includes(l.id));
}
export const kitaabInki = async (lekhakId: number) => {
  ginti.db++;
  return kitaabein.filter((k) => k.lekhakId === lekhakId);
};
export async function kitaabJodo(naam: string, lekhakId: number) {
  const k = { id: kitaabein.length + 1, naam, lekhakId };
  kitaabein.push(k);
  return k;
}
```

Chhota DataLoader khud banao, taaki jaadu na lage:

```ts file=loader.ts
/** Ek hi pal mein maange gaye saare id ek saath lao, aur yaad rakho. */
export function loader<K, V>(ekSaath: (ids: K[]) => Promise<V[]>) {
  const yaad = new Map<K, Promise<V>>();
  let line: { id: K; ok: (v: V) => void; no: (e: unknown) => void }[] = [];
  const chalao = async () => {
    const ab = line;
    line = [];
    try {
      const v = await ekSaath(ab.map((x) => x.id));
      ab.forEach((x, i) => x.ok(v[i]!));          // kram wahi hona chahiye
    } catch (e) { ab.forEach((x) => x.no(e)); }
  };
  return (id: K): Promise<V> => {
    let p = yaad.get(id);
    if (!p) {
      p = new Promise<V>((ok, no) => {
        if (line.push({ id, ok, no }) === 1) setImmediate(chalao);
      });
      yaad.set(id, p);
    }
    return p;
  };
}
```

```ts file=yoga.ts
import { GraphQLError, type ValidationRule } from "graphql";
import { createSchema, createYoga, type Plugin } from "graphql-yoga";
import { kitaabInki, kitaabJodo, kitaabLao, lekhakLao, type Lekhak }
  from "./data.ts";
import { loader } from "./loader.ts";

const ctx = (user: string | null) => ({
  user,
  lekhak: loader<number, Lekhak | null>(async (ids) => {
    const mile = new Map((await lekhakLao(ids)).map((l) => [l.id, l]));
    return ids.map((id) => mile.get(id) ?? null);
  }),
});
type Ctx = ReturnType<typeof ctx>;
type Kitaab = { id: number; naam: string; lekhakId: number };

const gehrai = (had: number): ValidationRule => (c) => ({
  Field(node, _k, _p, _raasta, upar) {
    const khaane = upar.filter((u) => "kind" in u && u.kind === "Field");
    if (khaane.length + 1 > had)
      c.reportError(new GraphQLError(`${had} se zyada gehra`,
        { nodes: node }));
  },
});
const hadein: Plugin = {
  onValidate({ addValidationRule }) { addValidationRule(gehrai(4)); },
};

export const yoga = (dheema = false) => createYoga({
  logging: false, plugins: [hadein],
  context: ({ request }) => ctx(request.headers.get("x-user")),
  schema: createSchema<Ctx>({
    typeDefs: `
      type Lekhak { id: Int!, naam: String!, kitaabein: [Kitaab!]! }
      type Kitaab { id: Int!, naam: String!, lekhak: Lekhak }
      type Query { kitaabein(had: Int = 10): [Kitaab!]! }
      type Mutation { kitaabJodo(naam: String!, lekhakId: Int!): Kitaab! }`,
    resolvers: {
      Query: {
        kitaabein: (_, { had }: { had: number }) => {
          if (had < 1 || had > 50) throw new GraphQLError("had 1 se 50",
            { extensions: { code: "BAD_USER_INPUT" } });
          return kitaabLao(had);
        },
      },
      Mutation: {
        kitaabJodo: (_, a: { naam: string; lekhakId: number }, c) => {
          if (!c.user) throw new GraphQLError("login karo",
            { extensions: { code: "UNAUTHENTICATED" } });
          return kitaabJodo(a.naam, a.lekhakId);
        },
      },
      Lekhak: { kitaabein: (l: Lekhak) => kitaabInki(l.id) },
      Kitaab: {
        lekhak: async (k: Kitaab, _: unknown, c) => dheema
          ? (await lekhakLao([k.lekhakId]))[0] : c.lekhak(k.lekhakId),
      },
    },
  }),
});
```

```ts
import { ginti } from "./data.ts";
import { yoga } from "./yoga.ts";

async function poochho(query: string, user = "", dheema = false) {
  ginti.db = 0;
  const r = await yoga(dheema).fetch("http://x/graphql", { method: "POST",
    headers: { "content-type": "application/json",
               ...(user && { "x-user": user }) },
    body: JSON.stringify({ query }) });
  const j = await r.json();
  return { data: JSON.stringify(j.data ?? null), db: ginti.db,
           galti: j.errors?.map((e: { message: string }) => e.message) };
}
const Q = "{ kitaabein { naam lekhak { naam } } }";
console.log("seedha:", (await poochho(Q, "", true)).db, "database call");
const tez = await poochho(Q);
console.log("loader:", tez.db, "database call");
console.log(tez.data.slice(0, 66));

const J = 'mutation { kitaabJodo(naam: "Nirmala", lekhakId: 1) { id } }';
console.log((await poochho(J)).galti, (await poochho(J, "riya")).data);
console.log((await poochho("{ kitaabein(had: 9999) { id } }")).galti);
console.log((await poochho("{ kitaabein { daam } }")).galti);
const gehra = "{ kitaabein { lekhak { kitaabein { lekhak { naam } } } } }";
const g = await poochho(gehra);
console.log(g.galti, "db:", g.db);
```

**gRPC** mein pehle `.proto` file, phir usse dono taraf ka code banta hai. Yahan chalaya nahi gaya:

```text
syntax = "proto3";
package dukaan;

service Stock {
  rpc Dekho (DekhoReq) returns (DekhoRes);
  rpc Suno (DekhoReq) returns (stream DekhoRes);   // lagataar khabar
}
message DekhoReq { string naam = 1; }              // 1 = khaane ka number
message DekhoRes { string naam = 1; int32 bache = 2; }
```

**tRPC**, sirf dikhane ke liye:

```ts norun
const t = initTRPC.create();
export const appRouter = t.router({
  stock: t.procedure.input(z.object({ naam: z.string() }))
    .query(({ input }) => stockDekho(input.naam)),
});
export type AppRouter = typeof appRouter;      // client sirf yeh type leta hai
```

### Line by line
- Seedha tareeka: 1 list + 3 kitaab ke 3 lekhak = 4 call. Loader: 1 + 1 = 2. 100 kitaab par 101 aur 2.
- Premchand do kitaabon mein tha, loader ne ek hi baar maanga.
- `loader` **har request ka naya** hota hai (`context` mein). Sabke liye ek banaya to Riya ka data Om ko dikh sakta hai aur purana kabhi nahi hatega.
- `ekSaath` ka jawab **usi kram** mein aur utna hi lamba. Database kram badal deta hai, isliye `Map` se wapas lagaya. Asli library `dataloader` ka bhi yahi niyam hai.
- `daam` khaana schema mein nahi, to resolver tak baat pahunchi hi nahi. Gehri query bhi jaanch mein hi ruki: `db: 0`.
- Proto mein `= 1` khaane ka pakka number hai. Naam badal sakte ho, number kabhi nahi.

**GraphQL ki hadein (limits).** Client kuch bhi maang sakta hai, isliye taale tumhe lagane hain: gehrai (`lekhak { kitaabein { lekhak { ...`), list ki had, timeout, aur production mein sirf pehle se tay queries (**persisted queries**). Hamara `gehrai` niyam seekhne ke liye hai, fragments ke andar chhupi gehrai nahi ginta. Asli mein `graphql-armor` jaisi taiyaar cheez lo.

### Galti mat karna
GraphQL mein HTTP status aksar **200** hota hai, galti `errors` ke andar. Sirf status dekhne wala alert kuch nahi pakdega. Aur ijaazat (auth) har resolver ya usse neeche service mein jaancho: ek raaste par taala kaafi nahi, kyunki wahi cheez kai raaston se mil sakti hai.

**Kaunsa kab:**

| Haal | Chuno |
|---|---|
| Bahar ke log use karenge, cache chahiye, saada | **REST + OpenAPI** |
| Kai tarah ke screen, bahut jude hue data, apni frontend team | **GraphQL** |
| Apni services aapas mein, bahut calls, streaming | **gRPC** |
| Ek hi TypeScript repo, chhoti team | **tRPC** |

Shak ho to REST. Browser gRPC seedha nahi bolta, beech mein gRPC-Web jaisa pul chahiye.

### Yaad rakho
REST pehle. GraphQL lo to loader aur had saath lo. gRPC andar ke liye.

### Practice
Q25.1 `Query` mein `kitaab(id: Int!): Kitaab` jodo. Na mile to `null`. Resolver likho.
Q25.2 Loader sabke liye ek hi global banaya. Do dikkat batao.
Q25.3 In teen ke liye chuno aur wajah do: mausam ki khuli API, 40 microservices, ek Next.js app ka apna backend.
Q25.4 REST mein bhi N+1 hota hai? Kahan, aur `?include=lekhak` kya karta hai?
Q25.5 GraphQL ko CDN par cache karna mushkil kyun? Ek ilaaj.

## 26. Observability: andar kya chal raha hai

### Kahani
Dadi hospital mein hain. Nurse ke paas teen cheezein: BP aur bukhaar ka **chart** (number, waqt ke saath), **file** jisme har ghatna likhi hai, aur ek kaagaz ki **parchi** jo Dadi ke saath X-ray, lab, doctor sab jagah ghoomti hai. Server ki sehat bhi inhi teen se pata chalti hai.

### Matlab kya hai
- **Metrics** = chart. "Pichhle 5 minute mein kitni request, kitni fail." Sasta, alert isi par.
- **Logs** = file. "Is ek order mein kya hua." **pino** se JSON mein.
- **Traces** = parchi. "Yeh request kahan-kahan gayi, kahan ruki."
- **Request id** = har request ka number. `AsyncLocalStorage` se har log mein khud.
- **prom-client** = Node mein metrics banane wala. **Prometheus** har kuch second mein `/metrics` padh kar le jaata hai.

| Metric ka type | Kya | Example |
|---|---|---|
| **Counter** | sirf badhta hai | kul requests |
| **Gauge** | upar neeche | queue ki lambai |
| **Histogram** | samay ke khaane | kitni request 100 ms se kam |

- **OpenTelemetry** (OTel) = teeno bhejne ka ek standard, kisi bhi company ke dashboard mein.
- **Health**: `/healthz` = zinda hoon. `/readyz` = kaam lene ko taiyaar hoon.

### Code
```ts file=nazar.ts
import type { RequestHandler } from "express";
import { AsyncLocalStorage } from "node:async_hooks";
import { randomUUID } from "node:crypto";
import { pino } from "pino";
import { Counter, Histogram, Registry } from "prom-client";

const parchi = new AsyncLocalStorage<{ rid: string }>();
export const log = pino({
  level: process.env.LOG_LEVEL ?? "info", base: null, timestamp: false,
  redact: ["*.password", "*.token"],
  mixin: () => ({ ...parchi.getStore() }),
});
export const register = new Registry();
const kul = new Counter({ name: "http_requests_total", help: "Kul requests",
  labelNames: ["method", "raasta", "status"], registers: [register] });
const samay = new Histogram({ name: "http_request_seconds",
  help: "Kitna samay", labelNames: ["raasta"],
  buckets: [0.05, 0.1, 0.3, 1, 3], registers: [register] });

export const nazar: RequestHandler = (req, res, next) => {
  const aaya = req.get("x-request-id") ?? "";
  const rid = /^[\w-]{1,64}$/.test(aaya) ? aaya : randomUUID();
  const t = process.hrtime.bigint();
  res.set("x-request-id", rid);
  res.on("finish", () => {
    const s = Number(process.hrtime.bigint() - t) / 1e9;
    const raasta = req.route ? req.baseUrl + req.route.path : "nahi-mila";
    kul.inc({ method: req.method, raasta, status: res.statusCode });
    samay.observe({ raasta }, s);
    const kaisa = res.statusCode >= 500 ? "error" : "info";
    parchi.run({ rid }, () =>
      log[kaisa]({ raasta, status: res.statusCode }, "request"));
  });
  parchi.run({ rid }, next);
};
```

```ts file=app.ts
import express, { type ErrorRequestHandler } from "express";
import { log, nazar, register } from "./nazar.ts";

type Jaanch = () => Promise<unknown>;
const jaldi = (p: Promise<unknown>, ms: number) => Promise.race([p,
  new Promise((_, no) => { setTimeout(no, ms, new Error("der")).unref(); })]);

export function appBanao(jaanch: Record<string, Jaanch>) {
  const haal = { band: false };
  const app = express();
  app.get("/healthz", (req, res) => { res.send("ok"); });
  app.get("/readyz", async (req, res) => {
    const r = await Promise.all(Object.entries(jaanch).map(
      async ([k, f]) => [k, await jaldi(f(), 200)
        .then(() => "ok", (e: Error) => e.message)] as const));
    const ok = !haal.band && r.every(([, x]) => x === "ok");
    res.status(ok ? 200 : 503).json({ ok, ...Object.fromEntries(r) });
  });
  app.get("/metrics", async (req, res) => {
    res.type(register.contentType).send(await register.metrics());
  });
  app.use(nazar);
  app.get("/orders/:id", (req, res) => {
    log.info({ user: { naam: "Riya", token: "abc" } }, "order dekha");
    if (req.params.id === "13") throw new Error("ashubh");
    res.json({ id: req.params.id });
  });
  app.use(((e, req, res, next) => {
    log.error({ galti: e.message }, "bug");
    res.status(500).json({ error: "gadbad" });
  }) as ErrorRequestHandler);
  return { app, haal };
}
```

```ts file=server.ts
import { appBanao } from "./app.ts";

const { app } = appBanao({
  db: async () => 1,
  redis: () => new Promise(() => {}),           // latka hua Redis
});
app.listen(process.env.PORT ?? 3000);
```

```try
GET /orders/7 | x-request-id: r1
GET /orders/13 | x-request-id: r2
GET /healthz
GET /readyz
```

Ab metrics dekho. Samay har baar alag hota hai, isliye sirf ginti wali lines:

```ts
import { once } from "node:events";
import type { AddressInfo } from "node:net";
process.env.LOG_LEVEL = "silent";
const { appBanao } = await import("./app.ts");
const s = appBanao({}).app.listen(0);
await once(s, "listening");
const url = `http://localhost:${(s.address() as AddressInfo).port}`;
for (const r of ["/orders/1", "/orders/2", "/orders/13", "/wp-admin", "/x"])
  await (await fetch(url + r)).text();
const m = await (await fetch(`${url}/metrics`)).text();
console.log(m.split("\n")
  .filter((l) => /_total|_count/.test(l)).join("\n"));
s.close();
```

**Trace** ka asli raaz ek header hai: `traceparent`. Har service wahi trace id aage bhejti hai, apna naya span id lagati hai:

```ts
import { randomBytes } from "node:crypto";

type Safar = { trace: string; span: string; papa?: string };
function padho(header?: string): Safar {
  const m = /^00-([0-9a-f]{32})-([0-9a-f]{16})-[0-9a-f]{2}$/.exec(header ?? "");
  const span = randomBytes(8).toString("hex");
  return m ? { trace: m[1]!, span, papa: m[2]! }
           : { trace: randomBytes(16).toString("hex"), span };
}
const likho = (s: Safar) => `00-${s.trace}-${s.span}-01`;

const orderService = padho();                       // bahar se koi nahi laya
const mailService = padho(likho(orderService));     // header se aaya
console.log("trace wahi?", orderService.trace === mailService.trace);
console.log("mail ka papa order?", mailService.papa === orderService.span);
```

Yeh haath se nahi karte. OTel khud Express, `pg`, Redis, `fetch` sab mein laga deta hai. Yeh packages yahan install nahi hain, isliye chalaya nahi:

```ts norun
// instrumentation.mjs, phir: node --import ./instrumentation.mjs server.ts
import { getNodeAutoInstrumentations } from
  "@opentelemetry/auto-instrumentations-node";
import { NodeSDK } from "@opentelemetry/sdk-node";

const sdk = new NodeSDK({
  serviceName: "order-api",
  instrumentations: [getNodeAutoInstrumentations()],
});                      // kahan bheje: OTEL_EXPORTER_OTLP_ENDPOINT env se
sdk.start();
process.once("SIGTERM", () => sdk.shutdown());
```

### Line by line
- `r1` ki do log line, `r2` ki teen. Id ek, isliye poori kahani ek khoj mein. Jawab ke header mein bhi id hai: user wahi id support ko bata sakta hai.
- `finish` ke andar `parchi.run` dobara: jawab khatam hone wala event kabhi-kabhi asli parchi ke bahar chalta hai, isliye pakka kiya.
- `token` ki jagah `[Redacted]`. pino mein `level` 30 = info, 50 = error.
- `/healthz` ok, `/readyz` 503: Redis latka hai. 200 ms ki had na hoti to jaanch khud latak jaati.
- Metrics mein raasta `/orders/:id` hai, `/orders/7` nahi. Asli id daalte to har order ka alag chart banta aur Prometheus ki memory phat jaati. Ise **cardinality** kehte hain: label mein id, email, user kabhi nahi.
- `/wp-admin` jaise andaze (bots) sab ek `nahi-mila` mein.

**Kya dekhna hai (RED):** Rate (kitni request), Errors (kitni fail), Duration (kitna samay). Duration ka **average mat dekho**: 99 log 50 ms mein aur 1 banda 10 second mein, average theek dikhta hai. **p95** dekho: 95% log isse tez the.

```text
# 5xx ka hissa, 5 minute
sum(rate(http_requests_total{status=~"5.."}[5m]))
  / sum(rate(http_requests_total[5m]))

# p95
histogram_quantile(0.95,
  sum by (le) (rate(http_request_seconds_bucket[5m])))
```

**Alert** us par jo user ko dukhe: "5% se zyada fail, 5 minute se". "CPU 80%" par raat ko mat jagao, ho sakta hai sab theek ho. Har alert ke saath ek **runbook**: pehle kya dekhna hai.

### Galti mat karna
`/healthz` mein database jaanch li. Database 10 second hila, Kubernetes ne **saare** server maar kar restart kar diye, ab aur bura haal. Zinda-jaanch mein sirf apna haal, bahar walon ki jaanch `/readyz` mein.

`/metrics` duniya ko mat dikhao, andar ke port ya network par rakho. Aur har cheez `info` par log mat karo: bill bhi badhega, zaroori line bhi khoyegi.

### Yaad rakho
Metric batata hai **kuch** gadbad hai, trace batata hai **kahan**, log batata hai **kyun**.

### Practice
Q26.1 Queue ki lambai ka Gauge banao jo `/metrics` padhte waqt hi taaza ho.
Q26.2 In labels mein kaunsa kharaab: `status`, `email`, `method`, `order_id`, `sheher` (10 sheher)?
Q26.3 `log.child({ kaam: "mail" })` kya karta hai? Worker mein use karo.
Q26.4 Deploy ke baad 5xx 0.1% se 4% hua. Agle 10 minute mein kya-kya karoge, kram se?
Q26.5 Average 80 ms hai, p99 6 second. Iska matlab? Kahan dhoondoge?

## 27. Bada project ka dhaancha

### Kahani
Chhote ghar mein ek hi almaari: kapde, kitaabein, chaaku sab. Ghar bada hua to kitchen alag, study alag, aur bijli ka mains **ek** jagah. Naya mehmaan bhi bina pooche paani dhoond leta hai. Achha dhaancha yahi hai: naya developer pehle din sahi file khol le.

### Matlab kya hai
- **Layers** (parat) = HTTP → service → repo. Upar wala neeche wale ko jaanta hai, ulta nahi.
- **Feature folders** = `orders/` mein order ka sab kuch, `controllers/` mein sabka controller nahi.
- **Dependency injection by hand** = cheezein bahar se do. Ek jagah (`main.ts`) sab jodta hai. Is jagah ko **composition root** kehte hain.
- **Config** = env ek hi file mein padho, jaancho, phir typed object ghumao.
- **Monorepo** = API, worker, web, saanjhe types ek repo mein.
- **ADR** (Architecture Decision Record) = "humne yeh kyun chuna" ek panne mein.

```text
src/
  main.ts            sab jodta hai, listen karta hai
  worker.ts          queue wala process
  config.ts          env, ek hi jagah
  orders/
    orders.service.ts   niyam. HTTP aur SQL ka pata nahi
    orders.repo.ts      SQL
    orders.http.ts      raaste
    orders.test.ts
  payments/ ...
  shared/            db, log, errors. Kam se kam rakho
```

### Code
```ts file=src/config.ts
import { z } from "zod";

const Env = z.object({
  NODE_ENV: z.enum(["development", "test", "production"])
    .default("development"),
  PORT: z.coerce.number().int().default(3000),
  MUFT_DELIVERY: z.coerce.number().int().positive().default(500),
});
export type Config = Readonly<{ port: number; muftDelivery: number }>;
export function configLao(env: NodeJS.ProcessEnv): Config {
  const r = Env.safeParse(env);
  if (!r.success) throw new Error(`Config:\n${z.prettifyError(r.error)}`);
  return Object.freeze({ port: r.data.PORT,
                         muftDelivery: r.data.MUFT_DELIVERY });
}
```

Service sirf **shakl** (interface) maangti hai. Kaun bharega, use matlab nahi:

```ts file=src/orders/orders.service.ts
export type Order = { id: number; naam: string; rs: number; delivery: number };
export interface OrderRepo {
  banao(o: Omit<Order, "id">): Promise<Order>;
  lao(id: number): Promise<Order | null>;
}
export interface Khabar { orderBana(o: Order): Promise<void> }
export class NahiMila extends Error {}

export function orderService(d: {
  repo: OrderRepo; khabar: Khabar; muftDelivery: number }) {
  return {
    async banao(naam: string, rs: number): Promise<Order> {
      const delivery = rs >= d.muftDelivery ? 0 : 40;
      const o = await d.repo.banao({ naam, rs, delivery });
      await d.khabar.orderBana(o);
      return o;
    },
    async lao(id: number): Promise<Order> {
      const o = await d.repo.lao(id);
      if (!o) throw new NahiMila(`order ${id}`);
      return o;
    },
  };
}
export type OrderService = ReturnType<typeof orderService>;
```

```ts file=src/orders/orders.repo.ts
import type { Order, OrderRepo } from "./orders.service.ts";

/** Test aur seekhne ke liye. Asli wala isi shakl mein pg ya Drizzle se. */
export function memoryRepo(): OrderRepo {
  const sab = new Map<number, Order>();
  return {
    async banao(o) {
      const naya = { id: sab.size + 1, ...o };
      sab.set(naya.id, naya);
      return naya;
    },
    async lao(id) { return sab.get(id) ?? null; },
  };
}
```

```ts file=src/orders/orders.http.ts
import { Router } from "express";
import { z } from "zod";
import { NahiMila, type OrderService } from "./orders.service.ts";

const Naya = z.strictObject({
  naam: z.string().trim().min(2), rs: z.int().positive() });

export function orderRaaste(s: OrderService): Router {
  const r = Router();
  r.post("/", async (req, res) => {
    const b = Naya.safeParse(req.body);
    if (!b.success) return res.status(400).json({ error: "data galat" });
    res.status(201).json(await s.banao(b.data.naam, b.data.rs));
  });
  r.get("/:id", async (req, res) => {
    try { res.json(await s.lao(Number(req.params.id))); }
    catch (e) {
      if (!(e instanceof NahiMila)) throw e;
      res.status(404).json({ error: "nahi mila" });
    }
  });
  return r;
}
```

`server.ts` yahan composition root hai. `new` aur jodna **sirf** isi mein:

```ts file=server.ts
import express from "express";
import { configLao } from "./src/config.ts";
import { orderRaaste } from "./src/orders/orders.http.ts";
import { memoryRepo } from "./src/orders/orders.repo.ts";
import { orderService } from "./src/orders/orders.service.ts";

const config = configLao(process.env);
const orders = orderService({
  repo: memoryRepo(),
  khabar: { orderBana: async (o) => console.log("khabar:", o.id) },
  muftDelivery: config.muftDelivery,
});
const app = express();
app.use(express.json());
app.use("/orders", orderRaaste(orders));
app.listen(config.port);
```

```try
POST /orders {"naam": "Riya", "rs": 600}
POST /orders {"naam": "Om", "rs": 100}
GET /orders/9
```

Dhaancha kaagaz par nahi, **test** mein rakho. Doosra test jaanchta hai ki service HTTP ya SQL ko import na kare:

```ts file=src/orders/orders.test.ts
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { mock, test } from "node:test";
import { memoryRepo } from "./orders.repo.ts";
import { orderService } from "./orders.service.ts";

test("500 se upar delivery muft, aur khabar jaati hai", async () => {
  const orderBana = mock.fn(async () => {});
  const s = orderService({ repo: memoryRepo(), khabar: { orderBana },
                           muftDelivery: 500 });
  assert.equal((await s.banao("Riya", 500)).delivery, 0);
  assert.equal((await s.banao("Om", 499)).delivery, 40);
  assert.equal(orderBana.mock.callCount(), 2);
});
test("service ko HTTP aur SQL ka pata nahi", async () => {
  const f = new URL("./orders.service.ts", import.meta.url);
  const code = await readFile(f, "utf8");
  const mana = /from "(express|pg|drizzle-orm|bullmq|.*\.(http|repo)\.ts)/;
  assert.doesNotMatch(code, mana);
});
```

```sh
node --test --test-reporter=dot src/orders/orders.test.ts
PORT=chai node server.ts 2>&1 | grep -A2 "Error: Config"
```

**ADR** ka namoona, `docs/adr/0003-queue.md`:

```text
 # 3. Queue ke liye BullMQ
 Tareekh: 2026-01-05    Haal: maan liya

 ## Haalat
 Mail aur bill request mein banta hai, checkout 4 second ka ho gaya.
 Redis pehle se cache ke liye chal raha hai.

 ## Faisla
 BullMQ, alag Redis par (noeviction). Worker alag process.

 ## Doosre raaste
 - PostgreSQL SKIP LOCKED: ek cheez kam, par delay aur rate limit khud likhna
 - SQS: badhiya, par hum abhi AWS par nahi

 ## Nateeja
 + checkout tez, retry muft
 - ek aur Redis sambhalna, worker ki nazar rakhna
```

### Line by line
- Service ko pata hi nahi Express hai ya nahi. Kal wahi `banao` worker ya CLI se bhi bula sakte ho.
- `khabar` = ek shakl. Aaj `console.log`, kal BullMQ. Service ki ek line nahi badlegi.
- Koi DI library nahi. Function ko object do, bas. 50 cheezein ho jayein tab library socho.
- `PORT=chai` par app **shuru hi nahi** hui aur saaf bataya kyun. Raat ke 2 baje se yeh behtar hai.
- ADR mein sabse kaam ka hissa "Doosre raaste": 6 mahine baad koi poochhega "SQS kyun nahi?"

**Monorepo** ka dhaancha (npm `workspaces`; JavaScript book, Chapter 41):

```text
apps/api  apps/worker  apps/web
packages/schema      Zod schemas aur types, sab yahin se lete hain
packages/config      tsconfig, lint
```

Ek hi PR mein API aur web dono badal sakte ho. Kab nahi: teams aur release bilkul alag hon.

**Code review ki list:**

1. Kya yeh sach mein maanga gaya kaam karta hai? Test hai, aur kya woh code hatane par laal hoga?
2. "Yeh cheez **kiski** hai?" jaanch hui? Input Zod se?
3. Loop mein query? List par had? Naye `WHERE` par index?
4. Bahar ki call par timeout? Fail hua to kya?
5. Migration purane code ke saath chalegi? Wapas kaise?
6. Log mein secret? Naya metric chahiye?
7. Naam se samajh aata hai? Diff chhota hai (400 line se kam)?

Tone: "yeh galat hai" nahi, "yahan do request saath aayein to kya hoga?" Aur format, lint par insaan ka waqt mat lagao, machine karegi.

### Galti mat karna
Pehle din se 7 parat, 12 interface aur microservices. Do table ki app ko do file kaafi hain. Dhaancha tab badlo jab dard ho: "har badlav mein 6 folder khulte hain" ya "do team ek file mein lad rahi hain".

`shared/` ya `utils/` kachre ka dabba ban jaata hai. Cheez teesri baar chahiye tab wahan jaaye, pehli baar nahi.

### Yaad rakho
Vishay ke folder, niyam beech mein akele, jodna ek jagah, faisla likh kar.

### Practice
Q27.1 Is service mein dikkat batao: `async function pay(req, res) { const u = await pool.query(...); ... }`. Tod kar likho.
Q27.2 `Ghadi` interface (`abhi(): Date`) andar do aur "raat 10 ke baad order mana" wala niyam test karo.
Q27.3 Apne kisi faisle ka ADR likho: "Drizzle ya raw SQL".
Q27.4 `orders` ko `payments` se kaam hai aur `payments` ko `orders` se. Chakkar kaise todoge?
Q27.5 Tumhe 80 file wali PR review ke liye mili. Kya karoge?

## Revision Test 5

R5.1 OpenAPI ka naksha haath se kyun nahi likhna?
R5.2 Offset aur cursor pagination: ek-ek kami.
R5.3 ORM mein N+1 kaise pakdoge, kaise theek karoge?
R5.4 Job do baar chal sakta hai. Do kaaran aur do ilaaj.
R5.5 PKCE kis chori se bachata hai? `state` kis se?
R5.6 Metric ke label mein `user_id` kyun nahi?
R5.7 `/healthz` mein database jaanchne se kya ho sakta hai?
R5.8 Service file mein `import express` dikha. Review mein kya likhoge?

## Project 5 (Final): Order Backend, production wala

**Goal:** Ek poora order backend jise tum interview mein khol kar dikha sako: Drizzle, Redis cache, BullMQ queue, OpenAPI docs, metrics, tests. API aur worker alag process.

**Kaise dikhega:**

```text
GET  /v1/products/1                    -> pen, stock 5   (x-cache: miss)
GET  /v1/products/1                    -> pen, stock 5   (x-cache: hit)
POST /v1/orders  Idempotency-Key: a..  -> 201 kul 20, haal "naya"
POST /v1/orders  wahi key              -> 201 wahi order
GET  /v1/orders/1     thodi der baad   -> haal "bill_gaya"
POST /v1/orders  kitne: 99             -> 409 problem+json, stock kam
GET  /openapi.json   /metrics   /readyz
```

**Niyam:**

- Order, stock ghatana, parchi aur **outbox** ek hi transaction mein. Outbox se queue mein alag kadam.
- Stock kabhi zero se neeche nahi, do request saath aayein tab bhi.
- Product cache Redis mein, TTL ke saath, stock badla to mitao. Redis band ho to bhi order ban jaye.
- Worker idempotent, 3 koshish, phir mara dabba.
- Galti hamesha `application/problem+json`. Login: user id header se (nakli), aur har order par "kiska hai?" jaanch.
- Service ko Express ka pata nahi. Config ek jagah.
- Tests asli PostgreSQL aur asli Redis par.

**Steps:**

1. `config.ts`, Drizzle schema, migration.
2. `orders.service.ts`: transaction, stock, parchi, outbox.
3. Cache: `products.ts`, cache-aside.
4. `outbox.ts` (table se queue) aur `worker.ts`.
5. HTTP, problem+json, `naksha.ts`.
6. `nazar.ts`: request id, metrics, queue ka gauge.
7. Tests: saath-saath order, wahi parchi, doosre ka order, worker do baar.
8. Dockerfile, compose, CI file.

**Extra challenge:** Chapter 24 ka login lagao, aur ek load test likho jo p95 bataye.

## Aage kya?

Ab tum Node par asli backend bana, test aur chala sakte ho.

- **React + Next.js book**: is backend ke liye sundar screen.
- **DevOps book**: isi app ka Docker, CI/CD aur Kubernetes. Phir **AWS book**: internet par, alarm ke saath.
- **Databases book** ka aakhri part: dheemi query, bina band kiye migration, Redis andar se.
- **DSA book**: interview ke sawaal. **AI Agents** aur **ML** books: is backend mein AI.
- Doosri duniya dekhni ho: **FastAPI** (Python) ya **Spring Boot** (Java). Soch wahi hai, sirf bhasha alag.
- `nodejs.org/docs` aur `expressjs.com`: dono docs chhote aur saaf hain.

Project 5 ko GitHub par daalo, README mein naksha aur ek ADR ke saath. "Yeh maine kyun chuna" bata paana hi junior aur senior ka farak hai.
