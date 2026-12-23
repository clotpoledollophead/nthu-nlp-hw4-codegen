"""nb85_src.py -> a notebook without the report, only for generating the missing answers. Usage: mk_ipynb.py OUT.ipynb. Written with Claude."""
import json, re, sys
from pathlib import Path
cells = []
for part in re.split(r"(?m)^# %%", (Path(__file__).resolve().parent / "nb85_src.py").read_text())[1:]:
    md = part.startswith(" [markdown]"); c = {"cell_type": "markdown" if md else "code", "id": f"c{len(cells):02d}", "metadata": {}, "source": part.split("\n", 1)[1].strip("\n").splitlines(True)}
    if not md: c.update(execution_count=None, outputs=[])
    cells.append(c)
Path(sys.argv[1]).write_text(json.dumps({"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}, ensure_ascii=False)); print(len(cells), "cells")
