"""E394: results that are the same for every call. In the solved tasks (train, dev) the author's calls never all return the same value; how often does version 98 answer so, and what do comparisons between a constant and a varying result look like on every set? Written with Claude."""
import csv, json, os, sys; HC = os.path.dirname(os.path.abspath(__file__)); OC = os.path.dirname(HC); sys.argv = ["x"]; os.environ["TAG"] = "_v98"; sys.path.insert(0, f"{OC}/v89nb"); csv.field_size_limit(10 ** 9)
from score89 import *
const = lambda o: o is not None and len(o) > 1 and len({V.K([x]) for x in o}) == 1
L_ = json.load(open(f"{OC}/v89nb/cache/lab89.json")); rows_ = {r["task_id"]: r for f in ("test", "train", "dev") for r in map(json.loads, open(f"{OC}/../data/{f}.jsonl", encoding="utf-8-sig"))}
for m in L_:
    R = {t: x["ref"] for t, x in L_[m].items() if x.get("ref")}; print(m, "reference results:", len(R), "tasks, constant:", [t[5:] for t in R if const(R[t])], "| calls per task:", sorted({len(x) for x in R.values()}))
A = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{OC}/submission-v98.csv"))}; C98 = [t for t in A if const(A[t])]; print("version 98, constant answers:", len(C98), "of", len(A))
comp = {m: json.load(open(p)) for m in ("test", "orig", "style", "short2") for p in [f"{OC}/v89nb/cache/comp_{m}_v98.json", f"{OC}/v89nb/cache/comp_{m}_s8.json"] if os.path.exists(p)}
for t in C98:
    r = rows_[t]; riv = [c for k, c in comp["test"].items() if k.split("|")[0] == t]; print("  ", t[5:], r["prompt"].split("\n\nImplement")[0][:120], "|", len(A[t]), "x", json.dumps(A[t][0])[:40], "| rivals:", [json.dumps(json.loads(c["new"]))[:60] for c in riv][:4])
for m, D_ in comp.items():
    n = Counter() if "Counter" in globals() else __import__("collections").Counter(); names = {}
    for k, c in D_.items():
        a, b = json.loads(c["new"]), json.loads(c["old"]); t = k.split("|")[0]
        if const(a) == const(b): continue
        kind = "now constant, other varies" if const(b) else "now varies, other constant"; y = "?"
        if m != "test" and t in L_[m]: ref = V.K(L_[m][t]["ref"]); y = "other right" if V.K(a) == ref else "now right" if V.K(b) == ref else "both wrong"
        n[kind, y] += 1; names.setdefault((kind, y), set()).add(t[5:])
    print(m, {f"{k[0]}: {k[1]}": f"{v} ({' '.join(sorted(names[k], key=int)[:14])})" for k, v in n.items()})
