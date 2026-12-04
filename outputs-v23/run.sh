#!/bin/bash
# Runs NLP_HW4_NTHU_115065538-23.ipynb locally on both GPUs, reusing version 21's saved candidates
# (same models, prompts and seeds); outputs go to outputs-v23/. Usage: run.sh [smoke]
ROOT=/home/S115065538/nthu-nlp-hw4-codegen
OUT=$ROOT/outputs-v23
export PATH=$ROOT/.venv5/bin:$PATH CUDA_VISIBLE_DEVICES=0,1 HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 \
       HW4_DATA_DIR=$ROOT/data HW4_OUTPUT_DIR=$OUT TOKENIZERS_PARALLELISM=false \
       HW4_REUSE_RAW="$ROOT/outputs-v21/raw-21_{tag}_{split}.jsonl"
unset HW4_SMOKE HW4_MODEL_OVERRIDE HW4_MODEL_OVERRIDES
NAME=NLP_HW4_NTHU_115065538-23
if [ "$1" = smoke ]; then export HW4_SMOKE=1 HW4_OUTPUT_DIR=$OUT/smoke; mkdir -p $OUT/smoke; NAME=$NAME-smoke; fi
echo "$(date '+%F %T') START $1" | tee -a $OUT/status.log
if jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=-1 \
     --output-dir "$OUT" --output $NAME "$ROOT/NLP_HW4_NTHU_115065538-23.ipynb" > "$OUT/nbconvert$1.log" 2>&1; then
  echo "$(date '+%F %T') DONE $1" | tee -a $OUT/status.log
else
  echo "$(date '+%F %T') FAIL $1 (see outputs-v23/nbconvert$1.log)" | tee -a $OUT/status.log; exit 1
fi
