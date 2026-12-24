### Q21.1
```ts norun
"/orders/{id}": {
  get: {
    operationId: "orderLao", summary: "Ek order",
    parameters: [{ name: "id", in: "path", required: true,
                   schema: { type: "integer" } }],
    responses: { 200: { description: "Order", ...body("Order") },
                 404: galti("Nahi mila") },
  },
},
```
OpenAPI mein raasta `{id}` hota hai, Express mein `:id`. Path parameter hamesha `required: true`.
### Q21.2
(a) `v2`: number wahi dikhega par matlab 100 guna badal gaya, sabse khatarnaak badlav. Ya naya khaana `paise` jodo, `rs` bhi rehne do. (b) `v1` mein chalega agar optional ho. (c) `v2`: jo naam kal chalta tha aaj 400 dega.
### Q21.3
1. Page 10,000 par database 2 lakh rows gin kar phenkta hai: dheema. 2. Beech mein naya order aaya to cheez dohraati ya chhootti hai. Theek hai jab data chhota ho aur "page 7 par jao" wala button sach mein chahiye, jaise admin table.
### Q21.4
```ts
type Naksha = { paths: Record<string, Record<string, unknown>> };
function badlaavToda(purana: Naksha, naya: Naksha): string[] {
  return Object.entries(purana.paths).flatMap(([raasta, m]) =>
    Object.keys(m).filter((k) => !naya.paths[raasta]?.[k])
      .map((k) => `${k.toUpperCase()} ${raasta} gayab`));
}
console.log(badlaavToda(
  { paths: { "/orders": { get: {}, post: {} }, "/stock": { get: {} } } },
  { paths: { "/orders": { get: {} }, "/naya": { get: {} } } }));
```
Naya raasta judna tod-phod nahi. Asli auzaar jaise `oasdiff` khaano ke andar tak dekhte hain.
### Q21.5
PUT = "aisa **bana do**", do baar karo to bhi nateeja wahi. DELETE = "mita do", doosri baar mitane ko kuch nahi. Dono khud idempotent hain. POST = "ek aur jodo", do baar bheja to do order.
### Q22.1
```ts
import { sql } from "drizzle-orm";
import { check, getTableConfig, integer, pgTable, text, timestamp }
  from "drizzle-orm/pg-core";
const products = pgTable("products", {
  id: integer().primaryKey().generatedAlwaysAsIdentity(),
  naam: text().notNull().unique(),
  rs: integer().notNull(),
  tags: text().array().notNull().default(sql`'{}'::text[]`),
  bana: timestamp({ withTimezone: true }).notNull().defaultNow(),
}, (t) => [check("rs_sahi", sql`${t.rs} > 0`)]);
console.log(getTableConfig(products).columns
  .map((c) => `${c.name} ${c.getSQLType()}`));
```
### Q22.2
```ts
import { desc, eq, sum } from "drizzle-orm";
import { drizzle } from "drizzle-orm/node-postgres";
import { integer, pgTable, text } from "drizzle-orm/pg-core";
const db = drizzle(process.env.DATABASE_URL!);
const grahak = pgTable("g", { id: integer().primaryKey(), naam: text() });
const orders = pgTable("o", { grahakId: integer("grahak_id"), rs: integer() });
await db.execute(`CREATE TABLE g (id int PRIMARY KEY, naam text);
  CREATE TABLE o (grahak_id int, rs int);
  INSERT INTO g VALUES (1,'Riya'), (2,'Om'), (3,'Zoya'), (4,'Aman');
  INSERT INTO o VALUES (1,50), (1,200), (2,70), (3,300), (4,10)`);
const kul = sum(orders.rs).mapWith(Number);
console.log(await db.select({ naam: grahak.naam, kul }).from(orders)
  .innerJoin(grahak, eq(grahak.id, orders.grahakId))
  .groupBy(grahak.id).orderBy(desc(kul)).limit(3));
await db.$client.end();
```
`sum` text lautata hai (bada number toot na jaye), isliye `mapWith(Number)`.
### Q22.3
```ts
import { and, eq, gte, sql } from "drizzle-orm";
import { drizzle } from "drizzle-orm/node-postgres";
import { integer, pgTable, text } from "drizzle-orm/pg-core";
const db = drizzle(process.env.DATABASE_URL!);
const p = pgTable("p", { naam: text().primaryKey(), stock: integer() });
await db.execute(`CREATE TABLE p (naam text PRIMARY KEY, stock int);
  INSERT INTO p VALUES ('pen', 3)`);
async function ghatao(naam: string, n: number): Promise<number | null> {
  const [r] = await db.update(p).set({ stock: sql`${p.stock} - ${n}` })
    .where(and(eq(p.naam, naam), gte(p.stock, n)))
    .returning({ bache: p.stock });
  return r?.bache ?? null;
}
console.log(await ghatao("pen", 2), await ghatao("pen", 2));
await db.$client.end();
```
Pehle padh kar phir likhte to do request ek saath 3 dekh leti.
### Q22.4
```ts
import { DrizzleQueryError } from "drizzle-orm";
import { drizzle } from "drizzle-orm/node-postgres";
import { pgTable, text } from "drizzle-orm/pg-core";
const db = drizzle(process.env.DATABASE_URL!);
const grahak = pgTable("g", { email: text().primaryKey() });
await db.execute("CREATE TABLE g (email text PRIMARY KEY)");
async function grahakJodo(email: string) {
  try {
    return (await db.insert(grahak).values({ email }).returning())[0]!;
  } catch (e) {
    const code = e instanceof DrizzleQueryError
      ? (e.cause as { code?: string }).code : undefined;
    if (code === "23505") return null;
    throw e;
  }
}
console.log(await grahakJodo("r@x.in"), await grahakJodo("r@x.in"));
await db.$client.end();
```
### Q22.5
1. Query dheemi hai: `EXPLAIN` padhna SQL hi hai. 2. Report ya window function jo ORM mein nahi banta. 3. Migration: kaunsa badlav table ko lock karega yeh SQL jaanne wala hi bata sakta hai.
### Q23.1
5 koshish = pehli turant, phir 4 intezaar: lagbhag 1, 2, 4, 8 second. Kul 15 second. Service 1 ghanta band rahi to sab mar jayenge, isliye zaroori kaam mein zyada attempts aur bada delay.
### Q23.2
```redis start
```
```ts
import { Queue } from "bullmq";
import { Redis } from "ioredis";
const connection = new Redis(process.env.REDIS_URL!,
  { maxRetriesPerRequest: null });
const mail = new Queue("mail", { connection });
const mara = new Queue("mail-mara", { connection });
await mara.add("mara", { ko: "a@x.in", wajah: "band" });
await mara.add("mara", { ko: "b@x.in", wajah: "band" });

async function wapas(): Promise<number> {
  const jobs = await mara.getJobs(["waiting"]);
  for (const j of jobs) {
    const { wajah, ...data } = j.data;
    await mail.add("phir-se", data, { jobId: `wapas-${j.id}` });
    await j.remove();                    // pehle jodo, phir hatao
  }
  return jobs.length;
}
console.log(await wapas(), "wapas.", await mail.count(), await mara.count());
await mail.close(); await mara.close(); await connection.quit();
```
Beech mein crash hua to job dono jagah hoga, gayab nahi. Pakka `jobId` dohrane se bachata hai. Aur pehle **wajah theek karo**, phir chalao.
### Q23.3
`new Worker("mail", kaam, { connection, limiter: { max: 2, duration: 1000 } })`. Had puri queue par hai, chahe worker 5 hon.
### Q23.4
`POST /videos` → 202 + `{ id }`. Worker mein `await job.updateProgress(40)`. `GET /videos/:id` → `{ haal, progress }`, ya live dikhana ho to SSE jo `QueueEvents` ke `progress` se chale. "Kiska video hai" jaanch dono raaston par. Khatam hone par notification, user tab band kar chuka hoga.
### Q23.5
1. Line kitni lambi (waiting). 2. **Sabse purana job kitna purana**: yeh sabse kaam ka, "bill 10 minute se atka". 3. Fail ki dar aur mara dabbe ki ginti. Ghanti: sabse purana 5 minute se zyada, ya mara dabba lagataar badh raha ho.
### Q24.1
`state`: login CSRF, chor apna login link mujhe pakda de. `nonce`: kisi aur login ka ID token dobara chipka dena. `code_verifier`: raaste mein churaya code kisi aur ne badal liya.
### Q24.2
```ts norun
if (req.query.error)
  return res.redirect("/login-page?wajah=radd");
```
User ne mana kiya, yeh galti nahi hai. Aaraam se "Login radd kiya, phir se koshish?" dikhao. `error_description` ko seedha HTML mein mat daalo, woh URL se aaya hai.
### Q24.3
```sql
CREATE TABLE users (
  id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY, naam text NOT NULL);
CREATE TABLE pehchaan (
  provider text NOT NULL, sub text NOT NULL,
  user_id int NOT NULL REFERENCES users ON DELETE CASCADE,
  PRIMARY KEY (provider, sub));
INSERT INTO users (naam) VALUES ('Riya');
INSERT INTO pehchaan VALUES ('google', 'g-1001', 1), ('github', '77', 1);
SELECT u.naam, p.provider FROM pehchaan p JOIN users u ON u.id = p.user_id
ORDER BY p.provider;
```
Doosra provider tabhi jodo jab user pehle se login ho.
### Q24.4
Session: `DELETE FROM sessions WHERE user_id = $1`, usi pal sab bahar. JWT: saare refresh token radd karo, par purana access token apni expiry (15 min) tak chalega. Turant chahiye to user par `token_version` rakho aur har request par milao, yaani phir wahi database call.
### Q24.5
Do raaste: (1) client mein ek hi refresh chale, doosra tab usi ka intezaar kare. (2) Server par chhoti riyaayat: purana token chalne ke 10-20 second ke andar dobara aaye to chori mat maano. Riyaayat jitni lambi, chor ko utna mauka, isliye chhoti rakho.
### Q25.1
```ts
import { createSchema, createYoga } from "graphql-yoga";
const sab = [{ id: 1, naam: "Godan" }];
const yoga = createYoga({ logging: false, schema: createSchema({
  typeDefs: `type Kitaab { id: Int!, naam: String! }
    type Query { kitaab(id: Int!): Kitaab }`,
  resolvers: { Query: {
    kitaab: (_: unknown, { id }: { id: number }) =>
      sab.find((k) => k.id === id) ?? null } },
}) });
const r = await yoga.fetch("http://x/graphql", { method: "POST",
  headers: { "content-type": "application/json" },
  body: JSON.stringify({
    query: "{ a: kitaab(id: 1) { naam } b: kitaab(id: 9) { naam } }" }) });
console.log(await r.text());
```
`Kitaab` ke aage `!` nahi, isliye `null` theek hai. `a:` aur `b:` = alias, ek hi khaana do baar.
### Q25.2
1. Riya ke liye laaya data Om ko mil sakta hai, ijaazat ki jaanch bekaar. 2. Yaad kabhi saaf nahi hoti: data purana dikhega aur memory badhti jayegi.
### Q25.3
Mausam ki khuli API: REST + OpenAPI, har bhasha se chalti hai aur CDN par cache hoti hai. 40 microservices: gRPC, pakke types aur kam bytes. Next.js ka apna backend: tRPC ya seedhe server functions, dono taraf TypeScript hai.
### Q25.4
Haan: client `/kitaabein` lata hai, phir har ek ke liye `/lekhak/:id`, yaani N+1 internet par, aur bhi dheema. `?include=lekhak` server ko kehta hai ek hi jawab mein lekhak bhi do, jo woh ek JOIN se laata hai.
### Q25.5
Har query POST body mein aur alag shakl ki hoti hai, CDN URL dekh kar cache karta hai. Ilaaj: persisted queries, jisme client query ka hash GET URL mein bhejta hai (`?id=abc`). Wahi URL = cache.
### Q26.1
```ts
import { Gauge, Registry } from "prom-client";
const register = new Registry();
const line = ["a", "b", "c"];                 // asli mein: queue.count()
new Gauge({ name: "queue_waiting", help: "Line mein kitne",
  registers: [register],
  async collect() { this.set(line.length); } });
line.push("d");
console.log((await register.metrics()).split("\n").at(2));
```
`collect` tabhi chalta hai jab koi `/metrics` maange.
### Q26.2
Kharaab: `email` aur `order_id`, har naye value par naya chart, upar se email private hai. `status`, `method` theek. `sheher` 10 hain to theek, user khud likhta ho to nahi.
### Q26.3
Naya logger jo har line mein `kaam: "mail"` khud jodta hai.
```ts
import { pino } from "pino";
const log = pino({ base: null, timestamp: false });
const jobLog = log.child({ kaam: "mail", job: 7 });
jobLog.info("shuru");
jobLog.warn({ koshish: 2 }, "phir se");
```
### Q26.4
1. **Wapas** (rollback): pehle user ko bachao, wajah baad mein. 2. Team ko batao "dekh raha hoon". 3. Number wapas 0.1% hue? 4. Ab trace aur log se wajah: kaunsa raasta, kaunsi error. 5. Laal test, ilaaj, phir deploy. Migration bhi gayi thi to pehle dekho purana code uske saath chalta hai.
### Q26.5
100 mein se 1 request 6 second leti hai, average ne chhupa di. Aksar wahi 1 sabse bade grahak hote hain (zyada data). Dheeme traces kholo: lock ka intezaar, bina index query, pool khaali na hona, cache miss, ya bahar ki API.
### Q27.1
HTTP, SQL aur niyam ek mein: test ke liye asli server chahiye, worker se bula nahi sakte.
```ts norun
// service: niyam
async pay(orderId: number, userId: string) {
  const o = await d.repo.lao(orderId);
  if (!o || o.userId !== userId) throw new NahiMila();
  if (o.haal === "paid") return o;
  return d.repo.paidKaro(orderId, await d.bank.kaato(o.rs, `order-${o.id}`));
}
// http: sirf anuvaad
r.post("/:id/pay", async (req, res) =>
  res.json(await s.pay(Number(req.params.id), res.locals.user)));
```
### Q27.2
```ts
interface Ghadi { abhi(): Date }
const dukaan = (ghadi: Ghadi) => ({
  khuli: () => ghadi.abhi().getHours() >= 9 && ghadi.abhi().getHours() < 22,
});
const par = (h: number, m = 0): Ghadi =>
  ({ abhi: () => new Date(2026, 0, 5, h, m) });
console.log(dukaan(par(21, 59)).khuli(), dukaan(par(22)).khuli());
```
Server UTC mein ho to `getHours` galat jawab dega, asli mein zone ke saath hisaab karo.
### Q27.3
```text
Faisla: Drizzle, report ke liye raw SQL
Haal: maan liya    Tareekh: 2026-01-05
Haalat: 12 tables, 3 log, sabko SQL aati hai, types ki galtiyan baar-baar.
Doosre raaste: Prisma (apni bhasha seekhni), sirf pg (types haath se).
Nateeja: + types khud, SQL paas  - naye version mein relations badlenge
```
Tumhara jawab alag ho sakta hai. Zaroori: haalat, chhode hue raaste, aur ek **buri** baat jo tumne maani.
### Q27.4
1. Ghatna: `orders` sirf "order_bana" kehta hai, `payments` sunta hai. 2. Interface: `payments` ek shakl maange (`OrderDekho`), `main.ts` jode. 3. Sach mein dono ek hi vishay hain to ek folder. Pehle poocho: kisko kiska pata hona **chahiye**?
### Q27.5
Seedha "LGTM" mat likho. Pyaar se bolo: ise tod sakte ho? Pehle sirf naam-badlav wali PR, phir asli kaam. Tab tak description, migration, aur suraksha wale hisse dekho. Bahut zaroori ho to saath baith kar 30 minute mein ghoom lo.
### R5.1
Code badlega, naksha nahi, aur ek din woh jhooth bolega. Jaanch wale schema se nikaalo to dono ek hain.
### R5.2
Offset: door ka page dheema aur data hilne par dohraav. Cursor: "page 7 par jao" nahi ho sakta, sirf aage.
### R5.3
Pakdo: query ki ginti log karo, loop mein `await db`. Theek: `with`/`include`, JOIN, ya ids jama karke ek `WHERE id = ANY(...)`.
### R5.4
Kaaran: worker kaam ke baad par "ho gaya" likhne se pehle mara; client ne do baar daala. Ilaaj: pakka `jobId`, aur kaam ka nishaan usi transaction mein (ya bahar ki service ko idempotency key).
### R5.5
PKCE: churaya authorization code. `state`: kisi aur ka shuru kiya login mere browser mein poora ho jana.
### R5.6
Har user ka alag chart. Lakh user = lakh series, Prometheus ki memory aur bill phatega. User ko log ya trace mein rakho.
### R5.7
Database thoda hila to saare server ek saath restart. Woh jaanch `/readyz` mein.
### R5.8
"Service ko HTTP ka pata ho gaya, ab worker se nahi bula sakenge aur test ko nakli req/res chahiye. Kya hum sirf values andar bhejein aur status code `orders.http.ts` mein tay karein?"
### P5
```redis start
```
```json file=package.json
{
  "name": "order-backend", "private": true, "type": "module",
  "scripts": {
    "start": "node server.ts", "worker": "node worker.ts",
    "types": "tsc --noEmit", "test": "node --test"
  }
}
```
```ts file=config.ts
import { z } from "zod";

const Env = z.object({
  DATABASE_URL: z.string().startsWith("postgres"),
  REDIS_URL: z.string().startsWith("redis"),
  PORT: z.coerce.number().int().default(3000),
  LOG_LEVEL: z.enum(["debug", "info", "warn", "error", "silent"])
    .default("info"),
});
const r = Env.safeParse(process.env);
if (!r.success) {
  console.error(z.prettifyError(r.error));
  process.exit(1);
}
export const config = Object.freeze(r.data);
```
```ts file=schema.ts
import { sql } from "drizzle-orm";
import { check, integer, jsonb, pgTable, primaryKey, text, timestamp }
  from "drizzle-orm/pg-core";

const id = integer().primaryKey().generatedAlwaysAsIdentity();
const abhi = timestamp({ withTimezone: true }).notNull().defaultNow();
export const products = pgTable("products", {
  id, naam: text().notNull().unique(), rs: integer().notNull(),
  stock: integer().notNull(),
}, (t) => [check("stock_sahi", sql`${t.stock} >= 0`)]);
export const orders = pgTable("orders", {
  id, userId: text("user_id").notNull(), kul: integer().notNull(),
  haal: text({ enum: ["naya", "bill_gaya"] }).notNull().default("naya"),
  bana: abhi,
});
export const orderItems = pgTable("order_items", {
  orderId: integer("order_id").notNull().references(() => orders.id),
  productId: integer("product_id").notNull().references(() => products.id),
  kitne: integer().notNull(), rs: integer().notNull(),
}, (t) => [primaryKey({ columns: [t.orderId, t.productId] })]);
export const parchi = pgTable("parchi", {
  userId: text("user_id").notNull(), key: text().notNull(),
  hash: text().notNull(), orderId: integer("order_id"), bana: abhi,
}, (t) => [primaryKey({ columns: [t.userId, t.key] })]);
export const outbox = pgTable("outbox", {
  id, kya: text().notNull(), data: jsonb().notNull(),
  bheja: timestamp({ withTimezone: true }),
});
export const bills = pgTable("bills", {
  orderId: integer("order_id").primaryKey().references(() => orders.id),
  bana: abhi,
});
```
```sql file=drizzle/0000_shuru.sql
CREATE TABLE products (
  id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY, naam text NOT NULL UNIQUE,
  rs int NOT NULL, stock int NOT NULL CONSTRAINT stock_sahi CHECK (stock >= 0));
--> statement-breakpoint
CREATE TABLE orders (
  id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY, user_id text NOT NULL,
  kul int NOT NULL, haal text NOT NULL DEFAULT 'naya',
  bana timestamptz NOT NULL DEFAULT now());
--> statement-breakpoint
CREATE TABLE order_items (
  order_id int NOT NULL REFERENCES orders,
  product_id int NOT NULL REFERENCES products,
  kitne int NOT NULL CHECK (kitne > 0), rs int NOT NULL,
  PRIMARY KEY (order_id, product_id));
--> statement-breakpoint
CREATE TABLE parchi (
  user_id text NOT NULL, key text NOT NULL, hash text NOT NULL, order_id int,
  bana timestamptz NOT NULL DEFAULT now(), PRIMARY KEY (user_id, key));
--> statement-breakpoint
CREATE TABLE outbox (
  id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY, kya text NOT NULL,
  data jsonb NOT NULL, bheja timestamptz);
--> statement-breakpoint
CREATE INDEX outbox_baaki ON outbox (id) WHERE bheja IS NULL;
--> statement-breakpoint
CREATE TABLE bills (
  order_id int PRIMARY KEY REFERENCES orders,
  bana timestamptz NOT NULL DEFAULT now());
```
```json file=drizzle/meta/_journal.json
{ "version": "7", "dialect": "postgresql", "entries": [
  { "idx": 0, "version": "7", "when": 1767225600000,
    "tag": "0000_shuru", "breakpoints": true } ] }
```
```ts file=infra.ts
import { Queue } from "bullmq";
import { drizzle } from "drizzle-orm/node-postgres";
import { Redis } from "ioredis";
import { config } from "./config.ts";

export const db = drizzle(config.DATABASE_URL);
// queue wala: jab tak na jude, intezaar karo
export const queueRedis = new Redis(config.REDIS_URL,
  { maxRetriesPerRequest: null });
// cache wala: na mile to turant haar maano
export const cache = new Redis(config.REDIS_URL,
  { enableOfflineQueue: false, commandTimeout: 100 });
cache.on("error", () => {});
export const billQueue = new Queue<{ orderId: number }>("bill", {
  connection: queueRedis,
  defaultJobOptions: { attempts: 3, removeOnComplete: { count: 1000 },
    backoff: { type: "exponential", delay: 1000 } },
});
export async function sabBand() {
  await billQueue.close();
  await queueRedis.quit();
  cache.disconnect();
  await db.$client.end();
}
```
```ts file=products.ts
import { eq } from "drizzle-orm";
import { cache, db } from "./infra.ts";
import { products } from "./schema.ts";

export type Product = typeof products.$inferSelect;
const key = (id: number) => `product:${id}`;
export async function productLao(id: number) {
  const mila = await cache.get(key(id)).catch(() => null);
  if (mila) return { p: JSON.parse(mila) as Product, cache: "hit" };
  const [p] = await db.select().from(products).where(eq(products.id, id));
  if (p) await cache.set(key(id), JSON.stringify(p), "EX", 30).catch(() => {});
  return { p, cache: "miss" };
}
export const bhoolo = (ids: number[]) =>
  cache.del(...ids.map(key)).catch(() => 0);
```
```ts file=orders.service.ts
import { createHash } from "node:crypto";
import { and, eq, gte, sql } from "drizzle-orm";
import { db } from "./infra.ts";
import { bhoolo } from "./products.ts";
import { orderItems, orders, outbox, parchi, products } from "./schema.ts";

export class Galti extends Error {
  readonly kya: "nahi_mila" | "stock_kam" | "key_galat";
  constructor(kya: Galti["kya"], baat: string) { super(baat); this.kya = kya; }
}
type Item = { id: number; kitne: number };
const kaam = { id: orders.id, kul: orders.kul, haal: orders.haal };

export async function orderKaro(userId: string, key: string, items: Item[]) {
  const list = items.toSorted((a, b) => a.id - b.id);   // deadlock se bachav
  const hash = createHash("sha256").update(JSON.stringify(list)).digest("hex");
  const r = await db.transaction(async (tx) => {
    const nayi = await tx.insert(parchi).values({ userId, key, hash })
      .onConflictDoNothing().returning();
    const meri = and(eq(parchi.userId, userId), eq(parchi.key, key));
    if (!nayi.length) {
      const [p] = await tx.select().from(parchi).where(meri);
      if (p!.hash !== hash) throw new Galti("key_galat", "key alag data par");
      const [o] = await tx.select(kaam).from(orders)
        .where(eq(orders.id, p!.orderId!));
      return { order: o!, nayaHai: false };
    }
    const liye: { productId: number; kitne: number; rs: number }[] = [];
    for (const { id, kitne } of list) {
      const [p] = await tx.update(products)
        .set({ stock: sql`${products.stock} - ${kitne}` })
        .where(and(eq(products.id, id), gte(products.stock, kitne)))
        .returning({ rs: products.rs });
      if (!p) throw new Galti("stock_kam", `product ${id}: stock kam`);
      liye.push({ productId: id, kitne, rs: p.rs });
    }
    const kul = liye.reduce((k, x) => k + x.rs * x.kitne, 0);
    const [o] = await tx.insert(orders).values({ userId, kul }).returning(kaam);
    await tx.insert(orderItems).values(
      liye.map((x) => ({ ...x, orderId: o!.id })));
    await tx.update(parchi).set({ orderId: o!.id }).where(meri);
    await tx.insert(outbox).values({ kya: "bill", data: { orderId: o!.id } });
    return { order: o!, nayaHai: true };
  });
  if (r.nayaHai) await bhoolo(list.map((x) => x.id));   // COMMIT ke baad
  return r.order;
}
export async function orderLao(userId: string, id: number) {
  const [o] = await db.select(kaam).from(orders)
    .where(and(eq(orders.id, id), eq(orders.userId, userId)));
  if (!o) throw new Galti("nahi_mila", `order ${id}`);
  return o;
}
```
```ts file=bill.ts
import { eq, inArray, isNull } from "drizzle-orm";
import { billQueue, db } from "./infra.ts";
import { bills, orders, outbox } from "./schema.ts";

/** Outbox se queue. jobId pakka, isliye dobara bhejna bhi ek hi job. */
export const outboxBhejo = () => db.transaction(async (tx) => {
  const l = await tx.select().from(outbox).where(isNull(outbox.bheja))
    .orderBy(outbox.id).limit(100).for("update", { skipLocked: true });
  if (!l.length) return 0;
  await billQueue.addBulk(l.map((x) => ({ name: x.kya,
    data: x.data as { orderId: number }, opts: { jobId: `outbox-${x.id}` } })));
  await tx.update(outbox).set({ bheja: new Date() })
    .where(inArray(outbox.id, l.map((x) => x.id)));
  return l.length;
});
/** Idempotent: bills ki primary key hi nishaan hai. */
export const billBanao = (orderId: number) => db.transaction(async (tx) => {
  const r = await tx.insert(bills).values({ orderId })
    .onConflictDoNothing().returning();
  if (!r.length) return false;
  await tx.update(orders).set({ haal: "bill_gaya" })
    .where(eq(orders.id, orderId));
  return true;
});
```
```ts file=nazar.ts
import type { RequestHandler } from "express";
import { AsyncLocalStorage } from "node:async_hooks";
import { pino } from "pino";
import { Counter, Gauge, Histogram, Registry, collectDefaultMetrics }
  from "prom-client";
import { config } from "./config.ts";
import { billQueue } from "./infra.ts";

const als = new AsyncLocalStorage<{ rid: string }>();
export const log = pino({ level: config.LOG_LEVEL, base: null,
  mixin: () => ({ ...als.getStore() }) });
export const register = new Registry();
collectDefaultMetrics({ register });
const kul = new Counter({ name: "http_requests_total", help: "Requests",
  labelNames: ["method", "raasta", "status"], registers: [register] });
const samay = new Histogram({ name: "http_request_seconds", help: "Samay",
  labelNames: ["raasta"], registers: [register] });
new Gauge({ name: "bill_queue_waiting", help: "Line mein",
  registers: [register],
  async collect() { this.set(await billQueue.getWaitingCount()); } });

export const nazar: RequestHandler = (req, res, next) => {
  const aaya = req.get("x-request-id") ?? "";
  const rid = /^[\w-]{1,64}$/.test(aaya) ? aaya : crypto.randomUUID();
  const band = samay.startTimer();
  res.set("x-request-id", rid);
  res.on("finish", () => {
    const raasta = req.route ? req.baseUrl + req.route.path : "nahi-mila";
    kul.inc({ method: req.method, raasta, status: res.statusCode });
    const s = band({ raasta });
    log.info({ rid, raasta, status: res.statusCode, s }, "request");
  });
  als.run({ rid }, next);
};
```
```ts file=naksha.ts
import { z } from "zod";

export const NayaOrder = z.strictObject({
  items: z.array(z.strictObject({
    id: z.int().positive(), kitne: z.int().min(1).max(100) }))
    .min(1).max(20)
    .refine((l) => new Set(l.map((x) => x.id)).size === l.length,
            "ek product do baar"),
});
const s = {
  NayaOrder,
  Order: z.object({ id: z.int(), kul: z.int(),
                    haal: z.enum(["naya", "bill_gaya"]) }),
  Product: z.object({ id: z.int(), naam: z.string(), rs: z.int(),
                      stock: z.int() }),
  Problem: z.object({ type: z.string(), title: z.string(), status: z.int(),
                      detail: z.string().optional() }),
};
const ref = (k: keyof typeof s, type = "application/json") => ({
  content: { [type]: { schema: { $ref: `#/components/schemas/${k}` } } } });
