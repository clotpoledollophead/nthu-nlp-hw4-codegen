"""How many programs of each model gave the answer the description asks for, before (V80's saved answers) and after the wording fix, for the three phrases that were voting
rules in V80. The expected answers below come from reading the descriptions; they are used only for this table. CPU only. Usage: before85.py ANSWERS_DIR. Written with Claude."""
import csv, json, os, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parents[1]; D = Path(sys.argv[1]).resolve(); csv.field_size_limit(10**9)
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(H / "tmp"), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None); g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (H / "nb85_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
W = {r["task_id"]: r for r in g["TASKS"]}; T = {"MBPP/106": [[9, 10, 5, 6, 7], [10, 11, 6, 7, 8], [11, 12, 7, 8, 9]], "MBPP/651": [True, False, True], "MBPP/143": [2, 3, 1]}
def right(t, texts): return sum(json.dumps(o) == json.dumps(T[t]) for o in g["sandbox_pool"].map(lambda x: g["collect_outputs"](W[t], g["clean_code"](x, W[t])), texts)), len(texts)
rows = {f: [json.loads(l) for l in open(D / f)] for f in ("coder_2026.jsonl", "coder_2027.jsonl", "qwen3_out.jsonl", "repair1_out.jsonl", "repair2_out.jsonl", "qwen35_out.jsonl") if (D / f).exists()}
print("from", D.name)
for t in T:
    c = [s for f in ("coder_2026.jsonl", "coder_2027.jsonl") for r in rows[f] if r["task_id"] == t for s in r["samples"]]; x = lambda f: [s for r in rows.get(f, []) if r["id"].split("|")[0] == t for s in r["texts"]]
    print(t, "| 7B %d/%d | Qwen3-8B first %d/%d | repair 1 %d/%d | repair 2 %d/%d | Qwen3.5-9B %d/%d" % sum((right(t, v) for v in (c, x("qwen3_out.jsonl"), x("repair1_out.jsonl"), x("repair2_out.jsonl"), x("qwen35_out.jsonl"))), ()))
