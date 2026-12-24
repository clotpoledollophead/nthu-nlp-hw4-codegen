"""E344: adds the second model's verdicts to the collected comparisons: "with_M", "without_M", "prec_M" (M = q3 or 7b), same score as in the notebook: mean over the four answers of P(only the other result is correct) - P(only the answer of step 6 is correct).
Usage: signals344.py MODE BASE_TAG OUT_TAG. Written with Claude."""
import json, os, sys
from pathlib import Path
H = Path(__file__).resolve().parent; C = H.parent / "v89nb/cache"; MODE, BASE, OUT = sys.argv[1:4]; comp = json.load(open(C / f"comp_{MODE}{BASE}.json")); J = lambda f: [json.loads(l) for l in open(f)] if Path(f).exists() else []; n = {}
key_of = lambda k, c: (k.split("|")[0], c["new"], c["old"])
for m in ("q3", "7b"):
    A = {r["id"]: r for i in (1, 2, 3) for r in J(H / f"out344_{i}_{m}.jsonl")}
    for step, field, tag in (("with_rules", "with", "x" if MODE == "short2" else "n92"), ("without_rules", "without", "x" if MODE == "short2" else "n92"), ("with_precedents", "prec", "xpr" if MODE == "short2" else "pr")):
        V = {}
        for r in J(C / f"dump_{step}_{MODE}_{tag}.jsonl"):
            if r["id"] in A: k, order = r["key"].rsplit("|", 1); V.setdefault(k, {})[order] = [(p["b"] - p["a"]) * (1 if order == "old first" else -1) for p in A[r["id"]]["p"]]
        if not V: continue
        src = json.load(open(C / f"comp_{MODE}_{tag}.json")); byname = {key_of(k, src[k]): v for k, v in V.items() if k in src and len(v) == 2}
        for k, c in comp.items():
            v = byname.get(key_of(k, c))
            if v: s = [x for o in v.values() for x in o]; c[f"{field}_{m}"] = sum(s) / len(s); n[f"{field}_{m}"] = n.get(f"{field}_{m}", 0) + 1
f = C / f"comp_{MODE}{OUT}.json"; f.with_suffix(".new").write_text(json.dumps(comp)); os.replace(f.with_suffix(".new"), f); (C / f"duels_{MODE}{OUT}.json").write_text("{}"); print(MODE, OUT, len(comp), "comparisons; added:", n)
