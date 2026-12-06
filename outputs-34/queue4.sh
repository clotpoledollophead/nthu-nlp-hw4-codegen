#!/bin/bash
# E85-E87 overnight queue on the test-style (rewritten) 131 tasks (E74 rewrites, original few-shot descriptions).
# Each line of the job file: <model tag> <hub id> <name> <sample seed> [extra bench21 flags]
# Output tag: <model tag>-<name>-s<seed>. Stop early: touch outputs-34/queue.stop
# Usage: queue4.sh <gpu> <job file>
JOBS=$(realpath "$2"); cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-21
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
GPU=$1; RW=../outputs-31/rewrites31.json
while read -r M HUB NAME S EXTRA; do
  [ -z "$M" ] || [ "${M:0:1}" = "#" ] && continue
  [ -e ../outputs-34/queue.stop ] && { echo "$(date -Is) GPU $GPU stopped" >> ../outputs-34/status.log; exit 0; }
  tag=$M-$NAME-s$S
  [ -e results-21_$tag.json ] && continue
  CUDA_VISIBLE_DEVICES=$GPU ../.venv5/bin/python bench21.py $tag $HUB --inference-only --rewrites $RW --orig-shots \
      --sample-seed $S $EXTRA < /dev/null > ../outputs-34/$tag.log 2>&1
  echo "$(date -Is) $tag: $(tail -1 ../outputs-34/$tag.log)" >> ../outputs-34/status.log
done < "$JOBS"
echo "$(date -Is) GPU $GPU QUEUE END" >> ../outputs-34/status.log
