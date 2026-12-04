#!/bin/bash
# E41: CodeQwen1.5-7B again with --generic-tokenizer (transformers 5 maps its tokenizer to the wrong class).
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=0
tag=codeqwen1.5-7b
echo "$(date -Is) START $tag (GPU 0, generic tokenizer)" >> $OUT/status.log
if python $OUT/bench21.py $tag /workspace/hf_cache/models/CodeQwen1.5-7B-Chat --inference-only --batch 2 --generic-tokenizer > $OUT/$tag.log 2>&1; then
  echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
else echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log; fi
