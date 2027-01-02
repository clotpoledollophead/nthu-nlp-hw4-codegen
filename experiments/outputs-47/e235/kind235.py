"""E237: do the weights of the learned vote depend on the kind of description (short original wording or precise test-style wording)? Every column x gets a second column s * x with s = +1 for original
and -1 for test-style descriptions and its own penalty; one task (both wordings) left out at a time. Usage: kind235.py COLUMN+COLUMN+... ... Written with Claude."""
import sys; ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]
import stack235 as K
from stack235 import *
# the same function as in e229/scale229.py: the fit with one penalty per column
def fit2(data, pen):
    d = data[0][0].shape[1]; w = np.zeros(d); P = np.diag(pen)
    for _ in range(50):
        G, Hs = -P @ w, -P.copy()
        for X, y in data: z = X @ w; p = np.exp(z - z.max()); p /= p.sum(); mu = p @ X; G = G + X[y] - mu; Hs = Hs - (X.T * p) @ X + np.outer(mu, mu)
        st = np.linalg.solve(Hs, G); w = w - st
        if np.abs(st).max() < 1e-8: break
    return w, np.linalg.inv(-Hs)
def loo2(cols, pen2):
    T = K.build(cols, K.COLS); D = {}
    for (s, t), (keys, X, y) in T.items():
        if s in SETS: sg = 1.0 if s == "orig" else -1.0; D[s, t] = (np.hstack([X, sg * X]) if pen2 else X), y
    pen = [1.0] * len(cols) + ([pen2] * len(cols) if pen2 else []); lab = {k: d for k, d in D.items() if d[1] is not None and len(d[0]) > 1}; w, _ = fit2(list(lab.values()), pen); right, loss = {s: set() for s in SETS}, {}
    for t in {t for _, t in D}:
        v, _ = fit2([d for k, d in lab.items() if k[1] != t], pen)
        for s in SETS:
            if (s, t) in D:
                X, y = D[s, t]; z = X @ v
                if y is not None and int(np.argmax(z)) == y: right[s].add(t)
                if (s, t) in lab: loss[s, t] = float(np.log(np.exp(z - z.max()).sum()) - z[y] + z.max())
    return right, loss, w
if __name__ == "__main__":
    C = [a.split("+") for a in ARGS]; names = list(dict.fromkeys(c for u in C for c in u)); K.COLS = {c: column(c) for c in names}; KEYS = {x: sorted({k for c in names for k in K.COLS[c].get(x, {})}) for x in {x for c in names for x in K.COLS[c]}}; K.KEYS = {x: k for x, k in KEYS.items() if k and x[0] in POOL and x[1] in POOL[x[0]]}
    J = [(u, p) for u in C for p in (0, 10.0, 3.0, 1.0)]
    with get_context("fork").Pool(10) as pool: R = pool.starmap(loo2, J, chunksize=1)
    for (u, p), r in zip(J, R):
        if not p: b = r
        x = [r[1][k] - b[1][k] for k in b[1]]; n = len(u); w = r[2]; print(f"  {'+'.join(u):44s} " + (f"own weights per kind (penalty {p:4})" if p else "one set of weights                ") + f" orig {len(r[0]['orig'])} style {len(r[0]['style'])} both {sum(map(len, r[0].values()))} | loss {np.mean(list(r[1].values())):.3f}, difference {np.mean(x):+.3f} +- {np.std(x) / len(x) ** .5:.3f} | " + (f"weights original {(w[:n] + w[n:]).round(1).tolist()} test-style {(w[:n] - w[n:]).round(1).tolist()}" if p else f"weights {w.round(1).tolist()}"))
