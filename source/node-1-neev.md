# Is book ko kaise padhein

- **Pehle:** JavaScript + TypeScript book. Chapter 9 se Databases book bhi (thodi SQL).
- Har code **TypeScript** mein hai. Node 24 ya naya `.ts` file seedha chala deta hai: `node server.ts`.
- Output, request aur jawab sab sach mein chala kar nikale gaye hain (Node 26, Express 5).
- "Server ki screen" = jis terminal mein server chal raha hai, wahan kya dikha.

**Setup:** har chapter ke liye ek folder:

```sh norun
mkdir seekho && cd seekho
npm init -y && npm pkg set type=module
npm install express zod
npm install -D typescript @types/node @types/express
```

## Study Plan: tick lagate jao

{{TICKS}}

# Part 1: Node ki Neev

## 1. Node kya hai

### Kahani
JavaScript browser ke **ghar mein band** thi. Kisi ne use bahar nikaal kar computer par chala diya: ab woh file padh sakti hai, server ban sakti hai. Woh ghar se bahar wali duniya = **Node.js**.

**Ek waiter wala dhaba:** waiter order lekar kitchen ko deta hai aur ruk kar khada nahi rehta, doosri table par jaata hai. Khana bana to ghanti. Ek hi waiter, 100 table! Yeh **event loop** hai.

### Matlab kya hai
- Node = V8 (Chrome ka JS engine) + file, network, process ke auzaar.
- `window`, `document` nahi hai. `process`, `Buffer`, `node:fs` hai.
- Ek dhaaga (thread) tumhara code chalata hai. Intezaar wala kaam (file, network) peeche hota hai.
- `process.argv` = terminal se aaye shabd. `process.env` = settings.

### Code
```ts file=hello.ts
const [naam = "dost"] = process.argv.slice(2);
console.log(`Namaste ${naam}!`);
console.log("Rang:", process.env.RANG ?? "pata nahi");
if (naam === "chor") {
  console.error("Mana hai");
  process.exitCode = 1;
}
```

```sh
node hello.ts Riya
RANG=neela node hello.ts
node hello.ts chor || echo "code $?"
```

### Line by line
- `process.argv` ke pehle do = node aur file ka pata, isliye `slice(2)`.
- `RANG=neela` = sirf is baar ke liye setting.
- `exitCode` 0 = sab theek, baaki = gadbad. CI isi se samajhta hai.

### Galti mat karna
Waiter ko **khana banane** mat bhejo! Bhaari hisaab (10 second ka loop) likha to saari tables ruk jayengi. Chapter 17 mein ilaaj.

### Yaad rakho
Node = JS ghar se bahar. Ek waiter, bahut tables.

### Practice
Q1.1 `jod.ts`: terminal se numbers lo, jod do. `node jod.ts 3 4 5`.
Q1.2 Galat number aaye to error likho aur exit code 1.
Q1.3 `process.memoryUsage()` aur `process.uptime()` kya batate hain?
Q1.4 Node kis kaam ke liye achha, kis ke liye nahi? 3-3.
Q1.5 `.env` file se setting: `node --env-file=.env app.ts`.

## 2. Modules aur npm

### Kahani
Lego: apne tukde (tumhari files), box ke saath aaye tukde (`node:...`), aur doston ke tukde (**npm**). `package.json` = list ki kaunse doston ke tukde chahiye.

### Matlab kya hai
- `import { x } from "./meri.ts"` = apni. `"node:fs"` = Node ki. `"zod"` = npm ki.
- `dependencies` = chalane ke liye. `devDependencies` = sirf banate waqt.
- `package-lock.json` = theek kaunsa version. Git mein daalo. Server par `npm ci`.
- `scripts` = chhote naam: `npm run dev`.
- `"type": "module"` = naya `import` wala tareeka (ESM). Purana `require` = CommonJS.

### Code
```json file=package.json
{
  "name": "dukaan",
  "type": "module",
  "imports": { "#lib/*": "./lib/*" },
  "scripts": {
    "dev": "node --watch app.ts",
    "start": "node app.ts",
    "test": "node --test"
  }
}
```

```ts file=lib/bill.ts
export const bill = (rs: number, kitne = 1): string => `${rs * kitne} rupaye`;
```

```ts file=app.ts
import { basename } from "node:path";
import { bill } from "#lib/bill.ts";

console.log(bill(20, 3), "|", basename(import.meta.filename));
```

```sh
npm run --silent start
npm pkg get scripts.dev
```

### Line by line
- `#lib/*` = apna shortcut, `../../../lib` se chhutkara.
- `import.meta.filename` = yeh file kahan hai.
- `--watch` = file badli to khud dobara chalo.

### Galti mat karna
Kisi bhi package ko bina dekhe install mat karo: naam ki spelling, kitne log use karte hain, kab update hua. `npm audit` chalao. Milte-julte naam wale chor package hote hain! Aur `node_modules` git mein nahi.

