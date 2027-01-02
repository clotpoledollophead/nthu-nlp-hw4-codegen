#!/bin/bash
# E34: benchmark public fine-tuned <=10B code models (inference only) on the 131 assignment MBPP tasks, GPU 1.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=1
JOBS=("seed-coder-8b ByteDance-Seed/Seed-Coder-8B-Instruct --inference-only --batch 2"
      "acecoder-7b TIGER-Lab/AceCoder-Qwen2.5-Coder-7B-Ins-Rule --inference-only --batch 2")
for job in "${JOBS[@]}"; do
  tag=${job%% *}
  echo "$(date -Is) START $tag" >> $OUT/status.log
  if python $OUT/bench21.py $job > $OUT/$tag.log 2>&1; then
    echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
  else
    echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log
  fi
done
