"""nb87_src.py -> nb87_draft.ipynb: the current code and texts for reading, without outputs and without the report. Written with Claude."""
import json, re
from pathlib import Path
H = Path(__file__).resolve().parent; cells = []
for part in re.split(r"(?m)^# %%", (H / "nb87_src.py").read_text())[1:]:
    md = part.startswith(" [markdown]"); s = part.split("\n", 1)[1].strip("\n").replace("@@SCORE_EN@@", "not uploaded yet"); assert "@@" not in s
    c = {"cell_type": "markdown" if md else "code", "id": f"c{len(cells):02d}", "metadata": {}, "source": s.splitlines(True)}
    if not md: c.update(execution_count=None, outputs=[])
    cells.append(c)
cells.insert(0, {"cell_type": "markdown", "id": "draft", "metadata": {}, "source": ["**Draft of version 87.** Code only, not run yet. The finished notebook will also have the outputs and the report."]})
(H / "nb87_draft.ipynb").write_text(json.dumps({"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}, ensure_ascii=False, indent=1) + "\n"); print(len(cells), "cells")
