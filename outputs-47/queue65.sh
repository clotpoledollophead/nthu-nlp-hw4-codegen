#!/bin/bash
# Queue 65 (2026-12-15): E146 cross-model debate (Seed + 7B + OxCoder) after E145. Usage: queue65.sh GPU WAIT MODEL...
GPU=$1; WAIT=$2; shift 2
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
log() { echo "$(date -Is) $*" >> $O/status.log; }
until grep -qE "$WAIT" $O/status.log; do sleep 60; done
for M in "$@"; do
  log "START deb146 $M (GPU $GPU)"
  (cd $ROOT/outputs-42 && python $O/deb146.py $M 42 520 666 test > $O/deb146_$M.log 2>&1) && log "DONE deb146 $M" || log "FAIL deb146 $M"
done
log "Q65 GPU$GPU END"
