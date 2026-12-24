// node pagecheck.mjs page.html outdir key : opens every topic, search, levels, saved progress, phone width, dark mode
import { createRequire } from "node:module"; import { spawn } from "node:child_process"; import fs from "node:fs"; import path from "node:path";
const require = createRequire(import.meta.url); const WebSocket = globalThis.WebSocket ?? require("./js/node_modules/ws");
const [page, out, key] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const prof = fs.mkdtempSync(path.join(out, "p-"));
const c = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${prof}`, "--no-first-run", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const ws0 = await new Promise(r => { let b = ""; c.stderr.on("data", d => { b += d; const m = b.match(/ws:\/\/\S+/); if (m) r(m[0]); }); });
const port = new URL(ws0).port; const t = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x => x.type === "page");
const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
let id = 0; const wait = {}, errors = [];
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) { wait[d.id](d); delete wait[d.id]; } else if (d.method === "Runtime.exceptionThrown") errors.push(d.params.exceptionDetails.exception?.description); else if (d.method === "Log.entryAdded") errors.push(d.params.entry.text); };
const send = (method, params = {}) => new Promise(r => { wait[++id] = r; ws.send(JSON.stringify({ id, method, params })); });
const js = async e => { const r = (await send("Runtime.evaluate", { expression: e, returnByValue: true, awaitPromise: true })).result; if (r.exceptionDetails) errors.push(r.exceptionDetails.exception?.description); return r.result?.value; };
const shot = async n => fs.writeFileSync(path.join(out, n + ".png"), Buffer.from((await send("Page.captureScreenshot")).result.data, "base64"));
const sleep = ms => new Promise(r => setTimeout(r, ms));
const size = (w, h) => send("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile: w < 600 });
for (const d of ["Page", "Runtime", "Log"]) await send(d + ".enable");
const go = async () => { await send("Page.navigate", { url: "file://" + encodeURI(path.resolve(page)) }); await sleep(900); };
await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }] }); await size(1300, 900); await go(); await shot("1-light");
console.log("topics", await js("order.length"), "opened", await js(`(()=>{let n=0;for(const i of order){open(i);if(document.querySelector('#dBody .kahani')&&document.querySelector('#dBody').scrollWidth<=document.querySelector('#dBody').clientWidth)n++;else console.log(i)}close();return n})()`));
await js("open(order[Math.floor(order.length/4)])"); await sleep(300); await shot("2-panel"); await js("close()");
for (const q of ["lora", "gradient", "zzzz"]) console.log("search", q, await js(`(()=>{const q=document.querySelector('#q');q.value='${q}';q.dispatchEvent(new Event('input'));return [...document.querySelectorAll('.topic')].filter(b=>b.offsetParent).length})()`));
await js("q=document.querySelector('#q');q.value='';q.dispatchEvent(new Event('input'))");
const old = fs.existsSync("roadmap-old.json") && key.startsWith("ai") ? Object.keys(JSON.parse(fs.readFileSync("roadmap-old.json"))) : null;
if (old) { await js(`localStorage.setItem('${key}', '${JSON.stringify(Object.fromEntries(old.map(i => [i, "done"])))}')`); await go(); console.log("old ticks kept:", await js("document.querySelectorAll('.topic[data-s=done]').length"), "of", old.length); await js("localStorage.clear()"); }
await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: "dark" }] }); await go(); await js("open(order[40])"); await sleep(300); await shot("3-dark");
await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }] }); await size(390, 800); await go(); await shot("4-phone"); console.log("phone overflow px", await js("document.documentElement.scrollWidth-innerWidth")); await js("open(order[24])"); await sleep(300); await shot("5-phone-panel");
console.log("errors", errors); ws.close(); c.kill(); await sleep(300); fs.rmSync(prof, { recursive: true, force: true });
