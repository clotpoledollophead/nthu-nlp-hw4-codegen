"""E426, rule (2b): the present rule for the short descriptions (J, P and T all for the rival, sum of the weighted log-odds >= log 3) with P9 (mean of nine prompt forms) instead of P (mean of six). T = the votes of step 11; where step 11 did not ask, the votes of E427 (same prompt).
Prints the changed answers on the practice set (filtered, without the doubtful labels), on the labelled tasks (rule tasks marked r) and on the test, and which comparisons still have no slower look. Generative AI usage: written with help from Claude."""
import json, math, os, sys
HR = os.path.dirname(os.path.abspath(__file__)); OR = os.path.dirname(HR); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OR}/v89nb")
from score89 import BE, V, signal, lo, SAME
LABR = json.load(open(f"{OR}/v89nb/cache/lab89.json")); KEEPR = set(json.load(open(f"{OR}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; avg = lambda v: sum(v) / len(v)
def load(m, new):
    C1 = json.load(open(f"{OR}/v89nb/cache/comp_{m}_bP9.json")); C0 = json.load(open(f"{OR}/v89nb/cache/comp_{m}_bQ.json")); M = json.load(open(f"{OR}/v89nb/tmp89_{m}_m16/many.json")); C16 = json.load(open(f"{OR}/v89nb/cache/comp_{m}_m16.json"))
    many = {(k.split("|")[0], C16[k]["new"]): x["votes"] for k, x in M.items() if x["votes"] and k in C16}; best, missing = {}, []
    for k, c in (C1 if new else C0).items():
        t = k.split("|")[0]
        if m == "short2" and t not in KEEPR: continue
        j, p = signal(c, "J"), c["plain"]
        if j is None or p is None or j <= 0 or p <= 0: continue
        if lo(j) + lo(p) < math.log(1 / 9): continue
        v = [x for l in c["think"].values() for x in l] or many.get((t, c["new"]))
        if not v: missing.append(k); continue
        tt = avg(v)
        if tt <= 0: continue
        s = (lo(p) + SAME * (lo(j) + lo(tt))) * 3 / (1 + 2 * SAME)
        if s >= math.log(3) and s > best.get(t, (-9,))[0]: best[t] = (s, c, j, p, tt)
    return best, missing
score = {}
for new in (False, True):
    print("== P9" if new else "== present rule (P, six forms)"); total = [0, 0]
    for m in ("short2", "orig", "test"):
        B, miss = load(m, new); row = []
        for t, (s, c, j, p, tt) in sorted(B.items(), key=lambda x: int(x[0][5:])):
            if m == "test": row.append(f"{t[5:]} (sum {s:.2f}, J {j:+.2f} P {p:+.2f} T {tt:+.2f})"); continue
            ref = V.K(LABR[m][t]["ref"]); w = 1 if V.K(json.loads(c["new"])) == ref else -1 if V.K(json.loads(c["old"])) == ref else 0; row.append(("+" if w > 0 else "-" if w < 0 else "o") + t[5:] + ("r" if m == "orig" and t in BE else ""))
            if w and not (m == "orig" and t in BE): total[w < 0] += 1
        print(f"{m:7}", " ".join(row) if m != "test" else "; ".join(row), "| no slower look yet:", miss)
    print(f"right {total[0]}, wrong {total[1]}, 0.31 x right - wrong = {0.31 * total[0] - total[1]:+.2f}")
