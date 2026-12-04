"""E43: a third model with V21 (Seed-Coder + Coder-7B): full vote, half-weight vote, tie-break only."""
# Generative AI usage: written with help from Claude (Anthropic).
import json, os
from collections import defaultdict
from pathlib import Path
ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(ROOT / "outputs-26")
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
def load(*paths):
    d = {}
    for p in paths:
        for r in map(json.loads, open(ROOT / p)):
            d[r["task_id"]] = r["greedy"] + r["samples"]
    return d
SRC = {"seed": load("outputs-21/raw-21_seed-coder-8b.jsonl"),
       "c7": load("outputs-3/raw-3_coder-7b_dev.jsonl", "outputs-7/raw-7_coder-7b_fit.jsonl", "outputs-7/raw-7_coder-7b_holdout.jsonl")}
for t, n in (("gran41", "granite-4.1-8b"), ("mbpp7", "mbpp-coder-7b"), ("dpo7", "dpo-coder-7b"), ("ace", "acecoder-7b"),
             ("yi9", "yi-coder-9b"), ("oc8", "opencoder-8b"), ("gem4", "gemma-4-e4b"), ("vgrpo", "verltool-acecoder-grpo-1.5b"),
             ("cq15", "codeqwen1.5-7b"), ("mini3", "ministral-3-8b"), ("glm", "glm-4-9b")):
    SRC[t] = load(f"outputs-21/raw-21_{n}.jsonl")
ev = json.loads((ROOT / "outputs-26/ev26.json").read_text())  # Seed + 7B, V21 order (has splits/inputs)
rows = {r["task_id"]: r for r in g["dev_rows"] + g["train_rows"] if r["task_id"] in ev}
X = {}  # third model: per task, list of (output key, ok)
for t in [k for k in SRC if k not in ("seed", "c7")]:
    X[t] = {}
    for tid, e in ev.items():
        r = rows[tid]; raws = SRC[t][tid]
        if e["inputs"]:
            codes, outs = g["run_candidates"](dict(r, inputs=e["inputs"]), raws)
        else:
            codes, outs = [g["clean_code"](a, r) for a in raws], [[]] * len(raws)
        X[t][tid] = [(json.dumps(g["canonical"](o), sort_keys=True) if o else None, g["passes_dev"](r, c))
                     for o, c in zip(outs, codes)]
    print("ran", t, flush=True)
def score(t, w, tie_only=False):
    sc = {"dev": 0, "train": 0}
    for tid, e in ev.items():
        if not e["inputs"]:
            ok = e["ok"][0]
        else:
            cnt, ok_of, first = defaultdict(float), {}, {}
            for j, (o, k) in enumerate(zip(e["out"], e["ok"])):
                if o: cnt[o] += 1; ok_of.setdefault(o, k); first.setdefault(o, j)
            extra = defaultdict(float)
            for j, (o, k) in enumerate(X[t][tid]):
                if o: extra[o] += w; ok_of.setdefault(o, k); first.setdefault(o, 100 + j)
            keys = set(cnt) | set(extra)
            if not keys:
                ok = e["ok"][0]
            else:
                key = (lambda o: (cnt[o], extra[o], -first[o])) if tie_only else (lambda o: (cnt[o] + extra[o], -first[o]))
                ok = ok_of[max(keys, key=key)]
        sc[e["split"]] += ok
    return sc
print(f"{'third model':10s} " + "  ".join(f"{h:>14s}" for h in ("w=1", "w=0.5", "w=0.25", "tie-break")))
for t in X:
    cells = [score(t, w) for w in (1, 0.5, 0.25)] + [score(t, 1, True)]
    print(f"{t:10s} " + "  ".join(f"{c['train'] + c['dev']:4d} ({c['train']}/{c['dev']})" for c in cells), flush=True)
