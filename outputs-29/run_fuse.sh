#!/bin/bash
# E58 driver: big-group smoke test (1 task), then small and big groups (word unit) on all 131 tasks, then scoring.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O29=$ROOT/outputs-29; S=/tmp/claude-1037/s/309773918085/scratchpad
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$ROOT/.venv5/bin/python; cd $ROOT
log() { echo "$(date -Is) $*" >> $O21/status.log; }
log "START E58 fusion"
$PY $O29/fuse29.py gen --group big --limit 1 --raw $S/smoke_big.jsonl > $O29/fuse_smoke_big.log 2>&1 || { log "FAIL E58 big smoke"; exit 1; }
for grp in small big; do
  $PY $O29/fuse29.py gen --group $grp > $O29/fuse_gen_$grp.log 2>&1 || { log "FAIL E58 gen $grp"; exit 1; }
  $PY $O29/fuse29.py score --group $grp > $O29/fuse_score_$grp.out 2>&1 || { log "FAIL E58 score $grp"; exit 1; }
  log "DONE E58 $grp: $(grep 'fused answer alone' $O29/fuse29_${grp}_word.log)"
done
log "E58 END"
