"""E416, reading only: test answers whose program has an argument that never changes the result, and rivals of the task that use every argument. Usage: idle416.py. Written with Claude."""
import collections, csv, json, os
H4 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H4); csv.field_size_limit(10**9); val = lambda v: json.loads(v) if isinstance(v, str) else v
norm = lambda v: [norm(x) for x in v] if isinstance(v, (list, tuple)) else {str(k): norm(x) for k, x in v.items()} if isinstance(v, dict) else float(v) if isinstance(v, int) and not isinstance(v, bool) else v
K = lambda v: json.dumps(norm(val(v)), sort_keys=True); own = json.load(open(f"{O7}/v89nb/own89.json")); SUB = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(f"{O7}/submission-v101.csv"))}; row = {r["task_id"]: r for r in map(json.loads, open(f"{O7}/../data/test.jsonl"))}
E = {tuple(k.split("\0", 1)): e for k, e in json.load(open(f"{H4}/effect_test.json")).items() if e}; idle = lambda e: [e["params"][p] if p < len(e["params"]) else str(p) for p, (tried, changed) in enumerate(e["effect"]) if tried >= 2 and not changed]
C = collections.defaultdict(list)
for k, c in json.load(open(f"{O7}/v89nb/cache/comp_test_v101.json")).items(): C[k.split("|")[0]].append(c)
f = lambda x: "  -  " if x is None else f"{x:+.2f}"; got = [t for t in SUB if (t, K(SUB[t])) in E]; print(len(got), "answers with a program here (tasks whose programs disagree);", "undisputed tasks are not in this list:", len(SUB) - len(got))
for t in got:
    u = idle(E[t, K(SUB[t])])
    if not u: continue
    print(f"{t[5:]:4} {'short  ' if own[t] else 'precise'} never matters: {', '.join(u):18} | {row[t]['prompt'].split(chr(10))[0][:150]} | {row[t]['prompt'].split('def ')[-1].split(chr(10))[0][:60]} | {' ; '.join(row[t]['inputs'])[:110]} -> {SUB[t][:60]}")
    for c in C[t]:
        for v in ([c["new"]] if K(c["new"]) != K(SUB[t]) else []):
            e = E.get((t, K(v))); J = [x for x in (c["with"], c["without"]) if x is not None]
            if e and len(idle(e)) < len(u): print(f"        rival uses more: J {f(sum(J) / len(J) if J else None)} P {f(c['plain'])} T {f((lambda z: sum(z) / len(z) if z else None)([x for y in c['think'].values() for x in y]))} {v[:110]}")
