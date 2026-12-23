#!/bin/bash
# E214: questions in the files $3... to one model on GPU $1 ($2 = q3 or q35), after the tmux-independent marker line "$W" has appeared in ../e213/run213.log. Written with Claude.
cd "$(dirname "$0")" || exit 1; VP=../../.venv-vllm/bin/python; G=$1; M=$2; shift 2; export HF_HUB_OFFLINE=1
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a run214.log ../status.log; }
case $M in q3) HUB="Qwen/Qwen3-8B b968826d9c46dd6066d109eabc6255188de91218";; q35) HUB="Qwen/Qwen3.5-9B c202236235762e1c871ad0ccb60c8ee5ba337b9a";; *) exit 1;; esac
until grep -q "in1.jsonl with $M exit" ../e213/run213.log 2>/dev/null; do sleep 2; done
until [ "$(nvidia-smi -i $G --query-gpu=memory.used --format=csv,noheader,nounits)" -lt 1000 ]; do sleep 2; done
for f in "$@"; do say "e214: $f with $M on GPU $G"; CUDA_VISIBLE_DEVICES=$G $VP ../e213/worker.py $f.jsonl ${f}_$M.jsonl 0 1 9216 $HUB > ${f}_$M.log 2>&1; say "e214: $f with $M exit $?, $(cat ${f}_$M.jsonl 2>/dev/null | wc -l) answers"; done
