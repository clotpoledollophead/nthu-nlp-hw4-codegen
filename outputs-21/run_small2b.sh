#!/bin/bash
# E35 split: SFT model on GPU 0; record the GPU 1 VerlTool run's result once its (orphaned) process exits.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache TOKENIZERS_PARALLELISM=false
( while kill -0 2089259 2>/dev/null; do sleep 10; done
  t=verltool-acecoder-grpo-1.5b
  if [ -f $OUT/results-21_$t.json ] && grep -q 'dev vote' $OUT/$t.log; then
    echo "$(date -Is) DONE $t: $(tail -1 $OUT/$t.log)" >> $OUT/status.log
  else echo "$(date -Is) FAIL $t (see $t.log)" >> $OUT/status.log; fi ) &
tag=qwen-1.5b-coder-sft-v1
echo "$(date -Is) START $tag (GPU 0)" >> $OUT/status.log
if CUDA_VISIBLE_DEVICES=0 python $OUT/bench21.py $tag $M/qwen-1.5b-coder-sft-v1-merged > $OUT/$tag.log 2>&1; then
  echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
else
  echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log
fi
wait
