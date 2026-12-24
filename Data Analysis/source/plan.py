"""The study plan: 15 days, then 30 days Data Analyst, then everything that is left. sheet.py (HTML) and excel.py use it."""
import json, re, sys
from pathlib import Path
import pymupdf
HERE = Path(__file__).resolve().parent; FOLDER = HERE.parent; LEARN = FOLDER.parent
START = "2026-12-26"
FILES = {"py": ("Python", "../1-Python-Book.pdf"), "fa": ("FastAPI", "../3-FastAPI-Book.pdf"), "ai": ("AI Agents", "../5-AI-Agents-Book.pdf"), "ml": ("ML", "../21-ML-Book.pdf"),
         "np": ("NumPy", "1-NumPy-Book.pdf"), "pd": ("Pandas", "3-Pandas-Book.pdf"), "da": ("Data Analyst", "5-Data-Analyst-Book.pdf"),
         "db": ("Databases", "../13-Databases-Book.pdf"), "dsa": ("DSA", "../25-DSA-Book.pdf"), "do": ("DevOps", "../23-DevOps-Book.pdf"), "aws": ("AWS", "../19-AWS-Book.pdf"),
         "js": ("JavaScript + TypeScript", "../11-JavaScript-TypeScript-Book.pdf"), "node": ("Node", "../15-Node-Book.pdf"), "react": ("React + Next.js", "../17-React-Next-Book.pdf"),
         "java": ("Java", "../7-Java-Book.pdf"), "spring": ("Spring Boot", "../9-Spring-Boot-Book.pdf")}

def outline(prefix):
    """Titles for books that are not built yet."""
    s = (HERE / "OUTLINE.md").read_text(); s = s[s.index(f"\n# {prefix} ("):]; s = s[:s.find("\n# ", 5)] if s.find("\n# ", 5) > 0 else s
    return {int(m[1]): m[2] for m in re.finditer(r"^(\d+)\. (.+?) -- ", s, re.M)}

def toc(key):
    p = (FOLDER / FILES[key][1]).resolve(); out = {}
    if not p.exists(): return {n: (t, 0, 0) for n, t in outline({"np": "numpy", "pd": "pandas", "da": "da"}[key]).items()}
    d = pymupdf.open(p); L = [(" ".join(t.split()), pg) for _, t, pg in d.get_toc()]
    L = [x for x in L if re.match(r"\d+\. |Part \d|Project \d|Revision Test|Aage kya|Topic Map|.*Dictionary", x[0])] + [("", len(d))]   # not the headings inside a chapter
    for (t, pg), (_, nxt) in zip(L, L[1:]):
        if m := re.match(r"(\d+)\. (.+)", t): out[int(m[1])] = (m[2], pg, max(1, nxt - pg))
        elif m := re.match(r"Project (\d+)[^:]*: (.+)", t): out["P" + m[1]] = (m[2], pg, max(1, nxt - pg))
    return out
TOC = {k: toc(k) for k in FILES}
def item(k, n):
    t, pg, pages = TOC[k].get(n) or (("is Part ka project", 0, 0) if isinstance(n, str) else sys.exit(f"{k} {n} is not in the book"))
    return {"id": f"{k}-{n}", "b": k, "n": str(n), "t": t, "pg": pg, "p": pages}
r = lambda a, b: list(range(a, b + 1))


