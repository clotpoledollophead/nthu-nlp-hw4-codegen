"""Second look on the labelled tasks: which answers change, and natural ways of adding the new programs to the vote. The base vote (V85's rules) is kept exactly; the new programs join it. Exploratory:
these variants were looked at after the rule's setting had failed. Written with Claude."""
import sys
sys.path.insert(0, "../e213"); sys.path.insert(0, "../e216"); from common216 import *
import schemes213 as V
from collections import Counter
E = Path(__file__).resolve().parent; C = json.load(open(E / "outs87.json")); N = {"L": {}, "K": {}}
for k, o in C.items():
    path, kind, t = k.split("|")
    if "lab_ES_" in path: N["L"].setdefault(t, {})["q35" if "q35" in path else "q3"] = o
for m in ("q35", "q3"):
    for k, o in json.load(open(O / f"e216/outs216_{m}.json")).items():
        kind, t = k.split("|")
        if kind == "ES": N["K"].setdefault(t, {})[m] = o
R = {"L": {t: V.K(v) for t, v in V.ref.items()}, "K": {t: V.K(V.V85[t]) for t in KNOWN}}; M = {"L": V.VAL, "K": {t: V.TEST[t] for t in KNOWN}}
def vote(m, new, w3=10, w35=10, gate35=False, first=True, agree=True, drop_plain=False, drop35=False):
    """V85's vote with the new programs added. gate35: Qwen3.5-9B's new programs count only for number answers of the leading form, as in step 4."""
    outs = [(o, 1) for o in m["c7"]] + ([] if drop_plain else [(o, 10) for o in m["q3"]]) + [(o, w3) for o in new.get("q3", [])]
    def lead(L):
        c, f = Counter(), {}
        for i, (o, w) in enumerate(L):
            if o and w: k = V.K(o); c[k] += w; f.setdefault(k, i)
        keep = [k for k in c if not V.none(json.loads(k))] or list(c); return max(keep, key=lambda k: (c[k], -f[k])) if keep else None
    l = lead(outs); form = [V.struct(v) for v in json.loads(l)] if l else [None]
    ok = lambda o: bool(o) and None not in form and [V.struct(v) for v in o] == form
    if not drop35: outs += [(o if ok(o) else [], 10) for o in m["q35"]]
    outs += [(o if (not gate35 or ok(o)) else [], w35) for o in new.get("q35", [])]; a = lead(outs)
    if agree:
        c = Counter(V.K(o) for o in m["q3first"] + m["q35"] if o and not V.none(o))
        if c and c.most_common(1)[0][1] >= 7: a = c.most_common(1)[0][0]
    return a
base = {p: {t: V.K(V.answer(M[p][t])) for t in M[p]} for p in M}
def show(name, **kw):
    r = {}
    for p in ("L", "K"):
        a = {t: vote(M[p][t], N[p].get(t, {}), **kw) if t in N[p] else base[p][t] for t in M[p]}; good = sum(a[t] == R[p][t] for t in a); b = [t[5:] for t in a if a[t] == R[p][t] != base[p][t]]; w = [t[5:] for t in a if base[p][t] == R[p][t] != a[t]]; r[p] = f"{good} (+{' '.join(b) or '-'} | -{' '.join(w) or '-'})"
    print(f"{name:52s} labelled {r['L']}   affected {r['K']}")
show("tested setting: 7B, repaired Qwen3-8B, both new", drop35=True, agree=False)
show("all original votes kept, both new x10"); show("all original votes kept, both new x5", w3=5, w35=5); show("  only Qwen3-8B's new x10", w35=0); show("  only Qwen3.5-9B's new x10", w3=0); show("  both, Qwen3.5-9B only for number answers", gate35=True)
show("Qwen3-8B's new instead of its plain ones, Qwen3.5-9B's new 0", drop_plain=True, w35=0); show("new instead of plain, both, Qwen3.5-9B gated", drop_plain=True, gate35=True, drop35=True); show("new instead of plain, both, not gated", drop_plain=True, drop35=True)
