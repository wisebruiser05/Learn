# Part 2: Hooks

## 7. useEffect: bahar ki duniya se baat

### Kahani
Component ka kaam screen banana. Par kabhi bahar bhi baat karni hai: ghadi, WebSocket, browser ka title. Kamre mein ghuse to pankha **on**, nikle to **off**. Off karna bhoole = bijli ka bill (leak).

### Matlab kya hai
- `useEffect(() => { shuru; return () => { band; }; }, [kis par nirbhar])`.
- Screen banne ke **baad** chalta hai.
- `[]` = ek baar. `[id]` = id badle to: purana band, naya shuru. Kuch nahi diya = har render par.
- **StrictMode** (development) jaan-boojh kar do baar chalata hai: on, off, on. Taaki safai bhooli to pata chale.

### Code
```tsx
import { useEffect, useState } from "react";

function Kamra({ naam }: { naam: string }) {
  const [sec, setSec] = useState(0);
  useEffect(() => {
    console.log("juda:", naam);
    const t = setInterval(() => setSec((s) => s + 1), 100);
    return () => {
      console.log("nikla:", naam);
      clearInterval(t);
    };
  }, [naam]);
  return <p>{naam}: ghadi {sec > 0 ? "chal rahi" : "ruki"}</p>;
}

export default function App() {
  const [naam, setNaam] = useState<string | null>("5A");
  return (
    <>
      <button onClick={() => setNaam("5B")}>5B jao</button>
      <button onClick={() => setNaam(null)}>Ghar jao</button>
      {naam && <Kamra naam={naam} />}
    </>
  );
}
```

```shot
wait 250
click button:nth-of-type(1)
wait 250
shot 5B mein
click button:nth-of-type(2)
```

### Line by line
- 5A se 5B: pehle "nikla 5A", phir "juda 5B". Khud!
- Ghar gaye to component hata, safai chali.

### Galti mat karna
**Effect ki zaroorat aksar nahi hoti!**

- Ek state se doosri nikaalni hai? Render mein nikaalo.
- Button dabne par kuch karna hai? `onClick` mein karo.
- Effect ke andar state set, jo effect ki list mein hai = **anant chakkar**.
- Dependency list se jhooth mat bolo. ESLint ka `react-hooks` plugin lagao.

### Yaad rakho
Effect = bahar se jodna. Joda to todna bhi.

### Practice
Q7.1 Ghadi jo har second waqt dikhaye.
Q7.2 `document.title` mein ginti dikhao.
Q7.3 Window ki chaudai dikhao (`resize`), safai ke saath.
Q7.4 In 3 mein effect chahiye? (a) poora naam = pehla + aakhri (b) chat se judna (c) form bhejna.
Q7.5 Escape dabane par modal band.

## 8. useRef: chupke wali jeb

### Kahani
State = blackboard, badla to sab dekhte hain. **Ref** = jeb. Usme kuch rakho, badlo, koi nahi dekhta, screen nahi hilti. Jeb mein kisi DOM cheez ka **remote** bhi rakh sakte ho.

### Matlab kya hai
- `const r = useRef(0)` → `r.current`. Badalne par re-render **nahi**.
- `<input ref={r} />` → `r.current` = asli DOM input. `focus()`, `scrollIntoView()`.
- React 19: `ref` aam prop hai, apne component ko bhi de sakte ho.

### Code
```tsx
import { useRef, useState } from "react";

function Dhoondho({ ref }: { ref: React.Ref<HTMLInputElement> }) {
  return <input ref={ref} placeholder="Dhoondho" />;
}

export default function App() {
  const input = useRef<HTMLInputElement>(null);
  const timer = useRef<number>(undefined);
  const shuru = useRef(0);
  const [ms, setMs] = useState(0);

  function start() {
    clearInterval(timer.current);
    shuru.current = performance.now() - ms;
    timer.current = window.setInterval(
      () => setMs(performance.now() - shuru.current), 20);
  }
  return (
    <>
      <Dhoondho ref={input} />
      <button onClick={() => input.current?.focus()}>Focus</button>
      <p>{ms > 0 ? "Stopwatch chala" : "0.0"}</p>
      <button onClick={start}>Start</button>
      <button onClick={() => clearInterval(timer.current)}>Stop</button>
    </>
  );
}
```

