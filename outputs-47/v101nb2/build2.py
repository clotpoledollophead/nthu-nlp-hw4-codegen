"""Builds nb2.ipynb: version 101's notebook (../v101nb/old101/nb101_before_report.ipynb) with step 13 as a new last code cell. Steps 1 to 12 stay as they are; only the list of answer files (cell 3) and the place of the last print change.
Generative AI usage: written with help from Claude."""
import re
from pathlib import Path
import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell
H = Path(__file__).resolve().parent; nb = nbformat.read(H.parent / "v101nb/old101/nb101_before_report.ipynb", as_version=4)
parts = re.split(r"(?m)^# %%", (H / "nb2_src.py").read_text())[1:]; code = [p.split("\n", 1)[1].strip("\n") for p in parts if not p.startswith(" [markdown]")]
old = [c for c in nb.cells if c.cell_type == "code"]; assert len(code) == len(old) + 1, (len(code), len(old))
print("changed cells:", [(k, len(c.source), len(s)) for k, (c, s) in enumerate(zip(old, code)) if c.source.strip() != s.strip()])
for c, s in zip(old, code):
    if c.source.strip() != s.strip(): c.source = s
report = nb.cells.pop(); assert "Kaggle username" in report.source
head = new_markdown_cell("## 18. Step 13: a second file for the second final submission"); cell = new_code_cell(code[-1]); head["id"], cell["id"] = "c44", "c45"; nb.cells += [head, cell, report]
for c in nb.cells:
    if c.cell_type == "code": c.outputs, c.execution_count = [], None
assert len({c["id"] for c in nb.cells}) == len(nb.cells); nbformat.validate(nb); nbformat.write(nb, H / "nb2.ipynb"); print(len(nb.cells), "cells,", len(code), "with code")