const jawab = (k: keyof typeof s, ok: number, ...galti: number[]) => ({
  [ok]: { description: k, ...ref(k) },
  ...Object.fromEntries(galti.map((g) => [g, { description: "Galti",
    ...ref("Problem", "application/problem+json") }])),
});
const id = { name: "id", in: "path", required: true,
             schema: { type: "integer" } };
const user = { name: "x-user", in: "header", required: true,
               schema: { type: "string" } };
export const naksha = {
  openapi: "3.1.1", info: { title: "Order Backend", version: "1.0.0" },
  paths: {
    "/v1/products/{id}": { get: { operationId: "productLao",
      parameters: [id], responses: jawab("Product", 200, 404) } },
    "/v1/orders/{id}": { get: { operationId: "orderLao",
      parameters: [id, user], responses: jawab("Order", 200, 401, 404) } },
    "/v1/orders": { post: { operationId: "orderKaro",
      parameters: [user, { name: "Idempotency-Key", in: "header",
        required: true, schema: { type: "string", minLength: 8 } }],
      requestBody: { required: true, ...ref("NayaOrder") },
      responses: jawab("Order", 201, 400, 401, 409, 422) } },
  },
  components: { schemas: Object.fromEntries(Object.entries(s).map(([k, x]) => {
    const { $schema, ...shakl } = z.toJSONSchema(x);
    return [k, shakl];
  })) },
};
```
```ts file=app.ts
import { sql } from "drizzle-orm";
import express, { type ErrorRequestHandler, type Response } from "express";
import helmet from "helmet";
import { z } from "zod";
import { db } from "./infra.ts";
import { NayaOrder, naksha } from "./naksha.ts";
import { log, nazar, register } from "./nazar.ts";
import { Galti, orderKaro, orderLao } from "./orders.service.ts";
import { productLao } from "./products.ts";

