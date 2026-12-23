"""Idea H: how often are all expected outputs of a task identical (train/dev labels)? Test tasks where V77's outputs are all identical,
or where two different inputs share an output while a losing candidate separates every input. Written with Claude."""
import ast, csv, json, sys
from collections import Counter
sys.path.insert(0, ".")
import style79 as S, try73 as T
K = T.K; J = lambda v: json.dumps(v, sort_keys=True)
tot = Counter(); same = Counter(); names = {}
for t, r in S.solved.items():
    o = []
    for x in r["test_list"]:
        try:
            e = ast.parse(x).body[0].test
            o.append(ast.unparse(e.comparators[0]) if isinstance(e, ast.Compare) else ("False" if isinstance(e, ast.UnaryOp) else "True"))
        except Exception: pass
    if len(o) < 3: continue
    k = "bool" if set(o) <= {"True", "False"} else "other"; tot[k] += 1
    if len(set(o)) == 1: same[k] += 1; names.setdefault(k, []).append((t[5:], o[0][:30]))
print("train/dev:", {k: f"{same[k]}/{tot[k]} all identical" for k in tot}, names)
Q = json.load(open("../v77/pool_test.json")); F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v77.csv"))}
n = {"bool": [0, 0], "other": [0, 0]}
for t, f in F.items():
    if len(f) < 3: continue
    k = "bool" if all(isinstance(x, bool) for x in f) else "other"; n[k][1] += 1
    if len({J(x) for x in f}) == 1:
        n[k][0] += 1; c = Counter()
        for s, w in (("c7", 1), ("q3", 10), ("q35", 10)):
            for x, b, _ in Q[t].get(s, []):
                if x: c[K(json.loads(x))] += w
        print(f"  {t[5:]} {S.original(S.D(S.test[t])):+.0f} {S.D(S.test[t])[8:220]} | {str(S.test[t]['inputs'])[:200]} -> {J(f)[:90]} | others {[(a[:60], m) for a, m in c.most_common(4) if a != K(f)]}")
print("test V77:", {k: f"{a}/{b} all identical" for k, (a, b) in n.items()})
