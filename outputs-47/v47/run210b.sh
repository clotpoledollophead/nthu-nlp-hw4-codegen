#!/bin/bash
# E210, VibeThinker-3B part again on GPU $1 (its first start collided with V85 and was stopped). Start by hand when the GPU is free. Written with Claude.
cd "$(dirname "$0")" || exit 1; D=../e210; VP=../../.venv-vllm/bin/python; PY=../../.venv5/bin/python; G=${1:-0}; export HF_HUB_OFFLINE=1
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a $D/run210.log ../status.log; }
[ "$(nvidia-smi -i $G --query-gpu=memory.used --format=csv,noheader,nounits)" -lt 1000 ] || { say "run210b: GPU $G is in use, not started"; exit 1; }
say "run210b: vibe starts on GPU $G"
CUDA_VISIBLE_DEVICES=$G $VP q84.py $D/in.jsonl $D/vibe.jsonl --model vibe --think 16384 > $D/vibe.log 2>&1; say "run210b: vibe exit $?, $(cat $D/vibe.jsonl 2>/dev/null | wc -l) of $(wc -l < $D/in.jsonl) prompts"
CUDA_VISIBLE_DEVICES="" $PY clause82.py eval $D/vibe.jsonl $D/vibe.json > $D/vibe_eval.log 2>&1; CUDA_VISIBLE_DEVICES="" $PY eval84.py $D/vibe.json > $D/vibe_result.txt 2>&1; say "run210b: vibe scored | $(head -1 $D/vibe_result.txt)"
