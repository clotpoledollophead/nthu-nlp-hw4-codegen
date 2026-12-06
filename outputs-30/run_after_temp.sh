#!/bin/bash
# After E67: E69 confidence scoring of all saved answer sets and E70 beam-search anchors. Usage: run_after_temp.sh <gpu>
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; OUT=$ROOT/outputs-30; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 \
       TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$1
SETS="seed-coder-8b seed-coder-8b-s1 seed-coder-8b-s2 seed-coder-8b-s3 seed-coder-8b-s4 seed-coder-8b-s5 seed-coder-8b-s6
      coder-7b-s0 coder-7b-s1 coder-7b-s2 coder-7b-s3 coder-7b-s4 coder-7b-s5"
for t in 0.7 0.4; do for s in 0 1 2 3; do SETS="$SETS seed-coder-8b-T$t-s$s coder-7b-T$t-s$s"; done; done
step() {  # step <tag> <command...>
  echo "$(date -Is) START $1 (GPU $GPU)" >> $OUT/status.log
  if "${@:2}" > $OUT/$1.log 2>&1; then echo "$(date -Is) DONE $1: $(tail -1 $OUT/$1.log)" >> $OUT/status.log
  else echo "$(date -Is) FAIL $1 (see outputs-30/$1.log)" >> $OUT/status.log; fi
}
GPU=$1
until grep -q "TEMP GPU $1 END" $OUT/status.log; do sleep 30; done
if [ "$1" = 1 ]; then
  step beam-coder-7b python $O21/bench21.py coder-7b-beam8 Qwen/Qwen2.5-Coder-7B-Instruct --inference-only --batch 2 --beams 8
  until grep -q "TEMP GPU 0 END" $OUT/status.log; do sleep 30; done
  step conf-coder-7b python $OUT/conf30.py coder-7b $SETS
else
  step conf-seed-coder-8b python $OUT/conf30.py seed-coder-8b $SETS
  step beam-seed-coder-8b python $O21/bench21.py seed-coder-8b-beam8 $M/Seed-Coder-8B-Instruct --inference-only --batch 2 --beams 8
fi
echo "$(date -Is) AFTER GPU $1 END" >> $OUT/status.log
