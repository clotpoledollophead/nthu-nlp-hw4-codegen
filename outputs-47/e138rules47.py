"""Offline: vote of (trained VerlTool answers) + (frozen Yi answers) on the 131 offline tasks, scored with asserts."""
# Generative AI usage: written with help from Claude (Anthropic).
import json, os, random, sys
from pathlib import Path
ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); O45 = ROOT / "outputs-45"
os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data")); os.environ.setdefault("HW4_OUTPUT_DIR", "/tmp")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text()); src = lambda i: "".join(nb["cells"][i]["source"])
g = {}; exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
shots = {s["task_id"] for s in random.Random(2026).sample(g["train_rows"], 3)}
rows = {}
for r in g["dev_rows"] + [r for r in g["train_rows"] if r["task_id"] not in shots]:
    i = g["assert_inputs"](r)
    if i: rows[r["task_id"]] = dict(r, inputs=i)
def load(p): return {json.loads(l)["task_id"]: json.loads(l) for l in open(p)}

import json as J
from collections import Counter
cache={}
R21=ROOT/"outputs-21"
def wvote(outs, ws):
    c,first=Counter(),{}
    for i,(v,w) in enumerate(zip(outs,ws)):
        if v:
            k=J.dumps(g["canonical"](v),sort_keys=True,default=repr); c[k]+=w; first.setdefault(k,i)
    if not c: return 0
    b=max(c,key=lambda k:(c[k],-first[k])); return first[b]
def score(files, wts):
    raws=[load(f) for f in files]; ok=0
    for tid,row in rows.items():
        texts=[];ws=[]
        for r,w in zip(raws,wts): texts+=r[tid]["greedy"]; ws+=[w]*len(r[tid]["greedy"])
        for r,w in zip(raws,wts): texts+=r[tid]["samples"]; ws+=[w]*len(r[tid]["samples"])
        codes,outs=g["run_candidates"](row,texts)
        i=wvote(outs,ws)
        if (tid,codes[i]) not in cache: cache[(tid,codes[i])]=g["passes_dev"](row,codes[i])
        ok+=cache[(tid,codes[i])]
    return ok
# E138: rule-based candidate filtering. Degenerate candidates (constant output over distinct inputs, or
# output == first argument on every input) get weight 0.1, so they only win if nothing else ran.
import ast, collections
test={json.loads(l)["task_id"]:json.loads(l) for l in open(ROOT/"data/test.jsonl")}
def degen(row,vals,kind):
    if not vals or len(vals)<3 or len(set(row["inputs"]))<3: return False
    if kind in("const","both") and len({J.dumps(g["canonical"](v),sort_keys=True,default=repr) for v in vals})==1: return True
    if kind in("ident","both"):
        try: firsts=[ast.literal_eval(i)[0] for i in row["inputs"]]
        except Exception: return False
        if all(J.dumps(g["canonical"](v),sort_keys=True,default=repr)==J.dumps(g["canonical"](f),sort_keys=True,default=repr) for v,f in zip(vals,firsts)): return True
    return False
import builtins, itertools as IT, collections as CO, math as MA, functools as FT, heapq as HQ, bisect as BI, string as ST, operator as OP
MODS=[("re",None),("math",MA),("itertools",IT),("collections",CO),("functools",FT),("heapq",HQ),("bisect",BI),("string",ST),("operator",OP)]
def repair(code,entry):
    # Scorer-style auto-fix of a failing candidate: add missing imports, alias a near-miss function name.
    try: tree=ast.parse(code)
    except SyntaxError: return code
    defined=set(dir(builtins))
    for n in ast.walk(tree):
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)): defined.add(n.name)
        elif isinstance(n,ast.Name) and isinstance(n.ctx,ast.Store): defined.add(n.id)
        elif isinstance(n,ast.arg): defined.add(n.arg)
        elif isinstance(n,(ast.Import,ast.ImportFrom)): defined.update((a.asname or a.name).split(".")[0] for a in n.names)
    used={n.id for n in ast.walk(tree) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}
    add=[]
    for name in sorted(used-defined):
        for mod,m in MODS:
            if name==mod: add.append(f"import {mod}"); break
            if m is not None and hasattr(m,name): add.append(f"from {mod} import {name}"); break
    tail=""
    tops=[n.name for n in tree.body if isinstance(n,ast.FunctionDef)]
    key=lambda x:x.lower().replace("_","")
    if entry not in tops:
        near=[t for t in tops if key(t)==key(entry)]
        if len(near)==1: tail=f"\n{entry} = {near[0]}\n"
    return ("\n".join(add)+"\n" if add else "")+code+tail
excache={}; fixcache={}
def pick(row,texts,kind):
    key=(row["task_id"],tuple(texts))
    if key not in excache: excache[key]=g["run_candidates"](row,texts)
    codes,outs=excache[key]
    if kind and kind.startswith("fix"):
        if key not in fixcache:
            outs=list(outs); codes=list(codes)
            for i,(c,o) in enumerate(zip(codes,outs)):
                if not o and c:
                    r=repair(c,row["entry_point"])
                    if r!=c: codes[i]=r; outs[i]=g["collect_outputs"](row,r)
            fixcache[key]=(codes,outs)
        codes,outs=fixcache[key]; kind=kind[4:] or None
    ws=[0.1 if kind and degen(row,o,kind) else 1 for o in outs]
    i=wvote(outs,ws); return codes[i],outs[i]
KINDS=[None,"const","both","fix","fix+const"]
SEEDS=[int(a) for a in sys.argv[1:]] or [520,666,168,9487,5566,1314,888,9527,42,1337]
acc=collections.defaultdict(list); chg=collections.defaultdict(list)
for s in SEEDS:
    raws=[load(R21/f"raw-21_v21t-sc-s{s}.jsonl"),load(R21/f"raw-21_v21t-c7-s{s}.jsonl")]
    tx=lambda tid:[a for r in raws for a in r[tid]["greedy"]]+[a for r in raws for a in r[tid]["samples"]]
    for k in KINDS:
        ok=0
        for tid,row in rows.items():
            c,_=pick(row,tx(tid),k)
            if (tid,c) not in cache: cache[(tid,c)]=g["passes_dev"](row,c)
            ok+=cache[(tid,c)]
        acc[k].append(ok)
    base={tid:pick(test[tid],tx(tid),None)[1] for tid in test}
    for k in KINDS[1:]:
        chg[k].append(sum(J.dumps(pick(test[tid],tx(tid),k)[1],default=repr)!=J.dumps(base[tid],default=repr) for tid in test))
    print(s,{str(k):acc[k][-1] for k in KINDS},"test changed",{k:chg[k][-1] for k in chg},flush=True)
b=acc[None]
for k in KINDS:
    v=acc[k]; print("AVG",k,v,round(sum(v)/len(v),2),"vs V21 %+.2f"%(sum(x-y for x,y in zip(v,b))/len(v)),
        "wins",sum(x>y for x,y in zip(v,b)),"losses",sum(x<y for x,y in zip(v,b)),"test changed",chg.get(k))
