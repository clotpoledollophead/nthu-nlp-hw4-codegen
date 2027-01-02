#!/bin/bash
# E30: GRPO + LoRA (RLVR). Usage: run.sh <gpu> <tag> <hub id> [extra args]
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; GPU=$1; TAG=$2; MODEL=$3; shift 3
OUT=$ROOT/outputs-22/$TAG; mkdir -p $OUT
export PATH=$ROOT/.venv/bin:$PATH HF_HOME=/workspace/hf_cache TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$GPU
echo "$(date -Is) START $TAG" >> $ROOT/outputs-22/status.log
if python $ROOT/outputs-22/grpo22.py --model $MODEL --out $OUT "$@" > $OUT/train.log 2>&1; then
  echo "$(date -Is) DONE $TAG" >> $ROOT/outputs-22/status.log
else
  echo "$(date -Is) FAIL $TAG (see $TAG/train.log)" >> $ROOT/outputs-22/status.log
fi
