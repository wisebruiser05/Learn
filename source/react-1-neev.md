# Is book ko kaise padhein

- **Pehle:** JavaScript + TypeScript book. Next.js wale hisse se pehle Node book achhi rahegi.
- Part 1-3 = **React**. Part 4-5 = **Next.js** (React ka poora ghar). Part 6 = **asli project**: bada data, form, design, test, aur live ke baad.
- Har tasveer sach mein chale hue app ki hai (React 19, Next.js 16).

**Setup (React):**

```sh norun
npm create vite@latest meri-app -- --template react-ts
cd meri-app && npm install && npm run dev
```

Hamare example `src/App.tsx` mein daalo. Har example bas `App` function deta hai.

## Study Plan: tick lagate jao

{{TICKS}}

# Part 1: React ki Neev

## 1. React kya hai, JSX

### Kahani
Pehle tum painter the: "yahan laal karo, wahan mitao" (DOM book yaad hai?). Ab tum **architect** ho: "ghar aisa dikhe". React naya naksha purane se milata hai aur **sirf badli hui eent** badalta hai.

### Matlab kya hai
- **Component** = function jo screen ka tukda lautata hai. Naam **bade akshar** se.
- **JSX** = JS ke andar HTML jaisa. `{ }` = yahan JS chalegi.
- `class` nahi `className`, `for` nahi `htmlFor`. Har tag band karo: `<br />`.
- Ek hi cheez lautao. Do hain to `<>...</>` mein lapeto.

### Code
```tsx
const naam = "Riya";
const phal = ["aam", "kela"];

function Namaste() {
  return <h2>Namaste {naam}!</h2>;
}

export default function App() {
  return (
    <>
      <Namaste />
      <p style={{ color: "teal" }}>2 + 3 = {2 + 3}</p>
      <p>Phal: {phal.join(", ")}</p>
      <button disabled={phal.length < 5}>Khareedo</button>
    </>
  );
}
```

```shot
shot Pehla React app
```

### Line by line
- `<Namaste />` = apna banaya tag.
- `style={{ }}`: bahar wala `{}` = JS, andar wala = object.
- `disabled={...}` mein sach/jhooth seedha.

### Galti mat karna
`<namaste />` (chhota akshar) likha to React ise HTML tag samjhega, tumhara function nahi chalega. Aur `{ }` mein `if` nahi chalta, sirf woh cheez jo **value** de.

### Yaad rakho
Naksha batao, painting React karega.

### Practice
Q1.1 Apna card: naam, umar, pasandeeda khana.
Q1.2 Aaj ka din dikhao (`Date`), ravivaar ho to "Chhutti!".
Q1.3 JSX ko React asal mein kya bana deta hai?
Q1.4 `<h1>Hi</h1><p>x</p>` seedha return karne par error kyun?

## 2. Components aur Props

### Kahani
**Biscuit ka saancha.** Saancha ek, par aata, chocolate, elaichi alag daalo to alag biscuit. Saancha = component. Jo daala = **props**.

### Matlab kya hai
- Props = component ko di gayi cheezein. `<Card naam="Riya" />`.
- Props **sirf padhne** ke liye. Badalna mana.
- `children` = tag ke beech jo likha.
- Upar se neeche jaate hain: maa → bachcha.

### Code
```tsx
type CardProps = {
  naam: string;
  marks: number;
  rang?: string;
  children?: React.ReactNode;
};

function Card({ naam, marks, rang = "#e0f2fe", children }: CardProps) {
  return (
    <div style={{ background: rang, padding: 10, borderRadius: 8, margin: 6 }}>
      <b>{naam}</b>: {marks}
      {children}
    </div>
  );
}

export default function App() {
  return (
    <>
      <Card naam="Riya" marks={92}>
        <div>Shabaash!</div>
      </Card>
      <Card naam="Om" marks={71} rang="#fef3c7" />
    </>
  );
}
```

```shot
shot Ek saancha, do card
```

```tsx fail
function Card({ naam }: { naam: string }) { return <b>{naam}</b>; }
const x = <Card naam={5} />;
```

### Line by line
- `marks={92}` number hai isliye `{}`. Text ke liye `"..."`.
- `rang = "..."` = na do to yeh.
- TypeScript galat prop turant pakadta hai.

