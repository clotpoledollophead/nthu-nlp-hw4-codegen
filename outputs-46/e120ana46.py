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
# E120 analysis: per-seed offline vote, and a vote across the V21 runs' winners (one vote per run).
SEEDS=[520,666,168,9487,5566,1314,888,9527,42,1337]
pairs=[(R21/"raw-21_seed-coder-8b.jsonl",R21/"raw-21_coder-7b-s0.jsonl")]+[(R21/f"raw-21_v21t-sc-s{s}.jsonl",R21/f"raw-21_v21t-c7-s{s}.jsonl") for s in SEEDS]
raws=[(load(a),load(b)) for a,b in pairs]
per=[0]*len(pairs); meta=0
def P(tid,row,c):
    if (tid,c) not in cache: cache[(tid,c)]=g["passes_dev"](row,c)
    return cache[(tid,c)]
for tid,row in rows.items():
    wins=[]
    for k,(a,b) in enumerate(raws):
        texts=a[tid]["greedy"]+b[tid]["greedy"]+a[tid]["samples"]+b[tid]["samples"]
        codes,outs=g["run_candidates"](row,texts); i=wvote(outs,[1]*len(outs))
        per[k]+=P(tid,row,codes[i]); wins.append((codes[i],outs[i]))
    j=wvote([o for _,o in wins],[1]*len(wins)); meta+=P(tid,row,wins[j][0])
import statistics as st
print("per seed (s0 first):",per); print("mean %.1f sd %.1f"%(st.mean(per),st.stdev(per))); print("vote across 11 runs:",meta)
