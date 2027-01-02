"""E257, step 2: second answers of the two reasoning models with the chosen rule cards (think_q3.jsonl, think_q35.jsonl) in the vote. Ways fixed before any result:
  A  = 7B x1 + repaired Qwen3-8B x10 + the new programs of both reasoning models x10 (way A of E221/E246);   A7 = the same with Coder-7B's programs with the cards instead of the old ones.
For information only: B = V87's whole vote plus the new programs; C = Qwen3-8B's new programs instead of its old ones; new = only programs with the cards.
Rule: exact wording: reading list 160 -> at least 164, worse <= better / 3, labelled style >= 114. Own wording: labelled orig >= 108, and the changed test answers read one by one: clearly better >= 3 x clearly worse.
Usage: eval257.py [A.jsonl for q3] [B.jsonl for q35];   eval257.py direct  -> the programs written without thinking (N8C, N9C in outs257.json: 8 per model, weight 5 each). Written with Claude."""
import os, sys; H7 = os.path.dirname(os.path.abspath(__file__)); DIRECT = sys.argv[1:2] == ["direct"]; W7 = 5 if DIRECT else 10; sys.argv = sys.argv[:1] if DIRECT else sys.argv; F7 = {"q3": sys.argv[1] if len(sys.argv) > 1 else "think_q3.jsonl", "q35": sys.argv[2] if len(sys.argv) > 2 else "think_q35.jsonl"}; F7 = {m: os.path.join(H7, f) for m, f in F7.items()}; sys.argv = sys.argv[:1]
os.chdir(os.path.join(H7, "../e221")); sys.path[:0] = [os.getcwd(), "../e216"]; import eval221 as E1; from eval221 import *
sys.path.insert(0, "../e257"); from cards257 import C2
import re
BEHIND = {"MBPP/" + t for t in re.search(r'BEHIND = \{"MBPP/" \+ t for t in "([\d ]+)"', open(os.path.join(H7, "make257.py")).read())[1].split()}
store7 = os.path.join(H7, "think_outs257.json"); D7 = json.load(open(store7)) if os.path.exists(store7) else {}; jobs = []; cut7 = Counter()
for m, f in F7.items():
    for r in map(json.loads, open(f)) if os.path.exists(f) else ():
        k = f"{os.path.basename(f)}|{m}|{r['id']}"; cut7[m] += sum(r["cut"]); cut7[m + " all"] += len(r["cut"])
        if k not in D7: jobs.append((k, r["id"].split("|")[1], r["texts"]))
for (k, *_), o in zip(jobs, g["sandbox_pool"].map(lambda j: [g["collect_outputs"](ROW[j[1]], c) if (c := g["clean_code"](x, ROW[j[1]])) else [] for x in j[2]], jobs)): D7[k] = o
json.dump(D7, open(store7, "w")); E1.M["test"] = V.TEST; N7 = {w: {} for w in ("orig", "style", "test")}
for k, o in D7.items():
    f, m, w, t = k.split("|")
    if f == os.path.basename(F7[m]): N7[w].setdefault(t, {})[m] = o
if DIRECT:
    N7 = {w: {} for w in N7}
    for k, o in json.load(open(os.path.join(H7, "outs257.json"))).items():
        n, w, t, _ = k.split("|")
        if n in ("N8C", "N9C"): N7[w].setdefault(t, {})[{"N8C": "q3", "N9C": "q35"}[n]] = o
c7 = {w: {} for w in N7}
for k, o in (json.load(open(os.path.join(H7, "outs257.json"))) if os.path.exists(os.path.join(H7, "outs257.json")) else {}).items(): n, w, t, _ = k.split("|"); n == "C2" and c7[w].setdefault(t, []).extend(o)
def way(kind, w, t):
    m, new = E1.M[w][t], N7[w].get(t)
    if not new: return V.K(V.answer(m))
    if kind in "ABC" and not DIRECT: return vote(m, new, kind)
    if kind in "BC": return base[w][t]  # not defined for programs without thinking
    old = m["c7"] if kind == "A" else c7[w].get(t) or m["c7"]; q = [] if kind == "new" else [(o, 10) for o in m["q3"]]; return lead([(o, 1) for o in old] + q + [(o, W7) for x in new.values() for o in x])
