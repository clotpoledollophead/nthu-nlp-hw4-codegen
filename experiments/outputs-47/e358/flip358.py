"""The single votes behind the comparisons of some tasks, old (_g) and new judge text (_f): p(new) - p(old) of every answer, with and without rules, and the slower look."""
import json, os, sys
os.environ["TAG"] = "_g"; TS = sys.argv[1].split(","); sys.argv = ["x"]; sys.path.insert(0, "."); from score89 import *
CA = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v89nb/cache"; out = {}
for tag, dump in (("_g", "_dg"), ("_f", "_f")):
    D = {}
    for w in ("with", "without"):
        for r in map(json.loads, open(f"{CA}/dump_{w}_rules_test{dump}.jsonl")):
            k, o = r["key"].rsplit("|", 1)
            if k.split("|")[0][5:] in TS: D.setdefault((k, w), []).extend([round((p["b"] - p["a"]) * (1 if o == "old first" else -1), 2) for p in r["p"]] + ["|"])
    G = json.load(open(f"{CA}/comp_test{tag}.json"))
    for k, c in G.items():
        if k.split("|")[0][5:] in TS:
            K = "J P R T G".split(); out.setdefault(k, {})[tag] = (round(total(c, K), 2), D.get((k, "with")), D.get((k, "without")), c["think"], round(c["plain"], 2), None if c["reverse"] is None else round(c["reverse"], 2), c["new"][:90], c["old"][:90])
for t in TS:
    ks = [k for k in out if k.split("|")[0][5:] == t]; ks.sort(key=lambda k: -max(v[0] for v in out[k].values()))
    for k in ks[:2]:
        print(f"== {k}  new {list(out[k].values())[0][6]}  old {list(out[k].values())[0][7]}  P {list(out[k].values())[0][4]} R {list(out[k].values())[0][5]}")
        for tag, v in out[k].items(): print(f"   {tag}: sum {v[0]} (needs 1.10) | with rules {v[1]} | without {v[2]} | slow {v[3]}")
