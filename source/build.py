"""Builds the PDFs from the .md files in this folder.

Tools live in .tools/ (Python venv, Node, Maven, databases); also needs a JDK
and Google Chrome.  Run:  .tools/venv/bin/python build.py agents java ...
  --fresh  run every example again (otherwise unchanged chapters are reused)
  --check  run the examples and checks, but make no PDF
  --part=10,11  check only these parts (<book>-10-*.md, <book>-hints-10.md); makes no PDF
  --out=X  put the PDFs in folder X
Every ```python block is really executed; its real output goes in the book.

Block types:
  ```python            run, show output      ```python fail   must raise an error
  ```python norun      only show             ```python pytest run with pytest
  ```python input=a|b  answers for input()   ```python file=x.py  save as x.py, show
  ```python app        FastAPI main.py       ```try           requests sent to that app
  ```sh                run commands, show output (norun / fail)
  any `lib=x`          shared file, available in every chapter of the book
  ```redis             redis-cli commands (`start` = only start the server)
  ```ml                Python with ML libraries (.tools/ml); `fig` shows the plots
  ```vsh               like sh, plus venv tools, redis, terraform
  ```spring            class of the Spring project in src/, config files go in res/
  ```java  ```js  ```ts  take the same norun / fail / file= flags
"""
import atexit, base64, hashlib, html, inspect, json, os, re, shlex, shutil, socket, subprocess, sys, tempfile, textwrap, time
from concurrent.futures import ThreadPoolExecutor
from threading import Lock, Semaphore, local
from pathlib import Path
import markdown, pymupdf
import pygments
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer, get_lexer_by_name

def highlight(*a):
    return pygments.highlight(*a).replace('<span class="err">', "<span>")   # .err is our red error box

HERE = Path(__file__).resolve().parent
OUT = Path(next((a[6:] for a in sys.argv if a.startswith("--out=")), HERE.parent)).resolve()
TOOLS = HERE / ".tools"
CACHE = TOOLS / "cache"
FRESH, CHECK = "--fresh" in sys.argv, "--check" in sys.argv
NODE = TOOLS / "node/bin/node"
JS = TOOLS / "js/node_modules"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
MAXW = 80      # code lines
MAXOUT = 100   # output lines (longer than 74 wraps on the page)
class Problems(list):
    """Also notes each problem for the chapter being built in this thread."""
    def append(self, p):
        super().append(p)
        if hasattr(HEREIN, "problems"): HEREIN.problems.append(p)
HEREIN = local()
problems, stats = Problems(), {"run": 0, "fail": 0, "pytest": 0, "requests": 0}
LOCK = Lock()
QID = r"(?:Q\d+\.\d+|R\d+\.\d+|P\d+)"

RUNNER = '''
import builtins, sys, runpy
ans = iter(ANSWERS)
def fake(prompt=""):
    a = next(ans); print(f"{prompt}{a}"); return a
if ANSWERS: builtins.input = fake
sys.path.insert(0, ".")
runpy.run_path("prog.py", run_name="__main__")
'''
TRY = '''
import json, sys, importlib
sys.path.insert(0, ".")
from fastapi.testclient import TestClient
app = importlib.import_module("main").app
with TestClient(app, raise_server_exceptions=False) as c:
    for line in LINES:
        head, *extra = line.split(" | ")
        method, url, *body = head.split(" ", 2)
        kw = {"headers": dict(e.split(": ", 1) for e in extra)}
        if body and body[0].startswith("form "):
            kw["data"] = dict(p.split("=") for p in body[0][5:].split("&"))
        elif body:
            kw["json"] = json.loads(body[0])
        r = c.request(method, url, **kw)
        try: t = json.dumps(r.json(), ensure_ascii=False) if r.content else "(khali)"
        except ValueError: t = r.text
        if len(t) > 66: t = json.dumps(r.json(), indent=2, ensure_ascii=False)
        print(">>> " + line); print(r.status_code, t); print()
'''

def count(k, n=1):
    with LOCK: stats[k] = stats.get(k, 0) + n
    if hasattr(HEREIN, "stats"): HEREIN.stats[k] = HEREIN.stats.get(k, 0) + n

def sh(args, cwd, more={}, limit=60, stdin=None):
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "NO_COLOR": "1", "PYTHONWARNINGS": "ignore",
           "PATH": f"{TOOLS}/node/bin:{TOOLS}/maven/bin:" + os.environ["PATH"], "NODE_PATH": str(JS),
           "FASTEMBED_CACHE_PATH": str(TOOLS / "models"), "TIKTOKEN_CACHE_DIR": str(TOOLS / "tiktoken"), "HF_HUB_OFFLINE": "1", "HAYSTACK_TELEMETRY_ENABLED": "False", **DBENV.get(str(cwd), {}), **more}
    try: return subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True, timeout=limit, input=stdin)
    except subprocess.TimeoutExpired: return subprocess.CompletedProcess(args, 124, "", f"TIMEOUT: more than {limit} seconds")

PRIVATE = re.compile("|".join(re.escape(x) for x in {socket.gethostname(), socket.gethostname().split(".")[0], Path.home().name} if len(x) > 3), re.I)

def box(label, text, cls):
    if PRIVATE.search(text): problems.append(f"{label}: private computer or user name in output: {PRIVATE.search(text)[0]}")
    if text.count("\n") > 90: problems.append(f"{label}: very long output, {text.count(chr(10))} lines: {text[:60]!r}")
    return f'<div class="{cls}"><span class="lab">{label}</span><pre>{html.escape(text)}</pre></div>'

def show(code, lang, label="Code"):
    return f'<div class="code"><span class="lab">{html.escape(re.sub(r"^(res|src)/", "", label))}</span>' + highlight(code, get_lexer_by_name({"spring": "java", "mongo": "js", "sql": "postgres"}.get(lang, lang)), HtmlFormatter(cssclass="hl")) + "</div>"

def finish(shown, r, flags, where, err=None):
    """Shared ending for every non-Python runner: output box, error box, checks."""
    out = r.stdout.rstrip()
    for ln in out.split("\n"):
        if len(ln) > MAXOUT: problems.append(f"{where}: long output ({len(ln)}): {ln[:50]}")
    res = shown + (box("Output", out, "out") if out else "")
    if flags == "fail":
        count("fail")
        if r.returncode == 0: problems.append(f"{where}: expected an error, got none")
        return res + box("Error", err or r.stderr.strip().split("\n")[0], "err")
    count("run")
    if r.returncode: problems.append(f"{where}: crashed: {(r.stderr or r.stdout)[-500:]}")
    if not out: problems.append(f"{where}: no output")
    return res

def save_file(flags, code, cwd):
    p = Path(cwd, flags[5:]); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(code + "\n")

# ---- runners: one per language
def run_java(lang, flags, code, cwd, where):
    if flags.startswith("file="):
        save_file(flags, code, cwd); return show(code, "java", flags[5:])
    if flags == "norun": return show(code, "java")
    m = re.search(r"^(?:public )?(?:final )?class (\w+)[^{]*\{(?:(?!^\}).)*?void main\(", code, flags=re.M | re.S)
    if flags == "junit": m = re.search(r"^class (\w+)", code, flags=re.M)
    name = (m[1] if m else "Main") + ".java"
    Path(cwd, name).write_text(code + "\n")
    base = ["java", "-Xshare:auto", "-XX:TieredStopAtLevel=1", "-XX:+EnableDynamicAgentLoading", "--enable-native-access=ALL-UNNAMED"]
    # jars-log has Logback in place of slf4j-nop, for chapters that use it
    jars = f"{TOOLS}/jars-log/*" if "logback" in code or Path(cwd, "logback.xml").exists() else f"{TOOLS}/jars/*"
    if flags == "junit":
        c = sh(["javac", "-d", "out", "-cp", jars, *sorted(str(p.relative_to(cwd)) for p in Path(cwd).rglob("*.java"))], cwd)
        r = sh(base + ["-cp", f"out:{jars}", "org.junit.platform.console.ConsoleLauncher", "execute", "--scan-classpath=out", "--disable-banner", "--disable-ansi-colors", "--details=tree", "--details-theme=ascii"], cwd) if not c.returncode else c
        tree = [l for l in r.stdout.split("\n") if re.match(r"\s*[|'+].*(\[OK\]|\[X\])", l) and "JUnit " not in l]
        n = {k: int((re.search(rf"(\d+) tests {k}", r.stdout) or [0, 0])[1]) for k in ("successful", "failed")}
        r.stdout = "\n".join(tree + [f"{n['successful']} pass, {n['failed']} fail"])
        return finish(show(code, "java", name), r, "", where)
    typed = flags[6:].replace("|", "\n") + "\n" if flags.startswith("input=") else None
    r = sh(base + ["-cp", jars, name], cwd, stdin=typed)
    if typed: return finish(show(code, "java", name) + box("Tumne likha", typed.rstrip(), "term"), r, "", where)
    err = None
    if flags == "fail":
        lines = [l for l in r.stderr.split("\n") if l.strip()]
        hit = next((l for l in lines if "error:" in l or "Exception" in l or "Error" in l), "")
        err = re.sub(r'^.*?: error:', 'error:', hit).replace('Exception in thread "main" ', "")
    return finish(show(code, "java", name), r, flags, where, err)

