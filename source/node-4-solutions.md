### Q16.1
```ts file=bill.ts
export function bill(rs: number, kitne: number): number {
  if (kitne < 1) throw new RangeError("kitne >= 1");
  return rs * kitne * (kitne >= 10 ? 0.9 : 1);
}
```
```ts file=bill.test.ts
import assert from "node:assert/strict";
import { test } from "node:test";
import { bill } from "./bill.ts";
test("seedha", () => assert.equal(bill(10, 2), 20));
test("10 par chhoot", () => assert.equal(bill(10, 10), 90));
test("zero mana", () => assert.throws(() => bill(10, 0), RangeError));
```
```sh
node --test --test-reporter=dot
```
### Q16.2
```ts file=cache.test.ts
import assert from "node:assert/strict";
import { mock, test } from "node:test";
test("1 ghante baad khaali", () => {
  mock.timers.enable({ apis: ["Date"], now: 0 });
  const c = { v: "chai", tak: Date.now() + 3_600_000 };
  const lao = () => (Date.now() < c.tak ? c.v : null);
  assert.equal(lao(), "chai");
  mock.timers.tick(3_600_001);
  assert.equal(lao(), null);
});
```
```sh
node --test --test-reporter=dot
```
### Q16.3
Har test saaf database se shuru, safai muft, tez. Kami: jo code khud BEGIN/COMMIT karta hai use alag tareeka chahiye (har test ke pehle `TRUNCATE`).
### Q16.4
Nahi. Line chali matlab jawab **sahi tha** yeh nahi. Coverage batata hai kya **bilkul nahi** jaancha.
### Q16.5
```ts file=bill.test.ts
import { expect, test } from "vitest";
const bill = (rs: number, n: number) => rs * n;
test("seedha", () => expect(bill(10, 2)).toBe(20));
```
```sh
npx vitest run --reporter=dot 2>&1 | grep Tests
```
### Q17.1
```ts file=jod.mjs
import { parentPort, workerData } from "node:worker_threads";
if (workerData < 0) throw new Error("ulta number");
let s = 0;
for (let i = 1; i <= workerData; i++) s += i;
parentPort.postMessage(s);
```
```ts
import { join } from "node:path";
import { Worker } from "node:worker_threads";
const ekKaam = (n: number) => new Promise<number>((ok, no) => {
  const w = new Worker(join(process.cwd(), "jod.mjs"), { workerData: n });
  w.once("message", ok);
  w.once("error", no);
  w.once("exit", (c) => c && no(new Error(`band: ${c}`)));
});
console.log(await ekKaam(1000));
await ekKaam(-1).catch((e) => console.log("pakda:", e.message));
```
### Q17.2
```ts
class Cache<V> {
  #m = new Map<string, { v: V; tak: number }>();
  readonly had: number; readonly ms: number;
  constructor(had: number, ms: number) { this.had = had; this.ms = ms; }
  get(k: string): V | undefined {
    const x = this.#m.get(k);
    if (!x) return;
    this.#m.delete(k);
    if (x.tak < Date.now()) return;
    this.#m.set(k, x);                       // sabse naya ban gaya
    return x.v;
  }
  set(k: string, v: V) {
    this.#m.delete(k);
    this.#m.set(k, { v, tak: Date.now() + this.ms });
    if (this.#m.size > this.had) this.#m.delete(this.#m.keys().next().value!);
  }
}
const c = new Cache<number>(2, 1000);
c.set("a", 1); c.set("b", 2); c.get("a"); c.set("c", 3);
console.log(c.get("a"), c.get("b"), c.get("c"));
```
`b` sabse purana tha, gaya.
### Q17.3
```ts
import { monitorEventLoopDelay } from "node:perf_hooks";
import { setTimeout as ruko } from "node:timers/promises";
const h = monitorEventLoopDelay({ resolution: 5 });
h.enable();
await ruko(30);
const t = Date.now(); while (Date.now() - t < 80);
await ruko(20);
console.log("jam 60ms se zyada?", h.max / 1e6 > 60);
```
### Q17.4
Kabhi saaf na hone wala Map/cache, na hataye listeners/timers, closure mein pakda bada data. `node --inspect` + Chrome DevTools ka heap snapshot, do baar lo aur milao.
### Q17.5
```ts
import { setTimeout as ruko } from "node:timers/promises";
async function had<T, R>(list: T[], n: number, fn: (x: T) => Promise<R>) {
  const out: R[] = [];
  let i = 0;
  const worker = async () => {
    while (i < list.length) { const j = i++; out[j] = await fn(list[j]!); }
  };
  await Promise.all(Array.from({ length: n }, worker));
  return out;
}
let abhi = 0, max = 0;
const r = await had([1, 2, 3, 4, 5, 6, 7], 3, async (x) => {
  max = Math.max(max, ++abhi);
  await ruko(5);
  abhi--;
  return x * 2;
});
console.log(r, "ek saath max", max);
```
### Q18.1
```ts
import Fastify from "fastify";
const app = Fastify();
app.get<{ Params: { a: number; b: number } }>("/jod/:a/:b", {
  schema: { params: { type: "object",
    properties: { a: { type: "number" }, b: { type: "number" } } } },
}, async (req) => ({ jod: req.params.a + req.params.b }));
console.log((await app.inject("/jod/4/5")).body);
```
Schema ne text ko number bhi bana diya.
### Q18.2
```ts file=server.ts
import "reflect-metadata";
import { BadRequestException, Body, Controller, Module, Post }
  from "@nestjs/common";
import { NestFactory } from "@nestjs/core";
@Controller("saaman")
class C {
  @Post()
  naya(@Body() b: { naam?: string }) {
    if (!b?.naam?.trim()) throw new BadRequestException("naam do");
    return { naam: b.naam };
  }
}
@Module({ controllers: [C] })
class M {}
await (await NestFactory.create(M, { logger: false }))
  .listen(process.env.PORT ?? 3000);
```
```try
POST /saaman {"naam": "bag"}
POST /saaman {}
```
### Q18.3
Guard = login wala middleware. Pipe = Zod jaanch. Interceptor = pehle aur baad ka kaam (log, waqt). Filter = error handler.
### Q18.4
Hono: bahut chhota, har jagah (edge par bhi) chalta hai. Bun: Node jaisa doosra runtime, tez, sab ek mein. Deno: ijaazat maang kar chalne wala runtime.
### Q19.1
```ts
import { z } from "zod";
const Env = z.object({
  DATABASE_URL: z.string().startsWith("postgres"),
  JWT_SECRET: z.string().min(32),
  PORT: z.coerce.number().default(3000),
});
const r = Env.safeParse({ DATABASE_URL: "postgres://x", JWT_SECRET: "chhota" });
if (!r.success) console.log(z.prettifyError(r.error));
// asli app mein yahin process.exit(1)
```
### Q19.2
```yaml norun
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    services:
      db:
        image: postgres
        env: { POSTGRES_PASSWORD: test }
        ports: ["5432:5432"]
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with: { node-version: 24, cache: npm }
      - run: npm ci
      - run: npx tsc
      - run: npm test
        env:
          DATABASE_URL: postgres://postgres:test@localhost:5432/postgres
```
(Actions ke number badalte rehte hain, unke page par dekh lo.)
### Q19.3
Blue-green: naya poora set khada karo, ek jhatke mein sabko udhar bhejo, gadbad to wapas. Rolling: ek-ek server badlo, thodi der dono version saath chalte hain.
### Q19.4
Env jaanch, HTTPS, helmet + rate limit, saaf logs, healthz/readyz, graceful shutdown, backup **restore karke dekha**, `npm audit` aur tests hare.
### Q19.5
Pehle migration jo **purane code ke saath bhi chale** (naya column), phir code, phir baad mein purana column hatao.
### Q20.1
```ts
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { InMemoryTransport } from "@modelcontextprotocol/sdk/inMemory.js";
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { z } from "zod";
const stock = new Map([["pen", 5]]);
const s = new McpServer({ name: "d", version: "1.0.0" });
s.registerTool("bech_do", {
  description: "Cheez becho, stock ghatega. Pehle user se pakka poochho.",
  inputSchema: { naam: z.string(), kitne: z.number().int().positive() },
  annotations: { destructiveHint: true },
}, async ({ naam, kitne }) => {
  const n = stock.get(naam) ?? 0;
  if (n < kitne) return { isError: true,
    content: [{ type: "text", text: `sirf ${n} ${naam} bache` }] };
  stock.set(naam, n - kitne);
  return { content: [{ type: "text", text: `bika, ab ${n - kitne}` }] };
});
const [a, b] = InMemoryTransport.createLinkedPair();
await s.connect(a);
const c = new Client({ name: "t", version: "1.0.0" });
await c.connect(b);
for (const kitne of [3, 3]) {
  const r = await c.callTool({ name: "bech_do",
                               arguments: { naam: "pen", kitne } });
  console.log((r.content as { text: string }[])[0]!.text);
}
await c.close();
```
### Q20.2
Kharaab: "stock". Achhi: "Dukaan mein ek cheez kitni bachi hai batata hai. Sirf padhta hai. Naam chhote akshar mein, jaise 'pen'. Daam ke liye daam_dekho lo."
### Q20.3
```ts norun
s.registerResource("niyam", "dukaan://niyam",
  { title: "Dukaan ke niyam", mimeType: "text/plain" },
  async (uri) => ({ contents: [{ uri: uri.href, text: "Udhaar band hai." }] }));
```
### Q20.4
Client bolega "JSON galat" ya chup atkega. `npx @modelcontextprotocol/inspector node mcp.ts` se dekho.
### Q20.5
HTTPS, OAuth login, `Origin` jaanch, rate limit, har tool par ijaazat, log, aur tool ke jawab ko bhi "bharosa nahi" maano (prompt injection).
### R4.1
Test bina asli port ke app chala sake, aur nakli cheezein de sake.
### R4.2
CPU jalta hai to worker. Kisi ka intezaar hai to async.
### R4.3
Naye mat lo, chalte hue poore karo, connections band karke niklo (had ke saath).
### R4.4
Docker parat yaad rakhta hai. Code badla par packages nahi, to install dobara nahi hota.
### R4.5
`console.error` (stderr).
### R4.6
Nest ko batata hai ki yeh class woh khud bana kar jahan chahiye wahan de.
### P4
```ts file=model.ts
export type Msg = { kaun: "user" | "agent" | "tool"; text: string };
export type Tool = { name: string; description?: string; inputSchema: object };
export type Kadam =
  | { type: "text"; t: string }
  | { type: "tool"; naam: string; args: Record<string, unknown> };
export interface Model {
  bolo(m: readonly Msg[], tools: Tool[], signal: AbortSignal):
    AsyncIterable<Kadam>;
}
/** NAKLI model: fixed niyam se jawab. Asli ke liye bas yeh file badlo. */
export const nakli: Model = {
  async *bolo(m, tools) {
    const last = m.at(-1)!;
    const cheez = /(\w+) kitne/.exec(last.text)?.[1];
    if (last.kaun === "user" && cheez && tools.length)
      yield { type: "tool", naam: tools[0]!.name, args: { naam: cheez } };
    else if (last.kaun === "tool")
      for (const t of ["Dukaan ", "mein ", last.text])
        yield { type: "text", t };
    else yield { type: "text", t: "Stock ke baare mein poochho." };
  },
};
```
```ts file=mcp.ts
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { InMemoryTransport } from "@modelcontextprotocol/sdk/inMemory.js";
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { z } from "zod";

const stock = new Map([["pen", 5], ["bag", 1]]);
export async function toolbox() {
  const s = new McpServer({ name: "dukaan", version: "1.0.0" });
  s.registerTool("stock_dekho", {
    description: "Dukaan mein kitni cheez bachi hai",
    inputSchema: { naam: z.string() },
  }, async ({ naam }) => ({
    content: [{ type: "text",
      text: `${naam}: ${stock.get(naam) ?? "nahi hai"}` }],
  }));
  const [a, b] = InMemoryTransport.createLinkedPair();
  await s.connect(a);
  const c = new Client({ name: "backend", version: "1.0.0" });
  await c.connect(b);
  return {
    list: async () => (await c.listTools()).tools,
    chalao: async (name: string, args: Record<string, unknown>) => {
      const r = await c.callTool({ name, arguments: args });
      return (r.content as { text: string }[]).map((x) => x.text).join("\n");
    },
    band: () => c.close(),
  };
}
export type Toolbox = Awaited<ReturnType<typeof toolbox>>;
```
```ts file=agent.ts
import type { Toolbox } from "./mcp.ts";
import type { Model, Msg } from "./model.ts";

export type Event =
  | { event: "text"; data: { t: string } }
  | { event: "tool"; data: { naam: string; args: object } };

export async function* agent(model: Model, box: Toolbox, m: Msg[],
                             signal: AbortSignal): AsyncGenerator<Event> {
  const tools = await box.list();
  for (let i = 0; i < 5; i++) {
    let text = "", tool = false;
    for await (const k of model.bolo(m, tools, signal)) {
      signal.throwIfAborted();
      if (k.type === "text") {
        text += k.t;
        yield { event: "text", data: { t: k.t } };
        continue;
      }
      tool = true;
      yield { event: "tool", data: { naam: k.naam, args: k.args } };
      m.push({ kaun: "tool", text: await box.chalao(k.naam, k.args)
        .catch((e: Error) => `ERROR ${e.message}`) });
    }
    if (text) m.push({ kaun: "agent", text });
    if (!tool) return;
  }
  yield { event: "text", data: { t: "Had aa gayi." } };
}
```
```ts file=app.ts
import express, { type ErrorRequestHandler } from "express";
import { jwtVerify } from "jose";
import type pg from "pg";
import { z } from "zod";
import { agent } from "./agent.ts";
import type { Toolbox } from "./mcp.ts";
import type { Model, Msg } from "./model.ts";

export const SCHEMA = `
  CREATE TABLE IF NOT EXISTS chats (
    id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY, user_id text NOT NULL);
  CREATE TABLE IF NOT EXISTS messages (
    id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    chat_id int NOT NULL REFERENCES chats, kaun text NOT NULL,
    text text NOT NULL);
  CREATE INDEX IF NOT EXISTS messages_chat ON messages (chat_id, id)`;
const Body = z.strictObject({
  text: z.string().trim().min(1).max(2000),
  chat: z.number().int().optional() });

export function appBanao(d: {
  db: pg.Pool; model: Model; box: Toolbox; key: Uint8Array }) {
  const itihaas = async (chat: number, user: string) => {
    const { rows } = await d.db.query<Msg>(`
      SELECT m.kaun, m.text FROM messages m JOIN chats c ON c.id = m.chat_id
      WHERE c.id = $1 AND c.user_id = $2 ORDER BY m.id`, [chat, user]);
    return rows;
  };
  const app = express();
  app.use(express.json({ limit: "20kb" }));
  app.get("/healthz", (req, res) => { res.send("ok"); });
  app.use(async (req, res, next) => {
    const t = req.get("authorization")?.replace(/^Bearer /, "") ?? "";
    const r = await jwtVerify(t, d.key, { algorithms: ["HS256"] })
      .catch(() => null);
    if (!r?.payload.sub) return res.status(401).json({ error: "login karo" });
    res.locals.user = r.payload.sub;
    next();
  });
  app.get("/chats/:id", async (req, res) => {
    const m = await itihaas(Number(req.params.id) || 0, res.locals.user);
    m.length ? res.json(m) : res.status(404).json({ error: "nahi mila" });
  });
  app.post("/chat", async (req, res) => {
    const b = Body.parse(req.body), user = res.locals.user;
    const m = b.chat ? await itihaas(b.chat, user) : [];
    if (b.chat && !m.length)
      return res.status(404).json({ error: "nahi mila" });
    const chat = b.chat ?? (await d.db.query(
      "INSERT INTO chats (user_id) VALUES ($1) RETURNING id",
      [user])).rows[0].id;
    const purane = m.length;
    m.push({ kaun: "user", text: b.text });

    const gaya = new AbortController();
    res.on("close", () => gaya.abort());
    res.writeHead(200, { "content-type": "text/event-stream",
                         "cache-control": "no-cache" });
    const bhejo = (event: string, data: object) =>
      res.write(`event: ${event}\ndata: ${JSON.stringify(data)}\n\n`);
    try {
      for await (const e of agent(d.model, d.box, m, gaya.signal))
        bhejo(e.event, e.data);
      bhejo("done", { chat });
    } catch (e) {
      if (!gaya.signal.aborted) {
        console.error("agent:", (e as Error).message);
        bhejo("error", { error: "gadbad ho gayi" });
      }
    } finally {
      const naye = m.slice(purane);
      await d.db.query(`INSERT INTO messages (chat_id, kaun, text)
        SELECT $1, * FROM unnest($2::text[], $3::text[])`,
        [chat, naye.map((x) => x.kaun), naye.map((x) => x.text)]);
      res.end();
    }
  });
  app.use(((e, req, res, next) => {
    if (e instanceof z.ZodError)
      return res.status(400).json({ error: z.prettifyError(e) });
    console.error("BUG:", e.message);
    res.status(e.status ?? 500).json({ error: "gadbad" });
  }) as ErrorRequestHandler);
  return app;
}
```
```ts file=server.ts
import pg from "pg";
import { SCHEMA, appBanao } from "./app.ts";
import { toolbox } from "./mcp.ts";
import { nakli } from "./model.ts";

const key = new TextEncoder().encode(
  process.env.JWT_SECRET ?? "seekhne-wali-chaabi-32-akshar-lambi");
const db = new pg.Pool({ connectionString: process.env.DATABASE_URL });
await db.query(SCHEMA);
const box = await toolbox();
const server = appBanao({ db, model: nakli, box, key })
  .listen(process.env.PORT ?? 3000);
process.once("SIGTERM", () => server.close(async () => {
  await box.band();
  await db.end();
}));
```
```ts file=app.test.ts
import assert from "node:assert/strict";
import { once } from "node:events";
import type { AddressInfo } from "node:net";
import { after, test } from "node:test";
import { SignJWT } from "jose";
import pg from "pg";
import { SCHEMA, appBanao } from "./app.ts";
import { toolbox } from "./mcp.ts";
import { nakli } from "./model.ts";

const key = new TextEncoder().encode("test-wali-chaabi-32-akshar-lambi-hai");
const db = new pg.Pool({ connectionString: process.env.DATABASE_URL });
await db.query(SCHEMA);
const box = await toolbox();
const server = appBanao({ db, model: nakli, box, key }).listen(0);
await once(server, "listening");
const url = `http://localhost:${(server.address() as AddressInfo).port}`;
after(async () => { server.close(); await box.band(); await db.end(); });

