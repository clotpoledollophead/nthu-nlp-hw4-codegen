"""E221: the second look on the labelled tasks with original descriptions; the three ways of adding the new programs that were fixed beforehand (A, B, C), and the same on the other labelled set and
the 24 affected tasks. Usage: eval221.py. Written with Claude."""
import sys
sys.path.insert(0, "../e216"); from common216 import *
import schemes213 as V
from collections import Counter
E = Path(__file__).resolve().parent; P = json.load(open(E / "pool221.json")); store = E / "outs221.json"; C = json.load(open(store)) if store.exists() else {}; un = lambda k: json.loads(k) if isinstance(k, str) and k else (k or [])
REFS = {t: V.K(un(v)) for t, v in json.load(open(O / "e209/ref.json")).items()}; N = {"orig": {}, "style": {}, "affected": {}}; cut = Counter(); n = Counter()
for m in ("q3", "q35"):
    p = E / f"es_{m}.jsonl"
    if p.exists():
        for r in map(json.loads, open(p)):
            t = r["id"].split("|")[1]; k = f"{m}|{t}"; cut[m] += sum(r["cut"]); n[m] += len(r["cut"])
            if k not in C: C[k] = list(g["sandbox_pool"].map(lambda s: g["collect_outputs"](ROW[t], g["clean_code"](s, ROW[t])), r["texts"]))
            N["orig"].setdefault(t, {})[m] = C[k]
json.dump(C, open(store, "w"))
for k, o in json.load(open(O / "v87nb/outs87.json")).items():
    path, _, t = k.split("|")
    if "lab_ES_" in path: N["style"].setdefault(t, {})["q35" if "q35" in path else "q3"] = o
for m in ("q35", "q3"):
    for k, o in json.load(open(O / f"e216/outs216_{m}.json")).items():
        if k.startswith("ES|"): N["affected"].setdefault(k[3:], {})[m] = o
M = {"orig": P, "style": V.VAL, "affected": {t: V.TEST[t] for t in KNOWN}}; R = {"orig": REFS, "style": {t: V.K(v) for t, v in V.ref.items()}, "affected": {t: V.K(V.V85[t]) for t in KNOWN}}
def lead(L):
    c, f = Counter(), {}
    for i, (o, w) in enumerate(L):
        if o and w: k = V.K(o); c[k] += w; f.setdefault(k, i)
    keep = [k for k in c if not V.none(json.loads(k))] or list(c); return max(keep, key=lambda k: (c[k], -f[k])) if keep else None
def vote(m, new, kind):
    c7 = [(o, 1) for o in m["c7"]]; q3 = [(o, 10) for o in m["q3"]]; n3, n35 = [(o, 10) for o in new.get("q3", [])], [(o, 10) for o in new.get("q35", [])]
    if kind == "A": return lead(c7 + q3 + n3 + n35)
    if kind == "C": q3, n35 = n3 or q3, []
    else: q3 = q3 + n3
    l = lead(c7 + q3); form = [V.struct(v) for v in json.loads(l)] if l else [None]; q35 = [(o, 10) for o in m["q35"] if o and None not in form and [V.struct(v) for v in o] == form]; a = lead(c7 + q3 + q35 + n35)
    c = Counter(V.K(o) for o in m["q3first"] + m["q35"] if o and not V.none(o)); return c.most_common(1)[0][0] if c and c.most_common(1)[0][1] >= 7 else a
def run(kind, which, N=N): return {t: vote(M[which][t], N[which][t], kind) if t in N[which] else V.K(V.answer(M[which][t])) for t in M[which]}
if __name__ == "__main__":
    maj = lambda L: (lambda c: c.most_common(1)[0][0] if c else None)(Counter(V.K(o) for o in L if o and not V.none(o)))
    for m in ("q3", "q35"):
        T = [t for t in N["orig"] if m in N["orig"][t]]; old = "q3first" if m == "q3" else "q35"
        if T: print(f"{m}: {len(T)} disputed tasks, majority right plain {sum(maj(P[t][old]) == REFS[t] for t in T)} -> new {sum(maj(N['orig'][t][m]) == REFS[t] for t in T)}; right programs {sum(V.K(o) == REFS[t] for t in T for o in P[t][old] if o)} -> {sum(V.K(o) == REFS[t] for t in T for o in N['orig'][t][m] if o)} of {4 * len(T)}; reasoning cut {cut[m]}/{n[m]}")
    base = {w: {t: V.K(V.answer(M[w][t])) for t in M[w]} for w in M}; print("vote now:", {w: sum(base[w][t] == R[w][t] for t in M[w]) for w in M})
    for kind in "ABC":
        s = {}
        for w in M: a = run(kind, w); s[w] = (sum(a[t] == R[w][t] for t in a), [t[5:] for t in a if a[t] == R[w][t] != base[w][t]], [t[5:] for t in a if base[w][t] == R[w][t] != a[t]])
        print(f"{kind}: original descriptions {s['orig'][0]} (+{' '.join(s['orig'][1]) or '-'} | -{' '.join(s['orig'][2]) or '-'}) | test-style {s['style'][0]} | both {s['orig'][0] + s['style'][0]} (now 219) | affected {s['affected'][0]}", "PASSES" if s["orig"][0] >= 108 and s["orig"][0] + s["style"][0] >= 222 else "")
