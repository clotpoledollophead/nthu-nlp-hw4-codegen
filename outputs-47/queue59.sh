#!/bin/bash
# Queue 59 (2026-12-14): E133, 10-seed confirmation of E127 (prompt repetition x2 for both models) and of
# Seed-Coder with the docstring format (E129). Original descriptions, the 10 E120 seed numbers, so each run pairs
# one-to-one with an E120 V21 run.  Usage: queue59.sh GPU WAIT_MARKER SEED...
GPU=$1; WAIT=$2; shift 2
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
log() { echo "$(date -Is) $*" >> $O/status.log; }
bench() { local t=$1; shift; log "START $t (GPU $GPU)"
  python $O21/bench21.py $t "$@" > $O/$t.log 2>&1 && log "DONE $t: $(grep 'greedy .*vote' $O/$t.log | tail -1)" || log "FAIL $t"; }
C7="Qwen/Qwen2.5-Coder-7B-Instruct --inference-only"; SC="/workspace/hf_cache/models/Seed-Coder-8B-Instruct --inference-only --batch 2"
until grep -qE "$WAIT" $O/status.log; do sleep 60; done
for s in "$@"; do
  bench c7r2c-s$s $C7 --prompt-format repeat2 --sample-seed $s
  bench scr2c-s$s $SC --prompt-format repeat2 --sample-seed $s
  bench scdsc-s$s $SC --prompt-format docstring --sample-seed $s
done
log "Q59 GPU$GPU END"
