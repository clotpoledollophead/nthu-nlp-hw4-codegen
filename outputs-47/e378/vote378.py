"""E378, fourth part: Qwen3.5-9B votes for every kind of answer: which labelled and test tasks change in step 5, and does the final answer already agree?"""
import csv, json, os, sys
from collections import Counter, defaultdict
O47="/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"; sys.path.insert(0,f"{O47}/v89nb"); os.environ["TAG"]="_nmwtul"; sys.argv=["x"]
from score89 import *
csv.field_size_limit(10**9)
def struct(v): return "n" if isinstance(v,(bool,int,float)) else ([struct(x) for x in v] if isinstance(v,list) and all(struct(x) is not None for x in v) else None)
cnt=lambda c: sum(c.values()) if isinstance(c,dict) else c
own=json.load(open(f"{O47}/v89nb/own89.json")); A={r["task_id"]:json.loads(r["outputs"]) for r in csv.DictReader(open(f"{O47}/submission-v94.csv"))}
COMP={m:json.load(open(f"{O47}/v89nb/cache/comp_{m}_nmwtul.json")) for m in ("test","orig","style")}
for m in ("orig","style","test"):
    P=json.load(open(f"{O47}/e340/programs_{m}.json")); ch=[]
    for t,p in P.items():
        R=[(V.K(json.loads(res)),{s:cnt(src.get(s,0)) for s in ("c7","q3","q35")},res) for res,src in p["results"].items() if res and res!="null"]
        S=defaultdict(float); 
        for q,c,_ in R: S[q]+=c["c7"]+10*c["q3"]
        if not S: continue
        lead=max(S,key=S.get); form=struct(json.loads(lead)); B=dict(S)
        now=dict(S); 
        if form is not None and None not in (form if isinstance(form,list) else [form]):
            for q,c,_ in R:
                if struct(json.loads(q))==form: now[q]=now.get(q,0)+10*c["q35"]
        for q,c,_ in R: B[q]=B.get(q,0)+10*c["q35"]
        a,b=max(now,key=now.get),max(B,key=B.get)
        if a!=b:
            fin=V.K(A[t]) if m=="test" else V.K(json.loads(p["final"])); ref=V.K(L[m][t]["ref"]) if m!="test" else None
            ch.append((t,a,b,fin,ref,{q:c for q,c,_ in R if q in (a,b)}))
    print(f"== {m}: step 5 changes for {len(ch)} tasks")
    for t,a,b,fin,ref,c in sorted(ch,key=lambda x:int(x[0][5:])):
        w=lambda q: "" if ref is None else ("right" if q==ref else "wrong")
        ok="" if m!="test" else ("| reading: now "+("fits" if t in OK and a in OK[t] else "no" if t in OK else "?")+", new "+("fits" if t in OK and b in OK[t] else "no" if t in OK else "?"))
        print("  ",t[5:],("own" if m=="test" and own[t] else "exact" if m=="test" else ""),"now",a[:58],w(a),c.get(a),"| new",b[:58],w(b),c.get(b),"| final =","new" if fin==b else "now" if fin==a else "other",ok)
