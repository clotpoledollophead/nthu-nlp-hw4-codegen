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
# E125/E126: sampling changes for V21's models, on the original descriptions and on the test-like rewrites (rwD, E93),
# 2 sampling seeds each. Baseline = V21's existing runs of the same evaluation set.
# Usage (from outputs-45): python e125score47.py VARIANT...   VARIANT = c7:<tag> or sc:<tag> or both:<sctag>,<c7tag>
#   tags may contain {set} and {k}, e.g. c7:c7-minp15-{set}-s{k}
BASE={"orig":{"sc":["raw-21_seed-coder-8b.jsonl","raw-21_seed-coder-8b-s1.jsonl"],"c7":["raw-21_coder-7b-s0.jsonl","raw-21_coder-7b-s1.jsonl"]},
      "rwD":{"sc":["raw-21_seed-coder-8b-rwD-s0.jsonl","raw-21_seed-coder-8b-rwD-s1.jsonl"],"c7":["raw-21_coder-7b-rwD-s0.jsonl","raw-21_coder-7b-rwD-s1.jsonl"]}}
import collections; acc=collections.defaultdict(list)
for st in ("orig","rwD"):
    for k in (0,1):
        sc,c7=R21/BASE[st]["sc"][k],R21/BASE[st]["c7"][k]
        acc[(st,"V21")].append(score([sc,c7],[1,1]))
        for v in sys.argv[1:]:
            kind,t=v.split(":",1); t=t.format(set=st,k=k)
            if kind=="c7": f=[sc,R21/f"raw-21_{t}.jsonl"]
            elif kind=="sc": f=[R21/f"raw-21_{t}.jsonl",c7]
            else: a,b=t.split(","); f=[R21/f"raw-21_{a}.jsonl",R21/f"raw-21_{b}.jsonl"]
            try: acc[(st,v)].append(score(f,[1,1]))
            except FileNotFoundError: acc[(st,v)].append(None)
for (st,n),v in acc.items():
    ok=[x for x in v if x is not None]
    print("AVG",st,n,v,round(sum(ok)/len(ok),2) if ok else "-")
