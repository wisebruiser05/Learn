# Part 4: Production

## 16. Testing

### Kahani
Gaadi bech ne se pehle: brake alag jaancho (**unit**), phir poori gaadi road par (**integration**). Dono.

### Matlab kya hai
- `node:test` + `node:assert` = andar hi, install nahi. **Vitest** bhi mashhoor.
- `app` aur `listen` **alag file** mein, taaki test bina port tay kiye chalaye.
- `mock.fn()`, `mock.timers` = nakli function, nakli ghadi.
- API test: **asli database** (alag, khaali) sabse bharosemand. Bahar ki company (email, LLM) nakli.

### Code
```ts file=app.ts
import express from "express";

type Bhejo = (ko: string) => Promise<void>;
export function appBanao(email: Bhejo) {
  const app = express();
  app.use(express.json());
  app.post("/signup", async (req, res) => {
    if (!req.body?.email?.includes("@")) return res.sendStatus(400);
    await email(req.body.email);
    res.status(201).json({ ok: true });
  });
  return app;
}
```

```ts file=app.test.ts
import assert from "node:assert/strict";
import { once } from "node:events";
import type { AddressInfo } from "node:net";
import { after, before, mock, test } from "node:test";
import { appBanao } from "./app.ts";

const email = mock.fn(async (ko: string) => {});
const server = appBanao(email).listen(0);
let url = "";
before(async () => {
  if (!server.listening) await once(server, "listening");
  url = `http://localhost:${(server.address() as AddressInfo).port}`;
});
after(() => server.close());

const post = (body: unknown) => fetch(`${url}/signup`, { method: "POST",
  headers: { "content-type": "application/json" },
  body: JSON.stringify(body) });

test("signup par email jaata hai", async () => {
  const r = await post({ email: "r@x.in" });
  assert.equal(r.status, 201);
  assert.deepEqual(email.mock.calls[0]?.arguments, ["r@x.in"]);
});
test("galat email par 400, email nahi jaata", async () => {
  const pehle = email.mock.callCount();
  assert.equal((await post({ email: "chai" })).status, 400);
  assert.equal(email.mock.callCount(), pehle);
});
```

```sh
node --test
```

### Line by line
- `email` **andar diya** (dependency injection), isliye nakli dena aasaan.
- `listen(0)` = koi bhi khaali port. Tests saath chal sakte hain.

### Galti mat karna
Sab kuch mock kar diya to tum apne mock ko test kar rahe ho. SQL sach mein chalao. Aur test ek doosre par nirbhar na hon: kram badla to bhi pass.

### Yaad rakho
app alag, listen alag. Bahar wala nakli.

### Practice
Q16.1 `bill()` function ke 3 test, ek error wala (`assert.throws`).
Q16.2 `mock.timers` se 1 ghante ka cache bina ruke jaancho.
Q16.3 Database test: har test transaction mein, ant mein ROLLBACK. Kyun badhiya?
Q16.4 `--experimental-test-coverage`: 100% coverage matlab bug nahi?
Q16.5 Vitest mein wahi test likho.

## 17. Tezi: Worker threads aur Cache

### Kahani
Waiter ko 1000 roti belne bheja to dhaba band. **Alag rasoiya** (worker) rakho.

### Matlab kya hai
- CPU wala bhaari kaam → `worker_threads`. Intezaar wala → waise hi theek.
- `cluster` ya kai container = har CPU core par ek server.
- Pehle **naapo**: `node --cpu-prof`, `monitorEventLoopDelay`.
- Cache: LRU + TTL. Kai server hon to Redis.

### Code
```ts file=prime.mjs
import { parentPort, workerData } from "node:worker_threads";
let n = 0;
for (let i = 2; i < workerData; i++) {
  let ok = true;
  for (let j = 2; j * j <= i; j++) if (i % j === 0) { ok = false; break; }
  if (ok) n++;
}
parentPort.postMessage(n);
```

```ts
import { once } from "node:events";
import { join } from "node:path";
import { Worker } from "node:worker_threads";

