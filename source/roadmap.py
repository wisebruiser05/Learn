"""Builds the two roadmap pages from roadmap-ai.md and roadmap-ml.md.

Run:  .tools/venv/bin/python roadmap.py          (pages + Topic Map chapters)
      .tools/venv/bin/python roadmap.py --links  (also opens every resource link)

Format of the .md files:
  # Section title
  > Group title
  ## Topic title | level 1-3 | chapters | id (only when the title is not unique)
  K: kahani   M: matlab   G: galti   Y: yaad rakho   P: project mein kahan
  ```lang ... ```   example
  - official | Link title | https://...
Topics of the first version of the AI page keep their id (saved progress) and links: roadmap-old.json.
"""
import hashlib, html, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import markdown
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

HERE = Path(__file__).resolve().parent
OLD = json.loads((HERE / "roadmap-old.json").read_text())
LABEL = {"K": ("kahani", "Kahani"), "M": ("matlab", "Matlab kya hai"), "E": ("ex", "Example"), "G": ("galti", "Galti mat karna"),
         "Y": ("yaad", "Yaad rakho"), "P": ("proj", "Real project mein")}
PAGES = {
    "ai": dict(file="AI Agents Roadmap.html", key="ai-agents-roadmap-progress", title="AI Roadmap: Zero se Real Project", logo="AI",
               sub="AI, LLM, inference, fine-tuning, RAG, agents aur production. Aasaan Hinglish mein.", book="agents", bookname="AI Agents book", mapfile="agents-17-map.md"),
    "ml": dict(file="ML Roadmap.html", key="ml-roadmap-progress", title="ML Roadmap: Zero se Real Project", logo="ML",
               sub="Maths se MLOps tak, poori machine learning. Aasaan Hinglish mein.", book="ml", bookname="ML book", mapfile="ml-13-map.md"),
}
problems = []

def parse(name):
    old = {}
    for i, n in OLD.items(): old.setdefault(n["t"].strip(), []).append(i)
    sections, nodes, node = [], {}, None
    text = (HERE / f"roadmap-{name}.md").read_text()
    code, field = None, None
    for ln in text.split("\n"):
        if code is not None:
            if ln.startswith("```"): node["f"]["E"] = node["f"].get("E", "") + block(*code); code = None
            else: code[1].append(ln)
        elif ln.startswith("```"): code = (ln[3:].strip() or "text", [])
        elif ln.startswith("# "): sections.append({"t": ln[2:].strip(), "g": [{"items": []}]})
        elif ln.startswith("> "):
            g = {"h": ln[2:].strip(), "items": []}
            if sections[-1]["g"][-1]["items"]: sections[-1]["g"].append(g)
            else: sections[-1]["g"][-1] = g
        elif ln.startswith("## "):
            p = [x.strip() for x in ln[3:].split(" | ")] + [""] * 3
            t, lvl, ch, i = p[:4]
            if not i:
                i = old[t][0] if name == "ai" and len(old.get(t, [])) == 1 else hashlib.sha1(f"{name}:{t}".encode()).hexdigest()[:12]
            if i in nodes: problems.append(f"{name}: topic twice: {t}")
            if lvl not in "123" or not lvl: problems.append(f"{name}: no level: {t}")
            node = nodes[i] = {"t": t, "l": int(lvl or 1), "c": ch, "f": {}, "r": list(OLD[i]["r"]) if name == "ai" and i in OLD else []}
            sections[-1]["g"][-1]["items"].append(i); field = None
        elif m := re.match(r"([KMGYP]): (.+)", ln): field = m[1]; node["f"][field] = node["f"].get(field, "") + m[2]
        elif m := re.match(r"- (\w+) \| (.+?) \| (https?://\S+)$", ln): node["r"].append([m[1], m[2], m[3]])
        elif ln.strip() and field: node["f"][field] += "\n" + ln
    for i, n in nodes.items():
        miss = set("KMGYP") - set(n["f"])
        if miss: problems.append(f"{name}: {n['t']}: missing {sorted(miss)}")
        f = n.pop("f")
        n["d"] = "".join(f'<section class="b {LABEL[k][0]}"><h3>{LABEL[k][1]}</h3>{f[k] if k == "E" else markdown.markdown(f[k], extensions=["tables", "sane_lists"])}</section>' for k in "KMEGYP" if k in f)
        n["r"] = [list(x) for x in dict.fromkeys(map(tuple, n["r"]))]
    if name == "ai":
        for i in set(OLD) - set(nodes): problems.append(f"ai: old topic lost: {OLD[i]['t']} ({i})")
    return {"sections": sections, "nodes": nodes}

