"""E391: how the separation of the plain evidence depends on the weight of the own form (with solved examples) against the five forms without examples; own form = present setting or a mean of settings. Usage: weights391.py. Written with Claude."""
import os, sys; HW = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["mix391.py"]; exec(compile(open(f"{HW}/mix391.py").read().replace("os.path.abspath(__file__)", repr(f"{HW}/mix391.py")).split("for forms in (False, True):")[0], "mix391", "exec"), globals())
def both(m, parts):
    A, B = data(m, parts, False), data(m, parts, True); return [(t, y, a, b) for (t, y, a), (_, _, b) in zip(A, B)]
for name, parts in (("now", None), ("t10", ["t10"])):
    Z = {m: both(m, parts) for m in ("short2", "orig")}
    for w in (0, 1 / 6, .3, .4, .5, .6, .7, .85, 1):
        R = {m: [(t, y, w * a + (1 - w) * (6 * b - a) / 5) for t, y, a, b in Z[m]] for m in Z}; print(f"{name} weight of the own form {w:.2f}: practice {auc(R['short2']):.3f} | labelled {auc(R['orig']):.3f} | both {auc(R['short2'] + R['orig']):.3f}")
