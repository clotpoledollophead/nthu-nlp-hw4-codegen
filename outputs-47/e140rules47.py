"""E140: more rule-based selection rules on V21 candidates (no new generation).
type   : description/name says yes-no (check/whether/is_) -> candidates with no bool output weight 0.1;
         says count/number of -> candidates whose outputs are not all int weight 0.1
soft   : partial-agreement voting: a candidate also gets credit for agreeing on some inputs with others
tbsoft : normal voting, ties broken by partial agreement
tbshort: normal voting, ties broken by shortest code (Occam)"""
import sys, re
src=open(__file__.replace("e140rules47","e138rules47")).read().split("KINDS=")[0]
exec(src)
def k1(v): return J.dumps(g["canonical"](v),sort_keys=True,default=repr)
def exp_type(row):
    d=row["prompt"].split("\n\nImplement")[0].lower(); e=row["entry_point"].lower()
    if re.search(r"\b(check|whether|is there|determine if)\b",d) or re.match(r"(is_|check|has_|are_)",e): return bool
    if re.search(r"\b(count|number of)\b",d): return int
    return None
def typ_ok(vals,t):
    if t is bool: return any(isinstance(v,bool) for v in vals)
    if t is int: return all(isinstance(v,int) and not isinstance(v,bool) for v in vals)
    return True
def pick2(row,texts,kind):
    key=(row["task_id"],tuple(texts))
    if key not in excache: excache[key]=g["run_candidates"](row,texts)
    codes,outs=excache[key]
    ok=[i for i,o in enumerate(outs) if o]
    if not ok: return codes[0],outs[0]
    if kind is None or kind=="type":
        t=exp_type(row) if kind else None
        ws=[1 if (t is None or typ_ok(o,t)) else 0.1 for o in outs]
        i=wvote(outs,ws); return codes[i],outs[i]
    full={i:k1(outs[i]) for i in ok}
    per={i:[k1(x) for x in outs[i]] for i in ok}
    cnt=collections.Counter(full.values())
    part=lambda i:sum(sum(a==b for a,b in zip(per[i],per[j]))/len(per[i]) for j in ok)
    first={}
    for i in ok: first.setdefault(full[i],i)
    reps=list(first.values())
    if kind=="soft": best=max(reps,key=lambda i:(part(i),-i))
    elif kind=="tbsoft": best=max(reps,key=lambda i:(cnt[full[i]],part(i),-i))
    elif kind=="tbshort": best=max(reps,key=lambda i:(cnt[full[i]],-len(min((codes[j] for j in ok if full[j]==full[i]),key=len)),-i))
    return codes[best],outs[best]
KINDS=[None,"type","soft","tbsoft","tbshort"]
SEEDS=[int(a) for a in sys.argv[1:]] or [520,666,168,9487,5566,1314,888,9527,42,1337]
acc=collections.defaultdict(list); chg=collections.defaultdict(list)
for s in SEEDS:
    raws=[load(R21/f"raw-21_v21t-sc-s{s}.jsonl"),load(R21/f"raw-21_v21t-c7-s{s}.jsonl")]
    tx=lambda tid:[a for r in raws for a in r[tid]["greedy"]]+[a for r in raws for a in r[tid]["samples"]]
    for k in KINDS:
        n=0
        for tid,row in rows.items():
            c,_=pick2(row,tx(tid),k)
            if (tid,c) not in cache: cache[(tid,c)]=g["passes_dev"](row,c)
            n+=cache[(tid,c)]
        acc[k].append(n)
    base={tid:k1(pick2(test[tid],tx(tid),None)[1]) for tid in test}
    for k in KINDS[1:]: chg[k].append(sum(k1(pick2(test[tid],tx(tid),k)[1])!=base[tid] for tid in test))
    print(s,{str(k):acc[k][-1] for k in KINDS},"test changed",{k:chg[k][-1] for k in chg},flush=True)
b=acc[None]
for k in KINDS:
    v=acc[k]; print("AVG",k,v,round(sum(v)/len(v),2),"vs V21 %+.2f"%(sum(x-y for x,y in zip(v,b))/len(v)),
        "wins",sum(x>y for x,y in zip(v,b)),"losses",sum(x<y for x,y in zip(v,b)),"test changed",chg.get(k))
