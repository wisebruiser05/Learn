# Part 6: Asli Project

## 31. Server state: TanStack Query

### Kahani
Class ke notice board par chhutti ki list lagi hai. Asli list principal ke daftar mein hai, board par sirf **copy**. Subah wali copy dopahar mein purani ho sakti hai. Ek samajhdaar monitor kya karta hai? Bachche ko turant board dikhata hai, aur saath hi daftar se nayi list le aata hai. **TanStack Query** wahi monitor hai.

### Matlab kya hai
- **Server state** = data jiska asli maalik server hai: orders, users, stock. Tumhare paas uski copy hai.
- **Client state** = jiska maalik browser hai: modal khula hai, theme kaunsi (Chapter 32).
- **Query** = padhna. **Mutation** = badalna.
- **Query key** = copy ka naam, ek array: `["saaman", { panna: 1 }]`. Jo cheez jawab badalti hai, sab key mein.
- **staleTime** = itni der copy taazi maano. Default `0`: turant baasi, yaani dikhao zaroor par mauka milte hi naya bhi lao.
- **gcTime** = koi use nahi kar raha to kitni der baad phenko (default 5 minute).
- **invalidate** = "yeh copy baasi hui, dobara lao".
- **Optimistic update** = server ke haan se pehle dikha do, mana kare to wapas (Chapter 13).
- **Infinite list** = "aur dikhao" wali list, panna-panna judti hai.

Chapter 12 mein humne loading, error, race sab haath se likha tha. Yahan library karti hai: cache, dobara koshish (3 baar), do component ka ek hi request.

### Code
`npm i @tanstack/react-query`. Pehle ek nakli server, jo order 3 par jaan-boojh kar mana karta hai:

```js file=server.mjs
const sab = Array.from({ length: 7 }, (_, i) => ({
  id: i + 1, naam: `Order ${i + 1}`, bheja: false }));
const ruko = (ms) => new Promise((ok) => setTimeout(ok, ms));

export default async function (req, res) {
  const u = new URL(req.url, "http://x");
  if (!u.pathname.startsWith("/api/orders")) return false;
  await ruko(150);
  const bolo = (code, d) => {
    res.writeHead(code, { "content-type": "application/json" });
    res.end(JSON.stringify(d));
    return true;
  };
  const id = Number(u.pathname.split("/")[3]);
  if (req.method === "POST") {
    if (id === 3) return bolo(409, { error: "Order 3 cancel ho chuka" });
    sab[id - 1].bheja = true;
    return bolo(200, sab[id - 1]);
  }
  const se = Number(u.searchParams.get("se") ?? 0);
  const rows = sab.slice(se, se + 3);
  return bolo(200, { rows, agla: se + 3 < sab.length ? se + 3 : null });
}
```

```ts file=api.ts
import { queryOptions } from "@tanstack/react-query";

export type Order = { id: number; naam: string; bheja: boolean };
export type Panna = { rows: Order[]; agla: number | null };

async function lao<T>(url: string, init?: RequestInit): Promise<T> {
  const r = await fetch(url, init);
  const d = await r.json();
  if (!r.ok) throw new Error(d.error ?? `Error ${r.status}`);
  return d;                       // asli app mein yahan Zod se jaancho
}
export const panna = (se: number, signal?: AbortSignal) => {
  console.log("server se laya: se =", se);
  return lao<Panna>(`/api/orders?se=${se}`, { signal });
};
export const bhejo = (id: number) =>
  lao<Order>(`/api/orders/${id}`, { method: "POST" });

/** Key aur function ek hi jagah: likhne mein galti nahi hogi. */
export const pannaQuery = (se: number) => queryOptions({
  queryKey: ["orders", { se }],
  queryFn: ({ signal }) => panna(se, signal),
  staleTime: 30_000,
});
```

Do component, ek hi key. Panna badlo, phir wapas aao:

```tsx
import { keepPreviousData, QueryClient, QueryClientProvider,
         useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { pannaQuery } from "./api";

const client = new QueryClient();          // component ke bahar!

function Ginti({ se }: { se: number }) {
  const { data } = useQuery(pannaQuery(se));
  return <small>{data ? `${data.rows.length} order` : "..."}</small>;
}
function List() {
  const [se, setSe] = useState(0);
  const q = useQuery({ ...pannaQuery(se),
                       placeholderData: keepPreviousData });
  if (q.isPending) return <p>Aa raha hai...</p>;
  if (q.isError) return <p role="alert">{q.error.message}</p>;
  return (
    <div style={{ opacity: q.isPlaceholderData ? 0.4 : 1 }}>
      <Ginti se={se} />
      <ul>{q.data.rows.map((o) => <li key={o.id}>{o.naam}</li>)}</ul>
      <button disabled={se === 0} onClick={() => setSe(se - 3)}>Pichhla</button>
      <button disabled={q.data.agla === null}
        onClick={() => setSe(se + 3)}>Agla</button>
    </div>
  );
}
export default function App() {
  return <QueryClientProvider client={client}><List /></QueryClientProvider>;
}
```

```shot
wait 300
shot Pehla panna
click button:nth-of-type(2)
wait 300
shot Doosra panna
click button:nth-of-type(1)
wait 300
shot Wapas: server ko nahi poocha
```

Ab **mutation**, optimistic update ke saath. Order 2 chalega, Order 3 ko server mana karega:

```tsx
import { QueryClient, QueryClientProvider, useMutation,
         useQuery } from "@tanstack/react-query";
import { bhejo, pannaQuery, type Panna } from "./api";

const client = new QueryClient();
const { queryKey } = pannaQuery(0);

function List() {
  const { data } = useQuery(pannaQuery(0));
  const m = useMutation({
    mutationFn: bhejo,
    onMutate: async (id, ctx) => {
      await ctx.client.cancelQueries({ queryKey });     // 1. beech ka roko
      const pehle = ctx.client.getQueryData(queryKey);  // 2. photo lo
      ctx.client.setQueryData(queryKey, (d: Panna | undefined) => d && {
        ...d, rows: d.rows.map((o) =>
          o.id === id ? { ...o, bheja: true } : o) });  // 3. turant dikhao
      return { pehle };
    },
    onError: (_e, _id, r, ctx) =>
      ctx.client.setQueryData(queryKey, r?.pehle),      // 4. wapas
    onSettled: (_d, _e, _id, _r, ctx) =>
      ctx.client.invalidateQueries({ queryKey: ["orders"] }), // 5. sach lao
  });
  return (
    <>
      <ul>
        {data?.rows.map((o) => (
          <li key={o.id}>{o.naam} {o.bheja ? "(gaya)" : (
            <button onClick={() => m.mutate(o.id)}>Bhejo</button>)}</li>
        ))}
      </ul>
      {m.isError && <p role="alert">{m.error.message}</p>}
    </>
  );
}
export default function App() {
  return <QueryClientProvider client={client}><List /></QueryClientProvider>;
}
```

```shot
wait 300
js const li = (n) => document.querySelectorAll("li")[n].innerText; window.li = li; document.querySelectorAll("li button")[1].click(); new Promise((ok) => setTimeout(() => ok("50 ms baad: " + li(1)), 50))
wait 500
js document.querySelectorAll("li button")[1].click(); new Promise((ok) => setTimeout(() => ok("50 ms baad: " + li(2)), 50))
wait 500
js "server ke jawab ke baad: " + li(2)
shot Order 2 gaya, Order 3 wapas
```

**Infinite list**:

```tsx
import { QueryClient, QueryClientProvider,
         useInfiniteQuery } from "@tanstack/react-query";
import { panna } from "./api";

const client = new QueryClient();

function List() {
  const q = useInfiniteQuery({
    queryKey: ["orders", "sab"],
    queryFn: ({ pageParam, signal }) => panna(pageParam, signal),
    initialPageParam: 0,
    getNextPageParam: (aakhri) => aakhri.agla,      // null = khatam
  });
  return (
    <>
      <p>{q.data?.pages.flatMap((p) => p.rows)
        .map((o) => o.id).join(", ")}</p>
      <button disabled={!q.hasNextPage || q.isFetchingNextPage}
        onClick={() => q.fetchNextPage()}>
        {q.hasNextPage ? "Aur dikhao" : "Bas, khatam"}
      </button>
    </>
  );
}
export default function App() {
  return <QueryClientProvider client={client}><List /></QueryClientProvider>;
}
```

```shot
wait 300
click button
wait 300
shot Do panne jude
click button
wait 300
shot Khatam
```

### Line by line
- Console mein `se = 0` **ek** baar aaya, jabki `List` aur `Ginti` dono ne maanga. Key ek, request ek.
- Panna 2 se wapas panna 1: console mein nayi line nahi. Copy 30 second tak taazi maani gayi (`staleTime: 30_000`).
- `keepPreviousData` = naya panna aane tak purana halka sa dikhta rahe, "aa raha hai" ka jhatka nahi.
- `isPending` = abhi tak data hai hi nahi. `isFetching` = peeche kuch aa raha hai, data ho ya na ho.
- `signal` = panna jaldi-jaldi badla to purani request Query khud radd karegi.
- Mutation: server 150 ms leta hai, par 50 ms par hi "(gaya)" dikh gaya. Order 3 bhi pehle "(gaya)" dikha, phir server ke mana karte hi button wapas aaya aur wajah dikhi.
- Paanch kadam yaad rakho: roko, photo, dikhao, galti par wapas, aakhir mein sach lao.
- `invalidateQueries({ queryKey: ["orders"] })` us shabd se shuru hone wali **saari** keys ko baasi karta hai: har panna, har filter.
- `getNextPageParam` ne `null` diya to `hasNextPage` jhooth, button band.

**Query ya Server Component?** Next.js mein dono hain:

| Sawaal | Lo |
|---|---|
| page khulte hi data, phir kam badalta hai | Server Component |
| SEO chahiye | Server Component |
| user filter ghumata hai, panna badalta hai, wapas aata hai | Query |
| har 10 second mein taaza (`refetchInterval`) | Query |
| Vite wala app, server alag (FastAPI, Spring) | Query |

Dono milana ho: server par `queryClient.query(...)` se laao, `dehydrate` se baandho, aur client ko `<HydrationBoundary>` se do. (Purane lekhon mein `prefetchQuery` milega, woh ab hatne wala hai.) Tab pehli screen server se aati hai aur baad ka kaam Query karta hai.

