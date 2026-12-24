// node shot.mjs JOB.json : serves a folder, opens it in headless Chrome, runs simple actions, saves screenshots.
import { spawn } from 'node:child_process'
import { createServer } from 'node:http'
import { readFileSync, existsSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { join, extname } from 'node:path'
import { tmpdir } from 'node:os'
import { pathToFileURL } from 'node:url'
const job = JSON.parse(readFileSync(process.argv[2], 'utf8'))
const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml' }
const api = existsSync(join(job.dir, 'server.mjs')) ? (await import(pathToFileURL(join(job.dir, 'server.mjs')))).default : null
let base = job.url, srv
if (!base) {
  srv = createServer(async (q, r) => {
    const p = decodeURIComponent(q.url.split('?')[0]); const f = join(job.dir, p === '/' ? 'index.html' : p)
    if (api && await api(q, r)) return
    if (!p.includes('..') && existsSync(f) && extname(f)) { r.writeHead(200, { 'content-type': (types[extname(f)] ?? 'text/plain') + '; charset=utf-8' }); return r.end(readFileSync(f)) }
    if (job.spa && !extname(p)) { r.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); return r.end(readFileSync(join(job.dir, 'index.html'))) }
    r.writeHead(404); r.end()
  }).listen(0, '127.0.0.1')
  await new Promise(ok => srv.on('listening', ok)); base = `http://127.0.0.1:${srv.address().port}`
}
const prof = mkdtempSync(join(tmpdir(), 'shot-'))
const ch = spawn(job.chrome, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${prof}`, '--no-first-run', '--disable-extensions', '--disable-background-networking', '--hide-scrollbars', '--lang=en-IN', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] })
const out = { console: [], errors: [], shots: [] }
const sleep = ms => new Promise(ok => setTimeout(ok, ms))
const stop = setTimeout(() => { ch.kill('SIGKILL'); console.log(JSON.stringify({ ...out, errors: [...out.errors, 'browser timeout'] })); process.exit(1) }, 40000)
try {
  const port = await new Promise((ok, no) => { let b = ''; ch.stderr.on('data', d => { b += d; const m = b.match(/127\.0\.0\.1:(\d+)/); if (m) ok(m[1]) }); ch.on('exit', () => no(Error('chrome exit ' + b.slice(-300)))) })
  const page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(p => p.type === 'page')
  const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(ok => ws.onopen = ok)
  const open = new Set(); let id = 0, last = Date.now(); const wait = new Map()
  const send = (method, params = {}) => new Promise((ok, no) => { wait.set(++id, [ok, no]); ws.send(JSON.stringify({ id, method, params })) })
  ws.onmessage = e => {
    const m = JSON.parse(e.data)
    if (m.id) { const [ok, no] = wait.get(m.id); wait.delete(m.id); return m.error ? no(Error(m.error.message)) : ok(m.result) }
    if (m.method === 'Runtime.consoleAPICalled' && !/React DevTools/.test(m.params.args[0]?.value)) out.console.push(String(m.params.args[0]?.value).startsWith('%o') ? 'React: ' + (m.params.args.find(a => a.subtype === 'error')?.description ?? '').split('\n')[0] : m.params.args.map(a => a.value ?? a.description ?? JSON.stringify(a.preview?.properties)).join(' '))
    if (m.method === 'Runtime.exceptionThrown') out.errors.push((m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text).split('\n')[0])
    if (m.method === 'Network.requestWillBeSent') { open.add(m.params.requestId); last = Date.now() }
    if (m.method === 'Network.loadingFinished' || m.method === 'Network.loadingFailed') { open.delete(m.params.requestId); last = Date.now() }
    if (m.method === 'Page.javascriptDialogOpening') { out.console.push(`[${m.params.type}] ${m.params.message}`); send('Page.handleJavaScriptDialog', { accept: true, promptText: 'Riya' }) }
  }
  const js = async x => { const r = await send('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true, userGesture: true }); if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description?.split('\n')[0] ?? 'js'); return r.result.value }
  const idle = async (ms = 120) => { const end = Date.now() + 8000; while (Date.now() < end && (open.size > 0 || Date.now() - last < ms)) await sleep(25) }
  const spot = async sel => { const q = JSON.stringify(sel); const p = await js(`(() => { let s = ${q}, e; if (s.startsWith('=')) e = [...document.querySelectorAll('button,a,label,summary,li,option,td,span')].find(x => x.textContent.trim() === s.slice(1)); else { const l = [...document.querySelectorAll(s)]; e = l.find(x => x.getClientRects().length) ?? l[0] } if (!e) return null; e.scrollIntoView({block:'nearest'}); const b = e.getBoundingClientRect(); return [b.x + b.width / 2, b.y + b.height / 2] })()`); if (!p) throw Error('not found: ' + sel); return p }
  for (const d of ['Page', 'Runtime', 'Network']) await send(d + '.enable')
  await send('Emulation.setDeviceMetricsOverride', { width: job.w, height: job.h, deviceScaleFactor: 2, mobile: false })
  const go = async u => { await send('Page.navigate', { url: base + u }); await sleep(80); for (let i = 0; i < 200 && await js('document.readyState').catch(() => '') !== 'complete'; i++) await sleep(25); await idle(200) }
  await go(job.path ?? '/')
  const shot = async label => {
    await js('document.fonts.ready.then(() => 1)'); await sleep(60)
    let h = job.fit ? Math.min(900, Math.max(60, await js(`Math.ceil(Math.max(...[...document.body.querySelectorAll('*')].filter(e => e.getClientRects().length && !e.parentElement?.closest('[style*="overflow"]') && getComputedStyle(e).display !== 'none').map(e => e.getBoundingClientRect().bottom), 40) + scrollY + 12)`))) : job.h
    const r = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: job.fit, clip: job.fit ? { x: 0, y: 0, width: job.w, height: h, scale: 1 } : undefined })
    out.shots.push([label, r.data])
  }
  for (const line of job.steps) {
    const [, cmd, rest] = line.match(/^(\w+)\s*(.*)$/)
    if (cmd === 'shot') { await idle(); await shot(rest) }
    else if (cmd === 'wait') await sleep(+rest)
    else if (cmd === 'open') await go(rest)
    else if (cmd === 'js') out.console.push(...[await js(rest)].filter(x => x !== undefined).map(String))
    else if (cmd === 'key') { const c = { Enter: 13, Tab: 9, Escape: 27, Backspace: 8, ArrowDown: 40, ArrowUp: 38 }[rest]; await send('Input.dispatchKeyEvent', { type: 'keyDown', key: rest, code: rest, windowsVirtualKeyCode: c, text: rest === 'Enter' ? '\r' : undefined }); await send('Input.dispatchKeyEvent', { type: 'keyUp', key: rest, code: rest, windowsVirtualKeyCode: c }); await sleep(40) }
    else {
      const [sel, ...t] = cmd === 'type' ? rest.split(' | ') : [rest]; const [x, y] = await spot(sel)
      await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y })
      if (cmd !== 'hover') for (const type of ['mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 })
      if (cmd === 'type') { await js(`document.activeElement.select?.()`); await send('Input.insertText', { text: t[0] }) }
      await sleep(60); await idle(60)
    }
  }
} catch (e) { out.errors.push('RUNNER ' + e.message) }
clearTimeout(stop); const gone = new Promise(ok => ch.on('exit', ok)); ch.kill(); await Promise.race([gone, sleep(3000)]); srv?.close(); srv?.closeAllConnections()
try { rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 }) } catch {}
writeFileSync(process.argv[2] + '.out', JSON.stringify(out)); process.exit(0)
