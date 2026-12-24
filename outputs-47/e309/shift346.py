"""E346: how many of the disputed short test descriptions have another right result among the candidates? Weights learned on the labelled short descriptions (or the practice set), then the share of such tasks on the test by maximum likelihood without any label
(label shift, Saerens et al. 2002), with the profile likelihood as an uncertainty. Usage: shift346.py TAG_LABELLED [TAG_SHORT2]. Written with Claude."""
import math, os, sys
import numpy as np
A346 = sys.argv[1:]; sys.argv = ["x", *A346]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit309 import *
G = {}
for k, c in C["test"].items():
    if c["own"]: G.setdefault(k.split("|")[0], []).append(c)
lse = lambda e: float(np.logaddexp.reduce(e))
for source in SETS:
    for kinds in ("J P", "J P C", "J P EP", "J P C EP", "P EP"):
        ks = kinds.split()
        if any(all(signal(c, k) is None for c in SETS[source].values()) for k in ks): continue
        prior = np.array([0.0] + [0.0 if k[0] == "C" else 0.5 for k in ks]); D = [d for d in tasks(source, ks) if d[2] is not None]; w = fit(D, 1.0, prior)
        S = {"itself": [x for _, x, _ in D], "test": [np.array([feats(c, ks) for c in v]) for v in G.values()]}; P = {n: np.array([1 / (1 + math.exp(-max(-30, min(30, lse(x @ w))))) for x in X]) for n, X in S.items()}; p0 = P["itself"].mean(); line = []
        for n, p in P.items():
            q = np.linspace(.002, .6, 300); ll = np.array([np.log((1 - a) / (1 - p0) * (1 - p) + a / p0 * p).sum() for a in q]); i = ll.argmax(); inside = q[ll > ll[i] - 1.92]; line.append(f"{n} ({len(p)} tasks) {q[i]:.3f} [{inside.min():.3f} to {inside.max():.3f}]")
        print(f"weights from {source:6} {kinds:9} share of tasks with another right result: observed {np.mean([y > 0 for *_, y in D]):.3f}; estimated: " + ", ".join(line) + " | expected number on the test " + f"{q[i] * len(p):.1f}")
