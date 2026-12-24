"""E308, step 3: the kinds of evidence and the decision rules for short descriptions on the practice set ("short2": 344 exact test descriptions turned back into short sentences; label = version 89's answer for the exact description), next to
the labelled tasks. Usage: score308.py TAG_SHORT2 [TAG_LABELLED] [KINDS ...]. Written with Claude."""
import json, math, os, sys
A = sys.argv[1:]; T2, TL = A[0], (A[1] if len(A) > 1 and A[1].startswith("_") else "_v"); KINDS = [a for a in A[1:] if not a.startswith("_")]; os.environ["TAG"] = TL; sys.argv = ["x"]; H8 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{H8}/../v89nb")
import score89 as Q; from score89 import *
C["short2"] = json.load(open(f"{H8}/../v89nb/cache/comp_short2{T2}.json")); DU["short2"] = {}; C.pop("test", None)
if not os.environ.get("ALL"):  # only the sentences that were really shortened (kept308.py, fixed before any result); ALL=1: all 344
    KEEP = set(json.load(open(f"{H8}/{os.environ.get('KEPT308', 'kept308.json')}"))); C["short2"] = {k: c for k, c in C["short2"].items() if k.split("|")[0] in KEEP}; L["short2"] = {t: x for t, x in L["short2"].items() if t in KEEP}
def pairs(m, k, drop=False):
    """(signal, right?) of all comparisons in which exactly one of the two results is right."""
    out = []
    for key, c in C[m].items():
        t = key.split("|")[0]; s = signal(c, k)
        if s is None or (drop and t in BE): continue
        r = V.K(L[m][t]["ref"]); x, o = V.K(json.loads(c["new"])), V.K(json.loads(c["old"]))
        if (x == r) != (o == r): out.append((s, x == r))
    return out
def auc(p):
    a, b = [s for s, y in p if y], [s for s, y in p if not y]; return f"{sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)):.3f} ({len(a)}/{len(b)})" if a and b else "-"
n = {m: (len(L[m]), len(labelled(m, ["J"])[0]), len({k.split("|")[0] for k in C[m]}), len({k.split("|")[0] for k, c in C[m].items() if V.K(json.loads(c["new"])) == V.K(L[m][k.split("|")[0]]["ref"])})) for m in C}
print({m: f"{x[0]} tasks, vote right on {x[1]}, disputed {x[2]}, with a right rival {x[3]}" for m, x in n.items()})
print("separation:", "\n  ".join([""] + [f"{m:7} " + " ".join(f"{k} {auc(pairs(m, k, m == 'orig'))}" for k in ("J", "W", "F", "P", "C", "T", "H", "E") if pairs(m, k)) for m in C]))
print("how often the other result is right, by the strength of the signal (practice set):")
for k in ("J", "P", "T", "H", "C"):
    p = pairs("short2", k)
    if p: print("  ", k, " | ".join(f"{a:+.1f}..{b:+.1f}: {sum(y for s, y in q)}/{len(q)}" for a, b in ((-1.01, -.6), (-.6, -.2), (-.2, 0), (0, .2), (.2, .6), (.6, 1.01)) if (q := [(s, y) for s, y in p if a < s <= b])))
for kinds in KINDS or ["J P T U", "J P", "J P T", "J P C", "J P H", "J P T H V", "P", "J"]:
    r = []
    for m in C:
        for lim in ((3, 8) if m == "short2" else (3,)):
            a, b = labelled(m, kinds.split(), math.log(lim)); d = (BE if m == "orig" else set()); r.append(f"{m}{f' (odds {lim})' if m == 'short2' else ''} {len(a - d)} -> {len(b - d)} (+{len(b - a - d)} -{len(a - b - d)})")
    print(f"{kinds:10}", " | ".join(r))
