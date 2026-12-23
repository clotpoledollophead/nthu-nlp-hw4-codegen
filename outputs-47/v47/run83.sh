#!/bin/bash
# E207: the three models answer the vague versions of the reworded test tasks (245 + 68). 7B: 40 samples, Qwen3-8B and Qwen3.5-9B: 4 thinking answers; the tasks that matter first. Written with Claude.
cd "$(dirname "$0")" || exit 1; D=../v83; VP=../../.venv-vllm/bin/python; PY=../../.venv5/bin/python
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a $D/run83.log ../status.log; }
say "run83: started"
( export VAGUE_IDS=$D/ids2.txt
  CUDA_VISIBLE_DEVICES="" $PY vague83.py short $D/short2_in.jsonl > $D/short2.log 2>&1
  CUDA_VISIBLE_DEVICES=0 $VP q73.py $D/short2_in.jsonl $D/short2.jsonl --model qwen3 --mode nothink --n 1 --max 60 >> $D/short2.log 2>&1
  CUDA_VISIBLE_DEVICES="" $PY vague83.py prep $D/short2.jsonl $D/in7b.jsonl $D/inqb.jsonl >> $D/short2.log 2>&1
  cat $D/in7.jsonl $D/in7b.jsonl > $D/in7_all.jsonl; CUDA_VISIBLE_DEVICES="" $PY order83.py $D/inq_all.tmp $D/inq.jsonl $D/inqb.jsonl >> $D/short2.log 2>&1; mv $D/inq_all.tmp $D/inq_all.jsonl; say "run83: $(wc -l < $D/inq_all.jsonl) vague titles"
  CUDA_VISIBLE_DEVICES=0 $VP q73.py $D/in7_all.jsonl $D/c7.jsonl --model 7b --mode nothink --n 40 --max 512 > $D/c7.log 2>&1; say "run83: 7B done, $(wc -l < $D/c7.jsonl) tasks"
  CUDA_VISIBLE_DEVICES=0 $VP q82.py $D/inq_all.jsonl $D/q3.jsonl --model qwen3 > $D/q3.log 2>&1; say "run83: Qwen3-8B done, $(wc -l < $D/q3.jsonl) tasks" ) &
( CUDA_VISIBLE_DEVICES=1 $VP q82.py $D/inq_a.jsonl $D/q35.jsonl --model qwen3.5 --limit 64 > $D/q35.log 2>&1; say "run83: Qwen3.5-9B first part done, $(wc -l < $D/q35.jsonl) tasks"
  until [ -f $D/inq_all.jsonl ]; do sleep 3; done; CUDA_VISIBLE_DEVICES=1 $VP q82.py $D/inq_all.jsonl $D/q35.jsonl --model qwen3.5 > $D/q35b.log 2>&1; say "run83: Qwen3.5-9B done, $(wc -l < $D/q35.jsonl) tasks" ) &
wait; say "run83: all done"
