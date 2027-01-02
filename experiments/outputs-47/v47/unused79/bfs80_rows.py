"""Writes ../v78/bfs_rows.json {task: [description, signature]} for the tasks the search step applies to (same rule as bfs79.py), and with an
argument SAMPLES.jsonl runs those programs in the sandbox and adds their outputs (needed by apply80.py). Written with Claude."""
import json, os, re, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parents[1]; R = O.parent; H = O / "v77nb"
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR="/tmp/hw4_bfs_rows", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None)
g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (H / "nb77_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
src = (O / "v47/bfs79.py").read_text(); RX = eval(re.search(r"^RX = (re\.compile\(.*\))$", src, re.M).group(1)); RW = json.load(open(O / "val63/rewrites.json")); rows = {}; full = {}
for r in g["TRAIN"] + g["DEV"] + g["TASKS"]:
    d = r["prompt"].split("\n\nImplement")[0]; d = "Write a function to " + re.sub(r"^Write a (python )?function to ", "", RW[r["task_id"]]) if r["task_id"] in RW and r.get("code") else d
    if RX.search(d): full[r["task_id"]] = r; rows[r["task_id"]] = [" ".join(d.split()), re.search(r"def \w+\(.*?\)", r["prompt"] + (r.get("code") or "")).group(0)]
json.dump(rows, open(O / "v78/bfs_rows.json", "w"), indent=1); print(len(rows), "tasks:", " ".join(t[5:] for t in rows))
if len(sys.argv) > 1:
    p = Path(sys.argv[1]); X = [json.loads(l) for l in open(p)]
    def one(x):
        r = full[x["task_id"]]; codes = [g["clean_code"](s, r) for s in x["samples"]]; outs = [g["collect_outputs"](r, c) if c else None for c in codes]
        return dict(x, outputs=[g["output_key"](o) if o else "" for o in outs]), (sum(g["passes_dev"](r, c) for c in codes if c) if r.get("code") else "-")
    with ThreadPoolExecutor(12) as ex: Y = list(ex.map(one, X))
    tmp = p.with_suffix(".tmp"); tmp.write_text("".join(json.dumps(y) + "\n" for y, _ in Y)); tmp.replace(p)
    for y, ok in Y: print(y["task_id"], dict(Counter(k or "error" for k in y["outputs"]).most_common(4)), "| right", ok)
