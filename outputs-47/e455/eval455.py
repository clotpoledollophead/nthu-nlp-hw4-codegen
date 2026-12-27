"""E455, scored by the rules in EXPERIMENTS.md (12-27 08:22): the new results of E451 and E452 after the second round. J > 0, T > 0 and J + T (weight 0.54) at least 3 : 1; P is ignored (with D > 0 as well if E453 passed: option "D"). Prints known tasks only; the test changes are written to changes455.json without being shown.
Also writes features455.json {"MODE\\tTASK\\tNEW RESULT": {"J", "P", "T", "old", "fresh"}} for E456. Usage: eval455.py [TAG_BEFORE TAG_AFTER] [D]. Generative AI usage: written with help from Claude."""
import io, contextlib, os, sys, json, math
H4 = os.path.dirname(os.path.abspath(__file__)); O4 = os.path.dirname(H4); args = sys.argv[1:]; sys.argv = ["x"]; useD = "D" in args; args = [a for a in args if a != "D"]; before, after = args if args else ("_m448", "_r455")
sys.path.insert(0, f"{O4}/night"); buf = io.StringIO()
with contextlib.redirect_stdout(buf): import eval445 as E
V, L, lo, SAME = E.V, E.L, E.lo, E.SAME; load = lambda m, tag: {k: c for k, c in json.load(open(f"{O4}/v89nb/cache/comp_{m}{tag}.json")).items() if (m != "short2" or k.split("|")[0] in E.KEEP1) and (m != "test" or c["own"])}
Dv = {tuple(k.split("|")[:2]) + ("|".join(k.split("|")[2:]),): v for k, v in json.load(open(f"{O4}/e453/d453.json")).items()} if useD else {}
F, OUT, WHICH = {}, {}, {}
for m in ("orig", "short2", "test"):
    try: A = load(m, after)
    except FileNotFoundError: print("missing:", m); continue
    old = {(k.split("|")[0], c["new"]) for tag in {"_m448", before} if os.path.exists(f"{O4}/v89nb/cache/comp_{m}{tag}.json") and tag != after for k, c in load(m, tag).items()}
    if before == "_v101" and m == "short2": old = {(k.split("|")[0], c["new"]) for k, c in load(m, "_ek").items()}
    for k, c in A.items():
        t = k.split("|")[0]
        if (t, c["new"]) in old or m != "test" and (m, t) not in E.TASKS: continue
        f = E.features(m, k, c); F[f"{m}\t{t}\t{c['new']}"] = {"J": f["J"], "P": f["P"], "T": f["T"], "old": c["old"], "fresh": True}; WHICH.setdefault(m, set()).add(t)
def ok(f, m, t, r):
    if f["J"] is None or f["T"] is None or min(f["J"], f["T"]) <= 0: return None
    if useD and not (sum(x for x in Dv.get((m, t, r), [0]) if x is not None) > 0): return None
    s = SAME * (lo(f["J"]) + lo(f["T"])) * 2 / (2 * SAME); return s if s >= math.log(3) - 1e-9 else None
best, found = {}, []
for i, f in F.items():
    m, t, r = i.split("\t"); s = ok(f, m, t, r)
    if m != "test" and V.K(json.loads(r)) == V.K(L[m][t]["ref"]): found.append((("" if m == "orig" else "p") + t[5:], {k: None if f[k] is None else round(f[k], 2) for k in "JPT"}))
    if s is not None and s > best.get((m, t), (-99,))[0]: best[m, t] = (s, r, f["old"])
print("new results compared:", {m: (len(v), sum(i.startswith(m + "\t") for i in F)) for m, v in WHICH.items()}, "(tasks, results) | asked slowly:", sum(f["T"] is not None for f in F.values()))
print("right results among them:", found or "none"); r = {"right": [], "wrong": [], "neither": []}
for (m, t), (s, n, o) in best.items():
    if m != "test": r[E.outcome(m, t, {"new": n, "old": o})].append(("" if m == "orig" else "p") + t[5:])
v = 0.31 * len(r["right"]) - len(r["wrong"]); print("known tasks:", {k: f"{len(x)} ({' '.join(x)})" for k, x in r.items()}, f"value {v:+.2f} ->", "PASSED" if len(r["right"]) >= 3 * len(r["wrong"]) and v > 0 else "failed")
if after != "_m448": json.dump(F, open(f"{H4}/features455.json", "w")); json.dump({t: [o, n] for (m, t), (s, n, o) in best.items() if m == "test"}, open(f"{H4}/changes455.json", "w")); print("test answers that would change (not shown before the rule passes):", sum(m == "test" for m, t in best))