const problem = (res: Response, status: number, title: string,
                 detail?: string) =>
  res.status(status).type("application/problem+json").send(
    JSON.stringify({ type: "about:blank", title, status, detail }));
const STATUS = { nahi_mila: [404, "Not Found"], stock_kam: [409, "Conflict"],
                 key_galat: [422, "Unprocessable Content"] } as const;

export const app = express();
export const haal = { band: false };
app.use(helmet());
app.get("/healthz", (req, res) => { res.send("ok"); });
app.get("/readyz", async (req, res) => {
  const ok = !haal.band
    && await db.execute(sql`SELECT 1`).then(() => true, () => false);
  res.status(ok ? 200 : 503).json({ ok });
});
app.get("/metrics", async (req, res) => {      // asli mein andar ke port par
  res.type(register.contentType).send(await register.metrics());
});
app.get("/openapi.json", (req, res) => { res.json(naksha); });
app.use(nazar, express.json({ limit: "20kb" }));

app.get("/v1/products/:id", async (req, res) => {
  const { p, cache } = await productLao(Number(req.params.id) || 0);
  if (!p) return problem(res, 404, "Not Found");
  res.set("x-cache", cache).json(p);
});
const v1 = express.Router();
v1.use((req, res, next) => {                   // nakli login: Chapter 24 lagao
  res.locals.user = req.get("x-user");
  res.locals.user ? next() : problem(res, 401, "Unauthorized");
});
v1.post("/", async (req, res) => {
  const key = req.get("idempotency-key") ?? "";
  if (key.length < 8 || key.length > 100)
    return problem(res, 400, "Bad Request", "Idempotency-Key do");
  const { items } = NayaOrder.parse(req.body);
  res.status(201).json(await orderKaro(res.locals.user, key, items));
});
v1.get("/:id", async (req, res) => {
  res.json(await orderLao(res.locals.user, Number(req.params.id) || 0));
});
app.use("/v1/orders", v1);
app.use((req, res) => { problem(res, 404, "Not Found"); });
app.use(((e, req, res, next) => {
  if (res.headersSent) return next(e);
  if (e instanceof Galti) {
    const [status, title] = STATUS[e.kya];
    return problem(res, status, title, e.message);
  }
  if (e instanceof z.ZodError)
    return problem(res, 400, "Bad Request", z.prettifyError(e));
  if (e.status >= 400 && e.status < 500)
    return problem(res, e.status, "Bad Request");
  log.error({ galti: e.message, wajah: e.cause?.message }, "bug");
  problem(res, 500, "Internal Server Error");
}) as ErrorRequestHandler);
```
```ts file=server.ts
import { app, haal } from "./app.ts";
import { outboxBhejo } from "./bill.ts";
import { config } from "./config.ts";
import { sabBand } from "./infra.ts";
import { log } from "./nazar.ts";

