"""E59: multi-LoRA (one Qwen2.5-Coder-1.5B base, one LoRA expert per question type), on the 51 unseen tasks of the
type-balanced split (outputs-28/split28_even.json, same as E57). Experts: string / collection (+ the 3 'other' tasks) /
math, each trained only on its own type (outputs-28/reweight28.py, modes x-<type>). Each expert ran bench21
(1 greedy + 8 samples). Compared:
  base, uniform (one LoRA on all 80 tasks, E57), each expert alone,
  hard routing (the expert for the task's keyword type answers), oracle routing (upper bound for any router),
  merged (the three LoRA updates averaged into one model, avg_ckpt.py),
  pooled vote (all three experts' candidates vote together; greedy answers first, routed expert's greedy first).
"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, os, re
from collections import Counter
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); O21 = ROOT / "outputs-21"
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(ROOT / "outputs-29")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text()); g = {}
src = lambda i: "".join(nb["cells"][i]["source"])
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
by_id = {r["task_id"]: r for r in g["dev_rows"] + g["train_rows"]}
DEV = [r["task_id"] for r in g["dev_rows"]]
EVAL = DEV + json.loads((ROOT / "outputs-28/split28_even.json").read_text())["holdout"]
RULES = [("string", r"\bstring|\bchar|\bword|substring|regex|vowel|letter|uppercase|lowercase|sentence|text\b"),
         ("collection", r"\blist|tuple|dictionar|\barray|element|\bsort|\bmatri|\bset\b|sublist"),
         ("math", r"number|\bsum\b|prime|digit|factorial|divisor|area|volume|perimeter|square|cube|integer|"
                  r"\bodd\b|\beven\b|power|binomial|series|triangle|circle|angle")]


def kind(t):
    s = by_id[t]["prompt"].lower().split("your code should")[0]
    k = next((k for k, p in RULES if re.search(p, s)), "other")
    return "collection" if k == "other" else k


TAGS = {"base": "qwen2.5-coder-1.5b", "uniform": "reweight28even-uniform-q15",
        "x-string": "reweight28even-x-string-q15", "x-collection": "reweight28even-x-collection-q15",
        "x-math": "reweight28even-x-math-q15", "merged": "reweight28even-x-merged-q15"}
raw = {k: {x["task_id"]: x for x in map(json.loads, open(O21 / f"raw-21_{t}.jsonl"))} for k, t in TAGS.items()}


def run(r, texts):
    inputs = g["assert_inputs"](r) or []
    codes, outs = g["run_candidates"](dict(r, inputs=inputs), texts) if inputs else \
        ([g["clean_code"](a, r) for a in texts], [None] * len(texts))
    return ([json.dumps(g["canonical"](o), sort_keys=True) if o else None for o in outs],
            [g["passes_dev"](r, c) for c in codes], bool(inputs))


def vote(outs, inputs):
    if not inputs:
        return 0
    cnt = Counter(o for o in outs if o is not None)
    if not cnt:
        return 0
    first = {}
    for j, o in enumerate(outs):
        if o is not None:
            first.setdefault(o, j)
    return first[max(cnt, key=lambda o: (cnt[o], -first[o]))]


res, dev, by_type = Counter(), Counter(), Counter()
n_type = Counter(kind(t) for t in EVAL)
EXP = ["x-string", "x-collection", "x-math"]
for t in EVAL:
    r = by_id[t]
    per = {}
    for k in TAGS:
        outs, ok, inputs = run(r, raw[k][t]["greedy"] + raw[k][t]["samples"])
        per[k] = (outs, ok, inputs)
    inputs = per["base"][2]
    cells = {}
    for k in TAGS:
        outs, ok, _ = per[k]
        cells[f"{k}: greedy"] = ok[0]; cells[f"{k}: vote"] = ok[vote(outs, inputs)]; cells[f"{k}: >=1 correct"] = any(ok)
    routed = "x-" + kind(t)
    cells["hard routing (expert of the task's type): vote"] = cells[f"{routed}: vote"]
    cells["hard routing: greedy"] = cells[f"{routed}: greedy"]
    cells["oracle routing (any expert's vote right)"] = any(cells[f"{k}: vote"] for k in EXP)
    order = [routed] + [k for k in EXP if k != routed]
    outs = [per[k][0][0] for k in order] + [o for k in order for o in per[k][0][1:]]
    ok = [per[k][1][0] for k in order] + [o for k in order for o in per[k][1][1:]]
    cells["pooled vote of the 3 experts (27 candidates)"] = ok[vote(outs, inputs)]
    cells["pooled >=1 correct"] = any(ok)
    for c, v in cells.items():
        res[c] += v; dev[c] += v and t in DEV
    for k in ("base", "uniform", "merged"):
        by_type[(k, kind(t))] += cells[f"{k}: vote"]
    by_type[("hard routing", kind(t))] += cells["hard routing (expert of the task's type): vote"]
    for k in EXP:
        by_type[(k, kind(t))] += cells[f"{k}: vote"]

lines = [f"E59 multi-LoRA, Qwen2.5-Coder-1.5B, {len(EVAL)} unseen tasks (31 dev + 20 balanced holdout); "
         f"types {dict(n_type)}", f"{'':48s} {'all':>4s} {'dev':>4s}"]
for c in res:
    lines.append(f"{c:48s} {res[c]:4d} {dev[c]:4d}")
lines.append("\nvote by type: " + " ".join(f"{k}/{n_type[k]}" for k in ("string", "collection", "math")))
for k in ("base", "uniform", "x-string", "x-collection", "x-math", "hard routing", "merged"):
    lines.append(f"  {k:14s} " + " ".join(f"{by_type[(k, ty)]:>{len(ty) + 3}d}" for ty in ("string", "collection", "math")))
print("\n".join(lines))
(ROOT / "outputs-29/multilora29.log").write_text("\n".join(lines) + "\n")
