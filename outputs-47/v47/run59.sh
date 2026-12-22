#!/bin/bash
# V59 = V58 + Qwen3 test-case repair: Qwen3 writes 5 tests per routed task from the description, candidates that differ
# on any test get a repair prompt showing those results as possibly wrong hints; vote with rules58; step-7 redo; final
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
q() { CUDA_VISIBLE_DEVICES=$1 $VP q47.py "${@:2}"; }
until grep -q "V58B done" ../status.log; do sleep 30; done
mkdir -p ../v59; log "V59 start (Qwen3 test-case repair on V58)"
$PY test59.py tests ../v52 ../v59 > ../v59/prep.log 2>&1
q 0 ../v59/t_in.jsonl ../v59/t_out.p1.jsonl --part 1/2 > ../v59/t.p1.log 2>&1 &
q 1 ../v59/t_in.jsonl ../v59/t_out.p0.jsonl --part 0/2 > ../v59/t.p0.log 2>&1 &
wait
cat ../v59/t_out.p0.jsonl ../v59/t_out.p1.jsonl > ../v59/t_out.jsonl
$PY test59.py repair ../v52 ../v59 >> ../v59/prep.log 2>&1
q 0 ../v59/q5_in.jsonl ../v59/q5_out.p1.jsonl --part 1/2 --long > ../v59/q5.p1.log 2>&1 &
q 1 ../v59/q5_in.jsonl ../v59/q5_out.p0.jsonl --part 0/2 --long > ../v59/q5.p0.log 2>&1 &
wait
cat ../v59/q5_out.p0.jsonl ../v59/q5_out.p1.jsonl > ../v59/q5_out.jsonl
for f in s1 s2_2026 s2_2027; do cp ../v52/$f.jsonl ../v59/; done
$PY vote47.py vote --dir ../v59 --rules58 > ../v59/vote.log 2>&1 && $PY extra48.py redo7 ../v58 ../v59 > ../v59/redo7.log 2>&1
if [ -s ../v59/q7_redo.jsonl ]; then
  q 0 ../v59/q7_redo.jsonl ../v59/q7_redo_out.jsonl --long > ../v59/q7.log 2>&1
  cat ../v59/q7_redo_out.jsonl >> ../v59/q7_out.jsonl
fi
$PY vote47.py final --dir ../v59 --rules58 --csv ../submission-v59.csv > ../v59/final.log 2>&1
log "V59 done: $(grep -h 'test prompts\|parsed tests\|dev 31\|changed\|replaced' ../v59/prep.log ../v59/vote.log ../v59/redo7.log ../v59/final.log | tr '\n' ' ')"
