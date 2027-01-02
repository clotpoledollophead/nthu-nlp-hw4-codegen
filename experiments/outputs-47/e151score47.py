"""E151 scorer: re-rank 44f clusters with the base-model log-probability of the code (lp151_<model>.json).
  tie mK X     when the top two 44f clusters are within K weight, pick the one whose best member has the higher
               X = mean (per token) or sum log-prob
  lpw b        every candidate's 44f weight x exp(b * (mean_lp - best mean_lp in the pool))
Usage: e151score47.py scb|c7b SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys, math
MS, SEEDS = sys.argv[1].split(","), [int(a) for a in sys.argv[2:]]; sys.argv = sys.argv[:1]
__file__ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e138rules47.py"
exec(open(__file__).read().split("KINDS=")[0])
LP = {m: J.loads((ROOT / f"outputs-47/lp151_{m}.json").read_text()) for m in MS}
k1 = lambda v: J.dumps(g["canonical"](v), sort_keys=True, default=repr)
def rule_w(row, o):
    if degen(row, o, "both"): return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1
def lp(tid, c, kind):
    vals = [LP[m].get(tid, {}).get(c) for m in MS]
    vals = [v for v in vals if v]
    if not vals: return -1e9
    return sum((v[0] / max(1, v[1])) if kind == "mean" else v[0] for v in vals) / len(vals)
def choose(row, codes, outs, method, a, kind="mean"):
    tid = row["task_id"]; ws = [rule_w(row, o) for o in outs]
    if method == "44f": return codes[wvote(outs, ws)]
    live = [i for i, o in enumerate(outs) if o]
    if not live: return codes[0]
    if method == "lpw":
        best = max(lp(tid, codes[i], "mean") for i in live)
        ws = [w * (math.exp(a * (lp(tid, c, "mean") - best)) if o else 1) for w, c, o in zip(ws, codes, outs)]
        return codes[wvote(outs, ws)]
    cl, first = collections.defaultdict(list), {}
    for i in live:
        k = k1(outs[i]); cl[k].append(i); first.setdefault(k, i)
    W = {k: sum(ws[i] for i in m) for k, m in cl.items()}
    top = sorted(W, key=lambda k: (-W[k], first[k]))
    if len(top) > 1 and W[top[0]] - W[top[1]] <= a:
        sc = {k: max(lp(tid, codes[i], kind) for i in cl[k]) for k in top[:2]}
        b = max(top[:2], key=lambda k: (sc[k], W[k], -first[k]))
        return codes[max(cl[b], key=lambda i: lp(tid, codes[i], kind))]
    return codes[first[top[0]]]
CFG = [("44f", "44f", 0, "mean")] + [(f"tie m{m} {k}", "tie", m, k) for m in (0, 1, 2, 4) for k in ("mean", "sum")] + \
      [(f"lpw b{b}", "lpw", b, "mean") for b in (1, 3, 10)]
acc = collections.defaultdict(list)
for s in SEEDS:
    sc, c7 = load(R21 / f"raw-21_v21t-sc-s{s}.jsonl"), load(R21 / f"raw-21_v21t-c7-s{s}.jsonl")
    res = collections.Counter()
    for tid, row in rows.items():
        texts = sc[tid]["greedy"] + c7[tid]["greedy"] + sc[tid]["samples"] + c7[tid]["samples"]
        key = (tid, tuple(texts))
        if key not in excache: excache[key] = g["run_candidates"](row, texts)
        codes, outs = excache[key]
        for name, m, a, kind in CFG:
            c = choose(row, codes, outs, m, a, kind)
            if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            res[name] += cache[(tid, c)]
    for k, v in res.items(): acc[k].append((s, v))
    print(s, dict(res), flush=True)
b44 = dict(acc["44f"])
for k, v in acc.items():
    d = [x - b44[s] for s, x in v]
    print("AVG", "+".join(MS), k, [x for _, x in v], round(sum(x for _, x in v) / len(v), 2), "vs 44f %+.2f" % (sum(d) / len(d)),
          "w/l", sum(x > 0 for x in d), sum(x < 0 for x in d))
