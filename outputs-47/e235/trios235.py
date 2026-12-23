"""E235, exploration: every trio out of the three current models and the saved code models (original wording, 125 tasks, same candidates for all), square roots of the shares, L2 = 1.0, one task left
out at a time. With so many trios the best one is partly luck, so this only shows which direction is worth a real test. Usage: trios235.py. Written with Claude."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); sys.argv = sys.argv[:1]
import contextlib, io
from itertools import combinations
with contextlib.redirect_stdout(io.StringIO()): from panel235 import *
from multiprocessing import get_context
COL = {}
for t in ids:
    m = M[t]; COL[t] = {"7B": [shares(m["c7"], max(len(m["c7"]), 1))], "Qwen3-8B": [shares(m["q3"], 4), shares(m["q3first"], 4)], "Qwen3.5-9B": [shares(m["q35"], 4)], **{x: [sh(P[t].get(x, []))] for x in models if x not in ("coder-7b", "yi-coder-1.5b", "opencoder-1.5b", "codeqwen1.5-7b", "ministral-3-8b")}}
def go(use):
    A = {t: (union(t), np.array([[d.get(k, 0.0) for u in use for d in COL[t][u]] for k in union(t)]) ** 0.5) for t in ids if union(t)}; data = {t: (X, k.index(R[t])) for t, (k, X) in A.items() if R[t] in k and len(k) > 1}; right, loss = 0, []
    for t in A:
        w = fit([d for u, d in data.items() if u != t], 1.0); k, X = A[t]; z = X @ w; right += k[int(np.argmax(z))] == R[t]
        if t in data: y = data[t][1]; loss.append(float(np.log(np.exp(z - z.max()).sum()) - z[y] + z.max()))
    return use, right, float(np.mean(loss))
if __name__ == "__main__":
    names = list(COL[ids[0]]); T = [c for c in combinations(names, 3)]
    with get_context("fork").Pool(12) as p: Z = p.map(go, T, chunksize=2)
    Z.sort(key=lambda z: z[2]); [print(f"{'  + '.join(u):58s} right {n}, loss {l:.3f}") for u, n, l in Z[:14]]; print("..."); [print(f"{'  + '.join(u):58s} right {n}, loss {l:.3f}") for u, n, l in Z if u == ("7B", "Qwen3-8B", "Qwen3.5-9B")]
