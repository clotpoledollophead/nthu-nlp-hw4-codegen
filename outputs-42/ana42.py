"""E94 analysis: does repairing every crashing candidate help V21's vote?
Same paired draws as sel38 (V21 candidates: each model's greedy answer + 8 samples, 300 draws). Every crashing candidate
is replaced, at its own position, by its repair (repairs42_<model>_<set>.json, made by rep42.py). Rules:
  v21                      plain vote, crashers have no vote
  repair if nothing runs   crashers are repaired only when all 18 crash (close to V24/25a, which samples 9 repairs)
  repair all crashers      every crasher is replaced by its repair
  repair on low agreement  only on tasks where the biggest group has at most 8 of 18 (before the repair)
Usage: ana42.py orig|rwA|rwD"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-30")
import sel30 as S

ST = sys.argv[1]; OUT = Path("/home/S115065538/nthu-nlp-hw4-codegen/outputs-42")
BAD_RWD = {"MBPP/574", "MBPP/796", "MBPP/782", "MBPP/787"}
SEED, C7 = "seed-coder-8b", "coder-7b"
sets = lambda m: [f"{m}-{ST}-s{k}" for k in range(8) if (S.O21 / f"results-21_{m}-{ST}-s{k}.json").exists()]
tags = {"s": S.SEED_T1, "c": S.C7_T1} if ST == "orig" else {"s": sets(SEED), "c": sets(C7)}
rep = {m: json.loads((OUT / f"repairs42_{M}_{ST}.json").read_text()) for m, M in (("s", SEED), ("c", C7))}
cache = json.loads(S.CACHE_P.read_text())
RC = OUT / f"ana42_exec_{ST}.json"
rcache = json.loads(RC.read_text()) if RC.exists() else {}
raw = {m: [S.load(t) for t in ts] for m, ts in tags.items()}
tasks = [t for t in raw["s"][0] if t in S.BY_ID and all(t in x for v in raw.values() for x in v)
         and not (ST == "rwD" and t in BAD_RWD)]


def cand(m, gr, out, ok):
    per = tuple(json.dumps(v, sort_keys=True) for v in json.loads(out)) if out else None
    return (m, gr, out, per, ok)


pools, stats = {}, Counter()
for t in tasks:
    r = S.BY_ID[t]; inputs = S.g["assert_inputs"](r) or []
    items = []
    for m in ("s", "c"):
        items.append((m, True, raw[m][0][t]["greedy"][0]))
    for m in ("s", "c"):
        items += [(m, False, a) for x in raw[m] for a in x[t]["samples"]]
    base, fixed = [], []
    todo = {}
    for m, gr, a in items:
        code = S.g["clean_code"](a, r)
        o, ok = cache[f"{t}\n{code}"]
        base.append(cand(m, gr, o, ok))
        fx = None
        if inputs and o is None:
            stats["crashers"] += 1
            ra = rep[m].get(t, {}).get(code)
            if ra is not None:
                stats["found"] += 1
                fx = S.g["clean_code"](ra, r)
                if f"{t}\n{fx}" not in rcache:
                    todo[fx] = 1
        fixed.append(fx)
    if todo:
        _, outs = S.g["run_candidates"](dict(r, inputs=inputs), list(todo))
        for c, o in zip(todo, outs):
            rcache[f"{t}\n{c}"] = [json.dumps(S.g["canonical"](o), sort_keys=True) if o else None, S.g["passes_dev"](r, c)]
    rep_c = []
    for b, fx in zip(base, fixed):
        if fx is None:
            rep_c.append(b)
        else:
            o, ok = rcache[f"{t}\n{fx}"]
            stats["runs after repair"] += o is not None; stats["correct after repair"] += ok
            rep_c.append(cand(b[0], b[1], o, ok))
    pools[t] = dict(inputs=bool(inputs), base=base, rep=rep_c)
RC.write_text(json.dumps(rcache))
corr = {t: S.correct_outputs(dict(cands=p["base"])) | S.correct_outputs(dict(cands=p["rep"])) for t, p in pools.items()}

RULES = ["v21", "repair if nothing runs", "repair all crashers", "repair on low agreement"]
rng = random.Random(2026); res = {k: [] for k in RULES}; per = {k: Counter() for k in RULES}
for _ in range(300):
    tot = Counter()
    for t, p in pools.items():
        idx = {m: [i for i, c in enumerate(p["base"]) if c[0] == m and not c[1]] for m in "sc"}
        pick_i = [0, 1] + rng.sample(idx["s"], 8) + rng.sample(idx["c"], 8)
        b = [p["base"][i] for i in pick_i]; f = [p["rep"][i] for i in pick_i]
        n = Counter(c[2] for c in b if c[2] is not None)
        low = (max(n.values()) if n else 0) <= 8
        sets_ = {"v21": b, "repair if nothing runs": f if not n else b, "repair all crashers": f,
                 "repair on low agreement": f if low else b}
        for k, cands in sets_.items():
            if not p["inputs"]:
                ok = cands[0][4]
            else:
                o = S.pick(cands); ok = cands[0][4] if o is None else o in corr[t]
            tot[k] += ok; per[k][t] += ok
    for k in RULES:
        res[k].append(tot[k])

L = [f"E94 repair every crasher, set {ST}: {len(pools)} tasks, 300 paired draws; pool: {stats['crashers']} crashing "
     f"candidates, {stats['found']} with a repair, {stats['runs after repair']} run after repair, "
     f"{stats['correct after repair']} correct after repair"]
L.append(f"{'rule':26s} {'mean':>7s} {'vs v21':>7s} {'se':>5s} {'+/-':>8s}")
for k in RULES:
    d = [x - y for x, y in zip(res[k], res["v21"])]
    se = statistics.pstdev([(per[k][t] - per["v21"][t]) / 300 for t in pools]) * len(pools) ** .5
    L.append(f"{k:26s} {statistics.mean(res[k]):7.2f} {statistics.mean(d):+7.2f} {se:5.2f} "
             f"{sum(x > 0 for x in d):3d}/{sum(x < 0 for x in d):<4d}")
    moved = sorted(((per[k][t] - per["v21"][t]) / 300, t) for t in pools if per[k][t] != per["v21"][t])
    if k != "v21" and moved:
        L.append("    tasks: " + ", ".join(f"{t} {gn:+.2f}" for gn, t in moved if abs(gn) >= 0.1))
print("\n".join(L)); (OUT / f"ana42_{ST}.log").write_text("\n".join(L) + "\n")
