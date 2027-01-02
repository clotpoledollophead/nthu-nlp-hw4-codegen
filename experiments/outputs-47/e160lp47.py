"""E160c: confidence-gated prediction bonus. pred160_c7b_lp.json = Qwen2.5-Coder-7B base greedy predictions (same
prompt as 53c) with [text, sum logprob, n tokens, min token logprob] of the predicted line.
  53c        L2 per matching call (as uploaded)
  min>t      L2 only if the prediction's lowest token log-prob > t
  w=p        bonus L * exp(mean token log-prob) (probability-weighted)
Prints prediction accuracy by confidence bucket first.
Usage: e160lp47.py SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys, math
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
D = J.loads((ROOT / "outputs-47" / "pred160_c7b_lp.json").read_text())
old = J.loads((ROOT / "outputs-47" / "pred153_c7b.json").read_text())
same = sum(a[0] == b for t in old for a, b in zip(D[t], old[t])); tot = sum(len(old[t]) for t in old)
print(f"greedy text identical to pred153: {same}/{tot}")
PK = {t: [(pk(x[0]), x[1] / max(x[2], 1), x[3]) for x in D[t]] for t in rows}
truth = {}
for tid, row in rows.items():
    tv = []
    for t in row["test_list"]:
        try:
            cmp = next(x for x in ast.walk(ast.parse(t)) if isinstance(x, ast.Compare)); tv.append(kb(ast.literal_eval(cmp.comparators[0])))
        except Exception: tv.append(None)
    truth[tid] = tv
for name, idx, cuts in (("min token lp", 2, (-0.05, -0.2, -0.5, -1, -2, -4)), ("mean token lp", 1, (-0.01, -0.03, -0.1, -0.3, -1))):
    bk = collections.defaultdict(lambda: [0, 0])
    for tid, tv in truth.items():
        for j, t in enumerate(tv):
            if t is None or j >= len(PK[tid]): continue
            v = PK[tid][j][idx]; b = next((c for c in cuts if v > c), "lower")
            bk[b][0] += PK[tid][j][0] == t; bk[b][1] += 1
    print(name, {f">{k}" if k != "lower" else k: f"{a}/{n}={a / n:.0%}" for k, (a, n) in bk.items()})
def rule_w(row, o):
    if degen(row, o, "both"): return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1
CFG = {"44f": None, "53c": ("all", 2, 0)}
for t in (-0.2, -0.5, -1, -2, -4):
    CFG[f"min>{t} L2"] = ("min", 2, t); CFG[f"min>{t} L3"] = ("min", 3, t)
for L in (2, 3, 4): CFG[f"w=p L{L}"] = ("prob", L, 0)
def bonus(tid, outs, cfg):
    kind, L, t = cfg; b = 0.0
    for v, (p, mean, mn) in zip(outs, PK[tid]):
        if p is None or kb(v) != p: continue
        b += L if kind == "all" else L * (mn > t) if kind == "min" else L * math.exp(mean)
    return b
def choose(row, texts, cfg):
    key = (row["task_id"], tuple(texts))
    if key not in excache: excache[key] = g["run_candidates"](row, texts)
    codes, outs = excache[key]
    cl, first = collections.defaultdict(float), {}
    for i, o in enumerate(outs):
        if not o: continue
        k = k1(o); cl[k] += rule_w(row, o); first.setdefault(k, i)
    if not cl: return codes[0]
    bs = {k: bonus(row["task_id"], outs[first[k]], cfg) if cfg else 0 for k in cl}
    return codes[first[max(cl, key=lambda k: (cl[k] + bs[k], -first[k]))]]
acc = collections.defaultdict(list)
for s in SEEDS:
    sc, c7 = load(R21 / f"raw-21_v21t-sc-s{s}.jsonl"), load(R21 / f"raw-21_v21t-c7-s{s}.jsonl")
    texts_of = lambda tid: sc[tid]["greedy"] + c7[tid]["greedy"] + sc[tid]["samples"] + c7[tid]["samples"]
    res = collections.Counter()
    for tid, row in rows.items():
        for name, cfg in CFG.items():
            c = choose(row, texts_of(tid), cfg)
            if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            res[name] += cache[(tid, c)]
    for k, v in res.items(): acc[k].append((s, v))
    print(s, dict(res), flush=True)
b44, b53 = dict(acc["44f"]), dict(acc["53c"])
for k, v in acc.items():
    d = [x - b44[s] for s, x in v]; e = [x - b53[s] for s, x in v]
    print("AVG", k, [x for _, x in v], round(sum(x for _, x in v) / len(v), 2), "vs 44f %+.2f" % (sum(d) / len(d)),
          "| vs 53c %+.2f w/l %d %d" % (sum(e) / len(e), sum(x > 0 for x in e), sum(x < 0 for x in e)))
