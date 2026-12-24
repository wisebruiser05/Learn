# Part 3: Asli React App

## 14. Routing: ek app, kai page

### Kahani
Mall mein ek hi building, kai dukaan. Dukaan badalne ke liye building dobara nahi banti. **React Router** = mall ka naksha: URL badla, beech ka hissa badla, header wahin.

### Matlab kya hai
- `npm i react-router`
- `<Route path="film/:id" element={...} />`. `:id` → `useParams()`.
- `<Link>` = bina page reload. `<NavLink>` jaanta hai ki khud khula hai.
- Layout route: `<Outlet />` = "yahan andar ka page".
- `useSearchParams` = `?q=...` ko state ki tarah. Link share ho sakta hai!

### Code
```tsx
import { BrowserRouter, NavLink, Link, Navigate, Outlet, Route, Routes,
         useParams, useSearchParams } from "react-router";

const FILM = [{ id: "1", naam: "Lagaan" }, { id: "2", naam: "Dangal" }];

function Layout() {
  return (
    <>
      <nav>
        <NavLink to="/film">Film</NavLink> | <NavLink to="/hum">Hum</NavLink>
      </nav>
      <Outlet />
    </>
  );
}
function List() {
  const [sp, setSp] = useSearchParams();
  const q = sp.get("q") ?? "";
  return (
    <>
      <input aria-label="Dhoondho" value={q} onChange={(e) =>
        setSp(e.target.value ? { q: e.target.value } : {},
              { replace: true })} />
      {FILM.filter((f) => f.naam.toLowerCase().includes(q)).map((f) => (
        <p key={f.id}><Link to={`/film/${f.id}`}>{f.naam}</Link></p>
      ))}
    </>
  );
}
function Ek() {
  const { id } = useParams();
  const f = FILM.find((x) => x.id === id);
  return f ? <h3>{f.naam}</h3> : <p>Aisi film nahi</p>;
}
export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Navigate to="/film" replace />} />
          <Route path="film" element={<List />} />
          <Route path="film/:id" element={<Ek />} />
          <Route path="hum" element={<p>Hum kaun</p>} />
          <Route path="*" element={<p>404: rasta bhatak gaye</p>} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
```

```shot
type input | dan
js location.pathname + location.search
shot Search URL mein
click p a
shot Ek film
open /kahin
shot Galat raasta
```

### Line by line
- `path="*"` = jo kahin na mile.
- `replace: true` = har akshar par "Back" ka naya kadam na bane.

### Galti mat karna
`<a href>` se poora page dobara load hota hai, state saaf. `<Link>` lo. Aur "login nahi to page mat dikhao" sirf React mein karna suraksha nahi hai: data server par rokna zaroori.

### Yaad rakho
URL bhi state hai. Share hona chahiye? URL mein rakho.

### Practice
Q14.1 Login wala guard: bina user `/login` par bhejo.
Q14.2 "Back" button aur form ke baad khud doosre page.
Q14.3 Page ko zaroorat par hi load karo: `lazy` + `Suspense`.
Q14.4 Nested: `/film/1/review`.
Q14.5 Kaunsi state URL mein, kaunsi `useState` mein? 3-3.

## 15. CSS aur Sabke liye banana

### Kahani
Dukaan mein seedhi hai par ramp nahi: wheelchair wala andar kaise aaye? **Accessibility (a11y)** = ramp. Keyboard, screen reader, kam dikhne wale, sab.

### Matlab kya hai
- CSS ke tareeke: aam `.css`, **CSS Modules** (`x.module.css`, naam takrate nahi), **Tailwind** (class se seedha), taiyaar component (shadcn/ui, Radix).
- Sahi tag pehle: `<button>`, `<nav>`, `<label>`, `<dialog>`.
- Rang ka farak 4.5:1. Focus ka gol hamesha dikhe.
- Badalti khabar: `role="status"` (aaram se), `role="alert"` (turant).

### Code
```css file=app.css
.btn { background: #1d4ed8; color: #fff; border: 0; border-radius: 8px; }
.btn:focus-visible { outline: 3px solid #f59e0b; outline-offset: 2px; }
.grid { display: grid; gap: 8px;
  grid-template-columns: repeat(auto-fit, minmax(110px, 1fr)); }
.card { padding: 10px; border: 1px solid #cbd5e1; border-radius: 8px; }
@media (prefers-reduced-motion: no-preference) {
  .card { transition: transform .15s; } .card:hover { transform: scale(1.03); }
}
```

```tsx
import { useRef } from "react";

export default function App() {
  const d = useRef<HTMLDialogElement>(null);
  return (
    <main>
      <div className="grid">
        {["Aam", "Kela", "Anar"].map((x) => (
          <article className="card" key={x}><h4>{x}</h4></article>
        ))}
      </div>
      <button className="btn" onClick={() => d.current?.showModal()}>
        Khareedo
      </button>
      <dialog ref={d} aria-labelledby="t">
        <h4 id="t">Pakka?</h4>
        <form method="dialog"><button className="btn">Haan</button></form>
      </dialog>
    </main>
  );
}
```

