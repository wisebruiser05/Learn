### Q23.1
```js
console.log("A");
setTimeout(() => console.log("B"), 0);
Promise.resolve().then(() => {
  console.log("C");
  setTimeout(() => console.log("D"), 0);
});
console.log("E");
```
A E (haath ka kaam), C (VIP), B, D (line mein baad mein laga).
### Q23.2
```js
let n = 0;
const id = setInterval(() => {
  console.log("tik");
  if (++n === 3) clearInterval(id);
}, 10);
```
### Q23.3
Nahi, **kam se kam** 1 second. Haath mein bhaari kaam ho to der. Peeche wale tab mein browser aur bhi dheema kar deta hai.
### Q23.4
```js
for (let i = 1; i <= 3; i++) setTimeout(() => console.log(i), i * 50);
```
### Q24.1
```js
const ruko = (ms) => new Promise((ok) => setTimeout(ok, ms));
const bolo = (x) => () => { console.log(x); return ruko(10); };
bolo(3)().then(bolo(2)).then(bolo(1)).then(() => console.log("Go"));
```
### Q24.2
```js
const timeout = (p, ms) => Promise.race([p, new Promise((_, no) =>
  setTimeout(() => no(new Error("der ho gayi")), ms))]);
const dheera = new Promise((ok) => setTimeout(ok, 60, "aaya"));
await timeout(dheera, 10).catch((e) => console.log(e.message));
console.log(await timeout(dheera, 500));
process.exit();
```
Dhyan: asli kaam ruka nahi, humne bas intezaar chhoda. (`process.exit` isliye ki bacha hua timer program ko na roke.)
### Q24.3
```js
const sab = (list) => new Promise((ok, no) => {
  const out = [];
  let baaki = list.length;
  if (!baaki) ok(out);
  list.forEach((p, i) => Promise.resolve(p).then((v) => {
    out[i] = v;
    if (--baaki === 0) ok(out);
  }, no));
});
console.log(await sab([1, Promise.resolve(2)]));
```
### Q24.4
```js
const server = (ms, v) => new Promise((ok, no) =>
  setTimeout(() => (v ? ok(v) : no(new Error("band"))), ms));
console.log(await Promise.any(
  [server(5), server(30, "dheera"), server(10, "tez")]));
```
Sab fail hon to `AggregateError`, uske `.errors` mein sab wajah.
### Q24.5
`.then(f, g)`: `g` sirf pehle wale ki error pakadta hai, `f` ki nahi. `.then(f).catch(g)`: dono ki. Aksar doosra chahiye.
### Q25.1
```js
const ruko = (ms) => new Promise((ok) => setTimeout(ok, ms));
async function retry(fn, n, ms = 10) {
  for (let i = 0; ; i++) {
    try { return await fn(); }
    catch (e) {
      if (i === n - 1) throw e;
      await ruko(ms * 2 ** i);
    }
  }
}
let k = 0;
console.log(await retry(async () => {
  if (++k < 3) throw new Error("busy");
  return `koshish ${k}`;
}, 4));
```
### Q25.2
```js
const ruko = (ms) => new Promise((ok) => setTimeout(ok, ms));
[1, 2].forEach(async (x) => { await ruko(10); console.log("andar", x); });
console.log("forEach ke baad (andar abhi baaki!)");
await ruko(30);
for (const x of [3, 4]) { await ruko(10); console.log("theek", x); }
console.log("sach mein baad");
```
### Q25.3
```js
const ruko = (ms, v) => new Promise((ok) => setTimeout(ok, ms, v));
const user = () => ruko(40, { id: 7 });
const orders = (id) => ruko(40, [`order-${id}`]);
const mausam = () => ruko(60, "28 C");

const t = Date.now();
const [o, m] = await Promise.all([user().then((u) => orders(u.id)), mausam()]);
console.log(o, m, "110 se kam?", Date.now() - t < 110);
```
Orders ko user chahiye, mausam ko kuch nahi. Isliye do alag dhaage saath.
### Q25.4
`try` ke andar. `return f()` error ko `catch` tak nahi laata, promise bahar nikal gaya. `return await f()` yahin pakdega.
### Q25.5
```js
const server = async (p) => ({ data: [p * 10, p * 10 + 1], aur: p < 3 });
async function* sab() {
  for (let p = 1, aur = true; aur; p++) {
    const r = await server(p);
    yield* r.data;
    aur = r.aur;
  }
}
const out = [];
for await (const x of sab()) out.push(x);
console.log(out);
```
### Q26.1
```js
async function apiSafe(url) {
  try {
    const r = await fetch(url, { signal: AbortSignal.timeout(2000) });
    return r.ok ? await r.json() : null;
  } catch { return null; }
}
console.log(await apiSafe("http://localhost:1/kuch-nahi"));
console.log(await apiSafe('data:application/json,{"a":1}'));
```
`null` dene se wajah chhup jaati hai. Kam se kam log karo.
### Q26.2
```js
import { createServer } from "node:http";
const s = createServer(() => {}).listen(0);        // kabhi jawab nahi deta
await new Promise((k) => s.on("listening", k));
const c = new AbortController();
setTimeout(() => c.abort(), 20);
await fetch(`http://localhost:${s.address().port}`, { signal: c.signal })
  .catch((e) => console.log(e.name));
