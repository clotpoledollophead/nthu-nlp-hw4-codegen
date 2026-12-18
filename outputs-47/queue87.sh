#!/bin/bash
# E180 qualifier router: seed 42 with the 600 test tasks (for a CSV), 520/666 offline only. Usage: queue87.sh GPU c7|sc
GPU=$1; MODEL=$2
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; O21=$ROOT/outputs-21; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $O21
log() { echo "$(date -Is) $*" >> $O/status.log; }
until grep -q "Q86 GPU$GPU END" $O/status.log; do sleep 60; done
log "START Q87 GPU$GPU $MODEL"
for s in 42 520 666; do
  T=""; [ $s = 42 ] && T="--test"
  if [ "$MODEL" = c7 ]; then
    python bench21.py e180-c7-s$s Qwen/Qwen2.5-Coder-7B-Instruct --inference-only $T --sample-seed $s --system routed \
      > e180-c7-s$s.log 2>&1 && log "DONE e180 c7 seed $s" || log "FAIL e180 c7 seed $s"
  else
    python bench21.py e180-sc-s$s $M/Seed-Coder-8B-Instruct --inference-only $T --batch 2 --sample-seed $s --system routed \
      > e180-sc-s$s.log 2>&1 && log "DONE e180 sc seed $s" || log "FAIL e180 sc seed $s"
  fi
done
log "Q87 GPU$GPU END"
