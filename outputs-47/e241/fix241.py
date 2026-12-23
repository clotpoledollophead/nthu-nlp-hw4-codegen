"""Plain completions with missing standard imports added (imports241.py): runs only the programs that change and stores all results as outs_imp_MODEL.json. Usage: fix241.py MODEL ... Written with Claude."""
import sys
if __name__ == "__main__": ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]
sys.path.insert(0, "../e233")
import eval233 as Q3, json, re
from pathlib import Path
from imports241 import add_imports
HX = Path(__file__).resolve().parent; cut = lambda x: re.split(r"\n(?:# (?:Task|Function|Call):|```)", x)[0].strip("\n")
def fixed(m, src=None, store=None):
    store = store or HX / f"outs_imp_{m}.json"; src = src or HX.parent / f"e233/raw_{m}.jsonl"
    if not store.exists():
        old = Q3.outputs(m); D = [(r["id"].split("|")[1:], [cut(x) for x in r["texts"]]) for r in map(json.loads, open(src))]; jobs = sorted({(s, t, c) for (s, t), L in D for c in L if add_imports(c) != c}); outs = dict(zip(jobs, Q3.g["sandbox_pool"].map(lambda j: Q3.g["collect_outputs"](Q3.ROWS[j[0]][j[1]], add_imports(j[2])), jobs))); S = {}
        for (s, t), L in D: S.setdefault(s, {})[t] = [outs.get((s, t, c), o) for c, o in zip(L, old[s][t])]
        json.dump(S, open(store, "w")); print(m, len(jobs), "different programs got imports,", sum((s, t, c) in outs for (s, t), L in D for c in L), "samples")
    return json.load(open(store))
if __name__ == "__main__":
    for m in ARGS:
        old, new = Q3.outputs(m), fixed(m); none = lambda D: sum(not o or all(v is None for v in o) for s in D for t in D[s] for o in D[s][t]); print(m, "samples without a result:", none(old), "->", none(new))
        for name, D in (("before", old), ("after", new)): print("  ", name, {s: f"{sum(Q3.maj(D[s][t]) == Q3.RIGHT[s][t] for t in Q3.POOL[s])}, at least once {sum(Q3.RIGHT[s][t] in {Q3.V.K(o) for o in D[s][t] if o} for t in Q3.POOL[s])}" for s in Q3.POOL})
        ch = [(s, t[5:], Q3.maj(old[s][t]) == Q3.RIGHT[s][t], Q3.maj(new[s][t]) == Q3.RIGHT[s][t]) for s in Q3.POOL for t in Q3.POOL[s]]; print("   gained:", [x[:2] for x in ch if x[3] and not x[2]], "lost:", [x[:2] for x in ch if x[2] and not x[3]])
