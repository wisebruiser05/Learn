# Part 5: Async, intezaar ka hunar

## 23. Event Loop

### Kahani
Chai wala **akela** hai. Chai chulhe par rakhi, khada nahi raha, agle ka order liya. Chai ubli to **ghanti** baji, tab wapas aaya. JS bhi akela worker hai jo intezaar mein khada nahi rehta.

### Matlab kya hai
- **Call stack** = abhi jo kaam haath mein.
- **Task queue** = `setTimeout`, clicks ki line.
- **Microtask queue** = promises ki VIP line.
- **Event loop** = haath khaali? pehle **saari VIP**, phir ek aam task, phir dohrao.

### Code
```js
console.log("1 shuru");
setTimeout(() => console.log("4 timeout"), 0);
Promise.resolve().then(() => console.log("3 promise"));
console.log("2 ant");

setTimeout(() => {
  const shuru = Date.now();
  setTimeout(() => {
    const der = Date.now() - shuru;
    console.log("10ms maanga tha, 100 se zyada laga?", der >= 100);
  }, 10);
  while (Date.now() - shuru < 100);
}, 20);
```

### Line by line
- `0` second ka timeout bhi sabse baad. Pehle haath ka kaam, phir VIP, phir woh.
- `while` ne 100 ms haath baandh diye. Tab tak browser mein click bhi nahi chalega!

### Galti mat karna
Bhaari hisaab main thread par mat karo, page jam jayega. Tukdon mein karo ya **Web Worker** (alag mazdoor) ko do.

### Yaad rakho
Haath ka kaam → VIP promise → line wala timeout.

### Practice
Q23.1 Output ka kram batao: A log, timeout B, promise C, promise ke andar timeout D, log E.
Q23.2 `setInterval` se 3 baar "tik" karke rok do.
Q23.3 `setTimeout(f, 1000)` theek 1 second par chalega? Kyun nahi?
Q23.4 1 se 3 har 50 ms par print karo, `setTimeout` se.

## 24. Promise: vaada

### Kahani
Pizza order kiya, **token** mila. Token pizza nahi, **vaada** hai. Ya pizza aayega (fulfilled), ya "oven kharaab" (rejected). Tab tak pending.

### Matlab kya hai
- `p.then(kaam)` = aaya to yeh. `.catch(e => )` = nahi aaya to yeh. `.finally()`.
- `then` khud naya promise deta hai, isliye jodte jao.

| Method | Kab |
|---|---|
| `Promise.all` | sab chahiye, ek fail to sab fail |
| `Promise.allSettled` | sabka nateeja, jaisa bhi |
| `Promise.race` | jo pehle, jeet ya haar |
| `Promise.any` | pehla **safal** |

### Code
```js
const ruko = (ms, v, fail) => new Promise((ok, no) =>
  setTimeout(() => (fail ? no(new Error(v)) : ok(v)), ms));

ruko(20, "pizza")
  .then((x) => x + " + coke")
  .then((x) => console.log("Aaya:", x))
  .catch((e) => console.log("Kabhi nahi"));

const t = Date.now();
const [a, b] = await Promise.all([ruko(80, "A"), ruko(80, "B")]);
console.log(a, b, "ek saath?", Date.now() - t < 150);

const sab = await Promise.allSettled([
  ruko(5, "ok"), ruko(5, "oven kharaab", true)]);
console.log(sab.map((r) => r.value ?? r.reason.message));

console.log(await Promise.any([ruko(5, "x", true), ruko(9, "bacha")]));
```

### Line by line
- `new Promise((ok, no) => ...)`: `ok` se poora, `no` se toda.
- `all` ne 80 + 80 nahi, 80 hi liye. Dono saath chale.

### Galti mat karna
`then` ke andar `return` bhoole to agle ko `undefined`. Aur `catch` na lagaya to "Unhandled rejection" se Node program band ho jaata hai.

### Yaad rakho
Token lo, then se kaam, catch se jaal.

### Practice
Q24.1 `ruko(ms)` banao aur 3 baar chain karke "3 2 1 Go".
Q24.2 `timeout(p, ms)`: samay par na aaya to error.
Q24.3 `Promise.all` khud banao.
Q24.4 5 servers se poocho, jo pehle sahi jawab de woh lo.
Q24.5 `.then(f, g)` aur `.then(f).catch(g)` mein farak?

## 25. async / await

### Kahani
Pizza ka token lekar tum sofa par baith gaye: **await**. Duniya chalti rahi, sirf tum ruke. Padhne mein bilkul seedhi kahani.

### Matlab kya hai
- `async function` hamesha promise deta hai.
- `await p` = aane tak **yeh function** ruke, program nahi.
- Error `try/catch` se.
- Ek ke baad ek = `for` + `await`. Saath mein = `Promise.all`.

### Code
```js
const ruko = (ms) => new Promise((r) => setTimeout(r, ms));
async function daam(cheez) {
  await ruko(50);
  if (cheez === "ghoda") throw new Error("ghoda nahi bikta");
  return cheez.length * 10;
}

const t1 = Date.now();
for (const c of ["pen", "copy"]) console.log(c, await daam(c));
console.log("ek-ek karke 100+?", Date.now() - t1 >= 95);

const t2 = Date.now();
console.log(await Promise.all(["pen", "copy", "bag"].map(daam)));
console.log("saath mein 100 se kam?", Date.now() - t2 < 95);

try {
  await daam("ghoda");
} catch (e) {
  console.log("Pakda:", e.message);
}
```

Ek saath 1000 mat bhejo, had rakho:

