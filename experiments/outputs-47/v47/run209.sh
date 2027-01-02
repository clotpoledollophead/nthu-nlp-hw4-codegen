#!/bin/bash
# E209: the models see the course's own exact descriptions of similar exercises. Takes over each GPU after E207's second batch (its remaining part cannot change the
# decision: following the thinking models makes the validation worse, 115 -> 111). GPU 1: 7B, then Qwen3.5-9B; GPU 0: Qwen3-8B. Written with Claude.
cd "$(dirname "$0")" || exit 1; D=../e209; VP=../../.venv-vllm/bin/python
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a $D/run209.log ../status.log; }
take() { # GPU, E207's answer file, tasks to wait for, command line of my own E207 process
  until [ "$(wc -l < $2)" -ge $3 ] || ! pgrep -f "$4" > /dev/null; do sleep 2; done
  P=$(pgrep -f "$4"); K=$(for p in $P; do pgrep -P $p; done); [ -n "$P" ] && kill $P; sleep 6; [ -n "$K" ] && kill $K 2> /dev/null
  until [ "$(nvidia-smi -i $1 --query-gpu=memory.used --format=csv,noheader,nounits)" -lt 1000 ]; do sleep 2; done; say "run209: GPU $1 free, E207 stopped at $(wc -l < $2) tasks"; }
say "run209: started, waiting for E207's second batches"
( take 1 ../v83/q35.jsonl 128 "q82.py ../v83/inq_all.jsonl ../v83/q35.jsonl"
  CUDA_VISIBLE_DEVICES=1 $VP q73.py $D/c7.jsonl $D/a7.jsonl --model 7b --mode nothink --n 20 --max 512 --ctx 6144 > $D/a7.log 2>&1; say "run209: 7B done, $(wc -l < $D/a7.jsonl) prompts"
  CUDA_VISIBLE_DEVICES=1 $VP q82.py $D/q.jsonl $D/a35.jsonl --model qwen3.5 > $D/a35.log 2>&1; say "run209: Qwen3.5-9B done, $(wc -l < $D/a35.jsonl) prompts" ) &
( take 0 ../v83/q3.jsonl 128 "q82.py ../v83/inq_all.jsonl ../v83/q3.jsonl"
  CUDA_VISIBLE_DEVICES=0 $VP q82.py $D/q.jsonl $D/a3.jsonl --model qwen3 > $D/a3.log 2>&1; say "run209: Qwen3-8B done, $(wc -l < $D/a3.jsonl) prompts" ) &
wait; say "run209: all done"
