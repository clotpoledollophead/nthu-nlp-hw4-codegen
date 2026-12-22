"""Do references return different types across a task's calls? Do our test answers, unasked? Written with Claude."""
import json,sys
from pathlib import Path
sys.path[:0]=[str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import common47 as C
g=C.g
def ty(v,d=0):
    if v is None: return "null"
    if isinstance(v,bool): return "bool"
    if isinstance(v,(int,float)): return "num"
    if isinstance(v,str): return "str"
    if isinstance(v,dict): return "dict"
    s=sorted({ty(x) for x in v}); return "list["+"|".join(s)+"]" if s else "list[]"
top=lambda o:{ty(v) for v in o}; mixed=lambda o:len({x for x in top(o)-{"list[]"}})>1
d=lambda r:r["prompt"].split("\n\nImplement")[0]
if C.VAL_MODE:
    rs=list(C.DEV); ref=list(g["sandbox_pool"].map(lambda r:g["collect_outputs"](r,r["code"]),rs))
    m=[(r["task_id"],sorted(top(o)),d(r)[:110],str(o)[:130]) for r,o in zip(rs,ref) if o and mixed(o)]
    print("references with mixed answer types:",len(m),"of",sum(bool(o) for o in ref)); [print("  ",x) for x in m]
else:
    V={x["task_id"]:x["outs"] for x in map(json.loads,open("../v66/voted.jsonl"))}; m=[r for r in C.TEST if V[r["task_id"]] and mixed(V[r["task_id"]])]
    print("test answers with mixed types:",len(m)); [print("  ",r["task_id"],d(r)[:180],"|",str(r["inputs"])[:130],"|",json.dumps(V[r["task_id"]])[:190]) for r in m]
