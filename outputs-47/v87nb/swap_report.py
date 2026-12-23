"""Put a newly built report into an executed notebook: the outputs of EXECUTED.ipynb go into BUILT.ipynb when all code cells are identical, so that the ~9-minute run does not have to be
repeated after changes to the texts. Usage: swap_report.py EXECUTED.ipynb BUILT.ipynb OUT.ipynb. Written with Claude."""
import json, sys
a, b = (json.load(open(p)) for p in sys.argv[1:3]); code = lambda n: [c for c in n["cells"] if c["cell_type"] == "code"]; src = lambda c: "".join(c["source"])
assert [src(c) for c in code(a)] == [src(c) for c in code(b)], "the code differs, run the notebook again"
for x, y in zip(code(a), code(b)): assert x["execution_count"]; y.update(outputs=x["outputs"], execution_count=x["execution_count"], metadata=x["metadata"])
b["metadata"] = a["metadata"]; open(sys.argv[3], "w").write(json.dumps(b, ensure_ascii=False, indent=1) + "\n"); print("report replaced,", len(code(b)), "code cells kept with their outputs")
