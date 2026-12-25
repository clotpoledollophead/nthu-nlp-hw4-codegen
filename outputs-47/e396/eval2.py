"""E396, rules 2 to 4: the slower look for every close comparison of the short descriptions. 36 decision rules, fixed before any answer: evidence {J P T, J P TP, J P T TP} x demand {none; the slower look favours the other result; the slower look and the plain programs do} x limit {3, 6, 10, 20} : 1, with the notebook's weights (0.54 for everything from Qwen3.5-9B, scaled to the
number of kinds). Score: 0.31 x right changes - wrong changes on the practice set (without the five doubtful labels) and the labelled tasks (without the rule tasks). Prints the best rules, a nested check (5 parts, 20 shuffles) against the present rule, the labelled tasks and the test tasks whose answer changes. The answers of the exact descriptions do not change.
Usage: DROP=... eval2.py [TAG]. Written with Claude."""
import os, sys, json, itertools, random; TAG9 = sys.argv[1] if len(sys.argv) > 1 else "_dx"; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{H7}/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
mean9 = lambda v: sum(v) / len(v); DROP9 = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KEPT9 = set(json.load(open(f"{O7}/e308/kept308_form.json"))); R9 = {}
for m in ("short2", "orig", "test"):
    C9 = {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f"{O7}/v89nb/cache/comp_{m}{TAG9}.json")).items() if c["own"]}; R9[m] = {}; miss = 0
    for t, k, y, J, P, T, tot in rows(m):
        c = C9.get((t, D[m][k]["new"], D[m][k]["old"]), {}); th = [x for v in c.get("think", {}).values() for x in v]; close = lo(J) + lo(P) >= math.log(1 / 9) - 1e-9
        if close and (not th or c.get("tp") is None): miss += 1
        R9[m].setdefault(t, []).append({"new": D[m][k]["new"], "old": D[m][k]["old"], "y": y, "J": J, "P": P, "T": mean9(th) if th and close else None, "TP": c.get("tp") if close else None})
    print(f"{m}: {len(R9[m])} tasks with rivals, {miss} close comparisons without both slower looks")
def weigh(r, kinds): others = [r[x] for x in kinds if x != "P"]; n = len(kinds); return (lo(r["P"]) + SAME * sum(lo(x) for x in others)) * n / (1 + SAME * (n - 1))
def choose9(rs, rule):
    kinds, demand, limit = rule; best = None
    for r in rs:
        if any(r[x] is None for x in kinds): continue
        slow = [r[x] for x in kinds if x in ("T", "TP")]
        if demand == "all agree" and not (r["J"] > 0 and r["P"] > 0 and min(slow) > 0): continue
        if demand != "none" and mean9(slow) <= 0: continue
        if demand == "slower look and programs" and r["P"] <= 0: continue
        s = weigh(r, kinds)
        if s >= math.log(limit) and (best is None or s > best[0]): best = (s, r)
    return best and best[1]
RULES = [(k, d, l) for k in (("J", "P", "T"), ("J", "P", "TP"), ("J", "P", "T", "TP")) for d in ("none", "slower look", "slower look and programs") for l in (3, 6, 10, 20)]; NOW9 = (("J", "P", "T"), "all agree", 3)
def value(m, t, rule): r = choose9(R9[m][t], rule); return 0 if r is None or r["y"] == "neither" else 1 if r["y"] == "right" else -1
tasks9 = [("short2", t) for t in R9["short2"] if t in KEPT9 and t not in DROP9] + [("orig", t) for t in R9["orig"] if t not in BE]
X9 = {r: {x: value(*x, r) for x in tasks9} for r in [NOW9] + RULES}; score9 = lambda r, xs: sum(.31 if X9[r][x] > 0 else -1 if X9[r][x] < 0 else 0 for x in xs)
def text9(r):
    f = lambda m, v: sum(X9[r][x] == v for x in tasks9 if x[0] == m); og = {t: value("orig", t, r) for t in R9["orig"]}; right = 104 + sum(v > 0 for v in og.values()) - sum(v < 0 for v in og.values())
    return f"{' '.join(r[0]):9} {r[1]:25} {r[2]:2}:1 | practice +{f('short2', 1)} -{f('short2', -1)} | labelled +{f('orig', 1)} -{f('orig', -1)} | score {score9(r, tasks9):+.2f} | labelled right {right} of 128 | test changes {sum(choose9(R9['test'][t], r) is not None for t in R9['test'])}"
print("present:", text9(NOW9)); order9 = sorted(RULES, key=lambda r: (-round(score9(r, tasks9), 6), len(r[0]), -r[2]))
for r in order9[:12]: print("  ", text9(r))
gain, names9 = [], sorted({t for _, t in tasks9})
for s in range(20):
    rnd = random.Random(s); n = names9[:]; rnd.shuffle(n); part = {t: i % 5 for i, t in enumerate(n)}; tot = 0
    for p in range(5): fit = [x for x in tasks9 if part[x[1]] != p]; out = [x for x in tasks9 if part[x[1]] == p]; b = min(RULES + [NOW9], key=lambda r: (-round(score9(r, fit), 6), r != NOW9, len(r[0]), -r[2])); tot += score9(b, out)
    gain.append(tot)
print(f"nested check: best rule chosen on 4 of 5 parts {mean9(gain):+.2f} on average, present rule {score9(NOW9, tasks9):+.2f}")
b = order9[0]; print("best rule, right:", [x[1][5:] + ("" if x[0] == "short2" else "o") for x in tasks9 if X9[b][x] > 0], "wrong:", [x[1][5:] + ("" if x[0] == "short2" else "o") for x in tasks9 if X9[b][x] < 0])
for r in (NOW9, b): print("test changes with", r, ":", " ".join(sorted((t[5:] for t in R9["test"] if choose9(R9["test"][t], r)), key=int)))
ok = score9(b, tasks9) >= score9(NOW9, tasks9) + .5 and sum(X9[b][x] < 0 for x in tasks9) <= sum(X9[NOW9][x] < 0 for x in tasks9) + 1 and mean9(gain) > score9(NOW9, tasks9); print("rule 2:", "passed" if ok else "not passed")
