#!/bin/bash
# Small job queue for one GPU: runs the *.sh files of DIR in name order, one at a time; files can be added or removed while it
# runs. Ends at 06:25 or when DIR/stop exists. Usage: bash gpuq.sh GPU DIR
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
G=$1; Q=$2; mkdir -p $Q/done
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python; export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
q73() { CUDA_VISIBLE_DEVICES=$G $VP q73.py "$@"; }
free() { until [ "$(nvidia-smi -i $G --query-gpu=memory.used --format=csv,noheader,nounits)" -lt 1000 ]; do sleep 2; done; }
while [ ! -e $Q/stop ] && [ "$(date +%H%M)" -lt 0625 ]; do
  j=$(ls $Q/*.sh 2>/dev/null | head -n 1)
  [ -z "$j" ] && { sleep 4; continue; }
  mv $j $Q/done/; [ "${j##*/}" = "00_wait.sh" ] || free
  ( . $Q/done/${j##*/} )
done
log "queue $Q ended"
