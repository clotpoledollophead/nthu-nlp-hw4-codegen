"""Build the V89 notebook from nb89_src.py and V87's finished report with the changes of edits89.py, filled from numbers89.json. The report template (first commit, 4f74a01) is not touched: no change may contain one of its lines, and
every line must still be there in the original order. Usage: build89nb.py OUT.ipynb. Generative AI usage: written with Claude."""
import json, os, re, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; ROOT = H.parents[1]; sys.path.insert(0, str(H)); from edits89 import EDITS
N = json.load(open(os.environ.get("NUMBERS", H / "numbers89.json"))); SCORE = N["SCORE89"] if re.fullmatch(r"0\.\d{4}", N["SCORE89"]) else None
orig = json.loads(subprocess.run(["git", "show", "4f74a01:NLP_HW4_NTHU_115065538.ipynb"], cwd=ROOT, capture_output=True, text=True, check=True).stdout); TEMPLATE = next("".join(c["source"]) for c in orig["cells"] if "Kaggle username" in "".join(c["source"])).split("\n")
def fill(text):
    text = re.sub(r"\{([A-Z][A-Z0-9_]*)\}", lambda m: str(N[m[1]]), text); assert "@@" not in text, text[:200]; return text
report = "".join(json.load(open(H.parent / "v87nb/nb87_final.ipynb"))["cells"][-1]["source"]); fixed = [t for t in TEMPLATE if t.strip() and t.strip() != "Answer:"]
for a, b in EDITS + [("Public leaderboard 為 **0.9300**，第一版是 0.8300。", "Public leaderboard 為 **{SCORE89}**，第一版是 0.8300。")]:
    assert report.count(a) == 1, (report.count(a), a[:60]); assert not any(t in a for t in fixed), a[:60]; report = report.replace(a, fill(b))
a = "\nYour public leaderboard score: 0.9300\n"; assert report.count(a) == 1; report = report.replace(a, "\nYour public leaderboard score:" + (f" {SCORE}" if SCORE else "") + "\n")
it = iter(report.split("\n")); assert all(any(l == t or (t and l.startswith(t)) for l in it) for t in TEMPLATE), "a template line is missing"
S = (H / "nb89_src.py").read_text(); S = S.replace("@@SCORE_EN@@", SCORE or "not uploaded yet"); assert "@@" not in S; cells = []
for part in re.split(r"(?m)^# %%", S)[1:]:
    md = part.startswith(" [markdown]"); s = part.split("\n", 1)[1].strip("\n"); c = {"cell_type": "markdown" if md else "code", "id": f"c{len(cells):02d}", "metadata": {}, "source": s.splitlines(True)}
    if not md: c.update(execution_count=None, outputs=[])
    cells.append(c)
cells.append({"cell_type": "markdown", "id": "report", "metadata": {}, "source": report.splitlines(True)})
nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
Path(sys.argv[1]).write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n"); print(len(cells), "cells; report", len(report), "characters; template intact; score", SCORE)
