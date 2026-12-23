"""A finished submission file next to the earlier versions: number of equal answers and the tasks that differ. Only the submission files are compared, no gold answers.
Usage: compare_base87.py FILE.csv. Written with Claude."""
import csv, json, sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent; D = [r for r in map(json.loads, open(O.parent / "data/test.jsonl", encoding="utf-8-sig"))]; order = [r["task_id"] for r in csv.DictReader(open(O.parent / "data/sample_submission.csv", encoding="utf-8-sig"))]
def read(p): return {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(p))}
def same(a, b):
    if isinstance(a, bool) or isinstance(b, bool): return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return a == b or abs(a - b) <= 1e-9
    if isinstance(a, list) and isinstance(b, list): return len(a) == len(b) and all(map(same, a, b))
    if isinstance(a, dict) and isinstance(b, dict): return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    return type(a) == type(b) and a == b
new = read(sys.argv[1]); rows = {r["task_id"]: r for r in D}
print("rows:", len(new), "| order as in the template:", list(new) == order, "| tasks without outputs:", [t for t in new if not new[t]], "| wrong number of outputs:", [t for t in new if len(new[t]) != len(rows[t]["inputs"])])
old = {v: read(O / f"submission-v{v}.csv") for v in ("31", "77", "80", "85")}
for v, s in old.items():
    d = [t for t in order if not same(new[t], s[t])]; print(f"equal to V{v}: {600 - len(d)} of 600" + (f" | different: {' '.join(t[5:] for t in d)}" if len(d) <= 60 else ""))
