"""Posterior for the uncertain tasks from the known public scores of the uploaded versions (no new upload): is the task probably in the private part, and which
answer is right? Priors are my own judgement from the wording; every other task: V80 95.5%. Gibbs sampling over (private / public, right answer). Written with Claude."""
import sys, numpy as np
sys.path.insert(0, "v47")
import past83 as P
V = [v for v in P.SC if v != "v80"]; D, n = P.D, P.n; T = [t for t in D["v80"] if len({D[v].get(t) for v in P.SC}) > 1]
# probability that V80's answer is right, and that no version's answer is right
PR = {"22": (.45, .02), "411": (.5, .02), "159": (.62, .36), "387": (.6, .05), "613": (.55, .15), "819": (.5, .2), "857": (.7, .18), "544": (.5, .3), "696": (.55, .25), "865": (.6, .1), "534": (.6, .12), "104": (.7, .05), "218": (.7, .05), "490": (.7, .1), "951": (.8, .05), "26": (.9, .03), "206": (.8, .03), "906": (.75, .02), "128": (.85, .02), "475": (.7, .05), "106": (.85, .03)}
if len(sys.argv) > 2: PR["206"] = (1 - float(sys.argv[2]) - .03, .03); PR["819"] = (.5, .5 - float(sys.argv[3]))  # other priors for the two answers that differ between V31 and V33
NOT = {"159": ["Invalid", "Autumn\", \"Autumn"], "534": ["null"]}  # answers of old versions that are certainly wrong
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0); B = 1.5; M = 1200; SW = 520; BURN = 120
target = np.array([n[v] - n["v80"] for v in V]); C, W, G = [], [], []
for t in T:
    a = D["v80"][t]; gs = [a] + sorted({D[v][t] for v in V} - {a}); p, no = PR.get(t[5:], (.955, .015)); bad = [any(x in g for x in NOT.get(t[5:], [])) for g in gs[1:]]; k = max(1, bad.count(False)); q = [p] + [1e-6 if b else (1 - p - no) / k for b in bad]
    c = [np.zeros(len(V))] + [np.array([(D[v][t] == g) - (a == g) for v in V], float) for g in gs]  # state 0: private, or public and no version right
    C.append(np.stack(c)); W.append(np.log([2 / 3 + no / 3] + [x / 3 for x in q])); G.append(gs)
Z = np.zeros((len(T), M), int); r = np.tile(-target.astype(float), (M, 1)); cnt = [np.zeros(len(w)) for w in W]; ok = 0
for s in range(SW):
    for i in range(len(T)):
        rw = r - C[i][Z[i]]; e = W[i][None] - B * ((rw[:, None] + C[i][None]) ** 2).sum(2); e = e - e.max(1, keepdims=True); p = np.exp(e); p /= p.sum(1, keepdims=True)
        z = (p.cumsum(1) < rng.random((M, 1))).sum(1).clip(0, len(W[i]) - 1); Z[i] = z; r = rw + C[i][z]
    if s >= BURN:
        good = (np.abs(r) < .5).all(1); ok += good.sum()
        for i in range(len(T)): cnt[i] += np.bincount(Z[i][good], minlength=len(W[i]))
print(len(T), "tasks differ between uploads; exact samples", ok, "of", M * (SW - BURN))
for q in PR:
    t = "MBPP/" + q
    if t not in T: print(q, "same in every upload: no information"); continue
    i = T.index(t); x = cnt[i] / cnt[i].sum(); p, no = PR[q]; pri = 2 / 3 / (2 / 3 + no / 3) * x[0]  # share of state 0 that is private
    right = pri * p + x[1]; alt = [pri * np.exp(W[i][j + 2]) * 3 + y for j, y in enumerate(x[2:])]
    print(f"{q}: private {pri:.2f} | V80 right {right:.2f} (before {p:.2f}) | public: V80 right {x[1]:.2f}, another right {x[2:].sum():.2f} | " + "; ".join(f"{a:.2f} {g[:50]}" for a, g in zip(alt, G[i][1:])))
rest = sorted(((cnt[i][2:].sum() / cnt[i].sum(), t[5:], j) for i, t in enumerate(T) if t[5:] not in PR for j in [int(np.argmax(cnt[i][2:]))]), reverse=True)
print("other tasks most likely wrong in V80 and public:", [(q, round(float(x), 3)) for x, q, _ in rest[:12]])
