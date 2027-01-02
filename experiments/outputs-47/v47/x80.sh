#!/bin/bash
# Two checks of the search step (V80) on the same 8 prompts, 8 programs each:
#   A (GPU 1, now): Qwen3.5-9B writes the programs.   B (GPU 0, when V80 is done): Qwen3-8B with another seed.
# Fixed before any result: V80 = Qwen3-8B, seed 2026, at least 4 of 8 programs agree. A and B only show how stable that is;
# A is the fallback (V82, same 4-of-8 rule) if V80 leaves 838 unchanged. Written with Claude.
cd "$(dirname "$0")" || exit 1; D=../v80; PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a $D/x80.log ../status.log; }
check() { CUDA_VISIBLE_DEVICES="" $PY search80.py eval $D/$1.jsonl $D/$1_outputs.jsonl > $D/$1_eval.log 2>&1; $PY apply80.py $D/$1_outputs.jsonl $D/$1.csv 8 > $D/$1_apply.log 2>&1; say "x80 $1: exit $? | $(tail -1 $D/$1_apply.log)"; }
say "x80: search step with Qwen3.5-9B on GPU 1 (fallback V82), then Qwen3-8B with seed 2027 on GPU 0"
( CUDA_VISIBLE_DEVICES=1 $VP q47.py $D/in.jsonl $D/q35.jsonl --model qwen3.5 > $D/q35.log 2>&1; check q35 ) &
( while ! grep -q "after80 V80: exit" $D/after80.log; do sleep 3; done
  CUDA_VISIBLE_DEVICES=0 $VP q47.py $D/in.jsonl $D/q3b.jsonl --seed 2027 > $D/q3b.log 2>&1; check q3b ) &
wait; say "x80 done"
