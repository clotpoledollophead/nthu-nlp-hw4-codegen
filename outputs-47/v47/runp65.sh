#!/bin/bash
# P65: Qwen3.5-9B pilot (after E198). Same step-4 prompts, thinking, n=4, seed 2026, think 6144, for Qwen3-8B and
# Qwen3.5-9B on the 134 E198 tasks (test-style) + 31 dev tasks (original); score every sample against real answers.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python; P=../p65
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
# the 11:44 failed E198 attempt left one "E-val done" line; wait for the second (real) one
until [ "$(grep -cE '^[0-9]{2}-[0-9]{2} [0-9:]{5} E-val done' ../status.log)" -ge 2 ]; do sleep 60; done
export HW4_VAL=$(realpath ../val63/rewrites.json)
log "P65 start (Qwen3.5-9B pilot vs Qwen3-8B, 165 prompts x 4)"
$PY p65.py prep $P/in.jsonl > $P/prep.log 2>&1
run() {  # $1 model, $2 tag, extra args
  CUDA_VISIBLE_DEVICES=0 $VP q47.py $P/in.jsonl $P/$2.p0.jsonl --part 0/2 --model $1 "${@:3}" > $P/$2.p0.log 2>&1 &
  CUDA_VISIBLE_DEVICES=1 $VP q47.py $P/in.jsonl $P/$2.p1.jsonl --part 1/2 --model $1 "${@:3}" > $P/$2.p1.log 2>&1 &
  wait
}
run qwen3 q3
run qwen3.5 q35
n=$(cat $P/q35.p0.jsonl $P/q35.p1.jsonl 2>/dev/null | wc -l)
if [ "$n" -lt 165 ]; then  # hybrid model: retry without prefix caching (resumes the done ids)
  log "P65: Qwen3.5 gave $n/165 with prefix caching, retrying without"
  run qwen3.5 q35 --no-prefix
fi
cat $P/q3.p0.jsonl $P/q3.p1.jsonl > $P/q3.jsonl; cat $P/q35.p0.jsonl $P/q35.p1.jsonl > $P/q35.jsonl
$PY p65.py score $P/q3.jsonl $P/q35.jsonl > $P/score.log 2>&1
log "P65 done: $(grep -h 'asserts\|per task' $P/score.log | tr '\n' ' ')"