```js
async function hadWala(list, had, fn) {
  const out = [];
  let i = 0, andar = 0, sabse = 0;
  async function mazdoor() {
    while (i < list.length) {
      const n = i++;
      sabse = Math.max(sabse, ++andar);
      out[n] = await fn(list[n]);
      andar--;
    }
  }
  await Promise.all(Array.from({ length: had }, mazdoor));
  return [out, sabse];
}
const ruko = (ms) => new Promise((r) => setTimeout(r, ms));
const [out, sabse] = await hadWala([1, 2, 3, 4, 5, 6], 2,
  async (x) => { await ruko(10); return x * x; });
console.log(out, "ek saath sabse zyada", sabse);
```

### Line by line
- `map(daam)` ne teen promise turant shuru kiye, `all` ne sabka intezaar.
- `hadWala`: do mazdoor, ek hi line se kaam uthate hain. `out[n]` se kram bacha.

### Galti mat karna
`list.forEach(async ...)` intezaar **nahi** karta. `for...of` lo ya `Promise.all`. Aur `await` bhoole to value ki jagah `Promise { <pending> }`.

### Yaad rakho
Ek doosre par nirbhar nahi? Saath chalao.

### Practice
Q25.1 `retry(fn, n)`: fail par 10, 20, 40 ms ruk kar phir.
Q25.2 `forEach` wali galti dikhao aur theek karo.
Q25.3 User lao, phir uske orders, aur saath mein mausam. Sabse kam samay mein.
Q25.4 `return await f()` aur `return f()` mein farak kab padta hai?
Q25.5 Async generator se pages ek-ek karke lao (`for await`).

## 26. fetch: internet se baat

### Kahani
Chitthi bheji (request), jawab ka lifaafa aaya (response). Lifaafa milna **safal** hai, chahe andar likha ho "nahi milega". Isliye lifaafa khol kar dekho.

### Matlab kya hai
- `const r = await fetch(url)`, phir `r.ok`, `r.status`, `await r.json()`.
- **404 par fetch error nahi deta!** `r.ok` khud dekho.
- `AbortSignal.timeout(ms)` = itna hi rukunga.
- **CORS** = browser doosri site ka jawab tabhi dega jab woh ijaazat de.

### Code
Seekhne ke liye chhota server isi program mein:

```js
import { createServer } from "node:http";
const s = createServer(async (q, r) => {
  let body = "";
  for await (const x of q) body += x;
  if (q.url === "/dheera") await new Promise((k) => setTimeout(k, 2000));
  r.statusCode = q.url === "/gum" ? 404 : 200;
  r.setHeader("content-type", "application/json");
  r.end(JSON.stringify({ url: q.url, method: q.method, body }));
}).listen(0);
await new Promise((k) => s.on("listening", k));
const ghar = `http://localhost:${s.address().port}`;

async function api(path, { json, ...opt } = {}) {
  const r = await fetch(ghar + path, {
    signal: AbortSignal.timeout(1000),
    ...(json && { method: "POST", body: JSON.stringify(json),
                  headers: { "content-type": "application/json" } }),
    ...opt,
  });
  if (!r.ok) throw new Error(`Server ne kaha ${r.status}`);
  return r.json();
}

console.log(await api("/chai?q=" + encodeURIComponent("adrak wali")));
console.log(await api("/order", { json: { chai: 2 } }));
for (const p of ["/gum", "/dheera"])
  await api(p).catch((e) => console.log(p, e.name, e.message));
s.close();
```

### Line by line
- `encodeURIComponent` ne space ko `%20` banaya. URL mein user ka text hamesha isse.
- `api` ek hi jagah: timeout, status check, JSON. Poori app isi ko bulaye.
- `/gum` par hamari apni error, `/dheera` par timeout.

### Galti mat karna
Browser wale code mein API key mat rakho, F12 dabate hi sab dekh lenge. Key server par, browser tumhare server se baat kare. Aur search box mein purana dheema jawab naye ke baad aa sakta hai: `AbortController` se purani request radd karo.

### Yaad rakho
`r.ok` dekho, timeout lagao, key chhupao.

### Practice
Q26.1 Fail par `null` dene wala `apiSafe`.
Q26.2 `AbortController` se request beech mein radd karo.
Q26.3 Jawab ko 1 second cache karne wala fetch.
Q26.4 Ek hi URL ek saath 5 baar maanga to sirf 1 request jaye.
Q26.5 CORS error dikhi. Galti kahan theek hogi, browser ya server?

## Revision Test 5

R5.1 Timeout 0 aur promise mein kaun pehle? Kyun?
R5.2 `all`, `allSettled`, `any`, `race`: ek-ek situation.
R5.3 `for await` kab?
R5.4 fetch 500 par kya karta hai?
R5.5 3 API saath chalao, ek fail ho to bhi baaki dikhao.
R5.6 Is code mein galti: `const d = fetch(u).json()`.

## Project 5: Mausam Board

**Goal:** Browser mein kai sheher ka mausam ek saath. Loading, error, aur dobara koshish.

**Kaise dikhega:**

```text
Pune    28 C
Delhi   41 C
Leh     nahi mila (Phir se)
[Sab taaza karo]
```

**Niyam:**

- Sab sheher ek saath laao, jo aaya woh turant dikhe.
- Har sheher ka haal: `loading`, `ok`, `error`.
- Error par sirf usi ka "Phir se".
- 2 second ka timeout.

**Steps:**

1. Chhota nakli server jo mausam de.
2. `api()` function.
3. State object, aur `dikhao()`.
4. Buttons.

**Extra challenge:** Search box jisme jaldi-jaldi type karo to purani request radd ho.
