"""Builds ../Study Sheet.html from plan.py. Run: ../../source/.tools/venv/bin/python sheet.py  (again after building the books: it reads their page numbers)"""
import json
from plan import HERE, FOLDER, START, FILES, STAGES, days
data = {"start": START, "files": {k: list(v) for k, v in FILES.items()}, "stages": STAGES, "days": days}
html = (HERE / "sheet-template.html").read_text().replace("{{DATA}}", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
(FOLDER / "Study Sheet.html").write_text(html); print(len(days), "days")
