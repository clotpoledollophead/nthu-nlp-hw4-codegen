"""E416, analysis without a graphics card: two calls of one task that differ in a single place (one argument, or one value inside an argument). A tester who
changes one place wants to show that the result changes. How often do the references of train/dev give different results there, how often do wrong results,
and which test answers give the same result? Usage: pairs416.py CSV. Written with Claude."""
import ast, collections, csv, json, os, sys
O7 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); csv.field_size_limit(10**9)
LAB = json.load(open(f"{O7}/v89nb/cache/lab89.json")); own = json.load(open(f"{O7}/v89nb/own89.json")); val = lambda v: json.loads(v) if isinstance(v, str) else v
SUB = {list(r.values())[0]: json.loads(list(r.values())[1]) for r in csv.DictReader(open(sys.argv[1]))}
row = {}
for f in ("train", "dev", "test"):
    for l in open(f"{O7}/../data/{f}.jsonl"): r = json.loads(l); row[r["task_id"]] = r
def calls(r):
    out = []
    if r.get("inputs"):
        for x in r["inputs"]:
            try: out.append(ast.literal_eval(x) if isinstance(x, str) else tuple(x))
            except Exception: out.append(None)
        return out
    for a in r["test_list"]:
        try: call = next(n for n in ast.walk(ast.parse(a.strip())) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == r["entry_point"]); out.append(tuple(ast.literal_eval(x) for x in call.args))
        except Exception: out.append(None)
    return out
def places(a, b):
    """Number of places in which two values differ; containers of different length or kind count as one place per missing item, at least one."""
    if type(a) is type(b) and isinstance(a, (list, tuple)):
        if len(a) == len(b): return sum(places(x, y) for x, y in zip(a, b))
        return 1 + abs(len(a) - len(b)) + sum(places(x, y) for x, y in zip(a, b))
    return int(repr(a) != repr(b))
def size(a): return sum(map(size, a)) if isinstance(a, (list, tuple)) else 1
n = lambda x: json.dumps(json.loads(json.dumps(x), parse_int=float), sort_keys=True)
def near(t):
    """Pairs of calls that differ in one place while at least two others stay the same (one argument of three, or one value of several)."""
    c = calls(row[t]); return [(i, j) for i in range(len(c)) for j in range(i + 1, len(c)) if c[i] and c[j] and places(c[i], c[j]) == 1 and size(c[i]) >= 3]
def count(answers):
    d = collections.Counter(); same = []
    for t, v in answers.items():
        for i, j in near(t):
            e = n(v[i]) == n(v[j]); d["same" if e else "different"] += 1
            if e: same.append((t, i, j))
    return d, same
ref = {t: val(x["ref"]) for t, x in LAB["orig"].items()}; d, same = count(ref); print("references:", dict(d), "in", sum(bool(near(t)) for t in ref), "tasks | the same result:", [(t[5:], i, j) for t, i, j in same])
for m in ("orig", "style"):
    C = json.load(open(f"{O7}/v89nb/cache/comp_{m}_v101.json")); w = collections.Counter()
    for k, c in C.items():
        t = k.split("|")[0]
        for v in (val(c["new"]), val(c["old"])):
            if n(v) != n(ref[t]):
                for i, j in near(t): w["same" if n(v[i]) == n(v[j]) else "different"] += 1
    print(f"wrong results of the programs ({m}):", dict(w))
d, same = count(SUB); print("test answers:", dict(d), "in", sum(bool(near(t)) for t in SUB), "tasks"); seen = set()
for t, i, j in same:
    if t in seen: continue
    seen.add(t); c = calls(row[t]); print(f"  {t[5:]:4} {'short  ' if own[t] else 'precise'} {row[t]['prompt'].split(chr(10))[0][:120]} | {repr(c[i])[:70]} ~ {repr(c[j])[:70]} -> {json.dumps(SUB[t][i])[:40]}")
