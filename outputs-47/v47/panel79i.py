"""Idea S, part 9: Seed-Coder against Qwen3-8B (thinking) on the SAME original wording: the labelled tasks of the 51 offline tasks that V38
sent to Qwen3-8B (v31/v38_s4.jsonl). Who is right when they disagree? Written with Claude."""
import json, os, re, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import try73 as T
exec("_c = T.canon" + open("panel79f.py").read().split("_c = T.canon")[1].split("V = json")[0]); K = lambda x: T.K(json.loads(x))
O = Path(__file__).resolve().parents[1]; R = O.parent; H = O / "v77nb"
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR="/tmp/claude-1037/s/880155380459/scratchpad/panel_i", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None)
g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (H / "nb77_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
rows = {r["task_id"]: r for r in g["TRAIN"] + g["DEV"]}; L = json.load(open(O / "v78/panel_lab.json")); S = {}
for f in ("v31/v38_s4.jsonl", "v31/v31_s4.jsonl"):
    for x in map(json.loads, open(O / f)):
        if x["task_id"] in rows and x["task_id"] in L: S.setdefault(x["task_id"], []).extend([y for y in [*(x.get("greedy") or []), *(x.get("samples") or [])] if y])
def one(t): return t, [(lambda o: g["output_key"](o) if o else "")(g["collect_outputs"](rows[t], c)) if (c := g["clean_code"](x, rows[t])) else "" for x in S[t]]
with ThreadPoolExecutor(16) as ex: Q3 = dict(ex.map(one, S))
json.dump(Q3, open(O / "v78/q3_orig_lab.json", "w"))
def top(v):
    v = [K(x) for x in v if x]; a = Counter(v).most_common(1); return (a[0][0], a[0][1] / len(v)) if a else (None, 0)
n = Counter()
for t in sorted(Q3):
    right = {K(k) for k in L[t]["right"]}; s, ps = top(L[t]["seed-8b"]); q, pq = top(Q3[t]); c, pc = top(L[t]["coder-7b"]); n["tasks"] += 1
    for nm, a in (("seed", s), ("q3", q), ("7b", c)): n[nm + " right"] += a in right
    if s != q:
        n["disagree"] += 1; n["disagree: seed right"] += s in right; n["disagree: q3 right"] += q in right
        if ps >= 0.6: n["seed >= 60%: tasks"] += 1; n["seed >= 60%: seed right"] += s in right; n["seed >= 60%: q3 right"] += q in right
        print(t, f"Seed {ps:.2f} {'YES' if s in right else 'no'} | Qwen3-8B {pq:.2f} of {len(Q3[t])} {'YES' if q in right else 'no'} | 7B {pc:.2f} {'YES' if c in right else 'no'} {'(= Seed)' if c == s else '(= Qwen3)' if c == q else ''}")
print(dict(n))
