"""E153 scorer: base-model completions of "assert f(args) == " (pred153_<model>.json) as extra votes on top of 44f.
Each 44f cluster gets + L for every call where its output equals the predicted value (canonical form).
Also reports prediction accuracy against the real MBPP asserts of the offline tasks.
Usage: e153score47.py scb|c7b|scb,c7b SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys
MS, SEEDS = sys.argv[1].split(","), [int(a) for a in sys.argv[2:]]; sys.argv = sys.argv[:1]
__file__ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e138rules47.py"
exec(open(__file__).read().split("KINDS=")[0])
k1 = lambda v: J.dumps(g["canonical"](v), sort_keys=True, default=repr)
PRED = {m: J.loads((ROOT / f"outputs-47/pred153_{m}.json").read_text()) for m in MS}
def parse(t):
    try: return k1(ast.literal_eval(t))
    except Exception: return None
P = {tid: [[parse(PRED[m][tid][j]) for m in MS] for j in range(len(row["inputs"]))] for tid, row in rows.items()}
# accuracy vs the real assert right-hand sides
ok = n = 0
for tid, row in rows.items():
    for j, t in enumerate(row["test_list"]):
        try:
            cmp = next(x for x in ast.walk(ast.parse(t)) if isinstance(x, ast.Compare))
            truth = k1(ast.literal_eval(cmp.comparators[0]))
        except Exception: continue
        for p in P[tid][j]: n += 1; ok += p == truth
print(f"prediction accuracy {ok}/{n} = {ok / max(1, n):.1%}")
def rule_w(row, o):
    if degen(row, o, "both"): return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1
def choose(row, codes, outs, lam):
    ws = [rule_w(row, o) for o in outs]
    if lam == 0: return codes[wvote(outs, ws)]
    cl, first = collections.defaultdict(float), {}
    for i, (o, w) in enumerate(zip(outs, ws)):
        if not o: continue
        k = k1(o); cl[k] += w; first.setdefault(k, i)
    if not cl: return codes[0]
    def bonus(i):
        return sum(sum(k1(v) == p for p in P[row["task_id"]][j] if p) for j, v in enumerate(outs[i]))
    b = max(cl, key=lambda k: (cl[k] + lam * bonus(first[k]), -first[k]))
    return codes[first[b]]
LAMS = [0, 0.5, 1, 2, 4]
acc = collections.defaultdict(list)
for s in SEEDS:
    sc, c7 = load(R21 / f"raw-21_v21t-sc-s{s}.jsonl"), load(R21 / f"raw-21_v21t-c7-s{s}.jsonl")
    res = collections.Counter()
    for tid, row in rows.items():
        texts = sc[tid]["greedy"] + c7[tid]["greedy"] + sc[tid]["samples"] + c7[tid]["samples"]
        key = (tid, tuple(texts))
        if key not in excache: excache[key] = g["run_candidates"](row, texts)
        codes, outs = excache[key]
        for lam in LAMS:
            c = choose(row, codes, outs, lam)
            if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            res[f"L{lam}"] += cache[(tid, c)]
    for k, v in res.items(): acc[k].append((s, v))
    print(s, dict(res), flush=True)
b44 = dict(acc["L0"])
for k, v in acc.items():
    d = [x - b44[s] for s, x in v]
    print("AVG", "+".join(MS), k, [x for _, x in v], round(sum(x for _, x in v) / len(v), 2), "vs 44f %+.2f" % (sum(d) / len(d)),
          "w/l", sum(x > 0 for x in d), sum(x < 0 for x in d))
