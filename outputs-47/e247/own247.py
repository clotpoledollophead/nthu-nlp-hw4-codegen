"""E247, second question: tasks in the collection's own (short, original) wording = the labelled set "orig". Which vote is best there, one task left out at a time, and does it help to fit the weights only on this
wording? Columns: V88's (four votes, the 7B's plain completions, letters) and variants with the plain completions of Qwen3-8B and Qwen3.5-9B. Usage: own247.py. Written with Claude."""
import os, sys; sys.argv = sys.argv[:1]; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../e241")); sys.path.insert(0, os.getcwd())
from eval241 import *
LT = average([LET[m]["many_MS"] for m in ("7b", "q3", "q35")])
def table(plain, let=True, votes=(0, 1, 2, 3)):
    R = {}
    for s in C.OPT:
        for t, q in C.OPT[s].items():
            keys = [V.K(o) for o in q["options"]]; b = list(base(s, t).values()); cols = [[b[i].get(k, 0) ** 0.5 for k in keys] for i in votes]
            for ms in plain: D_ = [shares(RAWS[m][s].get(t, []), max(len(RAWS[m][s].get(t, [])), 1)) for m in ms]; cols.append([(sum(d.get(k, 0) for d in D_) / len(D_)) ** 0.5 for k in keys])
            if let: l = LT.get((s, t), {}); top = max(l.values(), default=0); cols.append([max(l.get(k, -99) - top, -5.0) for k in keys])
            R[s, t] = keys, np.array(cols).T, keys.index(C.RIGHT[s][t]) if C.RIGHT[s][t] in keys else None
    return R
KINDS = {"V88: plain 7B": ((("7b",),), True), "plain of the three, one column each": ((("7b",), ("q3",), ("q35",)), True), "plain of the three, mean": ((("7b", "q3", "q35"),), True), "plain 7B + Qwen3.5-9B, mean": ((("7b", "q35"),), True), "plain 7B, no letters": ((("7b",),), False), "three plain (mean), no letters": ((("7b", "q3", "q35"),), False), "no plain, letters": ((), True), "votes only": ((), False)}
def job(a):
    name, on = a; R = table(*KINDS[name]); lab = {k: v[1:] for k, v in R.items() if k[0] != "known" and v[2] is not None}; n = len(next(iter(lab.values()))[0][0]); pen = [1.0] * (n - KINDS[name][1]) + [0.05] * KINDS[name][1]; ok, loss = {}, {}
    fitset = lambda t: [v for k, v in lab.items() if k[1] != t and (on == "both" or k[0] == "orig")]
    for (s, t), (X, y) in lab.items():
        if s == "orig": v = fit2(fitset(t), pen)[0]; ok[t] = int(np.argmax(X @ v)) == y; loss[t] = nll(X, y, v)
    w = fit2(fitset(None), pen)[0]; kn = [t for (s, t), (_, X, y) in R.items() if s == "known" and y is not None and int(np.argmax(X @ w)) == y]; return name, on, ok, loss, w, kn
if __name__ == "__main__":
    b87 = {t: V.K(V.answer(E.M["orig"][t])) == E.R["orig"][t] for t in E.M["orig"]}; print("V87 on the labelled tasks in the original wording:", sum(b87.values()), "of", len(b87))
    with get_context("fork").Pool(10) as p: Z = p.map(job, [(k, o) for k in KINDS for o in ("orig", "both")], chunksize=1)
    ref = next(z for z in Z if z[0].startswith("V88") and z[1] == "both")[3]
    for name, on, ok, loss, w, kn in Z:
        full = {t: ok.get(t, b87[t] if t not in C.OPT["orig"] else False) for t in b87}; x = [loss[t] - ref[t] for t in loss]; up, dn = [t[5:] for t in full if full[t] and not b87[t]], [t[5:] for t in full if b87[t] and not full[t]]
        print(f"{name:38s} fitted on {on:4s}: {sum(full.values())} (+{len(up)} {' '.join(up)} | -{len(dn)} {' '.join(dn) or ''}) | loss {np.mean(x):+.3f} +- {np.std(x) / len(x) ** .5:.3f} | affected {len(kn)} | weights {w.round(2).tolist()}")
