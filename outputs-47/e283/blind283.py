"""E283/E281: blind reading of the changed answers of the test tasks in the short wording. Prints description, header and up to three calls with both results as 1 and 2 in random order, without saying which one is version 87's; the
order goes to PREFIX_key.json. verdict file: {task: "1" | "2" | "=" (cannot be decided) | "both wrong"}. Usage: blind283.py show NEW.csv PREFIX [exact|own|all];   blind283.py count PREFIX VERDICTS.json. The reading compares whole
methods only; it never changes a single answer. Written with Claude."""
import csv, json, random, sys
from pathlib import Path
O = Path(__file__).resolve().parents[1]; csv.field_size_limit(10**9); rd = lambda p: {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(p))}
num = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else [num(x) for x in v] if isinstance(v, list) else {k: num(x) for k, x in v.items()} if isinstance(v, dict) else v
K = lambda o: json.dumps(num(o), sort_keys=True)
if sys.argv[1] == "show":
    a, b, own = rd(O / __import__("os").environ.get("BASECSV", "submission-v87.csv")), rd(sys.argv[2]), json.load(open(O / "v89nb/own89.json")); which = sys.argv[4] if len(sys.argv) > 4 else "own"; rows = {r["task_id"]: r for r in map(json.loads, open(O.parent / "data/test.jsonl", encoding="utf-8-sig"))}
    T = sorted((t for t in a if K(a[t]) != K(b[t]) and (which == "all" or own[t] == (which == "own"))), key=lambda t: int(t[5:])); key = {}
    for t in T:
        first = "old" if random.Random(f"283{t}{which}").random() < .5 else "new"; key[t] = first; x, y = (a[t], b[t]) if first == "old" else (b[t], a[t]); r = rows[t]; inp = json.loads(r["inputs"]) if isinstance(r["inputs"], str) else r["inputs"]
        print(f"##### {t[5:]}: {r['prompt'].strip().replace(chr(10) + chr(10) + 'Implement this Python function:' + chr(10), '  ||  ')}"); d = [i for i in range(len(x)) if K([x[i]]) != K([y[i]])]
        for i in d[:3]: print("    ", str(inp[i]).strip()[:300], "\n        1:", json.dumps(x[i])[:260], "\n        2:", json.dumps(y[i])[:260])
    json.dump(key, open(sys.argv[3] + "_key.json", "w")); print(len(T), "tasks")
else:
    key, v = json.load(open(sys.argv[2] + "_key.json")), json.load(open(sys.argv[3])); c = {"new better": [], "V87 better": [], "cannot be decided": [], "both wrong": []}
    for t, first in key.items(): x = v.get(t[5:]); c["both wrong" if x == "both wrong" else "cannot be decided" if x not in ("1", "2") else "V87 better" if (x == "1") == (first == "old") else "new better"].append(t[5:])
    for n, L in c.items(): print(f"{n}: {len(L)} {' '.join(L)}")
