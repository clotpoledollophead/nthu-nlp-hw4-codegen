"""E143: extensions of the E138 degenerate-output filter (no new generation).
Flags (each candidate that runs; description = text before 'Implement this Python function'):
  base   : E138 'both' (constant over >=3 distinct inputs, or == first argument on every input)
  anyarg : output == the SAME argument position (any position) on every input
  pnone  : some (not all) outputs are None and the description never mentions None   (missing return in a branch)
  mixed  : outputs mix types (e.g. bool and int, str and list), ignoring int/float mixes
  errstr : some output is a string with invalid/error/not possible... that the description doesn't contain
Variants = sets of flags x penalty weight."""
import sys, re
src=open(__file__.replace("e143filter47","e138rules47")).read().split("KINDS=")[0]
exec(src)
k1=lambda v: J.dumps(g["canonical"](v),sort_keys=True,default=repr)
def desc(row): return row["prompt"].split("Implement this Python function")[0].lower()
def tname(v):
    if isinstance(v,bool): return "bool"
    if isinstance(v,(int,float)): return "num"
    return type(v).__name__
ERR=re.compile(r"invalid|error|not possible|impossible|not found|no match|undefined",re.I)
def flags(row,vals):
    f=set()
    if not vals: return f
    n=len(vals); dist=len(set(row["inputs"]))
    if degen(row,vals,"both"): f.add("base")
    if n>=3 and dist>=3:
        try:
            args=[ast.literal_eval(i) for i in row["inputs"]]
            args=[a if isinstance(a,tuple) else (a,) for a in args]
            for p in range(min(len(a) for a in args)):
                if all(k1(v)==k1(a[p]) for v,a in zip(vals,args)): f.add("anyarg"); break
        except Exception: pass
    d=desc(row)
    nn=sum(v is None for v in vals)
    if 0<nn<n and "none" not in d and "null" not in d: f.add("pnone")
    ts={tname(v) for v in vals if v is not None}
    if len(ts)>1: f.add("mixed")
    if any(isinstance(v,str) and ERR.search(v) and not ERR.search(d) for v in vals): f.add("errstr")
    return f
VARIANTS={"V21":(set(),1),"base.1":({"base"},.1),"base0":({"base"},0.0001),"base.3":({"base"},.3),
  "+anyarg":({"base","anyarg"},.1),"+pnone":({"base","pnone"},.1),"+mixed":({"base","mixed"},.1),
  "+errstr":({"base","errstr"},.1),"all":({"base","anyarg","pnone","mixed","errstr"},.1)}
fc={}
def pick4(row,texts,var):
    key=(row["task_id"],tuple(texts))
    if key not in excache: excache[key]=g["run_candidates"](row,texts)
    codes,outs=excache[key]
    if key not in fc: fc[key]=[flags(row,o) for o in outs]
    fl,w=VARIANTS[var]
    i=wvote(outs,[w if f & fl else 1 for f in fc[key]]); return codes[i],outs[i]
SEEDS=[int(a) for a in sys.argv[1:]] or [520,666,168,9487,5566,1314,888,9527,42,1337]
acc=collections.defaultdict(list); chg=collections.defaultdict(list)
for s in SEEDS:
    raws=[load(R21/f"raw-21_v21t-sc-s{s}.jsonl"),load(R21/f"raw-21_v21t-c7-s{s}.jsonl")]
    tx=lambda tid:[a for r in raws for a in r[tid]["greedy"]]+[a for r in raws for a in r[tid]["samples"]]
    for v in VARIANTS:
        n=0
        for tid,row in rows.items():
            c,_=pick4(row,tx(tid),v)
            if (tid,c) not in cache: cache[(tid,c)]=g["passes_dev"](row,c)
            n+=cache[(tid,c)]
        acc[v].append(n)
    base={tid:k1(pick4(test[tid],tx(tid),"V21")[1]) for tid in test}
    for v in list(VARIANTS)[1:]: chg[v].append(sum(k1(pick4(test[tid],tx(tid),v)[1])!=base[tid] for tid in test))
    print(s,{v:acc[v][-1] for v in VARIANTS},"test changed",{v:chg[v][-1] for v in chg},flush=True)
b=acc["V21"]
for v in VARIANTS:
    x=acc[v]; print("AVG",v,x,round(sum(x)/len(x),2),"vs V21 %+.2f"%(sum(p-q for p,q in zip(x,b))/len(x)),
        "wins",sum(p>q for p,q in zip(x,b)),"losses",sum(p<q for p,q in zip(x,b)),"test changed",chg.get(v))