const server = app.listen(config.PORT);
let chalu = true;
const outbox = (async () => {
  while (chalu) {
    await outboxBhejo().catch((e) => log.error({ galti: e.message }, "outbox"));
    await new Promise((r) => setTimeout(r, 200));
  }
})();
process.once("SIGTERM", () => {
  haal.band = true;
  setTimeout(() => process.exit(1), 10_000).unref();
  setInterval(() => server.closeIdleConnections(), 100).unref();
  server.close(async () => {
    chalu = false;
    await outbox;
    await sabBand();
  });
});
```
```ts file=worker.ts
import { Queue, Worker } from "bullmq";
import { billBanao } from "./bill.ts";
import { queueRedis, sabBand } from "./infra.ts";
import { log } from "./nazar.ts";

const mara = new Queue("bill-mara", { connection: queueRedis });
const worker = new Worker<{ orderId: number }>("bill",
  (job) => billBanao(job.data.orderId), { connection: queueRedis });
worker.on("failed", (j, e) => {
  log.error({ job: j?.id, galti: e.message }, "job fail");
  if (j?.finishedOn)
    mara.add("mara", { ...j.data, wajah: e.message },
             { jobId: `mara-${j.id}` }).catch(() => {});
});
worker.on("error", (e) => log.error({ galti: e.message }, "worker"));
process.once("SIGTERM", async () => {
  await worker.close();
  await mara.close();
  await sabBand();
});
```
```ts file=migrate.ts
import { migrate } from "drizzle-orm/node-postgres/migrator";
import { db } from "./infra.ts";
import { products } from "./schema.ts";

