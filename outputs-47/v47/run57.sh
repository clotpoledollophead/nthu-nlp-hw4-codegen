#!/bin/bash
# V57 = V49 (12k thinking for cut step-4 samples) + V52 (second self-repair round), both GPUs
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
q() { CUDA_VISIBLE_DEVICES=$1 $VP q47.py "${@:2}"; }
mkdir -p ../v57
log "V57 start (round-2 repair on V49)"
$PY extra48.py round2 ../v49 ../v57 > ../v57/prep.log 2>&1
for f in s1 s2_2026 s2_2027; do cp ../v49/$f.jsonl ../v57/; done
q 0 ../v57/q5_in.jsonl ../v57/q5_out.p1.jsonl --part 1/2 --long > ../v57/q5.p1.log 2>&1 &
q 1 ../v57/q5_in.jsonl ../v57/q5_out.p0.jsonl --part 0/2 --long > ../v57/q5.p0.log 2>&1 &
wait
cat ../v57/q5_out.p0.jsonl ../v57/q5_out.p1.jsonl > ../v57/q5_out.jsonl
$PY vote47.py vote --dir ../v57 > ../v57/vote.log 2>&1 && $PY extra48.py redo7 ../v49 ../v57 > ../v57/redo7.log 2>&1
if [ -s ../v57/q7_redo.jsonl ]; then
  q 0 ../v57/q7_redo.jsonl ../v57/q7_redo_out.jsonl --long > ../v57/q7.log 2>&1
  cat ../v57/q7_redo_out.jsonl >> ../v57/q7_out.jsonl
fi
$PY vote47.py final --dir ../v57 --csv ../submission-v57.csv > ../v57/final.log 2>&1
log "V57 done: $(grep -h 'round-2\|dev 31\|changed\|replaced' ../v57/prep.log ../v57/vote.log ../v57/redo7.log ../v57/final.log | tr '\n' ' ')"
