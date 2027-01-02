"""Smoke test of nb77_src.py from scratch, without saved answers. cpu TINY_MODEL: a tiny random model instead of the 7B and a stub instead
of vLLM (tests the notebook's own code, not the models). gpu: the real models on a few tasks. Written with Claude."""
import os, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; cpu = sys.argv[1] == "cpu"
os.environ.update(HW4_SKIP_INSTALL="1", HW4_SMOKE="1", HW4_DATA_DIR=str(O.parent / "data"), HW4_OUTPUT_DIR=str(H / f"run_smoke_{sys.argv[1]}"),
                  HW4_VLLM_PYTHON=str(O.parent / ".venv-vllm/bin/python"), HF_HUB_OFFLINE="1")
os.environ.pop("HW4_REUSE_DIR", None)
if cpu: os.environ.update(HW4_CODER_MODEL=sys.argv[2], HW4_DEVICE="cpu", CUDA_VISIBLE_DEVICES="0,1", PYTHONPATH=str(H / "stub"), OMP_NUM_THREADS="6")
g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (H / "nb77_src.py").read_text())[1:]:
    if not c.startswith(" [markdown]"): exec(c, g)
print("SMOKE OK", sys.argv[1])
