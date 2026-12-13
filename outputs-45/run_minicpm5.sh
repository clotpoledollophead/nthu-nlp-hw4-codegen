#!/bin/bash
# E97: MiniCPM5-2B (name 2B, counted 2.52B) frozen benchmark, same 131 tasks / prompt as E29; thinking off.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21; O=$ROOT/outputs-45
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=0
tag=minicpm5-2b
echo "$(date -Is) START E97 $tag (GPU 0, next to E96)" >> $O/status.log
if python $OUT/bench21.py $tag /workspace/hf_cache/models/MiniCPM5-2B --think-off > $O/$tag.log 2>&1; then
  echo "$(date -Is) DONE E97 $tag: $(tail -1 $O/$tag.log)" >> $O/status.log
else
  echo "$(date -Is) FAIL E97 $tag" >> $O/status.log
fi
