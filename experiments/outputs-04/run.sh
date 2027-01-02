#!/bin/bash
# Runs NLP_HW4_NTHU_115065538-4.ipynb locally on both GPUs; outputs go to outputs-4/.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen
OUT=$ROOT/outputs-4
export PATH=$ROOT/.venv5/bin:$PATH CUDA_VISIBLE_DEVICES=0,1 HF_HOME=/workspace/hf_cache \
       HW4_DATA_DIR=$ROOT/data HW4_OUTPUT_DIR=$OUT TOKENIZERS_PARALLELISM=false
unset HW4_SMOKE HW4_MODEL_OVERRIDE HW4_MODEL_OVERRIDES
export HW4_REUSE_RAW="{\"coder-7b\": \"$ROOT/outputs-3\"}"  # 7B settings are identical to version 3
echo "$(date '+%F %T') START" | tee -a $OUT/status.log
if jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=-1 \
     --output-dir "$OUT" --output NLP_HW4_NTHU_115065538-4 "$ROOT/NLP_HW4_NTHU_115065538-4.ipynb" \
     > "$OUT/nbconvert.log" 2>&1; then
  echo "$(date '+%F %T') DONE" | tee -a $OUT/status.log
else
  echo "$(date '+%F %T') FAIL (see outputs-4/nbconvert.log)" | tee -a $OUT/status.log
fi
