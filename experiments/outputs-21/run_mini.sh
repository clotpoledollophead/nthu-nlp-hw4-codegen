#!/bin/bash
# E41: Ministral-3-8B with --vlm (multimodal checkpoint, text input only), on GPU 0 after the CodeQwen rerun.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=0
until grep -qE '(DONE|FAIL) codeqwen1.5-7b' $OUT/status.log; do sleep 30; done
tag=ministral-3-8b
echo "$(date -Is) START $tag (GPU 0, --vlm)" >> $OUT/status.log
if python $OUT/bench21.py $tag /workspace/hf_cache/models/Ministral-3-8B-Instruct-2512 --inference-only --batch 2 --vlm > $OUT/$tag.log 2>&1; then
  echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
else echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log; fi
