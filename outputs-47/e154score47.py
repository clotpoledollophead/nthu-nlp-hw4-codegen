"""E154: combine E152 (Qwen2.5-Coder-7B base as generator) and E153 (its "assert f(args) == " completions as votes).
Pools (all with the 44f rules):
  44f            Seed + 7B-Instruct                                   (2 models)
  44f+pred L     Seed + 7B-Instruct, + L per call matching 7B-Base    (3 models)
  SB             Seed + 7B-Base generations                           (2 models)
  SB+pred L      Seed + 7B-Base generations + 7B-Base predictions     (2 models)
  S7B+pred L     Seed + 7B-Instruct + 7B-Base generations + predictions (3 models)
Usage: e154score47.py SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys
SEEDS = [int(a) for a in sys.argv[1:]]; sys.argv = sys.argv[:1]
__file__ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e138rules47.py"
exec(open(__file__).read().split("KINDS=")[0])
k1 = lambda v: J.dumps(g["canonical"](v), sort_keys=True, default=repr)
PRED = J.loads((ROOT / "outputs-47/pred153_c7b.json").read_text())
def parse(t):
    try: return k1(ast.literal_eval(t))
    except Exception: return None
P = {tid: [parse(PRED[tid][j]) for j in range(len(row["inputs"]))] for tid, row in rows.items()}
def rule_w(row, o):
    if degen(row, o, "both"): return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1
def choose(row, texts, lam):
    key = (row["task_id"], tuple(texts))
    if key not in excache: excache[key] = g["run_candidates"](row, texts)
    codes, outs = excache[key]
    ws = [rule_w(row, o) for o in outs]
    cl, first = collections.defaultdict(float), {}
    for i, (o, w) in enumerate(zip(outs, ws)):
        if not o: continue
        k = k1(o); cl[k] += w; first.setdefault(k, i)
    if not cl: return codes[0]
    pr = P[row["task_id"]]
    bonus = lambda i: sum(p is not None and k1(v) == p for v, p in zip(outs[i], pr))
    b = max(cl, key=lambda k: (cl[k] + lam * bonus(first[k]), -first[k]))
    return codes[first[b]]
def pool(*ms):
    return lambda tid: [a for m in ms for a in m[tid]["greedy"]] + [a for m in ms for a in m[tid]["samples"]]
acc = collections.defaultdict(list)
for s in SEEDS:
    sc, c7, cb = [load(R21 / f"raw-21_{t}-s{s}.jsonl") for t in ("v21t-sc", "v21t-c7", "e152-c7b")]
    cfg = [("44f", pool(sc, c7), 0)] + [(f"44f+pred L{l}", pool(sc, c7), l) for l in (1, 2, 3)] + \
          [("SB", pool(sc, cb), 0)] + [(f"SB+pred L{l}", pool(sc, cb), l) for l in (1, 2, 3)] + \
          [("S7B", pool(sc, c7, cb), 0)] + [(f"S7B+pred L{l}", pool(sc, c7, cb), l) for l in (1, 2, 3)]
    res = collections.Counter()
    for tid, row in rows.items():
        for name, f, lam in cfg:
            c = choose(row, f(tid), lam)
            if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            res[name] += cache[(tid, c)]
    for k, v in res.items(): acc[k].append((s, v))
    print(s, dict(res), flush=True)
b44 = dict(acc["44f"])
for k, v in acc.items():
    d = [x - b44[s] for s, x in v]
    print("AVG", k, [x for _, x in v], round(sum(x for _, x in v) / len(v), 2), "vs 44f %+.2f" % (sum(d) / len(d)),
          "w/l", sum(x > 0 for x in d), sum(x < 0 for x in d))
