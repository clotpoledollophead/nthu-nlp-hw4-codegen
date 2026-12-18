#!/bin/bash
# Priority: E180 seed 42 with the test tasks first, then the rest of the E177 grid (logs Q84 END so later queues follow).
# Usage: queue88.sh GPU c7|sc PID_TO_WAIT "T:seed" ...
GPU=$1; MODEL=$2; WAITPID=$3; shift 3
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; O21=$ROOT/outputs-21; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $O21
log() { echo "$(date -Is) $*" >> $O/status.log; }
while kill -0 $WAITPID 2>/dev/null; do sleep 20; done
if [ "$MODEL" = c7 ]; then H=Qwen/Qwen2.5-Coder-7B-Instruct; B=""; else H=$M/Seed-Coder-8B-Instruct; B="--batch 2"; fi
log "START Q88 GPU$GPU e180 $MODEL seed 42 test"
python bench21.py e180-$MODEL-s42 $H --inference-only --test $B --sample-seed 42 --system routed \
  > e180-$MODEL-s42.log 2>&1 && log "DONE e180 $MODEL seed 42" || log "FAIL e180 $MODEL seed 42"
for job in "$@"; do
  IFS=: read T s <<< "$job"
  python bench21.py e177-$MODEL-T$T-s$s $H --inference-only $B --sample-seed $s --temperature $T \
    > e177-$MODEL-T$T-s$s.log 2>&1 && log "DONE e177 $MODEL T$T seed $s" || log "FAIL e177 $MODEL T$T seed $s"
done
log "Q84 GPU$GPU END"
