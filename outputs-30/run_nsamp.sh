#!/bin/bash
# E64: extra 1 greedy + 8 sample sets (different sampling seeds) for V21's two models on the 131 tasks,
# to measure the voted score as a function of samples per model. Usage: run_nsamp.sh <gpu>
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 \
       TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$1
if [ "$1" = 0 ]; then
  JOBS=(); for s in 2 3 4 5 6; do JOBS+=("seed-coder-8b-s$s $M/Seed-Coder-8B-Instruct --inference-only --batch 2 --sample-seed $s"); done
else
  JOBS=(); for s in 0 1 2 3 4 5; do JOBS+=("coder-7b-s$s Qwen/Qwen2.5-Coder-7B-Instruct --inference-only --batch 2 --sample-seed $s"); done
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
echo "$(date -Is) GPU $1 END" >> $ROOT/outputs-30/status.log
