#!/bin/bash
# V60 = V58b + rules60 (add_x_to_y, subset_either_way): step-7 redo for the changed tasks after V59
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
until grep -q "V59 done" ../status.log; do sleep 30; done
CUDA_VISIBLE_DEVICES=0 $VP q47.py ../v60/q7_redo.jsonl ../v60/q7_redo_out.jsonl --long > ../v60/q7.log 2>&1
cat ../v60/q7_redo_out.jsonl >> ../v60/q7_out.jsonl
$PY vote47.py final --dir ../v60 --rules60 --csv ../submission-v60.csv > ../v60/final.log 2>&1
log "V60 done: $(grep -h 'changed\|replaced\|dev 31' ../v60/vote.log ../v60/redo7.log ../v60/final.log | tr '\n' ' ')"
