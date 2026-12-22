import json,csv
T={r["task_id"]:r for r in map(json.loads,open("../../data/test.jsonl"))}; V={x["task_id"]:x["outs"] for x in map(json.loads,open("../v66/voted.jsonl"))}
def has(v): return v is None or (isinstance(v,list) and any(has(x) for x in v)) or (isinstance(v,dict) and any(has(x) for x in v.values()))
n=0
for t,r in T.items():
    if has(V[t]):
        n+=1; d=r["prompt"].split("\n\nImplement")[0]
        if "none" not in d.lower(): print(t[5:],d[:200],"|",str(r["inputs"])[:200],"|",json.dumps(V[t])[:200])
print("answers containing null:",n)
