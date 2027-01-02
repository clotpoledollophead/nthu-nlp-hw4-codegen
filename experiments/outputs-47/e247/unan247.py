"""E247: labelled tasks: how often is V88's learned vote right when it overrules reasoning programs that all agree (12 of 12, or the agreement rule with 7 of 8), split by numbers and other answers? Written with Claude."""
import os, sys; sys.argv = sys.argv[:1]; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../e241")); sys.path.insert(0, os.getcwd())
from gate241 import *
if __name__ == "__main__":
    R = A2.table("vote"); pen = [1.0] * 5 + [0.05]; lab = {k: v for k, v in R.items() if k[0] != "known" and v[2] is not None}; W = {t: fit2([(v[1], v[2]) for k, v in lab.items() if k[1] != t], pen)[0] for t in {t for s, t in R if s != "known"}}
    for s in SETS:
        T = {}
        for (q, t), (keys, X, y, hit) in R.items():
            if q != s: continue
            i = int(np.argmax(X @ W[t])); m = E.M[s][t]; L12 = m["q3"] + m["q3first"] + m["q35"]; c = Counter(V.K(o) for o in L12 if o and not V.none(o)); k, n = c.most_common(1)[0] if c else (None, 0)
            if k is None or k == keys[i]: continue
            g = "12 of 12" if n == len(L12) else "10-11" if n >= 10 else "7-9" if n >= 7 else "fewer"; T.setdefault((g, "number" if num(V.answer(m)) else "other"), []).append(t[5:] + ("+" if keys[i] == E.R[s][t] else "-" if k == E.R[s][t] else "0"))
        print(s, "| tasks where the learned vote does not take the favourite of the 12 reasoning programs (+ vote right, - reasoning right, 0 neither):"); [print(f"    {g:9s} {n:7s} {len(L):2d}: {' '.join(L)}") for (g, n), L in sorted(T.items())]
