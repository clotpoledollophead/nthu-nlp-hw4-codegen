"""E56: the three retrained GRPO models (Qwen2.5-Coder, Yi-Coder, OpenCoder, all 1.5B) voting together.
Reads each run's eval-epoch<E>.jsonl (1 greedy + 8 samples on the 31 dev + 20 holdout tasks, never trained on) and
scores, per epoch: each model's own vote, and the 3-model vote (greedy answers first in the listed order, then
all samples; ties to the earlier candidate). Same-epoch trios plus each model's chosen epoch.
Usage: python trio_grpo28.py <run dir qwen> <run dir yi> <run dir oc>
"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, os, sys
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(ROOT / "outputs-28")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
by_id = {r["task_id"]: r for r in g["dev_rows"] + g["train_rows"]}
dev_ids = {r["task_id"] for r in g["dev_rows"]}
runs = dict(zip(["qwen", "yi", "oc"], map(Path, sys.argv[1:4])))
epochs = sorted({int(p.stem[len("eval-epoch"):]) for d in runs.values() for p in d.glob("eval-epoch*.jsonl")})
cache = {}


def evaluated(m, e):
    """task -> (outputs per candidate, passes per candidate) for model m at epoch e."""
    if (m, e) not in cache:
        res = {}
        for x in map(json.loads, open(runs[m] / f"eval-epoch{e}.jsonl")):
            r = by_id[x["task_id"]]; texts = x["greedy"] + x["samples"]
            inputs = g["assert_inputs"](r) or []
            codes, outs = g["run_candidates"](dict(r, inputs=inputs), texts) if inputs else \
                ([g["clean_code"](a, r) for a in texts], [[]] * len(texts))
            res[x["task_id"]] = (outs, [g["passes_dev"](r, c) for c in codes], bool(inputs))
        cache[(m, e)] = res
    return cache[(m, e)]


def score(members):
    """members: list of (model, epoch). Returns (vote correct, dev part, coverage)."""
    ev = [evaluated(m, e) for m, e in members]
    tot = dev = cov = 0
    for tid in ev[0]:
        outs = [d[tid][0][0] for d in ev] + [o for d in ev for o in d[tid][0][1:]]
        ok = [d[tid][1][0] for d in ev] + [p for d in ev for p in d[tid][1][1:]]
        w = g["vote"](outs)[0] if ev[0][tid][2] else 0
        tot += ok[w]; dev += ok[w] and tid in dev_ids; cov += any(ok)
    return tot, dev, cov


n = sum(1 for _ in open(runs["qwen"] / "eval-epoch0.jsonl"))
print(f"{n} unseen tasks (31 dev + 20 holdout); cells: vote (dev part) / at least one correct")
print(f"{'epoch':>5s} " + " ".join(f"{m:>12s}" for m in runs) + f" {'3-model vote':>14s}")
for e in epochs:
    if not all((runs[m] / f"eval-epoch{e}.jsonl").exists() for m in runs):
        continue
    cells = [score([(m, e)]) for m in runs] + [score([(m, e) for m in runs])]
    print(f"{e:5d} " + " ".join(f"{v:4d}({d:2d})/{c:<3d}".rjust(12) for v, d, c in cells[:3]) +
          f"   {cells[3][0]:4d}({cells[3][1]:2d})/{cells[3][2]:<3d}")
best = {m: max(epochs, key=lambda e: (score([(m, e)])[0], -e)) for m in runs
        if all((runs[m] / f"eval-epoch{e}.jsonl").exists() for e in epochs)}
if len(best) == 3:
    v, d, c = score([(m, best[m]) for m in runs])
    print(f"each model at its best epoch {best}: 3-model vote {v}({d})/{c}  (epochs chosen on these same tasks: optimistic)")
