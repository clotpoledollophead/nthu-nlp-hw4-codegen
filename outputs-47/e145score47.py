"""E145 scorer: a third model (OxCoder-9B or K2-Horizon-7B low reasoning) added to V21 / 44f, with and without the
debugger repair loop (E141) for all three models. Offline 131 tasks, the E120 seed numbers.
Configs per seed (X = ox or k2):
  V21            Seed + 7B, plain vote
  44f            Seed + 7B, E138 filter (degenerate -> 0.1) + E144 partial-None (-> 0.5)
  V21+X w        three models, plain vote, X's candidates weight w (1, 0.5)
  44f+X w        three models with the 44f rules
  44f+X w rep    as above, degenerate candidates replaced by their repaired version when the repair passes the
                 debugger (only seeds with rep141/rep145 files)
Usage: e145score47.py ox|k2 SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys
X, SEEDS = sys.argv[1], [int(a) for a in sys.argv[2:]]
sys.argv = sys.argv[:1]
__file__ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e138rules47.py"
exec(open(__file__).read().split("KINDS=")[0])
k1 = lambda v: J.dumps(g["canonical"](v), sort_keys=True, default=repr)
MK = ["</ifm|think_faster>", "</ifm|think_fast>", "</ifm|think>"]
def strip_think(raw):
    hits = [(raw.rfind(m), m) for m in MK if m in raw]
    if not hits: return ""
    pos, m = max(hits); return raw[pos + len(m):]
XFILE = {"ox": "raw-21_e145-ox-s{}", "k2": "raw-21_e145-k2-low-s{}"}[X]

def rule_w(row, o):
    if degen(row, o, "both"): return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1

runc = {}
def choose(row, texts, mw, rules, reps=None):
    key = (row["task_id"], tuple(texts))
    if key not in excache: excache[key] = g["run_candidates"](row, texts)
    codes, outs = list(excache[key][0]), list(excache[key][1])
    ws = list(mw)
    for i, (c, o) in enumerate(zip(codes, outs)):
        if not rules: continue
        rw = rule_w(row, o)
        if reps is not None and o and degen(row, o, "both"):
            r = reps.get(row["task_id"], {}).get(c)
            if r and r["final"]:
                f = r["final"]
                if (row["task_id"], f) not in runc: runc[(row["task_id"], f)] = g["collect_outputs"](row, f)
                codes[i], outs[i] = f, runc[(row["task_id"], f)]; rw = rule_w(row, outs[i])
        ws[i] *= rw
    i = wvote(outs, ws); return codes[i]

acc = collections.defaultdict(list)
for s in SEEDS:
    sc, c7 = load(R21 / f"raw-21_v21t-sc-s{s}.jsonl"), load(R21 / f"raw-21_v21t-c7-s{s}.jsonl")
    xr = load(R21 / (XFILE.format(s) + ".jsonl"))
    reps = None
    try:
        reps = {}
        for m in ("sc", "c7"):
            for t, d in J.loads((ROOT / f"outputs-47/rep141_{m}_s{s}.json").read_text()).items(): reps.setdefault(t, {}).update(d)
        for t, d in J.loads((ROOT / f"outputs-47/rep145_{X}_s{s}.json").read_text()).items(): reps.setdefault(t, {}).update(d)
    except FileNotFoundError:
        reps = None
    res = {}
    for tid, row in rows.items():
        g2 = sc[tid]["greedy"] + c7[tid]["greedy"]; s2 = sc[tid]["samples"] + c7[tid]["samples"]
        xg = [strip_think(t) for t in xr[tid]["greedy"]] if X == "k2" else xr[tid]["greedy"]
        xs = [strip_think(t) for t in xr[tid]["samples"]] if X == "k2" else xr[tid]["samples"]
        two = g2 + s2
        three = sc[tid]["greedy"] + c7[tid]["greedy"] + xg + sc[tid]["samples"] + c7[tid]["samples"] + xs
        isx = [0] * 2 + [1] * len(xg) + [0] * len(s2) + [1] * len(xs)
        cfg = {"V21": (two, [1] * len(two), False, None), "44f": (two, [1] * len(two), True, None)}
        for w in (1, 0.5):
            mw = [w if f else 1 for f in isx]
            cfg[f"V21+{X} w{w}"] = (three, mw, False, None)
            cfg[f"44f+{X} w{w}"] = (three, mw, True, None)
            if reps is not None: cfg[f"44f+{X} w{w} rep"] = (three, mw, True, reps)
        if reps is not None: cfg["44f rep"] = (two, [1] * len(two), True, reps)
        for name, (texts, mw, rules, rp) in cfg.items():
            c = choose(row, texts, mw, rules, rp)
            if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            res[name] = res.get(name, 0) + cache[(tid, c)]
    for k, v in res.items(): acc[k].append((s, v))
    print(s, res, flush=True)
base = dict(acc["V21"]); b44 = dict(acc["44f"])
for k, v in acc.items():
    d = [x - base[s] for s, x in v]; d44 = [x - b44[s] for s, x in v]
    print("AVG", k, [x for _, x in v], round(sum(x for _, x in v) / len(v), 2), "vs V21 %+.2f" % (sum(d) / len(d)),
          "w/l", sum(x > 0 for x in d), sum(x < 0 for x in d), "| vs 44f %+.2f" % (sum(d44) / len(d44)),
          "w/l", sum(x > 0 for x in d44), sum(x < 0 for x in d44))
