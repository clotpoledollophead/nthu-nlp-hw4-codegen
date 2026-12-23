#!/bin/bash
# E209, short version for the case that rule 1 fails: only the L0 prompts (103 train tasks, original wording, no examples) that are still missing, for the extra rule
# (reasoning models against the 7B). Same files, same settings; done ids are skipped. Written with Claude.
cd "$(dirname "$0")" || exit 1; D=../e209; VP=../../.venv-vllm/bin/python
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a $D/run209.log ../status.log; }
grep '"id": "L0|' $D/q.jsonl > $D/q0.jsonl; say "run209b: $(wc -l < $D/q0.jsonl) prompts without examples"
one() { until [ "$(nvidia-smi -i $1 --query-gpu=memory.used --format=csv,noheader,nounits)" -lt 1000 ]; do sleep 2; done
  CUDA_VISIBLE_DEVICES=$1 $VP q82.py $D/q0.jsonl $D/$2.jsonl --model $3 >> $D/$2.log 2>&1; say "run209b: $3 exit $?, $(wc -l < $D/$2.jsonl) answers in total"; }
one 0 a3 qwen3 & one 1 a35 qwen3.5 & wait; say "run209: all done"
