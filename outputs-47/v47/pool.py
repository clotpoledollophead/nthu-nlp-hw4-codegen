"""List a version's candidate output groups for given tasks (steps 1-2 weight 1, repaired Qwen3 weight 10), as vote47 vote builds them.
Usage: python pool.py DIR TASK [TASK ...]"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common47 import g, TASKS, has_program
D = Path(sys.argv[1]); WANT = set(sys.argv[2:])
BY = {r["task_id"]: r for r in TASKS}
L = lambda f, fld="samples", idf="task_id": {x[idf]: x[fld] for x in map(json.loads, open(D / f))}
S = [L("s2_2026.jsonl"), L("s2_2027.jsonl"), L("s1.jsonl")]
Q4 = L("q4_out.jsonl", "texts", "id"); Q5 = {x["id"]: x["texts"][0] for x in map(json.loads, open(D / "q5_out.jsonl"))}
for tid in sys.argv[2:]:
    r = BY[tid]; grp = defaultdict(lambda: [0, 0, ""])
    items = [(g["clean_code"](t, r), 1, 0) for s in S for t in s[tid]]
    for j, t in enumerate(Q4.get(tid, [])):
        c = g["clean_code"](t, r); ok, f = has_program(Q5.get(f"{tid}|{j}", ""), r)
        items.append((f if ok else c, 10, 1))
    for c, w, q in items:
        o = g["collect_outputs"](r, c) if c else []
        k = json.dumps(o)[:260]; grp[k][0] += w; grp[k][1] += q; grp[k][2] = grp[k][2] or c
    print("#####", tid)
    for k, (w, q, c) in sorted(grp.items(), key=lambda x: -x[1][0]):
        print(f"  w{w:3d} (qwen3 {q}) {k}")
