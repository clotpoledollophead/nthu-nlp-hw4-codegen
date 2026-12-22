#!/bin/bash
# V58 / V58b: V52 + rules58 (V58b adds the similar-indices rule); step-7 redo for the changed tasks after V57 frees the GPUs
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
until grep -q "V57 done" ../status.log; do sleep 30; done
CUDA_VISIBLE_DEVICES=0 $VP q47.py ../v58/q7_redo.jsonl ../v58/q7_redo_out.jsonl --long > ../v58/q7.log 2>&1 &
CUDA_VISIBLE_DEVICES=1 $VP q47.py ../v58b/q7_redo.jsonl ../v58b/q7_redo_out.jsonl --long > ../v58b/q7.log 2>&1 &
wait
for v in v58 v58b; do
  cat ../$v/q7_redo_out.jsonl >> ../$v/q7_out.jsonl
  $PY vote47.py final --dir ../$v --$( [ $v = v58 ] && echo rules58 || echo rules58b ) --csv ../submission-$v.csv > ../$v/final.log 2>&1
  log "${v^^} done: $(grep -h 'changed\|replaced\|dev 31' ../$v/vote.log ../$v/redo7.log ../$v/final.log | tr '\n' ' ')"
done
