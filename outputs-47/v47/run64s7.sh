#!/bin/bash
# V64 step-7 checks for the one changed task (MBPP/534), with Qwen3-8B, after V65 and P65 free the GPUs; rewrite the CSV
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
until [ "$(grep -cE '^[0-9]{2}-[0-9]{2} [0-9:]{5} P65 done' ../status.log)" -ge 2 ]; do sleep 60; done
CUDA_VISIBLE_DEVICES=0 $VP q47.py ../v64/q7_redo.jsonl ../v64/q7_redo_out.jsonl --long > ../v64/q7.log 2>&1
cat ../v64/q7_redo_out.jsonl >> ../v64/q7_out.jsonl
$PY vote47.py final --dir ../v64 --rules64 --csv ../submission-v64.csv > ../v64/final.log 2>&1
log "V64 done: $(grep -h 'replaced\|dev 31' ../v64/final.log | tr '\n' ' ')"
