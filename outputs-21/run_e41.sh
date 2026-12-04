#!/bin/bash
# E41: benchmark alternative models on the 131 tasks after the E40 prompt search. Usage: run_e41.sh <gpu>
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$1
if [ "$1" = 0 ]; then
  JOBS=("ranjanrajib/DPO-trained-Qwen2.5-Python-Coder-7B|dpo-coder-7b $M/DPO-trained-Qwen2.5-Python-Coder-7B"
        "Qwen/CodeQwen1.5-7B-Chat|codeqwen1.5-7b $M/CodeQwen1.5-7B-Chat"
        "google/gemma-4-E4B-it|gemma-4-e4b $M/gemma-4-E4B-it"
        "ByteDance-Seed/Seed-Coder-8B-Reasoning-bf16|seed-coder-8b-reasoning $M/Seed-Coder-8B-Reasoning-bf16 --max-new 3072 --strip-think --batch 4")
else
  JOBS=("jahyungu/Qwen2.5-Coder-7B-Instruct_mbpp|mbpp-coder-7b $M/Qwen2.5-Coder-7B-Instruct_mbpp"
        "ibm-granite/granite-4.1-8b|granite-4.1-8b $M/granite-4.1-8b"
        "mistralai/Ministral-3-8B-Instruct-2512|ministral-3-8b $M/Ministral-3-8B-Instruct-2512")
fi
until grep -q "E40 QUEUE $1 END" $OUT/status.log; do sleep 30; done
for item in "${JOBS[@]}"; do
  repo=${item%%|*}; job=${item#*|}; tag=${job%% *}
  until grep -qE "$repo (DONE|FAIL)" $ROOT/tools/download3.log 2>/dev/null; do sleep 30; done
  if grep -q "$repo FAIL" $ROOT/tools/download3.log; then
    echo "$(date -Is) FAIL $tag (download failed)" >> $OUT/status.log; continue
  fi
  echo "$(date -Is) START $tag (GPU $1)" >> $OUT/status.log
  if python $OUT/bench21.py $job --inference-only --batch 2 > $OUT/$tag.log 2>&1; then
    echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
  else
    echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log
  fi
done
echo "$(date -Is) E41 QUEUE $1 END" >> $OUT/status.log
