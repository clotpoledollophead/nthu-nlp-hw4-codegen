"""E167: SpecFix (arXiv 2505.07270) validation and vote. For each task whose description spec167.py rewrote, the
regenerated pool (raw-21_e167-{sc,c7}-s<seed>.jsonl) is compared with the original pool:
  SE  = entropy of the 44f cluster weights;  EC = weighted mean over clusters of the fraction of the base model's
  confident recalled outputs (pred160_c7b_lp.json, min token lp > -0.5) a cluster matches (None if none).
  SpecFix accepts the repair if SE' < SE and EC' >= EC.
Pools for the 53c vote: 53c | new-acc (new pool for accepted tasks) | new-all (every rewritten task) | add-acc / add-all
(old + new pools).
Usage: e167score47.py SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys, os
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
import math
def lit(t):
    try: return kb(ast.literal_eval(t))
    except Exception: return None
CONF = {t: {j: lit(x[0]) for j, x in enumerate(v) if x[3] > -0.5 and lit(x[0]) is not None}
        for t, v in J.loads((ROOT / "outputs-47" / "pred160_c7b_lp.json").read_text()).items()}
def stats(row, texts):
    key = (row["task_id"], tuple(texts))
    if key not in excache: excache[key] = g["run_candidates"](row, texts)
    codes, outs = excache[key]
    cl, rep = collections.defaultdict(float), {}
    for o in outs:
        if not o: continue
        k = k1(o); cl[k] += rule_w(row, o); rep.setdefault(k, o)
    tot = sum(cl.values())
    se = -sum(w / tot * math.log(w / tot) for w in cl.values()) if tot else 0.0
    c = CONF.get(row["task_id"], {})
    ec = (sum(cl[k] * sum(j < len(rep[k]) and kb(rep[k][j]) == v for j, v in c.items()) / len(c) for k in cl) / tot
          if c and tot else None)
    return se, ec
acc = collections.defaultdict(list)
for s in SEEDS:
    sc, c7 = load(R21 / f"raw-21_v21t-sc-s{s}.jsonl"), load(R21 / f"raw-21_v21t-c7-s{s}.jsonl")
    nsc, nc7 = load(R21 / f"raw-21_e167-sc-s{s}.jsonl"), load(R21 / f"raw-21_e167-c7-s{s}.jsonl")
    rw = J.loads((ROOT / "outputs-47" / f"spec167_rw_s{s}.json").read_text())
    res = collections.Counter()
    for tid, row in rows.items():
        base = sc[tid]["greedy"] + c7[tid]["greedy"] + sc[tid]["samples"] + c7[tid]["samples"]
        new = nsc[tid]["greedy"] + nc7[tid]["greedy"] + nsc[tid]["samples"] + nc7[tid]["samples"]
        pools = {"53c": base, "new-acc": base, "new-all": base, "add-acc": base, "add-all": base}
        if tid in rw:
            res["rewritten"] += 1
            se, ec = stats(row, base); se2, ec2 = stats(row, new)
            accept = se2 < se and (ec is None or (ec2 is not None and ec2 >= ec))
            res["accepted"] += accept
            pools["new-all"] = new; pools["add-all"] = base + new
            if accept: pools["new-acc"] = new; pools["add-acc"] = base + new
        for name, texts in pools.items():
            c = choose(row, texts, [1] * len(texts), 2)
            if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            res[name] += cache[(tid, c)]
        if tid in rw:
            a = cache[(tid, choose(row, base, [1] * len(base), 2))]; b = cache[(tid, choose(row, new, [1] * len(new), 2))]
            res["rw: old ok new bad"] += a and not b; res["rw: old bad new ok"] += b and not a
    for k, v in res.items(): acc[k].append((s, v))
    print(s, dict(res), flush=True)
b = dict(acc["53c"])
for k, v in acc.items():
    d = [x - b[s] for s, x in v]
    print("AVG", k, [x for _, x in v], round(sum(x for _, x in v) / len(v), 2),
          "vs 53c %+.2f w/l %d %d" % (sum(d) / len(d), sum(x > 0 for x in d), sum(x < 0 for x in d)))
