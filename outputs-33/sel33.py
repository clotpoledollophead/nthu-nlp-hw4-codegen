"""E80: combinations of the existing prompt-style pools (no new generation). Paired with V28's rule
(Seed-Coder original prompt greedy + 8, Coder-7B TDP greedy + 8), 300 draws on the 131 labelled tasks."""
# Generative AI usage: written with help from Claude (Anthropic).
import random, statistics, sys
from collections import Counter
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-30")
import sel30 as S

base = S.build_pools(S.SEED_T1, S.C7_T1)
sty = {r: S.build_pools([f"seed-coder-8b-{r}-s0", f"seed-coder-8b-{r}-s1"], [f"coder-7b-{r}-s0", f"coder-7b-{r}-s1"])
       for r in ("tdp", "plan", "cgo", "mot", "scot")}
tasks = [t for t in base if all(t in p for p in sty.values())]
correct = {t: S.correct_outputs(base[t]).union(*(S.correct_outputs(p[t]) for p in sty.values())) for t in tasks}


def split(pool):
    c = pool["cands"]
    return ([x for x in c if x[1]], [x for x in c if not x[1] and x[0] == "s"], [x for x in c if not x[1] and x[0] == "c"])


def judge(t, cands, **kw):
    if not base[t]["inputs"]:
        return cands[0][4]
    o = S.pick(cands, **kw)
    return False if o is None else o in correct[t]


rng = random.Random(2026)
res = Counter(); per = {}
rules = None
for _ in range(300):
    for t in tasks:
        bg, bs, bc = split(base[t])
        G, SS, C = {}, {}, {}
        for r, p in sty.items():
            G[r], SS[r], C[r] = split(p[t])
        ps, pc = rng.sample(bs, 16), rng.sample(bc, 16)
        c16 = {r: rng.sample(C[r], 16) for r in sty}
        sgt = [x for x in G["tdp"] if x[0] == "s"]; cg = {r: [x for x in G[r] if x[0] == "c"] for r in sty}
        v28 = [bg[0]] + cg["tdp"][:1] + ps[:8] + c16["tdp"][:8]
        sets = {
            "v21": bg + ps[:8] + pc[:8],
            "v28 (7B tdp)": v28,
            "7B first": cg["tdp"][:1] + [bg[0]] + c16["tdp"][:8] + ps[:8],
            "7B tdp 16": v28 + c16["tdp"][8:],
            "Seed 16 + 7B tdp 8": v28 + ps[8:],
            "Seed 16 + 7B tdp 16": v28 + ps[8:] + c16["tdp"][8:],
            "7B tdp8 + plan8": v28 + cg["plan"][:1] + c16["plan"][:8],
            "7B tdp8 + cgo8": v28 + cg["cgo"][:1] + c16["cgo"][:8],
            "7B tdp4 + plan4": [bg[0]] + cg["tdp"][:1] + ps[:8] + c16["tdp"][:4] + c16["plan"][:4],
            "v28 + 7B orig 8": v28 + pc[:8],
            "v28 + Seed tdp 8": v28 + rng.sample(SS["tdp"], 8),
            "v28 Seed w1.5": ("w", v28),
            "7B tdp+plan+cgo 8 each": v28 + c16["plan"][:8] + c16["cgo"][:8],
        }
        rules = rules or list(sets)
        for r, c in sets.items():
            ok = judge(t, c[1], w_seed=1.5) if isinstance(c, tuple) else judge(t, c)
            res[(r, _)] += ok; per.setdefault(r, Counter())[t] += ok
print(f"{len(tasks)} tasks, 300 paired draws; compared with v28")
for r in rules:
    a = [res[(r, k)] for k in range(300)]; b = [res[("v28 (7B tdp)", k)] for k in range(300)]
    d = [x - y for x, y in zip(a, b)]
    se = statistics.pstdev([(per[r][t] - per["v28 (7B tdp)"][t]) / 300 for t in tasks]) * len(tasks) ** .5
    print(f"{r:24s} {statistics.mean(a):7.2f} {statistics.mean(d):+6.2f} se {se:4.2f} {sum(x > 0 for x in d):3d}/{sum(x < 0 for x in d)}")
