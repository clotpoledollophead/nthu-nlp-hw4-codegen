"""E462: the learned weighting of E445 (J, M, L3, T) at the break-even point of the second final file.  Known tasks are scored only by models that were not fitted on them (5 parts, 20 shuffles).
Usage: logit462.py.  Generative AI usage: written with help from Claude."""
import contextlib, csv, io, json, math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); sys.argv = ["x"]; sys.path[:0] = [f"{O}/night", H]; csv.field_size_limit(10**9)
with contextlib.redirect_stdout(io.StringIO()): import eval445 as E
from collections import Counter
FIRST = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(f"{O}/submission-v101.csv"))}; K = lambda v: E.V.K(json.loads(v) if isinstance(v, str) else v)
main = {m: E.changes(E.OLD, E.F_old, m, "R0", math.log(3)) for m in ("orig", "short2", "test")}
for lim in (1.0, .7, .5, .35):
    a, b, n, who = [], [], [], Counter()
    for s in range(20):
        parts = np.random.RandomState(s).permutation(len(E.TASKS)) % 5; tot = [0, 0, 0]
        for p in range(5):
            fit = E.fitted({x for x, q in zip(E.TASKS, parts) if q != p}); held = {x for x, q in zip(E.TASKS, parts) if q == p}
            for m in ("orig", "short2"):
                for t, (sc, c) in E.changes(E.NEW_, E.F_new, m, "R3", math.log(lim), fit, held).items():
                    if t in main[m]: continue
                    o = E.outcome(m, t, c); tot[("right", "wrong", "neither").index(o)] += 1; who[("" if m == "orig" else "p") + t[5:], o] += 1
        a.append(tot[0]); b.append(tot[1]); n.append(tot[2])
    full = E.fitted(set(E.TASKS)); test = [(t[5:], round(math.exp(sc), 2)) for t, (sc, c) in E.changes(E.NEW_, E.F_new, "test", "R3", math.log(lim), full).items() if t not in main["test"] and K(c["new"]) != K(FIRST[t])]
    print(f"limit {lim}:1  extra changes on left-out tasks: right {np.mean(a):.1f} wrong {np.mean(b):.1f} neither {np.mean(n):.1f} -> {.31 * np.mean(a) / max(np.mean(b), .01):.2f}:1 | test: {sorted(test, key=lambda x: -x[1])}")
print("most often:", [(k, v) for k, v in who.most_common(14)])
