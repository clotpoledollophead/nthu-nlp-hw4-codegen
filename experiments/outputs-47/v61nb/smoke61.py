"""Smoke test of nb61_src.py from scratch (no saved generations). arg cpu: training + steps 1-3 on CPU with the 1.5B
model standing in for the 7B; arg gpu: the whole notebook, continuing in the same folder. Written with Claude."""
import os,re,sys
from pathlib import Path
H=Path(__file__).parent; O=H.parent; cpu=sys.argv[1]=="cpu"
os.environ.update(HW4_SKIP_INSTALL="1",HW4_SMOKE="1",HW4_DATA_DIR=str(O.parent/"data"),HW4_OUTPUT_DIR=str(H/("run_smoke_"+sys.argv[1])),
    HW4_VLLM_PYTHON=str(O.parent/".venv-vllm/bin/python"),HF_HUB_OFFLINE="1")
os.environ.pop("HW4_REUSE_DIR",None)
if cpu: os.environ.update(HW4_SMALL_MODEL=sys.argv[2],HW4_CODER_MODEL=sys.argv[2],HW4_DEVICE="cpu",CUDA_VISIBLE_DEVICES="",OMP_NUM_THREADS="6")
g={"__name__":"nb"}
for c in re.split(r"(?m)^# %%",(H/"nb61_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if cpu and "WORKER = " in c: break
    exec(c,g)
print("SMOKE OK",sys.argv[1])
