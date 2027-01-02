"""E401, rule 1: does the judge that has seen solved comparisons add anything to the comparison (J) and the plain programs (P)? X: 8 examples with explanations, S: 24 without, XS: mean of both. Each is tried as a third kind of evidence next to J and in the place of J, in the sum of log-odds with the notebook's weights. Practice set (filtered, without the five doubtful labels) and
labelled short descriptions (without the rule tasks); bootstrap over tasks. With "null" random numbers take the place of the new signals, 300 times: how often does noise pass? Usage: DROP=... eval401.py FILE [null]. Written with Claude."""
import os, sys, json; FILE5, NULL = os.path.abspath(sys.argv[1]), len(sys.argv) > 2; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
import numpy as np
def fast(y, s): p, q = s[y], s[~y]; d = p[:, None] - q[None]; return ((d > 1e-9) + .5 * (abs(d) <= 1e-9)).mean()
SIG = {}
if not NULL:
    for l in open(FILE5):
        r = json.loads(l)
        if r["id"][0] in ("X", "S"): v, m, k, o = r["id"]; SIG.setdefault((v, m, k), []).extend((p["b"] - p["a"]) * (1 if o == "old first" else -1) for p in r["p"])
one = json.load(open(f"{O7}/e400/ask400.json")); X5 = []
for m in ("short2", "orig"):
    for t, k, y, J, P, T, tot in rows(m):
        if k not in one[m]: continue
        x, s = (SIG.get((v, m, k)) for v in ("X", "S"))
        if not NULL and (x is None or s is None): continue
        X5.append((m, t, y == "right", J, P, sum(x) / len(x) if x else 0, sum(s) / len(s) if s else 0))
y = np.array([r[2] for r in X5]); M5 = np.array([r[0] == "short2" for r in X5]); J5, P5 = (np.array([lo(r[i]) for r in X5]) for i in (3, 4)); raw = lambda i: np.array([r[i] for r in X5]); LO = np.vectorize(lo); base = P5 + SAME * J5
sets = {"practice": M5, "labelled": ~M5, "both": M5 | ~M5}; ids = [f"{r[0]}{r[1]}" for r in X5]; groups = {n: [np.array([i for i in np.flatnonzero(z) if ids[i] == t]) for t in sorted({ids[i] for i in np.flatnonzero(z)})] for n, z in sets.items()}
def gain(new, z): return fast(y[z], new[z]) - fast(y[z], base[z])
def spread(new, name, rng, n=400):
    g, B = groups[name], []
    for _ in range(n):
        j = np.concatenate([g[h] for h in rng.integers(0, len(g), len(g))])
        if y[j].any() and not y[j].all(): B.append(fast(y[j], new[j]) - fast(y[j], base[j]))
    return float(np.std(B))
def uses(sig): return {"next to J": P5 + SAME * (J5 + LO(sig)), "in place of J": P5 + SAME * LO(sig)}
if NULL:
    rng = np.random.default_rng(401); hit = 0
    for _ in range(300):
        a, b = rng.uniform(-1, 1, (len(y), 8)).mean(1), rng.uniform(-1, 1, (len(y), 2)).mean(1); ok = False
        for sig in (a, b, (a + b) / 2):
            for new in uses(sig).values(): g = {n: gain(new, z) for n, z in sets.items()}; ok |= g["both"] >= .01 - 1e-9 and min(g["practice"], g["labelled"]) >= -.01
        hit += ok
    print(f"{len(y)} comparisons, {y.sum()} right; random signals pass (without the condition on the standard error) in {hit} of 300 cases"); sys.exit()
rng = np.random.default_rng(401); PASS = []; print(f"{len(y)} comparisons, {y.sum()} right | practice | labelled | both"); print("J alone", " | ".join(f"{fast(y[z], raw(3)[z]):.3f}" for z in sets.values()), "; P + J", " | ".join(f"{fast(y[z], base[z]):.3f}" for z in sets.values()))
for name, sig in (("X (8 with explanations)", raw(5)), ("S (24 without)", raw(6)), ("XS (mean)", (raw(5) + raw(6)) / 2)):
    print(f"{name:25} alone:", " | ".join(f"{fast(y[z], sig[z]):.3f}" for z in sets.values()), "| correlation with J: right %.2f, wrong %.2f" % tuple(np.corrcoef(sig[q], raw(3)[q])[0, 1] for q in (y, ~y)))
    for use, new in uses(sig).items():
        g = {n: gain(new, z) for n, z in sets.items()}; se = {n: spread(new, n, rng) for n in sets}; ok = g["both"] >= .01 - 1e-9 and g["both"] > se["both"] and min(g["practice"], g["labelled"]) >= -.01
        if ok: PASS.append((g["both"], f"{name} {use}"))
        print(f"    sum with P, {use:14}", " | ".join(f"{fast(y[z], new[z]):.3f} ({g[n]:+.3f} +- {se[n]:.3f})" for n, z in sets.items()), "PASSED" if ok else "")
print("rule 1:", "passed by " + "; ".join(n for _, n in sorted(PASS, reverse=True)) if PASS else "not passed")
for i in sorted(np.flatnonzero(y), key=lambda i: X5[i][3]): r = X5[i]; print(f"  {r[1][5:]}{'' if r[0] == 'short2' else 'o'} J{r[3]:+.2f} P{r[4]:+.2f} X{r[5]:+.2f} S{r[6]:+.2f}", end=";")
print(); sys.exit(0 if PASS else 1)
