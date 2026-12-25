"""E414, reading only: rivals of the precise test descriptions with more different results than the answer. Written with Claude."""
import csv, json, os
O7 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); csv.field_size_limit(10**9)
C = json.load(open(f"{O7}/v89nb/cache/comp_test_v100.json")); SUB = {list(r.values())[0]: json.loads(list(r.values())[1]) for r in csv.DictReader(open(f"{O7}/submission-v100.csv"))}
norm = lambda x: json.dumps(json.loads(json.dumps(x), parse_int=float), sort_keys=True); many = lambda v: len({norm(x) for x in v}); f = lambda x: "  -  " if x is None else f"{x:+.2f}"
rows = [json.loads(l) for l in open(f"{O7}/../data/test.jsonl")]; text = {r["task_id"]: r["prompt"].split("\n")[0] for r in rows}; mean = lambda v: sum(v) / len(v) if v else None
for k, c in C.items():
    t = k.split("|")[0]
    if c["own"]: continue
    new = json.loads(c["new"]); now = SUB[t]
    if many(new) > many(now): print(f"{t[5:]:4} J {f(mean([x for x in (c['with'], c['without']) if x is not None]))} P {f(c['plain'])} R {f(c['reverse'])} T {f(mean([x for v in c['think'].values() for x in v]))} | {text[t][:110]} | {json.dumps(new)[:70]} now {json.dumps(now)[:60]}")
