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
# E137: 10-seed confirmation of min-p (E132), alone and stacked with prompt x2.
SEEDS=[520,666,168,9487,5566,1314,888,9527,42,1337]
import collections; acc=collections.defaultdict(list)
for s in SEEDS:
    f=lambda t: R21/f"raw-21_{t}-s{s}.jsonl"
    sc,c7,r2c,ds=f("v21t-sc"),f("v21t-c7"),f("c7r2c"),f("scdsc")
    mps,mpc,r2mp=f("scmpc"),f("c7mpc"),f("c7r2mpc")
    for name,fs in [("V21",[sc,c7]),("C Seed docstring + 7B x2",[ds,r2c]),("E Seed V21 + 7B x2",[sc,r2c]),
                    ("F both min-p",[mps,mpc]),("G Seed V21 + 7B min-p",[sc,mpc]),("H Seed min-p + 7B x2 min-p",[mps,r2mp]),
                    ("I Seed V21 + 7B x2 min-p",[sc,r2mp]),("J Seed docstring + 7B x2 min-p",[ds,r2mp]),("K Seed min-p + 7B x2",[mps,r2c])]:
        try: acc[name].append(score(fs,[1,1]))
        except (FileNotFoundError,KeyError): acc[name].append(None)
    print(s,{k:v[-1] for k,v in acc.items()},flush=True)
base=acc["V21"]
for n,v in acc.items():
    pr=[(a,b) for a,b in zip(v,base) if a is not None and b is not None]
    if pr: print("AVG",n,v,round(sum(a for a,_ in pr)/len(pr),2),"vs V21 %+.2f"%(sum(a-b for a,b in pr)/len(pr)),
                 "wins",sum(a>b for a,b in pr),"ties",sum(a==b for a,b in pr),"losses",sum(a<b for a,b in pr))
