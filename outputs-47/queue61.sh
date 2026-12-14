#!/bin/bash
# Queue 61 (2026-12-15 night): E136, USCD-style selective self-contrast (Wang et al. 2024, arXiv 2409.05923):
# the same model given a lame prompt (task only: no system prompt, no few-shot examples) is subtracted
# (beta 0.5, plausibility alpha 0.1) only at steps where the full prompt's top token probability is below 0.5.
# Original and rwD descriptions, seeds 0 and 1.  Usage: queue61.sh GPU WAIT_MARKER c7|sc
GPU=$1; WAIT=$2; WHO=$3
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
log() { echo "$(date -Is) $*" >> $O/status.log; }
RW="--rewrites $ROOT/outputs-40/rewrites41.json --orig-shots"
if [ $WHO = c7 ]; then M="Qwen/Qwen2.5-Coder-7B-Instruct --inference-only --batch 4"; else M="/workspace/hf_cache/models/Seed-Coder-8B-Instruct --inference-only --batch 1"; fi
until grep -qE "$WAIT" $O/status.log; do sleep 60; done
for k in 0 1; do for st in orig rwD; do
  R=""; [ $st = rwD ] && R="$RW"; t=$WHO-uscd-$st-s$k
  log "START $t (GPU $GPU)"
  python $O21/bench21.py $t $M $R --uscd --sample-seed $k > $O/$t.log 2>&1 && log "DONE $t: $(grep 'greedy .*vote' $O/$t.log | tail -1)" || log "FAIL $t"
done; done
log "Q61 $WHO END"
if [ $WHO = sc ]; then
  until grep -q "Q61 c7 END" $O/status.log; do sleep 60; done
  log "START E136 score"
  (cd $ROOT/outputs-45 && python $O/e125score47.py "c7:c7-uscd-{set}-s{k}" "sc:sc-uscd-{set}-s{k}" "both:sc-uscd-{set}-s{k},c7-uscd-{set}-s{k}" 2>&1 | grep AVG > $O/score-e136.log) \
    && log "DONE E136 score: $(tr '\n' ';' < $O/score-e136.log | cut -c1-600)" || log "FAIL E136 score"
fi
