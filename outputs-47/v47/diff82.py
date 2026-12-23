"""Test tasks where the 'every phrase matters' answers differ from V80. diff82.py EVAL.json ANSWERS.jsonl. Written with Claude."""
import csv, json, sys
import style79 as S, try73 as T
from decimal import Decimal
def canon(v):
    if isinstance(v, bool) or v is None or isinstance(v, str): return v
    if isinstance(v, int) and abs(v) > 10**15: return str(v)
    if isinstance(v, (int, float)): return float(f"{v:.9g}") if v == v and abs(v) != float("inf") else str(v)
    if isinstance(v, list): return [canon(x) for x in v]
    return {k: canon(x) for k, x in v.items()}
K = lambda k: json.dumps(canon(json.loads(k)), sort_keys=True)
N = json.load(open(sys.argv[1])); F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open("../submission-v80.csv"))}
same = diff = none = 0
for t, ks in N.items():
    if t not in F: continue
    good = [k for k in ks if k]
    if not good: none += 1; continue
    bad = [k for k in good if K(k) != K(F[t])]
    if not bad: same += 1; continue
    diff += 1; r = S.test[t]
    print(f"== {t[5:]} [{len(bad)} of {len(ks)} differ, {len(ks) - len(good)} failed] {S.D(r)[17:330]}\n   calls {str(r['inputs'][:5])[:330]}\n   V80 {F[t][:260]}")
    for b in dict.fromkeys(bad): print("   new", b[:260])
print("same as V80:", same, "| differ:", diff, "| no usable answer:", none)