def run_js(lang, flags, code, cwd, where):
    if flags.startswith("file="):
        save_file(flags, code, cwd); return show(code, lang, flags[5:])
    if flags == "norun": return show(code, lang)
    nm = Path(cwd, "node_modules")
    if not nm.exists(): nm.symlink_to(JS)
    f = Path(cwd, "prog.mjs" if lang == "js" else "prog.ts"); f.write_text(code + "\n")
    err = None
    if lang == "ts":
        t = sh([str(NODE), str(JS / "typescript/bin/tsc"), "--noEmit", "--strict", "--target", "esnext", "--module", "esnext", "--moduleResolution", "bundler",
                "--moduleDetection", "force", "--skipLibCheck", "--allowImportingTsExtensions", "--types", "node", "prog.ts"], cwd)
        if flags == "fail":
            t.stdout, err = "", (t.stdout.strip() or t.stderr.strip()).split("\n")[0]
            err = re.sub(r"^prog\.ts\((\d+),\d+\): ", r"Line \1: ", err)
            return finish(show(code, "ts"), t, flags, where, err)
        if t.returncode: problems.append(f"{where}: type error: {t.stdout[-400:]}")
        b = sh([str(JS / ".bin/esbuild"), "prog.ts", "--bundle", "--packages=external", "--platform=node", "--format=esm", "--outfile=prog.mjs", "--log-level=error"], cwd)
        if b.returncode: problems.append(f"{where}: esbuild: {b.stderr[-300:]}")
    r = sh([str(NODE), "--no-warnings", "prog.mjs"], cwd)
    if flags == "fail":
        err = next((l for l in r.stderr.split("\n") if re.match(r"\w*Error", l)), None)
    return finish(show(code, lang), r, flags, where, err)

def run_sh(lang, flags, code, cwd, where):
    """Runs shell commands one by one and shows them with their output."""
    if flags == "norun": return box("Terminal", code, "term")
    home = Path(cwd, ".home"); home.mkdir(exist_ok=True)
    if (Path(cwd, "package.json").exists() or any(Path(cwd).glob("*.ts"))) and not Path(cwd, "node_modules").exists(): Path(cwd, "node_modules").symlink_to(JS)
    steps = re.sub(r"\\\n", "\x00", code).split("\n")
    body = "".join(f"printf '%s\\n' {shlex.quote('$ ' + c.replace(chr(0), chr(92) + chr(10)))}\n{c.replace(chr(0), ' ')}\n" for c in steps if c.strip())
    Path(cwd, ".run.sh").write_text(body)
    d = "2026-01-05T10:00:00+0530"
    env = {"HOME": str(home), "npm_config_offline": "true", "npm_config_update_notifier": "false", "GIT_AUTHOR_DATE": d, "GIT_COMMITTER_DATE": d, "GIT_CONFIG_NOSYSTEM": "1", "GIT_PAGER": "cat", "MAVEN_ARGS": f"-o -B -ntp -Dstyle.color=never -Dmaven.repo.local={TOOLS}/m2", "LC_ALL": "en_US.UTF-8"}
    r = sh(["bash", "-c", f"set -{'' if flags == 'fail' else 'e'}u; exec 2>&1; . ./.run.sh"] if flags != "fail" else ["bash", "-c", "exec 2>&1; . ./.run.sh"], cwd, env)
    count("fail" if flags == "fail" else "run")
    if r.returncode and flags != "fail": problems.append(f"{where}: shell failed: {r.stdout[-400:]}")
    if flags != "fail" and re.search(r"Tests +(no tests|.*failed)|^ℹ (fail [1-9]|tests 0)", r.stdout, flags=re.M): problems.append(f"{where}: tests failed: {r.stdout[-300:]}")
    r.stdout = re.sub(r"(?m)^( ✓ .*) \d+ms$", r"\1", r.stdout)
    r.stdout = re.sub(r" \(\d+(\.\d+)?ms\)|^. duration_ms.*\n?", "", r.stdout, flags=re.M)   # test times change every run
    out = r.stdout.rstrip().replace(str(Path(cwd).resolve()), "/Users/riya/kaam").replace(cwd, "/Users/riya/kaam")
    for ln in out.split("\n"):
        if len(ln) > MAXOUT: problems.append(f"{where}: long output ({len(ln)}): {ln[:50]}")
    return box("Terminal", out, "term")

SPRING_GATE = Semaphore(4)   # each app is a JVM of about 250 MB
FEATURES = {"validation": r"jakarta\.validation", "jpa": r"jakarta\.persistence|data\.jpa|JdbcClient", "flyway": r"db/migration",
            "security": r"springframework\.security", "actuator": r"management\.|micrometer|actuate|boot\.health", "cache": r"cache\.annotation", "jms": r"\.jms\.",
            "openapi": r"springdoc|io\.swagger", "redis": r"data\.redis|spring\.session", "oauthclient": r"oauth2\.client|oauth2Login",
            "prometheus": r"PrometheusMeterRegistry|include=[^\n]*prometheus", "tracing": r"micrometer\.tracing|management\.tracing"}

def spring_start(cwd):
    """Compiles the chapter's Spring project. Returns the java command, or the compiler's result if that failed."""
    src = sorted(str(p.relative_to(cwd)) for p in Path(cwd, "src").rglob("*.java"))
    res = [p for p in Path(cwd, "res").rglob("*") if p.is_file()]
    text = "\n".join([Path(cwd, s).read_text() for s in src] + [str(p) + p.read_text() for p in res])
    jars = []
    for f in ["web"] + [f for f, rx in FEATURES.items() if re.search(rx, text)]:
        jars += [j for j in (TOOLS / f"spring/{f}.txt").read_text().strip().split(":") if j not in jars and "/junit-" not in j]
    cp = f"out:res:{TOOLS}/jars/junit-platform-console-standalone-6.1.3.jar:" + ":".join(jars)
    # listeners and schedulers keep an app alive: RunOnce closes it when the runners are done
    Path(cwd, "RunOnce.java").write_text("public class RunOnce { public static void main(String[] a) { System.exit(org.springframework.boot.SpringApplication.exit(org.springframework.boot.SpringApplication.run(com.riya.dukaan.App.class, a))); } }")
    c = sh(["javac", "-parameters", "-proc:none", "-nowarn", "-d", "out", "-cp", cp, *src, "RunOnce.java"], cwd)
    base = ["java", "-Xmx256m", "-XX:+UseSerialGC", "-XX:TieredStopAtLevel=1", "-Xshare:auto", "-XX:+EnableDynamicAgentLoading", "--enable-native-access=ALL-UNNAMED",
            "--sun-misc-unsafe-memory-access=allow", "-Duser.timezone=Asia/Kolkata", "-cp", cp]
    return c, base

SPRING_OPTS = ["--spring.main.banner-mode=off", "--logging.level.root=OFF"]

def run_spring(lang, flags, code, cwd, where):
    """file=X.java saves a class; app also starts the program without web and shows its output; junit runs the tests; fail shows why it does not start."""
    if flags == "norun": return show(code, "java")
    m = re.search(r"^(?:public )?(?:abstract |sealed |final )?(?:class|interface|record|enum) (\w+)", code, flags=re.M)
    name = flags[5:] if flags.startswith("file=") else m[1] + ".java"
    save_file("file=src/" + name, "package com.riya.dukaan;\n\n" + code, cwd)
    shown = show(code, "java", name)
    if flags not in ("app", "junit", "fail"): return shown
    with SPRING_GATE:
        c, base = spring_start(cwd)
        if c.returncode and flags != "fail": problems.append(f"{where}: javac: {c.stderr[-700:]}"); return shown
        if flags == "junit":
            r = sh(base + ["-Dspring.main.banner-mode=off", "-Dlogging.level.root=OFF", "org.junit.platform.console.ConsoleLauncher", "execute", "--scan-classpath=out", "--disable-banner", "--disable-ansi-colors", "--details=tree", "--details-theme=ascii"], cwd, limit=120)
            tree = [l for l in r.stdout.split("\n") if re.match(r"\s*[|'+].*(\[OK\]|\[X\])", l) and "JUnit " not in l]
            n = {k: int((re.search(rf"(\d+) tests {k}", r.stdout) or [0, 0])[1]) for k in ("successful", "failed")}
            if r.returncode: problems.append(f"{where}: {r.stdout[-1500:]}")
            r.stdout = "\n".join(tree + [f"{n['successful']} pass, {n['failed']} fail"])
            return finish(shown, r, "", where)
        if flags == "fail":
            r = sh(base + ["com.riya.dukaan.App", "--spring.main.banner-mode=off", "--logging.level.root=OFF", "--logging.level.org.springframework.boot.diagnostics=ERROR", "--logging.pattern.console=%m%n", "--spring.main.web-application-type=none"], cwd)
            t = re.search(r"Description:\s+(.*?)\s+(?:Action:|$)", r.stdout, re.S)
            r.stdout = ""
            return finish(shown, r, flags, where, re.sub(r": defined in file \[.*?\]|com\.riya\.dukaan\.", "", re.sub(r"\n\s*\n", "\n", t[1].split("\n\nThis may")[0])) if t else r.stderr[-300:])
        r = sh(base + ["RunOnce", *SPRING_OPTS, "--spring.main.web-application-type=none"], cwd)
    r.stdout = "\n".join(textwrap.fill(l, 98, subsequent_indent="    ") if len(l) > 98 else l for l in r.stdout.split("\n"))
    return finish(shown, r, "", where)

def try_spring(lines, cwd, where):
    with SPRING_GATE:
        c, base = spring_start(cwd)
        if c.returncode: problems.append(f"{where}: javac: {c.stderr[-900:]}"); return ""
        port = free_port()
        return http_try(base + ["com.riya.dukaan.App", "--spring.main.banner-mode=off", f"--server.port={port}", "--server.address=127.0.0.1", "--logging.level.root=ERROR"], port, lines, cwd, where)

