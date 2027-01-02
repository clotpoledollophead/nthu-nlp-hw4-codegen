"""Report numbers for V21: per-model dev pass@1/coverage overlap, test agreement and failure rates (Coder-7B vs Seed-Coder-8B)."""
# Generative AI usage: written with help from Claude (Anthropic).
import json, os
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); OUT = ROOT / "outputs-v21"
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-21.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(OUT / "fp16")
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
load = lambda p: {r["task_id"]: r["greedy"] + r["samples"] for r in map(json.loads, open(p))}
M = {"7b": "coder-7b", "seed": "seed-coder-8b"}
raw = {t: {s: load(OUT / f"raw-21_{m}_{s}.jsonl") for s in ("dev", "test")} for t, m in M.items()}

res = {}
cover = {t: set() for t in M}; p1 = {t: 0.0 for t in M}
for row in g["dev_rows"]:
    for t in M:
        codes = [g["clean_code"](a, row) for a in raw[t]["dev"][row["task_id"]]]
        ok = [g["passes_dev"](row, c) for c in codes]
        p1[t] += sum(ok) / len(ok)
        if any(ok): cover[t].add(row["task_id"])
res["dev_pass_at_1"] = {t: round(v / 31, 4) for t, v in p1.items()}
res["dev_coverage"] = {t: len(v) for t, v in cover.items()}
res["dev_both"] = len(cover["7b"] & cover["seed"])
res["dev_only_7b"] = sorted(cover["7b"] - cover["seed"]); res["dev_only_seed"] = sorted(cover["seed"] - cover["7b"])

same = 0; fail = {t: 0 for t in M}; n = {t: 0 for t in M}
for row in g["questions"]:
    votes = {}
    for t in M:
        _, outs = g["run_candidates"](row, raw[t]["test"][row["task_id"]])
        fail[t] += sum(not o for o in outs); n[t] += len(outs)
        w, _ = g["vote"](outs); votes[t] = outs[w]
    same += votes["7b"] == votes["seed"]
res["test_failed_candidates"] = {t: round(fail[t] / n[t], 4) for t in M}
res["test_same_vote_7b_vs_seed"] = same
print(json.dumps(res, indent=1))
(OUT / "stats21.json").write_text(json.dumps(res, indent=1))