### Yaad rakho
package.json = list, lock = pakka version, `npm ci` = server par.

### Practice
Q2.1 `hisaab.ts` se `jod`, `guna` export karo aur use karo.
Q2.2 `^1.2.3`, `~1.2.3`, `1.2.3`: farak.
Q2.3 `npm install` aur `npm ci` ka farak.
Q2.4 `await import("./x.ts")` kab?
Q2.5 `npx` kya karta hai?

## 3. Files aur Folders

### Kahani
Almari kholo, file nikaalo, padho, likho, wapas rakho. Node ke haath = `node:fs/promises`.

### Matlab kya hai
- `readFile`, `writeFile`, `appendFile`, `readdir`, `mkdir`, `rm`, `stat`.
- Hamesha `node:fs/promises` wala, `await` ke saath. `readFileSync` waiter ko rok deta hai.
- `path.join` se raasta banao, `+` se nahi.
- Error ka `code`: `ENOENT` = file nahi hai, `EACCES` = ijaazat nahi.

### Code
```ts
import { mkdir, readFile, readdir, stat, writeFile } from "node:fs/promises";
import { extname, join } from "node:path";

await mkdir("ghar/photo", { recursive: true });
await writeFile("ghar/diary.txt", "Aaj chai pi.\n");
await writeFile("ghar/photo/goa.png", "nakli photo");

for (const f of await readdir("ghar", { recursive: true })) {
  const s = await stat(join("ghar", f));
  if (s.isFile()) console.log(f, extname(f), s.size);
}

async function padho<T>(file: string, nahiTo: T): Promise<T> {
  try {
    return JSON.parse(await readFile(file, "utf8"));
  } catch (e) {
    if ((e as NodeJS.ErrnoException).code === "ENOENT") return nahiTo;
    throw e;
  }
}
console.log(await padho("nahi-hai.json", { score: 0 }));
```

### Line by line
- `recursive: true` = beech ke folder bhi bana do.
- `"utf8"` na do to text nahi, **Buffer** (kachche bytes) milega.
- Sirf `ENOENT` ko sambhala. Toota JSON chhupaya nahi.

### Galti mat karna
"Pehle dekho file hai, phir kholo" mat karo, beech mein koi hata sakta hai. Seedha kholo, error pakdo. Aur user se aaya naam `join` mein: `../../etc/passwd` se woh bahar nikal jayega! `resolve` karke jaancho ki folder ke andar hi hai.

### Yaad rakho
promises wala fs, `await`, `ENOENT`.

### Practice
Q3.1 Folder ki saari `.txt` files ki lines gino.
Q3.2 `surakshit(folder, naam)`: bahar jaane wala raasta mana kare.
Q3.3 JSON file mein counter: har baar chalane par 1 badhe.
Q3.4 Adhoori file se bachav: pehle `.tmp` likho, phir `rename`. Kyun?
Q3.5 Files ko extension ke hisaab se folder mein baanto.

## 4. Streams aur Buffers

### Kahani
Balti mein poori tanki uthaoge? Nahi, **pipe** lagao, paani thoda-thoda aata rahe. 5 GB file ko poora RAM mein mat uthao, **stream** karo.

### Matlab kya hai
- **Buffer** = bytes ka dabba. **Stream** = tukde (chunks) ek-ek karke.
- Readable (aata hai), Writable (jaata hai), Transform (beech mein badalta hai).
- `pipeline(a, b, c)` = pipe jodo, error aur safai khud.
- **Backpressure**: lene wala dheema hai to dene wala ruk jaaye. `pipeline` sambhal leta hai.

### Code
```ts
import { createReadStream, createWriteStream } from "node:fs";
import { stat } from "node:fs/promises";
import { createInterface } from "node:readline/promises";
import { Readable, Transform } from "node:stream";
import { pipeline } from "node:stream/promises";
import { createGzip } from "node:zlib";

function* lines() {
  for (let i = 1; i <= 100_000; i++) yield `${i},${i % 7 ? "ok" : "fail"}\n`;
}
await pipeline(Readable.from(lines()), createWriteStream("log.csv"));

let fail = 0;
for await (const l of createInterface({ input: createReadStream("log.csv") }))
  if (l.endsWith("fail")) fail++;
console.log("fail:", fail);

const bada = new Transform({
  transform(chunk, _, aage) { aage(null, chunk.toString().toUpperCase()); },
});
await pipeline(createReadStream("log.csv"), bada, createGzip(),
               createWriteStream("log.csv.gz"));
const [a, b] = [await stat("log.csv"), await stat("log.csv.gz")];
console.log("chhota hua:", b.size < a.size / 3);
console.log(Buffer.from("chai").toString("hex"), Buffer.from("चाय").length);
```

### Line by line
- `for await` se ek-ek line. RAM mein kabhi poori file nahi.
- Pipe: file → bade akshar → gzip → nayi file.
- "चाय" 3 akshar par 9 bytes!

