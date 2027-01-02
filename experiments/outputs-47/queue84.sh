#!/bin/bash
# E177 temperature grid: pools for the 131 offline tasks only (no --test). Usage: queue84.sh GPU MODEL(c7|sc) "T" ...
GPU=$1; MODEL=$2; shift 2
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; O21=$ROOT/outputs-21; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $O21
log() { echo "$(date -Is) $*" >> $O/status.log; }
log "START Q84 GPU$GPU $MODEL $*"
for T in "$@"; do for s in 42 520 666; do
  if [ "$MODEL" = c7 ]; then
    python bench21.py e177-c7-T$T-s$s Qwen/Qwen2.5-Coder-7B-Instruct --inference-only --sample-seed $s --temperature $T \
      > e177-c7-T$T-s$s.log 2>&1 && log "DONE e177 c7 T$T seed $s" || log "FAIL e177 c7 T$T seed $s"
  else
    python bench21.py e177-sc-T$T-s$s $M/Seed-Coder-8B-Instruct --inference-only --batch 2 --sample-seed $s --temperature $T \
      > e177-sc-T$T-s$s.log 2>&1 && log "DONE e177 sc T$T seed $s" || log "FAIL e177 sc T$T seed $s"
  fi
done; done
log "Q84 GPU$GPU END"
