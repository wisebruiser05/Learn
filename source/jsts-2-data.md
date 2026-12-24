# Part 2: Functions aur Data

## 7. Functions: apni machine

### Kahani
Juicer: phal daalo, juice niklega. Ek baar machine banao, roz use karo. **Function** wahi machine: andar kuch do, bahar kuch lo.

### Matlab kya hai
- `function naam(a, b) { return ... }`
- **Arrow function**: `(a, b) => a + b`. Chhota, aaj sabse zyada chalta hai.
- **Default**: `(naam = "dost") =>`. **Rest**: `(...sab) =>` jitne do utne.
- Function bhi ek value hai: variable mein rakho, doosre function ko do.

### Code
```js
function juice(phal, glass = 1) {
  return `${glass} glass ${phal} juice`;
}
const square = (x) => x * x;
const jod = (...sab) => {
  let kul = 0;
  for (const x of sab) kul += x;
  return kul;
};

console.log(juice("aam"), "|", juice("seb", 3));
console.log(square(9), jod(1, 2, 3, 4));

const doBaar = (kaam, x) => kaam(kaam(x));
console.log(doBaar(square, 3));
```

### Line by line
- `glass` nahi diya to 1.
- Arrow mein ek hi hisaab ho to `return` aur `{}` ki zaroorat nahi.
- `doBaar` ko humne **function** diya. Dhyan do: `square`, na ki `square()`.

### Galti mat karna
Arrow mein `{}` lagaya to `return` likhna padega: `(x) => { x * x }` hamesha `undefined` dega. Aur object lautana ho to bracket: `() => ({ a: 1 })`.

### Yaad rakho
Naam do, andar do, `return` se bahar lo.

### Practice
Q7.1 Celsius se Fahrenheit ka arrow function.
Q7.2 `bill(rs, tip = 10)` jo tip % jod kar de.
Q7.3 `sabseLamba(...shabd)` sabse lamba shabd de.
Q7.4 `baarBaar(n, kaam)` jo kaam ko n baar chalaye aur ginti de.
Q7.5 `const f = (x) => { a: x }` `f(1)` kya deta hai? Kyun?

## 8. Array: line mein dabbe

### Kahani
Train ke dabbe: 0, 1, 2... Peeche dabba jodo (`push`), peeche se hatao (`pop`), beech se kaato (`splice`).

### Matlab kya hai

| Kaam | Purani badle | Nayi list de |
|---|---|---|
| jodo | `push`, `unshift` | `[...a, x]` |
| hatao | `pop`, `shift`, `splice` | `filter` |
| kram | `sort` | `toSorted` |
| ulta | `reverse` | `toReversed` |
| ek badlo | `a[1] = x` | `a.with(1, x)` |

### Code
```js
const phal = ["aam", "kela"];
phal.push("seb");
console.log(phal, phal.length, phal.at(-1));
console.log(phal.includes("kela"), phal.indexOf("seb"));

phal.splice(1, 1);
console.log(phal);

const num = [10, 9, 2];
console.log([...num].sort());
console.log(num.toSorted((a, b) => a - b), num);

const doosra = phal;
doosra.push("anar");
console.log(phal);
```

### Line by line
- `sort()` ne numbers ko **text** samjha: "10" pehle. `(a, b) => a - b` do.
- `toSorted` ne `num` ko nahi chheda.
- `doosra = phal` copy **nahi** hai, usi train ka doosra naam! Copy: `[...phal]`.

### Galti mat karna
`arr.length` se bahar `arr[99]` par error nahi, `undefined` aata hai. Chupchaap galti! Aur React jaisi jagah purani list badalna mana hai, right column wale methods lo.

### Yaad rakho
`=` se copy nahi hoti. Numbers ke sort mein `a - b`.

### Practice
Q8.1 5 marks ki list. Sabse bada, chhota aur average.
Q8.2 List se duplicate hatao.
Q8.3 `[1,2,3,4,5]` ko 2 se ghumao: `[4,5,1,2,3]`.
Q8.4 Do lists ke saanjhe naam.
Q8.5 `const a = [1]; const b = a; b.push(2);` ab `a` kya hai? Alag kaise rakhein?

