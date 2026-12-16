#!/bin/bash
# Queue 69 (2026-12-16): E152 confirmation: Qwen2.5-Coder-7B base on the other 7 E120 seeds + test, after queue68.
# Usage: queue69.sh GPU WAIT_MARKER MODEL SEEDS...
GPU=$1; WAIT=$2; M=$3; shift 3
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
until grep -q "$WAIT" $O/status.log; do sleep 30; done
log() { echo "$(date -Iseconds) $*" >> $O/status.log; }
log "START gen152 $M seeds $* (GPU $GPU)"
python $O/base152.py $M gen "$@" > $O/gen152_${M}_more$GPU.log 2>&1 && log "DONE gen152 $M seeds $*" || log "FAIL gen152 $M seeds $*"
if [ "$GPU" = 1 ]; then
  log "START gen152 $M test (GPU $GPU)"
  python $O/base152.py $M gen 42 --test > $O/gen152_${M}_test.log 2>&1 && log "DONE gen152 $M test" || log "FAIL gen152 $M test"
fi
log "Q69 GPU$GPU END"