### Galti mat karna
- `queryKey: ["orders"]` par `queryFn` mein `panna` use kiya, key mein nahi daala. Panna 2 dabao, panna 1 ka data dikhega. Iske liye ESLint plugin hai: `@tanstack/eslint-plugin-query`.
- Query ka data `useState` mein copy mat karo. Do sach ho jayenge, ek purana.
- `fetch` 404 par error nahi phenkta. `queryFn` khud `throw` na kare to Query ise safal maanega.
- Next.js mein `QueryClient` ko server par module ke upar mat banao. Ek user ka cache doosre ko mil sakta hai. Har request ka naya.
- Default 3 retry ke kaaran error dikhne mein kai second lagte hain. 404 aur 401 par retry bekaar hai: `retry: (n, e) => ...` se tay karo. Test mein `retry: false`.

### Yaad rakho
Server ka data udhaar ka hai. Key mein poora sawaal, badla to invalidate.

### Practice
Q31.1 In mein server state kaunsi, client state kaunsi: cart (login ke saath), dark mode, search box ka text, notification ki ginti, form ka adhoora text?
Q31.2 Retry ka niyam likho: 4xx par kabhi nahi, baaki par 2 baar. Vitest se jaancho.
Q31.3 Optimistic update ka saral roop: cache mat chhedo, `variables` se list ke neeche halka sa naya item dikhao.
Q31.4 Order ki detail page: list mein jo pehle se hai use turant dikhao, phir poora laao. Kaunsa option?
Q31.5 `staleTime` kitna rakhoge: stock ka number, desh ki list, chat, apna profile? Wajah do.

## 32. Client state: Zustand

### Kahani
Hostel mein ek **common almari** hai. Riya usme badminton ka racket rakhti hai, Om wahin se uthata hai. Racket lene ke liye poore hostel ko jagana nahi padta. Sirf jise racket chahiye woh dekhta hai. Context mein ek cheez badli to sab jaag jaate hain. **Zustand** mein sirf woh jaagta hai jiski cheez badli.

### Matlab kya hai
- **Store** = component ke bahar rakhi state + use badalne wale functions.
- **Selector** = store se sirf apne kaam ka tukda lo: `useCart((s) => s.kitne)`. Wahi badle tabhi re-render.
- **persist** = store ko `localStorage` mein rakhne wala middleware (beech ka jodidaar).
- **Derived** = jo nikal sakta hai use rakho mat: `kul` state nahi hai.

| | Kab |
|---|---|
| `useState` | ek component, ya maa-bachche |
| **Context** | kam badalne wali cheez: theme, bhasha, user |
| **Zustand** | kai door ke component, baar-baar badle: cart, player, editor |
| **Redux Toolkit** | badi team, sakht dhaancha, har badlaav ki history (DevTools), pehle se Redux hai |
| **URL** | filter, panna, tab: jo share ya refresh par bachna chahiye |
| TanStack Query | server ka data |

### Code
`npm i zustand`. Cart ka store, alag file mein. Isme React ka kuch nahi:

```ts file=cart.ts
import { create } from "zustand";
import { createJSONStorage, persist } from "zustand/middleware";

export type Cheez = { id: number; naam: string; paise: number };
type Cart = {
  items: Record<number, Cheez & { kitne: number }>;
  khula: boolean;
  jodo: (c: Cheez) => void;
  ghatao: (id: number) => void;
  kholo: (haan: boolean) => void;
};

export const useCart = create<Cart>()(
  persist(
    (set) => ({
      items: {},
      khula: false,
      jodo: (c) => set((s) => ({ items: { ...s.items,
        [c.id]: { ...c, kitne: (s.items[c.id]?.kitne ?? 0) + 1 } } })),
      ghatao: (id) => set((s) => {
        const { [id]: ek, ...baaki } = s.items;
        if (!ek) return s;
        return { items: ek.kitne > 1
          ? { ...s.items, [id]: { ...ek, kitne: ek.kitne - 1 } } : baaki };
      }),
      kholo: (khula) => set({ khula }),
    }),
    {
      name: "cart",
      version: 1,                         // shakl badli to badhao
      storage: createJSONStorage(() => localStorage),
      partialize: (s) => ({ items: s.items }),   // `khula` mat bachao
    },
  ),
);

export const kul = (s: Cart) =>
  Object.values(s.items).reduce((a, i) => a + i.paise * i.kitne, 0);
export const ginti = (s: Cart) =>
  Object.values(s.items).reduce((a, i) => a + i.kitne, 0);
```

```tsx
import { memo } from "react";
import { useShallow } from "zustand/react/shallow";
import { ginti, kul, useCart } from "./cart";

const SAAMAN = [{ id: 1, naam: "Pen", paise: 1000 },
                { id: 2, naam: "Bag", paise: 50000 }];

const Upar = memo(function Upar() {
  console.log("Upar bana");
  return <b>Cart: {useCart(ginti)}</b>;
});
const Khula = memo(function Khula() {
  console.log("Khula bana");
  const khula = useCart((s) => s.khula);
  const kholo = useCart((s) => s.kholo);
  return <button onClick={() => kholo(!khula)}>
    {khula ? "Band karo" : "Cart kholo"}</button>;
});
const Naam = memo(function Naam() {
  const naam = useCart(useShallow((s) =>
    Object.values(s.items).map((i) => i.naam)));
  return <p>{naam.join(", ") || "khaali"}</p>;
});
export default function App() {
  const jodo = useCart((s) => s.jodo);
  return (
    <>
      <Upar /> <Khula /> <Naam />
      {SAAMAN.map((c) => (
        <button key={c.id} onClick={() => jodo(c)}>+ {c.naam}</button>))}
      <Kul />
    </>
  );
}
function Kul() { return <p>Kul: {useCart(kul) / 100} rupaye</p>; }
```

```shot
click =+ Pen
click =+ Bag
click =Cart kholo
shot Do cheezein, cart khula
js localStorage.getItem("cart")
open /
shot Refresh: cart bacha, khula nahi
```

Store ka test bina React ke:

```ts file=cart.test.ts
import { beforeEach, expect, test } from "vitest";
import { ginti, kul, useCart } from "./cart";

const pen = { id: 1, naam: "Pen", paise: 1000 };
beforeEach(() => useCart.setState(useCart.getInitialState(), true));

test("do baar joda, ek baar ghataya", () => {
  const { jodo, ghatao } = useCart.getState();
  jodo(pen); jodo(pen); ghatao(1);
  expect(ginti(useCart.getState())).toBe(1);
  expect(kul(useCart.getState())).toBe(1000);
});
test("aakhri ghataya to cheez hi gayab", () => {
  const { jodo, ghatao } = useCart.getState();
  jodo(pen); ghatao(1); ghatao(1);
  expect(useCart.getState().items).toEqual({});
});
```

```ts file=vitest.config.ts
import { defineConfig } from "vitest/config";
export default defineConfig({
  test: { environment: "jsdom",
          environmentOptions: { jsdom: { url: "http://localhost" } } } });
```

```sh
npx vitest run --reporter=verbose 2>&1 | grep -E "✓|✗|×|Tests"
```

**URL bhi state hai.** Filter store mein rakha to link share nahi hoga aur Back button nahi chalega:

```tsx
import { BrowserRouter, useSearchParams } from "react-router";

const RANG = ["sab", "naya", "gaya"];

function Filter() {
  const [sp, setSp] = useSearchParams();
  const mila = sp.get("haal") ?? "sab";
  const haal = RANG.includes(mila) ? mila : "sab";   // URL user ka hai
  return (
    <>
      {RANG.map((r) => (
        <button key={r} aria-pressed={r === haal}
          onClick={() => setSp(r === "sab" ? {} : { haal: r })}>{r}</button>
      ))}
      <p>Dikha rahe: {haal}</p>
    </>
  );
}
export default function App() {
  return <BrowserRouter><Filter /></BrowserRouter>;
}
```

```shot
click =naya
js location.search
shot Link share karo
js history.back(); new Promise((ok) => setTimeout(() => ok("Back ke baad: " + document.querySelector("p").innerText), 100))
open /?haal=hack
shot Galat value par sab
```

### Line by line
- Console padho: Pen aur Bag jodne par sirf `Upar` bana, `Khula` nahi. Cart khola to sirf `Khula` bana. Har component apne tukde par hi jaagta hai.
- `create<Cart>()(...)`: do bracket ajeeb hain, par TypeScript aur middleware ko isi tarah chahiye.
- `useShallow` = nayi array bani par andar ki cheezein wahi hain to mat jaago.
- `partialize`: refresh ke baad cart bacha, par `khula` nahi. localStorage ki line mein `khula` hai hi nahi.
- `version: 1` aur `migrate`: kal shakl badli to purane user ka data toote nahi.
- `useCart.getState()` se store ko component ke bahar, jaise test mein, chalaya. `getInitialState()` se har test saaf shuruaat karta hai.
- URL wala filter: `?haal=naya` share ho sakta hai, Back button chala. `?haal=hack` aaya to `sab` maana, kyunki URL mein koi kuch bhi likh sakta hai.

### Galti mat karna
- `const s = useCart()` (bina selector) = store mein kuch bhi badle, yeh component phir banega. Hamesha selector.
- Selector har baar **nayi** array ya object banaye to React anant chakkar mein phans sakta hai. `useShallow` lagao, ya do alag selector.
- Server se aaya data Zustand mein copy mat karo. Query ka kaam Query ko.
- Next.js mein store file ke upar bana = server par sab users ka **ek hi** store. Wahan har request ka store banao (`createStore` + Context), ya store sirf client component mein use karo aur usme user ka data server par mat bharo.
- `persist` wale page par server HTML mein cart khaali hota hai aur browser mein bhara. Hydration mismatch se bachne ke liye ginti client par aane ke baad dikhao.
- `localStorage` mein token ya private data nahi. Koi bhi script padh sakti hai.

### Yaad rakho
Pehle socho maalik kaun: server, URL, component, ya poori app. Store sabse aakhir mein.

### Practice
Q32.1 Har cheez kahan rakhoge: orders ki list, khuli hui row, theme, search filter, music player ka gaana, form ka text?
Q32.2 Cart mein kupon jodo: `kupon` state, aur `dena` (kitna dena hai) derived. Test likho.
Q32.3 Toast store: `dikhao(text)` kahin se bhi, 2 second baad khud gayab. Nakli ghadi se test.
Q32.4 `persist` ka version 1 se 2: pehle `rs` (rupaye) tha, ab `paise`. `migrate` likho.
Q32.5 Context se Zustand par kab jaoge? Naap kar batao ki zaroorat hai.

