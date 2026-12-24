"""E336, scoring: writes cache/comp_MODE_k{0,100,250,500,m}.json = the signals of comp_MODE{BASE} with the comparison's verdict read after k tokens (m = mean of the five points 0, 100, 250, 500 and the end), so that score89.py can score them like any
other version. The slower look keeps the answers that it has. Usage: score336.py [MODE ...] (env BASE, default _n92; OUT336: other result files, comma separated). Written with Claude."""
import json, os, sys
from collections import defaultdict
from pathlib import Path
H = Path(__file__).resolve().parent; C = H.parent / "v89nb/cache"; BASE = os.environ.get("BASE", "_n92"); P = defaultdict(dict)
for f in os.environ.get("OUT336", str(H / "out336.jsonl")).split(","):
    for r in map(json.loads, open(f)): P[r["id"]].setdefault(r["k"], {})[r["n"]] = r["p"]
for mode in sys.argv[1:] or ["orig", "style", "test"]:
    comp = json.load(open(C / f"comp_{mode}{BASE}.json")); V = {}
    for step, field in (("with_rules", "with"), ("without_rules", "without")):
        for r in map(json.loads, open(C / f"dump_{step}_{mode}{BASE}.jsonl")):
            key, order = r["key"].rsplit("|", 1); sign = 1 if order == "old first" else -1; D = P.get(r["id"])
            if not D: continue
            for k, ps in {**{k: list(v.values()) for k, v in D.items()}, 900: r["p"]}.items(): V.setdefault((key, field, k), []).append(sum(sign * (p["b"] - p["a"]) for p in ps) / len(ps))
    for k in (0, 100, 250, 500, "m"):
        new, bad = {}, 0
        for key, c in comp.items():
            c = dict(c)
            for field in ("with", "without"):
                if c[field] is None: continue
                vals = [V.get((key, field, x)) for x in ((0, 100, 250, 500, 900) if k == "m" else (k,))]
                if any(v is None or len(v) != 2 for v in vals): bad += 1; continue
                c[field] = sum(sum(v) / 2 for v in vals) / len(vals)
            new[key] = c
        t = C / f"comp_{mode}_k{k}.json"; t.write_text(json.dumps(new)); (C / f"duels_{mode}_k{k}.json").write_text("{}")
        print(mode, k, len(new), "comparisons", f"({bad} values missing)" if bad else "")
