"""E355, second version: which answers should the second final file change, if the better of the two files counts on the private part? As hedge355.py, but the weights of the evidence are not taken as known. For every draw of the weights from their posterior (Laplace approximation of the penalised fit) all probabilities
are computed again; so tasks that hang on the same kind of evidence win or lose together, and that makes a second file worth more. Greedy choice by the mean over the draws of E[max(0, right changes - wrong changes)] on the private part (every task is private with probability 2/3).
Also prints the value of given second files. No task numbers, no leaderboard scores, no reference results of the test. Usage: hedge2.py TAG_TEST FIRST.csv [OUT.csv] [second=OTHER.csv ...]   Env as hedge355.py, DRAWS (400), MOST (40). Written with Claude."""
import csv, json, math, os, sys
import numpy as np
A2 = sys.argv[1:]; OTHERS = [a[7:] for a in A2 if a.startswith("second=")]; A2 = [a for a in A2 if not a.startswith("second=")]; OTHERS = [os.path.abspath(p) for p in OTHERS]; OUT2 = os.path.abspath(A2[2]) if len(A2) > 2 else None; FIRST = os.path.abspath(A2[1])
sys.argv = ["x", A2[0], FIRST]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hedge355 as B
from hedge355 import *
M, PART = int(os.environ.get("DRAWS", 400)), 2 / 3; RNG = np.random.RandomState(0)
def posterior(D, pr):
    """Draws of the weights: normal distribution around the fitted weights with the inverse Hessian of the penalised log-likelihood."""
    w = fit(D, 1.0, pr); n = len(w); h = np.eye(n)
    for _, x, y in D:
        if y is None: continue
        z = np.vstack([np.zeros(n), x]); s = z @ w; p = np.exp(s - s.max()); p /= p.sum(); m = p @ z; h += (z * p[:, None]).T @ z - np.outer(m, m)
    return w, RNG.multivariate_normal(w, np.linalg.inv(h), M)
def draws(own):
    """{task: (results, array draws x results of the probability that each one is right)}"""
    ks = KS if own else ["sum"]; D = labelled_tasks("orig" if own else "style", own) + (labelled_tasks("short2", own) if own and "short2" in SETS else []); w, W = posterior(D, prior(ks) if own else np.array([0.0, 1.0])); k0 = sum(y is None for *_, y in D)
    G = groups(own); X = {t: features(cs, own) for t, cs in G.items()}; train = [x for _, x, y in D if y is not None]; out = {t: ([json.loads(cs[0]["old"])] + [json.loads(c["new"]) for c in cs], np.zeros((M, len(cs) + 1))) for t, cs in G.items()}; share = []
    for m in range(M):
        add, _, p1 = shift(train, list(X.values()), W[m]); none = RNG.beta(k0 + 1, len(D) - k0 + 1); share.append(p1)
        for t in G: out[t][1][m] = softmax(X[t], W[m], add) * (1 - none)
    print(f"{'short' if own else 'precise'}: {len(G)} disputed tasks; weights", " ".join(f"{k} {v:+.2f}±{s:.2f}" for k, v, s in zip(["const"] + ks, w, W.std(0))), f"| tasks with another right result: {np.mean(share):.2f} (10-90%: {np.quantile(share, .1):.2f}-{np.quantile(share, .9):.2f})")
    return out
def add_task(d, a, b):
    """Distribution (draws x values) of right minus wrong changes after one more changed task."""
    n = d * (1 - PART * (a + b))[:, None]; n[:, 1:] += d[:, :-1] * (PART * b)[:, None]; n[:, :-1] += d[:, 1:] * (PART * a)[:, None]; return n
N = 60; VAL = np.arange(-N, N + 1); start = lambda: np.eye(2 * N + 1)[N][None].repeat(M, 0)
gain = lambda d: float((d @ np.maximum(VAL, 0)).mean()); net = lambda d: float((d @ VAL).mean())
if __name__ == "__main__":
    T = {**draws(True), **draws(False)}; NOW_ = {t: V.K(NOW[t]) for t in T}; idx = {t: next((i for i, r in enumerate(res) if V.K(r) == NOW_[t]), None) for t, (res, _) in T.items()}; miss = [t for t in T if idx[t] is None]
    if miss: print("the first file's answer is not among the candidates:", miss)
    T = {t: v for t, v in T.items() if idx[t] is not None}
    def value_of(changes):
        d = start()
        for t, i in changes: d = add_task(d, T[t][1][:, idx[t]], T[t][1][:, i])
        return d
    for p in OTHERS:
        other = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(p))}; ch = [(t, next((i for i, r in enumerate(T[t][0]) if V.K(r) == V.K(other[t])), None)) for t in T if V.K(other[t]) != NOW_[t]]; unknown = [t for t, i in ch if i is None]; ch = [(t, i) for t, i in ch if i is not None]; d = value_of(ch)
        print(f"second file {os.path.basename(p)}: {len(ch)} other answers{f' (+ {len(unknown)} not among the candidates: {unknown})' if unknown else ''}; expected gain {gain(d):.3f} private tasks, alone {net(d):+.2f}")
    chosen, best, d = [], 0.0, start()
    while len(chosen) < int(os.environ.get("MOST", 40)):
        top = max(((gain(n := add_task(d, P_[:, idx[t]], P_[:, i])), t, i) for t, (res, P_) in T.items() if t not in {x for x, _ in chosen} for i in sorted((j for j in range(len(res)) if j != idx[t]), key=lambda j: -P_[:, j].mean())[:1]), key=lambda x: x[0])
        if top[0] <= best + 1e-3: break
        best, t, i = top; chosen.append((t, i)); d = add_task(d, T[t][1][:, idx[t]], T[t][1][:, i])
        print(f"{len(chosen):2} {t:10} answer {T[t][1][:, idx[t]].mean():.2f} other {T[t][1][:, i].mean():.2f} -> expected gain {best:.3f}")
    print(f"{len(chosen)} answers differ; expected gain {best:.2f} private tasks ({best / 400:.4f}); the second file alone {net(d):+.2f}")
    if OUT2:
        new = {t: T[t][0][i] for t, i in chosen}
        with open(OUT2, "w", newline="") as f: z = csv.DictWriter(f, fieldnames=rows[0].keys()); z.writeheader(); z.writerows({**r, "outputs": json.dumps(new[r["task_id"]])} if r["task_id"] in new else r for r in rows)
        print("wrote", OUT2)
