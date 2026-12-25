"""E399, rule 2: the present decision rule for short descriptions (J, P and the slower look T all favour the other result, weighted odds 3:1) with the comparison that sees up to four calls (J4), or the mean of J and J4, in place of J. T comes from the same questions as before (it does not depend on the calls shown), P is unchanged. Score 0.31 x right - wrong on the practice set (filtered, without the five doubtful labels) and the labelled tasks (without the rule tasks); the count of all 128 labelled tasks.
Lists every change and the comparisons that would need a slower look that was never asked. Usage: DROP=... rule2.py [TAG of J4] [TAG of T]. Written with Claude."""
import os, sys, json, math; TAG4, TAGT = (sys.argv[1:] + ["_c4", "_dy"][len(sys.argv) - 1:])[:2]; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
mean9 = lambda v: sum(v) / len(v); DROP9 = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KEPT9 = set(json.load(open(f"{O7}/e308/kept308_form.json"))); R9 = {}
load9 = lambda m, tag: {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f"{O7}/v89nb/cache/comp_{m}{tag}.json")).items()}
for m in ("short2", "orig"):
    C4, CT = load9(m, TAG4), load9(m, TAGT); R9[m] = {}; none4 = set()
    for t, k, y, J, P, T, tot in rows(m):
        i = (t, D[m][k]["new"], D[m][k]["old"]); c = C4.get(i); J4 = signal(c, "J") if c else None; th = [x for C in (C4, CT) for v in C.get(i, {}).get("think", {}).values() for x in v][:2 * 4]
        if J4 is None: none4.add(t)
        R9[m].setdefault(t, []).append({"new": i[1], "old": i[2], "y": y, "J": J, "J4": J4, "mean": None if J4 is None else (J + J4) / 2, "P": P, "T": mean9(th) if th else None})
    print(m, len(R9[m]), "tasks; without J4:", sorted(t[5:] for t in none4 if m == "orig" or t in KEPT9 and t not in DROP9))
MISS = []
def choose9(m, t, x):
    best = None
    for r in R9[m][t]:
        if r[x] is None or r[x] <= 0 or r["P"] <= 0: continue
        if r["T"] is None: MISS.append((x, m, t[5:], r["y"], round(r[x], 2), round(r["P"], 2))); continue
        if r["T"] <= 0: continue
        s = (lo(r["P"]) + SAME * (lo(r[x]) + lo(r["T"]))) * 3 / (1 + SAME * 2)
        if s >= math.log(3) and (best is None or s > best[0]): best = (s, r)
    return best and best[1]
val9 = lambda r: 0 if r is None or r["y"] == "neither" else 1 if r["y"] == "right" else -1; tasks9 = [("short2", t) for t in R9["short2"] if t in KEPT9 and t not in DROP9] + [("orig", t) for t in R9["orig"] if t not in BE]; RES = {}
for x in ("J", "J4", "mean"):
    v = {(m, t): val9(choose9(m, t, x)) for m in R9 for t in R9[m]}; RES[x] = v; s = sum(.31 if v[i] > 0 else -1 if v[i] < 0 else 0 for i in tasks9); og = [v[i] for i in v if i[0] == "orig"]
    f = lambda m, q: " ".join(sorted(i[1][5:] for i in tasks9 if i[0] == m and v[i] == q)) or "-"; print(f"{x:5} score {s:+.2f} | practice right {f('short2', 1)} | wrong {f('short2', -1)} | labelled right {f('orig', 1)} | wrong {f('orig', -1)} | all labelled +{sum(q > 0 for q in og)} -{sum(q < 0 for q in og)}")
print("slower look never asked:", MISS)
for x in ("J4", "mean"):
    for i in RES["J"]:
        if RES[x][i] != RES["J"][i] or choose9(i[0], i[1], x) is not choose9(i[0], i[1], "J"):
            a, b = choose9(i[0], i[1], "J"), choose9(i[0], i[1], x); g = lambda r: "keeps" if r is None else f"{r['y']} (J {r['J']:+.2f} J4 {r['J4']:+.2f} P {r['P']:+.2f} T {r['T']:+.2f})"; print(f"   {x}: {i[0]} {i[1][5:]}{'' if i in tasks9 else ' (not counted)'}: {g(a)} -> {g(b)}")