### Galti mat karna
`a.pipe(b)` mein error aaya to doosra khula reh jaata hai. `pipeline` lo. Aur chunk ko akshar ke beech se kata hua samjho: hindi akshar aadha aa sakta hai, isliye `readline` ya `setEncoding("utf8")`.

### Yaad rakho
Badi cheez = pipe, balti nahi.

### Practice
Q4.1 `log.csv` ki har line ke aage number lagane wala Transform.
Q4.2 File copy karo stream se, aur kitne bytes gaye gino.
Q4.3 Do files ek hi file mein jodo.
Q4.4 File ka SHA-256 stream se (`node:crypto`).
Q4.5 Backpressure apne shabdon mein.

## 5. HTTP Server: bina kisi library

### Kahani
Dhaba kholna = darwaze par number (port) lagao, aane wale ki baat suno (request), jawab do (response). Express se pehle ek baar **khud** dekho andar kya hota hai.

### Matlab kya hai
- `createServer((req, res) => {...})`.
- `req.method`, `req.url`, `req.headers`. Body stream hai, tukdon mein aati hai.
- `res.writeHead(status, headers)`, `res.end(text)`.
- `server.listen(3000)`.

### Code
```ts file=server.ts
import { createServer } from "node:http";

const saaman = [{ id: 1, naam: "pen" }];

const server = createServer(async (req, res) => {
  const url = new URL(req.url ?? "/", "http://localhost");
  const bhejo = (status: number, data: unknown) => {
    res.writeHead(status, { "content-type": "application/json" });
    res.end(JSON.stringify(data));
  };
  if (req.method === "GET" && url.pathname === "/saaman") {
    const q = url.searchParams.get("q") ?? "";
    return bhejo(200, saaman.filter((s) => s.naam.includes(q)));
  }
  if (req.method === "POST" && url.pathname === "/saaman") {
    let body = "";
    for await (const chunk of req) body += chunk;
    try {
      const naya = { id: saaman.length + 1, naam: JSON.parse(body).naam };
      saaman.push(naya);
      return bhejo(201, naya);
    } catch { return bhejo(400, { error: "JSON galat hai" }); }
  }
  bhejo(404, { error: "nahi mila" });
});
const port = Number(process.env.PORT ?? 3000);
server.listen(port, () => console.log(`Chalu: http://localhost:${port}`));
```

```try
GET /saaman
POST /saaman {"naam": "bag"}
GET /saaman?q=ba
POST /saaman {naam
DELETE /saaman
```

### Line by line
- `for await (const chunk of req)` = body bhi stream!
- `PORT` environment se, taaki server par badla ja sake.
- Aakhri line = koi raasta na mile to 404.

### Galti mat karna
`res.end()` bhoole = user hamesha ghoomta chakka dekhega. Do baar bheja = `ERR_HTTP_HEADERS_SENT`. Har raaste par **theek ek** jawab. Aur bina had ke body mat jodo, koi 10 GB bhej dega.

### Yaad rakho
Suno, samjho, ek jawab do.

### Practice
Q5.1 `/waqt` jo ISO time de, `/pasa` jo 1-6 de.
Q5.2 Body 1 KB se badi ho to 413.
Q5.3 `/file` jo badi file stream se bheje.
Q5.4 Status codes: 200, 201, 204, 301, 400, 401, 403, 404, 409, 429, 500. Ek-ek line.
Q5.5 Express hume kya bachata hai? Upar ke code se 4 cheezein.

## Revision Test 1

R1.1 Node ek thread par hazaar log kaise sambhalta hai?
R1.2 `readFileSync` server mein kyun bura? Kahan theek?
R1.3 `pipeline` aur `.pipe` ka farak.
R1.4 `package-lock.json` hatane se kya ho sakta hai?
R1.5 `ENOENT`, `EADDRINUSE`, `ECONNREFUSED`: matlab.
R1.6 `join("uploads", userKaNaam)` mein khatra?

## Project 1: Log Jaasoos (CLI)

**Goal:** Terminal ka tool jo badi log file padh kar report de. RAM kam, file kitni bhi badi.

**Kaise dikhega:**

```text
$ node jaasoos.ts access.log
Kul: 6  Error: 2 (33%)
Status: 200=3 404=1 500=1 201=1
Top raaste:
  3  /saaman
  2  /orders
Sabse dheema: 900ms /report
```

Log ki line: `2027-01-01T10:00:00Z GET /saaman 200 12`.

**Niyam:**

- Stream se padho, poori file kabhi RAM mein nahi.
- `--top 2` option (`node:util` ka `parseArgs`).
- Tooti line ko gino, ruko mat.
- File na ho to saaf error, exit code 1.
- Stdin se bhi: `cat access.log | node jaasoos.ts`.

**Steps:**

1. Ek line ko object banane wala function, alag file mein.
2. Stream par chalao, ginti rakho.
3. Report chhapo.
4. Options aur errors.

**Extra challenge:** `.gz` file bhi seedha padhe.
