### Q1.1
```ts file=jod.ts
const n = process.argv.slice(2).map(Number);
console.log(n.reduce((a, b) => a + b, 0));
```
```sh
node jod.ts 3 4 5
```
### Q1.2
```ts file=jod.ts
const n = process.argv.slice(2).map(Number);
if (n.length === 0 || n.some(Number.isNaN)) {
  console.error("Sirf number do: node jod.ts 3 4");
  process.exit(1);
}
console.log(n.reduce((a, b) => a + b, 0));
```
```sh
node jod.ts 3 chai || echo "code $?"
```
### Q1.3
Memory: `heapUsed` = tumhare JS objects, `rss` = poora process. Lagataar badhe to leak. `uptime` = kitne second se chal raha.
### Q1.4
Achha: API, chat/live, AI agent (bahut intezaar wala kaam). Theek nahi: video banana, bhaari ganit, machine learning training (CPU ka kaam).
### Q1.5
```text
# .env  (git mein kabhi nahi!)
DATABASE_URL=postgresql://...
```
Git mein `.env.example` rakho jisme sirf naam hon.
### Q2.1
```ts file=hisaab.ts
export const jod = (a: number, b: number) => a + b;
export const guna = (a: number, b: number) => a * b;
```
```ts
import * as h from "./hisaab.ts";
console.log(h.jod(2, 3), h.guna(2, 3));
```
### Q2.2
`^` = 2.0.0 se kam koi bhi naya. `~` = sirf 1.2.x. Bina nishaan = theek wahi.
### Q2.3
`install` list dekh kar laata hai aur lock badal sakta hai. `ci` lock se **theek wahi** laata hai, farak ho to error, pehle `node_modules` saaf karta hai.
### Q2.4
Jab cheez kabhi-kabhi chahiye (bhaari PDF library), ya naam chalte waqt pata chale (plugins).
### Q2.5
Package ka program bina install kiye chala deta hai (ya apne project wala). Naam dhyan se likho, anjaan code chal raha hai.
### Q3.1
```ts
import { mkdir, readFile, readdir, writeFile } from "node:fs/promises";
await mkdir("n", { recursive: true });
await writeFile("n/a.txt", "1\n2\n");
await writeFile("n/b.txt", "3\n");
let kul = 0;
for (const f of await readdir("n"))
  if (f.endsWith(".txt"))
    kul += (await readFile(`n/${f}`, "utf8")).split("\n").length - 1;
console.log(kul);
```
### Q3.2
```ts
import { resolve, sep } from "node:path";
function surakshit(folder: string, naam: string): string {
  const base = resolve(folder), p = resolve(base, naam);
  if (!p.startsWith(base + sep)) throw new Error("bahar jaana mana");
  return p;
}
console.log(surakshit("up", "a.png").endsWith("up/a.png"));
try { surakshit("up", "../../etc/passwd"); }
catch (e) { console.log((e as Error).message); }
```
### Q3.3
```ts file=gino.ts
import { readFile, writeFile } from "node:fs/promises";
const n = Number(await readFile("n.json", "utf8").catch(() => 0)) + 1;
await writeFile("n.json", String(n));
console.log("Baar:", n);
```
```sh
node gino.ts
node gino.ts
```
### Q3.4
Likhte-likhte bijli gayi to aadhi file. `rename` ek jhatke mein hota hai: ya purani poori, ya nayi poori.
### Q3.5
```ts
import { mkdir, readdir, rename, writeFile } from "node:fs/promises";
import { extname, join } from "node:path";
await mkdir("d", { recursive: true });
for (const f of ["a.png", "b.txt", "c.png"]) await writeFile(join("d", f), "");
for (const f of await readdir("d", { withFileTypes: true })) {
  if (!f.isFile()) continue;
  const ghar = join("d", extname(f.name).slice(1) || "baaki");
  await mkdir(ghar, { recursive: true });
  await rename(join("d", f.name), join(ghar, f.name));
}
console.log((await readdir("d", { recursive: true })).sort());
```
### Q4.1
```ts
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";
await pipeline(
  Readable.from(["chai\npa", "ni\n"]),
  async function* (src) {
    let baaki = "", n = 0;
    for await (const c of src) {
      const l = (baaki + c).split("\n");
      baaki = l.pop() ?? "";
      for (const x of l) yield `${++n}. ${x}\n`;
    }
  },
  async (src) => { for await (const x of src) process.stdout.write(x); });
```
Chunk "pa|ni" beech se kata tha, `baaki` ne sambhala.
### Q4.2
```ts
import { createReadStream, createWriteStream } from "node:fs";
import { writeFile } from "node:fs/promises";
import { pipeline } from "node:stream/promises";
await writeFile("a", "x".repeat(200_000));
const r = createReadStream("a");
let chunks = 0;
r.on("data", () => chunks++);
await pipeline(r, createWriteStream("b"));
console.log(r.bytesRead, "bytes,", chunks, "tukde");
```
### Q4.3
```ts
import { createReadStream, createWriteStream } from "node:fs";
import { readFile, writeFile } from "node:fs/promises";
import { pipeline } from "node:stream/promises";
await writeFile("1", "ek "); await writeFile("2", "do");
await pipeline(async function* () {
  for (const f of ["1", "2"]) yield* createReadStream(f);
}, createWriteStream("3"));
console.log(await readFile("3", "utf8"));
```
### Q4.4
```ts
import { createHash } from "node:crypto";
import { createReadStream } from "node:fs";
import { writeFile } from "node:fs/promises";
import { pipeline } from "node:stream/promises";
await writeFile("a", "chai");
const h = createHash("sha256");
await pipeline(createReadStream("a"), h);
console.log(h.digest("hex").slice(0, 16));
```
### Q4.5
Nal tez, balti ka chhed chhota. Nal ko bolo ruk. Warna paani (data) RAM mein bhar kar behne lagega.
### Q5.1
```ts file=server.ts
import { createServer } from "node:http";
import { randomInt } from "node:crypto";
createServer((req, res) => {
  if (req.url === "/waqt") return res.end(new Date().toISOString());
  if (req.url === "/pasa") return res.end(String(randomInt(1, 7)));
  res.writeHead(404).end();
}).listen(process.env.PORT ?? 3000);
```
```try
GET /pasa
GET /kuch
```
### Q5.2
```ts file=server.ts
import { createServer } from "node:http";
createServer(async (req, res) => {
  let n = 0;
  for await (const c of req) {
    n += c.length;
    if (n > 1024) return res.writeHead(413).end("bahut bada");
  }
  res.end(`${n} bytes`);
}).listen(process.env.PORT ?? 3000);
```
```try
POST /x {"a": 1}
```
### Q5.3
```ts norun
if (req.url === "/file") {
  res.writeHead(200, { "content-type": "video/mp4" });
  await pipeline(createReadStream("film.mp4"), res);
}
```
`res` bhi ek Writable stream hai.
### Q5.4
200 theek. 201 ban gaya. 204 theek, kuch dikhane ko nahi. 301 hamesha ke liye pata badla. 400 tumne galat bheja. 401 login karo. 403 pata hai kaun ho, ijaazat nahi. 404 nahi hai. 409 takraav. 429 bahut zyada. 500 hamari galti.
### Q5.5
Raaste milana aur `:id`, body padhna + JSON, `res.json`, error ek jagah, middleware.
### R1.1
Intezaar wala kaam system ko deta hai, khud agle ko sunta hai. Kaam hua to event loop wapas bulata hai.
### R1.2
Us waqt poora server ruk jaata hai. Shuru mein config padhne ya CLI tool mein theek.
### R1.3
`pipeline` error par sab band karta hai aur `await` hota hai. `.pipe` nahi.
### R1.4
Kal naya version aa sakta hai jo tod de. "Mere yahan chal raha tha" ka sabse bada kaaran.
### R1.5
File nahi hai. Port par koi aur baitha hai. Us pate par koi sun nahi raha.
### R1.6
`../` se folder ke bahar. `resolve` aur jaanch, ya naam khud banao (uuid).
### P1
```ts file=line.ts
export type Line = { raasta: string; status: number; ms: number };
export function kholo(text: string): Line | null {
  const m = /^\S+ [A-Z]+ (\S+) (\d{3}) (\d+)$/.exec(text.trim());
  return m && { raasta: m[1]!, status: Number(m[2]), ms: Number(m[3]) };
}
```
```ts file=jaasoos.ts
import { createReadStream } from "node:fs";
import { createInterface } from "node:readline";
import { pipeline } from "node:stream/promises";
import { parseArgs } from "node:util";
import { createGunzip } from "node:zlib";
import { kholo } from "./line.ts";

const { values, positionals: [file] } = parseArgs({
  allowPositionals: true,
  options: { top: { type: "string", default: "2" } },
});
const status = new Map<number, number>(), raaste = new Map<string, number>();
let kul = 0, error = 0, tooti = 0, dheema = { ms: -1, raasta: "" };

try {
  const kahan = file ? createReadStream(file) : process.stdin;
  const steps = file?.endsWith(".gz") ? [kahan, createGunzip()] : [kahan];
  await pipeline([...steps, async (src: AsyncIterable<Buffer>) => {
    for await (const l of createInterface({ input: src as never })) {
      if (!l.trim()) continue;
      const x = kholo(l);
      if (!x) { tooti++; continue; }
      kul++;
      if (x.status >= 400) error++;
      status.set(x.status, (status.get(x.status) ?? 0) + 1);
      raaste.set(x.raasta, (raaste.get(x.raasta) ?? 0) + 1);
      if (x.ms > dheema.ms) dheema = x;
    }
  }]);
} catch (e) {
  const err = e as NodeJS.ErrnoException;
  console.error(err.code === "ENOENT"
    ? `File nahi mili: ${file}` : err.message);
  process.exit(1);
}
const bade = <K>(m: Map<K, number>) => [...m].sort((a, b) => b[1] - a[1]);
const pct = kul && Math.round((error / kul) * 100);
console.log(`Kul: ${kul}  Error: ${error} (${pct}%)`);
console.log("Status:", bade(status).map(([s, n]) => `${s}=${n}`).join(" "));
console.log("Top raaste:");
for (const [r, n] of bade(raaste).slice(0, Number(values.top)))
  console.log(`  ${n}  ${r}`);
console.log(`Sabse dheema: ${dheema.ms}ms ${dheema.raasta}`);
if (tooti) console.log("Tooti lines:", tooti);
```
```text file=access.log
2027-01-01T10:00:00Z GET /saaman 200 12
2027-01-01T10:00:01Z GET /saaman 200 15
2027-01-01T10:00:02Z GET /saaman 404 3
2027-01-01T10:00:03Z POST /orders 500 40
yeh line tooti hai
2027-01-01T10:00:04Z POST /orders 201 60
2027-01-01T10:00:05Z GET /report 200 900
```
```sh
node jaasoos.ts access.log
gzip -k access.log && node jaasoos.ts --top 1 access.log.gz | tail -4
cat access.log | node jaasoos.ts | head -1
node jaasoos.ts nahi.log || echo "code $?"
```
