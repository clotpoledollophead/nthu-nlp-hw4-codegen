#!/bin/bash
# E74: candidates on the 131 tasks with test-style (rewritten) descriptions. A = original shots, B = rewritten shots.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-21
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
RW=../outputs-31/rewrites31.json
M=$1; HUB=$2; GPU=$3
for v in A B; do for s in 0 1; do
  extra=""; [ $v = A ] && extra="--orig-shots"
  tag=$M-rw$v-s$s
  CUDA_VISIBLE_DEVICES=$GPU ../.venv5/bin/python bench21.py $tag $HUB --inference-only --rewrites $RW $extra --sample-seed $s > ../outputs-31/$tag.log 2>&1
  echo "$(date -Is) $tag: $(tail -1 ../outputs-31/$tag.log)" >> ../outputs-31/status.log
done; done
echo "$(date -Is) $M END" >> ../outputs-31/status.log
