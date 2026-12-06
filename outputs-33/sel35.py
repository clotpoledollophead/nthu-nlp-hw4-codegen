"""E84: paired comparison of Coder-7B prompts, Seed-Coder always on V21's prompt (greedy + 8 original samples).
Coder-7B: greedy of the first set + 8 samples drawn from all sets of that prompt. 300 draws, 131 tasks."""
# Generative AI usage: written with help from Claude (Anthropic).
import random, statistics, sys
from collections import Counter
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-30")
import sel30 as S

P = {"orig (v21)": S.C7_T1, "plan (v27)": ["coder-7b-plan-s0", "coder-7b-plan-s1"],
     "tdp s0-1 (v28)": ["coder-7b-tdp-s0", "coder-7b-tdp-s1"], "tdp s2-3": ["coder-7b-tdp-s2", "coder-7b-tdp-s3"],
     "tdp s0-3": [f"coder-7b-tdp-s{k}" for k in range(4)], "tdpe": ["coder-7b-tdpe-s0", "coder-7b-tdpe-s1"],
     "tdpr": ["coder-7b-tdpr-s0", "coder-7b-tdpr-s1"]}
pools = {k: S.build_pools(S.SEED_T1, v) for k, v in P.items()}
tasks = [t for t in pools["orig (v21)"] if all(t in p for p in pools.values())]
corr = {t: set().union(*(S.correct_outputs(p[t]) for p in pools.values())) for t in tasks}
split = lambda c: ([x for x in c if x[1]], [x for x in c if not x[1] and x[0] == "s"], [x for x in c if not x[1] and x[0] == "c"])
rng = random.Random(2026); res = {k: [] for k in list(P) + ["tdp s0-3, 7B 16"]}; per = {k: Counter() for k in res}
for _ in range(300):
    tot = Counter()
    for t in tasks:
        bg, bs, _ = split(pools["orig (v21)"][t]["cands"]); ps = rng.sample(bs, 8)
        for k in P:
            g, _, c = split(pools[k][t]["cands"])
            sets = {k: [bg[0], g[1]] + ps + rng.sample(c, 8)}
            if k == "tdp s0-3":
                sets["tdp s0-3, 7B 16"] = [bg[0], g[1]] + ps + rng.sample(c, 16)
            for r, cands in sets.items():
                if not pools[k][t]["inputs"]:
                    ok = cands[0][4]
                else:
                    o = S.pick(cands); ok = o is not None and o in corr[t]
                tot[r] += ok; per[r][t] += ok
    for r in res:
        res[r].append(tot[r])
L = [f"Coder-7B prompt comparison, Seed-Coder on V21's prompt, {len(tasks)} tasks, 300 paired draws"]
for r in res:
    d = [x - y for x, y in zip(res[r], res["orig (v21)"])]
    se = statistics.pstdev([(per[r][t] - per["orig (v21)"][t]) / 300 for t in tasks]) * len(tasks) ** .5
    L.append(f"{r:18s} {statistics.mean(res[r]):7.2f} {statistics.mean(d):+6.2f} se {se:4.2f} {sum(x > 0 for x in d):3d}/{sum(x < 0 for x in d)}")
print("\n".join(L)); open("/home/S115065538/nthu-nlp-hw4-codegen/outputs-33/sel35.log", "w").write("\n".join(L) + "\n")
