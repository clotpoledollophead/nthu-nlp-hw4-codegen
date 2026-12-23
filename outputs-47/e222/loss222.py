"""A finer measure than the number of right tasks: the mean log-loss of the learned vote on the task that was left out (only tasks that have a right result and at least two results). Compares sets
of signals with the votes alone, with the standard error of the paired difference. Negative difference = the signals help. Usage: loss222.py "es3 es35" "kb" ... ; signal names of stack222.py and
let_MODEL / rev_MODEL of eval229.py (MODEL = q35 q3 7b). SETS_ONLY=style uses one set only. Written with Claude."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("OMP_NUM_THREADS", "1"); sys.path.insert(0, "../e229")
import stack222 as K2
from signals222 import *
import functools
@functools.lru_cache(None)
def cheap(m):
    import eval229 as C
    return C, C.load(m)
@functools.lru_cache(None)
def sig(name, w):
    if name.startswith(("let_", "rev_")):
        C, (let, rev) = cheap(name[4:]); return C.mean([let[k][w] for k in let]) if name[:3] == "let" else rev[w]
    return K2.signal(name, w)
ONLY = tuple(os.environ.get("SETS_ONLY", "orig style").split())
def losses(names, l2=1.0):
    T = tables({w: {n: sig(n, w) for n in names} if w in ONLY else {} for w in SETS}); data = {(w, t): (T[w][t][1], T[w][t][0].index(E.R[w][t])) for w in ONLY for t in T[w] if E.R[w][t] in T[w][t][0] and len(T[w][t][0]) > 1}; out = {}
    for t in {t for _, t in data}:
        W = fit([d for (_, u), d in data.items() if u != t], l2)
        for w in ONLY:
            if (w, t) in data: X, y = data[w, t]; z = X @ W; z = z - z.max(); out[w, t] = float(np.log(np.exp(z).sum()) - z[y]), int(np.argmax(z)) == y
    return out
if __name__ == "__main__":
    S = [tuple(a.split()) for a in sys.argv[1:]]
    with get_context("fork").Pool(8) as p: R = dict(zip([()] + S, p.map(losses, [()] + S)))
    b = R[()]; print(f"{'votes alone':44s} loss {np.mean([x[0] for x in b.values()]):.3f}, right {sum(x[1] for x in b.values())} of {len(b)}")
    for s in S:
        d = np.array([R[s][k][0] - b[k][0] for k in b]); by = {}  # on the same tasks
        for k, x in zip(b, d): by.setdefault(k[1], []).append(x)
        m = np.array([np.sum(v) for v in by.values()]); print(f"{' '.join(s)[:44]:44s} loss {np.mean([x[0] for x in R[s].values()]):.3f}, right {sum(x[1] for x in R[s].values())} | difference {d.mean():+.3f} +- {m.std() * np.sqrt(len(m)) / len(d):.3f}")