export async function taiyaar() {
  await migrate(db, { migrationsFolder: "drizzle" });
  await db.insert(products).values([
    { naam: "pen", rs: 10, stock: 5 }, { naam: "bag", rs: 500, stock: 50 },
  ]).onConflictDoNothing();
}
```
Tests, asli PostgreSQL aur asli Redis par:
```ts file=app.test.ts
import assert from "node:assert/strict";
import { once } from "node:events";
import type { AddressInfo } from "node:net";
import { after, before, beforeEach, test } from "node:test";
import { eq, sql } from "drizzle-orm";
process.env.LOG_LEVEL = "silent";
const { app } = await import("./app.ts");
const { billBanao, outboxBhejo } = await import("./bill.ts");
const { billQueue, cache, db, sabBand } = await import("./infra.ts");
const { taiyaar } = await import("./migrate.ts");
const { bills, orders, products } = await import("./schema.ts");

const server = app.listen(0);
let url = "";
before(async () => {
  await taiyaar();
  if (!server.listening) await once(server, "listening");
  url = `http://localhost:${(server.address() as AddressInfo).port}`;
});
beforeEach(async () => {
  await db.execute(sql`TRUNCATE orders, order_items, parchi, outbox, bills
    RESTART IDENTITY`);
  await db.update(products).set({ stock: 5 }).where(eq(products.id, 1));
  await cache.flushdb();
});
after(async () => {
  server.close();
  server.closeAllConnections();
  await sabBand();
});
const order = (key: string, kitne = 1, user = "riya") =>
  fetch(`${url}/v1/orders`, { method: "POST",
    headers: { "content-type": "application/json", "x-user": user,
               "idempotency-key": key },
    body: JSON.stringify({ items: [{ id: 1, kitne }] }) });
