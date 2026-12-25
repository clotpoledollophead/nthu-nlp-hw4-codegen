"""E377: adds the verdict without the sentence to the collected comparisons (field "nosent"): mean over the four answers of P(only the other result) - P(only the answer of step 6), like the notebook's signal. Also prints how well it separates right from wrong results, alone and next to the present kinds.
Usage: signals377.py MODE BASE_TAG OUT_TAG FILE (MODE: orig, short2, style, test). Written with Claude."""
import json, os, sys
MODE, BASE, OUT, FILE = sys.argv[1:5]; HERE_ = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(HERE_); FILE = os.path.abspath(FILE); C_ = f"{O7}/v89nb/cache"; comp = json.load(open(f"{C_}/comp_{MODE}{BASE}.json")); src = json.load(open(f"{C_}/comp_{MODE}_{'x' if MODE == 'short2' else 'n92'}.json"))
V_ = {}
for r in map(json.loads, open(FILE)):
    m, k = r["id"].split("|", 1); k, order = k.rsplit("|", 1)
    if m == MODE: V_.setdefault(k, {})[order] = [(p["b"] - p["a"]) * (1 if order == "old first" else -1) for p in r["p"]]
name_ = lambda k, c: (k.split("|")[0], c["new"], c["old"]); by = {name_(k, src[k]): sum(sum(v.values(), [])) / len(sum(v.values(), [])) for k, v in V_.items() if k in src and len(v) == 2}; n = 0
for k, c in comp.items():
    if name_(k, c) in by: c["nosent"] = by[name_(k, c)]; n += 1
f = f"{C_}/comp_{MODE}{OUT}.json"; json.dump(comp, open(f + ".new", "w")); os.replace(f + ".new", f); open(f"{C_}/duels_{MODE}{OUT}.json", "w").write("{}"); print(MODE, OUT, len(comp), "comparisons,", n, "with a verdict without the sentence")
if MODE == "test": raise SystemExit
os.environ["TAG"] = "_s4"; sys.argv = ["x"]; sys.path.insert(0, f"{O7}/v89nb")
from score89 import *
KEEP = set(json.load(open(f"{O7}/e308/kept308_form.json")))
def auc(f, clean):
    a, b = [], []
    for k, c in comp.items():
        t = k.split("|")[0]; s = f(c)
        if s is None or (MODE == "short2" and t not in KEEP) or (clean and t in BE): continue
        ref = V.K(L[MODE][t]["ref"])
        if V.K(json.loads(c["new"])) == ref: a.append(s)
        elif V.K(json.loads(c["old"])) == ref: b.append(s)
    return f"{sum((x > y) + 0.5 * (x == y) for x in a for y in b) / max(1, len(a) * len(b)):.3f} ({len(a)}/{len(b)})"
total_ = lambda ks: lambda c: None if any(signal(c, k) is None for k in ks) else sum((1 if k == "P" else SAME) * lo(signal(c, k)) for k in ks)
for clean in ((False, True) if MODE != "short2" else (False,)):
    print("without the rule tasks:" if clean else "all:", {" ".join(ks): auc(total_(ks), clean) for ks in (("J",), ("P",), ("J0",), ("J", "J0"), ("P", "J0"), ("J", "P"), ("J", "P", "J0"))})
