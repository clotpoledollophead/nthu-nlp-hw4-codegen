"""Idea S, part 4: a legal 3-model swap. Adds Seed-Coder's saved answers (panel79.py) as source "seed" to V77's vote pool, with the same
rule checks. panel79d.py val|test  (environment as for pool73.py). Output ../v78/seedpool_SET.json. Written with Claude."""
import json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
import common47 as C
import spec_check as _sc, rules45 as _r45, rules58 as _r58
SET = sys.argv[1]; _r58.SET_ORDER = True; _sc.PLURAL_OK = True; R58 = ("main", "b", "c", "d", "e", "f", "g", "h", "i")
BY = {r["task_id"]: r for r in C.TASKS}; DEV_IDS = {r["task_id"] for r in C.DEV}
def bad(r, o):
    d = r["prompt"].split("\n\nImplement")[0]
    return bool(_r58.violations(d, r["inputs"], o, R58) or _r45.violations(d, r["inputs"], o) or (r["task_id"] not in DEV_IDS and _sc.violations(d, r["inputs"], o)))
pool = json.load(open(f"../v77/pool_{SET}.json")); P = {}
for f in ("lab", "test"):
    p = Path(f"../v78/panel_{f}.json")
    if p.exists():
        for t, e in json.load(open(p)).items():
            if f == "lab" or t not in P: P[t] = e
memo = {}
for t, e in pool.items():
    r = BY.get(t)
    for name in ("seed-8b", "opencoder-8b", "deepseek-6.7b", "granite-8b-code", "seed-v21"):
        out = []
        for k in P.get(t, {}).get(name, []):
            if not k or r is None: out.append(["", False, False]); continue
            if (t, k) not in memo:
                o = _r58.normalize(r["prompt"].split("\n\nImplement")[0], json.loads(k)); memo[t, k] = [json.dumps(o, sort_keys=True), bad(r, o), False]
            out.append(memo[t, k])
        if out: e["p:" + name] = out
json.dump(pool, open(f"../v78/seedpool_{SET}.json", "w")); print(SET, len(pool), "tasks; with Seed-Coder:", sum("p:seed-8b" in e for e in pool.values()))
