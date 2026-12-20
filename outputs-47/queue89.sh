#!/bin/bash
# E183 gentle router: seed 42 with the 600 test tasks. Usage: queue89.sh GPU c7|sc WAIT_PATTERN
GPU=$1; MODEL=$2; WAITP=$3
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; O21=$ROOT/outputs-21; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $O21
log() { echo "$(date -Is) $*" >> $O/status.log; }
until grep -q "$WAITP" $O/status.log; do sleep 60; done
if [ "$MODEL" = c7 ]; then H=Qwen/Qwen2.5-Coder-7B-Instruct; B=""; else H=$M/Seed-Coder-8B-Instruct; B="--batch 2"; fi
log "START Q89 GPU$GPU e183 $MODEL"
python bench21.py e183-$MODEL-s42 $H --inference-only --test $B --sample-seed 42 --system routed2 \
  > e183-$MODEL-s42.log 2>&1 && log "DONE e183 $MODEL seed 42" || log "FAIL e183 $MODEL seed 42"
log "Q89 GPU$GPU END"
