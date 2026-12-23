"""Idea S, part 2: calibrate the panel on the 131 labelled original tasks (panel_lab.json). For every model: how often its majority is right;
when two models disagree, who is right; and by how strong the majority is. Written with Claude."""
import json
from collections import Counter
from pathlib import Path
O = Path(__file__).resolve().parents[1]; P = json.load(open(O / "v78/panel_lab.json")); N = len(P)
def top(v, k=None):
    v = [x for x in (v[:k] if k else v) if x]
    if not v: return "", 0.0
    a, n = Counter(v).most_common(1)[0]; return a, n / len(v)
M = [m for m in next(iter(P.values())) if m != "right"]
ok = lambda t, a: a in P[t]["right"]
print(N, "tasks; with any right candidate:", sum(bool(e["right"]) for e in P.values()))
for m in M: print(f"  {m:16} majority right {sum(ok(t, top(e[m])[0]) for t, e in P.items()):3}  first 9 samples {sum(ok(t, top(e[m], 9)[0]) for t, e in P.items()):3}")
print("\nSeed-Coder against the 7B (all samples): share of the Seed majority -> [tasks, Seed right, 7B right]")
b = {}
for t, e in P.items():
    s, ps = top(e["seed-8b"]); c, pc = top(e["coder-7b"])
    if s != c: x = b.setdefault((min(int(ps * 5), 4), min(int(pc * 5), 4)), [0, 0, 0, []]); x[0] += 1; x[1] += ok(t, s); x[2] += ok(t, c); x[3].append(t.split("/")[1])
for k in sorted(b): print(f"   seed {k[0] * 20}-{k[0] * 20 + 20}%  7B {k[1] * 20}-{k[1] * 20 + 20}%:", *b[k][:3], b[k][3])
print("\nConsensus: number of the other models (one vote each) whose majority equals the leading alternative to the 7B -> [tasks, alternative right, 7B right]")
others = [m for m in M if m != "coder-7b"]; h = {}
for t, e in P.items():
    c = top(e["coder-7b"])[0]; v = Counter(a for m in others if (a := top(e[m])[0]) and a != c)
    if v: a, n = v.most_common(1)[0]; x = h.setdefault(n, [0, 0, 0, []]); x[0] += 1; x[1] += ok(t, a); x[2] += ok(t, c); x[3].append(t.split("/")[1])
for k in sorted(h, reverse=True): print(f"   {k:2} of {len(others)}:", *h[k][:3], h[k][3][:30])
