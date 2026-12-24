"""python pages.py file.pdf out.png 1,5,9 : contact sheet of pages."""
import sys, pymupdf
d = pymupdf.open(sys.argv[1]); ps = [int(x) - 1 for x in sys.argv[3].split(",")]
W, H, c = 595, 842, 4; r = -(-len(ps) // c)
o = pymupdf.open(); pg = o.new_page(width=W * c, height=H * r)
for i, p in enumerate(ps):
    if p < len(d): pg.show_pdf_page(pymupdf.Rect(i % c * W, i // c * H, (i % c + 1) * W, (i // c + 1) * H), d, p)
pg.get_pixmap(matrix=pymupdf.Matrix(.8, .8)).save(sys.argv[2])