## 9. Array ke jaadui methods

### Kahani
Aam ki factory. **filter**: kharaab phenko. **map**: har aam ko juice banao. **reduce**: saara juice ek drum mein.

### Matlab kya hai

| Method | Kaam |
|---|---|
| `map` | har ek ko badlo, utni hi lambi nayi list |
| `filter` | jo shart poori kare |
| `reduce` | sabko milakar ek |
| `find` / `findIndex` | pehla jo mile |
| `some` / `every` | koi ek? / sab? |
| `flatMap` | badlo aur khol do |
| `Object.groupBy` | dher banao |

### Code
```js
const saaman = [
  { naam: "pen", rs: 10, type: "school" },
  { naam: "bag", rs: 500, type: "school" },
  { naam: "chai", rs: 15, type: "khana" },
];
console.log(saaman.map((s) => s.naam));
console.log(saaman.filter((s) => s.rs < 100).length);
console.log(saaman.reduce((kul, s) => kul + s.rs, 0));
console.log(saaman.find((s) => s.type === "khana")?.naam);
console.log(saaman.some((s) => s.rs > 400),
            saaman.every((s) => s.rs > 10));

const dher = Object.groupBy(saaman, (s) => s.type);
console.log(Object.keys(dher), dher.school.length);

const line = saaman
  .filter((s) => s.type === "school")
  .toSorted((a, b) => b.rs - a.rs)
  .map((s) => `${s.naam}:${s.rs}`)
  .join(", ");
console.log(line);
```

### Line by line
- `reduce((kul, s) => kul + s.rs, 0)`: `kul` 0 se shuru, har baar jodta gaya.
- Jod-jod kar likha (chain), factory ki belt jaisa.

### Galti mat karna
`map` ke andar `{}` lagaya aur `return` bhoole, to `[undefined, undefined]`. Aur khaali list par `reduce` bina shuruaati value ke error deta hai, `0` zaroor do.

### Yaad rakho
map badlo, filter chhaanto, reduce jodo.

### Practice
Q9.1 Numbers mein se even ka square, phir jod.
Q9.2 Har shabd kitni baar aaya: `{chai: 2, ...}`.
Q9.3 Apna `meraMap(list, fn)` banao, bina `map` ke.
Q9.4 Vaakyon ki list se saare shabdon ki ek list (`flatMap`).
Q9.5 Students mein se har class ka topper.
Q9.6 `reduce` se sabse lamba naam.

## 10. Objects: naam wale dabbe

### Kahani
School ID card: naam, class, roll number. Har cheez ka **label**. Array mein number se dhoondte ho, object mein **label** se.

### Matlab kya hai
- `{ naam: "Riya", umar: 10 }`. Label = key.
- `o.naam` ya `o["naam"]`. Key variable mein ho to `o[key]`.
- `?.` (optional chaining) = na ho to ruk jao, tooto mat.
- `Object.keys / values / entries`.
- `"umar" in o` ya `Object.hasOwn(o, "umar")`.

### Code
```js
const riya = {
  naam: "Riya",
  pata: { sheher: "Pune" },
  hello() { return `Main ${this.naam}`; },
};
riya.umar = 10;
delete riya.umar;
const key = "naam";
console.log(riya[key], riya.pata.sheher, riya.hello());
console.log(riya.papa?.phone, riya.papa?.phone ?? "nahi hai");

const daam = { pen: 10, copy: 40 };
for (const [cheez, rs] of Object.entries(daam))
  console.log(cheez, rs);

const mehnga = Object.fromEntries(
  Object.entries(daam).map(([k, v]) => [k, v * 2]));
console.log(mehnga, Object.hasOwn(mehnga, "pencil"));
```

### Line by line
- `riya.papa` hai hi nahi. `?.` na hota to program toot jaata.
- `entries` object ko jodiyon ki list banata hai, `fromEntries` wapas object.

