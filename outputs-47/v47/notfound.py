"""What do the train/dev reference programs return when nothing is found? (-1 / None / False / message). Written with Claude."""
import ast,json,csv
R=[r for f in("train","dev") for r in map(json.loads,open(f"../../data/{f}.jsonl"))]
def consts(code):
    o=set()
    for n in ast.walk(ast.parse(code)):
        if isinstance(n,ast.Return):
            v=n.value
            if v is None or (isinstance(v,ast.Constant) and v.value is None): o.add("None")
            elif isinstance(v,ast.UnaryOp) and isinstance(v.op,ast.USub) and isinstance(v.operand,ast.Constant) and v.operand.value==1: o.add("-1")
            elif isinstance(v,ast.Constant): o.add(repr(v.value))
    return o
for r in R:
    c=consts(r["code"])
    if c&{"None","-1"}: print("ref",r["task_id"],c,r["prompt"].split("\n\nImplement")[0][:140])
T={r["task_id"]:r for r in map(json.loads,open("../../data/test.jsonl"))}; V={x["task_id"]:x["outs"] for x in map(json.loads,open("../v66/voted.jsonl"))}
for t,r in T.items():
    d=r["prompt"].split("\n\nImplement")[0]
    if any(type(v) in(int,float) and v==-1 for v in V[t]) and "-1" not in d: print("test -1 not in description:",t,d[:170],"|",str(r["inputs"])[:170],"|",V[t])
print("test descriptions that name -1:",sum("-1" in r["prompt"].split("\n\nImplement")[0] for r in T.values()),"| that name None:",sum("None" in r["prompt"].split("\n\nImplement")[0] for r in T.values()))
