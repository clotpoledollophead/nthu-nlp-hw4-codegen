"""V69: routing without the 1.5B (V66-V68 leave it out of the vote, so it may not decide the routing either: 3-model limit).
A task goes to Qwen3 when the largest 7B output group (40 samples, all-None groups never count) is < 0.9 of them.
Compares with V61's routed set and lists what is missing. Written with help from Claude (Anthropic)."""
import json, sys
from collections import Counter
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import common47 as C
g = C.g
D = Path(sys.argv[1] if len(sys.argv) > 1 else "../v61")
def load(n):
    o = {}
    for x in map(json.loads, open(D / n)): o.setdefault(x["task_id"], []).extend(x["samples"])
    return o
A, B = load("s2_2026.jsonl"), load("s2_2027.jsonl")
old = {json.loads(l)["id"] for l in open(D / "q4_out.jsonl")}
res = {}
for r in C.TASKS:
    t = r["task_id"]
    for name, tx in (("40", A[t] + B[t]), ("20", A[t])):
        _, outs = g["run_candidates"](r, tx) if r["inputs"] else (None, [])
        c = Counter(json.dumps(o, sort_keys=True) for o in outs if o and not all(v is None for v in o))
        res.setdefault(name, {})[t] = max(c.values(), default=0) / len(tx)
for name, s in res.items():
    for th in (0.9, 0.95):
        new = {t for t, v in s.items() if v < th}
        print(f"7B x{name} < {th}: {len(new)} routed (V61 {len(old)}) | added {len(new - old)} | dropped {len(old - new)}")
json.dump(res["40"], open("../v66/share7b.json", "w"))
new = {t for t, v in res["40"].items() if v < 0.9}
print("added:", *sorted(new - old)); print("dropped:", *sorted(old - new))
