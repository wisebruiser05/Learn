"""Runs every ```python block of the roadmap .md files that prints something."""
import re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
jobs=[]
for f,py in (("roadmap-ai.md",".tools/venv/bin/python"),("roadmap-ml.md",".tools/ml/bin/python")):
    s=open(f).read()
    for m in re.finditer(r"```python\n(.*?)```",s,flags=re.S): jobs.append((f,re.findall(r"^## (.+?) \|",s[:m.start()],flags=re.M)[-1],m[1],py))
def go(j):
    try: compile(j[2],"x","exec")
    except SyntaxError as e: return j,"SYNTAX "+str(e)
    r=subprocess.run([j[3],"-c",j[2]],capture_output=True,text=True,timeout=60,env={"TIKTOKEN_CACHE_DIR":".tools/tiktoken","PATH":"/usr/bin"})
    return j,(r.stdout.strip() or r.stderr.strip().split("\n")[-1])
with ThreadPoolExecutor(3) as p:
    for j,o in p.map(go,jobs): print(j[0][8:10],j[1],"=>",o.replace("\n"," / ")[:150])
