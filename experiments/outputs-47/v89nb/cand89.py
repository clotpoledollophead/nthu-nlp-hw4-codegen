"""CSV with version 87's answers and the replacements that chosen kinds of evidence make: cand89.py OUT.csv "KINDS exact" "KINDS own" [ODDS]. For the blind reading (e283/blind283.py) before the notebook is final. Written with Claude."""
import csv, sys; AR = sys.argv[1:]; sys.argv = ["x"]; from score89 import *
lim = math.log(float(AR[3])) if len(AR) > 3 else math.log(3); new = {}
for own, kinds in ((False, AR[1]), (True, AR[2])):
    if kinds in ("", "-"): continue
    _, best = answers("test", kinds.split(), own, lim); new.update({t: c["outputs"] for t, (s, c) in best.items() if s >= lim})
rows = list(csv.DictReader(open(f"{O8}/submission-v87.csv")))
with open(AR[0], "w", newline="") as f: w = csv.writer(f); w.writerow(("task_id", "outputs")); [w.writerow((r["task_id"], json.dumps(new[r["task_id"]]) if r["task_id"] in new else r["outputs"])) for r in rows]
print(len(new), "answers replaced")
