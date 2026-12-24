"""python peek.py book regex [pics.png] : shows title + output boxes of matching chapters/solutions; screenshots go to pics.png."""
import sys, re, html, io, contextlib
book, pat = sys.argv[1], re.compile(sys.argv[2]); pics = sys.argv[3] if len(sys.argv) > 3 else None
sys.argv = ["x", book, "--check"]; sys.path.insert(0, ".")
import build as b
real = b.cached
def spy(key, make):
    h = real(key, make); name = key[:60].split("\n")[0]
    if pat.search(name): imgs.extend((name, *x) for x in re.findall(r"image/png;base64,([^\"]+)\"><figcaption>(.*?)<", h))
    if pat.search(name): out.append((name, re.findall(r'<div class="(?:out|err|term)"><span class="lab">(.*?)</span><pre>(.*?)</pre>', h, flags=re.S)))
    return h
out = []; imgs = []; b.cached = spy
screen = io.StringIO()
with contextlib.redirect_stdout(screen): b.build(book, *b.BOOKS[book][:2], "x", "y")
num = lambda n: [int(x) for x in re.findall(r"\d+", n)[:2]]
for n, bs in sorted(out, key=lambda x: (" sol " in x[0], num(x[0]))):
    if bs: print("##", n[:46]); [print(html.unescape(t)) for l, t in bs]

print("=====", *[l[:900] for l in screen.getvalue().split("\n") if "hints do" not in l and "no solution" not in l], *[str(x)[:900] for x in b.problems if "hints do" not in str(x) and "no solution" not in str(x)], sep="\n")

if pics:
    import pymupdf, base64
    pg = pymupdf.open().new_page(width=1500, height=1900); x = y = 10; mh = 0
    for name, d, cap in sorted(imgs, key=lambda i: num(i[0])):
        p = pymupdf.Pixmap(base64.b64decode(d)); w, h = p.width / 3, p.height / 3
        if x + w > 1490: x = 10; y += mh + 26; mh = 0
        pg.insert_image((x, y + 14, x + w, y + 14 + h), pixmap=p); pg.draw_rect((x, y + 14, x + w, y + 14 + h), color=(.6, .6, .6))
        pg.insert_text((x, y + 10), f"{name[:26]} | {html.unescape(cap)[:40]}", fontsize=8); x += w + 12; mh = max(mh, h)
    pg.set_cropbox((0, 0, 1500, min(1900, y + mh + 30))); pg.get_pixmap(dpi=90).save(pics)
