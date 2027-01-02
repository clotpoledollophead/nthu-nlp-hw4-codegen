"""Idea X: when all samples of both thinking models agree on one answer, should a form rule be allowed to overrule it? Written with Claude."""
import csv, json, sys
from collections import Counter
import try73 as T, style79 as S
exec("_c = T.canon" + open("panel79f.py").read().split("_c = T.canon")[1].split("V = json")[0]); K = lambda x: T.K(json.loads(x)); csv.field_size_limit(10**9)
V = json.load(open("../v77/pool_val.json")); Q = json.load(open("../v77/pool_test.json")); F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open("../submission-v77.csv"))}
def una(e, need):
    """the common answer of the two thinking models if at least `need` of their 8 samples give it (rule breaks ignored)"""
    c = Counter(K(k) for m in ("q3", "q35") for k, _, _ in e.get(m, []) if k)
    if not c: return None
    a, n = c.most_common(1)[0]; return a if n >= need else None
for need in (8, 7, 6):
    ch = []
    for t, e in V.items():
        if not e.get("ref"): continue
        w = T.base76(e)[0]; u = una(e, need)
        if u and w and K(w) != u: ch.append((t[5:], "V77 right" if K(w) == K(json.dumps(e["ref"])) else "V77 wrong", "agreed answer right" if u == K(json.dumps(e["ref"])) else "agreed answer wrong"))
    n = sum(1 for e in V.values() if e.get("ref") and una(e, need)); ok = sum(1 for e in V.values() if e.get("ref") and una(e, need) == K(json.dumps(e["ref"])))
    print(f"{need} of 8 agree: {n} validation tasks, right {ok} ({ok / max(1, n):.2f}); different from V77: {ch}")
    print("   test tasks that would change:", [(t[5:], una(Q[t], need)[:60], F[t][:60]) for t in Q if t in F and una(Q[t], need) and una(Q[t], need) != K(F[t])])
