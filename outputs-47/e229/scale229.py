"""E229: on which scale do the signals add up? Fits votes + one signal by maximum likelihood (almost no penalty on the signal) on the labelled tasks and reports the weight per nat with its standard
error, the likelihood gain, the loss of the task left out, and what the same weights do on the affected tasks (never used for fitting). Usage: scale229.py [models]. Written with Claude."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("OMP_NUM_THREADS", "1"); sys.path.insert(0, "../e222")
import eval229 as C
from signals222 import *
def raw(model):
    """rev in nats (mean over the option's programs), let as log of the mean probability over the orders of one prompt."""
    let, rv = {}, {}
    for r in map(json.loads, open(C.H / f"probe_{model}.jsonl")):
        p = r["id"].split("|")
        if p[0] == "let":
            _, kind, s, t, k = p; q = C.OPT[s][t]; o = q["orders"][int(k)]; ok = {c: v for c, v in r["p"].items() if "ABCDEF".index(c) < len(o)}; tot = sum(ok.values()) or 1; d = let.setdefault(kind, {}).setdefault((s, t), Counter())
            for c, v in ok.items(): d[V.K(q["options"][o["ABCDEF".index(c)]])] += v / tot / len(q["orders"])
        else: _, s, t, i, j = p; rv.setdefault((s, t), {}).setdefault(V.K(C.OPT[s][t]["options"][int(i)]), []).append(r["lp"])
    S = {"rev": {x: {k: float(np.mean(v)) for k, v in d.items()} for x, d in rv.items()}}
    for k in let: S["let " + k] = {x: {a: float(np.log(max(v, 1e-3))) for a, v in d.items()} for x, d in let[k].items()}
    al = {x: Counter() for x in let["kb"]}
    for k in let:
        for x, d in let[k].items():
            for a, v in d.items(): al[x][a] += v / len(let)
    S["let all"] = {x: {a: float(np.log(max(v, 1e-3))) for a, v in d.items()} for x, d in al.items()}; return S
def pool(s): return E.M["affected" if s == "known" else s]
def base(s, t):
    m = pool(s)[t]; return {"c7": shares(m["c7"], max(len(m["c7"]), 1)), "q3": shares(m["q3"], 4), "q3first": shares(m["q3first"], 4), "q35": shares(m["q35"], 4)}
def rows(sigs, clip, log):
    """All disputed tasks: options, features (votes + signals, a signal is measured from its best option and cut off at -clip)."""
    R = {}
    for s in C.OPT:
        for t, q in C.OPT[s].items():
            keys = [V.K(o) for o in q["options"]]; b = base(s, t); F = [[np.log((x.get(k, 0) * 4 + 0.25) / 4.5) if log else x.get(k, 0) for x in b.values()] for k in keys]
            for sg in sigs: d = sg.get((s, t), {}); top = max(d.values(), default=0); [f.append(max(d.get(k, -99) - top, -clip)) for f, k in zip(F, keys)]
            R[s, t] = keys, np.array(F), keys.index(C.RIGHT[s][t]) if C.RIGHT[s][t] in keys else None
    return R
def fit2(data, pen):
    d = data[0][0].shape[1]; w = np.zeros(d); P = np.diag(pen)
    for _ in range(50):
        G, Hs = -P @ w, -P.copy()
        for X, y in data: z = X @ w; p = np.exp(z - z.max()); p /= p.sum(); mu = p @ X; G = G + X[y] - mu; Hs = Hs - (X.T * p) @ X + np.outer(mu, mu)
        st = np.linalg.solve(Hs, G); w = w - st
        if np.abs(st).max() < 1e-8: break
    return w, np.linalg.inv(-Hs)
nll = lambda X, y, w: float(np.log(np.exp((X @ w) - (X @ w).max()).sum()) - (X @ w)[y] + (X @ w).max())
def test(sigs, clip=5.0, log=False, l2=1.0, small=0.05):
    R = rows(sigs, clip, log); lab = {k: (X, y) for k, (_, X, y) in R.items() if k[0] != "known" and y is not None}; pen = [l2] * 4 + [small] * len(sigs); w, cov = fit2(list(lab.values()), pen); loss, ok = {}, {}
    for t in {t for _, t in lab}:
        v, _ = fit2([d for k, d in lab.items() if k[1] != t], pen)
        for s in SETS:
            if (s, t) in lab: loss[s, t] = nll(*lab[s, t], v); ok[s, t] = int(np.argmax(lab[s, t][0] @ v)) == lab[s, t][1]
    kn = [t for (s, t), (_, X, y) in R.items() if s == "known" and y is not None and int(np.argmax(X @ w)) == y]; return w, np.sqrt(np.diag(cov)), loss, ok, kn
def show(name, r, ref=None):
    w, se, loss, ok, kn = r; d = "" if ref is None else (lambda x: f" | difference {np.mean(x):+.3f} +- {np.std(x) / len(x) ** .5:.3f}")([loss[k] - ref[2][k] for k in loss]); n = len(w) - 4
    print(f"{name:34s} loss {np.mean(list(loss.values())):.3f}{d} | right orig {sum(v for k, v in ok.items() if k[0] == 'orig')} style {sum(v for k, v in ok.items() if k[0] == 'style')} | affected {len(kn)} of 21 | votes {np.round(w[:4], 1).tolist()} signal " + " ".join(f"{a:.2f}+-{b:.2f}" for a, b in zip(w[4:], se[4:])), flush=True)
if __name__ == "__main__":
    print(f"{sum(1 for (s, t), r in rows([], 5, False).items() if s != 'known' and r[2] is not None)} labelled tasks with a right option"); b = test([]); show("votes, shares", b); show("votes, log shares", test([], log=True), b)
    for m in sys.argv[1:] or ["q35"]:
        S = raw(m)
        for n in S: show(f"{m} {n}", test([S[n]]), b)
        show(f"{m} rev + let all", test([S["rev"], S["let all"]]), b); show(f"{m} rev + let K", test([S["rev"], S["let K"]]), b)
        for c in (2.0, 10.0): show(f"{m} rev + let all, clip {c:.0f}", test([S["rev"], S["let all"]], clip=c), b)
