"""Test tasks with an original description where a sizeable 7B group (>= 25%) differs from V77's answer (reading list, no labels)."""
import csv, json, sys
from collections import Counter
sys.path.insert(0, ".")
import style79 as S, try73 as T
K = T.K; Q = json.load(open("../v77/pool_test.json")); F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open("../submission-v77.csv"))}; n = 0
for t, f in F.items():
    d = S.D(S.test[t]); sc = S.original(d)
    if sc <= 0: continue
    c = Counter()
    for k, b, _ in Q[t]["c7"]:
        if k: c[K(json.loads(k))] += 1
    v = K(json.loads(f)); alt = [(k, m) for k, m in c.most_common(3) if k != v and m >= 10]
    if alt:
        n += 1; q = lambda s: Counter("V77" if K(json.loads(k)) == v else "alt" if K(json.loads(k)) == alt[0][0] else "other" for k, b, _ in Q[t][s] if k)
        print(f"{t[5:]} | {d[17:190]} | {str(S.test[t]['inputs'])[:130]} | V77 ({c[v]}/40) {f[:75]} | 7B alt ({alt[0][1]}/40) {alt[0][0][:75]} | Q3 {dict(q('q3'))} Q3.5 {dict(q('q35'))}")
print(n, "tasks")
