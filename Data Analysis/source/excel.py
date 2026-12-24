"""Builds the three Excel trackers (two in Learn/Excel Trackers, the 30 days one in Data Analysis) from plan.py.   ../../source/.tools/da/bin/python excel.py
Ticks, dates, notes and settings that are already in a file are read first and kept. Close the file in Excel/Numbers before running."""
import datetime as dt, os, re, sys, zipfile
from pathlib import Path
import openpyxl, xlsxwriter
from plan import FOLDER, START, FILES, STAGES, days
PLACE = {"1": FOLDER.parent / "Excel Trackers", "2": FOLDER, "3": FOLDER.parent / "Excel Trackers"}   # where each file lives; the links to the PDFs follow
S0 = dt.date.fromisoformat(START)
ST = ["Baaki", "Chal raha", "Ho gaya"]
GUESS = 7   # pages of a chapter whose PDF is not built yet
BOOKS = [("1 - 15 Din Python FastAPI AI ML.xlsx", "15 din: Python, FastAPI, AI aur ML", [0]),
         ("2 - 30 Din Data Analyst.xlsx", "30 din: Data Analyst", [1]),
         ("3 - Master Plan (sab kuch).xlsx", "Master Plan: saari books", list(range(len(STAGES))))]
# input columns of the sheets: they survive a rebuild
KEEP = {"Tracker": (4, 3, {8: "status", 9: "kab", 10: "samajh", 12: "note"}), "Din": (4, 0, {9: "ghante", 10: "note"})}   # header row, key column, columns (0-based)

def old_input(path):
    keep = {"Tracker": {}, "Din": {}, "set": {}, "jobs": []}
    if not path.exists(): return keep
    wb = openpyxl.load_workbook(path)
    for sh, (hdr, key, cols) in KEEP.items():
        for row in wb[sh].iter_rows(min_row=hdr + 1, values_only=True):
            if row[key] is not None: keep[sh][row[key]] = {c: row[c] for c in cols if row[c] is not None}
    keep["set"] = {c: wb["Dashboard"][c].value for c in ("C4", "C5", "C6")}
    if "Naukri" in wb.sheetnames: keep["jobs"] = [r[:8] for r in wb["Naukri"].iter_rows(min_row=5, values_only=True) if any(v is not None for v in r[:8])]
    return keep

def short(items):
    """Python 1-12, Project 1"""
    out = []
    for b in dict.fromkeys(x["b"] for x in items):
        ns = [x["n"] for x in items if x["b"] == b]
        if not b: out.append("Revision aur bacha hua kaam"); continue
        ch = sorted(int(n) for n in ns if n.isdigit()); g = []
        for n in ch:
            if g and n == g[-1][1] + 1: g[-1][1] = n
            else: g.append([n, n])
        parts = ([("chapter " + ", ".join(f"{a}-{z}" if a != z else str(a) for a, z in g))] if g else []) + [f"Project {n[1:]}" for n in ns if n[0] == "P"]
        out.append(f"{FILES[b][0]}: " + ", ".join(parts))
    return "; ".join(out)

