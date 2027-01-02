"""Version 101: blind reading of the answers that differ from version 100 (list from diff101.py): description, header and up to three calls with version 100's answer and the other one in random order as 1 and 2. The reading compares whole methods only; it never changes a single answer.
Usage: show101.py show UNION.json PREFIX [BASE.csv] | count PREFIX VERDICTS.json UNION.json. Written with Claude."""
import csv, json, random, sys
from pathlib import Path
O = Path(__file__).resolve().parents[1]; csv.field_size_limit(10**9); rd = lambda p: {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(p))}
num = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else [num(x) for x in v] if isinstance(v, list) else {k: num(x) for k, x in v.items()} if isinstance(v, dict) else v
K = lambda o: json.dumps(num(o), sort_keys=True); A = sys.argv
same = lambda v: int(v) if isinstance(v, float) and v.is_integer() and abs(v) < 1e15 else [same(x) for x in v] if isinstance(v, list) else {k: same(x) for k, x in v.items()} if isinstance(v, dict) else v  # both answers in the same number form, so that 5.0 / 5 does not show which one is new
if A[1] == "show":
    old = rd(O / (A[4] if len(A) > 4 else "submission-v100.csv")); U = json.load(open(A[2])); rows = {r["task_id"]: r for r in map(json.loads, open(O.parent / "data/test.jsonl", encoding="utf-8-sig"))}; key = {}
    for t in sorted(U, key=lambda t: int(t[5:])):
        r = rows[t]; inp = json.loads(r["inputs"]) if isinstance(r["inputs"], str) else r["inputs"]; print(f"##### {t[5:]}: {r['prompt'].strip().replace(chr(10) + chr(10) + 'Implement this Python function:' + chr(10), '  ||  ')}")
        for n, (new, _) in enumerate(U[t]):
            first = "old" if random.Random(f"100{t}{n}").random() < .5 else "new"; key[f"{t[5:]}.{n}"] = first; x, y = (old[t], new) if first == "old" else (new, old[t]); d = [i for i in range(len(x)) if K([x[i]]) != K([y[i]])]
            print(f"   pair {t[5:]}.{n}")
            for i in d[:3]: print("    ", str(inp[i]).strip()[:300], "\n        1:", json.dumps(same(x[i]))[:260], "\n        2:", json.dumps(same(y[i]))[:260])
    json.dump(key, open(A[3] + "_key.json", "w")); print(len(key), "pairs")
else:
    key, v, U = json.load(open(A[2] + "_key.json")), json.load(open(A[3])), json.load(open(A[4])); R = {}
    for k, first in key.items():
        t, n = k.split("."); x = v.get(k); how = "both wrong" if x == "both wrong" else "open" if x not in ("1", "2") else "worse" if (x == "1") == (first == "old") else "better"
        for rule in U["MBPP/" + t][int(n)][1]: R.setdefault(rule, {}).setdefault(how, []).append(t)
    for rule, D in R.items(): print(f"{rule:16}", " | ".join(f"{h}: {len(L)} ({' '.join(L)})" for h, L in sorted(D.items())))
