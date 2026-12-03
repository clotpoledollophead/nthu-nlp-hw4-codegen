#!/bin/bash
# E34: once AceCoder-7B is downloaded (and the Seed-Coder benchmark has left GPU 1), benchmark it on the 131 tasks.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=1
until grep -qE 'ACECODER (DONE|FAIL)' $ROOT/tools/download.log; do sleep 30; done
if grep -q 'ACECODER FAIL' $ROOT/tools/download.log; then
  echo "$(date -Is) FAIL acecoder-7b (download failed)" >> $OUT/status.log; exit 1
fi
until grep -qE '(DONE|FAIL) seed-coder-8b' $OUT/status.log; do sleep 30; done
tag=acecoder-7b
echo "$(date -Is) START $tag" >> $OUT/status.log
if python $OUT/bench21.py $tag /workspace/hf_cache/models/AceCoder-Qwen2.5-Coder-7B-Ins-Rule --inference-only --batch 2 > $OUT/$tag.log 2>&1; then
  echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
else
  echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log
fi
