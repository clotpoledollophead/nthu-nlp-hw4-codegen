"""V66 headroom: number/true-false test tasks where Qwen3.5's own majority still disagrees with V66's vote, split votes,
and number tasks Qwen3.5 never saw (not routed). No answers used. Written with help from Claude (Anthropic)."""
import json
from collections import Counter
P=json.load(open("v66/pool_test.json")); L=lambda f:{x["task_id"]:x for x in map(json.loads,open(f))}
V=L("v66/voted.jsonl"); T=L("../data/test.jsonl"); cut={x["id"]:sum(x["cut"]) for x in map(json.loads,open("v65/q4_out.jsonl"))}
plain=lambda o: bool(o) and all(isinstance(v,(int,float,bool)) for v in o)
def canon(v): return v if isinstance(v,bool) else float(f"{v:.9g}") if isinstance(v,(int,float)) else [canon(x) for x in v] if isinstance(v,list) else v
K=lambda o:json.dumps(canon(o)); num=[t for t in P if plain(V[t]["outs"])]; seen=[t for t in num if any(n=="q35" for n,_,_ in P[t])]
print("number tasks",len(num),"| Qwen3.5 voted",len(seen),"| never asked",len(num)-len(seen),"| its answers cut at the thinking limit",f"{sum(cut.get(t,0) for t in seen)}/{4*len(seen)}")
dis=[];split=[]
for t in seen:
    c=Counter(K(o) for n,o,b in P[t] if n=="q35"); w=K(V[t]["outs"]); k,m=c.most_common(1)[0]
    if k!=w and m>c.get(w,0): dis.append((t,k,m,c.get(w,0)))
    elif sum(c.values())<4 or m<4: split.append(t)
print("Qwen3.5 all 4 agree with V66:",len(seen)-len(dis)-len(split),"| split but no other answer ahead:",len(split),"| prefers another answer:",len(dis))
for t,k,m,mw in dis:
    c=Counter((n,K(o)) for n,o,b in P[t]); w=K(V[t]["outs"])
    print(f"## {t[5:]} {T[t]['prompt'].split(chr(10)+chr(10)+'Implement')[0][:215]}\n   {str(T[t]['inputs'])[:170]}\n   V66 {w[:90]} 7B {c['c7',w]} Q3 {c['q3',w]} Q3.5 {mw} | Q3.5 prefers {k[:90]} ({m}; 7B {c['c7',k]}, Q3 {c['q3',k]}; cut {cut[t]}/4)")
