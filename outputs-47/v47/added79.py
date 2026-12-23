"""Idea J: inputs beyond the usual three were added by the course: list V77's answers on them, with the share of the votes that agree
on each added input alone. Written with Claude."""
import csv, json, sys
from collections import Counter
sys.path.insert(0, ".")
import style79 as S, try73 as T
Q = json.load(open("../v77/pool_test.json")); F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v77.csv"))}
J = lambda v: json.dumps(T.canon(v), sort_keys=True); part = sys.argv[1]; n = 0
print("inputs per task", sorted(Counter(len(r["inputs"]) for r in S.test.values()).items()), "| original style with > 3:", sum(len(r["inputs"]) > 3 and S.original(S.D(r)) > 0 for r in S.test.values()))
for t, r in S.test.items():
    o = S.original(S.D(r)) > 0
    if len(r["inputs"]) <= 3 or (part == "orig") != o: continue
    out = []
    for i in range(3, len(r["inputs"])):
        c = Counter()
        for s, w in (("c7", 1), ("q3", 10), ("q35", 10)):
            for x, b, _ in Q[t].get(s, []):
                if x:
                    v = json.loads(x)
                    # only programs that agree with V77 on the first three inputs: is the added input the only thing in dispute?
                    if [J(a) for a in v[:3]] == [J(a) for a in F[t][:3]]: c[J(v[i])] += w
        tot = sum(c.values()); alt = [(k[:50], m) for k, m in c.most_common(3) if k != J(F[t][i])]
        out.append(f"{r['inputs'][i][:90]} -> {json.dumps(F[t][i])[:70]} [{c[J(F[t][i])]}/{tot}{' alt ' + str(alt) if alt else ''}]")
    n += 1; print(f"{t[5:]} {S.D(r)[8:230]} || " + " ; ".join(out))
print(n)
