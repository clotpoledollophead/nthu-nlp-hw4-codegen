"""Build NLP_HW4_NTHU_115065538.ipynb (V61) from nb61_src.py and report/*.md. The report template is taken from the
first commit (4f74a01) and only gets text inserted after its own lines. Generative AI usage: written with Claude."""
import json, re, subprocess, sys
from pathlib import Path
H=Path(__file__).parent; ROOT=H.parents[1]
orig=json.loads(subprocess.run(["git","show","4f74a01:NLP_HW4_NTHU_115065538.ipynb"],cwd=ROOT,capture_output=True,text=True,check=True).stdout)
TEMPLATE=next("".join(c["source"]) for c in orig["cells"] if "Kaggle username" in "".join(c["source"]))
A=lambda n:"\n"+(H/"report"/n).read_text().strip("\n")+"\n"
segs=TEMPLATE.split("\n"); out=[]; na=0; ins=[]
for i,line in enumerate(segs):
    add=""
    if line.startswith("Your Kaggle username:"): add="助教大帥哥大美女"
    elif line.startswith("Your public leaderboard score:"): add=" 0.9500"
    elif line.startswith("Language Model List:"): add="\n"+A("a1_models.md").rstrip("\n")
    elif line=="Answer:": na+=1; add="\n"+A(f"a{na}.md").rstrip("\n")
    out.append(line+add); ins.append(add)
assert na==5
report="\n".join(out)
rest="\n".join(o[:len(o)-len(a)] if a else o for o,a in zip(out,ins)); assert rest==TEMPLATE  # template untouched
cells=[]
for part in re.split(r"(?m)^# %%",(H/"nb61_src.py").read_text())[1:]:
    md=part.startswith(" [markdown]"); s=part.split("\n",1)[1].strip("\n")
    c={"cell_type":"markdown" if md else "code","id":f"c{len(cells):02d}","metadata":{},"source":s.splitlines(True)}
    if not md: c.update(execution_count=None,outputs=[])
    cells.append(c)
# the first markdown cell's lines start with "# Title"; keep as written
cells.append({"cell_type":"markdown","id":"report","metadata":{},"source":report.splitlines(True)})
nb={"cells":cells,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},"language_info":{"name":"python"}},"nbformat":4,"nbformat_minor":5}
Path(sys.argv[1]).write_text(json.dumps(nb,ensure_ascii=False,indent=1)+"\n"); print(len(cells),"cells; report",len(report),"chars; template intact")
