#!/bin/bash
# E167 SpecFix: phase 1 (repair, GPU 0) then phase 2 regeneration from the repaired descriptions.
# Usage: queue78.sh 0|1 SEED...   (GPU 0: repair all seeds, then 7B pools; GPU 1: Seed-Coder pools)
GPU=$1; shift
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O=$ROOT/outputs-47; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
log() { echo "$(date -Is) $*" >> $O/status.log; }
if [ "$GPU" = 0 ]; then
  log "START E167 repair $*"
  python $O/spec167.py "$@" > $O/spec167.log 2>&1 && log "DONE E167 repair" || { log "FAIL E167 repair"; exit 1; }
  for s in "$@"; do
    python $O21/bench21.py e167-c7-s$s Qwen/Qwen2.5-Coder-7B-Instruct --inference-only --test --sample-seed $s \
      --rewrites $O/spec167_rw_s$s.json > $O21/e167-c7-s$s.log 2>&1 && log "DONE E167 c7 seed $s" || log "FAIL E167 c7 seed $s"
  done
  log "Q78 GPU0 END"
else
  for s in "$@"; do
    until [ -f $O/spec167_rw_s$s.json ] || grep -q "FAIL E167 repair" $O/status.log; do sleep 60; done
    [ -f $O/spec167_rw_s$s.json ] || exit 1
    python $O21/bench21.py e167-sc-s$s $M/Seed-Coder-8B-Instruct --inference-only --batch 2 --test --sample-seed $s \
      --rewrites $O/spec167_rw_s$s.json > $O21/e167-sc-s$s.log 2>&1 && log "DONE E167 sc seed $s" || log "FAIL E167 sc seed $s"
  done
  log "Q78 GPU1 END"
fi