### Galti mat karna
Component ke **andar** doosra component mat banao (function ke andar function). Har baar naya banega aur uske andar ka sab (type kiya text bhi) ud jayega. Bahar banao.

### Yaad rakho
Saancha ek, props alag. Props ko chhedo mat.

### Practice
Q2.1 `Button` component: `rang` aur `children`.
Q2.2 `Avatar`: naam ka pehla akshar gole mein.
Q2.3 `Dabba` component jo `title` aur `children` le.
Q2.4 HTML button ke saare props apne `Button` mein kaise? (`React.ComponentProps`)
Q2.5 Children ya props: kab kya?

## 3. State: component ki yaad

### Kahani
Component ko bhoolne ki bimaari hai, har baar naya chalta hai. **State** = uski diary. Diary mein likho, React component ko phir chalata hai aur nayi screen.

### Matlab kya hai
- `const [ginti, setGinti] = useState(0)`: abhi ki value, badalne ka tareeka, shuruaat.
- `set...` → **re-render** (function dobara chala).
- State us render ki **photo** hai. `set` ke turant baad purani value hi dikhegi.
- Pichhli par nirbhar? `setGinti((g) => g + 1)`.
- `use...` wale functions = **hooks**. Sirf component ke upar, `if`/loop ke andar nahi.

### Code
```tsx
import { useState } from "react";

function Ginti({ naam }: { naam: string }) {
  const [n, setN] = useState(0);
  function teen() {
    setN((x) => x + 1);
    setN((x) => x + 1);
    setN((x) => x + 1);
    console.log(`${naam}: photo mein abhi bhi`, n);
  }
  return (
    <p>
      {naam}: <b>{n}</b> <button onClick={() => setN(n + 1)}>+1</button>
      <button onClick={teen}>+3</button>
    </p>
  );
}

export default function App() {
  return (
    <>
      <Ginti naam="Chai" />
      <Ginti naam="Samosa" />
    </>
  );
}
```

```shot
shot Shuru mein
click p:nth-child(1) button:nth-of-type(1)
click p:nth-child(2) button:nth-of-type(2)
shot Har ek ki apni diary
```

### Line by line
- Do `Ginti`, do alag diary.
- Console ne 0 dikhaya, screen par 3: photo purani thi.
- `onClick={teen}` = function do. `teen()` likha to turant chal jayega!

### Galti mat karna
`let n = 0; n++` se screen nahi badlegi, React ko pata hi nahi chala. Aur jo cheez doosri state se nikal sakti hai use state mat banao: `const kul = a + b` kaafi hai.

### Yaad rakho
State = diary. Set karo, screen khud badlegi.

### Practice
Q3.1 Light switch: ON/OFF, peeche ka rang badle.
Q3.2 +/- button, 0 se neeche na jaye.
Q3.3 `setN(n + 1)` teen baar likho: kitna badhega, kyun?
Q3.4 Dice button: 1-6. Pichhle 5 dikhao.
Q3.5 Rang chunne wale 3 button, chuna hua mota.
Q3.6 `useState(bhaari())` aur `useState(() => bhaari())` ka farak.

## 4. List aur Shart

### Kahani
Class mein attendance: har bachche ka **roll number**. Bachche jagah badlein tab bhi teacher pehchaan le. React mein roll number = **key**.

### Matlab kya hai
- List: `{sab.map((x) => <li key={x.id}>...</li>)}`.
- Shart: `{ok && <p/>}`, `{ok ? <A/> : <B/>}`, ya upar hi `if (...) return ...`.
- `key` bhai-behno mein alag aur **tika hua** ho (database ki id).

### Code
```tsx
import { useState } from "react";

const SAAMAN = [
  { id: 1, naam: "Pen", rs: 10, hai: true },
  { id: 2, naam: "Bag", rs: 500, hai: false },
  { id: 3, naam: "Copy", rs: 40, hai: true },
];

export default function App() {
  const [sirfHai, setSirfHai] = useState(false);
  const dikhao = SAAMAN.filter((s) => !sirfHai || s.hai)
    .toSorted((a, b) => a.rs - b.rs);
  return (
    <>
      <label>
        <input type="checkbox" checked={sirfHai}
          onChange={(e) => setSirfHai(e.target.checked)} /> Sirf jo hai
      </label>
      <ul>
        {dikhao.map((s) => (
          <li key={s.id}>
            {s.naam}: {s.rs} {!s.hai && <i>(khatam)</i>}
          </li>
        ))}
      </ul>
      <p>{dikhao.length} cheezein</p>
    </>
  );
}
```

