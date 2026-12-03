#!/bin/bash
# E32: pure inference (frozen model, no adapter) on test 600 + dev 31. Usage: run.sh <gpu> <tag> <hub id> [args]
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-23; GPU=$1; TAG=$2; shift 2
VENV=${VENV:-.venv}
export PATH=$ROOT/$VENV/bin:$PATH HF_HOME=/workspace/hf_cache TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$GPU
# wait until the GPU is free (other jobs use < 1 GB when idle)
until [ $(nvidia-smi -i $GPU --query-gpu=memory.used --format=csv,noheader,nounits) -lt 1000 ]; do sleep 20; done
echo "$(date -Is) START $TAG" >> $OUT/status.log
if python $OUT/infer23.py $TAG "$@" > $OUT/$TAG.log 2>&1; then
  echo "$(date -Is) DONE $TAG: $(tail -1 $OUT/$TAG.log)" >> $OUT/status.log
else
  echo "$(date -Is) FAIL $TAG (see $TAG.log)" >> $OUT/status.log
fi
