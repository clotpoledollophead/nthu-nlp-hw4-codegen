#!/bin/bash
# Queue 57 (2026-12-14): E131, FunCoder-style function-by-function generation (Chen et al., NeurIPS 2024,
# arXiv 2405.20092) for V21's models, weights unchanged.
#   divide   : bench21.py --system funcs (helpers with one-line docstrings + the requested function; hand-split shots)
#   consensus: funcon47.py (re-implement each helper from its docstring, 4 samples; keep the version whose outputs on
#              the recorded helper calls agree with the most others)
# Original and rwD descriptions, sampling seeds 0 and 1.  Usage: queue57.sh GPU WAIT_MARKER c7|sc
GPU=$1; WAIT=$2; WHO=$3
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
log() { echo "$(date -Is) $*" >> $O/status.log; }
RW="--rewrites $ROOT/outputs-40/rewrites41.json --orig-shots"
if [ $WHO = c7 ]; then HUB=Qwen/Qwen2.5-Coder-7B-Instruct; B=""; else HUB=/workspace/hf_cache/models/Seed-Coder-8B-Instruct; B="--batch 2"; fi
until grep -qE "$WAIT" $O/status.log; do sleep 60; done
for k in 0 1; do for st in orig rwD; do
  R=""; [ $st = rwD ] && R="$RW"; t=$WHO-funcs-$st-s$k
  log "START $t (GPU $GPU)"
  python $O21/bench21.py $t $HUB --inference-only $B $R --system funcs --sample-seed $k > $O/$t.log 2>&1 \
    && log "DONE $t: $(grep 'greedy .*vote' $O/$t.log | tail -1)" || { log "FAIL $t"; continue; }
  c=$WHO-funcon-$st-s$k; log "START $c (GPU $GPU)"
  (cd $ROOT/outputs-45 && python $O/funcon47.py $O21/raw-21_$t.jsonl $O21/raw-21_$c.jsonl $HUB --batch 8 --seed $k > $O/$c.log 2>&1) \
    && log "DONE $c: $(grep 'E131 consensus' $O/$c.log)" || log "FAIL $c"
done; done
log "Q57 $WHO END"
if [ $WHO = sc ]; then
  until grep -q "Q57 c7 END" $O/status.log; do sleep 60; done
  V=(); for f in funcs funcon; do V+=("c7:c7-$f-{set}-s{k}" "sc:sc-$f-{set}-s{k}" "both:sc-$f-{set}-s{k},c7-$f-{set}-s{k}"); done
  log "START E131 score"
  (cd $ROOT/outputs-45 && python $O/e125score47.py "${V[@]}" 2>&1 | grep AVG > $O/score-e131.log) \
    && log "DONE E131 score: $(tr '\n' ';' < $O/score-e131.log | cut -c1-1200)" || log "FAIL E131 score"
fi
