### Q20.1
```html file=index.html
<!doctype html><meta charset="utf-8">
<table border="1" cellpadding="6"><tbody id="t"></tbody></table>
<script type="module" src="app.js"></script>
```
```js file=app.js
const log = [["Riya", 90], ["Om", 35]];
const t = document.querySelector("#t");
for (const line of log) {
  const tr = t.insertRow();
  for (const x of line) tr.insertCell().textContent = x;
}
```
```shot 220
shot Table
```
### Q20.2
```html file=index.html
<!doctype html><meta charset="utf-8">
<style>.fail { color: crimson }</style>
<ul><li data-marks="90">Riya</li><li data-marks="35">Om</li></ul>
<script type="module" src="app.js"></script>
```
```js file=app.js
for (const li of document.querySelectorAll("li"))
  li.classList.toggle("fail", Number(li.dataset.marks) < 40);
```
```shot 220
shot Om laal
```
### Q20.3
```html file=index.html
<!doctype html><meta charset="utf-8">
<ul><li>A</li><li>B</li></ul>
<script type="module" src="app.js"></script>
```
```js file=app.js
const ul = document.querySelector("ul");
ul.lastElementChild.remove();
const li = document.createElement("li");
li.textContent = "Naya";
ul.prepend(li);
```
```shot 220
shot Naya upar, B gaya
```
### Q20.4
`textContent` sab ko text maanta hai. `innerHTML` HTML bana deta hai. User ka text `innerHTML` mein gaya to uska code chal sakta hai (XSS).
### Q21.1
```html file=index.html
<!doctype html><meta charset="utf-8">
<button data-x="-1">-</button> <b id="n">0</b>
<button data-x="1">+</button> <button data-x="0">reset</button>
<script type="module" src="app.js"></script>
```
```js file=app.js
let n = 0;
document.body.addEventListener("click", (e) => {
  const x = e.target.dataset.x;
  if (x === undefined) return;
  n = x === "0" ? 0 : Math.max(0, n + Number(x));
  document.querySelector("#n").textContent = n;
});
```
```shot 260
click [data-x="1"]
click [data-x="1"]
shot Do baar +
click [data-x="-1"]
click [data-x="-1"]
click [data-x="-1"]
shot Teen baar -
```
### Q21.2
```html file=index.html
<!doctype html><meta charset="utf-8">
<style>.dark { background: #111; color: #eee }</style>
<p>Namaste</p><button>Raat</button>
<script type="module" src="app.js"></script>
```
```js file=app.js
document.querySelector("button").addEventListener("click", (e) => {
  const dark = document.body.classList.toggle("dark");
  e.target.textContent = dark ? "Din" : "Raat";
});
```
```shot 220
click button
shot Dabane ke baad
```
### Q21.3
```html file=index.html
<!doctype html><meta charset="utf-8">
<input placeholder="dhoondo">
<ul><li>Chai</li><li>Coffee</li><li>Chaat</li></ul>
<script type="module" src="app.js"></script>
```
```js file=app.js
document.querySelector("input").addEventListener("input", (e) => {
  const q = e.target.value.toLowerCase();
  for (const li of document.querySelectorAll("li"))
    li.hidden = !li.textContent.toLowerCase().includes(q);
});
```
```shot 260
type input | cha
shot "cha" likha
```
### Q21.4
```html file=index.html
<!doctype html><meta charset="utf-8">
<div id="box">Main box hoon</div><p>Page</p>
<script type="module" src="app.js"></script>
```
```js file=app.js
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") document.querySelector("#box").hidden = true;
});
```
```shot 220
key Escape
shot Escape ke baad
```
Asli mein `<dialog>` element lo, usme Escape muft hai.
### Q21.5
`stopPropagation`: khabar papa tak mat jaane do. `preventDefault`: browser ka apna kaam (form reload, link kholna) mat karo.
### Q22.1
```html file=index.html
<!doctype html><meta charset="utf-8">
<form><input name="a" type="password"> <input name="b" type="password">
<button>Bhejo</button></form><p id="m"></p>
<script type="module" src="app.js"></script>
```
```js file=app.js
document.querySelector("form").addEventListener("submit", (e) => {
  e.preventDefault();
  const { a, b } = Object.fromEntries(new FormData(e.target));
  document.querySelector("#m").textContent =
    a === b ? "Theek" : "Dono password alag hain";
});
```
```shot 420
type [name=a] | aam
type [name=b] | kela
click button
shot Nahi mile
```
### Q22.2
```html file=index.html
<!doctype html><meta charset="utf-8">
<textarea></textarea>
<script type="module" src="app.js"></script>
```
```js file=app.js
const t = document.querySelector("textarea");
t.value = localStorage.getItem("draft") ?? "";
t.addEventListener("input", () => localStorage.setItem("draft", t.value));
```
```shot 260
type textarea | Pyari dadi,
open /
shot Dobara khola
```
### Q22.3
```html file=index.html
<!doctype html><meta charset="utf-8">
<textarea maxlength="100"></textarea><p id="n">100</p>
<script type="module" src="app.js"></script>
```
```js file=app.js
const n = document.querySelector("#n");
document.querySelector("textarea").addEventListener("input", (e) => {
  n.textContent = `${100 - e.target.value.length} bache`;
});
```
```shot 260
type textarea | Namaste
shot 7 likhe
```
### Q22.4
localStorage: jab tak mitao nahi. sessionStorage: tab band to gaya. Cookie: chhoti, har request ke saath **server** ko khud jaati hai, login ke liye.
### R4.1
Selector galat (`#` ya `.` bhoola), ya script page banne se pehle chali.
### R4.2
Bubbling: button ka click `li`, phir `ul` tak jaata hai. Delegation: isliye `ul` par ek hi listener se saare buttons sambhal lo.
### R4.3
Kisi aur ka code tumhare page mein chal jaana. `textContent` lo, `innerHTML` mein user ka text kabhi nahi, server par CSP header.
### R4.4
`target`: jis par sach mein click hua. `currentTarget`: jis par listener laga hai.
### R4.5
```js norun
b.addEventListener("click", () => {
  b.disabled = true;
  setTimeout(() => (b.disabled = false), 3000);
});
```
### P4
```html file=index.html
<!doctype html>
<meta charset="utf-8">
<style>
  body { font: 16px sans-serif; margin: 12px }
  li { display: flex; gap: 12px; margin: 6px 0 }
  li span { width: 70px }
  .bar { background: #3b82f6; color: #fff; padding: 2px 6px; margin: 3px 0;
         white-space: nowrap }
</style>
<form id="f">
  <input name="kya" size="8" placeholder="kya" required>
  <input name="rs" type="number" min="1" placeholder="rs" required>
  <select name="type"><option>khana<option>safar<option>padhai</select>
  <button>Jodo</button>
</form>
Dikhao: <select id="chhaanto">
  <option>sab<option>khana<option>safar<option>padhai</select>
<ul id="list" style="padding:0"></ul>
<b id="kul"></b>
<div id="graph"></div>
<script type="module" src="app.js"></script>
```
```js file=store.js
let data = JSON.parse(localStorage.getItem("kharcha") ?? "[]");
const bachao = () => localStorage.setItem("kharcha", JSON.stringify(data));

export const sab = () => data;
export function jodo(kya, rs, type) {
  data = [...data, { id: crypto.randomUUID(), kya, rs, type }];
  bachao();
}
export function hatao(id) {
  data = data.filter((x) => x.id !== id);
  bachao();
}
```
```js file=app.js
import { sab, jodo, hatao } from "./store.js";
const $ = (s) => document.querySelector(s);
const el = (tag, text, more = {}) =>
  Object.assign(document.createElement(tag), { textContent: text }, more);

function dikhao() {
  const type = $("#chhaanto").value;
  const list = sab().filter((x) => type === "sab" || x.type === type);
  $("#list").replaceChildren(...list.map((x) => {
    const li = el("li", "");
    const b = el("button", "x");
    b.dataset.id = x.id;
    li.append(el("span", x.kya), el("span", x.rs), el("span", x.type), b);
    return li;
  }));
  const kul = list.reduce((k, x) => k + x.rs, 0);
  $("#kul").textContent = `Kul: ${kul} rupaye`;

  const dher = Object.groupBy(list, (x) => x.type);          // extra
  $("#graph").replaceChildren(...Object.entries(dher).map(([t, l]) => {
    const rs = l.reduce((k, x) => k + x.rs, 0);
    const d = el("div", `${t} ${rs}`, { className: "bar" });
    d.style.width = `${(rs / kul) * 80}%`;
    return d;
  }));
}

$("#f").addEventListener("submit", (e) => {
  e.preventDefault();
  const { kya, rs, type } = Object.fromEntries(new FormData(e.target));
  jodo(kya.trim(), Number(rs), type);
  e.target.reset();
  dikhao();
});
$("#list").addEventListener("click", (e) => {
  if (!e.target.dataset.id) return;
  hatao(e.target.dataset.id);
  dikhao();
});
$("#chhaanto").addEventListener("change", dikhao);
dikhao();
```
```shot 460
type [name=kya] | chai
type [name=rs] | 15
key Enter
type [name=kya] | bus
type [name=rs] | 20
js document.querySelector('[name=type]').value = 'safar'; undefined
click form button
shot Do kharche
js const s = document.querySelector('#chhaanto'); s.value = 'khana'; s.dispatchEvent(new Event('change')); undefined
shot Sirf khana
open /
shot Page dobara khola
```
