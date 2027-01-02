#!/bin/bash
# V62 = V61 + brute-force oracle bonus (ALGO-style): Qwen3 writes 3 naive exhaustive implementations per contested task;
# a group equal to the oracle majority gets +30 votes (only where runner-up >= 0.2 x winner); step-7 redo; final
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
q() { CUDA_VISIBLE_DEVICES=$1 $VP q47.py "${@:2}"; }
log "V62 start (brute-force oracles, $(wc -l < ../v62/o_in.jsonl) contested tasks)"
q 0 ../v62/o_in.jsonl ../v62/o_out.p1.jsonl --part 1/2 > ../v62/o.p1.log 2>&1 &
q 1 ../v62/o_in.jsonl ../v62/o_out.p0.jsonl --part 0/2 > ../v62/o.p0.log 2>&1 &
wait
cat ../v62/o_out.p0.jsonl ../v62/o_out.p1.jsonl > ../v62/o_out.jsonl
for f in s1 s2_2026 s2_2027 q4_out q5_out; do cp ../v61/$f.jsonl ../v62/; done
$PY vote47.py vote --dir ../v62 --rules61 --oracle ../v62/o_out.jsonl > ../v62/vote.log 2>&1 && $PY extra48.py redo7 ../v61 ../v62 > ../v62/redo7.log 2>&1
if [ -s ../v62/q7_redo.jsonl ]; then
  q 0 ../v62/q7_redo.jsonl ../v62/q7_redo_out.jsonl --long > ../v62/q7.log 2>&1
  cat ../v62/q7_redo_out.jsonl >> ../v62/q7_out.jsonl
fi
$PY vote47.py final --dir ../v62 --rules61 --csv ../submission-v62.csv > ../v62/final.log 2>&1
log "V62 done: $(grep -h 'oracle\|changed\|replaced\|dev 31' ../v62/vote.log ../v62/redo7.log ../v62/final.log | tr '\n' ' ')"
