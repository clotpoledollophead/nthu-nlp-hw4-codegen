#!/bin/bash
# V61 = V60 + standalone_list_one (143): step-7 redo for the changed task after V60
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
until grep -q "V60 done" ../status.log; do sleep 30; done
$PY extra48.py redo7 ../v60 ../v61 > ../v61/redo7.log 2>&1
if [ -s ../v61/q7_redo.jsonl ]; then
  CUDA_VISIBLE_DEVICES=0 $VP q47.py ../v61/q7_redo.jsonl ../v61/q7_redo_out.jsonl --long > ../v61/q7.log 2>&1
  cat ../v61/q7_redo_out.jsonl >> ../v61/q7_out.jsonl
fi
$PY vote47.py final --dir ../v61 --rules61 --csv ../submission-v61.csv > ../v61/final.log 2>&1
log "V61 done: $(grep -h 'changed\|replaced\|dev 31' ../v61/vote.log ../v61/redo7.log ../v61/final.log | tr '\n' ' ')"
