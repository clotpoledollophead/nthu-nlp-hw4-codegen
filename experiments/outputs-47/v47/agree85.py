"""The agreement rule (passed on labelled tasks in E209): when at least 7 of the 8 reasoning samples (first answers of Qwen3-8B, before self-repair, and Qwen3.5-9B) give the same
outputs and these break no form rule, they are the answer. What does it change on validation, dev and test? CPU only. Written with Claude."""
import json
from collections import Counter
import audit85 as A, try73 as T
GONE = ("add_x_to_y", "subset_either_way", "standalone_list_one"); g, KK = A.g, A.KK
def agreed(e, bad, lo=7):
    c = Counter(KK(x[0]) for s in ("q3raw", "q35") for x in e[s] if x[0] and not T.none(x[0]))
    if not c: return None
    k, m = c.most_common(1)[0]; return k if m >= lo and not bad(k) else None
V = json.load(open("../v77/pool_val.json")); REF = json.load(open("../e209/ref.json")); R = {t: KK(v if isinstance(v, str) else json.dumps(v)) for t, v in REF.items() if t in V}
flag = {t: {KK(x[0]): bool(x[1]) for s in ("c7", "q3", "q3raw", "q35") for x in V[t][s] if x[0]} for t in R}
b = {t: KK(T.base76(V[t])[0]) for t in R}; n = {t: agreed(V[t], lambda k: flag[t].get(k)) or b[t] for t in R}
print("validation:", sum(b[t] == R[t] for t in R), "->", sum(n[t] == R[t] for t in R), "of", len(R), "| changed", [t for t in R if n[t] != b[t]])
for lo in (8, 7, 6):
    L = []
    for t, r in A.rows.items():
        base = A.vote(t, GONE); k = agreed(A.P[t], lambda k: any(x not in GONE for x in g["broken_rules"](r, json.loads(k))), lo)
        if k and k != base: L.append(f"{t[5:]}: {base[:60]} -> {k[:60]}")
    print(f"test, at least {lo} of 8:", L)
