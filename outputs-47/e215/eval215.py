"""E215: scores of the other sampling settings on the 24 known test tasks (V85's answer as proxy, not a gold label) and the labelled tasks. For every setting: right samples and right
majorities per model, then the whole vote with these samples instead of the old ones or added to them (each model keeps its total weight). Written with Claude."""
import sys
sys.path.insert(0, "../e213"); from common213 import *
import schemes213 as V
from collections import Counter
E = Path(__file__).resolve().parent; J = lambda p: [json.loads(l) for l in open(p)]; KN = [t for t in KNOWN if t in V.TEST]; lab = list(dict.fromkeys(json.loads(l)["id"].split("|")[1] for l in open(O / "e214/v.jsonl")))
row = {**{t: ROW[t] for t in KNOWN}, **{t: VAL[t] for t in lab}}; pool = {**{t: V.TEST[t] for t in KNOWN}, **{t: V.VAL[t] for t in lab}}; good = {**{t: V.K(V.V85[t]) for t in KNOWN}, **{t: V.K(V.ref[t]) for t in lab}}
store = E / "outs215.json"; C = json.load(open(store)) if store.exists() else {}
def outs(name):
    if name in C: return C[name]
    jobs = [(r["id"], s) for r in J(E / f"{name}.jsonl") for s in r["texts"]] if not name.startswith("c") else [(r["task_id"], s) for f in (f"{name}.jsonl", f"{name}b.jsonl") for r in J(E / f) for s in r["samples"]]
    res = {}
    for (t, _), o in zip(jobs, g["sandbox_pool"].map(lambda j: g["collect_outputs"](row[j[0]], g["clean_code"](j[1], row[j[0]])), jobs)): res.setdefault(t, []).append(o)
    if len(res) == len(row): C[name] = res; json.dump(C, open(store, "w"))
    return res
def line(name, D):
    r = {}
    for part, ids in (("known", KNOWN), ("labelled", lab)):
        n = [sum(bool(o) and V.K(o) == good[t] for o in D.get(t, [])) for t in ids]; m = sum(1 for t in ids if (lambda c: bool(c) and c.most_common(1)[0][0] == good[t])(Counter(V.K(o) for o in D.get(t, []) if o and not V.none(o)))); r[part] = f"samples {sum(n):3d}/{sum(len(D.get(t, [])) for t in ids):4d}, majority {m}, any {sum(x > 0 for x in n)} of {len(ids)}"
    print(f"{name:22s} known: {r['known']} | labelled: {r['labelled']}")
def full(change):
    a = {t: V.K(V.answer(change(t, pool[t]))) for t in pool}; k = [t[5:] for t in KNOWN if a[t] == good[t]]; l = [t[5:] for t in lab if a[t] == good[t]]; return k, l
if __name__ == "__main__":
    for m in ("c7", "q3first", "q3", "q35"): line("old " + m, {t: pool[t][m] for t in pool})
    base = full(lambda t, m: m); rest = 115 - len(base[1]); print(f"vote now: known {len(base[0])}, labelled {len(base[1]) + rest}/128\n"); names = sorted(p.stem for p in E.glob("*_q3*.jsonl") if p.stat().st_size) + [n for n in ("c04", "c12") if (E / f"{n}b.jsonl").exists()]; D = {n: outs(n) for n in names}
    for n in names: line(n, D[n])
    def report(name, change): k, l = full(change); print(f"{name:34s} known {len(k)} (+{' '.join(sorted(set(k) - set(base[0])))} -{' '.join(sorted(set(base[0]) - set(k)))}) labelled {len(l) + rest} (+{' '.join(sorted(set(l) - set(base[1])))} -{' '.join(sorted(set(base[1]) - set(l)))})")
    print()
    for n in names:
        slot = "c7" if n.startswith("c") else n.split("_")[1]; extra = {"q3": ("q3", "q3first")}.get(slot, (slot,))
        report("replace: " + n, lambda t, m: {**m, **{x: D[n].get(t, []) for x in extra}})
        half = lambda a, b: [x for p in zip(a, b) for x in p]
        report("mix half and half: " + n, lambda t, m: {**m, **{x: (m[x][:2] + D[n].get(t, [])[:2]) if x != "c7" else m[x][:20] + D[n].get(t, [])[:20] for x in extra}})