# stage 1: fifteen tight days
TIGHT = [
 ("py", r(1, 12), "P1", "Bina dekhe: ek list aur ek dictionary par loop chala kar total nikaalo."),
 ("py", r(13, 24), "P4", "Bina dekhe: ek function likho jo JSON file padhe aur file na mile to sambhal le."),
 ("py", r(25, 35), "P5", "Bina dekhe: ek dataclass banao, aur ek decorator jo function ka naam print kare."),
 ("py", r(37, 41) + r(43, 46) + [48, 50, 51], "P7", "Bina dekhe: ek async function, ek pytest test aur type hints wala function likho."),
 ("fa", r(1, 12), "P1", "Bina dekhe: Pydantic model ke saath GET aur POST wali chhoti API banao, /docs mein chalao."),
 ("fa", r(13, 20), "P2", "Zubaani samjhao: login se token tak kya hota hai, aur Depends kyun lagta hai."),
 ("ai", r(5, 9) + [12, 14, 15, 16, 17, 18], "P2", "Zubaani samjhao: token, context window, temperature, embedding aur RAG."),
 ("ai", [19] + r(21, 28), "P4", "Bina dekhe: agent loop ke chaar kadam likho, aur ek tool ki definition banao."),
 ("ai", [29, 31, 32, 33, 35, 36, 39, 42, 43], "P8", "Zubaani samjhao: MCP server kya deta hai, aur chhoti aur lambi yaaddasht mein farak."),
 ("ai", [46, 49, 50, 85, 87, 88, 94, 98, 100], "P9", "Zubaani samjhao: workflow aur agent mein farak, aur prompt injection se bachaav."),
 ("ml", [1, 2, 3, 4, 9, 11], "P1", "Zubaani samjhao: supervised aur unsupervised mein farak, aur train/test kyun baantte hain."),
 ("ml", [12, 13, 14, 17, 18, 20], "P4", "Bina dekhe: Pandas mein CSV padho, khaali khaane gino aur groupby se ausat nikaalo."),
 ("ml", [22, 23, 26, 27, 28, 30], "P5", "Bina dekhe: scaling aur encoding wali ek sklearn Pipeline likho."),
 ("ml", [33, 34, 35, 39, 41, 42, 44], "P7", "Zubaani samjhao: precision aur recall, kab kaunsa zaroori hai."),
 ("ml", [46, 47, 48, 50, 52, 67, 68], "P8", "Apne 15 din ke projects GitHub par daalo. Har ek ka chhota README likho."),
]
# stage 2: thirty days for the data analyst role. (chapters and projects, what to do), None = revision day
DA30 = [
 ([("np", r(1, 5)), ("np", ["P1"])], ""), ([("np", r(6, 10)), ("np", ["P2"])], ""),
 ([("pd", r(1, 4)), ("pd", ["P1"])], ""), ([("pd", r(5, 8)), ("pd", ["P2"])], ""), ([("pd", r(9, 12)), ("pd", ["P3"])], ""), ([("pd", r(13, 16))], ""),
 ([("pd", ["P4"])], "NumPy aur Pandas ke galat sawaal dobara karo, phir final project."),
 ([("da", r(1, 4)), ("da", ["P1"])], ""), ([("da", [5, 6])], "Excel mein khud karo: SUMIFS aur XLOOKUP."), ([("da", [7, 8]), ("da", ["P2"])], ""),
 ([("da", [9, 10])], ""), ([("da", [11, 12])], "Bina dekhe: har category ka top 3 saaman, window function se."), ([("da", [13]), ("da", ["P3"])], ""),
 (None, "SQL ke 20 interview sawaal bina dekhe karo. Resume ka pehla draft likho."),
 ([("da", [14, 15, 16])], ""), ([("da", [17, 18]), ("da", ["P4"])], ""), ([("da", [19, 20])], ""), ([("da", [21, 22])], "Zubaani samjhao: feature, label aur leakage, apne project ke example se."), ([("da", [23, 24]), ("da", ["P5"])], ""),
 ([("da", [25, 26])], ""), ([("da", [27, 28]), ("da", ["P6"])], ""), ([("da", [29, 30])], ""), ([("da", [31, 32])], "Power BI Desktop sirf Windows par chalta hai. Mac ho to DAX padho aur Pandas wala hisaab chalao."), ([("da", [33]), ("da", ["P7"])], ""),
 (None, "Teen project ke README aur dashboard ke link theek karo. LinkedIn update karo."),
 ([("da", [34, 35])], ""), ([("da", [36, 37])], ""), ([("da", [38, 39])], "Resume poora karo. Aaj se roz naukri ke liye apply karo."), ([("da", [40]), ("da", ["P8"])], "Final project shuru karo."),
 (None, "Final project poora karo, GitHub par daalo, aur kisi ko 5 minute mein samjhao."),
]
# stage 3 and later: what is left, about 3 hours a day
REST = [("Backend mazboot", "Git, Python aur FastAPI ka baaki hissa, aur database gehraai se. Analyst aur AI, dono mein roz lagta hai.", [("ai", [1, 2, 3, 4, "P1"]), ("py", None), ("fa", None), ("db", None)]),
        ("App ko live karo", "Docker, CI/CD, Redis, AWS. Banayi hui cheez duniya tak pahunchao.", [("do", None), ("aws", None)]),
        ("ML gehraai se", "Jo ML chapter 15 din mein chhoote the.", [("ml", None)]),
        ("AI gehraai se", "LLM andar se, fine-tuning, RAG pro, production.", [("ai", None)]),
        ("Web: frontend aur Node", "Apni AI app ko chehra do.", [("js", None), ("node", None), ("react", None)]),
        ("Java aur Spring Boot", "Sabse aakhir mein. Naukri mein Java na chahiye to chhod sakte ho.", [("java", None), ("spring", None)])]
