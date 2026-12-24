"""E371, second look: would the usual programs for the short sentence bring new candidates for the precise descriptions? Counts results with at least a tenth of the 40 programs that version 94 does not compare yet. Written with Claude."""
import json, os, sys; os.environ.setdefault("TAG", "_nmwtl"); sys.argv = ["x"]; O = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"; sys.path.insert(0, f"{O}/v89nb")
from score89 import *
S = json.load(open(f"{O}/e371/shares371.json")); num = lambda t: int(t.split("/")[1])
for m in ("style", "test"):
    seen = {}
    for k, c in C[m].items(): t = k.split("|")[0]; seen.setdefault(t, set()).update((V.K(json.loads(c["new"])), V.K(json.loads(c["old"]))))
    r = {t: V.K(x["ref"]) for t, x in L[m].items()} if m == "style" else {}; new, none = {}, 0
    for key_, s in S.items():
        a, t = key_.split("|")
        if a != m: continue
        now = seen.get(t); 
        if now is None: now = {V.K(L[m][t]["answer"])} if m == "style" else {V.K(old[t])}
        x = {k: v for k, v in s.items() if v >= .1 and k not in now}
        if x: new[t] = x
    print(m, len([1 for k in S if k.startswith(m)]), "tasks;", len(new), "with a new candidate,", sum(map(len, new.values())), "new candidates")
    if m == "style":
        A, _ = answers("style", "J P R T U G".split()); wrong = {t for t, x in L["style"].items() if V.K(A.get(t, x["answer"])) != r[t]}
        print("wrong now:", *(f"{t}: right result {'is a candidate' if r[t] in seen.get(t, set()) else 'NEW with ' + format(S.get('style|' + t, {}).get(r[t], 0), '.2f') if S.get('style|' + t, {}).get(r[t], 0) >= .1 else 'missing'}" for t in sorted(wrong, key=num)), sep="\n   ")
        print("new right candidates in all:", [t for t in new if r[t] in new[t]])
        for k, c in C["style"].items():
            t = k.split("|")[0]
            if t in wrong and V.K(json.loads(c["new"])) == r[t]: print("   ", k, {x: None if (s := signal(c, x)) is None else round(s, 2) for x in "JPRT"})
    else:
        agreed = [t for t in new if t not in seen]; print("   of these in tasks without any comparison now:", len(agreed))
