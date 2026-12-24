### Q14.1
```tsx
import { useState } from "react";
import { MemoryRouter, Navigate, Outlet, Route, Routes, useLocation,
         useNavigate } from "react-router";
function Guard({ user }: { user: string }) {
  const kahan = useLocation();
  return user ? <Outlet />
    : <Navigate to="/login" replace state={{ se: kahan.pathname }} />;
}
function Login({ onLogin }: { onLogin: () => void }) {
  const go = useNavigate(), { state } = useLocation();
  return <button onClick={() => { onLogin(); go(state?.se ?? "/"); }}>
    Login ({state?.se} ke liye)</button>;
}
export default function App() {
  const [user, setUser] = useState("");
  return (
    <MemoryRouter initialEntries={["/tijori"]}>
      <Routes>
        <Route path="/login"
          element={<Login onLogin={() => setUser("Riya")} />} />
        <Route element={<Guard user={user} />}>
          <Route path="/tijori" element={<p>Sona! Aao {user}</p>} />
        </Route>
      </Routes>
    </MemoryRouter>
  );
}
```
```shot
shot Pehle login
click button
shot Wapas wahin
```
### Q14.2
`const go = useNavigate(); go(-1)` peeche; form ke baad `go("/film", { replace: true })`, taaki Back se form dobara na aaye.
### Q14.3
```tsx norun
const Admin = lazy(() => import("./Admin"));     // component ke bahar
<Suspense fallback={<p>Khul raha...</p>}>
  <Routes><Route path="/admin" element={<Admin />} /></Routes>
</Suspense>
```
### Q14.4
```tsx norun
<Route path="film/:id" element={<Ek />}>          {/* Ek mein <Outlet /> */}
  <Route path="review" element={<Review />} />
</Route>
```
### Q14.5
URL: search, page number, khula tab. useState: adhoora likha text, modal khula, hover.
### Q15.1
```tsx norun
import s from "./Button.module.css";      // .btn { ... } .bada { ... }
export const Button = ({ bada = false, ...p }:
  React.ComponentProps<"button"> & { bada?: boolean }) =>
  <button className={`${s.btn} ${bada ? s.bada : ""}`} {...p} />;
```
Asli class `btn_x7f2` jaisi banti hai, isliye takraav nahi.
### Q15.2
`<button aria-label="Hatao">x</button>`. Icon ho to `<svg aria-hidden="true">`.
### Q15.3
```css file=app.css
:root { --bg: #fff; --txt: #111; }
[data-theme="dark"] { --bg: #0f172a; --txt: #f8fafc; }
.dabba { background: var(--bg); color: var(--txt); padding: 12px; }
```
```tsx
import { useState } from "react";
export default function App() {
  const [t, setT] = useState("light");
  return (
    <div data-theme={t} className="dabba">Rang badla
      <button onClick={() =>
        setT(t === "light" ? "dark" : "light")}>Badlo</button>
    </div>
  );
}
```
```shot
click button
shot Dark
```
System ki pasand: `@media (prefers-color-scheme: dark)`.
### Q15.4
Aam gadbad: focus dikhta nahi, menu Tab se nahi khulta, modal band hone par focus kho jata hai.
### Q15.5
Fayda: tez likhna, naam sochna nahi, design ek jaisa. Nuksaan: lambi class, seekhna padta hai.
### Q16.1
Har render naya `{}` object, `===` jhooth. Object ko component ke bahar rakho (ya `useMemo`, ya compiler).
### Q16.2
```tsx
import { useState } from "react";
let baar = 0;
function Bhaari() { baar++; return <p>Bhaari {baar}</p>; }
function Input() {
  const [t, setT] = useState("");
  return <input value={t} onChange={(e) => setT(e.target.value)} />;
}
export default function App() { return <><Input /><Bhaari /></>; }
```
```shot
type input | chai
shot Bhaari ek hi baar
```
### Q16.3
```tsx
import { useState } from "react";
const H = 24, DIKHE = 5, KUL = 10_000;
export default function App() {
  const [top, setTop] = useState(0);
  const se = Math.floor(top / H);
  const rows = Array.from({ length: Math.min(DIKHE + 2, KUL - se) },
    (_, i) => se + i);
  return (
    <>
      <div id="d" style={{ height: H * DIKHE, overflow: "auto" }}
        onScroll={(e) => setTop(e.currentTarget.scrollTop)}>
        <div style={{ height: KUL * H, position: "relative" }}>
          {rows.map((i) => <div key={i} className="r" style={{
            position: "absolute", top: i * H }}>Row {i + 1}</div>)}
        </div>
      </div>
      <button>Neeche</button>
    </>
  );
}
```
```shot
js document.querySelector("#d").scrollTop = 24 * 5000; undefined
wait 100
js "DOM mein rows: " + document.querySelectorAll(".r").length
shot 5000 ke paas
```
### Q16.4
Vite: `babel-plugin-react-compiler` plugin; Next.js: `reactCompiler: true` (package bhi install). Niyam: component shuddh ho, props/state ko badlo mat. ESLint plugin galti batata hai.
### Q16.5
LCP: sabse badi cheez kab dikhi. INP: dabane par kitni der mein hila. CLS: page kitna uchhla.
### Q17.1
```tsx norun
componentDidUpdate(pehle: { resetKey: string }) {
  if (this.state.e && pehle.resetKey !== this.props.resetKey)
    this.setState({ e: null });
}
```
### Q17.2
`use(promise)` nakaam ho to error khud boundary tak jata hai. Effect mein: `catch((e) => setE(e))` aur render mein `if (e) throw e`.
### Q17.3
```tsx
import { useState } from "react";
import { createPortal } from "react-dom";
function Toast({ children }: { children: React.ReactNode }) {
  return createPortal(<div role="status" style={{ position: "fixed", right: 10,
    top: 10, background: "#166534", color: "#fff", padding: 8 }}>
    {children}</div>, document.body);
}
export default function App() {
  const [on, setOn] = useState(false);
  return <div style={{ overflow: "hidden", height: 50 }}>
    <button onClick={() => setOn(true)}>Save</button>
    {on && <Toast>Save hua</Toast>}</div>;
}
```
```shot
click button
shot Kone mein
```
### Q17.4
Event handler, `setTimeout`/promise, server render (aur boundary ka apna error).
### Q18.1
```ts file=vitest.config.ts
import { defineConfig } from "vitest/config";
export default defineConfig({ test: { environment: "jsdom", globals: true } });
```
```tsx file=g.test.tsx
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useState } from "react";
import { expect, test } from "vitest";
function Ginti() {
  const [n, setN] = useState(0);
  return <button onClick={() => setN(n + 1)}>Ginti {n}</button>;
}
test("do click", async () => {
  render(<Ginti />);
  const b = screen.getByRole("button");
  await userEvent.dblClick(b);
  expect(b.textContent).toBe("Ginti 2");
});
```
```sh
npx vitest run 2>&1 | grep Tests
```
### Q18.2
```ts file=vitest.config.ts
import { defineConfig } from "vitest/config";
export default defineConfig({ test: { environment: "jsdom", globals: true } });
```
```tsx file=h.test.tsx
import { act, renderHook } from "@testing-library/react";
import { useState } from "react";
import { expect, test } from "vitest";
const useToggle = () => {
  const [v, set] = useState(false);
  return [v, () => set((x) => !x)] as const;
};
test("badla", () => {
  const { result } = renderHook(() => useToggle());
  act(() => result.current[1]());
  expect(result.current[0]).toBe(true);
});
```
```sh
npx vitest run 2>&1 | grep Tests
```
### Q18.3
```tsx norun
vi.useFakeTimers();
const { result, rerender } = renderHook(({ v }) => useDebounce(v, 200),
  { initialProps: { v: "a" } });
rerender({ v: "b" });
expect(result.current).toBe("a");
act(() => vi.advanceTimersByTime(200));
expect(result.current).toBe("b");
```
### Q18.4
`getBy`: abhi hona hi chahiye. `queryBy`: "nahi hai" jaanchne ke liye. `findBy`: thodi der mein aayega.
### Q18.5
```ts norun
import { expect, test } from "@playwright/test";
test("login se order", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Email").fill("r@x.in");
  await page.getByLabel("Password").fill("samosa123");
  await page.getByRole("button", { name: "Login" }).click();
  await page.getByRole("button", { name: "Pen khareedo" }).click();
  await expect(page.getByText("Order ho gaya")).toBeVisible();
});
```
### R3.1
Link share, refresh/Back sahi chale.
### R3.2
Tab, Enter/Space, screen reader ko pata nahi ki button hai.
### R3.3
Har baar naya object/function/children prop mile.
### R3.4
Event handler, async, server render ke error.
### R3.5
User aur screen reader bhi waise hi dhoondhte hain; accessibility muft mein jaanchi.
### R3.6
Haath se `memo`, `useMemo`, `useCallback` likhna.
### P3
```tsx file=data.tsx
import { createContext, use, useReducer } from "react";
export type B = { id: string; naam: string; marks: number };
const SHURU: B[] = [{ id: "1", naam: "Riya", marks: 92 },
  { id: "2", naam: "Om", marks: 55 }, { id: "3", naam: "Harish", marks: 71 }];
type A = { id: string; marks: number };
export const reducer = (s: B[], a: A) =>
  s.map((b) => (b.id === a.id ? { ...b, marks: a.marks } : b));
const Ctx = createContext<{ sab: B[]; badlo: (a: A) => void } | null>(null);
export function DataDo({ children }: { children: React.ReactNode }) {
  const [sab, badlo] = useReducer(reducer, SHURU);
  return <Ctx value={{ sab, badlo }}>{children}</Ctx>;
}
export const useData = () => {
  const c = use(Ctx);
  if (!c) throw new Error("DataDo ke andar use karo");
  return c;
};
```
```tsx file=Bachche.tsx
import { Link, useSearchParams } from "react-router";
import { useData } from "./data";
export default function Bachche() {
  const { sab } = useData();
  const [sp, setSp] = useSearchParams();
  const q = sp.get("q") ?? "", sort = sp.get("sort") === "marks";
  const set = (k: string, v: string) => setSp((p) => {
    if (v) p.set(k, v); else p.delete(k);
    return p;
  }, { replace: true });
  const dikhe = sab
    .filter((b) => b.naam.toLowerCase().includes(q.toLowerCase()))
    .toSorted((a, b) =>
      sort ? b.marks - a.marks : a.naam.localeCompare(b.naam));
  return (
    <>
      <label>Dhoondho <input value={q}
        onChange={(e) => set("q", e.target.value)} /></label>
      <button aria-pressed={sort}
        onClick={() => set("sort", sort ? "" : "marks")}>
        Marks se</button>
      <ul>{dikhe.map((b) => (
        <li key={b.id}>
          <Link to={`/bachche/${b.id}`}>{b.naam}</Link> {b.marks}
        </li>
      ))}</ul>
      {dikhe.length === 0 && <p>Kuch nahi mila</p>}
    </>
  );
}
```
```tsx
import { Component, Suspense, lazy, useActionState } from "react";
import { BrowserRouter, NavLink, Navigate, Outlet, Route, Routes, useParams }
  from "react-router";
import { DataDo, useData } from "./data";
const Bachche = lazy(() => import("./Bachche"));

class Boundary extends Component<{ children: React.ReactNode },
  { e: boolean }> {
  state = { e: false };
  static getDerivedStateFromError() { return { e: true }; }
  render() {
    return this.state.e ? <p role="alert">Yeh widget abhi band hai</p>
      : this.props.children;
  }
}
function Tuta(): React.ReactNode { throw new Error("widget toota"); }
function Layout() {
  return (
    <>
      <nav><NavLink to="/bachche">Bachche</NavLink></nav>
      <Suspense fallback={<p>Khul raha...</p>}><Outlet /></Suspense>
      <Boundary><Tuta /></Boundary>
    </>
  );
}
function Ek() {
  const { id } = useParams(), { sab, badlo } = useData();
  const b = sab.find((x) => x.id === id);
  const [msg, action] = useActionState((_: string, d: FormData) => {
    const t = String(d.get("marks")).trim(), n = Number(t);
    if (!t || !Number.isInteger(n) || n < 0 || n > 100) return "0 se 100 do";
    badlo({ id: id!, marks: n });
    return "Badal gaya";
  }, "");
  if (!b) return <p>Bachcha nahi mila</p>;
  return (
    <form action={action}>
      <h3>{b.naam}: {b.marks}</h3>
      <label>Marks <input name="marks" inputMode="numeric" /></label>
      <button>Badlo</button>
      <p role="status">{msg}</p>
    </form>
  );
}
export function Raaste() {
  return (
    <DataDo>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Navigate to="/bachche" replace />} />
          <Route path="bachche" element={<Bachche />} />
          <Route path="bachche/:id" element={<Ek />} />
          <Route path="*" element={<p>404</p>} />
        </Route>
      </Routes>
    </DataDo>
  );
}
export default function App() {
  return <BrowserRouter><Raaste /></BrowserRouter>;
}
```
```shot errors
type input | ri
click button
js location.search
shot Harish aur Riya, marks se
click li:nth-child(2) a
type input | 500
click button
shot Galat marks
type input | 88
click button
shot Sahi marks
```
```ts file=vitest.config.ts
import { defineConfig } from "vitest/config";
export default defineConfig({ test: { environment: "jsdom", globals: true } });
```
```tsx file=App.test.tsx
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { expect, test, vi } from "vitest";
import { Raaste } from "./App";
vi.spyOn(console, "error").mockImplementation(() => {});
const kholo = (p: string) =>
  render(<MemoryRouter initialEntries={[p]}><Raaste /></MemoryRouter>);

test("URL se search aur sort", async () => {
  kholo("/bachche?q=ri&sort=marks");
  const l = await screen.findAllByRole("listitem");
  expect(l.map((x) => x.textContent)).toEqual(["Riya 92", "Harish 71"]);
});
test("galat marks nahi jaate", async () => {
  kholo("/bachche/2");
  await userEvent.type(await screen.findByLabelText("Marks"), "101");
  await userEvent.click(screen.getByRole("button", { name: "Badlo" }));
  expect(await screen.findByText("0 se 100 do")).toBeTruthy();
  expect(screen.getByRole("heading").textContent).toBe("Om: 55");
});
test("toota widget page nahi girata", async () => {
  kholo("/bachche/1");
  expect((await screen.findByRole("alert")).textContent).toMatch("band hai");
  expect(screen.getByRole("heading").textContent).toBe("Riya: 92");
});
```
```sh
npx vitest run --reporter=verbose 2>&1 | grep -E "✓|×|Tests"
```
