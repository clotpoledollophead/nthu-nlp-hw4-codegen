#!/bin/bash
# Queue 62 (2026-12-15): E137, 10-seed confirmation of the E132 min-p winner (Seed-Coder min-p 0.1 T1.0 +
# Coder-7B min-p 0.1 T1.5), and min-p stacked with Coder-7B prompt x2.  Usage: queue62.sh GPU SEED...
GPU=$1; shift
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
log() { echo "$(date -Is) $*" >> $O/status.log; }
bench() { local t=$1; shift; log "START $t (GPU $GPU)"
  python $O21/bench21.py $t "$@" > $O/$t.log 2>&1 && log "DONE $t: $(grep 'greedy .*vote' $O/$t.log | tail -1)" || log "FAIL $t"; }
C7="Qwen/Qwen2.5-Coder-7B-Instruct --inference-only"; SC="/workspace/hf_cache/models/Seed-Coder-8B-Instruct --inference-only --batch 2"
for s in "$@"; do
  bench c7mpc-s$s $C7 --min-p 0.1 --temperature 1.5 --sample-seed $s
  bench c7r2mpc-s$s $C7 --prompt-format repeat2 --min-p 0.1 --temperature 1.5 --sample-seed $s
  bench scmpc-s$s $SC --min-p 0.1 --temperature 1.0 --sample-seed $s
done
log "Q62 GPU$GPU END"
