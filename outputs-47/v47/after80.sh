#!/bin/bash
# After the reboot (GPUs back), everything in one go. Run in tmux:  tmux new -d -s hw4 'bash outputs-47/v47/after80.sh'
#   1. test the GPUs  2. V80 = V77 + search step (search80.sh, about 5 minutes)  3. after79.sh (check of the V77 notebook with the real models)
# Changes nothing in the official notebook or in submission-v77.csv. Log: v80/after80.log and status.log. Written with Claude.
cd "$(dirname "$0")" || exit 1; mkdir -p ../v80; L=../v80/after80.log
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a $L ../status.log; }
../../.venv5/bin/python -c 'import torch; assert torch.cuda.device_count() >= 1; torch.ones(8, device="cuda:0").sum().item()' 2>> $L || { say "after80: GPU 0 not ready, nothing started"; exit 1; }
say "after80: GPU 0 works; building V80 (search step with Qwen3-8B)"
bash search80.sh > ../v80/search80.log 2>&1; say "after80 V80: exit $? | $(grep -E '^rows|^changed' ../v80/search80.log | tr '\n' ' ')"
bash after79.sh
