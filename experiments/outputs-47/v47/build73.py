"""V73 = V72's samples voted again with --rules73. redo7: the step-7 checks are made again for tasks whose voted program differs
from V72's. Usage: python build73.py copy|redo7 DIR (HW4_CLARIFY=72)"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, shutil, sys
from pathlib import Path
A, D = Path("../v72"), Path(sys.argv[2]); D.mkdir(exist_ok=True)
J = lambda p: [json.loads(l) for l in open(p)]
W = lambda p, xs: open(p, "w").write("".join(json.dumps(x) + "\n" for x in xs))
if sys.argv[1] == "copy":
    for f in ("s1", "s2_2026", "s2_2027", "q4_out", "q5_out", "q35"): shutil.copy(A / f"{f}.jsonl", D / f"{f}.jsonl")
    print("copied V72's samples")
else:
    a, b = ({x["task_id"]: x for x in J(p / "voted.jsonl")} for p in (A, D)); ch = {t for t in b if a[t]["code"] != b[t]["code"]}
    W(D / "q7_out.jsonl", [x for x in J(A / "q7_out.jsonl") if x["id"].split("|")[0] not in ch])
    W(D / "q7_redo.jsonl", [x for x in J(D / "q7_in.jsonl") if x["id"].split("|")[0] in ch])
    for t in sorted(ch): print("V73 changes", t, json.dumps(a[t]["outs"])[:200], "->", json.dumps(b[t]["outs"])[:200])
