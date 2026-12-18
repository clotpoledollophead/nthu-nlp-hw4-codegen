"""Build a submission.csv for the 600 test tasks from saved answer files (gen-only format: greedy + samples per task).

Same voting as the notebook: greedy answers first (in file order), then samples; candidates are grouped by their
canonical outputs on the task's inputs; the largest group wins, ties go to the earlier candidate; a task whose
candidates all fail gets [].
Usage: python sub142.py OUT.csv FILE1.jsonl [FILE2.jsonl ...]   (env FILTER=0 turns the E138 filter off)
E142: E138 degenerate-output filter: candidates whose outputs are identical over >=3 distinct inputs, or equal
the first argument on every input, get vote weight 0.1.
"""
# Generative AI usage: written with help from Claude (Anthropic).
import csv, json, os, sys
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data")); os.environ.setdefault("HW4_OUTPUT_DIR", "/tmp")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text()); src = lambda i: "".join(nb["cells"][i]["source"])
g = {}; exec(src(3), g); exec(src(9), g); exec(src(10), g)

import ast
from collections import Counter
FILTER = os.environ.get("FILTER", "1") == "1"
PNONE = os.environ.get("PNONE", "0") == "1"  # E144: some (not all) outputs None -> weight 0.5
def key(v): return json.dumps(g["canonical"](v), sort_keys=True, default=repr)
# E153: PRED=pred153_c7b.json[,pred153_scb.json] LAM=2 -> base-model predicted outputs as extra votes
PRED = [json.loads(Path(p).read_text()) for p in os.environ.get("PRED", "").split(",") if p]
LAM = float(os.environ.get("LAM", "2"))
BOOLFIX = os.environ.get("BOOLFIX", "0") == "1"  # E155: True/False == 1/0 when matching predictions
CAP = float(os.environ["CAP"]) if os.environ.get("CAP") else None  # E155: bonus only among clusters within CAP of the top
def nb(v):
    if isinstance(v, bool): return int(v)
    if isinstance(v, (list, tuple)): return [nb(x) for x in v]
    if isinstance(v, dict): return {k: nb(x) for k, x in v.items()}
    return v
def mkey(v):
    try: return key(nb(v) if BOOLFIX else v)
    except Exception: return None
def pkey(t):
    try: return mkey(ast.literal_eval(t))
    except Exception: return None
def degen(q, vals):
    if not vals or len(vals) < 3 or len(set(q["inputs"])) < 3: return False
    if len({key(v) for v in vals}) == 1: return True
    try: firsts = [ast.literal_eval(i)[0] for i in q["inputs"]]
    except Exception: return False
    return all(key(v) == key(f) for v, f in zip(vals, firsts))
def wvote(outs, ws):
    c, first = Counter(), {}
    for i, (v, w) in enumerate(zip(outs, ws)):
        if v:
            k = json.dumps(g["canonical"](v), sort_keys=True); c[k] += w; first.setdefault(k, i)
    if not c: return 0
    b = max(c, key=lambda k: (c[k], -first[k])); return first[b]
out_path, files = Path(sys.argv[1]), sys.argv[2:]
raws = []
for f in files:
    raws.append({json.loads(l)["task_id"]: json.loads(l) for l in open(f)})
questions = g["questions"]  # already in sample_submission order
failed, rows = 0, []
# E181: REPAIR=a.json[,b.json] (repair30.py output: execution-feedback rewrites) for tasks with no runnable candidate
REPAIR = [json.loads(Path(p).read_text()) for p in os.environ.get("REPAIR", "").split(",") if p]; repaired = 0
for q in questions:
    tid = q["task_id"]
    missing = [f for f, r in zip(files, raws) if tid not in r]
    if missing:
        raise SystemExit(f"{tid} missing from {missing}")
    texts = [t for r in raws for t in r[tid]["greedy"]] + [t for r in raws for t in r[tid]["samples"]]
    codes, outs = g["run_candidates"](q, texts)
    def weight(o):
        if FILTER and degen(q, o): return 0.1
        if PNONE and o and 0 < sum(v is None for v in o) < len(o): return 0.5
        return 1
    ws = [weight(o) for o in outs]
    if PRED:  # E153: + LAM for every call where the cluster's output equals a base model's "assert f(args) == " value
        cl, first = Counter(), {}
        for i, (v, x) in enumerate(zip(outs, ws)):
            if v:
                k = json.dumps(g["canonical"](v), sort_keys=True); cl[k] += x; first.setdefault(k, i)
        pr = [[pkey(P[tid][j]) for P in PRED] for j in range(len(q["inputs"]))]
        bonus = lambda i: sum(sum(p is not None and mkey(v) == p for p in ps) for v, ps in zip(outs[i], pr))
        top = max(cl.values()) if cl else 0
        cands = [k for k in cl if CAP is None or cl[k] >= top - CAP]
        w = first[max(cands, key=lambda k: (cl[k] + LAM * bonus(first[k]), -first[k]))] if cl else 0
    else:
        w = wvote(outs, ws)
    values = outs[w] if outs[w] else []
    if not values and REPAIR and all(tid in R for R in REPAIR):  # E181: no candidate runs -> vote over repaired answers
        rt = [t for R in REPAIR for t in R[tid]["greedy"]] + [t for R in REPAIR for t in R[tid]["samples"]]
        rc, ro = g["run_candidates"](q, rt)
        rw = wvote(ro, [weight(o) for o in ro])
        values = ro[rw] if ro[rw] else []
        repaired += bool(values)
    failed += not values
    rows.append((tid, json.dumps(values, ensure_ascii=True, allow_nan=False)))
with open(out_path, "w", encoding="utf-8", newline="") as fh:
    wr = csv.writer(fh); wr.writerow(("task_id", "outputs")); wr.writerows(rows)
print(f"wrote {len(rows)} rows to {out_path}; repaired {repaired}; tasks with no runnable candidate: {failed}/{len(rows)}; "
      f"files: {', '.join(Path(f).parent.name + '/' + Path(f).name for f in files)}", flush=True)