## 33. Bade forms: React Hook Form + Zod

### Kahani
Passport ka form yaad karo. Teen panne. Har panne ke ant mein clerk kehta hai "yahan sudhaaro, phir aage". Galat khaane par **ungli rakh kar** batata hai, sirf "form galat hai" nahi kehta. Aur har akshar par tokta bhi nahi. Achha form aisa hi clerk hai.

### Matlab kya hai
- **React Hook Form (RHF)** = form ka munshi. Input ki value DOM mein rehti hai, isliye har akshar par poora form dobara nahi banta.
- **Schema (Zod)** = "sahi data kaisa dikhta hai", ek jagah. Wahi schema server par bhi.
- **Resolver** = RHF aur Zod ke beech ka taar.
- `register("naam")` = is input ko munshi ko saunpo. `formState.errors` = galtiyan.
- **Field array** = badhti-ghatti rows: bill ke items.
- **Multi-step** = ek form, kai panne. Har panne par sirf uske khaane jaancho.
- **Accessibility**: galti screen reader ko bhi sunayi de, focus pehli galti par jaye.

### Code
`npm i react-hook-form zod @hookform/resolvers`. Schema pehle, alag file mein, taaki server bhi use kare:

```ts file=schema.ts
import * as z from "zod";

export const Bill = z.object({
  naam: z.string().trim().min(2, "Naam kam se kam 2 akshar ka"),
  phone: z.string().regex(/^[6-9]\d{9}$/, "10 digit ka mobile number do"),
  items: z.array(z.object({
    cheez: z.string().trim().min(1, "Cheez ka naam likho"),
    kitne: z.coerce.number<string>("Number do").int("Poora number do")
      .min(1, "Kam se kam 1").max(99, "99 se zyada nahi"),
  })).min(1, "Kam se kam ek cheez jodo"),
  gst: z.string().optional(),
  company: z.boolean(),
}).refine((b) => !b.company || !!b.gst?.trim(), {
  path: ["gst"], message: "Company ke liye GST number zaroori" });

export type BillIn = z.input<typeof Bill>;     // form mein (text)
export type BillOut = z.output<typeof Bill>;   // jaanch ke baad (number)
```

Ek chhota `Field`, jo label, input aur galti ko sahi se jodta hai:

```tsx file=Field.tsx
import { useId } from "react";

type Props = React.ComponentProps<"input"> & {
  label: string; galti?: string | undefined };

export function Field({ label, galti, ...input }: Props) {
  const id = useId();
  return (
    <div>
      <label htmlFor={id}>{label} </label>
      <input id={id} aria-invalid={!!galti}
        aria-describedby={galti ? `${id}-e` : undefined} {...input} />
      {galti && (
        <small id={`${id}-e`} role="alert" style={{ color: "#b91c1c" }}>
          {" "}{galti}</small>)}
    </div>
  );
}
```

```tsx
import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useFieldArray, useForm, useWatch } from "react-hook-form";
import { Field } from "./Field";
import { Bill, type BillIn, type BillOut } from "./schema";

const server = async (b: BillOut) =>            // nakli server
  b.phone === "9999999999" ? { phone: "Yeh number pehle se hai" } : null;

export default function App() {
  const [mila, setMila] = useState<BillOut>();
  const { register, control, handleSubmit, setError,
          formState: { errors, isSubmitting } } =
    useForm<BillIn, unknown, BillOut>({
      resolver: zodResolver(Bill),
      defaultValues: { naam: "", phone: "", company: false, gst: "",
                       items: [{ cheez: "", kitne: "1" }] },
    });
  const { fields, append, remove } = useFieldArray({ control,
                                                     name: "items" });
  const company = useWatch({ control, name: "company" });

  const bhejo = handleSubmit(async (b) => {
    const galti = await server(b);
    if (galti) return setError("phone", { message: galti.phone },
                               { shouldFocus: true });
    setMila(b);
  });
  return (
    <form onSubmit={bhejo} noValidate>
      <Field label="Naam" galti={errors.naam?.message}
        autoComplete="name" {...register("naam")} />
      <Field label="Mobile" galti={errors.phone?.message} inputMode="numeric"
        autoComplete="tel" {...register("phone")} />
      {fields.map((f, i) => (
        <fieldset key={f.id}>
          <legend>Cheez {i + 1}</legend>
          <Field label="Kya" galti={errors.items?.[i]?.cheez?.message}
            {...register(`items.${i}.cheez`)} />
          <Field label="Kitne" galti={errors.items?.[i]?.kitne?.message}
            inputMode="numeric" size={4} {...register(`items.${i}.kitne`)} />
          <button type="button" onClick={() => remove(i)}
            aria-label={`Cheez ${i + 1} hatao`}>Hatao</button>
        </fieldset>
      ))}
      {errors.items?.root && <p role="alert">{errors.items.root.message}</p>}
      <button type="button"
        onClick={() => append({ cheez: "", kitne: "1" })}>+ Cheez</button>
      <label><input type="checkbox" {...register("company")} /> Company</label>
      {company && <Field label="GST" galti={errors.gst?.message}
        {...register("gst")} />}
      <button disabled={isSubmitting}>Bill banao</button>
      {mila && <pre role="status">{JSON.stringify(mila, null, 1)}</pre>}
    </form>
  );
}
```

```shot
click =Bill banao
shot Khaali bheja: galtiyan apni jagah
js "focus: " + document.activeElement.name
type input[name=naam] | Riya
type input[name=phone] | 9999999999
type input[name="items.0.cheez"] | Pen
type input[name="items.0.kitne"] | 5
click =Bill banao
shot Server ne mana kiya
type input[name=phone] | 9811111111
click =Bill banao
shot Bill bana
```

**Multi-step**: ek hi form, har panne par sirf us panne ke khaane jaancho:

```tsx
import { zodResolver } from "@hookform/resolvers/zod";
import { useEffect, useRef, useState } from "react";
import { useForm } from "react-hook-form";
import * as z from "zod";
import { Field } from "./Field";

const Schema = z.object({
  naam: z.string().min(2, "Naam likho"),
  sheher: z.string().min(2, "Sheher likho"),
});
type Data = z.infer<typeof Schema>;
const PANNE: { title: string; khaane: (keyof Data)[] }[] = [
  { title: "Tum kaun ho", khaane: ["naam"] },
  { title: "Kahan bhejein", khaane: ["sheher"] },
];

export default function App() {
  const [n, setN] = useState(0);
  const [hua, setHua] = useState("");
  const heading = useRef<HTMLHeadingElement>(null);
  const { register, trigger, handleSubmit, formState: { errors } } =
    useForm<Data>({ resolver: zodResolver(Schema),
                    defaultValues: { naam: "", sheher: "" } });
  const p = PANNE[n]!;
  useEffect(() => { if (n > 0) heading.current?.focus(); }, [n]);

  const aage = async () => {
    if (await trigger(p.khaane, { shouldFocus: true })) setN(n + 1);
  };
  return (
    <form noValidate onSubmit={n < PANNE.length - 1
      ? (e) => { e.preventDefault(); void aage(); }
      : handleSubmit((d) => setHua(`${d.naam}, ${d.sheher}`))}>
      <h3 ref={heading} tabIndex={-1}>
        Kadam {n + 1} / {PANNE.length}: {p.title}</h3>
      {n === 0 && <Field label="Naam" galti={errors.naam?.message}
        {...register("naam")} />}
      {n === 1 && <Field label="Sheher" galti={errors.sheher?.message}
        {...register("sheher")} />}
      {n > 0 && <button type="button" onClick={() => setN(n - 1)}>
        Peeche</button>}
      <button>{n < PANNE.length - 1 ? "Aage" : "Bhejo"}</button>
      {hua && <p role="status">Gaya: {hua}</p>}
    </form>
  );
}
```

```shot
click =Aage
shot Pehla panna roka
type input[name=naam] | Riya
key Enter
wait 100
type input[name=sheher] | Pune
click =Peeche
js "wapas aaye, naam bacha: " + document.querySelector("input").value
click =Aage
wait 100
click =Bhejo
shot Dono panne ka data
```

### Line by line
- Khaali bheja: teeno galtiyan apne-apne khaane ke paas, aur focus khud pehle galat khaane `naam` par gaya.
- `z.input` aur `z.output` alag hain: form mein `kitne` text hai (`"5"`), jaanch ke baad number (`5`). Aakhri tasveer mein `5` bina quotes ke hai.
- `useForm<BillIn, unknown, BillOut>`: andar kya, bahar kya. `handleSubmit` ko pakka jaancha hua `BillOut` milta hai.
- `refine` = do khaanon ka milaan. `path: ["gst"]` se galti sahi khaane par dikhti hai.
- `setError` = server ki galti bhi usi jagah dikhe jahan baaki dikhti hain.
- `aria-invalid` aur `aria-describedby` se screen reader input ke saath galti bhi padhta hai. `useId` har baar alag id deta hai.
- `type="button"` mat bhoolna. Form ke andar bina type ka button submit karta hai!
- Multi-step: `trigger(["naam"])` ne sirf pehla panna jaancha. Input hat gaya tab bhi value RHF ke paas bachi, isliye "Peeche" par `Riya` mila.
- Naya panna khulte hi focus heading par: screen reader ko pata chale ki kahan aaye.

### Galti mat karna
- Browser ki jaanch kaafi nahi hai. Koi bhi seedha API par galat data bhej sakta hai. **Server par wahi schema** dobara chalao.
- `defaultValues` mat bhoolo. `undefined` se shuru hua input baad mein ajeeb harkat karta hai aur `reset()` ko pata nahi kahan lautna hai.
- Field array mein `key={i}` nahi, `key={f.id}`. Warna beech ki row hatane par galat row ka text bachega.
- Poore form par `watch()` lagaya to har akshar par sab dobara banega. Sirf zaroori khaane par `useWatch`.
- Submit button ko "jab tak sab sahi na ho" band mat rakho. User ko pata hi nahi chalta kya galat hai. Dabane do, phir galti dikhao.
- Galti ko sirf laal rang se mat dikhao. Text zaroor.

### Yaad rakho
Schema ek, do jagah jaanch. Galti apne khaane ke paas, focus pehli galti par.

