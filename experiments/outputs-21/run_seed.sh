#!/bin/bash
# E34: once the parallel download of Seed-Coder-8B-Instruct finishes, benchmark it on the 131 tasks (GPU 1).
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=1
until grep -qE 'SEED (DONE|FAIL)' $ROOT/tools/download.log; do sleep 30; done
if grep -q 'SEED FAIL' $ROOT/tools/download.log; then
  echo "$(date -Is) FAIL seed-coder-8b (download failed)" >> $OUT/status.log; exit 1
fi
tag=seed-coder-8b
echo "$(date -Is) START $tag" >> $OUT/status.log
if python $OUT/bench21.py $tag /workspace/hf_cache/models/Seed-Coder-8B-Instruct --inference-only --batch 2 > $OUT/$tag.log 2>&1; then
  echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
else
  echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log
fi
