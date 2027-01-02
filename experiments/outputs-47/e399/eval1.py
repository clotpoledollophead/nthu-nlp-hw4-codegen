"""E399, rule 1: does the quick comparison separate right from wrong results better when it sees up to four calls (J4) instead of two (J)? Practice set (filtered, without the five doubtful labels) and labelled short descriptions (without the rule tasks); bootstrap over tasks. Then the present decision rule with J4 or the mean in place of J (rule 2). Usage: DROP=... eval1.py [TAG]. Written with Claude."""
import os, sys, json; TAG9 = sys.argv[1] if len(sys.argv) > 1 else "_c4"; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
import numpy as np
def fast(y, s): p, q = s[y], s[~y]; d = p[:, None] - q[None]; return ((d > 1e-9) + .5 * (abs(d) <= 1e-9)).mean()
X, ALL9 = [], {}
for m in ("short2", "orig"):
    C9 = {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f"{O7}/v89nb/cache/comp_{m}{TAG9}.json")).items()}; ALL9[m] = {}
    for t, k, y, J, P, T, tot in rows(m):
        c = C9.get((t, D[m][k]["new"], D[m][k]["old"])); J4 = signal(c, "J") if c else None
        if J4 is None: print("no answer:", m, t); continue
        n = sum(a != b for a, b in zip(json.loads(D[m][k]["old"]), json.loads(D[m][k]["new"]))); ALL9[m].setdefault(t, []).append({"y": y, "J": J, "J4": J4, "mean": (J + J4) / 2, "P": P, "T": T, "n": n})
        if y in ("right", "wrong") and not (m == "orig" and t in BE): X.append((m, t, y == "right", J, J4, (J + J4) / 2, n, P))
rng = np.random.default_rng(399); PASS = []
for name, i in (("four calls", 4), ("mean of both", 5)):
    gains = {}
    for M in (("short2",), ("orig",), ("short2", "orig")):
        for sub in (False, True):
            Z = [r for r in X if r[0] in M and (not sub or r[6] > 2)]; ts = sorted({(r[0], r[1]) for r in Z}); ix = {t: [j for j, r in enumerate(Z) if (r[0], r[1]) == t] for t in ts}; y = np.array([r[2] for r in Z]); a0, a1 = np.array([r[3] for r in Z]), np.array([r[i] for r in Z]); B = []
            for _ in range(500):
                j = np.concatenate([ix[ts[h]] for h in rng.integers(0, len(ts), len(ts))])
                if y[j].any() and not y[j].all(): B.append(fast(y[j], a1[j]) - fast(y[j], a0[j]))
            g_ = fast(y, a1) - fast(y, a0); print(f"{name:13} {'+'.join(M):12} {'3 or more differing calls' if sub else 'all comparisons':26} {fast(y, a0):.3f} -> {fast(y, a1):.3f} ({g_:+.3f} +- {np.std(B):.3f}; {y.sum()} right, {(~y).sum()} wrong)")
            if not sub: gains["+".join(M)] = g_
    if gains["short2+orig"] >= .02 - 1e-9 and min(gains["short2"], gains["orig"]) >= -.01: PASS.append((gains["short2+orig"], name))
print("rule 1:", "passed by " + ", ".join(n for _, n in sorted(PASS, reverse=True)) if PASS else "not passed")
for r in sorted((r for r in X if r[2]), key=lambda r: r[3] - r[4]): print(f"   right {r[1][5:]}{'' if r[0] == 'short2' else 'o'} J {r[3]:+.2f} -> {r[4]:+.2f} (P {r[7]:+.2f}, {r[6]} differing calls)", end="")
print(); up = sorted((r for r in X if not r[2] and r[4] > 0 >= r[3]), key=lambda r: -r[4]); down = [r for r in X if not r[2] and r[3] > 0 >= r[4]]; print("wrong results that now have J > 0:", " ".join(f"{r[1][5:]}({r[3]:+.1f}->{r[4]:+.1f} P{r[7]:+.1f})" for r in up), "| no longer:", " ".join(f"{r[1][5:]}({r[3]:+.1f}->{r[4]:+.1f} P{r[7]:+.1f})" for r in down))
sys.exit(0 if PASS else 1)
