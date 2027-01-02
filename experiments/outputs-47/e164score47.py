"""E164: bigger pools with the 53c rule. E64 found more samples do not help plain voting (V21 rule), but coverage grows
(121/131 for the whole pool vs ~113 per seed); the recalled-output bonus may now pick the extra correct candidates.
Pool = union of K E120 seed pools (Seed + 7B, 1 greedy + 8 each per seed), 44f rules, bonus L per matching call
(pred153_c7b.json, bool as int). L is given per seed pool (total bonus = L * K, so it keeps its weight vs the votes).
Each K: 10 seed groups (consecutive seeds in the E120 list, wrapping around).
Usage: e164score47.py"""
# Generative AI usage: written with help from Claude (Anthropic).
import sys
sys.argv = sys.argv[:1]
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
SEEDS = [42, 520, 666, 168, 9487, 5566, 1314, 888, 9527, 1337]
P = {s: (load(R21 / f"raw-21_v21t-sc-s{s}.jsonl"), load(R21 / f"raw-21_v21t-c7-s{s}.jsonl")) for s in SEEDS}
def rule_w(row, o):
    if degen(row, o, "both"): return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1
outc = {}
def outs_of(row, text):
    k = (row["task_id"], text)
    if k not in outc:
        c, o = g["run_candidates"](row, [text]); outc[k] = (c[0], o[0])
    return outc[k]
def choose(row, texts, lam):
    cl, first = collections.defaultdict(float), {}
    co = [outs_of(row, t) for t in texts]
    for i, (c, o) in enumerate(co):
        if not o: continue
        k = k1(o); cl[k] += rule_w(row, o); first.setdefault(k, i)
    if not cl: return co[0][0]
    p = PRED[row["task_id"]]
    bon = lambda o: sum(x is not None and kb(v) == x for v, x in zip(o, p))
    return co[first[max(cl, key=lambda k: (cl[k] + lam * bon(co[first[k]][1]), -first[k]))]][0]
res = collections.defaultdict(list)
for K in (1, 2, 3, 5):
    for i in range(10):
        grp = [SEEDS[(i + j) % 10] for j in range(K)]
        cnt = collections.Counter()
        for tid, row in rows.items():
            # V21 order: greedy of every seed first (Seed then 7B), then samples
            texts = [x for s in grp for d in P[s] for x in d[tid]["greedy"]] + [x for s in grp for d in P[s] for x in d[tid]["samples"]]
            for L in (0, 1, 1.5, 2, 3):
                c = choose(row, texts, L * K)
                if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
                cnt[f"K{K} L{L}"] += cache[(tid, c)]
            cnt[f"K{K} coverage"] += any(g["passes_dev"](row, outs_of(row, t)[0]) if (tid, outs_of(row, t)[0]) not in cache
                                         else cache[(tid, outs_of(row, t)[0])] for t in texts)
        for k, v in cnt.items(): res[k].append(v)
        print(K, grp, dict(cnt), flush=True)
for k, v in res.items():
    print("AVG", k, v, round(sum(v) / len(v), 2))
