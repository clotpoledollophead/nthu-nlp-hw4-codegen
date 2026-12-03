#!/bin/bash
# Download Seed-Coder-8B-Instruct, then AceCoder-7B (4-shard fp32 weights only), with the parallel downloader.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; LOG=$ROOT/tools/download.log
export HF_HUB_DISABLE_IMPLICIT_TOKEN=1
P=$ROOT/.venv5/bin/python
$P $ROOT/tools/pdl.py ByteDance-Seed/Seed-Coder-8B-Instruct --exclude "imgs/*" "README.md" ".gitattributes" >> $LOG 2>&1 \
  && echo "$(date -Is) SEED DONE" >> $LOG || echo "$(date -Is) SEED FAIL" >> $LOG
$P $ROOT/tools/pdl.py TIGER-Lab/AceCoder-Qwen2.5-Coder-7B-Ins-Rule \
   --include "*.json" "*.txt" "model-0000?-of-00004.safetensors" >> $LOG 2>&1 \
  && echo "$(date -Is) ACECODER DONE" >> $LOG || echo "$(date -Is) ACECODER FAIL" >> $LOG
