"""Search step of V85: what the 8 programs per task return (the whole program is written by the model), next to V80's answer. CPU only. Usage: search85.py ANSWERS.jsonl [show]. Written with Claude."""
import csv, json, os, re, sys
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; R = O.parent; csv.field_size_limit(10**9)
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(H / "tmp"), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None); g = {"__name__": "nb"}
cells = [c for c in re.split(r"(?m)^# %%", (H / "nb85_src.py").read_text())[1:] if not c.startswith(" [markdown]")]
for c in cells:
    if "def sample_coder(" in c: break
    exec(c, g)
exec("MINIMUM_OPERATIONS = " + next(c for c in cells if "MINIMUM_OPERATIONS = " in c).split("MINIMUM_OPERATIONS = ")[1].split("minimum_tasks = ")[0], g)
W = {r["task_id"]: r for r in g["TASKS"]}; F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(O / "submission-v80.csv"))}
for l in open(sys.argv[1]):
    r = json.loads(l); t = r["id"]; row = W[t]; codes = [g["clean_code"](x, row) for x in r["texts"]]; outs = list(g["sandbox_pool"].map(lambda c: json.dumps(g["search_outputs"](row, c)), codes)); raw = list(g["sandbox_pool"].map(lambda c: g["call_results"](row, c), codes))
    print(f"{t} | {' '.join(row['prompt'].split(chr(10)*2 + 'Implement')[0].split())[17:130]} | cut {sum(r['cut'])}/8\n    V80: {F.get(t, '(dev)')[:120]}"); 
    for k, n in Counter(outs).most_common(): print(f"    {n}x {k[:120]}" + ("" if k != "[]" else "   e.g. " + "; ".join(sorted({x.split(chr(10))[0][:110] for x, o in zip(raw, outs) if o == '[]'}))[:330]))
    if "show" in sys.argv and t == "MBPP/838": print("\n".join("-" * 20 + f" {o}\n{c}" for c, o in zip(codes, outs)))
