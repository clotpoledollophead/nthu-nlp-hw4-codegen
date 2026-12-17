"""E166: MBUPP-style one-to-many voting (Rahman et al., Findings of EMNLP 2024: MBPP descriptions underspecify
the output data structure; MBUPP accepts any of several equivalent assertion sets: dict <-> list of pairs, set/tuple
<-> list, numbers <-> strings, bool <-> int). Two-level vote on the 53c configuration:
  level 1: candidates are grouped by a format-free key (the same answer in another data structure joins the group);
           group score = votes + L1 * recalled-output bonus matched format-free
  level 2: inside the winning group, the exact output with the most votes + L2 * exact bonus (53c) wins
Variants: which normalisations are on (all / struct only / numstr only).
Usage: e166score47.py SEED ..."""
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
STRUCT = True
CFG = {"53c": (None, 2, False, True)}
for nm, numstr, struct in (("all", True, True), ("struct", False, True), ("numstr", True, False)):
    for L1 in (1, 2, 3):
        CFG[f"{nm} L1={L1}"] = (L1, 2, numstr, struct)
def norm(v, numstr):
    if isinstance(v, bool): return int(v)
    if isinstance(v, (int, float)):
        return round(float(v), 6) if numstr else v
    if isinstance(v, str) and numstr:
        try: return round(float(v.strip()), 6)
        except Exception: return v
    if isinstance(v, dict) and STRUCT:
        return sorted(([norm(k, numstr), norm(x, numstr)] for k, x in v.items()), key=repr)
    if isinstance(v, (set, frozenset)) and STRUCT:
        return sorted((norm(x, numstr) for x in v), key=repr)
    if isinstance(v, (list, tuple)):
        return [norm(x, numstr) for x in v]
    if isinstance(v, dict): return {k: norm(x, numstr) for k, x in v.items()}
    return v
def fk(v, numstr):
    try: return J.dumps(norm(v, numstr), sort_keys=True, default=repr)
    except Exception: return repr(v)
PREDV = {}
for t, v in J.loads((ROOT / "outputs-47" / "pred153_c7b.json").read_text()).items():
    l = []
    for x in v:
        try: l.append(ast.literal_eval(x))
        except Exception: l.append(KeyError)
    PREDV[t] = l
def choose(row, texts, L1, L2, numstr):
    key = (row["task_id"], tuple(texts))
    if key not in excache: excache[key] = g["run_candidates"](row, texts)
    codes, outs = excache[key]
    p = PRED[row["task_id"]]; pv = PREDV[row["task_id"]]
    grp, cl, first = collections.defaultdict(float), collections.defaultdict(float), {}
    gof = {}
    for i, o in enumerate(outs):
        if not o: continue
        w = rule_w(row, o); k = k1(o); cl[k] += w; first.setdefault(k, i)
        gof.setdefault(k, tuple(fk(v, numstr) for v in o))
    if not cl: return codes[0]
    for k in cl: grp[gof[k]] += cl[k]
    exact = lambda o: sum(x is not None and kb(v) == x for v, x in zip(o, p))
    loose = lambda o: sum(x is not KeyError and fk(v, numstr) == fk(x, numstr) for v, x in zip(o, pv))
    gbest = {}
    for k in cl: gbest.setdefault(gof[k], k)
    if L1 is None:  # plain 53c
        return codes[first[max(cl, key=lambda k: (cl[k] + L2 * exact(outs[first[k]]), -first[k]))]]
    gs = max(grp, key=lambda gk: (grp[gk] + L1 * loose(outs[first[gbest[gk]]]), -first[gbest[gk]]))
    ks = [k for k in cl if gof[k] == gs]
    return codes[first[max(ks, key=lambda k: (cl[k] + L2 * exact(outs[first[k]]), -first[k]))]]
acc = collections.defaultdict(list); nsplit = collections.Counter()
for s in SEEDS:
    sc, c7 = load(R21 / f"raw-21_v21t-sc-s{s}.jsonl"), load(R21 / f"raw-21_v21t-c7-s{s}.jsonl")
    res = collections.Counter()
    for tid, row in rows.items():
        base = sc[tid]["greedy"] + c7[tid]["greedy"] + sc[tid]["samples"] + c7[tid]["samples"]
        for name, (L1, L2, numstr, struct) in CFG.items():
            STRUCT = struct
            c = choose(row, base, L1, L2, numstr)
            if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            res[name] += cache[(tid, c)]
    for k, v in res.items(): acc[k].append((s, v))
    print(s, dict(res), flush=True)
b = dict(acc["53c"])
for k, v in acc.items():
    d = [x - b[s] for s, x in v]
    print("AVG", k, [x for _, x in v], round(sum(x for _, x in v) / len(v), 2),
          "vs 53c %+.2f w/l %d %d" % (sum(d) / len(d), sum(x > 0 for x in d), sum(x < 0 for x in d)))
