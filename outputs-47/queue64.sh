#!/bin/bash
# Queue 64 (2026-12-15): E145, third model (OxCoder-9B or K2-Horizon-7B low reasoning) for 44f, with the repair loop.
# Usage: queue64.sh GPU ox|k2-low
GPU=$1; M=$2
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
log() { echo "$(date -Is) $*" >> $O/status.log; }
bench() { local t=$1; shift; log "START $t (GPU $GPU)"
  python $O21/bench21.py $t "$@" > $O/$t.log 2>&1 && log "DONE $t: $(grep 'greedy .*vote' $O/$t.log | tail -1)" || log "FAIL $t"; }
K=/workspace/hf_cache/models/K2-Horizon-7B; X=/workspace/hf_cache/models/OxCoder-9B
MK="</ifm|think_faster>;;</ifm|think_fast>;;</ifm|think>"
run() {  # seed, extra args
  local s=$1; shift
  if [ $M = ox ]; then bench e145-ox-$s $X --inference-only --vlm --think-off --batch 1 "$@"
  else bench e145-k2-low-$s $K --trust --inference-only --shot-think think_faster --template-kw '{"reasoning_effort":"low"}' \
         --strip-think --think-marker "$MK" --max-new 4096 --batch 1 "$@"; fi; }
for s in 42 520 666; do run s$s --sample-seed $s; done
log "START rep145 $M (GPU $GPU)"
(cd $ROOT/outputs-42 && python $O/rep145.py $M 42 520 666 > $O/rep145_$M.log 2>&1) && log "DONE rep145 $M" || log "FAIL rep145 $M"
for s in 168 9487 5566 1314 888 9527 1337; do run s$s --sample-seed $s; done
log "Q64 $M seeds END"
run test --test
log "Q64 GPU$GPU END"