let tik = 0;
const ghadi = setInterval(() => tik++, 5);
const w = new Worker(join(process.cwd(), "prime.mjs"),
                     { workerData: 2_000_000 });
const [n] = await once(w, "message");
console.log("primes:", n, "| waiter azaad tha:", tik > 5);

tik = 0;
const t = Date.now();
while (Date.now() - t < 100);                    // bhaari kaam yahin
console.log("tab tak ghanti:", tik);
clearInterval(ghadi);
```

### Line by line
- Worker ke waqt ghadi tik-tik karti rahi. Neeche wale loop mein **0**: server jam.
- `workerData` = bhejo, `postMessage` = wapas.

### Galti mat karna
Har request par naya Worker mat banao, banana mehnga hai. **Pool** rakho (`piscina` library). Aur regex se bhi server jam ho sakta hai (**ReDoS**): `/(a+)+$/` jaise pattern se bacho.

### Yaad rakho
Intezaar = async. Hisaab = worker. Pehle naapo.

### Practice
Q17.1 `ekKaam(n)` function jo worker chala kar Promise de, error bhi sambhale.
Q17.2 LRU cache: 2 ki had, TTL ke saath.
Q17.3 Event loop ki der naapo.
Q17.4 Memory leak ke 3 aam kaaran, kaise dhoondhoge?
Q17.5 10 kaam, ek waqt mein sirf 3 (`p-limit` jaisa).

## 18. Fastify aur NestJS

### Kahani
Express = khaali kamra, jaise marzi sajao. **Fastify** = tez, jaanch saath mein. **NestJS** = poora school: kaunsi cheez kahan, sab tay. (Java/Spring yaad hai? Bilkul waisa.)

### Matlab kya hai

| | Express | Fastify | NestJS |
|---|---|---|---|
| shuruaat | sabse aasaan | aasaan | zyada seekhna |
| tezi | theek | sabse tez | andar Express/Fastify |
| jaanch | khud (Zod) | schema andar | pipes |
| kab | chhota, seekhna | tez API | badi team |

### Code
Fastify (`inject` = bina port ke test):

```ts
import Fastify from "fastify";

const app = Fastify();
app.post<{ Body: { naam: string } }>("/namaste", {
  schema: { body: { type: "object", required: ["naam"],
    properties: { naam: { type: "string", minLength: 2 } } } },
}, async (req) => ({ jawab: `Namaste ${req.body.naam}` }));

for (const naam of ["Riya", "R"]) {
  const r = await app.inject({ method: "POST", url: "/namaste",
                               payload: { naam } });
  console.log(r.statusCode, r.json().jawab ?? r.json().message);
}
```

NestJS:

```ts file=server.ts
import "reflect-metadata";
import { Controller, Get, Inject, Injectable, Module, NotFoundException,
         Param, ParseIntPipe } from "@nestjs/common";
import { NestFactory } from "@nestjs/core";

@Injectable()
class SaamanService {
  #sab = [{ id: 1, naam: "pen" }];
  ek(id: number) {
    const s = this.#sab.find((x) => x.id === id);
    if (!s) throw new NotFoundException("nahi mila");
    return s;
  }
}
@Controller("saaman")
class SaamanController {
  constructor(@Inject(SaamanService) private s: SaamanService) {}
  @Get(":id")
  ek(@Param("id", ParseIntPipe) id: number) { return this.s.ek(id); }
}
@Module({ controllers: [SaamanController], providers: [SaamanService] })
class AppModule {}

