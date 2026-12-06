"""Version 25 candidates (a, b), computed offline from saved artifacts like version 24 but WITHOUT the output-prediction
bonus (v23 and v24 both lost public tasks to it):
  a = version 21's plain vote + execution-feedback repair (tasks where no candidate runs)
  b = a + Seed-Coder answers count 1.5 votes
Based on outputs-v24/offline24.py:
  candidates  = version 21's test candidates (outputs-v21/raw-21_<model>_test.jsonl), order Seed-Coder, Coder-7B
  predictions = version 23's test predictions (outputs-v23/predictions-23_<model>.jsonl), parsed as in version 23
  vote        = Seed-Coder answers count SEED_WEIGHT = 1.5 votes (E68), + PRED_WEIGHT = 2 x prediction matches (V23)
  repair      = tasks where no candidate runs get the E66 repaired answers (outputs-30/repair30_<model>.json)
Writes outputs-v24/submission-24-offline.csv and prints how many answers differ from versions 21 and 23.
"""
# Generative AI usage: written with help from Claude (Anthropic).
import csv, json, os, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); OUT = ROOT / "outputs-v25"
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(OUT)
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-23.ipynb").read_text()); g = {}
src = lambda i: "".join(nb["cells"][i]["source"])
for i in (3, 5, 9, 10):
    exec(src(i), g)
exec(src(14).split("# 1. Run every candidate once")[0], g)  # prediction helpers only
ORDER = ["seed-coder-8b", "coder-7b"]
SEED_WEIGHT, PRED_WEIGHT = 1.5, 2.0
questions = g["questions"]
raw = {t: {x["task_id"]: x for x in map(json.loads, open(ROOT / f"outputs-v21/raw-21_{t}_test.jsonl"))} for t in ORDER}


def cands(tid, source):
    gr = [(t, a) for t in ORDER for a in source[t][tid]["greedy"]]
    sa = [(t, a) for t in ORDER for a in source[t][tid]["samples"]]
    return gr + sa


# Predictions: map each call back to its input index.
predictions = defaultdict(lambda: defaultdict(dict))
by_id = {r["task_id"]: r for r in questions}
for t in ORDER:
    for rec in map(json.loads, open(ROOT / f"outputs-v23/predictions-23_{t}.jsonl")):
        if rec["split"] != "test":
            continue
        row = by_id[rec["task_id"]]
        idx = [i for i, a in enumerate(row["inputs"]) if g["call_text"](row, a) == rec["call"]]
        for i in idx:
            predictions[rec["task_id"]][t][i] = [g["parse_prediction"](x) for x in rec["texts"]]


def weighted_vote(tid, models, outputs, use_pred=True, seed_weight=SEED_WEIGHT):
    groups, first = defaultdict(float), {}
    for index, (m, values) in enumerate(zip(models, outputs)):
        if values:
            key = g["output_key"](values)
            groups[key] += seed_weight if m == "seed-coder-8b" else 1.0
            first.setdefault(key, index)
    if not groups:
        return 0
    predicted = predictions.get(tid, {}) if use_pred and len(groups) > 1 else {}

    def score(key):
        per_input = [g["output_key"](v) for v in outputs[first[key]]]
        matches = sum(sum(p == per_input[i] for p in keys) / len(keys)
                      for by_input in predicted.values() for i, keys in by_input.items() if keys)
        return (groups[key] + PRED_WEIGHT * matches, -first[key])

    return first[max(groups, key=score)]


repaired = {t: json.loads((ROOT / f"outputs-30/repair30_{t}.json").read_text()) for t in ORDER}
rows = {'a': [], 'b': []}; n_rep = 0
for row in questions:
    tid = row["task_id"]
    cs = cands(tid, raw)
    models, texts = [m for m, _ in cs], [a for _, a in cs]
    codes, outputs = g["run_candidates"](row, texts or [""])
    if not any(outputs) and all(tid in repaired[t] for t in ORDER):
        src2 = {t: {tid: repaired[t][tid]} for t in ORDER}
        cs = cands(tid, src2); models, texts = [m for m, _ in cs], [a for _, a in cs]
        codes, outputs = g["run_candidates"](row, texts)
        n_rep += any(outputs)
    for name, sw in (("a", 1.0), ("b", SEED_WEIGHT)):
        w = weighted_vote(tid, models, outputs, use_pred=False, seed_weight=sw)
        rows[name].append((tid, json.dumps(outputs[w], ensure_ascii=True, allow_nan=False)))



def read(p):
    with open(p, encoding="utf-8") as f:
        return {r["task_id"]: r["outputs"] for r in csv.DictReader(f)}


for name, rows_out in rows.items():
    with open(OUT / f"submission-25{name}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(("task_id", "outputs")); w.writerows(rows_out)
    new = dict(rows_out)
    print(f"submission-25{name}.csv: empty answers {sum(json.loads(v) == [] for v in new.values())}")
    for old_name, p in (("version 21", ROOT / "outputs-v21/submission-21.csv"), ("version 24", ROOT / "outputs-v24/submission-24.csv")):
        old = read(p)
        diff = [t for t in new if json.loads(new[t]) != json.loads(old[t])]
        print(f"  differs from {old_name} in {len(diff)}/600 tasks: {' '.join(t.split('/')[1] for t in diff)}")
print(f"repaired tasks with a runnable answer: {n_rep}")
