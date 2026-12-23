"""E216: samples and majorities that give V85's answer (proxy, not a gold label) on the 24 known tasks for the prompts E, S, ES, next to the plain prompt and E213's guide, and how often the
reasoning reached its limit. Usage: eval216.py MODEL ANSWERS.jsonl (MODEL q35 or q3). Written with Claude."""
import sys
from common216 import *
import schemes213 as V
from collections import Counter
m, path = sys.argv[1], sys.argv[2]; A = [json.loads(l) for l in open(path)]; G = [json.loads(l) for l in open(f"../e213/o1_{m}.jsonl")]; good = {t: V.K(V.V85[t]) for t in KNOWN}; store = Path(f"outs216_{m}.json"); C = json.load(open(store)) if store.exists() else {}
def outs(r, t):
    k = r["id"]
    if k not in C: C[k] = list(g["sandbox_pool"].map(lambda s: g["collect_outputs"](ROW[t], g["clean_code"](s, ROW[t])), r["texts"]))
    return C[k]
R = {"plain": {t: V.TEST[t]["q35" if m == "q35" else "q3first"] for t in KNOWN}}; cut = Counter(); n = Counter()
for r in G + A:
    kind, t = r["id"].split("|")
    if kind != "C": R.setdefault({"P": "guide 1"}.get(kind, kind), {})[t] = outs(r, t); cut[{"P": "guide 1"}.get(kind, kind)] += sum(r["cut"]); n[{"P": "guide 1"}.get(kind, kind)] += len(r["cut"])
json.dump(C, open(store, "w")); kinds = list(R); print("task  " + "  ".join(f"{k:>8s}" for k in kinds))
right = lambda o, t: sum(bool(x) and V.K(x) == good[t] for x in o)
def maj(o, t): c = Counter(V.K(x) for x in o if x and not V.none(x)); return bool(c) and c.most_common(1)[0][0] == good[t]
for t in KNOWN: print(f"{t[5:]:>4}  " + "  ".join(f"{right(R[k].get(t, []), t)}/{len(R[k].get(t, []))}{'*' if maj(R[k].get(t, []), t) else ' '}".rjust(8) for k in kinds))
for k in kinds: print(f"{k:8s} samples {sum(right(R[k].get(t, []), t) for t in KNOWN)}/{sum(len(R[k].get(t, [])) for t in KNOWN)}, majority {sum(maj(R[k].get(t, []), t) for t in KNOWN)} of 24, reasoning cut {cut[k]}/{n[k]}")
