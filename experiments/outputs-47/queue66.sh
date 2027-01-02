#!/bin/bash
# Queue 66 (2026-12-15): E147 Granite-4.1-8B (V21 protocol, offline 131 tasks). Usage: queue66.sh GPU WAIT SEED...
GPU=$1; WAIT=$2; shift 2
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
log() { echo "$(date -Is) $*" >> $O/status.log; }
until grep -qE "$WAIT" $O/status.log; do sleep 60; done
for s in "$@"; do
  t=e147-gr-s$s; log "START $t (GPU $GPU)"
  python $O21/bench21.py $t /workspace/hf_cache/models/granite-4.1-8b --inference-only --batch 2 --sample-seed $s > $O/$t.log 2>&1 \
    && log "DONE $t: $(grep 'greedy .*vote' $O/$t.log | tail -1)" || log "FAIL $t"
done
log "Q66 GPU$GPU END"
