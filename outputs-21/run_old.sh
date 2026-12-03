#!/bin/bash
# E29 retry: models that do not load under transformers 5.17 run in .venv (transformers 4.47).
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21
export PATH=$ROOT/.venv/bin:$PATH HF_HOME=/workspace/hf_cache TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=1
LOCAL=$HOME/.cache/huggingface/hub
JOBS=(
      "opencoder-1.5b infly/OpenCoder-1.5B-Instruct --trust"
      "yi-coder-1.5b 01-ai/Yi-Coder-1.5B-Chat")
for job in "${JOBS[@]}"; do
  tag=${job%% *}
  echo "$(date -Is) START $tag (.venv)" >> $OUT/status.log
  if python $OUT/bench21.py $job > $OUT/$tag.log 2>&1; then
    echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
  else
    echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log
  fi
done
