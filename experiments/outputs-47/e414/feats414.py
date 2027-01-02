"""E414, reading only: other properties of the results over all calls. For every comparison with one right side: on which side is the property larger?
Every task counts once (its comparisons share the weight). Written with Claude."""
import os; H8 = os.path.dirname(os.path.abspath(__file__)); __file__ = f"{H8}/auc414.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\"")[0], __file__, "exec"), globals())
import ast
DATA9 = {}
for f in ("train", "dev", "test"):
    for l in open(f"{O7}/../data/{f}.jsonl"): r = json.loads(l); DATA9[r["task_id"]] = r
def args9(row):
    if row.get("inputs"): return [ast.literal_eval(x) if isinstance(x, str) else x for x in row["inputs"]]
    out = []
    for a in row["test_list"]:
        try:
            node = ast.parse(a.strip()).body[0].test; call = next(n for n in ast.walk(node) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == row["entry_point"]); out.append(tuple(ast.literal_eval(x) for x in call.args))
        except Exception: out.append(None)
    return out
kind9 = lambda x: "none" if x is None else "bool" if isinstance(x, bool) else "number" if isinstance(x, (int, float)) else type(x).__name__
def flat(x): return [z for y in x for z in flat(y)] if isinstance(x, list) else [z for y in x.values() for z in flat(y)] if isinstance(x, dict) else [x]
def depth9(x): return 1 + max([depth9(y) for y in (x.values() if isinstance(x, dict) else x)], default=0) if isinstance(x, (list, dict)) else 0
def features(v, a):
    n = lambda x: norm9(json.loads(json.dumps(x, default=str)))
    same = sum(1 for x, y in zip(v, a) if y is not None and any(n(x) == n(list(z) if isinstance(z, (tuple, set)) else z) for z in y)) if a else 0
    size = sum(len(json.dumps(x)) for x in v); whole = [z for x in v for z in flat(x) if isinstance(z, (int, float)) and not isinstance(z, bool)]
    return {"kinds over the calls": len({kind9(x) for x in v}), "None results": sum(x is None for x in v), "result = an argument": same, "written length": size, "nesting": max(map(depth9, v)), "kinds of depth": len({depth9(x) for x in v}),
            "broken numbers": sum(z != int(z) for z in whole if abs(z) < 1e15), "-1 results": sum(1 for x in v if x == -1), "negative numbers": sum(z < 0 for z in whole), "different first calls": int(len({n(x) for x in v[:2]}) == 2), "changes with length": len({len(x) if isinstance(x, (list, str)) else 0 for x in v})}
tab = {m: collections.defaultdict(collections.Counter) for m in ("short2", "orig")}; who = collections.defaultdict(list)
for m in tab:
    n = collections.Counter(); X = []
    for t, k, y, J, P, T, tot in rows(m):
        if m == "short2" and (t not in KEPT9 or t in DROP9) or m == "orig" and t in BE or y == "neither": continue
        X.append((t, y, D[m][k])); n[t, y] += 1
    for t, y, c in X:
        new, old = json.loads(c["new"]), json.loads(c["old"]); a = args9(DATA9[t]); fn, fo = features(new, a), features(old, a)
        for name in fn:
            d = (fn[name] > fo[name]) - (fn[name] < fo[name]); tab[m][name][("right rival" if y == "right" else "wrong rival"), d] += 1 / n[t, y]
            if y == "right" and d: who[name].append(f"{t[5:]}{'+' if d > 0 else '-'}")
print(f"{'property':22} {'set':7} right rival has: more / same / less  | wrong rival has: more / same / less")
for name in tab["short2"]:
    for m in tab: c = tab[m][name]; print(f"{name if m == 'short2' else '':22} {m:7} " + " | ".join(" / ".join(f"{c[y, d]:5.1f}" for d in (1, 0, -1)) for y in ("right rival", "wrong rival")))
    print(" " * 30, " ".join(who[name])[:200])