```shot
click button:nth-of-type(2)
wait 120
click button:nth-of-type(3)
click button:nth-of-type(1)
shot Focus input par gaya
```

### Line by line
- `timer` screen par nahi dikhta, isliye state nahi, ref.
- `start` mein pehle purana timer band, warna do baar dabane par do ghadi.

### Galti mat karna
Render ke **beech** mein `r.current` mat padho/likho. Sirf event ya effect mein. Aur ref se DOM ka text badal kar React ke kaam mein taang mat adao.

### Yaad rakho
Dikhta hai: state. Nahi dikhta: ref.

### Practice
Q8.1 Page khulte hi input par focus.
Q8.2 Chat list: naya message aaye to neeche scroll.
Q8.3 Pichhli value yaad rakho aur "badha/ghata" dikhao.
Q8.4 Video play/pause button.
Q8.5 Double click se bachao: 1 second mein ek hi baar bhejo.

## 9. useReducer: bade kaam ka register

### Kahani
Bank mein tum khud tijori nahi kholte. Parchi do: "jama 500". **Clerk** (reducer) niyam se hisaab karta hai. Sab niyam ek jagah.

### Matlab kya hai
- `reducer(state, action) → nayi state`. Shuddh function: wahi input, wahi output.
- `const [state, dispatch] = useReducer(reducer, shuru)`.
- `dispatch({ type: "jodo", ... })` = parchi.
- Kab: kai state ek saath badalte hain, ya "kya-kya ho sakta hai" ki list lambi hai.

### Code
```tsx
import { useReducer } from "react";

type State = { haal: "ruka" | "chal" | "khatam"; score: number; jaan: number };
type Action = { type: "start" } | { type: "sahi" } | { type: "galat" };

const shuru: State = { haal: "ruka", score: 0, jaan: 2 };

function reducer(s: State, a: Action): State {
  if (a.type === "start") return { ...shuru, haal: "chal" };
  if (s.haal !== "chal") return s;
  switch (a.type) {
    case "sahi": return { ...s, score: s.score + 10 };
    case "galat": return s.jaan === 1
      ? { ...s, jaan: 0, haal: "khatam" } : { ...s, jaan: s.jaan - 1 };
  }
}

export default function App() {
  const [s, dispatch] = useReducer(reducer, shuru);
  return (
    <>
      <p>{s.haal} | score {s.score} | jaan {"*".repeat(s.jaan)}</p>
      <button onClick={() => dispatch({ type: "start" })}>Start</button>
      <button onClick={() => dispatch({ type: "sahi" })}>Sahi</button>
      <button onClick={() => dispatch({ type: "galat" })}>Galat</button>
    </>
  );
}
```

```shot
click button:nth-of-type(1)
click button:nth-of-type(2)
click button:nth-of-type(3)
shot Khel chalu
click button:nth-of-type(3)
click button:nth-of-type(2)
shot Khatam ke baad score nahi badhta
```

### Line by line
- "Khatam ke baad sahi dabaya" ka niyam **ek** jagah: `if (s.haal !== "chal")`.
- Reducer mein React hai hi nahi: aaram se test karo.

### Galti mat karna
Reducer ke andar `fetch`, `Date.now()`, `Math.random()` nahi. Woh bahar karo aur parchi mein bhejo. State ko seedha badalna yahan bhi mana.

### Yaad rakho
Parchi do, clerk hisaab kare.

### Practice
Q9.1 Cart reducer: jodo, ghatao, saaf.
Q9.2 Undo: purani state ki list rakho.
Q9.3 Fetch ka reducer: idle, loading, ok, error.
Q9.4 Reducer ka test bina React.
Q9.5 useState ya useReducer: 3 example.

## 10. Context: ghar ka Wi-Fi

### Kahani
Dada se pota tak paani ka glass haath-haath pahunchana (**prop drilling**) thaka deta hai. **Wi-Fi** lagao: ghar mein koi bhi seedha jud jaye.

### Matlab kya hai
- `createContext` → `<Ctx value={...}>` se do → `use(Ctx)` ya `useContext(Ctx)` se lo.
- Achha: theme, login user, bhasha. Kam badalne wali cheezein.
- Value badli to **sab** jo use karte hain re-render.
- Bada shared state: **Zustand**, **Redux Toolkit**. Server ka data: Chapter 12.

