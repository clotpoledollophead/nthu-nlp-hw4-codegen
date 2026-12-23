"""E222: a vote whose weights are learned from the homework's labelled train/dev tasks (both wordings of the same 128 tasks) instead of being set by hand. Every different result of a task is a
candidate; its features are the shares of each model's programs (and of other signals: second look, choices, verdicts) that support it; a conditional logit gives the weights. Scored by leaving
out one task (both wordings) at a time. Nothing here looks at a description or at a test task's answer. Usage: learn222.py [signal ...]. Written with Claude."""
import json, sys
sys.path.insert(0, "../e221"); sys.path.insert(0, "../e216")
import numpy as np
import eval221 as E
from collections import Counter
V = E.V; SETS = ("orig", "style")
def shares(L, n):
    c = Counter(V.K(o) for o in L if o and not V.none(o)); return {k: v / n for k, v in c.items()}
def numeric(k): return all(V.struct(v) is not None for v in json.loads(k))
def signals(which, t, names):
    m = E.M[which][t]; new = E.N[which].get(t, {}); S = {"c7": shares(m["c7"], max(len(m["c7"]), 1)), "q3": shares(m["q3"], 4), "q3first": shares(m["q3first"], 4), "q35": shares(m["q35"], 4)}
    for x in names: S[x] = shares(new.get(x[2:], []), 4)  # es... = second look: q3 or q35
    return S
def table(which, names, inter=True):
    """Per task: candidate keys and the feature matrix."""
    T = {}
    for t in E.M[which]:
        S = signals(which, t, names); keys = sorted({k for s in S.values() for k in s})
        if not keys: continue
        X = np.array([[s.get(k, 0.0) for s in S.values()] for k in keys]); f = np.array([numeric(k) for k in keys], float)[:, None]
        T[t] = keys, np.hstack([X, X * f]) if inter else X
    return T
def fit(data, l2):
    """data: list of (X, index of the right candidate). Newton's method for the conditional logit."""
    d = data[0][0].shape[1]; w = np.zeros(d)
    for _ in range(30):
        G, H = -l2 * w, -l2 * np.eye(d)
        for X, y in data:
            p = np.exp((s := X @ w) - s.max()); p /= p.sum(); mu = p @ X; G = G + X[y] - mu; H = H - (X.T * p) @ X + np.outer(mu, mu)
        step = np.linalg.solve(H, G); w = w - step
        if np.abs(step).max() < 1e-7: break
    return w
def cv(tabs, l2):
    """Leave one task out, in both wordings."""
    ids = sorted({t for T in tabs.values() for t in T}); right = {w: set() for w in tabs}
    data = {(w, t): (T[t][1], T[t][0].index(E.R[w][t])) for w, T in tabs.items() for t in T if E.R[w][t] in T[t][0] and len(T[t][0]) > 1}
    for t in ids:
        w = fit([d for (_, u), d in data.items() if u != t], l2)
        for s, T in tabs.items():
            if t in T and T[t][0][int(np.argmax(T[t][1] @ w))] == E.R[s][t]: right[s].add(t)
    return right
if __name__ == "__main__":
    base = {w: {t for t in E.M[w] if V.K(V.answer(E.M[w][t])) == E.R[w][t]} for w in SETS}; print("vote now:", {w: len(base[w]) for w in SETS}, sum(map(len, base.values())))
    names = sys.argv[1:]
    for inter in (False, True):
        tabs = {w: table(w, names, inter) for w in SETS}
        for l2 in (0.1, 0.3, 1.0, 3.0):
            r = cv(tabs, l2); print(f"signals {['c7', 'q3', 'q3first', 'q35'] + names}{' + numeric' if inter else ''}, l2 {l2}: " + " | ".join(f"{w} {len(r[w])} (+{len(r[w] - base[w])} -{len(base[w] - r[w])})" for w in SETS), "| both", sum(map(len, r.values())))
