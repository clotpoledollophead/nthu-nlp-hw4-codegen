"""E329, step 1: which strength brings the right result into the programs of most labelled tasks (59 disputed tasks, exact sentences)? Prints a table and writes strength.txt: the strength above 1 with the most tasks whose right result has
at least a tenth of the programs; ties: higher mean share of right programs. Only labelled tasks are used. Written with Claude."""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
OWN = Path(__file__).resolve().parent; FILES = sys.argv[1:]; sys.argv = ["x"]; sys.path[:0] = [str(OWN.parent / "e213"), str(OWN.parent / "e221"), str(OWN.parent / "e248")]
from common213 import *
from eval248 import V
S = json.load(open(O / "v89nb/cache/lab89.json"))["style"]; C = json.load(open(O / "v89nb/cache/comp_style_v.json")); known = defaultdict(set)
for k, c in C.items(): known[k.split("|")[0]] |= {V.K(json.loads(c["new"])), V.K(json.loads(c["old"]))}
best = []
for f in FILES:
    R = {json.loads(l)["id"].split("|")[1]: json.loads(l)["texts"] for l in open(OWN / f)}; items = [(t, x) for t, X in R.items() for x in X]
    def run(it):
        t, x = it; row = dict(ROW[t], prompt=S[t]["prompt"])
        try: c = g["clean_code"](x, row); o = g["collect_outputs"](row, c) if c else []; return V.K(o) if o and not V.none(o) else None
        except Exception: return None
    D = defaultdict(Counter)
    for (t, _), o in zip(items, g["sandbox_pool"].map(run, items)): D[t][o] += 1
    right = {t: D[t][V.K(S[t]["ref"])] / len(R[t]) for t in R}; cover = [t for t in R if right[t] >= .1]; new = [t[5:] for t in cover if V.K(S[t]["ref"]) not in known[t]]; strength = float(f.split(".", 1)[1].rsplit(".", 1)[0])
    runs = sum(n for c in D.values() for o, n in c.items() if o) / len(items); share = sum(right.values()) / len(right); rivals = sum(n >= .1 * len(R[t]) and o is not None and o not in known[t] for t, c in D.items() for o, n in c.items())
    print(f"strength {strength:g}: {len(R)} tasks, programs that run {runs:.3f}, mean share of right programs {share:.3f}, tasks with the right result in a tenth of the programs {len(cover)}, new rivals {rivals}, of these right {new}", flush=True)
    if strength > 1: best.append((len(cover), share, strength))
(OWN / "strength.txt").write_text(f"{max(best)[2]:g}\n"); print("chosen:", max(best)[2])
