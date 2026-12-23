"""What kind of difference is there between the winning answer and the best answer the vote rejected, and which kinds does the vote get wrong on validation? Written with Claude."""
import csv, json, re, sys
from collections import Counter, defaultdict
import try73 as T, style79 as S
V = json.load(open("../v77/pool_val.json")); P = json.load(open("../v77/pool_test.json"))
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}
def flat(v):
    if isinstance(v, (list, dict)):
        for x in (v.values() if isinstance(v, dict) else v): yield from flat(x)
    else: yield v
num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
srt = lambda v: sorted((srt(x) if isinstance(x, list) else x for x in v), key=lambda x: json.dumps(x, sort_keys=True)) if isinstance(v, list) else v
def kind(a, b):
    if sum(x == y for x, y in zip(a, b)) and any((x is None) != (y is None) or x in (-1, [], "", 0, False) and x != y and type(x) != type(y) for x, y in zip(a, b)): return "special value"
    if [srt(x) for x in a] == [srt(x) for x in b]: return "order"
    A, B = list(flat(a)), list(flat(b))
    if A == B: return "nesting"
    if all(isinstance(x, bool) for x in A) != all(isinstance(x, bool) for x in B): return "bool or not"
    if len(A) == len(B):
        if all(isinstance(x, str) and isinstance(y, str) for x, y in zip(A, B)): return "text: case/space" if [re.sub(r"\W", "", x).lower() for x in A] == [re.sub(r"\W", "", x).lower() for x in B] else "text"
        if all(num(x) and num(y) for x, y in zip(A, B)):
            r = [x / y for x, y in zip(A, B) if y and x]
            if r and max(r) - min(r) < 1e-6 * abs(r[0]) and abs(r[0] - 1) > 1e-12: return "pi value" if abs(r[0] - 1) < 2e-3 else f"scale"
            if all(abs(x - y) <= max(1, 0.005 * abs(x)) for x, y in zip(A, B)) and any(isinstance(z, float) and z != int(z) for z in A + B if abs(z) < 1e300): return "rounding"
            if len({x - y for x, y in zip(A, B)}) == 1: return "constant offset"
    return "other"
tab = defaultdict(Counter); show = defaultdict(list)
def runner(e, w):
    _, c = T.base76(e); W = T.K(json.loads(w)); tot = sum(c.values())
    R = sorted(((x / tot, k) for k, x in c.items() if T.K(json.loads(k)) != W), reverse=True)
    return R[0] if R else (0, None)
for t, e in V.items():
    if not e.get("ref"): continue
    w, _ = T.base76(e); s, k = runner(e, w)
    if k is None or s < 0.1: continue
    kd = kind(json.loads(w), json.loads(k)); r = T.K(e["ref"]) if not isinstance(e["ref"], str) else T.K(json.loads(e["ref"]))
    res = "winner right" if T.K(json.loads(w)) == r else "runner-up right" if T.K(json.loads(k)) == r else "both wrong"
    tab[kd][res] += 1
for t in F:
    k0 = next((k for k in P if k.split("/")[-1] == t.split("/")[-1]), None)
    s, k = runner(P[k0], json.dumps(F[t]))
    if k is None or s < 0.1: continue
    kd = kind(F[t], json.loads(k)); tab[kd]["test tasks"] += 1; show[kd].append((round(s, 2), t.split("/")[-1], S.D(S.test[t])[17:115].replace("\n", " "), json.dumps(F[t])[:75], k[:75]))
for k, c in sorted(tab.items(), key=lambda x: -x[1]["test tasks"]): print(f"{k:18s}", dict(c))
for k in sys.argv[1:]:
    print("==", k); [print("  ", *x, sep=" | ") for x in sorted(show[k], reverse=True)]
