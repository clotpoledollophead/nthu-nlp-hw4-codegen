"""E146 scorer: 44f + OxCoder with cross-model debate answers on disagreeing tasks. Usage: e146score47.py SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys
SEEDS = [int(a) for a in sys.argv[1:]]; sys.argv = sys.argv[:1]
__file__ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e138rules47.py"
exec(open(__file__).read().split("KINDS=")[0])
def rule_w(row, o):
    if degen(row, o, "both"): return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1
def choose(row, texts, mw):
    key = (row["task_id"], tuple(texts))
    if key not in excache: excache[key] = g["run_candidates"](row, texts)
    codes, outs = excache[key]
    i = wvote(outs, [w * rule_w(row, o) for w, o in zip(mw, outs)])
    return codes[i] if outs[i] else None
acc = collections.defaultdict(list)
for s in SEEDS:
    sc, c7, ox = [load(R21 / f"raw-21_{t}-s{s}.jsonl") for t in ("v21t-sc", "v21t-c7", "e145-ox")]
    deb = {}
    for m in ("sc", "c7", "ox"):
        for t, v in J.loads((ROOT / f"outputs-47/deb146_{m}_s{s}.json").read_text()).items(): deb.setdefault(t, []).extend(v)
    res = collections.Counter()
    for tid, row in rows.items():
        two = sc[tid]["greedy"] + c7[tid]["greedy"] + sc[tid]["samples"] + c7[tid]["samples"]
        three = sc[tid]["greedy"] + c7[tid]["greedy"] + ox[tid]["greedy"] + sc[tid]["samples"] + c7[tid]["samples"] + ox[tid]["samples"]
        d = deb.get(tid, [])
        cfg = {"44f": (two, [1] * len(two)), "44f+ox": (three, [1] * len(three)),
               "debate add": (three + d, [1] * (len(three) + len(d))),
               "debate add w2": (three + d, [1] * len(three) + [2] * len(d))}
        for name, (texts, mw) in cfg.items():
            c = choose(row, texts, mw)
            if c is not None and (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            res[name] += bool(c is not None and cache[(tid, c)])
        c = (choose(row, d, [1] * len(d)) if d else None) or choose(row, three, [1] * len(three))
        if c is not None and (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
        res["debate replace"] += bool(c is not None and cache[(tid, c)])
        res["n disagree"] += bool(d)
    for k, v in res.items(): acc[k].append(v)
    print(s, dict(res), flush=True)
for k, v in acc.items():
    b = acc["44f"]; print("AVG", k, v, round(sum(v) / len(v), 2), "vs 44f %+.2f" % (sum(x - y for x, y in zip(v, b)) / len(v)))
