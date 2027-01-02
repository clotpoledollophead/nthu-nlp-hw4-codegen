"""E161: candidates written by Coder-7B-Instruct with the base model's predicted asserts in the prompt
(outputs-21/raw-21_e161-c7pa-s<seed>.jsonl, bench21.py --pred-asserts pred157_c7b_seq.json).
Pools on the 53c configuration (44f rules, bool-normalised L2 bonus from pred153_c7b.json):
  53c          Seed + 7B (as uploaded)
  swap         Seed + 7B-pa (7B-pa replaces 7B)
  add w        Seed + 7B + 7B-pa, each 7B-pa candidate weighted w
  (each also without the bonus, "nb")
Usage: e161score47.py SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys, os
C7PA, SCPA = os.environ.get("C7PA", "e161-c7pa"), os.environ.get("SCPA")  # E163: other predicted-assert pools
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
acc = collections.defaultdict(list); solo = collections.defaultdict(list)
for s in SEEDS:
    sc, c7 = load(R21 / f"raw-21_v21t-sc-s{s}.jsonl"), load(R21 / f"raw-21_v21t-c7-s{s}.jsonl")
    pa = load(R21 / f"raw-21_{C7PA}-s{s}.jsonl")
    sp = load(R21 / f"raw-21_{SCPA}-s{s}.jsonl") if SCPA else None
    res = collections.Counter()
    for tid, row in rows.items():
        gs = lambda d: d[tid]["greedy"] + d[tid]["samples"]
        base = sc[tid]["greedy"] + c7[tid]["greedy"] + sc[tid]["samples"] + c7[tid]["samples"]
        swap = sc[tid]["greedy"] + pa[tid]["greedy"] + sc[tid]["samples"] + pa[tid]["samples"]
        pools = {"53c": (base, [1] * len(base)), "swap": (swap, [1] * len(swap))}
        for w in (0.5, 1.0):
            pools[f"add{w}"] = (base + gs(pa), [1] * len(base) + [w] * len(gs(pa)))
        if sp:
            for nm, t in (("scswap", gs(sp) + c7[tid]["greedy"] + c7[tid]["samples"]), ("bothswap", gs(sp) + gs(pa)),
                          ("scadd", base + gs(sp)), ("alladd", base + gs(sp) + gs(pa))):
                pools[nm] = (t, [1] * len(t))
        for name, (texts, srcw) in pools.items():
            for lam, suf in ((2, ""), (0, " nb")):
                c = choose(row, texts, srcw, lam)
                if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
                res[name + suf] += cache[(tid, c)]
        for nm, d in (("7B greedy", c7), ("7B-pa greedy", pa), ("Seed greedy", sc)) + ((("Seed-pa greedy", sp),) if sp else ()):
            c = g["clean_code"](d[tid]["greedy"][0], row)
            if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            res[nm] += cache[(tid, c)]
    for k, v in res.items(): acc[k].append((s, v))
    print(s, dict(res), flush=True)
b = dict(acc["53c"])
for k, v in acc.items():
    d = [x - b[s] for s, x in v]
    print("AVG", k, [x for _, x in v], round(sum(x for _, x in v) / len(v), 2),
          "vs 53c %+.2f w/l %d %d" % (sum(d) / len(d), sum(x > 0 for x in d), sum(x < 0 for x in d)))
