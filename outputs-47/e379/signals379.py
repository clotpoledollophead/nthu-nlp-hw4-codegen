"""E379, E380: adds a verdict (files of the notebook's comparison worker, ids MODE|TASK|NUMBER|ORDER) to the collected comparisons: mean over the answers of P(only the other result) - P(only the answer of step 6), like the notebook's signal; matched by task and results. Prints how well it separates right from wrong results, alone and next to the present kinds.
Usage: signals379.py MODE BASE_TAG OUT_TAG FIELD KIND FILE   (MODE: orig, short2, test; FIELD: look, formcheck; KIND: the name in score89.py: JI, FC). Written with Claude."""
import json, os, sys
MODE, BASE, OUT, FIELD, KIND, FILE = sys.argv[1:7]; HERE_ = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(HERE_); FILE = os.path.abspath(FILE); C_ = f"{O7}/v89nb/cache"; comp = json.load(open(f"{C_}/comp_{MODE}{BASE}.json")); src = json.load(open(f"{C_}/comp_{MODE}_{'x' if MODE == 'short2' else 'n92'}.json"))
V_ = {}
for r in map(json.loads, open(FILE)):
    m, k = r["id"].split("|", 1); k, order = k.rsplit("|", 1)
    if m == MODE: V_.setdefault(k, {})[order] = [(p["b"] - p["a"]) * (1 if order == "old first" else -1) for p in r["p"]]
name_ = lambda k, c: (k.split("|")[0], c["new"], c["old"]); by = {name_(k, src[k]): sum(sum(v.values(), [])) / len(sum(v.values(), [])) for k, v in V_.items() if k in src and len(v) == 2}; n = 0
for k, c in comp.items():
    if name_(k, c) in by: c[FIELD] = by[name_(k, c)]; n += 1
f = f"{C_}/comp_{MODE}{OUT}.json"; json.dump(comp, open(f + ".new", "w")); os.replace(f + ".new", f); d = f"{C_}/duels_{MODE}{OUT}.json"; os.path.exists(d) or open(d, "w").write("{}"); print(MODE, OUT, len(comp), "comparisons,", n, "with", FIELD)
if MODE == "test": raise SystemExit
os.environ["TAG"] = "_s4"; sys.argv = ["x"]; sys.path.insert(0, f"{O7}/v89nb")
from score89 import *
KEEP = set(json.load(open(f"{O7}/e308/kept308_form.json")))
def auc(f, clean):
    a, b = [], []
    for k, c in comp.items():
        t = k.split("|")[0]; s = f(c)
        if s is None or c.get(FIELD) is None or (MODE == "short2" and t not in KEEP) or (clean and t in BE): continue
        ref = V.K(L[MODE][t]["ref"])
        if V.K(json.loads(c["new"])) == ref: a.append(s)
        elif V.K(json.loads(c["old"])) == ref: b.append(s)
    return f"{sum((x > y) + 0.5 * (x == y) for x in a for y in b) / max(1, len(a) * len(b)):.3f} ({len(a)}/{len(b)})"
total_ = lambda ks: lambda c: None if any(signal(c, k) is None for k in ks) else sum((1 if k in ("P", "I7") else SAME) * lo(signal(c, k)) for k in ks)
for clean in ((False, True) if MODE != "short2" else (False,)):
    print("without the rule tasks:" if clean else "all:", {" ".join(ks): auc(total_(ks), clean) for ks in (("J",), ("P",), ("EP",), (KIND,), ("J", KIND), ("P", KIND), ("J", "P"), ("J", "P", KIND))})
