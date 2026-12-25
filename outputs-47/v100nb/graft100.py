"""Puts the text cells of a freshly built notebook into the executed one, when only the text has changed: every code cell must be identical, and its outputs are kept. Usage: graft100.py BUILT.ipynb EXECUTED.ipynb OUT.ipynb. Generative AI usage: written with Claude."""
import json, sys
new, run = (json.load(open(p)) for p in sys.argv[1:3]); src = lambda c: "".join(c["source"]); assert [c["cell_type"] for c in new["cells"]] == [c["cell_type"] for c in run["cells"]]; n = 0
for a, b in zip(new["cells"], run["cells"]):
    if a["cell_type"] == "code": assert src(a) == src(b), src(a)[:80]
    elif src(a) != src(b): b["source"] = a["source"]; n += 1
open(sys.argv[3], "w").write(json.dumps(run, ensure_ascii=False, indent=1) + "\n"); print(n, "text cells replaced")
