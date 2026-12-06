#!/bin/bash
# E49: NVIDIA Nemotron 3.5 Bolt E4B (Gemma-4 based) on the 131 tasks. Usage: run_bolt.sh <gpu> <tag> [bench21 args]
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21; M=/workspace/hf_cache/models/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
gpu=$1; tag=$2; shift 2
echo "$(date -Is) START $tag (GPU $gpu) $*" >> $OUT/status.log
if python $OUT/bench21.py $tag $M --inference-only "$@" > $OUT/$tag.log 2>&1; then
  echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
else
  echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log
fi
