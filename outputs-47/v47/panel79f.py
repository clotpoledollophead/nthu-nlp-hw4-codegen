"""Idea S, part 6: Seed-Coder's majority against V77's VOTE on the validation tasks: who is right when they differ, by the strength of both.
Also for a consensus of the other models. Written with Claude."""
import json
from collections import Counter
import try73 as T
_c = T.canon
def canon(v):  # integers too large for a float stay as text
    if isinstance(v, int) and not isinstance(v, bool) and abs(v) > 10**300: return str(v)[:60]
    if isinstance(v, list): return [canon(x) for x in v]
    return {k: canon(x) for k, x in v.items()} if isinstance(v, dict) else _c(v)
T.canon = canon
V = json.load(open("../v78/seedpool_val.json")); L = json.load(open("../v78/panel_lab.json")); K = T.K
ids = [t for t in V if V[t].get("ref") and V[t].get("p:seed-8b")]; right = lambda t, k: k is not None and K(json.loads(k)) == K(V[t]["ref"])
def top(v):
    v = [x for x in v if x]
    if not v: return None, 0
    c = Counter(K(json.loads(x)) for x in v); a, n = c.most_common(1)[0]; return a, n / len(v)
print("tasks", len(ids), "| V77 right", sum(right(t, T.base76(V[t])[0]) for t in ids), "| Seed-Coder majority right", sum(right(t, top([k for k, b, _ in V[t]['p:seed-8b'] if not b])[0]) for t in ids), "| 7B", sum(right(t, top([k for k, b, _ in V[t]['c7'] if not b])[0]) for t in ids))
print("task   Seed share | V77 share | Seed right | V77 right | other models with Seed's answer")
for t in sorted(ids, key=lambda t: -top([k for k, b, _ in V[t]["p:seed-8b"] if not b])[1]):
    s, p = top([k for k, b, _ in V[t]["p:seed-8b"] if not b]); w, c = T.base76(V[t])
    if s is None or w is None or K(json.loads(w)) == s: continue
    oth = sum(1 for m, v in L[t].items() if m not in ("right", "seed-8b", "coder-7b") and top([x for x in v if x])[0] == s)
    print(f"{t[5:]:5} {p:.2f} | {c.get(w, 0) / sum(c.values()):.2f} | {'YES' if right(t, s) else 'no':4} | {'YES' if right(t, w) else 'no':4} | {oth} of 10 | Seed {s[:70]} | V77 {w[:70]} | ref {json.dumps(V[t]['ref'])[:70]}")
