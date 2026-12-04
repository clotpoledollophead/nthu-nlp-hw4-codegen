#!/bin/bash
# E40: hard prompt search for Seed-Coder-8B (inference only). Usage: run_e40.sh <gpu>; waits for the GLM runs (E39).
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21; M=/workspace/hf_cache/models/Seed-Coder-8B-Instruct
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$1
if [ "$1" = 0 ]; then
  JOBS=("sp-edge --system edge" "sp-style --system style" "sp-literal --system literal"
        "fs-0 --n-shots 0" "fs-1 --n-shots 1" "fs-seed1 --shot-seed 1")
else
  JOBS=("sp-expert --system expert" "sp-minimal --system minimal" "sp-full --system full"
        "fs-5 --n-shots 5" "fs-seed2 --shot-seed 2")
fi
until [ $(grep -cE '(DONE|FAIL) glm-4-9b' $OUT/status.log) -ge 2 ]; do sleep 30; done
for job in "${JOBS[@]}"; do
  tag=seed-${job%% *}; extra=${job#* }
  echo "$(date -Is) START $tag (GPU $1)" >> $OUT/status.log
  if python $OUT/bench21.py $tag $M --inference-only --batch 2 $extra > $OUT/$tag.log 2>&1; then
    echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
  else
    echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log
  fi
done
echo "$(date -Is) E40 QUEUE $1 END" >> $OUT/status.log
