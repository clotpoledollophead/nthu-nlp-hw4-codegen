"""Build the V87 notebook from SRC (nb87_src.py with the second look, nb87_plain_src.py without it) and report/*.md. The report template is taken from the first commit (4f74a01) and only gets text inserted after its own lines.
The numbers in the report that the notebook measures are read from check.log, the log of the same code. SCORE is V87's public score, or None until it has been uploaded.
Usage: python build87nb.py SRC.py OUT.ipynb. Generative AI usage: written with Claude."""
import json, re, subprocess, sys
from pathlib import Path
SCORE = "0.9300"  # uploaded 2026-12-23
H = Path(__file__).resolve().parent; ROOT = H.parents[1]; SOURCE = (H / sys.argv[1]).read_text(); SECOND = "chat_second" in SOURCE
orig = json.loads(subprocess.run(["git", "show", "4f74a01:NLP_HW4_NTHU_115065538.ipynb"], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
TEMPLATE = next("".join(c["source"]) for c in orig["cells"] if "Kaggle username" in "".join(c["source"]))

log = (H / "check.log").read_text(); find = lambda p: re.search(p, log).groups()
pct = lambda a, b: f"{int(a) / int(b):.1%}"
dev = {k: "{0}（{1}）".format(f"{n}/31", pct(n, 31)) for k, p in {"D7": r"dev, 7B in-context \(40\): (\d+)/31", "D3": r"dev, Qwen3-8B \(4\): (\d+)/31",
       "D73": r"dev, 7B \+ Qwen3-8B: (\d+)/31", "DALL": r"dev, all three models: (\d+)/31", "DFIN": r"Final dev accuracy: (\d+)/31",
       "DCOV": r"dev, at least one correct candidate: (\d+)/31"}.items() for n in find(p)}
uncertain = find(r"Uncertain tasks: dev (\d+)/31, test (\d+)/600"); assert "eworded" not in log and "wording fix" not in log
VALUES = dict(dev, UDEV=uncertain[0], UTEST=uncertain[1], CUT3=pct(*find(r"qwen3: reasoning reached the limit in (\d+)/(\d+)")),
              CUT35=pct(*find(r"qwen35: reasoning reached the limit in (\d+)/(\d+)")), SCORE=SCORE or "（尚未上傳）", SCORE_EN=SCORE or "not uploaded yet")
if SECOND:  # numbers that only exist with the second look
    disputed = find(r"Disputed tasks: dev (\d+)/31, test (\d+)/600"); after = find(r"dev after the second look: (\d+)/31")[0]
    VALUES.update(DISDEV=disputed[0], DISTEST=disputed[1], CUTS3=pct(*find(r"second3: reasoning reached the limit in (\d+)/(\d+)")),
                  CUTS35=pct(*find(r"second35: reasoning reached the limit in (\d+)/(\d+)")), DSEC=f"{after}/31（{pct(after, 31)}）")
def fill(text):
    text = re.sub(r"@@(\w+)@@", lambda m: VALUES[m[1]], text); assert "@@" not in text; return text

A = lambda n: "\n" + fill((H / "report" / n).read_text()).strip("\n")
out, ins, na = [], [], 0
for line in TEMPLATE.split("\n"):
    add = ""
    if line.startswith("Your Kaggle username:"): add = "助教大帥哥大美女"
    elif line.startswith("Your public leaderboard score:"): add = f" {SCORE}" if SCORE else ""
    elif line.startswith("Language Model List:"): add = "\n" + A("a1_models.md")
    elif line == "Answer:": na += 1; add = "\n" + A(f"a{na}.md")
    out.append(line + add); ins.append(add)
assert na == 5
report = "\n".join(out)
assert "\n".join(o[:len(o) - len(a)] if a else o for o, a in zip(out, ins)) == TEMPLATE  # the template's own text is untouched
cells = []
for part in re.split(r"(?m)^# %%", SOURCE)[1:]:
    md = part.startswith(" [markdown]"); s = fill(part.split("\n", 1)[1].strip("\n"))
    c = {"cell_type": "markdown" if md else "code", "id": f"c{len(cells):02d}", "metadata": {}, "source": s.splitlines(True)}
    if not md: c.update(execution_count=None, outputs=[])
    cells.append(c)
cells.append({"cell_type": "markdown", "id": "report", "metadata": {}, "source": report.splitlines(True)})
nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
Path(sys.argv[2]).write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n")
print(len(cells), "cells; report", len(report), "characters; template intact; values", VALUES)