### Galti mat karna
`{a:1} === {a:1}` `false` hai! Objects mein pata milaya jaata hai, andar ka saamaan nahi. Ek-ek field milao, ya Node mein `util.isDeepStrictEqual`.

### Yaad rakho
Label se dhoondo, `?.` se surakshit chalo.

### Practice
Q10.1 Kitaab ka object: naam, lekhak, pages. `pages` 10 badhao.
Q10.2 `{pen: 10, bag: 500}` mein sabse mehngi cheez ka naam.
Q10.3 Key aur value ulta karo.
Q10.4 Do objects barabar hain kya (ek level tak)?
Q10.5 `user.address.city` safe tareeke se, na ho to "pata nahi".

## 11. Destructuring aur Spread

### Kahani
Tiffin khola: roti ek plate mein, sabzi doosri mein, ek hi jhatke mein. **Destructuring** = khol kar baantna. **Spread** `...` = pura tiffin ulat dena.

### Matlab kya hai
- `const { naam, umar = 5 } = o;`
- `const [pehla, ...baaki] = list;`
- `{ ...o, umar: 11 }` = copy + badlav.
- `structuredClone(o)` = andar tak poori copy.

### Code
```js
const user = { naam: "Riya", umar: 10, pata: { sheher: "Pune" } };
const { naam, pata: { sheher }, phone = "nahi" } = user;
console.log(naam, sheher, phone);

const [sona, , kaansa, ...baaki] = ["A", "B", "C", "D", "E"];
console.log(sona, kaansa, baaki);

const badi = { ...user, umar: 11 };
console.log(user.umar, badi.umar);

badi.pata.sheher = "Goa";
console.log(user.pata.sheher);
const asli = structuredClone(user);
asli.pata.sheher = "Leh";
console.log(user.pata.sheher);

const card = ({ naam, umar }) => `${naam} (${umar})`;
console.log(card(user));
```

### Line by line
- `[sona, , kaansa]`: beech wala chhod diya.
- Spread sirf **upar ki parat** copy karta hai. `pata` dono ka ek hi tha, isliye user bhi Goa pahunch gaya!
- `structuredClone` ne poora alag banaya.

### Galti mat karna
`{ umar: 11, ...user }` likha to user ka purana umar jeet gaya. **Baad wala** jeetta hai.

### Yaad rakho
`{...}` se kholo, `...` se failao, gehri copy `structuredClone`.

### Practice
Q11.1 `[a, b]` ki adla-badli ek line mein.
Q11.2 Object se `password` hata kar baaki do.
Q11.3 Do list aur ek number jodo: `[1,2] , 3, [4]`.
Q11.4 Default settings par user ki settings chadhao.
Q11.5 Andar tak badlo bina purana chhede: `state.user.pata.sheher`.

## 12. Map aur Set

### Kahani
**Set** = attendance: ek naam ek hi baar. **Map** = dictionary jisme key kuch bhi ho sakti hai, object bhi.

### Matlab kya hai
- `Set`: `add`, `has`, `delete`, `size`. Aur `union`, `intersection`, `difference`.
- `Map`: `set`, `get`, `has`, `size`. Kram yaad rakhta hai.
- **Object ya Map?** Tay fields (user, setting) → object. Keys badalti rehti hain, lakhon hain, ya text nahi hain → Map.

### Code
```js
const a = new Set(["Riya", "Aman", "Riya"]);
const b = new Set(["Aman", "Zoya"]);
console.log(a.size, a.has("Aman"));
console.log(a.intersection(b), a.union(b).size, a.difference(b));

const ginti = new Map();
for (const s of "chai aur chai".split(" "))
  ginti.set(s, (ginti.get(s) ?? 0) + 1);
console.log(ginti);
console.log([...ginti].toSorted((x, y) => y[1] - x[1])[0]);
```

### Line by line
- Doosri "Riya" Set ne chupchaap chhod di.
- `get` na mile to `undefined`, isliye `?? 0`.
- `[...ginti]` Map ko jodiyon ki list banata hai.

