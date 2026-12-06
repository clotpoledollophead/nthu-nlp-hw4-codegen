#!/bin/bash
# Runs NLP_HW4_NTHU_115065538-24.ipynb locally, reusing version 21's saved candidates (same models, prompts, seeds);
# outputs go to outputs-v24/. Usage: run.sh [smoke]   (GPUs from CUDA_VISIBLE_DEVICES, default 0,1)
ROOT=/home/S115065538/nthu-nlp-hw4-codegen
OUT=$ROOT/outputs-v24
export PATH=$ROOT/.venv5/bin:$PATH CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0,1} HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 \
       HW4_DATA_DIR=$ROOT/data HW4_OUTPUT_DIR=$OUT TOKENIZERS_PARALLELISM=false \
       HW4_REUSE_RAW="$ROOT/outputs-v21/raw-21_{tag}_{split}.jsonl"
unset HW4_SMOKE HW4_MODEL_OVERRIDE
NAME=NLP_HW4_NTHU_115065538-24
if [ "$1" = smoke ]; then
  # Tiny stand-in models, 4 tasks + the 2 test tasks whose version 21 answers all fail (exercises the repair).
  export HW4_SMOKE=1 HW4_OUTPUT_DIR=$OUT/smoke HW4_SMOKE_TASKS=MBPP/252,MBPP/363
  export HW4_MODEL_OVERRIDES='["Qwen/Qwen2.5-0.5B-Instruct", "Qwen/Qwen2.5-0.5B-Instruct"]'
  unset HW4_REUSE_RAW; mkdir -p $OUT/smoke; NAME=$NAME-smoke
else
  unset HW4_MODEL_OVERRIDES
fi
echo "$(date '+%F %T') START $1" | tee -a $OUT/status.log
if jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=-1 \
     --output-dir "$OUT" --output $NAME "$ROOT/NLP_HW4_NTHU_115065538-24.ipynb" > "$OUT/nbconvert$1.log" 2>&1; then
  echo "$(date '+%F %T') DONE $1" | tee -a $OUT/status.log
else
  echo "$(date '+%F %T') FAIL $1 (see outputs-v24/nbconvert$1.log)" | tee -a $OUT/status.log; exit 1
fi
