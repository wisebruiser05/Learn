### Q7.1
```tsx
import { useEffect, useState } from "react";
export default function App() {
  const [ab, setAb] = useState(() => new Date());
  useEffect(() => {
    const t = setInterval(() => setAb(new Date()), 1000);
    return () => clearInterval(t);
  }, []);
  return <h2>{ab.toLocaleTimeString("en-IN")}</h2>;
}
```
### Q7.2
```tsx
import { useState } from "react";
export default function App() {
  const [n, setN] = useState(0);
  return <><title>{`(${n}) Chat`}</title>
    <button onClick={() => setN(n + 1)}>Naya message</button></>;
}
```
```shot
click button
js document.title
```
React 19 mein `<title>` seedha likho, khud `head` mein jata hai. Pehle: `useEffect(() => { document.title = ... }, [n])`.
### Q7.3
```tsx
import { useEffect, useState } from "react";
export default function App() {
  const [w, setW] = useState(innerWidth);
  useEffect(() => {
    const f = () => setW(innerWidth);
    addEventListener("resize", f);
    return () => removeEventListener("resize", f);
  }, []);
  return <p>{w < 600 ? "Mobile" : "Computer"} ({w})</p>;
}
```
```shot
shot Chhoti screen
```
### Q7.4
(a) nahi, render mein jodo. (b) haan, bahar se jodna. (c) nahi, submit event mein.
### Q7.5
```tsx
import { useEffect, useState } from "react";
export default function App() {
  const [khula, setKhula] = useState(true);
  useEffect(() => {
    if (!khula) return;
    const f = (e: KeyboardEvent) => e.key === "Escape" && setKhula(false);
    addEventListener("keydown", f);
    return () => removeEventListener("keydown", f);
  }, [khula]);
  return khula ? <div role="dialog">Main modal hoon</div> : <p>Band</p>;
}
```
```shot
key Escape
shot Escape se band
```
(Asli modal ke liye HTML ka `<dialog>` yeh khud karta hai.)
### Q8.1
`<input autoFocus />`, ya `useEffect(() => { r.current?.focus(); }, [])`. Dhyan: screen reader wale ko achanak focus uljha sakta hai.
### Q8.2
```tsx
import { useEffect, useRef, useState } from "react";
export default function App() {
  const [m, setM] = useState(["1", "2", "3", "4"]);
  const ant = useRef<HTMLDivElement>(null);
  useEffect(() => { ant.current?.scrollIntoView({ block: "nearest" }); }, [m]);
  return (
    <>
      <div style={{ height: 80, overflow: "auto", border: "1px solid" }}>
        {m.map((x) => <div key={x}>message {x}</div>)}
        <div ref={ant} />
      </div>
      <button onClick={() => setM([...m, String(m.length + 1)])}>Naya</button>
    </>
  );
}
```
```shot
click button
click button
shot Neeche wala dikh raha
```
### Q8.3
```tsx
import { useState } from "react";
export default function App() {
  const [[pehle, ab], set] = useState([10, 10]);
  return (
    <p>{ab} {ab > pehle ? "badha" : ab < pehle ? "ghata" : "same"}
      <button onClick={() => set([ab, ab + 1])}>+</button>
      <button onClick={() => set([ab, ab - 1])}>-</button></p>
  );
}
```
Dono screen par asar daalte hain, isliye ref nahi, state. (Yeh sawaal ka phanda tha!)
### Q8.4
```tsx norun
const v = useRef<HTMLVideoElement>(null);
<video ref={v} src="film.mp4" onPlay={() => setOn(true)}
  onPause={() => setOn(false)} />
<button onClick={() => (on ? v.current?.pause() : v.current?.play())}>
  {on ? "Pause" : "Play"}</button>
```
### Q8.5
```tsx
import { useRef, useState } from "react";
export default function App() {
  const aakhri = useRef(-Infinity);
  const [n, setN] = useState(0);
  return <button onClick={() => {
    const ab = performance.now();
    if (ab - aakhri.current < 1000) return;
    aakhri.current = ab;
    setN(n + 1);
  }}>Bheja {n}</button>;
}
```
```shot
click button
click button
shot Do click, ek order
```
Asli bachav server par: idempotency key.
### Q9.1
```tsx
import { useReducer } from "react";
type S = Record<string, number>;
type A = { type: "jodo" | "ghatao"; id: string } | { type: "saaf" };
function r(s: S, a: A): S {
  if (a.type === "saaf") return {};
  const n = (s[a.id] ?? 0) + (a.type === "jodo" ? 1 : -1);
  const { [a.id]: _, ...baaki } = s;
  return n > 0 ? { ...baaki, [a.id]: n } : baaki;
}
export default function App() {
  const [s, d] = useReducer(r, {});
  return (
    <>
      <button onClick={() => d({ type: "jodo", id: "pen" })}>+ pen</button>
      <button onClick={() => d({ type: "ghatao", id: "pen" })}>- pen</button>
      <button onClick={() => d({ type: "saaf" })}>saaf</button>
      <pre>{JSON.stringify(s)}</pre>
    </>
  );
}
```
```shot
click button:nth-of-type(1)
click button:nth-of-type(1)
shot Do pen
```
### Q9.2
```tsx
import { useReducer } from "react";
type S = { ab: number; pehle: number[] };
const r = (s: S, a: "badhao" | "undo"): S =>
  a === "badhao" ? { ab: s.ab + 1, pehle: [...s.pehle, s.ab] }
    : s.pehle.length ? { ab: s.pehle.at(-1)!, pehle: s.pehle.slice(0, -1) } : s;
export default function App() {
  const [s, d] = useReducer(r, { ab: 0, pehle: [] });
  return <p>{s.ab} <button onClick={() => d("badhao")}>+1</button>
    <button disabled={!s.pehle.length}
      onClick={() => d("undo")}>Undo</button></p>;
}
```
```shot
click button:nth-of-type(1)
click button:nth-of-type(1)
click button:nth-of-type(2)
shot 2 se wapas 1
```
### Q9.3
```ts norun
type S<T> = { s: "idle" } | { s: "loading" } | { s: "ok"; data: T }
  | { s: "error"; msg: string };
type A<T> = { type: "gaya" } | { type: "aaya"; data: T }
  | { type: "fail"; msg: string };
const r = <T,>(s: S<T>, a: A<T>): S<T> =>
  a.type === "gaya" ? { s: "loading" }
  : a.type === "aaya" ? { s: "ok", data: a.data } : { s: "error", msg: a.msg };
```
"Loading bhi, error bhi" jaisi ajeeb haalat ban hi nahi sakti.
### Q9.4
```ts
import assert from "node:assert/strict";
type S = { jaan: number; haal: string };
const r = (s: S, a: "galat"): S =>
  s.jaan === 1 ? { jaan: 0, haal: "khatam" } : { ...s, jaan: s.jaan - 1 };
const pehle = { jaan: 1, haal: "chal" };
assert.deepEqual(r(pehle, "galat"), { jaan: 0, haal: "khatam" });
assert.equal(pehle.jaan, 1);          // purani state nahi badli
console.log("pass");
```
### Q9.5
Menu khula/band: useState. Input ka text: useState. Game, cart, kai kadam wala form: useReducer.
### Q10.1
```tsx
import { createContext, use, useState } from "react";
const Theme = createContext<"light" | "dark">("light");
function Card() {
  const d = use(Theme) === "dark";
  return <div style={{ background: d ? "#111827" : "#fff",
    color: d ? "#fff" : "#111", padding: 12 }}>Main card hoon</div>;
}
export default function App() {
  const [t, setT] = useState<"light" | "dark">("light");
  return (
    <Theme value={t}>
      <Card />
      <button onClick={() =>
        setT(t === "light" ? "dark" : "light")}>{t}</button>
    </Theme>
  );
}
```
```shot
click button
shot Dark
```
### Q10.2
```tsx
import { createContext, use, useState } from "react";
type U = { naam: string } | null;
const Ctx = createContext<{ u: U; login: (n: string) => void;
  logout: () => void } | null>(null);
const useUser = () => {
  const c = use(Ctx);
  if (!c) throw new Error("UserDo ke andar");
  return c;
};
function UserDo({ children }: { children: React.ReactNode }) {
  const [u, setU] = useState<U>(null);
  return <Ctx value={{ u, login: (naam) => setU({ naam }),
    logout: () => setU(null) }}>{children}</Ctx>;
}
function Upar() {
  const { u, login, logout } = useUser();
  return u ? <p>Hi {u.naam} <button onClick={logout}>Logout</button></p>
    : <button onClick={() => login("Riya")}>Login</button>;
}
export default function App() { return <UserDo><Upar /></UserDo>; }
```
```shot
click button
shot Login hua
```
Yeh sirf **dikhane** ka login hai. Asli jaanch server par.
### Q10.3
```tsx
import { createContext, use, useState } from "react";
const Toast = createContext<(t: string) => void>(() => {});
function ToastDo({ children }: { children: React.ReactNode }) {
  const [l, setL] = useState<{ id: string; t: string }[]>([]);
  const dikhao = (t: string) => {
    const id = crypto.randomUUID();
    setL((x) => [...x, { id, t }]);
    setTimeout(() => setL((x) => x.filter((y) => y.id !== id)), 2000);
  };
  return <Toast value={dikhao}>{children}
    <div role="status">{l.map((x) => <p key={x.id}>{x.t}</p>)}</div></Toast>;
}
function Save() {
  const dikhao = use(Toast);
  return <button onClick={() => dikhao("Save hua")}>Save</button>;
}
export default function App() { return <ToastDo><Save /></ToastDo>; }
```
```shot
click button
shot Toast
```
### Q10.4
Sabse **paas** wale (andar wale) Provider ki.
### Q10.5
`<Layout><Profile user={u} /></Layout>`: `Layout` ko `user` ka pata hi nahi, `App` ne seedha `Profile` ko diya.
### Q11.1
```tsx
import { useState } from "react";
function useToggle(shuru = false) {
  const [v, setV] = useState(shuru);
  return [v, () => setV((x) => !x)] as const;
}
export default function App() {
  const [on, badlo] = useToggle();
  return <button onClick={badlo}>{on ? "Khula" : "Band"}</button>;
}
```
### Q11.2
```tsx
import { useSyncExternalStore } from "react";
const suno = (f: () => void) => {
  addEventListener("online", f);
  addEventListener("offline", f);
  return () => {
    removeEventListener("online", f);
    removeEventListener("offline", f);
  };
};
const useOnline = () => useSyncExternalStore(suno, () => navigator.onLine);
export default function App() {
  return <p>{useOnline() ? "Internet hai" : "Internet gaya"}</p>;
}
```
```shot
shot Online
```
`useSyncExternalStore` = bahar ki value sunne ka sahi hook.
### Q11.3
```tsx
import { useEffect, useEffectEvent, useState } from "react";
function useInterval(fn: () => void, ms: number) {
  const taaza = useEffectEvent(fn);
  useEffect(() => {
    const t = setInterval(() => taaza(), ms);
    return () => clearInterval(t);
  }, [ms]);
}
export default function App() {
  const [n, setN] = useState(0);
  const [kadam, setKadam] = useState(1);
  useInterval(() => { if (n < 20) setN(n + kadam); }, 30);
  return <><p>{n >= 20 ? "20 paar" : "chal raha"}</p>
    <button onClick={() => setKadam(5)}>Tez</button></>;
}
```
```shot
click button
wait 400
shot Naya kadam bhi chala
```
`useEffectEvent`: effect dobara jude bina hamesha nayi value dekhta hai.
### Q11.4
```tsx
import { useEffect, useEffectEvent, useRef, useState } from "react";
function useClickBahar(ref: React.RefObject<HTMLElement | null>,
                       fn: () => void) {
  const f = useEffectEvent(fn);
  useEffect(() => {
    const g = (e: PointerEvent) => {
      if (!ref.current?.contains(e.target as Node)) f();
    };
    document.addEventListener("pointerdown", g);
    return () => document.removeEventListener("pointerdown", g);
  }, [ref]);
}
export default function App() {
  const r = useRef<HTMLDivElement>(null);
  const [khula, setKhula] = useState(true);
  useClickBahar(r, () => setKhula(false));
  return <><h4>Bahar</h4>
    <div ref={r}>{khula ? "Menu khula" : "Menu band"}</div></>;
}
```
```shot
click div > div
shot Andar click
click h4
shot Bahar click
```
### Q11.5
```tsx norun
useEffect(() => {
  const f = (e: StorageEvent) => {
    if (e.key === key && e.newValue) setV(JSON.parse(e.newValue));
  };
  addEventListener("storage", f);
  return () => removeEventListener("storage", f);
}, [key]);
```
`storage` event **doosre** tab mein aata hai, usi mein nahi.
### Q12.1
```tsx norun
const [baar, setBaar] = useState(0);
useEffect(() => { /* fetch */ }, [sheher, baar]);
<button onClick={() => setBaar(baar + 1)}>Dobara koshish</button>
```
### Q12.2
Project 2 mein poora hai: `useFilm(useDebounce(q, 200))`.
### Q12.3
```js file=server.mjs
export default async function (req, res) {
  if (req.url !== "/api/joke") return false;
  await new Promise((ok) => setTimeout(ok, 500));
  res.writeHead(200, { "content-type": "application/json" });
  res.end(JSON.stringify({ t: "Pappu exam mein so gaya. Sapne mein pass!" }));
  return true;
}
```
```tsx
import { Suspense, use, useState } from "react";
const lao = (): Promise<{ t: string }> =>
  fetch("/api/joke").then((r) => r.json());
function Joke({ p }: { p: Promise<{ t: string }> }) {
  return <p>{use(p).t}</p>;
}
export default function App() {
  const [p, setP] = useState<Promise<{ t: string }> | null>(null);
  return (
    <>
      <button onClick={() => setP(lao())}>Joke</button>
      {p && <Suspense fallback={<p>Soch raha...</p>}><Joke p={p} /></Suspense>}
    </>
  );
}
```
```shot
click button
wait 600
shot Aa gaya
```
Promise click par bana, render mein nahi.
### Q12.4
```tsx
import { useEffect, useEffectEvent, useRef, useState } from "react";
export default function App() {
  const [n, setN] = useState(10);
  const ant = useRef<HTMLDivElement>(null);
  const dabba = useRef<HTMLDivElement>(null);
  const aur = useEffectEvent(() => setN(n + 10));
  useEffect(() => {
    const o = new IntersectionObserver(([e]) => e?.isIntersecting && aur(),
      { root: dabba.current });
    o.observe(ant.current!);
    return () => o.disconnect();
  }, []);
  return (
    <>
      <p>Aaye: {n}</p>
      <div ref={dabba} id="d" style={{ height: 90, overflow: "auto" }}>
        {Array.from({ length: n }, (_, i) => <div key={i}>row {i + 1}</div>)}
        <div ref={ant}>...</div>
      </div>
    </>
  );
}
```
```shot
wait 100
js document.querySelector("#d").scrollTop = 9999; undefined
wait 200
shot Aur aa gaye
```
### Q12.5
Cache, ek hi request do baar nahi, retry, tab par wapas aaye to taaza, race se bachav (aur pagination, mutation).
### Q13.1
```tsx
import { useOptimistic, useState, useTransition } from "react";
let baar = 0;
const server = (n: number) => new Promise<number>((ok, no) =>
  setTimeout(() => (++baar % 2 ? ok(n) : no(new Error())), 200));
export default function App() {
  const [likes, setLikes] = useState(10);
  const [dikhe, umeed] = useOptimistic(likes);
  const [, start] = useTransition();
  return <button onClick={() => start(async () => {
    umeed(likes + 1);
    try { setLikes(await server(likes + 1)); } catch { /* wapas */ }
  })}>Like {dikhe}</button>;
}
```
```shot
click button
wait 300
shot 11 pakka
click button
wait 300
shot Fail, wapas 11
```
### Q13.2
```tsx
import { useFormStatus } from "react-dom";
function Submit({ children }: { children: React.ReactNode }) {
  const { pending } = useFormStatus();
  return <button disabled={pending}>{pending ? "Ruko..." : children}</button>;
}
export default function App() {
  return (
    <form action={async () => {
      await new Promise((ok) => setTimeout(ok, 400));
    }}>
      <Submit>Bhejo</Submit>
    </form>
  );
}
```
```shot
click button
shot Apne aap pata chala
```
Form ke **andar** wale component mein hi chalta hai.
### Q13.3
```tsx
import { memo, useDeferredValue, useState } from "react";
const SAB = Array.from({ length: 5000 }, (_, i) => `cheez ${i}`);
const List = memo(function List({ q }: { q: string }) {
  return <p>{SAB.filter((x) => x.includes(q)).length} mile</p>;
});
export default function App() {
  const [q, setQ] = useState("");
  const peeche = useDeferredValue(q);
  return <><input value={q} onChange={(e) => setQ(e.target.value)} />
    <div style={{ opacity: q === peeche ? 1 : 0.5 }}>
      <List q={peeche} /></div></>;
}
```
```shot
type input | 99
shot Typing kabhi nahi atki
```
### Q13.4
```tsx norun
const [pending, start] = useTransition();
<button onClick={() => start(() => setTab("bhaari"))}>Bhaari</button>
<div style={{ opacity: pending ? 0.5 : 1 }}><Tab naam={tab} /></div>
```
### Q13.5
`setPending(true)`, `try`, `catch`, `finally setPending(false)`, galti ki state, form khaali karna, do baar click rokna.
### R2.1
Ek value se doosri nikaalna; click/submit ka kaam; prop badle to state saaf karna (`key` do).
### R2.2
Dependency badalne par naye se pehle, aur component hatne par. (StrictMode mein ek baar extra.)
### R2.3
State badle to screen badle, ref badle to nahi.
### R2.4
Woh sab component jo us context ko padhte hain.
### R2.5
"d" search dheema, "delhi" tez. "d" ka jawab baad mein aakar "delhi" ko mita de.
### R2.6
Action khatam hote hi asli state dikhata hai, yaani umeed khud hat jati hai.
### P2
```js file=server.mjs
const FILM = [["Sholay", 1975], ["3 Idiots", 2009], ["Dangal", 2016],
              ["Lagaan", 2001], ["Chak De India", 2007]]
  .map(([naam, saal], i) => ({ id: i + 1, naam, saal }));
export default async function (req, res) {
  const u = new URL(req.url, "http://x");
  if (u.pathname !== "/api/film") return false;
  const q = u.searchParams.get("q").toLowerCase();
  await new Promise((ok) => setTimeout(ok, 80));
  res.writeHead(q === "error" ? 500 : 200,
                { "content-type": "application/json" });
  res.end(JSON.stringify(FILM.filter((f) => f.naam.toLowerCase().includes(q))));
  return true;
}
```
```tsx file=hooks.tsx
import { createContext, use, useEffect, useReducer, useState } from "react";

export type Film = { id: number; naam: string; saal: number };
export function useDebounce<T>(v: T, ms: number) {
  const [d, setD] = useState(v);
  useEffect(() => {
    const t = setTimeout(() => setD(v), ms);
    return () => clearTimeout(t);
  }, [v, ms]);
  return d;
}
type Haal = { q: string; film?: Film[]; error?: true };
export function useFilm(q: string) {
  const [h, setH] = useState<Haal>({ q: "" });
  useEffect(() => {
    if (!q) return;
    const roko = new AbortController();
    fetch(`/api/film?q=${encodeURIComponent(q)}`, { signal: roko.signal })
      .then((r) => { if (!r.ok) throw new Error(); return r.json(); })
      .then((film) => setH({ q, film }))
      .catch(() => roko.signal.aborted || setH({ q, error: true }));
    return () => roko.abort();
  }, [q]);
  return h.q === q ? h : { q };
}

const reducer = (s: number[], id: number) =>
  s.includes(id) ? s.filter((x) => x !== id) : [...s, id];
type Pasand = { ids: number[]; badlo: (id: number) => void };
const Ctx = createContext<Pasand | null>(null);
export function PasandDo({ children }: { children: React.ReactNode }) {
  const [ids, badlo] = useReducer(reducer, [], () => {
    try {
      const x = JSON.parse(localStorage.getItem("pasand") ?? "[]");
      return Array.isArray(x) ? x.filter(Number.isInteger) as number[] : [];
    } catch { return []; }
  });
  useEffect(() => localStorage.setItem("pasand", JSON.stringify(ids)), [ids]);
  return <Ctx value={{ ids, badlo }}>{children}</Ctx>;
}
export function usePasand() {
  const c = use(Ctx);
  if (!c) throw new Error("PasandDo ke andar use karo");
  return c;
}
```
```tsx
import { useState } from "react";
import { PasandDo, useDebounce, useFilm, usePasand } from "./hooks";

function Dhoondho() {
  const [likha, setLikha] = useState("");
  const [chuna, setChuna] = useState(0);
  const q = useDebounce(likha.trim(), 200);
  const { film, error } = useFilm(q);
  const { ids, badlo } = usePasand();

  function key(e: React.KeyboardEvent) {
    if (!film?.length) return;
    if (e.key === "ArrowDown") setChuna((chuna + 1) % film.length);
    else if (e.key === "ArrowUp")
      setChuna((chuna - 1 + film.length) % film.length);
    else if (e.key === "Enter") badlo(film[chuna]!.id);
    else return;
    e.preventDefault();
  }
  return (
    <>
      <input aria-label="Film" placeholder="Film ka naam" value={likha}
        onKeyDown={key}
        onChange={(e) => { setLikha(e.target.value); setChuna(0); }} />
      {q && !film && !error && <p>Aa raha hai...</p>}
      {error && <p role="alert">Server mein gadbad</p>}
      {film?.length === 0 && <p>Kuch nahi mila</p>}
      <ul>
        {film?.map((f, i) => (
          <li key={f.id} style={{ background: i === chuna ? "#fef9c3" : "" }}>
            {f.naam} ({f.saal}){" "}
            <button aria-pressed={ids.includes(f.id)}
              onClick={() => badlo(f.id)} aria-label={`${f.naam} pasand`}>
              {ids.includes(f.id) ? "♥" : "♡"}
            </button>
          </li>
        ))}
      </ul>
      <p>Pasand: {ids.length}</p>
    </>
  );
}
export default function App() {
  return <PasandDo><Dhoondho /></PasandDo>;
}
```
```shot errors
type input | da
wait 400
shot Dhoondha
type input | a
wait 400
key ArrowDown
key Enter
shot Arrow aur Enter se pasand
type input | zzz
wait 400
shot Nahi mila
type input | error
wait 400
shot Server fail
```
