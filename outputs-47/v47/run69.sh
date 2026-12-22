#!/bin/bash
# V69 (see build69.py), after the pilot and V64 have released the GPUs: 7B on the 3 clarified prompts, Qwen3-8B (GPU 0) and
# Qwen3.5-9B (GPU 1) on the tasks they have not answered yet, self-repair, vote, step-7 checks for changed tasks, CSV.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python; V=../v69; mkdir -p $V; export HW4_CLARIFY=1
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
die() { log "V69 FAILED: $1"; exit 1; }
until grep -qE '^[0-9]{2}-[0-9]{2} [0-9:]{5} V64 done' ../status.log; do sleep 10; done
$PY build69.py ids > $V/build.log 2>&1 || die ids
CUDA_VISIBLE_DEVICES=0 $PY gen47.py step2 $V/s2_2026_new.jsonl --seed 2026 --ids $V/clar_ids.txt > $V/s2a.log 2>&1 &
CUDA_VISIBLE_DEVICES=1 $PY gen47.py step2 $V/s2_2027_new.jsonl --seed 2027 --ids $V/clar_ids.txt > $V/s2b.log 2>&1 &
wait
$PY build69.py route >> $V/build.log 2>&1 || die route
CUDA_VISIBLE_DEVICES=1 $VP q47.py $V/q35_new_in.jsonl $V/q35_new_out.jsonl --model qwen3.5 > $V/q35.log 2>&1 &
Q35=$!
CUDA_VISIBLE_DEVICES=0 $VP q47.py $V/q4_new_in.jsonl $V/q4_new_out.jsonl > $V/q4.log 2>&1
$PY build69.py prep5 >> $V/build.log 2>&1 || die prep5
CUDA_VISIBLE_DEVICES=0 $VP q47.py $V/q5_new_in.jsonl $V/q5_new_out.jsonl --long > $V/q5.log 2>&1
$PY build69.py merge5 >> $V/build.log 2>&1 || die merge5
wait $Q35
$PY build69.py merge35 >> $V/build.log 2>&1 || die merge35
$PY vote47.py vote --dir $V --rules69 --no-s1 --num35 $V/q35.jsonl > $V/vote.log 2>&1 || die vote
$PY build69.py redo7 >> $V/build.log 2>&1 || die redo7
CUDA_VISIBLE_DEVICES=0 $VP q47.py $V/q7_redo.jsonl $V/q7_redo_out.jsonl --long > $V/q7.log 2>&1
[ "$(wc -l < $V/q7_redo_out.jsonl)" = "$(wc -l < $V/q7_redo.jsonl)" ] || die "step 7 incomplete"
cat $V/q7_redo_out.jsonl >> $V/q7_out.jsonl
$PY vote47.py final --dir $V --rules69 --csv ../submission-v69.csv > $V/final.log 2>&1 || die final
log "V69 done: $(grep -h 'dev 31\|replaced\|routed ' $V/build.log $V/vote.log $V/final.log | tr '\n' ' ')"
