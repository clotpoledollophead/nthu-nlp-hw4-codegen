"""E356: share of right 7B programs with and without the explanation, per task (paired). Labelled tasks with precise sentences and the reading list (coverage only)."""
import json, os, sys
from collections import Counter, defaultdict
O_ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"; os.environ["TAG"] = "_n92"; sys.argv = ["x"]; sys.path.insert(0, f"{O_}/v89nb")
from score89 import *
sys.path[:0] = [f"{O_}/e213", f"{O_}/e221"]; cwd = os.getcwd(); os.chdir(f"{O_}/e244"); from common213 import *; os.chdir(cwd)
OLD = {m: json.load(open(f"{O_}/e340/programs_{m}.json")) for m in ("test", "style")}
def row(m, t): return ROW[t] if m == "test" else dict(ROW[t], prompt=L[m][t]["prompt"])
items = [(*r["id"].split("|"), x) for r in map(json.loads, open(f"{O_}/e356/out_7b.jsonl")) for x in r["texts"]]
items = [(m, t, x) for m, t, x in items if t in OLD[m]]
def run(it):
    m, t, x = it
    try: c = g["clean_code"](x, row(m, t)); o = g["collect_outputs"](row(m, t), c) if c else []; return V.K(o) if o and not V.none(o) else None
    except Exception: return None
N = defaultdict(Counter)
for (m, t, _), o in zip(items, g["sandbox_pool"].map(run, items)): N[m, t][o] += 1
json.dump({f"{m}|{t}": {k or "": n for k, n in c.items()} for (m, t), c in N.items()}, open(f"{O_}/e356/results356.json", "w"))
from statistics import mean, stdev
for m in ("style", "test"):
    good = (lambda t, r: r in OK[t]) if m == "test" else (lambda t, r: r == V.K(L[m][t]["ref"])); T = [t for t in OLD[m] if (m, t) in N and (m == "style" or t in READ)]
    D = []
    for t in T:
        c = Counter({V.K(json.loads(k)): sum(b["c7"].values()) for k, b in OLD[m][t]["results"].items() if "c7" in b}); a = sum(v for k, v in c.items() if good(t, k)) / 40
        b = sum(v for k, v in N[m, t].items() if k and good(t, k)) / sum(N[m, t].values()); D.append((b - a, a, b, t))
    d = [x[0] for x in D]; print(m, len(D), "tasks | share right without", round(mean(x[1] for x in D), 3), "with", round(mean(x[2] for x in D), 3), "| difference", round(mean(d), 3), "+-", round(stdev(d) / len(d) ** .5, 3), "| at least one right", sum(x[1] > 0 for x in D), "->", sum(x[2] > 0 for x in D))
    print("   most better:", [(t[5:], round(a, 2), round(b, 2)) for _, a, b, t in sorted(D, reverse=True)[:12]]); print("   most worse: ", [(t[5:], round(a, 2), round(b, 2)) for _, a, b, t in sorted(D)[:12]])
    print("   newly possible:", [t[5:] for _, a, b, t in D if b > 0 == a], "| lost:", [t[5:] for _, a, b, t in D if a > 0 == b])