NODE_GATE = Semaphore(5)
def try_node(lines, cwd, where):
    """Type-checks the chapter's files, starts server.ts and sends it requests."""
    nm = Path(cwd, "node_modules")
    if not nm.exists(): nm.symlink_to(JS)
    if not Path(cwd, "package.json").exists(): Path(cwd, "package.json").write_text('{"type": "module"}')
    files = [str(p.relative_to(cwd)) for p in Path(cwd).rglob("*.ts") if "node_modules" not in str(p.relative_to(cwd))]
    nest = "@nestjs" in Path(cwd, "server.ts").read_text()
    with NODE_GATE:
        t = tsc(cwd, (["--experimentalDecorators"] if nest else ["--erasableSyntaxOnly"]) + files)
        if t.returncode: problems.append(f"{where}: type error: {t.stdout[-900:]}")
        main = "server.ts"
        if nest:
            main = "server.mjs"; Path(cwd, "tsconfig.json").write_text('{"compilerOptions": {"experimentalDecorators": true}}')
            e = sh([str(JS / ".bin/esbuild"), "server.ts", "--bundle", "--packages=external", "--platform=node", "--format=esm", "--outfile=server.mjs", "--log-level=error"], cwd)
            if e.returncode: problems.append(f"{where}: esbuild: {e.stderr[-300:]}")
        port = free_port()
        return http_try([str(NODE), "--no-warnings", main], port, lines, cwd, where, {"PORT": str(port)})

def http_try(cmd, port, lines, cwd, where, env=None):
    """Starts the server and sends it real HTTP requests. After ` | `: a header, `save: x=field` (use {x} later),
    `show: header` prints a header of the answer, `file: field=name.txt:content` uploads a file."""
    import urllib.request, urllib.error
    log = Path(cwd, "app.log").open("w")
    p = subprocess.Popen(cmd or ["sleep", "100"], cwd=cwd, stdout=log, stderr=log, env={**os.environ, **DBENV.get(str(cwd), {}), **(env or {}), "NO_COLOR": "1"} if env or DBENV.get(str(cwd)) else None)
    out, saved = [], {}
    try:
        end = time.time() + 60
        while True:
            try: socket.create_connection(("127.0.0.1", port), 1).close(); break
            except OSError:
                if p.poll() is not None or time.time() > end:
                    problems.append(f"{where}: app did not start: {Path(cwd, 'app.log').read_text()[-1200:]}"); return ""
                time.sleep(.05)
        time.sleep(.3 if not env else .05)
        for line in lines:
            head, *extra = line.split(" | ")
            if head.startswith("wait "): time.sleep(float(head[5:])); continue
            if head == "stop": p.terminate(); p.wait(20); continue
            method, url, *body = head.split(" ", 2)
            fill = lambda t: re.sub(r"\{(\w+)\}", lambda m: saved.get(m[1], m[0]), t)
            opt = lambda k: [e[len(k) + 2:] for e in extra if e.startswith(k + ": ")]
            h = dict(fill(e).split(": ", 1) for e in extra if not re.match("(save|show|file): ", e))
            data = fill(body[0]).encode() if body else None
            if data and data.startswith(b"form "): data = data[5:]; h.setdefault("Content-Type", "application/x-www-form-urlencoded")
            elif data: h.setdefault("Content-Type", "application/json")
            for f in opt("file"):
                field, name, content = re.match(r"(\w+)=([^:]+):(.*)", f).groups()
                kind = {"txt": "text/plain", "png": "image/png"}.get(name.split(".")[-1], "application/octet-stream")
                data = f'--XX\r\nContent-Disposition: form-data; name="{field}"; filename="{name}"\r\nContent-Type: {kind}\r\n\r\n{content}\r\n--XX--\r\n'.encode()
                h["Content-Type"] = "multipart/form-data; boundary=XX"
            req = urllib.request.Request(f"http://127.0.0.1:{port}{fill(url)}", data, h, method=method)
            try: r = urllib.request.urlopen(req, timeout=20)
            except urllib.error.HTTPError as e: r = e
            except urllib.error.URLError as e: problems.append(f"{where}: {head}: no answer from the server: {e.reason}"); break
            t = r.read().decode()
            try: j = json.loads(t); t = json.dumps(j, ensure_ascii=False)
            except ValueError: j = None; t = html_text(t) if t.startswith("<!DOCTYPE html") else t
            for k in opt("save"):
                a, f = k.split("="); saved[a] = r.headers[f[7:]].split(";")[0] if f.startswith("header.") else str(j[f]); t = t.replace(saved[a], f"<{a}>")
            if len(t) > 66 and j is not None: t = json.dumps(json.loads(t), indent=2, ensure_ascii=False)
            heads = "".join(f"\n{k}: {r.headers[k] or '(nahi hai)'}" for k in opt("show"))
            for a, v in saved.items(): heads = heads.replace(v, f"<{a}>")
            out.append(f">>> {' | '.join([head] + [e for e in extra if not re.match('(save|show): ', e)])}\n{r.status} {t or '(khali)'}{heads}")
    finally:
        p.terminate(); p.wait(20); log.close()
    extra = [l for l in Path(cwd, "app.log").read_text().replace(f":{port}", ":3000").split("\n") if l.strip()]
    count("requests", len(out))
    res = box("Request bheji, jawab aaya", "\n\n".join(out), "out")
    if env and extra:
        if any(re.match(r"\s+at |\w*Error\b|node:internal", l) for l in extra): problems.append(f"{where}: server log: {' / '.join(extra)[-900:]}")
        res += box("Server ki screen", "\n".join(extra), "term")
    elif extra and extra[0].startswith("LOG "): res += box("Server ki screen", "\n".join(l[4:] for l in extra if l.startswith("LOG ")), "term")
    elif extra: problems.append(f"{where}: server log: {' / '.join(extra)[-900:]}")
    return res

WEB_GATE = Semaphore(3)   # Chrome windows open at the same time
PAGE = '<!doctype html><html lang="en"><meta charset="utf-8"><title>App</title><link rel="stylesheet" href="app.css"><body><div id="root"></div><script type="module" src="app.js"></script></body></html>'
PAGESTYLE = "body{font:16px/1.45 system-ui,sans-serif;margin:12px;color:#1f2937}button,input,select,textarea{font:inherit;padding:4px 10px;margin:2px}"

def tsc(cwd, files):
    return sh([str(NODE), str(JS / "typescript/bin/tsc"), "--noEmit", "--strict", "--target", "esnext", "--module", "esnext", "--moduleResolution", "bundler", "--jsx", "react-jsx", "--lib", "esnext,dom,dom.iterable",
               "--moduleDetection", "force", "--skipLibCheck", "--allowImportingTsExtensions", "--noUncheckedSideEffectImports", "false", "--types", "node", *files], cwd)

def run_tsx(lang, flags, code, cwd, where):
    """React file, App.tsx when no name is given. `fail` must give a type error."""
    if flags == "norun": return show(code, "tsx")
    name = flags[5:] if flags.startswith("file=") else "App.tsx"
    nm = Path(cwd, "node_modules")
    if not nm.exists(): nm.symlink_to(JS)
    if flags == "fail":
        Path(cwd, "bad.tsx").write_text(code + "\n"); t = tsc(cwd, ["bad.tsx"]); Path(cwd, "bad.tsx").unlink()
        err = re.sub(r"^bad\.tsx\((\d+),\d+\): ", r"Line \1: ", t.stdout.strip().split("\n")[0]); t.stdout = ""
        return finish(show(code, "tsx"), t, flags, where, err)
    save_file("file=" + name, code, cwd)
    if name == "App.tsx":
        t = tsc(cwd, [name]); count("run")
        if t.returncode: problems.append(f"{where}: type error: {t.stdout[-600:]}")
    return show(code, "tsx", name)

def bundle(cwd, where):
    """Type-checks and bundles App.tsx (or the chapter's own main.tsx) to app.js and app.css."""
    if not Path(cwd, "main.tsx").exists():
        Path(cwd, "main.tsx").write_text("import { createRoot } from 'react-dom/client'\nimport App from './App.tsx'\ncreateRoot(document.getElementById('root')!).render(<App />)\n")
        made = True
    else: made = False
    files = [str(p.relative_to(cwd)) for x in ("*.tsx", "*.ts") for p in Path(cwd).rglob(x) if "node_modules" not in p.parts and ".test." not in p.name]
    t = tsc(cwd, files)
    if t.returncode: problems.append(f"{where}: type error: {t.stdout[-600:]}")
    b = sh([str(JS / ".bin/esbuild"), "main.tsx", "--bundle", "--format=esm", "--jsx=automatic", "--outfile=app.js", "--log-level=error", "--define:process.env.NODE_ENV=\"development\""], cwd)
    if b.returncode: problems.append(f"{where}: esbuild: {b.stderr[-500:]}")
    if made: Path(cwd, "main.tsx").unlink()
    css = Path(cwd, "app.css"); css.write_text(PAGESTYLE + (css.read_text() if css.exists() else ""))
    if not Path(cwd, "index.html").exists(): Path(cwd, "index.html").write_text(PAGE)

