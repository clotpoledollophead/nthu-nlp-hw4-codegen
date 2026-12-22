"""E-val: Kaggle-style score of final outputs on the validation set: exact JSON equality between a version's outputs
and the reference program's outputs on the same inputs (the task's own asserts' arguments). Also lists the misses.
Usage: HW4_VAL=../val63/rewrites.json python score63v.py FINAL.json [FINAL2.json ...]"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
from common47 import g, TASKS

ref = {r["task_id"]: json.dumps(g["collect_outputs"](r, r["code"])) for r in TASKS}
bad_ref = [t for t, v in ref.items() if v in ("[]", "null")]
print(f"{len(TASKS)} tasks; reference without outputs: {bad_ref}")
res = {}
for f in sys.argv[1:]:
    fin = json.loads(Path(f).read_text())
    ok = {t for t in ref if t not in bad_ref and json.dumps(fin.get(t, [])) == ref[t]}
    res[f] = ok
    n = len(ref) - len(bad_ref)
    print(f"{f}: {len(ok)}/{n} = {len(ok) / n:.4f}")
    print("  misses: " + " ".join(t.split("/")[1] for t in ref if t not in ok and t not in bad_ref))
fs = list(res)
for a in fs[1:]:
    print(f"{a} vs {fs[0]}: gains {sorted(res[a] - res[fs[0]])}, losses {sorted(res[fs[0]] - res[a])}")
