"""Build a submission.csv for the 600 test tasks from saved answer files (gen-only format: greedy + samples per task).

Same voting as the notebook: greedy answers first (in file order), then samples; candidates are grouped by their
canonical outputs on the task's inputs; the largest group wins, ties go to the earlier candidate; a task whose
candidates all fail gets [].
Usage: python sub46.py OUT.csv FILE1.jsonl [FILE2.jsonl ...]
"""
# Generative AI usage: written with help from Claude (Anthropic).
import csv, json, os, sys
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data")); os.environ.setdefault("HW4_OUTPUT_DIR", "/tmp")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text()); src = lambda i: "".join(nb["cells"][i]["source"])
g = {}; exec(src(3), g); exec(src(9), g); exec(src(10), g)

out_path, files = Path(sys.argv[1]), sys.argv[2:]
raws = []
for f in files:
    raws.append({json.loads(l)["task_id"]: json.loads(l) for l in open(f)})
questions = g["questions"]  # already in sample_submission order
failed, rows = 0, []
for q in questions:
    tid = q["task_id"]
    missing = [f for f, r in zip(files, raws) if tid not in r]
    if missing:
        raise SystemExit(f"{tid} missing from {missing}")
    texts = [t for r in raws for t in r[tid]["greedy"]] + [t for r in raws for t in r[tid]["samples"]]
    codes, outs = g["run_candidates"](q, texts)
    w, size = g["vote"](outs)
    values = outs[w] if outs[w] else []
    failed += not values
    rows.append((tid, json.dumps(values, ensure_ascii=True, allow_nan=False)))
with open(out_path, "w", encoding="utf-8", newline="") as fh:
    wr = csv.writer(fh); wr.writerow(("task_id", "outputs")); wr.writerows(rows)
print(f"wrote {len(rows)} rows to {out_path}; tasks with no runnable candidate: {failed}/{len(rows)}; "
      f"files: {', '.join(Path(f).parent.name + '/' + Path(f).name for f in files)}", flush=True)
