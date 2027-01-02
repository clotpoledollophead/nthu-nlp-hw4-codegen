#!/bin/bash
# Night of 12-23, part D: 838 and 907 (V72's wording) with a 24,576-token thinking limit for Qwen3-8B, after part C on GPU 1.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
VP=../../.venv-vllm/bin/python; L=../v73/long; export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
until grep -qE '^[0-9]{2}-[0-9]{2} [0-9:]{5} N73c q35t test contested (done|FAILED)' ../status.log; do sleep 10; done
CUDA_VISIBLE_DEVICES=1 $VP q73.py ../v72/new/q4_in.jsonl $L/qwen3.jsonl --ids $L/ids.txt --model qwen3 --mode think --n 8 --think 24576 --ctx 28672 --chunk 1 --until 06:15 > $L/qwen3.log 2>&1 && log "N73d done: 838, 907 longer thinking (Qwen3-8B)" || log "N73d FAILED"
