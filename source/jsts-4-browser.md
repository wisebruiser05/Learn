# Part 4: Browser

## 20. DOM: page ka ped

### Kahani
Ghar ka naksha ek **ped** hai: ghar → kamra → almari → khaana. Browser bhi HTML ko ped banata hai. JS us ped par chadh kar koi bhi patta badal sakti hai. Yeh ped **DOM** hai.

### Matlab kya hai
- `document.querySelector(".card")` = pehla jo mile. `querySelectorAll` = saare.
- `.textContent` = andar ka text. `.classList.add/remove/toggle`.
- `document.createElement("li")`, `ul.append(li)`, `li.remove()`.
- `.dataset.id` = HTML ka `data-id`.

### Code
```html file=index.html
<!doctype html>
<meta charset="utf-8">
<style>
  body { font: 16px sans-serif; margin: 12px }
  .mehnga { color: crimson; font-weight: bold }
</style>
<h3>Dukaan</h3>
<ul id="list"></ul>
<p id="kul"></p>
<script type="module" src="app.js"></script>
```

```js file=app.js
const saaman = [
  { naam: "Pen", rs: 10 },
  { naam: "Bag", rs: 500 },
  { naam: "<b>Copy</b>", rs: 40 },
];
const ul = document.querySelector("#list");
for (const s of saaman) {
  const li = document.createElement("li");
  li.textContent = `${s.naam}: ${s.rs}`;
  li.classList.toggle("mehnga", s.rs > 100);
  ul.append(li);
}
const kul = saaman.reduce((k, s) => k + s.rs, 0);
document.querySelector("#kul").textContent = `Kul ${kul} rupaye`;
```

```shot 380
shot Page khulte hi
```

### Line by line
- `li` pehle hawa mein bana, `append` se page par aaya.
- `toggle("mehnga", shart)` = sach ho to class lagao.
- `<b>Copy</b>` waise hi text dikha. `textContent` HTML nahi chalata, isliye **surakshit**.
- `type="module"` se script page banne ke baad chalti hai.

### Galti mat karna
User ka likha text `innerHTML` mein mat daalo. Koi `<img onerror=...>` likh kar doosre ke browser mein apna code chala dega. Is hamle ka naam **XSS** hai. Aur element na mile to `null`: `Cannot read properties of null` matlab selector galat ya script pehle chal gayi.

### Yaad rakho
Dhoondo, badlo, jodo. User ka text sirf `textContent`.

### Practice
Q20.1 Array se table banao: naam aur marks.
Q20.2 40 se kam marks wali line laal karo.
Q20.3 List ka aakhri item hatao aur sabse upar naya jodo.
Q20.4 `textContent` aur `innerHTML` mein farak, khatre ke saath.

## 21. Events: ghanti baji

### Kahani
Darwaze ki ghanti baji to tum uthe. Pehle se tay tha: "ghanti baje to kholna." `addEventListener("click", kaam)` = ghanti ke saath kaam jodna.

### Matlab kya hai
- `click`, `input`, `submit`, `keydown`.
- Function ko **event** object milta hai: `e.target` (kis par hua), `e.key`.
- **Bubbling** = button par click, phir uske papa par, phir dada par.
- **Delegation** = har bachche par nahi, ek hi papa par suno.

### Code
```html file=index.html
<!doctype html>
<meta charset="utf-8">
<style>
  body { font: 16px sans-serif; margin: 12px }
  li { margin: 4px }
</style>
<button id="jodo">Naya kaam</button>
<ul id="list"></ul>
<script type="module" src="app.js"></script>
```

```js file=app.js
const ul = document.querySelector("#list");
let n = 0;
document.querySelector("#jodo").addEventListener("click", () => {
  const li = document.createElement("li");
  li.append(`Kaam ${++n} `);
  const b = document.createElement("button");
  b.textContent = "x";
  b.dataset.kaam = "hatao";
  li.append(b);
  ul.append(li);
});

ul.addEventListener("click", (e) => {
  if (e.target.dataset.kaam === "hatao") {
    console.log("hataya:", e.target.closest("li").firstChild.data);
    e.target.closest("li").remove();
  }
});
```

```shot 300
click #jodo
click #jodo
click #jodo
shot 3 baar dabaya
click li:nth-child(2) button
shot Doosra hataya
```

### Line by line
- `ul` par ek hi listener. Baad mein bane buttons par bhi chalta hai!
- `closest("li")` = upar chadhte hue pehla `li`.