```shot
key Tab
shot Tab dabaya: focus ka gol
key Enter
shot Enter se modal
key Escape
js document.querySelector("dialog").open
```

### Line by line
- Sab kuch bina mouse ke hua!
- `<dialog>`: Escape, focus andar band, peeche andhera, sab muft.
- `auto-fit, minmax` = bina media query mobile par bhi sahi.

### Galti mat karna
`<div onClick>` button nahi hai: Tab nahi pahunchta, Enter nahi chalta. Photo par `alt` bhoole to andhe vyakti ke liye woh hai hi nahi. Aur `outline: none` kabhi mat likho.

### Yaad rakho
Sahi tag = aadhi accessibility muft.

### Practice
Q15.1 CSS Modules mein `Button` likho.
Q15.2 Icon button ("x") ko screen reader ke liye naam do.
Q15.3 Dark mode CSS variables se.
Q15.4 Apni app sirf keyboard se chalao, 3 gadbad likho.
Q15.5 Tailwind ke 2 fayde 2 nuksaan.

## 16. Performance

### Kahani
Teacher ne ek bachche ka marks badla, par poori class se dobara attendance li. Thoda faltu kaam. Par pehle **ghadi se naapo**, 2 second lage ya 2 millisecond?

### Matlab kya hai
- Maa render → saare bachche render. Aam taur par theek hai, tez hai.
- **React Compiler** (install karke on karo): khud yaad rakhta hai ki kya dobara nahi banana. Naye project mein yahi.
- Haath se: `memo(Component)`, `useMemo(() => bhaari(), [x])`, `useCallback(fn, [x])`.
- Bina kisi hook ke: state ko **neeche** rakho, `children` se guzaaro.
- Lambi list: sirf dikhne wali rows (**virtualization**, TanStack Virtual).

### Code
```tsx
import { memo, useMemo, useState } from "react";

let bhaariBaar = 0, cardBaar = 0;
const bhaari = (n: number) => { bhaariBaar++; return n * 2; };

const Card = memo(function Card({ n }: { n: number }) {
  cardBaar++;
  return <p>Card {n}</p>;
});

export default function App() {
  const [text, setText] = useState("");
  const [n] = useState(5);
  const jawab = useMemo(() => bhaari(n), [n]);
  return (
    <>
      <input value={text} onChange={(e) => setText(e.target.value)} />
      <Card n={jawab} />
      <button onClick={() =>
        console.log(`bhaari ${bhaariBaar}, card ${cardBaar}`)}>
        Kitni baar?
      </button>
    </>
  );
}
```

```shot
type input | a
type input | ab
type input | abc
click button
```

### Line by line
- Teen baar likha, App 4 baar chala, par bhaari kaam aur Card **ek** baar.
- `memo` props ko `===` se milata hai. Naya object/function diya to bekaar.

### Galti mat karna
Har jagah `useMemo` mat chipkao. Pehle DevTools ka **Profiler** ya Chrome ka Performance tab. 90% dheemapan: badi photo, zyada JS, ek ke baad ek request.

### Yaad rakho
Naapo, state neeche rakho, phir compiler/memo.

### Practice
Q16.1 `memo` kaam nahi kar raha: `<Card style={{color:"red"}} />`. Kyun?
Q16.2 Input ki state ko alag component mein daal kar bina memo ke tez karo.
Q16.3 Virtual list khud: 10,000 row, sirf dikhne wali banao.
Q16.4 React Compiler kaise on hota hai? Compiler ke liye code mein kaunsa niyam zaroori?
Q16.5 LCP, INP, CLS: ek-ek line.

## 17. Error Boundary aur Portal

### Kahani
Ek kamre mein fuse uda to poore ghar ki bijli kyun jaye? Har hisse ka apna **MCB** = Error Boundary.

### Matlab kya hai
- Render mein error aur koi boundary nahi → **poori screen safed**.
- Error Boundary abhi bhi **class** component hai (ya `react-error-boundary` package).
- Event aur `fetch` ke error yeh **nahi** pakadta, wahan `try/catch`.
- **Portal**: component kahin aur, DOM kahin aur (`document.body`). Toast, tooltip.

### Code
```tsx
import { Component, useState } from "react";
import { createPortal } from "react-dom";

class Boundary extends Component<
  { naam: string; children: React.ReactNode }, { e: Error | null }> {
  state = { e: null as Error | null };
  static getDerivedStateFromError(e: Error) { return { e }; }
  render() {
    if (!this.state.e) return this.props.children;
    return (
      <p role="alert">{this.props.naam} mein gadbad.{" "}
        <button onClick={() => this.setState({ e: null })}>Dobara</button></p>
    );
  }
}
function Bam() {
  const [phoot, setPhoot] = useState(false);
  if (phoot) throw new Error("dhamaka");
  return <button onClick={() => setPhoot(true)}>Mat dabana</button>;
}
export default function App() {
  return (
    <>
      <h4>Header zinda hai</h4>
      <Boundary naam="Widget"><Bam /></Boundary>
      {createPortal(<small id="p">Main body mein hoon</small>, document.body)}
    </>
  );
}
```

