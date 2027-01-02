#!/bin/bash
# V30: Qwen2.5-Coder-1.5B-Instruct LoRA hyperparameter search (adjusts V29 step 1).
# Usage: queue-v30.sh GPU SLOT [WAIT_PATTERN]  - several workers per GPU pop "name rank lr batch epochs train_seed"
# lines from jobs-v30.txt under a lock; each run is scored after every epoch on dev 31 + holdout 20.
GPU=$1; SLOT=$2; WAITP=${3:-}
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
log() { echo "$(date -Is) $*" >> $O/status.log; }
[ -n "$WAITP" ] && until grep -q "$WAITP" $O/status.log; do sleep 60; done
log "START V30 GPU$GPU slot $SLOT"
cd $ROOT
while true; do
  job=$(flock $O/jobs-v30.lock bash -c "head -1 $O/jobs-v30.txt; sed -i 1d $O/jobs-v30.txt")
  [ -z "$job" ] && break
  read name r lr b ep ts <<< "$job"
  python outputs-24/sft24.py ref --model Qwen/Qwen2.5-Coder-1.5B-Instruct --rank $r --lr $lr --batch $b \
    --epochs $ep --train-seed $ts --no-eval0 --out $O/v30/$name > $O/v30/$name.log 2>&1 \
    && log "DONE v30 $name" || log "FAIL v30 $name"
  rm -f $O/v30/$name/adapter-epoch*/adapter_model.safetensors  # keep scores, drop weights (re-train the winner)
done
log "V30 GPU$GPU slot $SLOT END"
