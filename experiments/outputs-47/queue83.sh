#!/bin/bash
# E173 step-back / E174 analogical prompting. Usage: queue83.sh GPU START_DEADLINE_EPOCH "tag:reason:seed" ...
# Waits for queue82 on the same GPU; a job that would start after the deadline is skipped.
GPU=$1; DL=$2; shift 2
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; O21=$ROOT/outputs-21; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $O21
log() { echo "$(date -Is) $*" >> $O/status.log; }
until grep -q "Q82 GPU$GPU END" $O/status.log; do sleep 60; done
log "START Q83 GPU$GPU $*"
for job in "$@"; do
  IFS=: read tag r s <<< "$job"
  if [ $(date +%s) -ge $DL ]; then log "SKIP $tag seed $s GPU$GPU (deadline)"; continue; fi
  if [ "$GPU" = 0 ]; then
    python bench21.py $tag-c7-s$s Qwen/Qwen2.5-Coder-7B-Instruct --inference-only --test --sample-seed $s \
      --reason $r --max-new 768 > $tag-c7-s$s.log 2>&1 && log "DONE $tag c7 seed $s" || log "FAIL $tag c7 seed $s"
  else
    python bench21.py $tag-sc-s$s $M/Seed-Coder-8B-Instruct --inference-only --batch 2 --test --sample-seed $s \
      --reason $r --max-new 768 > $tag-sc-s$s.log 2>&1 && log "DONE $tag sc seed $s" || log "FAIL $tag sc seed $s"
  fi
done
log "Q83 GPU$GPU END"