const stock = async () =>
  (await db.select().from(products).where(eq(products.id, 1)))[0]!.stock;

test("stock 5, das log ek saath: theek 5 jeete", async () => {
  const r = await Promise.all(
    Array.from({ length: 10 }, (_, i) => order(`parchi-${i}-x`)));
  assert.equal(r.filter((x) => x.status === 201).length, 5);
  assert.equal(r.filter((x) => x.status === 409).length, 5);
  assert.equal(await stock(), 0);
});
test("wahi parchi 5 baar ek saath: ek hi order", async () => {
  const r = await Promise.all(
    Array.from({ length: 5 }, () => order("ek-parchi")));
  const ids = await Promise.all(r.map(async (x) => (await x.json()).id));
  assert.equal(new Set(ids).size, 1);
  assert.equal(await stock(), 4);
  assert.equal((await order("ek-parchi", 2)).status, 422);
});
test("stock kam: problem+json, kuch nahi badla", async () => {
  const r = await order("parchi-bada", 99);
  assert.equal(r.status, 409);
  assert.match(r.headers.get("content-type")!, /problem\+json/);
  assert.equal(await stock(), 5);
  assert.equal(await db.$count(orders), 0);
});
test("doosre ka order 404", async () => {
  const { id } = await (await order("parchi-riya")).json();
  const lao = (u: string) =>
    fetch(`${url}/v1/orders/${id}`, { headers: { "x-user": u } });
  assert.equal((await lao("riya")).status, 200);
  assert.equal((await lao("om")).status, 404);
});
test("order ke baad cache purana stock nahi dikhata", async () => {
  const lao = async () => {
    const r = await fetch(`${url}/v1/products/1`);
    return [r.headers.get("x-cache"), (await r.json()).stock];
  };
  assert.deepEqual([await lao(), await lao()], [["miss", 5], ["hit", 5]]);
  await order("parchi-cache");
  assert.deepEqual(await lao(), ["miss", 4]);
});
test("outbox ek baar, bill do baar bulao to bhi ek", async () => {
  const { id } = await (await order("parchi-bill")).json();
  assert.equal(await outboxBhejo(), 1);
  assert.equal(await outboxBhejo(), 0);
  assert.equal((await billQueue.getJob("outbox-1"))?.data.orderId, id);
  assert.deepEqual([await billBanao(id), await billBanao(id)], [true, false]);
  assert.equal(await db.$count(bills), 1);
});
```
```sh
npx tsc --noEmit --strict --skipLibCheck --target esnext --module nodenext \
  --allowImportingTsExtensions --types node app.test.ts server.ts worker.ts
