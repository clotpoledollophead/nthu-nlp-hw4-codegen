#!/bin/bash
# GPU 1, 02:10: V73's step-7 checks, then V74 (838 and 907 in standard terms).
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
VP=../../.venv-vllm/bin/python; export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
CUDA_VISIBLE_DEVICES=1 $VP q47.py ../v73v/q7_redo.jsonl ../v73v/q7_redo_out.jsonl --long > ../v73v/q7.log 2>&1 && echo ok > ../v73v/checked || log "V73 checks FAILED"
bash run74.sh 1
