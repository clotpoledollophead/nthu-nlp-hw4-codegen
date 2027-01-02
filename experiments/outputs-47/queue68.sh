#!/bin/bash
# Queue 68 (2026-12-16): E153 base-model assert completion (memorized expected values), after queue67.
# Usage: queue68.sh GPU MODEL(scb|c7b)
GPU=$1; M=$2
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
until grep -q "Q67 $M END" $O/status.log; do sleep 30; done
log() { echo "$(date -Iseconds) $*" >> $O/status.log; }
log "START pred153 $M (GPU $GPU)"
python $O/base152.py $M pred --test > $O/pred153_$M.log 2>&1 && log "DONE pred153 $M" || { log "FAIL pred153 $M"; exit 1; }
S="42 520 666 168 9487 5566 1314 888 9527 1337"
python $O/e153score47.py $M $S > $O/score-e153-$M.log 2>&1 && log "DONE E153 score $M: $(grep -E 'accuracy|AVG' $O/score-e153-$M.log | tr '\n' ';')" || log "FAIL E153 score $M"
if [ "$M" = c7b ]; then
  until grep -q "DONE pred153 scb\|FAIL pred153 scb" $O/status.log; do sleep 30; done
  python $O/e153score47.py scb,c7b $S > $O/score-e153-both.log 2>&1 && log "DONE E153 score both: $(grep -E 'accuracy|AVG' $O/score-e153-both.log | tr '\n' ';')"
fi
log "Q68 $M END"