def make(path, title, stages, keep, vals, home):
    """vals: values of the formulas {(sheet, cell): value}, so that previews show numbers too."""
    wb = xlsxwriter.Workbook(path); wb.set_calc_mode("auto")
    F = lambda **k: wb.add_format({"font_name": "Arial", "font_size": 10, "valign": "top", **k})
    INK, LINE, SOFT = "#1F2937", "#D9DCE3", "#EEF1F6"
    base, wrap, gray = F(), F(text_wrap=True), F(font_color="#5B6472")
    h1 = F(bold=True, font_size=16, font_color=INK); h2 = F(bold=True, font_size=12, font_color=INK)
    head = F(bold=True, bg_color=INK, font_color="white", text_wrap=True, valign="vcenter")
    date, num, dec, pct = F(num_format="ddd d mmm yyyy", align="left"), F(num_format="0"), F(num_format="0.0"), F(num_format="0%")
    inp = dict(bg_color="#FFF9DB", border=1, border_color=LINE)
    i_txt, i_date, i_num, i_dec = F(**inp, text_wrap=True), F(**inp, num_format="d mmm yyyy", align="left"), F(**inp, num_format="0", align="left"), F(**inp, num_format="0.0")
    due = F(num_format="ddd d mmm yyyy;;;", align="left"); headr = F(bold=True, bg_color=INK, font_color="white", align="right")
    big = F(bold=True, font_size=14, align="left"); bigp = F(bold=True, font_size=14, num_format="0%", align="left"); bigd = F(bold=True, font_size=14, num_format="0.0", align="left"); bigt = F(bold=True, font_size=14, num_format="d mmm yyyy", align="left")
    D, P, T = wb.add_worksheet("Dashboard"), wb.add_worksheet("Din"), wb.add_worksheet("Tracker")
    def f(ws, r, c, formula, fmt):
        cell = xlsxwriter.utility.xl_rowcol_to_cell(r, c); ws.write_formula(r, c, formula, fmt, vals.get((ws.name, cell), 0))
    mine = [d for d in days if d["s"] in stages]; first = next(i for i, d in enumerate(days) if d["s"] == stages[0])
    rows = [(n, d, x) for n, d in enumerate(mine, 1) for x in d["items"]]
    R0, R1, N1 = 5, 4 + len(rows), 4 + len(mine)          # Excel row numbers
    col = lambda c: f"Tracker!${c}${R0}:${c}${R1}"
    dcol = lambda c: f"Din!${c}$5:${c}${N1}"

    # ---- Tracker
    T.write(0, 0, "Tracker: har chapter aur project", h1); T.write(1, 0, "Sirf peele khaane bharo. Status dropdown se chuno. 'Dobara dekho' apne aap banta hai: samajh 1-3 par 2 din baad, 4-5 par 7 din baad.", gray)
    H = ["Din", "Tareekh", "Book", "ID", "Kya", "Page no.", "Kitne page", "Ghante (andaaz)", "Status", "Kab kiya", "Samajh (1-5)", "Dobara dekho", "Note", "Aaj #"]
    T.set_row(3, 30)
    for c, h in enumerate(H): T.write(3, c, h, head)
    for r, (n, d, x) in enumerate(rows, 4):
        e = r + 1; k = keep["Tracker"].get(x["id"], {})
        T.write(r, 0, n, num); f(T, r, 1, f"=Dashboard!$C$4+A{e}-1", date)
        if x["b"]: T.write_url(r, 2, "external:" + os.path.relpath(FOLDER / FILES[x["b"]][1], home), F(font_color="#1D4ED8", underline=1), FILES[x["b"]][0])
        else: T.write(r, 2, "Revision", base)
        T.write(r, 3, x["id"], gray); T.write(r, 4, (f"Project {x['n'][1:]}: " if x["n"][0] == "P" else f"{x['n']}. " if x["n"].isdigit() else "") + x["t"], wrap)
        if x["pg"]: T.write(r, 5, x["pg"], num)
        else: T.write(r, 5, "", base)
        T.write(r, 6, 0 if x["n"][0] in "PR" else x["p"] or GUESS, num)
        f(T, r, 7, f"=Dashboard!$C$6/60" if x["n"][0] in "PR" else f"=G{e}*Dashboard!$C$5/60", dec)
        T.write(r, 8, k.get(8, ST[0]), i_txt)
        for c, fm in ((9, i_date), (10, i_num), (12, i_txt)):
            v = k.get(c); (T.write_datetime if isinstance(v, (dt.date, dt.datetime)) else T.write)(r, c, v if v is not None else "", fm) if v is not None else T.write_blank(r, c, None, fm)
        f(T, r, 11, f'=IF(OR(I{e}<>"Ho gaya",J{e}=""),"",J{e}+IF(K{e}="",7,IF(K{e}>=4,7,2)))', due)
        f(T, r, 13, f'=IF(B{e}=Dashboard!$C$9,COUNTIF(B$5:B{e},Dashboard!$C$9),0)', num)
    for c, w in enumerate((5, 17, 22, 9, 52, 9, 9, 10, 12, 13, 10, 17, 30, 6)): T.set_column(c, c, w, None, {"hidden": c == 13})
    T.data_validation(4, 8, R1 - 1, 8, {"validate": "list", "source": ST})
    T.data_validation(4, 10, R1 - 1, 10, {"validate": "integer", "criteria": "between", "minimum": 1, "maximum": 5, "ignore_blank": True, "error_message": "1 se 5 ke beech"})
    T.data_validation(4, 9, R1 - 1, 9, {"validate": "date", "criteria": ">=", "value": dt.date(2026, 1, 1), "ignore_blank": True, "error_message": "Tareekh likho"})
    good, late, now = wb.add_format({"font_color": "#15803D", "bg_color": "#E8F5EC"}), wb.add_format({"font_color": "#B42318"}), wb.add_format({"bg_color": "#E0E7FF"})
    T.conditional_format(4, 0, R1 - 1, 8, {"type": "formula", "criteria": '=$I5="Ho gaya"', "format": good, "stop_if_true": True})
    T.conditional_format(4, 0, R1 - 1, 4, {"type": "formula", "criteria": "=$B5=TODAY()", "format": now})
    T.conditional_format(4, 0, R1 - 1, 1, {"type": "formula", "criteria": "=$B5<TODAY()", "format": late})
    T.conditional_format(4, 11, R1 - 1, 11, {"type": "formula", "criteria": '=AND($L5<>"",$L5<=TODAY())', "format": late})
    T.freeze_panes(4, 5); T.autofilter(3, 0, R1 - 1, 12)

    # ---- Din: one row a day
    P.write(0, 0, "Din-wise plan aur roz ka log", h1); P.write(1, 0, "Raat ko do khaane bharo: asli ghante aur note. Baaki sab Tracker se apne aap aata hai.", gray)
    P.set_row(3, 30)
    for c, h in enumerate(["Din", "Tareekh", "Hissa", "Kya padhna hai", "Raat ka test / kaam", "Kul cheezein", "Ho gayi", "Kitna hua", "Ghante (andaaz)", "Asli ghante", "Note"]): P.write(3, c, h, head)
    for r, d in enumerate(mine, 4):
        e = r + 1; k = keep["Din"].get(r - 3, {}); txt = short(d["items"])
        P.set_row(r, 13.5 * max(1, -(-len(txt) // 42), -(-len(d["goal"]) // 46)) + 3)
        P.write(r, 0, r - 3, num); f(P, r, 1, f"=Dashboard!$C$4+A{e}-1", date); P.write(r, 2, STAGES[d["s"]][0].split(":")[0], wrap); P.write(r, 3, txt, wrap); P.write(r, 4, d["goal"], wrap)
        f(P, r, 5, f"=COUNTIF({col('A')},A{e})", num); f(P, r, 6, f'=COUNTIFS({col("A")},A{e},{col("I")},"Ho gaya")', num); f(P, r, 7, f"=G{e}/F{e}", pct); f(P, r, 8, f"=SUMIF({col('A')},A{e},{col('H')})", dec)
        for c, fm in ((9, i_dec), (10, i_txt)): P.write(r, c, k[c], fm) if c in k else P.write_blank(r, c, None, fm)
    for c, w in enumerate((5, 17, 20, 44, 48, 9, 8, 12, 10, 10, 32)): P.set_column(c, c, w)
    P.conditional_format(4, 7, N1 - 1, 7, {"type": "data_bar", "bar_color": "#86C79B", "bar_solid": True, "min_type": "num", "max_type": "num", "min_value": 0, "max_value": 1})
    P.conditional_format(4, 0, N1 - 1, 4, {"type": "formula", "criteria": "=$B5=TODAY()", "format": now})
    P.conditional_format(4, 0, N1 - 1, 1, {"type": "formula", "criteria": "=AND($B5<TODAY(),$H5<1)", "format": late})
    P.freeze_panes(4, 2)

    # ---- Dashboard
    D.hide_gridlines(2); D.set_column(0, 0, 2); D.set_column(1, 1, 34); D.set_column(2, 2, 18); D.set_column(3, 6, 12); D.set_column(7, 7, 3); D.set_column(8, 8, 22); D.set_column(9, 9, 56); D.set_column(10, 10, 12)
    D.write("B1", title, h1); D.write("B2", "Peele khaane badal sakte ho. Baaki sab apne aap chalta hai.", gray)
    st = keep["set"]
    D.write("B4", "Shuru karne ki tareekh", base); v = st.get("C4"); D.write_datetime("C4", v if isinstance(v, (dt.date, dt.datetime)) else S0 + dt.timedelta(first), i_date)
    D.write("B5", "Ek page mein minute (mera andaaz)", base); D.write("C5", st.get("C5") or 8, i_num)
    D.write("B6", "Ek project ya revision mein minute (andaaz)", base); D.write("C6", st.get("C6") or 90, i_num)
    D.write("B8", "Aaj ka haal", h2)
    L = [("Aaj", "=TODAY()", bigt), ("Aaj plan ka din number", f'=IF(C9<C4,"Abhi shuru nahi",IF(C9>C4+{len(mine)}-1,"Plan khatam",C9-C4+1))', big), ("Kul cheezein", f"=COUNTA({col('D')})", big), ("Ho gayi", f'=COUNTIF({col("I")},"Ho gaya")', big),
         ("Kitna hua", "=C12/C11", bigp), ("Aaj se pehle ki baaki", f'=COUNTIFS({col("B")},"<"&C9,{col("I")},"<>Ho gaya")', big), ("Bache ghante (andaaz)", f'=SUM({col("H")})-SUMIF({col("I")},"Ho gaya",{col("H")})', bigd),
         ("Ab tak asli ghante", f"=SUM({dcol('J')})", bigd), ("", "", big), ("Plan ka aakhri din", f"=C4+{len(mine)}-1", bigt)]
    L[8] = ("Aaj tak dobara dekhne wale", f'=COUNTIF({col("L")},"<="&C9)', big)
    for r, (a, b, fm) in enumerate(L, 8): D.write(r, 1, a, base); f(D, r, 2, b, fm); D.set_row(r, 20)
    D.write("I8", "Aaj ka kaam", h2)
    most = max(len(d["items"]) for d in mine)
    for c, h in enumerate(("Book", "Kya", "Status")): D.write(8, 8 + c, h, head)
    for j in range(8, 9 + most): D.set_row(j, 20)
    for j in range(1, most + 1):
        for c, src in enumerate("CEI"): f(D, 8 + j, 8 + c, f'=IFERROR(INDEX({col(src)},MATCH({j},{col("N")},0)),"")', base)
    r = max(20, 11 + most)
    D.write(r, 1, "Hissa / book", h2); r += 1
    for c, h in enumerate(("Naam", "Kul", "Ho gaya", "Kitna hua", "Pehla din", "Aakhri din")): D.write(r, 1 + c, h, headr if 0 < c < 4 else head)
    top = r + 1
    if len(stages) > 1:
        for s in stages:
            r += 1; e = r + 1; a = [i for i, d in enumerate(mine, 1) if d["s"] == s]; D.write(r, 1, STAGES[s][0], wrap)
            f(D, r, 2, f"=SUM(Din!$F${a[0]+4}:$F${a[-1]+4})", num); f(D, r, 3, f"=SUM(Din!$G${a[0]+4}:$G${a[-1]+4})", num); f(D, r, 4, f"=D{e}/C{e}", pct); f(D, r, 5, f"=$C$4+{a[0]}-1", F(num_format="d mmm yy", align="left")); f(D, r, 6, f"=$C$4+{a[-1]}-1", F(num_format="d mmm yy", align="left"))
            D.set_row(r, 27 if len(STAGES[s][0]) > 32 else 15)
        r += 1
    cht = r + 1
    for k in dict.fromkeys(x["b"] for _, _, x in rows if x["b"]):
        r += 1; e = r + 1; a = [n for n, _, x in rows if x["b"] == k]; D.write(r, 1, FILES[k][0], base)
        f(D, r, 2, f"=COUNTIF({col('C')},B{e})", num); f(D, r, 3, f'=COUNTIFS({col("C")},B{e},{col("I")},"Ho gaya")', num); f(D, r, 4, f"=D{e}/C{e}", pct); f(D, r, 5, f"=$C$4+{min(a)}-1", F(num_format="d mmm yy", align="left")); f(D, r, 6, f"=$C$4+{max(a)}-1", F(num_format="d mmm yy", align="left"))
    D.conditional_format(top, 4, r, 4, {"type": "data_bar", "bar_color": "#86C79B", "bar_solid": True, "min_type": "num", "max_type": "num", "min_value": 0, "max_value": 1})
    ch = wb.add_chart({"type": "bar"}); ch.add_series({"categories": ["Dashboard", cht, 1, r, 1], "values": ["Dashboard", cht, 4, r, 4], "fill": {"color": "#2F7D4F"}, "gap": 50, "data_labels": {"value": True, "num_format": "0%"}})
    ch.set_title({"name": "Har book kitni hui", "name_font": {"name": "Arial", "size": 12}, "overlay": False}); ch.set_legend({"none": True}); ch.set_y_axis({"reverse": True, "num_font": {"name": "Arial"}}); ch.set_x_axis({"min": 0, "max": 1, "num_format": "0%", "major_gridlines": {"visible": True, "line": {"color": LINE}}, "label_position": "low"})
    ch.set_size({"width": 620, "height": 120 + 32 * (r - cht + 1)}); D.insert_chart(max(20, 11 + most), 8, ch)
    r += 2; D.write(r, 1, "Kaise chalana hai", h2)
    G = ["Subah Dashboard kholo: 'Aaj ka kaam' dekho.", "Chapter hone par Tracker mein Status, Kab kiya aur Samajh bharo.", "Raat ko Din sheet mein asli ghante likho.", "Peeche reh gaye to naya chapter rok kar pehle 'baaki' nipta lo, ya tareekh aage karo.",
         "Page no. book ki PDF ka page hai. Book ke naam par click karne se PDF khulti hai, jab file apne folder mein ho."]
    if 1 in stages: G.append(f"NumPy, Pandas aur Data Analyst ke chapter ke page abhi andaaz hain ({GUESS} page har chapter)." if not all(x["pg"] for _, _, x in rows if x["b"] in ("np", "pd", "da")) else "Har chapter ke page number asli PDF se liye hain.")
    if len(stages) > 1: G.append("Is file mein 15 din aur 30 din wale plan bhi hain. Ek hi jagah tick karo: teeno Excel aapas mein jude nahi hain.")
    for i, g in enumerate(G, 1): D.write(r + i, 1, f"{i}. {g}", base)

    # ---- the analyst's job hunt
    if 1 in stages:
        J = wb.add_worksheet("Naukri"); J.write(0, 0, "Naukri tracker", h1); J.write(1, 0, "Pehli row sirf namoona hai, use mita do. Dashboard aur SQL taiyaar hote hi bharna shuru karo.", gray)
        for c, h in enumerate(("Tareekh", "Company", "Role", "Kahan mila", "Status", "Agla kadam", "Kab", "Note")): J.write(3, c, h, head)
        jobs = keep["jobs"] or [(dt.date(2027, 2, 6), "Namoona Pvt Ltd (nakli)", "Junior Data Analyst", "LinkedIn", "Apply kiya", "Follow-up mail", dt.date(2027, 2, 13), "JD mein SQL + Power BI")]
        for r in range(60):
            for c in range(8):
                v = jobs[r][c] if r < len(jobs) else None; fm = i_date if c in (0, 6) else i_txt
                J.write_blank(4 + r, c, None, fm) if v is None else J.write_datetime(4 + r, c, v, fm) if isinstance(v, (dt.date, dt.datetime)) else J.write(4 + r, c, v, fm)
        J.data_validation(4, 4, 63, 4, {"validate": "list", "source": ["Apply kiya", "Call aaya", "Test", "Interview", "Offer", "Reject"]})
        for c, w in enumerate((13, 26, 24, 16, 14, 24, 13, 34)): J.set_column(c, c, w)
        J.freeze_panes(4, 0)
    for ws in wb.worksheets(): ws.set_landscape(); ws.set_paper(9); ws.fit_to_pages(1, 0)
    for ws in (P, T): ws.repeat_rows(3)
    wb.close()
    with zipfile.ZipFile(path) as z: parts = [(i, z.read(i)) for i in z.infolist()]     # links with / work on Mac and Windows
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for i, b in parts: z.writestr(i, re.sub(rb'Target="[^"]*\\[^"]*"', lambda m: m[0].replace(b"\\", b"/"), b) if i.filename.endswith(".rels")
                                      else re.sub(rb'(<c r="[A-Z]+\d+" s="\d+")(><f>[^<]*</f><v></v>)', rb'\1 t="str"\2', b) if "worksheets/sheet" in i.filename else b)   # an empty text, not 0
    return len(rows), len(mine)

def values(path):
    """Runs every formula with the `formulas` package and returns the results."""
    import formulas
    sol = formulas.ExcelModel().loads(str(path)).finish().calculate(); out = {}
    for k, v in sol.items():
        m = re.fullmatch(r"'\[[^\]]+\]([^']+)'!([A-Z]+\d+)", str(k))
        if m:
            x = v.value[0, 0]; out[(next(s for s in ("Dashboard", "Din", "Tracker", "Naukri") if s.upper() == m[1].upper()), m[2])] = x.item() if hasattr(x, "item") else str(x) if not isinstance(x, (int, float, str)) else x
    return out

if __name__ == "__main__":
    for name, title, stages in BOOKS:
        if any(a.isdigit() for a in sys.argv[1:]) and name[0] not in sys.argv[1:]: continue
        home = PLACE[name[0]]; p = home / name; keep = old_input(p); tmp = Path(sys.argv[0]).resolve().parent / f".tmp-{name[0]}.xlsx"
        make(tmp, title, stages, keep, {}, home); vals = values(tmp); tmp.unlink()
        bad = {k: v for k, v in vals.items() if isinstance(v, str) and v.startswith("#")}
        n = make(p, title, stages, keep, vals, home)
        print(name, n, "cheezein, din;", len(vals), "cells; errors:", list(bad.items())[:5], {c: vals.get(("Dashboard", c)) for c in ("C9", "C10", "C11", "C12", "C14", "C15", "C17", "C18")})
