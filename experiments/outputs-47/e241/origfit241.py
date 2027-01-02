"""Can V88's weights be learned from the original train/dev descriptions only (nothing but competition data)? Fits on one wording, tests on both with the task left out. Usage: origfit241.py. Written with Claude."""
from eval241 import *
import eval241 as E1
E1.P88 = ("many_MS",); models = ("7b", "q3", "q35")
def table():
    R = {}; LT = average([average([LET[m]["many_MS"] for m in models])])
    for s in C.OPT:
        for t, q in C.OPT[s].items():
            keys = [V.K(o) for o in q["options"]]; b = list(base(s, t).values()); L_ = RAWS["7b"][s].get(t, []); d = shares(L_, max(len(L_), 1)); l = LT.get((s, t), {}); top = max(l.values(), default=0)
            R[s, t] = np.array([[x.get(k, 0) ** 0.5 for x in b] + [d.get(k, 0) ** 0.5, max(l.get(k, -99) - top, -5.0)] for k in keys]), keys.index(C.RIGHT[s][t]) if C.RIGHT[s][t] in keys else None
    return R
if __name__ == "__main__":
    R = table(); lab = {k: v for k, v in R.items() if k[0] != "known" and v[1] is not None}
    for l2 in (0.5, 1.0, 2.0):
        for name, use in (("both wordings", SETS), ("original only", ("orig",)), ("reworded only", ("style",))):
            pen = [l2] * 5 + [0.05]; w, _ = fit2([d for k, d in lab.items() if k[0] in use], pen); ok, ls = {}, []
            for t in {t for _, t in lab}:
                v, _ = fit2([d for k, d in lab.items() if k[0] in use and k[1] != t], pen)
                for s in SETS:
                    if (s, t) in lab: ok[s, t] = int(np.argmax(lab[s, t][0] @ v)) == lab[s, t][1]; ls.append(nll(*lab[s, t], v))
            T = total(ok); kn = [t for (s, t), (X, y) in R.items() if s == "known" and y is not None and int(np.argmax(X @ w)) == y]; print(f"  L2 {l2}: weights from {name:14s}: {T['orig']} + {T['style']} = {sum(T.values())} | loss {np.mean(ls):.3f} | affected {len(kn)} | {w.round(2).tolist()}")
    hand = np.array([1.0, 0.6, 0.6, 0.6, 1.8, 0.9]); ok = {k: int(np.argmax(X @ hand)) == y for k, (X, y) in lab.items()}; T = total(ok); print("  round hand weights 1, .6, .6, .6, 1.8, .9:", T, sum(T.values()), "| affected", sum(1 for (s, t), (X, y) in R.items() if s == "known" and y is not None and int(np.argmax(X @ hand)) == y))
