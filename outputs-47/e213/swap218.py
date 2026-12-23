"""E218 (user, 12-23: "what if we replace 8b with 9b, and add the best small coder in place"): votes of Coder-7B + Qwen3.5-9B (in every task) + a second coder, on saved answers to the ORIGINAL
descriptions. known = the 24 tasks V85 had reworded (V85's answer as proxy); rest = the other 576 test tasks, where V85's answers come from the current three-model vote. Written with Claude."""
import json, sys
from collections import Counter
import schemes213 as V
P = json.load(open("../v78/panel_test.json")); KN = ["MBPP/" + t for t in "106 143 651 709 951 490 906 374 26 104 534 391 857 411 387 243 652 218 899 838 907 128 241 452".split()]; REST = [t for t in V.TEST if t not in KN]
def outs(t, m):
    r = []
    for k in P.get(t, {}).get(m, []):
        try: o = json.loads(k) if k else []; V.K(o); r.append(o)
        except (ValueError, OverflowError): r.append([])  # unreadable or astronomically large numbers
    return r
def vote(groups):
    s, f = Counter(), {}
    for os_, w in groups:
        for o in os_:
            if o and not V.none(o): k = V.K(o); s[k] += w; f.setdefault(k, len(f))
    return max(s, key=lambda k: (s[k], -f[k])) if s else "[]"
good = {t: V.K(V.V85[t]) for t in V.TEST}; base = {t: V.K(V.answer(V.TEST[t])) for t in V.TEST}
if __name__ == "__main__":
    print("models:", Counter(m for t in P for m in P[t]).most_common(8)); print({m: Counter(len(P[t][m]) for t in P if m in P[t]).most_common(2) for m in next(iter(P.values()))})
    def show(name, w7, w8, w35, extra=None, wx=0):
        a = {t: vote([(V.TEST[t]["c7"], w7), (V.TEST[t]["q3"], w8), (V.TEST[t]["q35"], w35)] + ([(outs(t, extra), wx)] if extra else [])) for t in V.TEST}
        d = [t for t in REST if a[t] != good[t]]; print(f"{name:52s} known {sum(a[t] == good[t] for t in KN):2d}/24 | rest different from V85 {len(d):2d}: {' '.join(t[5:] for t in d) if len(d) < 26 else ''}"); return a
    show("7B 1, Qwen3-8B 10, Qwen3.5 10 (everywhere)", 1, 10, 10); show("7B 1, Qwen3.5 10", 1, 0, 10); show("7B 1, Qwen3.5 15", 1, 0, 15)
    for x in ("seed-8b", "seed-v21", "deepseek-6.7b", "granite-8b-code", "yi-coder-1.5b"):
        if x in next(iter(P.values())):
            n = max(len(P[t].get(x, [])) for t in P)
            for total in (40, 20): show(f"7B 1, Qwen3.5 10, {x} {total} votes in total", 1, 0, 10, x, total / n)
    show("7B 0.5, Qwen3.5 10, seed 20 in total", 0.5, 0, 10, "seed-8b", 0.5); show("7B 1, Qwen3.5 20, seed 40 in total", 1, 0, 20, "seed-8b", 1); show("seed 40 + Qwen3.5 10, no 7B", 0, 0, 10, "seed-8b", 1)
    for m, k in (("7B", "c7"), ("Qwen3-8B", "q3"), ("Qwen3.5-9B", "q35")): show(f"only {m}", *(1 if k == x else 0 for x in ("c7", "q3", "q35")))
    show("only seed-8b", 0, 0, 0, "seed-8b", 1)
