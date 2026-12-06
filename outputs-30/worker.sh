#!/bin/bash
# Job queue worker: after <wait-marker> appears in status.log, repeatedly takes the first line of queue.txt
# ("<name>|<shell command>") and runs it on this GPU. Stops when queue.stop exists. Usage: worker.sh <gpu> <wait-marker>
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-30; Q=$OUT/queue.txt
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 \
       TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
       M=/workspace/hf_cache/models GPU=$1
touch $Q
until grep -q "$2" $OUT/status.log; do sleep 30; done
echo "$(date -Is) WORKER GPU $1 ready" >> $OUT/status.log
while [ ! -f $OUT/queue.stop ]; do
  line=$(flock $Q.lock bash -c "grep -v '^[[:space:]]*$' $Q | head -1; grep -v '^[[:space:]]*$' $Q | tail -n +2 > $Q.tmp; mv $Q.tmp $Q")
  if [ -z "$line" ]; then sleep 60; continue; fi
  name=${line%%|*}; cmd=${line#*|}
  echo "$(date -Is) START $name (GPU $1)" >> $OUT/status.log
  if bash -c "$cmd" > $OUT/$name.log 2>&1; then echo "$(date -Is) DONE $name: $(tail -1 $OUT/$name.log)" >> $OUT/status.log
  else echo "$(date -Is) FAIL $name (see outputs-30/$name.log)" >> $OUT/status.log; fi
done
echo "$(date -Is) WORKER GPU $1 stopped" >> $OUT/status.log
