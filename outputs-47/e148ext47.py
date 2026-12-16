"""E148: extra-input behavioural agreement on top of 44f (CoTT 2026 type-aware mutation; MBR-exec / Semantic Voting).
For each task, the graded inputs are mutated by type (ints +-1 / 0 / x2, strings / lists reversed, shortened,
extended, sorted) into up to NX extra inputs. Every candidate is run on them; no expected outputs are used.
Clusters are still formed by the outputs on the graded inputs (those are what we submit); the extra inputs only
re-weight clusters:
  44f        baseline (E138 filter + E144 partial-None)
  tie        44f, but when the top two clusters are within MARGIN weight, pick the one whose members agree more
             (extra-input behaviour) with the rest of the pool
  soft L     cluster score = 44f weight + L * mean agreement of its members with all other candidates
  crash      candidates crashing on > half of the extra inputs while the pool median crashes on none -> x0.5
Usage: e148ext47.py SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys
SEEDS = [int(a) for a in sys.argv[1:]]
sys.argv = sys.argv[:1]
__file__ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e138rules47.py"
exec(open(__file__).read().split("KINDS=")[0])
k1 = lambda v: J.dumps(g["canonical"](v), sort_keys=True, default=repr)
NX = 16

def mut(v):
    out = []
    if isinstance(v, bool): return [not v]
    if isinstance(v, int): return [v + 1, v - 1, 0, v * 2, -v]
    if isinstance(v, float): return [v + 1.5, v / 2, 0.0]
    if isinstance(v, str):
        r = [v[::-1], v[:-1], v + v[-1:], v.upper(), v.lower(), v.replace(" ", "", 1)]
        return [x for x in r if x != v]
    if isinstance(v, (list, tuple)):
        t = type(v); r = [t(v[::-1]), t(v[:-1]), t(list(v) + list(v[-1:]))]
        try: r.append(t(sorted(v)))
        except TypeError: pass
        if v and all(isinstance(x, int) and not isinstance(x, bool) for x in v): r.append(t([x + 1 for x in v]))
        return [x for x in r if x != v]
    return out

def extra_inputs(row):
    seen, res = set(row["inputs"]), []
    for s in row["inputs"]:
        try: args = ast.literal_eval(s)
        except Exception: continue
        if not isinstance(args, tuple): args = (args,)
        for j, a in enumerate(args):
            for m in mut(a):
                new = args[:j] + (m,) + args[j + 1:]
                try: txt = "(" + "".join(repr(x) + ", " for x in new) + ")"
                except Exception: continue
                if txt not in seen: seen.add(txt); res.append(txt)
    random.Random(row["task_id"]).shuffle(res)
    return res[:NX]

xin = {}; xout = {}
def ext(row, code):
    tid = row["task_id"]
    if tid not in xin: xin[tid] = extra_inputs(row)
    if not xin[tid] or not code: return None
    if (tid, code) not in xout:
        # run one input at a time so one crash does not void the rest
        vals = []
        for s in xin[tid]:
            o = g["collect_outputs"](dict(row, inputs=[s]), code)
            vals.append(k1(o[0]) if o and o[0] is not None else None)
        xout[(tid, code)] = vals
    return xout[(tid, code)]

def rule_w(row, o):
    if degen(row, o, "both"): return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1

def agree(a, b):
    if a is None or b is None: return 0.0
    n = sum(x is not None and x == y for x, y in zip(a, b)); return n / len(a)

def choose(row, texts, method, lam=0.0):
    key = (row["task_id"], tuple(texts))
    if key not in excache: excache[key] = g["run_candidates"](row, texts)
    codes, outs = excache[key]
    ws = [rule_w(row, o) for o in outs]
    if method == "44f": return codes[wvote(outs, ws)]
    live = [i for i, o in enumerate(outs) if o]
    if not live: return codes[0]
    uniq = list(dict.fromkeys(codes[i] for i in live))
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda c: ext(row, c), uniq))
    E = {i: ext(row, codes[i]) for i in live}
    if method == "crash":
        cr = {i: (sum(v is None for v in E[i]) / len(E[i]) if E[i] else 0) for i in live}
        med = sorted(cr.values())[len(cr) // 2]
        for i in live:
            if med == 0 and cr[i] > 0.5: ws[i] *= 0.5
        return codes[wvote(outs, ws)]
    cl, first = collections.defaultdict(list), {}
    for i in live:
        k = k1(outs[i]); cl[k].append(i); first.setdefault(k, i)
    W = {k: sum(ws[i] for i in m) for k, m in cl.items()}
    def ag(k):
        m = cl[k]; others = [j for j in live]
        return sum(sum(ws[j] * agree(E[i], E[j]) for j in others if j != i) for i in m) / len(m) / max(1, sum(ws[j] for j in others))
    if method == "tie":
        top = sorted(W, key=lambda k: (-W[k], first[k]))
        if len(top) > 1 and W[top[0]] - W[top[1]] <= lam:
            b = max(top[:2], key=lambda k: (ag(k), W[k], -first[k]))
        else: b = top[0]
    else:  # soft
        b = max(W, key=lambda k: (W[k] + lam * len(cl[k]) * ag(k), -first[k]))
    return codes[first[b]]

CFG = [("44f", "44f", 0), ("tie m0", "tie", 0), ("tie m1", "tie", 1), ("tie m2", "tie", 2),
       ("soft .5", "soft", 0.5), ("soft 1", "soft", 1), ("crash", "crash", 0)]
acc = collections.defaultdict(list)
for s in SEEDS:
    sc, c7 = load(R21 / f"raw-21_v21t-sc-s{s}.jsonl"), load(R21 / f"raw-21_v21t-c7-s{s}.jsonl")
    res = {}
    for tid, row in rows.items():
        texts = sc[tid]["greedy"] + c7[tid]["greedy"] + sc[tid]["samples"] + c7[tid]["samples"]
        for name, m, lam in CFG:
            c = choose(row, texts, m, lam)
            if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            res[name] = res.get(name, 0) + cache[(tid, c)]
    for k, v in res.items(): acc[k].append((s, v))
    print(s, res, flush=True)
b44 = dict(acc["44f"])
for k, v in acc.items():
    d = [x - b44[s] for s, x in v]
    print("AVG", k, [x for _, x in v], round(sum(x for _, x in v) / len(v), 2), "vs 44f %+.2f" % (sum(d) / len(d)),
          "w/l", sum(x > 0 for x in d), sum(x < 0 for x in d))
