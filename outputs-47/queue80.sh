#!/bin/bash
# E170 "ponytail" skill system prompt: regenerate the 7B (GPU 0) / Seed-Coder (GPU 1) pools. Usage: queue80.sh 0|1 SEED ...
GPU=$1; shift
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; O21=$ROOT/outputs-21; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $O21
log() { echo "$(date -Is) $*" >> $O/status.log; }
until grep -q "Q79 GPU$GPU END" $O/status.log; do sleep 60; done
log "START E170 GPU$GPU"
for s in "$@"; do
  if [ "$GPU" = 0 ]; then
    python bench21.py e170-c7-s$s Qwen/Qwen2.5-Coder-7B-Instruct --inference-only --test --sample-seed $s \
      --system ponytail > e170-c7-s$s.log 2>&1 && log "DONE E170 c7 seed $s" || log "FAIL E170 c7 seed $s"
  else
    python bench21.py e170-sc-s$s $M/Seed-Coder-8B-Instruct --inference-only --batch 2 --test --sample-seed $s \
      --system ponytail > e170-sc-s$s.log 2>&1 && log "DONE E170 sc seed $s" || log "FAIL E170 sc seed $s"
  fi
done
log "Q80 GPU$GPU END"
