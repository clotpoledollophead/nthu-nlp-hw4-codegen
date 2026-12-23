#!/bin/bash
# After the reboot (GPUs back): 1. test both GPUs, 2. generate the 32 answers V77 has no saved copy of and compare the submission,
# 3. real-model smoke test of the notebook. Run in tmux:  tmux new -d -s hw4 'bash outputs-47/v47/after79.sh'   Log: v77nb/after79.log
# Changes nothing in the official notebook or in submission-v77.csv. Written with Claude.
cd "$(dirname "$0")" || exit 1; PY=../../.venv5/bin/python; L=../v77nb/after79.log
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a $L ../status.log; }
while [ -e ../v80/hold ] || nvidia-smi --query-compute-apps=pid --format=csv,noheader | grep -q .; do sleep 10; done  # experiments on the GPUs go first
$PY -c 'import torch; assert torch.cuda.device_count() == 2; [torch.ones(8, device=f"cuda:{i}").sum().item() for i in (0, 1)]' 2>> $L || { say "after79: GPUs not ready, nothing started"; exit 1; }
say "after79: both GPUs work; generating the missing answers of V77"
$PY fill79.py ../v77nb/run_fill > ../v77nb/fill.log 2>&1; say "after79 fill: exit $? | $(grep 'FILL DONE' ../v77nb/fill.log)"
$PY ../v77nb/smoke77.py gpu > ../v77nb/smoke_gpu.log 2>&1; say "after79 smoke test: exit $? | $(tail -1 ../v77nb/smoke_gpu.log | cut -c1-160)"