const app = await NestFactory.create(AppModule, { logger: false });
await app.listen(process.env.PORT ?? 3000);
```

```try
GET /saaman/1
GET /saaman/9
GET /saaman/chai
```

### Line by line
- Fastify ne "R" ko khud mana kiya, schema se.
- Nest: `@Module` jodta hai, `@Inject` service laata hai, `@Get` raasta.
- Nest ke `@...` (decorators) seedhe `node server.ts` se nahi chalte, `nest start` compile karta hai.

### Galti mat karna
Framework badalne se dheemi SQL tez nahi hoti. 90% waqt database mein jaata hai. Pehle naapo.

### Yaad rakho
Seekho Express, tezi Fastify, badi team Nest.

### Practice
Q18.1 Fastify mein `GET /jod/:a/:b`.
Q18.2 Nest mein `POST` jodo, naam khaali ho to 400.
Q18.3 Nest ke Guard, Pipe, Interceptor: Express mein kaun?
Q18.4 Hono, Bun, Deno: ek-ek line.

## 19. Deploy: duniya ke saamne

### Kahani
Dhaba band karne ka tareeka: "naye grahak nahi, par jo baithe hain woh khana kha lein", phir batti band. Yahi **graceful shutdown**.

### Matlab kya hai
- Deploy par server ko `SIGTERM` milta hai. Naye mat lo, purane poore karo, database band karo.
- `NODE_ENV=production`. Settings environment se, shuru mein hi jaancho.
- **Docker** = app + Node + sab ek dabbe mein.
- CI: `npm ci` → `tsc` → test → build → deploy.

### Code
```ts file=server.ts
import express from "express";
import { setTimeout as ruko } from "node:timers/promises";

const app = express();
app.get("/dheema", async (req, res) => {
  await ruko(300);
  console.log("dheema kaam poora");
  res.send("khana mil gaya");
});
app.get("/band", (req, res) => {              // sirf dikhane ke liye
  res.send("theek");
  process.kill(process.pid, "SIGTERM");
});
const server = app.listen(process.env.PORT ?? 3000);

process.once("SIGTERM", () => {
  console.log("SIGTERM: naye band, purane poore karo");
  setTimeout(() => process.exit(1), 10_000).unref();
  setInterval(() => server.closeIdleConnections(), 100).unref();
  server.close(() => {                        // yahan: await pool.end()
    console.log("batti band");
    process.exit(0);
  });
});
app.get("/dono", async (req, res) => {
  const p = `http://localhost:${process.env.PORT}`;
  const khana = fetch(`${p}/dheema`);
  await ruko(50);
  await fetch(`${p}/band`);
  res.send(await (await khana).text());
});
```

```try
GET /dono
wait 0.5
```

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

### Line by line
- SIGTERM beech mein aaya, phir bhi khana mila, phir batti band.
- `closeIdleConnections`: browser connection khula chhod deta hai (keep-alive). Yeh line hatao to band hone mein kai second lagte hain.
- 10 second mein na ho to zabardasti (`exit(1)`).
- Dockerfile: pehle `package.json`, isliye code badla to install dobara nahi. `USER node` = root nahi. `CMD` mein seedha `node`, `npm start` SIGTERM theek se aage nahi deta.

### Galti mat karna
`.dockerignore` mein `node_modules`, `.env`, `.git` daalo. `.env` image mein chala gaya to secrets sabke paas.

### Yaad rakho
SIGTERM suno, poora karo, band karo.

### Practice
Q19.1 `config.ts`: Zod se env jaancho, galat ho to shuru hi na ho.
Q19.2 GitHub Actions ki CI file likho.
Q19.3 Blue-green aur rolling deploy: farak.
Q19.4 Deploy se pehle ki 8 cheezon ki checklist.
Q19.5 Database migration aur deploy ka kram?

## 20. MCP Server: AI ko auzaar do

### Kahani
AI Agents book mein MCP = "AI ka USB port" padha. Ab TypeScript mein apna **USB device** banao: koi bhi AI app (Claude Code, IDE) tumhari dukaan se baat kare.

### Matlab kya hai
- `npm i @modelcontextprotocol/sdk`
- `McpServer` + `registerTool(naam, { description, inputSchema }, kaam)`.
- Jawab: `{ content: [{ type: "text", text }] }`. Gadbad: `isError: true`.
- **stdio** = computer par, **Streamable HTTP** = internet par.

### Code
```ts file=mcp.ts
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { z } from "zod";

