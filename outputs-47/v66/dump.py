import json,re,sys
T=[json.loads(l) for l in open("../data/test.jsonl")]; V={x["task_id"]:x["outs"] for x in map(json.loads,open("v66/voted.jsonl"))}
a,b=map(int,sys.argv[1:])
def c(s,n): return s if len(s)<=n else s[:n]+"…"
for r in T[a:b]:
    d=re.sub(r"^Write a (python )?function (to|that|which) ","",r["prompt"].split("\n\nImplement")[0]); s=re.search(r"def \w+\((.*)\)",r["prompt"])
    o=V[r["task_id"]]
    print(f"{r['task_id'][5:]}|{d}|({s.group(1) if s else ''})|"+" ; ".join(c(i[1:-1].rstrip(','),62)+" → "+c(json.dumps(v,ensure_ascii=False),62) for i,v in list(zip(r["inputs"],o))[:5]))
