"""Cheap CPU checks for new ideas: what is left to win in the pool, failed samples, constant answers, large numbers, file format. Written with Claude."""
import csv, json
from collections import Counter
import try73 as T, style79 as S
V = json.load(open("../v77/pool_val.json")); P = json.load(open("../v77/pool_test.json"))
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}
print("test rows", len(F), "| fields", list(next(iter(S.test.values()))), "| ids", next(iter(P)), next(iter(F)))
inp = {t: S.test[t]["inputs"] for t in F}
print("== format: wrong number of answers", [t for t in F if len(F[t]) != len(inp[t])], "| contains null", [(t[5:], json.dumps(F[t])[:90]) for t in F if "null" in json.dumps(F[t])])
key = lambda t: next((k for k in P if k.split("/")[-1] == t[5:]), None)
print("== failed samples (share of empty outputs)")
for n, D in (("val", V), ("test", {t: P[key(t)] for t in F if key(t)})):
    for s in ("c7", "q3", "q35"):
        L = [sum(not k for k, *_ in e.get(s, [])) for e in D.values() if e.get(s)]
        print("  ", n, s, len(L), "tasks", sum(L), "failed samples; per task", sorted(Counter(L).items())[:8])
print("== validation errors of V77 and where the right answer is in the pool")
right = 0; Q = []
for t, e in V.items():
    if not e.get("ref"): continue
    R = [T.K(json.loads(r) if isinstance(r, str) else r) for r in ([e["ref"]] if isinstance(e["ref"], str) else [json.dumps(e["ref"])])]
    r = T.K(e["ref"]) if not isinstance(e["ref"], str) else T.K(json.loads(e["ref"]))
    w, c = T.base76(e); ok = w is not None and T.K(json.loads(w)) == r; right += ok
    if not ok: Q.append((t, {s: sum(bool(k) and T.K(json.loads(k)) == r for k, *_ in e.get(s, [])) for s in ("c7", "q3", "q35")}, sorted(c.values(), reverse=True)[:3], json.dumps(e["ref"])[:80], (w or "")[:80]))
print("right", right); [print("  ", *q) for q in Q]
const = lambda o, i: len(set(map(str, i))) >= 3 and len({json.dumps(x) for x in o}) == 1
cr = sum(const(e["ref"], range(len(e["ref"]))) for e in V.values() if e.get("ref")); print("== constant references on validation:", cr)
C = [t for t in F if const(F[t], inp[t])]; print("== constant answers in V80:", len(C))
for t in C: print("  ", t[5:], S.D(S.test[t])[17:170].replace("\n", " "), "|", json.dumps(F[t])[:60], "|", str(inp[t][:3])[:150])
def nums(v):
    if isinstance(v, bool): return
    if isinstance(v, (int, float)): yield v
    elif isinstance(v, list):
        for x in v: yield from nums(x)
print("== integers above 2**53 or floats that hide an integer division:")
for t in F:
    b = [v for v in nums(F[t]) if (isinstance(v, int) and abs(v) > 2**53) or (isinstance(v, float) and abs(v) > 1e9)]
    if b: print("  ", t[5:], S.D(S.test[t])[17:140].replace("\n", " "), "|", str(b)[:120])