### Galti mat karna
`addEventListener("click", kaam())` mat likho. Bracket lagaya to turant chal gaya. Sirf naam do: `kaam`. Aur loop mein hazaar listener ki jagah delegation.

### Yaad rakho
Ghanti ka naam, phir kaam. Papa par suno.

### Practice
Q21.1 Counter: +, -, reset. Zero se neeche na jaye.
Q21.2 Dark mode button, body ki class toggle kare.
Q21.3 Type karte hi list chhaanto (`input` event).
Q21.4 `Escape` dabane par box band ho.
Q21.5 `stopPropagation` aur `preventDefault` mein farak?

## 22. Forms aur localStorage

### Kahani
Form bhara, bheja, page **reload**, sab gayab! Pehle use roko. Aur kaam diary mein likh lo taaki kal bhi mile: **localStorage** browser ki diary hai.

### Matlab kya hai
- `submit` event + `e.preventDefault()` = reload roko.
- `new FormData(form)` = saare khaane ek saath.
- HTML ke apne check: `required`, `min`, `type="email"`.
- `localStorage.setItem/getItem`, sirf **text**. Object ke liye JSON.

### Code
```html file=index.html
<!doctype html>
<meta charset="utf-8">
<style>
  body { font: 16px sans-serif; margin: 12px }
  input { width: 90px }
</style>
<form id="f">
  <input name="naam" placeholder="naam" required>
  <input name="umar" type="number" min="5" max="100"
         placeholder="umar" required>
  <button>Jodo</button>
</form>
<ol id="list"></ol>
<script type="module" src="app.js"></script>
```

```js file=app.js
const log = JSON.parse(localStorage.getItem("log") ?? "[]");
const ol = document.querySelector("#list");

function dikhao() {
  ol.replaceChildren(...log.map((x) => {
    const li = document.createElement("li");
    li.textContent = `${x.naam}, ${x.umar} saal`;
    return li;
  }));
}

document.querySelector("#f").addEventListener("submit", (e) => {
  e.preventDefault();
  const { naam, umar } = Object.fromEntries(new FormData(e.target));
  log.push({ naam: naam.trim(), umar: Number(umar) });
  localStorage.setItem("log", JSON.stringify(log));
  e.target.reset();
  dikhao();
});
dikhao();
```

```shot 330
type [name=naam] | Riya
type [name=umar] | 10
key Enter
type [name=naam] | Aman
type [name=umar] | 11
key Enter
shot Do naam jode
open /
shot Page dobara khola, phir bhi yaad!
```

### Line by line
- Form se sab **text** aata hai, isliye `Number(umar)`.
- `replaceChildren` = purana hatao, naya rakho. Data badla to poora dobara dikhao. React ki soch bhi yahi hai!

### Galti mat karna
localStorage mein password ya token mat rakho, page ki koi bhi script padh sakti hai. Aur browser ka check hacker hata sakta hai, server par bhi jaancho.

### Yaad rakho
preventDefault, FormData, JSON mein diary.

### Practice
Q22.1 Password aur "dobara password" na milein to error dikhao.
Q22.2 Likhte-likhte draft bachao, page kholo to wapas.
Q22.3 Kitne akshar bache (100 mein se) live dikhao.
Q22.4 localStorage, sessionStorage, cookie: farak?

## Revision Test 4

R4.1 `querySelector` ne `null` diya. Do wajah.
R4.2 Bubbling aur delegation, ek example.
R4.3 XSS kya hai, kaise bachein?
R4.4 `e.target` aur `e.currentTarget`?
R4.5 Ek button jo dabane par 3 second ke liye band ho jaye.

## Project 4: Kharcha Diary

**Goal:** Roz ka kharcha likho, category se chhaanto, total dekho. Page band karo, sab yaad rahe.

**Kaise dikhega:**

```text
[chai] [15] [khana v] (Jodo)
Dikhao: [sab v]
chai  15  khana   x
bus   20  safar   x
Kul: 35 rupaye
```

**Niyam:**

- Data ek array mein, page usi se banta hai. Page se data kabhi mat padho.
- `store` ka hissa aur `dikhao` ka hissa alag.
- User ka text sirf `textContent`.

**Steps:**

1. HTML aur form.
2. Array, jodo, hatao, dikhao.
3. localStorage.
4. Chhaanto.

**Extra challenge:** Har category ka total chhote bar graph mein (sirf `div` ki chaudai).
