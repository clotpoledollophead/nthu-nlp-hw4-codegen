#!/bin/bash
# E75: structured chain-of-thought (SCoT) candidates on the 131 labelled tasks, 2 sets of 1 greedy + 8 samples (T=1.0).
# Usage: run_e75.sh <model tag> <hub id> <gpu>
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-21
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
M=$1; HUB=$2; GPU=$3
for s in 0 1; do
  tag=$M-scot-s$s
  CUDA_VISIBLE_DEVICES=$GPU ../.venv5/bin/python bench21.py $tag $HUB --inference-only --scot --max-new 768 --batch 4 \
      --sample-seed $s > ../outputs-32/$tag.log 2>&1
  echo "$(date -Is) $tag: $(tail -1 ../outputs-32/$tag.log)" >> ../outputs-32/status.log
done
echo "$(date -Is) $M END" >> ../outputs-32/status.log
