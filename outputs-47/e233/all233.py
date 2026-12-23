"""E234: everything in one learned vote: the four kinds of votes and the raw votes of E233 (shares, L2 = 1.0) + the three groups of quick signals of E229/E231/E232 (nats below the best option, cut
off at 5, L2 = 0.05), one task (both wordings) left out at a time. Nothing is picked. Rule, written before any result of E233: original descriptions >= 108 of 128, both sets >= 224 of 256 (one more
than for a single test, because this is one more attempt on the same tasks), at most 2 of 40 shuffles of all new signals reach the total. Usage: all233.py. Written with Claude."""
import sys; sys.path.insert(0, "../e231"); from group231 import *
from pathlib import Path as _P
H3 = _P("../e233").resolve(); ROOT = "root" in sys.argv  # root: square roots of the vote shares (chosen in form235.py from the votes alone)
def raws_of(prefix="raw"):
    import eval233 as Q; M = [m for m in ("7b", "q3", "q35") if (H3 / f"{prefix}_{m}.jsonl").exists() and (H3 / f"{prefix}_{m}.jsonl").stat().st_size]; return M, [Q.outputs(m, prefix) for m in M]
def table5(raws, sigs, rnd=None):
    R = {}
    for s in C.OPT:
        for t, q in C.OPT[s].items():
            keys = [V.K(o) for o in q["options"]]; new = [shares(r[s].get(t, []), max(len(r[s].get(t, [])), 1)) for r in raws]; cols = [[x.get(k, 0) for k in keys] for x in base(s, t).values()]; add = [[x.get(k, 0) for k in keys] for x in new]
            for sg in sigs: d = sg.get((s, t), {}); top = max(d.values(), default=0); add.append([max(d.get(k, -99) - top, -5.0) for k in keys])
            if rnd: p = list(range(len(keys))); rnd.shuffle(p); add = [[c[i] for i in p] for c in add]
            if ROOT: cols = [[v ** 0.5 for v in c] for c in cols]; add = [[v ** 0.5 for v in c] for c in add[:len(raws)]] + add[len(raws):]
            R[s, t] = keys, np.array(cols + add).T, keys.index(C.RIGHT[s][t]) if C.RIGHT[s][t] in keys else None
    return R
def cv5(raws, sigs, rnd=None):
    R = table5(raws, sigs, rnd); lab = {k: (X, y) for k, (_, X, y) in R.items() if k[0] != "known" and y is not None}; pen = [1.0] * (4 + len(raws)) + [0.05] * len(sigs); w, cov = fit2(list(lab.values()), pen); loss, ok = {}, {}
    for t in {t for _, t in lab}:
        v, _ = fit2([d for k, d in lab.items() if k[1] != t], pen)
        for s in SETS:
            if (s, t) in lab: loss[s, t] = nll(*lab[s, t], v); ok[s, t] = int(np.argmax(lab[s, t][0] @ v)) == lab[s, t][1]
    return w, np.sqrt(np.diag(cov)), loss, ok, [t for (s, t), (_, X, y) in R.items() if s == "known" and y is not None and int(np.argmax(X @ w)) == y]
def line(name, r, ref=None):
    w, se, loss, ok, kn = r; T = total(ok); d = "" if ref is None else (lambda x: f" | loss difference {np.mean(x):+.3f} +- {np.std(x) / len(x) ** .5:.3f}")([loss[k] - ref[2][k] for k in loss]); print(f"{name:34s} {T} both {sum(T.values())}{d} | affected {len(kn)}: {' '.join(sorted((t[5:] for t in kn), key=int))} | weights {w.round(2).tolist()}")
    if ref is not None: print("     better", " ".join(f"{s}/{t[5:]}" for s, t in ok if ok[s, t] and not ref[3][s, t]) or "-", "| worse", " ".join(f"{s}/{t[5:]}" for s, t in ok if not ok[s, t] and ref[3][s, t]) or "-")
def one(seed): return sum(total(cv5(RW, GR5, random.Random(seed))[3]).values())
if __name__ == "__main__":
    M, RW = raws_of(); G5 = groups(); GR5 = list(G5.values()); print("raw votes of", M); b = cv5([], []); line("votes", b); line("votes + raw", cv5(RW, []), b); line("votes + groups", cv5([], GR5), b); r = cv5(RW, GR5); line("votes + raw + groups", r, b); T = total(r[3]); tot = sum(T.values())
    with get_context("fork").Pool(8) as p: S = p.map(one, range(40))
    print("RULE", T, "both", tot, "| shuffled: highest five", sorted(S)[-5:], "|", sum(x >= tot for x in S), "of 40 reach it |", "PASSES" if len(M) == 3 and T["orig"] >= 108 and tot >= 224 and sum(x >= tot for x in S) <= 2 else "does not pass")
