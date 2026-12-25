"""E415, reading only: properties that (almost) all references of the train/dev tasks have, and the test answers that break them. Finds suspicious answers,
changes nothing. Usage: invariants.py CSV. Written with Claude."""
import ast, collections, csv, json, os, re, sys
O7 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); csv.field_size_limit(10**9)
LAB = json.load(open(f"{O7}/v89nb/cache/lab89.json")); own = json.load(open(f"{O7}/v89nb/own89.json")); val = lambda v: json.loads(v) if isinstance(v, str) else v
SUB = {list(r.values())[0]: json.loads(list(r.values())[1]) for r in csv.DictReader(open(sys.argv[1]))}
row = {}
for f in ("train", "dev", "test"):
    for l in open(f"{O7}/../data/{f}.jsonl"): r = json.loads(l); row[r["task_id"]] = r
def calls(r):
    if r.get("inputs"):
        out = []
        for x in r["inputs"]:
            try: out.append(ast.literal_eval(x) if isinstance(x, str) else x)
            except Exception: out.append(None)
        return out
    out = []
    for a in r["test_list"]:
        try: call = next(n for n in ast.walk(ast.parse(a.strip())) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == r["entry_point"]); out.append(tuple(ast.literal_eval(x) for x in call.args))
        except Exception: out.append(None)
    return out
plain = lambda x: json.loads(json.dumps(x, default=lambda s: sorted(s, key=str) if isinstance(s, (set, frozenset)) else str(s)))
kind = lambda x: "none" if x is None else "bool" if isinstance(x, bool) else "number" if isinstance(x, (int, float)) else type(x).__name__
flat = lambda x: [z for y in x for z in flat(y)] if isinstance(x, list) else [z for y in x.values() for z in flat(y)] if isinstance(x, dict) else [x]
nums = lambda v: [z for z in flat(v) if isinstance(z, (int, float)) and not isinstance(z, bool)]; texts = lambda v: [z for z in flat(v) if isinstance(z, str)]
def broken(v, a):
    """The unusual properties of the results v of the calls a."""
    a = [plain(list(x)) if x is not None else None for x in a]; known = [x for x in a if x is not None]; out = []
    n = lambda x: json.dumps(x, sort_keys=True)
    if any(x is None for x in v): out.append("None as a result")
    if any(x is None for y in v if y is not None for x in flat(y)): out.append("None inside a result")
    if len({kind(x) for x in v}) > 1: out.append("different kinds over the calls")
    if len({n(x) for x in v}) == 1 and len(v) > 1: out.append("the same for every call")
    if any(x == -1 for x in v): out.append("-1 as a result")
    if any(isinstance(x, (list, dict, str)) and len(x) == 0 for x in v): out.append("empty result")
    if all(isinstance(x, (list, dict, str)) and len(x) == 0 for x in v): out.append("only empty results")
    if known and len(known) == len(v) and all(any(n(x) == n(y) for y in z) for x, z in zip(v, a)): out.append("every result is an argument")
    if known and len(known) == len(v) and sum(any(n(x) == n(y) for y in z) for x, z in zip(v, a)) * 2 >= len(v) and isinstance(v[0], (list, str, dict)): out.append("half of the results are arguments")
    if any(isinstance(x, list) and len({kind(y) for y in x}) > 1 for x in v): out.append("mixed kinds in a list")
    if any(x < 0 for x in nums(v)) and not any(x < 0 for x in nums(a)): out.append("negative result, no negative input")
    if any(isinstance(x, float) and x != round(x, 6) for x in nums(v)): out.append("more than six decimals")
    if any(abs(x) > 1e12 for x in nums(v)): out.append("huge number")
    if any(z != z.strip() for z in texts(v)) and not any(z != z.strip() for z in texts(a)): out.append("outer blanks in a text")
    if any(isinstance(x, list) and len(flat(x)) > 3 * max(1, len(flat(y))) + 3 for x, y in zip(v, a)): out.append("much longer than the input")
    if len(a) == len(v) and len({n(x) for x in v}) < len({n(x) for x in a if x is not None}) - 1 and not isinstance(v[0], bool): out.append("two or more repeated results")
    if any(isinstance(x, dict) and not x for x in v): out.append("empty dictionary")
    if any(isinstance(x, list) and len(x) == 1 for x in v) and all(isinstance(x, list) and len(x) <= 1 for x in v): out.append("lists with one item only")
    if any("[" in z or "(" in z for z in texts(v)) and not any("[" in z or "(" in z for z in texts(a)): out.append("brackets in a text")
    if all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v) and any(isinstance(x, float) and x == int(x) for x in v if abs(x) < 1e15) and False: out.append("")
    return out
ref = collections.Counter(); who = collections.defaultdict(list); m = 0
for t, x in LAB["orig"].items():
    m += 1
    for b in broken(val(x["ref"]), calls(row[t])): ref[b] += 1; who[b].append(t[5:])
now = collections.defaultdict(list)
for t, v in SUB.items():
    for b in broken(v, calls(row[t])): now[b].append((t[5:], own[t]))
print(f"{m} references, {len(SUB)} test answers (short {sum(own[t] for t in SUB)})")
for b in sorted(now, key=lambda b: ref[b]): print(f"{b:36} references {ref[b]:3} ({ref[b] / m:4.0%}) {' '.join(who[b])[:40]:40} | test short {sum(o for _, o in now[b]):3} precise {sum(not o for _, o in now[b]):3}: short {' '.join(t for t, o in now[b] if o)[:120]} | precise {' '.join(t for t, o in now[b] if not o)[:110]}")
