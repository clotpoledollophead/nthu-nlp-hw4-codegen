"""E393: the evidence of the right rivals of the labelled tasks (all, rule tasks marked r) and of the practice set. Written with Claude."""
import os, sys; HT = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["auc393.py"]; exec(compile(open(f"{HT}/auc393.py").read().replace("os.path.abspath(__file__)", repr(f"{HT}/auc393.py")).split("ROWSX = []")[0], "auc393", "exec"), globals())
r2 = lambda x: " None" if x is None else f"{x:+.2f}"
for m in ("orig", "short2"):
    print(m)
    for k, c in sorted(D[m].items(), key=lambda x: int(x[0].split("|")[0][5:])):
        t = k.split("|")[0]; ref = V.K(L[m][t]["ref"])
        if V.K(json.loads(c["new"])) != ref: continue
        z = plain(c, m, k, 0, "own"); print(f"  {t[5:] + ('r' if m == 'orig' and t in BE else ''):>5} J {r2(signal(c, 'J'))} T {r2(signal(c, 'T'))} EP {r2(signal(c, 'EP'))} few {r2(signal(c, 'P'))} few T1.0 {r2(plain(c, m, k, 1, 't10'))} zero {r2(z)} C {r2(signal(c, 'C'))}  now {json.dumps(json.loads(c['old']))[:46]} right {json.dumps(json.loads(c['new']))[:46]}")
