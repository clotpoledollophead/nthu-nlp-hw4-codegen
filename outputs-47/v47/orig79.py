"""Original (unrewritten) train/dev descriptions: how often is the 7B's majority right at each agreement level? Saved step-1 samples
(repro-step2 files: the same prompt as the current step 1). Runs the notebook's sandbox. Written with Claude."""
import json, os, re, sys
from collections import Counter
from pathlib import Path
O = Path(__file__).resolve().parents[1]; H = O / "v77nb"
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(O.parent / "data"), HW4_OUTPUT_DIR="/tmp/claude-1037/s/880155380459/scratchpad/orig79", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None)
g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (H / "nb77_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
rows = {r["task_id"]: r for r in g["TRAIN"] + g["DEV"]}; S = {}
for f in sorted((O.parent / "outputs-21").glob("raw-21_repro-step2-c7-s20*.jsonl")):
    for x in map(json.loads, open(f)):
        if x["task_id"] in rows: S.setdefault(x["task_id"], []).extend(x["samples"])
print("tasks", len(S), "samples per task", Counter(len(v) for v in S.values()))
res = {}
for t, texts in S.items():
    r = rows[t]
    if not r["inputs"]: continue
    codes = [g["clean_code"](x, r) for x in texts]; outs = g["run_codes"](r, codes); c = Counter(g["output_key"](o) for o in outs if o)
    if not c: res[t] = (0, False, False); continue
    k, n = c.most_common(1)[0]; ok = {j: g["passes_dev"](r, next(c for c, o in zip(codes, outs) if o and g["output_key"](o) == j)) for j in c}
    res[t] = (n / len(texts), ok[k], any(ok.values()))
json.dump(res, open(O / "v78/orig79.json", "w"))
for lo, hi in ((0.95, 1.01), (0.85, 0.95), (0.7, 0.85), (0.5, 0.7), (0, 0.5)):
    x = [v for v in res.values() if lo <= v[0] < hi]; print(f"7B agreement {lo:.0%}-{min(hi,1):.0%}: {len(x)} tasks, majority right {sum(v[1] for v in x)}, some sample right {sum(v[2] for v in x)}")
