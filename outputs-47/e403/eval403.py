"""E403, rule 1: does the quick comparison separate better when it also sees calls with the same result (J5) than with up to four differing calls only (J4)? Practice set (filtered, without the five doubtful labels) and labelled short descriptions (without the rule tasks), bootstrap over tasks; all comparisons and only those whose question changes. Usage: DROP=... eval403.py [TAG of J4] [TAG of J5]. Written with Claude."""
import os, sys, json; A9, B9 = (sys.argv[1:] + ["_c4", "_c5"][len(sys.argv) - 1:])[:2]; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
import numpy as np
def fast(y, s): p, q = s[y], s[~y]; d = p[:, None] - q[None]; return ((d > 1e-9) + .5 * (abs(d) <= 1e-9)).mean()
load9 = lambda m, tag: {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f"{O7}/v89nb/cache/comp_{m}{tag}.json")).items()}; X = []
for m in ("short2", "orig"):
    C4, C5 = load9(m, A9), load9(m, B9)
    for t, k, y, J, P, T, tot in rows(m):
        if y not in ("right", "wrong") or (m == "orig" and t in BE): continue
        i = (t, D[m][k]["new"], D[m][k]["old"]); a, b = json.loads(i[2]), json.loads(i[1]); n = sum(p != q for p, q in zip(a, b)); j4, j5 = signal(C4[i], "J"), signal(C5[i], "J")
        if j4 is None or j5 is None: print("no answer:", m, t); continue
        X.append((m, t, y == "right", j4, j5, n < 4 and len(a) > n, P))
rng = np.random.default_rng(403); G = {}
for sub in (False, True):
    for M in (("short2",), ("orig",), ("short2", "orig")):
        Z = [r for r in X if r[0] in M and (r[5] or not sub)]; ts = sorted({(r[0], r[1]) for r in Z}); ix = {t: [j for j, r in enumerate(Z) if (r[0], r[1]) == t] for t in ts}; y = np.array([r[2] for r in Z]); a0, a1 = np.array([r[3] for r in Z]), np.array([r[4] for r in Z]); B = []
        if not y.any() or y.all(): continue
        for _ in range(500):
            j = np.concatenate([ix[ts[h]] for h in rng.integers(0, len(ts), len(ts))])
            if y[j].any() and not y[j].all(): B.append(fast(y[j], a1[j]) - fast(y[j], a0[j]))
        G[sub, "+".join(M)] = g = fast(y, a1) - fast(y, a0); print(f"{'question changes' if sub else 'all comparisons':17} {'+'.join(M):12} {fast(y, a0):.3f} -> {fast(y, a1):.3f} ({g:+.3f} +- {np.std(B):.3f}; {y.sum()} right, {(~y).sum()} wrong)")
ok = G[False, "short2+orig"] >= .01 - 1e-9 and G[True, "short2+orig"] >= .03 - 1e-9 and min(G[False, "short2"], G[False, "orig"]) >= -.01; print("rule 1:", "passed" if ok else "not passed")
print("right:", " ".join(f"{r[1][5:]}{'' if r[0] == 'short2' else 'o'}({r[3]:+.2f}->{r[4]:+.2f} P{r[6]:+.2f})" for r in sorted(X, key=lambda r: r[3] - r[4]) if r[2] and r[5]))
print("wrong, newly in favour:", " ".join(f"{r[1][5:]}{'' if r[0] == 'short2' else 'o'}({r[3]:+.2f}->{r[4]:+.2f} P{r[6]:+.2f})" for r in X if not r[2] and r[5] and r[4] > 0 >= r[3]), "| no longer:", " ".join(f"{r[1][5:]}{'' if r[0] == 'short2' else 'o'}({r[3]:+.2f}->{r[4]:+.2f} P{r[6]:+.2f})" for r in X if not r[2] and r[5] and r[3] > 0 >= r[4]))
sys.exit(0 if ok else 1)