### Practice
Q33.1 "Password" aur "Password dobara": dono same hon. Galti doosre khaane par dikhe.
Q33.2 Form mein kuch badla ho aur user tab band kare to chetavni (`beforeunload`). Kab nahi dikhani?
Q33.3 Wahi `Bill` schema Next.js Server Action mein use karo. Galti `{ khaana: message }` shakl mein lautao.
Q33.4 Field array mein kul kitni cheezein hain, live dikhao. Poora form dobara na bane.
Q33.5 Do input ka form hai. RHF loge ya `useActionState`? Kahan se RHF ka fayda shuru hota hai?

## 34. Design system: Tailwind aur components

### Kahani
School ki uniform socho. Neela rang **ek** tay hai, button ka size ek, jeb ek jagah. Har darzi apni marzi se silta to assembly mela lagti. Design system wahi uniform ki kitaab hai: rang, size, aur silne ka tareeka. Naya bachcha aaye to kitaab dekho, naya mat socho.

### Matlab kya hai
- **Tailwind CSS** = chhoti-chhoti taiyaar classes (**utility**): `p-4` (padding), `flex`, `text-sm`. CSS file mein baar-baar naam sochne ki zaroorat nahi.
- Build ke waqt Tailwind tumhari files padhta hai aur **sirf use hui** classes ki CSS banata hai.
- `md:` = 768px se bade screen par. `hover:`, `focus-visible:`, `disabled:`, `dark:` = us haalat mein.
- **Design token** = rang ya naap ka **kaam wala naam**: `bg-surface`, `text-ink`. Asli rang ek jagah.
- **Variant** = ek hi component ke tay roop: `main`, `halka`, `khatra`.
- **shadcn/ui** = package nahi, component ka **code tumhare project mein copy** hota hai. Upar ki sajawat tumhari, andar ka mushkil hissa (focus, keyboard) ek headless library ka, jo khud koi rang-roop nahi deti (default Base UI, chaho to Radix).
- **Storybook** = har component ki almari: har roop alag, app chalaye bina.

Kaam ki 12 classes:

| Class | Matlab |
|---|---|
| `flex gap-2 items-center` | ek line mein, beech mein jagah, seedh mein |
| `grid grid-cols-1 md:grid-cols-3` | mobile par 1, bade par 3 column |
| `p-4 mt-2` | andar 1rem, upar bahar 0.5rem (1 = 0.25rem) |
| `rounded-lg border` | gol kone, kinara |
| `text-sm font-medium` | chhota, thoda mota text |
| `w-full max-w-md` | poora chauda, par had tak |

### Code
Vite mein: `npm i tailwindcss @tailwindcss/vite`, plugin jodo, aur CSS mein ek line `@import "tailwindcss"`. Yahan hum Tailwind ka apna CLI chala rahe hain. Pehle **tokens**:

```css file=src.css
@import "tailwindcss";

/* dark: tab jab <html data-theme="dark"> ho */
@custom-variant dark (&:where([data-theme=dark], [data-theme=dark] *));

:root {
  --surface: #ffffff; --ink: #1f2937; --kinara: #d1d5db;
  --main: #1d4ed8; --main-ink: #ffffff; --khatra: #b91c1c;
  color-scheme: light;
}
[data-theme=dark] {
  --surface: #111827; --ink: #f3f4f6; --kinara: #374151;
  --main: #93c5fd; --main-ink: #111827; --khatra: #fca5a5;
  color-scheme: dark;
}
@theme inline {
  --color-surface: var(--surface);
  --color-ink: var(--ink);
  --color-kinara: var(--kinara);
  --color-main: var(--main);
  --color-main-ink: var(--main-ink);
  --color-khatra: var(--khatra);
}
```

```html file=index.html
<!doctype html>
<html lang="hi-Latn">
<meta charset="utf-8"><title>Design</title>
<link rel="stylesheet" href="style.css">
<script>
  // React se pehle: warna dark wale user ko safed jhatka lagega
  const t = localStorage.getItem("theme") ??
    (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  document.documentElement.dataset.theme = t;
</script>
<body class="bg-surface text-ink p-4">
<div id="root"></div>
<script type="module" src="app.js"></script>
</body>
</html>
```

Variants ek seedhe object mein:

```tsx file=ui.tsx
const cx = (...c: (string | false | undefined)[]) =>
  c.filter(Boolean).join(" ");

const ROOP = {
  main: "bg-main text-main-ink hover:opacity-90",
  halka: "border border-kinara hover:bg-ink/10",
  khatra: "border border-khatra text-khatra hover:bg-khatra/10",
};
const NAAP = { chhota: "px-2 py-1 text-sm", aam: "px-4 py-2" };

type ButtonProps = React.ComponentProps<"button"> & {
  roop?: keyof typeof ROOP; naap?: keyof typeof NAAP };

export function Button({ roop = "main", naap = "aam", className,
                         type = "button", ...p }: ButtonProps) {
  return <button type={type} {...p} className={cx(
    "rounded-lg font-medium focus-visible:outline-2 outline-offset-2",
    "outline-main disabled:opacity-50 disabled:cursor-not-allowed",
    ROOP[roop], NAAP[naap], className)} />;
}

export function Card({ title, children }: {
  title: string; children: React.ReactNode }) {
  return (
    <section className="rounded-lg border border-kinara p-4">
      <h2 className="text-sm font-medium opacity-80">{title}</h2>
      <div className="mt-2">{children}</div>
    </section>
  );
}
```

```tsx
import { useState } from "react";
import { Button, Card } from "./ui";

export default function App() {
  const [t, setT] = useState(document.documentElement.dataset.theme);
  const badlo = () => {
    const naya = t === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = naya;
    localStorage.setItem("theme", naya);
    setT(naya);
  };
  return (
    <main className="grid gap-3 md:grid-cols-2">
      <Card title="Aaj ki bikri">
        <p className="text-2xl font-bold">57 cup</p>
      </Card>
      <Card title="Kaam">
        <div className="flex flex-wrap gap-2">
          <Button>Bhejo</Button>
          <Button roop="halka">Ruko</Button>
          <Button roop="khatra" naap="chhota">Hatao</Button>
          <Button disabled>Band</Button>
        </div>
      </Card>
      <Button roop="halka" onClick={badlo}>Theme badlo</Button>
    </main>
  );
}
```

```sh
npx tailwindcss -i src.css -o style.css --minify 2> log.txt
grep -c "bg-main" style.css
grep -c "pink" style.css || echo "gulabi kahin use nahi hua"
```

```shot
js document.documentElement.dataset.theme = "light"; localStorage.setItem("theme", "light"); undefined
open /
shot Mobile, light
click =Theme badlo
shot Dark
```

```shot 800
shot Bada screen: do column
```

**Rang padha ja sakta hai?** WCAG ka niyam: chhote text par farak kam se kam 4.5:1. Ise test bana do:

```ts
import { readFileSync } from "node:fs";

const css = readFileSync("src.css", "utf8");
const tokens = (shuru: string) => {
  const b = css.slice(css.indexOf(shuru)).split("}")[0]!;
  return Object.fromEntries([...b.matchAll(/--([\w-]+): (#\w{6})/g)]
    .map((m) => [m[1], m[2]!]));
};
const roshni = (hex: string) => {
  const [r, g, b] = [1, 3, 5].map((i) => {
    const c = parseInt(hex.slice(i, i + 2), 16) / 255;
    return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r! + 0.7152 * g! + 0.0722 * b!;
};
const farak = (a: string, b: string) => {
  const [x, y] = [roshni(a), roshni(b)].sort((p, q) => q - p);
  return (x! + 0.05) / (y! + 0.05);
};
const theme = { light: ":root", dark: "[data-theme=dark] {" };
for (const [naam, shuru] of Object.entries(theme)) {
  const t = tokens(shuru);
  for (const [a, b] of [["ink", "surface"], ["main-ink", "main"],
                        ["khatra", "surface"]]) {
    const f = farak(t[a!]!, t[b!]!);
    console.log(naam, `${a} / ${b}:`, f.toFixed(1), f >= 4.5 ? "ok" : "KAM");
  }
}
```

Storybook ki ek story aisi dikhti hai (is computer par Storybook nahi hai, isliye sirf code):

```tsx norun
// Button.stories.tsx, chalao: npm run storybook
import preview from "../.storybook/preview";
import { Button } from "./ui";

const meta = preview.meta({ component: Button });
export const Main = meta.story({ args: { children: "Bhejo" } });
export const Khatra = meta.story({
  args: { roop: "khatra", children: "Hatao" } });
```

shadcn/ui ko project mein laana: `npx shadcn@latest init`, phir `npx shadcn@latest add button`. Uske baad button ki file **tumhari** hai, jaise chaho badlo.

### Line by line
- `@theme inline` mein `--color-main` likha to `bg-main`, `text-main`, `border-main` classes khud mil gayin.
- Dark mein ek bhi component nahi badla. Sirf `:root` wale rang badle, sab class naam wahi rahe. Token ka yahi fayda.
- CSS mein `bg-main` mila, par `pink` ek bhi baar nahi: jo use nahi hua woh bana hi nahi.
- 420px par ek column, 800px par do: sirf `md:grid-cols-2` se.
- `index.html` ki chhoti script React se pehle chalti hai. Warna page pehle safed, phir kaala chamkega. Badi site par CSP (Content Security Policy) ho to is script ko `nonce` dena padega.
- `{...p}` se `disabled`, `onClick`, `aria-label` sab seedhe asli `<button>` tak. Component bana kar HTML ki taakat mat chheeno.
- `type="button"` default: form mein galti se submit nahi hoga.
- Farak ke chheon number 4.5 se upar. Kal koi token badle aur padhna mushkil ho jaye to test bata dega.
- `Band` button halka hai. WCAG disabled button par 4.5 nahi maangta, par wajah paas mein likhna achha hai.

### Galti mat karna
- Class ka naam jod kar mat banao: `` `bg-${rang}-500` ``. Tailwind files ko text ki tarah padhta hai, code chalata nahi. Woh class milegi hi nahi, aur button safed rahega. Poore naam object mein likho, jaise `ROOP`.
- `className="p-2 p-4"` mein kaun jeeta? HTML ka kram nahi, CSS file ka kram. Bahar se class badalni ho to `tailwind-merge` lo, ya naya variant banao.
- Har jagah `text-blue-700` mat likho. Kal brand ka rang badla to 400 jagah. Token use karo.
- Dark mode mein sirf rang ulte mat karo. Upar wala farak ka test **dono** theme par chalao.
- Ek hi component mein 15 variant ho gaye? Woh do component hain.