PROJECT = 11   # one project counts like this many pages (90 minutes at 8 minutes a page)
BUDGET = 22    # pages a day in the last stages
EXERCISE = "Har chapter ke kam se kam 2 Practice sawaal khud karo, phir Solutions se milao."

STAGES = [("15 din: Python, FastAPI, AI, ML", "Tight. Sirf woh chapter jo sabse pehle kaam aate hain."), ("30 din: Data Analyst", "NumPy, Pandas, Excel, SQL, EDA, dashboard, portfolio. Iske baad naukri ke liye apply karna shuru.")] + [(n, w) for n, w, _ in REST]
days, seen = [], set()
def add(stage, items, goal, rest=False):
    for x in items: seen.add((x["b"], x["n"]))
    if rest: items = items + [{"id": f"rest-{len(days) + 1}", "b": "", "n": "R", "t": "Revision aur bacha hua kaam", "pg": 0, "p": 0}]
    names = list(dict.fromkeys(FILES[x["b"]][0] for x in items if x["b"]))
    days.append({"s": stage, "name": " + ".join(names) or "Revision", "items": items, "goal": goal or EXERCISE})
for k, c, p, g in TIGHT: add(0, [item(k, n) for n in c + [p]], g)
for its, g in DA30: add(1, [item(k, n) for k, c in its or [] for n in c], g, its is None)
order = lambda k: list(TOC[k])       # the order of the book, projects at the end of their part
left = lambda k: [n for n in order(k) if (k, str(n)) not in seen]
weight = lambda x: PROJECT if x["n"][0] == "P" else x["p"]
side = [item("dsa", n) for n in left("dsa")]
since = 0
for si, (_, _, books) in enumerate(REST, 2):
    q = [item(k, n) for k, ns in books for n in (ns or left(k)) if (k, str(n)) not in seen]
    ids = set(); q = [x for x in q if not (x["id"] in ids or ids.add(x["id"]))]
    while q:
        since += 1
        if since % 7 == 0: add(si, [], "Is hafte ke galat sawaal dobara karo. Naya kuch nahi.", True); continue
        today, used = [], 0
        dsa = side.pop(0) if side and since % 2 else None
        if dsa: used = weight(dsa)
        while q and (not today or used + weight(q[0]) <= BUDGET): used += weight(q[0]); today.append(q.pop(0))
        add(si, today + ([dsa] if dsa else []), "")
assert not side, "DSA does not fit"
missing = [(k, n) for k in FILES for n in TOC[k] if (k, str(n)) not in seen]
ids = [x["id"] for d in days for x in d["items"]]; assert len(ids) == len(set(ids)), "a chapter is there twice"
assert not missing, missing
if __name__ == "__main__":
    for i, (n, _) in enumerate(STAGES):
        D = [j for j, d in enumerate(days, 1) if d["s"] == i]; w = [sum(map(weight, days[j - 1]["items"])) for j in D]
        print(f"{n}: din {D[0]}-{D[-1]}, page+project per day max {max(w)}, average {sum(w) / len(w):.0f}")
    print(len(ids), "cheezein,", len(days), "din")
