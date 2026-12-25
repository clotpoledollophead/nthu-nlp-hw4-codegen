"""E398 b, analysis on saved answers: inside the conflict zone (the quick comparison and the plain programs disagree, exactly one result right) - which other signal separates right from wrong? Written with Claude."""
import os, sys, json, random; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
def area(R): p, q = [s for y, s in R if y], [s for y, s in R if not y]; return sum((a > b + 1e-9) + .5 * (abs(a - b) <= 1e-9) for a in p for b in q) / (len(p) * len(q)) if p and q else float("nan")
X = []
for m in ("short2", "orig"):
    for t, k, y, J, P, T, tot in rows(m):
        if y not in ("right", "wrong") or (m == "orig" and t in BE) or lo(J) + lo(P) < math.log(1 / 9) - 1e-9: continue
        c = D[m][k]; s = {"J": J, "P": P, "EP": signal(c, "EP"), "C": signal(c, "C"), **{f"by {n}": v for n, v in (c.get("by") or {}).items()}, "own form": signal(c, "P"), **{f"form {f}": c.get(f"m_{f}") for f in ZERO}, "evid J+P": tot}; b = c.get("by") or {}
        s["q3+q35"] = None if "q3" not in b or "q35" not in b else (b["q3"] + b["q35"]) / 2; s["all by"] = sum(b.values()) / len(b) if b else None; X.append((m, t, y == "right", (J > 0) != (P > 0), s))
names = list(dict.fromkeys(n for r in X for n in r[4]))
for zone in (True, False):
    Z = [r for r in X if r[3] == zone]; print("conflict zone" if zone else "both kinds agree (close ones)", sum(r[2] for r in Z), "right", sum(not r[2] for r in Z), "wrong")
    for n in names:
        out = []
        for M in (("short2",), ("orig",), ("short2", "orig")):
            R = [(r[2], r[4][n]) for r in Z if r[0] in M and r[4].get(n) is not None]; out.append(f"{area(R):.3f} ({sum(a for a, _ in R)}/{len(R)})")
        print(f"   {n:10}", " | ".join(out))
