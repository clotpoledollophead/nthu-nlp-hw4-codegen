#!/bin/bash
# V66 (rules61), V67 (rules64 = + search_text_and_span), V68 (rules68 = + true_false_varies): step-7 checks with Qwen3-8B
# for the tasks whose voted program differs from V61, on GPU 1 while V64's check uses GPU 0, after the pilot; then the CSVs.
# ILLEGAL as submissions: the routing still comes from the 1.5B, so they use 4 language models (limit 3). Kept for comparison
# and because V69 reuses their step-7 checks.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
until [ "$(grep -cE '^[0-9]{2}-[0-9]{2} [0-9:]{5} P65 done' ../status.log)" -ge 2 ] && [ -s ../v68/redo7.log ]; do sleep 20; done
# one prompt list for the three versions: id = version-free unless the shown program differs
$PY - <<'P'
import json
seen={}; out=[]
for v in ("v66","v67","v68"):
    m=[]
    for x in map(json.loads,open(f"../{v}/q7_redo.jsonl")):
        k=x["id"]+"#"+json.dumps(x["messages"])
        if k not in seen: seen[k]=f"{len(seen)}~{x['id']}"; out.append(dict(x,id=seen[k]))
        m.append([x["id"],seen[k]])
    json.dump(m,open(f"../{v}/q7_map.json","w"))
open("../v68/q7_all.jsonl","w").write("".join(json.dumps(x)+"\n" for x in out)); print(len(out),"check prompts")
P
CUDA_VISIBLE_DEVICES=1 $VP q47.py ../v68/q7_all.jsonl ../v68/q7_all_out.jsonl --long > ../v68/q7.log 2>&1
$PY - <<'P'
import json
o={x["id"]:x for x in map(json.loads,open("../v68/q7_all_out.jsonl"))}
for v in ("v66","v67","v68"):
    m=json.load(open(f"../{v}/q7_map.json")); need={a for a,_ in m}
    old=[x for x in map(json.loads,open(f"../{v}/q7_out.jsonl")) if x["id"] not in need]
    open(f"../{v}/q7_out.jsonl","w").write("".join(json.dumps(x)+"\n" for x in old+[dict(o[b],id=a) for a,b in m]))
P
[ $? -eq 0 ] || { log "V66 FAILED: step-7 checks incomplete, see v68/q7.log"; exit 1; }
$PY vote47.py final --dir ../v66 --rules61 --csv ../submission-v66-illegal.csv > ../v66/final.log 2>&1 &
$PY vote47.py final --dir ../v67 --rules64 --csv ../submission-v67-illegal.csv > ../v67/final.log 2>&1 &
$PY vote47.py final --dir ../v68 --rules68 --csv ../submission-v68-illegal.csv > ../v68/final.log 2>&1 &
wait
for v in v66 v67 v68; do s="$s | $v: $(grep -h 'replaced\|dev 31' ../$v/final.log | tr '\n' ' ')"; done
log "V66 done (V66-illegal, V67-illegal, V68-illegal: 4 models, not for upload)$s"