### Yaad rakho
Rang ka naam kaam se rakho, roop gine-chune rakho, aur har roop dikha kar jaancho.

### Practice
Q34.1 `Badge` component: roop `naya`, `gaya`, `ruka`. Sirf rang nahi, text se bhi pata chale.
Q34.2 `` `bg-${rang}-500` `` wali galti khud karke dikhao: Tailwind chalao aur CSS mein class dhoondo.
Q34.3 Theme ke teen vikalp: light, dark, system. "system" chunne par computer ki theme badle to app bhi badle.
Q34.4 Tailwind, CSS Modules, ya taiyaar library (MUI jaisi)? Teen project ke liye chuno.
Q34.5 Design system mein `Button` ka padding badalna hai aur 60 jagah use hai. Kaise karoge ki kuch toote nahi?

## 35. i18n, tareekh, paisa

### Kahani
Riya ki dukaan ab Dubai aur Delhi dono mein hai. Delhi mein bill par `1,50,000`, wahan `150,000`. Yahan `5/1` paanch January, America mein first May. Arabic mein to likhna hi daayein se shuru hota hai. Dukaan ek, par board har mohalle ki bhasha mein.

### Matlab kya hai
- **i18n** (internationalization: i, 18 akshar, n) = app ko aisa banana ki bhasha badal sake. **l10n** = sach mein ek bhasha bharna.
- **Locale** = bhasha + jagah: `hi-IN`, `en-IN`, `en-US`, `ar-AE`.
- **`Intl`** = browser aur Node ke andar pehle se: number, paisa, tareekh, plural, list, kram. Koi library nahi chahiye.
- **Plural** = "1 item", "2 items". Arabic mein chhe roop hote hain! Isliye `n === 1 ?` kaafi nahi.
- **RTL** = right to left: Arabic, Urdu, Hebrew.
- **Locale route** = `/hi/dukaan`, `/en/dukaan`. Google har bhasha alag dekhe, link share ho.

**Teen niyam:** paisa **paise mein poora number**; samay **UTC mein**, dikhate waqt user ke zone mein; text **code mein nahi**, dictionary mein.

### Code
```ts
const paisa = (paise: number, locale: string, currency = "INR") =>
  new Intl.NumberFormat(locale, { style: "currency", currency })
    .format(paise / 100);

console.log(paisa(15000050, "en-IN"), "|", paisa(15000050, "en-US"));
console.log(new Intl.NumberFormat("en-IN", { notation: "compact" })
  .format(15000000));

const kab = new Date("2027-01-04T20:00:00Z");        // server ka UTC
const din = (locale: string, timeZone: string) =>
  new Intl.DateTimeFormat(locale, { dateStyle: "medium",
    timeStyle: "short", timeZone }).format(kab);
console.log(din("en-IN", "Asia/Kolkata"));
console.log(din("en-US", "America/New_York"));
console.log(din("hi-IN", "Asia/Kolkata"));

const pehle = new Intl.RelativeTimeFormat("hi", { numeric: "auto" });
console.log(pehle.format(-1, "day"), "|", pehle.format(3, "day"));
console.log(new Intl.ListFormat("hi").format(["चाय", "समोसा", "जलेबी"]));

for (const l of ["en", "hi", "ar"])
  console.log(l, [0, 1, 2, 5, 11, 100]
    .map((n) => new Intl.PluralRules(l).select(n)).join(" "));
console.log(["Zoya", "ईशा", "Émile", "Eva"]
  .sort(new Intl.Collator("en").compare).join(", "));
```

**Dictionary**, jisme bhool ho to TypeScript bataye:

```ts file=lib/shabd.ts
const en = {
  namaste: "Hello {naam}",
  cart: { one: "{n} item in cart", other: "{n} items in cart" },
  kul: "Total",
};
type Shabd = typeof en;
const hi: Shabd = {
  namaste: "नमस्ते {naam}",
  cart: { one: "कार्ट में {n} चीज़", other: "कार्ट में {n} चीज़ें" },
  kul: "कुल",
};
const ar: Shabd = {
  namaste: "مرحبا {naam}",
  cart: { one: "منتج واحد", other: "عدد المنتجات: {n}" },
  kul: "المجموع",
};
export const SHABD = { en, hi, ar };
export type Bhasha = keyof typeof SHABD;
export const hai = (x: string): x is Bhasha => Object.hasOwn(SHABD, x);
export const dir = (b: Bhasha) => (b === "ar" ? "rtl" : "ltr");
export const LOCALE = { en: "en-IN", hi: "hi-IN", ar: "ar-AE" } as const;

const bharo = (s: string, v: Record<string, string | number>) =>
  s.replace(/\{(\w+)\}/g, (m, k) => String(v[k] ?? m));

export function banao(b: Bhasha) {
  const s = SHABD[b], plural = new Intl.PluralRules(b);
  return {
    namaste: (naam: string) => bharo(s.namaste, { naam }),
    cart: (n: number) =>
      bharo(plural.select(n) === "one" ? s.cart.one : s.cart.other, { n }),
    kul: s.kul,
  };
}
```

**Locale routes** Next.js mein. `/` par aaya to browser ki bhasha dekh kar mod do:

```ts file=proxy.ts
import { NextResponse, type NextRequest } from "next/server";

const HAIN = ["en", "hi", "ar"];

function chuno(req: NextRequest): string {
  const yaad = req.cookies.get("bhasha")?.value;      // user ne khud chuna
  if (yaad && HAIN.includes(yaad)) return yaad;
  const maange = (req.headers.get("accept-language") ?? "").split(",")
    .map((x) => x.trim().split(/[-;]/)[0]!);          // "hi-IN;q=0.9" -> hi
  return maange.find((x) => HAIN.includes(x)) ?? "en";
}
export function proxy(req: NextRequest) {
  const { pathname } = req.nextUrl;
  if (HAIN.some((b) => pathname === `/${b}` || pathname.startsWith(`/${b}/`)))
    return;
  const url = req.nextUrl.clone();
  url.pathname = `/${chuno(req)}${pathname === "/" ? "" : pathname}`;
  return NextResponse.redirect(url);
}
export const config = { matcher: ["/((?!_next|api|.*\\..*).*)"] };
```

```tsx file=app/layout.tsx
export default function Root({ children }: { children: React.ReactNode }) {
  return children;          // <html> neeche, kyunki bhasha wahan pata hai
}
```

```tsx file=app/[bhasha]/layout.tsx
import { notFound } from "next/navigation";
import { dir, hai, SHABD } from "@/lib/shabd";

export const generateStaticParams = () =>
  Object.keys(SHABD).map((bhasha) => ({ bhasha }));

export default async function Layout({ children, params }:
  LayoutProps<"/[bhasha]">) {
  const { bhasha } = await params;
  if (!hai(bhasha)) notFound();
  return (
    <html lang={bhasha} dir={dir(bhasha)}>
      <body>{children}</body>
    </html>
  );
}
```

```tsx file=app/[bhasha]/page.tsx
import Link from "next/link";
import { notFound } from "next/navigation";
import { banao, hai, LOCALE } from "@/lib/shabd";

export default async function Page({ params }: PageProps<"/[bhasha]">) {
  const { bhasha } = await params;
  if (!hai(bhasha)) notFound();
  const t = banao(bhasha);
  const rs = new Intl.NumberFormat(LOCALE[bhasha],
    { style: "currency", currency: "INR" }).format(1500.5);
  return (
    <main>
      <h2>{t.namaste("Riya")}</h2>
      <p style={{ borderInlineStart: "4px solid teal",
                  paddingInlineStart: 8 }}>{t.cart(1)} / {t.cart(3)}</p>
      <p>{t.kul}: <bdi>{rs}</bdi></p>
      <nav>
        <Link href="/en">English</Link> | <Link href="/hi">हिन्दी</Link> |{" "}
        <Link href="/ar">العربية</Link>
      </nav>
    </main>
  );
}
```

```shot
open /hi
shot Hindi
click nav a:nth-of-type(3)
wait 200
js document.documentElement.lang + " " + document.documentElement.dir
shot Arabic: sab palat gaya
```

```try
GET / | Accept-Language: hi-IN,hi;q=0.9,en;q=0.8
GET / | Accept-Language: fr-FR
GET / | Accept-Language: hi-IN | Cookie: bhasha=en
```

### Line by line
- `1,50,000.50` aur `150,000.50`: paisa wahi, likhne ka tareeka alag. `compact` ne 1.5 crore ko `1.5Cr` likha.
- Ek hi pal: India mein 5 January raat 1:30, New York mein 4 January dopahar 3. Isliye server UTC rakhta hai.
- Plural: angrezi mein 0 `other` hai, Hindi mein 0 `one`, Arabic mein chheon roop. Niyam yaad mat karo, `PluralRules` se poochho. Hamari dictionary mein Arabic ke do hi roop hain, asli app mein chhe chahiye.
- `Intl.Collator` ne `Émile` ko E ke saath rakha. Seedha `sort()` use Zoya ke bhi baad daal deta.
- `const hi: Shabd` = ek key bhooli to build laal.
- `proxy.ts`: pehle user ki pasand (cookie), phir browser ki bhasha, phir `en`. French maangi, hai nahi, isliye English.
- Arabic mein sab daayein se shuru hua, aur teal patti bhi daayein aa gayi. Kyunki CSS mein `border-left` nahi, `border-inline-start` likha: "jahan se padhna shuru hota hai".
- `<bdi>` = ulti disha ke beech number apna kram na bigaade.
- Badi app mein `next-intl` ya `react-i18next` jaisi library lo: message files, plural ka likhne ka tareeka (ICU) aur anuvaadkon ke tools saath aate hain.

