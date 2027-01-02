"""E350, step 1 (second version): the different results that the programs of all three models gave for the 240 short practice sentences (E308) and for the 256 short test descriptions, with the models behind each result. Results within 1e-9 count as one.
-> pool350.json {task: {"own", "short": sentence, "exact": real exact description or null, "final": version 92's answer, "final_program", "results": [[outputs, {model: number of programs}, program], ...]}}. Usage: pool350.py. Written with Claude."""
import json, os, sys
from collections import Counter, defaultdict
sys.argv = ["x"]; HERE = os.path.dirname(os.path.abspath(__file__)); O_ = f"{HERE}/.."; sys.path[:0] = [f"{O_}/e213", f"{O_}/e221"]; cwd = os.getcwd(); os.chdir(f"{O_}/e244"); from common213 import *; os.chdir(cwd)
sys.path[:0] = [f"{O_}/v89nb", HERE]; os.environ["TAG"] = "_n92"; from score89 import V; from same350 import same
P = json.load(open(f"{O_}/e340/programs_test.json")); K = set(json.load(open(f"{O_}/e308/kept308.json"))); S = json.load(open(f"{O_}/e308/short308.json")); own = json.load(open(f"{O_}/v89nb/own89.json")); line = lambda x: " ".join(x.split("\n\nImplement")[0].split())
J = lambda p: [json.loads(l) for l in open(p)] if os.path.exists(p) else []; MODEL = {"c7": "7b", "p7": "7b", "q3": "q3", "q3first": "q3", "p3": "q3", "q35": "q35", "p35": "q35"}; items = []
for f, m in (("coder_out", "7b"), ("run/qwen3_out", "q3"), ("run/repair1_out", "q3"), ("run/repair2_out", "q3"), ("run/qwen35_out", "q35")): items += [(r["id"].split("|")[0], m, x) for r in J(f"{O_}/e308/{f}.jsonl") if r["id"].split("|")[0] in K for x in r["texts"]]
def run(it):
    t, m, x = it
    try: c = g["clean_code"](x, ROW[t]); o = g["collect_outputs"](ROW[t], c) if c else []; return (c, o) if o and not V.none(o) else (None, None)
    except Exception: return None, None
G = defaultdict(list)  # task -> [[outputs, {model: Counter of programs}], ...]
def add(t, o, m, code, n=1):
    for grp in G[t]:
        if same(grp[0], o): break
    else: grp = [o, defaultdict(Counter)]; G[t].append(grp)
    grp[1][m][code] += n
out = list(g["sandbox_pool"].map(run, items)); [add(t, o, m, c) for (t, m, _), (c, o) in zip(items, out) if c]
for t in P:
    if own[t]: [add(t, json.loads(k), MODEL[n], c, x) for k, src in P[t]["results"].items() for n, f in src.items() for c, x in f.items()]
def best(D): c = next(D[m] for m in ("7b", "q3", "q35") if D.get(m)); top = max(c.values()); return min((x for x, n in c.items() if n >= max(1, top / 2)), key=lambda x: (len(x), x))  # a frequent short program, of Coder-7B if possible
Z = {}
for t, R in G.items():
    fin = json.loads(P[t]["final"]) if isinstance(P[t]["final"], str) else P[t]["final"]; F = defaultdict(Counter); [F[MODEL[n]].update(f) for k, src in P[t]["results"].items() if same(json.loads(k), fin) for n, f in src.items()]
    Z[t] = {"own": own[t], "short": line(ROW[t]["prompt"]) if own[t] else S[t], "exact": None if own[t] else line(ROW[t]["prompt"]), "final": fin, "final_program": best(F) if F else None, "results": sorted(([o, {m: sum(c.values()) for m, c in D.items()}, best(D)] for o, D in R), key=lambda r: -sum(r[1].values()))}
json.dump(Z, open(f"{HERE}/pool350.json", "w")); two = lambda z: [r for r in z["results"] if len(r[1]) >= 2 and sum(r[1].values()) >= 3 and not same(r[0], z["final"])]
print(len(items), "programs run", Counter(m for _, m, _ in items), "without a result", sum(c is None for c, _ in out), "|", len(Z), "tasks; with another result backed by two models: exact", sum(bool(two(z)) for z in Z.values() if not z["own"]), "own", sum(bool(two(z)) for z in Z.values() if z["own"]), "| without a program for version 92's answer:", sum(z["final_program"] is None for z in Z.values()))
