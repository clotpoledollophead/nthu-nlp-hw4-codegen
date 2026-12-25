"""E396, rule 1: on the newly asked comparisons (the quick comparison and the plain programs disagree, exactly one result is right; practice without the five doubtful labels, labelled tasks without the rule tasks), how well does the slower look (T), the one with 12 examples of the collection (TP) and their mean separate right from wrong results? Needs >= 0.70, and > 0.5 after one standard error (bootstrap over tasks). Usage: DROP=... eval1.py [TAG]. Written with Claude."""
import os, sys, json, random; TAG9 = sys.argv[1] if len(sys.argv) > 1 else "_dy"; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{H7}/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
def area(R): p, q = [s for y, s in R if y], [s for y, s in R if not y]; return sum((a > b + 1e-9) + .5 * (abs(a - b) <= 1e-9) for a in p for b in q) / (len(p) * len(q)) if p and q else float("nan")
S = {"T": [], "TP": [], "mean": [], "J": [], "P": []}; PASS = []
for m in ("short2", "orig"):
    C9 = {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f"{O7}/v89nb/cache/comp_{m}{TAG9}.json")).items()}
    for t, k, y, J, P, T, tot in rows(m):
        if (m == "orig" and t in BE) or y not in ("right", "wrong") or (J > 0) == (P > 0) or lo(J) + lo(P) < math.log(1 / 9) - 1e-9: continue
        c = C9.get((t, D[m][k]["new"], D[m][k]["old"])); th = [x for v in (c or {}).get("think", {}).values() for x in v]; tp = (c or {}).get("tp")
        if not th or tp is None: print("no answer for", m, t); continue
        T9 = sum(th) / len(th); a = y == "right"; S["J"].append((m, t, a, J)); S["P"].append((m, t, a, P)); S["T"].append((m, t, a, T9)); S["TP"].append((m, t, a, tp)); S["mean"].append((m, t, a, (T9 + tp) / 2))
for n, R in S.items():
    out = []
    for ms in (("short2",), ("orig",), ("short2", "orig")):
        X = [r for r in R if r[0] in ms]; ts = sorted({r[1] for r in X}); G = {t: [(r[2], r[3]) for r in X if r[1] == t] for t in ts}; rnd = random.Random(396); B = []
        for _ in range(2000):
            Y = [r for t in rnd.choices(ts, k=len(ts)) for r in G[t]]; a = area(Y)
            if a == a: B.append(a)
        mu = sum(B) / len(B); se = (sum((b - mu) ** 2 for b in B) / len(B)) ** .5; out.append(f"{'+'.join(ms):12} {area([(r[2], r[3]) for r in X]):.3f} ± {se:.3f} ({sum(r[2] for r in X)} right, {sum(not r[2] for r in X)} wrong)")
    print(f"{n:5}", " | ".join(out))
    if n in ("T", "TP", "mean") and area([(r[2], r[3]) for r in R]) >= .70 and area([(r[2], r[3]) for r in R]) - se > .5: PASS.append(n)
for y in (True, False): print("right results:" if y else "wrong results:", " ".join(f"{a[1][5:]}{'' if a[0] == 'short2' else 'o'}(J{j[3]:+.1f} P{p[3]:+.1f} T{a[3]:+.1f} TP{b[3]:+.1f})" for a, b, j, p in zip(S["T"], S["TP"], S["J"], S["P"]) if a[2] == y))
print("rule 1:", "passed by " + ", ".join(PASS) if PASS else "not passed"); sys.exit(0 if PASS else 1)
