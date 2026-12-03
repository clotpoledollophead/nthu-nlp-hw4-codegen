#!/bin/bash
# E29 addendum: Qwen3-1.7B (allowed by its nominal size). Waits for the E31 runs to free GPU 1.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21
until [ $(grep -cE '(DONE|FAIL) qwen-coder-1.5b-(passk|unlikely)' $ROOT/outputs-22/status.log) -ge 2 ]; do sleep 30; done
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=1
tag=qwen3-1.7b
echo "$(date -Is) START $tag" >> $OUT/status.log
if python $OUT/bench21.py $tag Qwen/Qwen3-1.7B --think-off > $OUT/$tag.log 2>&1; then
  echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
else
  echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log
fi