```shot errors
click button
shot Sirf widget gaya
```

### Line by line
- `getDerivedStateFromError` = error aaya, state badlo, fallback dikhao.
- "Dobara" par naya `Bam` bana, `phoot` phir jhooth.
- React error ko console mein bhi likhta hai. Asli app mein `onCaughtError` se Sentry jaisi service ko bhejo.

### Galti mat karna
Ek hi boundary sabse upar = chhoti gadbad par poora app gaya. Hisse-hisse mein lagao.

### Yaad rakho
Har hisse ka MCB.

### Practice
Q17.1 Boundary mein `resetKey` prop: badle to khud theek.
Q17.2 Fetch ka error boundary tak kaise? (`use` ya `throw` in render)
Q17.3 Portal se Toast component.
Q17.4 Kaunse 3 error boundary nahi pakadta?

## 18. Testing

### Kahani
Test user ki tarah karo: "Login naam ka button dabao, Namaste dikhe". Andar kaunsi state hai, isse matlab nahi. Kal andar ka badlo to bhi test hara.

### Matlab kya hai
- **Vitest** + **Testing Library** + **jsdom** (nakli browser).
- `getByRole("button", { name: "Jodo" })` = screen reader ki tarah dhoondho.
- `userEvent` = asli type aur click. `findBy...` = thoda ruk kar.
- Poora app asli browser mein: **Playwright** (kam par zaroori raaste).

### Code
```ts file=vitest.config.ts
import { defineConfig } from "vitest/config";
export default defineConfig({
  test: { environment: "jsdom", globals: true,
          setupFiles: "./setup.ts", include: ["*.test.tsx"] },
});
```

```ts file=setup.ts
import "@testing-library/jest-dom/vitest";
```

```tsx file=Mausam.tsx
import { useState } from "react";
export function Mausam({ lao }: { lao: (s: string) => Promise<number> }) {
  const [t, setT] = useState("");
  return (
    <form action={async (d) => {
      try { setT(`${await lao(String(d.get("s")))} degree`); }
      catch { setT("Nahi mila"); }
    }}>
      <label>Sheher <input name="s" /></label>
      <button>Dekho</button>
      <p role="status">{t}</p>
    </form>
  );
}
```

```tsx file=Mausam.test.tsx
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test, vi } from "vitest";
import { Mausam } from "./Mausam";

test("sheher likho, temperature dikhe", async () => {
  const lao = vi.fn(async () => 28);
  render(<Mausam lao={lao} />);
  await userEvent.type(screen.getByLabelText("Sheher"), "Goa");
  await userEvent.click(screen.getByRole("button", { name: "Dekho" }));
  expect(await screen.findByText("28 degree")).toBeInTheDocument();
  expect(lao).toHaveBeenCalledWith("Goa");
});
test("galat sheher par message", async () => {
  render(<Mausam lao={async () => { throw new Error(); }} />);
  await userEvent.click(screen.getByRole("button", { name: "Dekho" }));
  expect(await screen.findByText("Nahi mila")).toBeInTheDocument();
});
```

```sh
npx vitest run --reporter=verbose 2>&1 | grep -E "✓|✗|×|Tests"
```

### Line by line
- `lao` prop se aaya, isliye nakli dena aasaan. Fetch wali app mein **MSW** nakli server banata hai.
- `getByRole` na mile = shayad accessibility ki hi gadbad hai. Test ne muft mein bataya!

### Galti mat karna
Poori screen ka snapshot test har chhote badlaav par laal hota hai, log bina dekhe hara kar dete hain. Vyavahaar jaancho, HTML nahi.

### Yaad rakho
User ki tarah dhoondho, dabao, dekho.

### Practice
Q18.1 Ginti component: 2 click, "2" dikhe.
Q18.2 Hook test: `renderHook(useToggle)`.
Q18.3 Debounce ko nakli ghadi se.
Q18.4 `getBy`, `queryBy`, `findBy`: kab kaun?
Q18.5 Playwright ka ek test likho: login se order tak.

## Revision Test 3

R3.1 URL mein state rakhne ke 2 fayde.
R3.2 `<div onClick>` mein kya kami?
R3.3 `memo` kab bekaar?
R3.4 Error boundary kya nahi pakadta?
R3.5 `getByRole` sabse achha kyun?
R3.6 React Compiler kya bachata hai?

## Project 3: School Dashboard

**Goal:** Router wala chhota dashboard: bachchon ki list, ek bachche ka page, marks badalna.

**Kaise dikhega:** upar nav; `/bachche?q=ri&sort=marks` list; `/bachche/1` par naam, marks, "Badlo" form.

**Niyam:**

- Search aur sort URL mein.
- Marks 0-100, galat par message.
- Ek widget jaan-boojh kar tootta hai, baaki page chale.
- Sab kuch keyboard se. Kam se kam 3 test.

**Steps:**

1. Raaste aur layout. 2. Data context + reducer.
3. List + URL. 4. Ek page + form. 5. Boundary. 6. Tests.

**Extra challenge:** List ka page `lazy` se load ho.
