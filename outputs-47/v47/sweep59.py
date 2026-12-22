"""Dump test tasks whose runner-up group (exact JSON, all-None/failed excluded) has >= RATIO of the winner's votes, in a
version's voted pool (weights as vote47: steps 1-2 = 1, repaired Qwen3 = 10; V58 rules + normalization applied).
Usage: python sweep59.py DIR OUT.txt [RATIO]"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
from common47 import g, TEST, has_program
import rules58
D = Path(sys.argv[1]); OUT = open(sys.argv[2], "w"); RATIO = float(sys.argv[3]) if len(sys.argv) > 3 else 0.2
MINW = float(sys.argv[4]) if len(sys.argv) > 4 else 0
SKIP = set(open(sys.argv[5]).read().split()) if len(sys.argv) > 5 else set()
L = lambda f, fld="samples", idf="task_id": {x[idf]: x[fld] for x in map(json.loads, open(D / f))}
S = [L("s2_2026.jsonl"), L("s2_2027.jsonl"), L("s1.jsonl")]
Q4 = L("q4_out.jsonl", "texts", "id"); Q5 = {x["id"]: x["texts"][0] for x in map(json.loads, open(D / "q5_out.jsonl"))}
V = {x["task_id"]: x for x in map(json.loads, open(D / "voted.jsonl"))}
n = 0
for r in TEST:
    tid = r["task_id"]
    if not r["inputs"] or tid in SKIP:
        continue
    desc = r["prompt"].split("\n\nImplement")[0]
    items = [(t, 1) for s in S for t in s[tid]]
    for j, t in enumerate(Q4.get(tid, [])):
        ok, f = has_program(Q5.get(f"{tid}|{j}", ""), r); items.append((f if ok else g["clean_code"](t, r), 10))
    codes = [g["clean_code"](t, r) for t, _ in items]
    outs = list(g["sandbox_pool"].map(lambda c: g["collect_outputs"](r, c) if c else [], codes))
    grp = defaultdict(int)
    for o, (_, w) in zip(outs, items):
        o = rules58.normalize(desc, o)
        if o and not all(v is None for v in o):
            grp[json.dumps(o)] += w
    win = json.dumps(V[tid]["outs"]); ws = grp.get(win, 0)
    others = sorted(((w, k) for k, w in grp.items() if k != win), reverse=True)
    if not others or others[0][0] < max(RATIO * max(ws, 1), MINW):
        continue
    n += 1
    OUT.write(f"##### {tid} | {desc}\nCALLS {r['inputs']}\n  WIN w{ws} {win[:300]}\n")
    for w, k in others[:3]:
        OUT.write(f"  alt w{w} {k[:300]}\n")
print("tasks", n)
