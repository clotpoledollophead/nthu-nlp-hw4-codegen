#!/bin/bash
# E162: self-debugging with recalled tests, Coder-7B-Instruct, GPU 1
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=1
cd $O
echo "$(date -Is) START E162 rep c7 $*" >> status.log
python rep162.py coder-7b "$@" > rep162_c7.log 2>&1 && echo "$(date -Is) DONE E162 rep c7" >> status.log || echo "$(date -Is) FAIL E162 rep c7" >> status.log
