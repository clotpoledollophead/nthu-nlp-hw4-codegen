"""Scope of the V78 rules on the saved candidate outputs (test and validation tasks; no sandbox). Written with Claude."""
import json, sys
from collections import Counter
from pathlib import Path
O = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(O), str(O / "v47")]
import rules58 as R, try73 as V
J = lambda p: [json.loads(l) for l in open(p, encoding="utf-8-sig") if l.strip()]
T = {r["task_id"]: r for r in J(O.parent / "data/test.jsonl")}; D = {t: r["prompt"].split("\n\nImplement")[0] for t, r in T.items()}
R.MISSING = R.stated_missing(D.values()); R.NAME_CAPITALS = True
print("stated:", {k: dict(v) for k, v in R.MISSING.items()}, "| usual:", {k: R.usual_missing(k) for k in R.MISSING})
for d in D.values():
    m = R._STATES.search(d)
    if m and "return true" not in d.lower(): print("   ", R.answer_kind(d), m[1], "|", d[:150].replace("\n", " "))
P = json.load(open(O / "v77/pool_test.json"))
print("silent descriptions that look for one item:", sum(bool(R.fires(D[t], ("j",))) and not R._SAYS.search(D[t]) for t in D))
for t, r in T.items():
    broke, cap = Counter(), Counter()
    for s in ("c7", "q3", "q35"):
        for k, b, c in P[t].get(s, []):
            if k:
                o = json.loads(k); broke[(s, k[:70])] += bool(R.violations(D[t], r["inputs"], o, ("j",))); cap[(s, k[:70])] += R.name_capitals(D[t], r["inputs"], o) != o
    if +broke: print("idea 1 removes", t, dict(+broke))
    if +cap: print("ideas 2/3 rewrite", t, dict(+cap))
# validation tasks: the rewritten descriptions with the reference answers
W = {x["task_id"]: x for x in J(O / "val63/tasks.jsonl")} if (O / "val63/tasks.jsonl").exists() else {}
print("validation descriptions file:", bool(W))
