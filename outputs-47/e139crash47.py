"""E139: why do V21 candidates fail on test inputs? Classify each failing unique candidate by exception type."""
import json, sys, subprocess, collections, random
from pathlib import Path
exec(open(Path(__file__).parent/"e133score47.py").read().split("import json as J")[0])
R21=ROOT/"outputs-21"; s=int(sys.argv[1]) if len(sys.argv)>1 else 42
raws=[load(R21/f"raw-21_v21t-sc-s{s}.jsonl"),load(R21/f"raw-21_v21t-c7-s{s}.jsonl")]
test={json.loads(l)["task_id"]:json.loads(l) for l in open(ROOT/"data/test.jsonl")}
PROBE='''
import sys,json,ast,traceback
src,entry,args=json.loads(sys.argv[1])
try:
    ns={"__name__":"x"}; exec(compile(src,"<s>","exec"),ns); f=ns[entry]
    for a in args: f(*ast.literal_eval(a))
    print("OK")
except BaseException as e:
    tb=traceback.extract_tb(e.__traceback__); print(type(e).__name__+": "+str(e)[:80])
'''
kinds=collections.Counter(); per_task=collections.Counter(); examples=collections.defaultdict(list)
allfail=0; tasks_with_fail=0
for tid,row in test.items():
    texts=[a for r in raws for a in r[tid]["greedy"]]+[a for r in raws for a in r[tid]["samples"]]
    codes,outs=g["run_candidates"](row,texts)
    bad=[c for c,o in zip(codes,outs) if not o]
    if bad: tasks_with_fail+=1
    if len(bad)==len(codes): allfail+=1
    for c in dict.fromkeys(bad):
        if not c: k="EMPTY code"
        else:
            try: k=subprocess.run([sys.executable,"-c",PROBE,json.dumps([c,row["entry_point"],row["inputs"]])],capture_output=True,text=True,timeout=3).stdout.strip() or "no output"
            except subprocess.TimeoutExpired: k="TIMEOUT"
        t=k.split(":")[0]; kinds[t]+=1; per_task[(tid,t)]+=1
        if len(examples[t])<4: examples[t].append((tid,k[:100]))
print("seed",s,"tasks with >=1 failing candidate",tasks_with_fail,"/600; all candidates fail",allfail)
for t,n in kinds.most_common(): print(f"{n:5d} {t}", examples[t])