### Galti mat karna
- Vaakya ke tukde mat jodo: `"Kul " + n + " cheezein"`. Doosri bhasha mein shabdon ka kram alag hota hai. Poora vaakya, beech mein `{n}`.
- `new Date("2027-01-05")` UTC ki aadhi raat hai, America mein woh 4 January dikhegi. Janmdin jaisi "sirf tareekh" ko text rakho ya zone `UTC` de kar dikhao.
- Server UTC mein, browser India mein: `toLocaleString()` dono jagah alag text deta hai aur hydration mismatch aata hai. Zone aur locale **hamesha** likho.
- Naam aur pata: har desh mein surname, PIN code, 10 digit phone nahi hota. Zabardasti mat karo.
- Jhanda bhasha nahi hai. Hindi ke liye bhasha ka naam usi bhasha mein likho: हिन्दी.
- Machine se anuvaad kiya to kisi bolne wale se padhwao, khaaskar paise aur kanoon wale panne.

### Yaad rakho
Paisa poora number, samay UTC, text dictionary mein. Dikhane ka kaam `Intl` ka.

### Practice
Q35.1 `kitnaPehle(kab, abhi)` banao: "5 minute pehle", "3 ghante pehle", "kal". `Intl.RelativeTimeFormat` se, `hi` aur `en` mein.
Q35.2 User ne `1,50,000.50` likha. Ise paise (15000050) mein badlo. `abc` aur `10.555` par null.
Q35.3 Test likho: har bhasha mein wahi keys hon, aur `{naam}` jaise khaane bhi wahi. TypeScript kya nahi pakad paata?
Q35.4 CSS ki in char lines ko RTL layak banao: `margin-left`, `text-align: left`, `right: 0`, `border-right`.
Q35.5 Bhasha kahan rakhoge: URL, cookie, ya user ki profile? Teeno ka kram batao.

## 36. Poora test: Playwright aur MSW

### Kahani
Naatak ki taiyaari teen tarah hoti hai. Har bachcha akele apni line yaad karta hai (roz, jaldi). Do-teen bachche milkar ek scene karte hain. Aur ek-do baar **poora naatak**, asli stage, asli light ke saath. Roz poora naatak karoge to thak jaoge. Kabhi nahi karoge to show ke din parda atkega.

### Matlab kya hai
- **Testing pyramid** = neeche bahut saare chhote test, upar kam bade test.

| Star | Kya | Auzaar | Kitne |
|---|---|---|---|
| **Unit** | ek function | Vitest | bahut |
| **Component** | screen ka hissa, nakli server | Testing Library + **MSW** | kaafi |
| **E2E** (end to end) | asli browser, poora raasta | **Playwright** | kam, zaroori raaste |
| **Visual** | tasveer purani se milao | Playwright screenshot | gine-chune page |
| **a11y** | naam, label, rang | axe + khud keyboard se | har badi screen |

- **MSW** (Mock Service Worker) = `fetch` ko beech mein pakad kar nakli jawab deta hai. App ka code badalna nahi padta.
- **Flaky test** = kabhi hara, kabhi laal, bina code badle. Sabse mehnga test, kyunki log laal ko dekhna band kar dete hain.
- **Locator** = Playwright mein cheez dhoondhne ka tareeka: `getByRole("button", { name: "Bhejo" })`.

### Code
Jaanchne wali screen. TanStack Query wali, asli app jaisi:

```tsx file=Orders.tsx
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

type Order = { id: number; naam: string };
async function api<T>(url: string, init?: RequestInit): Promise<T> {
  const r = await fetch(url, init);
  if (!r.ok) throw new Error((await r.json()).error);
  return r.json();
}
export function Orders() {
  const client = useQueryClient();
  const q = useQuery({ queryKey: ["orders"],
                       queryFn: () => api<Order[]>("/api/orders") });
  const m = useMutation({
    mutationFn: (id: number) =>
      api(`/api/orders/${id}`, { method: "DELETE" }),
    onSuccess: () => client.invalidateQueries({ queryKey: ["orders"] }),
  });
  if (q.isPending) return <p role="status">Aa raha hai...</p>;
  if (q.isError) return (
    <p role="alert">Orders nahi mile: {q.error.message}{" "}
      <button onClick={() => q.refetch()}>Dobara</button></p>);
  if (q.data.length === 0) return <p>Abhi koi order nahi</p>;
  return (
    <>
      <ul aria-label="Orders">
        {q.data.map((o) => (
          <li key={o.id}>{o.naam}{" "}
            <button aria-label={`${o.naam} hatao`}
              onClick={() => m.mutate(o.id)}>x</button></li>
        ))}
      </ul>
      {m.isError && <p role="alert">{m.error.message}</p>}
    </>
  );
}
```

MSW mein nakli server aisa likhte hain (yahan MSW install nahi hai, isliye sirf code):

```ts norun
import { http, HttpResponse } from "msw/http";
import { setupServer } from "msw/node";

export const server = setupServer(
  http.get("/api/orders", () =>
    HttpResponse.json([{ id: 1, naam: "Chai" }])),
);
beforeAll(() => server.listen({ onUnhandledFrame: "error" }));
afterEach(() => server.resetHandlers());     // har test saaf shuruaat
afterAll(() => server.close());
```

Andar ka idea chhota sa hai. Wahi kaam 20 line mein khud, taaki test sach mein chale:

```ts file=nakli.ts
import { vi } from "vitest";

type Jawab = { status?: number; body: unknown };
type Raaste = Record<string, () => Jawab>;

/** "GET /api/orders" jaisi chaabi par nakli jawab. */
export function nakliServer(raaste: Raaste) {
  const aaye: string[] = [];
  vi.stubGlobal("fetch", async (url: string, init?: RequestInit) => {
    const key = `${init?.method ?? "GET"} ${url}`;
    aaye.push(key);
    const r = raaste[key];
    if (!r) throw new Error(`Yeh request likhi nahi: ${key}`);
    const { status = 200, body } = r();
    return Response.json(body, { status });
  });
  return aaye;
}
```

```ts file=vitest.config.ts
import { defineConfig } from "vitest/config";
export default defineConfig({
  test: { environment: "jsdom", setupFiles: "./setup.ts",
          include: ["*.test.tsx"], unstubGlobals: true },
});
```

```ts file=setup.ts
import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach } from "vitest";
afterEach(cleanup);
```

```tsx file=Orders.test.tsx
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test } from "vitest";
import { nakliServer } from "./nakli";
import { Orders } from "./Orders";

function kholo() {
  const client = new QueryClient({           // har test ka naya cache
    defaultOptions: { queries: { retry: false } } });
  render(<QueryClientProvider client={client}><Orders />
  </QueryClientProvider>);
}

test("list aaye, hatao, list se jaye", async () => {
  let sab = [{ id: 1, naam: "Chai" }, { id: 2, naam: "Samosa" }];
  const aaye = nakliServer({
    "GET /api/orders": () => ({ body: sab }),
    "DELETE /api/orders/1": () => {
      sab = sab.filter((o) => o.id !== 1); return { body: {} }; },
  });
  kholo();
  expect(screen.getByRole("status")).toHaveTextContent("Aa raha hai");
  await userEvent.click(
    await screen.findByRole("button", { name: "Chai hatao" }));
  await expect.poll(() => screen.getAllByRole("listitem").length).toBe(1);
  expect(aaye).toEqual(["GET /api/orders", "DELETE /api/orders/1",
                        "GET /api/orders"]);
});

test("server toota: message, phir Dobara se theek", async () => {
  let toota = true;
  nakliServer({ "GET /api/orders": () => toota
    ? { status: 500, body: { error: "database so gaya" } }
    : { body: [{ id: 1, naam: "Chai" }] } });
  kholo();
  expect(await screen.findByRole("alert"))
    .toHaveTextContent("database so gaya");
  toota = false;
  await userEvent.click(screen.getByRole("button", { name: "Dobara" }));
  expect(await screen.findByText("Chai")).toBeInTheDocument();
});

test("khaali list", async () => {
  nakliServer({ "GET /api/orders": () => ({ body: [] }) });
  kholo();
  expect(await screen.findByText("Abhi koi order nahi")).toBeVisible();
});

test("a11y: har button ka naam hai", async () => {
  nakliServer({ "GET /api/orders": () => ({
    body: [{ id: 1, naam: "Chai" }] }) });
  kholo();
  await screen.findByRole("list", { name: "Orders" });
  for (const b of screen.getAllByRole("button"))
    expect(b).toHaveAccessibleName(/\w{3}/);       // sirf "x" nahi chalega
});
```

```sh
npx vitest run --reporter=verbose 2>&1 | grep -E "✓|✗|×|Tests"
```

**Playwright**: asli browser, asli server. Is computar par Playwright package nahi hai, isliye yeh chalaya nahi gaya:

```ts norun
// playwright.config.ts   (shuru: npm init playwright)
import { defineConfig, devices } from "@playwright/test";
export default defineConfig({
  testDir: "./e2e",
  retries: process.env.CI ? 2 : 0,
  use: { baseURL: "http://localhost:3000", trace: "on-first-retry" },
  projects: [
    { name: "chrome", use: { ...devices["Desktop Chrome"] } },
    { name: "mobile", use: { ...devices["Pixel 7"] } },
  ],
  webServer: { command: "npm run build && npm start",
               url: "http://localhost:3000",
               reuseExistingServer: !process.env.CI },
});
```

```ts norun
// e2e/order.spec.ts
import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

test("login se order tak", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Naam").fill("riya");
  await page.getByLabel("Password").fill("samosa123");
  await page.getByRole("button", { name: "Login" }).click();
  await expect(page).toHaveURL("/orders");
  await page.getByRole("button", { name: "Naya order" }).click();
  await expect(page.getByRole("status")).toHaveText("Order ban gaya");
});

test("orders page: a11y aur tasveer", async ({ page }) => {
  await page.goto("/orders");
  const a11y = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa"]).analyze();
  expect(a11y.violations).toEqual([]);
  await expect(page).toHaveScreenshot("orders.png", {
    maxDiffPixels: 100, mask: [page.getByTestId("ghadi")] });
});
```

