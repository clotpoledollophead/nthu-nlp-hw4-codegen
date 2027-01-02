"""Do two executed notebooks print the same? Compares the outputs of the code cells from the back, so that a new cell at the front does not matter; times are left out. Usage: same_prints.py OLD.ipynb NEW.ipynb. Written with Claude."""
import difflib, json, re, sys
def prints(path):
    cells = [c for c in json.load(open(path, encoding="utf-8"))["cells"] if c["cell_type"] == "code"]
    text = ["".join("".join(o.get("text", o.get("data", {}).get("text/plain", o.get("traceback", "")))) for o in c["outputs"]) for c in cells]
    return [re.sub(r"\d+\.\d+ min", "N min", line) for t in text for line in t.split("\n") if line.strip()], {o.get("name", o["output_type"]) for c in cells for o in c["outputs"]}
(a, ka), (b, kb) = prints(sys.argv[1]), prints(sys.argv[2]); print(len(a), "and", len(b), "printed lines; kinds of output:", ka, kb)
for line in difflib.unified_diff(a, b, lineterm="", n=0):
    if not line.startswith(("---", "+++", "@@")): print(line[:260])
