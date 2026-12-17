"""E165: Seed-Coder weight (ws) and greedy weight (wg) on the 53c rule (L2). Old E161 doc follows.
E161: candidates written by Coder-7B-Instruct with the base model's predicted asserts in the prompt
(outputs-21/raw-21_e161-c7pa-s<seed>.jsonl, bench21.py --pred-asserts pred157_c7b_seq.json).
Pools on the 53c configuration (44f rules, bool-normalised L2 bonus from pred153_c7b.json):
  53c          Seed + 7B (as uploaded)
  swap         Seed + 7B-pa (7B-pa replaces 7B)
  add w        Seed + 7B + 7B-pa, each 7B-pa candidate weighted w
  (each also without the bonus, "nb")
Usage: e161score47.py SEED ..."""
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
acc = collections.defaultdict(list)
for s in SEEDS:
    sc, c7 = load(R21 / f"raw-21_v21t-sc-s{s}.jsonl"), load(R21 / f"raw-21_v21t-c7-s{s}.jsonl")
    res = collections.Counter()
    for tid, row in rows.items():
        base = sc[tid]["greedy"] + c7[tid]["greedy"] + sc[tid]["samples"] + c7[tid]["samples"]
        ns, nc = len(sc[tid]["samples"]), len(c7[tid]["samples"])
        for ws in (0.75, 1, 1.25, 1.5, 2):
            for wg in (1, 1.5, 2, 3):
                srcw = [ws * wg, wg] + [ws] * ns + [1] * nc
                for L in (2, 3):
                    c = choose(row, base, srcw, L)
                    if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
                    res[f"ws{ws} wg{wg} L{L}"] += cache[(tid, c)]
    for k, v in res.items(): acc[k].append((s, v))
    print(s, flush=True)
b = dict(acc["ws1 wg1 L2"])
for k, v in acc.items():
    d = [x - b[s] for s, x in v]
    print("AVG", k, [x for _, x in v], round(sum(x for _, x in v) / len(v), 2),
          "vs 53c %+.2f w/l %d %d" % (sum(d) / len(d), sum(x > 0 for x in d), sum(x < 0 for x in d)))
