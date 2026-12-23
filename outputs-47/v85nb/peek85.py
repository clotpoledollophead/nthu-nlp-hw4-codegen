"""New answers of the tasks whose prompt changed: how many programs of each model give which outputs. CPU only. Written with Claude."""
import csv, json, os, re, sys
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parents[1]; csv.field_size_limit(10**9)
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(H / "tmp"), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None); g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (H / "nb85_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
W = {r["task_id"]: r for r in g["TASKS"]}; F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(H.parent / "submission-v80.csv"))}; D = H / (sys.argv[1] if len(sys.argv) > 1 else "run_gen")
def show(t, name, texts):
    k = list(g["sandbox_pool"].map(lambda x: json.dumps(g["collect_outputs"](W[t], g["clean_code"](x, W[t]))), texts)); print(f"  {name:22}", " | ".join(f"{n}x {o[:88]}" for o, n in Counter(k).most_common(4)))
for t in ("MBPP/106", "MBPP/143", "MBPP/651"):
    print(t, "|", W[t]["prompt"].split("\n\nImplement")[0], "| inputs", str(W[t]["inputs"])[:150], "\n   V80:", F[t][:120])
    for f, n in (("coder_2026.jsonl", "7B, seed 2026"), ("coder_2027.jsonl", "7B, seed 2027")):
        for l in open(D / f):
            r = json.loads(l)
            if r["task_id"] == t: show(t, n, r["samples"])
    for f, n in (("qwen3_out.jsonl", "Qwen3-8B first"), ("repair1_out.jsonl", "Qwen3-8B repair 1"), ("repair2_out.jsonl", "Qwen3-8B repair 2"), ("qwen35_out.jsonl", "Qwen3.5-9B")):
        x = [s for l in open(D / f) for r in [json.loads(l)] if r["id"].split("|")[0] == t for s in r["texts"]]
        if x: show(t, n, x)
if (D / "search_out.jsonl").exists():
    for l in open(D / "search_out.jsonl"):
        r = json.loads(l); t = r["id"]; print(t, "search |", " ".join(W[t]["prompt"].split("\n\nImplement")[0].split())[17:150], "\n   V80:", F.get(t, "(dev)")[:100]); show(t, "search programs", r["texts"])
