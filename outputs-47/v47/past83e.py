"""Pools the runs of past83d.py: tasks where V80 is probably wrong in the public part, and what the uncertain tasks look like. Written with Claude."""
import glob, json, sys, numpy as np
sys.path.insert(0, "v47")
from past83d import PR, D
R = [json.load(open(p)) for p in sorted(glob.glob("v83/past_[0-9].json"))]; T, G, W = R[0]["tasks"], R[0]["G"], R[0]["W"]; print("exact samples", [r["good"] for r in R]); X = []
for i, t in enumerate(T):
    f = [np.array(r["cnt"][i]) / max(1, r["good"]) for r in R]; x = np.average(f, axis=0, weights=[r["good"] for r in R]); q = np.exp(np.array(W[i][1:])) * 3; no = max(0, 1 - q.sum()); priv = 2 / 3 / (2 / 3 + no / 3) * x[0]
    right = priv * q + x[1:]; X.append((x[2:].sum(), t[5:], priv, q[0], right[0], x[1], [(round(float(a), 2), g[:70]) for a, g in sorted(zip(right[1:], G[i][1:]), reverse=True)[:2]], [round(float(y[2:].sum()), 2) for y in f]))
print("task: P(V80 wrong, public, right answer seen before) [per run] | private | V80 right before -> after | other answers"); X.sort(reverse=True)
for w, t, priv, p0, p1, pu, alt, runs in X[:14]: print(f"{t}: {w:.2f} {runs} | private {priv:.2f} | {p0:.2f} -> {p1:.2f} | {alt}")
print("--- the uncertain tasks")
for w, t, priv, p0, p1, pu, alt, runs in X:
    if t in PR: print(f"{t}: private {priv:.2f} | V80 right {p0:.2f} -> {p1:.2f} (public and right {pu:.2f}) | {alt}")
