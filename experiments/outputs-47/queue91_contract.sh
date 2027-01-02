#!/usr/bin/env bash
set -u

# Follow-up queue: start only after both Q90 workers have exited.
# Focus: exact output contracts and common edge-case patterns.
GPU=${1:-}
ROOT=/home/S115065538/nthu-nlp-hw4-codegen
O=$ROOT/outputs-47
O21=$ROOT/outputs-21
M=/workspace/hf_cache/models

export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 \
  TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

log() { echo "$(date -Is) $*" >> "$O/status.log"; }

if [ -z "$GPU" ]; then
  log "Q91 waiting for Q90 GPU0/GPU1 END markers"
  while ! grep -q 'Q90 GPU0 END' "$O/status.log" || ! grep -q 'Q90 GPU1 END' "$O/status.log"; do
    sleep 60
  done
  log "Q91 starting queued REPRODUCE.md runner before contract/edge workers"
  bash "$O/reproduce_runner.sh" >> "$O/reproduce.nohup.log" 2>&1
  log "Q91 launching contract/edge workers after reproduction attempt"
  nohup bash "$0" 0 >> "$O/queue91.nohup.log" 2>&1 &
  nohup bash "$0" 1 >> "$O/queue91.nohup.log" 2>&1 &
  log "Q91 workers queued: GPU0=$! (GPU1 launched separately)"
  exit 0
fi

export CUDA_VISIBLE_DEVICES=$GPU
cd "$O21"
log "START Q91 GPU$GPU"

# These are deliberately dev-only screening runs.  Each prompt mode is run on
# both models and two independent seeds before any test output is generated.
jobs=(
  "q91-precise-c7-s42 precise c7 42"
  "q91-precise-c7-s520 precise c7 520"
  "q91-precise-sc-s42 precise sc 42"
  "q91-precise-sc-s520 precise sc 520"
  "q91-edge-c7-s42 edge c7 42"
  "q91-edge-c7-s520 edge c7 520"
  "q91-edge-sc-s42 edge sc 42"
  "q91-edge-sc-s520 edge sc 520"
  "q91-literal-c7-s42 literal c7 42"
  "q91-literal-c7-s520 literal c7 520"
  "q91-literal-sc-s42 literal sc 42"
  "q91-literal-sc-s520 literal sc 520"
)

for job in "${jobs[@]}"; do
  read -r tag system model seed <<< "$job"
  # Work-steal deterministically by hashing the job index across the two GPUs.
  # This keeps one worker from receiving all of a single prompt family.
  idx=${#tag}
  # The queue is split by the final digit of the seed/model combination.
  if [ "$GPU" = 0 ]; then
    case "$tag" in *-s42) ;; *) continue ;; esac
  else
    case "$tag" in *-s520) ;; *) continue ;; esac
  fi
  if [ "$model" = c7 ]; then
    H=Qwen/Qwen2.5-Coder-7B-Instruct
    B=""
  else
    H=$M/Seed-Coder-8B-Instruct
    B="--batch 2"
  fi
  log "RUN Q91 GPU$GPU $tag"
  python bench21.py "$tag" "$H" --inference-only --system "$system" $B \
    --sample-seed "$seed" --max-new 768 \
    > "$tag.log" 2>&1 && log "DONE q91 $tag" || log "FAIL q91 $tag"
done
log "Q91 GPU$GPU END"
