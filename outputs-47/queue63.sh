#!/bin/bash
# Queue 63 (2026-12-15): E141 debugger-in-the-loop repair. Usage: queue63.sh GPU WAIT_MARKER MODEL SEED...
GPU=$1; WAIT=$2; M=$3; shift 3
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
log() { echo "$(date -Is) $*" >> $O/status.log; }
until grep -qE "$WAIT" $O/status.log; do sleep 60; done
log "START rep141 $M $* (GPU $GPU)"
cd $ROOT/outputs-42 && python $O/rep141.py $M "$@" > $O/rep141_$M.log 2>&1 && log "DONE rep141 $M" || log "FAIL rep141 $M"
log "Q63 GPU$GPU END"
