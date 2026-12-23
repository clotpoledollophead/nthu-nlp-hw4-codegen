"""Does V85 reproduce V80? Built from variants85.py. Candidates for the second final submission: whole variants of V85's voting (weights, thresholds, which model votes where), computed from saved answers (CPU). For every variant: how many
test answers differ from V85, the dev score, and the validation score when the saved validation answers are used (see variants85v.py). No test labels, no leaderboard score.
Usage: variants85.py ANSWERS_DIR OUT.json. Adapted from ablate85.py. Written with Claude."""
import json, os, re, shutil, sys, tempfile
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; tmp = tempfile.mkdtemp(prefix="var85_", dir=os.environ.get("TMPDIR", "/tmp"))
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(O.parent / "data"), HW4_OUTPUT_DIR=tmp, HW4_REUSE_DIR=str(Path(sys.argv[1]).resolve()), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES="")
g = {"__name__": "nb"}; rounds = []; CACHE = {}
for p in (H / "cache").glob("*.jsonl"):
    for l in open(p):
        t, c, o, late = json.loads(l); CACHE[t, c] = o
for c in re.split(r"(?m)^# %%", (H / "nb85_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "CHECKS = run_qwen(" in c: break
    if "def run_qwen(" in c:
        for a in ('QWEN3_CODES = repair_round("repair1"', 'UNCERTAIN = ['): assert c.count(a) == 1; c = c.replace(a, "ROUNDS.append(dict(QWEN3_CODES))\n" + a)
        g["ROUNDS"] = rounds
    exec(c, g)
    if "executed = {}" in c: g["executed"].update(CACHE)
T, dev, key, struct = g["TASKS"], g["DEV_IDS"], g["output_key"], g["structure"]
def answers(w7=1, w3=10, w35=10, qwen3=None, use35="form", agree=7, search=True):
    out = {}
    for row in T:
        t = row["task_id"]; C, Q, F, X = g["CODER_CODES"][t], (qwen3 or g["QWEN3_CODES"])[t], g["QWEN3_FIRST"][t], g["QWEN35_CODES"][t]
        codes = C + Q + X; w = [w7] * len(C) + [w3] * len(Q) + [w35] * len(X); outs = g["run_codes"](row, codes); n = len(C) + len(Q)
        if use35 == "form":
            lead = g["vote"](outs[:n], w); form = [struct(v) for v in outs[lead]] if lead is not None else [None]
            outs = [o if i < n or (None not in form and [struct(v) for v in o] == form) else [] for i, o in enumerate(outs)]
        elif use35 == "none": outs = outs[:n]
        k = g["vote"](outs, w); out[t] = outs[k] if k is not None else []
        if agree:
            found = {}
            for k in F + X:
                o = g["run_codes"](row, [k])[0]
                if o and not g["all_none"](o): found.setdefault(key(o), []).append(o)
            best = max(found.values(), key=len, default=[])
            if len(best) >= agree: out[t] = best[0]
        if search and t in g["SEARCHED"]: out[t] = g["SEARCHED"][t][1]
    return out
full = answers(); wrong = [t for t in full if key(full[t]) != key(g["VOTED"][t][1])]; assert not wrong, wrong
import csv; csv.field_size_limit(10**9); F80 = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(O / "submission-v80.csv"))}
num = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else [num(x) for x in v] if isinstance(v, list) else {k: num(x) for k, x in v.items()} if isinstance(v, dict) else v
for name, r in (("V85", full), ("V85 without the agreement rule", answers(agree=0))): print(f"{name}: {sum(num(r[t]) == num(F80[t]) for t in F80)} of {len(F80)} answers equal V80; different:", [(t, r[t], F80[t]) for t in F80 if num(r[t]) != num(F80[t])])
new = [r["task_id"] for r in T if r["task_id"] in F80 and r["prompt"] != json.load(open(H / "w80.json"))[r["task_id"]]["prompt"]] if len(T) < 0 else None
W80 = json.load(open(H / "w80.json")); ch = [r["task_id"] for r in T if r["task_id"] in F80 and r["prompt"] != W80[r["task_id"]]["prompt"]]; print("test tasks answered again because their prompt changed since V80:", len(ch)); shutil.rmtree(tmp)
