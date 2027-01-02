#!/bin/bash
# Queue 58 (2026-12-14 night): E132, tuning min-p for V21's models (weights unchanged).
# min-p (Nguyen et al., ICLR 2025) keeps tokens with p >= min_p * p_max, so it stays coherent at high temperature;
# the paper's gains are at T >= 1.5, where samples are more diverse (useful for voting). E125 only tried min_p 0.1 at
# T 1.0 / 1.5. Grid here: min_p 0.05 / 0.1 / 0.2 at T 1.5 / 2.0 / 3.0, plus top-n-sigma (Tang et al., ACL 2025,
# temperature-invariant truncation, n = 1.0). Original and rwD descriptions, sampling seeds 0 and 1.
# Usage: queue58.sh GPU WAIT_MARKER c7|sc CONFIG...   CONFIG = mp<p>t<T> (e.g. mp05t15 = min_p 0.05, T 1.5) or ns<n>t<T>
GPU=$1; WAIT=$2; WHO=$3; shift 3
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
log() { echo "$(date -Is) $*" >> $O/status.log; }
RW="--rewrites $ROOT/outputs-40/rewrites41.json --orig-shots"
if [ $WHO = c7 ]; then M="Qwen/Qwen2.5-Coder-7B-Instruct --inference-only"; else M="/workspace/hf_cache/models/Seed-Coder-8B-Instruct --inference-only --batch 2"; fi
until grep -qE "$WAIT" $O/status.log; do sleep 60; done
for c in "$@"; do
  v=$(echo $c | sed -E 's/^(mp|ns)([0-9]+)t([0-9]+)$/\2 \3/'); a=${v% *}; t=${v#* }
  T=$(python3 -c "print(int('$t')/10)")
  if [[ $c == mp* ]]; then X="--min-p $(python3 -c "print(int('$a')/100)")"; else X="--top-nsigma $(python3 -c "print(int('$a')/10)")"; fi
  for k in 0 1; do for st in orig rwD; do
    R=""; [ $st = rwD ] && R="$RW"; tag=$WHO-$c-$st-s$k
    log "START $tag (GPU $GPU) $X --temperature $T"
    python $O21/bench21.py $tag $M $R $X --temperature $T --sample-seed $k > $O/$tag.log 2>&1 \
      && log "DONE $tag: $(grep 'greedy .*vote' $O/$tag.log | tail -1)" || log "FAIL $tag"
  done; done
done
log "Q58 $WHO END"
