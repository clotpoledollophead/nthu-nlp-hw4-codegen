#!/bin/bash
# E178: new <=10B models (non-thinking, inference only) on the 131 offline tasks. Usage: queue85.sh GPU "name:batch:seed" ...
GPU=$1; shift
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; O21=$ROOT/outputs-21; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $O21
log() { echo "$(date -Is) $*" >> $O/status.log; }
until grep -q "${Q85WAIT:-Q87 GPU$GPU END}" $O/status.log; do sleep 60; done
log "START Q85 GPU$GPU $*"
for job in "$@"; do
  IFS=: read n b s <<< "$job"
  # wait for the real download: dl178.sh no longer running and the weights present
  while pgrep -f "dl178.sh" >/dev/null || ! ls $M/$n/*.safetensors >/dev/null 2>&1; do sleep 60; done
  python bench21.py e178-$n-s$s $M/$n --inference-only --think-off --batch $b --sample-seed $s \
    > e178-$n-s$s.log 2>&1 && log "DONE e178 $n seed $s" || log "FAIL e178 $n seed $s"
done
log "Q85 GPU$GPU END"
