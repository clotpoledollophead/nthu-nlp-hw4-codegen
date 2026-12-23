"""Runs only the new search cell of nb80_src.py with saved answers (search80 format {task_id, samples} or q47 format {id, texts}) on top of V77's
submission, and prints what it replaces; the prompts must equal those of search80.py. test80.py ANSWERS.jsonl. Written with Claude."""
import csv, json, os, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; R = O.parent; csv.field_size_limit(10**9)
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(O / "v80/tmp"), CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None)
cells = [c for c in re.split(r"(?m)^# %%", (H / "nb80_src.py").read_text())[1:] if not c.startswith(" [markdown]")]; g = {"__name__": "nb"}
for c in cells:
    if "def sample_coder(" in c: break
    exec(c, g)
exec(next(c for c in cells if "def broken_rules(" in c), g)  # tidy() and the form rules
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(O / "submission-v77.csv"))}; S = {}
for x in map(json.loads, open(sys.argv[1])): S.setdefault(x.get("id", x.get("task_id")), []).extend(x.get("texts", x.get("samples")))
asked = {}
def run_qwen(name, model, prompts, extra_context, required=True): asked.update({p[0]: p[1][0]["content"] for p in prompts}); return {p[0]: {"texts": S[p[0]]} for p in prompts if p[0] in S}
g.update(run_qwen=run_qwen, QWEN3=[], VOTED={r["task_id"]: ("", F.get(r["task_id"], [])) for r in g["TASKS"]})
exec(next(c for c in cells if "MINIMUM_OPERATIONS" in c and "def chat_search(" in c), g)
want = {}
for l in open(sys.argv[2]) if len(sys.argv) > 2 else []: x = json.loads(l); want[x["id"]] = x["messages"][0]["content"]
print("prompts asked:", " ".join(t[5:] for t in asked), "| same text as search80.py:", {t[5:]: want[t] == asked[t] for t in asked if t in F} if want else "not compared")
for t, (c, o) in g["SEARCHED"].items(): print("replaced", t, "V77", json.dumps(F.get(t))[:60], "->", json.dumps(o)[:60])
