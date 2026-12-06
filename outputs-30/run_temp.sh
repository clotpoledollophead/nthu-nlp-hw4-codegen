#!/bin/bash
# E67: V21's two models at lower sampling temperature (top-p/top-k off), several sampling seeds, 131 tasks.
# Usage: run_temp.sh <gpu>
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 \
       TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$1
JOBS=()
if [ "$1" = 0 ]; then
  for t in 0.7 0.4; do for s in 0 1 2 3; do
    JOBS+=("seed-coder-8b-T$t-s$s $M/Seed-Coder-8B-Instruct --inference-only --batch 2 --temperature $t --sample-seed $s"); done; done
else
  for t in 0.7 0.4; do for s in 0 1 2 3; do
    JOBS+=("coder-7b-T$t-s$s Qwen/Qwen2.5-Coder-7B-Instruct --inference-only --batch 2 --temperature $t --sample-seed $s"); done; done
fi
for job in "${JOBS[@]}"; do
  tag=${job%% *}
  echo "$(date -Is) START $tag (GPU $1)" >> $ROOT/outputs-30/status.log
  if python $OUT/bench21.py $job > $OUT/$tag.log 2>&1; then
    echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $ROOT/outputs-30/status.log
  else
    echo "$(date -Is) FAIL $tag (see $tag.log)" >> $ROOT/outputs-30/status.log
  fi
done
echo "$(date -Is) TEMP GPU $1 END" >> $ROOT/outputs-30/status.log
