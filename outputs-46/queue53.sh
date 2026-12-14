#!/bin/bash
# E121: confirm E119 (V21 + Yi student ep2) with 8 more student sampling seeds, paired with the 10 E120 V21 seeds.
GPU=$1; shift
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O45=$ROOT/outputs-45; O=$ROOT/outputs-46
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
log() { echo "$(date -Is) $*" >> $O/status.log; }
for s in "$@"; do
  .venv5/bin/python $O45/ttrl45.py --model 01-ai/Yi-Coder-1.5B-Chat --out $O45/seed-v21s-yi2 --load-adapter $O45/ttrl-v21student-yi/adapter-epoch2 \
    --eval-only seed$s --sample-seed $s > $O45/seed-v21s-yi2-s$s.log 2>&1 && log "DONE E121 yi2 seed $s: $(grep EVAL $O45/seed-v21s-yi2-s$s.log | tail -1)" || log "FAIL E121 yi2 seed $s"
done
log "Q53 GPU$GPU END"
