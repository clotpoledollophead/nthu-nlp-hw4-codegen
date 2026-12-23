"""E206: votes with new samples (JSON {task: [outputs or ""]}) on the validation pool. try82.py FILE.json [tasks: all|have]. Written with Claude."""
import json, sys
from collections import Counter
import try73 as T
P = json.load(open("../v77/pool_val.json")); N = json.load(open(sys.argv[1])); K = T.K
ids = [t for t, e in P.items() if e.get("ref") and t in N]; right = lambda t, k: bool(k) and K(json.loads(k)) == K(P[t]["ref"])
for t in ids: P[t]["new"] = [[k, False, False] for k in N[t]]
print(len(ids), "tasks with a reference; right answers per sample, and the majority of each source:")
for s in ("c7", "q3", "q35", "new"):
    a = [right(t, k) for t in ids for k, _, _ in P[t].get(s, [])]; m = [Counter(k for k, _, _ in P[t].get(s, []) if k).most_common(1) for t in ids]
    print(f"  {s:4} samples {sum(a)}/{len(a)} = {sum(a) / max(len(a), 1):.3f} | majority {sum(right(t, x[0][0]) for t, x in zip(ids, m) if x)}/{len(ids)}")
def show(name, f):
    ok = {t for t in ids if (lambda w: w is not None and right(t, w))(f(P[t])[0])}; print(f"  {name:44} {len(ok)}/{len(ids)}  new right {sorted(x[5:] for x in ok - base)}  new wrong {sorted(x[5:] for x in base - ok)}")
base = {t for t in ids if (lambda w: w is not None and right(t, w))(T.base76(P[t])[0])}; print("  V77 vote", len(base))
swap = lambda e, **kw: dict(e, **{k: e.get(v, []) for k, v in kw.items()})
show("new instead of Qwen3.5-9B", lambda e: T.base76(swap(e, q35="new")))
show("new instead of Qwen3-8B", lambda e: T.base76(swap(e, q3="new")))
show("new instead of the 7B", lambda e: T.base(e, {"new": 10, "q3": 10}))
show("new also votes everywhere (4 sources)", lambda e: T.base(e, {"c7": 1, "q3": 10, "new": 10}))
show("new + Qwen3.5-9B instead of Qwen3-8B", lambda e: T.base(e, {"c7": 1, "q35": 10, "new": 10}, {}))
