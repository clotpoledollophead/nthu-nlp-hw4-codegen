"""Idea S, part 5: score vote variants with Seed-Coder in place of (or next to) Qwen3.5-9B; list what would change on the test. Written with Claude."""
import csv, json, sys
import try73 as T
_c = T.canon
def canon(v):  # integers too large for a float stay as text
    if isinstance(v, int) and not isinstance(v, bool) and abs(v) > 10**300: return str(v)[:60]
    if isinstance(v, list): return [canon(x) for x in v]
    return {k: canon(x) for k, x in v.items()} if isinstance(v, dict) else _c(v)
T.canon = canon
V = json.load(open("../v78/seedpool_val.json")); Q = json.load(open("../v78/seedpool_test.json")); csv.field_size_limit(10**9)
def vote(w7=1, w3=10, ws=0, q35=True, n=40):
    def f(e):
        x = dict(e); x["c7"] = e.get("c7", []) ; x["seed"] = e.get("p:seed-8b", [])[:n]
        S = {"c7": w7, "q3": w3, **({"seed": ws} if ws else {})}
        if not q35: return T.base(x, weights=S, num={})
        w, c = T.base(x, weights=S); return (w, c) if ws else T.base76(e)
    return f
ref, ids = T.score(V, T.base76); has = [t for t in ids if V[t].get("p:seed-8b")]
print("V77's vote:", len(ref), "of", len(ids), "| tasks with Seed-Coder samples:", len(has))
for nm, f in {"without Qwen3.5-9B": vote(q35=False), **{f"Seed-Coder {n} samples, weight {w}, no Qwen3.5-9B": vote(ws=w, q35=False, n=n) for n in (20, 40) for w in (0.25, 0.5, 1, 2)}, **{f"4 models (not allowed), weight {w}": vote(ws=w) for w in (0.5, 1)}, "Seed-Coder instead of the 7B, no Qwen3.5-9B": vote(w7=0, ws=1, q35=False), "Seed-Coder instead of the 7B, with Qwen3.5-9B": vote(w7=0, ws=1)}.items():
    ok, _ = T.score(V, f); ch = [t.split("/")[1] for t in Q if (f(Q[t])[0] or "") != (T.base76(Q[t])[0] or "")]
    print(f"{nm:52} {len(ok):4}  gained {sorted(t.split('/')[1] for t in ok - ref)} lost {sorted(t.split('/')[1] for t in ref - ok)} | test+dev answers changed {len(ch)}: {ch[:40]}")
