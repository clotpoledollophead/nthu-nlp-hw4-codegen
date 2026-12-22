"""Step-7 threshold study on a version's 4 checks: per task, groups of new outputs (failed / same as the answer /
all-None checks dropped, as in vote47 final). Lists tasks where the largest new group has exactly 2 checks and no
other new group exists (the 'looser' rule: 2 agree, the rest keep the answer or fail)."""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common47 import g, TASKS, DEV, has_program
D = Path(sys.argv[1]); IS_DEV = {r["task_id"] for r in DEV}
V = {x["task_id"]: x for x in map(json.loads, open(D / "voted.jsonl"))}
Q7 = {}
for x in map(json.loads, open(D / "q7_out.jsonl")):
    Q7[x["id"]] = x["texts"][0]
key = lambda o: json.dumps(o, sort_keys=True)
hist = Counter()
for r in TASKS:
    tid = r["task_id"]; v = V[tid]
    if not v["code"] or not r["inputs"]:
        continue
    news, same, fail = [], 0, 0
    for k in range(4):
        t = Q7.get(f"{tid}|{k}")
        if t is None: continue
        ok, c = has_program(t, r); c = c if ok else g["clean_code"](t, r)
        o = g["collect_outputs"](r, c) if c else []
        if not o or all(x is None for x in o): fail += 1
        elif key(o) == key(v["outs"]): same += 1
        else: news.append(key(o))
    cnt = Counter(news)
    top = max(cnt.values()) if cnt else 0
    hist[(top, len(cnt))] += 1
    if top == 2 and len(cnt) == 1:
        new = json.loads(next(iter(cnt)))
        print(f"== {tid}{' (dev)' if tid in IS_DEV else ''} same {same} fail {fail}\n  {r['prompt'].split(chr(10)*2 + 'Implement')[0][:220]}"
              f"\n  in   {str(r['inputs'])[:200]}\n  now  {key(v['outs'])[:200]}\n  new  {key(new)[:200]}")
        if tid in IS_DEV:
            print("  dev: now", g["passes_dev"](r, v["code"]))
print("(largest new group, number of new groups):", sorted(hist.items()))
