"""E263: the plain continuations (no chat, no thinking; the model only continues a file of solved tasks) as one more signal for each comparison pair: the share of a model's continuations that give the other result minus the
share that give V87's result, between -1 and +1, the mean over the models given. They know the usual conventions of such tasks but often miss what a precise description says, so they are only one signal beside the
comparisons. Writes plain258_test.jsonl and plain258_lab.jsonl in the format of E254. Usage: plain258.py [7b[,q3,q35]]. Written with Claude."""
import json, os, sys; MS = (sys.argv[1] if len(sys.argv) > 1 else "7b").split(","); sys.argv = sys.argv[:1]; H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); os.chdir(f"{O}/e241"); sys.path.insert(0, f"{O}/e241")
from eval241 import RAWS, V
P = {}
for f in ("test_rw", "test_all", "lab", "lab2"): P.update(json.load(open(f"{O}/e242/{f}.jsonl.pairs.json")))
def test(m):
    p = f"{O}/e241/outs_imp_test_{m}.json"; return json.load(open(p)) if os.path.exists(p) else {}
T = {m: test(m) for m in MS}; share = lambda L, k: sum(V.K(o) == k for o in L if o and not V.none(o)) / max(len(L), 1); n = {}
with open(f"{H}/plain258_test.jsonl", "w") as ft, open(f"{H}/plain258_lab.jsonl", "w") as fl:
    for k, p in P.items():
        s, t = k.split("|")[:2]; X = [T[m].get(t) if s == "test" else RAWS[m][s].get(t) for m in MS]; X = [x for x in X if x]
        if not X: continue
        a, b = V.K(p["other"]), V.K(p["v87"]); z = sum(share(x, a) - share(x, b) for x in X) / len(X); n[s] = n.get(s, 0) + 1
        (ft if s == "test" else fl).write(json.dumps({"id": f"{k}|vo", "p": [{"a": (1 + z) / 2, "b": (1 - z) / 2, "both": 0, "neither": 0}]}) + "\n")
print("pairs with a plain signal:", n)
