#!/bin/bash
# Small job queue: GPU $1 takes the first file in q/ (a bash command, run in this folder with CUDA_VISIBLE_DEVICES set), then the next one. Starts after my tmux session $2 has ended. Stops when the
# file "stopq" exists. Written with Claude.
cd "$(dirname "$0")" || exit 1; G=$1; export HF_HUB_OFFLINE=1 VP=../../.venv-vllm/bin/python PY=../../.venv5/bin/python Q3="Qwen/Qwen3-8B b968826d9c46dd6066d109eabc6255188de91218" Q35="Qwen/Qwen3.5-9B c202236235762e1c871ad0ccb60c8ee5ba337b9a"
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a run214.log ../status.log; }
while tmux ls 2> /dev/null | grep -q "^$2:"; do sleep 3; done
while [ ! -e stopq ]; do
  f=$(ls q 2> /dev/null | head -1); [ -z "$f" ] && { sleep 3; continue; }
  [ "$(nvidia-smi -i $G --query-gpu=memory.used --format=csv,noheader,nounits)" -lt 1000 ] || { sleep 3; continue; }
  mv q/$f taken/$f 2> /dev/null || continue
  say "gpuq: $f on GPU $G"; CUDA_VISIBLE_DEVICES=$G bash taken/$f > taken/$f.log 2>&1; say "gpuq: $f exit $?"
done