node --test --test-reporter=dot app.test.ts
```
Ab sach mein do process, `server.ts` aur `worker.ts`:
```ts
import { spawn } from "node:child_process";
import { writeFile } from "node:fs/promises";
import { setTimeout as ruko } from "node:timers/promises";
import { sql } from "drizzle-orm";
import { cache, db, sabBand } from "./infra.ts";
import { taiyaar } from "./migrate.ts";

await taiyaar();
await db.execute(sql`TRUNCATE orders, order_items, parchi, outbox, bills
  RESTART IDENTITY`);
await db.execute(sql`UPDATE products SET stock = 5 WHERE id = 1`);
await cache.flushall();
await sabBand();

const env = { ...process.env, PORT: "4300", LOG_LEVEL: "error" };
const chalao = (f: string) => spawn(process.execPath, [f],
  { env, stdio: ["ignore", "inherit", "inherit"] });
const procs = [chalao("server.ts")];
const url = "http://localhost:4300";
while (!(await fetch(`${url}/readyz`).then((r) => r.ok, () => false)))
  await ruko(50);

const headers = { "content-type": "application/json", "x-user": "riya",
                  "idempotency-key": "parchi-001" };
const bhejo = async (raasta: string, kitne?: number, key = "parchi-001") => {
  const r = await fetch(url + raasta, { headers: { ...headers,
    "idempotency-key": key }, ...(kitne && { method: "POST",
    body: JSON.stringify({ items: [{ id: 1, kitne }] }) }) });
  console.log(r.status, await r.text(), r.headers.get("x-cache") ?? "");
};
await bhejo("/v1/products/1");
await bhejo("/v1/products/1");
await bhejo("/v1/orders", 2);
await bhejo("/v1/orders", 2);
procs.push(chalao("worker.ts"));             // ab bill banega
const haal = async () => (await (await fetch(`${url}/v1/orders/1`,
  { headers })).json()).haal;