def shots(job, cwd, where, loud=False):
    """Runs the browser steps and returns the pictures, plus the console when the page wrote to it."""
    f = Path(cwd, "job.json"); f.write_text(json.dumps({"dir": str(cwd), "chrome": CHROME, "w": 420, "h": 260, "fit": True, **job}))
    with WEB_GATE: r = sh([str(NODE), "--no-warnings", str(TOOLS / "shot.mjs"), str(f)], cwd, limit=70)
    o = Path(str(f) + ".out")
    if not o.exists(): problems.append(f"{where}: browser: {(r.stdout + r.stderr)[-600:]}"); return ""
    d = json.loads(o.read_text()); o.unlink()
    if d["errors"] and not loud: problems.append(f"{where}: page error: {' / '.join(d['errors'])[:600]}")
    if not d["shots"] and not d["console"]: problems.append(f"{where}: no screenshot")
    count("shots", len(d["shots"]))
    w = f"width:{round(job.get('w', 420) * .62)}px"
    res = '<div class="shots">' + "".join(f'<figure><img style="{w}" src="data:image/png;base64,{b}"><figcaption>{html.escape(t)}</figcaption></figure>' for t, b in d["shots"]) + "</div>" if d["shots"] else ""
    log = [l for l in d["console"] + ([f"Uncaught {e}" for e in d["errors"]] if loud else []) if "Minified React error" not in l]
    return res + (box("Console", "\n".join(log), "out") if log else "")

def run_shot(lang, flags, code, cwd, where):
    """```shot 420  opens the page of the folder; lines: click SEL, type SEL | text, key Enter, hover, open /path, wait 200, shot Caption."""
    nm = Path(cwd, "node_modules")
    if not nm.exists(): nm.symlink_to(JS)
    opts = flags.split()
    w = next((int(o) for o in opts if o.isdigit()), 420)
    if Path(cwd, "app").is_dir():
        with next_serve(cwd, where) as s:
            if s.p.poll() is not None: return ""
            res = shots({"w": w, "url": f"http://127.0.0.1:{s.port}", "steps": [l for l in code.split("\n") if l.strip()]}, cwd, where, "errors" in opts)
            log = s.lines()
        if any("Error" in l for l in log) and "errors" not in opts: problems.append(f"{where}: next server log: {' / '.join(log)[:900]}")
        return res + (box("Server ki screen", "\n".join(l for l in log if not re.match(r"\s+(at|digest)|[{}]", l))[:700], "term") if log else "")
    if any(Path(cwd, x).exists() for x in ("App.tsx", "main.tsx")): bundle(cwd, where)
    res = shots({"w": w, "spa": True, "steps": [l for l in code.split("\n") if l.strip()]}, cwd, where, "errors" in opts)
    if Path(cwd, "App.tsx").exists(): Path(cwd, "app.js").unlink(missing_ok=True)   # "./App" would find it before App.tsx on a Mac
    return res

# ---- end of runners
NEXT_GATE = Semaphore(2)
NEXTRUN = TOOLS / "js/run"      # inside the npm folder, because Turbopack does not follow links out of the project
NEXTBUILT = {}
NEXTFILES = {"package.json": '{"type": "module"}', "app/layout.tsx": 'export default function Layout({ children }: { children: React.ReactNode }) {\n  return <html lang="en"><body>{children}</body></html>;\n}\n',
    "next.config.ts": "import type { NextConfig } from 'next'\nexport default { cacheComponents: true, partialPrefetching: true } satisfies NextConfig\n",
    "tsconfig.json": json.dumps({"compilerOptions": {"target": "es2022", "lib": ["dom", "dom.iterable", "esnext"], "strict": True, "noEmit": True, "skipLibCheck": True, "module": "esnext", "moduleResolution": "bundler",
        "allowImportingTsExtensions": True, "resolveJsonModule": True, "isolatedModules": True, "esModuleInterop": True, "jsx": "react-jsx", "incremental": True, "plugins": [{"name": "next"}], "paths": {"@/*": ["./*"]}},
        "include": ["next-env.d.ts", ".next/types/**/*.ts", "**/*.ts", "**/*.tsx"], "exclude": ["node_modules"]})}

def next_env(cwd): return {"NEXT_TELEMETRY_DISABLED": "1", "SESSION_SECRET": "sirf-seekhne-ke-liye-32-akshar-lamba", **DBENV.get(str(cwd), {})}

def next_build(cwd):
    """Builds the chapter's Next.js app (once per state of its files). Returns the folder and the result of `next build`."""
    files = {str(p.relative_to(cwd)): p.read_bytes() for p in Path(cwd).rglob("*") if p.is_file() and not p.is_symlink() and p.relative_to(cwd).parts[0] not in ("node_modules", ".home", "job.json") and p.suffix in (".ts", ".tsx", ".css", ".json", ".md", ".svg", ".png", ".mjs") and ".test." not in p.name}
    for k, v in NEXTFILES.items(): files.setdefault(k, v.encode())
    files["app/_base.css"] = PAGESTYLE.encode()
    files["app/layout.tsx"] = b'import "./_base.css";\n' + files["app/layout.tsx"]
    key = hashlib.sha256(repr(sorted(files.items())).encode()).hexdigest()[:12]
    d = NEXTRUN / f"{os.getpid()}-{key}"
    if key not in NEXTBUILT:
        if not NEXTBUILT: atexit.register(lambda: [shutil.rmtree(x, ignore_errors=True) for x in NEXTRUN.glob(f"{os.getpid()}-*")])
        for k, v in files.items(): (d / k).parent.mkdir(parents=True, exist_ok=True); (d / k).write_bytes(v)
        with NEXT_GATE: NEXTBUILT[key] = sh([str(NODE), str(JS / "next/dist/bin/next"), "build"], d, next_env(cwd), limit=110)
    return d, NEXTBUILT[key]

def run_next(lang, flags, code, cwd, where):
    """```next  builds the app and shows the route table. `next fail` shows the build error; the block's text picks the lines (regex)."""
    d, r = next_build(cwd); out = re.sub(r"\x1b\[\d*m", "", r.stdout + r.stderr)
    count("fail" if flags == "fail" else "run")
    if flags == "fail":
        if not r.returncode: problems.append(f"{where}: next build should fail")
        lines = [l.strip() for l in out.split("\n") if re.search(code or "^Error", l)]
        if not lines: problems.append(f"{where}: error text not found in: {out[-1500:]}")
        return box("npm run build", "\n".join(dict.fromkeys(lines))[:600], "err")
    if r.returncode or "Route (app)" not in out: problems.append(f"{where}: next build: {out[-1500:]}"); return ""
    return box("npm run build", out[out.index("Route (app)"):].strip().replace("\n\n\n", "\n\n"), "term")

class next_serve:
    """with next_serve(cwd, where) as (url, log): the built app is running there."""
    def __init__(self, cwd, where): self.cwd, self.where = cwd, where
    def __enter__(self):
        d, r = next_build(self.cwd)
        if r.returncode: t = re.sub(r"\x1b\[\d*m", "", r.stdout + r.stderr); i = max(t.find("rror"), 60); problems.append(f"{self.where}: next build: {t[i-60:i+1300]}")
        self.port = free_port(); self.log = d / f"{self.port}.log"
        self.p = subprocess.Popen([str(NODE), str(JS / "next/dist/bin/next"), "start", "-H", "127.0.0.1", "-p", str(self.port)], cwd=d, stdout=self.log.open("w"), stderr=subprocess.STDOUT, env={**os.environ, **next_env(self.cwd), "NO_COLOR": "1"})
        end = time.time() + 30
        while "Ready" not in self.log.read_text() and self.p.poll() is None and time.time() < end: time.sleep(.05)
        return self
    def __exit__(self, *a): self.p.terminate(); self.p.wait(20)
    def lines(self): return [l for l in self.log.read_text().split("\n") if l.strip() and not re.match(r"\s*(▲|- |✓|>|⨯ Next)", l)]

def html_text(t):
    t = re.sub(r"<(script|style|template|head)\b.*?</\1>|<!--.*?-->", "", t, flags=re.S)
    return "HTML: " + re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()

PGBIN = JS / "@embedded-postgres/darwin-arm64/native/bin"
DBENV, DBLOCK, SERVERS = {}, Lock(), {}

def run_dir():
    if "dir" not in SERVERS:
        SERVERS["dir"] = tempfile.mkdtemp(prefix="db")
        atexit.register(lambda: shutil.rmtree(SERVERS["dir"], ignore_errors=True))
    return SERVERS["dir"]

def free_port():
    with socket.socket() as s: s.bind(("127.0.0.1", 0)); return s.getsockname()[1]

def pg_url(cwd):
    """Address of a fresh PostgreSQL database for this chapter (server starts on first use)."""
    import psycopg
    with DBLOCK:
        if "pg" not in SERVERS:
            d = run_dir(); port = free_port()
            subprocess.run(["cp", "-Rc", TOOLS / "pgtemplate", f"{d}/pg"], check=True)
            subprocess.run([PGBIN / "pg_ctl", "-D", f"{d}/pg", "-o", f"-p {port} -k {d} -c fsync=off -c max_connections=200 -c wal_level=logical -c timezone=UTC",
                            "-l", f"{d}/pg.log", "-w", "start"], check=True, stdout=subprocess.DEVNULL)
            atexit.register(lambda: subprocess.run([PGBIN / "pg_ctl", "-D", f"{d}/pg", "-m", "immediate", "stop"], stdout=subprocess.DEVNULL))
            SERVERS["pg"] = f"postgresql://riya@localhost:{port}/"; SERVERS["n"] = 0
        env = DBENV.setdefault(cwd, {})
        if "DATABASE_URL" not in env:
            SERVERS["n"] += 1; name = f"dukaan{SERVERS['n']}"
            with psycopg.connect(SERVERS["pg"] + "postgres", autocommit=True) as c: c.execute(f"CREATE DATABASE {name}")
            env["DATABASE_URL"] = SERVERS["pg"] + name
        return env["DATABASE_URL"]

