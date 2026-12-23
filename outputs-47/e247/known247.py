"""E247: the 24 affected tasks by wording group: right programs (of 4, V85's answer as a proxy) per prompt (P plain, E examples, S guide, ES both, G the long guide of E213) and model. Written with Claude."""
import os, sys; sys.argv = sys.argv[:1]; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../e216")); sys.path[:0] = [os.getcwd(), "../e213"]
from common216 import *
import schemes213 as V
S = json.load(open("../e247/split247.json")); T = {}
for m in ("q3", "q35"):
    for k, o in json.load(open(f"outs216_{m}.json")).items(): kind, t = k.split("|"); T.setdefault(t, {})[f"{m}-{kind}"] = sum(V.K(x) == V.K(V.V85[t]) for x in o if x)
for t in KNOWN: T.setdefault(t, {}).update({f"{m}-P": sum(V.K(x) == V.K(V.V85[t]) for x in V.TEST[t]["q3first" if m == "q3" else "q35"] if x) for m in ("q3", "q35")})
cols = sorted({c for d in T.values() for c in d}); print("task   ", " ".join(f"{c:>7s}" for c in cols))
for name, L in (("own wording", [t for t in KNOWN if S["test"][t] >= S["cut"]]), ("rewritten", [t for t in KNOWN if S["test"][t] < S["cut"]])):
    print(name); [print(f"{t[5:]:>7s}", " ".join(f"{T[t].get(c, '-'):>7}" for c in cols), "|", RAW[t]["prompt"].split("\n\n")[0][:110].replace("\n", " ")) for t in sorted(L, key=lambda t: int(t[5:]))]; print("  >=2 of 4", " ".join(f"{sum((T[t].get(c) or 0) >= 2 for t in L):>7}" for c in cols))