### Code
```tsx
import { createContext, use, useState } from "react";

type Bhasha = "hi" | "en";
const SHABD = {
  hi: { namaste: "Namaste", badlo: "Switch to English" },
  en: { namaste: "Hello", badlo: "Hindi mein badlo" },
};
const Ctx = createContext<{ b: Bhasha; badlo: () => void } | null>(null);

function BhashaDo({ children }: { children: React.ReactNode }) {
  const [b, setB] = useState<Bhasha>("hi");
  const badlo = () => setB(b === "hi" ? "en" : "hi");
  return <Ctx value={{ b, badlo }}>{children}</Ctx>;
}
function useBhasha() {
  const c = use(Ctx);
  if (!c) throw new Error("BhashaDo ke andar use karo");
  return { ...c, t: SHABD[c.b] };
}

function Button() {
  const { t, badlo } = useBhasha();
  return <button onClick={badlo}>{t.badlo}</button>;
}
function Page() {                      // beech wala, isse kuch pata nahi
  return <div><h3>{useBhasha().t.namaste} Riya</h3><Button /></div>;
}
export default function App() {
  return <BhashaDo><Page /></BhashaDo>;
}
```

```shot
shot Hindi
click button
shot English
```

### Line by line
- `useBhasha` = apna hook. Provider bhoole to saaf error.
- React 19 mein `<Ctx value>` seedha (pehle `<Ctx.Provider>`).

### Galti mat karna
Har state ko context mein mat daalo. Pehle props, phir `children` se jodna, phir context. Aur ek bade context mein sab dala to har chhoti baat par poora app hilega. Alag-alag context banao.

### Yaad rakho
Door tak, kam badalne wali cheez = context.

### Practice
Q10.1 Dark/light theme context.
Q10.2 Login user context: `login`, `logout`.
Q10.3 Toast: kahin se bhi `dikhao("Save hua")`.
Q10.4 Do alag Provider ek ke andar ek: kaunsi value milegi?
Q10.5 `children` se drilling kaise bachti hai bina context?

## 11. Apne Hooks

### Kahani
Roz wahi sabzi kaatna, wahi masala. Ek **recipe** likh lo. Custom hook = state + effect ki recipe, kahin bhi use karo.

### Matlab kya hai
- `use` se shuru hone wala function jo andar hooks use kare.
- **Kaam** baantta hai, **state nahi**: har component ki apni.
- Hooks ke niyam yahan bhi: upar, bina shart.

### Code
```tsx
import { useEffect, useState } from "react";

function useLocal<T>(key: string, shuru: T) {
  const [v, setV] = useState<T>(() => {
    try { return JSON.parse(localStorage.getItem(key)!) ?? shuru; }
    catch { return shuru; }
  });
  useEffect(() => {
    localStorage.setItem(key, JSON.stringify(v));
  }, [key, v]);
  return [v, setV] as const;
}
function useDebounce<T>(v: T, ms: number) {
  const [d, setD] = useState(v);
  useEffect(() => {
    const t = setTimeout(() => setD(v), ms);
    return () => clearTimeout(t);
  }, [v, ms]);
  return d;
}

export default function App() {
  const [q, setQ] = useLocal("q", "");
  const dheere = useDebounce(q, 600);
  return (
    <>
      <input value={q} onChange={(e) => setQ(e.target.value)} />
      <p>Abhi: {q} | Ruk kar: {dheere}</p>
    </>
  );
}
```

```shot
type input | chai
shot Turant
wait 700
shot 600 ms baad
open /
wait 200
shot Page dobara khola
```

### Line by line
- Har akshar par purana timer band, naya shuru. Rukne par hi `d` badla: server ko kam request.
- `useState(() => ...)`: `localStorage` sirf pehli baar padha.

### Galti mat karna
Bina hook wale aam function ka naam `use...` mat rakho. Aur "yeh kahin aur kaam aayega" soch kar pehle din se hook mat banao, do jagah lage tab nikaalo.

### Yaad rakho
Hook = recipe. State sabki apni.

