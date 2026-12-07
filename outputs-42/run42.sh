#!/bin/bash
# E94: after the calibration queue of this GPU ends, repair every crashing candidate on the three evaluation sets.
# Usage: run42.sh <gpu> <model tag> <tmux session to wait for>
cd /home/S115065538/nthu-nlp-hw4-codegen
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
while tmux has-session -t $3 2>/dev/null; do sleep 30; done
echo "$(date -Is) START $2" >> outputs-42/status.log
CUDA_VISIBLE_DEVICES=$1 .venv5/bin/python outputs-42/rep42.py $2 orig rwA rwD > outputs-42/rep42_$2.log 2>&1
echo "$(date -Is) END $2 (exit $?)" >> outputs-42/status.log
