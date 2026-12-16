"""E152 scorer: a base model (scb = Seed-Coder-8B-Base, c7b = Qwen2.5-Coder-7B) alone, as partner and as third model, with/without the 44f
rules. Offline 131 tasks, E120 seed numbers. Usage: e152score47.py scb|c7b SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys
B, SEEDS = sys.argv[1], [int(a) for a in sys.argv[2:]]; sys.argv = sys.argv[:1]
__file__ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e138rules47.py"
exec(open(__file__).read().split("KINDS=")[0])
def rule_w(row, o):
    if degen(row, o, "both"): return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1
def choose(row, texts, mw, rules):
    key = (row["task_id"], tuple(texts))
    if key not in excache: excache[key] = g["run_candidates"](row, texts)
    codes, outs = excache[key]
    i = wvote(outs, [w * (rule_w(row, o) if rules else 1) for w, o in zip(mw, outs)]); return codes[i]
def pool(*ms):
    return lambda tid: [a for m in ms for a in m[tid]["greedy"]] + [a for m in ms for a in m[tid]["samples"]]
acc = collections.defaultdict(list)
for s in SEEDS:
    sc, c7, gr = [load(R21 / f"raw-21_{t}-s{s}.jsonl") for t in ("v21t-sc", "v21t-c7", f"e152-{B}")]
    cfg = {"V21": (pool(sc, c7), False), "44f": (pool(sc, c7), True), "gr alone": (pool(gr), False),
           "Seed+gr": (pool(sc, gr), False), "44f Seed+gr": (pool(sc, gr), True), "gr+7B": (pool(gr, c7), False),
           "44f gr+7B": (pool(gr, c7), True), "gr+Seed": (pool(gr, sc), False), "44f gr+Seed": (pool(gr, sc), True),
           "V21+gr": (pool(sc, c7, gr), False), "44f+gr": (pool(sc, c7, gr), True)}
    res = collections.Counter(); gre = 0
    for tid, row in rows.items():
        for name, (f, rules) in cfg.items():
            t = f(tid); c = choose(row, t, [1] * len(t), rules)
            if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            res[name] += cache[(tid, c)]
    for k, v in res.items(): acc[k].append(v)
    print(s, dict(res), flush=True)
for k, v in acc.items():
    b, b44 = acc["V21"], acc["44f"]
    print("AVG", k, v, round(sum(v) / len(v), 2), "vs V21 %+.2f" % (sum(x - y for x, y in zip(v, b)) / len(v)),
          "| vs 44f %+.2f" % (sum(x - y for x, y in zip(v, b44)) / len(v)),
          "w/l vs 44f", sum(x > y for x, y in zip(v, b44)), sum(x < y for x, y in zip(v, b44)))
