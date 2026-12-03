#!/bin/bash
# E37: benchmark candidate partners for Seed-Coder-8B on the 131 tasks once V21 has freed the GPUs.
# Usage: run_e36.sh <gpu> ; each GPU runs its own queue; each job waits for its download.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$1
if [ "$1" = 0 ]; then
  JOBS=("01-ai/Yi-Coder-9B-Chat|yi-coder-9b $M/Yi-Coder-9B-Chat --inference-only --batch 2"
        "Qwen/Qwen3-8B|qwen3-8b $M/Qwen3-8B --inference-only --batch 2 --think-off"
        "-|seed-coder-8b-t0.7 $M/Seed-Coder-8B-Instruct --inference-only --batch 2 --temperature 0.7 --top-p 0.95")
else
  JOBS=("-|seed-coder-8b-s1 $M/Seed-Coder-8B-Instruct --inference-only --batch 2 --sample-seed 1"
        "-|seed-coder-8b-nosys $M/Seed-Coder-8B-Instruct --inference-only --batch 2 --no-system"
        "-|seed-coder-8b-t1.2 $M/Seed-Coder-8B-Instruct --inference-only --batch 2 --temperature 1.2"
        "infly/OpenCoder-8B-Instruct|opencoder-8b $M/OpenCoder-8B-Instruct --inference-only --batch 2"
        "microsoft/NextCoder-7B|nextcoder-7b $M/NextCoder-7B --inference-only --batch 2")
fi
until grep -qE '^[0-9-]+ [0-9:]+ (DONE|FAIL)' $ROOT/outputs-v21/status.log; do sleep 30; done
for item in "${JOBS[@]}"; do
  repo=${item%%|*}; job=${item#*|}; tag=${job%% *}
  if [ "$repo" != "-" ]; then
    until grep -qE "$repo (DONE|FAIL)" $ROOT/tools/download2.log 2>/dev/null; do sleep 30; done
    if grep -q "$repo FAIL" $ROOT/tools/download2.log; then
      echo "$(date -Is) FAIL $tag (download failed)" >> $OUT/status.log; continue
    fi
  fi
  echo "$(date -Is) START $tag (GPU $1)" >> $OUT/status.log
  if python $OUT/bench21.py $job > $OUT/$tag.log 2>&1; then
    echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
  else
    echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log
  fi
done
