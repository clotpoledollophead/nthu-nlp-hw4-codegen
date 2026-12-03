#!/bin/bash
# E37 downloads: candidate partners for Seed-Coder-8B. Each line in download2.log: "<repo> DONE|FAIL".
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; LOG=$ROOT/tools/download2.log
export PATH=$ROOT/.venv5/bin:$PATH HF_HUB_DISABLE_IMPLICIT_TOKEN=1
for repo in 01-ai/Yi-Coder-9B-Chat infly/OpenCoder-8B-Instruct Qwen/Qwen3-8B microsoft/NextCoder-7B; do
  if python $ROOT/tools/pdl.py $repo --exclude "*.md" ".gitattributes" "*.png" "*.jpg" "*.pth" "*.bin" >> $LOG 2>&1; then
    echo "$(date -Is) $repo DONE" >> $LOG
  else echo "$(date -Is) $repo FAIL" >> $LOG; fi
done
