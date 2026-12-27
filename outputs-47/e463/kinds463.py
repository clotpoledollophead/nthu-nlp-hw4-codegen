"""E463: are programs with one kind of unusual layout right more often than the other programs of the same task?  Known tasks.  Usage: kinds463.py.  Generative AI usage: written with help from Claude."""
import contextlib, io, sys, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x"]; sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import eval463 as Q
for name, sel in (("indentation (i)", "i"), ("commas (c)", "c"), ("operators (o)", "o"), ("blanks (s)", "s"), ("semicolon", ";"), ("i, c, o, s or ;", "icos;"), ("brackets only (p)", "p")):
    A, B, n, best, k_ = [], [], 0, [0, 0], 0
    for k, v in Q.RUN.items():
        m, t = k.split("|")
        if (m, t) not in Q.ALL: continue
        ref = Q.V.K(Q.L[m][t]["ref"]); odd = [r == ref for r, form, u, b in v if r and u and (set(u) == {"p"} if sel == "p" else any(c in sel for c in u))]; rest = [r == ref for r, form, u, b in v if r and u == ""]
        if not odd or not rest: continue
        A.append(np.mean(odd)); B.append(np.mean(rest)); n += len(odd)
    d = np.array(A) - np.array(B); print(f"{name:22} tasks {len(A):3}, programs {n:4} | right: odd {np.mean(A):.3f}, other programs of the same tasks {np.mean(B):.3f} | difference {d.mean():+.3f} ± {d.std() / max(1, len(d)) ** .5:.3f} | odd better in {int((d > .1).sum())} tasks, worse in {int((d < -.1).sum())}")
print("\ntasks in which the other programs are mostly wrong (right share < 0.3) and indentation is odd at least once:")
for k, v in Q.RUN.items():
    m, t = k.split("|")
    if (m, t) not in Q.ALL: continue
    ref = Q.V.K(Q.L[m][t]["ref"]); odd = [r == ref for r, form, u, b in v if r and u and any(c in "icos;" for c in u)]; rest = [r == ref for r, form, u, b in v if r and u == ""]
    if odd and rest and np.mean(rest) < .3: print(f"  {'' if m == 'orig' else 'p'}{t[5:]:5} odd programs {len(odd):3}, right {np.mean(odd):.2f} | others right {np.mean(rest):.2f}")