### Practice
Q11.1 `useToggle()`.
Q11.2 `useOnline()`: internet hai ya nahi.
Q11.3 `useInterval(fn, ms)` jo hamesha taaza `fn` chalaye.
Q11.4 `useClickBahar(ref, fn)`.
Q11.5 Purane `useLocal` ko do tab mein sync karo (`storage` event).

## 12. Data lana

### Kahani
Swiggy order: **aa raha hai...**, **aa gaya**, ya **cancel**. Teeno ki screen banao. Aur do order diye to purana baad mein aaye to use **mat khao**!

### Matlab kya hai
- Teen haalat: loading, error, data.
- **Race**: jaldi-jaldi badla to purana jawab naye ko mita sakta hai. `AbortController` se roko.
- `use(promise)` + `<Suspense fallback>` = React khud rukta hai.
- Asli app mein: **TanStack Query** (cache, retry, dobara laana) ya Next.js.

### Code
```js file=server.mjs
const SHEHER = { delhi: 31, goa: 28 };
export default async function (req, res) {
  const m = req.url.match(/^\/api\/mausam\/(\w+)/);
  if (!m) return false;
  await new Promise((ok) => setTimeout(ok, m[1] === "delhi" ? 400 : 60));
  const t = SHEHER[m[1]];
  res.writeHead(t ? 200 : 404, { "content-type": "application/json" });
  res.end(JSON.stringify({ temp: t }));
  return true;
}
```

```tsx
import { useEffect, useState } from "react";

type Haal = { s: "loading" } | { s: "ok"; temp: number } | { s: "error" };

function useMausam(sheher: string): Haal {
  const [h, setH] = useState<Haal & { kiska?: string }>({ s: "loading" });
  useEffect(() => {
    const roko = new AbortController();
    fetch(`/api/mausam/${sheher}`, { signal: roko.signal })
      .then((r) => { if (!r.ok) throw new Error(); return r.json(); })
      .then((d) => setH({ s: "ok", temp: d.temp, kiska: sheher }))
      .catch(() => {
        if (!roko.signal.aborted) setH({ s: "error", kiska: sheher });
      });
    return () => roko.abort();
  }, [sheher]);
  return h.kiska === sheher ? h : { s: "loading" };
}

export default function App() {
  const [sheher, setSheher] = useState("delhi");
  const m = useMausam(sheher);
  return (
    <>
      {["delhi", "goa", "mars"].map((s) => (
        <button key={s} onClick={() => setSheher(s)}>{s}</button>
      ))}
      {m.s === "loading" && <p>{sheher}: aa raha hai...</p>}
      {m.s === "error" && <p role="alert">{sheher}: nahi mila</p>}
      {m.s === "ok" && <p>{sheher}: {m.temp} degree</p>}
    </>
  );
}
```

```shot errors
js b = document.querySelectorAll("button"); b[2].click(); setTimeout(() => b[0].click(), 80); setTimeout(() => b[1].click(), 160); undefined
wait 800
shot Delhi, phir turant Goa dabaya
click button:nth-of-type(3)
shot Error bhi dikhao
```

Naya tareeka, `use` ke saath:

```tsx norun
const cache = new Map<string, Promise<Mausam>>();       // render ke bahar!
function lao(s: string) {
  if (!cache.has(s)) cache.set(s, fetch(`/api/mausam/${s}`)
    .then((r) => r.json()));
  return cache.get(s)!;
}
function Temp({ s }: { s: string }) {
  return <p>{use(lao(s)).temp} degree</p>;              // yahin rukega
}
<Suspense fallback={<p>Aa raha hai...</p>}><Temp s="goa" /></Suspense>
```

### Line by line
- `roko.abort()` safai mein: sheher badla to purani request radd.
- Tasveer: Delhi (dheema) dabaya, phir turant Goa. Delhi ka jawab baad mein aata, par radd ho chuka tha.
- `h.kiska === sheher`: purane sheher ka temp naye naam ke saath ek pal bhi na dikhe.

### Galti mat karna
Render ke andar `use(fetch(...))` = har render naya promise = anant loading. Promise bahar/cache mein banao. Aur `r.ok` jaanchna: 404 par `fetch` error **nahi** phenkta!

### Yaad rakho
Teen haalat, race se bachav. Bada app: Query library.

