"""E155: two general fixes for the E153 prediction bonus, after the 53a manual check (LB 0.8900):
  bool    a predicted value matches an output after mapping True/False -> 1/0 on both sides (MBPP/871: the
          prediction "0" voted for an int cluster over the correct bool cluster)
  cap M   the bonus only chooses among clusters whose 44f weight is within M of the top cluster, so predictions
          break close votes but cannot overturn a clear majority (MBPP/318, 609)
Pools: A = Seed + 7B-Instruct (53a), SB = Seed + 7B-Base generations (53b); all with the 44f rules, L = 2 unless noted.
Usage: e155score47.py SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys
SEEDS = [int(a) for a in sys.argv[1:]]; sys.argv = sys.argv[:1]
__file__ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e138rules47.py"
exec(open(__file__).read().split("KINDS=")[0])
k1 = lambda v: J.dumps(g["canonical"](v), sort_keys=True, default=repr)
def nb(v):
    if isinstance(v, bool): return int(v)
    if isinstance(v, (list, tuple)): return [nb(x) for x in v]
    if isinstance(v, dict): return {k: nb(x) for k, x in v.items()}
    return v
kb = lambda v: k1(nb(v))
PRED = J.loads((ROOT / "outputs-47/pred153_c7b.json").read_text())
def lit(t):
    try: return (True, ast.literal_eval(t))
    except Exception: return (False, None)
PV = {tid: [lit(PRED[tid][j]) for j in range(len(row["inputs"]))] for tid, row in rows.items()}
def rule_w(row, o):
    if degen(row, o, "both"): return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1
def choose(row, texts, lam, boolfix, cap):
    key = (row["task_id"], tuple(texts))
    if key not in excache: excache[key] = g["run_candidates"](row, texts)
    codes, outs = excache[key]
    ws = [rule_w(row, o) for o in outs]
    cl, first = collections.defaultdict(float), {}
    for i, (o, w) in enumerate(zip(outs, ws)):
        if not o: continue
        k = k1(o); cl[k] += w; first.setdefault(k, i)
    if not cl: return codes[0]
    f = kb if boolfix else k1
    def sf(v):
        try: return f(v)
        except Exception: return None
    pr = [sf(p) if ok else None for ok, p in PV[row["task_id"]]]
    bonus = lambda i: sum(p is not None and sf(v) == p for v, p in zip(outs[i], pr))
    top = max(cl.values())
    cands = [k for k in cl if cap is None or cl[k] >= top - cap]
    b = max(cands, key=lambda k: (cl[k] + lam * bonus(first[k]), -first[k]))
    return codes[first[b]]
def pool(*ms):
    return lambda tid: [a for m in ms for a in m[tid]["greedy"]] + [a for m in ms for a in m[tid]["samples"]]
acc = collections.defaultdict(list)
for s in SEEDS:
    sc, c7, cb = [load(R21 / f"raw-21_{t}-s{s}.jsonl") for t in ("v21t-sc", "v21t-c7", "e152-c7b")]
    cfg = [("44f", pool(sc, c7), 0, False, None)]
    for pn, pf in (("A", pool(sc, c7)), ("SB", pool(sc, cb))):
        cfg.append((f"{pn} L2", pf, 2, False, None))
        cfg.append((f"{pn} L2 bool", pf, 2, True, None))
        for M in (1, 2, 3, 4, 6):
            cfg.append((f"{pn} L2 cap{M}", pf, 2, False, M))
            cfg.append((f"{pn} L2 bool cap{M}", pf, 2, True, M))
        for M in (2, 4):
            cfg.append((f"{pn} L3 bool cap{M}", pf, 3, True, M))
    res = collections.Counter()
    for tid, row in rows.items():
        for name, f, lam, bf, cap in cfg:
            c = choose(row, f(tid), lam, bf, cap)
            if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            res[name] += cache[(tid, c)]
    for k, v in res.items(): acc[k].append((s, v))
    print(s, dict(res), flush=True)
b44 = dict(acc["44f"])
for k, v in acc.items():
    d = [x - b44[s] for s, x in v]
    print("AVG", k, [x for _, x in v], round(sum(x for _, x in v) / len(v), 2), "vs 44f %+.2f" % (sum(d) / len(d)),
          "w/l", sum(x > 0 for x in d), sum(x < 0 for x in d))
