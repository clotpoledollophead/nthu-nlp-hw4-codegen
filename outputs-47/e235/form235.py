"""E235, side question: do shares, square roots or logs of shares work better as features of the learned vote? Original wording, saved answers (7B, Qwen3-8B, Seed-Coder). CPU, a few seconds.
Usage: form235.py. Written with Claude."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); sys.argv = sys.argv[:1]
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): from panel235 import *
from multiprocessing import get_context
FORM = {"share": lambda s, n: s, "sqrt": lambda s, n: s ** 0.5, "log(+0.5)": lambda s, n: np.log((s * n + 0.5) / (n + 0.5)), "log(+0.2)": lambda s, n: np.log((s * n + 0.2) / (n + 0.2)), "log(+1)": lambda s, n: np.log((s * n + 1) / (n + 1)), "share>0": lambda s, n: s + 0.25 * (s > 0)}
def go(a):
    form, l2, kind = a; f = FORM[form]; A = {}
    for t in ids:
        m = M[t]; S = [(shares(m["c7"], max(len(m["c7"]), 1)), 40), (shares(m["q3"], 4), 4), (shares(m["q3first"], 4), 4)] + [((shares(m["q35"], 4), 4) if x == "q35" else (sh(P[t].get(x, [])), len(P[t].get(x, [])) or 1)) for x in kind]; keys = union(t)
        if keys: A[t] = keys, np.array([[f(s.get(k, 0.0), n) for s, n in S] for k in keys])
    data = {t: (X, k.index(R[t])) for t, (k, X) in A.items() if R[t] in k and len(k) > 1}; right, loss = set(), []
    for t in A:
        w = fit([d for u, d in data.items() if u != t], l2); k, X = A[t]; z = X @ w; right |= {t} if k[int(np.argmax(z))] == R[t] else set()
        if t in data: y = data[t][1]; loss.append(float(np.log(np.exp(z - z.max()).sum()) - z[y] + z.max()))
    return a, len(right), np.mean(loss), fit(list(data.values()), l2).round(2).tolist()
if __name__ == "__main__":
    with get_context("fork").Pool(10) as p:
        for (form, l2, kind), n, l, w in p.imap(go, [(f, l2, k) for k in (("q35",), ("seed-8b",)) for f in FORM for l2 in (0.1, 0.3, 1.0)]): print(f"{'+'.join(kind):8s} {form:10s} l2 {l2:3}: right {n}, loss {l:.3f}, weights {w}")
