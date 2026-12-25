"""E414: what "the results differ more between the calls" adds to the comparison (J, four calls) and the plain completions (P) for short descriptions.
The log-odds of the new signal are counted on the other tasks only (each task is left out in turn). Written with Claude."""
import collections, json, math, os, sys
import numpy as np
H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7)
__file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\"")[0], __file__, "exec"), globals())
KEPT9 = set(json.load(open(f"{O7}/e308/kept308_form.json"))); DROP9 = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}
load9 = lambda m, tag: {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f"{O7}/v89nb/cache/comp_{m}{tag}.json")).items()}
norm9 = lambda x: json.dumps(json.loads(json.dumps(x), parse_int=float), sort_keys=True)
many9 = lambda text: len({norm9(x) for x in json.loads(text)})
def variety(c):
    a, b = many9(c["new"]), many9(c["old"]); return (a > b) - (a < b)
R9 = []
for m in ("short2", "orig"):
    C4 = load9(m, "_c4")
    for t, k, y, J, P, T, tot in rows(m):
        if m == "short2" and (t not in KEPT9 or t in DROP9) or m == "orig" and t in BE or y == "neither": continue
        c = D[m][k]; R9.append({"set": m, "task": f"{m}|{t}", "y": y == "right", "J": signal(C4[(t, c["new"], c["old"])], "J"), "P": P, "T": T, "V": variety(c), "C": signal(c, "C")})
def odds9(data, smooth=1.0):
    """log-odds of the three values of the new signal, every task with the same weight in its class."""
    n = {True: collections.Counter(), False: collections.Counter()}; size = collections.Counter((r["task"], r["y"]) for r in data)
    for r in data: n[r["y"]][r["V"]] += 1 / size[r["task"], r["y"]]
    s = {y: sum(n[y].values()) for y in n}; return {v: math.log((n[True][v] + smooth / 3) / (s[True] + smooth)) - math.log((n[False][v] + smooth / 3) / (s[False] + smooth)) for v in (-1, 0, 1)}
def auc9(pairs):
    p, q = np.array([s for y, s in pairs if y]), np.array([s for y, s in pairs if not y]); d = p[:, None] - q[None]; return ((d > 1e-9) + .5 * (abs(d) <= 1e-9)).mean()
if __name__ == "__main__":
    print({m: (sum(r["y"] for r in R9 if r["set"] == m), sum(not r["y"] for r in R9 if r["set"] == m)) for m in ("short2", "orig")})
    print("log-odds of fewer / same / more different results:", {k: round(v, 2) for k, v in odds9(R9).items()}, "| practice only", {k: round(v, 2) for k, v in odds9([r for r in R9 if r["set"] == "short2"]).items()}, "| labelled only", {k: round(v, 2) for k, v in odds9([r for r in R9 if r["set"] == "orig"]).items()})
    out = {r9: odds9([r for r in R9 if r["task"] != r9]) for r9 in {r["task"] for r in R9}}
    for r in R9: r["v"] = out[r["task"]][r["V"]]
    base = lambda r: total2(r["J"], r["P"])
    for name, f in (("J", lambda r: lo(r["J"])), ("P", lambda r: lo(r["P"])), ("V alone", lambda r: r["v"]), ("J + P", base), ("J + P + V", lambda r: base(r) + r["v"]), ("J + P + V/2", lambda r: base(r) + r["v"] / 2), ("J + V", lambda r: lo(r["J"]) * SAME + r["v"]), ("P + V", lambda r: lo(r["P"]) + r["v"])):
        print(f"{name:12}", " | ".join(f"{m if isinstance(m, str) else 'both'} {auc9([(r['y'], f(r)) for r in R9 if r['J'] is not None and (r['set'] in m)]):.3f}" for m in ("short2", "orig", ("short2", "orig"))))
    print("right rivals (set, task, J, P, T, V, J+P, +V):")
    for r in sorted((r for r in R9 if r["y"]), key=lambda r: -base(r) - r["v"]): print(f"   {r['task']:16} J {r['J']:+.2f} P {r['P']:+.2f} T {r['T'] if r['T'] is None else round(r['T'], 2)} V {r['V']:+d} | {base(r):+.2f} {base(r) + r['v']:+.2f}")
    print("wrong rivals with the highest sums:")
    for r in sorted((r for r in R9 if not r["y"]), key=lambda r: -base(r) - r["v"])[:22]: print(f"   {r['task']:16} J {r['J']:+.2f} P {r['P']:+.2f} T {r['T'] if r['T'] is None else round(r['T'], 2)} V {r['V']:+d} | {base(r):+.2f} {base(r) + r['v']:+.2f}")
