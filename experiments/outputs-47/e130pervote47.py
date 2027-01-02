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
            k=J.dumps(g["canonical"](v),sort_keys=True); c[k]+=w; first.setdefault(k,i)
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
# E130: per-input ("line by line") voting. Whole-program voting picks the most common output LIST; here each input's
# output is voted on separately, among candidates that ran on all inputs. A task counts only if every output is right
# (Kaggle rule), scored against the reference solution's outputs on the same inputs.
SEEDS=[None,520,666,168,9487,5566,1314,888,9527,42,1337]
def files(s):
    return (R21/"raw-21_seed-coder-8b.jsonl",R21/"raw-21_coder-7b-s0.jsonl") if s is None else (R21/f"raw-21_v21t-sc-s{s}.jsonl",R21/f"raw-21_v21t-c7-s{s}.jsonl")
K=lambda v: J.dumps(g["canonical"](v),sort_keys=True)
ref={}
for tid,row in rows.items():
    _,o=g["run_candidates"](row,[row["code"]]); ref[tid]=[K(x) for x in o[0]] if o[0] else None
res={"joint":[],"per-input":[],"per-input fallback":[]}; changed=[]
for s in SEEDS:
    a,b=[load(f) for f in files(s)]; jt=pi=fb=ch=0
    for tid,row in rows.items():
        if ref[tid] is None: continue
        texts=a[tid]["greedy"]+b[tid]["greedy"]+a[tid]["samples"]+b[tid]["samples"]
        _,outs=g["run_candidates"](row,texts)
        ok=[o for o in outs if o]
        if not ok: continue
        i=wvote(outs,[1]*len(outs)); joint=[K(x) for x in outs[i]]
        n=len(ok[0]); per=[]
        for j in range(n):
            c=Counter(); first={}
            for idx,o in enumerate(ok):
                if len(o)==n: k=K(o[j]); c[k]+=1; first.setdefault(k,idx)
            per.append(max(c,key=lambda k:(c[k],-first[k])))
        # fallback: use per-input only when no single output list has a strict majority of the runnable candidates
        top=Counter(J.dumps([K(x) for x in o]) for o in ok).most_common(1)[0][1]
        fbk=per if top*2<=len(ok) else joint
        jt+=joint==ref[tid]; pi+=per==ref[tid]; fb+=fbk==ref[tid]; ch+=per!=joint
    res["joint"].append(jt); res["per-input"].append(pi); res["per-input fallback"].append(fb); changed.append(ch)
    print(s,jt,pi,fb,ch,flush=True)
import statistics as st
for k,v in res.items(): print("AVG",k,v,round(st.mean(v),2))
print("tasks where per-input differs from joint:",changed)
