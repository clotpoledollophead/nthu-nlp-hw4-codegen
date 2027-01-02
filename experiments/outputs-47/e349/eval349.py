"""E349: are the programs written "as the author most probably wrote it" better than the same model's programs of steps 1 and 4 on the labelled short descriptions? Share of right programs per task (all 85 disputed tasks, and without the tasks behind the rule
examples), new right results, and the separation of the witness (share behind the new result minus share behind the answer of step 6), alone and with the other evidence. Writes the witness into copies of version 92's comparisons (cache/comp_orig_h349.json,
fields author7 = 7B, author35 = Qwen3.5-9B, for the version named last). Usage: eval349.py NAME=FILE ...    NAME = 7b_a, 7b_b, q35_a, q35_b. Written with Claude."""
import json, os, sys
from collections import Counter, defaultdict
A349 = [a.split("=") for a in sys.argv[1:]]; A349 = [(n, os.path.abspath(f)) for n, f in A349]; HERE = os.path.dirname(os.path.abspath(__file__)); os.environ["TAG"] = "_n92"; sys.argv = ["x"]; sys.path.insert(0, f"{HERE}/../v89nb")
from score89 import *
O_ = f"{HERE}/.."; sys.path[:0] = [f"{O_}/e213", f"{O_}/e221"]; cwd = os.getcwd(); os.chdir(f"{O_}/e244"); from common213 import *; os.chdir(cwd)
OLD = json.load(open(f"{O_}/e340/programs_orig.json")); D = L["orig"]; ref = {t: V.K(x["ref"]) for t, x in D.items()}; now, _ = answers("orig", "J P R T U G".split()); cur = {t: V.K(now.get(t, x["answer"])) for t, x in D.items()}
known = defaultdict(set); [known[k.split("|")[0]].update((V.K(json.loads(c["new"])), V.K(json.loads(c["old"])))) for k, c in C["orig"].items()]
def run(it):
    t, x = it
    try: c = g["clean_code"](x, ROW[t]); o = g["collect_outputs"](ROW[t], c) if c else []; return V.K(o) if o and not V.none(o) else None
    except Exception: return None
def line(d): se = (sum((x - mean(d)) ** 2 for x in d) / (len(d) - 1) / len(d)) ** .5; return f"{mean(d):+.3f} (standard error {se:.3f})"
def sep(f, clean):
    a, b = [], []
    for k, c in C["orig"].items():
        t = k.split("|")[0]; x, y = V.K(json.loads(c["new"])) == ref[t], V.K(json.loads(c["old"])) == ref[t]; s = f(c)
        if s is None or (clean and t in BE) or x == y: continue
        (a if x else b).append(s)
    return f"{sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)):.3f}" if a and b else "-"
for name, file in A349:
    model = name.split("_")[0]; field = {"7b": "author7", "q35": "author35"}[model]; b4 = {"7b": ("c7",), "q35": ("q35",)}[model]  # the labelled tasks have 20 or 40 programs of the 7B
    P = {r["id"].split("|")[1]: r["texts"] for r in map(json.loads, open(file))}; items = [(t, x) for t, X in P.items() for x in X]; out = list(g["sandbox_pool"].map(run, items)); R = defaultdict(Counter)
    for (t, _), o in zip(items, out): R[t][o] += 1
    S = {t: {k: n / len(P[t]) for k, n in c.items() if k} for t, c in R.items()}; B = {t: {V.K(json.loads(k)): sum(f.values()) / len(D[t][b4[0]]) for k, s in OLD[t]["results"].items() for n, f in s.items() if n == b4[0]} for t in P}
    T = list(P); clean = [t for t in T if t not in BE]; d = {t: S[t].get(ref[t], 0) - B[t].get(ref[t], 0) for t in T}
    print(f"== {name}: {len(items)} programs, {len(T)} tasks | right programs {mean([B[t].get(ref[t], 0) for t in T]):.3f} -> {mean([S[t].get(ref[t], 0) for t in T]):.3f}, difference {line(list(d.values()))}; without the rule tasks {mean([B[t].get(ref[t], 0) for t in clean]):.3f} -> {mean([S[t].get(ref[t], 0) for t in clean]):.3f}, {line([d[t] for t in clean])} | without a result {sum(o is None for o in out)}")
    lim = 0.1 if model == "7b" else 0.01; print("   version 92 wrong:", ", ".join(f"{t[5:]}{'*' if t in BE else ''}: {B[t].get(ref[t], 0):.2f} -> {S[t].get(ref[t], 0):.2f}{' NEW' if S[t].get(ref[t], 0) >= lim and ref[t] not in known[t] else ''}" for t in T if cur[t] != ref[t]))
    print("   new results:", sum(v >= lim and k not in known[t] for t in T for k, v in S[t].items()), "in", sum(any(v >= lim and k not in known[t] for k, v in S[t].items()) for t in T), "tasks, right ones", sum(S[t].get(ref[t], 0) >= lim and ref[t] not in known[t] for t in T))
    for k, c in C["orig"].items():
        if (s := S.get(k.split("|")[0])) is not None: c[field] = c[f"_{name}"] = round(s.get(V.K(json.loads(c["new"])), 0) - s.get(V.K(json.loads(c["old"])), 0), 4)
    f = lambda c: c.get(f"_{name}"); print(f"   separation alone: all {sep(f, False)}, without the rule tasks {sep(f, True)}")
print("separation of the present evidence, without the rule tasks:", {n: sep(f, True) for n, f in {"J": lambda c: signal(c, "J"), "P": lambda c: signal(c, "P"), "C": lambda c: signal(c, "C"), "7B step 1": lambda c: c["by"].get("c7"), "9B step 4": lambda c: c["by"].get("q35")}.items()})
json.dump(C["orig"], open(f"{O_}/v89nb/cache/comp_orig_h349.json", "w"))
