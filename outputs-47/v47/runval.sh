#!/bin/bash
# E-val (12-22): test-style validation set (103 train + 31 dev, provided data only) run through the full V61 pipeline.
# Qwen3-8B rewrites the descriptions; the 1.5B LoRA is retrained in 5 folds so no train task is sampled by an adapter
# that saw it (dev tasks use the original train-only adapter); 7B shots never include the task itself.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python; V=../val63
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
q() { CUDA_VISIBLE_DEVICES=$1 $VP q47.py "${@:2}"; }
until grep -qE "^[0-9]{2}-[0-9]{2} [0-9:]{5} V63 done" ../status.log; do sleep 60; done
log "E-val start (rewrite 134 train/dev tasks + 5-fold LoRA + full V61 pipeline)"
# rewrite (GPU 0) while folds 0,2,4 train on GPU 1, then folds 1,3 on GPU 0
q 0 $V/rw_in.jsonl $V/rw_out.jsonl > $V/rw.log 2>&1 && \
  (for i in 1 3; do CUDA_VISIBLE_DEVICES=0 $PY sft47.py $V/sft_f$i --fold $i/5 > $V/sft_f$i.log 2>&1; done) &
(for i in 0 2 4; do CUDA_VISIBLE_DEVICES=1 $PY sft47.py $V/sft_f$i --fold $i/5 > $V/sft_f$i.log 2>&1; done) &
wait
$PY rewrite63v.py parse $V/rw_out.jsonl $V/rewrites.json --report > $V/rewrites.txt 2>&1
export HW4_VAL=$(realpath $V/rewrites.json)
# step 1 (folds on GPU 0) and step 2 seed 2026 (GPU 1), then step 2 seed 2027 (GPU 0)
(for i in 0 1 2 3 4; do CUDA_VISIBLE_DEVICES=0 $PY gen47.py step1 $V/s1_f$i.jsonl --seed 2026 --adapter $V/sft_f$i/best --ids $V/fold$i.txt > $V/s1_f$i.log 2>&1; done
 CUDA_VISIBLE_DEVICES=0 $PY gen47.py step1 $V/s1_dev.jsonl --seed 2026 --adapter sft/best --ids $V/devids.txt > $V/s1_dev.log 2>&1
 CUDA_VISIBLE_DEVICES=0 $PY gen47.py step2 $V/s2_2027.jsonl --seed 2027 > $V/s2_2027.log 2>&1) &
CUDA_VISIBLE_DEVICES=1 $PY gen47.py step2 $V/s2_2026.jsonl --seed 2026 > $V/s2_2026.log 2>&1 &
wait
cat $V/s1_f?.jsonl $V/s1_dev.jsonl > $V/s1.jsonl
$PY vote47.py route --dir $V > $V/route.log 2>&1
q 0 $V/q4_in.jsonl $V/q4_out.p0.jsonl --part 0/2 > $V/q4.p0.log 2>&1 &
q 1 $V/q4_in.jsonl $V/q4_out.p1.jsonl --part 1/2 > $V/q4.p1.log 2>&1 &
wait; cat $V/q4_out.p0.jsonl $V/q4_out.p1.jsonl > $V/q4_out.jsonl
$PY vote47.py prep5 --dir $V > $V/prep5.log 2>&1
q 0 $V/q5_in.jsonl $V/q5_out.p0.jsonl --part 0/2 --long > $V/q5.p0.log 2>&1 &
q 1 $V/q5_in.jsonl $V/q5_out.p1.jsonl --part 1/2 --long > $V/q5.p1.log 2>&1 &
wait; cat $V/q5_out.p0.jsonl $V/q5_out.p1.jsonl > $V/q5_out.jsonl
$PY vote47.py vote --dir $V --rules61 > $V/vote.log 2>&1
q 0 $V/q7_in.jsonl $V/q7_out.p0.jsonl --part 0/2 --long > $V/q7.p0.log 2>&1 &
q 1 $V/q7_in.jsonl $V/q7_out.p1.jsonl --part 1/2 --long > $V/q7.p1.log 2>&1 &
wait; cat $V/q7_out.p0.jsonl $V/q7_out.p1.jsonl > $V/q7_out.jsonl
$PY vote47.py final --dir $V --rules61 --json $V/final_v61.json > $V/final.log 2>&1
$PY score63v.py $V/final_v61.json > $V/score.log 2>&1
log "E-val done: $(grep -h 'routed\|dev 31' $V/route.log $V/vote.log $V/final.log | tr '\n' ' ') | $(grep -h '/' $V/score.log | head -2 | tr '\n' ' ')"