def mongo_url(cwd):
    from pymongo import MongoClient
    with DBLOCK:
        if "mongo" not in SERVERS:
            d = run_dir(); port = free_port(); os.mkdir(f"{d}/mg")
            exe = next(p for p in (JS / ".cache/mongodb-memory-server").glob("mongod*") if p.suffix != ".md5")
            p = subprocess.Popen([exe, "--dbpath", f"{d}/mg", "--port", str(port), "--replSet", "rs0", "--bind_ip", "127.0.0.1",
                                  "--wiredTigerCacheSizeGB", "0.25"], stdout=subprocess.DEVNULL)
            atexit.register(lambda: (p.terminate(), p.wait()))
            c = MongoClient(f"mongodb://127.0.0.1:{port}/?directConnection=true")
            c.admin.command("replSetInitiate", {"_id": "rs0", "members": [{"_id": 0, "host": f"127.0.0.1:{port}"}]})
            while not c.admin.command("hello")["isWritablePrimary"]: time.sleep(.1)
            SERVERS["mongo"] = f"mongodb://127.0.0.1:{port}/"; SERVERS["m"] = 0
        env = DBENV.setdefault(cwd, {})
        if "MONGO_URL" not in env:
            SERVERS["m"] += 1
            env["MONGO_URL"] = f"{SERVERS['mongo']}dukaan{SERVERS['m']}?directConnection=true"
        return env["MONGO_URL"]

def sql_split(code):
    """Splits on ; outside of quotes, $$ bodies and comments."""
    out, cur = [], ""
    for m in re.finditer(r"--[^\n]*|/\*.*?\*/|\$(\w*)\$.*?\$\1\$|'(?:[^']|'')*'|\"[^\"]*\"|;|^\\[^\n]*|.", code, re.S | re.M):
        t = m[0]
        if t.startswith("\\"): out.append(t)
        elif t == ";": out.append(cur); cur = ""
        else: cur += t
        if re.match(r"-- [AB]:", t): out.append(t); cur = ""
    return [s.strip() for s in out + [cur] if re.sub(r"--[^\n]*|\s", "", s) or re.match(r"\s*-- [AB]:", s)]

