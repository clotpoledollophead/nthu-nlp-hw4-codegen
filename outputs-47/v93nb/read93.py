"""Blind reading of the results that only the programs with neutral names give (step 8c, E361), before any answer of the judge exists: description, header and up to three calls with version 92's answer and the new result in random order as 1 and 2.
Used to compare whole versions, never to change a single answer. Usage: read93.py show TAG_OLD TAG_NEW PREFIX [FROM TO] | score TAG_NEW "KINDS" PREFIX VERDICTS.json. Written with Claude."""
import json, os, random, sys; from pathlib import Path
O = Path(__file__).resolve().parents[1]; A = sys.argv[1:]; CC = lambda tag: json.load(open(O / f"v89nb/cache/comp_test{tag}.json"))
import csv; csv.field_size_limit(10**9); V92 = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(O / "submission-v92.csv", encoding="utf-8-sig"))}
num = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else [num(x) for x in v] if isinstance(v, list) else {k: num(x) for k, x in v.items()} if isinstance(v, dict) else v
K = lambda o: json.dumps(num(o), sort_keys=True); same = lambda v: int(v) if isinstance(v, float) and v.is_integer() and abs(v) < 1e15 else [same(x) for x in v] if isinstance(v, list) else {k: same(x) for k, x in v.items()} if isinstance(v, dict) else v
if A[0] == "show":
    old, new = CC(A[1]), CC(A[2]); known = {(k.split("|")[0], K(json.loads(c["new"]))) for k, c in old.items()}; P = sorted(((k.split("|")[0], c) for k, c in new.items() if (k.split("|")[0], K(json.loads(c["new"]))) not in known), key=lambda x: (int(x[0][5:]), x[1]["new"]))
    rows = {r["task_id"]: r for r in map(json.loads, open(O.parent / "data/test.jsonl", encoding="utf-8-sig"))}; key, n = {}, {}; a, b = (int(x) for x in A[4:6]) if len(A) > 5 else (0, len(P))
    for j, (t, c) in enumerate(P):
        n[t] = n.get(t, -1) + 1; i_ = f"{t[5:]}.{n[t]}"; first = "old" if random.Random(f"93{t}{n[t]}").random() < .5 else "new"; key[i_] = [first, c["new"]]
        if not a <= j < b: continue
        o, x = V92[t], json.loads(c["new"]); r = rows[t]; inp = json.loads(r["inputs"]) if isinstance(r["inputs"], str) else r["inputs"]; p, q = (o, x) if first == "old" else (x, o); d = [i for i in range(len(o)) if K([o[i]]) != K([x[i]])]
        print(f"##### {i_}: {r['prompt'].strip().replace(chr(10) + chr(10) + 'Implement this Python function:' + chr(10), '  ||  ')}")
        for i in d[:3]: print("    ", str(inp[i]).strip()[:260], "\n        1:", json.dumps(same(p[i]))[:200], "\n        2:", json.dumps(same(q[i]))[:200])
    json.dump(key, open(H := f"{A[3]}_key.json", "w")); print(len(P), "pairs; key in", H)
