"""Idea V, part 2. Labelled tasks: how often is the models' majority wrong by exactly one small decision (= a mutated reference)?
Test tasks: which of V77's answers change under one small decision, and how many saved samples support the changed answer? Written with Claude."""
import json, sys
from collections import Counter
import try73 as T, style79 as S
exec("_c = T.canon" + open("panel79f.py").read().split("_c = T.canon")[1].split("V = json")[0]); K = lambda x: T.K(json.loads(x))
L = json.load(open("../v78/mut_lab.json")); P = json.load(open("../v78/panel_lab.json")); n = Counter(); sens = Counter(); hit = []
for t, e in L.items():
    if not e["base"] or t not in P: continue
    b = K(e["base"]); alt = {}
    for m, k in e["mut"].items():
        if k and K(k) != b: alt.setdefault(K(k), []).append(m)
    n["tasks"] += 1; n["answer depends on a small decision"] += bool(alt)
    for m in ("seed-8b", "coder-7b"):
        a = Counter(K(k) for k in P[t][m] if k).most_common(1)
        if a and a[0][0] != b: n[m + " wrong"] += 1; n[m + " wrong by one small decision"] += a[0][0] in alt
        if a and a[0][0] in alt: hit.append((t, m, alt[a[0][0]][:3], S.D(S.solved[t])[:110]))
print(dict(n)); [print("  ", *h) for h in hit]
Q = json.load(open("../v77/pool_test.json")); PT = json.load(open("../v78/panel_test.json")); M = json.load(open("../v78/mut_test.json"))
O = json.load(open("../v78/original79.json")); O = {t if str(t).startswith("MBPP") else f"MBPP/{t}" for t in O}; rows = []
for t, e in M.items():
    if not e["base"]: continue
    b = K(e["base"]); sup = Counter(K(k) for src in ("c7", "q3", "q35") for k, _, _ in Q[t].get(src, []) if k) + Counter(K(k) for v in PT.get(t, {}).values() for k in v if k); N = sum(sup.values()); alt = {}
    for m, k in e["mut"].items():
        if k and K(k) != b: alt.setdefault(K(k), []).append(m)
    for a, ms in alt.items():
        if sup[a] >= 2: rows.append((sup[a] / max(1, N), t, ms, a, sup[b] / max(1, N)))
rows.sort(reverse=True); show = [r for r in rows if r[1] in O]
print(f"\ntest: {sum(any(k and K(k) != K(e['base']) for k in e['mut'].values()) for e in M.values() if e['base'])} tasks depend on a small decision; with sample support: {len({r[1] for r in rows})}, originally worded {len({r[1] for r in show})}")
for s, t, ms, a, sb in show: print(f"{t[5:]:4} {s:.2f} vs V77 {sb:.2f} | {', '.join(sorted({m.split('#')[0] for m in ms}))[:60]:60} | {S.D(S.test[t])[:120]} | in {str(S.test[t]['inputs'])[:90]} | V77 {K(M[t]['base'])[:60]} | alt {a[:60]}")
