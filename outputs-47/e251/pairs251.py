"""E251: which pairs (short description -> exact version written with the author's solution, E198) teach something? A pair is "proven" if V87's vote is right with the exact version, and "telling" if it is also wrong
with the short one. Written with Claude."""
import os, sys; sys.argv = sys.argv[:1]; H1 = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(H1, "../e221")); sys.path[:0] = [os.getcwd(), "../e216", "../e213"]
from common213 import *
import schemes213 as V
P = json.load(open("pool221.json")); REF = {t: V.K(json.loads(v) if isinstance(v, str) else v) for t, v in json.load(open(O / "e209/ref.json")).items()}
o = {t: V.K(V.answer(P[t])) == REF[t] for t in P}; s = {t: V.K(V.answer(V.VAL[t])) == REF[t] for t in V.VAL}; d = lambda r: " ".join(r["prompt"].split("\n\nImplement")[0].split())
print("orig right", sum(o.values()), "style right", sum(s.values()), "| style right, orig wrong:", sum(s[t] and not o[t] for t in s), "| orig right, style wrong:", sum(o[t] and not s[t] for t in s), "| no usable reference:", len(VAL) - len(s))
for t in s:
    if s[t] and not o[t]: print("TELLING", t[5:], "\n    short:", d(ROW[t])[:230], "\n    exact:", d(VAL[t])[:230])
for t in s:
    if o[t] and not s[t]: print("MISLEADING", t[5:], "\n    short:", d(ROW[t])[:200], "\n    exact:", d(VAL[t])[:200])
json.dump({"proven": [t for t in s if s[t]], "telling": [t for t in s if s[t] and not o[t]], "same": [t for t in s if d(ROW[t]) == d(VAL[t])]}, open(os.path.join(H1, "pairs251.json"), "w"))
