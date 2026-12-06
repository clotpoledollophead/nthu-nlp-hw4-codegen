"""E64: does V21 gain from more samples per model? Uses 7 sets of 1 greedy + 8 samples (T=1.0) per model on the 131
tasks: Seed-Coder-8B seeds default/1..6 (outputs-21/raw-21_seed-coder-8b[-sK].jsonl, 56 samples), Coder-7B
seeds 0..5 (outputs-21/raw-21_coder-7b-sK.jsonl, 48 samples).
Simulation: draw n samples per model at random (without replacement) from the pool, vote in V21 order
(Seed greedy, 7B greedy, Seed samples, 7B samples), repeat DRAWS times, report mean / sd / min / max of /131.
Adaptive: 8 samples per model first; only tasks whose winning group has <= A of 18 votes get m more per model.
"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, os, random, statistics, sys
from collections import Counter
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); O21 = ROOT / "outputs-21"
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(ROOT / "outputs-30")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text()); g = {}
src = lambda i: "".join(nb["cells"][i]["source"])
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
by_id = {r["task_id"]: r for r in g["dev_rows"] + g["train_rows"]}
DEV = {r["task_id"] for r in g["dev_rows"]}
DRAWS = 300


def load(*paths):
    d = {}
    for p in paths:
        for x in map(json.loads, open(p)):
            d[x["task_id"]] = x
    return d


seed_sets = [load(O21 / "raw-21_seed-coder-8b.jsonl")] + \
    [load(p) for k in range(1, 7) if (p := O21 / f"raw-21_seed-coder-8b-s{k}.jsonl").exists()
     and (O21 / f"results-21_seed-coder-8b-s{k}.json").exists()]
# The V3-era 7B file (outputs-7 fit) has only 2 samples on 80 tasks, so only the fresh 8-sample sets are used.
c7_sets = [load(p) for k in range(0, 6) if (p := O21 / f"raw-21_coder-7b-s{k}.jsonl").exists()
           and (O21 / f"results-21_coder-7b-s{k}.json").exists()]
TASKS = [t for t in seed_sets[0] if t in by_id and all(t in s for s in seed_sets + c7_sets)]
print(f"{len(seed_sets)} Seed sets, {len(c7_sets)} Coder-7B sets, {len(TASKS)} tasks", flush=True)

# Execute every distinct candidate once: key -> (canonical output or None, passes the hidden asserts).
cache_p = ROOT / "outputs-30/nsamp30_exec.json"
cache = json.loads(cache_p.read_text()) if cache_p.exists() else {}
pools = {}
for i, t in enumerate(TASKS):
    r = by_id[t]; inputs = g["assert_inputs"](r) or []
    sg, cg = seed_sets[0][t]["greedy"][0], c7_sets[0][t]["greedy"][0]
    ss = [a for s in seed_sets for a in s[t]["samples"]]; cs = [a for s in c7_sets for a in s[t]["samples"]]
    texts = [sg, cg] + ss + cs
    codes = [g["clean_code"](a, r) for a in texts]
    todo = [c for c in dict.fromkeys(codes) if f"{t}\n{c}" not in cache]
    if todo:
        if inputs:
            _, outs = g["run_candidates"](dict(r, inputs=inputs), todo)
            outs = [json.dumps(g["canonical"](o), sort_keys=True) if o else None for o in outs]
        else:
            outs = [None] * len(todo)
        for c, o in zip(todo, outs):
            cache[f"{t}\n{c}"] = [o, g["passes_dev"](r, c)]
    res = [cache[f"{t}\n{c}"] for c in codes]
    pools[t] = dict(inputs=bool(inputs), sg=res[0], cg=res[1], ss=res[2:2 + len(ss)], cs=res[2 + len(ss):])
    if i % 20 == 0:
        print(f"  executed {i}/{len(TASKS)}", flush=True); cache_p.write_text(json.dumps(cache))
cache_p.write_text(json.dumps(cache))


def vote(cands, has_inputs):
    if not has_inputs:
        return cands[0][1], 0
    cnt, first = Counter(o for o, _ in cands if o is not None), {}
    for j, (o, _) in enumerate(cands):
        if o is not None:
            first.setdefault(o, j)
    if not cnt:
        return cands[0][1], 0
    w = max(cnt, key=lambda o: (cnt[o], -first[o]))
    return cands[first[w]][1], cnt[w]


def score(n, rng, extra=0, thresh=-1):
    tot = dev = 0
    for t in TASKS:
        p = pools[t]
        ss, cs = rng.sample(p["ss"], n + extra), rng.sample(p["cs"], n + extra)
        ok, v = vote([p["sg"], p["cg"]] + ss[:n] + cs[:n], p["inputs"])
        if extra and v <= thresh:
            ok, _ = vote([p["sg"], p["cg"]] + ss + cs, p["inputs"])
        tot += ok; dev += ok and t in DEV
    return tot, dev


def summary(label, fn):
    rng = random.Random(2026); xs = [fn(rng) for _ in range(DRAWS)]
    a = [x[0] for x in xs]; d = [x[1] for x in xs]
    return (f"{label:44s} mean {statistics.mean(a):6.2f}  sd {statistics.pstdev(a):4.2f}  "
            f"min {min(a):3d} max {max(a):3d} | dev mean {statistics.mean(d):5.2f}")


short = {t: (len(p["ss"]), len(p["cs"])) for t, p in pools.items()
         if min(len(p["ss"]), len(p["cs"])) < max(len(p["ss"]), len(p["cs"]))}
if short:
    print("tasks with fewer samples (Seed, 7B):", short)
K = min(min(len(p["ss"]), len(p["cs"])) for p in pools.values())
L = [f"E64 V21 (Seed-Coder-8B + Coder-7B) voted score vs samples per model, {len(TASKS)} tasks, {DRAWS} random draws, "
     f"pool {K} samples per model"]
cov = sum(any(x[1] for x in [p["sg"], p["cg"]] + p["ss"] + p["cs"]) for p in pools.values())
L.append(f"coverage of the whole pool (any candidate correct): {cov}/{len(TASKS)}")
v21 = sum(vote([p["sg"], p["cg"]] + p["ss"][:8] + p["cs"][:8], p["inputs"])[0] for p in pools.values())
L.append(f"the actual V21 draw (first 8 + first 8): {v21}")
for n in (0, 2, 4, 8, 12, 16, 24, 32, 40, 48, 56):
    if n <= K:
        L.append(summary(f"{n} samples per model", lambda rng, n=n: score(n, rng)))
for thresh in (8, 11, 14):
    for extra in (8, 16, 24, 40):
        if 8 + extra <= K:
            L.append(summary(f"adaptive: 8, +{extra} if agreement <= {thresh}/18",
                             lambda rng, e=extra, th=thresh: score(8, rng, e, th)))
print("\n".join(L)); (ROOT / "outputs-30/nsamp30.log").write_text("\n".join(L) + "\n")
