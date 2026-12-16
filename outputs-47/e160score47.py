"""E160: offline variants of the 53c prediction bonus, using prediction files already computed (no GPU).
53c = 44f pool + 44f rules + L2 per call whose output equals the Qwen2.5-Coder-7B base prediction (bool as int).
  ftol      a predicted float with d decimals also matches an output that rounds to it (also inside lists/tuples)
  avgK Lx   bonus = x * (number of the K predictors matching) / K   (consensus instead of the E157/E159 sum)
  majK Lx   bonus x only for a value at least `need` of the K predictors agree on
  c7+agr    53c plus +1 when >= 2 other predictors also predict the c7b value
  all+A     53c plus A when every call of the candidate matches the c7b prediction
Also prints the accuracy of the consensus value by number of agreeing predictors.
Usage: e160score47.py SEED ..."""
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
def kb(v):
    try: return k1(nb(v))
    except Exception: return None
def lit(t):
    try: return ast.literal_eval(t)
    except Exception: return None
def dec(t):  # decimals written for each float literal in the prediction text
    return [len(m.split(".")[1]) for m in re.findall(r"-?\d+\.\d+(?![\de])", t)]
import re
def fmatch(o, p, ds):
    """o (output) matches p (predicted) with floats compared at the predicted precision; ds = iterator of decimals."""
    if isinstance(p, float) and isinstance(o, (int, float)) and not isinstance(o, bool):
        d = next(ds, None)
        if d is None: return abs(o - p) <= 1e-9 * max(1, abs(p))
        return round(o, d) == p or abs(o - p) <= 1e-9 * max(1, abs(p))
    if isinstance(p, (list, tuple)) and isinstance(o, (list, tuple)):
        return len(o) == len(p) and all(fmatch(a, b, ds) for a, b in zip(o, p))
    if isinstance(p, dict) and isinstance(o, dict):
        return o.keys() == p.keys() and all(fmatch(o[k], p[k], ds) for k in p)
    return kb(o) == kb(p)
NAMES = ["pred153_c7b.json", "pred157_c7b_seq.json", "pred159_c7b_harness.json", "pred153_dsb.json",
         "pred159_dsb_harness.json", "pred153_sc2.json", "pred153_scb.json"]
P = {f: J.loads((ROOT / "outputs-47" / f).read_text()) for f in NAMES}
PK = {f: {t: [kb(lit(x)) if lit(x) is not None or x.strip() == "None" else None for x in P[f][t]] for t in rows} for f in NAMES}
PV = {t: [(lit(x), dec(x)) for x in P[NAMES[0]][t]] for t in rows}
truth = {}
for tid, row in rows.items():
    tv = []
    for t in row["test_list"]:
        try:
            cmp = next(x for x in ast.walk(ast.parse(t)) if isinstance(x, ast.Compare)); tv.append(kb(ast.literal_eval(cmp.comparators[0])))
        except Exception: tv.append(None)
    truth[tid] = tv
for f in NAMES:
    ok = n = 0
    for tid, tv in truth.items():
        for j, t in enumerate(tv):
            if t is None or j >= len(PK[f][tid]): continue
            n += 1; ok += PK[f][tid][j] == t
    print(f"{f}: accuracy {ok / n:.1%} (n={n})")
def votes(tid, j, fs):
    return collections.Counter(PK[f][tid][j] for f in fs if j < len(PK[f][tid]) and PK[f][tid][j] is not None)
for fs in (NAMES[:3], NAMES[:5], NAMES):
    byk = collections.defaultdict(lambda: [0, 0])
    for tid, tv in truth.items():
        for j, t in enumerate(tv):
            if t is None: continue
            c = votes(tid, j, fs)
            if not c: continue
            v, k = c.most_common(1)[0]; byk[k][0] += v == t; byk[k][1] += 1
    print(f"consensus of {len(fs)}:", {k: f"{a}/{b}={a / b:.0%}" for k, (a, b) in sorted(byk.items())})
def rule_w(row, o):
    if degen(row, o, "both"): return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1
def bonus(tid, outs, cfg):
    kind, x, fs, need = cfg
    b = 0.0; allm = True; c7 = PK[NAMES[0]][tid]
    for j, v in enumerate(outs):
        if j >= len(c7): break
        kv = kb(v)
        if kind in ("c7", "agr", "all"):
            m = c7[j] is not None and kv == c7[j]
            b += 2 * m; allm &= m or c7[j] is None
            if kind == "agr" and m: b += x * (sum(PK[f][tid][j] == kv for f in NAMES[1:] if j < len(PK[f][tid])) >= 2)
        elif kind == "ftol":
            p, ds = PV[tid][j]
            if c7[j] is not None: b += 2 * (kv == c7[j] or (p is not None and fmatch(v, p, iter(ds))))
        elif kind == "avg":
            b += x * sum(PK[f][tid][j] == kv for f in fs if j < len(PK[f][tid]) and PK[f][tid][j] is not None) / len(fs)
        elif kind == "maj":
            c = votes(tid, j, fs)
            b += x * (kv is not None and c.get(kv, 0) >= need)
    if kind == "all" and allm and any(c is not None for c in c7): b += x
    return b
CFG = {"44f": ("none", 0, [], 0), "53c": ("c7", 2, [], 0)}
import os
if os.environ.get("SWEEP") == "2":  # E160b: neighbours of maj5>=3 L2 (robustness)
    S5 = NAMES[:5]
    SUBS = {"5": S5, "c7x3+scb": NAMES[:3] + [NAMES[6]], "c7x3+dsb": NAMES[:4], "c7x3+dsbx2+scb": S5 + [NAMES[6]],
            "c7+seq+dsb+scb+sc2": [NAMES[0], NAMES[1], NAMES[3], NAMES[6], NAMES[5]],
            "noharness4": [NAMES[0], NAMES[1], NAMES[3], NAMES[6]]}
    for sn, fs in SUBS.items():
        for need in range(2, len(fs) + 1):
            for L in (1, 2, 3):
                CFG[f"maj[{sn}]>={need} L{L}"] = ("maj", L, fs, need)
else:
    CFG.update({"ftol": ("ftol", 2, [], 0), "c7+agr1": ("agr", 1, [], 0), "c7+agr2": ("agr", 2, [], 0),
                "all+1": ("all", 1, [], 0), "all+2": ("all", 2, [], 0)})
    for K in (3, 5, 7):
        for L in (2, 3, 4):
            CFG[f"avg{K} L{L}"] = ("avg", L, NAMES[:K], 0)
        for need in (2, 3):
            if need <= K: CFG[f"maj{K}>={need} L2"] = ("maj", 2, NAMES[:K], need)
def choose(row, texts, cfg):
    key = (row["task_id"], tuple(texts))
    if key not in excache: excache[key] = g["run_candidates"](row, texts)
    codes, outs = excache[key]
    cl, first = collections.defaultdict(float), {}
    for i, o in enumerate(outs):
        if not o: continue
        k = k1(o); cl[k] += rule_w(row, o); first.setdefault(k, i)
    if not cl: return codes[0]
    if cfg[0] == "none": return codes[first[max(cl, key=lambda k: (cl[k], -first[k]))]]
    bs = {k: bonus(row["task_id"], outs[first[k]], cfg) for k in cl}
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
