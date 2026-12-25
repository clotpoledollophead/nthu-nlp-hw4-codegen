"""E378, second part: which source writes the most right programs for which kind of problem (labelled tasks, own and precise wording)?"""
import json, os, sys
from collections import defaultdict
O47="/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"; sys.path.insert(0,f"{O47}/v89nb"); os.environ["TAG"]="_nmwtul"; sys.argv=["x"]
from score89 import *
def kind(o):
    v=json.loads(o); v=v if isinstance(v,list) else [v]; v=[x for x in v if x is not None] or [None]; x=v[0]
    return "yes/no" if isinstance(x,bool) else "number" if isinstance(x,(int,float)) else "text" if isinstance(x,str) else "list" if x is not None else "none"
S=defaultdict(lambda: defaultdict(list)); W=defaultdict(lambda:[0,0,0])
for m in ("orig","style"):
    P=json.load(open(f"{O47}/e340/programs_{m}.json"))
    for t,p in P.items():
        ref=V.K(L[m][t]["ref"]); k=kind(p["old"]); n=defaultdict(int); r=defaultdict(int)
        for res,src in p["results"].items():
            ok=bool(res) and res!="null" and V.K(json.loads(res))==ref
            for s,c in src.items(): c=sum(c.values()) if isinstance(c,dict) else c; n[s]+=c; r[s]+=c*ok
        for s in n: S[m,k][s].append(r[s]/n[s])
        W[m,k][0]+=1; W[m,k][1]+=V.K(json.loads(p["old"]))==ref; W[m,k][2]+=V.K(json.loads(p["final"]))==ref
for (m,k),d in sorted(S.items()): print(f"{m:6}{k:8} {W[m,k][0]:3} tasks, step 6 right {W[m,k][1]:3}, final {W[m,k][2]:3} | right programs:"," ".join(f"{s} {sum(v)/len(v):.2f}" for s,v in sorted(d.items())))
