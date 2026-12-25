"""E398 c, continued: is the gain of the contrast (Coder-7B's plain programs minus those of the other two models) larger than chance? Bootstrap over tasks of the difference in separation, alone and with the quick comparison. Written with Claude."""
import os, sys; H8 = os.path.dirname(os.path.abspath(__file__)); __file__ = f"{H8}/memory398.py"; src = open(__file__).read().split('clip = lambda')[0]; import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "memory398", "exec"), globals())
import numpy as np; clip = lambda x: max(-1, min(1, x)); rng = np.random.default_rng(398)
def fast(y, s): p, q = s[y], s[~y]; d = p[:, None] - q[None]; return ((d > 1e-9) + .5 * (abs(d) <= 1e-9)).mean()
F = {"P six": lambda r: r[4], "P own": lambda r: r[5]}
for M in (("short2",), ("orig",), ("short2", "orig")):
    Z = [r for r in X if r[0] in M]; ts = sorted({(r[0], r[1]) for r in Z}); ix = {t: [i for i, r in enumerate(Z) if (r[0], r[1]) == t] for t in ts}; y = np.array([r[2] for r in Z])
    for n, g in F.items():
        for w in (.25, .5, .75):
            a0 = np.array([g(r) for r in Z]); a1 = np.array([g(r) - w * (r[6] + r[7]) / 2 for r in Z]); b0 = np.array([SAME * lo(r[3]) + lo(g(r)) for r in Z]); b1 = np.array([SAME * lo(r[3]) + lo(clip(g(r) - w * (r[6] + r[7]) / 2)) for r in Z]); D1, D2 = [], []
            for _ in range(600):
                i = np.concatenate([ix[ts[j]] for j in rng.integers(0, len(ts), len(ts))]); yy = y[i]
                if yy.any() and not yy.all(): D1.append(fast(yy, a1[i]) - fast(yy, a0[i])); D2.append(fast(yy, b1[i]) - fast(yy, b0[i]))
            print(f"{'+'.join(M):12} {n} w {w:.2f}: alone {fast(y, a0):.3f} -> {fast(y, a1):.3f} ({np.mean(D1):+.3f} +- {np.std(D1):.3f}) | with J {fast(y, b0):.3f} -> {fast(y, b1):.3f} ({np.mean(D2):+.3f} +- {np.std(D2):.3f}, better in {np.mean(np.array(D2) > 0):.0%})")
