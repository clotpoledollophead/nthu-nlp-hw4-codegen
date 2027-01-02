"""Idea F: does a memorised-looking 7B sample (exact repeats, MBPP code style) say more than the majority of outputs?
Saves every sample of the 131 original train/dev tasks with its answer and whether it passes. Written with Claude."""
import json, os, re, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parents[1]; H = O / "v77nb"
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(O.parent / "data"), HW4_OUTPUT_DIR="/tmp/claude-1037/s/880155380459/scratchpad/memo79", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None)
g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (H / "nb77_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
rows = {r["task_id"]: r for r in g["TRAIN"] + g["DEV"]}; S = {}
for f in sorted((O.parent / "outputs-21").glob("raw-21_repro-step2-c7-s20*.jsonl")):
    for x in map(json.loads, open(f)):
        if x["task_id"] in rows: S.setdefault(x["task_id"], []).extend(x["samples"])
def one(t):
    r = rows[t]
    if not r["inputs"]: return t, None
    codes = [g["clean_code"](x, r) for x in S[t]]; outs = g["run_codes"](r, codes); ok = {}
    for c, o in zip(codes, outs):
        if o and g["output_key"](o) not in ok: ok[g["output_key"](o)] = bool(g["passes_dev"](r, c))
    return t, [[x, c, g["output_key"](o) if o else "", bool(o) and ok[g["output_key"](o)]] for x, c, o in zip(S[t], codes, outs)]
with ThreadPoolExecutor(6) as ex: res = dict(ex.map(one, S))
json.dump({t: v for t, v in res.items() if v}, open(O / "v78/memo79.json", "w")); print("tasks", sum(bool(v) for v in res.values()))
