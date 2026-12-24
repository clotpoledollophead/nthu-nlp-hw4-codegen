"""Mean share of the right result and majority accuracy on the disputed labelled tasks, for every saved source of programs (chat votes, reasoning models, plain completions of several models)."""
import os, sys, json
os.environ["TAG"] = "_v"; sys.argv = ["x"]; sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v89nb")
from score89 import *
from collections import Counter
O_ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"
def K(o):
    try: return V.K(o) if o and not V.none(o) else None
    except OverflowError: return "big"
SRC = {}
runs = json.load(open(f"{O_}/v89nb/cache/lab_runs.json"))
for m in ("orig", "style"):
    for t, x in L[m].items():
        for n, name in (("c7", "7B chat"), ("q3", "Qwen3-8B think"), ("q3first", "Qwen3-8B think first"), ("q35", "Qwen3.5-9B think")):
            SRC.setdefault(name, {})[m, t] = [K(runs.get(t + "\0" + c)) if c else None for c in x[n]]
for f, name in (("e233/outs_raw_7b.json", "7B-Instruct plain"), ("e233/outs_raw_base7b.json", "7B base plain"), ("e233/outs_raw_seed.json", "Seed-Coder-8B plain"), ("e233/outs_raw_q3.json", "Qwen3-8B plain"), ("e233/outs_raw_q35.json", "Qwen3.5-9B plain"), ("e235/outs_coder_seed.json", "Seed-Coder-8B chat")):
    if not os.path.exists(f"{O_}/{f}"): continue
    D = json.load(open(f"{O_}/{f}"))
    for m in ("orig", "style"):
        for t, outs in D.get(m, {}).items(): SRC.setdefault(name, {})[m, t] = [K(o) for o in outs]
dis = {m: sorted({k.split("|")[0] for k in C[m]}) for m in ("orig", "style")}; ref = {(m, t): V.K(x["ref"]) for m in ("orig", "style") for t, x in L[m].items()}
print(f"{'source':24} {'orig: mean share (disputed)':28} majority right | not a rule task | style: share, majority | samples")
R = {}
for name, D in SRC.items():
    out = []
    for m in ("orig", "style"):
        for drop in (False, True):
            T = [t for t in dis[m] if (m, t) in D and not (drop and t in BE)]
            sh = [sum(o == ref[m, t] for o in D[m, t]) / max(1, len(D[m, t])) for t in T]; maj = [bool((c := Counter(o for o in D[m, t] if o)) and c.most_common(1)[0][0] == ref[m, t]) for t in T]
            out.append(f"{sum(sh) / max(1, len(sh)):.3f}, {sum(maj)}/{len(T)}"); R[name, m, drop] = dict(zip(T, sh))
    print(f"{name:24} orig {out[0]:14} clean {out[1]:14} | style {out[2]:14} clean {out[3]:14} | {len(next(iter(D.values())))}")
import math
a, b = R["Seed-Coder-8B plain", "orig", False], R["7B-Instruct plain", "orig", False]
def pair(n1, n2, m="orig", drop=False):
    a, b = R[n1, m, drop], R[n2, m, drop]; d = [a[t] - b[t] for t in a if t in b]; mu = sum(d) / len(d); se = math.sqrt(sum((x - mu) ** 2 for x in d) / (len(d) - 1) / len(d)); return f"{mu:+.3f} ± {se:.3f}"
for n1, n2 in (("Seed-Coder-8B plain", "7B-Instruct plain"), ("7B base plain", "7B-Instruct plain"), ("Seed-Coder-8B plain", "Qwen3-8B think"), ("7B-Instruct plain", "Qwen3-8B think"), ("Seed-Coder-8B plain", "Qwen3.5-9B think")):
    if (n1, "orig", False) in R and (n2, "orig", False) in R: print(f"{n1} - {n2}: orig {pair(n1, n2)}, clean {pair(n1, n2, drop=True)}, style {pair(n1, n2, 'style')}")