for (let i = 0; i < 100 && await haal() !== "bill_gaya"; i++) await ruko(50);
await bhejo("/v1/orders/1");
await bhejo("/v1/orders", 99, "parchi-002");

const m = await (await fetch(`${url}/metrics`)).text();
console.log(m.match(/^(http_requests_total.*orders\/",.*|bill_queue.*)$/gm));
await writeFile("openapi.json",
  await (await fetch(`${url}/openapi.json`)).text());
for (const p of procs) p.kill("SIGTERM");
console.log("band:", await Promise.all(procs.map((p) =>
  new Promise((ok) => p.once("exit", ok)))));
```
```vsh
openapi-spec-validator openapi.json
```
Deploy ki files. Docker yahan chalaya nahi gaya, isliye image ka koi output nahi:
```dockerfile norun
FROM node:24-slim AS deps
WORKDIR /app
COPY package*.json ./
RUN npm ci --omit=dev

FROM node:24-slim
WORKDIR /app
ENV NODE_ENV=production
COPY --from=deps /app/node_modules ./node_modules
COPY . .
USER node
EXPOSE 3000
CMD ["node", "server.ts"]
```
```yaml norun
# compose.yaml : ek hi image, do kaam
services:
  api:
    build: .
    ports: ["3000:3000"]
    env_file: .env
    depends_on: [db, redis]
  worker:
    build: .
    command: ["node", "worker.ts"]
    env_file: .env
    depends_on: [db, redis]
  db:
    image: postgres:18
    environment: { POSTGRES_PASSWORD: sirf-laptop }
  redis:
    image: redis:8
    command: ["redis-server", "--maxmemory-policy", "noeviction"]
```
```yaml file=.github/workflows/ci.yml
name: ci
on: [push, pull_request]
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    services:
      db:
        image: postgres:18
        env: { POSTGRES_PASSWORD: test }
        ports: ["5432:5432"]
        options: >-
          --health-cmd pg_isready --health-interval 5s --health-retries 10
      redis:
        image: redis:8
        ports: ["6379:6379"]
    env:
      DATABASE_URL: postgres://postgres:test@localhost:5432/postgres
      REDIS_URL: redis://localhost:6379
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with: { node-version: 24, cache: npm }
      - run: npm ci
      - run: npx tsc --noEmit
      - run: node --test
```
```vsh
actionlint .github/workflows/ci.yml && echo "ci file theek"
```
Dhyan dene layak:

- Cache `COMMIT` ke **baad** mitaya. Pehle mitate to koi beech mein purana stock padh kar wapas cache mein rakh deta. Phir bhi ek chhoti khidki bachti hai, isliye 30 second ka TTL. Order kabhi cache se faisla nahi karta, stock hamesha database ghatata hai.
- Outbox ne job queue mein daal diya par `bheja` likhne se pehle crash? Agli baar wahi `jobId`, Redis use dobara nahi jodta. Aur phir bhi do baar chala to `bills` ki primary key rok legi.
- Migration deploy ka **alag kadam** hai, server ke shuru hone par nahi: 5 server ek saath migration chalayenge to gadbad.
- Ek hi app mein service ko `infra.ts` seedha import karne diya. Bada ho to Chapter 27 ki tarah andar bhejo.

**Extra: load test.** Asli kaam ke liye `k6` ya `autocannon` lo. Soch yeh hai:
```ts
import { createServer } from "node:http";
const s = createServer((q, r) => setTimeout(() => r.end("ok"),
  Math.random() < 0.1 ? 60 : 5)).listen(0);
await new Promise((ok) => s.once("listening", ok));
const url = `http://localhost:${(s.address() as { port: number }).port}`;
const ms: number[] = [];
await Promise.all(Array.from({ length: 10 }, async () => {
  for (let i = 0; i < 30; i++) {
    const t = performance.now();
    await (await fetch(url)).text();
    ms.push(performance.now() - t);
  }
}));
ms.sort((a, b) => a - b);
const p = (x: number) => ms[Math.floor(ms.length * x)]!;
console.log(ms.length, "request. p95 p50 se 2 guna bada?",
            p(0.95) > 2 * p(0.5));
s.close();
```
10 mein se 1 request dheemi thi. p50 mein dikhi hi nahi, p95 ne pakad li.
