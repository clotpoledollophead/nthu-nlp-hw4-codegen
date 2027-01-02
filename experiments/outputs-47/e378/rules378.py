"""E378: does it pay to use another rule per general kind of problem (short descriptions)? Kind = type of the current answer: yes/no, number, text, list/tuple/dict. Same candidates and same nested check as choose369, once with one rule for all, once with one rule per kind."""
import json, os, sys, io, contextlib
import numpy as np
O47="/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"; os.chdir(O47); sys.argv=["choose369.py","_s3","_s4","_s4"]
src=open("e369/choose369.py").read().replace("os.path.abspath(__file__)",repr(f"{O47}/e369/choose369.py")).split('\nprint("now:"')[0]
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src,"c","exec"),globals())
def kind(o):
    v=json.loads(o); v=v if isinstance(v,list) else [v]; v=[x for x in v if x is not None] or [None]; x=v[0]
    return "yes/no" if isinstance(x,bool) else "number" if isinstance(x,(int,float)) else "text" if isinstance(x,str) else "list" if x is not None else "none"
OLD={(m,k.split("|")[0]):c["old"] for m in ("short2","orig") for k,c in D[m].items()}; KD=np.array([kind(OLD[x]) if x in OLD else "undisputed" for x in tasks])
def auc(m,sigs,sel):
    a,b=[],[]
    for k,c in D[m].items():
        t=k.split("|")[0]
        if (m=="orig" and t in BE) or kind(c["old"]) not in sel: continue
        s=signal(c,sigs); ref=V.K(L[m][t]["ref"])
        if s is None: continue
        (a if V.K(json.loads(c["new"]))==ref else b if V.K(json.loads(c["old"]))==ref else []).append(s)
    return a,b
ks=["yes/no","number","text","list"]
print("disputed tasks per kind:",{k:int((KD==k).sum()) for k in ks})
print("separation, practice + labelled (without the rule tasks): right/wrong comparisons")
for s in ("J","P","EP"):
    r=[]
    for k in ks:
        A=[auc(m,s,[k]) for m in ("short2","orig")]; n=sum(len(a)*len(b) for a,b in A); w=sum((x>y)+.5*(x==y) for a,b in A for x in a for y in b); r.append(f"{k} {w/max(n,1):.2f} ({sum(len(a) for a,_ in A)}/{sum(len(b) for _,b in A)})")
    print("  ",s,"|"," | ".join(r))
best=lambda cols: next(i for i in order if X[:,cols].sum(1)[i]>X[:,cols].sum(1).max()-1e-9)
def nested(per):
    g=[]
    for s in range(20):
        parts=np.random.RandomState(s).permutation(len(tasks))%5; t=0
        for p in range(5):
            tr,te=parts!=p,parts==p
            if not per: t+=X[best(tr),te].sum()
            else:
                for k in ks: t+=X[best(tr&(KD==k)),te&(KD==k)].sum()
        g.append(t)
    return np.mean(g),np.std(g)
a=np.ones(len(tasks),bool); print("score = 0.31 x right - wrong (all tasks)"); print(f"   present rule {X[now].sum():+.2f} | best single rule, seen data {X[best(a)].sum():+.2f} | best rule per kind, seen data {sum(X[best(KD==k),KD==k].sum() for k in ks):+.2f}")
print("   on tasks left out: single rule %+.2f (sd %.2f) | one rule per kind %+.2f (sd %.2f)"%(*nested(False),*nested(True)))
for k in ks: i=best(KD==k); print("  ",k,"->",show(i).split("| net")[0][:170])
