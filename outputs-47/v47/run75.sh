#!/bin/bash
# V75 experiment (para75.py): Qwen3.5-9B restates every description in 3 ways, Qwen3-8B solves each restatement (1 sample).
# GPU 0: restatements, then the validation tasks and half of the test tasks; GPU 1: the other half after V74.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python; P=../v75; export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
die() { log "V75x FAILED: $1"; exit 1; }
log "V75x start (automatic restatements of all 600 + 134 descriptions, solved by Qwen3-8B)"
CUDA_VISIBLE_DEVICES=0 $VP q73.py $P/ask.jsonl $P/rest.jsonl --model qwen3.5 --mode nothink --n 1 --max 400 --ctx 4096 --chunk 768 > $P/rest.log 2>&1 || die restate
rm -f $P/solve.jsonl
HW4_VAL=$(realpath ../val63/rewrites.json) $PY para75.py solve $P/rest.jsonl $P/solve.jsonl > $P/solve.log 2>&1 || die "solve prompts (validation)"
$PY para75.py solve $P/rest.jsonl $P/solve.jsonl >> $P/solve.log 2>&1 || die "solve prompts (test)"
python3 - <<'P'
import json
ids=[json.loads(l)["id"] for l in open("../v75/solve.jsonl")]; v=[i for i in ids if i.startswith("V:")]; t=[i for i in ids if not i.startswith("V:")]
tasks=list(dict.fromkeys(i.split("|")[0] for i in t)); half=set(tasks[1::2])
open("../v75/ids0.txt","w").write("\n".join(v+[i for i in t if i.split("|")[0] not in half])+"\n")
open("../v75/ids1.txt","w").write("\n".join(i for i in t if i.split("|")[0] in half)+"\n")
P
log "V75x restatements done: $(grep -h 'solve prompts' $P/solve.log | tr '\n' ' ')"
go() { CUDA_VISIBLE_DEVICES=$1 $VP q73.py $P/solve.jsonl $P/ans.p$1.jsonl --ids $P/ids$1.txt --model qwen3 --mode think --n 1 --ctx 9216 --chunk 201 --until 05:30 > $P/ans.p$1.log 2>&1 && log "V75x part $1 done: $(wc -l < $P/ans.p$1.jsonl) answers" || log "V75x part $1 FAILED"; }
go 0 &
( until grep -qE '^[0-9]{2}-[0-9]{2} [0-9:]{5} V74 (done|FAILED)' ../status.log; do sleep 5; done; go 1 ) &
wait
log "V75x done"