const pucho = async (user: string, raasta: string, body?: object) => {
  const t = await new SignJWT().setProtectedHeader({ alg: "HS256" })
    .setSubject(user).setExpirationTime("1h").sign(key);
  return fetch(url + raasta, { method: body ? "POST" : "GET",
    headers: { authorization: `Bearer ${t}`,
               "content-type": "application/json" },
    ...(body && { body: JSON.stringify(body) }) });
};
test("tool chalta hai aur jawab behta hai", async () => {
  const s = await (await pucho("riya", "/chat",
                               { text: "pen kitne hain?" })).text();
  assert.match(s, /event: tool\ndata: .*stock_dekho/);
  assert.match(s, /pen: 5/);
  assert.match(s, /event: done/);
});
test("doosre ki chat nahi dikhti", async () => {
  const s = await (await pucho("riya", "/chat", { text: "hi" })).text();
  const { chat } = JSON.parse(s.split("data: ").at(-1)!);
  assert.equal((await pucho("riya", `/chats/${chat}`)).status, 200);
  assert.equal((await pucho("om", `/chats/${chat}`)).status, 404);
  assert.equal((await pucho("om", "/chat", { text: "x", chat })).status, 404);
});
test("bina token 401", async () =>
  assert.equal((await fetch(`${url}/chats/1`)).status, 401));