### Line by line
- Test user ki tarah chalta hai: button ko naam se dhoondo, dabao, screen dekho. Andar ki state ko chhua hi nahi.
- `aaye` ne raasta bhi pakka kiya: pehle list, phir DELETE, phir list dobara. Invalidate bhoole to teesri line nahi hoti.
- `throw new Error("Yeh request likhi nahi")` = MSW ka `onUnhandledFrame: "error"` (purane version mein `onUnhandledRequest`). Bhooli hui request chup nahi rehti.
- `retry: false`: warna 500 wala test kai second rukta.
- Har test ka **naya** `QueryClient`. Ek hi rakha to pehle test ka data doosre mein aa jayega.
- `toHaveAccessibleName(/\w{3}/)`: button par sirf `x` likha hai, par `aria-label` se naam "Chai hatao" hai. Playwright mein yahi kaam axe karta hai, bahut zyada niyamon ke saath.
- Playwright config: `webServer` khud build karke server chalata hai. `retries: 2` sirf CI mein. `trace` = haarne par poori film: har click, har request.
- `getByLabel`, `getByRole` khud intezaar karte hain ki cheez aaye aur dabne layak ho.
- `toHaveScreenshot`: pehli baar tasveer bachti hai, agli baar usse milati hai. Badlaav jaan kar kiya to `npx playwright test --update-snapshots`. `mask` = jo har baar badalta hai use dhak do.

### Galti mat karna
- `await page.waitForTimeout(3000)` mat likho. Flaky ki jad yahi hai. `await expect(...).toBeVisible()` khud ruk kar dobara dekhta hai.
- `page.locator(".btn-3 > span")` mat likho. Kal CSS badli, test toota, app theek thi. Role aur naam se dhoondo.
- Tests ek doosre par nirbhar na hon. Har test apna data khud banaye.
- Visual test ki tasveer Mac par bani aur CI Linux par chala: font alag, test laal. Tasveer usi machine jaisi jagah banao jahan jaancho (CI ya Docker).
- axe hara = "accessible hai" nahi. Machine kuch hi galtiyan pakadti hai. Keyboard aur screen reader se khud bhi chalao.
- Third party (Google login, payment) ko E2E mein asli mat bulao. Unka sandbox ya nakli server lo.

### Yaad rakho
Bahut chhote, kuch beech ke, gine-chune bade. Laal test ko turant theek karo ya hatao.

### Practice
Q36.1 Har ek ke liye star chuno: GST ka hisaab, "khaali cart par button band", payment ka poora raasta, dark mode mein button ka rang, `formatDate`.
Q36.2 `nakliServer` se test: DELETE par server 409 de to message dikhe aur item list mein rahe.
Q36.3 Ek test 20 mein se 1 baar laal hota hai. Pakadne ke 4 kadam.
Q36.4 Playwright mein har test se pehle login karna dheema hai. Kya karoge?
Q36.5 Coverage 92% hai par bug phir bhi aa rahe hain. Kaise ho sakta hai?

## 37. Live ke baad

### Kahani
Dukaan khul gayi. Tum counter ke peeche ho, par kaise pata chale ki kone wale rack ke paas log fisal rahe hain? CCTV, shikayat ka dabba, aur din ke ant mein ginti. Website mein bhi: user aksar shikayat nahi karta, **chup-chaap chala jaata hai**. Tumhe khud dekhna padega.

### Matlab kya hai
- **Error tracking** = user ke browser ki galti tum tak pahunche (Sentry jaisi service).
- **Source map** = chhoti ki hui JS se asli line ka naksha. Service ko do, public mat rakho.
- **Web Vitals** (Google ke teen number, 75% visit isse behtar hon):

| Naam | Kya | Achha |
|---|---|---|
| **LCP** | sabse badi cheez kab dikhi | 2.5 second tak |
| **INP** | dabaya to kitni der mein screen badli | 200 ms tak |
| **CLS** | page kitna uchhla | 0.1 tak |

- **Feature flag** = code live, par switch band. Pehle 5% logon ko, phir sabko. Gadbad? Switch band, deploy nahi.
- **Consent** = pehle poochho, phir naapo.
- **Bundle analysis** = JS mein kaun kitni jagah kha raha hai.
- **CI** = har push par robot sab jaanche.

### Code
**Galti pakdo**, chaaron taraf se. `main.tsx` mein ek hi baar:

```js file=server.mjs
const mili = [];
export default async function (req, res) {
  if (req.url !== "/api/galti") return false;
  if (req.method === "POST") {
    let t = "";
    for await (const x of req) t += x;
    mili.push(JSON.parse(t));
    res.writeHead(204).end();
  } else res.end(mili.map((g) => `${g.kahan}: ${g.kya}`).join("\n"));
  return true;
}
```

```ts file=galti.ts
const bheji = new Set<string>();

export function saaf(s: string): string {        // PII bahar na jaye
  return s.replace(/[\w.+-]+@[\w-]+\.\w+/g, "[email]")
    .replace(/\b\d{10}\b/g, "[phone]").slice(0, 300);
}
export function galtiBhejo(kahan: string, e: unknown): void {
  const kya = saaf(e instanceof Error ? e.message : String(e));
  if (bheji.has(kya) || bheji.size >= 20) return;  // baadh mat laao
  bheji.add(kya);
  navigator.sendBeacon("/api/galti",
    JSON.stringify({ kahan, kya, version: "1.4.2" }));
}
```

```tsx file=App.tsx
import { Component, useState } from "react";

class Boundary extends Component<{ children: React.ReactNode },
                                 { toota: boolean }> {
  state = { toota: false };
  static getDerivedStateFromError() { return { toota: true }; }
  render() {
    return this.state.toota ? <p role="alert">Chart nahi khula. Baaki
      page chal raha hai.</p> : this.props.children;
  }
}
function Chart() {
  const [d, setD] = useState<number[] | null>([1, 2]);
  return <button onClick={() => setD(null)}>Chart {d!.length}</button>;
}
export default function App() {
  return (
    <>
      <Boundary><Chart /></Boundary>
      <button onClick={() => {
        throw new Error("Order fail: riya@x.in 9811111111"); }}>
        Click ki galti</button>
      <button onClick={() => { void Promise.reject(
        new Error("server chup hai")); }}>Promise ki galti</button>
    </>
  );
}
```

```tsx file=main.tsx
import { createRoot } from "react-dom/client";
import App from "./App";
import { galtiBhejo } from "./galti";

window.addEventListener("error", (e) => galtiBhejo("window", e.error));
window.addEventListener("unhandledrejection",
  (e) => galtiBhejo("promise", e.reason));

createRoot(document.getElementById("root")!, {
  onCaughtError: (e) => galtiBhejo("boundary", e),     // Boundary ne pakda
  onUncaughtError: (e) => galtiBhejo("react", e),      // kisi ne nahi
}).render(<App />);
```

```shot errors
click button:nth-of-type(1)
click button:nth-of-type(1)
click button:nth-of-type(2)
wait 100
shot Chart gaya, page zinda
js fetch("/api/galti").then((r) => r.text())
```

**CLS** khud naapo. Photo der se aayi, uski jagah pehle se rakhi thi ya nahi?

```tsx file=App.tsx
import { useEffect, useState } from "react";

const jagah = location.search === "?jagah";
let cls = 0;
new PerformanceObserver((list) => {
  for (const e of list.getEntries() as (PerformanceEntry & {
    value: number; hadRecentInput: boolean })[])
    if (!e.hadRecentInput) cls += e.value;
}).observe({ type: "layout-shift", buffered: true });
Object.assign(window, { clsBolo: () => {
  const haal = cls <= 0.1 ? "achha" : "kharab";
  return `${jagah ? "jagah rakhi" : "jagah nahi"}: CLS ${haal}`; } });

export default function App() {
  const [aayi, setAayi] = useState(false);
  useEffect(() => {
    const t = setTimeout(() => setAayi(true), 300);
    return () => clearTimeout(t);
  }, []);
  return (
    <>
      <div style={{ minHeight: jagah ? 150 : 0 }}>
        {aayi && <div style={{ height: 150, background: "#99f6e4" }}>
          Photo</div>}
      </div>
      <h2>Pen, 10 rupaye</h2>
      <button>Khareedo</button>
    </>
  );
}
```

```shot
wait 600
js clsBolo()
open /?jagah
wait 600
js clsBolo()
shot Photo aa gayi
```

Asli app mein `web-vitals` package lo (yahan nahi hai, isliye sirf code):

```ts norun
import { onCLS, onINP, onLCP } from "web-vitals";
const bhejo = (m: { name: string; value: number; rating: string }) =>
  navigator.sendBeacon("/api/vitals", JSON.stringify(m));
onCLS(bhejo); onINP(bhejo); onLCP(bhejo);
```

**Feature flag** ka dil: har user ko hamesha wahi jawab, bina kuch yaad rakhe:

```ts
function number(text: string): number {           // 0 se 99
  let h = 2166136261;
  for (const c of text) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return ((h ^ (h >>> 15)) >>> 0) % 100;
}
const chalu = (flag: string, user: string, pratishat: number) =>
  number(`${flag}:${user}`) < pratishat;

const log = Array.from({ length: 10000 }, (_, i) => `u${i}`);
const p10 = log.filter((u) => chalu("naya-cart", u, 10));
const p50 = log.filter((u) => chalu("naya-cart", u, 50));
console.log("10% par:", (p10.length / 100).toFixed(0) + "%",
            "| 50% par:", (p50.length / 100).toFixed(0) + "%");
console.log("10 wale 50 mein bhi:", p10.every((u) => p50.includes(u)));
console.log("riya, do baar:", chalu("naya-cart", "riya", 50) ===
            chalu("naya-cart", "riya", 50));
const dono = p10.filter((u) => chalu("naya-search", u, 10)).length;
console.log("doosre flag mein wahi log:", dono < p10.length / 2 ? "nahi"
            : "haan");
```

**Analytics, ijaazat ke baad:**

```tsx file=App.tsx
import { useState } from "react";

const KEY = "ijaazat";
const line: string[] = [];
function ghatna(naam: string) {
  if (localStorage.getItem(KEY) !== "haan") return;   // mana = kuch nahi
  line.push(naam);                                    // asli mein: sendBeacon
}
export default function App() {
  const [i, setI] = useState(localStorage.getItem(KEY));
  const chuno = (x: "haan" | "nahi") => {
    localStorage.setItem(KEY, x); setI(x); };
  return (
    <>
      <button onClick={() => { ghatna("cart_khola");
        console.log("line:", line.length); }}>Cart</button>
      {i === null && (
        <section aria-label="Ijaazat">
          <p>Kya hum gin sakte hain ki kaunsa page kaam ka hai?</p>
          <button onClick={() => chuno("haan")}>Haan</button>
          <button onClick={() => chuno("nahi")}>Nahi</button>
        </section>
      )}
    </>
  );
}
```

```shot
click =Cart
shot Pehle poochho
click =Haan
click =Cart
```

