"""E463: where does the layout evidence point, right and wrong, and which kinds of layout carry it?  Known tasks only.  Usage: look463.py.  Generative AI usage: written with help from Claude."""
import contextlib, io, json, os, sys
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x"]; sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import eval463 as Q
rows = [(m, x) for m in Q.X for x in Q.X[m] if x[5][0] is not None]
print("rivals with Z1 > 0.15 by outcome:", Counter(x[4] for m, x in rows if x[5][0] > .15), "| Z1 < -0.15:", Counter(x[4] for m, x in rows if x[5][0] < -.15), "| in between:", Counter(x[4] for m, x in rows if abs(x[5][0]) <= .15))
print("wrong rivals with the highest Z1:"); [print(f"  {'' if m == 'orig' else 'p'}{x[1][5:]:5} J {x[3]['J'] or 0:+.2f} P {x[3]['P'] or 0:+.2f} T {x[3]['T'] if x[3]['T'] is None else round(x[3]['T'], 2)} | Z1 {x[5][0]:+.2f} ({x[5][2]})") for m, x in sorted((r for r in rows if r[1][4] == "wrong"), key=lambda r: -r[1][5][0])[:10]]
kinds = lambda sel: {o: Counter() for o in ("right", "wrong")}
for name, sel in (("indentation (i)", "i"), ("brackets (p)", "p"), ("commas, operators, blanks, semicolons", "cos;")):
    U = {k: Counter(r for r, form, u, b in v if r and u and any(c in sel for c in u)) for k, v in Q.RUN.items()}; ev = lambda m, x: (lambda u, a, b: (u[b] - u[a]) / (sum(u.values()) + 5))(U[f"{m}|{x[1]}"], Q.E.key_(x[2]["old"]), Q.E.key_(x[2]["new"]))
    r = []
    for m in Q.X: a = [ev(m, x) for x in Q.X[m] if x[4] == "right"]; b = [ev(m, x) for x in Q.X[m] if x[4] == "wrong"]; r.append(Q.auc(a, b))
    print(f"{name:40} separation labelled {r[0]:.3f}, practice {r[1]:.3f} | tasks with such programs {sum(sum(u.values()) > 0 for u in U.values())}, programs {sum(sum(u.values()) for u in U.values())}")
# is the present answer right more often when the odd programs agree with it?  (all known tasks, also without rivals)
tot = Counter()
for k, v in Q.RUN.items():
    m, t = k.split("|")
    if (m, t) not in Q.ALL: continue
    ref = Q.V.K(Q.L[m][t]["ref"]); u = Counter(r for r, form, a, b in v if r and a); p = Counter(r for r, form, a, b in v if r and a == "")
    if sum(u.values()) >= 5 and p: tot["tasks"] += 1; tot["odd programs: most frequent result right"] += u.most_common(1)[0][0] == ref; tot["other programs: most frequent result right"] += p.most_common(1)[0][0] == ref; tot["share right, odd"] += u[ref] / sum(u.values()); tot["share right, others"] += p[ref] / sum(p.values())
print({a: round(b, 1) for a, b in tot.items()})
