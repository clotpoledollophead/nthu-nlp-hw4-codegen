"""E150 step 2: precision of model-written properties (prop150_*.json) as a debugger, offline 131 tasks.
Each distinct candidate runs inside a wrapper that calls the candidate, then prop_check(args, result), on the graded
inputs (G) and on E148's mutated extra inputs (X). Verdict per input: ok / fail / crash (candidate) / cherr (check).
A property is trusted for a task only if at least one live candidate passes it everywhere and it errors on < half
of the (candidate, input) pairs. A candidate "violates" if a trusted property returns False on any input.
Reports: for the 44f winner, violated&wrong / violated&right / clean&wrong (precision and recall of the debugger),
and votes where violators get weight x w.
Usage: e150prop47.py SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys
SEEDS = [int(a) for a in sys.argv[1:]]
sys.argv = sys.argv[:1]
__file__ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e138rules47.py"
exec(open(__file__).read().split("KINDS=")[0])
_e148 = open(ROOT / "outputs-47/e148ext47.py").read()
exec(_e148[_e148.index("NX = 16"):_e148.index("xin = {}")])  # mut, extra_inputs
from concurrent.futures import ThreadPoolExecutor
PROPS = {m: J.loads((ROOT / f"outputs-47/prop150_{m}.json").read_text()) for m in ("sc", "c7")
         if (ROOT / f"outputs-47/prop150_{m}.json").exists()}
WRAP = """
def __pw(*__a):
    import copy as __cp
    try:
        __r = {entry}(*__cp.deepcopy(__a))
    except BaseException:
        return "crash"
    try:
        __ok = prop_check(__cp.deepcopy(__a), __r)
    except AssertionError:
        return "fail"
    except BaseException:
        return "cherr"
    return "fail" if __ok is False else "ok"
"""
def rule_w(row, o):
    if degen(row, o, "both"): return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1
X = {}
def xins(row):
    if row["task_id"] not in X: X[row["task_id"]] = extra_inputs(row)
    return X[row["task_id"]]
VC = {}
def verdict(row, code, m):
    """(verdicts on G, verdicts on X) or None if the property is missing / the run died."""
    k = (row["task_id"], code, m)
    if k in VC: return VC[k]
    p = PROPS[m].get(row["task_id"], {}).get("code")
    res = None
    if p and code:
        src = code + "\n\n" + p + "\n" + WRAP.format(entry=row["entry_point"])
        ins = row["inputs"] + xins(row)
        v = g["collect_outputs"](dict(row, entry_point="__pw", inputs=ins), src)
        if not v:  # one input timed out: run one at a time
            v = [(g["collect_outputs"](dict(row, entry_point="__pw", inputs=[s]), src) or ["dead"])[0] for s in ins]
        n = len(row["inputs"]); res = (v[:n], v[n:])
    VC[k] = res; return res

def violations(row, codes, outs, m, use_x):
    live = sorted({c for c, o in zip(codes, outs) if o})
    with ThreadPoolExecutor(8) as ex: vs = dict(zip(live, ex.map(lambda c: verdict(row, c, m), live)))
    vs = {c: v for c, v in vs.items() if v}
    if not vs: return set()
    flat = {c: (v[0] + v[1] if use_x else v[0]) for c, v in vs.items()}
    allv = [x for f in flat.values() for x in f]
    if sum(x == "cherr" for x in allv) >= len(allv) / 2: return set()
    bad = {c for c, f in flat.items() if "fail" in f}
    if len(bad) == len(flat): return set()  # rejects everything: untrusted
    return bad

def P(tid, c):
    if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](rows[tid], c)
    return cache[(tid, c)]
CFG = []
for m in list(PROPS) + (["sc&c7", "sc|c7"] if len(PROPS) == 2 else []):
    for ux in (False, True):
        for w in (0.3, 0.1):
            CFG.append((m, ux, w))
acc = collections.defaultdict(list); diag = collections.Counter()
for s in SEEDS:
    sc, c7 = load(R21 / f"raw-21_v21t-sc-s{s}.jsonl"), load(R21 / f"raw-21_v21t-c7-s{s}.jsonl")
    res = collections.Counter()
    for tid, row in rows.items():
        texts = sc[tid]["greedy"] + c7[tid]["greedy"] + sc[tid]["samples"] + c7[tid]["samples"]
        key = (tid, tuple(texts))
        if key not in excache: excache[key] = g["run_candidates"](row, texts)
        codes, outs = excache[key]
        ws = [rule_w(row, o) for o in outs]
        i = wvote(outs, ws); res["44f"] += P(tid, codes[i])
        for m, ux, w in CFG:
            if "&" in m or "|" in m:
                a, b = violations(row, codes, outs, "sc", ux), violations(row, codes, outs, "c7", ux)
                bad = a & b if "&" in m else a | b
            else: bad = violations(row, codes, outs, m, ux)
            name = f"{m} {'G+X' if ux else 'G'} w{w}"
            if w == 0.3:
                d = ("viol" if codes[i] in bad else "clean") + ("&right" if P(tid, codes[i]) else "&wrong")
                diag[(f"{m} {'G+X' if ux else 'G'}", d)] += 1
                diag[(f"{m} {'G+X' if ux else 'G'}", "cand viol&right")] += sum(P(tid, c) for c in bad)
                diag[(f"{m} {'G+X' if ux else 'G'}", "cand viol&wrong")] += sum(not P(tid, c) for c in bad)
            j = wvote(outs, [x * (w if c in bad else 1) for x, c in zip(ws, codes)])
            res[name] += P(tid, codes[j])
    for k, v in res.items(): acc[k].append((s, v))
    print(s, dict(res), flush=True)
b44 = dict(acc["44f"])
for k, v in acc.items():
    d = [x - b44[s] for s, x in v]
    print("AVG", k, [x for _, x in v], round(sum(x for _, x in v) / len(v), 2), "vs 44f %+.2f" % (sum(d) / len(d)),
          "w/l", sum(x > 0 for x in d), sum(x < 0 for x in d))
print("DIAG (44f winner; distinct violating candidates)")
for k in sorted({k for k, _ in diag}):
    print(" ", k, {d: diag[(k, d)] for kk, d in diag if kk == k})
