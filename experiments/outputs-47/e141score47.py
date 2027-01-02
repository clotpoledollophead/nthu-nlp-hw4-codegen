"""E141 scorer: V21 vs filter-only (E138 'both') vs debugger repair loop (degenerate only / crash + degenerate).
Usage: e141score47.py SEED ...  (seeds that have rep141_{sc,c7}_s<seed>.json)"""
import sys
src=open(__file__.replace("e141score47","e138rules47")).read().split("KINDS=")[0]
exec(src)
k1=lambda v: J.dumps(g["canonical"](v),sort_keys=True,default=repr)
runc={}
def pick3(row,texts,reps,kind):
    key=(row["task_id"],tuple(texts))
    if key not in excache: excache[key]=g["run_candidates"](row,texts)
    codes,outs=list(excache[key][0]),list(excache[key][1])
    ws=[1]*len(codes)
    for i,(c,o) in enumerate(zip(codes,outs)):
        bad=degen(row,o,"both") if o else c.strip()!=""
        if not bad: continue
        r=reps.get(row["task_id"],{}).get(c)
        isdeg=bool(o)
        if kind=="filter" or (kind=="rep-degen" and not isdeg):
            ws[i]=0.1 if isdeg else 1; continue
        if r and r["final"]:
            f=r["final"]
            if (row["task_id"],f) not in runc: runc[(row["task_id"],f)]=g["collect_outputs"](row,f)
            codes[i],outs[i]=f,runc[(row["task_id"],f)]
        elif isdeg: ws[i]=0.1
    i=wvote(outs,ws); return codes[i],outs[i]
KINDS=["V21","filter","rep-degen","rep-all"]
acc=collections.defaultdict(list); chg=collections.defaultdict(list)
for s in [int(a) for a in sys.argv[1:]]:
    raws=[load(R21/f"raw-21_v21t-sc-s{s}.jsonl"),load(R21/f"raw-21_v21t-c7-s{s}.jsonl")]
    reps={}
    for m in ("sc","c7"):
        for t,d in J.loads((ROOT/f"outputs-47/rep141_{m}_s{s}.json").read_text()).items(): reps.setdefault(t,{}).update(d)
    tx=lambda tid:[a for r in raws for a in r[tid]["greedy"]]+[a for r in raws for a in r[tid]["samples"]]
    for k in KINDS:
        n=0
        for tid,row in rows.items():
            c,_=pick3(row,tx(tid),reps,k) if k!="V21" else pick(row,tx(tid),None)
            if (tid,c) not in cache: cache[(tid,c)]=g["passes_dev"](row,c)
            n+=cache[(tid,c)]
        acc[k].append(n)
    base={tid:k1(pick(test[tid],tx(tid),None)[1]) for tid in test}
    for k in KINDS[1:]: chg[k].append(sum(k1(pick3(test[tid],tx(tid),reps,k)[1])!=base[tid] for tid in test))
    print(s,{k:acc[k][-1] for k in KINDS},"test changed",{k:chg[k][-1] for k in chg},flush=True)
b=acc["V21"]
for k in KINDS:
    v=acc[k]; print("AVG",k,v,round(sum(v)/len(v),2),"vs V21 %+.2f"%(sum(x-y for x,y in zip(v,b))/len(v)),
        "wins",sum(x>y for x,y in zip(v,b)),"losses",sum(x<y for x,y in zip(v,b)),"test changed",chg.get(k))
