"""V87's starting point, second version: reuse87/ (V85's answers without the 24 tasks with a hand-changed wording) plus the older saved answers to the ORIGINAL wording of these tasks. Their prompts
are exactly the ones V87 builds (same_prompts87.py, same_prompts87b.py). Missing on purpose, V87 generates them: the thinking models' answers to task 128, the self-repair of the 8 tasks that come from
V61 / V65, and the search answers of 218 and 838. Written with Claude."""
import json, shutil
from pathlib import Path
E = Path(__file__).resolve().parent; O = E.parent; OUT = E / "reuse87b"; assert not OUT.exists(); shutil.copytree(E / "reuse87", OUT); J = lambda p: [json.loads(l) for l in open(p)]
A = {"MBPP/" + t for t in "106 143 651 709 951 490 906 374 26 104 534 391 857 411 387 243".split()}; B = {"MBPP/" + t for t in "652 218 899 838 907 128 241 452".split()}; key = lambda r: (r.get("task_id") or r["id"]).split("|")[0]
SRC = {"coder_2026.jsonl": ("v80nb/reuse/coder_2026.jsonl", "v61/s2_2026.jsonl"), "coder_2027.jsonl": ("v80nb/reuse/coder_2027.jsonl", "v61/s2_2027.jsonl"), "qwen3_out.jsonl": ("v80nb/reuse/qwen3_out.jsonl", "v61/q4_out.jsonl"),
       "qwen35_out.jsonl": ("v80nb/reuse/qwen35_out.jsonl", "v65/q4_out.jsonl"), "repair1_out.jsonl": ("v80nb/reuse/repair1_out.jsonl", None), "repair2_out.jsonl": ("v80nb/reuse/repair2_out.jsonl", None)}
for name, (a, b) in SRC.items():
    have = {key(r) for r in J(OUT / name)}; assert not have & (A | B); add = [r for r in J(O / a) if key(r) in A] + ([r for r in J(O / b) if key(r) in B] if b else [])
    if name.startswith("coder"): add = [{"task_id": r["task_id"], "samples": r["samples"]} for r in add]; assert all(len(r["samples"]) == 20 for r in add)
    elif "repair" not in name: assert all(len(r["texts"]) == 4 for r in add)
    with open(OUT / name, "a") as f: f.write("".join(json.dumps(r) + "\n" for r in add))
    print(f"{name:20s} +{len(add)} answers for {len({key(r) for r in add})} tasks; missing: {sorted((A | B) - {key(r) for r in add})}")
for p in OUT.glob("*_in.jsonl"): p.unlink()
print("other files:", sorted(p.name for p in OUT.iterdir()))
