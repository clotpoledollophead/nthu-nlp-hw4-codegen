"""E400: how often would verdicts without any information pass the rule? The earlier verdicts are replaced by random numbers (uniform, or +-1) 400 times; gain of the best of the four candidate means (J and EP, with and without the verdict at 0). Written with Claude."""
import os, sys; HN = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["eval400.py", sys.argv[1]]; __file__ = f"{HN}/eval400.py"; exec(compile(open(__file__).read().split("rng = np.random")[0], "eval400", "exec"), globals())
rng = np.random.default_rng(4); y = np.array([r[2] for r in X4]); s = np.array([r[0] == "short2" for r in X4]); E = {k: np.array([r[3][k]["end"] for r in X4]) for k in ("J", "EP")}; base = {k: fast(y, E[k]) for k in E}
for kind in ("uniform", "+-1"):
    G = []
    for _ in range(400):
        best = -1
        for k in E:
            draw = (lambda n: rng.uniform(-1, 1, (len(y), n)).mean(1)) if kind == "uniform" else (lambda n: rng.choice([-1., 1.], (len(y), n)).mean(1)); a, b, z = draw(4), draw(4), draw(2)
            for v in ((a + b + E[k]) / 3, (z + a + b + E[k]) / 4):
                g = fast(y, v) - base[k]
                if min(fast(y[s], v[s]) - fast(y[s], E[k][s]), fast(y[~s], v[~s]) - fast(y[~s], E[k][~s])) >= -.01: best = max(best, g)
        G.append(best)
    G = np.array(G); print(f"{kind:8} best gain of the four: 50% {np.median(G):+.3f}, 90% {np.quantile(G, .9):+.3f}, 95% {np.quantile(G, .95):+.3f}, 99% {np.quantile(G, .99):+.3f} | passes +0.02: {(G >= .02).mean():.3f}, +0.03: {(G >= .03).mean():.3f}, +0.04: {(G >= .04).mean():.3f}, +0.05: {(G >= .05).mean():.3f}")
