"""Test tasks where the 7B's favourite answer differs from V80's: what rule C of E207 could change. Written with Claude."""
import csv, json, sys
from collections import Counter
import style79 as S, try73 as T
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}
P = json.load(open("../v77/pool_test.json"))
reworded2 = {"MBPP/" + x.strip().split("/")[-1] for x in open("../v83/ids2.txt") if x.strip()}
MIN = int(sys.argv[1]) if len(sys.argv) > 1 else 20
n = Counter(); rows = []; KK = lambda k: T.K(json.loads(k))
for t in F:
    if t not in P: print("no pool", t); continue
    L = T.K(F[t]); c = Counter(KK(k) for k, b, _ in P[t]["c7"] if k and not T.none(k)); th = Counter(KK(k) for s in ("q3", "q35") for k, b, _ in P[t][s] if k)
    if not c: continue
    a, m = c.most_common(1)[0]; orig = S.original(S.D(S.test[t])) > 0 and t not in reworded2
    n["orig" if orig else "reworded", "7B = V80" if a == L else "7B differs"] += 1
    if a != L and m >= MIN: rows.append((orig, -m, t, a, L, c[L], th[a], th[L], sum(th.values())))
print(dict(n)); print(len(rows), "tasks where the 7B's majority has at least", MIN, "of 40 and differs")
for o, m, t, a, L, cl, ta, tl, tn in sorted(rows, key=lambda r: (not r[0], r[1])):
    print(f"{'ORIG' if o else 'rew '} {t[5:]} {S.test[t]['entry_point']} 7B {-m}/40 (V80's {cl}) | thinking: 7B's {ta}, V80's {tl} of {tn} | {' '.join(S.D(S.test[t]).split())[17:150]}\n      7B  {a[:130]}\n      V80 {L[:130]}")
