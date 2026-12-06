#!/bin/bash
# E66: run repair30.py for one model once that GPU's E64 queue has ended. Usage: run_repair.sh <gpu> <tag>
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-30
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 \
       TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$1
until grep -q "GPU $1 END" $OUT/status.log; do sleep 30; done
echo "$(date -Is) START repair $2 (GPU $1)" >> $OUT/status.log
if python $OUT/repair30.py $2 > $OUT/repair30_$2.log 2>&1; then
  echo "$(date -Is) DONE repair $2" >> $OUT/status.log
else
  echo "$(date -Is) FAIL repair $2" >> $OUT/status.log
fi