### Galti mat karna
`map["key"] = 5` mat likho, woh Map ke andar nahi jaata. `set` lo. Aur `JSON.stringify(map)` `{}` deta hai, pehle `Object.fromEntries(map)`.

### Yaad rakho
Unique = Set. Badalti keys = Map.

### Practice
Q12.1 List mein pehla jo dobara aaya.
Q12.2 Do shabd anagram hain kya? (`listen`, `silent`)
Q12.3 Shabdon ko pehle akshar se dher karo, Map mein.
Q12.4 `WeakMap` kya hai, ek line mein aur ek example.

## 13. JSON, Date aur Math

### Kahani
Dost ko chitthi bhejni hai. Object ko lifaafe mein nahi daal sakte, pehle **text** banao. JSON wahi text hai, saari duniya samajhti hai.

### Matlab kya hai
- `JSON.stringify(o)` text banao, `JSON.parse(t)` wapas.
- **Date**: mahina **0 se** shuru (0 = January)!
- `Intl` = paisa, tareekh, bhasha ke hisaab se.
- Nayi **Temporal** API Date ki galtiyan theek karti hai. Har browser mein hai ya nahi, pehle dekh lo.

### Code
```js
const o = { naam: "Riya", marks: [90, 80], f() {}, x: undefined };
const t = JSON.stringify(o);
console.log(t);
console.log(JSON.parse(t).marks[1]);
console.log(JSON.stringify({ a: 1 }, null, 2));

const d = new Date(2027, 0, 26);
console.log(d.getFullYear(), d.getMonth(), d.getDate());
const din = (new Date("2027-08-15") - new Date("2027-01-26")) / 864e5;
console.log(din, "din");

const rs = new Intl.NumberFormat("en-IN",
  { style: "currency", currency: "INR", maximumFractionDigits: 0 });
console.log(rs.format(1234567));
console.log(Math.round(2.5), Math.max(3, 9, 4), Math.trunc(-2.7));
```

### Line by line
- Function aur `undefined` JSON mein **gayab** ho gaye.
- `864e5` = ek din ke millisecond. Do Date ghatao to millisecond milte hain.
- `12,34,567` Indian tareeka `Intl` ne khud kiya.

### Galti mat karna
Bahar se aaye JSON par `parse` toot sakta hai. `try` mein rakho (Chapter 17):

```js fail
JSON.parse("{naam: 'Riya'}");
```

### Yaad rakho
Bhejo to stringify, aaye to parse. January = 0.

### Practice
Q13.1 Object ko JSON se copy karo. Isme kya kho jaata hai?
Q13.2 Do tareekh ke beech kitne hafte?
Q13.3 1 se 6 ka paasa (`Math.random`).
Q13.4 `"2027-01-26"` ko `26 January 2027` dikhao.
Q13.5 `JSON.stringify` se `password` field chhupao.

## Revision Test 2

R2.1 `map`, `filter`, `reduce` ek-ek line mein.
R2.2 `[3, 20, 100].sort()` kya deta hai?
R2.3 `...` ke teen use.
R2.4 Gehri aur upari copy ka farak.
R2.5 Vaakya mein sabse zyada aane wala akshar.
R2.6 Object kab, Map kab?

## Project 2: Cricket Scoreboard

**Goal:** Balls ki list se poora scoreboard banao.

**Kaise dikhega:**

```text
Kul: 20/1 (1.1 over)
Riya   12 run  4 ball  SR 300
Aman    6 run  3 ball  SR 200
Zoya    0 run  0 ball  SR 0
Chauke: 3, Chhakke: 1
```

**Niyam:**

- Har ball: `{ kaun, run, wide, out }`.
- Wide ball ginti mein nahi, par 1 run + upar ke run team ko.
- SR = run / ball x 100, poora number.

**Steps:**

1. Balls ki list banao.
2. `reduce` ya loop se har khiladi ka hisaab Map mein.
3. Overs: 6 ball ka ek.
4. `padEnd` aur `padStart` se seedhi line.

**Extra challenge:** Sabse lambi bina run ki lagataar balls batao.
