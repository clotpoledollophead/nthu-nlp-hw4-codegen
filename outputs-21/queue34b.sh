#!/bin/bash
# E34 (DeepCoder skipped): download each model over plain HTTP, then benchmark it right away.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache TOKENIZERS_PARALLELISM=false HF_HUB_DISABLE_XET=1
run() {  # gpu tag hub
  local gpu=$1 tag=$2 hub=$3
  echo "$(date -Is) DOWNLOAD start $tag" >> $OUT/status.log
  if ! python -c "from huggingface_hub import snapshot_download as s; print(s('$hub', allow_patterns=['*.json','*.safetensors','*.model','*.txt','*.py','*.jinja']))" >> $OUT/download-$tag.log 2>&1; then
    echo "$(date -Is) DOWNLOAD FAIL $tag" >> $OUT/status.log; return 1; fi
  echo "$(date -Is) DOWNLOAD done $tag" >> $OUT/status.log
  echo "$(date -Is) START $tag" >> $OUT/status.log
  if CUDA_VISIBLE_DEVICES=$gpu python $OUT/bench21.py $tag $hub --inference-only --batch 2 > $OUT/$tag.log 2>&1; then
    echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
  else
    echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log
  fi
}
run 1 acecoder-7b TIGER-Lab/AceCoder-Qwen2.5-Coder-7B-Ins-Rule &
run 0 seed-coder-8b ByteDance-Seed/Seed-Coder-8B-Instruct &
wait