**Bundle** mein kaun kitna? Ek bhaari cheez ko `lazy` se alag kiya, phir naapa:

```tsx file=site/Bhaari.tsx
import { z } from "zod";
export default function Bhaari() {
  return <p>{z.string().safeParse("hi").success ? "theek" : "galat"}</p>;
}
```

```tsx file=site/seedha.tsx
import { createRoot } from "react-dom/client";
import Bhaari from "./Bhaari";
createRoot(document.body).render(<Bhaari />);
```

```tsx file=site/lazy.tsx
import { lazy, Suspense } from "react";
import { createRoot } from "react-dom/client";
const Bhaari = lazy(() => import("./Bhaari"));
createRoot(document.body).render(<Suspense><Bhaari /></Suspense>);
```

```js file=tol.mjs
import { readFileSync } from "node:fs";
const { outputs } = JSON.parse(readFileSync(process.argv[2], "utf8"));
const kb = (n) => `${Math.round(n / 1024)} KB`;
const shuru = Object.entries(outputs).find(([, o]) => o.entryPoint
  && !o.entryPoint.includes("Bhaari"));
const pehle = new Set(), dekho = (f) => {
  if (pehle.has(f)) return;
  pehle.add(f);
  for (const i of outputs[f].imports)
    if (i.kind === "import-statement") dekho(i.path);
};
dekho(shuru[0]);
const kaun = {};
for (const f of pehle)
  for (const [naam, x] of Object.entries(outputs[f].inputs)) {
    const p = naam.split("node_modules/")[1]?.split("/")[0] ?? "hamara";
    kaun[p] = (kaun[p] ?? 0) + x.bytesInOutput;
  }
console.log("pehli baar mein:",
            kb([...pehle].reduce((a, f) => a + outputs[f].bytes, 0)));
for (const [p, n] of Object.entries(kaun).sort((a, b) => b[1] - a[1]))
  if (n > 1024) console.log("  ", p, kb(n));
```

```text file=esb.sh
npx esbuild site/$1.tsx --bundle --minify --splitting --format=esm \
  --define:process.env.NODE_ENV=\"production\" --jsx=automatic \
  --outdir=out-$1 --metafile=$1.json --log-level=error
```

```sh
bash esb.sh seedha && node tol.mjs seedha.json
bash esb.sh lazy && node tol.mjs lazy.json
sed 's/{ z }/* as z/' site/Bhaari.tsx > t && mv t site/Bhaari.tsx
bash esb.sh seedha && node tol.mjs seedha.json
```

**CI file**. Har push par sab jaanch:

```yaml file=.github/workflows/ci.yml
name: ci
on:
  push: { branches: [main] }
  pull_request:
permissions:
  contents: read
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  jaanch:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with: { node-version: 24, cache: npm }
      - run: npm ci
      - run: npm run lint
      - run: npx tsc --noEmit
      - run: npx vitest run
      - run: npm run build
  e2e:
    needs: jaanch
    runs-on: ubuntu-latest
    timeout-minutes: 20
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with: { node-version: 24, cache: npm }
      - run: npm ci
      - run: npx playwright install --with-deps chromium
      - run: npx playwright test
      - uses: actions/upload-artifact@v7
        if: ${{ !cancelled() }}
        with: { name: playwright-report, path: playwright-report/ }
```

```vsh
actionlint .github/workflows/ci.yml && echo "file theek hai"
```

### Line by line
- Teen galti, teen raaste. Render ki galti `onCaughtError` se, click ki `window` ke `error` se, bhooli Promise `unhandledrejection` se. **Error Boundary click ki galti nahi pakadta.**
- Email aur phone server tak pahunche hi nahi: `[email] [phone]`. Console mein asli dikh raha hai, woh user ka apna browser hai.
- `sendBeacon`: tab band ho raha ho tab bhi chitthi nikal jaati hai.
- `version` saath bhejo. "Yeh galti 1.4.2 se shuru hui" sabse kaam ki jaankari hai.
- CLS: bina jagah ke photo aayi aur button neeche khisak gaya, number kharab. Jagah pehle se rakhi to achha. `width` aur `height` likhna (ya `next/image`) isi liye.
- Flag: naam + user ka hash. 10% wale 50% mein bhi rahe, isliye badhate waqt kisi ka naya cart gayab nahi hota. Flag ka naam bhi mila hai, warna har naye prayog mein wahi 10% log pareshan hote.
- Analytics: ijaazat se pehle `line: 0`, haan ke baad `line: 1`. "Haan" aur "Nahi" dono button barabar bade rakho.
- Bundle: `lazy` se pehli JS 662 KB se 218 KB. Yeh minify ke baad ka size hai, gzip se pehle.
- Aakhri number dekho: `import { z }` ki jagah `import * as z` likha aur zod bahut patla ho gaya. esbuild tab bekaar hissa hata paata hai. Isliye Chapter 33 mein humne aise hi likha. **Naapo, andaza mat lagao.**
- Next.js mein yahi kaam bundle analyzer karta hai (Q29.3).
- CI: `jaanch` paas ho tabhi mehnga `e2e` chalta hai. `actionlint` ne sirf file ki likhawat jaanchi. File GitHub par chalayi nahi gayi. `lint` script tumhare `package.json` mein honi chahiye.

### Galti mat karna
- Error ke saath poora form, token ya phone mat bhejo. `saaf()` jaisa parda rakho, aur service mein bhi "PII hatao" on karo.
- Source map public folder mein chhod diya to tumhara poora code padha ja sakta hai. Service ko upload karo, site par mat rakho.
- Feature flag ko suraksha mat samjho. Browser mein flag koi bhi badal sakta hai. "Sirf admin" ka taala server par.
- Purane flag kabhi hataye nahi: 40 flag, 2 ki ghaat 40 raaste. Har flag par hatane ki tareekh likho.
- Lighthouse ka 100 dekh kar khush mat ho. Woh ek computer, ek baar ka hai. Asli number asli users ke phone se.
- Alert har error par mat lagao. "5 minute mein 1% se zyada users ko galti" par lagao, warna koi dekhega nahi.

### Yaad rakho
Live karna shuruaat hai. Dekho, dheere kholo, aur wapas jaane ka switch paas rakho.

### Practice
Q37.1 Release ke baad ka plan likho: pehle 1 ghante mein kya-kya dekhoge, aur kab wapas jaoge?
Q37.2 Flag ko 4 cheezon se chalao: band, sirf team, pratishat, sab. Function aur test likho.
Q37.3 INP kharab hai: search box mein likhte hi list atakti hai. 3 ilaaj, kram se.
Q37.4 `ghatna()` mein niyam jodo: sirf jaane hue naam aur jaane hue khaane bhejo. TypeScript se rok lagao.
Q37.5 CI 14 minute leta hai. Kaise ghataoge? 5 tareeke.

## Revision Test 6

R6.1 Query key mein kya-kya aana chahiye? Ek bhooli cheez ka nateeja batao.
R6.2 Optimistic update ke paanch kadam, kram se.
R6.3 `useCart()` aur `useCart((s) => s.khula)` ka farak.
R6.4 Form ka schema browser mein hai. Server par dobara kyun?
R6.5 `` `bg-${rang}-500` `` kyun nahi chalta?
R6.6 Paisa, samay aur text: teeno ka ek-ek niyam.
R6.7 E2E test kam kyun rakhte hain?
R6.8 Naya cart 5% logon ko dikhana hai aur gadbad par turant band. Kaise?

## Project 6: Dukaan ka Admin Dashboard

**Goal:** Woh screen jo dukaan ka staff din bhar kholta hai. Orders dekho, dhoondo, ek saath bhejo, naya banao. Part 6 ki har cheez ek app mein.

**Kaise dikhega:**

- Upar teen dabbe: naye, bheje, kul bikri.
- Neeche orders ki table. Filter, khoj aur panna, teeno **URL mein**.
- Kai order chuno, "Bhejo" dabao: turant badle. Server kisi ek ko mana kare to wahi wapas aaye, wajah ke saath.
- Naya order: badhti-ghatti cheezein, galti apni jagah.
- Hindi/English aur light/dark, refresh ke baad bhi yaad.

**Niyam:**

- Har cheez apne maalik ke paas: orders **Query** mein, chuni rows aur pasand **Zustand** mein, filter **URL** mein, form **RHF** mein.
- Server ka jawab Zod se jaancho. Paisa paise mein, samay UTC mein.
- Rang sirf token se. Poora app keyboard se chale.
- Text dictionary mein, ek bhi shabd component mein nahi (dukaan ke data ke alawa).
- Kam se kam 3 test, nakli server ke saath: filter, aadha-safal "Bhejo", form.

**Steps:**

1. `server.mjs`: nakli API, jaan-boojh kar ek order mana kare.
2. `schema.ts` aur `api.ts`: shakl, keys, fetch.
3. `pasand.ts` (Zustand) aur `shabd.ts` (dictionary).
4. Tailwind tokens, `Button`.
5. `Orders`: URL se filter, table, panna, chunna.
6. "Bhejo" mutation: optimistic, phir sach.
7. `NayaOrder` form.
8. Test.
9. Chapter 37 ki CI file.

**Extra challenge:** Login aur role jodo: `dekhne wala` ko "Bhejo" na dikhe, **aur** server bhi use mana kare.

## Aage kya?

Ab tum sirf screen nahi, **poora product** bana sakte ho: data, form, design, bhasha, test, aur live ke baad ki nigrani.

- Asli backend jodo: **Node book**, **FastAPI book** ya **Spring Boot book**. Project 6 ka `server.mjs` hatao, `api.ts` wahi rahega.
- **Databases book**: orders ki table tez aur surakshit kaise rahe.
- **AI Agents book**: Project 5 wale chat ke peeche asli agent. **ML book**: bikri ka andaza.
- **AWS book** aur **DevOps book**: yahi app internet par, alarm, logs aur pipeline ke saath.
- **JavaScript + TypeScript book**: types atak rahe hon to wapas wahan. **DSA**, **Python** aur **Java** books: interview aur doosri bhashaon ke liye.
- `react.dev/learn` aur `nextjs.org/docs`: dono behtareen hain. Next ke docs ab package ke andar bhi aate hain. `tanstack.com/query` aur `playwright.dev` bhi padhne layak hain.

Ek kaam aaj hi karo: Project 6 kisi asli dukaandaar ya dost ko do, aur chup-chaap dekho woh kahan atakta hai.
