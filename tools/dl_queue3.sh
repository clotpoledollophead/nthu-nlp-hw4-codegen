#!/bin/bash
# E41 downloads: alternative main models / partners. Each line in download3.log: "<repo> DONE|FAIL".
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; LOG=$ROOT/tools/download3.log
export PATH=$ROOT/.venv5/bin:$PATH HF_HUB_DISABLE_IMPLICIT_TOKEN=1
for repo in ranjanrajib/DPO-trained-Qwen2.5-Python-Coder-7B jahyungu/Qwen2.5-Coder-7B-Instruct_mbpp Qwen/CodeQwen1.5-7B-Chat \
            ibm-granite/granite-4.1-8b google/gemma-4-E4B-it mistralai/Ministral-3-8B-Instruct-2512 ByteDance-Seed/Seed-Coder-8B-Reasoning-bf16; do
  if python $ROOT/tools/pdl.py $repo --exclude "*.md" ".gitattributes" "*.png" "*.jpg" "*.pth" "*.bin" "*.gguf" "consolidated*" >> $LOG 2>&1; then
    echo "$(date -Is) $repo DONE" >> $LOG
  else echo "$(date -Is) $repo FAIL" >> $LOG; fi
done
