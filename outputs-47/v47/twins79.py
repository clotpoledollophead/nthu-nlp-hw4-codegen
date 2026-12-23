"""Idea Z: tasks with the same (or nearly the same) function name. One member's label or explicit wording can show the convention of the other.
Written with Claude."""
import csv, json, re
import style79 as S
csv.field_size_limit(10**9); F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open("../submission-v77.csv"))}; P = json.load(open("../v77/pool_val.json"))
G = {}
for t, r in {**S.solved, **S.test}.items():
    n = re.search(r"def (\w+)\(", r["prompt"] + (r.get("code") or "")).group(1); G.setdefault(re.sub(r"[_\d]|s$", "", n.lower()), []).append((t, n))
for k, v in sorted(G.items()):
    if len(v) < 2 or not any(t in S.test for t, _ in v): continue
    print("\n#", k)
    for t, n in v:
        r = S.solved.get(t) or S.test[t]; out = json.dumps(P[t].get("ref")) if t in S.solved else F[t]
        print(f"  {'LABEL' if t in S.solved else 'test '} {t[5:]:4} {n:24} {S.D(r).replace('Write a function to ', '').replace('Write a python function to ', '')[:135]:135} -> {out[:75]}")
