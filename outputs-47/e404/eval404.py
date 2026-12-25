"""E404, rules 1 to 3: the slower looks T and TP with up to four differing calls (comp files with tag _el, only the listed comparisons) in place of the ones with two calls (tag _ek). The 12 rules of E396 + E399 whose demand is "slower look and programs both favour the other result". Prints the best rule with two and with four calls, what changes, and the test answers that differ.
Usage: DROP=... eval404.py [TAG two calls] [TAG four calls]. Written with Claude."""
import os, sys, json, itertools
TAG2, TAG4 = (sys.argv[1:] + ["_ek", "_el"][len(sys.argv) - 1:])[:2]; H8 = os.path.dirname(os.path.abspath(__file__)); O8_ = os.path.dirname(H8); src8 = open(f"{O8_}/e396/eval3.py").read(); __file__ = f"{O8_}/e396/eval3.py"; ask8 = json.load(open(f"{H8}/ask404.json")); W8, S8 = {}, {}; import io, contextlib
def load(tag, join=None):
    """The comparisons as eval3.py reads them; with join: the slower looks of the listed comparisons come from the second tag."""
    global W8
    s = src8.split("def weigh(")[0]; g = {"__file__": __file__, "__name__": "x"}; sys.argv = ["x", tag]
    with contextlib.redirect_stdout(io.StringIO()) as b: exec(compile(s, "eval3", "exec"), g)
    if join is None: S8["text"] = b.getvalue()
    if join:
        for m in ("short2", "orig", "test"):
            f = f"{O8_}/v89nb/cache/comp_{m}{join}.json"
            if not os.path.exists(f): print(m, "not collected with four calls"); continue
            C = {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f)).items()}; n = miss = 0; want = {tuple(x) for x in ask8[m]}
            for t, rs in g["R9"][m].items():
                for r in rs:
                    if (t, r["new"]) not in want: continue
                    c = C.get((t, r["new"], r["old"]), {}); th = [x for v in c.get("think", {}).values() for x in v]
                    if not th or c.get("tp") is None: miss += 1; continue
                    r["was"] = (r["T"], r["TP"]); r["T"], r["TP"] = sum(th) / len(th), c["tp"]; n += 1
            print(f"{m}: {n} comparisons with four calls in the slower looks, {miss} of the list without an answer")
    return g
A8, B8 = load(TAG2), load(TAG2, TAG4); print(S8["text"].strip()[-400:]); lo, SAME, BE, mean9, math = A8["lo"], A8["SAME"], A8["BE"], A8["mean9"], A8["math"]
def weigh(r, kinds): n = len(kinds); return (lo(r["P"]) + SAME * sum(lo(r[x]) for x in kinds if x != "P")) * n / (1 + SAME * (n - 1))
def choose(rs, rule):
    kinds, limit = rule; best = None
    for r in rs:
        if any(r[x] is None for x in kinds) or r["P"] <= 0 or mean9([r[x] for x in kinds if x in ("T", "TP")]) <= 0: continue
        s = weigh(r, kinds)
        if s >= math.log(limit) and (best is None or s > best[0]): best = (s, r)
    return best and best[1]
RULES8 = [(k, l) for k in (("J", "P", "T"), ("J", "P", "TP"), ("J", "P", "T", "TP")) for l in (3, 6, 10, 20)]; tasks8 = [("short2", t) for t in A8["R9"]["short2"] if t in A8["KEPT9"] and t not in A8["DROP9"]] + [("orig", t) for t in A8["R9"]["orig"] if t not in BE]
val = lambda r: 0 if r is None or r["y"] == "neither" else 1 if r["y"] == "right" else -1; nm = lambda u: u[1][5:] + ("" if u[0] == "short2" else "o")
def look(g, rule): v = {u: val(choose(g["R9"][u[0]][u[1]], rule)) for u in tasks8}; og = [val(choose(rs, rule)) for rs in g["R9"]["orig"].values()]; return sum(.31 if q > 0 else -1 if q < 0 else 0 for q in v.values()), sum(q < 0 for q in v.values()), 104 + sum(q > 0 for q in og) - sum(q < 0 for q in og), v
BEST = {}
for name, g in (("two calls", A8), ("four calls", B8)):
    X = {r: look(g, r) for r in RULES8}; b = min(RULES8, key=lambda r: (-round(X[r][0], 6), len(r[0]), -r[1])); BEST[name] = (b, X[b]); print(f"{name}:"); [print(f"   {' '.join(r[0]):9} {r[1]:2}:1 score {X[r][0]:+.2f} wrong {X[r][1]} labelled {X[r][2]} of 128 test changes {sum(choose(rs, r) is not None for rs in g['R9']['test'].values())}") for r in RULES8]
(ra, a), (rb, b) = BEST["two calls"], BEST["four calls"]; print("best with two calls:", ra, f"{a[0]:+.2f}", "| with four calls:", rb, f"{b[0]:+.2f}")
print("right only with four calls:", " ".join(nm(u) for u in tasks8 if b[3][u] > 0 >= a[3][u]) or "-", "| only with two:", " ".join(nm(u) for u in tasks8 if a[3][u] > 0 >= b[3][u]) or "-", "| wrong with four:", " ".join(nm(u) for u in tasks8 if b[3][u] < 0) or "-", "| wrong with two:", " ".join(nm(u) for u in tasks8 if a[3][u] < 0) or "-")
print("rule 1:", "passed" if b[0] >= a[0] + .3 - 1e-9 and b[1] <= a[1] else "not passed", "| rule 2:", "passed" if b[2] >= a[2] else "not passed")
for t in sorted(A8["R9"]["test"], key=lambda t: int(t[5:])):
    x, y = choose(A8["R9"]["test"][t], ra), choose(B8["R9"]["test"][t], rb)
    if (x and x["new"]) != (y and y["new"]): print("test answer differs:", t[5:], "| two calls:", x and x["new"][:90], "| four calls:", y and y["new"][:90], "| present:", A8["R9"]["test"][t][0]["old"][:90])
d = [(u, r) for u in tasks8 for r in B8["R9"][u[0]][u[1]] if "was" in r]; f = lambda v: " ".join(f"{x:+.2f}" for x in v)
for y in ("right", "wrong"):
    z = [r for _, r in d if r["y"] == y]
    if z: print(f"{y:5} results of the list ({len(z)}): T {mean9([r['was'][0] for r in z if r['was'][0] is not None]):+.2f} -> {mean9([r['T'] for r in z]):+.2f}, TP {mean9([r['was'][1] for r in z if r['was'][1] is not None]):+.2f} -> {mean9([r['TP'] for r in z]):+.2f}")
