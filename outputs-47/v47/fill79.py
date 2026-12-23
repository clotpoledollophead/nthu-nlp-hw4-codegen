"""Run the V77 notebook source with the saved answers and let the GPUs generate only the prompts that have none (32 of them), then
compare the submission with submission-v77.csv. Without a GPU it only reports what is missing. Written with Claude."""
import csv, json, os, re, sys, time
from pathlib import Path
O = Path(__file__).resolve().parents[1]; H = O / "v77nb"; OUT = Path(sys.argv[1]).resolve()
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(O.parent / "data"), HW4_OUTPUT_DIR=str(OUT), HW4_REUSE_DIR=str(H / "reuse"),
                  HW4_VLLM_PYTHON=str(O.parent / ".venv-vllm/bin/python"), HF_HUB_OFFLINE="1")
g, t = {"__name__": "nb"}, time.time()
for c in re.split(r"(?m)^# %%", (H / "nb77_src.py").read_text())[1:]:
    if not c.startswith(" [markdown]"): exec(c, g)
R = lambda p: {r["task_id"]: r["outputs"] for r in csv.DictReader(open(p))}
a, b = R(O / "submission-v77.csv"), R(OUT / "submission.csv"); d = [k for k in a if a[k] != b.get(k)]
print(f"FILL DONE in {time.time() - t:.0f} s: {len(b)} rows, {len(d)} answers differ from submission-v77.csv")
for k in d: print("  ", k, a[k][:150], "->", b[k][:150])
