#!/bin/bash
# V32: the V30 grid rerun with REPRODUCE.md's step-1 setup (q/v-only LoRA, 0-shot, eval 10 samples at T=0.8/top_p 0.95).
# Usage: queue-v32.sh GPU SLOT [WAIT_PATTERN]  - several workers per GPU pop "name rank lr batch epochs train_seed"
# lines from jobs-v32.txt under a lock; each run is scored after every epoch on dev 31 + holdout 20.
GPU=$1; SLOT=$2; WAITP=${3:-}
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
log() { echo "$(date -Is) $*" >> $O/status.log; }
[ -n "$WAITP" ] && until grep -q "$WAITP" $O/status.log; do sleep 60; done
log "START V32 GPU$GPU slot $SLOT"
cd $ROOT
while true; do
  job=$(flock $O/jobs-v32.lock bash -c "head -1 $O/jobs-v32.txt; sed -i 1d $O/jobs-v32.txt")
  [ -z "$job" ] && break
  read name r lr b ep ts <<< "$job"
  python outputs-24/sft24.py ref --model Qwen/Qwen2.5-Coder-1.5B-Instruct --rank $r --lr $lr --batch $b \
    --epochs $ep --train-seed $ts --no-eval0 --targets qv --shots 0 --eval-n 10 --eval-temp 0.8 --eval-top-p 0.95 --eval-samples-only --out $O/v32/$name > $O/v32/$name.log 2>&1 \
    && log "DONE v32 $name" || log "FAIL v32 $name"
  rm -f $O/v32/$name/adapter-epoch*/adapter_model.safetensors  # keep scores, drop weights (re-train the winner)
done
log "V32 GPU$GPU slot $SLOT END"
