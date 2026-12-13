#!/bin/bash
# E98: CodeT5+ 770M judge, 5-fold CV by task, then selection rules on fixed <=2B pools.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-46
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=0
cd $ROOT
echo "$(date -Is) START E98 judge cv" >> $O/status.log
.venv5/bin/python $O/judge46.py cv --batch 8 > $O/judge46_cv.log 2>&1 && .venv5/bin/python $O/judge46.py select > $O/judge46_select.log 2>&1 \
  && echo "$(date -Is) DONE E98" >> $O/status.log || echo "$(date -Is) FAIL E98" >> $O/status.log
