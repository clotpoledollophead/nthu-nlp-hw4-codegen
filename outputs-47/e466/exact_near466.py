# Precise descriptions: alternatives closest to version 101's threshold (J, P, R, T with its weights), known tasks first, then the test.
import contextlib, csv, io, json, math, os, sys
csv.field_size_limit(10**9); O="/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"; os.environ["TAG"]="_v101"; sys.argv=["x"]; sys.path.insert(0,O+"/night")
with contextlib.redirect_stdout(io.StringIO()): import eval445 as E
from score89 import signal, total, BE
K=lambda v:E.V.K(json.loads(v) if isinstance(v,str) else v); A={r["task_id"]:r["outputs"] for r in csv.DictReader(open(O+"/submission-v101.csv"))}; T={r["task_id"]:r for r in map(json.loads,open(O+"/../data/test.jsonl"))}
C={m:json.load(open(f"{O}/v89nb/cache/comp_{m}_v101.json")) for m in ("test","orig")}; f=lambda x:" -- " if x is None else f"{x:+.2f}"
KIN="J P R T G".split()
def best(m,own):
    B={}
    for k,c in C[m].items():
        if m=="test" and c["own"]!=own: continue
        s=total(c,KIN); t=k.split("|")[0]; B.setdefault(t,[]).append((s,c))
    return B
known=best("orig",None); LAB=json.load(open(O+"/v89nb/cache/lab89.json"))["orig"]; bins={}
for t,L in known.items():
    s,c=max(L,key=lambda x:x[0]); ref=K(LAB[t]["ref"]); o="right" if K(c["new"])==ref else "wrong" if K(c["old"])==ref else "neither"; b=">=3" if s>=math.log(3) else "1-3" if s>=0 else ".3-1" if s>=math.log(.3) else ".1-.3" if s>=math.log(.1) else "<.1"; bins.setdefault(b,{}).setdefault(o,[]).append(t[5:]+("*" if t in BE else ""))
print("labelled precise tasks, best alternative:",json.dumps(bins))
B=best("test",False); n=0
for t,L in sorted(B.items(),key=lambda x:-max(y[0] for y in x[1])):
    for s,c in sorted(L,key=lambda x:-x[0]):
        changed=K(A[t])==K(c["new"]); now=K(A[t])==K(c["old"])
        if s<math.log(.08): continue
        new,old=json.loads(c["new"]),json.loads(c["old"]); i=next((i for i in range(len(old)) if json.dumps(new[i])!=json.dumps(old[i])),0); n+=1
        print(f"{t[5:]:4} {math.exp(s):8.2f}:1 {'CHANGED' if changed else 'kept   ' if now else 'other  '} J{f(signal(c,'J'))} P{f(signal(c,'P'))} R{f(signal(c,'R'))} T{f(signal(c,'T'))} | {T[t]['prompt'].split(chr(10))[0].replace('Write a function to ','').replace('Write a python function to ','')[:150]} | call {i+1} {T[t]['inputs'][i][:60]}: {json.dumps(old[i])[:50]} -> {json.dumps(new[i])[:50]}")
print(n)
