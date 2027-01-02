"""E393: separation of every kind of evidence and of sums for the short descriptions (practice, labelled without the rule tasks, both), with the plain evidence as six forms, or half with / half without examples. Written with Claude."""
import os, sys; HX = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["families393.py"]; exec(compile(open(f"{HX}/families393.py").read().replace("os.path.abspath(__file__)", repr(f"{HX}/families393.py")).split("PLAIN = {}")[0], "families393", "exec"), globals())
T10 = load("t10"); ZERO = ["page", "header", "recite", "middle", "cpp"]
def plain(c, m, k, w, few):
    own_ = signal(c, "P") if few == "own" else T10[m].get((k.split("|")[0], c["new"], c["old"])); z = [c.get(f"m_{f}") for f in ZERO]; return None if own_ is None or None in z else w * own_ + (1 - w) * sum(z) / 5
ROWSX = []
for m in ("short2", "orig"):
    for k, c in D[m].items():
        t = k.split("|")[0]
        if m == "orig" and t in BE: continue
        ref = V.K(L[m][t]["ref"]); a, b = V.K(json.loads(c["new"])) == ref, V.K(json.loads(c["old"])) == ref
        if a == b: continue
        s = {x: signal(c, x) for x in ("J", "T", "EP", "R", "C")}; s["six"] = plain(c, m, k, 1 / 6, "own"); s["half"] = plain(c, m, k, .5, "own"); s["half10"] = plain(c, m, k, .5, "t10"); ROWSX.append((m, t, a, s))
def auc(R): p, q = np.array([s for y, s in R if y]), np.array([s for y, s in R if not y]); d = p[:, None] - q[None]; return ((d > 1e-9) + .5 * (abs(d) <= 1e-9)).mean() if len(p) and len(q) else float("nan")
def total(s, kinds, P): v = [lo(s[P])] if P else []; v += [SAME * lo(s[x]) for x in kinds if s[x] is not None]; return sum(v)
def line(name, f):
    out = []
    for M in (("short2",), ("orig",), ("short2", "orig")):
        R = [(y, f(s)) for m, t, y, s in ROWSX if m in M and f(s) is not None]; out.append(f"{auc(R):.3f} ({sum(y for y, _ in R)}/{len(R)})")
    print(f"{name:22}", " | ".join(out))
print(" " * 22, "practice | labelled | both")
for x in ("J", "T", "EP", "R", "C", "six", "half", "half10"): line(x, lambda s: s[x])
for kinds in (("J",), ("EP",), ("J", "EP"), ("J", "T"), ("J", "EP", "T")):
    for P in (None, "six", "half", "half10"): line(" ".join(kinds) + f" + {P}", lambda s: total(s, kinds, P) if s["J"] is not None else None)
print("with the vote share C added (weight):")
for kinds in (("J",), ("J", "EP"), ("J", "T")):
    for P in ("six", "half", "half10"):
        for w in (.3, .5, 1): line(" ".join(kinds) + f" + {P} + {w} C", lambda s: total(s, kinds, P) + w * lo(s["C"]) if s["J"] is not None else None)
line("half10 + C", lambda s: lo(s["half10"]) + lo(s["C"])); print("C of right rivals:", sorted(round(s["C"], 2) for m, t, y, s in ROWSX if y)); w_ = [s["C"] for m, t, y, s in ROWSX if not y]; print("C of wrong rivals: quartiles", [round(float(x), 2) for x in np.percentile(w_, [10, 25, 50, 75, 90])])
