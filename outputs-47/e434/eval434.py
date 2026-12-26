"""E434: scores the step "how do the authors use this word" (signal U, stored as "shots") by the rules written before the outputs (EXPERIMENTS.md, 12-26, E434).
Rule 1: U >= 0.9 (and the completions prefer the rival, P > 0) -> the rival takes the place of version 101's answer; right, wrong, neither on the labelled tasks (without the rule tasks), the practice set and the exact labelled tasks.
Rule 2: U as one more kind of evidence for the short descriptions: separation of P + J + U against P + J on the same comparisons. Rule 3: number of test tasks with |U| >= 0.9.
Usage: eval434.py [test]   (test = also list the test answers that rule 1 would change; only after rule 1 has passed for the main or the second file). Generative AI usage: written with help from Claude."""
import csv, json, math, os, sys
SHOW = "test" in sys.argv; HU = os.path.dirname(os.path.abspath(__file__)); OU = os.path.dirname(HU); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OU}/v89nb"); csv.field_size_limit(10**9)
from score89 import BE, V, signal, lo, SAME, total
LABU = json.load(open(f"{OU}/v89nb/cache/lab89.json")); OWNU = json.load(open(f"{OU}/v89nb/own89.json")); KEEPU = set(json.load(open(f"{OU}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838 411 490".split()}  # 411, 490: their practice labels are the open question itself
KU = lambda v: V.K(json.loads(v) if isinstance(v, str) else v); SUBU = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{OU}/submission-v101.csv"))}
CU = {m: {k: c for k, c in json.load(open(f"{OU}/v89nb/cache/comp_{m}_u1.json")).items() if m != "short2" or k.split("|")[0] in KEEPU} for m in ("orig", "short2", "style", "test")}
def v101(m):
    """Version 101's answer for every task of a labelled set, from the stored signals (without its yes/no check)."""
    A = {t: KU(x["answer"]) if x["answer"] else None for t, x in LABU[m].items()}; best = {}
    for k, c in CU[m].items():
        t = k.split("|")[0]; s = [v for v in (signal(c, x) for x in "JPT") if v is not None]
        if signal(c, "J") is None or c["own"] and min(s) <= 0: continue
        e = total(c, "JPTG" if c["own"] else "JPRTG")
        if e >= math.log(3) and e > best.get(t, (0,))[0]: best[t] = (e, KU(c["new"]))
    return {**A, **{t: x for t, (_, x) in best.items()}}
def auc(a, b): return sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
for m in CU: U = [c["shots"] for c in CU[m].values() if "shots" in c]; print(f"{m}: {len(U)} of {len(CU[m])} comparisons asked; settled for the rival {sum(u >= .9 for u in U)}, for the present answer {sum(u <= -.9 for u in U)}, not settled (|U| < 0.1) {sum(abs(u) < .1 for u in U)}")
print("rule 3: test tasks that the exercises settle:", len({k.split('|')[0] for k, c in CU["test"].items() if abs(c.get("shots", 0)) >= .9}))
def picks(m):
    best = {}
    for k, c in CU[m].items():
        t = k.split("|")[0]
        if c.get("shots", 0) >= .9 and signal(c, "P") > 0 and (c["shots"], c["plain"]) > best.get(t, ((0, 0),))[0]: best[t] = ((c["shots"], c["plain"]), c)
    return {t: c for t, (_, c) in best.items()}
for m in ("orig", "short2", "style"):
    A = v101(m); ref = {t: KU(x["ref"]) for t, x in LABU[m].items()}; tasks = [t for t in LABU[m] if m != "short2" or t in KEEPU]; out = {"right": [], "wrong": [], "neither": [], "rule task": []}
    for t, c in picks(m).items():
        n = KU(c["new"])
        if n == A[t]: continue
        out["rule task" if m == "orig" and t in BE else "right" if n == ref[t] else "wrong" if A[t] == ref[t] else "neither"].append(t[5:])
    print(f"rule 1, {m}: version 101 has {sum(A[t] == ref[t] for t in tasks)} of {len(tasks)} right;", " | ".join(f"{w} {len(x)}: {' '.join(x)}" for w, x in out.items()))
for name, sets in (("labelled", ["orig"]), ("practice", ["short2"]), ("exact labelled", ["style"])):
    R, W = [], []
    for m in sets:
        for k, c in CU[m].items():
            t = k.split("|")[0]; j = signal(c, "J")
            if "shots" not in c or j is None or m == "orig" and t in BE: continue
            r = KU(LABU[m][t]["ref"]); n, o = KU(c["new"]) == r, KU(c["old"]) == r
            if n != o: (R if n else W).append((c["shots"], lo(c["plain"]) + SAME * lo(j), lo(c["plain"]) + SAME * lo(j) + SAME * lo(c["shots"]), j))
    a = [auc([x[i] for x in R], [x[i] for x in W]) for i in range(4)]; print(f"rule 2, {name}: U alone {a[0]:.3f} (J alone {a[3]:.3f}), P+J {a[1]:.3f}, P+J+U {a[2]:.3f} ({a[2] - a[1]:+.3f}), {len(R)} right and {len(W)} wrong rivals")
if SHOW:
    for t, c in sorted(picks("test").items(), key=lambda x: int(x[0][5:])):
        if KU(c["new"]) != KU(SUBU[t]): print(t, "short" if c["own"] else "exact", f"U {c['shots']:+.2f} P {c['plain']:+.2f} J {signal(c, 'J') or 0:+.2f}", json.dumps(SUBU[t])[:120], "->", json.dumps(c["outputs"])[:120])
