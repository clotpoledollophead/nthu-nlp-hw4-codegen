"""E416, reading only: do right results use every argument and every line of their program more often than wrong ones? Written with Claude."""
import collections, csv, json, os
H4 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H4); csv.field_size_limit(10**9); LAB = json.load(open(f"{O7}/v89nb/cache/lab89.json")); val = lambda v: json.loads(v) if isinstance(v, str) else v
norm = lambda v: [norm(x) for x in v] if isinstance(v, (list, tuple)) else {str(k): norm(x) for k, x in v.items()} if isinstance(v, dict) else float(v) if isinstance(v, int) and not isinstance(v, bool) else v
K = lambda v: json.dumps(norm(val(v)), sort_keys=True); KEPT = set(json.load(open(f"{O7}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}
idle = lambda e: [p for p, (tried, changed) in enumerate(e["effect"]) if tried >= 2 and not changed]
R = json.load(open(f"{H4}/effect_ref.json")); U = {t: [e["params"][p] if p < len(e["params"]) else p for p in idle(e)] for t, e in R.items() if e}
print("references:", len(R), "| with an argument that never matters:", sum(map(bool, U.values())), [(t[5:], *u) for t, u in U.items() if u]); print("references, share of lines reached:", collections.Counter(round(e["reached"] / max(1, e["lines"]), 1) for e in R.values() if e))
for m, tag in (("orig", "_v101"), ("short2", "_ek")):
    E = {tuple(k.split("\0", 1)): e for k, e in json.load(open(f"{H4}/effect_{m}.json")).items() if e}; a = {y: collections.Counter() for y in ("right rival", "wrong rival")}; b = {y: collections.Counter() for y in a}; who = []
    for k, c in json.load(open(f"{O7}/v89nb/cache/comp_{m}{tag}.json")).items():
        t = k.split("|")[0]
        if m == "short2" and t not in KEPT: continue
        ref = K(LAB[m][t]["ref"]); x, y = E.get((t, K(c["new"]))), E.get((t, K(c["old"]))); s = "right rival" if K(c["new"]) == ref else "wrong rival" if K(c["old"]) == ref else None
        if not s or not x or not y: continue
        d = len(idle(x)) - len(idle(y)); a[s][(d > 0) - (d < 0)] += 1; g = x["reached"] / max(1, x["lines"]) - y["reached"] / max(1, y["lines"]); b[s][(g > .01) - (g < -.01)] += 1
        if s == "right rival": who.append(f"{t[5:]}:{'+' if d < 0 else '-' if d > 0 else '='}{'+' if g > .01 else '-' if g < -.01 else '='}")
    print(m); [print(f"   {s}: more idle arguments {a[s][1]}, same {a[s][0]}, fewer {a[s][-1]} | more lines reached {b[s][1]}, same {b[s][0]}, fewer {b[s][-1]}") for s in a]; print("   right rivals (arguments, lines; + speaks for them):", " ".join(who))
