#!/bin/bash
# 838 and 907 with V72's wording: every Qwen3-8B sample hit the 6,144-token thinking limit. 8 samples with a 24,576 limit.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
VP=../../.venv-vllm/bin/python; L=../v73/long; export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
log "N73L start (838, 907 with a 24,576-token thinking limit)"
for m in qwen3.5 qwen3; do
  CUDA_VISIBLE_DEVICES=1 timeout 1500 $VP q73.py ../v72/new/q4_in.jsonl $L/$m.jsonl --ids $L/ids.txt --model $m --mode think --n 8 --think 24576 --ctx 28672 > $L/$m.log 2>&1 || log "N73L $m FAILED"
done
log "N73L done"
