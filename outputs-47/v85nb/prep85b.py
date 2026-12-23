"""Second preparation (all rules became prompts): compares the prompts of steps 1, 2, 4 and 6 in nb85_24rules_src.py (what run_gen/ was generated with) and the new nb85_src.py, and
copies run_gen/ to reuse2/ without the answers whose prompt changed. Usage: prep85b.py [copy]. CPU only. Written with Claude."""
import json, os, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; R = O.parent
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(H / "tmp"), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None)
def load(p):
    g = {"__name__": "nb"}; cells = [c for c in re.split(r"(?m)^# %%", Path(p).read_text())[1:] if not c.startswith(" [markdown]")]
    for c in cells:
        if "def sample_coder(" in c: break
        exec(c, g)
    exec("MINIMUM_OPERATIONS = " + next(c for c in cells if "MINIMUM_OPERATIONS = " in c).split("MINIMUM_OPERATIONS = ")[1].split("def search_outputs(")[0], g); return g
a, b = load(H / "nb85_24rules_src.py"), load(H / "nb85_src.py"); A = {r["task_id"]: r for r in a["TASKS"]}; B = {r["task_id"]: r for r in b["TASKS"]}
coder = [t for t in A if a["chat_coder"](A[t]) != b["chat_coder"](B[t])]; qwen = [t for t in A if a["chat_qwen"](A[t]) != b["chat_qwen"](B[t])]
def mins(g, W): return {t: g["chat_search"](r) for t, r in W.items() if r["inputs"] and g["MINIMUM_OPERATIONS"].search(r["prompt"].split("\n\nImplement")[0])}
sa, sb = mins(a, A), mins(b, B); search = [t for t in set(sa) | set(sb) if sa.get(t) != sb.get(t)]
print("changed prompts: 7B", len(coder), coder, "\n   Qwen", len(qwen), qwen, "\n   only 7B (a reworded example):", [t for t in coder if t not in qwen], "| search", search); assert set(qwen) <= set(coder)
if sys.argv[1:] == ["copy"]:
    (H / "reuse2").mkdir(exist_ok=True); drop = {"coder_2026.jsonl": coder, "coder_2027.jsonl": coder, "search_out.jsonl": search}
    for n in b["GENERATION_FILES"]:
        L = [json.loads(l) for l in open(H / "run_gen" / n)]; key = lambda r: (r.get("task_id") or r["id"]); U = {key(r): r for r in L}  # a rerun may have written an answer twice
        bad = set(drop.get(n, qwen)); K = [r for k, r in U.items() if k.split("|")[0] not in bad]; (H / "reuse2" / n).write_text("".join(json.dumps(r) + "\n" for r in K)); print(f"   {n}: {len(L)} lines, {len(U)} answers, {len(K)} kept")
