"""E85: does the test-style evaluation set (E74 rewrites, original few-shot descriptions) predict the public LB?
Paired comparison like sel35, but every candidate comes from the rewritten tasks. Seed-Coder: V21 prompt (rwA sets);
Coder-7B: V21 prompt (rwA) vs each reasoning style (<style>-rwA). Uses every set that exists so far.
Usage: sel36.py [--seed-style STYLE]   (default: Seed-Coder on the V21 prompt)"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, random, statistics, sys
from collections import Counter
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-30")
import sel30 as S

ap = argparse.ArgumentParser(); ap.add_argument("--seed-style", default=None); a = ap.parse_args()
have = lambda tag: (S.O21 / f"results-21_{tag}.json").exists()
sets = lambda m, name: [f"{m}-{name}-s{k}" for k in range(8) if have(f"{m}-{name}-s{k}")]
seed_name = f"{a.seed_style}-rwA" if a.seed_style else "rwA"
seed_tags = sets("seed-coder-8b", seed_name)
P = {"7B v21 prompt": sets("coder-7b", "rwA")}
for st in ("plan", "tdp", "tdpe", "tdpr", "cgo", "mot", "scot", "sek", "rar"):
    if len(sets("coder-7b", f"{st}-rwA")) >= 2:
        P[f"7B {st}"] = sets("coder-7b", f"{st}-rwA")
pools = {k: S.build_pools(seed_tags, v) for k, v in P.items()}
tasks = [t for t in pools["7B v21 prompt"] if all(t in p for p in pools.values())]
corr = {t: set().union(*(S.correct_outputs(p[t]) for p in pools.values())) for t in tasks}
split = lambda c: ([x for x in c if x[1]], [x for x in c if not x[1] and x[0] == "s"], [x for x in c if not x[1] and x[0] == "c"])
rng = random.Random(2026); res = {k: [] for k in P}; per = {k: Counter() for k in P}
for _ in range(300):
    tot = Counter()
    for t in tasks:
        bg, bs, _ = split(pools["7B v21 prompt"][t]["cands"]); ps = rng.sample(bs, 8)
        for k in P:
            g, _, c = split(pools[k][t]["cands"])
            cands = [bg[0], g[1]] + ps + rng.sample(c, 8)
            if not pools[k][t]["inputs"]:
                ok = cands[0][4]
            else:
                o = S.pick(cands); ok = o is not None and o in corr[t]
            tot[k] += ok; per[k][t] += ok
    for k in P:
        res[k].append(tot[k])
L = [f"test-style tasks (E74 rewrites), Seed-Coder {seed_name} {len(seed_tags)} sets, {len(tasks)} tasks, 300 paired draws"]
for k in P:
    d = [x - y for x, y in zip(res[k], res["7B v21 prompt"])]
    se = statistics.pstdev([(per[k][t] - per["7B v21 prompt"][t]) / 300 for t in tasks]) * len(tasks) ** .5
    L.append(f"{k:16s} ({len(P[k])} sets) {statistics.mean(res[k]):7.2f} {statistics.mean(d):+6.2f} se {se:4.2f} "
             f"{sum(x > 0 for x in d):3d}/{sum(x < 0 for x in d)}")
print("\n".join(L))
open(f"/home/S115065538/nthu-nlp-hw4-codegen/outputs-34/sel36_{seed_name}.log", "w").write("\n".join(L) + "\n")