```shot
shot Sab
click input
shot Filter ke baad
```

### Line by line
- `dikhao` state nahi hai. Har render par nikaal liya.
- `toSorted` nayi list deta hai. `sort` asli ko badal deta!

### Galti mat karna
- `key={index}`: beech se hataya to galat row ka text galat jagah.
- `{list.length && <p/>}`: khaali ho to screen par **0** chhapega. `list.length > 0 &&` likho.

### Yaad rakho
map + key. Key = id.

### Practice
Q4.1 Bachchon ki list, 40 se kam laal.
Q4.2 Khaali list par "Kuch nahi mila".
Q4.3 Search box se filter.
Q4.4 Category ke hisaab se group karke dikhao.
Q4.5 Index key wali gadbad khud dikhao: input ke saath list, upar se ek hatao.

## 5. Forms

### Kahani
Bank ka form: clerk har akshar likhte waqt dekh raha hai (**controlled**), ya poora bhar kar ek baar de do (**uncontrolled**). Dono chalte hain.

### Matlab kya hai
- **Controlled**: `value={x}` + `onChange`. Turant jaanch, live dikhana.
- **Uncontrolled**: `<form action={fn}>` aur `FormData`. Saral form ke liye kam code.
- `onSubmit` lo to `e.preventDefault()`. `action` mein zaroorat nahi.
- `label` zaroor (`htmlFor` + `id`).

### Code
```tsx
import { useState } from "react";

export default function App() {
  const [naam, setNaam] = useState("");
  const [order, setOrder] = useState<string[]>([]);
  const galti = naam.length > 0 && naam.length < 3 ? "Kam se kam 3 akshar" : "";

  function bhejo(data: FormData) {
    const kya = data.getAll("kya").join(" + ") || "kuch nahi";
    setOrder([...order, `${naam}: ${kya}, ${data.get("size")}`]);
    setNaam("");
  }
  return (
    <form action={bhejo}>
      <label htmlFor="n">Naam </label>
      <input id="n" value={naam} onChange={(e) => setNaam(e.target.value)} />
      {galti && <span style={{ color: "crimson" }}> {galti}</span>}
      <div>
        <label><input type="checkbox" name="kya" value="chai" /> Chai</label>
        <label>
          <input type="checkbox" name="kya" value="samosa" /> Samosa
        </label>
      </div>
      <select name="size" aria-label="Size">
        <option>chhota</option>
        <option>bada</option>
      </select>
      <button disabled={naam.length < 3}>Order</button>
      <ol>{order.map((o, i) => <li key={i}>{o}</li>)}</ol>
    </form>
  );
}
```

```shot
type #n | Ri
shot Turant jaanch
type #n | Riya
click input[value=chai]
click input[value=samosa]
click form > button
shot Order gaya
```

### Line by line
- `naam` controlled: likhte hi galti dikhi, button band.
- Baaki `FormData` se. `action` ke baad React unhe khud khaali karta hai.
- Yahan `key={i}` theek: list sirf ant mein badhti hai, kram nahi badalta.

### Galti mat karna
`value={x}` bina `onChange` = input jam! `useState()` khaali chhoda (undefined) aur baad mein text diya to React chillata hai. `useState("")` se shuru.

### Yaad rakho
Live chahiye: controlled. Bas bhejna hai: FormData.

### Practice
Q5.1 Login form: email mein `@`, password 8+, tabhi button.
Q5.2 Textarea ke neeche "12/100" ginti, 90 ke baad laal.
Q5.3 Radio se size, select se rang, neeche live vaakya.
Q5.4 Ek hi `useState` object se 3 field.
Q5.5 Password dikhao/chhupao button.

## 6. State kahan rakhein, kaise badlein

### Kahani
Do bhai alag kamre mein, TV ka remote ek. Remote kahan? **Maa ke paas** (dono ki pass wali badi). State ko **upar uthao** (lifting state up).

