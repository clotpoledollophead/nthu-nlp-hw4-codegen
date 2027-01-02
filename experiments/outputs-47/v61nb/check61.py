"""Equivalence check: notebook code (nb61_src.py) vs the original V61 scripts. Generative AI usage: written with Claude."""
import json, os, sys, re, time
from pathlib import Path
H=Path(__file__).parent; O=H.parent
os.environ.update(HW4_SKIP_INSTALL="1",HW4_DATA_DIR=str(O.parent/"data"),HW4_OUTPUT_DIR=str(H/("run" if sys.argv[2]=="main" else "run_rules")),HW4_REUSE_DIR=str(H/"reuse"))
src=(H/"nb61_src.py").read_text()
cells=[c for c in re.split(r"(?m)^# %%",src)[1:] if not c.startswith(" [markdown]")]
g={"__name__":"nb"}; ORIG={"q4":O/"v47/q4_in.jsonl","q5a":O/"v47/q5_in.jsonl","q5b":O/"v52/q5_in.jsonl","q7":O/"v61/q7_in.jsonl"}
PREFIX={"q7":None}
def wrap(f):
    def h(name,prompts,extra_context):
        want={}
        for x in map(json.loads,open(ORIG[name])): want[x["id"]]=(x["messages"],x["n"])
        got={i:(m,n) for i,m,n in prompts}
        bad=[i for i in got if want.get(i)!=got[i]]
        print(f"   CHECK {name}: {len(got)} prompts, original {len(want)}, ids equal {set(got)==set(want)}, different {len(bad)} {bad[:5]}",flush=True)
        return f(name,prompts,extra_context)
    return h
t=time.time()
MODE=sys.argv[2]
if MODE=="rules": cells=[c for c in cells if not any(k in c for k in ("def train_lora(","CODER_A = ","ROUTED = []","WORKER = ","VOTED, stats","CHECKS = ")) or "def generate(" in c and False]
for c in cells:
    if "def run_qwen3(" in c:
        a,b=c.split("\nanswers = run_qwen3(",1); exec(a,g); g["run_qwen3"]=wrap(g["run_qwen3"]); exec("answers = run_qwen3("+b,g)
    else: exec(c,g)
    print(f"   [{time.time()-t:.0f}s]",flush=True)
if MODE=="main":
    print("CSV identical to submission-v61.csv:",(H/"run/submission.csv").read_bytes()==(O/"submission-v61.csv").read_bytes())
if MODE=="main": sys.exit()
sys.path[:0]=[str(O/"v47"),str(O)]
import common47 as C, spec_check as sc, rules45 as r45, rules58 as r58
T={r["task_id"]:r for r in C.TASKS}
print("step 1/2 prompts different:",sum(C.chat_15b(T[r["task_id"]])!=g["chat_small"](r) for r in g["TASKS"]),sum(C.chat_7b(T[r["task_id"]])!=g["chat_coder"](r) for r in g["TASKS"]))
pool=json.load(open(sys.argv[1])); n=d=nb=0
for r in g["TASKS"]:
    t=r["task_id"]; desc=g["description"](r)
    for k in {x for s in("s1","s7","q4","q5","n4") for x,_ in pool[t][s]}:
        o=json.loads(k)
        if not o: continue
        old=bool(r58.violations(desc,r["inputs"],o,("main","b","c","d")) or r45.violations(desc,r["inputs"],o) or (not pool[t]["dev"] and sc.violations(desc,r["inputs"],o)))
        new=bool(g["broken_rules"](r,o)); n+=1; nb+=old; d+=old!=new
        if old!=new: print("rule diff",t,old,new,k[:120])
print(f"rule decisions: {n} output groups, {nb} broken, {d} different")
