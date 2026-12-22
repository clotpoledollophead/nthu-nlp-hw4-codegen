"""Do the V78 rules touch the labelled tasks? Validation candidates (rewritten descriptions) and the given train/dev references
(original descriptions), which must not break the rules. Written with Claude."""
import ast, json, sys
from collections import Counter
from pathlib import Path
O = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(O), str(O / "v47")]
import rules58 as R
J = lambda p: [json.loads(l) for l in open(p, encoding="utf-8-sig") if l.strip()]
desc = lambda r: r["prompt"].split("\n\nImplement")[0]
R.MISSING = R.stated_missing([desc(r) for r in J(O.parent / "data/test.jsonl")]); R.NAME_CAPITALS = True
solved = {r["task_id"]: r for f in ("train", "dev") for r in J(O.parent / f"data/{f}.jsonl")}; new = json.load(open(O / "val63/rewrites.json")); P = json.load(open(O / "v77/pool_val.json"))
inputs, refs = {}, {}
for t, r in solved.items():
    a, v = [], []
    for s in r["test_list"]:
        try:
            c = ast.parse(s).body[0].test; call = next(n for n in ast.walk(c) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == r["entry_point"])
            a.append("(" + "".join(ast.unparse(x) + ", " for x in call.args) + ")"); v.append(ast.literal_eval(c.comparators[0]))
        except Exception: pass
    if a and len(a) == len(v): inputs[t], refs[t] = a, v
bad = [t for t in refs for d in (desc(solved[t]), new.get(t, "")) if d and (R.violations(d, inputs[t], refs[t], ("j",)) or R.name_capitals(d, inputs[t], refs[t]) != refs[t])]
print(f"{len(refs)} train/dev references checked with the original and the rewritten description: {len(bad)} break a V78 rule or would be rewritten {bad}")
touched = Counter()
for t, e in P.items():
    if t in inputs and t in new:
        for s in ("c7", "q3", "q35"):
            for k, b, c in e.get(s, []):
                if k:
                    o = json.loads(k); touched[t] += bool(R.violations(new[t], inputs[t], o, ("j",))) or R.name_capitals(new[t], inputs[t], o) != o
print("validation tasks with a candidate the V78 rules touch:", dict(+touched))
print("train/dev descriptions that idea 1 matches (silent, looks for one item):", sum(bool(R.fires(d, ("j",))) and not R._SAYS.search(d) for d in map(desc, solved.values())))
