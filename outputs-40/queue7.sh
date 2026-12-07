#!/bin/bash
# E93 overnight queue (second rewrites) on the test-like rewrites (outputs-40/rewrites41.json). Names containing "rwDmix" use
# rewrites41_mixed.json with its (V26) few-shot descriptions; other names containing "rwC" keep the original few-shot
# descriptions. Waits until the rewrites exist.
# Each line of the job file: <model tag> <hub id> <name> <sample seed> [extra bench21 flags]
# Output tag: <model tag>-<name>-s<seed>. Stop early: touch outputs-40/queue41.stop
# Usage: queue6.sh <gpu> <job file>
JOBS=$(realpath "$2"); cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-21
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
GPU=$1; D=../outputs-40
while [ ! -e $D/rewrites41_mixed.json ]; do sleep 30; [ -e $D/queue41.stop ] && exit 0; done
while read -r M HUB NAME S EXTRA; do
  [ -z "$M" ] || [ "${M:0:1}" = "#" ] && continue
  [ -e $D/queue41.stop ] && { echo "$(date -Is) GPU $GPU stopped" >> $D/status.log; exit 0; }
  tag=$M-$NAME-s$S
  if [[ $NAME == *rwDmix* ]]; then RWF="--rewrites $D/rewrites41_mixed.json"; else RWF="--rewrites $D/rewrites41.json --orig-shots"; fi
  [ -e results-21_$tag.json ] && continue
  CUDA_VISIBLE_DEVICES=$GPU ../.venv5/bin/python bench21.py $tag $HUB --inference-only $RWF \
      --sample-seed $S $EXTRA < /dev/null > $D/$tag.log 2>&1
  echo "$(date -Is) $tag: $(tail -1 $D/$tag.log)" >> $D/status.log
done < "$JOBS"
echo "$(date -Is) GPU $GPU QUEUE END" >> $D/status.log
