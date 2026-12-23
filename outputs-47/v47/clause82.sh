#!/bin/bash
# Idea Z on both GPUs (Qwen3.5-9B, 2 answers per prompt). Written with Claude.
cd "$(dirname "$0")" || exit 1; D=../v82; VP=../../.venv-vllm/bin/python
for i in 0 1; do CUDA_VISIBLE_DEVICES=$i $VP q47.py $D/in.jsonl $D/out.$i.jsonl --model qwen3.5 --part $i/2 > $D/out.$i.log 2>&1 & done; wait
echo "$(date '+%m-%d %H:%M') clause82 generation done: $(cat $D/out.?.jsonl | wc -l) prompts" >> ../status.log
