"""V88's learned vote together with V87's agreement rule (at least 7 of the 8 reasoning programs: 4 of Qwen3-8B before self-repair + 4 of Qwen3.5-9B). One task (both wordings) left out at a time.
  vote:  V88 as defined on 12-23 (four votes, the 7B's plain completions, letters after solved picks with the MS prompt)
  hard:  the agreement's answer where the rule holds, the learned vote elsewhere (weights fitted on all tasks) | hard2: the same, weights fitted only on tasks where the rule does not hold
  soft:  one more column: 1 for a result with at least 7 of 8 | soft2: the column is the square of the share of the 8 programs. Usage: agree241.py. Written with Claude."""
from eval241 import *
import eval241 as E1
def table(kind):
    R = {}
    for s in C.OPT:
        for t, q in C.OPT[s].items():
            keys = [V.K(o) for o in q["options"]]; b = list(base(s, t).values()); cols = [[b[i].get(k, 0) ** 0.5 for k in keys] for i in (0, 1, 2, 3)]; d = shares(RAWS["7b"][s].get(t, []), max(len(RAWS["7b"][s].get(t, [])), 1)); cols.append([d.get(k, 0) ** 0.5 for k in keys])
            l = LT.get((s, t), {}); top = max(l.values(), default=0); cols.append([max(l.get(k, -99) - top, -5.0) for k in keys]); n8 = [4 * b[2].get(k, 0) + 4 * b[3].get(k, 0) for k in keys]
            if kind == "soft": cols.append([float(n >= 6.99) for n in n8])
            if kind == "soft2": cols.append([(n / 8) ** 2 for n in n8])
            hit = [i for i, n in enumerate(n8) if n >= 6.99]; R[s, t] = keys, np.array(cols).T, keys.index(C.RIGHT[s][t]) if C.RIGHT[s][t] in keys else None, hit[0] if hit else None
    return R
LT = average([LET[m]["many_MS"] for m in ("7b", "q3", "q35")])
def run(kind):
    R = table(kind); lab = {k: (X, y, h) for k, (_, X, y, h) in R.items() if k[0] != "known" and y is not None}; pen = [1.0] * 5 + [0.05] + [1.0] * (kind in ("soft", "soft2")); use = lambda h: kind != "hard2" or h is None
    w, _ = fit2([(X, y) for X, y, h in lab.values() if use(h)], pen); ans, loss = {}, {}
    for t in {t for _, t in lab}:
        v, _ = fit2([(X, y) for k, (X, y, h) in lab.items() if k[1] != t and use(h)], pen)
        for s in SETS:
            if (s, t) in lab: X, y, h = lab[s, t]; i = int(np.argmax(X @ v)); ans[s, t] = (i if h is None or kind in ("vote", "soft", "soft2") else h, i, y, h); loss[s, t] = nll(X, y, v)
    kn = [t for (s, t), (_, X, y, h) in R.items() if s == "known" and y is not None and (int(np.argmax(X @ w)) if h is None or kind in ("vote", "soft", "soft2") else h) == y]
    return kind, w, ans, loss, kn, {s: sum(k[0] == s for k in R) for s in SETS}
if __name__ == "__main__":
    print("options:", {s: len(C.OPT[s]) for s in C.OPT}, "| outside of the options every set has unanimous tasks, counted by total()")
    with get_context("fork").Pool(5) as p: Z = p.map(run, ["vote", "hard", "hard2", "soft", "soft2"], chunksize=1)
    for kind, w, ans, loss, kn, _ in Z:
        ok = {k: int(a == y) for k, (a, i, y, h) in ans.items()}; T = total(ok); x = [loss[k] - Z[0][3][k] for k in loss]; print(f"{kind:6s} {T['orig']} + {T['style']} = {sum(T.values())} | loss {np.mean(x):+.3f} +- {np.std(x) / len(x) ** .5:.3f} | affected {len(kn)}: {' '.join(sorted((t[5:] for t in kn), key=int))} | weights {w.round(2).tolist()}")
    ans = Z[0][2]
    for s in SETS:
        A = {k: v for k, v in ans.items() if k[0] == s and v[3] is not None}; D_ = {k: v for k, v in A.items() if v[1] != v[3]}
        print(f"{s}: rule holds on {len(A)} disputed tasks, its answer is right on {sum(v[3] == v[2] for v in A.values())}, the vote's on {sum(v[1] == v[2] for v in A.values())} | the vote overrules it on {len(D_)}: vote right {sum(v[1] == v[2] for v in D_.values())}, rule right {sum(v[3] == v[2] for v in D_.values())}:", " ".join(f"{k[1][5:]}({'vote' if v[1] == v[2] else 'rule' if v[3] == v[2] else 'neither'})" for k, v in D_.items()))
