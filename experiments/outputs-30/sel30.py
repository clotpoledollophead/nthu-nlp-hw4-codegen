"""E68: selection rules for V21's candidates, compared on the same random draws (paired).
Pools: 1 greedy + many samples per model on the 131 labelled tasks (outputs-21/raw-21_<tag>.jsonl, sets of 8).
Each draw takes n samples per model at random; every rule votes on the same draw.
Rules (from the literature):
  plurality      V21: biggest output group, ties to the earliest candidate (Seed greedy, 7B greedy, samples)
  greedy xW      greedy answers count W votes (greedy is more accurate than a T=1.0 sample)
  seed xW        Seed-Coder's answers count W votes (weighted majority, Nitzan-Paroush)
  per-input      each test input gets its own vote; the answer list is assembled per input
  soft (SRank / MBR-exec with Hamming similarity): a group's score = sum over all candidates of the fraction of
                 inputs on which they agree with the group, so near-agreeing groups support each other
  no-None        candidates whose outputs are all None (no return) get no vote unless every candidate is like that
Usage: sel30.py [--seed-tags a,b,..] [--c7-tags a,b,..] [--n 8] [--label name]
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, json, os, random, statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); O21 = ROOT / "outputs-21"; OUT = ROOT / "outputs-30"
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(OUT)
_nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text()); g = {}
_src = lambda i: "".join(_nb["cells"][i]["source"])
exec(_src(3), g); exec(_src(9), g); exec(_src(10), g); exec(_src(12).split("\n\ndef report")[0], g)
BY_ID = {r["task_id"]: r for r in g["dev_rows"] + g["train_rows"]}
DEV = {r["task_id"] for r in g["dev_rows"]}
SEED_T1 = ["seed-coder-8b"] + [f"seed-coder-8b-s{k}" for k in range(1, 7)]
C7_T1 = [f"coder-7b-s{k}" for k in range(6)]
CACHE_P = OUT / "nsamp30_exec.json"


def load(tag):
    return {x["task_id"]: x for x in map(json.loads, open(O21 / f"raw-21_{tag}.jsonl"))}


def build_pools(seed_tags, c7_tags):
    """{task: dict(inputs, cands=[(model, is_greedy, out, per_input, ok)])}: greedy of each model's first set,
    then all samples of every set. Every distinct code is executed once (cached in nsamp30_exec.json)."""
    cache = json.loads(CACHE_P.read_text()) if CACHE_P.exists() else {}
    S, C = [load(t) for t in seed_tags], [load(t) for t in c7_tags]
    tasks = [t for t in S[0] if t in BY_ID and all(t in s for s in S + C)]
    pools, dirty = {}, False
    for t in tasks:
        r = BY_ID[t]; inputs = g["assert_inputs"](r) or []
        items = [("s", True, S[0][t]["greedy"][0]), ("c", True, C[0][t]["greedy"][0])]
        items += [("s", False, a) for s in S for a in s[t]["samples"]] + [("c", False, a) for s in C for a in s[t]["samples"]]
        codes = [g["clean_code"](a, r) for _, _, a in items]
        todo = [c for c in dict.fromkeys(codes) if f"{t}\n{c}" not in cache]
        if todo:
            dirty = True
            if inputs:
                _, outs = g["run_candidates"](dict(r, inputs=inputs), todo)
                outs = [json.dumps(g["canonical"](o), sort_keys=True) if o else None for o in outs]
            else:
                outs = [None] * len(todo)
            for c, o in zip(todo, outs):
                cache[f"{t}\n{c}"] = [o, g["passes_dev"](r, c)]
        cands = []
        for (m, gr, _), c in zip(items, codes):
            o, ok = cache[f"{t}\n{c}"]
            per = tuple(json.dumps(v, sort_keys=True) for v in json.loads(o)) if o else None
            cands.append((m, gr, o, per, ok))
        pools[t] = dict(inputs=bool(inputs), cands=cands)
    if dirty:
        CACHE_P.write_text(json.dumps(cache))
    return pools


def draw(pool, n, rng):
    gs = [c for c in pool["cands"] if c[1]]
    ss = [c for c in pool["cands"] if not c[1] and c[0] == "s"]
    cs = [c for c in pool["cands"] if not c[1] and c[0] == "c"]
    return gs + rng.sample(ss, n) + rng.sample(cs, n)


def correct_outputs(pool):
    return {c[2] for c in pool["cands"] if c[4] and c[2] is not None}


def pick(cands, w_greedy=1.0, w_seed=1.0, mode="plain", no_none=False, w_conf=None):
    """Returns the chosen output string (or the chosen candidate's index for no-input tasks)."""
    def weight(i, c):
        w = (w_greedy if c[1] else 1.0) * (w_seed if c[0] == "s" else 1.0)
        return w * (w_conf[i] if w_conf else 1.0)
    live = [(i, c) for i, c in enumerate(cands) if c[2] is not None]
    if no_none:
        keep = [(i, c) for i, c in live if any(v != "null" for v in c[3])]
        live = keep or live
    if not live:
        return None
    first = {}
    for i, c in live:
        first.setdefault(c[2], i)
    if mode == "per-input":
        k = len(live[0][1][3]); parts = []
        for j in range(k):
            sc, fj = defaultdict(float), {}
            for i, c in live:
                if len(c[3]) == k:
                    sc[c[3][j]] += weight(i, c); fj.setdefault(c[3][j], i)
            parts.append(max(sc, key=lambda v: (sc[v], -fj[v])))
        return json.dumps([json.loads(p) for p in parts], sort_keys=True)
    score = defaultdict(float)
    if mode == "plain":
        for i, c in live:
            score[c[2]] += weight(i, c)
    elif mode == "soft":
        groups = {c[2]: c[3] for _, c in live}
        for o, per in groups.items():
            for i, c in live:
                same = sum(a == b for a, b in zip(per, c[3])) / max(len(per), 1)
                score[o] += weight(i, c) * same
    return max(score, key=lambda o: (score[o], -first[o]))


def evaluate(pools, rule, cands_by_task, per_task=None):
    tot = dev = 0
    for t, pool in pools.items():
        cands = cands_by_task[t]
        if not pool["inputs"]:
            ok = cands[0][4]
        else:
            o = pick(cands, **rule)
            # Nothing ran: the notebook submits the first candidate's (empty) result; the labelled check uses
            # the first candidate's assert result, as nsamp30.py does (2 tasks whose inputs cannot be parsed).
            ok = cands[0][4] if o is None else o in correct_outputs(pool)
        tot += ok; dev += ok and t in DEV
        if per_task is not None:
            per_task[t] += ok
    return tot, dev


RULES = {
    "plurality (V21)": {},
    "greedy x1.5": dict(w_greedy=1.5), "greedy x2": dict(w_greedy=2), "greedy x3": dict(w_greedy=3),
    "greedy x4": dict(w_greedy=4), "greedy x6": dict(w_greedy=6),
    "seed x1.25": dict(w_seed=1.25), "seed x1.5": dict(w_seed=1.5), "seed x2": dict(w_seed=2),
    "seed x2.5": dict(w_seed=2.5), "seed x3": dict(w_seed=3), "seed x4": dict(w_seed=4),
    "seed x100 (7B only breaks ties)": dict(w_seed=100), "seed x2 + greedy x1.5": dict(w_seed=2, w_greedy=1.5),
    "seed x1.5 + greedy x2": dict(w_seed=1.5, w_greedy=2), "seed x1.5 + greedy x3": dict(w_seed=1.5, w_greedy=3),
    "per-input": dict(mode="per-input"), "per-input + greedy x2": dict(mode="per-input", w_greedy=2),
    "soft (SRank/MBR)": dict(mode="soft"), "soft + greedy x2": dict(mode="soft", w_greedy=2),
    "no-None": dict(no_none=True), "no-None + greedy x2": dict(no_none=True, w_greedy=2),
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed-tags", default=",".join(SEED_T1)); ap.add_argument("--c7-tags", default=",".join(C7_T1))
    ap.add_argument("--n", type=int, default=8); ap.add_argument("--draws", type=int, default=300)
    ap.add_argument("--label", default="T1.0")
    a = ap.parse_args()
    pools = build_pools(a.seed_tags.split(","), a.c7_tags.split(","))
    rng = random.Random(2026)
    draws = [{t: draw(p, a.n, rng) for t, p in pools.items()} for _ in range(a.draws)]
    pt = {name: Counter() for name in RULES}
    res = {name: [evaluate(pools, rule, d, pt[name]) for d in draws] for name, rule in RULES.items()}
    # Seed-Coder alone (its greedy + n samples), the 7B candidates removed.
    pt["Seed-Coder alone"] = Counter()
    res["Seed-Coder alone"] = [evaluate(pools, {}, {t: [c for c in d[t] if c[0] == "s"] for t in d}, pt["Seed-Coder alone"])
                               for d in draws]
    base = [x[0] for x in res["plurality (V21)"]]
    L = [f"E68 selection rules, pools {a.label}: Seed {a.seed_tags} | 7B {a.c7_tags}; n={a.n} samples per model, "
         f"{a.draws} paired draws, {len(pools)} tasks",
         f"{'rule':32s} {'mean':>7s} {'sd':>5s} {'diff':>6s} {'se':>5s} {'better/worse draws':>19s} {'dev':>6s} "
         f"{'task-se':>7s} {'tasks +/-':>9s}",
         "  se = sampling noise only (paired draws); task-se = uncertainty from which tasks were drawn "
         "(sqrt(131) x sd of the per-task gain); tasks +/- = tasks the rule wins / loses more often than V21"]
    for name, xs in res.items():
        tot = [x[0] for x in xs]; d = [u - v for u, v in zip(tot, base)]
        se = statistics.pstdev(d) / len(d) ** 0.5
        gain = [(pt[name][t] - pt["plurality (V21)"][t]) / a.draws for t in pools]
        tse = statistics.pstdev(gain) * len(gain) ** 0.5
        L.append(f"{name:32s} {statistics.mean(tot):7.2f} {statistics.pstdev(tot):5.2f} {statistics.mean(d):+6.2f} "
                 f"{se:5.2f} {sum(x > 0 for x in d):9d}/{sum(x < 0 for x in d):<9d} {statistics.mean(x[1] for x in xs):6.2f} "
                 f"{tse:7.2f} {sum(x > 0.05 for x in gain):4d}/{sum(x < -0.05 for x in gain):<4d}")
    print("\n".join(L))
    with open(OUT / "sel30.log", "a") as f:
        f.write("\n".join(L) + "\n\n")
