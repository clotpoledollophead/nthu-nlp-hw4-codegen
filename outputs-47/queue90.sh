#!/bin/bash
# E187 recall / E188 musts / E173 stepback with test: 18-hour work-stealing queue over both GPUs.
# Usage: queue90.sh GPU   (jobs are popped from jobs90.txt under a lock; line = "tag reason model seed test|off")
GPU=$1
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; O21=$ROOT/outputs-21; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $O21
log() { echo "$(date -Is) $*" >> $O/status.log; }
log "START Q90 GPU$GPU"
while true; do
  job=$(flock $O/jobs90.lock bash -c "head -1 $O/jobs90.txt; sed -i 1d $O/jobs90.txt")
  [ -z "$job" ] && break
  read tag r model s mode <<< "$job"
  if [ "$model" = c7 ]; then H=Qwen/Qwen2.5-Coder-7B-Instruct; B=""; else H=$M/Seed-Coder-8B-Instruct; B="--batch 2"; fi
  T=""; [ "$mode" = test ] && T="--test"
  name=$tag-$model-s$s; [ "$mode" = test ] && name=$tag-$model-test-s$s
  log "RUN Q90 GPU$GPU $name"
  python bench21.py $name $H --inference-only $T $B --sample-seed $s --reason $r --max-new 768 \
    > $name.log 2>&1 && log "DONE q90 $name" || log "FAIL q90 $name"
done
log "Q90 GPU$GPU END"
