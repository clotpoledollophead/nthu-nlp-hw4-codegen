"""E309: weights for the kinds of evidence on short descriptions, learned instead of set by hand. For every disputed task the results of the programs compete (conditional logit): the answer of step 6 has score 0, every other result
the score w0 + w1 * vote + w2 * comparison + w3 * plain completions + ...; P(result is right) = softmax. Fitted by maximum likelihood with a small L2 penalty on the labelled short tasks and/or the practice set (E308), always judged on
tasks that were left out (10 folds, 20 shuffles). The answer changes when another result has the highest probability and at least LIM. No task numbers, no text of the tasks. Usage: fit309.py TAG_LAB [TAG_SHORT2]. Written with Claude."""
import json, math, os, re, sys
import numpy as np
A = sys.argv[1:]; os.environ["TAG"] = A[0]; sys.argv = ["x"]; H9 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{H9}/../v89nb")
import score89 as Q; from score89 import *
SETS = {"orig": C["orig"]}
if len(A) > 1 and os.path.exists(f"{H9}/../v89nb/cache/comp_short2{A[1]}.json"): SETS["short2"] = json.load(open(f"{H9}/../v89nb/cache/comp_short2{A[1]}.json"))
if "short2" in SETS and not os.environ.get("ALL"): KEEP = set(json.load(open(f"{H9}/../e308/{os.environ.get('KEPT308', 'kept308.json')}"))); SETS["short2"] = {k: c for k, c in SETS["short2"].items() if k.split("|")[0] in KEEP}  # really shortened sentences only
flat = lambda v: re.sub(r"[^a-z0-9]", "", json.dumps(v, ensure_ascii=False).lower().replace(".0", ""))
def form(c):
    """1.0 if both results hold the same letters and digits for every call (other brackets, case, spaces, type or order), 0.0 if the values differ."""
    if "form" not in c: x, y = json.loads(c["new"]), json.loads(c["old"]); c["form"] = float(len(x) == len(y) and all(sorted(flat(a)) == sorted(flat(b)) for a, b in zip(x, y)))
    return c["form"]
def feats(c, kinds):
    f = [1.0]
    for k in kinds:
        if k in "fgc": s = {"f": signal(c, "P"), "g": signal(c, "J"), "c": 0}[k]; f.append(form(c) if k == "c" else 0.0 if s is None else lo(s) * form(c)); continue  # f, g: P and J once more, only where nothing but the form differs; c: constant for these
        s = signal(c, k)
        if k in ("C", "C7", "C3", "C35"): f.append(3 * (s or 0.0))  # share of the votes, -1 to 1
        elif k == "t": f.append(0.0 if signal(c, "T") is None else 1.0)
        else: f.append(0.0 if s is None else lo(s))
    return f
def tasks(m, kinds):
    """[(task, features of the other results, index of the right result: 0 = answer of step 6, i + 1 = i-th other result, None = no right one)]"""
    G = {}
    for k, c in SETS[m].items(): G.setdefault(k.split("|")[0], []).append(c)
    out = []
    for t, cs in G.items():
        r = V.K(L[m][t]["ref"]); right = [i + 1 for i, c in enumerate(cs) if V.K(json.loads(c["new"])) == r]; right = [0] if V.K(json.loads(cs[0]["old"])) == r else right
        out.append((t, np.array([feats(c, kinds) for c in cs]), right[0] if right else None))
    return out
def fit(data, l2, prior):
    """Newton's method on the penalised log-likelihood (convex, a handful of weights)."""
    use = [(x, y) for _, x, y in data if y is not None]; w = np.array(prior, float); n = len(w)
    for step in range(60):
        g, h = l2 * (w - prior), l2 * np.eye(n)
        for x, y in use:
            z = np.vstack([np.zeros(n), x]); s = z @ w; p = np.exp(s - s.max()); p /= p.sum(); m = p @ z; g += m - z[y]; h += (z * p[:, None]).T @ z - np.outer(m, m)
        d = np.linalg.solve(h, g); w -= d * min(1.0, 2.0 / (np.abs(d).max() + 1e-12))
        if np.abs(d).max() < 1e-6: break
    return w
def decide(x, w, lim):
    s = np.concatenate([[0.0], x @ w]); s -= s.max(); p = np.exp(s); p /= p.sum(); i = int(p.argmax()); return i if i and p[i] >= lim else 0
def cross(m, kinds, l2, prior, lims, rounds=20, extra=()):
    D = tasks(m, kinds); R = {l: [0, 0, 0] for l in lims}; W = []
    for r in range(rounds):
        o = np.random.RandomState(r).permutation(len(D))
        for f in range(10):
            test = set(o[f::10]); w = fit([d for i, d in enumerate(D) if i not in test] + list(extra), l2, prior); W.append(w)
            for i in test:
                t, x, y = D[i]
                for l in lims:
                    a = decide(x, w, l)
                    if a: R[l][0 if y == a else 1 if y == 0 else 2] += 1 / rounds
    return R, np.mean(W, 0)
if __name__ == "__main__":
    for m in SETS:
        D = tasks(m, "J"); print(f"{m}: {len(D)} disputed tasks, step 6 right {sum(y == 0 for *_, y in D)}, another result right {sum(bool(y) for *_, y in D)}, none right {sum(y is None for *_, y in D)}")
        have = [k for k in "JPCTH" if any(signal(c, k) is not None for c in SETS[m].values())]
        for kinds in ["J", "P", "JP", "JPC", "JPT", "JPCT", "JPf", "JPfg", "JPTfg", "JPcfg"] + ["JPH", "JPCH", "JPCTH", "H"] * ("H" in have):
            prior = np.array([0.0] + [0.0 if k in "Cfgc" else 0.5 for k in kinds])
            for l2 in (1.0,):
                R, w = cross(m, kinds, l2, prior, (0.5, 0.65, 0.75, 0.9)); print(f"  {kinds:6} " + " | ".join(f"P>={l}: +{a:.1f} -{b:.1f} (={c:.1f})" for l, (a, b, c) in R.items()) + " | weights " + " ".join(f"{x:+.2f}" for x in w))
