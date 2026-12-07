"""E90: do the offline task sets rank the versions with known public scores correctly?
E91: samples per model (8 / 16 / 24 / 32) with the V21 prompt.
Rebuilds each version's candidates on the test-style tasks (rw) or the original tasks (orig) and compares it with V21
over 300 paired draws (a model whose candidates are unchanged reuses the same draw).
Usage: sel38.py rw|orig"""
# Generative AI usage: written with help from Claude (Anthropic).
import random, statistics, sys
from collections import Counter
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-30")
import sel30 as S

RW = sys.argv[1] == "rw"
have = lambda tag: (S.O21 / f"results-21_{tag}.json").exists()
sets = lambda m, name: [f"{m}-{name}-s{k}" for k in range(8) if have(f"{m}-{name}-s{k}")]
SEED, C7 = ("seed-coder-8b", "coder-7b")
if RW:
    P = {"seed v21": sets(SEED, "rwA"), "7b v21": sets(C7, "rwA"), "seed v26": sets(SEED, "rwB"),
         "7b v26": sets(C7, "rwB"), "seed T0.7": sets(SEED, "T07p95-rwA"), "7b plan": sets(C7, "plan-rwA"),
         "7b tdp": sets(C7, "tdp-rwA")}
else:
    P = {"seed v21": S.SEED_T1, "7b v21": S.C7_T1, "seed T0.7": sets(SEED, "T0.7"),
         "7b plan": sets(C7, "plan"), "7b tdp": sets(C7, "tdp")}
P = {k: v for k, v in P.items() if len(v) >= 1}
print({k: len(v) for k, v in P.items()})
# version: (Seed-Coder candidates, Coder-7B candidates, samples per model, Seed-Coder vote weight, public LB)
V = {"v21": ("seed v21", "7b v21", 8, 1.0, 0.8950), "v25b (Seed x1.5)": ("seed v21", "7b v21", 8, 1.5, 0.8950),
     "v22 (Seed T0.7)": ("seed T0.7", "7b v21", 8, 1.0, 0.8700), "v26 (test-style shots)": ("seed v26", "7b v26", 8, 1.0, 0.8650),
     "v27 (7B plan)": ("seed v21", "7b plan", 8, 1.0, None), "v28 (7B TDP)": ("seed v21", "7b tdp", 8, 1.0, 0.8650)}
for n in (16, 24, 32):
    V[f"v21, {n} samples each"] = ("seed v21", "7b v21", n, 1.0, None)
V = {k: v for k, v in V.items() if v[0] in P and v[1] in P}
pairs = {(v[0], v[1]) for v in V.values()}
pools = {}
for sk, ck in pairs:
    pools[(sk, ck)] = S.build_pools(P[sk], P[ck])
tasks = [t for t in pools[("seed v21", "7b v21")] if all(t in p for p in pools.values())]
corr = {t: set().union(*(S.correct_outputs(p[t]) for p in pools.values())) for t in tasks}


def parts(pool, m):
    c = [x for x in pool["cands"] if x[0] == m]
    return [x for x in c if x[1]][0], [x for x in c if not x[1]]


rng = random.Random(2026); res = {k: [] for k in V}; per = {k: Counter() for k in V}
for _ in range(300):
    tot = Counter()
    for t in tasks:
        drawn = {}
        for k, (sk, ck, n, w, _) in V.items():
            for m, key in (("s", sk), ("c", ck)):
                if key not in drawn:
                    g, smp = parts(pools[(sk, ck)][t], m)
                    drawn[key] = (g, rng.sample(smp, min(32, len(smp))))
        for k, (sk, ck, n, w, _) in V.items():
            (sg, ss), (cg, cs) = drawn[sk], drawn[ck]
            if len(ss) < n or len(cs) < n:
                continue
            cands = [sg, cg] + ss[:n] + cs[:n]
            if not pools[(sk, ck)][t]["inputs"]:
                ok = cands[0][4]
            else:
                o = S.pick(cands, w_seed=w); ok = o is not None and o in corr[t]
            tot[k] += ok; per[k][t] += ok
    for k in V:
        res[k].append(tot[k])
B = "v21"
L = [f"{'test-style' if RW else 'original'} tasks, {len(tasks)} tasks, 300 paired draws; sets: "
     + ", ".join(f"{k} {len(v)}" for k, v in P.items())]
L.append(f"{'version':26s} {'mean':>7s} {'vs v21':>7s} {'se':>5s} {'+/-':>8s}  public (vs v21 x 131)")
for k, (sk, ck, n, w, lb) in V.items():
    d = [x - y for x, y in zip(res[k], res[B])]
    se = statistics.pstdev([(per[k][t] - per[B][t]) / 300 for t in tasks]) * len(tasks) ** .5
    pub = f"{lb:.4f} ({(lb - 0.8950) * 131:+.1f})" if lb else "—"
    L.append(f"{k:26s} {statistics.mean(res[k]):7.2f} {statistics.mean(d):+7.2f} {se:5.2f} "
             f"{sum(x > 0 for x in d):3d}/{sum(x < 0 for x in d):<4d} {pub}")
print("\n".join(L))
open(f"/home/S115065538/nthu-nlp-hw4-codegen/outputs-34/sel38_{sys.argv[1]}.log", "w").write("\n".join(L) + "\n")
import json  # per-task mean correctness of every version (for reweighting, E92)
json.dump({k: {t: per[k][t] / 300 for t in tasks} for k in V},
          open(f"/home/S115065538/nthu-nlp-hw4-codegen/outputs-34/sel38_{sys.argv[1]}_pertask.json", "w"))
