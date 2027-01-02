"""Saved answers for V85: V80's files without the entries whose prompt changed (tasks 106, 143, 651 in every step; all search answers). Checks that the prompts of steps 1, 2 and 4
of every other task are the same in nb80_src.py and nb85_src.py. CPU only. Written with Claude."""
import json, os, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; R = O.parent
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(H / "tmp"), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None)
def load(p):
    g = {"__name__": "nb"}
    for c in re.split(r"(?m)^# %%", Path(p).read_text())[1:]:
        if c.startswith(" [markdown]"): continue
        if "def sample_coder(" in c: break
        exec(c, g)
    return g
a, b = load(O / "v80nb/nb80_src.py"), load(H / "nb85_src.py"); A = {r["task_id"]: r for r in a["TASKS"]}; B = {r["task_id"]: r for r in b["TASKS"]}
D1 = [t for t in A if a["chat_coder"](A[t]) != b["chat_coder"](B[t])]; D2 = [t for t in A if a["chat_qwen"](A[t]) != b["chat_qwen"](B[t])]; print("prompts that differ: 7B", D1, "| Qwen", D2); assert D1 == D2 and len(D1) == 3
for t in D1: print("  ", t, "|", B[t]["prompt"].split("\n\nImplement")[0], "| examples", [e["task_id"] for e in b["similar_examples"](B[t])])
new = set(D1); (H / "reuse").mkdir(exist_ok=True)
for n in a["GENERATION_FILES"]:
    L = [json.loads(l) for l in open(O / "v80nb/reuse" / n)]; key = lambda r: (r.get("task_id") or r["id"]).split("|")[0]
    K = [] if n == "search_out.jsonl" else [r for r in L if key(r) not in new]; (H / "reuse" / n).write_text("".join(json.dumps(r) + "\n" for r in K)); print(f"   {n}: {len(L)} saved, {len(K)} kept")
