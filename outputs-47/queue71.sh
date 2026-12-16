#!/bin/bash
# Queue 71 (2026-12-16): E157 prediction variants. Usage: queue71.sh GPU JOB...   JOB = "MODEL FLAGS" (quoted)
GPU=$1; shift
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
log() { echo "$(date -Iseconds) $*" >> $O/status.log; }
for job in "$@"; do
  set -- $job; M=$1; shift
  if [ "$M" = sc2 ]; then
    until grep -qE "(DONE|FAIL) download starcoder2-7b" $O/status.log; do sleep 30; done
    grep -q "FAIL download starcoder2-7b" $O/status.log && { log "SKIP pred157 sc2 (download failed)"; continue; }
  fi
  log "START pred157 $M $* (GPU $GPU)"
  python $O/base152.py $M pred --test "$@" > $O/pred157_${M}$(echo "$*" | tr -d ' -').log 2>&1 && log "DONE pred157 $M $*" || log "FAIL pred157 $M $*"
done
log "Q71 GPU$GPU END"
