"""Idea AA: three-way splits: Qwen3-8B, Qwen3.5-9B and the 7B each have a different majority answer. Who is right on validation / dev, and which
test tasks are in this state? Written with Claude."""
import csv, json
from collections import Counter
import try73 as T, style79 as S
exec("_c = T.canon" + open("panel79f.py").read().split("_c = T.canon")[1].split("V = json")[0]); K = lambda x: T.K(json.loads(x)); csv.field_size_limit(10**9)
V = json.load(open("../v77/pool_val.json")); Q = json.load(open("../v77/pool_test.json")); F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open("../submission-v77.csv"))}
def top(e, m):
    c = Counter(K(k) for k, b, _ in e.get(m, []) if k and not b) or Counter(K(k) for k, b, _ in e.get(m, []) if k)
    return (*c.most_common(1)[0], len(e.get(m, []))) if c else (None, 0, 1)
def split(e): a, b, c = (top(e, m) for m in ("q3", "q35", "c7")); return (a, b, c) if None not in (a[0], b[0], c[0]) and len({a[0], b[0], c[0]}) == 3 else None
n = Counter()
for nm, D in (("validation", V), ("dev", {t: e for t, e in Q.items() if e.get("ref")})):
    for t, e in D.items():
        if not e.get("ref") or not split(e): continue
        r = K(json.dumps(e["ref"])); a, b, c = split(e); w = T.base76(e)[0]; n[nm] += 1
        n[nm, "q3"] += a[0] == r; n[nm, "q35"] += b[0] == r; n[nm, "7b"] += c[0] == r; n[nm, "V77"] += K(w) == r
        print(nm, t[5:], f"Q3 {a[1]}/4 {a[0] == r} | Q3.5 {b[1]}/4 {b[0] == r} | 7B {c[1]}/40 {c[0] == r} | V77 {K(w) == r}")
print(dict(n)); print("\ntest tasks with a three-way split:")
for t, e in Q.items():
    if t in F and split(e): a, b, c = split(e); v = K(F[t]); print(f"  {t[5:]:4} Q3 {a[1]}/4{'*' if a[0] == v else ''} {a[0][:45]} | Q3.5 {b[1]}/4{'*' if b[0] == v else ''} {b[0][:45]} | 7B {c[1]}/40{'*' if c[0] == v else ''} {c[0][:45]} | {S.D(S.test[t])[:80]}")
