#!/bin/bash
# Resume E171/E172 after queue81 was killed. Usage: queue82.sh GPU "tag:system:seed" ...
GPU=$1; shift
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; O21=$ROOT/outputs-21; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $O21
log() { echo "$(date -Is) $*" >> $O/status.log; }
log "START Q82 GPU$GPU $*"
for job in "$@"; do
  IFS=: read tag sys s <<< "$job"
  if [ "$GPU" = 0 ]; then
    python bench21.py $tag-c7-s$s Qwen/Qwen2.5-Coder-7B-Instruct --inference-only --test --sample-seed $s \
      --system $sys > $tag-c7-s$s.log 2>&1 && log "DONE $tag c7 seed $s" || log "FAIL $tag c7 seed $s"
  else
    python bench21.py $tag-sc-s$s $M/Seed-Coder-8B-Instruct --inference-only --batch 2 --test --sample-seed $s \
      --system $sys > $tag-sc-s$s.log 2>&1 && log "DONE $tag sc seed $s" || log "FAIL $tag sc seed $s"
  fi
done
log "Q82 GPU$GPU END"