VD = {**json.load(open(O / "e248/verdict248.json")), **json.load(open(O / "e248/verdict248b.json"))}; KEY = {**json.load(open(O / "e248/key248.json")), **json.load(open(O / "e248/key248b.json"))}; TB = json.load(open(O / "e214/tb.jsonl.options.json")); FIT = {t: {V.K(TB[t]["options"][KEY[t][j - 1]]) for j in VD[t[5:]]} for t in KEY}; FIT = {t: s for t, s in FIT.items() if s}
LM = json.load(open(O / "e247/split247lm.json")); rew = {t for t in LM["test"] if LM["test"][t] < LM["cut"]}; num7 = lambda L: " ".join(sorted((t[5:] for t in L), key=int)) or "-"; base = {w: {t: V.K(V.answer(E1.M[w][t])) for t in E1.M[w]} for w in N7}; OUT7 = {}
print("reasoning cut:", dict(cut7), "| tasks:", {w: len(x) for w, x in N7.items()})
for m, old in (("q3", "q3first"), ("q35", "q35")):
    for w in ("orig", "style", "test"):
        T = [t for t in N7[w] if m in N7[w][t] and (w != "test" or t in FIT)]; good = (lambda t, k: k in FIT[t]) if w == "test" else (lambda t, k: k == E1.R[w][t]); mj = lambda L: (lambda c: c.most_common(1)[0][0] if c else None)(Counter(V.K(o) for o in L if o and not V.none(o)))
        if T: a, b = {t for t in T if good(t, mj(E1.M[w][t][old]))}, {t for t in T if good(t, mj(N7[w][t][m]))}; print(f"{m} alone, {w}: {len(T)} disputed tasks, majority right {len(a)} -> {len(b)} (better {num7(b - a)} | worse {num7(a - b)}); right programs {sum(good(t, V.K(o)) for t in T for o in E1.M[w][t][old] if o)} of {4 * len(T)} -> {sum(good(t, V.K(o)) for t in T for o in N7[w][t][m] if o)} of {(8 if DIRECT else 4) * len(T)}")
for kind in ("A", "A7", "B", "C", "new"):
    line = []; ok = {}
    for w in ("orig", "style"):
        a = {t for t in E1.M[w] if way(kind, w, t) == E1.R[w][t]}; b = {t for t in E1.M[w] if base[w][t] == E1.R[w][t]}; ok[w] = len(a); line.append(f"{w} {len(b)} -> {len(a)} (+{num7(a - b)} | -{num7(b - a)}; without the example tasks {len(b - BEHIND)} -> {len(a - BEHIND)})")
    new = {t: way(kind, "test", t) for t in N7["test"]}; ch = {t: k for t, k in new.items() if k is not None and k != base["test"][t]}; r0 = {t for t in FIT if base["test"][t] in FIT[t]}; r1 = {t for t in FIT if (ch.get(t, base["test"][t]) if t in rew else base["test"][t]) in FIT[t]}; own = [t for t in ch if t not in rew]
    good1 = len(r1) >= len(r0) + 4 and 3 * len(r0 - r1) <= len(r1 - r0) and ok["style"] >= 114; print(f"== {kind}: " + " | ".join(line)); print(f"   exact wording: {sum(t in rew for t in ch)} changes, reading {len(r0)} -> {len(r1)}: better {num7(r1 - r0)} | worse {num7(r0 - r1)} | not on the list {num7(t for t in ch if t in rew and t not in FIT)}", "PASSES" if good1 and kind in ("A", "A7") else ""); print(f"   own wording: {len(own)} changes: {num7(own)}; like V85 on affected tasks: {sum(ch.get(t, base['test'][t]) == V.K(V.V85[t]) for t in KNOWN)} (V87 {sum(base['test'][t] == V.K(V.V85[t]) for t in KNOWN)})", "labelled part PASSES" if ok["orig"] >= 108 and kind in ("A", "A7") else ""); OUT7[kind] = {t: json.loads(k) for t, k in ch.items()}
json.dump(OUT7, open(os.path.join(H7, "changes257.json"), "w"))
