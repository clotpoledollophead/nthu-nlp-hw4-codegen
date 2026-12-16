#!/bin/bash
# E163: more predicted-assert pools. Usage: queue77.sh GPU "WAIT_REGEX" MIN_COUNT TAG HUB BATCH "EXTRA ARGS" SEED...
GPU=$1; WAIT=$2; CNT=$3; TAG=$4; HUB=$5; B=$6; EXTRA=$7; shift 7
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
log() { echo "$(date -Is) $*" >> $O/status.log; }
until [ "$(grep -cE "$WAIT" $O/status.log)" -ge "$CNT" ]; do sleep 60; done
for s in "$@"; do
  log "START E163 $TAG seed $s (GPU $GPU)"
  python $O21/bench21.py $TAG-s$s $HUB --inference-only --batch $B --test --sample-seed $s $EXTRA > $O21/$TAG-s$s.log 2>&1 \
    && log "DONE E163 $TAG seed $s" || log "FAIL E163 $TAG seed $s"
done
log "Q77 $TAG END"
