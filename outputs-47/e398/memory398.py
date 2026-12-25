"""E398 c, analysis on saved answers: what Coder-7B's plain programs prefer beyond what the plain programs of the two other models prefer (memory of the author's program instead of the natural reading): M = P7 - w x mean(p35, p3). Separation alone and together with the quick comparison, practice set and labelled tasks (without rule tasks). Written with Claude."""
import os, sys, json; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
def area(R): p, q = [s for y, s in R if y], [s for y, s in R if not y]; return sum((a > b + 1e-9) + .5 * (abs(a - b) <= 1e-9) for a in p for b in q) / (len(p) * len(q)) if p and q else float("nan")
X = []
for m in ("short2", "orig"):
    for t, k, y, J, P, T, tot in rows(m):
        c = D[m][k]; b = c.get("by") or {}
        if y not in ("right", "wrong") or (m == "orig" and t in BE) or "p35" not in b or "p3" not in b: continue
        X.append((m, t, y == "right", J, P, signal(c, "P"), b["p35"], b["p3"]))
def show(n, f):
    out = []
    for M in (("short2",), ("orig",), ("short2", "orig")): R = [(r[2], f(r)) for r in X if r[0] in M]; out.append(f"{area(R):.3f} ({sum(a for a, _ in R)}/{len(R)})")
    print(f"{n:46}", " | ".join(out))
clip = lambda x: max(-1, min(1, x)); print(" " * 46, "practice | labelled | both")
show("J", lambda r: r[3]); show("P six forms", lambda r: r[4]); show("P own form", lambda r: r[5]); show("p35 (own form)", lambda r: r[6]); show("p3 (own form)", lambda r: r[7])
for w in (.25, .5, .75, 1): show(f"P six forms - {w} mean(p35, p3)", lambda r: r[4] - w * (r[6] + r[7]) / 2); show(f"P own form - {w} mean(p35, p3)", lambda r: r[5] - w * (r[6] + r[7]) / 2)
show("J + P six", lambda r: SAME * lo(r[3]) + lo(r[4]))
for w in (.25, .5, .75): show(f"J + (P six - {w} mean)", lambda r: SAME * lo(r[3]) + lo(clip(r[4] - w * (r[6] + r[7]) / 2)))
for a, b_ in (("P > 0, J <= 0", lambda r: r[4] > 0 and r[3] <= 0), ("J > 0, P <= 0", lambda r: r[3] > 0 and r[4] <= 0)):
    Z = [r for r in X if b_(r) and lo(r[3]) + lo(r[4]) >= math.log(1 / 9) - 1e-9]; print(a, "right:", " ".join(f"{r[1][5:]}{'' if r[0] == 'short2' else 'o'}({r[5]:+.1f} {r[6]:+.1f} {r[7]:+.1f})" for r in Z if r[2])); print("      wrong:", " ".join(f"{r[1][5:]}({r[5]:+.1f} {r[6]:+.1f} {r[7]:+.1f})" for r in Z if not r[2]))
