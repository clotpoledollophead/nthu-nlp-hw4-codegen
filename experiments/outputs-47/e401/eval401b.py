"""E401, rules 2 and 3: a decision rule for the short descriptions with the judge that has seen solved comparisons (signal X, S or XS) as a further kind of evidence. Same method as E396 (eval2.py): evidence sets x demands x limits fixed before the answers, score 0.31 x right - wrong on the practice set (without the five doubtful labels) and the labelled tasks (without the rule tasks),
nested check (5 parts, 20 shuffles), labelled tasks, test tasks whose answer changes. The slower look T exists only where the present pipeline asked for it. Usage: DROP=... eval401b.py FILE SIGNAL [TAG of comp files with more slower looks]. Written with Claude."""
import os, sys, json, itertools, random; FILE5, SIGNAL = os.path.abspath(sys.argv[1]), sys.argv[2]; TAG9 = sys.argv[3] if len(sys.argv) > 3 else None; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
mean9 = lambda v: sum(v) / len(v); DROP9 = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KEPT9 = set(json.load(open(f"{O7}/e308/kept308_form.json"))); R9, SIG = {}, {}
for l in open(FILE5):
    r = json.loads(l)
    if r["id"][0] in ("X", "S"): v, m, k, o = r["id"]; SIG.setdefault((v, m, k), []).extend((p["b"] - p["a"]) * (1 if o == "old first" else -1) for p in r["p"])
def new_signal(m, k):
    v = [mean9(SIG[(x, m, k)]) for x in (("X", "S") if SIGNAL == "XS" else (SIGNAL,)) if (x, m, k) in SIG]; return mean9(v) if v else None
for m in ("short2", "orig", "test"):
    more = {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f"{O7}/v89nb/cache/comp_{m}{TAG9}.json")).items()} if TAG9 and os.path.exists(f"{O7}/v89nb/cache/comp_{m}{TAG9}.json") else {}; R9[m] = {}; miss = 0
    for t, k, y, J, P, T, tot in rows(m):
        th = [x for v in more.get((t, D[m][k]["new"], D[m][k]["old"]), {}).get("think", {}).values() for x in v]; x = new_signal(m, k); miss += x is None
        R9[m].setdefault(t, []).append({"new": D[m][k]["new"], "y": y, "J": J, "P": P, "T": mean9(th) if th else T, "X": x})
    print(f"{m}: {len(R9[m])} tasks with rivals, {miss} comparisons without the new signal")
def weigh(r, kinds): others = [r[x] for x in kinds if x != "P"]; n = len(kinds); return (lo(r["P"]) + SAME * sum(lo(x) for x in others)) * n / (1 + SAME * (n - 1))
def choose9(rs, rule):
    kinds, demand, limit = rule; best = None
    for r in rs:
        if any(r[x] is None for x in kinds): continue
        if demand == "all agree" and min(r[x] for x in kinds) <= 0: continue
        if demand in ("X", "X and P") and r["X"] <= 0 or demand == "X and P" and r["P"] <= 0: continue
        s = weigh(r, kinds)
        if s >= math.log(limit) and (best is None or s > best[0]): best = (s, r)
    return best and best[1]
RULES = [(k, d, l) for k in (("J", "P", "X"), ("J", "P", "T", "X"), ("P", "X"), ("P", "T", "X")) for d in ("none", "X", "X and P", "all agree") for l in (3, 6, 10, 20)]; NOW9 = (("J", "P", "T"), "all agree", 3)
def value(m, t, rule): r = choose9(R9[m][t], rule); return 0 if r is None or r["y"] == "neither" else 1 if r["y"] == "right" else -1
tasks9 = [("short2", t) for t in R9["short2"] if t in KEPT9 and t not in DROP9] + [("orig", t) for t in R9["orig"] if t not in BE]
X9 = {r: {x: value(*x, r) for x in tasks9} for r in [NOW9] + RULES}; score9 = lambda r, xs: sum(.31 if X9[r][x] > 0 else -1 if X9[r][x] < 0 else 0 for x in xs)
def text9(r):
    f = lambda m, v: sum(X9[r][x] == v for x in tasks9 if x[0] == m); og = {t: value("orig", t, r) for t in R9["orig"]}; right = 104 + sum(v > 0 for v in og.values()) - sum(v < 0 for v in og.values())
    return f"{' '.join(r[0]):9} {r[1]:10} {r[2]:2}:1 | practice +{f('short2', 1)} -{f('short2', -1)} | labelled +{f('orig', 1)} -{f('orig', -1)} | score {score9(r, tasks9):+.2f} | labelled right {right} of 128 | test changes {sum(choose9(R9['test'][t], r) is not None for t in R9['test'])}"
print("present:", text9(NOW9)); order9 = sorted(RULES, key=lambda r: (-round(score9(r, tasks9), 6), len(r[0]), -r[2])); [print("  ", text9(r)) for r in order9[:12]]
gain, names9 = [], sorted({t for _, t in tasks9})
for s in range(20):
    rnd = random.Random(s); n = names9[:]; rnd.shuffle(n); part = {t: i % 5 for i, t in enumerate(n)}; tot = 0
    for p in range(5): fit = [x for x in tasks9 if part[x[1]] != p]; out = [x for x in tasks9 if part[x[1]] == p]; b = min(RULES + [NOW9], key=lambda r: (-round(score9(r, fit), 6), r != NOW9, len(r[0]), -r[2])); tot += score9(b, out)
    gain.append(tot)
print(f"nested check: rule chosen on 4 of 5 parts {mean9(gain):+.2f} on average, present rule {score9(NOW9, tasks9):+.2f}"); b = order9[0]; short9 = lambda x: x[1][5:] + ("" if x[0] == "short2" else "o")
print("best rule, right:", [short9(x) for x in tasks9 if X9[b][x] > 0], "wrong:", [short9(x) for x in tasks9 if X9[b][x] < 0])
for r in (NOW9, b): print("test changes with", r, ":", " ".join(sorted((t[5:] for t in R9["test"] if choose9(R9["test"][t], r)), key=int)))
ok = score9(b, tasks9) >= score9(NOW9, tasks9) + .5 and sum(X9[b][x] < 0 for x in tasks9) <= sum(X9[NOW9][x] < 0 for x in tasks9) + 1 and mean9(gain) > score9(NOW9, tasks9); print("rule 2:", "passed" if ok else "not passed")
