#!/bin/bash
# V63 = V61 + targeted resampling: 12 extra Qwen3 candidates (prompts A/B, --think 8192, seed 2027) on the 112 contested
# tasks, each self-repaired (step 5); vote with the task's Qwen3 total split over all its Qwen3 candidates; step-7 redo
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
q() { CUDA_VISIBLE_DEVICES=$1 $VP q47.py "${@:2}"; }
log "V63 start (targeted resampling, 112 contested tasks x 12)"
q 0 ../v63/x4_in.jsonl ../v63/x4_out.p0.jsonl --part 0/2 --think 8192 --seed 2027 > ../v63/x4.p0.log 2>&1 &
q 1 ../v63/x4_in.jsonl ../v63/x4_out.p1.jsonl --part 1/2 --think 8192 --seed 2027 > ../v63/x4.p1.log 2>&1 &
wait
cat ../v63/x4_out.p0.jsonl ../v63/x4_out.p1.jsonl > ../v63/x4_out.jsonl
$PY gen63.py prep5 ../v63/x4_out.jsonl ../v63/x5_in.jsonl > ../v63/prep5.log 2>&1
q 0 ../v63/x5_in.jsonl ../v63/x5_out.p0.jsonl --part 0/2 --long --seed 2027 > ../v63/x5.p0.log 2>&1 &
q 1 ../v63/x5_in.jsonl ../v63/x5_out.p1.jsonl --part 1/2 --long --seed 2027 > ../v63/x5.p1.log 2>&1 &
wait
cat ../v63/x5_out.p0.jsonl ../v63/x5_out.p1.jsonl > ../v63/x5_out.jsonl
for f in s1 s2_2026 s2_2027 q4_out q5_out; do cp ../v61/$f.jsonl ../v63/; done
$PY vote47.py vote --dir ../v63 --rules61 --extra ../v63 > ../v63/vote.log 2>&1 && $PY extra48.py redo7 ../v61 ../v63 > ../v63/redo7.log 2>&1
if [ -s ../v63/q7_redo.jsonl ]; then
  q 0 ../v63/q7_redo.jsonl ../v63/q7_redo_out.jsonl --long > ../v63/q7.log 2>&1
  cat ../v63/q7_redo_out.jsonl >> ../v63/q7_out.jsonl
fi
$PY vote47.py final --dir ../v63 --rules61 --csv ../submission-v63.csv > ../v63/final.log 2>&1
log "V63 done: $(grep -h 'changed\|replaced\|dev 31' ../v63/vote.log ../v63/redo7.log ../v63/final.log | tr '\n' ' ')"
