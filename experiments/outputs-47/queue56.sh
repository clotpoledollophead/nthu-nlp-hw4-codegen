#!/bin/bash
# Queue 56 (2026-12-14): how the problem is shown to V21's models (weights unchanged, same 3 shots, same sampling).
# E127 prompt repetition x2 / x3 (Leviathan, Kalman & Matias 2025, arXiv 2512.14982: repeating the prompt helps
#      non-reasoning LLMs, no longer outputs); E128 re-reading "Read the question again:" (RE2, Xu et al., EMNLP 2024);
# E129 the description as the function's docstring, code-completion style (docstrings/comments help code LLMs:
#      Mishra et al. 2023, "Prompting with Pseudo-Code Instructions"). Shots get the same format.
# Each on the original descriptions and the test-like rewrites (rwD), sampling seeds 0 and 1.
# Usage: queue56.sh GPU WAIT_MARKER MODEL(c7|sc) FORMAT... [-- MODEL FORMAT...]
GPU=$1; WAIT=$2; shift 2
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
log() { echo "$(date -Is) $*" >> $O/status.log; }
bench() { local t=$1; shift; log "START $t (GPU $GPU)"
  python $O21/bench21.py $t "$@" > $O/$t.log 2>&1 && log "DONE $t: $(grep 'greedy .*vote' $O/$t.log | tail -1)" || log "FAIL $t"; }
RW="--rewrites $ROOT/outputs-40/rewrites41.json --orig-shots"
until grep -qE "$WAIT" $O/status.log; do sleep 60; done
WHO=""
for a in "$@"; do
  if [ "$a" = c7 ] || [ "$a" = sc ]; then WHO=$a; continue; fi
  if [ $WHO = c7 ]; then M="Qwen/Qwen2.5-Coder-7B-Instruct --inference-only"; else M="/workspace/hf_cache/models/Seed-Coder-8B-Instruct --inference-only --batch 2"; fi
  for k in 0 1; do for st in orig rwD; do
    R=""; [ $st = rwD ] && R="$RW"
    bench $WHO-$a-$st-s$k $M $R --prompt-format $a --sample-seed $k
  done; done
done
log "Q56 GPU$GPU END"
