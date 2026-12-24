### Q1.1
```tsx
export default function App() {
  const umar = 11;
  return (
    <div style={{ border: "2px solid orange", padding: 10, width: 180 }}>
      <h3>Riya</h3>
      <p>{umar} saal (agle saal {umar + 1})</p>
      <p>Pasand: chole bhature</p>
    </div>
  );
}
```
```shot
shot Card
```
### Q1.2
```tsx
export default function App() {
  const aaj = new Date();
  const din = aaj.toLocaleDateString("en-IN", { weekday: "long" });
  return <h2>{din} {aaj.getDay() === 0 ? "Chhutti!" : "School chalo"}</h2>;
}
```
`getDay()` mein 0 = ravivaar.
### Q1.3
Function call: `jsx("h1", { children: "Hi" })`. Uska jawab ek saral object (naksha). React us naksha ko pichhle se milata hai.
### Q1.4
Function ek hi cheez lauta sakta hai. `<>...</>` (Fragment) mein lapeto, extra `div` nahi banega.
### Q2.1
```tsx
function Button({ rang = "teal", children }: {
  rang?: string; children: React.ReactNode }) {
  return (
    <button style={{ background: rang, color: "white" }}>{children}</button>
  );
}
export default function App() {
  return <><Button>Haan</Button><Button rang="crimson">Nahi</Button></>;
}
```
```shot
shot Do rang
```
### Q2.2
```tsx
function Avatar({ naam }: { naam: string }) {
  return (
    <span title={naam} style={{ display: "inline-grid", placeItems: "center",
      width: 40, height: 40, borderRadius: "50%", background: "#c7d2fe",
      margin: 3 }}>
      {naam[0]?.toUpperCase() ?? "?"}
    </span>
  );
}
export default function App() {
  return <><Avatar naam="riya" /><Avatar naam="Om" /><Avatar naam="" /></>;
}
```
```shot
shot Khaali naam bhi sambhala
```
### Q2.3
```tsx
function Dabba({ title, children }: {
  title: string; children: React.ReactNode }) {
  return <fieldset><legend>{title}</legend>{children}</fieldset>;
}
export default function App() {
  return <Dabba title="Khana"><ul><li>Dal</li><li>Roti</li></ul></Dabba>;
}
```
```shot
shot Dabba
```
### Q2.4
```tsx
type Props = React.ComponentProps<"button"> & { rang?: string };
function Button({ rang = "teal", style, ...baaki }: Props) {
  return <button {...baaki}
    style={{ background: rang, color: "white", ...style }} />;
}
export default function App() {
  return <Button disabled title="abhi nahi">Bhejo</Button>;
}
```
`...baaki` mein `children`, `onClick`, `ref` sab aa gaye.
### Q2.5
Chhoti jaankari (naam, rang): props. "Andar kuch bhi aa sakta hai" (card, modal): children.
### Q3.1
```tsx
import { useState } from "react";
export default function App() {
  const [on, setOn] = useState(false);
  return (
    <div style={{ background: on ? "#fde047" : "#374151", padding: 20 }}>
      <button onClick={() => setOn(!on)}>{on ? "ON" : "OFF"}</button>
    </div>
  );
}
```
```shot
shot Andhera
click button
shot Ujala
```
### Q3.2
```tsx
import { useState } from "react";
export default function App() {
  const [n, setN] = useState(0);
  return (
    <p>
      <button disabled={n === 0} onClick={() => setN(n - 1)}>-</button>
      {n}
      <button onClick={() => setN(n + 1)}>+</button>
    </p>
  );
}
```
### Q3.3
Sirf 1. Teeno ne photo wala `n` (0) dekha: 0+1, 0+1, 0+1. `setN((x) => x + 1)` line mein lagte hain: 3.
### Q3.4
```tsx
import { useState } from "react";
export default function App() {
  const [sab, setSab] = useState<number[]>([]);
  const phenko = () =>
    setSab([Math.floor(Math.random() * 6) + 1, ...sab].slice(0, 5));
  return <><button onClick={phenko}>Phenko</button> {sab.join(" ")}</>;
}
```
### Q3.5
```tsx
import { useState } from "react";
const RANG = ["red", "green", "blue"];
export default function App() {
  const [r, setR] = useState("red");
  return (
    <>
      {RANG.map((x) => (
        <button key={x} aria-pressed={x === r} onClick={() => setR(x)}
          style={{ fontWeight: x === r ? "bold" : "normal" }}>{x}</button>
      ))}
      <h2 style={{ color: r }}>Rangoli</h2>
    </>
  );
}
```
```shot
click button:nth-of-type(3)
shot Neela chuna
```
### Q3.6
Pehla `bhaari()` **har render** par chalata hai aur jawab phenk deta hai. Doosra sirf pehli baar.
### Q4.1
```tsx
const B = [{ id: 1, naam: "Riya", m: 92 }, { id: 2, naam: "Om", m: 31 }];
export default function App() {
  return (
    <ul>
      {B.map((b) => (
        <li key={b.id} style={{ color: b.m < 40 ? "crimson" : "" }}>
          {b.naam}: {b.m}
        </li>
      ))}
    </ul>
  );
}
```
```shot
shot 40 se kam laal
```
### Q4.2
```tsx
function List({ sab }: { sab: string[] }) {
  if (sab.length === 0) return <p>Kuch nahi mila</p>;
  return <ul>{sab.map((x) => <li key={x}>{x}</li>)}</ul>;
}
export default function App() { return <List sab={[]} />; }
```
### Q4.3
```tsx
import { useState } from "react";
const SAB = ["Aam", "Anar", "Kela"];
export default function App() {
  const [q, setQ] = useState("");
  const mile = SAB.filter((x) => x.toLowerCase().includes(q.toLowerCase()));
  return (
    <>
      <input value={q} onChange={(e) => setQ(e.target.value)}
        aria-label="Dhoondho" />
      <ul>{mile.map((x) => <li key={x}>{x}</li>)}</ul>
    </>
  );
}
```
```shot
type input | an
shot "an" likha
```
### Q4.4
```tsx
const S = [{ n: "Aam", c: "phal" }, { n: "Aloo", c: "sabzi" },
           { n: "Kela", c: "phal" }];
export default function App() {
  const g = Object.entries(Object.groupBy(S, (x) => x.c));
  return (
    <dl>
      {g.map(([c, l]) => (
        <div key={c}><dt><b>{c}</b></dt>
          <dd>{l!.map((x) => x.n).join(", ")}</dd></div>
      ))}
    </dl>
  );
}
```
```shot
shot Group
```
### Q4.5
```tsx
import { useState } from "react";
export default function App() {
  const [l, setL] = useState(["Riya", "Om"]);
  return (
    <>
      <button onClick={() => setL(l.slice(1))}>Pehla hatao</button>
      {l.map((x, i) => <p key={i}>{x}: <input aria-label={x} /></p>)}
    </>
  );
}
```
```shot
type input | Riya ka note
shot Riya ke saamne likha
click button
shot Ab Om ke saamne!
```
React ne key 0 dekha: "wahi row hai", input rakh liya. `key={x}` se theek.
### Q5.1
```tsx
import { useState } from "react";
export default function App() {
  const [email, setEmail] = useState("");
  const [pass, setPass] = useState("");
  const ok = email.includes("@") && pass.length >= 8;
  return (
    <form action={() => alert("Andar aao")}>
      <input type="email" aria-label="Email" value={email}
        onChange={(e) => setEmail(e.target.value)} />
      <input type="password" aria-label="Password" value={pass}
        onChange={(e) => setPass(e.target.value)} />
      <button disabled={!ok}>Login</button>
    </form>
  );
}
```
```shot
type input[type=email] | r@x.in
type input[type=password] | samosa123
click button
shot Button khul gaya
```
### Q5.2
```tsx
import { useState } from "react";
export default function App() {
  const [t, setT] = useState("");
  return (
    <>
      <textarea value={t} maxLength={100} aria-label="Baat"
        onChange={(e) => setT(e.target.value)} />
      <p style={{ color: t.length > 90 ? "red" : "" }}>{t.length}/100</p>
    </>
  );
}
```
### Q5.3
```tsx
import { useState } from "react";
export default function App() {
  const [size, setSize] = useState("M");
  const [rang, setRang] = useState("laal");
  return (
    <>
      {["S", "M", "L"].map((s) => (
        <label key={s}><input type="radio" name="s" checked={s === size}
          onChange={() => setSize(s)} />{s} </label>
      ))}
      <select value={rang} onChange={(e) => setRang(e.target.value)}
        aria-label="Rang"><option>laal</option><option>neela</option></select>
      <p>Mujhe {size} size ki {rang} T-shirt do.</p>
    </>
  );
}
```
```shot
click label:nth-of-type(3) input
shot L chuna
```
### Q5.4
```tsx
import { useState } from "react";
export default function App() {
  const [f, setF] = useState({ naam: "", sheher: "", umar: "" });
  const badlo = (e: React.ChangeEvent<HTMLInputElement>) =>
    setF({ ...f, [e.target.name]: e.target.value });
  return (
    <>
      {(["naam", "sheher", "umar"] as const).map((k) => (
        <input key={k} name={k} value={f[k]} onChange={badlo}
          placeholder={k} />
      ))}
      <pre>{JSON.stringify(f)}</pre>
    </>
  );
}
```
### Q5.5
```tsx
import { useState } from "react";
export default function App() {
  const [dikhe, setDikhe] = useState(false);
  return (
    <>
      <input type={dikhe ? "text" : "password"} aria-label="Password" />
      <button type="button" onClick={() => setDikhe(!dikhe)}>
        {dikhe ? "Chhupao" : "Dikhao"}</button>
    </>
  );
}
```
`type="button"`: form ke andar ho to submit na ho.
### Q6.1
```tsx
import { useState } from "react";
export default function App() {
  const [c, setC] = useState("0");
  const f = c === "" ? "" : String((Number(c) * 9) / 5 + 32);
  return (
    <>
      <label>C <input value={c} type="number"
        onChange={(e) => setC(e.target.value)} /></label>
      <label>F <input value={f} type="number" onChange={(e) =>
        setC(e.target.value === "" ? ""
          : String(((Number(e.target.value) - 32) * 5) / 9))} /></label>
    </>
  );
}
```
```shot
type label:nth-child(1) input | 100
shot Ek state, do input
```
### Q6.2
```tsx norun
setU({ ...u, pata: { ...u.pata, sheher: "Goa" } });
```
Jis raaste se gaye, har mod par nayi copy.
### Q6.3
```tsx
import { useState } from "react";
const S = [["React kya?", "Naksha wali library"], ["Hook kya?", "use... wala"]];
export default function App() {
  const [khula, setKhula] = useState<number | null>(null);
  return S.map(([q, a], i) => (
    <div key={q}>
      <button aria-expanded={khula === i}
        onClick={() => setKhula(khula === i ? null : i)}>{q}</button>
      {khula === i && <p>{a}</p>}
    </div>
  ));
}
```
```shot
click div:nth-child(2) > button
shot Ek hi khula
```
### Q6.4
```tsx
import { useState } from "react";
function Game() {
  const [n, setN] = useState(0);
  return <button onClick={() => setN(n + 1)}>Score {n}</button>;
}
export default function App() {
  const [baar, setBaar] = useState(1);
  return <><Game key={baar} />
    <button onClick={() => setBaar(baar + 1)}>Naya game</button></>;
}
```
```shot
click button:nth-of-type(1)
shot Khela
click button:nth-of-type(2)
shot Naya, score 0
```
### Q6.5
```tsx
import { useState } from "react";
type C = { id: number; naam: string; rs: number; n: number };
export default function App() {
  const [cart, setCart] = useState<C[]>([
    { id: 1, naam: "Pen", rs: 10, n: 1 },
    { id: 2, naam: "Bag", rs: 500, n: 1 }]);
  const badlo = (id: number, d: number) => setCart(
    cart.map((c) => (c.id === id ? { ...c, n: c.n + d } : c))
      .filter((c) => c.n > 0));
  const kul = cart.reduce((s, c) => s + c.rs * c.n, 0);
  return (
    <>
      {cart.map((c) => (
        <p key={c.id}>{c.naam}{" "}
          <button onClick={() => badlo(c.id, -1)}>-</button>
          {c.n}<button onClick={() => badlo(c.id, 1)}>+</button></p>
      ))}
      <b>Kul {kul}</b>
    </>
  );
}
```
```shot
click p:nth-child(1) button:nth-of-type(2)
click p:nth-child(2) button:nth-of-type(1)
shot Pen 2, bag gaya
```
Kul alag state hota to ek din cart badalta aur kul bhool jaate.
### Q6.6
```tsx norun
const upar = (i: number) => {
  if (i === 0) return;
  const l = [...kaam];
  [l[i - 1], l[i]] = [l[i]!, l[i - 1]!];
  setKaam(l);
};
```
### R1.1
State badle, maa re-render ho, ya context badle.
### R1.2
Props maa deti hai, padhne ke liye. State apni diary, khud badlo.
### R1.3
0 chhapta hai. React `false`, `null` nahi dikhata, par 0 dikhata hai.
### R1.4
Render par hi chal jayega. `onClick={() => hatao(id)}`.
### R1.5
Jo nikal sakta hai use state mat banao.
### R1.6
Roll number: kaun kaun hai, chahe jagah badle.
### P1
```tsx
import { useState } from "react";

const CAT = { khana: "#f97316", safar: "#0ea5e9", khel: "#22c55e" } as const;
type Cat = keyof typeof CAT;
type K = { id: string; kya: string; rs: number; cat: Cat };
const KEY = "kharcha";

const theek = (x: any): x is K => typeof x?.id === "string" &&
  typeof x.kya === "string" && typeof x.rs === "number" && x.cat in CAT;
function padho(): K[] {
  try {
    const x = JSON.parse(localStorage.getItem(KEY) ?? "[]");
    return Array.isArray(x) ? x.filter(theek) : [];
  } catch { return []; }
}

function Form({ purana, onSave }: {
  purana?: K; onSave: (k: Omit<K, "id">) => void }) {
  const [galti, setGalti] = useState("");
  return (
    <form action={(d) => {
      const kya = String(d.get("kya")).trim(), rs = Number(d.get("rs"));
      if (!kya || !(rs > 0)) return setGalti("Naam aur 0 se zyada rupaye do");
      setGalti("");
      onSave({ kya, rs, cat: d.get("cat") as Cat });
    }}>
      <input name="kya" placeholder="Kya" size={9} defaultValue={purana?.kya} />
      <input name="rs" type="number" placeholder="Rs" style={{ width: 60 }}
        defaultValue={purana?.rs} />
      <select name="cat" aria-label="Category" defaultValue={purana?.cat}>
        {Object.keys(CAT).map((c) => <option key={c}>{c}</option>)}
      </select>
      <button>{purana ? "Badlo" : "Jodo"}</button>
      {galti && <p role="alert" style={{ color: "crimson" }}>{galti}</p>}
    </form>
  );
}
function Filter({ cat, onChange }: {
  cat: Cat | "sab"; onChange: (c: Cat | "sab") => void }) {
  return (["sab", ...Object.keys(CAT)] as (Cat | "sab")[]).map((c) => (
    <button key={c} aria-pressed={c === cat} onClick={() => onChange(c)}
      style={{ fontWeight: c === cat ? "bold" : "" }}>{c}</button>
  ));
}
function Patti({ sab }: { sab: K[] }) {
  const kul = sab.reduce((s, k) => s + k.rs, 0);
  return (
    <>
      {(Object.keys(CAT) as Cat[]).map((c) => {
        const n = sab.filter((k) => k.cat === c).reduce((s, k) => s + k.rs, 0);
        return (
          <div key={c} style={{ display: "flex", gap: 6, margin: 4 }}>
            <span style={{ width: 50 }}>{c}</span>
            <div style={{ width: `${kul ? (n / kul) * 60 : 0}%`,
              background: CAT[c], borderRadius: 4 }} />{n}
          </div>
        );
      })}
      <b>Kul: {kul}</b>
    </>
  );
}
export default function App() {
  const [sab, setSab] = useState(padho);
  const [cat, setCat] = useState<Cat | "sab">("sab");
  const [edit, setEdit] = useState<string | null>(null);
  const rakho = (n: K[]) => {
    setSab(n);
    localStorage.setItem(KEY, JSON.stringify(n));
  };
  const dikhe = sab.filter((k) => cat === "sab" || k.cat === cat);
  return (
    <>
      <Form key={sab.length}
        onSave={(k) => rakho([...sab, { ...k, id: crypto.randomUUID() }])} />
      <Filter cat={cat} onChange={setCat} />
      <ul>
        {dikhe.map((k) => (
          <li key={k.id}>
            {edit === k.id ? (
              <Form purana={k} onSave={(n) => {
                rakho(sab.map((x) => (x.id === k.id ? { ...n, id: k.id } : x)));
                setEdit(null);
              }} />
            ) : (
              <>{k.kya}: {k.rs}{" "}
                <button onClick={() => setEdit(k.id)}>edit</button>
                <button aria-label={`Hatao ${k.kya}`} onClick={() =>
                  rakho(sab.filter((x) => x.id !== k.id))}>x</button></>
            )}
          </li>
        ))}
      </ul>
      <Patti sab={dikhe} />
    </>
  );
}
```
```shot 440
type input[name=kya] | Samosa
type input[name=rs] | 40
click form button
type input[name=kya] | Bus
type input[name=rs] | 25
js document.querySelector("select").value = "safar"; undefined
click form button
shot Do kharche
type input[name=rs] | 0
click form button
shot Galat roka
open /
click button:nth-of-type(3)
shot Page dobara khola, sirf safar
```
