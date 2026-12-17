"""E168: interpretation-search candidates (interp168_code_{c7,sc}.json, one greedy program per reading) added to the
53c pool with weight w (low w: they win mostly through the recalled-output bonus). Also: offline tasks where an
interpretation program passes but no pool candidate does (new coverage).
Usage: e168score47.py SEED ..."""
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
IC = {f: J.loads((ROOT / "outputs-47" / f"interp168_code_{f}.json").read_text()) for f in ("c7", "sc")}
acc = collections.defaultdict(list)
for s in SEEDS:
    sc, c7 = load(R21 / f"raw-21_v21t-sc-s{s}.jsonl"), load(R21 / f"raw-21_v21t-c7-s{s}.jsonl")
    res = collections.Counter(); newcov = []
    for tid, row in rows.items():
        base = sc[tid]["greedy"] + c7[tid]["greedy"] + sc[tid]["samples"] + c7[tid]["samples"]
        ex = {"c7": IC["c7"].get(tid, []), "sc": IC["sc"].get(tid, [])}; ex["both"] = ex["sc"] + ex["c7"]
        pools = {"53c": (base, [1] * len(base))}
        for nm in ("c7", "sc", "both"):
            for w in (0.1, 0.25, 0.5, 1):
                pools[f"+{nm} w{w}"] = (base + ex[nm], [1] * len(base) + [w] * len(ex[nm]))
        for name, (texts, srcw) in pools.items():
            c = choose(row, texts, srcw, 2)
            if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            res[name] += cache[(tid, c)]
        if s == SEEDS[0]:
            pe = any(g["passes_dev"](row, g["clean_code"](x, row)) for x in ex["both"])
            pb = any(g["passes_dev"](row, g["clean_code"](x, row)) for x in base)
            if pe and not pb: newcov.append(tid)
    for k, v in res.items(): acc[k].append((s, v))
    print(s, dict(res), "new coverage:" if s == SEEDS[0] else "", newcov if s == SEEDS[0] else "", flush=True)
b = dict(acc["53c"])
for k, v in acc.items():
    d = [x - b[s] for s, x in v]
    print("AVG", k, [x for _, x in v], round(sum(x for _, x in v) / len(v), 2),
          "vs 53c %+.2f w/l %d %d" % (sum(d) / len(d), sum(x > 0 for x in d), sum(x < 0 for x in d)))
