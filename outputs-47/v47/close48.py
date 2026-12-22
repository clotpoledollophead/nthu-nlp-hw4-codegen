"""Close-vote audit (V45 method on V48): re-run V48's step-6 vote and dump the test tasks whose runner-up group has
>= 0.5 of the winner's votes (description, inputs, both outputs, votes) for reading by description."""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
from common47 import g, TEST, has_program
import spec_check as _sc, rules45 as _r45
D = Path(sys.argv[1]); out = open(sys.argv[2], "w")
JS = open(sys.argv[3], "w") if len(sys.argv) > 3 else None  # V55: both programs per close task
L = lambda n: {x["task_id"]: x["samples"] for x in map(json.loads, open(D / n))}
S1, S2A, S2B = L("s1.jsonl"), L("s2_2026.jsonl"), L("s2_2027.jsonl")
Q4 = {x["id"]: x["texts"] for x in map(json.loads, open(D / "q4_out.jsonl"))}
Q5 = {x["id"]: x["texts"][0] for x in map(json.loads, open(D / "q5_out.jsonl"))}
V = {x["task_id"]: x for x in map(json.loads, open(D / "voted.jsonl"))}
key = lambda o: json.dumps(o, sort_keys=True)
n = 0
for r in TEST:
    tid = r["task_id"]; desc = r["prompt"].split("\n\nImplement")[0]
    q = []
    for j, t in enumerate(Q4.get(tid, [])):
        c = g["clean_code"](t, r); ok, f = has_program(Q5[f"{tid}|{j}"], r) if f"{tid}|{j}" in Q5 else (False, "")
        q.append(f if ok else c)
    texts = S2A[tid] + S2B[tid] + S1[tid]
    codes, outs = g["run_candidates"](r, texts)
    codes = codes + q
    outs = outs + [g["collect_outputs"](r, c) if c else [] for c in q]
    ws = [1] * len(texts) + [10] * len(q)
    bad = [bool(o) and (bool(_r45.violations(desc, r["inputs"], o)) or bool(_sc.violations(desc, r["inputs"], o))) for o in outs]
    if any(bad) and any(o and not b for o, b in zip(outs, bad)):
        outs = [[] if b else o for o, b in zip(outs, bad)]
    c, first = Counter(), {}
    for i, (o, w) in enumerate(zip(outs, ws)):
        if o and not all(v is None for v in o): c[key(o)] += w; first.setdefault(key(o), i)
    top = c.most_common(2)
    if len(top) == 2 and top[1][1] >= 0.5 * top[0][1]:
        n += 1
        if JS: JS.write(json.dumps({"task_id": tid, "a_code": codes[first[top[0][0]]], "b_code": codes[first[top[1][0]]],
                                    "a_outs": json.loads(top[0][0]), "b_outs": json.loads(top[1][0]),
                                    "votes": [top[0][1], top[1][1]]}) + "\n")
        out.write(f"== {tid} votes {top[0][1]} vs {top[1][1]} (answer = {'A' if key(V[tid]['outs']) == top[0][0] else 'B'})\n"
                  f"  {desc}\n  in  {str(r['inputs'])[:300]}\n  A   {top[0][0][:300]}\n  B   {top[1][0][:300]}\n")
print(f"close tasks: {n}")
