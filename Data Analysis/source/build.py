"""Builds the books of the "Data Analysis" folder with the builder of ../../source.

    ../../source/.tools/venv/bin/python build.py [numpy pandas da] [--check] [--part=2] [--out=DIR] [--fresh]

Same rules and block types as the other books (see ../../source/STYLE.md), and:
  ```ml ...        runs in .tools/da: numpy, pandas, matplotlib, seaborn, plotly, duckdb, openpyxl, statsmodels, pandera, formulas
                   plotly pictures: fig.write_image("fig-01.png") in a ```ml fig block
  ```dash 900      starts streamlit with app.py of the chapter; the lines are the steps of ```shot (click =Text, wait 500, shot Caption)
"""
import functools, os, socket, subprocess, sys, time, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "source"))
import importlib.util
spec = importlib.util.spec_from_file_location("bookbuild", HERE.parents[1] / "source/build.py")
b = importlib.util.module_from_spec(spec); sys.modules["bookbuild"] = b; spec.loader.exec_module(b)

b.HERE = HERE
if not any(a.startswith("--out=") for a in sys.argv): b.OUT = HERE.parent
PY = b.TOOLS / "da/bin/python"

# the ```ml runner, but with the Python of .tools/da
import inspect
ns = dict(vars(b)); exec(inspect.getsource(b.run_ml).replace("ml/bin/python", "da/bin/python"), ns)
def run_da(lang, flags, code, cwd, where): return ns["run_ml"](lang, flags, code, cwd, where)
b.RUNNERS["ml"] = run_da

def run_dash(lang, flags, code, cwd, where):
    with socket.socket() as s: s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    log = open(Path(cwd, "dash.log"), "w")
    p = subprocess.Popen([str(PY), "-m", "streamlit", "run", "app.py", "--server.port", str(port), "--server.address", "127.0.0.1", "--server.headless", "true",
                          "--browser.gatherUsageStats", "false", "--server.fileWatcherType", "none", "--client.toolbarMode", "minimal", "--theme.base", "light"], cwd=cwd, stdout=log, stderr=log)
    try:
        for _ in range(200):
            try: urllib.request.urlopen(f"http://127.0.0.1:{port}/_stcore/health", timeout=1); break
            except OSError: time.sleep(.1)
        w = next((int(o) for o in flags.split() if o.isdigit()), 900)
        res = b.shots({"w": w, "h": 700, "fit": False, "url": f"http://127.0.0.1:{port}", "steps": ["wait 2500"] + [l for l in code.split("\n") if l.strip()]}, cwd, where)
        res = b.re.sub(r'<div class="out">(?:(?!</div>).)*WARN (?:Scale|Infinite).*?</div>', "", res, flags=b.re.S)  # noise of the chart library
        if "Traceback" in Path(cwd, "dash.log").read_text(): b.problems.append(f"{where}: streamlit: {Path(cwd, 'dash.log').read_text()[-600:]}")
        return res
    finally:
        p.terminate(); p.wait(10); log.close()
b.RUNNERS["dash"] = run_dash

BOOKS = {  # key: title, subtitle, number in this folder, file name
    "numpy": ("NumPy: Data ka tez dimaag", "Bilkul aasaan Hinglish mein. Python book ke baad padho.", 1, "NumPy"),
    "pandas": ("Pandas: Data ka asli auzaar", "Bilkul aasaan Hinglish mein. NumPy book ke baad padho.", 3, "Pandas"),
    "da": ("Data Analyst: Zero se Naukri tak", "Excel, SQL, Python, Power BI, dashboards. Bilkul aasaan Hinglish mein.", 5, "Data-Analyst"),
}
if __name__ == "__main__":
    for k in [a for a in sys.argv[1:] if not a.startswith("--")] or [k for k in BOOKS if list(HERE.glob(f"{k}-hints*.md"))]:
        t, sub, n, name = BOOKS[k]
        b.build(k, t, sub, f"{n}-{name}-Book.pdf", f"{n + 1}-{name}-Solutions.pdf")
    print(b.stats); print("PROBLEMS:", len(b.problems)); print("\n".join(b.problems)); sys.exit(bool(b.problems))
