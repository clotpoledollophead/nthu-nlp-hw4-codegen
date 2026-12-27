# Which kept test tasks share an identical, non-trivial argument with a task whose output form is known (train/dev answers, or an exact test description)?
import ast, csv, json, collections
csv.field_size_limit(10**9); b="/home/S115065538/nthu-nlp-hw4-codegen/"; O=b+"outputs-47/"
load=lambda f:[json.loads(l) for l in open(f)]
te=load(b+"data/test.jsonl"); lab=load(b+"data/train.jsonl")+load(b+"data/dev.jsonl"); A={r["task_id"]:json.loads(r["outputs"]) for r in csv.DictReader(open(O+"submission-v101.csv"))}
raw=json.load(open(O+"e466/raw466.json")); kept={t for t,x in raw.items() if x[4]}
print("inputs example:",str(te[0]["inputs"])[:300])
def norm(v):
    if isinstance(v,(tuple,list)): return [norm(x) for x in v]
    if isinstance(v,set): return sorted((norm(x) for x in v),key=str)
    if isinstance(v,dict): return {str(k):norm(x) for k,x in v.items()}
    return str(v) if isinstance(v,(complex,bytes)) else v
def args_of(row):
    out=[]
    if "inputs" in row:
        x=row["inputs"]; x=json.loads(x) if isinstance(x,str) else x
        for c in x:
            if isinstance(c,str):
                try: out.append([norm(a) for a in ast.literal_eval(c)])
                except Exception: pass
            elif isinstance(c,dict): out.append([norm(v) for v in (c.get("args") or c.values())])
            else: out.append(norm(c) if isinstance(c,list) else [c])
        return out
    for s in row["test_list"]:
        try:
            n=ast.parse(s).body[0].test; call=next(x for x in ast.walk(n) if isinstance(x,ast.Call) and getattr(x.func,"id","")==row["entry_point"]); out.append([norm(ast.literal_eval(a)) for a in call.args])
        except Exception: pass
    return out
big=lambda v:len(json.dumps(v))>=14
ix=collections.defaultdict(set); D={}
for r in te+lab:
    t=r["task_id"]; D[t]=r
    for c in args_of(r):
        for a in c:
            if big(a): ix[json.dumps(a,sort_keys=True)].add(t)
pairs=collections.defaultdict(set)
for k,s in ix.items():
    if 1<len(s)<=6:
        for t in s & kept:
            for u in s:
                if u!=t: pairs[t].add(u)
sent=lambda t:D[t]["prompt"].split("\n")[0].replace("Write a python function ","").replace("Write a function ","")
def ans(t):
    if t in A: return json.dumps(A[t][0])[:60]
    return D[t]["test_list"][0][-70:]
known={r["task_id"] for r in lab}
print(len(pairs),"kept test tasks share an argument with another task")
for t in sorted(pairs,key=lambda t:int(t[5:])):
    print(f"* {t[5:]} {sent(t)[:110]} -> {ans(t)}")
    for u in sorted(pairs[t],key=lambda t:int(t[5:])): print(f"     {'LABEL' if u in known else 'kept ' if u in kept else 'exact'} {u[5:]} {sent(u)[:140]} -> {ans(u)}")
