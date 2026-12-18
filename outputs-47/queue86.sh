#!/bin/bash
# E179 precision-guide system prompt: 53c pools on the 131 offline tasks. Usage: queue86.sh GPU MODEL(c7|sc)
GPU=$1; MODEL=$2
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; O21=$ROOT/outputs-21; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $O21
log() { echo "$(date -Is) $*" >> $O/status.log; }
until grep -q "Q84 GPU$GPU END" $O/status.log; do sleep 60; done
log "START Q86 GPU$GPU $MODEL"
for s in 42 520 666; do
  if [ "$MODEL" = c7 ]; then
    python bench21.py e179-c7-s$s Qwen/Qwen2.5-Coder-7B-Instruct --inference-only --sample-seed $s --system precise \
      > e179-c7-s$s.log 2>&1 && log "DONE e179 c7 seed $s" || log "FAIL e179 c7 seed $s"
  else
    python bench21.py e179-sc-s$s $M/Seed-Coder-8B-Instruct --inference-only --batch 2 --sample-seed $s --system precise \
      > e179-sc-s$s.log 2>&1 && log "DONE e179 sc seed $s" || log "FAIL e179 sc seed $s"
  fi
done
log "Q86 GPU$GPU END"
