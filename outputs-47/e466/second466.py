"""E466, rule 3: may the second final file contain more changes?  For every short description the best other result (evidence P, J, T as log-odds) gets a probability of being right / of spoiling a right answer from the known tasks (labelled without the rule tasks + practice set),
by a small logistic regression that never saw the task itself (20 x 5 parts).  The chance of a right change on the test is smaller than on the known tasks: factor 0.31 (E346) and, as a check, 0.54 (five kept sentences changed since version 87, all consistent with the public score).
A change belongs in the second file if factor x right : wrong is at least 0.6 : 1 (E462).  Usage: second466.py [P9|P14|A|B] ...   Generative AI usage: written with help from Claude."""
import contextlib, io, json, math, os, sys
import numpy as np
WANT = sys.argv[1:] or ["P9"]; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{O7}/night"); sys.path.insert(0, H7)
with contextlib.redirect_stdout(io.StringIO()): import eval466 as X
E, lo = X.E, X.E.lo
def fit(F, y, C=1.0):
    """L2 logistic regression with free intercept."""
    F, y = np.c_[F, np.ones(len(F))], np.array(y, float); w, P = np.zeros(F.shape[1]), np.diag([1.0] * (F.shape[1] - 1) + [0.0])
    for _ in range(100):
        q = 1 / (1 + np.exp(-F @ w)); s = np.linalg.solve(P + C * (F.T * (q * (1 - q))) @ F + 1e-9 * np.eye(len(w)), P @ w + C * F.T @ (q - y)); w -= s
        if abs(s).max() < 1e-9: break
    return w
def rows(value, m):
    out = []
    for k, c in E.OLD[m].items():
        t = k.split("|")[0]; f = E.F_old[m][k]; p = value(m, t, c)
        if p is None or f["J"] is None or m != "test" and (m, t) not in set(E.TASKS): continue
        out.append((t, c, [lo(p), lo(f["J"]), lo(f["T"]) if f["T"] is not None else lo(f["J"])], None if m == "test" else E.outcome(m, t, c)))
    return out
def best(R, w):
    b = {}
    for t, c, v, o in R:
        s = float(np.dot(w[:-1], v) + w[-1])
        if s > b.get(t, (-99,))[0]: b[t] = (s, c, o, v)
    return b
NAMES = {"P9": [], "P14": X.A + X.B, "A": X.A, "B": X.B}
for name in WANT:
    value = X.mix(NAMES[name]); K = [(m,) + r for m in ("orig", "short2") for r in rows(value, m)]; tasks = sorted({(r[0], r[1]) for r in K}); known = [r for r in K if r[4] != "neither"]
    print(f"===== {name}: {len(K)} known comparisons, {len(tasks)} tasks"); S = {}
    for seed in range(20):
        part = dict(zip(tasks, np.random.RandomState(seed).permutation(len(tasks)) % 5))
        for p in range(5):
            tr = [r for r in known if part[r[0], r[1]] != p]; w = fit(np.array([r[3] for r in tr]), [r[4] == "right" for r in tr])
            for m in ("orig", "short2"):
                for t, (s, c, o, v) in best([r[1:] for r in K if r[0] == m and part[r[0], r[1]] == p], w).items(): S.setdefault((m, t), []).append((s, o))
    allw = fit(np.array([r[3] for r in known]), [r[4] == "right" for r in known]); print("weights P, J, T, constant:", np.round(allw, 2))
    test = sorted(((s, t, c, v) for t, (s, c, o, v) in best(rows(value, "test"), allw).items()), key=lambda x: -x[0]); now = {t: X.K6(a) for t, a in X.CUR.items()}
    for lim in (1.0, 0.0, -0.7, -1.1, -1.6):
        n = {o: sum(s >= lim and q == o for v in S.values() for s, q in v) / 20 for o in ("right", "wrong", "neither")}; ch = [t[5:] for s, t, c, v in test if s >= lim and now[t] == X.K6(c["old"]) and now[t] != X.K6(c["new"])]
        print(f"  odds >= {math.exp(lim):.2f}: right {n['right']:.1f}, wrong {n['wrong']:.1f}, neither {n['neither']:.1f} | test odds {0.31 * n['right'] / max(n['wrong'], .1):.2f} (0.31) {0.54 * n['right'] / max(n['wrong'], .1):.2f} (0.54) | test tasks that would change: {' '.join(ch) or '-'}")
    for s, t, c, v in [x for x in test if now[x[1]] == X.K6(x[2]["old"]) and now[x[1]] != X.K6(x[2]["new"])][:14]: print(f"     {t[5:]:4} odds {math.exp(s):5.2f} P {math.tanh(v[0] / 2):+.2f} J {math.tanh(v[1] / 2):+.2f} T {math.tanh(v[2] / 2):+.2f} | {c['new'][:60]} | ours {c['old'][:50]}")
