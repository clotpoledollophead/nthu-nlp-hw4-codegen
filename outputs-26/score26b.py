"""E42 follow-up: the combined prediction rule (vote + mu * (ps_seed + ps_c7)) in more detail."""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
from collections import defaultdict
from pathlib import Path
OUT = Path("/home/S115065538/nthu-nlp-hw4-codegen/outputs-26")
ev = json.loads((OUT / "ev26.json").read_text())
PR = {}
for t in ("seed", "c7"):
    d = defaultdict(dict)
    for rec in map(json.loads, open(OUT / f"pred26_{t}.jsonl")):
        d[rec["task_id"]][rec["i"]] = rec["parsed"]
    PR[t] = d
multi = 0
def pick(tid, e, mu, which=("seed", "c7"), greedy_only=False, k=None):
    global multi
    cl = defaultdict(list)
    for j, o in enumerate(e["out"]):
        if o is not None: cl[o].append(j)
    if not e["inputs"] or not cl: return e["ok"][0], 1
    best, bk = None, None
    for key, mem in cl.items():
        pi = e["per_input"][mem[0]]; s = len(mem)
        for t in which:
            for i, ps in PR[t][tid].items():
                ps = ps[:1] if greedy_only else (ps[:k] if k else ps)
                s += mu * sum(p == pi[i] for p in ps) / len(ps)
        kk = (s, -mem[0])
        if bk is None or kk > bk: best, bk = mem, kk
    return e["ok"][best[0]], len(cl)
print("tasks with >1 output cluster:", sum(len({o for o in e["out"] if o}) > 1 for e in ev.values()))
base = {tid for tid, e in ev.items() if pick(tid, e, 0)[0]}
for label, kw in [("both, 5 preds", {}), ("both, greedy only", {"greedy_only": True}), ("both, 3 preds", {"k": 3}),
                  ("seed only", {"which": ("seed",)}), ("c7 only", {"which": ("c7",)})]:
    row = []
    for mu in (0.5, 1, 1.5, 2, 2.5, 3, 4, 5):
        c = {tid for tid, e in ev.items() if pick(tid, e, mu, **kw)[0]}
        tr = sum(ev[t]["split"] == "train" for t in c); dv = len(c) - tr
        row.append(f"{mu}:{len(c)}({tr}/{dv})")
    print(f"{label:18s}", " ".join(row))
c = {tid for tid, e in ev.items() if pick(tid, e, 2)[0]}
print("mu=2 gains:", sorted(c - base), "losses:", sorted(base - c))
