"""E213: outputs of all saved programs that answer the ORIGINAL descriptions (test 600 + dev 31), per task and model -> pool_orig.json. Tasks whose wording V85 changed get the older answers
to the original wording. Uses the stored program runs. Written with Claude."""
import os; os.environ["CUDA_VISIBLE_DEVICES"] = ""
import sys; sys.path.insert(0, "../v85nb")
from common213 import *
J = lambda p: [json.loads(l) for l in open(p)]; CACHE = {(t, c): o for p in (O / "v85nb/cache").glob("*.jsonl") for t, c, o, *_ in J(p)}; D = O / "v85nb/run_gen4"; W = {r["task_id"]: r for r in g["TASKS"]}; P = {}
cc = lambda s, t: g["clean_code"](s, W[t])
for t in W: P[t] = dict(c7=[], q3first=[], q35=[], q3=[])
for f in ("coder_2026.jsonl", "coder_2027.jsonl"):
    for r in J(D / f): P[r["task_id"]]["c7"] += [cc(s, r["task_id"]) for s in r["samples"]]
for f, n in (("qwen3_out.jsonl", "q3first"), ("qwen35_out.jsonl", "q35")):
    for r in J(D / f): P[r["id"]][n] = [cc(s, r["id"]) for s in r["texts"]]
fix = {r["id"]: r["texts"][0] for f in ("repair1_out.jsonl", "repair2_out.jsonl") for r in J(D / f)}
for t in W: P[t]["q3"] = [cc(fix[f"{t}|{j}"], t) if f"{t}|{j}" in fix and cc(fix[f"{t}|{j}"], t) else c for j, c in enumerate(P[t]["q3first"])]
import orig87; 
for t, m in orig87.old.items(): P[t] = dict(m)
def run(j): t, c = j; return CACHE[t, c] if (t, c) in CACHE else g["collect_outputs"](W[t], c)
jobs = list(dict.fromkeys((t, c) for t in P for n in P[t] for c in P[t][n] if c)); outs = dict(zip(jobs, g["sandbox_pool"].map(run, jobs)))
json.dump({t: {n: [outs.get((t, c), []) for c in P[t][n]] for n in P[t]} for t in P}, open(H / "pool_orig.json", "w")); print(len(P), "tasks,", len(jobs), "programs,", sum(j not in CACHE for j in jobs), "newly run")
