#!/bin/bash
# E213 step 1 on two GPUs: Qwen3.5-9B on GPU 0, Qwen3-8B on GPU 1, each as soon as its GPU is free. Written with Claude.
cd "$(dirname "$0")" || exit 1; VP=../../.venv-vllm/bin/python; IN=${1:-in1.jsonl}; T=${2:-o1}; export HF_HUB_OFFLINE=1
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a run213.log ../status.log; }
free() { until [ "$(nvidia-smi -i $1 --query-gpu=memory.used --format=csv,noheader,nounits)" -lt 1000 ]; do sleep 3; done; }
one() { free $1; say "e213: $IN with $2 on GPU $1"; CUDA_VISIBLE_DEVICES=$1 $VP worker.py $IN ${T}_$2.jsonl 0 1 9216 $3 $4 > ${T}_$2.log 2>&1; say "e213: $IN with $2 exit $?, $(cat ${T}_$2.jsonl 2>/dev/null | wc -l) prompts"; }
one 0 q35 Qwen/Qwen3.5-9B c202236235762e1c871ad0ccb60c8ee5ba337b9a &
one 1 q3 Qwen/Qwen3-8B b968826d9c46dd6066d109eabc6255188de91218 &
wait; say "e213: $IN done"
