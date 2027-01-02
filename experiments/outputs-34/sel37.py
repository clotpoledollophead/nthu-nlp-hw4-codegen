"""E85-E89: paired comparison of every prompt style, per model, on the test-style tasks (E74 rewrites, original
few-shot descriptions) and on the original 131 tasks. Each rule = (Seed-Coder prompt, Coder-7B prompt); 18 candidates
(each model: greedy of its first set + 8 samples drawn from all its sets). A model on the V21 prompt reuses the same
draw in every rule, so all rules are paired with V21 (both models on the V21 prompt). 300 draws.
Usage: sel37.py rw|orig"""
# Generative AI usage: written with help from Claude (Anthropic).
import random, statistics, sys
from collections import Counter
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-30")
import sel30 as S

RW = sys.argv[1] == "rw"
have = lambda tag: (S.O21 / f"results-21_{tag}.json").exists()


def tags(m, st):
    if st == "v21":
        if RW:
            return [f"{m}-rwA-s{k}" for k in range(8) if have(f"{m}-rwA-s{k}")]
        return S.SEED_T1 if m == "seed-coder-8b" else S.C7_T1
    suf = "-rwA" if RW else ""
    return [f"{m}-{st}{suf}-s{k}" for k in range(8) if have(f"{m}-{st}{suf}-s{k}")]


STYLES = ["scot", "plan", "cgo", "tdp", "tdpe", "tdpr", "mot", "sek", "rar"]
seed_st = ["v21"] + [s for s in STYLES if len(tags("seed-coder-8b", s)) >= 2]
c7_st = ["v21"] + [s for s in STYLES if len(tags("coder-7b", s)) >= 2]
rules = [("v21", "v21")] + [("v21", c) for c in c7_st[1:]] + [(s, "v21") for s in seed_st[1:]] \
        + [(s, s) for s in seed_st[1:] if s in c7_st]
pools = {r: S.build_pools(tags("seed-coder-8b", r[0]), tags("coder-7b", r[1])) for r in rules}
tasks = [t for t in pools[("v21", "v21")] if all(t in p for p in pools.values())]
corr = {t: set().union(*(S.correct_outputs(p[t]) for p in pools.values())) for t in tasks}


def parts(pool, m):
    c = [x for x in pool["cands"] if x[0] == m]
    return [x for x in c if x[1]][0], [x for x in c if not x[1]]


rng = random.Random(2026); res = {r: [] for r in rules}; per = {r: Counter() for r in rules}
for _ in range(300):
    tot = Counter()
    for t in tasks:
        drawn = {}
        for r in rules:
            for m, st in (("s", r[0]), ("c", r[1])):
                if (m, st) not in drawn:
                    g, smp = parts(pools[r][t], m); drawn[(m, st)] = (g, rng.sample(smp, 8))
        for r in rules:
            (sg, ss), (cg, cs) = drawn[("s", r[0])], drawn[("c", r[1])]
            cands = [sg, cg] + ss + cs
            if not pools[r][t]["inputs"]:
                ok = cands[0][4]
            else:
                o = S.pick(cands); ok = o is not None and o in corr[t]
            tot[r] += ok; per[r][t] += ok
    for r in rules:
        res[r].append(tot[r])
B = ("v21", "v21")
L = [f"{'test-style' if RW else 'original'} tasks, {len(tasks)} tasks, 300 paired draws; rule = Seed-Coder prompt / Coder-7B prompt (sets)"]
for r in rules:
    d = [x - y for x, y in zip(res[r], res[B])]
    se = statistics.pstdev([(per[r][t] - per[B][t]) / 300 for t in tasks]) * len(tasks) ** .5
    n = f"{len(tags('seed-coder-8b', r[0]))}/{len(tags('coder-7b', r[1]))}"
    L.append(f"{r[0]:5s} / {r[1]:5s} ({n:5s}) {statistics.mean(res[r]):7.2f} {statistics.mean(d):+6.2f} se {se:4.2f} "
             f"{sum(x > 0 for x in d):3d}/{sum(x < 0 for x in d)}")
print("\n".join(L))
open(f"/home/S115065538/nthu-nlp-hw4-codegen/outputs-34/sel37_{sys.argv[1]}.log", "w").write("\n".join(L) + "\n")
