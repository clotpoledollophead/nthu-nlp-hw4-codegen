#!/bin/bash
# E168 interpretation search (GPU 0) / E169 Universal Self-Consistency (GPU 1). Usage: queue79.sh 0|1
GPU=$1
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $O
log() { echo "$(date -Is) $*" >> status.log; }
if [ "$GPU" = 0 ]; then
  until grep -q "Q78 GPU0 END" status.log; do sleep 60; done
  log "START E168"
  python interp168.py list > interp168_list.log 2>&1 && log "DONE E168 list" || { log "FAIL E168 list"; exit 1; }
  python interp168.py code coder-7b > interp168_c7.log 2>&1 && log "DONE E168 code c7" || log "FAIL E168 code c7"
  python interp168.py code seed-coder-8b > interp168_sc.log 2>&1 && log "DONE E168 code sc" || log "FAIL E168 code sc"
  log "Q79 GPU0 END"
else
  until grep -q "Q78 GPU1 END" status.log; do sleep 60; done
  log "START E169"
  python usc169.py 42 520 666 168 9487 5566 1314 888 9527 1337 > usc169.log 2>&1 && log "DONE E169 usc" || log "FAIL E169 usc"
  log "Q79 GPU1 END"
fi
