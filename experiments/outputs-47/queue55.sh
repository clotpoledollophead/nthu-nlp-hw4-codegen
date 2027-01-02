#!/bin/bash
# Queue 55 (2026-12-14): decoding-time methods for V21's two models (inference only, no new big model).
# E125 min-p sampling (Nguyen et al., "Turning Up the Heat: Min-p Sampling", ICLR 2025): min_p 0.1 at T=1.0 and T=1.5.
# E126 contrastive decoding for Coder-7B with Qwen2.5-Coder-0.5B as amateur (Li et al., ACL 2023; O'Brien & Lewis 2023,
#      beta 0.5, alpha 0.1); the amateur would be the 3rd (of max 3) model. Seed-Coder has no small sibling.
# Each on the original descriptions and the test-like rewrites (rwD, E93), sampling seeds 0 and 1.
# Usage: queue55.sh GPU c7|sc
GPU=$1; WHO=$2
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
log() { echo "$(date -Is) $*" >> $O/status.log; }
bench() { local t=$1; shift; log "START $t (GPU $GPU)"
  python $O21/bench21.py $t "$@" > $O/$t.log 2>&1 && log "DONE $t: $(grep 'greedy .*vote' $O/$t.log | tail -1)" || log "FAIL $t"; }
RW="--rewrites $ROOT/outputs-40/rewrites41.json --orig-shots"
if [ $WHO = c7 ]; then M="Qwen/Qwen2.5-Coder-7B-Instruct --inference-only"; else M="/workspace/hf_cache/models/Seed-Coder-8B-Instruct --inference-only --batch 2"; fi
for k in 0 1; do for st in orig rwD; do
  R=""; [ $st = rwD ] && R="$RW"
  bench $WHO-minp10-$st-s$k $M $R --min-p 0.1 --temperature 1.0 --sample-seed $k
  bench $WHO-minp15-$st-s$k $M $R --min-p 0.1 --temperature 1.5 --sample-seed $k
  [ $WHO = c7 ] && bench c7-cd-$st-s$k $M $R --cd-amateur Qwen/Qwen2.5-Coder-0.5B-Instruct --sample-seed $k
done; done
log "Q55 $WHO END"
if [ $WHO = sc ]; then
  until grep -q "Q55 c7 END" $O/status.log; do sleep 60; done
  log "START E125 score"
  (cd $ROOT/outputs-45 && python $O/e125score47.py "c7:c7-minp10-{set}-s{k}" "c7:c7-minp15-{set}-s{k}" "c7:c7-cd-{set}-s{k}" \
     "sc:sc-minp10-{set}-s{k}" "sc:sc-minp15-{set}-s{k}" "both:sc-minp10-{set}-s{k},c7-minp10-{set}-s{k}" \
     "both:sc-minp15-{set}-s{k},c7-minp15-{set}-s{k}" "both:sc-minp10-{set}-s{k},c7-cd-{set}-s{k}" 2>&1 | grep AVG > $O/score-e125.log) \
    && log "DONE E125 score: $(tr '\n' ';' < $O/score-e125.log | cut -c1-900)" || log "FAIL E125 score"
fi
