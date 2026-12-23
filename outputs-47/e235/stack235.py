"""E236: the learned vote with any set of columns: c7 q3 q3first q35 (the current samples), raw7b rawq3 rawq35 rawseed (plain completions, E233), seed yi ... (other code models in chat format, E235).
Features = square roots of the shares, L2 = 1.0, one task (both wordings) left out at a time; the candidates are the same for every combination of one call (all results of all columns), so the losses
can be compared. Usage: stack235.py [shuffle] COMBINATION ... with a combination like c7+q3+q3first+seed. The first one is the reference. Written with Claude."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("OMP_NUM_THREADS", "1")
from eval235 import *
sys.path.insert(0, "../e233"); import eval233 as RAWS
def column(c):
    """-> {(set, task): {result: share}} of one column, for the sets orig, style and known."""
    if c in ("c7", "q3", "q3first", "q35"): return {(s, t): shares(m[c], max(len(m[c]), 1) if c == "c7" else 4) for s in POOL for t, m in POOL[s].items()}
    if c.startswith("raw"): D = small(RAWS.outputs(c[3:])); return {(s, t): shares(L, max(len(L), 1)) for s in D for t, L in D[s].items()}
    D = outputs(c)
    if c == "seed": D["known"] = {t: v for t, v in saved_test().items() if t in POOL["known"]}
    return {(s, t): shares(L, max(len(L), 1)) for s in D for t, L in D[s].items()}
def build(cols, COLS, new=(), rnd=None):
    T = {}
    for x, keys in KEYS.items():
        A = [COLS[c].get(x, {}) for c in cols]
        if rnd: p = list(keys); rnd.shuffle(p); mv = dict(zip(keys, p)); A = [{mv[k]: v for k, v in a.items()} if c in new else a for c, a in zip(cols, A)]
        T[x] = keys, np.array([[a.get(k, 0.0) for a in A] for k in keys]) ** 0.5, keys.index(RIGHT[x[0]][x[1]]) if RIGHT[x[0]][x[1]] in keys else None
    return T
def loo(cols, new=(), seed=None):
    T = build(cols, COLS, new, random.Random(seed) if seed is not None else None); lab = {k: (X, y) for k, (_, X, y) in T.items() if k[0] in SETS and y is not None and len(X) > 1}; w = fit(list(lab.values()), 1.0); right, loss = {s: set() for s in SETS}, {}
    for t in {t for s, t in T if s in SETS}:
        v = fit([d for k, d in lab.items() if k[1] != t], 1.0)
        for s in SETS:
            if (s, t) in T:
                X, y = T[s, t][1:]; z = X @ v
                if y is not None and int(np.argmax(z)) == y: right[s].add(t)
                if (s, t) in lab: loss[s, t] = float(np.log(np.exp(z - z.max()).sum()) - z[y] + z.max())
    return right, loss, w, {t for (s, t), (_, X, y) in T.items() if s == "known" and y is not None and int(np.argmax(X @ w)) == y}
def total(cols, new, seed): return sum(map(len, loo(cols, new, seed)[0].values()))
if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "shuffle"]; C = [a.split("+") for a in args]; names = list(dict.fromkeys(c for u in C for c in u)); COLS = {c: column(c) for c in names}
    KEYS = {x: sorted({k for c in names for k in COLS[c].get(x, {})}) for x in {x for c in names for x in COLS[c]}}; KEYS = {x: k for x, k in KEYS.items() if k and x[0] in POOL and x[1] in POOL[x[0]]}
    print("alone (largest share):", {c: tuple(sum(max(COLS[c][x], key=COLS[c][x].get) == RIGHT[s][x[1]] for x in COLS[c] if x[0] == s and x[1] in RIGHT[s] and COLS[c][x]) for s in POOL) for c in names}, "(orig, style, affected)")
    with get_context("fork").Pool(10) as p:
        A = [p.apply_async(loo, (u,)) for u in C]; Z = [[p.apply_async(total, (u, [c for c in u if c not in C[0]], i)) for i in range(40)] for u in C[1:]] if "shuffle" in sys.argv else []; A = [a.get() for a in A]; Z = [[z.get() for z in q] for q in Z]
    for u, r in zip(args, A): show(u, r, A[0])
    for u, r, z in zip(args[1:], A[1:], Z): t = sum(map(len, r[0].values())); print(f"  {u}: both {t}; new columns shuffled: highest five {sorted(z)[-5:]}, {sum(x >= t for x in z)} of 40 reach it")
