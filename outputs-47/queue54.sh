#!/bin/bash
# Queue 54 (2026-12-14): new <=10B (by name) inference-only models as V21's partner or third voter.
# E122 K2-Horizon-7B (IFM, fully open reasoning model, LiveCodeBench v6 72.7; 9.0B counted, 7B by name):
#      no reasoning (prefilled empty think block), low effort, medium effort.
# E123 OxCoder-9B (OrionLLM, coding SFT of Qwen3.5-9B), thinking off.
# V21 protocol: V21 prompt + 3 shots, 1 greedy + 8 samples at T=1.0, 131 offline tasks; 2 sampling seeds each.
# Usage: queue54.sh GPU JOB...   (JOB = name of a case below)
GPU=$1; shift
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O=$ROOT/outputs-47
K=/workspace/hf_cache/models/K2-Horizon-7B; X=/workspace/hf_cache/models/OxCoder-9B
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
log() { echo "$(date -Is) $*" >> $O/status.log; }
K2="$K --trust --inference-only"
MK="</ifm|think_faster>;;</ifm|think_fast>;;</ifm|think>"
bench() {  # tag, args...
  local t=$1; shift; log "START $t (GPU $GPU)"
  python $O21/bench21.py $t "$@" > $O/$t.log 2>&1 && log "DONE $t: $(grep 'greedy .*vote' $O/$t.log | tail -1)" || log "FAIL $t"
}
score() { log "START score $1"; (cd $ROOT/outputs-45 && python $O/e122score47.py $1 $2 2>&1 | grep AVG > $O/score-$1.log) && log "DONE score $1: $(tr '\n' ';' < $O/score-$1.log | cut -c1-600)" || log "FAIL score $1"; }
for job in "$@"; do case $job in
  k2-nothink) bench k2-nothink-s0 $K2 --shot-think think_faster --template-kw '{"reasoning_effort":"low"}' --prefill '</ifm|think_faster>' --batch 1
              bench k2-nothink-s1 $K2 --shot-think think_faster --template-kw '{"reasoning_effort":"low"}' --prefill '</ifm|think_faster>' --batch 1 --sample-seed 1
              score k2-nothink-s0 k2-nothink-s1 ;;
  k2-low)     bench k2-low-s0 $K2 --shot-think think_faster --template-kw '{"reasoning_effort":"low"}' --strip-think --think-marker "$MK" --max-new 4096 --batch 1
              bench k2-low-s1 $K2 --shot-think think_faster --template-kw '{"reasoning_effort":"low"}' --strip-think --think-marker "$MK" --max-new 4096 --batch 1 --sample-seed 1
              score k2-low-s0 k2-low-s1 ;;
  k2-med)     bench k2-med-s0 $K2 --shot-think think_fast --template-kw '{"reasoning_effort":"medium"}' --strip-think --think-marker "$MK" --max-new 8192 --batch 1
              bench k2-med-s1 $K2 --shot-think think_fast --template-kw '{"reasoning_effort":"medium"}' --strip-think --think-marker "$MK" --max-new 8192 --batch 1 --sample-seed 1
              score k2-med-s0 k2-med-s1 ;;
  ox)         bench ox-s0 $X --inference-only --vlm --think-off --batch 1
              bench ox-s1 $X --inference-only --vlm --think-off --batch 1 --sample-seed 1
              score ox-s0 ox-s1 ;;
esac; done
log "Q54 GPU$GPU END"
