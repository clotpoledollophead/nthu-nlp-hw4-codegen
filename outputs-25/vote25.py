"""E34 offline: would Seed-Coder-8B / AceCoder-7B help V3's execution vote?

Uses saved candidates only (no generation) on the 131 benchmark tasks (dev 31 + 100 non-shot train tasks):
  V3 Coder-7B / Qwen3.5-9B: outputs-3 (dev) and outputs-7 (fit 80 + holdout 20), same 3 few-shot examples.
  Seed-Coder-8B / AceCoder-7B: outputs-21 raw-21_<tag>.jsonl (same prompt, 1 greedy + 8 samples at T=1.0).
Each combo votes over the greedy answers first (in the listed order), then all samples, as in V3.
"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, os
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
OUT = ROOT / "outputs-25"
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
os.environ["HW4_DATA_DIR"] = str(ROOT / "data")
os.environ["HW4_OUTPUT_DIR"] = str(OUT)
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)


def load(*paths):
    d = {}
    for p in paths:
        for r in map(json.loads, open(p)):
            d[r["task_id"]] = r["greedy"] + r["samples"]
    return d


SRC = {
    "c7": load(ROOT / "outputs-3/raw-3_coder-7b_dev.jsonl", ROOT / "outputs-7/raw-7_coder-7b_fit.jsonl",
               ROOT / "outputs-7/raw-7_coder-7b_holdout.jsonl"),
    "q9": load(ROOT / "outputs-3/raw-3_qwen3.5-9b_dev.jsonl", ROOT / "outputs-7/raw-7_qwen3.5-9b_fit.jsonl",
               ROOT / "outputs-7/raw-7_qwen3.5-9b_holdout.jsonl"),
}
for tag, name in (("seed", "seed-coder-8b"), ("ace", "acecoder-7b"), ("yi", "yi-coder-1.5b"),
                  ("vgrpo", "verltool-acecoder-grpo-1.5b"), ("dsft", "qwen-1.5b-coder-sft-v1"),
                  ("yi9", "yi-coder-9b"), ("oc8", "opencoder-8b"), ("q3", "qwen3-8b"), ("next", "nextcoder-7b"),
                  ("seed07", "seed-coder-8b-t0.7"), ("seeds1", "seed-coder-8b-s1"),
                  ("seednosys", "seed-coder-8b-nosys"), ("seed12", "seed-coder-8b-t1.2"),
                  ("glm", "glm-4-9b"), ("glm07", "glm-4-9b-t0.7"),
                  ("dpo7", "dpo-coder-7b"), ("mbpp7", "mbpp-coder-7b"), ("cq15", "codeqwen1.5-7b"),
                  ("gran41", "granite-4.1-8b"), ("gem4", "gemma-4-e4b"), ("mini3", "ministral-3-8b"),
                  ("seedr", "seed-coder-8b-reasoning"),
                  ("bolt", "bolt-e4b"), ("boltth", "bolt-e4b-think2s")):
    p = ROOT / f"outputs-21/raw-21_{name}.jsonl"
    if (ROOT / f"outputs-21/results-21_{name}.json").exists():
        SRC[tag] = load(p)

ids = set.intersection(*(set(d) for d in SRC.values()))
rows = [dict(r, split="dev") for r in g["dev_rows"]] + [dict(r, split="train") for r in g["train_rows"]]
rows = [r for r in rows if r["task_id"] in ids]
print(f"sources {list(SRC)}; {len(rows)} common tasks "
      f"({sum(r['split'] == 'dev' for r in rows)} dev)", flush=True)

# Run every candidate once.
ev = {}
for r in rows:
    inputs = g["assert_inputs"](r)
    per = {}
    for tag, d in SRC.items():
        raws = d[r["task_id"]]
        codes, outs = g["run_candidates"](dict(r, inputs=inputs or []), raws) if inputs else \
            ([g["clean_code"](a, r) for a in raws], [[]] * len(raws))
        per[tag] = (outs, [g["passes_dev"](r, c) for c in codes])
    ev[r["task_id"]] = (r["split"], bool(inputs), per)

combos = {"V3 (c7+q9)": ["c7", "q9"]}
for t in ("seed", "ace", "yi", "vgrpo", "dsft"):
    if t in SRC:
        combos[f"{t} alone"] = [t]
        combos[f"{t}+q9 (replace 7B)"] = [t, "q9"]
        combos[f"c7+{t} (replace 9B)"] = ["c7", t]
        combos[f"c7+q9+{t}"] = ["c7", "q9", t]
        combos[f"{t}+c7+q9 ({t} greedy first)"] = [t, "c7", "q9"]
if "seed" in SRC:
    combos["seed+c7 (V21 order if seed greedy wins)"] = ["seed", "c7"]
    for t in ("vgrpo", "yi"):
        if t in SRC:
            combos[f"seed+c7+{t}"] = ["seed", "c7", t]
    # E37: other partners for Seed-Coder (replacing Coder-7B), both orders, and as a third voter.
    # Seed-Coder variants: 16 samples (two sample seeds), no system prompt, T=1.2.
    if "seeds1" in SRC:
        combos["seed x2 (16 samples)"] = ["seed", "seeds1"]
        combos["seed x2 + c7"] = ["seed", "seeds1", "c7"]
    for t in ("seednosys", "seed12", "seed07"):
        if t in SRC:
            combos[f"{t} alone"] = [t]
            combos[f"{t}+c7"] = [t, "c7"]
    # Backups without Seed-Coder: Yi-Coder-9B as the main model with Coder-7B.
    if "yi9" in SRC:
        combos["yi9+c7 (no Seed)"] = ["yi9", "c7"]
        combos["c7+yi9 (no Seed)"] = ["c7", "yi9"]
    # E41: each new model as Seed-Coder's partner (replacing Coder-7B) and as the main model (replacing Seed-Coder).
    for t in ("dpo7", "mbpp7", "cq15", "gran41", "gem4", "mini3", "seedr", "bolt", "boltth"):
        if t in SRC:
            combos[f"{t} alone"] = [t]
            combos[f"seed+{t} (replace 7B)"] = ["seed", t]
            combos[f"{t}+c7 (replace Seed)"] = [t, "c7"]
            combos[f"c7+{t} (replace Seed, 7B first)"] = ["c7", t]
    for t in ("boltth",):  # E49: Bolt E4B thinking as a third voter, and with Seed + Coder-7B in other orders
        if t in SRC:
            combos[f"seed+c7+{t}"] = ["seed", "c7", t]
            combos[f"seed+{t}+c7"] = ["seed", t, "c7"]
            combos[f"{t}+seed (Bolt greedy first)"] = [t, "seed"]
    for t in ("yi9", "oc8", "q3", "next", "seed07", "glm", "glm07"):
        if t in SRC:
            combos[f"{t} alone"] = [t]
            combos[f"seed+{t}"] = ["seed", t]
            combos[f"{t}+seed"] = [t, "seed"]
            combos[f"seed+c7+{t}"] = ["seed", "c7", t]
if "seed" in SRC and "ace" in SRC:
    combos["seed+ace"] = ["seed", "ace"]
    combos["seed+ace+q9"] = ["seed", "ace", "q9"]

res = {}
for name, tags in combos.items():
    sc = {"dev": 0, "train": 0, "cov": 0, "correct": []}
    for tid, (split, has_inputs, per) in ev.items():
        outs = [per[t][0][0] for t in tags] + [o for t in tags for o in per[t][0][1:]]
        ok = [per[t][1][0] for t in tags] + [p for t in tags for p in per[t][1][1:]]
        w = g["vote"](outs)[0] if has_inputs else 0
        if ok[w]:
            sc[split] += 1; sc["correct"].append(tid)
        sc["cov"] += any(ok)
    res[name] = sc
base = set(res["V3 (c7+q9)"]["correct"])
n_dev = sum(s == "dev" for s, *_ in ev.values()); n_tr = len(ev) - n_dev
print(f"{'combo':34s} dev/{n_dev}  train/{n_tr}  all/{len(ev)}  cover  vs V3")
for name, sc in res.items():
    s = set(sc["correct"])
    print(f"{name:34s} {sc['dev']:6d} {sc['train']:8d} {sc['dev'] + sc['train']:7d} {sc['cov']:6d}  "
          f"+{len(s - base)} -{len(base - s)}")
(OUT / "results-25.json").write_text(json.dumps(res, indent=1))
