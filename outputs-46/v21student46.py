# Generative AI usage: written with help from Claude (Anthropic).
"""Offline: vote of (trained VerlTool answers) + (frozen Yi answers) on the 131 offline tasks, scored with asserts."""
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
# E119: V21 + a <=2B student trained on V21's votes (third voter), paired seeds 11/12 with V21 s1/s2
# (not V21's s0 answers, which were the student's pseudo-labels). Usage: python v21student46.py NAME [NAME...]
names=sys.argv[1:]
import collections; acc=collections.defaultdict(list)
for k,(si,yi) in enumerate([(1,11),(2,12)]):
    sc,c7=R21/f"raw-21_seed-coder-8b-s{si}.jsonl",R21/f"raw-21_coder-7b-s{si}.jsonl"
    cfg=[("V21",[sc,c7],[1,1])]
    for n in names:
        st=O45/f"seed-{n}/eval-seed{yi}.jsonl"
        cfg+=[(f"V21+{n} w1",[sc,c7,st],[1,1,1]),(f"V21+{n} w0.5",[sc,c7,st],[1,1,.5]),(f"V21+{n} w0.25",[sc,c7,st],[1,1,.25]),
              (f"V21+{n} tiebreak",[sc,c7,st],[1,1,.01]),(f"{n} alone",[st],[1])]
    for name,f,w in cfg:
        s=score(f,w); acc[name].append(s); print(k,name,s,flush=True)
for n,v in acc.items(): print("AVG",n,v,round(sum(v)/len(v),1))