test("khaali text 400", async () =>
  assert.equal((await pucho("riya", "/chat", { text: " " })).status, 400));
```
```sh
node --test --test-reporter=dot app.test.ts
```
Ab user ki tarah:
```ts
import { SignJWT } from "jose";
import pg from "pg";
import { SCHEMA, appBanao } from "./app.ts";
import { toolbox } from "./mcp.ts";
import { nakli } from "./model.ts";
const key = new TextEncoder().encode("seekhne-wali-chaabi-32-akshar-lambi");
const db = new pg.Pool({ connectionString: process.env.DATABASE_URL });
await db.query("DROP TABLE IF EXISTS messages, chats");
await db.query(SCHEMA);
const box = await toolbox();
const server = appBanao({ db, model: nakli, box, key }).listen(4567);
const t = await new SignJWT().setProtectedHeader({ alg: "HS256" })
  .setSubject("riya").setExpirationTime("1h").sign(key);
const headers = { authorization: `Bearer ${t}`,
                  "content-type": "application/json" };
const r = await fetch("http://localhost:4567/chat", { method: "POST", headers,
  body: JSON.stringify({ text: "pen kitne hain?" }) });
console.log((await r.text()).trim().replaceAll("\ndata", "   data")
  .replaceAll("\n\n", "\n"));
