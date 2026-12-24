"""E350, step 1: all results of the programs that Coder-7B wrote for the 240 short practice sentences (E308), with the program texts; and the results of all earlier programs for the 256 short test descriptions (e340/programs_test.json).
-> pool350.json {task: {"short": sentence, "exact": real exact description or null, "final": version 92's answer, "results": [[outputs, number of programs, shortest frequent program], ...]}}. Usage: pool350.py. Written with Claude."""
import json, os, sys
from collections import Counter, defaultdict
sys.argv = ["x"]; HERE = os.path.dirname(os.path.abspath(__file__)); O_ = f"{HERE}/.."; sys.path[:0] = [f"{O_}/e213", f"{O_}/e221"]; cwd = os.getcwd(); os.chdir(f"{O_}/e244"); from common213 import *; os.chdir(cwd)
sys.path.insert(0, f"{O_}/v89nb"); os.environ["TAG"] = "_n92"; from score89 import V
P = json.load(open(f"{O_}/e340/programs_test.json")); K = json.load(open(f"{O_}/e308/kept308.json")); S = json.load(open(f"{O_}/e308/short308.json")); own = json.load(open(f"{O_}/v89nb/own89.json")); line = lambda x: " ".join(x.split("\n\nImplement")[0].split())
A = {r["id"]: r["texts"] for r in map(json.loads, open(f"{O_}/e308/coder_out.jsonl"))}
def run(it):
    t, x = it
    try: c = g["clean_code"](x, ROW[t]); o = g["collect_outputs"](ROW[t], c) if c else []; return (c, o) if o and not V.none(o) else (None, None)
    except Exception: return None, None
items = [(t, x) for t in K for x in A.get(t, [])]; out = list(g["sandbox_pool"].map(run, items)); R = defaultdict(lambda: defaultdict(Counter)); show = {}
for (t, _), (c, o) in zip(items, out):
    if c: k = V.K(o); R[t][k][c] += 1; show[t, k] = o
def best(texts): m = max(texts.values()); return min((c for c, n in texts.items() if n >= max(1, m / 2)), key=lambda c: (len(c), c))
Z = {}
for t in P:
    if not own[t] and t not in S: continue
    if own[t]:  # every source counts its programs once
        D = {}
        for k, src in P[t]["results"].items():
            texts = Counter(); [texts.update(f) for n, f in src.items()]; k2 = V.K(json.loads(k)); D.setdefault(k2, [json.loads(k), Counter()])[1].update(texts)
    elif t in K: D = {k: [show[t, k], c] for k, c in R[t].items()}
    else: continue
    f = P[t]["results"].get(P[t]["final"]); fin = json.loads(P[t]["final"]) if isinstance(P[t]["final"], str) else P[t]["final"]; texts = Counter(); [texts.update(x) for x in (f or {}).values()]
    Z[t] = {"own": own[t], "short": line(ROW[t]["prompt"]) if own[t] else S[t], "exact": None if own[t] else line(ROW[t]["prompt"]), "final": fin, "final_program": best(texts) if texts else None, "results": sorted(([o, sum(c.values()), best(c)] for o, c in D.values()), key=lambda r: -r[1])}
json.dump(Z, open(f"{HERE}/pool350.json", "w")); n = lambda own_, lim, other: sum(1 for z in Z.values() if z["own"] == own_ and any(r[1] >= lim and (V.K(r[0]) != V.K(z["final"]) or not other) for r in z["results"]))
print(len(items), "programs run,", sum(c is None for c, _ in out), "without a result;", len(Z), "tasks"); print("tasks with another result than version 92's answer from at least 2 / 3 / 4 programs: exact", [n(False, k, True) for k in (2, 3, 4)], "own", [n(True, k, True) for k in (2, 3, 4)]); print("no program for version 92's answer:", sum(z["final_program"] is None for z in Z.values()))
