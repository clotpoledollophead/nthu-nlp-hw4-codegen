"""E359, side question ("how about parameters"): temperature 0.6 (file a) against 1.0 (file b) for one reasoning model on the disputed labelled tasks, four programs each. Share of right programs, tasks with a right program, tasks whose most frequent result is right,
different results per task, cut thoughts; also next to the four programs that are in the pipeline now. Bootstrap over tasks for the difference of the shares. Decides nothing (the rule of E359 does). Usage: temp359.py q3|q35. Written with Claude."""
import json, os, sys
from collections import Counter, defaultdict
import numpy as np
S_ = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); os.environ["TAG"] = "_n92"; sys.argv = ["x"]; sys.path.insert(0, f"{HERE}/../v89nb")
from score89 import *
O_ = f"{HERE}/.."; sys.path[:0] = [f"{O_}/e213", f"{O_}/e221"]; cwd = os.getcwd(); os.chdir(f"{O_}/e244"); from common213 import *; os.chdir(cwd)
OLD = json.load(open(f"{O_}/e340/programs_orig.json")); FILES = {"0.6": f"{HERE}/out_shortlab_{S_}.a.jsonl", "1.0": f"{HERE}/out_shortlab_{S_}.b.jsonl"}
def run(it):
    t, x = it; r = dict(ROW[t], prompt=L["orig"][t]["prompt"])
    try: c = g["clean_code"](x, r); o = g["collect_outputs"](r, c) if c else []; return V.K(o) if o and not V.none(o) else None
    except Exception: return None
R = {}; CUT = {}
for n, f in FILES.items():
    rec = [r for r in map(json.loads, open(f))]; items = [(r["id"].split("|")[-1], x) for r in rec for x in r["texts"]]; D = defaultdict(list)
    for (t, _), o in zip(items, g["sandbox_pool"].map(run, items)): D[t].append(o)
    R[n] = D; CUT[n] = np.mean([c for r in rec for c in r["cut"]])
ref = {t: V.K(L["orig"][t]["ref"]) for t in R["0.6"]}; key = "q3first" if S_ == "q3" else "q35"; now = defaultdict(list)
for t in ref:
    for k, b in OLD[t]["results"].items():
        if key in b: now[t] += [V.K(json.loads(k))] * sum(b[key].values())
    now[t] += [None] * (4 - len(now[t]))
R = {"now (0.6)": now, **R}; T = sorted(set.intersection(*(set(D) for D in R.values()))); clean = [t for t in T if t not in BE]
for name, X in (("all", T), ("without the rule tasks", clean)):
    print(f"--- {name}: {len(X)} tasks")
    for n, D in R.items():
        c = {t: Counter(o for o in D[t] if o) for t in X}
        print(f"{n:9} right programs {np.mean([sum(o == ref[t] for o in D[t]) / len(D[t]) for t in X]):.3f} | tasks with a right program {sum(ref[t] in D[t] for t in X)} | most frequent result right {sum(bool(c[t]) and max(c[t], key=c[t].get) == ref[t] for t in X)} | different results per task {np.mean([len(c[t]) for t in X]):.2f} | no result {np.mean([sum(o is None for o in D[t]) / len(D[t]) for t in X]):.3f}" + (f" | cut thoughts {CUT[n]:.3f}" if n in CUT else ""))
share = lambda D, t: sum(o == ref[t] for o in D[t]) / len(D[t]); d = np.array([share(R["1.0"], t) - share(R["0.6"], t) for t in T]); rng = np.random.RandomState(0); b = [d[rng.randint(0, len(d), len(d))].mean() for _ in range(2000)]
print(f"1.0 minus 0.6: {d.mean():+.3f} +- {np.std(b):.3f}; better in {(d > 0).sum()}, worse in {(d < 0).sum()} tasks"); seen = lambda D: {t for t in T if ref[t] in D[t]}
print("right program only with 1.0:", len(seen(R["1.0"]) - seen(R["0.6"]) - seen(now)), "| only with 0.6 (new seed):", len(seen(R["0.6"]) - seen(R["1.0"]) - seen(now)), "| only in the present ones:", len(seen(now) - seen(R["1.0"]) - seen(R["0.6"])))
