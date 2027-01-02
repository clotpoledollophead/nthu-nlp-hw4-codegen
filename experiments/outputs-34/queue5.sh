#!/bin/bash
# E88-E89 overnight queue (SEK, RaR): names containing "rwA" use the test-style rewrites, others the original tasks.
# Each line of the job file: <model tag> <hub id> <name> <sample seed> [extra bench21 flags]
# Output tag: <model tag>-<name>-s<seed>. Stop early: touch outputs-34/queue.stop
# Usage: queue5.sh <gpu> <job file> <tmux session to wait for>
JOBS=$(realpath "$2"); cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-21
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
GPU=$1; RW=../outputs-31/rewrites31.json; WAIT=$3
while tmux has-session -t $WAIT 2>/dev/null; do sleep 30; done
while read -r M HUB NAME S EXTRA; do
  [ -z "$M" ] || [ "${M:0:1}" = "#" ] && continue
  [ -e ../outputs-34/queue.stop ] && { echo "$(date -Is) GPU $GPU stopped" >> ../outputs-34/status.log; exit 0; }
  tag=$M-$NAME-s$S; RWF=""; [[ $NAME == *rwA* ]] && RWF="--rewrites $RW --orig-shots"
  [ -e results-21_$tag.json ] && continue
  CUDA_VISIBLE_DEVICES=$GPU ../.venv5/bin/python bench21.py $tag $HUB --inference-only $RWF \
      --sample-seed $S $EXTRA < /dev/null > ../outputs-34/$tag.log 2>&1
  echo "$(date -Is) $tag: $(tail -1 ../outputs-34/$tag.log)" >> ../outputs-34/status.log
done < "$JOBS"
echo "$(date -Is) GPU $GPU QUEUE END" >> ../outputs-34/status.log
