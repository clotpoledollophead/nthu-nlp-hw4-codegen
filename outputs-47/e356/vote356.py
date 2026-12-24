"""E356, extra check: the vote of step 5 with the 7B's programs that saw the explanation (precise descriptions only): new = instead of the 40 programs, mix = half and half."""
import json, os, sys
from collections import Counter
O_ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"; os.environ["TAG"] = "_n92"; sys.argv = ["x"]; sys.path.insert(0, f"{O_}/v89nb")
from score89 import *
OLD = {m: json.load(open(f"{O_}/e340/programs_{m}.json")) for m in ("test", "style")}; N = json.load(open(f"{O_}/e356/results356.json"))
def structure(v): return "number" if isinstance(v, (bool, int, float)) else (None if None in (p := [structure(x) for x in v]) else p) if isinstance(v, list) else None
def count(m, t, s): return Counter({V.K(json.loads(k)): sum(b[s].values()) for k, b in OLD[m][t]["results"].items() if s in b})
def step5(m, t, how):
    c7, q3, first, q35 = (count(m, t, s) for s in ("c7", "q3", "q3first", "q35")); new = Counter({k: v for k, v in N.get(f"{m}|{t}", {}).items() if k})
    S = Counter(c7) if how == "old" or not new else Counter(new) if how == "new" else Counter({k: (c7[k] + new[k]) / 2 for k in {*c7, *new}})
    for k, v in q3.items(): S[k] += v * 10
    if not S: return None
    lead = max(S, key=lambda k: (S[k], k)); form = [structure(x) for x in json.loads(lead)]
    if None not in form:
        for k, v in q35.items():
            if [structure(x) for x in json.loads(k)] == form: S[k] += v * 10
    win = max(S, key=lambda k: (S[k], k)); every = first + q35
    if every and (top := every.most_common(1)[0])[1] >= 7: win = top[0]
    return win
for m in ("test", "style"):
    good = (lambda t, r: r in OK[t]) if m == "test" else (lambda t, r: r == V.K(L[m][t]["ref"])); T = [t for t in (READ if m == "test" else L[m]) if t in OLD[m]]
    R = {h: {t for t in T if (w := step5(m, t, h)) and good(t, w)} for h in ("old", "new", "mix")}
    for h in ("new", "mix"): print(m, len(T), "tasks, vote right", len(R["old"]), "->", len(R[h]), h, "(+", short(R[h] - R["old"]), "| -", short(R["old"] - R[h]), ")")
ch = {h: {t for t in OLD["test"] if f"test|{t}" in N and step5("test", t, h) != step5("test", t, "old")} for h in ("new", "mix")}; print("test answers of the vote that change:", {h: short(v) for h, v in ch.items()})
