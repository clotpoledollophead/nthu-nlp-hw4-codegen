"""E157: better recalled outputs for the 53c configuration (44f pool = Seed + 7B-Instruct, 44f rules, bool-normalised
prediction matching, L per call). Only the prediction file changes:
  pred153_c7b.json          53c as uploaded (Qwen2.5-Coder-7B base, greedy, each call alone)
  pred157_c7b_seq.json      a. sequential asserts
  pred157_c7b_n5.json       b. 5 samples per call; bonus = L * fraction of samples matching (also "mode": only the
                               most frequent sample, if it covers >= 2 of 5)
  pred153_sc2.json / pred157_sc2_seq.json   c. StarCoder2-7B (The Stack v2) as the predictor
Reports prediction accuracy vs the real MBPP asserts of the offline tasks.
Usage: e157score47.py PREDFILE[,PREDFILE...] SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys
FILES, SEEDS = [f for f in sys.argv[1].split(",") if f], [int(a) for a in sys.argv[2:]]; sys.argv = sys.argv[:1]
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
PF = {}
for f in FILES:
    d = J.loads((ROOT / "outputs-47" / f).read_text())
    # per task, per call: Counter{key: fraction}
    PF[f] = {}
    for tid in rows:
        calls = []
        for x in d[tid]:
            xs = x if isinstance(x, list) else [x]
            c = collections.Counter(pk(y) for y in xs); c.pop(None, None)
            calls.append({k: v / len(xs) for k, v in c.items()})
        PF[f][tid] = calls
truth = {}
for tid, row in rows.items():
    tv = []
    for t in row["test_list"]:
        try:
            cmp = next(x for x in ast.walk(ast.parse(t)) if isinstance(x, ast.Compare)); tv.append(kb(ast.literal_eval(cmp.comparators[0])))
        except Exception: tv.append(None)
    truth[tid] = tv
for f in FILES:
    ok = n = okm = 0
    for tid, tv in truth.items():
        for j, t in enumerate(tv):
            if t is None or j >= len(PF[f][tid]): continue
            c = PF[f][tid][j]; n += 1; ok += c.get(t, 0)
            okm += bool(c) and max(c, key=c.get) == t
    print(f"{f}: accuracy (expected over samples) {ok / n:.1%}, top value {okm / n:.1%}  (n={n})", flush=True)
def rule_w(row, o):
    if degen(row, o, "both"): return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1
def choose(row, texts, fs, lam, mode):
    key = (row["task_id"], tuple(texts))
    if key not in excache: excache[key] = g["run_candidates"](row, texts)
    codes, outs = excache[key]
    ws = [rule_w(row, o) for o in outs]
    cl, first = collections.defaultdict(float), {}
    for i, (o, w) in enumerate(zip(outs, ws)):
        if not o: continue
        k = k1(o); cl[k] += w; first.setdefault(k, i)
    if not cl: return codes[0]
    def bonus(i):
        b = 0.0
        for f in fs:
            for v, c in zip(outs[i], PF[f][row["task_id"]]):
                if not c: continue
                kv = kb(v)
                if mode == "frac": b += c.get(kv, 0)
                else:
                    top = max(c, key=c.get)
                    b += (kv == top and c[top] >= (0.4 if len(c) > 1 or c[top] < 1 else 0))
        return b
    b = max(cl, key=lambda k: (cl[k] + lam * bonus(first[k]), -first[k]))
    return codes[first[b]]
acc = collections.defaultdict(list)
for s in SEEDS:
    sc, c7 = load(R21 / f"raw-21_v21t-sc-s{s}.jsonl"), load(R21 / f"raw-21_v21t-c7-s{s}.jsonl")
    texts_of = lambda tid: sc[tid]["greedy"] + c7[tid]["greedy"] + sc[tid]["samples"] + c7[tid]["samples"]
    cfg = [("44f", [], 0, "frac")]
    for f in FILES:
        for lam in (1, 2, 3):
            cfg.append((f"{f} L{lam}", [f], lam, "frac"))
            if "_n" in f: cfg.append((f"{f} L{lam} mode", [f], lam, "mode"))
    if len(FILES) > 1:
        for lam in (1, 2):
            cfg.append((f"ALL L{lam}", FILES, lam, "frac"))
    res = collections.Counter()
    for tid, row in rows.items():
        for name, fs, lam, mode in cfg:
            c = choose(row, texts_of(tid), fs, lam, mode)
            if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            res[name] += cache[(tid, c)]
    for k, v in res.items(): acc[k].append((s, v))
    print(s, dict(res), flush=True)
b44 = dict(acc["44f"])
for k, v in acc.items():
    d = [x - b44[s] for s, x in v]
    print("AVG", k, [x for _, x in v], round(sum(x for _, x in v) / len(v), 2), "vs 44f %+.2f" % (sum(d) / len(d)),
          "w/l", sum(x > 0 for x in d), sum(x < 0 for x in d))
