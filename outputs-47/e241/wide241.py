"""E241b: results that only the plain completions give (share >= theta in one of the set's plain columns) become options as well. They have no letter probability, so the letter column gets a fixed value
`miss` (or the letters are left out). Usage: wide241.py. Written with Claude."""
from eval241 import *
def cvwide(models, theta, miss, use_let=True):
    R = {}; plain = [m for m in models if m in RAWS]; vote = [(m, i) for m in models for i in VOTE.get(m, [])]; let = [m for m in models if m in ("7b", "q3", "q35")] if use_let else []; LT = average([average([LET[m][p] for m in let]) for p in P88]) if let else {}; new = 0
    for s in Q3.POOL:
        for t in Q3.POOL[s]:
            q = C.OPT[s].get(t); b = list(base(s, t).values()); keys = [V.K(o) for o in q["options"]] if q else list(dict.fromkeys(k for x in b for k in x)); PS = {m: shares(RAWS[m][s].get(t, []), max(len(RAWS[m][s].get(t, [])), 1)) for m in plain}
            add = sorted({k for d in PS.values() for k, v in d.items() if v >= theta and k not in keys and k != "null"}); new += len(add); keys = keys + add
            if len(keys) < 2: continue
            cols = [[b[i].get(k, 0) ** 0.5 for k in keys] for _, i in vote] + [[PS[m].get(k, 0) ** 0.5 for k in keys] for m in plain]
            if let: d = LT.get((s, t), {}); top = max(d.values(), default=0); cols.append([(max(d.get(k, -99) - top, -5.0) if k not in add else miss) if d else 0.0 for k in keys])
            y = Q3.RIGHT[s][t]; R[s, t] = keys, np.array(cols).T, keys.index(y) if y in keys else None
    lab = {k: (X, y) for k, (_, X, y) in R.items() if k[0] != "known" and y is not None}; pen = [1.0] * (len(vote) + len(plain)) + [0.05] * bool(let); w, _ = fit2(list(lab.values()), pen); ok = {}
    for t in {t for _, t in lab}:
        v, _ = fit2([d for k, d in lab.items() if k[1] != t], pen)
        for s in SETS:
            if (s, t) in lab: ok[s, t] = int(np.argmax(lab[s, t][0] @ v)) == lab[s, t][1]
    return new, w, ok, [t for (s, t), (_, X, y) in R.items() if s == "known" and y is not None and int(np.argmax(X @ w)) == y], len(lab)
def j2(a): return a, cvwide(*a)
if __name__ == "__main__":
    A = [(m, th, ms, True) for m in (("7b", "q3", "q35"), ("7b", "q3", "seed")) for th in (9, 0.1, 0.2, 0.3) for ms in ((0.0,) if th == 9 else (-1.0, -2.0, -3.0))] + [(m, th, 0.0, False) for m in (("7b", "q3", "q35"), ("7b", "q3", "seed")) for th in (9, 0.1, 0.2, 0.3)]
    with get_context("fork").Pool(12) as p:
        for a, (new, w, ok, kn, n) in p.imap(j2, A, chunksize=1): T = total(ok); print(f"  {'+'.join(a[0]):12s} theta {a[1]} letters {a[3]} missing {a[2]} | new options {new}, labelled with a right option {n} | {T} both {sum(T.values())} | affected {len(kn)}: {' '.join(sorted((t[5:] for t in kn), key=int))} | {w.round(2).tolist()}")