const i = await fetch("http://localhost:4567/chats/1", { headers });
console.log(await i.json());
server.close(); await box.band(); await db.end();
```
**Extra: asli model** (chalaya nahi gaya, API key chahiye). `npm i @anthropic-ai/sdk`:
```ts norun
import Anthropic from "@anthropic-ai/sdk";
import type { Model } from "./model.ts";
const client = new Anthropic();
export const claude: Model = {
  async *bolo(m, tools, signal) {
    const stream = client.messages.stream({
      model: "claude-opus-5-6", max_tokens: 16000,
      system: "Dukaan ke sahayak ho. Stock ke liye tool use karo.",
      tools: tools.map((t) => ({ name: t.name,
        description: t.description ?? "",
        input_schema: t.inputSchema as Anthropic.Tool.InputSchema })),
      messages: badlo(m),
    }, { signal });
    for await (const e of stream)
      if (e.type === "content_block_delta" && e.delta.type === "text_delta")
        yield { type: "text", t: e.delta.text };
    const jawab = await stream.finalMessage();
    if (jawab.stop_reason === "refusal")
      return void (yield { type: "text", t: "Ismein madad nahi kar sakta." });
    for (const b of jawab.content)
      if (b.type === "tool_use")
        yield { type: "tool", naam: b.name, args: b.input as never };
  },
};
```
`badlo()` = hamari baaton ko API ki shakl mein. Asli API ke liye `Msg` mein tool ka `id` aur model ke poore content blocks (thinking samet) bhi rakhne honge, aur wahi **bina badle** wapas bhejne honge: AI Agents book, "Tool calling" chapter.
