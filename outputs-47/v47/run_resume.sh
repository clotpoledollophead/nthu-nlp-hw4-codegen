#!/bin/bash
# After the 12-22 22:21 reboot: finish V65's step-7 checks (174 of 2524 left, all in part 0) and run the Qwen3.5 half of
# the P65 pilot (never started) on both GPUs in parallel; V64 / notebook smoke test wait for the log lines as before.
# GPU 0: V65 rest, then pilot rows 0::4.  GPU 1: pilot rows 1::2, then rows 2::4.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python; V=../v65; P=../p65
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
q() { CUDA_VISIBLE_DEVICES=$1 $VP q47.py $2 $3 --part $4 --model qwen3.5 "${@:6}" >> $5 2>&1; }
log "resume after reboot: V65 step 7 (174 left) + P65 Qwen3.5 half"
( q 1 $P/in.jsonl $P/q35.p1.jsonl 1/2 $P/q35.p1.log; q 1 $P/in.jsonl $P/q35.p0b.jsonl 2/4 $P/q35.p0b.log ) &
G1=$!
q 0 $V/q7_in.jsonl $V/q7_out.p0.jsonl 0/2 $V/q7_out.p0.log --long
( cat $V/q7_out.p0.jsonl $V/q7_out.p1.jsonl > $V/q7_out.jsonl
  $PY vote47.py final --dir $V --rules61 --csv ../submission-v65.csv > $V/final.log 2>&1
  log "V65 done: checks $(wc -l < $V/q7_out.jsonl)/2524 $(grep -h 'changed\|replaced\|dev 31' $V/vote.log $V/final.log | tr '\n' ' ')" ) &
q 0 $P/in.jsonl $P/q35.p0a.jsonl 0/4 $P/q35.p0a.log
wait
cat $P/q35.p0a.jsonl $P/q35.p0b.jsonl > $P/q35.p0.jsonl; cat $P/q35.p0.jsonl $P/q35.p1.jsonl > $P/q35.jsonl
export HW4_VAL=$(realpath ../val63/rewrites.json)
$PY p65.py score $P/q3.jsonl $P/q35.jsonl > $P/score.log 2>&1
$PY v66.py val > ../v66/val.log 2>&1
log "P65 done: samples for $(wc -l < $P/q35.jsonl)/165 prompts; $(grep -h 'asserts\|per task' $P/score.log | tr '\n' ' ') | V66 check: $(grep -h 'right' ../v66/val.log | tr '\n' ' ')"
