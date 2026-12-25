"""E396: for short descriptions the slower look (step 11) is asked only when the comparison and the plain programs both favour the other result. How many comparisons are close (log-odds sum >= log 1/9, the notebook's limit) but disagree, and how are right and wrong ones spread? Written with Claude."""
import os, sys; H6 = os.path.dirname(os.path.abspath(__file__)); O6 = os.path.dirname(H6); sys.argv = ["auc393.py"]; exec(compile(open(f"{O6}/e393/auc393.py").read().replace("os.path.abspath(__file__)", repr(f"{O6}/e393/auc393.py")).split("ROWSX = []")[0], "auc393", "exec"), globals())
def total2(J, P): return (lo(P) + SAME * lo(J)) * 2 / (1 + SAME)
def rows(m):
    for k, c in D[m].items():
        t = k.split("|")[0]; J, P, T = signal(c, "J"), plain(c, m, k, 1 / 6, "own"), signal(c, "T")
        if J is None or P is None: continue
        y = "?"
        if m != "test": ref = V.K(L[m][t]["ref"]); a, b = V.K(json.loads(c["new"])) == ref, V.K(json.loads(c["old"])) == ref; y = "right" if a else "wrong" if b else "neither"
        yield t, k, y, J, P, T, total2(J, P)
if __name__ == "__main__":
    from collections import Counter
    for m in ("short2", "orig", "test"):
        for name, f in (("both > 0", lambda J, P: J > 0 and P > 0), ("P > 0, J <= 0", lambda J, P: P > 0 and J <= 0), ("J > 0, P <= 0", lambda J, P: J > 0 and P <= 0)):
            X = [r for r in rows(m) if f(r[3], r[4]) and r[6] >= math.log(1 / 9)]; n = Counter(r[2] for r in X); print(f"{m:7}{name:15} close {len(X):3} (slower look asked: {sum(r[5] is not None for r in X)}) {dict(n)} | right:", " ".join(f"{r[0][5:]}({r[3]:+.1f} {r[4]:+.1f})" for r in X if r[2] == "right"), "" if m != "test" else " ".join(f"{r[0][5:]}({r[3]:+.1f} {r[4]:+.1f})" for r in X))
