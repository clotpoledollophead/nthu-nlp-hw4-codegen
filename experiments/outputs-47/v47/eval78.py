"""V77 / V78 experiments: add new sample files to the saved pool (V76's samples, larger limits) and compare them.
  HW4_SLOW=1 [HW4_VAL=...|HW4_CLARIFY=74] python eval78.py val|test OUT.json NAME=FILE[:raw] ...
FILE: rows {id, texts, cut}, ids "V:MBPP/.." (validation) or "MBPP/.."; :raw = plain-text continuations (no code fence)."""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
import common47 as C
import spec_check as _sc, rules45 as _r45, rules58 as _r58
from try73 import K, base, base76, score
g = C.g; SET, OUT = sys.argv[1], Path(sys.argv[2]); assert C.SLOW
_r58.SET_ORDER = True; _sc.PLURAL_OK = True; R58 = ("main", "b", "c", "d", "e", "f", "g", "h")
BY = {("V:" if SET == "val" else "") + r["task_id"]: r for r in C.TASKS}; DEV_IDS = {r["task_id"] for r in C.DEV}
D = lambda r: r["prompt"].split("\n\nImplement")[0]


def bad(r, o):
    return bool(o) and (bool(_r58.violations(D(r), r["inputs"], o, R58)) or bool(_r45.violations(D(r), r["inputs"], o)) or
                        (r["task_id"] not in DEV_IDS and bool(_sc.violations(D(r), r["inputs"], o))))


pool = json.loads(Path(f"../v76/pool_{SET}.json").read_text()); names = []
if OUT.exists(): pool = json.loads(OUT.read_text())
for a in sys.argv[3:]:
    name, f = a.split("="); raw = f.endswith(":raw"); f = f.removesuffix(":raw"); names.append(name)
    jobs = []
    for x in map(json.loads, open(f)):
        if x["id"] in BY and BY[x["id"]]["inputs"]:
            for t, c in zip(x["texts"], x["cut"]):
                jobs.append((x["id"], g["clean_code"]("```python\n" + t + "\n```" if raw else t, BY[x["id"]]), bool(c)))
    u = list(dict.fromkeys((i, c) for i, c, _ in jobs if c))
    res = dict(zip(u, g["sandbox_pool"].map(lambda k: g["collect_outputs"](BY[k[0]], k[1]), u)))
    for i in {i for i, _, _ in jobs}: pool.setdefault(BY[i]["task_id"], {})[name] = []
    for i, c, cut in jobs:
        r = BY[i]; o = res.get((i, c)) or []; o = _r58.normalize(D(r), o) if o else o
        pool[r["task_id"]][name].append([json.dumps(o) if o else "", bad(r, o), cut])
    print(f"{name}: {len({i for i, _, _ in jobs})} tasks, {len(jobs)} samples, {len(u)} different programs, {sum(not res.get(k) for k in u)} without outputs", flush=True)
OUT.write_text(json.dumps(pool))
if SET == "val":
    from collections import Counter
    ids = [t for t, e in pool.items() if e.get("ref")]
    for n in ["c7", "q3", "q35"] + names:
        T = [t for t in ids if pool[t].get(n)]; ok = tot = maj = 0
        for t in T:
            ref = K(pool[t]["ref"]); k = [K(json.loads(x[0])) if x[0] else "" for x in pool[t][n]]; ok += sum(x == ref for x in k); tot += len(k)
            c = Counter(x for x in k if x); maj += bool(c) and c.most_common(1)[0][0] == ref
        print(f"  {n:>8}: {len(T)} tasks, single samples right {ok}/{tot} = {100 * ok / max(tot, 1):.1f} %, majority right {maj}")
