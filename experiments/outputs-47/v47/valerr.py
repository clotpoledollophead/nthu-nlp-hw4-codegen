"""Error analysis on the E198 validation set (train/dev tasks with one-sentence test-style descriptions): every task V61's
pipeline answers wrongly, with the reference output. Run with HW4_VAL=../val63/rewrites.json. Written with help from Claude."""
import json, sys
from collections import Counter
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import common47 as C
g = C.g
def canon(v):
    if isinstance(v, bool): return v
    if isinstance(v, (int, float)): return float(f"{v:.9g}")
    if isinstance(v, list): return [canon(x) for x in v]
    if isinstance(v, dict): return {k: canon(x) for k, x in v.items()}
    return v
K = lambda o: json.dumps(canon(o), sort_keys=True)
rs = C.DEV; ref = dict(zip([r["task_id"] for r in rs], g["sandbox_pool"].map(lambda r: g["collect_outputs"](r, r["code"]), rs)))
V = json.load(open("../val63/final_v61.json")); P = json.load(open("../val63/pool.json"))
bad = [r for r in rs if ref[r["task_id"]] and K(ref[r["task_id"]]) != K(V.get(r["task_id"]) or [])]
print(f"{len(bad)} wrong of {sum(bool(v) for v in ref.values())}")
for r in bad:
    t = r["task_id"]; print("\n##", t, "|", r["prompt"].split("\n\nImplement")[0], "|", r["prompt"].split("function:\n")[-1].strip())
    print("   original:", r["orig_prompt"].split("\n\nImplement")[0][:260].replace("\n", " "))
    for i, (a, b) in enumerate(zip(ref[t], V.get(t) or [None] * 9)):
        if K(a) != K(b): print("   call", r["inputs"][i][:140], "\n      right", json.dumps(a)[:170], "\n      V61  ", json.dumps(b)[:170]); break
    pool = P.get(t); right = 0; tot = 0
    if isinstance(pool, list):
        for x in pool:
            o = x[1] if isinstance(x[1], list) else x[0]
            try: right += K(o) == K(ref[t]); tot += 1
            except Exception: pass
        print("   samples with the right answer:", right, "of", tot)
