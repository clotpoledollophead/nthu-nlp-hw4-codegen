"""E309, second part: use the learned weights on another set in which step 6 is wrong less often. The share of tasks on which step 6 is right (prior) is estimated on the new set itself without labels, by EM (Saerens et al. 2002):
posterior odds of every task are multiplied by the ratio of the new and the old prior until the prior equals the mean posterior. Usage: shift309.py TAG_LAB TAG_SHORT2 [KINDS ...]: trains on the practice set -> labelled short tasks,
labelled -> practice set, both together -> the 256 short test descriptions. Written with Claude."""
import json, os, sys
import numpy as np
A = sys.argv[1:]; KINDS = [a for a in A[2:]] or ["JP", "JPC", "JPT", "JPCT", "JPCH", "JPCTH"]; sys.argv = ["x", *A[:2]]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit309 import *
import fit309 as F9
def features(cs, kinds): return np.array([feats(c, kinds) for c in cs])
def posterior(x, w): s = np.concatenate([[0.0], x @ w]); s -= s.max(); p = np.exp(s); return p / p.sum()
def em(X, w, before, rounds=200):
    """Posteriors of the tasks X (features) after the prior of "step 6 is right" has been fitted to this set; before: its share in the training tasks."""
    P = [posterior(x, w) for x in X]; now = before
    for r in range(rounds):
        Q = []
        for p in P: q = p * np.array([now / before] + [(1 - now) / (1 - before)] * (len(p) - 1)); Q.append(q / q.sum())
        new = float(np.mean([q[0] for q in Q]))
        if abs(new - now) < 1e-7: break
        now = new
    return Q, now
def groups(D):
    G = {}
    for k, c in D.items(): G.setdefault(k.split("|")[0], []).append(c)
    return G
def report(Q, D, lims=(0.5, 0.65, 0.75, 0.9)):
    out = []
    for l in lims:
        n = [0, 0, 0]
        for q, (t, x, y) in zip(Q, D):
            i = int(q.argmax()); n[0 if y == i else 1 if y == 0 else 2] += bool(i and q[i] >= l)
        out.append(f"P>={l}: +{n[0]} -{n[1]} (={n[2]})")
    return " | ".join(out)
if __name__ == "__main__":
    TEST = {k: c for k, c in json.load(open(f"{H9}/../v89nb/cache/comp_test{A[0]}.json")).items() if c["own"]}; G = groups(TEST); names = list(G)
    for kinds in KINDS:
        if "H" in kinds and not any(signal(c, "H") is not None for S in SETS.values() for c in S.values()): continue
        prior = np.array([0.0] + [0.0 if k in "Cfgc" else 0.5 for k in kinds]); D = {m: tasks(m, kinds) for m in SETS}; share = lambda d: np.mean([y == 0 for *_, y in d if y is not None]); print(f"== {kinds}")
        for a, b in (("short2", "orig"), ("orig", "short2")):
            if a not in D or b not in D: continue
            w = fit(D[a], 1.0, prior); X = [x for _, x, _ in D[b]]; Q, pi = em(X, w, share(D[a])); print(f"  {a} -> {b}: step 6 right {share(D[a]):.2f} -> estimated {pi:.2f} (true {share(D[b]):.2f}) | without EM {report([posterior(x, w) for x in X], D[b])} | with EM {report(Q, D[b])}")
        both = [d for m in D for d in D[m]]; w = fit(both, 1.0, prior); X = [features(G[t], kinds) for t in names]; Q, pi = em(X, w, share(both)); P = [posterior(x, w) for x in X]
        for name, R in (("without EM", P), ("with EM", Q)): print(f"  test, {name}: " + " | ".join(f"P>={l}: {' '.join(t[5:] for t, q in zip(names, R) if q.argmax() and q.max() >= l) or '-'}" for l in (0.5, 0.65, 0.75, 0.9)))
        print(f"  estimated share of the {len(names)} disputed short test tasks with a right answer of step 6: {pi:.2f} (training {share(both):.2f}); expected errors left {sum(1 - q.max() for q in Q):.1f}")
