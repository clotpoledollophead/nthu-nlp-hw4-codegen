#!/bin/bash
# E207, second set: 68 more reworded tasks (102, 500, ... which style79 counts as original). Waits for run83.sh. Written with Claude.
cd "$(dirname "$0")" || exit 1; D=../v83; VP=../../.venv-vllm/bin/python; PY=../../.venv5/bin/python; export VAGUE_IDS=$D/ids2.txt
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a $D/run83.log ../status.log; }
while tmux has-session -t v83 2>/dev/null; do sleep 2; done
CUDA_VISIBLE_DEVICES="" $PY vague83.py short $D/short2_in.jsonl > $D/short2.log 2>&1
CUDA_VISIBLE_DEVICES=0 $VP q73.py $D/short2_in.jsonl $D/short2.jsonl --model qwen3 --mode nothink --n 1 --max 60 >> $D/short2.log 2>&1
CUDA_VISIBLE_DEVICES="" $PY vague83.py prep $D/short2.jsonl $D/in7b.jsonl $D/inqb.jsonl >> $D/short2.log 2>&1; say "run83b: $(wc -l < $D/inqb.jsonl) vague titles"
( CUDA_VISIBLE_DEVICES=0 $VP q73.py $D/in7b.jsonl $D/c7b.jsonl --model 7b --mode nothink --n 40 --max 512 > $D/c7b.log 2>&1
  CUDA_VISIBLE_DEVICES=0 $VP q82.py $D/inqb.jsonl $D/q3b.jsonl --model qwen3 > $D/q3b.log 2>&1 ) &
CUDA_VISIBLE_DEVICES=1 $VP q82.py $D/inqb.jsonl $D/q35b.jsonl --model qwen3.5 > $D/q35b.log 2>&1 & wait
for s in c7 q3 q35; do CUDA_VISIBLE_DEVICES="" $PY vague83.py eval $D/${s}b.jsonl $D/${s}b.json > $D/${s}b_eval.log 2>&1; done
say "run83b: done, $(cat $D/c7b.jsonl $D/q3b.jsonl $D/q35b.jsonl | wc -l) of $((3 * $(wc -l < $D/inqb.jsonl))) answers"