s.closeAllConnections();
s.close();
```
### Q26.3
```js
const yaad = new Map();
let asli = 0;
const net = async (u) => { asli++; return "data " + u; };
async function lao(u) {
  const y = yaad.get(u);
  if (y && Date.now() - y.kab < 1000) return y.v;
  const v = await net(u);
  yaad.set(u, { v, kab: Date.now() });
  return v;
}
await lao("/a");
await lao("/a");
console.log("asli request", asli);
```
### Q26.4
```js
const chal = new Map();
let asli = 0;
const net = async (u) => { asli++; return "data " + u; };
function lao(u) {
  if (!chal.has(u))
    chal.set(u, net(u).finally(() => chal.delete(u)));
  return chal.get(u);
}
await Promise.all(Array.from({ length: 5 }, () => lao("/a")));
console.log("asli request", asli);
```
Value nahi, **promise** hi yaad rakha.
### Q26.5
**Server** par: `Access-Control-Allow-Origin` header mein tumhari site. Browser code se theek nahi hoga. Server tumhara nahi to apne server se guzaaro.
### R5.1
Promise. Microtask line har task ke baad poori khaali hoti hai, timeout aam line mein hai.
### R5.2
all: page ke 3 zaroori hisse. allSettled: 100 email, report chahiye. any: 3 mirror, koi ek chale. race: kaam ya timeout.
### R5.3
Jab data ek-ek karke aata ho: file stream, pages, AI ka jawab tukdon mein.
### R5.4
Error **nahi** deta. `r.ok` false hota hai. Error sirf net tootne, abort ya CORS par.
### R5.5
```js
const f = async (n) => { if (n === 2) throw new Error("band"); return n; };
const r = await Promise.allSettled([1, 2, 3].map(f));
console.log(r.map((x) => x.status === "fulfilled" ? x.value : "nahi mila"));
```
### R5.6
`fetch` promise deta hai, uspar `.json` nahi hota. `const d = await (await fetch(u)).json()`.
### P5
Nakli server (screenshot ke liye):
```js file=server.mjs
const temp = { Pune: 28, Delhi: 41 };
let leh = 0;
export default async function (q, r) {
  const u = new URL(q.url, "http://x");
  if (u.pathname !== "/mausam") return false;
  const s = u.searchParams.get("sheher");
  await new Promise((k) => setTimeout(k, s === "Delhi" ? 80 : 20));
  const ok = temp[s] ?? (s === "Leh" && ++leh > 1 ? 3 : null);
  r.writeHead(ok === null ? 404 : 200, { "content-type": "application/json" });
  r.end(JSON.stringify({ c: ok }));
  return true;
}
```
```html file=index.html
<!doctype html>
<meta charset="utf-8">
<style>
  body { font: 16px sans-serif; margin: 12px }
  li { display: flex; gap: 14px; margin: 6px 0 } li b { width: 60px }
</style>
<ul id="list" style="padding:0"></ul>
<button id="taaza">Sab taaza karo</button>
<input id="q" placeholder="sheher dhoondo"> <span id="mila"></span>
<script type="module" src="app.js"></script>
```
```js file=app.js
async function api(sheher, signal) {
  const r = await fetch(`/mausam?sheher=${encodeURIComponent(sheher)}`, {
    signal: AbortSignal.any(
      [AbortSignal.timeout(2000), ...(signal ? [signal] : [])]),
  });
  if (!r.ok) throw new Error("nahi mila");
  return (await r.json()).c;
}

const state = { Pune: null, Delhi: null, Leh: null };
const list = document.querySelector("#list");

function dikhao() {
  list.replaceChildren(...Object.entries(state).map(([s, h]) => {
    const li = document.createElement("li");
    const b = document.createElement("b");
    b.textContent = s;
    li.append(b, { loading: "...", ok: `${h.c} C`, error: h.wajah }[h.type]);
    if (h.type === "error") {
      const phir = document.createElement("button");
      phir.textContent = "Phir se";
      phir.dataset.s = s;
      li.append(phir);
    }
    return li;
  }));
}
async function lao(s) {
  state[s] = { type: "loading" };
  dikhao();
  try { state[s] = { type: "ok", c: await api(s) }; }
  catch (e) { state[s] = { type: "error", wajah: e.message }; }
  dikhao();
}
const sab = () => {
  for (const s in state) state[s] = { type: "loading" };
  return Promise.all(Object.keys(state).map(lao));
};
document.querySelector("#taaza").addEventListener("click", sab);
list.addEventListener("click", (e) => {
  if (e.target.dataset.s) lao(e.target.dataset.s);
});

let purani;                                               // extra
document.querySelector("#q").addEventListener("input", async (e) => {
  purani?.abort();
  purani = new AbortController();
  const mila = document.querySelector("#mila");
  try { mila.textContent = `${await api(e.target.value, purani.signal)} C`; }
  catch (err) {
    if (err.name !== "AbortError") mila.textContent = err.message;
  }
});
sab();
```
```shot 400
shot Leh fail
click [data-s=Leh]
shot Phir se ke baad
type #q | Delhi
shot Search
```