### Matlab kya hai
- Do bachchon ko ek hi state chahiye → sabse paas wali **maa** mein rakho. Value neeche do, badalne wala function bhi neeche do.
- State ka object/array **seedha mat badlo**. Naya banao: `[...a, x]`, `a.filter`, `a.map`, `{ ...o, x }`.
- `key` badlo = component bilkul naya (state saaf).

### Code
```tsx
import { useState } from "react";

type Kaam = { id: number; text: string; hua: boolean };

function Likho({ onAdd }: { onAdd: (text: string) => void }) {
  return (
    <form action={(d) => onAdd(String(d.get("t")))}>
      <input name="t" placeholder="Naya kaam" required /> <button>Jodo</button>
    </form>
  );
}
function List({ kaam, onToggle, onHatao }: {
  kaam: Kaam[]; onToggle: (id: number) => void; onHatao: (id: number) => void;
}) {
  return (
    <ul>
      {kaam.map((k) => (
        <li key={k.id}>
          <label style={{ textDecoration: k.hua ? "line-through" : "" }}>
            <input type="checkbox" checked={k.hua}
              onChange={() => onToggle(k.id)} /> {k.text}
          </label>
          <button onClick={() => onHatao(k.id)} aria-label={`Hatao ${k.text}`}>
            x
          </button>
        </li>
      ))}
    </ul>
  );
}
export default function App() {
  const [kaam, setKaam] = useState<Kaam[]>([]);
  return (
    <>
      <Likho onAdd={(text) =>
        setKaam([...kaam, { id: Date.now(), text, hua: false }])} />
      <List kaam={kaam}
        onToggle={(id) => setKaam(kaam.map((k) =>
          k.id === id ? { ...k, hua: !k.hua } : k))}
        onHatao={(id) => setKaam(kaam.filter((k) => k.id !== id))} />
      <p>Baaki: {kaam.filter((k) => !k.hua).length}</p>
    </>
  );
}
```

```shot
type input[name=t] | Homework
click form button
type input[name=t] | Khelna
click form button
click li:nth-child(1) input
shot Ek hua, ek baaki
click li:nth-child(1) button
shot Homework hataya
```

### Line by line
- `App` maa hai. `Likho` aur `List` ek doosre ko jaante bhi nahi.
- `onAdd`, `onToggle` = "maa, yeh hua". Badalti maa hai.

### Galti mat karna
`kaam.push(x); setKaam(kaam)`: wahi purani list hai, React bolega "kuch nahi badla", screen nahi badlegi. Naya banao!

### Yaad rakho
State upar, khabar bhi upar, value neeche. Hamesha nayi copy.

### Practice
Q6.1 Celsius aur Fahrenheit, dono input ek doosre ko badlein.
Q6.2 Andar ka object badlo: `{ naam, pata: { sheher } }`.
Q6.3 Accordion: ek waqt mein ek hi khula.
Q6.4 "Naya game" button jo `key` badal kar sab saaf kare.
Q6.5 Cart: + / - aur kul. Kul state mein kyun nahi?
Q6.6 Kaam ko upar-neeche karne wale button.

## Revision Test 1

R1.1 Re-render kab hota hai?
R1.2 Props aur state ka farak.
R1.3 `{0 && <p/>}` kya dikhata hai?
R1.4 `onClick={hatao(id)}` mein galti?
R1.5 State ke teen niyam: naya banao, upar uthao, aur?
R1.6 `key` ka kaam apne shabdon mein.

## Project 1: Kharcha Diary

**Goal:** Kharcha likho, category se dekho, kul aur bar chart.

**Kaise dikhega:** upar form (kya, kitna, category), beech mein filter, list, neeche har category ki rangeen patti aur kul.

**Niyam:**

- 0 ya khaali kharcha na jude.
- Kul aur patti **state mein nahi**, nikaalo.
- 4+ components, state ek jagah.
- `localStorage` mein bache (safe padhna, toota data ho to khaali).

**Steps:**

1. Types aur nakli data se list. 2. Form.
3. Filter. 4. Patti: chaudai % mein. 5. localStorage.

**Extra challenge:** Kharcha badalne (edit) ka tareeka.
