"""E238: the same three models as V87 with every signal that exists for them, in one learned vote: votes and plain completions (square roots of the shares, L2 = 1.0), second look with solved examples
(es3 es35) and Qwen3.5-9B's written picks (kb) as shares, and the three groups of quick signals (nats, L2 = 0.05). Subsets are shown to see what each part adds; used for the second final slot, where
the condition is a total not below the votes alone. Usage: full233.py. Written with Claude."""
import sys; sys.argv = [sys.argv[0], "root"]
from all233 import *
import stack222 as K22, signals222 as S22
def extra():
    """{name: {(set, task): {result: share}}} for the second look and the written picks."""
    X = {}
    for m, n in (("q3", "es3"), ("q35", "es35")): X[n] = {(s, t): shares(E.N["affected" if s == "known" else s].get(t, {}).get(m, []), 4) for s in C.OPT for t in C.OPT[s]}
    X["kb"] = {(s, t): dict(d) for s in SETS for t, d in K22.signal("kb", s).items()}; X["kb"].update({("known", t): dict(d) for t, d in S22.choices(O / "e214/k.jsonl", O / "e214/k_q35.jsonl").items()}); return X
def table6(raws, shr, sigs, rnd=None):
    R = {}
    for s in C.OPT:
        for t, q in C.OPT[s].items():
            keys = [V.K(o) for o in q["options"]]; cols = [[x.get(k, 0) ** 0.5 for k in keys] for x in base(s, t).values()]; add = [[x.get(k, 0) ** 0.5 for k in keys] for x in [shares(r[s].get(t, []), max(len(r[s].get(t, [])), 1)) for r in raws] + [d.get((s, t), {}) for d in shr]]
            for sg in sigs: d = sg.get((s, t), {}); top = max(d.values(), default=0); add.append([max(d.get(k, -99) - top, -5.0) for k in keys])
            if rnd: p = list(range(len(keys))); rnd.shuffle(p); add = [[c[i] for i in p] for c in add]
            R[s, t] = keys, np.array(cols + add).T, keys.index(C.RIGHT[s][t]) if C.RIGHT[s][t] in keys else None
    return R
def cv6(raws, shr, sigs, rnd=None):
    R = table6(raws, shr, sigs, rnd); lab = {k: (X, y) for k, (_, X, y) in R.items() if k[0] != "known" and y is not None}; pen = [1.0] * (4 + len(raws) + len(shr)) + [0.05] * len(sigs); w, cov = fit2(list(lab.values()), pen); loss, ok = {}, {}
    for t in {t for _, t in lab}:
        v, _ = fit2([d for k, d in lab.items() if k[1] != t], pen)
        for s in SETS:
            if (s, t) in lab: loss[s, t] = nll(*lab[s, t], v); ok[s, t] = int(np.argmax(lab[s, t][0] @ v)) == lab[s, t][1]
    return w, np.sqrt(np.diag(cov)), loss, ok, [t for (s, t), (_, X, y) in R.items() if s == "known" and y is not None and int(np.argmax(X @ w)) == y]
def one6(seed): return sum(total(cv6(RW, SH, GR5, random.Random(seed))[3]).values())
if __name__ == "__main__":
    M, RW = raws_of(); M = [m for m in M if m != "seed"]; X6 = extra(); SH = list(X6.values()); G5 = groups(); GR5 = list(G5.values()); A = {"votes": ([], [], []), f"votes + plain ({'+'.join(M)})": (RW, [], []), "votes + second look": ([], SH[:2], []), "votes + picks": ([], SH[2:], []), "votes + quick groups": ([], [], GR5), "votes + plain + second look": (RW, SH[:2], []), "votes + plain + groups": (RW, [], GR5), "everything": (RW, SH, GR5)}
    with get_context("fork").Pool(10) as p: Z = [p.apply_async(cv6, a) for a in A.values()]; Q = p.map_async(one6, range(40), chunksize=1); Z = [z.get() for z in Z]; Q = Q.get()
    for n, r in zip(A, Z): line(n, r, Z[0])
    T = total(Z[-1][3]); tot = sum(T.values()); print("everything:", T, "both", tot, "| shuffled: highest five", sorted(Q)[-5:], "|", sum(x >= tot for x in Q), "of 40 reach it")
