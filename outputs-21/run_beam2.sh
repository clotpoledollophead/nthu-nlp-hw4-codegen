#!/bin/bash
# E50 (part 2): Yi-Coder-1.5B and OpenCoder-1.5B beams with .venv5 (the old .venv no longer imports), then rescore all.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
cd $ROOT
for j in "yi-coder-1.5b|01-ai/Yi-Coder-1.5B-Chat|" "opencoder-1.5b|infly/OpenCoder-1.5B-Instruct|--trust"; do
  IFS='|' read tag hub extra <<< "$j"; t=$tag-beam8
  echo "$(date -Is) START $t (GPU 0, .venv5)" >> $OUT/status.log
  if $ROOT/.venv5/bin/python $OUT/bench21.py $t $hub --beams 8 --batch 4 $extra > $OUT/$t.log 2>&1; then
    echo "$(date -Is) DONE $t: $(tail -1 $OUT/$t.log)" >> $OUT/status.log
  else
    echo "$(date -Is) FAIL $t (see $t.log)" >> $OUT/status.log
  fi
done
tags="verltool-acecoder-grpo-1.5b qwen2.5-coder-1.5b qwen-1.5b-coder-sft-v1"
for t in yi-coder-1.5b opencoder-1.5b; do [ -s $OUT/raw-21_$t-beam8.jsonl ] && tags="$tags $t"; done
.venv5/bin/python $OUT/beamscore21.py $tags > $OUT/beamscore21.log 2>&1
echo "$(date -Is) E50 BEAM2 END" >> $OUT/status.log
