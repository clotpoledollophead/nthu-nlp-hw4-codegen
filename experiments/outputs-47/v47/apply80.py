"""V80 = V77 + a search step: tasks whose wording asks for a minimum number of operations (search80.RX) also get N programs that search over
states breadth-first (search80.py); their answer replaces the vote only if at least half of ALL N programs (failed ones included) agree on every input.
The threshold was fixed before any result was seen. apply80.py SAMPLES.jsonl OUT.csv [N] [BASE.csv]
(BASE: submission-v77.csv -> V80, submission-v76.csv -> V81). Written with Claude."""
import csv, json, sys
from collections import Counter
from pathlib import Path
import try73 as T
exec("_c = T.canon" + open("panel79f.py").read().split("_c = T.canon")[1].split("V = json")[0]); K = lambda x: T.K(json.loads(x)); csv.field_size_limit(10**9)
src, out, N = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 8
BASE = sys.argv[4] if len(sys.argv) > 4 else "../submission-v77.csv"; R = list(csv.DictReader(open(BASE))); S = {}
for x in map(json.loads, open(src)): S.setdefault(x["task_id"], []).extend(x["outputs"])
n = 0
for r in R:
    o = S.get(r["task_id"])
    if o is None: continue
    if len(o) < N: print(r["task_id"], "only", len(o), "programs: unchanged"); continue
    c = Counter(K(k) for k in o[:N] if k).most_common(1); a, m = c[0] if c else (None, 0); same = a == K(r["outputs"])
    print(f"{r['task_id']}: {m} of {N} agree on {str(a)[:70]} | {Path(BASE).stem[11:]} {r['outputs'][:70]} ->", "same" if same else "REPLACED" if 2 * m >= N else "unchanged (no majority)")
    if not same and 2 * m >= N: r["outputs"] = next(k for k in o[:N] if k and K(k) == a); n += 1
with open(out, "w", newline="") as f: w = csv.DictWriter(f, fieldnames=["task_id", "outputs"]); w.writeheader(); w.writerows(R)
print("rows", len(R), "| replaced", n, "->", out)
