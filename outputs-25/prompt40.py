"""E40 analysis: hard prompt search for Seed-Coder-8B.

Every variant is scored on the tasks common to all runs (no run's few-shot example is ever scored), split into
train (where the choice is made) and dev (confirmation). For each variant: Seed-Coder alone, and Seed-Coder
(variant) + Coder-7B (V21's partner, unchanged prompt) with Seed-Coder first, as in V21.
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


R = "outputs-21/raw-21_{}.jsonl"
VARIANTS = ["seed-coder-8b"] + [f"seed-{t}" for t in
            ("sp-edge", "sp-style", "sp-literal", "sp-expert", "sp-minimal", "sp-full",
             "fs-0", "fs-1", "fs-5", "fs-seed1", "fs-seed2")]
SRC = {v: load(R.format(v)) for v in VARIANTS if (ROOT / R.format(v)).exists()}
missing = [v for v in VARIANTS if v not in SRC]
c7 = load("outputs-3/raw-3_coder-7b_dev.jsonl", "outputs-7/raw-7_coder-7b_fit.jsonl", "outputs-7/raw-7_coder-7b_holdout.jsonl")
ids = set(c7).intersection(*map(set, SRC.values()))
rows = [dict(r, split="dev") for r in g["dev_rows"]] + [dict(r, split="train") for r in g["train_rows"]]
rows = [r for r in rows if r["task_id"] in ids]
n_dev = sum(r["split"] == "dev" for r in rows)
print(f"{len(SRC)} variants (missing: {missing}); {len(rows)} common tasks ({n_dev} dev, {len(rows) - n_dev} train)")


def run(r, raws, inputs):
    codes, outs = g["run_candidates"](dict(r, inputs=inputs or []), raws) if inputs else \
        ([g["clean_code"](a, r) for a in raws], [[]] * len(raws))
    return outs, [g["passes_dev"](r, c) for c in codes]


c7ev = {}
table = {v: {"alone": {"dev": 0, "train": 0}, "with_c7": {"dev": 0, "train": 0}, "p1": 0.0} for v in SRC}
for r in rows:
    inputs = g["assert_inputs"](r)
    co, cp = run(r, c7[r["task_id"]], inputs)
    for v, d in SRC.items():
        so, sp = run(r, d[r["task_id"]], inputs)
        w = g["vote"](so)[0] if inputs else 0
        table[v]["alone"][r["split"]] += sp[w]
        table[v]["p1"] += sum(sp) / len(sp)
        outs = [so[0], co[0]] + so[1:] + co[1:]
        ok = [sp[0], cp[0]] + sp[1:] + cp[1:]
        w = g["vote"](outs)[0] if inputs else 0
        table[v]["with_c7"][r["split"]] += ok[w]
print(f"{'variant':24s} {'alone train':>11s} {'alone dev':>9s} {'pass@1':>7s} | {'+7B train':>9s} {'+7B dev':>7s} {'+7B all':>7s}")
for v, t in sorted(table.items(), key=lambda kv: -(kv[1]["with_c7"]["train"])):
    a, c = t["alone"], t["with_c7"]
    print(f"{v:24s} {a['train']:11d} {a['dev']:9d} {t['p1'] / len(rows):7.1%} | {c['train']:9d} {c['dev']:7d} "
          f"{c['train'] + c['dev']:7d}")
(ROOT / "outputs-25/prompt40.json").write_text(json.dumps({"tasks": len(rows), "dev": n_dev, "table": table}, indent=1))