def block(lang, lines):
    code = "\n".join(lines)
    for l in lines:
        if len(l) > 72: problems.append(f"wide code line: {l}")
    return highlight(code, get_lexer_by_name(lang), HtmlFormatter(cssclass="hl", style="friendly"))

def topic_map(name, d, p):
    """The last chapter of the book: which topic is in which chapter."""
    out = ["## Topic Map: roadmap ka kaunsa topic kahan", "", f"Roadmap page (`{p['file']}`) kholo. Chapter khatam hone par uske topics par tick lagao.", ""]
    for s in d["sections"]:
        out += [f"### {s['t']}", "", "| Topic | Chapter |", "|---|---|"]
        out += [f"| {d['nodes'][i]['t']} | {d['nodes'][i]['c'] or '-'} |" for g in s["g"] for i in g["items"]] + [""]
    (HERE / p["mapfile"]).write_text("\n".join(out))

def check_chapters(name, d, p):
    nums = {int(m) for f in HERE.glob(f"{p['book']}-[0-9]*.md") if "solutions" not in f.name for m in re.findall(r"^## (\d+)\.", f.read_text(), flags=re.M)}
    used = set()
    for n in d["nodes"].values():
        for c in re.findall(r"\d+", n["c"]):
            used.add(int(c))
            if int(c) not in nums: problems.append(f"{name}: {n['t']}: chapter {c} is not in the book")
    if nums - used: problems.append(f"{name}: chapters without a topic: {sorted(nums - used)}")

def check_links(pages):
    urls = {x[2]: n["t"] for d in pages for n in d["nodes"].values() for x in n["r"]}
    def one(u):   # curl keeps a hard limit for the whole request
        r = subprocess.run(["curl", "-sL", "-o", "/dev/null", "-m", "12", "-r", "0-2000", "-A", "Mozilla/5.0", "-w", "%{http_code}", "--", u], capture_output=True, text=True)
        return u, int(r.stdout or 0)
    with ThreadPoolExecutor(40) as pool: res = list(pool.map(one, urls))
    bad = [(u, s) for u, s in res if s not in (200, 206)]
    print(f"{len(urls)} links, {len(bad)} to look at"); [print("  ", s, u, "|", urls[u]) for u, s in bad]

if __name__ == "__main__":
    T = (HERE / "roadmap-template.html").read_text()
    pages = []
    for name, p in PAGES.items():
        if not (HERE / f"roadmap-{name}.md").exists(): continue
        d = parse(name); pages.append(d)
        s = T
        for k, v in {"TITLE": html.escape(p["title"]), "SUB": html.escape(p["sub"]), "LOGO": p["logo"], "KEY": p["key"], "BOOK": p["bookname"],
                     "HL": HtmlFormatter(style="friendly").get_style_defs(".hl") , "HLDARK": HtmlFormatter(style="github-dark").get_style_defs(".hl"),
                     "DATA": json.dumps(d, ensure_ascii=False).replace("</", "<\\/")}.items(): s = s.replace("{{" + k + "}}", v)
        check_chapters(name, d, p)
        live = not problems and "--preview" not in sys.argv   # an unfinished page never replaces the real one
        out = HERE.parent if live else HERE / ".tools/preview"
        out.mkdir(exist_ok=True); (out / p["file"]).write_text(s)
        if live: topic_map(name, d, p)
        print(f"{out / p['file']}: {len(d['sections'])} sections, {len(d['nodes'])} topics, {len(s) // 1000} KB")
    if "--links" in sys.argv: check_links(pages)
    print("PROBLEMS:", len(problems)); print("\n".join(problems[:60]))
    sys.exit(bool(problems))