def sql_table(res):
    from psycopg.pq import ExecStatus
    if res.status != ExecStatus.TUPLES_OK: return res.command_status.decode()
    n, m = res.ntuples, res.nfields
    names = [res.fname(j).decode() for j in range(m)]
    rows = [[("NULL" if res.get_value(i, j) is None else res.get_value(i, j).decode()) for j in range(m)] for i in range(n)]
    rows = [[{"t": "t", "f": "f"}.get(v, v) for v in r] for r in rows]
    cells = [[v.split("\n") for v in r] for r in rows]
    w = [max([len(names[j])] + [len(l) for r in cells for l in r[j]]) for j in range(m)]
    num = [res.ftype(j) in (20, 21, 23, 26, 700, 701, 1700) for j in range(m)]
    out = [" " + " | ".join((" " * ((w[j] - len(names[j])) // 2) + names[j]).ljust(w[j]) for j in range(m)).rstrip(), "-" + "-+-".join("-" * x for x in w) + "-"]
    for r in cells:
        for k in range(max(len(c) for c in r) if r else 0):
            out.append(" " + " | ".join((c[k] if k < len(c) else "").rjust(w[j]) if num[j] else (c[k] if k < len(c) else "").ljust(w[j]) for j, c in enumerate(r)).rstrip())
    return "\n".join(out + [f"({n} row{'s' * (n != 1)})"])

def run_sql(lang, flags, code, cwd, where):
    """PostgreSQL. `\\i file` loads a file quietly; `-- A:` and `-- B:` switch between two connections."""
    import psycopg
    if flags.startswith("file="): save_file(flags, code, cwd); return show(code, lang, flags[5:])
    if flags == "norun": return show(code, lang)
    url, conns, who, out, bad, two = pg_url(cwd), {}, "A", [], 0, "-- B:" in code
    for s in sql_split(code):
        if re.match(r"-- [AB]:", s): who = s[3]; continue
        if who not in conns:
            conns[who] = psycopg.connect(url, autocommit=True)
            conns[who].add_notice_handler(lambda d: out.append(f"{d.severity}:  {d.message_primary}"))
        if s.startswith("\\i "): conns[who].execute(Path(cwd, s[3:].strip()).read_text()); continue
        r = conns[who].pgconn.exec_(s.encode())
        if r.error_message:
            bad += 1; txt = "\n".join(l for l in r.error_message.decode().strip().split("\n") if not re.match(r"LINE |\s*\^|CONTEXT|PL/pgSQL|SQL (state|func)", l))
        else: txt = sql_table(r)
        out.append((f"[{who}]" + ("\n" if "\n" in txt else " ") if two else "") + txt)
    for c in conns.values(): c.close()
    count("fail" if flags == "fail" else "run")
    if bool(bad) != (flags == "fail"): problems.append(f"{where}: sql {'gave no error' if not bad else 'failed: ' + ' / '.join(out)[-400:]}")
    text = "\n".join(o + ("\n" if "\n" in o else "") for o in out).rstrip()
    text = "\n".join(textwrap.fill(l, 96) if re.match(r"ERROR|DETAIL|HINT", l) and len(l) > 96 else l for l in text.split("\n"))
    for ln in text.split("\n"):
        if len(ln) > MAXOUT: problems.append(f"{where}: long output ({len(ln)}): {ln[:50]}")
    return show(code, lang) + (box("Output", text, "err" if bad and len(out) == 1 else "out") if text else "")

def run_mongo(lang, flags, code, cwd, where):
    """MongoDB shell (mongosh). `load("x.js")` loads a file."""
    if flags.startswith("file="): save_file(flags, code, cwd); return show(code, "js", flags[5:])
    if flags == "norun": return show(code, "js")
    home = Path(cwd, ".home"); home.mkdir(exist_ok=True)
    pre = 'config.set("inspectDepth", 20); prompt = () => "\\u0001"\n'
    with WEB_GATE:
        r = sh([str(NODE), str(TOOLS / "mongosh/node_modules/mongosh/bin/mongosh.js"), "--quiet", mongo_url(cwd)], cwd, {"HOME": str(home)}, 60, pre + code + "\n")
    out = [re.sub(r"^(\.\.\. |\| )+", "", x).strip("\n") for x in r.stdout.split("\x01")[1:]]
    out = "\n".join(x for x in out if x.strip() and x.strip() != "true").replace("\n\n\n", "\n\n")
    out = "\n".join(textwrap.fill(l, 96) if "Error" in l and len(l) > 96 else l for l in out.split("\n"))
    count("fail" if flags == "fail" else "run")
    bad = re.search(r"^(Uncaught.*|Invalid REPL.*|\w*Error\b.*)", out, re.M)
    if bool(bad) != (flags == "fail"): problems.append(f"{where}: mongo {'gave no error' if not bad else bad[0][:300]}")
    if not out: problems.append(f"{where}: no output {r.stderr[-200:]}")
    for ln in out.split("\n"):
        if len(ln) > MAXOUT: problems.append(f"{where}: long output ({len(ln)}): {ln[:50]}")
    return show(code, "js") + box("Output", out, "out")

REDIS = TOOLS / "redis-src/r/src"

def redis_url(cwd):
    """A fresh real Redis server for this chapter."""
    env = DBENV.setdefault(cwd, {})
    if "REDIS_URL" not in env:
        port = free_port()
        p = subprocess.Popen([REDIS / "redis-server", "--port", str(port), "--save", "", "--appendonly", "no", "--dir", str(cwd), "--bind", "127.0.0.1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        atexit.register(lambda: (p.terminate(), p.wait()))
        for _ in range(100):
            if subprocess.run([REDIS / "redis-cli", "-p", str(port), "ping"], capture_output=True, text=True).stdout.strip() == "PONG": break
            time.sleep(.05)
        env["REDIS_URL"] = f"redis://127.0.0.1:{port}/0"
    return env["REDIS_URL"]

def run_redis(lang, flags, code, cwd, where):
    """```redis  runs redis-cli commands and shows them; `start` only starts the server. Later blocks of the chapter get REDIS_URL."""
    if flags == "norun": return box("redis-cli", code, "term")
    port = redis_url(cwd).split(":")[2].split("/")[0]
    if flags == "start": return ""
    out = []
    for c in code.split("\n"):
        if not c.strip(): continue
        if m := re.fullmatch(r"# ruko ([\d.]+)", c): time.sleep(float(m[1])); out.append(f"({m[1]} second baad)"); continue
        r = sh([str(REDIS / "redis-cli"), "-p", port, "--no-raw", *shlex.split(c)], cwd)
        a = r.stdout.rstrip()
        if "(error)" in a and flags != "fail": problems.append(f"{where}: redis: {c}: {a}")
        out.append(f"> {c}\n{a}")
    count("run")
    return box("redis-cli", "\n".join(out), "term")

ML_GATE = Semaphore(2)   # torch and friends need a lot of memory
def run_ml(lang, flags, code, cwd, where):
    """```ml  Python with the ML libraries; `fig` also shows the matplotlib pictures; also file= norun fail pytest."""
    shown = '<div class="code"><span class="lab">Code</span>' + highlight(code, PythonLexer(), HtmlFormatter(cssclass="hl")) + "</div>"
    if flags.startswith("file="): save_file(flags, code, cwd); return shown.replace(">Code<", f">{flags[5:]}<", 1)
    if flags == "norun": compile(code, where, "exec"); return shown
    py = str(TOOLS / "ml/bin/python")
    env = {"MPLBACKEND": "Agg", "OMP_NUM_THREADS": "2", "TOKENIZERS_PARALLELISM": "false", "MPLCONFIGDIR": str(TOOLS / "mpl"), "HF_HOME": str(TOOLS / "hf"), "MLFLOW_DISABLE_TELEMETRY": "true"}
    if flags == "pytest":
        Path(cwd, "test_prog.py").write_text(code + "\n")
        with ML_GATE: r = sh([py, "-m", "pytest", "-q", "--tb=line", "-p", "no:cacheprovider", "test_prog.py"], cwd, env, 120)
        count("pytest")
        if r.returncode: problems.append(f"{where}: pytest failed: {r.stdout[-500:]}")
        return shown.replace(">Code<", ">test_prog.py<", 1) + box("pytest ka result", re.sub(r" in [\d.]+s", "", r.stdout.strip().split("\n")[-1]), "out")
    pre = """import sys, runpy
sys.path.insert(0, ".")
runpy.run_path("prog.py", run_name="__main__")
if "matplotlib.pyplot" in sys.modules:
    import matplotlib.pyplot as plt
    for i in plt.get_fignums(): plt.figure(i).savefig(f"fig-{i:02}.png", dpi=110, bbox_inches="tight")
"""
    Path(cwd, "prog.py").write_text(code + "\n")
    for f in Path(cwd).glob("fig-*.png"): f.unlink()
    with ML_GATE: r = sh([py, "-c", pre], cwd, env, 120)
    if flags == "fail": return finish(shown, r, flags, where, (r.stderr.strip().split("\n") or [""])[-1])
    pics = sorted(Path(cwd).glob("fig-*.png"))
    if (flags == "fig") != bool(pics): problems.append(f"{where}: ml: flag is {flags!r} but there are {len(pics)} pictures")
    if pics and not r.stdout.strip(): r.stdout = " "; res = shown; count("run")
    else: res = finish(shown, r, flags, where)
    if r.returncode and pics: problems.append(f"{where}: crashed: {r.stderr[-400:]}")
    return res + "".join('<div class="shots"><figure><img style="width:420px" src="data:image/png;base64,' + base64.b64encode(f.read_bytes()).decode() + '"></figure></div>' for f in pics)

def run_vsh(lang, flags, code, cwd, where):
    """```vsh  like sh, but with the tools of the Python venv, Redis, Terraform and AWS on the PATH."""
    env = DBENV.setdefault(cwd, {})
    env["PATH"] = f"{TOOLS}/venv/bin:{TOOLS}/node/bin:{TOOLS}/redis-src/r/src:{TOOLS}/js/node_modules/.bin:" + os.environ["PATH"]
    try: return run_sh("sh", flags, code, cwd, where)
    finally: del env["PATH"]

RUNNERS = {"redis": run_redis, "ml": run_ml, "vsh": run_vsh, "next": run_next, "sql": run_sql, "mongo": run_mongo, "tsx": run_tsx, "shot": run_shot, "spring": run_spring, "java": run_java, "js": run_js, "ts": run_js, "sh": run_sh}
def one_terraform(run):
    """Terraform's shared plugin cache breaks when two `init` run at once, so such blocks take turns."""
    import fcntl, functools
    @functools.wraps(run)  # keeps the source, and so the cache key, of the real runner
    def turn(lang, flags, code, cwd, where):
        if "terraform" not in code and not any("terraform" in f.read_text(errors="ignore") for f in Path(cwd).glob("*.sh")):
            return run(lang, flags, code, cwd, where)
        with open(TOOLS / "tf.lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            return run(lang, flags, code, cwd, where)
    return turn
for _l in ("sh", "vsh"): RUNNERS[_l] = one_terraform(RUNNERS[_l])
LIBS = {}  # shared helper files of the book being built: ```python lib=x.py

def runkey(text):
    """Changes when the code that runs this text's block types changes."""
    langs = {m[1] for m in re.finditer(r"^```(\w+)", text, flags=re.M)}
    return RUNKEY + "".join(inspect.getsource(RUNNERS[l]) for l in sorted(langs) if l in RUNNERS) + (inspect.getsource(tsc) if "tsx" in langs else "") + (inspect.getsource(shots) + inspect.getsource(bundle) + (TOOLS / "shot.mjs").read_text() if "shot" in langs else "") + ("".join(map(inspect.getsource, (next_build, next_serve, html_text))) + json.dumps(NEXTFILES) if "file=app/" in text else "") + (inspect.getsource(spring_start) + inspect.getsource(try_spring) if "spring" in langs else "")

def cached(key, make):
    """Reuse a chapter's result when neither its text nor the runners changed."""
    f = CACHE / (hashlib.sha256((runkey(key) + json.dumps(LIBS) + key).encode()).hexdigest() + ".json")
    if f.exists() and not FRESH:
        d = json.loads(f.read_text())
        for k, n in d["stats"].items(): count(k, n)
        return d["html"]
    HEREIN.problems, HEREIN.stats = [], {}
    try:
        res = make()
        if not HEREIN.problems:
            CACHE.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps({"html": res, "stats": HEREIN.stats}))
        return res
    finally:
        del HEREIN.problems, HEREIN.stats

def render_code(info, code, cwd, where):
    code = code.rstrip("\n")
    lang, _, flags = info.partition(" ")
    for ln in code.split("\n"):
        if len(ln) > MAXW + 6 * ln.startswith("import ") and lang not in ("try", "shot"):
            problems.append(f"{where}: long line ({len(ln)}): {ln[:50]}")
    if flags.startswith("lib="):
        return show(code, lang, flags[4:])
    if lang == "text":
        if flags.startswith("file="): save_file(flags, code, cwd); return box(flags[5:], code, "term")
        return box("Screen", code, "term")
    known = code + "".join(LIBS.values())
    if "norun" not in flags and "DATABASE_URL" in known: pg_url(cwd)
    if "norun" not in flags and "MONGO_URL" in known: mongo_url(cwd)
    if lang == "try":
        lines = [l for l in code.split("\n") if l.strip()]
        if Path(cwd, "src/App.java").exists(): return try_spring(lines, cwd, where)
        if Path(cwd, "app").is_dir():
            with next_serve(cwd, where) as s:
                if s.p.poll() is not None: return ""
                res = http_try(None, s.port, lines, cwd, where, {})
                log = s.lines()
            if any("Error" in l for l in log) or s.p.returncode not in (None, 0, -15, 143): problems.append(f"{where}: next server log: {' / '.join(log)[:900]}")
            return res + (box("Server ki screen", "\n".join(log), "term") if log else "")
        if Path(cwd, "server.ts").exists(): return try_node(lines, cwd, where)
        r = sh([sys.executable, "-c", f"LINES={lines!r}\n{TRY}"], cwd)
        count("requests", len(lines))
        if r.returncode: problems.append(f"{where}: try failed: {r.stderr[-600:]}")
        return box("Request bheji, jawab aaya", r.stdout.rstrip(), "out")
    if lang not in RUNNERS and lang != "python" and (flags == "norun" or flags.startswith("file=")):
        if flags != "norun": save_file(flags, code, cwd)
        return show(code, lang, flags[5:] if flags != "norun" else "Code")
    if lang in RUNNERS:
        return RUNNERS[lang](lang, flags, code, cwd, where)
    if lang != "python":
        problems.append(f"{where}: unknown block '{info}'")
    shown = '<div class="code"><span class="lab">Code</span>' + highlight(code, PythonLexer(), HtmlFormatter(cssclass="hl")) + "</div>"
    if flags.startswith("file="):
        p = Path(cwd, flags[5:]); p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(code + "\n")
        return shown.replace(">Code<", f">{flags[5:]}<", 1)
    if flags == "norun":
        try: compile(code, where, "exec")
        except SyntaxError as e: print("note: norun not compilable", where, e)
        return shown
    if flags == "app":
        Path(cwd, "main.py").write_text(code + "\n")
        r = sh([sys.executable, "-c", "import sys; sys.path.insert(0,'.'); import main"], cwd)
        if r.returncode: problems.append(f"{where}: app import failed: {r.stderr[-500:]}")
        return shown.replace(">Code<", ">main.py<", 1)
    if flags == "pytest":
        Path(cwd, "test_prog.py").write_text(code + "\n")
        r = sh([sys.executable, "-m", "pytest", "-q", "--tb=line", "-p", "no:cacheprovider", "test_prog.py"], cwd)
        count("pytest")
        if r.returncode: problems.append(f"{where}: pytest failed: {r.stdout[-500:]}")
        res = re.sub(r" in [\d.]+s", "", r.stdout.strip().split("\n")[-1])
        return shown.replace(">Code<", ">test_prog.py<", 1) + box("pytest ka result", res, "out")
    ans = flags[6:].split("|") if flags.startswith("input=") else []
    python = str(TOOLS / "agents/bin/python") if flags == "fw" else sys.executable  # fw: agent frameworks
    Path(cwd, "prog.py").write_text(code + "\n")
    r = sh([python, "-c", f"ANSWERS={ans!r}\n{RUNNER}"], cwd)
    out = r.stdout.rstrip("\n")
    for ln in out.split("\n"):
        if len(ln) > MAXOUT: problems.append(f"{where}: long output ({len(ln)})")
    res = shown + (box("Output", out, "out") if out else "")
    if flags == "fail":
        count("fail")
        if r.returncode == 0: problems.append(f"{where}: expected an error, got none")
        return res + box("Error", r.stderr.strip().split("\n")[-1], "err")
    count("run")
    if r.returncode: problems.append(f"{where}: crashed: {r.stderr[-400:]}")
    if not out: problems.append(f"{where}: no output")
    return res

def md(text, cwd, where):
    store = []
    for name, code in LIBS.items():
        p = Path(cwd, name); p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists(): p.write_text(code)
    def sub(m):
        store.append(render_code(m[1].strip(), m[2], cwd, where))
        return f"\n\nXXBLOCK{len(store)-1}XX\n\n"
    text = re.sub(r"^```(\S[^\n]*)\n(.*?)^```[ \t]*$", sub, text, flags=re.M | re.S)
    spans = []
    def q(m):   # code in a question is kept aside: a tag like `<p>` in it would end the paragraph
        body = re.sub(r"`([^`]+)`", lambda c: (spans.append(c[1]), f"XXSPAN{len(spans)-1}XX")[1], m[2])
        return f'\n<p class="q" markdown="1"><span class="qid">{m[1]}</span> {body}</p>\n'
    text = re.sub(rf"^({QID}) (.+)$", q, text, flags=re.M)
    h = markdown.markdown(text, extensions=["tables", "md_in_html", "sane_lists"])
    if len(re.findall(r"XXSPAN\d+XX", h)) != len(spans): problems.append(f"{where}: code in a question was lost")
    h = re.sub(r"XXSPAN(\d+)XX", lambda m: f"<code>{html.escape(spans[int(m[1])])}</code>", h)
    return re.sub(r"<p>XXBLOCK(\d+)XX</p>", lambda m: store[int(m[1])], h)

SECT = {"Kahani": "kahani", "Matlab kya hai": "matlab", "Code": "codesec", "Line by line": "lines",
        "Galti mat karna": "galti", "Yaad rakho": "yaad", "Practice": "practice"}

def chapter_html(title, body, where):
    parts = re.split(r"^### (.+)$", body, flags=re.M)
    with tempfile.TemporaryDirectory() as cwd:
        out = [f'<h2 id="{slug(title)}">{html.escape(title)}</h2>', md(parts[0], cwd, where)]
        for name, txt in zip(parts[1::2], parts[2::2]):
            cls = SECT.get(name.strip(), "plain")
            out.append(f'<section class="{cls}"><h3>{html.escape(name)}</h3>{md(txt, cwd, where)}</section>')
    if re.match(r"\d+\.", title):
        miss = set(SECT) - {p.strip() for p in parts[1::2]}
        if miss: problems.append(f"{where}: missing sections {miss}")
    return "\n".join(out)

def slug(t): return re.sub(r"\W+", "-", t.lower()).strip("-")

def questions(text):
    clean = re.sub(r"^```\S.*?^```[ \t]*$", "", text, flags=re.M | re.S)
    qs = {m[1]: m[2] for m in re.finditer(rf"^({QID}) (.+)$", clean, flags=re.M)}
    n = len(re.findall(rf"^{QID} ", clean, flags=re.M))
    if n != len(qs): problems.append("duplicate question ids")
    for m in re.finditer(r"^## Project (\d+)[^:\n]*: (.+)$", clean, flags=re.M): qs["P" + m[1]] = m[2]
    return qs

CSS = """
@page { size: A4; margin: 17mm 16mm 18mm; @bottom-center { content: counter(page); font: 10pt Verdana; color: #667; } }
@page :first { @bottom-center { content: ""; } }
* { box-sizing: border-box; } html { -webkit-print-color-adjust: exact; }
body { font: 12pt/1.55 Verdana, sans-serif; color: #1d2433; margin: 0; }
p { margin: .45em 0; } ul, ol { margin: .4em 0; padding-left: 1.5em; } li { margin: .25em 0; }
.cover { height: 255mm; background: #1f4e79; color: #fff; padding: 60mm 18mm 0; break-after: page; }
.cover b { font-size: 34pt; line-height: 1.2; display: block; } .cover p { font-size: 15pt; margin-top: 8mm; }
h1 { break-before: page; font-size: 25pt; line-height: 1.25; color: #fff; background: #1f4e79; padding: 12mm 9mm; margin: 0 0 6mm; border-radius: 4mm; }
h2 { font-size: 19pt; line-height: 1.3; color: #1f4e79; border-bottom: 1mm solid #f2b632; padding-bottom: 2mm; margin: 0 0 5mm; break-before: page; break-after: avoid; }
h1 + h2, h1 + p + h2 { break-before: auto; }
.sol h2 { break-before: auto; margin-top: 10mm; }
h3 { font-size: 13pt; margin: 0 0 1.5mm; break-after: avoid; }
section { margin: 0 0 4.5mm; } 
.kahani, .matlab, .galti, .yaad { padding: 3.5mm 5mm; border-radius: 3mm; break-inside: avoid; }
.kahani { background: #fff4d6; } .matlab { background: #e4f0fb; } .galti { background: #fde8e6; } .yaad { background: #e3f5e6; }
.kahani h3 { color: #8a5a00; } .matlab h3 { color: #1f4e79; } .galti h3 { color: #a32a1e; } .yaad h3 { color: #1d6b32; }
.practice { border: .6mm dashed #7a5bb0; border-radius: 3mm; padding: 3.5mm 5mm; box-decoration-break: clone; }
.practice h3 { color: #5b3c94; }
.q { break-inside: avoid; margin: 2.2mm 0; } p:has(+ .code), p:has(+ .term) { break-after: avoid; } .q:has(+ .hint) { break-after: avoid; } .hint { font-size: 10.5pt; line-height: 1.45; color: #4b5468; background: #f6f3fc; border-left: 1mm solid #b9a6de; padding: 1mm 3mm; margin: 0 0 3.5mm 4mm; break-inside: avoid; } .qid { font-weight: bold; color: #5b3c94; margin-right: 1mm; }
code { font: .92em Menlo, monospace; background: #eceff5; padding: 0 .25em; border-radius: 1mm; }
pre { font: 9.6pt/1.5 Menlo, monospace; margin: 0; white-space: pre-wrap; overflow-wrap: anywhere; }
.code, .out, .err, .term { position: relative; border-radius: 2mm; padding: 6.5mm 3.5mm 2.5mm; margin: 2.5mm 0; border: .3mm solid #ccd3e0; background: #f7f8fb; }
.out, .err, .term { break-inside: avoid; } .code.short { break-inside: avoid; }
.out { background: #eefaf0; border-color: #a9d8b4; } .err { background: #fff0ee; border-color: #eab0a8; } .term { background: #263040; color: #f2f4f8; }
.shots { display: flex; flex-wrap: wrap; gap: 10px; margin: 8px 0; align-items: flex-start } .shots figure { margin: 0; break-inside: avoid } .shots img { border: 1px solid #c9d1dc; border-radius: 6px; display: block; max-width: 100% } .shots figcaption { font-size: 8.5pt; color: #5b6472; margin-top: 3px }
.lab { position: absolute; top: 1mm; left: 3.5mm; font: bold 8pt Verdana; color: #66708a; } .term .lab { color: #b9c4d8; }
table { border-collapse: collapse; width: 100%; margin: 3mm 0; font-size: 10.5pt; } td, th { border: .3mm solid #b9c2d3; padding: 1.4mm 2.5mm; text-align: left; vertical-align: top; } th { background: #e4f0fb; } tr { break-inside: avoid; }
.toc a { display: flex; color: inherit; text-decoration: none; font-size: 11pt; padding: .6mm 0; } .toc a span:first-child { flex: 1; } .toc .part { font-weight: bold; color: #1f4e79; margin-top: 2.5mm; }
.ans { margin: 0 0 7mm; } .ans .ask { background: #f1ecfa; padding: 2mm 4mm; border-radius: 2mm; break-inside: avoid; break-after: avoid; }
""" + HtmlFormatter(style="friendly").get_style_defs(".hl") + ".hl{background:none}"

def make_pdf(body, title, sub, name, cls=""):
    heads = re.findall(r'<h([12]) id="([^"]+)">(.*?)</h\1>', body)
    ids = [h[1] for h in heads]
    if len(ids) != len(set(ids)): problems.append(f"{name}: duplicate heading ids")
    pages = {}
    pdf = OUT / name
    for _ in range(2):
        toc = '<h2 id="toc">Kya kahan hai</h2><div class="toc">' + "".join(
            f'<a class="{"part" if l == "1" else ""}" href="#{i}"><span>{t}</span><span>{pages.get("".join(t.split()), "")}</span></a>' for l, i, t in heads) + "</div>"
        doc = f'<!DOCTYPE html><html lang="hi-Latn"><meta charset="utf-8"><title>{title}</title><style>{CSS}</style><body class="{cls}"><div class="cover"><b>{title}</b><p>{sub}</p></div>{toc}{body}</body></html>'
        doc = re.sub(r'<div class="code">(?=((?:(?!</div>).)*))', lambda m: '<div class="code short">' if m[1].count("\n") < 26 else m[0], doc, flags=re.S)
        with tempfile.TemporaryDirectory() as t:
            f = Path(t, "b.html"); f.write_text(doc)
            r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={t}/p", "--no-pdf-header-footer",
                "--generate-pdf-document-outline", f"--print-to-pdf={pdf}", f.as_uri()], capture_output=True, text=True, timeout=180)
            if not pdf.exists(): raise SystemExit(r.stderr)
        d = pymupdf.open(pdf)
        pages = {html.escape("".join(t.split())): p for _, t, p in d.get_toc()}
    lost = [t for _, _, t in heads if "".join(t.split()) not in pages]
    if lost: problems.append(f"{name}: no page number for {lost[:3]}")
    print(f"{name}: {len(d)} pages")

ROADMAPS = {"agents": "AI Agents Roadmap.html", "ml": "ML Roadmap.html"}

def check_topic_map(text, page):
    """Every topic of the roadmap page must be in the Topic Map table."""
    s = (HERE.parent / page).read_text()
    nodes = json.JSONDecoder().raw_decode(s[s.index("const D = ") + 10:])[0]["nodes"].values()
    rows = [r.split("|")[1].strip() for r in text[text.index("## Topic Map"):].split("\n") if r.startswith("|")]
    names = [html.unescape(n["t"]).strip() for n in nodes]
    for t in set(names):
        if rows.count(t) != names.count(t): problems.append(f"topic map: {t!r} is there {rows.count(t)} times, not {names.count(t)}")
    print(f"topic map: {len(names)} roadmap topics checked")

def build(prefix, title, sub, book_pdf, sol_pdf):
    hints = {}
    parts = [a[7:].split(",") for a in sys.argv if a.startswith("--part=")]
    wanted = lambda f: not parts or re.search(r"\d+", f.name)[0] in parts[0]
    for ln in "\n".join(f.read_text() for f in sorted(HERE.glob(f"{prefix}-hints*.md")) if not parts or re.search(r"hints-(\d+)", f.name) and wanted(f)).splitlines():
        if not ln.strip(): continue
        k, _, v = ln.partition(": ")
        if k in hints: problems.append(f"{prefix}: duplicate hint {k}")
        hints[k] = v
        for c in re.findall(r"`([^`]*)`", v):  # hints are words only
            if not re.fullmatch(r"\w+", c): problems.append(f"{prefix}: code in hint {k}: {c}")
    files = sorted(HERE.glob(f"{prefix}-[0-9]*.md"), key=lambda f: (int(f.name.split("-")[1]), f.name))
    text = "\n".join(f.read_text() for f in files if "solutions" not in f.name)
    soltext = "\n".join(f.read_text() for f in files if "solutions" in f.name)
    LIBS.clear()
    LIBS.update({m[1]: m[2] for m in re.finditer(r"^```\S+ lib=(\S+)\n(.*?)^```", text, flags=re.M | re.S)})
    if parts:   # only some parts, but with the shared files of the whole book
        text = "\n".join(f.read_text() for f in files if "solutions" not in f.name and wanted(f))
        soltext = "\n".join(f.read_text() for f in files if "solutions" in f.name and wanted(f))
    if "## Topic Map" in text and not parts: check_topic_map(text, ROADMAPS[prefix])
    chunks = re.split(r"^(# Part .+|## .+)$", text, flags=re.M)
    qs = questions(text)
    if set(qs) ^ set(hints): problems.append(f"{prefix}: hints do not match: {sorted(set(qs) ^ set(hints))}")
    def with_hints(t, body):
        body = re.sub(rf"^({QID}) (.+)$", lambda m: f"{m[0]}\n\n<p class='hint' markdown='1'><b>Hint:</b> {hints.get(m[1], '')}</p>\n", body, flags=re.M)
        n = re.match(r"Project (\d+)", t)
        if n:
            block = "**Hints:**\n\n" + "\n".join("- " + h.strip() for h in hints.get("P" + n[1], "").split("||")) + "\n\n"
            if "**Extra challenge:**" not in body: problems.append(f"{prefix} {t}: no place for hints")
            body = body.replace("**Extra challenge:**", block + "**Extra challenge:**", 1)
        return body
    sols = re.split(rf"^### ({QID})\s*$", soltext, flags=re.M)
    ids = sols[1::2]
    sol = dict(zip(ids, sols[2::2]))
    if len(ids) != len(sol): problems.append(f"{prefix}: duplicate solutions {[i for i in ids if ids.count(i) > 1]}")
    if set(qs) - set(sol): problems.append(f"{prefix}: no solution for {sorted(set(qs) - set(sol))}")
    if set(sol) - set(qs): problems.append(f"{prefix}: no question for {sorted(set(sol) - set(qs))}")
    chapters = [c[3:].strip() for c in chunks[1::2] if c.startswith("## ")]
    ticks = "| Chapter | Padha | Code likha | Practice |\n|---|---|---|---|\n" + "\n".join(f"| {c} | ☐ | ☐ | ☐ |" for c in chapters if c[0].isdigit() or c.startswith(("Rev", "Pro")))
    def one(pair):
        head, body = pair
        t = head.lstrip("# ").strip()
        h1 = f'<h1 id="{slug(t)}">{html.escape(t)}</h1>'
        if not head.startswith("## "):
            return h1 + markdown.markdown(body), h1 if "Part" in t else ""
        out = []
        mine = list(questions(body)) or (["P" + re.search(r"\d+", t)[0]] if t.startswith("Project") else [])
        if mine: out.append(f'<h2 id="{slug(t)}">{html.escape(t)}</h2>')
        for q in mine:
            if q not in sol: continue
            ask = markdown.markdown(f"**{q}** {qs[q]}")
            out.append(f'<div class="ans"><div class="ask">{ask}</div>{solved[q].result()}</div>')
        full = with_hints(t, body.replace("{{TICKS}}", ticks))
        return cached(f"{prefix} {t}" + full, lambda: chapter_html(t, full, f"{prefix} {t}")), "\n".join(out)
    def solve(q):
        with tempfile.TemporaryDirectory() as cwd:
            return cached(f"{prefix} sol {q}" + sol[q], lambda: md(sol[q], cwd, f"{prefix} sol {q}"))
    with ThreadPoolExecutor(6) as pool:
        solved = {q: pool.submit(solve, q) for q in qs if q in sol}
        done = list(pool.map(one, zip(chunks[1::2], chunks[2::2])))
    book, solb = [d[0] for d in done], [d[1] for d in done]
    print(f"{prefix}: {len(chapters)} chapters, {len(qs)} questions/projects, {len(sol)} solutions")
    if CHECK or parts: return
    make_pdf("\n".join(book), title, sub, book_pdf)
    make_pdf("\n".join(solb), title + ": Solutions", "Pehle khud try karo. Phir yahan dekho.", sol_pdf, "sol")

BOOKS = {  # key: title, subtitle, book number, file name
    "python": ("Python: Zero se Advanced", "Bilkul aasaan Hinglish mein. OOP aur decorators sabse detail mein.", 1, "Python"),
    "fastapi": ("FastAPI: Apni pehli API", "Bilkul aasaan Hinglish mein. Python book ke baad padho.", 3, "FastAPI"),
    "agents": ("AI Agents: Zero se Advanced", "Bilkul aasaan Hinglish mein. Python aur FastAPI book ke baad padho.", 5, "AI-Agents"),
    "java": ("Java: Zero se Advanced", "Bilkul aasaan Hinglish mein. OOP sabse detail mein.", 7, "Java"),
    "spring": ("Spring Boot: Java se asli API", "Bilkul aasaan Hinglish mein. Java book ke baad padho.", 9, "Spring-Boot"),
    "jsts": ("JavaScript + TypeScript", "Bilkul aasaan Hinglish mein. Zero se advanced tak.", 11, "JavaScript-TypeScript"),
    "db": ("Databases: SQL, PostgreSQL, MongoDB", "Bilkul aasaan Hinglish mein. Zero se advanced tak.", 13, "Databases"),
    "node": ("Node.js: JavaScript server par", "Bilkul aasaan Hinglish mein. JavaScript aur Database books ke baad padho.", 15, "Node"),
    "react": ("React + Next.js", "Bilkul aasaan Hinglish mein. JavaScript + TypeScript book ke baad padho.", 17, "React-Next"),
    "ml": ("Machine Learning: Zero se Real Project", "Bilkul aasaan Hinglish mein. Python book ke baad padho.", 21, "ML"),
    "devops": ("DevOps: Code se Production", "GitHub, CI/CD, Docker, Redis, Kubernetes. Bilkul aasaan Hinglish mein.", 23, "DevOps"),
    "dsa": ("DSA: Data Structures aur Algorithms", "Interview aur asli kaam ke liye. Bilkul aasaan Hinglish mein.", 25, "DSA"),
    "aws": ("AWS: Zero se Expert", "Bilkul aasaan Hinglish mein. App ko duniya tak pahunchao.", 19, "AWS"),
}
_src = Path(__file__).read_text()
_run = _src[_src.index("RUNNER = "):_src.index("CSS = ")]
RUNKEY = hashlib.sha256((_run[:_run.index("# ---- runners")] + _run[_run.index("LIBS = {}"):]).encode()).hexdigest()

if __name__ == "__main__":
    which = [a for a in sys.argv[1:] if not a.startswith("--")] or [b for b in BOOKS if list(HERE.glob(f"{b}-hints*.md"))]
    for b in which:
        title, sub, n, name = BOOKS[b]
        build(b, title, sub, f"{n}-{name}-Book.pdf", f"{n + 1}-{name}-Solutions.pdf")
    print(stats)
    print("PROBLEMS:", len(problems)); print("\n".join(problems))
    sys.exit(bool(problems))
