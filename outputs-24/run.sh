#!/bin/bash
# E33: LoRA SFT of Yi-Coder-1.5B-Chat. Usage: run.sh <gpu> <arm> [args]
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; D=$ROOT/outputs-24; GPU=$1; ARM=$2; shift 2
export PATH=$ROOT/.venv/bin:$PATH HF_HOME=/workspace/hf_cache TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$GPU
mkdir -p $D/$ARM
echo "$(date -Is) START $ARM" >> $D/status.log
if python $D/sft24.py $ARM "$@" > $D/$ARM/train.log 2>&1; then
  echo "$(date -Is) DONE $ARM" >> $D/status.log
else
  echo "$(date -Is) FAIL $ARM (see $ARM/train.log)" >> $D/status.log
fi
