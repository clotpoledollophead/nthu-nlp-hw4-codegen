"""Rule idea: a true/false task whose answer is the same for every call is suspicious. How often do the 134 train/dev reference
programs do that, and which answers of V61 (validation, test) and V66 (test) do? Written with help from Claude (Anthropic)."""
import json, sys
from collections import Counter
from pathlib import Path
sys.path[:0]=[str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import common47 as C
g=C.g; L=lambda f:{x["task_id"]:x for x in map(json.loads,open(f))}
isb=lambda o: len(o)>=2 and all(isinstance(v,bool) for v in o); d=lambda r:r["prompt"].split("\n\nImplement")[0]
R={r["task_id"]:r for r in C.TASKS}
if C.VAL_MODE:
    rs=list(C.DEV); ref=dict(zip([r["task_id"] for r in rs],g["sandbox_pool"].map(lambda r:g["collect_outputs"](r,r["code"]),rs)))
    b={t:o for t,o in ref.items() if o and isb(o)}
    print("references:",len(ref),"| all true/false:",len(b),"| the same for every call:",[(t,len(o)) for t,o in b.items() if len(set(o))==1],"| calls per task",Counter(len(o) for o in b.values()))
    V=L("../val63/voted.jsonl"); print("V61 on validation, constant true/false:",[(t,V[t]["outs"],"ref",ref[t]) for t in V if V[t]["outs"] and isb(V[t]["outs"]) and len(set(V[t]["outs"]))==1])
else:
    P=json.load(open("../v66/pool_test.json")); V=L("../v66/voted.jsonl"); W=dict(c7=1,q3=10,q35=10)
    bt=[t for t in P if V[t]["outs"] and isb(V[t]["outs"])]; print("test true/false tasks:",len(bt))
    for t in bt:
        if len(set(V[t]["outs"]))==1:
            c=Counter()
            for n,o,bad in P[t]:
                if not bad and isb(o): c[json.dumps(o)]+=W.get(n,0)
            print(f"## {t} {d(R[t])[:220]}\n   {str(R[t]['inputs'])[:330]}\n   V66 {V[t]['outs']} | votes {c.most_common(5)}")
