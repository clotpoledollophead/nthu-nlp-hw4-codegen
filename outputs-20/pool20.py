"""V20 offline: pool the saved V3/V4/V5 candidates of the same two models and vote over all of them."""
import csv, json, sys
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
import os
os.environ["HW4_DATA_DIR"] = str(ROOT / "data")
os.environ["HW4_OUTPUT_DIR"] = str(ROOT / "outputs-20")
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g)
# dev helpers only (cell 12 without the reporting part at the bottom)
exec(src(12).split("\n\ndef report")[0], g)

def load(path):
    return {r["task_id"]: r for r in map(json.loads, open(path))}

SRC = {  # config tag -> folder/prefix
    "c7-v3": ("outputs-3", "raw-3_coder-7b"),
    "q9-v3": ("outputs-3", "raw-3_qwen3.5-9b"),
    "q9-v4": ("outputs-4", "raw-4_qwen3.5-9b"),
    "c7-v5": ("outputs-5", "raw-5_coder-7b"),
    "q9-v5": ("outputs-5", "raw-5_qwen3.5-9b"),
}
raw = {t: {s: load(ROOT / f / f"{p}_{s}.jsonl") for s in ("dev", "test")} for t, (f, p) in SRC.items()}
g["raw"] = raw

COMBOS = {
    "V3": ["c7-v3", "q9-v3"],
    "V3+9B(V4)": ["c7-v3", "q9-v3", "q9-v4"],
    "V3+V5": ["c7-v3", "q9-v3", "c7-v5", "q9-v5"],
    "V20 all five": ["c7-v3", "q9-v3", "q9-v4", "c7-v5", "q9-v5"],
}

# Dev: run every candidate once, then vote per combo.
dev = {}
for row in g["dev_rows"]:
    inputs = g["assert_inputs"](row)
    r = dict(row, inputs=inputs or [])
    per = {}
    for tag in SRC:
        raws = g["candidates"]("dev", row["task_id"], [tag])
        codes, outs = g["run_candidates"](r, raws) if inputs else ([g["clean_code"](a, row) for a in raws], [[]] * len(raws))
        passed = [g["passes_dev"](row, c) for c in codes]
        per[tag] = (codes, outs, passed)
    dev[row["task_id"]] = per

def combo_cands(per, tags):
    # greedy of each config first, then samples, as in V3
    gr = [(per[t][0][0], per[t][1][0], per[t][2][0]) for t in tags]
    sa = [(c, o, p) for t in tags for c, o, p in zip(per[t][0][1:], per[t][1][1:], per[t][2][1:])]
    return gr + sa

res = {}
for name, tags in COMBOS.items():
    right, cover, wins = 0, 0, []
    for tid, per in dev.items():
        cands = combo_cands(per, tags)
        w, _ = g["vote"]([o for _, o, _ in cands])
        right += cands[w][2]; cover += any(p for *_, p in cands)
        if cands[w][2]: wins.append(tid)
    res[name] = {"vote": right, "coverage": cover, "correct": wins}
    print(f"DEV {name:14s} n={len(combo_cands(next(iter(dev.values())), tags))}: vote {right}/31, coverage {cover}/31")
base = set(res["V3"]["correct"])
for name in COMBOS:
    s = set(res[name]["correct"])
    print(f"   {name}: +{sorted(s - base)} -{sorted(base - s)}")

# Test
v3 = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(ROOT / "outputs-3/submission-3.csv"))}
subs = {name: {} for name in COMBOS}
margins = {}
for i, row in enumerate(g["questions"]):
    per = {}
    for tag in SRC:
        raws = g["candidates"]("test", row["task_id"], [tag])
        codes, outs = g["run_candidates"](row, raws)
        per[tag] = (codes, outs, [False] * len(codes))
    for name, tags in COMBOS.items():
        cands = combo_cands(per, tags)
        w, votes = g["vote"]([o for _, o, _ in cands])
        subs[name][row["task_id"]] = json.dumps(cands[w][1], ensure_ascii=True, allow_nan=False)
        if name == "V20 all five":
            margins[row["task_id"]] = (votes, len(cands))
    if i % 100 == 0:
        print("test", i, flush=True)
out = Path(os.environ["HW4_OUTPUT_DIR"]); out.mkdir(exist_ok=True)
for name, s in subs.items():
    diff = sum(s[t] != v3[t] for t in v3)
    empty = sum(s[t] == "[]" for t in v3)
    print(f"TEST {name:14s}: differs from V3 submission {diff}/600, empty {empty}")
with open(out / "submission-20.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(("task_id", "outputs"))
    for t in v3: w.writerow((t, subs["V20 all five"][t]))
json.dump({"dev": res, "test_margins": margins}, open(out / "pool20.json", "w"))