### Practice
Q12.1 "Dobara koshish" button.
Q12.2 Search + debounce + fetch.
Q12.3 `use` + `Suspense` wala poora chalao.
Q12.4 Infinite scroll: `IntersectionObserver`.
Q12.5 TanStack Query kya-kya khud karta hai? 5.

## 13. Actions: bhejna, umeed, jhatka-mukt

### Kahani
WhatsApp mein message bhejte hi dikh jata hai, tick baad mein. Server ne haan kiya nahi tha, app ne **umeed** ki. Fail to wapas. Yahi **optimistic UI**.

### Matlab kya hai
- `useActionState(fn, shuru)` → `[state, action, pending]`: form bhejna + jawab + "bhej raha hoon".
- `useOptimistic(asli, jodne wala)` = abhi ke liye jhooth-mooth.
- `useTransition` = "yeh kaam kam zaroori, typing mat roko".
- `useDeferredValue(q)` = bhaari list thodi peeche chale.

### Code
```tsx
import { useActionState, useOptimistic, useState } from "react";

const server = async (t: string) => {            // nakli server
  await new Promise((ok) => setTimeout(ok, 300));
  if (t.includes("gaali")) throw new Error("Yeh nahi bhej sakte");
  return t;
};

export default function App() {
  const [sab, setSab] = useState(["Hi"]);
  const [dikhe, umeed] = useOptimistic(sab,
    (purane, naya: string) => [...purane, `${naya} (ja raha...)`]);

  const [galti, action, pending] = useActionState(
    async (_: string, d: FormData) => {
      const t = String(d.get("t"));
      umeed(t);
      try {
        const pakka = await server(t);
        setSab((s) => [...s, pakka]);
        return "";
      } catch (e) { return (e as Error).message; }
    }, "");

  return (
    <form action={action}>
      <ul>{dikhe.map((m, i) => <li key={i}>{m}</li>)}</ul>
      <input name="t" aria-label="Message" required />
      <button disabled={pending}>{pending ? "..." : "Bhejo"}</button>
      {galti && <p role="alert">{galti}</p>}
    </form>
  );
}
```

```shot
type input | Kaise ho
click button
shot Turant dikha
wait 400
shot Pakka hua
type input | gaali
click button
wait 400
shot Fail: khud wapas
```

### Line by line
- `umeed(t)` turant dikhaya. Action khatam = asli `sab` wapas.
- Fail par hatane ka code likha hi nahi, React ne khud kiya.

### Galti mat karna
Paise wale kaam mein umeed mat karo ("Payment ho gaya!" ... nahi hua). Wahan ruk kar pakka jawab dikhao. Aur `disabled={pending}` bhoole to do order.

### Yaad rakho
Turant dikhao, pakka baad mein, fail to wapas.

### Practice
Q13.1 Like button optimistic, kabhi-kabhi fail.
Q13.2 `useFormStatus` se alag Submit button.
Q13.3 5000 ki list + `useDeferredValue`.
Q13.4 Tab badalna `useTransition` se, purana tab dhundhla.
Q13.5 Pending ko `useState` se khud karne mein kya-kya likhna padta?

## Revision Test 2

R2.1 Effect kab **nahi** chahiye? 3.
R2.2 Effect ki safai kab-kab chalti hai?
R2.3 Ref aur state: ek line.
R2.4 Context value badli: kaun re-render?
R2.5 Race condition ek example se.
R2.6 `useOptimistic` fail par kya karta hai?

## Project 2: Film Dhoondho

**Goal:** Search karo, film ki list, pasandeeda bachao.

**Kaise dikhega:** search box; likhte waqt "aa raha hai"; list mein dil ka button; neeche "Pasand: 2".

**Niyam:**

- `server.mjs` mein nakli API: `/api/film?q=`. "error" likho to 500 de.
- Debounce 200 ms, race se bachav, teeno haalat, "kuch nahi mila".
- Pasand `useReducer` + context + `localStorage`.
- Hooks alag: `useDebounce`, `useFilm`, `usePasand`.

**Steps:**

1. API. 2. `useFilm` teen haalat ke saath.
3. Debounce. 4. Pasand reducer. 5. Context.

**Extra challenge:** Keyboard: neeche/upar arrow se film chuno, Enter se pasand.
