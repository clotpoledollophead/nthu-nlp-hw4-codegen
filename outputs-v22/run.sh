#!/bin/bash
# Runs NLP_HW4_NTHU_115065538-22.ipynb locally on GPU 0 (GPU 1 is busy); outputs go to outputs-v22/.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen
OUT=$ROOT/outputs-v22
export PATH=$ROOT/.venv5/bin:$PATH CUDA_VISIBLE_DEVICES=0 HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 \
       HW4_DATA_DIR=$ROOT/data HW4_OUTPUT_DIR=$OUT TOKENIZERS_PARALLELISM=false
unset HW4_SMOKE HW4_MODEL_OVERRIDE HW4_MODEL_OVERRIDES
echo "$(date '+%F %T') START" | tee -a $OUT/status.log
if jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=-1 \
     --output-dir "$OUT" --output NLP_HW4_NTHU_115065538-22 "$ROOT/NLP_HW4_NTHU_115065538-22.ipynb" \
     > "$OUT/nbconvert.log" 2>&1; then
  echo "$(date '+%F %T') DONE" | tee -a $OUT/status.log
else
  echo "$(date '+%F %T') FAIL (see outputs-v22/nbconvert.log)" | tee -a $OUT/status.log
fi
