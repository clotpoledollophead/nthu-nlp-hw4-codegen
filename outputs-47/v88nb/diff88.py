import sys; sys.argv = ["check88.py"]
import io, contextlib
exec(open("check88.py").read().split("ok = lambda name")[0], globals())
from collections import Counter
key = g["answer_key"]; TQ = json.load(open(O / "e214/tb.jsonl.options.json")); P = json.load(open(O / "e221/pool221.json")); PT = json.load(open(O / "e213/pool_orig.json")); rows = {r["task_id"]: r for r in g["TRAIN"] + g["TASKS"]}
def show(t, pool):
    src = g["SOURCES"][t]; names = {"coder": "c7", "qwen3": "q3", "qwen3_first": "q3first", "qwen35": "q35"}; print("==", t, "train" if t in {r["task_id"] for r in g["TRAIN"]} else "dev/test")
    for a, b in names.items():
        x = Counter(key(o)[:70] for o in g["run_codes"](rows[t], src[a]) if o); y = Counter(key(o)[:70] for o in pool[t][b] if o)
        if x != y: print("   ", a, "notebook only:", (x - y).most_common(3), "| experiment only:", (y - x).most_common(3))
for t in ("MBPP/899", "MBPP/907"): show(t, PT); print("   notebook options", [key(o)[:60] for o in g["OPTIONS"][t]]); print("   experiment      ", [key(o)[:60] for o in TQ[t]["options"]])
for t in ("MBPP/590", "MBPP/737", "MBPP/794"): show(t, P)
print("in pool221:", [t in P for t in ("MBPP/590", "MBPP/737", "MBPP/794")], "pool size", len(P)); names = {r["task_id"] for r in g["TRAIN"] + g["DEV"]}; print("labelled tasks missing in pool221:", sorted(names - set(P)))
