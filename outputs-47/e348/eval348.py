"""E348: are the programs written "from the author's sentence" better than the same model's programs of steps 1 and 4? Share of right programs per task on the labelled tasks in their exact wording (style, 59 tasks) and on the reading list (170 exact test
descriptions, only to compare whole methods); how many right results are new; witness A = share of these programs behind the new result minus the share behind the answer of step 6. The results of the old programs come from e340/programs_MODE.json (same tasks, same sandbox).
Writes the witness into copies of version 92's comparison files (cache/comp_MODE_a348.json, fields author7 and author35). Usage: eval348.py [7b] [q35]. Written with Claude."""
import json, os, sys
from collections import Counter, defaultdict
A348 = sys.argv[1:] or ["7b", "q35"]; HERE = os.path.dirname(os.path.abspath(__file__)); os.environ["TAG"] = "_n92"; sys.argv = ["x"]; sys.path.insert(0, f"{HERE}/../v89nb")
from score89 import *
O_ = f"{HERE}/.."; sys.path[:0] = [f"{O_}/e213", f"{O_}/e221"]; cwd = os.getcwd(); os.chdir(f"{O_}/e244"); from common213 import *; os.chdir(cwd)
D_ = os.environ.get("DIR348", HERE); OUT_ = os.environ.get("OUT348", "_a348"); FILES = {"7b": {"test": f"{D_}/out_test.7b.jsonl", "style": f"{D_}/out_lab.7b.jsonl"}, "q35": {"test": f"{D_}/out_test.0.jsonl", "style": f"{D_}/out_lab.0.jsonl"}}; BEFORE = {"7b": "c7", "q35": "q35"}
OLD = {m: json.load(open(f"{O_}/e340/programs_{m}.json")) for m in ("test", "style")}; rows = {"style": VAL, "test": ROW}; ok = {"style": lambda t, k: k == V.K(L["style"][t]["ref"]), "test": lambda t, k: k in OK[t]}
def run(it):
    m, t, x = it
    try: c = g["clean_code"](x, rows[m][t]); o = g["collect_outputs"](rows[m][t], c) if c else []; return V.K(o) if o and not V.none(o) else None
    except Exception: return None
now = {m: answers(m, "J P R T U G".split())[0] for m in ("test", "style")}; cur = {"test": lambda t: V.K(now["test"].get(t, old[t])), "style": lambda t: V.K(now["style"].get(t, L["style"][t]["answer"]))}
SH = {}
for name in A348:
    for m in ("style", "test"):
        if not os.path.exists(FILES[name][m]): continue
        P = {r["id"].split("|")[1]: r["texts"] for r in map(json.loads, open(FILES[name][m]))}; items = [(m, t, x) for t, X in P.items() for x in X]; out = list(g["sandbox_pool"].map(run, items)); R = defaultdict(Counter)
        for (_, t, _), o in zip(items, out): R[t][o] += 1
        SH[name, m] = {t: {k: n / len(P[t]) for k, n in c.items() if k} for t, c in R.items()}; T = [t for t in P if m == "style" or t in READ]
        def share(t, d): return sum(v for k, v in d.items() if ok[m](t, k))
        before = {}
        for t in T:
            c = {k: sum(f.values()) for k, s in OLD[m][t]["results"].items() for n, f in s.items() if n == BEFORE[name]}; before[t] = {V.K(json.loads(k)): v / (40 if name == "7b" else 4) for k, v in c.items()}
        a, b = [share(t, before[t]) for t in T], [share(t, SH[name, m][t]) for t in T]; d = [y - x for x, y in zip(a, b)]; se = (sum((x - mean(d)) ** 2 for x in d) / (len(d) - 1) / len(d)) ** .5
        def top(D, t): best = [k for k, v in D.items() if v == max(D.values())]; return mean([ok[m](t, k) for k in best]) or 0  # equally frequent results count in parts
        maj = [sum(top(X[t], t) for t in T if X[t]) for X in (before, SH[name, m])]
        print(f"== {name} {m}: {len(items)} programs, {len(T)} tasks | share of right programs {mean(a):.3f} -> {mean(b):.3f} (difference {mean(d):+.3f}, standard error {se:.3f}) | most frequent result right {maj[0]:.1f} -> {maj[1]:.1f} | without a result {sum(o is None for o in out)}")
        kn = {(k.split("|")[0], V.K(json.loads(c[f]))) for k, c in C[m].items() for f in ("old", "new")}; lim = 0.1 if name == "7b" else 0.01
        wrong = [t for t in T if not ok[m](t, cur[m](t))]; print("   version 92 wrong:", ", ".join(f"{t[5:]}: {share(t, before[t]):.2f} -> {share(t, SH[name, m][t]):.2f}{' NEW' if any(ok[m](t, k) and v >= lim and (t, k) not in kn for k, v in SH[name, m][t].items()) else ''}" for t in wrong))
        if m == "test":
            v85 = {t: V.K(V.V85[t]) for t in KN if t in P}; print("   affected tasks that version 92 misses:", ", ".join(f"{t[5:]}: {before.get(t, {}).get(k, 0):.2f} -> {SH[name, m][t].get(k, 0):.2f}{' NEW' if SH[name, m][t].get(k, 0) >= lim and (t, k) not in kn else ''}" for t, k in v85.items() if cur[m](t) != k))
        print("   new results:", sum(v >= lim and (t, k) not in kn for t in P for k, v in SH[name, m][t].items()), "in", sum(any(v >= lim and (t, k) not in kn for k, v in SH[name, m][t].items()) for t in P), "tasks")
def separation2(m, f):
    a, b = [], []
    for k, c in C[m].items():
        t = k.split("|")[0]
        if (m == "test" and (c["own"] or t not in READ)) or c.get(f) is None: continue
        x, y = ok[m](t, V.K(json.loads(c["new"]))), ok[m](t, V.K(json.loads(c["old"])))
        if x and not y: a.append(c[f])
        elif y and not x: b.append(c[f])
    return sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
for m in ("test", "style"):
    for name, f in (("7b", "author7"), ("q35", "author35")):
        if (name, m) not in SH: continue
        for k, c in C[m].items():
            if (d := SH[name, m].get(k.split("|")[0])) is not None: c[f] = round(d.get(V.K(json.loads(c["new"])), 0) - d.get(V.K(json.loads(c["old"])), 0), 4)
    json.dump(C[m], open(f"{O_}/v89nb/cache/comp_{m}{OUT_}.json", "w"))
[c.update({f"by_{n}": v for n, v in c["by"].items()}) for m in ("test", "style") for c in C[m].values() if "by" in c]
print("separation alone (reading list, style):", {f: [round(separation2(m, f), 3) for m in ("test", "style")] for f in ("author7", "author35", "plain", "reverse", "votes") if any(f in c for c in C["test"].values())}, "| of the old programs:", {n: [round(separation2(m, "by_" + n), 3) for m in ("test", "style")] for n in ("c7", "q35")})
