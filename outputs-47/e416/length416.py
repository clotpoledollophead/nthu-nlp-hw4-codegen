"""E416, reading only: calls in which an argument that looks like a length (n, size, length ...) is not the length of the list or text next to it.
Usage: length416.py CSV. Written with Claude."""
import ast, csv, json, os, re, sys
H4 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H4); csv.field_size_limit(10**9); own = json.load(open(f"{O7}/v89nb/own89.json")); SUB = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(sys.argv[1]))}
rows = [json.loads(l) for l in open(f"{O7}/../data/test.jsonl")]; names = re.compile(r"(?i)^(n|m|size|len\w*|length|arr_size|arr_len\w*|count|num|no|l|r|\w*_len|\w*_size|len_\w*|N|M|r_?n|c_?n)$"); shown = 0; equal = 0
for r in rows:
    head = r["prompt"].split("def ")[-1].split("\n")[0]; params = [p.split("=")[0].split(":")[0].strip() for p in head[head.index("(") + 1:head.rindex(")")].split(",")]
    try: calls = [ast.literal_eval(x) for x in r["inputs"]]
    except Exception: continue
    for p, name in enumerate(params):
        if not names.match(name): continue
        seqs = [q for q in range(len(params)) if all(len(c) > max(p, q) and isinstance(c[q], (list, tuple, str)) for c in calls)]
        if not seqs or not all(len(c) > p and isinstance(c[p], int) for c in calls): continue
        hit = [q for q in seqs if sum(len(c[q]) == c[p] for c in calls) * 2 > len(calls)]  # a length in most of the calls
        if not hit: continue
        off = [i for i, c in enumerate(calls) if all(len(c[q]) != c[p] for q in hit)]
        if not off: equal += 1; continue
        shown += 1; print(f"{r['task_id'][5:]:4} {'short  ' if own[r['task_id']] else 'precise'} {name} differs in call {[i + 1 for i in off]} | {r['prompt'].split(chr(10))[0][:170]} | {' ; '.join(r['inputs'])[:260]} -> {SUB[r['task_id']][:80]}")
print(shown, "tasks with a wrong length in a call,", equal, "tasks in which it always fits")
