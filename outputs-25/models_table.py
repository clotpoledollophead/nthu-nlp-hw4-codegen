"""One table for every 7-9B model tried: greedy / vote / coverage / pass@1 on dev (31), and on the 131 tasks when saved.

Same prompt (3 fixed few-shot examples), 1 greedy + 8 samples each; decoding as in each original run.
"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, os
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(ROOT / "outputs-25")
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)


def load(*paths):
    d = {}
    for p in paths:
        for r in map(json.loads, open(ROOT / p)):
            d[r["task_id"]] = r["greedy"] + r["samples"]
    return d


B = "outputs-21/raw-21_{}.jsonl"
MODELS = [  # name, where it came from, candidates
    ("Qwen2.5-Coder-7B-Instruct", "V1/V3/V21", load("outputs-3/raw-3_coder-7b_dev.jsonl", "outputs-7/raw-7_coder-7b_fit.jsonl", "outputs-7/raw-7_coder-7b_holdout.jsonl")),
    ("Qwen3.5-9B", "V3", load("outputs-3/raw-3_qwen3.5-9b_dev.jsonl", "outputs-7/raw-7_qwen3.5-9b_fit.jsonl", "outputs-7/raw-7_qwen3.5-9b_holdout.jsonl")),
    ("Seed-Coder-8B-Instruct", "E34/V21", load(B.format("seed-coder-8b"))),
    ("DeepSeek-Coder-6.7B-Instruct", "V8", load("outputs-8/raw-8_deepseek-coder-6.7b_dev.jsonl")),
    ("Granite-8B-Code-Instruct", "V9", load("outputs-9/raw-9_granite-8b-code_dev.jsonl")),
    ("GLM-4-9B", "V13", load("outputs-13/raw-13_glm_dev.jsonl", "outputs-13/raw-13_glm_holdout.jsonl")),
    ("AceCoder-Qwen2.5-Coder-7B", "E34", load(B.format("acecoder-7b"))),
    ("Yi-Coder-9B-Chat", "E37", load(B.format("yi-coder-9b"))),
    ("OpenCoder-8B-Instruct", "E37", load(B.format("opencoder-8b"))),
    ("Qwen3-8B (non-thinking)", "E37", load(B.format("qwen3-8b"))),
    ("NextCoder-7B", "E37", load(B.format("nextcoder-7b"))),
    ("Stable-DiffCoder-8B-Instruct", "V18", load("outputs-18/raw-18_stable_dev.jsonl", "outputs-18/raw-18_stable_holdout.jsonl")),
]
rows = {r["task_id"]: dict(r, split="dev") for r in g["dev_rows"]}
rows.update({r["task_id"]: dict(r, split="train") for r in g["train_rows"] if r["task_id"] not in rows})
out = []
for name, ver, cand in MODELS:
    sc = {"dev": [0, 0, 0, 0.0], "all": [0, 0, 0, 0.0]}
    n_all = 0
    for tid, raws in cand.items():
        r = rows[tid]
        inputs = g["assert_inputs"](r)
        codes, outs = g["run_candidates"](dict(r, inputs=inputs or []), raws) if inputs else \
            ([g["clean_code"](a, r) for a in raws], [[]] * len(raws))
        ok = [g["passes_dev"](r, c) for c in codes]
        w = g["vote"](outs)[0] if inputs else 0
        for s in ({"dev", "all"} if r["split"] == "dev" else {"all"}):
            x = sc[s]; x[0] += ok[0]; x[1] += ok[w]; x[2] += any(ok); x[3] += sum(ok) / len(ok)
        n_all += 1
    d, a = sc["dev"], sc["all"]
    has131 = n_all == 131
    out.append((name, ver, d[0], d[1], d[2], d[3] / 31, a[1] if has131 else None, a[3] / 131 if has131 else None))
    print(f"{name:30s} {ver:9s} dev greedy {d[0]:2d} vote {d[1]:2d} cover {d[2]:2d} p@1 {d[3] / 31:.1%} | "
          + (f"131: vote {a[1]} p@1 {a[3] / 131:.1%}" if has131 else f"({n_all} tasks saved)"), flush=True)
(ROOT / "outputs-25/models_table.json").write_text(json.dumps(out, indent=1))
