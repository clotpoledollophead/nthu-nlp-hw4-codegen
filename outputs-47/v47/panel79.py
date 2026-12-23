"""Idea S: an independent panel of other code models whose answers are already on disk. panel79.py lab: 131 original train/dev tasks with
labels (calibration). panel79.py test: 600 test tasks. Output: ../v78/panel_MODE.json {task: {model: [answer key, ...]}} (+ right keys).
Used to look for errors and to judge a model swap; a submission may use at most 3 models. Written with Claude."""
import json, os, re, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parents[1]; R = O.parent; H = O / "v77nb"; MODE = sys.argv[1]
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=f"/tmp/claude-1037/s/880155380459/scratchpad/panel_{MODE}", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None)
g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (H / "nb77_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
rows = {r["task_id"]: r for r in g["TRAIN"] + g["TASKS"]}; T21 = R / "outputs-21"
if MODE == "lab":
    F = {"coder-7b": [T21 / f"raw-21_coder-7b-s{i}.jsonl" for i in range(6)], "seed-8b": [T21 / f"raw-21_seed-coder-8b{s}.jsonl" for s in ["", *[f"-s{i}" for i in range(1, 7)]]]}
    F.update({m: [T21 / f"raw-21_{m}.jsonl"] for m in ("opencoder-8b", "granite-4.1-8b", "codeqwen1.5-7b", "acecoder-7b", "nextcoder-7b", "yi-coder-9b", "glm-4-9b", "ministral-3-8b", "yi-coder-1.5b", "opencoder-1.5b")})
else:
    F = {"seed-8b": [O / "v31/s2seed_2026.jsonl", O / "v31/s2seed_2027.jsonl"], "seed-v21": [R / "outputs-v21/raw-21_seed-coder-8b_test.jsonl"], "deepseek-6.7b": [R / "outputs-8/raw-8_deepseek-coder-6.7b_test.jsonl"],
         "granite-8b-code": [R / "outputs-9/raw-9_granite-8b-code_test.jsonl"], "yi-coder-1.5b": [R / "outputs-23/raw-23_yi-coder-1.5b_test.jsonl"], "c7-v21": [R / "outputs-v21/raw-21_coder-7b_test.jsonl"]}
S = {}
for m, ps in F.items():
    for p in ps:
        if not p.exists(): print("missing", p); continue
        for x in map(json.loads, open(p)):
            if x["task_id"] in rows:
                v = x.get("greedy") or []; v = [v] if isinstance(v, str) else v
                S.setdefault(x["task_id"], {}).setdefault(m, []).extend([y if isinstance(y, str) else y.get("text", "") for y in [*v, *(x.get("samples") or [])]])
print("tasks", len(S), "samples per model", Counter((m, len(v)) for e in S.values() for m, v in e.items()).most_common(14), flush=True)
def one(t):
    r = rows[t]
    if not r["inputs"]: return t, None
    codes = {m: [g["clean_code"](x, r) for x in v] for m, v in S[t].items()}; u = list(dict.fromkeys(c for v in codes.values() for c in v if c)); out = {}
    for c in u:
        o = g["collect_outputs"](r, c); out[c] = (g["output_key"](o) if o else "", c)
    e = {m: [out[c][0] if c else "" for c in v] for m, v in codes.items()}
    if MODE == "lab":
        first = {}
        for k, c in out.values():
            if k: first.setdefault(k, c)
        e["right"] = [k for k, c in first.items() if g["passes_dev"](r, c)]
    return t, e
t0 = time.time()
with ThreadPoolExecutor(9) as ex: res = dict(ex.map(one, S))
json.dump({t: e for t, e in res.items() if e}, open(O / f"v78/panel_{MODE}.json", "w")); print("done", len(res), f"{time.time() - t0:.0f} s")