const stock = new Map([["pen", 5], ["bag", 1]]);
export function mcpBanao() {
  const s = new McpServer({ name: "dukaan", version: "1.0.0" });
  s.registerTool("stock_dekho", {
    description: "Dukaan mein kitni cheez bachi hai",
    inputSchema: { naam: z.string().describe("jaise pen") },
    annotations: { readOnlyHint: true },
  }, async ({ naam }) => {
    const n = stock.get(naam);
    return n === undefined
      ? { isError: true, content: [{ type: "text",
          text: `${naam} nahi. Yeh hain: ${[...stock.keys()].join(", ")}` }] }
      : { content: [{ type: "text", text: `${naam}: ${n}` }] };
  });
  return s;
}
```

Client bana kar jaancho:

```ts
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { InMemoryTransport } from "@modelcontextprotocol/sdk/inMemory.js";
import { mcpBanao } from "./mcp.ts";

const [a, b] = InMemoryTransport.createLinkedPair();
await mcpBanao().connect(a);
const client = new Client({ name: "test", version: "1.0.0" });
await client.connect(b);

const { tools } = await client.listTools();
console.log(tools.map((t) => `${t.name}: ${t.description}`));
for (const args of [{ naam: "pen" }, { naam: "hathi" }, { naam: 5 }]) {
  const r = await client.callTool({ name: "stock_dekho", arguments: args });
  const [c] = r.content as { text: string }[];
  const [text] = c!.text.split(": Invalid arguments");
  console.log(r.isError ? "GALTI" : "OK", text);
}
await client.close();
```

Apne computer par (stdio):

```ts norun
import { StdioServerTransport } from
  "@modelcontextprotocol/sdk/server/stdio.js";
await mcpBanao().connect(new StdioServerTransport());
```

### Line by line
- Galti mein bhi **kya karna hai** bataya ("Yeh hain: ..."), AI khud sudhaar leta hai.
- `naam: 5` ko Zod ne roka, hamara kaam chala hi nahi.

### Galti mat karna
stdio server mein `console.log` **mat** karo! stdout par hi MCP ki baat hoti hai, tumhara log use tod dega. `console.error` lo. Aur jo tool data badle, us par login aur insaan ki haan.

### Yaad rakho
Saaf naam, saaf description, saaf galti.

### Practice
Q20.1 `bech_do(naam, kitne)` tool, stock kam ho to error.
Q20.2 Tool ki description kharaab aur achhi: example.
Q20.3 Resource jodo: `dukaan://niyam`.
Q20.4 `console.log` wali galti kaise pakdoge?
Q20.5 Internet wale MCP server par kya-kya suraksha?

## Revision Test 4

R4.1 `app` aur `listen` alag kyun?
R4.2 Worker thread kab, async kab?
R4.3 SIGTERM par 3 kadam.
R4.4 Docker mein `package.json` pehle copy kyun?
R4.5 MCP stdio server mein log kahan?
R4.6 Nest ka `@Injectable` kya deta hai?

## Project 4: Agent Backend + MCP

**Goal:** Ek asli backend: chat API jo **SSE** se jawab bahaye, tools **MCP server** se aayein, baatein PostgreSQL mein. React book ka chat app isi se baat karega!

**Kaise dikhega:**

```text
POST /chat {"text":"pen kitne hain?"}
event: tool   data: {"naam":"stock_dekho","args":{"naam":"pen"}}
event: text   data: {"t":"Dukaan "}
event: text   data: {"t":"mein "}
event: text   data: {"t":"pen: 5"}
event: done   data: {"chat":1}
```

**Niyam:**

- `Model` ek interface. Nakli model se test, asli baad mein lage.
- Tools ki list MCP client se aaye, code mein likhi nahi.
- Token zaroori. Har user ko sirf apni baatein.
- Max 5 tool chakkar. User gaya to ruk jao.
- 4 test, asli database par.

**Steps:**

1. Tables: `chats`, `messages`.
2. `Model` interface aur nakli model.
3. Agent loop jo events `yield` kare (async generator).
4. `/chat` SSE, `/chats/:id` itihaas.
5. Auth, had, shutdown. 6. Tests.

**Extra challenge:** Asli model lagao (sirf ek file badalni chahiye).
