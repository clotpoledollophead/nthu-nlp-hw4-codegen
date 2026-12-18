"""E170: "ponytail" coding-skill system prompt. Pools regenerated with bench21 --system ponytail
(raw-21_e170-{sc,c7}-s<seed>.jsonl) replace or join the original pools in the 53c vote.
E171 (karpathy) / E172 (tdd) use the same scorer with TAG=e171 / TAG=e172.
Usage: [TAG=e17x] e170score47.py SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys, os
TAG = os.environ.get("TAG", "e170")  # e170 ponytail, e171 karpathy, e172 tdd, e173 stepback, e174 analog
SEEDS = [int(a) for a in sys.argv[1:]]; sys.argv = sys.argv[:1]
__file__ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e138rules47.py"
exec(open(__file__).read().split("KINDS=")[0])
k1 = lambda v: J.dumps(g["canonical"](v), sort_keys=True, default=repr)
def nb(v):
    if isinstance(v, bool): return int(v)
    if isinstance(v, (list, tuple)): return [nb(x) for x in v]
    if isinstance(v, dict): return {k: nb(x) for k, x in v.items()}
    return v
def kb(v):
    try: return k1(nb(v))
    except Exception: return None
def pk(t):
    try: return kb(ast.literal_eval(t))
    except Exception: return None
PRED = {t: [pk(x) for x in v] for t, v in J.loads((ROOT / "outputs-47" / "pred153_c7b.json").read_text()).items()}
def rule_w(row, o):
    if degen(row, o, "both"): return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1
def choose(row, texts, srcw, lam):
    key = (row["task_id"], tuple(texts))
    if key not in excache: excache[key] = g["run_candidates"](row, texts)
    codes, outs = excache[key]
    cl, first = collections.defaultdict(float), {}
    for i, o in enumerate(outs):
        if not o: continue
        k = k1(o); cl[k] += rule_w(row, o) * srcw[i]; first.setdefault(k, i)
    if not cl: return codes[0]
    p = PRED[row["task_id"]]
    bon = lambda o: sum(x is not None and kb(v) == x for v, x in zip(o, p))
    return codes[first[max(cl, key=lambda k: (cl[k] + lam * bon(outs[first[k]]), -first[k]))]]
acc = collections.defaultdict(list)
P = lambda a, b, t: a[t]["greedy"] + b[t]["greedy"] + a[t]["samples"] + b[t]["samples"]  # same order as 53c
for s in SEEDS:
    sc, c7 = load(R21 / f"raw-21_v21t-sc-s{s}.jsonl"), load(R21 / f"raw-21_v21t-c7-s{s}.jsonl")
    # a model whose new pool is missing for this seed (deadline-skipped) keeps its old pool
    f_sc = R21 / os.environ.get("SC_FILE", f"raw-21_{TAG}-sc-s{{s}}.jsonl").format(s=s)  # E175: other pool names
    f_c7 = R21 / os.environ.get("C7_FILE", f"raw-21_{TAG}-c7-s{{s}}.jsonl").format(s=s)
    nsc, nc7 = load(f_sc) if f_sc.exists() else sc, load(f_c7) if f_c7.exists() else c7
    if os.environ.get("STRIP_ASSERTS"):  # E172b: drop the model's own top-level assert lines before running
        strip = lambda t: "\n".join(l for l in t.split("\n") if not l.startswith("assert "))
        nsc = {k: {f: [strip(t) for t in v[f]] for f in ("greedy", "samples")} for k, v in nsc.items()}
        nc7 = {k: {f: [strip(t) for t in v[f]] for f in ("greedy", "samples")} for k, v in nc7.items()}
    print(s, "new sc" if f_sc.exists() else "old sc", "new c7" if f_c7.exists() else "old c7", flush=True)
    res = collections.Counter()
    for tid, row in rows.items():
        pools = {"53c": P(sc, c7, tid), "swap-c7": P(sc, nc7, tid), "swap-sc": P(nsc, c7, tid),
                 "swap-both": P(nsc, nc7, tid), "add-both": P(sc, c7, tid) + P(nsc, nc7, tid)}
        for name, texts in pools.items():
            c = choose(row, texts, [1] * len(texts), 2)
            if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            res[name] += cache[(tid, c)]
        for name, d in (("greedy c7", c7), ("greedy c7-new", nc7), ("greedy sc", sc), ("greedy sc-new", nsc)):
            c = g["run_candidates"](row, d[tid]["greedy"][:1])[0][0]  # extract the code from the fenced reply
            if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            res[name] += cache[(tid, c)]
    for k, v in res.items(): acc[k].append((s, v))
    print(s, dict(res), flush=True)
b = dict(acc["53c"])
for k, v in acc.items():
    d = [x - b[s] for s, x in v]
    print("AVG", k, [x for _, x in v], round(sum(x for _, x in v) / len(v), 2),
          "vs 53c %+.2f w/l %d %d" % (sum(d) / len(d), sum(x > 0 for x in d), sum(x < 0 for x in d)))
