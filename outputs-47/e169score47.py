"""E169: Universal Self-Consistency picks (usc169_s<seed>.json: Seed-Coder-8B-Instruct letter probabilities over the
top-4 clusters by 53c score) on the 53c rule:
  tb m       if the top two 53c scores differ by <= m, take the USC favourite among the shown clusters
  add l      53c score + l * USC probability (shown clusters only)
  usc        always the USC favourite
Usage: e169score47.py SEED ..."""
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
def choose2(row, texts, usc, mode, x):
    key = (row["task_id"], tuple(texts))
    if key not in excache: excache[key] = g["run_candidates"](row, texts)
    codes, outs = excache[key]
    cl, first = collections.defaultdict(float), {}
    for i, o in enumerate(outs):
        if not o: continue
        k = k1(o); cl[k] += rule_w(row, o); first.setdefault(k, i)
    if not cl: return codes[0]
    p = PRED[row["task_id"]]
    sc = {k: cl[k] + 2 * sum(v is not None and kb(a) == v for a, v in zip(outs[first[k]], p)) for k in cl}
    order = sorted(cl, key=lambda k: (-sc[k], first[k]))
    u = {k: usc.get(k, -1) for k in cl}
    if mode == "53c" or not usc: best = order[0]
    elif mode == "tb":
        best = order[0]
        if len(order) > 1 and sc[order[0]] - sc[order[1]] <= x:
            near = [k for k in order if sc[order[0]] - sc[k] <= x and k in usc]
            if near: best = max(near, key=lambda k: u[k])
    elif mode == "add": best = max(cl, key=lambda k: (sc[k] + x * max(u[k], 0), -first[k]))
    else: best = max(order, key=lambda k: u[k])
    return codes[first[best]]
CFG = {"53c": ("53c", 0), "usc": ("usc", 0)}
for m in (0.5, 1, 2, 3): CFG[f"tb {m}"] = ("tb", m)
for l in (1, 2, 4): CFG[f"add {l}"] = ("add", l)
acc = collections.defaultdict(list)
for s in SEEDS:
    sc, c7 = load(R21 / f"raw-21_v21t-sc-s{s}.jsonl"), load(R21 / f"raw-21_v21t-c7-s{s}.jsonl")
    U = J.loads((ROOT / "outputs-47" / f"usc169_s{s}.json").read_text())
    res = collections.Counter()
    for tid, row in rows.items():
        base = sc[tid]["greedy"] + c7[tid]["greedy"] + sc[tid]["samples"] + c7[tid]["samples"]
        for name, (mode, x) in CFG.items():
            c = choose2(row, base, U.get(tid, {}), mode, x)
            if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            res[name] += cache[(tid, c)]
    for k, v in res.items(): acc[k].append((s, v))
    print(s, dict(res), flush=True)
b = dict(acc["53c"])
for k, v in acc.items():
    d = [x - b[s] for s, x in v]
    print("AVG", k, [x for _, x in v], round(sum(x for _, x in v) / len(v), 2),
          "vs 53c %+.2f w/l %d %d" % (sum(d) / len(d), sum(x > 0 for x in d), sum(x < 0 for x in d)))
