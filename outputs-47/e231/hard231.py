"""Which labelled tasks does the learned vote get wrong although a right option exists, how sure is it, and what do the quick signals change? Probability of the right option for the task left out:
votes alone, votes + groups. Also for the affected tasks. Written with Claude."""
from group231 import *
G = groups(); GR = list(G.values())
def probs(sigs):
    R = rows(sigs, 5.0, False); lab = {k: (X, y) for k, (_, X, y) in R.items() if k[0] != "known" and y is not None}; pen = [1.0] * 4 + [0.05] * len(sigs); out = {}
    for t in {t for _, t in R}:
        w, _ = fit2([d for k, d in lab.items() if k[1] != t], pen)
        for s in C.OPT:
            if (s, t) in R and R[s, t][2] is not None: X, y = R[s, t][1:]; z = X @ w; p = np.exp(z - z.max()); p /= p.sum(); out[s, t] = (float(p[y]), int(np.argmax(z)) == y, len(p), X[y][:4])
    return out
a, b = probs([]), probs(GR)
for name, sets in (("labelled", SETS), ("affected", ("known",))):
    K = sorted((k for k in a if k[0] in sets and not (a[k][1] and b[k][1])), key=lambda k: -b[k][0]); print(f"{name}: wrong with votes alone or with the signals")
    for k in K: print(f"  {k[0]:5s} {k[1][5:]:>4s} options {a[k][2]} | votes for the right one: 7B {a[k][3][0]:.2f} Q3 {a[k][3][1]:.2f}/{a[k][3][2]:.2f} Q3.5 {a[k][3][3]:.2f} | p(right) {a[k][0]:.2f} -> {b[k][0]:.2f} {'now right' if b[k][1] and not a[k][1] else 'now wrong' if a[k][1] and not b[k][1] else ''}")
