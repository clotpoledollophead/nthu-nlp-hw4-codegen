#!/bin/bash
# E95: disagreement-guided regeneration on the three evaluation sets. Usage: run44.sh <gpu> <model tag>
cd /home/S115065538/nthu-nlp-hw4-codegen
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
echo "$(date -Is) START $2" >> outputs-44/status.log
CUDA_VISIBLE_DEVICES=$1 .venv5/bin/python outputs-44/gen44.py $2 orig rwA rwD > outputs-44/gen44_$2.log 2>&1
echo "$(date -Is) END $2 (exit $?)" >> outputs-44/status.log
