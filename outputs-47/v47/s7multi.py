"""Step-7 study with 12 checks per task: V48's 4 checks (seed 2026) + V53's 4 (seed 2027) + V53b's 4 (seed 2028).
Same filtering as vote47 final (failed / same-as-answer / all-None checks dropped). For each task with a new group,
prints the largest new group's size out of 4, 8 and 12 checks, so thresholds like 3/4, 5/8, 7/12 can be compared.
Usage: python s7multi.py [MIN12]   (lists tasks whose largest new group in the 12 checks is >= MIN12, default 4)"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common47 import g, TASKS, DEV, has_program
ROOT = Path(__file__).resolve().parent.parent
MIN12 = int(sys.argv[1]) if len(sys.argv) > 1 else 4
IS_DEV = {r["task_id"] for r in DEV}
V = {x["task_id"]: x for x in map(json.loads, open(ROOT / "v48/voted.jsonl"))}
SRC = [ROOT / "v48/q7_out.jsonl", ROOT / "v53/q7b_out.jsonl", ROOT / "v53/q7c.jsonl"]
Q = [{x["id"]: x["texts"][0] for x in map(json.loads, open(f))} for f in SRC]
key = lambda o: json.dumps(o, sort_keys=True)
for r in TASKS:
    tid = r["task_id"]; v = V[tid]
    if not v["code"] or not r["inputs"]:
        continue
    res = []  # per check: "fail" / "same" / key of new output
    for q in Q:
        for k in range(4):
            t = q.get(f"{tid}|{k}")
            if t is None:
                res.append("fail"); continue
            ok, c = has_program(t, r); c = c if ok else g["clean_code"](t, r)
            o = g["collect_outputs"](r, c) if c else []
            res.append("fail" if not o or all(x is None for x in o) else "same" if key(o) == key(v["outs"]) else key(o))
    def top(n):
        cnt = Counter(x for x in res[:n] if x not in ("fail", "same"))
        return (cnt.most_common(1)[0] if cnt else (None, 0)), res[:n].count("same")
    (b12, n12), s12 = top(12)
    if n12 < MIN12:
        continue
    (b4, n4), s4 = top(4); (b8, n8), s8 = top(8)
    print(f"== {tid}{' (dev)' if tid in IS_DEV else ''}  top new/same: 4 checks {n4}/{s4} | 8 checks {n8}/{s8} | 12 checks {n12}/{s12}"
          f"{'  [top group differs across n]' if len({b for b in (b4, b8, b12) if b}) > 1 else ''}")
    print(f"  {r['prompt'].split(chr(10) * 2 + 'Implement')[0][:200]}\n  in   {str(r['inputs'])[:160]}"
          f"\n  now  {key(v['outs'])[:200]}\n  new  {b12[:200]}")
    if tid in IS_DEV:
        print("  dev: now passes", g["passes_dev"](r, v["code"]))
