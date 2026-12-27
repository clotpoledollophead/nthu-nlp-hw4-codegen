"""E449: twelve rules for the short descriptions with the evidence J, P, L, T, fixed before the new slower looks (EXPERIMENTS.md, 12-26 evening). L = L7 (Coder-7B, E432) or L3 (three models, E441, once its files are there); T = slower look from E396 (comp files _ek) or E449 (_l449).
Value = 0.31 x right - wrong on the labelled tasks (without the rule tasks) and the practice set. Passed: value >= present rule + 0.5, at most one more wrong change, nested check (5 parts, 20 shuffles) above the present rule, no net loss on the labelled tasks. The changed test answers are only listed if a rule passes.
Usage: eval449.py. Writes changes449.json if it passes. Generative AI usage: written with help from Claude."""
import json, math, os, random, sys
HE = os.path.dirname(os.path.abspath(__file__)); OE = os.path.dirname(HE); sys.path.insert(0, HE); from eval441 import BE, KEEP1, L, L3, SAME, V, key_, lo, signal
CA = f"{OE}/v89nb/cache/comp_"; load = lambda m, t: json.load(open(f"{CA}{m}{t}.json")) if os.path.exists(f"{CA}{m}{t}.json") else {}; mean = lambda v: sum(v) / len(v); BOTH = ("7b", "q35", "q3"); READY = all(os.path.exists(f"{OE}/e441/out_{x}.jsonl") and sum(1 for _ in open(f"{OE}/e441/out_{x}.jsonl")) >= 7262 for x in ("q35", "q3")); ROWS, miss = {}, {}
for m in ("orig", "short2", "test"):
    new = {(k.split("|")[0], c["new"]): c for k, c in load(m, "_l449").items()}; ROWS[m] = {}; miss[m] = 0
    for k, c in load(m, "_ek").items():
        t = k.split("|")[0]
        if not c["own"] or m == "short2" and t not in KEEP1 or m == "orig" and t in BE: continue
        votes = [x for v in c["think"].values() for x in v]; fresh = not votes; votes = votes or [x for v in new.get((t, c["new"]), {}).get("think", {}).values() for x in v]; J, P = signal(c, "J"), signal(c, "P"); r = {"new": c["new"], "old": c["old"], "J": J, "P": P, "T": mean(votes) if votes else None, "L7": L3(m, k, c, ("7b",)), "L3": L3(m, k, c, BOTH) if READY else None}
        close = r["L7"] is not None and lo(P or 0) + SAME * (lo(J or 0) + lo(r["L7"])) >= -1.38; miss[m] += close and not votes
        if m != "test": ref = V.K(L[m][t]["ref"]); r["y"] = 1 if key_(c["new"]) == ref else -1 if key_(c["old"]) == ref else 0
        ROWS[m].setdefault(t, []).append(r)
print("L3 ready:", READY, "| tasks with rivals:", {m: len(x) for m, x in ROWS.items()}, "| close comparisons still without a slower look:", miss)
def best(rs, rule):
    kinds, demand, limit = rule; top = None
    for r in rs:
        if any(r[x] is None for x in kinds): continue
        if demand == "all agree" and min(r[x] for x in kinds) <= 0 or demand == "slower look" and r["T"] <= 0: continue
        n = len(kinds); s = (lo(r["P"]) + SAME * sum(lo(r[x]) for x in kinds if x != "P")) * n / (1 + SAME * (n - 1))
        if s >= math.log(limit) and (top is None or s > top[0]): top = (s, r)
    return top
NOW = (("J", "P", "T"), "all agree", 3); RULES = [(("J", "P", l, "T"), d, x) for l in ("L7", "L3") for d in ("none", "slower look") for x in (3, 6, 10) if l == "L7" or READY]
TASKS = [(m, t) for m in ("orig", "short2") for t in sorted(ROWS[m])]; X = {r: {(m, t): (lambda b: 0 if b is None else b[1]["y"])(best(ROWS[m][t], r)) for m, t in TASKS} for r in [NOW] + RULES}
value = lambda r, xs: sum(0.31 if X[r][x] > 0 else -1 if X[r][x] < 0 else 0 for x in xs); count = lambda r, v, m=None: sum(X[r][x] == v for x in TASKS if m in (None, x[0])); names = lambda r, v: " ".join(("p" if m == "short2" else "") + t[5:] for m, t in TASKS if X[r][m, t] == v) or "-"
line = lambda r: f"{' '.join(r[0]):9} {r[1]:12} {r[2]:2}:1 | labelled +{count(r, 1, 'orig')} -{count(r, -1, 'orig')} | practice +{count(r, 1, 'short2')} -{count(r, -1, 'short2')} | value {value(r, TASKS):+.2f} | right: {names(r, 1)} | wrong: {names(r, -1)} | test answers it changes: {sum(best(x, r) is not None for x in ROWS['test'].values())}"
print("present rule:", line(NOW)); order = sorted(RULES, key=lambda r: (-round(value(r, TASKS), 6), -r[2], r[1] == "none")); [print("  ", line(r)) for r in order]
gain, tasks = [], sorted({t for _, t in TASKS})
for s in range(20):
    q = tasks[:]; random.Random(s).shuffle(q); part = {t: i % 5 for i, t in enumerate(q)}; total = 0
    for p in range(5): fit, out = [x for x in TASKS if part[x[1]] != p], [x for x in TASKS if part[x[1]] == p]; b = min(RULES + [NOW], key=lambda r: (-round(value(r, fit), 6), r != NOW, -r[2])); total += value(b, out)
    gain.append(total)
b = order[0]; ok = value(b, TASKS) >= value(NOW, TASKS) + 0.5 and count(b, -1) <= count(NOW, -1) + 1 and mean(gain) > value(NOW, TASKS) and count(b, 1, "orig") - count(b, -1, "orig") >= count(NOW, 1, "orig") - count(NOW, -1, "orig"); print(f"nested check {mean(gain):+.2f}, present rule {value(NOW, TASKS):+.2f} ->", f"PASSED with {b}" if ok else "failed")
if ok:
    ch = {}
    for t, rs in ROWS["test"].items():
        a, c = best(rs, NOW), best(rs, b); x, y = (z[1]["new"] if z else rs[0]["old"] for z in (a, c))
        if x != y: ch[t] = json.loads(y)
    json.dump(ch, open(f"{HE}/changes449.json", "w")); print("test answers that differ from version 101 (read blind):", " ".join(sorted((t[5:] for t in ch), key=int)))
