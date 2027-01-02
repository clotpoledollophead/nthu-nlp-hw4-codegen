"""Which of the 24 affected test tasks each general method answers like V85 (proxy, not gold labels). CPU only, saved answers. Written with Claude."""
import sys, json, re; sys.path.insert(0, "../e213"); sys.path.insert(0, "../e216")
from common216 import *
import schemes213 as V
from collections import Counter
good = {t: V.K(V.V85[t]) for t in KNOWN}; M = {}
def maj(L):
    c = Counter(V.K(o) for o in L if o and not V.none(o)); top = c.most_common(2)
    return top[0][0] if top and (len(top) == 1 or top[0][1] > top[1][1]) else None
for s in ("c7", "q3", "q35"): M["plain " + s] = {t for t in KNOWN if maj(V.TEST[t][s]) == good[t]}
for m in ("q35", "q3"):
    D = json.load(open(f"../e216/outs216_{m}.json"))
    for kind in sorted({k.split("|")[0] for k in D}): M[f"{kind} {m}"] = {t for t in KNOWN if maj(D.get(f"{kind}|{t}", [])) == good[t]}
Q = json.load(open("../e214/k.jsonl.options.json"))
for m in ("q35", "q3"):
    C = {}
    for r in map(json.loads, open(f"../e214/k_{m}.jsonl")):
        _, t, k = r["id"].split("|"); x = re.findall(r"answer\W{0,6}\s*(?:option\s*)?\W{0,3}([A-F])\b", r["texts"][0], re.I); o = Q[t]["orders"][int(k)]; i = "ABCDEF".index(x[-1].upper()) if x else None
        C.setdefault(t, Counter())[o[i] if i is not None and i < len(o) else None] += 1
    M["choice " + m] = {t for t in C if (c := [x for x in C[t].most_common() if x[0] is not None]) and V.K(Q[t]["options"][c[0][0]]) == good[t]}
W = json.load(open("known.jsonl.cand.json"))
for m in ("q35", "q3"):
    y, n = Counter(), Counter()
    for r in map(json.loads, open(f"known_{m}.jsonl")):
        _, t, i = r["id"].split("|")
        for x in r["texts"]:
            v = re.findall(r"verdict\W{0,8}\s*(right|wrong|correct|incorrect)", x, re.I)
            if v: n[t, int(i)] += 1; y[t, int(i)] += v[-1].lower() in ("right", "correct")
    share = lambda t, i: y[t, i] / n[t, i] if n[t, i] else 0
    M["verdict " + m] = {t for t in W if W[t][max(range(len(W[t])), key=lambda i: (share(t, i), W[t][i][1]))][0] == good[t]}
M["vote now"] = {t for t in KNOWN if V.K(V.answer(V.TEST[t])) == good[t]}
names = list(M); print(f"{'':14}" + " ".join(f"{t[5:]:>3}" for t in KNOWN))
for n in names: print(f"{n:14}" + " ".join("  x" if t in M[n] else "  ." for t in KNOWN) + f"  {len(M[n])}")
print("methods per task:", {t[5:]: sum(t in M[n] for n in names) for t in KNOWN}); print("never:", [t[5:] for t in KNOWN if not any(t in M[n] for n in names)])
