"""Run a pipeline source up to the search step with saved answers (CPU, nothing is generated) and save the winning program of every task.
Usage: winners85.py SRC.py ANSWERS_DIR OUT.json. Written with Claude."""
import json, os, re, shutil, sys, tempfile
from pathlib import Path
src, answers, out = (Path(x).resolve() for x in sys.argv[1:4]); H = Path(__file__).resolve().parent; R = H.parents[1]
tmp = Path(tempfile.mkdtemp(prefix="w85_", dir=os.environ.get("TMPDIR", "/tmp")))
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(tmp), HW4_REUSE_DIR=str(answers), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES="")
g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", src.read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "FINAL, replaced = dict(VOTED), []" in c: break
    exec(c.split("\n", 1)[1], g)
json.dump({t: {"code": v[0], "outputs": v[1], "searched": t in g["SEARCHED"], "agreed": t in g.get("agreed_tasks", []), "prompt": next(r["prompt"] for r in g["TASKS"] if r["task_id"] == t)} for t, v in g["VOTED"].items()}, open(out, "w"))
print("saved", len(g["VOTED"]), "winners to", out.name); shutil.rmtree(tmp)
