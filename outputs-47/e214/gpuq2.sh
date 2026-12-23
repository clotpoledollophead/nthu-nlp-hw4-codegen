#!/bin/bash
# Small job queue: GPU $1 takes the first file in q/ (one line: MODEL INPUT.jsonl OUTPUT.jsonl; MODEL is q3, q35 or twil), runs the notebook's worker on it, then the next one. Starts after my tmux session $2 has
# ended. Stops when the file "stopq" exists. Written with Claude.
cd "$(dirname "$0")" || exit 1; VP=../../.venv-vllm/bin/python; G=$1; export HF_HUB_OFFLINE=1
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a run214.log ../status.log; }
while tmux ls 2> /dev/null | grep -q "^$2:"; do sleep 3; done
while [ ! -e stopq ]; do
  f=$(ls q 2> /dev/null | head -1); [ -z "$f" ] && { sleep 3; continue; }
  [ "$(nvidia-smi -i $G --query-gpu=memory.used --format=csv,noheader,nounits)" -lt 1000 ] || { sleep 3; continue; }
  mv q/$f taken/$f 2> /dev/null || continue
  read -r M IN OUT < taken/$f
  case $M in q3) HUB="Qwen/Qwen3-8B b968826d9c46dd6066d109eabc6255188de91218";; q35) HUB="Qwen/Qwen3.5-9B c202236235762e1c871ad0ccb60c8ee5ba337b9a";; esac
  say "gpuq: $f ($M $IN) on GPU $G"
  if [ $M = twil ]; then CUDA_VISIBLE_DEVICES=$G $VP ../v47/q84.py $IN $OUT --model twil --think 8192 > ${OUT%.jsonl}.log 2>&1
  else CUDA_VISIBLE_DEVICES=$G $VP ../e213/worker.py $IN $OUT 0 1 9216 $HUB > ${OUT%.jsonl}.log 2>&1; fi; say "gpuq: $f exit $?, $(cat $OUT 2> /dev/null | wc -l) of $(wc -l < $IN) prompts"
done
