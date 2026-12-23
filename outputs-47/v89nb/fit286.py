"""E286: weights of the evidence for the short descriptions, calibrated on the labelled train/dev tasks. P(other result right) = sigmoid(b + sum of w_k * l_k), l_k = the limited log-odds of the comparison (J), the plain
completions (P), the thinking comparison (T) and the votes of step 5 (C), 0 if not asked. Penalty: pulls w to 1 and b to 0, strength 1 (not searched). Leave one task out; the most probable rival replaces the answer at odds of at least
3 : 1. The rule was written down before the complete evidence was there. Usage: fit286.py [orig]. Written with Claude."""
import json, math, sys; M = (sys.argv[1:] or ["orig"])[0]; sys.argv = ["x"]; from score89 import *
import numpy as np
KS = ["J", "P", "T", "C"]; x_of = lambda c, ks: np.array([1.0] + [lo(s) if (s := signal(c, k)) is not None else 0.0 for k in ks])
def fit(rows, ks):
    """Newton's method for the penalised logistic regression."""
    X, y = np.array([x for x, _ in rows]), np.array([v for _, v in rows], float); w0 = np.array([0.0] + [1.0] * len(ks)); w = w0.copy()
    loss = lambda w: np.logaddexp(0, X @ w).sum() - y @ (X @ w) + ((w - w0) ** 2).sum() / 2
    for _ in range(200):
        p = 1 / (1 + np.exp(-np.clip(X @ w, -500, 500))); gr = X.T @ (p - y) + (w - w0); He = (X * (p * (1 - p))[:, None]).T @ X + np.eye(len(w)); d, step = np.linalg.solve(He, gr), 1.0
        while loss(w - step * d) > loss(w) and step > 1e-6: step /= 2
        w = w - step * d
        if abs(gr).max() < 1e-7: break
    assert abs(gr).max() < 1e-4, gr; return w
def rows_of(m, ks):
    D, R = L[m], []
    for k, c in C[m].items():
        t = k.split("|")[0]; r = V.K(D[t]["ref"]); a, b = c["old"] == r, c["new"] == r
        R.append((t, x_of(c, ks), 1 if b else 0 if a else None, c))
    return R
def run(m, ks, lim=math.log(3)):
    D, R = L[m], rows_of(m, ks); ok = {t for t, x in D.items() if V.K(x["answer"]) == V.K(x["ref"])}; now = set(ok); W = {}
    for t in D:
        mine = [(x, c) for u, x, y, c in R if u == t]
        if not mine: continue
        W[t] = fit([(x, y) for u, x, y, c in R if u != t and y is not None], ks); s, c = max(((float(x @ W[t]), c) for x, c in mine), key=lambda z: z[0])
        if s >= lim: now.discard(t); now |= {t} if c["new"] == V.K(D[t]["ref"]) else set()
    return ok, now, fit([(x, y) for u, x, y, c in R if y is not None], ks), sum(y is not None for *_, y, c in R)
if __name__ == "__main__":
    a, e = labelled(M, ["J", "P", "T"]); print(f"{M}: equal weights J + P + T: {len(a)} -> {len(e)} (+ {short(e - a)} | - {short(a - e)}), without the rule tasks {len(a - BE)} -> {len(e - BE)}")
    for ks in (KS, ["J", "P", "T"], ["P", "T"], ["P"], ["J", "P", "C"]):
        a, b, w, n = run(M, ks); print(f"calibrated {' + '.join(ks):14} (leave one task out, {n} comparisons): {len(a)} -> {len(b)} (+ {short(b - a)} | - {short(a - b)}), without the rule tasks {len(a - BE)} -> {len(b - BE)} | weights " + " ".join(f"{k} {v:.2f}" for k, v in zip(["b"] + ks, w)))
