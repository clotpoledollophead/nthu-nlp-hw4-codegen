"""E396 + E399 together ("two passing ideas are calculated together once"): the 36 decision rules of eval2.py with the quick comparison on up to four calls (J4) in place of J. Fixed before the answers of the second stages: the best rule by 0.31 x right - wrong on the practice set (filtered, without the five doubtful labels) and the labelled tasks (without the rule tasks), nested check (5 parts, 20 shuffles).
Prints also the present rule with J and with J4, the changes of the best rules and the test tasks whose answer changes. Usage: DROP=... eval3.py [TAG of the comp files with J4, T and TP]. Written with Claude."""
import os, sys, json, itertools, random; TAG9 = sys.argv[1] if len(sys.argv) > 1 else "_ek"; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{H7}/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
mean9 = lambda v: sum(v) / len(v); DROP9 = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KEPT9 = set(json.load(open(f"{O7}/e308/kept308_form.json"))); R9 = {}; skip9 = json.load(open(f"{H7}/skip396.json"))
for m in ("short2", "orig", "test"):
    f = f"{O7}/v89nb/cache/comp_{m}{TAG9}.json"
    if not os.path.exists(f): print(m, "not collected"); R9[m] = {}; continue
    C9 = {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f)).items() if c["own"]}; R9[m] = {}; miss = 0
    for t, k, y, J, P, T, tot in rows(m):
        c = C9.get((t, D[m][k]["new"], D[m][k]["old"]), {}); th = [x for v in c.get("think", {}).values() for x in v]; j4 = signal(c, "J") if c else None; close = j4 is not None and lo(j4) + lo(P) >= math.log(1 / 9) - 1e-9
        if close and (not th or c.get("tp") is None) and t not in skip9.get(m, []): miss += 1
        R9[m].setdefault(t, []).append({"new": D[m][k]["new"], "old": D[m][k]["old"], "y": y, "J0": J, "J": j4, "P": P, "T": mean9(th) if th and close else None, "TP": c.get("tp") if close else None, "T0": mean9(th) if th else None})
    print(f"{m}: {len(R9[m])} tasks with rivals, {miss} close comparisons without both slower looks")
def weigh(r, kinds): others = [r[x] for x in kinds if x != "P"]; n = len(kinds); return (lo(r["P"]) + SAME * sum(lo(x) for x in others)) * n / (1 + SAME * (n - 1))
def choose9(rs, rule):
    kinds, demand, limit = rule; best = None
    for r in rs:
        if any(r[x] is None for x in kinds): continue
        slow = [r[x] for x in kinds if x in ("T", "TP", "T0")]; quick = r["J0"] if "J0" in kinds else r["J"]
        if demand == "all agree" and not (quick > 0 and r["P"] > 0 and min(slow) > 0): continue
        if demand != "none" and mean9(slow) <= 0: continue
        if demand == "slower look and programs" and r["P"] <= 0: continue
        s = weigh(r, kinds)
        if s >= math.log(limit) and (best is None or s > best[0]): best = (s, r)
    return best and best[1]
RULES = [(k, d, l) for k in (("J", "P", "T"), ("J", "P", "TP"), ("J", "P", "T", "TP")) for d in ("none", "slower look", "slower look and programs") for l in (3, 6, 10, 20)]; NOW9 = (("J0", "P", "T0"), "all agree", 3); NOW4 = (("J", "P", "T"), "all agree", 3)
def value(m, t, rule): r = choose9(R9[m][t], rule); return 0 if r is None or r["y"] == "neither" else 1 if r["y"] == "right" else -1
tasks9 = [("short2", t) for t in R9["short2"] if t in KEPT9 and t not in DROP9] + [("orig", t) for t in R9["orig"] if t not in BE]
X9 = {r: {x: value(*x, r) for x in tasks9} for r in [NOW9, NOW4] + RULES}; score9 = lambda r, xs: sum(.31 if X9[r][x] > 0 else -1 if X9[r][x] < 0 else 0 for x in xs)
def text9(r):
    f = lambda m, v: sum(X9[r][x] == v for x in tasks9 if x[0] == m); og = {t: value("orig", t, r) for t in R9["orig"]}; right = 104 + sum(v > 0 for v in og.values()) - sum(v < 0 for v in og.values())
    return f"{' '.join(r[0]):9} {r[1]:25} {r[2]:2}:1 | practice +{f('short2', 1)} -{f('short2', -1)} | labelled +{f('orig', 1)} -{f('orig', -1)} | score {score9(r, tasks9):+.2f} | labelled right {right} of 128 | test changes {sum(choose9(R9['test'][t], r) is not None for t in R9['test'])}"
print("present, two calls :", text9(NOW9)); print("present, four calls:", text9(NOW4)); order9 = sorted(RULES, key=lambda r: (-round(score9(r, tasks9), 6), len(r[0]), -r[2]))
for r in order9[:12]: print("  ", text9(r))
gain, names9 = [], sorted({t for _, t in tasks9})
for s in range(20):
    rnd = random.Random(s); n = names9[:]; rnd.shuffle(n); part = {t: i % 5 for i, t in enumerate(n)}; tot = 0
    for p in range(5): fit = [x for x in tasks9 if part[x[1]] != p]; out = [x for x in tasks9 if part[x[1]] == p]; b = min(RULES + [NOW4], key=lambda r: (-round(score9(r, fit), 6), r != NOW4, len(r[0]), -r[2])); tot += score9(b, out)
    gain.append(tot)
print(f"nested check: best rule chosen on 4 of 5 parts {mean9(gain):+.2f} on average, present rule with two calls {score9(NOW9, tasks9):+.2f}, with four calls {score9(NOW4, tasks9):+.2f}")
b = order9[0]; name9 = lambda x: x[1][5:] + ("" if x[0] == "short2" else "o")
for r in (NOW9, NOW4, b): print(r, "right:", " ".join(name9(x) for x in tasks9 if X9[r][x] > 0), "| wrong:", " ".join(name9(x) for x in tasks9 if X9[r][x] < 0) or "-", "| test changes:", " ".join(sorted((t[5:] for t in R9["test"] if choose9(R9["test"][t], r)), key=int)))
base = max(score9(NOW9, tasks9), score9(NOW4, tasks9)); worst = min(sum(X9[r][x] < 0 for x in tasks9) for r in (NOW9, NOW4)); ok = score9(b, tasks9) >= base + .5 and sum(X9[b][x] < 0 for x in tasks9) <= worst + 1 and mean9(gain) > base; print("rule 2 of E396, with four calls:", "passed" if ok else "not passed")
