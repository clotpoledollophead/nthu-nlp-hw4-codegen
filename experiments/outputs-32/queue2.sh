#!/bin/bash
# E76-E79 queue: after the given tmux session ends, generate the reasoning styles (default plan cgo tdp) on the 131 tasks
# (2 sets of 1 greedy + 8 samples, T=1.0, max 768 new tokens). Stop early: touch outputs-32/queue.stop
# Usage: queue.sh <model tag> <hub id> <gpu> <tmux session to wait for> ["styles"]
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-21
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
M=$1; HUB=$2; GPU=$3; WAIT=$4; REASONS=${5:-"plan cgo tdp"}
while tmux has-session -t $WAIT 2>/dev/null; do sleep 30; done
for r in $REASONS; do for s in 0 1; do
  [ -e ../outputs-32/queue.stop ] && { echo "$(date -Is) $M stopped" >> ../outputs-32/status.log; exit 0; }
  tag=$M-$r-s$s
  CUDA_VISIBLE_DEVICES=$GPU ../.venv5/bin/python bench21.py $tag $HUB --inference-only --reason $r --max-new 768 \
      --batch 4 --sample-seed $s > ../outputs-32/$tag.log 2>&1
  echo "$(date -Is) $tag: $(tail -1 ../outputs-32/$tag.log)" >> ../outputs-32/status.log
done; done
echo "$(date -Is) $M QUEUE END" >> ../outputs-32/status.log
